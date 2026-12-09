
import logging
from pathlib import Path

from app.config import settings


log = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
    ".md",
}


# --------------------------------------------------
# 1. Initialize storage directory
# --------------------------------------------------

def storage_root() -> Path:
    root = Path(
        settings().local_upload_directory
    ).resolve()

    root.mkdir(parents=True, exist_ok=True)

    return root


# --------------------------------------------------
# 2. Resolve safe file path
# --------------------------------------------------

def resolve_path(key: str) -> Path:
    root = storage_root()
    path = (root / key).resolve()

    if path == root or not path.is_relative_to(root):
        raise ValueError("Invalid storage path.")

    return path


# --------------------------------------------------
# 3. Validate uploaded document
# --------------------------------------------------

def validate_file(filename: str, content: bytes):
    suffix = Path(filename).suffix.lower()

    if suffix not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Allowed types: PDF, DOCX, TXT, MD"
        )

    if not content:
        raise ValueError("Uploaded file is empty.")

    if len(content) > settings().max_upload_bytes:
        raise ValueError("Upload too large.")

    if suffix == ".pdf":
        if not content.startswith(b"%PDF"):
            raise ValueError("Invalid PDF file.")


# --------------------------------------------------
# 4. Save document
# --------------------------------------------------

def save_file(key: str, content: bytes) -> Path:
    validate_file(key, content)

    path = resolve_path(key)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_bytes(content)

    log.info("Saved document: %s", key)

    return path


# --------------------------------------------------
# 5. Read document
# --------------------------------------------------

def read_file(key: str) -> bytes:
    path = resolve_path(key)

    if not path.is_file():
        raise FileNotFoundError(
            f"Document not found: {key}"
        )

    with path.open("rb") as file:
        content = file.read(
            settings().max_upload_bytes + 1
        )

    validate_file(key, content)

    return content


# --------------------------------------------------
# 6. Delete document
# --------------------------------------------------

def delete_file(key: str):
    path = resolve_path(key)

    if path.is_file():
        path.unlink()

        log.info("Deleted document: %s", key)
