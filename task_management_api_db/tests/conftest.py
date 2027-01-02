from collections.abc import Generator
from pathlib import Path

import pytest
from sqlalchemy import Engine, create_engine

from task_management_api_db.models import Base


@pytest.fixture
def test_engine(tmp_path: Path) -> Generator[Engine, None, None]:
    db_path = tmp_path / "test.db"
    database_url = f"sqlite:///{db_path.as_posix()}"
    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False},
    )
    try:
        Base.metadata.create_all(bind=engine)
        yield engine
    finally:
        engine.dispose()
