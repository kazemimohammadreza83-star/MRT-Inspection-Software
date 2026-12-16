
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base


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

#-------------------------------------------------------------------------------------
