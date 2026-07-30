from datetime import datetime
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
HEADING_COLOR = colors.HexColor("#2563eb")
PROGRESS_TRACK_COLOR = colors.HexColor("#e5e7eb")

# Compact styles for Page 1 — the sample stylesheet's Heading1/Heading2
# carry large built-in spaceBefore/spaceAfter values that push the
# Executive Summary / Cleaning / Quality sections onto extra pages.
TITLE_STYLE = ParagraphStyle(
    "ReportTitle",
    parent=styles["Heading1"],
    alignment=TA_CENTER,
    textColor=HEADING_COLOR,
    spaceBefore=0,
    spaceAfter=4,
)

SECTION_STYLE = ParagraphStyle(
    "SectionHeading",
    parent=styles["Heading2"],
    textColor=HEADING_COLOR,
    spaceBefore=6,
    spaceAfter=4,
    fontSize=14,
)

CHART_HEADING_STYLE = ParagraphStyle(
    "ChartHeading",
    parent=styles["Heading2"],
    textColor=HEADING_COLOR,
    spaceBefore=6,
    spaceAfter=6,
)


def _quality_progress_color(score: int) -> colors.Color:
    """Same score-to-color thresholds as the HTML dashboard."""
    if score >= 90:
        return colors.HexColor("#22c55e")   # Green
    elif score >= 75:
        return colors.HexColor("#3b82f6")   # Blue
    elif score >= 60:
        return colors.HexColor("#f59e0b")   # Orange
    else:
        return colors.HexColor("#ef4444")   # Red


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
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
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
) -> Path:
    """
    Generate a professional executive PDF report.

    Layout:
        Page 1 — Title, Executive Summary, Cleaning Report, Data Quality Report
        Page 2 — Revenue Trend + Revenue by Product charts
        Page 3 — Revenue by Customer + Product Distribution + Executive Notes
    """

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=(8.5 * inch, 11 * inch),
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
    )

    story = []

    generated_at = datetime.now().strftime("%d %B %Y")

    # ---------------------------------------------------------------
    # Page 1 — Title + Executive Summary + Cleaning Report + Quality
    # ---------------------------------------------------------------

    story.append(
        Paragraph(
            "Sales Dashboard Report",
            TITLE_STYLE,
        )
    )

    story.append(
        Paragraph(
            f"""
            <b>Generated:</b>
            {generated_at}
            """,
            styles["Normal"],
        )
    )

    story.append(Spacer(1, 0.15 * inch))

    story.append(
        Paragraph(
            "Executive Summary",
            SECTION_STYLE,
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

    story.append(Spacer(1, 0.15 * inch))

    story.append(
        Paragraph(
            "Cleaning Report",
            SECTION_STYLE,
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

    story.append(Spacer(1, 0.15 * inch))

    story.append(
        Paragraph(
            "Data Quality Report",
            SECTION_STYLE,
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
            CHART_HEADING_STYLE,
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
            CHART_HEADING_STYLE,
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
            CHART_HEADING_STYLE,
        )
    )

    story.append(
        Image(
            charts["revenue_by_customer"]["image"],
            width=6.5 * inch,
            height=2.8 * inch,
        )
    )

    story.append(Spacer(1, 0.15 * inch))

    story.append(
        Paragraph(
            "Product Distribution",
            CHART_HEADING_STYLE,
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
            CHART_HEADING_STYLE,
        )
    )

    story.append(
        Paragraph(
            f"""
            Dataset processed successfully.<br/>
            Rows processed: <b>{cleaning_report['rows_after_cleaning']:,}</b><br/>
            Overall Quality Score: <b>{quality_report['overall_score']}%</b><br/>
            Grade: <b>{quality_report['grade']}</b><br/><br/>
            This report was automatically generated by the
            <b>Sales Dashboard Generator</b>.
            """,
            styles["BodyText"],
        )
    )

    story.append(Spacer(1, 0.4 * inch))

    story.append(
        Paragraph(
            f"""
            Generated automatically by <b>Sales Dashboard Generator</b><br/>
            Professional Excel Analytics Platform<br/>
            Generated: {generated_at}
            """,
            styles["Normal"],
        )
    )

    document.build(story)

    return output_path