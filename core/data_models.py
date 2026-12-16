
from dataclasses import dataclass, field
from datetime import date
from uuid import uuid4


def generate_id() -> str:
    """Generate a unique identifier for an entity."""
    return str(uuid4())


@dataclass
class Employer:
    name: str
    id: str = field(default_factory=generate_id)


@dataclass
class Operator:
    name: str
    employer_id: str
    operator_type: str | None = None
    contact_person: str | None = None
    phone: str | None = None
    address: str | None = None
    id: str = field(default_factory=generate_id)


@dataclass
class CablewayLine:
    name: str
    operator_id: str
    id: str = field(default_factory=generate_id)


@dataclass
class Cable:
    designation: str | None = None
    id: str = field(default_factory=generate_id)


@dataclass
class LineCableAssignment:
    line_id: str
    cable_id: str
    installed_at: date | None = None
    removed_at: date | None = None
    replacement_reason: str | None = None
    id: str = field(default_factory=generate_id)


@dataclass
class Inspection:
    cable_id: str
    inspection_date: date | None = None
    id: str = field(default_factory=generate_id)


@dataclass
class InspectionFile:
    inspection_id: str
    original_filename: str
    storage_path: str | None = None
    id: str = field(default_factory=generate_id)


@dataclass
class AnalysisResult:
    inspection_id: str
    max_lma: float | None = None
    cable_status: str | None = None
    details: dict = field(default_factory=dict)
    id: str = field(default_factory=generate_id)
