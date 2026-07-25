from pathlib import Path
import shutil

from fastapi import UploadFile

from app.config.settings import settings
from app.services.loader_service import load_excel_data
from app.services.validation_service import validate_excel_file


ALLOWED_EXTENSIONS = {".xlsx", ".xls"}


def save_uploaded_file(file: UploadFile) -> dict[str, object]:
    """
    Save and validate an uploaded Excel workbook and return metadata.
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

    try:
        with destination.open("wb") as buffer:
            shutil.copyfileobj(
                file.file,
                buffer,
            )

        validate_excel_file(destination)

        dataframe, worksheet = load_excel_data(destination)

    except Exception:
        if destination.exists():
            destination.unlink()

        raise

    finally:
        if not file.file.closed:
            file.file.close()

    return {
        "path": destination,
        "worksheet": worksheet,
        "rows": len(dataframe),
        "columns": len(dataframe.columns),
    }



   