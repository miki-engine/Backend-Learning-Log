from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime, timezone


class TaskCreate(BaseModel):
    title: str
    description: str | None = None


class Task(TaskCreate):
    id: int
    completed: bool = False
    created_at: datetime


app = FastAPI()

next_id = 1

tasks: dict[int, Task] = {}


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
    global next_id

    new_task = Task(
        id=next_id,
        title=task.title,
        description=task.description,
        created_at=datetime.now(timezone.utc),
    )

    tasks[new_task.id] = new_task

    next_id += 1

    return new_task


@app.get(
    "/tasks",
    response_model=list[Task]
)
def get_tasks() -> list[Task]:
    task_list = list(tasks.values())

    return task_list


@app.get(
    "/tasks/{task_id}",
    response_model=Task
)
def get_task(task_id: int) -> Task:
    if task_id not in tasks:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return tasks[task_id]