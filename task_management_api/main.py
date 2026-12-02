from fastapi import FastAPI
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