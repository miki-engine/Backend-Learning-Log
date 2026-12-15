from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException

from models import TaskCreate, Task, TaskUpdate
import task_store


app = FastAPI()


@app.get("/")
def root():
    return {
        "message": "Hello World"
    }


@app.post(
    "/tasks",
    status_code=201,
    response_model=Task
)
async def create_task(task: TaskCreate) -> Task:
    new_task = Task(
        id=task_store.next_id,
        title=task.title,
        description=task.description,
        created_at=datetime.now(timezone.utc),
    )

    task_store.tasks[new_task.id] = new_task

    task_store.next_id += 1

    return new_task


@app.get(
    "/tasks",
    response_model=list[Task]
)
def get_tasks(completed: bool | None = None) -> list[Task]:
    task_list = list(task_store.tasks.values())

    if completed is None:
        return task_list

    return [task for task in task_list if task.completed == completed]


@app.get(
    "/tasks/{task_id}",
    response_model=Task
)
def get_task(task_id: int) -> Task:
    if task_id not in task_store.tasks:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return task_store.tasks[task_id]


@app.patch(
    "/tasks/{task_id}",
    response_model=Task
)
def update_task(
    task_id: int,
    task: TaskUpdate,
) -> Task:
    if task_id not in task_store.tasks:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    updated_data = task.model_dump(exclude_unset=True)

    if "title" in updated_data and updated_data["title"] is None:
        raise HTTPException(
            status_code=422,
            detail="Title must not be null"
        )

    updated = task_store.tasks[task_id].model_copy(update=updated_data)

    task_store.tasks[task_id] = updated

    return updated


@app.delete(
    "/tasks/{task_id}",
    status_code=204,
)
def delete_task(task_id: int) -> None:
    if task_id not in task_store.tasks:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    del task_store.tasks[task_id]