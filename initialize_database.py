from database.connection import create_tables
from services.employer_service import get_or_create_default_employer_id


def main():
    create_tables()

    employer_id = get_or_create_default_employer_id()

    print("Database initialized successfully!")
    print("Employer ID:", employer_id)


if __name__ == "__main__":
    main()