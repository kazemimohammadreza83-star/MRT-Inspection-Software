
from pathlib import Path
from uuid import UUID, uuid4
import os


PROJECT_ROOT = Path(__file__).resolve().parent.parent
STORAGE_DIR = PROJECT_ROOT / "data" / "inspection_files"


def save_file(
    file_obj,
    inspection_id: str,
) -> tuple[str, str]:
    """
    Save an uploaded binary file without modifying its content.

    Return the original filename and relative storage path.
    """

    if not hasattr(file_obj, "name") or not hasattr(file_obj, "read"):
        raise ValueError("Invalid file object.")

    original_filename = file_obj.name

    if not isinstance(original_filename, str) or not original_filename.strip():
        raise ValueError("Filename is required.")

    original_filename = original_filename.replace("\\", "/")
    original_filename = Path(original_filename).name.strip()

    if not original_filename or len(original_filename) > 255:
        raise ValueError("Invalid filename.")

    # Validate the inspection ID.
    try:
        inspection_id = str(UUID(inspection_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Invalid inspection ID.")

    storage_root = STORAGE_DIR.resolve()
    inspection_dir = (STORAGE_DIR / inspection_id).resolve()

    # Prevent directory traversal.
    if not inspection_dir.is_relative_to(storage_root):
        raise ValueError("Invalid storage location.")

    inspection_dir.mkdir(parents=True, exist_ok=True)

    file_extension = Path(original_filename).suffix
    stored_filename = f"{uuid4().hex}{file_extension}"

    file_path = inspection_dir / stored_filename

    try:
        file_obj.seek(0)

        with file_path.open("wb") as destination:
            while True:
                chunk = file_obj.read(1024 * 1024)

                if not chunk:
                    break

                destination.write(chunk)

    except Exception:
        if file_path.exists():
            file_path.unlink()
        raise

    relative_path = file_path.relative_to(PROJECT_ROOT)

    return original_filename, relative_path.as_posix()


def delete_file(storage_path: str) -> None:
    """
    Delete a stored file using its relative project path.
    """

    if not isinstance(storage_path, str) or not storage_path.strip():
        raise ValueError("Invalid storage path.")

    file_path = (PROJECT_ROOT / storage_path).resolve()
    storage_root = STORAGE_DIR.resolve()

    # Prevent deletion outside the storage directory.
    if not file_path.is_relative_to(storage_root):
        raise ValueError("Invalid storage location.")

    if file_path.exists() and file_path.is_file():
        file_path.unlink()



def open_file(storage_path: str):
    """
    Open a stored file in binary read mode.

    Return a file object that can be used to read its content.
    """

    if not isinstance(storage_path, str) or not storage_path.strip():
        raise ValueError("Invalid storage path.")

    file_path = (PROJECT_ROOT / storage_path).resolve()
    storage_root = STORAGE_DIR.resolve()

    # Prevent access outside the storage directory.
    if not file_path.is_relative_to(storage_root):
        raise ValueError("Invalid storage location.")

    if not file_path.exists() or not file_path.is_file():
        raise FileNotFoundError("Stored file does not exist.")

    return file_path.open("rb")



def stage_file_deletion(storage_path: str) -> str:
    """
    Temporarily move a file to the storage trash directory.

    Return the temporary relative path.
    """

    if not isinstance(storage_path, str) or not storage_path.strip():
        raise ValueError("Invalid storage path.")

    file_path = (PROJECT_ROOT / storage_path).resolve()
    storage_root = STORAGE_DIR.resolve()

    if not file_path.is_relative_to(storage_root):
        raise ValueError("Invalid storage location.")

    if not file_path.exists() or not file_path.is_file():
        raise FileNotFoundError("Stored file does not exist.")

    trash_dir = STORAGE_DIR / ".trash"
    trash_dir.mkdir(parents=True, exist_ok=True)

    staged_filename = f"{uuid4().hex}{file_path.suffix}"
    staged_path = (trash_dir / staged_filename).resolve()

    os.replace(file_path, staged_path)

    return staged_path.relative_to(PROJECT_ROOT).as_posix()


def restore_staged_file(
    staged_path: str,
    original_path: str,
) -> None:
    """
    Restore a temporarily moved file to its original location.
    """

    staged_file = (PROJECT_ROOT / staged_path).resolve()
    original_file = (PROJECT_ROOT / original_path).resolve()
    storage_root = STORAGE_DIR.resolve()

    if not staged_file.is_relative_to(storage_root):
        raise ValueError("Invalid staged file location.")

    if not original_file.is_relative_to(storage_root):
        raise ValueError("Invalid original file location.")

    if not staged_file.exists() or not staged_file.is_file():
        raise FileNotFoundError("Staged file does not exist.")

    if original_file.exists():
        raise FileExistsError("Original file already exists.")

    original_file.parent.mkdir(parents=True, exist_ok=True)

    os.replace(staged_file, original_file)
