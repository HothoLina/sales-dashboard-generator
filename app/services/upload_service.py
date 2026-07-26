from pathlib import Path
import shutil

from fastapi import UploadFile

from app.config.settings import settings
from app.services.cleaning_service import clean_dataframe
from app.services.loader_service import load_excel_data
from app.services.validation_service import validate_excel_file


ALLOWED_EXTENSIONS = {".xlsx", ".xls"}


def save_uploaded_file(file: UploadFile) -> dict[str, object]:
    """
    Save and validate an uploaded Excel workbook and return metadata.
    """

    filename = file.filename or "upload.xlsx"
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Only Excel (.xlsx, .xls) files are supported."
        )

    settings.RAW_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )
    settings.CLEANED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    destination = settings.RAW_DATA_DIR / filename

    try:
        with destination.open("wb") as buffer:
            shutil.copyfileobj(
                file.file,
                buffer,
            )

        validate_excel_file(destination)

        dataframe, worksheet = load_excel_data(destination)
        cleaned_dataframe, cleaning_report = clean_dataframe(dataframe)

        cleaned_destination = settings.CLEANED_DATA_DIR / destination.name
        cleaned_dataframe.to_excel(
            cleaned_destination,
            index=False,
            engine="openpyxl",
        )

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
        "rows": len(cleaned_dataframe),
        "columns": len(cleaned_dataframe.columns),
        "cleaning_report": cleaning_report,
    }



   