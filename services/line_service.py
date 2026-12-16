
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import CablewayLineDB, OperatorDB


def create_line(operator_id: str, name: str) -> str:
    """
    Validate and create a new cableway line.
    Return the new line ID.
    """

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Line name is required.")

    name = name.strip()

    if len(name) > 200:
        raise ValueError("Line name cannot exceed 200 characters.")

    with SessionLocal() as session:
        operator = session.get(OperatorDB, operator_id)

        if operator is None:
            raise ValueError("Operator does not exist.")

        line = CablewayLineDB(
            operator_id=operator_id,
            name=name,
        )

        session.add(line)
        session.commit()
        session.refresh(line)

        return line.id


def get_line(line_id: str) -> CablewayLineDB | None:
    """
    Retrieve a cableway line by its ID.
    """

    with SessionLocal() as session:
        return session.get(CablewayLineDB, line_id)


def get_lines_by_operator(operator_id: str) -> list[CablewayLineDB]:
    """
    Retrieve all cableway lines belonging to an operator.
    """

    with SessionLocal() as session:
        statement = (
            select(CablewayLineDB)
            .where(CablewayLineDB.operator_id == operator_id)
            .order_by(CablewayLineDB.name)
        )

        return list(session.scalars(statement).all())
