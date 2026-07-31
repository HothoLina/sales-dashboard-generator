import shutil
import time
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
from app.services.metadata_service import (
    generate_report_metadata,
    generate_dataset_summary,
)
from app.services.insights_service import generate_executive_insights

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
        start_time = time.perf_counter()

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

        insights = generate_executive_insights(
            kpi_report,
            cleaning_report,
            quality_report,
        )

        # We'll make this user-configurable in a future version;
        # monthly is the best default for executive reporting.
        trend_period = "monthly"

        # Single call generates every chart (product, customer, pie)
        # and hands back their paths — see generate_visualization_report.
        charts = generate_visualization_report(
            cleaned_dataframe,
            settings.CHARTS_DIR,
            trend_period=trend_period,
        )

        # Metadata is generated here (after the actual data-processing
        # work is done) so "processing_time" reflects validation +
        # loading + cleaning + KPIs + quality + charts — the real work —
        # rather than including the HTML/PDF rendering that follows.
        metadata = generate_report_metadata(
            cleaned_dataframe,
            worksheet,
        )
        elapsed_seconds = time.perf_counter() - start_time
        metadata["processing_time"] = f"{elapsed_seconds:.2f} seconds"

        dataset_summary = generate_dataset_summary(
            metadata,
            quality_report,
        )

        report_output_path = settings.REPORTS_DIR / "dashboard_report.html"

        report_path = generate_dashboard_report(
            cleaning_report=cleaning_report,
            kpi_report=kpi_report,
            quality_report=quality_report,
            charts=charts,
            output_path=report_output_path,
            metadata=metadata,
            trend_period=trend_period.capitalize(),
            insights=insights,
            dataset_summary=dataset_summary,
        )

        pdf_output_path = settings.REPORTS_DIR / "sales_dashboard_report.pdf"

        pdf_path = generate_pdf_report(
            cleaning_report,
            kpi_report,
            quality_report,
            charts,
            pdf_output_path,
            metadata=metadata,
            insights=insights,
            dataset_summary=dataset_summary,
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
        "metadata": metadata,
        "executive_insights": insights,
        "charts": charts,
        "report": str(report_path),
        "pdf_report": str(pdf_path),
    }