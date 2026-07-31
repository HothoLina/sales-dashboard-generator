from datetime import datetime

import pandas as pd

DASHBOARD_VERSION = "v1.0"
DASHBOARD_NAME = "Sales Dashboard Generator"

# Matches the four grade bands defined in quality_service.py
# (Excellent >=95, Good >=85, Fair >=70, Poor <70).
QUALITY_GRADE_EMOJI = {
    "Excellent": "🟢",
    "Good": "🔵",
    "Fair": "🟠",
    "Poor": "🔴",
}


def _detect_report_period(dataframe: pd.DataFrame) -> str:
    """
    Determine the reporting month from the "Date" column, if present.

    Supports Excel serial dates (days since 1899-12-30) as well as
    dates that have already been parsed to real datetimes upstream.
    """

    if "Date" not in dataframe.columns:
        return "Unknown Period"

    date_column = dataframe["Date"]

    if pd.api.types.is_datetime64_any_dtype(date_column):
        dates = date_column
    else:
        dates = pd.to_datetime(
            date_column,
            unit="D",
            origin="1899-12-30",
            errors="coerce",
        )

    dates = dates.dropna()

    if dates.empty:
        return "Unknown Period"

    newest_date = dates.max()

    return newest_date.strftime("%B %Y")


def _generate_report_id(now: datetime) -> str:
    """
    Timestamp-based report identifier, e.g. "RPT-20260731-215306".
    Good enough for version tracking without needing a database counter.
    """
    return f"RPT-{now.strftime('%Y%m%d-%H%M%S')}"


def generate_report_metadata(
    dataframe: pd.DataFrame,
    worksheet: str,
) -> dict:
    """
    Generate all report metadata in one place, so the HTML dashboard and
    the PDF report always agree with each other instead of each computing
    (and potentially drifting from) their own timestamps/labels.

    Returns:
        {
            "company_name": str,
            "report_period": str,
            "generated_at": str,     e.g. "30 July 2026"
            "generated_time": str,   e.g. "09:35 PM"
            "worksheet": str,
            "rows": int,
            "columns": int,
            "version": str,
            "dashboard_name": str,
            "report_id": str,        e.g. "RPT-20260731-215306"
        }
    """

    now = datetime.now()

    return {
        # Placeholder for now — later this can come from the Excel file
        # itself, a config value, a database lookup, or user input.
        "company_name": "Unknown Company",
        "report_period": _detect_report_period(dataframe),
        "generated_at": now.strftime("%d %B %Y"),
        "generated_time": now.strftime("%I:%M %p"),
        "worksheet": worksheet,
        "rows": len(dataframe),
        "columns": len(dataframe.columns),
        "version": DASHBOARD_VERSION,
        "dashboard_name": DASHBOARD_NAME,
        "report_id": _generate_report_id(now),
    }


def generate_dataset_summary(
    metadata: dict,
    quality_report: dict,
) -> str:
    """
    A short, dynamically-generated cover-page sentence describing what
    the report covers, e.g.:

        This report analyzes 299 cleaned sales records from the
        "Sheet1" worksheet covering the period July 2026. Data quality
        was rated Good with an overall score of 94%.
    """

    return (
        f"This report analyzes {metadata['rows']:,} cleaned sales records "
        f"from the \"{metadata['worksheet']}\" worksheet covering the "
        f"period {metadata['report_period']}. Data quality was rated "
        f"{quality_report['grade']} with an overall score of "
        f"{quality_report['overall_score']}%."
    )