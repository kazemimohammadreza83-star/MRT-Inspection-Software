from datetime import date

from sqlalchemy import select

from database.connection import SessionLocal
from database.models import (
    CableDB,
    CablewayLineDB,
    LineCableAssignmentDB,
)


def create_cable(designation: str | None = None) -> str:
    """
    Create a new cable and return its ID.
    """

    if designation is not None:
        if not isinstance(designation, str):
            raise ValueError("Cable designation must be a string.")

        designation = designation.strip()

        if not designation:
            designation = None
        elif len(designation) > 200:
            raise ValueError(
                "Cable designation cannot exceed 200 characters."
            )

    with SessionLocal() as session:
        cable = CableDB(designation=designation)

        session.add(cable)
        session.commit()
        session.refresh(cable)

        return cable.id






def assign_cable_to_line(
    line_id: str,
    cable_id: str,
    installed_at: date | None = None,
) -> str:
    """
    Assign a cable to a line if it has no active cable.
    Return the assignment ID.
    """

    if installed_at is not None and type(installed_at) is not date:
        raise ValueError("Installation date must be a date.")

    with SessionLocal() as session:
        line = session.get(CablewayLineDB, line_id)

        if line is None:
            raise ValueError("Cableway line does not exist.")

        cable = session.get(CableDB, cable_id)

        if cable is None:
            raise ValueError("Cable does not exist.")

        statement = select(LineCableAssignmentDB).where(
            LineCableAssignmentDB.line_id == line_id,
            LineCableAssignmentDB.removed_at.is_(None),
        )

        active_assignment = session.scalar(statement)

        if active_assignment is not None:
            raise ValueError(
                "This line already has an active cable."
            )

        assignment = LineCableAssignmentDB(
            line_id=line_id,
            cable_id=cable_id,
            installed_at=installed_at,
        )

        session.add(assignment)
        session.commit()
        session.refresh(assignment)

        return assignment.id




def replace_cable(
    line_id: str,
    new_cable_id: str,
    replacement_date: date,
    replacement_reason: str | None = None,
) -> str:
    """
    Replace the active cable of a line.
    Preserve the previous cable assignment history.
    Return the new assignment ID.
    """

    if type(replacement_date) is not date:
        raise ValueError("Replacement date must be a valid date.")

    if replacement_reason is not None:
        if not isinstance(replacement_reason, str):
            raise ValueError("Replacement reason must be a string.")

        replacement_reason = replacement_reason.strip()

        if not replacement_reason:
            replacement_reason = None
        elif len(replacement_reason) > 500:
            raise ValueError(
                "Replacement reason cannot exceed 500 characters."
            )

    with SessionLocal.begin() as session:
        line = session.get(CablewayLineDB, line_id)

        if line is None:
            raise ValueError("Cableway line does not exist.")

        new_cable = session.get(CableDB, new_cable_id)

        if new_cable is None:
            raise ValueError("New cable does not exist.")

        statement = select(LineCableAssignmentDB).where(
            LineCableAssignmentDB.line_id == line_id,
            LineCableAssignmentDB.removed_at.is_(None),
        )

        active_assignment = session.scalar(statement)
        if active_assignment is None:
            raise ValueError("This line has no active cable.")

        if active_assignment.cable_id == new_cable_id:
            raise ValueError(
                "The new cable is already assigned to this line."
            )

        if (
            active_assignment.installed_at is not None
            and replacement_date < active_assignment.installed_at
        ):
            raise ValueError(
                "Replacement date cannot be earlier than installation date."
            )

        active_assignment.removed_at = replacement_date

        new_assignment = LineCableAssignmentDB(
            line_id=line_id,
            cable_id=new_cable_id,
            installed_at=replacement_date,
            replacement_reason=replacement_reason,
        )

        session.add(new_assignment)
        session.flush()

        return new_assignment.id



def get_cable(cable_id: str) -> CableDB | None:
    """Retrieve a cable by its ID."""
    with SessionLocal() as session:
        return session.get(CableDB, cable_id)


def get_cable_assignments_by_line(
    line_id: str,
) -> list[LineCableAssignmentDB]:
    """Retrieve all cable assignments belonging to a line."""
    with SessionLocal() as session:
        statement = (
            select(LineCableAssignmentDB)
            .where(LineCableAssignmentDB.line_id == line_id)
            .order_by(LineCableAssignmentDB.installed_at.desc())
        )

        return list(session.scalars(statement).all())


def get_all_cables() -> list[CableDB]:
    """Retrieve all registered cables."""
    with SessionLocal() as session:
        statement = select(CableDB).order_by(CableDB.designation)
        return list(session.scalars(statement).all())