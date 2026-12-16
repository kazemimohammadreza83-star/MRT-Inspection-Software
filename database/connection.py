
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base
from sqlalchemy import inspect, text


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATABASE_DIR = PROJECT_ROOT / "data"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "mrt.db"

DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"


engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


def create_tables():
    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)

    operator_columns = [
        column["name"]
        for column in inspector.get_columns("operators")
    ]

    if "photo_path" not in operator_columns:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "ALTER TABLE operators "
                    "ADD COLUMN photo_path VARCHAR(500)"
                )
            )


#-------------------------------------------------------------------------------------
