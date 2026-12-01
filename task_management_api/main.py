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


@app.get("/")
def root():
    return {
        "message": "Hello World"
    }


@app.post("/tasks")
async def create_task(task: TaskCreate):
    new_task = Task(
        id=1,
        title=task.title,
        description=task.description,
        created_at=datetime.now(timezone.utc),
    )
    return new_task