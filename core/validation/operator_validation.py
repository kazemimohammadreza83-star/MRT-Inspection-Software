
import re
from enum import Enum


class OperatorType(str, Enum):
    COMPANY = "company"
    PERSON = "person"


def validate_operator_data(
    name: str,
    operator_type: str,
    contact_person: str | None = None,
    phone: str | None = None,
    address: str | None = None,
) -> tuple[str, str, str | None, str | None, str | None]:
    """
    Validate operator information and return normalized values.
    """

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Operator name is required.")

    name = name.strip()

    if len(name) > 200:
        raise ValueError("Operator name cannot exceed 200 characters.")

    if not isinstance(operator_type, str):
        raise ValueError("Invalid operator type.")

    try:
        operator_type = OperatorType(operator_type).value
    except ValueError:
        raise ValueError(
            "Operator type must be either 'company' or 'person'."
        )

    if contact_person is not None:
        contact_person = contact_person.strip()

        if not contact_person:
            contact_person = None
        elif len(contact_person) > 200:
            raise ValueError("Contact person cannot exceed 200 characters.")

    if address is not None:
        address = address.strip()

        if not address:
            address = None
        elif len(address) > 500:
            raise ValueError("Address cannot exceed 500 characters.")

    phone = normalize_iranian_phone(phone)

    return name, operator_type, contact_person, phone, address


def normalize_iranian_phone(phone: str | None) -> str | None:
    """
    Validate and normalize an Iranian phone number.
    Returns the number in domestic format.
    """

    if phone is None or not phone.strip():
        return None

    if len(phone) > 50:
        raise ValueError("Phone number input is too long.")

    # Convert Persian and Arabic digits to English digits.
    digit_map = str.maketrans(
        "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
        "01234567890123456789",
    )

    phone = phone.translate(digit_map).strip()

    # Remove common phone number separators.
    phone = re.sub(r"[\s()-]", "", phone)

    # Keep only digits and an optional leading plus sign.
    if not re.fullmatch(r"\+?\d+", phone):
        raise ValueError("Phone number contains invalid characters.")

    # Convert international Iranian prefix to domestic format.
    if phone.startswith("+98"):
        phone = "0" + phone[3:]
    elif phone.startswith("0098"):
        phone = "0" + phone[4:]

    # Validate Iranian mobile and landline formats.
    if not re.fullmatch(r"09\d{9}|0[1-8]\d{9}", phone):
        raise ValueError(
            "Invalid Iranian phone number. "
            "Use an 11-digit mobile or landline number."
        )

    return phone
