
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import OperatorDB, CablewayLineDB
from core.validation.operator_validation import validate_operator_data
from services.employer_service import get_or_create_default_employer_id


def create_operator(
    name: str,
    operator_type: str,
    contact_person: str | None = None,
    phone: str | None = None,
    address: str | None = None,
) -> str:
    """Validate and create a new operator."""

    employer_id = get_or_create_default_employer_id()

    name, operator_type, contact_person, phone, address = (
        validate_operator_data(
            name=name,
            operator_type=operator_type,
            contact_person=contact_person,
            phone=phone,
            address=address,
        )
    )

    with SessionLocal() as session:

        existing_names = session.scalars(
            select(OperatorDB.name).where(
                OperatorDB.employer_id == employer_id
            )
        ).all()

        if any(
            existing.casefold() == name.casefold()
            for existing in existing_names
        ):
            raise ValueError(
                "بهره‌برداری با این نام قبلاً ثبت شده است."
            )

        operator = OperatorDB(
            employer_id=employer_id,
            name=name,
            operator_type=operator_type,
            contact_person=contact_person,
            phone=phone,
            address=address,
        )

        session.add(operator)
        session.commit()
        session.refresh(operator)

        return operator.id


def get_operator(operator_id: str) -> OperatorDB | None:
    """Retrieve an operator by its ID."""

    with SessionLocal() as session:
        return session.get(OperatorDB, operator_id)


def get_all_operators() -> list[OperatorDB]:
    """Retrieve all operators belonging to the default employer."""

    employer_id = get_or_create_default_employer_id()

    with SessionLocal() as session:
        statement = (
            select(OperatorDB)
            .where(OperatorDB.employer_id == employer_id)
            .order_by(OperatorDB.name)
        )

        return list(session.scalars(statement).all())


def update_operator(
    operator_id: str,
    name: str,
    operator_type: str,
    contact_person: str | None = None,
    phone: str | None = None,
    address: str | None = None,
) -> bool:
    """Validate and update an existing operator."""

    employer_id = get_or_create_default_employer_id()

    name, operator_type, contact_person, phone, address = (
        validate_operator_data(
            name=name,
            operator_type=operator_type,
            contact_person=contact_person,
            phone=phone,
            address=address,
        )
    )

    with SessionLocal() as session:

        operator = session.scalar(
            select(OperatorDB).where(
                OperatorDB.id == operator_id,
                OperatorDB.employer_id == employer_id,
            )
        )

        if operator is None:
            raise ValueError("Operator does not exist.")

        existing_names = session.scalars(
            select(OperatorDB.name).where(
                OperatorDB.employer_id == employer_id,
                OperatorDB.id != operator_id,
            )
        ).all()

        if any(
            existing.casefold() == name.casefold()
            for existing in existing_names
        ):
            raise ValueError(
                "بهره‌برداری با این نام قبلاً ثبت شده است."
            )

        operator.name = name
        operator.operator_type = operator_type
        operator.contact_person = contact_person
        operator.phone = phone
        operator.address = address

        session.commit()
        return True


def delete_operator(operator_id: str) -> bool:
    """Delete an operator only if it has no associated lines."""

    employer_id = get_or_create_default_employer_id()

    with SessionLocal() as session:

        operator = session.scalar(
            select(OperatorDB).where(
                OperatorDB.id == operator_id,
                OperatorDB.employer_id == employer_id,
            )
        )

        if operator is None:
            raise ValueError("Operator does not exist.")

        existing_line = session.scalar(
            select(CablewayLineDB.id)
            .where(CablewayLineDB.operator_id == operator_id)
            .limit(1)
        )

        if existing_line is not None:
            raise ValueError(
                "Cannot delete an operator with associated cableway lines."
            )

        session.delete(operator)
        session.commit()
        return True
