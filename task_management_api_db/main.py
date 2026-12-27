from contextlib import asynccontextmanager

from fastapi import FastAPI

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
