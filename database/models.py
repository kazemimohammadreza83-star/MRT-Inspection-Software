
from uuid import uuid4

from sqlalchemy import (
    String,
    Float,
    Date,
    ForeignKey,
    JSON,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from sqlalchemy import Index, text

from sqlalchemy import (
    String,
    Float,
    Date,
    ForeignKey,
    JSON,
    Boolean,
)


def generate_id() -> str:
    return str(uuid4())


class Base(DeclarativeBase):
    pass


class EmployerDB(Base):
    __tablename__ = "employers"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_id
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)


class OperatorDB(Base):
    __tablename__ = "operators"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_id
    )
    employer_id: Mapped[str] = mapped_column(
        ForeignKey("employers.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)

    operator_type: Mapped[str] = mapped_column(String(50),nullable=False,)

    contact_person: Mapped[str | None] = mapped_column(String(200))
    phone: Mapped[str | None] = mapped_column(String(50))
    address: Mapped[str | None] = mapped_column(String(500))

    photo_path: Mapped[str | None] = mapped_column(String(500))


class CablewayLineDB(Base):
    __tablename__ = "cableway_lines"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_id
    )
    operator_id: Mapped[str] = mapped_column(
        ForeignKey("operators.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)


class CableDB(Base):
    __tablename__ = "cables"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_id
    )
    designation: Mapped[str | None] = mapped_column(String(200))


class LineCableAssignmentDB(Base):
    __tablename__ = "line_cable_assignments"

    __table_args__ = (
        Index(
            "uq_line_cable_assignments_active_line",
            "line_id",
            unique=True,
            sqlite_where=text("removed_at IS NULL"),
            postgresql_where=text("removed_at IS NULL"),
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_id
    )
    line_id: Mapped[str] = mapped_column(
        ForeignKey("cableway_lines.id"), nullable=False
    )
    cable_id: Mapped[str] = mapped_column(
        ForeignKey("cables.id"), nullable=False
    )
    installed_at: Mapped[Date | None] = mapped_column(Date)
    removed_at: Mapped[Date | None] = mapped_column(Date)
    replacement_reason: Mapped[str | None] = mapped_column(String(500))


class InspectionDB(Base):
    __tablename__ = "inspections"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_id
    )
    cable_id: Mapped[str] = mapped_column(
        ForeignKey("cables.id"), nullable=False
    )
    inspection_date: Mapped[Date | None] = mapped_column(Date)


class InspectionFileDB(Base):
    __tablename__ = "inspection_files"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_id
    )
    inspection_id: Mapped[str] = mapped_column(
        ForeignKey("inspections.id"), nullable=False
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_path: Mapped[str | None] = mapped_column(String(1000))


class AnalysisResultDB(Base):
    __tablename__ = "analysis_results"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_id
    )
    inspection_id: Mapped[str] = mapped_column(
        ForeignKey("inspections.id"), nullable=False
    )
    max_lma: Mapped[float | None] = mapped_column(Float)
    cable_status: Mapped[str | None] = mapped_column(String(100))
    details: Mapped[dict] = mapped_column(JSON, default=dict)




class OperatorPermissionDB(Base):
    __tablename__ = "operator_permissions"

    operator_id: Mapped[str] = mapped_column(
        ForeignKey("operators.id"),
        primary_key=True,
    )

    view_line_information: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )

    view_cable_information: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )

    view_inspection_history: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )

    view_analysis_results: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )

    view_analysis_charts: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )

    view_trends: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )

    view_pdf_reports: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )
