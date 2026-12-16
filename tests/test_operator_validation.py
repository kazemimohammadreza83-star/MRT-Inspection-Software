import pytest

from core.validation.operator_validation import (
    normalize_iranian_phone,
    validate_operator_data,
)

from services.inspection_file_service import (
    create_inspection_file,
    get_inspection_file,
    get_files_by_inspection,
    upload_inspection_file,
    open_inspection_file,
    delete_inspection_file,
)

from io import BytesIO

from database.connection import SessionLocal, create_tables
from database.models import (
    InspectionFileDB,
    InspectionDB,
    CableDB,
)

from services.cable_service import create_cable
from services.inspection_service import create_inspection

from storage.file_storage import PROJECT_ROOT, delete_file


def test_normalize_mobile_phone():
    assert normalize_iranian_phone("09121234567") == "09121234567"


def test_normalize_international_phone():
    assert normalize_iranian_phone("+989121234567") == "09121234567"


def test_normalize_persian_digits():
    assert normalize_iranian_phone("۰۹۱۲۱۲۳۴۵۶۷") == "09121234567"


def test_normalize_landline_phone():
    assert normalize_iranian_phone("02112345678") == "02112345678"


def test_optional_phone():
    assert normalize_iranian_phone(None) is None
    assert normalize_iranian_phone("") is None


@pytest.mark.parametrize(
    "phone",
    [
        "0912123456",
        "12345678901",
        "0912ABC4567",
        "+12025550123",
    ],
)
def test_invalid_phone_numbers(phone):
    with pytest.raises(ValueError):
        normalize_iranian_phone(phone)


def test_valid_operator_data():
    result = validate_operator_data(
        name="Test Operator",
        operator_type="company",
        contact_person="Test Person",
        phone="09121234567",
        address="Tehran",
    )

    assert result == (
        "Test Operator",
        "company",
        "Test Person",
        "09121234567",
        "Tehran",
    )


def test_empty_operator_name():
    with pytest.raises(ValueError):
        validate_operator_data(
            name="   ",
            operator_type="company",
        )


def test_invalid_operator_type():
    with pytest.raises(ValueError):
        validate_operator_data(
            name="Test Operator",
            operator_type="agency",
        )




def test_delete_inspection_file_restores_file_on_database_failure(monkeypatch):
    create_tables()

    cable_id = create_cable("Rollback test cable")
    inspection_id = create_inspection(cable_id)

    file_id = None
    storage_path = None

    try:
        uploaded_file = BytesIO(b"sample,signal\n1,15\n2,25\n")
        uploaded_file.name = "rollback_test.csv"

        file_id = upload_inspection_file(inspection_id, uploaded_file)

        inspection_file = get_inspection_file(file_id)
        storage_path = inspection_file.storage_path
        physical_path = PROJECT_ROOT / storage_path

        assert physical_path.exists()

        # Simulate a database transaction failure.
        def fail_begin():
            raise RuntimeError("Simulated database failure")

        monkeypatch.setattr(SessionLocal, "begin", fail_begin)

        with pytest.raises(RuntimeError, match="Simulated database failure"):
            delete_inspection_file(file_id)

        # The database record and physical file must remain intact.
        assert get_inspection_file(file_id) is not None
        assert physical_path.exists()

    finally:
        if storage_path and (PROJECT_ROOT / storage_path).exists():
            delete_file(storage_path)

        with SessionLocal() as session:
            if file_id is not None:
                db_file = session.get(InspectionFileDB, file_id)
                if db_file is not None:
                    session.delete(db_file)

            db_inspection = session.get(InspectionDB, inspection_id)
            if db_inspection is not None:
                session.delete(db_inspection)

            db_cable = session.get(CableDB, cable_id)
            if db_cable is not None:
                session.delete(db_cable)

            session.commit()
