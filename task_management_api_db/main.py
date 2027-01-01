from contextlib import asynccontextmanager
from collections.abc import Sequence

from fastapi import FastAPI, HTTPException
from sqlalchemy import select

from task_management_api_db.database import engine, DbSession
from task_management_api_db.models import Base, Task
from task_management_api_db.schemas import TaskCreate, TaskRead, TaskUpdate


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


@app.get(
    "/tasks/{task_id}",
    response_model=TaskRead,
)
def get_task_by_id(
    task_id: int,
    db: DbSession,
) -> Task:
    stmt = select(Task).where(Task.id == task_id)
    task = db.scalars(stmt).one_or_none()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return task


@app.patch(
    "/tasks/{task_id}",
    response_model=TaskRead,
)
def update_task(
    task_id: int,
    task: TaskUpdate,
    db: DbSession,
) -> Task:
    stmt = select(Task).where(Task.id == task_id)
    db_task = db.scalars(stmt).one_or_none()

    if db_task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    update_data = task.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_task, field, value)

    db.commit()
    db.refresh(db_task)

    return db_task


@app.delete(
    "/tasks/{task_id}",
    status_code=204,
)
def delete_task(
    task_id: int,
    db: DbSession,
) -> None:
    stmt = select(Task).where(Task.id == task_id)
    db_task = db.scalars(stmt).one_or_none()

    if db_task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    db.delete(db_task)
    db.commit()
