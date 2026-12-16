
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import InspectionDB, InspectionFileDB
from storage.file_storage import save_file, delete_file, open_file


from storage.file_storage import (
    save_file,
    delete_file,
    open_file,
    stage_file_deletion,
    restore_staged_file,
)


def create_inspection_file(
    inspection_id: str,
    original_filename: str,
    storage_path: str | None = None,
) -> str:
    """
    Register a file for an existing inspection.
    Return the new file ID.
    """

    if not isinstance(original_filename, str) or not original_filename.strip():
        raise ValueError("Original filename is required.")

    original_filename = original_filename.strip()

    if len(original_filename) > 255:
        raise ValueError(
            "Filename cannot exceed 255 characters."
        )

    if storage_path is not None:
        storage_path = storage_path.strip()

        if not storage_path:
            storage_path = None
        elif len(storage_path) > 1000:
            raise ValueError(
                "Storage path cannot exceed 1000 characters."
            )

    with SessionLocal() as session:
        inspection = session.get(InspectionDB, inspection_id)

        if inspection is None:
            raise ValueError("Inspection does not exist.")

        inspection_file = InspectionFileDB(
            inspection_id=inspection_id,
            original_filename=original_filename,
            storage_path=storage_path,
        )

        session.add(inspection_file)
        session.commit()
        session.refresh(inspection_file)

        return inspection_file.id


def get_inspection_file(
    file_id: str,
) -> InspectionFileDB | None:
    """
    Retrieve a file record by its ID.
    """

    with SessionLocal() as session:
        return session.get(InspectionFileDB, file_id)


def get_files_by_inspection(
    inspection_id: str,
) -> list[InspectionFileDB]:
    """
    Retrieve all file records belonging to an inspection.
    """

    with SessionLocal() as session:
        statement = (
            select(InspectionFileDB)
            .where(
                InspectionFileDB.inspection_id == inspection_id
            )
            .order_by(InspectionFileDB.original_filename)
        )

        return list(session.scalars(statement).all())



def upload_inspection_file(
    inspection_id: str,
    file_obj,
) -> str:
    """
    Save an inspection file and register its information in the database.

    If database registration fails, delete the stored file.
    """

    original_filename, storage_path = save_file(
        file_obj=file_obj,
        inspection_id=inspection_id,
    )

    try:
        file_id = create_inspection_file(
            inspection_id=inspection_id,
            original_filename=original_filename,
            storage_path=storage_path,
        )

    except Exception:
        delete_file(storage_path)
        raise

    return file_id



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




def delete_inspection_file(file_id: str) -> None:
    """
    Delete an inspection file and its database record.

    Restore the physical file if database deletion fails.
    """

    inspection_file = get_inspection_file(file_id)

    if inspection_file is None:
        raise ValueError("Inspection file does not exist.")

    original_path = inspection_file.storage_path
    staged_path = None

    # Temporarily move the physical file before deleting its record.
    if original_path:
        staged_path = stage_file_deletion(original_path)

    try:
        with SessionLocal.begin() as session:
            db_file = session.get(InspectionFileDB, file_id)

            if db_file is None:
                raise ValueError("Inspection file does not exist.")

            session.delete(db_file)

    except Exception:
        # Restore the physical file if database deletion fails.
        if staged_path is not None:
            restore_staged_file(
                staged_path=staged_path,
                original_path=original_path,
            )
        raise

    # Permanently delete the staged file after database success.
    if staged_path is not None:
        delete_file(staged_path)