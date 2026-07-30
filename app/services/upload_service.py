import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.config.settings import settings
from app.services.analytics_service import generate_kpi_report
from app.services.cleaning_service import clean_dataframe
from app.services.loader_service import load_excel_data
from app.services.report_service import generate_dashboard_report
from app.services.validation_service import validate_excel_file
from app.services.visualization_service import (
    generate_visualization_report,
)
from app.services.quality_service import (
    generate_quality_report,
)
from app.services.pdf_report_service import generate_pdf_report

ALLOWED_EXTENSIONS = {".xlsx", ".xls"}


def save_uploaded_file(file: UploadFile) -> dict[str, object]:
    """Save and validate an uploaded Excel workbook and return metadata."""
    filename = file.filename or "upload.xlsx"
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Only Excel (.xlsx, .xls) files are supported.")

    settings.RAW_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )
    settings.CLEANED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    unique_filename = f"{uuid4()}_{filename}"
    destination = settings.RAW_DATA_DIR / unique_filename

    try:
        with destination.open("wb") as buffer:
            shutil.copyfileobj(
                file.file,
                buffer,
            )

        validate_excel_file(destination)
        dataframe, worksheet = load_excel_data(destination)
        cleaned_dataframe, cleaning_report = clean_dataframe(dataframe)
        kpi_report = generate_kpi_report(cleaned_dataframe)
        quality_report = generate_quality_report(
            cleaned_dataframe,
            cleaning_report,
        )

        # Single call generates every chart (product, customer, pie)
        # and hands back their paths — see generate_visualization_report.
        charts = generate_visualization_report(
            cleaned_dataframe,
            settings.CHARTS_DIR,
        )

        report_output_path = settings.REPORTS_DIR / "dashboard_report.html"

        report_path = generate_dashboard_report(
            cleaning_report=cleaning_report,
            kpi_report=kpi_report,
            quality_report=quality_report,
            charts=charts,
            output_path=report_output_path,
            worksheet=worksheet,
        )

        pdf_output_path = settings.REPORTS_DIR / "sales_dashboard_report.pdf"

        pdf_path = generate_pdf_report(
            cleaning_report,
            kpi_report,
            quality_report,
            charts,
            pdf_output_path,
        )

        cleaned_destination = settings.CLEANED_DATA_DIR / unique_filename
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
        "success": True,
        "filename": filename,
        "path": destination,
        "worksheet": worksheet,
        "rows": len(cleaned_dataframe),
        "columns": len(cleaned_dataframe.columns),
        "cleaning_report": cleaning_report,
        "kpi_report": kpi_report,
        "quality_report": quality_report,
        "charts": charts,
        "report": str(report_path),
        "pdf_report": str(pdf_path),
    }