from pathlib import Path
import shutil
from fastapi import UploadFile

from app.config.settings import settings


ALLOWED_EXTENSIONS = {".xlsx", ".xls"}


def save_uploaded_file(file: UploadFile) -> Path:
    """
    Validate and save an uploaded Excel file.
    """

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Only Excel (.xlsx, .xls) files are supported."
        )

    settings.RAW_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    destination = settings.RAW_DATA_DIR / file.filename

    with destination.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return destination