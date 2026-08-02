from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image,
    PageBreak,
    Table,
    TableStyle,
)
from reportlab.graphics.shapes import Drawing, Rect

styles = getSampleStyleSheet()

DIVIDER_COLOR = colors.HexColor("#e5e7eb")
PROGRESS_TRACK_COLOR = colors.HexColor("#e5e7eb")

# These three DO NOT depend on branding (no heading color), so they can
# stay as fixed module-level styles.
INSIGHTS_STYLE = ParagraphStyle(
    "Insights",
    parent=styles["BodyText"],
    fontSize=9.5,
    leading=13,
    spaceBefore=0,
    spaceAfter=0,
)

BADGE_STYLE = ParagraphStyle(
    "Badge",
    parent=styles["Normal"],
    fontSize=10.5,
    spaceBefore=0,
    spaceAfter=0,
)

SUMMARY_STYLE = ParagraphStyle(
    "DatasetSummary",
    parent=styles["BodyText"],
    fontSize=9.5,
    leading=13,
    textColor=colors.HexColor("#555555"),
    spaceBefore=0,
    spaceAfter=0,
)


def _build_heading_styles(primary_color_hex: str) -> dict:
    """
    Builds the three heading styles using the report's configured
    primary color (metadata["primary_color"], sourced from branding.py).

    These can't be fixed module-level constants like the styles above —
    the whole point of Phase 6 is that the color varies per report/client,
    so they're built fresh on every call using whatever color this
    report's metadata carries.
    """
    heading_color = colors.HexColor(primary_color_hex)

    return {
        "title": ParagraphStyle(
            "ReportTitle",
            parent=styles["Heading1"],
            alignment=TA_CENTER,
            textColor=heading_color,
            spaceBefore=0,
            spaceAfter=4,
        ),
        "section": ParagraphStyle(
            "SectionHeading",
            parent=styles["Heading2"],
            textColor=heading_color,
            spaceBefore=4,
            spaceAfter=2,
            fontSize=13,
        ),
        "chart": ParagraphStyle(
            "ChartHeading",
            parent=styles["Heading2"],
            textColor=heading_color,
            spaceBefore=6,
            spaceAfter=6,
        ),
    }


def _quality_progress_color(score: int) -> colors.Color:
    """Same score-to-color thresholds as the HTML dashboard's progress bar."""
    if score >= 90:
        return colors.HexColor("#22c55e")   # Green
    elif score >= 75:
        return colors.HexColor("#3b82f6")   # Blue
    elif score >= 60:
        return colors.HexColor("#f59e0b")   # Orange
    else:
        return colors.HexColor("#ef4444")   # Red


def _badge_color_hex(score: int) -> str:
    """
    Simpler 2-tier color matching the HTML dashboard's grade badge:
    teal ("trust") normally, red warning only below 70.
    """
    return "#dc2626" if score < 70 else "#0891b2"


def _build_progress_bar(
    score: int,
    width: float = 7.0 * inch,
    height: float = 0.3 * inch,
) -> Drawing:
    """Draws a simple filled progress bar representing the quality score."""

    fill_color = _quality_progress_color(score)
    fill_width = width * (max(0, min(score, 100)) / 100)

    drawing = Drawing(width, height)

    drawing.add(
        Rect(
            0, 0,
            width, height,
            fillColor=PROGRESS_TRACK_COLOR,
            strokeColor=None,
        )
    )

    drawing.add(
        Rect(
            0, 0,
            fill_width, height,
            fillColor=fill_color,
            strokeColor=None,
        )
    )

    return drawing


def _divider() -> Table:
    """A thin horizontal rule used to separate report sections."""
    table = Table([[""]], colWidths=[7.2 * inch], rowHeights=[1])
    table.setStyle(
        TableStyle(
            [
                ("LINEBELOW", (0, 0), (-1, -1), 1, DIVIDER_COLOR),
            ]
        )
    )
    return table


def _summary_table(rows: list) -> Table:
    """A simple two-column label/value table used for the summary sections."""
    table = Table(rows, colWidths=[3.2 * inch, 4.0 * inch])
    table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("LINEBELOW", (0, 0), (-1, -1), 0.5, DIVIDER_COLOR),
            ]
        )
    )
    return table


def generate_pdf_report(
    cleaning_report: dict,
    kpi_report: dict,
    quality_report: dict,
    charts: dict,
    output_path: Path,
    metadata: dict,
    insights: list[str],
    dataset_summary: str,
) -> Path:
    """
    Generate a professional executive PDF report.

    Fully white-label: every branded string/color comes from `metadata`
    (which itself is sourced from branding.py inside metadata_service.py).
    This function never imports branding.py directly — changing brand
    config never requires touching this file.

    Layout:
        Page 1 — Title, Report Information, Executive Summary,
                 Executive Insights, Cleaning Report
        Page 2 — Data Quality Report
        Page 3 — Revenue Trend + Revenue by Product charts
        Page 4 — Revenue by Customer + Product Distribution + Executive Notes
    """

    heading_styles = _build_heading_styles(metadata["primary_color"])

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=(8.5 * inch, 11 * inch),
        topMargin=0.35 * inch,
        bottomMargin=0.35 * inch,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
    )

    story = []

    # ---------------------------------------------------------------
    # Page 1 — Title + Report Information + Executive Summary +
    #          Executive Insights + Cleaning Report
    # ---------------------------------------------------------------

    story.append(
        Paragraph(
            metadata["company_name"],
            styles["Normal"],
        )
    )

    story.append(
        Paragraph(
            "Sales Dashboard Report",
            heading_styles["title"],
        )
    )

    story.append(
        Paragraph(
            f"""
            {metadata["report_period"]}
            """,
            styles["Normal"],
        )
    )

    story.append(
        Paragraph(
            f"""
            <b>Generated:</b>
            {metadata["generated_at"]}
            {metadata["generated_time"]}
            """,
            styles["Normal"],
        )
    )

    story.append(Spacer(1, 0.1 * inch))

    story.append(
        Paragraph(
            "Report Information",
            heading_styles["section"],
        )
    )

    badge_color = _badge_color_hex(quality_report["overall_score"])

    story.append(
        Paragraph(
            f"""
            <font color="{badge_color}">\u25cf</font>
            Quality Score: <b>{quality_report['overall_score']}%</b>
            &nbsp;&nbsp;•&nbsp;&nbsp;
            Grade: <b>{quality_report['grade']}</b>
            """,
            BADGE_STYLE,
        )
    )

    story.append(Spacer(1, 0.05 * inch))

    story.append(
        _summary_table(
            [
                ["Company", metadata["company_name"]],
                ["Report Period", metadata["report_period"]],
                ["Worksheet", metadata["worksheet"]],
                ["Rows Processed", f"{metadata['rows']:,}"],
                ["Columns", f"{metadata['columns']:,}"],
                ["Generated At", f"{metadata['generated_at']} {metadata['generated_time']}"],
                ["Report ID", metadata["report_id"]],
                ["Processing Time", metadata.get("processing_time", "N/A")],
                ["Version", metadata["version"]],
            ]
        )
    )

    story.append(Spacer(1, 0.05 * inch))

    story.append(
        Paragraph(
            dataset_summary,
            SUMMARY_STYLE,
        )
    )

    story.append(Spacer(1, 0.08 * inch))

    story.append(
        Paragraph(
            "Executive Summary",
            heading_styles["section"],
        )
    )

    story.append(
        _summary_table(
            [
                ["Total Revenue", f"${kpi_report['total_revenue']:,.2f}"],
                ["Total Orders", f"{kpi_report['total_orders']:,}"],
                ["Products Sold", f"{kpi_report['total_products_sold']:,}"],
                ["Average Order Value", f"${kpi_report['average_order_value']:,.2f}"],
                ["Best Product", str(kpi_report["best_selling_product"])],
                ["Top Customer", str(kpi_report["top_customer"])],
            ]
        )
    )

    story.append(Spacer(1, 0.08 * inch))

    story.append(
        Paragraph(
            "Executive Insights",
            heading_styles["section"],
        )
    )

    insights_text = "• " + "<br/>• ".join(insights)

    story.append(
        Paragraph(
            insights_text,
            INSIGHTS_STYLE,
        )
    )

    story.append(Spacer(1, 0.08 * inch))

    story.append(
        Paragraph(
            "Cleaning Report",
            heading_styles["section"],
        )
    )

    story.append(
        _summary_table(
            [
                ["Rows Before", f"{cleaning_report['rows_before_cleaning']:,}"],
                ["Rows After", f"{cleaning_report['rows_after_cleaning']:,}"],
                ["Duplicates", f"{cleaning_report['duplicates_removed']:,}"],
                ["Empty Rows", f"{cleaning_report['empty_rows_removed']:,}"],
                ["Columns Trimmed", f"{cleaning_report['columns_trimmed']:,}"],
                ["Text Trimmed", f"{cleaning_report['text_values_trimmed']:,}"],
            ]
        )
    )

    story.append(Spacer(1, 0.08 * inch))

    # Data Quality gets its own page — it carries the badge, progress
    # bar, and metrics table, and splitting it awkwardly mid-section
    # across pages looks worse than a clean, deliberate page break.
    story.append(PageBreak())

    story.append(
        Paragraph(
            "Data Quality Report",
            heading_styles["section"],
        )
    )

    story.append(
        Paragraph(
            f"""
            Overall Grade: <b>{quality_report['grade']}</b>
            ({quality_report['overall_score']}/100)
            """,
            styles["Normal"],
        )
    )

    story.append(Spacer(1, 0.08 * inch))

    story.append(
        _build_progress_bar(quality_report["overall_score"])
    )

    story.append(Spacer(1, 0.1 * inch))

    story.append(
        _summary_table(
            [
                ["Completeness", f"{quality_report['completeness']}"],
                ["Duplicates", f"{quality_report['duplicates']}"],
                ["Missing Values", f"{quality_report['missing_values']}"],
                ["Consistency", f"{quality_report['consistency']}"],
                ["Standardization", f"{quality_report['standardization']}"],
            ]
        )
    )

    # ---------------------------------------------------------------
    # Page 2 — Revenue Trend + Revenue by Product
    # ---------------------------------------------------------------

    story.append(PageBreak())

    story.append(
        Paragraph(
            "Revenue Trend",
            heading_styles["chart"],
        )
    )

    story.append(
        Image(
            charts["revenue_trend"]["image"],
            width=7 * inch,
            height=3.5 * inch,
        )
    )

    story.append(Spacer(1, 0.25 * inch))

    story.append(
        Paragraph(
            "Revenue by Product",
            heading_styles["chart"],
        )
    )

    story.append(
        Image(
            charts["revenue_by_product"]["image"],
            width=7 * inch,
            height=3.5 * inch,
        )
    )

    # ---------------------------------------------------------------
    # Page 3 — Revenue by Customer + Product Distribution + Notes
    # ---------------------------------------------------------------

    story.append(PageBreak())

    story.append(
        Paragraph(
            "Revenue by Customer",
            heading_styles["chart"],
        )
    )

    story.append(
        Image(
            charts["revenue_by_customer"]["image"],
            width=6.5 * inch,
            height=2.8 * inch,
        )
    )

    story.append(Spacer(1, 0.08 * inch))

    story.append(
        Paragraph(
            "Product Distribution",
            heading_styles["chart"],
        )
    )

    story.append(
        Image(
            charts["product_distribution"]["image"],
            width=4.5 * inch,
            height=2.8 * inch,
        )
    )

    story.append(Spacer(1, 0.2 * inch))

    story.append(
        Paragraph(
            "<b>Executive Notes</b>",
            heading_styles["chart"],
        )
    )

    story.append(
        Paragraph(
            f"""
            Dataset processed successfully.<br/>
            Rows processed: <b>{cleaning_report['rows_after_cleaning']:,}</b><br/>
            Overall Quality Score: <b>{quality_report['overall_score']}%</b><br/>
            Grade: <b>{quality_report['grade']}</b><br/><br/>
            This report was automatically generated by
            <b>{metadata["dashboard_name"]}</b>.
            """,
            styles["BodyText"],
        )
    )

    story.append(Spacer(1, 0.4 * inch))

    author_line = (
        f"Prepared by {metadata['author']}<br/>"
        if metadata.get("author")
        else ""
    )

    story.append(
        Paragraph(
            f"""
            {metadata["footer_text"]} <b>{metadata["dashboard_name"]}</b><br/>
            Version {metadata["version"]}<br/>
            {author_line}
            Generated: {metadata["generated_at"]} {metadata["generated_time"]}
            """,
            styles["Normal"],
        )
    )

    document.build(story)

    return output_path