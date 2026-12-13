from fastapi.testclient import TestClient
from main import app
import pytest
import main


client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_tasks():
    main.tasks.clear()
    main.next_id = 1


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Hello World"}


def test_create_task():
    response = client.post(
        "/tasks",
        json={"title": "Study Python"},
    )

    assert response.status_code == 201

    data = response.json()
    assert data["title"] == "Study Python"
    assert data["description"] is None
    assert data["id"] == 1
    assert data["completed"] is False
    assert data["created_at"] is not None


def test_get_tasks_empty():
    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": ""},
        {"title": 123},
        {"title": "  "},
        {"title": "a" * 101},
        {
            "title": "Python",
            "description": "a" * 501,
        },
    ],
    ids=[
        "missing_title",
        "empty_title",
        "invalid_title_type",
        "whitespace_title",
        "title_too_long",
        "description_too_long",
    ]
)
def test_create_task_invalid_input(payload):
    response = client.post(
        "/tasks",
        json=payload,
    )

    assert response.status_code == 422


def test_invalid_creation_does_not_change_state():
    response = client.post(
        "/tasks",
        json={"title": ""},
    )
    assert response.status_code == 422

    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []

    response = client.post(
        "/tasks",
        json={"title": "Study Python"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1


@pytest.mark.parametrize(
    "payload, expected_title, expected_description",
    [
        (
            {"title": "a"},
            "a",
            None,
        ),
        (
            {"title": "a" * 100},
            "a" * 100,
            None,
        ),
        (
            {"title": "Python", "description": "a" * 500},
            "Python",
            "a" * 500,
        ),
        (
            {"title": "Python", "description": None},
            "Python",
            None,
        ),
        (
            {"title": " Python  "},
            "Python",
            None,
        ),
    ],
    ids=[
        "min_title",
        "max_title",
        "max_description",
        "none_description",
        "space_title",
    ],
)
def test_create_task_valid_input(
    payload,
    expected_title,
    expected_description,
):
    response = client.post(
        "/tasks",
        json=payload,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == expected_title
    assert data["description"] == expected_description


def test_get_task():
    response = client.post(
        "/tasks",
        json={"title": "Study Python"},
    )
    assert response.status_code == 201
    post_data = response.json()
    task_id = post_data["id"]

    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    get_data = response.json()
    assert get_data == post_data


def test_get_task_not_found():
    response = client.get("/tasks/999")

    assert response.status_code == 404


def test_get_task_invalid_id():
    response = client.get("/tasks/abc")

    assert response.status_code == 422


def test_get_tasks():
    titles = [
        "Study Python",
        "Study SQL",
        "Study FastAPI",
    ]
    expected_tasks = []
    for title in titles:
        response = client.post(
            "/tasks",
            json={"title": title},
        )

        assert response.status_code == 201
        data = response.json()
        expected_tasks.append(data)

    response = client.get("/tasks")
    assert response.status_code == 200
    get_data = response.json()
    assert get_data == expected_tasks


@pytest.mark.parametrize(
    "completed, expected_ids",
    [
        (True, [2]),
        (False, [1, 3]),
    ],
    ids=[
        "completed",
        "incomplete",
    ],
)
def test_get_tasks_filtered(
    completed,
    expected_ids,
):
    titles = [
        "Study Python",
        "Study SQL",
        "Study FastAPI",
    ]
    for title in titles:
        response = client.post(
            "/tasks",
            json={"title": title},
        )

        assert response.status_code == 201

    response = client.patch(
        "/tasks/2",
        json={"completed": True},
    )
    assert response.status_code == 200

    response = client.get(
        "/tasks",
        params={"completed": completed},
    )
    assert response.status_code == 200
    get_data = response.json()
    task_ids = [data["id"] for data in get_data]
    assert expected_ids == task_ids
    assert all(data["completed"] is completed for data in get_data)


def test_get_tasks_filtered_no_match():
    response = client.post(
        "/tasks",
        json={"title": "Python"},
    )
    assert response.status_code == 201

    response = client.get(
        "/tasks",
        params={"completed": True},
    )
    assert response.status_code == 200
    data = response.json()
    assert data == []


def test_get_tasks_invalid_completed():
    response = client.get(
        "/tasks",
        params={"completed": "abc"},
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "payload",
    [
        {"title": "Study SQL"},
        {"description": "Read chapter 2"},
        {"description": None},
        {"completed": True},
        {}
    ],
    ids=[
        "title_only",
        "description_only",
        "description_none",
        "completed_update",
        "nothing_updated",
    ],
)
def test_update_task(payload):
    response = client.post(
        "/tasks",
        json={
            "title": "Study Python",
            "description": "Read chapter 1",
        },
    )
    assert response.status_code == 201
    data = response.json()
    expected = data.copy()
    expected.update(payload)

    response = client.patch(
        "/tasks/1",
        json=payload,
    )
    assert response.status_code == 200
    assert response.json() == expected

    response = client.get("/tasks/1")
    assert response.status_code == 200
    updated_task = response.json()
    assert expected == updated_task


def test_update_task_completed_to_false():
    response = client.post(
        "/tasks",
        json={"title": "Python"},
    )
    assert response.status_code == 201

    response = client.patch(
        "/tasks/1",
        json={"completed": True},
    )
    assert response.status_code == 200
    assert response.json()["completed"] is True

    response = client.get("/tasks/1")
    assert response.status_code == 200
    assert response.json()["completed"] is True

    response = client.patch(
        "/tasks/1",
        json={"completed": False},
    )
    assert response.status_code == 200
    assert response.json()["completed"] is False

    response = client.get("/tasks/1")
    assert response.status_code == 200
    assert response.json()["completed"] is False


@pytest.mark.parametrize(
    "payload",
    [
        {"title": ""},
        {"title": "  "},
        {"title": 123},
        {"title": "a" * 101},
        {"title": None},
        {"description": "a" * 501},
        {"completed": None},
        {"completed": "abc"},
    ],
    ids=[
        "empty_title",
        "whitespace_title",
        "invalid_title_type",
        "title_too_long",
        "null_title",
        "description_too_long",
        "null_completed",
        "invalid_completed",
    ],
)
def test_update_task_invalid_input(payload):
    response = client.post(
        "/tasks",
        json={
            "title": "Python",
            "description": "Study chapter 1",
        }
    )
    assert response.status_code == 201
    expected = response.json()

    response = client.patch(
        "/tasks/1",
        json=payload,
    )
    assert response.status_code == 422

    response = client.get("/tasks/1")
    assert response.status_code == 200
    assert response.json() == expected


def test_update_task_not_found():
    response = client.post(
        "/tasks",
        json={"title": "Python"},
    )
    assert response.status_code == 201

    response = client.patch(
        "/tasks/999",
        json={"title": "English"},
    )
    assert response.status_code == 404


def test_update_task_invalid_id():
    response = client.post(
        "/tasks",
        json={"title": "Python"},
    )
    assert response.status_code == 201

    response = client.patch(
        "/tasks/abc",
        json={"title": "English"},
    )
    assert response.status_code == 422


def test_delete_task():
    response = client.post(
        "/tasks",
        json={"title": "Python"},
    )
    assert response.status_code == 201
    task_id = response.json()["id"]

    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204
    assert response.content == b""

    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 404

    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_delete_task_keeps_other_tasks():
    titles = [
        "Study Python",
        "Study SQL",
        "Study FastAPI",
    ]
    expected_tasks = []
    for title in titles:
        response = client.post(
            "/tasks",
            json={"title": title},
        )

        assert response.status_code == 201
        data = response.json()
        expected_tasks.append(data)

    task_id = expected_tasks[1]["id"]
    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204
    assert response.content == b""
    expected_tasks.pop(1)

    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == expected_tasks


def test_deleted_task_id_is_not_reused():
    titles = [
        "Study Python",
        "Study SQL",
    ]
    for title in titles:
        response = client.post(
            "/tasks",
            json={"title": title},
        )

        assert response.status_code == 201
        task_id = response.json()["id"]

    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204
    assert response.content == b""

    response = client.post(
        "/tasks",
        json={"title": "Study FastAPI"},
    )
    assert response.status_code == 201
    assert response.json()["id"] == 3


def test_delete_task_not_found():
    response = client.post(
        "/tasks",
        json={"title": "Python"},
    )
    assert response.status_code == 201

    response = client.delete("/tasks/999")
    assert response.status_code == 404


def test_delete_task_invalid_id():
    response = client.post(
        "/tasks",
        json={"title": "Python"},
    )
    assert response.status_code == 201

    response = client.delete("/tasks/abc")
    assert response.status_code == 422


def test_delete_task_repeatedly():
    response = client.post(
        "/tasks",
        json={"title": "Python"},
    )
    assert response.status_code == 201
    task_id = response.json()["id"]

    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204
    assert response.content == b""

    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 404

    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 404