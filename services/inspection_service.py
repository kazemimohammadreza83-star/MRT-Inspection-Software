
from datetime import date

from sqlalchemy import select

from database.connection import SessionLocal
from database.models import CableDB, InspectionDB


def create_inspection(
    cable_id: str,
    inspection_date: date | None = None,
) -> str:
    """
    Create a new inspection for an existing cable.
    Return the inspection ID.
    """

    if inspection_date is not None and not isinstance(
        inspection_date, date
    ):
        raise ValueError("Invalid inspection date.")

    with SessionLocal() as session:
        cable = session.get(CableDB, cable_id)

        if cable is None:
            raise ValueError("Cable does not exist.")

        inspection = InspectionDB(
            cable_id=cable_id,
            inspection_date=inspection_date,
        )

        session.add(inspection)
        session.commit()
        session.refresh(inspection)

        return inspection.id


def get_inspection(inspection_id: str) -> InspectionDB | None:
    """
    Retrieve an inspection by its ID.
    """

    with SessionLocal() as session:
        return session.get(InspectionDB, inspection_id)


def get_inspections_by_cable(
    cable_id: str,
) -> list[InspectionDB]:
    """
    Retrieve all inspections belonging to a cable.
    """

    with SessionLocal() as session:
        statement = (
            select(InspectionDB)
            .where(InspectionDB.cable_id == cable_id)
            .order_by(InspectionDB.inspection_date.desc())
        )

        return list(session.scalars(statement).all())
