
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import EmployerDB, OperatorDB


def test_database():
    with SessionLocal() as session:
        # Create test records
        employer = EmployerDB(name="MRT Test Employer")
        session.add(employer)
        session.flush()

        operator = OperatorDB(
            employer_id=employer.id,
            name="Test Operator",
            operator_type="company",
        )
        session.add(operator)
        session.commit()

        # Retrieve records
        saved_employer = session.get(EmployerDB, employer.id)

        saved_operator = session.scalar(
            select(OperatorDB).where(
                OperatorDB.name == "Test Operator"
            )
        )

        # Verify results
        assert saved_employer is not None
        assert saved_operator is not None
        assert saved_operator.employer_id == saved_employer.id

        print("Database save and read tests passed!")

        # Remove test records
        session.delete(saved_operator)
        session.delete(saved_employer)
        session.commit()

        print("Test records removed successfully!")


if __name__ == "__main__":
    test_database()
