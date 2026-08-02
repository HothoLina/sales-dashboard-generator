from datetime import datetime

import pandas as pd

from app.core.branding import (
    APP_NAME,
    APP_VERSION,
    DEFAULT_COMPANY,
    PRIMARY_COLOR,
    PRIMARY_COLOR_DARK,
    FOOTER_TEXT,
    REPORT_AUTHOR,
    COMPANY_LOGO,
)

# Kept as module-level aliases for backward compatibility with anything
# that still imports DASHBOARD_VERSION/DASHBOARD_NAME from here directly.
DASHBOARD_VERSION = APP_VERSION
DASHBOARD_NAME = APP_NAME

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

    Also the single integration point for branding.py (Phase 6) — the
    only file that imports it. report_service.py and pdf_report_service.py
    never import branding.py directly; they only render whatever this
    dict hands them. That's what makes white-labeling a config-only
    change: edit branding.py, nothing else needs to be touched.

    Returns:
        {
            "company_name": str,
            "report_period": str,
            "generated_at": str,     e.g. "30 July 2026"
            "generated_time": str,   e.g. "09:35 PM"
            "worksheet": str,
            "rows": int,
            "columns": int,
            "version": str,          e.g. "1.0"
            "dashboard_name": str,
            "report_id": str,        e.g. "RPT-20260731-215306"
            "author": str | None,
            "footer_text": str,
            "primary_color": str,
            "primary_color_dark": str,
            "company_logo": str,    reserved, not yet rendered
        }
    """

    now = datetime.now()

    return {
        # Company defaults to branding.py's DEFAULT_COMPANY; later this
        # can come from the Excel file itself, a database lookup, or
        # user input at upload time.
        "company_name": DEFAULT_COMPANY,
        "report_period": _detect_report_period(dataframe),
        "generated_at": now.strftime("%d %B %Y"),
        "generated_time": now.strftime("%I:%M %p"),
        "worksheet": worksheet,
        "rows": len(dataframe),
        "columns": len(dataframe.columns),
        "version": APP_VERSION,
        "dashboard_name": APP_NAME,
        "report_id": _generate_report_id(now),
        "author": REPORT_AUTHOR,
        "footer_text": FOOTER_TEXT,
        "primary_color": PRIMARY_COLOR,
        "primary_color_dark": PRIMARY_COLOR_DARK,
        "company_logo": COMPANY_LOGO,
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