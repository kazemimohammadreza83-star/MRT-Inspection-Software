import pytest

from database.connection import SessionLocal, create_tables
from database.models import EmployerDB, OperatorDB

from services.operator_service import (
    create_operator,
    get_operator,
    get_all_operators,
)


from database.models import CablewayLineDB

from datetime import date

from database.models import CableDB, LineCableAssignmentDB

from services.cable_service import (
    create_cable,
    assign_cable_to_line,
)


from services.cable_service import (
    create_cable,
    assign_cable_to_line,
    replace_cable,
)



from database.models import InspectionDB

from services.inspection_service import (
    create_inspection,
    get_inspection,
    get_inspections_by_cable,
)


from database.models import InspectionFileDB

from services.inspection_file_service import (
    create_inspection_file,
    get_inspection_file,
    get_files_by_inspection,
)




from services.inspection_file_service import (
    create_inspection_file,
    get_inspection_file,
    get_files_by_inspection,
    upload_inspection_file,
)

from io import BytesIO
from storage.file_storage import delete_file

from pathlib import Path
import services.inspection_file_service as inspection_file_service
from storage.file_storage import STORAGE_DIR

from storage.file_storage import save_file, delete_file, open_file


from services.inspection_file_service import (
    create_inspection_file,
    get_inspection_file,
    get_files_by_inspection,
    upload_inspection_file,
    open_inspection_file,
)
from services.analysis_result_service import (
    create_analysis_result,
    get_analysis_result,
    get_analysis_results_by_inspection,
)

from database.models import AnalysisResultDB, InspectionDB, CableDB
from database.connection import SessionLocal, create_tables


from services.analysis_result_service import (
    create_analysis_result,
    get_analysis_result,
    get_analysis_results_by_inspection,
    delete_analysis_result,
)

from services.employer_service import (
    create_employer,
    get_employer,
    get_all_employers,
)
from database.models import EmployerDB




def test_create_and_retrieve_operator():
    create_tables()

    employer = EmployerDB(name="Test Employer")

    with SessionLocal() as session:
        session.add(employer)
        session.commit()
        session.refresh(employer)
        employer_id = employer.id

    operator_id = None

    try:
        operator_id = create_operator(
            employer_id=employer_id,
            name="Test Operator",
            operator_type="company",
            contact_person="Test Person",
            phone="09121234567",
            address="Tehran",
        )

        operator = get_operator(operator_id)

        assert operator is not None
        assert operator.name == "Test Operator"
        assert operator.operator_type == "company"
        assert operator.phone == "09121234567"

        operators = get_all_operators(employer_id)

        assert len(operators) == 1
        assert operators[0].id == operator_id

    finally:
        with SessionLocal() as session:
            if operator_id is not None:
                operator = session.get(OperatorDB, operator_id)
                if operator is not None:
                    session.delete(operator)

            employer = session.get(EmployerDB, employer_id)
            if employer is not None:
                session.delete(employer)

            session.commit()


def test_create_operator_with_invalid_employer():
    create_tables()

    with pytest.raises(ValueError, match="Employer does not exist"):
        create_operator(
            employer_id="non-existent-employer",
            name="Test Operator",
            operator_type="company",
        )


def test_create_operator_with_invalid_phone():
    create_tables()

    employer = EmployerDB(name="Test Employer")

    with SessionLocal() as session:
        session.add(employer)
        session.commit()
        session.refresh(employer)
        employer_id = employer.id

    try:
        with pytest.raises(ValueError):
            create_operator(
                employer_id=employer_id,
                name="Test Operator",
                operator_type="company",
                phone="123456789",
            )

    finally:
        with SessionLocal() as session:
            employer = session.get(EmployerDB, employer_id)
            if employer is not None:
                session.delete(employer)
                session.commit()


from services.line_service import (
    create_line,
    get_line,
    get_lines_by_operator,
)


def test_create_and_retrieve_line():
    create_tables()

    employer = EmployerDB(name="Test Employer")
    operator = None
    operator_id = None

    line_id = None

    with SessionLocal() as session:
        session.add(employer)
        session.commit()
        session.refresh(employer)
        employer_id = employer.id

    try:
        operator_id = create_operator(
            employer_id=employer_id,
            name="Test Operator",
            operator_type="company",
        )

        line_id = create_line(
            operator_id=operator_id,
            name="Test Line",
        )

        line = get_line(line_id)

        assert line is not None
        assert line.name == "Test Line"
        assert line.operator_id == operator_id

        lines = get_lines_by_operator(operator_id)

        assert len(lines) == 1
        assert lines[0].id == line_id

    finally:
        with SessionLocal() as session:
            if line_id is not None:
                line = session.get(CablewayLineDB, line_id)
                if line is not None:
                    session.delete(line)

            operator = session.get(OperatorDB, operator_id)
            if operator is not None:
                session.delete(operator)

            employer = session.get(EmployerDB, employer_id)
            if employer is not None:
                session.delete(employer)

            session.commit()


def test_create_line_with_invalid_operator():
    with pytest.raises(ValueError, match="Operator does not exist"):
        create_line(
            operator_id="non-existent-operator",
            name="Test Line",
        )


def test_create_line_with_empty_name():
    with pytest.raises(ValueError, match="Line name is required"):
        create_line(
            operator_id="non-existent-operator",
            name="   ",
        )






def test_create_and_assign_cable():
    create_tables()

    employer = EmployerDB(name="Test Employer")
    with SessionLocal() as session:
        session.add(employer)
        session.commit()
        session.refresh(employer)
        employer_id = employer.id

    operator_id = None
    line_id = None
    cable_id = None
    assignment_id = None

    try:
        operator_id = create_operator(
            employer_id=employer_id,
            name="Test Operator",
            operator_type="company",
        )

        line_id = create_line(
            operator_id=operator_id,
            name="Test Line",
        )

        cable_id = create_cable(
            designation="Test Cable 01",
        )

        assignment_id = assign_cable_to_line(
            line_id=line_id,
            cable_id=cable_id,
            installed_at=date(2026, 1, 1),
        )

        with SessionLocal() as session:
            cable = session.get(CableDB, cable_id)
            assignment = session.get(
                LineCableAssignmentDB,
                assignment_id,
            )

            assert cable is not None
            assert cable.designation == "Test Cable 01"

            assert assignment is not None
            assert assignment.line_id == line_id
            assert assignment.cable_id == cable_id
            assert assignment.installed_at == date(2026, 1, 1)

    finally:
        with SessionLocal() as session:
            if assignment_id:
                assignment = session.get(
                    LineCableAssignmentDB, assignment_id
                )
                if assignment:
                    session.delete(assignment)

            if cable_id:
                cable = session.get(CableDB, cable_id)
                if cable:
                    session.delete(cable)

            if line_id:
                line = session.get(CablewayLineDB, line_id)
                if line:
                    session.delete(line)

            if operator_id:
                operator = session.get(OperatorDB, operator_id)
                if operator:
                    session.delete(operator)

            employer = session.get(EmployerDB, employer_id)
            if employer:
                session.delete(employer)

            session.commit()


def test_assign_cable_to_invalid_line():
    cable_id = create_cable("Test Cable")

    try:
        with pytest.raises(
            ValueError,
            match="Cableway line does not exist",
        ):
            assign_cable_to_line(
                line_id="non-existent-line",
                cable_id=cable_id,
            )

    finally:
        with SessionLocal() as session:
            cable = session.get(CableDB, cable_id)
            if cable:
                session.delete(cable)
                session.commit()


def test_create_cable_with_long_designation():
    with pytest.raises(ValueError):
        create_cable("A" * 201)




def test_prevent_multiple_active_cables():
    create_tables()

    employer = EmployerDB(name="Test Employer")

    with SessionLocal() as session:
        session.add(employer)
        session.commit()
        session.refresh(employer)
        employer_id = employer.id

    operator_id = None
    line_id = None
    cable1_id = None
    cable2_id = None
    assignment_id = None

    try:
        operator_id = create_operator(
            employer_id=employer_id,
            name="Test Operator",
            operator_type="company",
        )

        line_id = create_line(
            operator_id=operator_id,
            name="Test Line",
        )

        cable1_id = create_cable("Cable 01")
        cable2_id = create_cable("Cable 02")

        assignment_id = assign_cable_to_line(
            line_id=line_id,
            cable_id=cable1_id,
        )

        with pytest.raises(
            ValueError,
            match="already has an active cable",
        ):
            assign_cable_to_line(
                line_id=line_id,
                cable_id=cable2_id,
            )

    finally:
        with SessionLocal() as session:
            if assignment_id:
                assignment = session.get(
                    LineCableAssignmentDB, assignment_id
                )
                if assignment:
                    session.delete(assignment)

            for cable_id in (cable1_id, cable2_id):
                if cable_id:
                    cable = session.get(CableDB, cable_id)
                    if cable:
                        session.delete(cable)

            if line_id:
                line = session.get(CablewayLineDB, line_id)
                if line:
                    session.delete(line)

            if operator_id:
                operator = session.get(OperatorDB, operator_id)
                if operator:
                    session.delete(operator)

            employer = session.get(EmployerDB, employer_id)
            if employer:
                session.delete(employer)

            session.commit()





def test_replace_cable_and_preserve_history():
    create_tables()

    employer = EmployerDB(name="Test Employer")

    with SessionLocal() as session:
        session.add(employer)
        session.commit()
        session.refresh(employer)
        employer_id = employer.id

    operator_id = None
    line_id = None
    cable1_id = None
    cable2_id = None
    assignment1_id = None

    try:
        operator_id = create_operator(
            employer_id=employer_id,
            name="Test Operator",
            operator_type="company",
        )

        line_id = create_line(
            operator_id=operator_id,
            name="Test Line",
        )

        cable1_id = create_cable("Cable 01")
        cable2_id = create_cable("Cable 02")

        assignment1_id = assign_cable_to_line(
            line_id=line_id,
            cable_id=cable1_id,
            installed_at=date(2026, 1, 1),
        )

        assignment2_id = replace_cable(
            line_id=line_id,
            new_cable_id=cable2_id,
            replacement_date=date(2026, 6, 1),
            replacement_reason="Scheduled replacement",
        )

        with SessionLocal() as session:
            old_assignment = session.get(
                LineCableAssignmentDB,
                assignment1_id,
            )

            new_assignment = session.get(
                LineCableAssignmentDB,
                assignment2_id,
            )

            assert old_assignment.removed_at == date(2026, 6, 1)

            assert new_assignment.cable_id == cable2_id
            assert new_assignment.installed_at == date(2026, 6, 1)
            assert new_assignment.removed_at is None
            assert new_assignment.replacement_reason == "Scheduled replacement"

            active_assignments = session.query(
                LineCableAssignmentDB
            ).filter(
                LineCableAssignmentDB.line_id == line_id,
                LineCableAssignmentDB.removed_at.is_(None),
            ).all()

            assert len(active_assignments) == 1
            assert active_assignments[0].cable_id == cable2_id

    finally:
        with SessionLocal() as session:
            for assignment_id in (assignment1_id, locals().get("assignment2_id")):
                if assignment_id:
                    assignment = session.get(
                        LineCableAssignmentDB,
                        assignment_id,
                    )
                    if assignment:
                        session.delete(assignment)

            for cable_id in (cable1_id, cable2_id):
                if cable_id:
                    cable = session.get(CableDB, cable_id)
                    if cable:
                        session.delete(cable)

            if line_id:
                line = session.get(CablewayLineDB, line_id)
                if line:
                    session.delete(line)

            if operator_id:
                operator = session.get(OperatorDB, operator_id)
                if operator:
                    session.delete(operator)

            employer = session.get(EmployerDB, employer_id)
            if employer:
                session.delete(employer)

            session.commit()






def test_create_and_retrieve_inspections():
    create_tables()

    cable_id = create_cable("Inspection Test Cable")
    inspection_ids = []

    try:
        first_inspection_id = create_inspection(
            cable_id=cable_id,
            inspection_date=date(2026, 1, 10),
        )

        second_inspection_id = create_inspection(
            cable_id=cable_id,
            inspection_date=date(2026, 6, 15),
        )

        inspection_ids.extend([
            first_inspection_id,
            second_inspection_id,
        ])

        inspection = get_inspection(second_inspection_id)

        assert inspection is not None
        assert inspection.cable_id == cable_id
        assert inspection.inspection_date == date(2026, 6, 15)

        inspections = get_inspections_by_cable(cable_id)

        assert len(inspections) == 2
        assert inspections[0].id == second_inspection_id
        assert inspections[1].id == first_inspection_id

    finally:
        with SessionLocal() as session:
            for inspection_id in inspection_ids:
                inspection = session.get(
                    InspectionDB,
                    inspection_id,
                )
                if inspection:
                    session.delete(inspection)

            cable = session.get(CableDB, cable_id)
            if cable:
                session.delete(cable)

            session.commit()


def test_create_inspection_with_invalid_cable():
    with pytest.raises(
        ValueError,
        match="Cable does not exist",
    ):
        create_inspection(
            cable_id="non-existent-cable",
            inspection_date=date(2026, 1, 1),
        )


def test_create_inspection_with_invalid_date():
    cable_id = create_cable("Date Test Cable")

    try:
        with pytest.raises(
            ValueError,
            match="Invalid inspection date",
        ):
            create_inspection(
                cable_id=cable_id,
                inspection_date="2026-01-01",
            )

    finally:
        with SessionLocal() as session:
            cable = session.get(CableDB, cable_id)
            if cable:
                session.delete(cable)
                session.commit()




def test_create_and_retrieve_inspection_files():
    create_tables()

    cable_id = create_cable("File Test Cable")
    inspection_id = create_inspection(cable_id)
    file_ids = []

    try:
        first_file_id = create_inspection_file(
            inspection_id=inspection_id,
            original_filename="inspection_01.csv",
            storage_path="data/inspections/inspection_01.csv",
        )

        second_file_id = create_inspection_file(
            inspection_id=inspection_id,
            original_filename="inspection_02.csv",
        )

        file_ids.extend([first_file_id, second_file_id])

        inspection_file = get_inspection_file(first_file_id)

        assert inspection_file is not None
        assert inspection_file.original_filename == "inspection_01.csv"
        assert inspection_file.storage_path == (
            "data/inspections/inspection_01.csv"
        )

        files = get_files_by_inspection(inspection_id)

        assert len(files) == 2
        assert files[0].original_filename == "inspection_01.csv"
        assert files[1].original_filename == "inspection_02.csv"

    finally:
        with SessionLocal() as session:
            for file_id in file_ids:
                inspection_file = session.get(
                    InspectionFileDB, file_id
                )
                if inspection_file:
                    session.delete(inspection_file)

            inspection = session.get(InspectionDB, inspection_id)
            if inspection:
                session.delete(inspection)

            cable = session.get(CableDB, cable_id)
            if cable:
                session.delete(cable)

            session.commit()


def test_create_file_with_invalid_inspection():
    with pytest.raises(
        ValueError,
        match="Inspection does not exist",
    ):
        create_inspection_file(
            inspection_id="non-existent-inspection",
            original_filename="test.csv",
        )


def test_create_file_with_empty_filename():
    cable_id = create_cable("Filename Test Cable")
    inspection_id = create_inspection(cable_id)

    try:
        with pytest.raises(
            ValueError,
            match="Original filename is required",
        ):
            create_inspection_file(
                inspection_id=inspection_id,
                original_filename="   ",
            )

    finally:
        with SessionLocal() as session:
            inspection = session.get(InspectionDB, inspection_id)
            if inspection:
                session.delete(inspection)

            cable = session.get(CableDB, cable_id)
            if cable:
                session.delete(cable)

            session.commit()





def test_upload_inspection_file():
    create_tables()

    cable_id = create_cable("Upload Test Cable")
    inspection_id = create_inspection(cable_id)

    file_id = None
    storage_path = None

    file_content = b"sample,signal\n1,10\n2,20\n"
    uploaded_file = BytesIO(file_content)
    uploaded_file.name = "test_inspection.csv"

    try:
        file_id = upload_inspection_file(
            inspection_id=inspection_id,
            file_obj=uploaded_file,
        )

        inspection_file = get_inspection_file(file_id)

        assert inspection_file is not None
        assert inspection_file.original_filename == "test_inspection.csv"
        assert inspection_file.storage_path is not None

        storage_path = inspection_file.storage_path

        with open(
            storage_path.replace("/", "\\"),
            "rb",
        ) as stored_file:
            assert stored_file.read() == file_content

    finally:
        if storage_path is not None:
            delete_file(storage_path)

        with SessionLocal() as session:
            if file_id is not None:
                inspection_file = session.get(
                    InspectionFileDB,
                    file_id,
                )
                if inspection_file is not None:
                    session.delete(inspection_file)

            inspection = session.get(InspectionDB, inspection_id)
            if inspection is not None:
                session.delete(inspection)

            cable = session.get(CableDB, cable_id)
            if cable is not None:
                session.delete(cable)

            session.commit()




def test_upload_file_cleanup_on_database_failure(monkeypatch):
    create_tables()

    cable_id = create_cable("Upload Failure Test Cable")
    inspection_id = create_inspection(cable_id)

    inspection_dir = STORAGE_DIR / inspection_id

    uploaded_file = BytesIO(b"test signal data")
    uploaded_file.name = "failed_upload.csv"

    def simulate_database_failure(**kwargs):
        raise RuntimeError("Simulated database failure")

    monkeypatch.setattr(
        inspection_file_service,
        "create_inspection_file",
        simulate_database_failure,
    )

    try:
        with pytest.raises(
            RuntimeError,
            match="Simulated database failure",
        ):
            upload_inspection_file(
                inspection_id=inspection_id,
                file_obj=uploaded_file,
            )

        assert inspection_dir.exists()
        assert list(inspection_dir.iterdir()) == []

    finally:
        if inspection_dir.exists():
            for stored_file in inspection_dir.iterdir():
                stored_file.unlink()
            inspection_dir.rmdir()

        with SessionLocal() as session:
            inspection = session.get(InspectionDB, inspection_id)
            if inspection is not None:
                session.delete(inspection)

            cable = session.get(CableDB, cable_id)
            if cable is not None:
                session.delete(cable)

            session.commit()



def open_inspection_file(file_id: str):
    """
    Retrieve and open an inspection file using its database ID.
    """

    inspection_file = get_inspection_file(file_id)

    if inspection_file is None:
        raise ValueError("Inspection file does not exist.")

    if not inspection_file.storage_path:
        raise ValueError("Inspection file has no storage path.")

    return open_file(inspection_file.storage_path)




def test_open_uploaded_inspection_file():
    create_tables()

    cable_id = create_cable("Open File Test Cable")
    inspection_id = create_inspection(cable_id)

    file_id = None
    storage_path = None

    file_content = b"sample,signal\n1,15\n2,25\n"

    uploaded_file = BytesIO(file_content)
    uploaded_file.name = "open_test.csv"

    try:
        file_id = upload_inspection_file(
            inspection_id=inspection_id,
            file_obj=uploaded_file,
        )

        inspection_file = get_inspection_file(file_id)
        storage_path = inspection_file.storage_path

        with open_inspection_file(file_id) as stored_file:
            retrieved_content = stored_file.read()

        assert retrieved_content == file_content

    finally:
        if storage_path is not None:
            delete_file(storage_path)

        with SessionLocal() as session:
            if file_id is not None:
                inspection_file = session.get(
                    InspectionFileDB,
                    file_id,
                )
                if inspection_file is not None:
                    session.delete(inspection_file)

            inspection = session.get(InspectionDB, inspection_id)
            if inspection is not None:
                session.delete(inspection)

            cable = session.get(CableDB, cable_id)
            if cable is not None:
                session.delete(cable)

            session.commit()


def test_create_analysis_result():
    create_tables()

    cable_id = create_cable("Analysis test cable")
    inspection_id = create_inspection(cable_id)

    try:
        result_id = create_analysis_result(
            inspection_id=inspection_id,
            max_lma=12.5,
            cable_status="Acceptable",
            details={"algorithm": "test", "defects": 2},
        )

        result = get_analysis_result(result_id)

        assert result is not None
        assert result.inspection_id == inspection_id
        assert result.max_lma == 12.5
        assert result.cable_status == "Acceptable"
        assert result.details == {"algorithm": "test", "defects": 2}

    finally:
        with SessionLocal() as session:
            result = get_analysis_result(result_id)
            if result is not None:
                db_result = session.get(AnalysisResultDB, result_id)
                session.delete(db_result)

            db_inspection = session.get(InspectionDB, inspection_id)
            if db_inspection is not None:
                session.delete(db_inspection)

            db_cable = session.get(CableDB, cable_id)
            if db_cable is not None:
                session.delete(db_cable)

            session.commit()


def test_get_analysis_results_by_inspection():
    create_tables()

    cable_id = create_cable("Multiple analysis test cable")
    inspection_id = create_inspection(cable_id)

    try:
        first_id = create_analysis_result(
            inspection_id=inspection_id,
            max_lma=10.0,
        )

        second_id = create_analysis_result(
            inspection_id=inspection_id,
            max_lma=15.0,
        )

        results = get_analysis_results_by_inspection(inspection_id)

        result_ids = {result.id for result in results}

        assert first_id in result_ids
        assert second_id in result_ids
        assert len(results) == 2

    finally:
        with SessionLocal() as session:
            for result in get_analysis_results_by_inspection(inspection_id):
                db_result = session.get(AnalysisResultDB, result.id)
                session.delete(db_result)

            db_inspection = session.get(InspectionDB, inspection_id)
            if db_inspection is not None:
                session.delete(db_inspection)

            db_cable = session.get(CableDB, cable_id)
            if db_cable is not None:
                session.delete(db_cable)

            session.commit()


@pytest.mark.parametrize(
    "invalid_lma",
    [-1, float("nan"), float("inf"), "invalid", True],
)
def test_create_analysis_result_rejects_invalid_lma(invalid_lma):
    create_tables()

    cable_id = create_cable("Invalid LMA test cable")
    inspection_id = create_inspection(cable_id)

    try:
        with pytest.raises(ValueError):
            create_analysis_result(
                inspection_id=inspection_id,
                max_lma=invalid_lma,
            )

    finally:
        with SessionLocal() as session:
            db_inspection = session.get(InspectionDB, inspection_id)
            if db_inspection is not None:
                session.delete(db_inspection)

            db_cable = session.get(CableDB, cable_id)
            if db_cable is not None:
                session.delete(db_cable)

            session.commit()


def test_create_analysis_result_rejects_non_dict_details():
    create_tables()

    cable_id = create_cable("Invalid details test cable")
    inspection_id = create_inspection(cable_id)

    try:
        with pytest.raises(ValueError):
            create_analysis_result(
                inspection_id=inspection_id,
                details=["invalid"],
            )

    finally:
        with SessionLocal() as session:
            db_inspection = session.get(InspectionDB, inspection_id)
            if db_inspection is not None:
                session.delete(db_inspection)

            db_cable = session.get(CableDB, cable_id)
            if db_cable is not None:
                session.delete(db_cable)

            session.commit()





def test_delete_analysis_result():
    create_tables()

    cable_id = create_cable("Delete analysis test cable")
    inspection_id = create_inspection(cable_id)

    result_id = None

    try:
        result_id = create_analysis_result(
            inspection_id=inspection_id,
            max_lma=12.5,
            cable_status="Acceptable",
        )

        delete_analysis_result(result_id)

        assert get_analysis_result(result_id) is None

    finally:
        with SessionLocal() as session:
            if result_id is not None:
                db_result = session.get(AnalysisResultDB, result_id)
                if db_result is not None:
                    session.delete(db_result)

            db_inspection = session.get(InspectionDB, inspection_id)
            if db_inspection is not None:
                session.delete(db_inspection)

            db_cable = session.get(CableDB, cable_id)
            if db_cable is not None:
                session.delete(db_cable)

            session.commit()


def test_delete_nonexistent_analysis_result():
    with pytest.raises(ValueError, match="Analysis result does not exist."):
        delete_analysis_result("nonexistent-analysis-id")




def test_create_employer():
    create_tables()

    employer_id = None

    try:
        employer_id = create_employer("Test Employer")

        employer = get_employer(employer_id)

        assert employer is not None
        assert employer.id == employer_id
        assert employer.name == "Test Employer"

    finally:
        if employer_id is not None:
            with SessionLocal() as session:
                employer = session.get(EmployerDB, employer_id)
                if employer is not None:
                    session.delete(employer)
                    session.commit()


def test_create_employer_trims_name():
    employer_id = None

    try:
        employer_id = create_employer("  Test Employer  ")

        employer = get_employer(employer_id)

        assert employer.name == "Test Employer"

    finally:
        if employer_id is not None:
            with SessionLocal() as session:
                employer = session.get(EmployerDB, employer_id)
                if employer is not None:
                    session.delete(employer)
                    session.commit()


def test_create_employer_rejects_invalid_name():
    with pytest.raises(ValueError):
        create_employer("   ")

    with pytest.raises(ValueError):
        create_employer("A" * 201)


def test_get_all_employers():
    create_tables()

    first_id = None
    second_id = None

    try:
        first_id = create_employer("Employer B")
        second_id = create_employer("Employer A")

        employers = get_all_employers()

        employer_names = [employer.name for employer in employers]

        assert "Employer A" in employer_names
        assert "Employer B" in employer_names
        assert employer_names.index("Employer A") < employer_names.index("Employer B")

    finally:
        with SessionLocal() as session:
            for employer_id in (first_id, second_id):
                if employer_id is not None:
                    employer = session.get(EmployerDB, employer_id)
                    if employer is not None:
                        session.delete(employer)

            session.commit()
