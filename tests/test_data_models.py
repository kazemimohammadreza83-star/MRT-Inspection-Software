
from core.data_models import (
    Employer,
    Operator,
    CablewayLine,
    Cable,
    LineCableAssignment,
    Inspection,
    InspectionFile,
    AnalysisResult,
)


def test_data_models():
    # Create an employer and an operator
    employer = Employer(name="Test Employer")

    operator = Operator(
        name="Test Operator",
        employer_id=employer.id,
        operator_type="Company",
    )

    # Create a cableway line and a cable
    line = CablewayLine(
        name="Test Line",
        operator_id=operator.id,
    )

    cable = Cable(designation="Cable-001")

    # Connect the cable to the line
    assignment = LineCableAssignment(
        line_id=line.id,
        cable_id=cable.id,
    )

    # Create an inspection and related records
    inspection = Inspection(cable_id=cable.id)

    inspection_file = InspectionFile(
        inspection_id=inspection.id,
        original_filename="test_inspection.csv",
    )

    result = AnalysisResult(
        inspection_id=inspection.id,
        max_lma=3.5,
        cable_status="Normal",
    )

    # Check relationships
    assert operator.employer_id == employer.id
    assert line.operator_id == operator.id
    assert assignment.line_id == line.id
    assert assignment.cable_id == cable.id
    assert inspection.cable_id == cable.id
    assert inspection_file.inspection_id == inspection.id
    assert result.inspection_id == inspection.id

    # Check unique identifiers
    entities = [
        employer,
        operator,
        line,
        cable,
        assignment,
        inspection,
        inspection_file,
        result,
    ]

    identifiers = [entity.id for entity in entities]

    assert len(identifiers) == len(set(identifiers))

    print("All data model tests passed successfully!")


if __name__ == "__main__":
    test_data_models()
