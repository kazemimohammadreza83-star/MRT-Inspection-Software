
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import EmployerDB


def create_employer(name: str) -> str:
    """
    Create a new employer and return its ID.
    """

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Employer name is required.")

    name = name.strip()

    if len(name) > 200:
        raise ValueError("Employer name cannot exceed 200 characters.")

    with SessionLocal() as session:
        employer = EmployerDB(name=name)

        session.add(employer)
        session.commit()
        session.refresh(employer)

        return employer.id


def get_employer(employer_id: str) -> EmployerDB | None:
    """
    Retrieve an employer by its ID.
    """

    with SessionLocal() as session:
        return session.get(EmployerDB, employer_id)


def get_all_employers() -> list[EmployerDB]:
    """
    Retrieve all employers.
    """

    with SessionLocal() as session:
        statement = select(EmployerDB).order_by(EmployerDB.name)

        return list(session.scalars(statement).all())


def get_or_create_default_employer_id() -> str:
    """Return the existing employer ID or create a default employer."""
    employers = get_all_employers()

    if employers:
        return employers[0].id

    return create_employer("کارفرمای اصلی")