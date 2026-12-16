
import math

from sqlalchemy import select

from database.connection import SessionLocal
from database.models import InspectionDB, AnalysisResultDB


def create_analysis_result(
    inspection_id: str,
    max_lma: float | None = None,
    cable_status: str | None = None,
    details: dict | None = None,
) -> str:
    """
    Create and save an analysis result for an inspection.
    """

    if max_lma is not None:
        if isinstance(max_lma, bool) or not isinstance(max_lma, (int, float)):
            raise ValueError("Maximum LMA must be a number.")

        max_lma = float(max_lma)

        if not math.isfinite(max_lma) or max_lma < 0:
            raise ValueError("Maximum LMA must be a finite non-negative number.")

    if cable_status is not None:
        if not isinstance(cable_status, str):
            raise ValueError("Cable status must be a string.")

        cable_status = cable_status.strip()

        if not cable_status:
            cable_status = None
        elif len(cable_status) > 100:
            raise ValueError("Cable status cannot exceed 100 characters.")

    if details is None:
        details = {}
    elif not isinstance(details, dict):
        raise ValueError("Analysis details must be a dictionary.")

    with SessionLocal() as session:
        inspection = session.get(InspectionDB, inspection_id)

        if inspection is None:
            raise ValueError("Inspection does not exist.")

        analysis_result = AnalysisResultDB(
            inspection_id=inspection_id,
            max_lma=max_lma,
            cable_status=cable_status,
            details=details.copy(),
        )

        session.add(analysis_result)
        session.commit()
        session.refresh(analysis_result)

        return analysis_result.id


def get_analysis_result(result_id: str) -> AnalysisResultDB | None:
    """
    Retrieve an analysis result by its ID.
    """

    with SessionLocal() as session:
        return session.get(AnalysisResultDB, result_id)


def get_analysis_results_by_inspection(
    inspection_id: str,
) -> list[AnalysisResultDB]:
    """
    Retrieve all analysis results associated with an inspection.
    """

    with SessionLocal() as session:
        statement = (
            select(AnalysisResultDB)
            .where(AnalysisResultDB.inspection_id == inspection_id)
            .order_by(AnalysisResultDB.id)
        )

        return list(session.scalars(statement).all())


def delete_analysis_result(result_id: str) -> None:
    """
    Delete a single analysis result by its ID.
    """

    with SessionLocal.begin() as session:
        analysis_result = session.get(AnalysisResultDB, result_id)

        if analysis_result is None:
            raise ValueError("Analysis result does not exist.")

        session.delete(analysis_result)




def get_analysis_results_by_line(line_id: str) -> list[tuple]:
    """
    Retrieve all analysis results for a cableway line,
    including results from previously installed cables.
    """
    from database.models import (
        CableDB,
        LineCableAssignmentDB,
    )

    with SessionLocal() as session:
        statement = (
            select(
                InspectionDB,
                AnalysisResultDB,
                CableDB,
            )
            .join(
                AnalysisResultDB,
                AnalysisResultDB.inspection_id == InspectionDB.id,
            )
            .join(
                CableDB,
                CableDB.id == InspectionDB.cable_id,
            )
            .join(
                LineCableAssignmentDB,
                LineCableAssignmentDB.cable_id == CableDB.id,
            )
            .where(
                LineCableAssignmentDB.line_id == line_id
            )
            .order_by(
                InspectionDB.inspection_date.desc(),
                AnalysisResultDB.id,
            )
        )

        rows = session.execute(statement).all()

        # Avoid duplicate results if a cable was assigned to the same line more than once.
        unique_results = {}
        for inspection, analysis_result, cable in rows:
            unique_results[analysis_result.id] = (
                inspection,
                analysis_result,
                cable,
            )

        return list(unique_results.values())
