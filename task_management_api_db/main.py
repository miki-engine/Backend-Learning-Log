from contextlib import asynccontextmanager
from collections.abc import Sequence

from fastapi import FastAPI
from sqlalchemy import select

from task_management_api_db.database import engine, DbSession
from task_management_api_db.models import Base, Task
from task_management_api_db.schemas import TaskCreate, TaskRead


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)

    try:
        yield

    finally:
        engine.dispose()


app = FastAPI(lifespan=lifespan)


@app.get("/")
def root():
    return {
        "message": "Hello"
    }


@app.post(
    "/tasks",
    status_code=201,
    response_model=TaskRead,
)
def create_task(task: TaskCreate, db: DbSession) -> Task:
    new_task = Task(**task.model_dump())
    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


@app.get(
    "/tasks",
    response_model=list[TaskRead],
)
def list_tasks(
    db: DbSession,
    completed: bool | None = None,
) -> Sequence[Task]:
    stmt = select(Task)

    if completed is not None:
        stmt = stmt.where(Task.completed == completed)

    stmt = stmt.order_by(Task.id.asc())
    tasks = db.scalars(stmt).all()

    return tasks
