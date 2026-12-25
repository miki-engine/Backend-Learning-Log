from contextlib import asynccontextmanager

from fastapi import FastAPI

from task_management_api_db.database import engine
from task_management_api_db.models import Base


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
