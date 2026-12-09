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