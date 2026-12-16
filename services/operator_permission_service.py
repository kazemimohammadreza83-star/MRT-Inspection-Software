
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import OperatorDB, OperatorPermissionDB


PERMISSION_FIELDS = [
    "view_line_information",
    "view_cable_information",
    "view_inspection_history",
    "view_analysis_results",
    "view_analysis_charts",
    "view_trends",
    "view_pdf_reports",
]


def get_operator_permissions(operator_id: str) -> dict:
    """Retrieve or create default permissions for an operator."""

    with SessionLocal() as session:
        operator = session.get(OperatorDB, operator_id)

        if operator is None:
            raise ValueError("بهره‌بردار موردنظر پیدا نشد.")

        permissions = OperatorPermissionDB(
            operator_id=operator_id,
            view_line_information=True,
            view_cable_information=True,
            view_inspection_history=True,
            view_analysis_results=True,
            view_analysis_charts=True,
            view_trends=True,
            view_pdf_reports=True,
        )

        if permissions is None:
            permissions = OperatorPermissionDB(operator_id=operator_id)
            session.add(permissions)
            session.commit()
            session.refresh(permissions)

        return {
            field: getattr(permissions, field)
            for field in PERMISSION_FIELDS
        }


def update_operator_permissions(
    operator_id: str,
    permissions_data: dict,
) -> bool:
    """Update access permissions for an operator."""

    with SessionLocal() as session:
        operator = session.get(OperatorDB, operator_id)

        if operator is None:
            raise ValueError("بهره‌بردار موردنظر پیدا نشد.")

        permissions = session.get(OperatorPermissionDB, operator_id)

        if permissions is None:
            permissions = OperatorPermissionDB(operator_id=operator_id)
            session.add(permissions)

        for field in PERMISSION_FIELDS:
            if field in permissions_data:
                value = permissions_data[field]

                if not isinstance(value, bool):
                    raise ValueError("مقدار سطح دسترسی باید روشن یا خاموش باشد.")

                setattr(permissions, field, value)

        session.commit()
        return True
