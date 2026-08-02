from pathlib import Path

from app.services.metadata_service import QUALITY_GRADE_EMOJI


def generate_dashboard_report(
    cleaning_report: dict,
    kpi_report: dict,
    quality_report: dict,
    charts: dict,
    output_path: Path,
    metadata: dict,
    insights: list[str],
    dataset_summary: str,
    trend_period: str = "Monthly",
) -> Path:
    """
    Generate a professional interactive HTML dashboard.

    TODO (future improvement, not needed yet): if `cleaning_report`
    ends up with "rows_after_cleaning" == 0 (e.g. every row was
    unrecoverable), render a friendly empty-state message instead of
    charts built on an empty DataFrame — something like:
        "No data available after cleaning.
         Please upload a workbook containing valid sales records."
    """

    product_chart = charts["revenue_by_product"]["html"]
    customer_chart = charts["revenue_by_customer"]["html"]
    distribution_chart = charts["product_distribution"]["html"]
    trend_chart = charts["revenue_trend"]["html"]

    quality_score = quality_report["overall_score"]

    # Progress bar keeps the finer 4-tier gradient — it's useful signal
    # on its own (how far above/below the danger line the score sits).
    if quality_score >= 90:
        progress_color = "#22c55e"      # Green

    elif quality_score >= 75:
        progress_color = "#3b82f6"      # Blue

    elif quality_score >= 60:
        progress_color = "#f59e0b"      # Orange

    else:
        progress_color = "#ef4444"      # Red

    # Grade badge is simpler and matches Phase 4 Step 4 exactly: teal
    # ("trust") normally, red warning only once the score drops below 70.
    if quality_score < 70:
        grade_color = "#dc2626"         # --danger
    else:
        grade_color = "#0891b2"         # --quality

    insights_html = "\n".join(
        f"<li>{insight}</li>" for insight in insights
    )

    # "Prepared by" line only appears if branding.py's REPORT_AUTHOR is
    # set — a client build can omit it entirely by clearing that value.
    author_html = (
        f"<p>Prepared by {metadata['author']}</p>"
        if metadata.get("author")
        else ""
    )

    html = f"""
<!DOCTYPE html>
<html lang="en"><head>
<meta charset="UTF-8">
<meta
    name="viewport"
    content="width=device-width, initial-scale=1.0"
>
<title>Sales Dashboard Report</title>

<style>

:root {{
    --primary: {metadata["primary_color"]};
    --primary-dark: {metadata["primary_color_dark"]};
    --revenue: #16a34a;
    --general: #2563eb;
    --product: #7c3aed;
    --cleaning: #ea580c;
    --quality: #0891b2;
    --danger: #dc2626;
    --background: #edf2f7;
    --bg-gradient-start: #eef5ff;
    --bg-gradient-end: #f8fbff;
    --card: #ffffff;
    --text: #222222;
    --text-muted: #555555;
    --border: #e5e7eb;
}}

* {{
    margin:0;
    padding:0;
    box-sizing:border-box;
}}

body {{
    font-family:Arial, Helvetica, sans-serif;
    background:linear-gradient(
        180deg,
        var(--bg-gradient-start),
        var(--bg-gradient-end)
    );
    color:var(--text);
    padding:40px;
}}

.container {{
    max-width:1400px;
    margin:auto;
}}

.header {{
    background:linear-gradient(
        135deg,
        var(--primary),
        var(--primary-dark)
    );
    color:white;
    padding:35px;
    border-radius:15px;
    margin-bottom:30px;
    text-align:center;
}}

.header h1 {{
    font-size:42px;
    margin-bottom:10px;
}}

.header p {{
    font-size:18px;
}}

.kpi-grid {{
    display:grid;
    grid-template-columns:repeat(auto-fit, minmax(220px, 1fr));
    gap:24px;
    margin-bottom:40px;
}}

.kpi-card {{
    background:var(--card);
    border-radius:12px;
    border-top:4px solid var(--border);
    padding:25px;
    min-height:160px;
    display:flex;
    flex-direction:column;
    justify-content:center;
    align-items:center;
    text-align:center;
    box-shadow:0 4px 10px rgba(0,0,0,.08);
    transition:all .25s ease;
}}

.kpi-card:hover {{
    transform:translateY(-4px);
    box-shadow:0 12px 24px rgba(0,0,0,.12);
}}

.kpi-card h3 {{
    color:var(--text-muted);
    margin-bottom:15px;
}}

.kpi-card h1{{
    font-size:40px;
    margin-top:10px;
    font-weight:700;
}}

/* Semantic KPI colors — each color communicates what the metric IS,
   not just decoration. Revenue-related = green, general counts = blue,
   product-related = purple. */
.kpi-card.revenue {{
    border-top-color:var(--revenue);
}}
.kpi-card.revenue h1 {{
    color:var(--revenue);
}}

.kpi-card.general {{
    border-top-color:var(--general);
}}
.kpi-card.general h1 {{
    color:var(--general);
}}

.kpi-card.product {{
    border-top-color:var(--product);
}}
.kpi-card.product h1 {{
    color:var(--product);
}}

.cleaning-problems{{
    color:var(--cleaning);
}}

.errors{{
    color:var(--danger);
}}

.card{{
    background:var(--card);
    padding:35px;
    margin-bottom:35px;
    border-radius:18px;
    box-shadow:0 10px 25px rgba(0,0,0,.08);
    transition:all .25s ease;
}}

.card:hover{{
    transform:translateY(-3px);
    box-shadow:0 14px 28px rgba(0,0,0,.10);
}}

.card h2 {{
    margin-bottom:20px;
    color:var(--primary);
}}

/* Section identity — Cleaning Report and Data Quality get their own
   accent color + subtle tint so they're instantly recognizable. */
.card.cleaning {{
    border-left:5px solid var(--cleaning);
    background:linear-gradient(
        90deg,
        rgba(234,88,12,0.05),
        var(--card) 8%
    );
}}
.card.cleaning h2 {{
    color:var(--cleaning);
}}

.card.quality {{
    border-left:5px solid var(--quality);
    background:linear-gradient(
        90deg,
        rgba(8,145,178,0.05),
        var(--card) 8%
    );
}}
.card.quality h2 {{
    color:var(--quality);
}}

/* ==============================
   Data Quality Progress Bar
================================*/

.quality-summary{{
    margin-bottom:35px;
}}

.progress-label{{
    display:flex;
    justify-content:space-between;
    align-items:center;
    font-size:20px;
    font-weight:bold;
    margin-bottom:10px;
}}

.progress-bar{{
    width:100%;
    height:24px;
    background:var(--border);
    border-radius:50px;
    overflow:hidden;
}}

.progress-fill{{
    height:100%;
    border-radius:50px;
    transition:width 1.5s ease;
}}

.grade{{
    display:inline-block;
    margin-top:14px;
    padding:6px 16px;
    border-radius:20px;
    font-size:14px;
    font-weight:700;
}}

.quality-badge-mini{{
    display:inline-flex;
    align-items:center;
    gap:10px;
    padding:10px 20px;
    border-radius:24px;
    background:#f1f5f9;
    font-size:14px;
    margin-bottom:20px;
}}

.badge-divider{{
    color:var(--text-muted);
}}

.dataset-summary{{
    margin-top:20px;
    padding-top:16px;
    border-top:1px solid var(--border);
    color:var(--text-muted);
    line-height:1.6;
    font-style:italic;
}}

/* ==============================
   Tables — Report Information
================================*/

.table-wrapper{{
    border-radius:12px;
    border:1px solid var(--border);
    overflow:auto;
}}

table {{
    width:100%;
    border-collapse:collapse;
    min-width:400px;
}}

th, td {{
    padding:14px 16px;
    border-bottom:1px solid var(--border);
    text-align:left;
}}

tr:last-child td {{
    border-bottom:none;
}}

tr:nth-child(even) {{
    background:#f8fafc;
}}

td:first-child {{
    font-weight:600;
    color:var(--text-muted);
    background:#f1f5f9;
    width:35%;
}}

/* ==============================
   Chart Containers — consistent frame for every chart
================================*/

.chart{{
    margin-top:20px;
    background:var(--card);
    border-radius:14px;
    padding:20px;
    box-shadow:0 4px 14px rgba(0,0,0,.06);
    overflow-x:auto;
}}

.clean-grid{{
    display:grid;
    grid-template-columns:repeat(auto-fit, minmax(180px, 1fr));
    gap:20px;
}}

.clean-card{{
    background:#f8fafc;
    border-radius:12px;
    padding:22px;
    text-align:center;
    transition:.25s ease;
}}

.clean-card:nth-child(even){{
    background:#f1f5f9;
}}

.clean-card:hover{{
    transform:translateY(-4px);
    background:white;
    box-shadow:0 8px 18px rgba(0,0,0,.08);
}}

.clean-card h3{{
    color:var(--text-muted);
    margin-bottom:12px;
}}

.clean-card h1{{
    color:var(--primary);
    font-size:32px;
}}

.card.cleaning .clean-card h1{{
    color:var(--cleaning);
}}

.card.quality .clean-card h1{{
    color:var(--quality);
}}

.insights-list{{
    list-style:none;
    padding:0;
    margin:0;
}}

.insights-list li{{
    padding:12px 0 12px 28px;
    position:relative;
    line-height:1.6;
    border-bottom:1px solid #f1f5f9;
    font-size:15px;
}}

.insights-list li:last-child{{
    border-bottom:none;
}}

.insights-list li::before{{
    content:"•";
    color:var(--primary);
    font-weight:bold;
    position:absolute;
    left:8px;
}}

.footer {{
    margin-top:40px;
    text-align:center;
    color:var(--text-muted);
}}

.footer p {{
    margin-bottom:6px;
}}

@media (max-width:768px) {{

    body {{
        padding:16px;
    }}

    .card, .kpi-card {{
        padding:20px;
    }}

    .header h1 {{
        font-size:30px;
    }}

}}

@media print{{

body{{
    background:white;
    padding:10px;
}}

.card{{
    box-shadow:none;
    page-break-inside:avoid;
}}

.chart, .table-wrapper{{
    box-shadow:none;
}}

.header{{
    background:var(--primary) !important;
    color:white;
}}

}}

</style>
</head>
<body>

<div class="container">

<div class="header">

<div style="font-size:14px;opacity:.8">
{metadata["company_name"]}
</div>

<h1>📊 Sales Dashboard Report</h1>
<p style="font-size:20px;font-weight:bold;margin-bottom:6px;">
{metadata["report_period"]}
</p>
<p>
Generated
</p>
<p style="font-size:16px;">
{metadata["generated_at"]}
<br>
{metadata["generated_time"]}
</p>
</div>

<div class="card">

<h2>ℹ️ Report Information</h2>

<div class="quality-badge-mini">
{QUALITY_GRADE_EMOJI.get(quality_report["grade"], "⚪")}
<span>Quality Score: <strong>{quality_report["overall_score"]}%</strong></span>
<span class="badge-divider">•</span>
<span>Grade: <strong>{quality_report["grade"]}</strong></span>
</div>

<div class="table-wrapper">
<table>

<tr>
<td>Company</td>
<td>{metadata["company_name"]}</td>
</tr>

<tr>
<td>Report Period</td>
<td>{metadata["report_period"]}</td>
</tr>

<tr>
<td>Worksheet</td>
<td>{metadata["worksheet"]}</td>
</tr>

<tr>
<td>Rows Processed</td>
<td>{metadata["rows"]:,}</td>
</tr>

<tr>
<td>Columns</td>
<td>{metadata["columns"]:,}</td>
</tr>

<tr>
<td>Generated At</td>
<td>{metadata["generated_at"]} {metadata["generated_time"]}</td>
</tr>

<tr>
<td>Report ID</td>
<td>{metadata["report_id"]}</td>
</tr>

<tr>
<td>Processing Time</td>
<td>{metadata.get("processing_time", "N/A")}</td>
</tr>

<tr>
<td>Version</td>
<td>{metadata["dashboard_name"]} {metadata["version"]}</td>
</tr>

</table>
</div>

<p class="dataset-summary">
{dataset_summary}
</p>

</div>

<div class="card">

<h2>📋 Executive Summary</h2>

<p>
This report was automatically generated from the uploaded
Excel workbook after performing data validation,
cleaning, KPI calculations, and visualization.
</p>

<br>

<p>
Generated on:
<strong>{metadata["generated_at"]} {metadata["generated_time"]}</strong>
</p>

</div>

<div class="kpi-grid">

<div class="kpi-card revenue">
<h3>Total Revenue</h3>
<h1>
${kpi_report["total_revenue"]:,.2f}
</h1>
</div>

<div class="kpi-card general">
<h3>Total Orders</h3>
<h1>
{kpi_report["total_orders"]:,}
</h1>
</div>

<div class="kpi-card product">
<h3>Units Sold</h3>
<h1>
{kpi_report["total_products_sold"]:,}
</h1>
</div>

<div class="kpi-card revenue">
<h3>Average Order Value</h3>
<h1>
${kpi_report["average_order_value"]:,.2f}
</h1>
</div>

<div class="kpi-card product">
<h3>Best Product</h3>
<h1>
{kpi_report["best_selling_product"]}
</h1>
</div>

<div class="kpi-card general">
<h3>Top Customer</h3>
<h1>
{kpi_report["top_customer"]}
</h1>
</div>

</div>

<div class="card">

<h2>📋 Executive Insights</h2>

<ul class="insights-list">
{insights_html}
</ul>

</div>

<div class="card cleaning">

<h2>🧹 Cleaning Report</h2>

<div class="clean-grid">

<div class="clean-card">
<h3>Rows Before</h3>
<h1>{cleaning_report["rows_before_cleaning"]:,}</h1>
</div>

<div class="clean-card">
<h3>Rows After</h3>
<h1>{cleaning_report["rows_after_cleaning"]:,}</h1>
</div>

<div class="clean-card">
<h3>Duplicates</h3>
<h1>{cleaning_report["duplicates_removed"]:,}</h1>
</div>

<div class="clean-card">
<h3>Empty Rows</h3>
<h1>{cleaning_report["empty_rows_removed"]:,}</h1>
</div>

<div class="clean-card">
<h3>Columns Trimmed</h3>
<h1>{cleaning_report["columns_trimmed"]:,}</h1>
</div>

<div class="clean-card">
<h3>Text Trimmed</h3>
<h1>{cleaning_report["text_values_trimmed"]:,}</h1>
</div>

</div>

</div>

<div class="card quality">

<h2>✅ Data Quality Report</h2>

<p>
This score reflects data completeness, duplicate rate,
standardization, and consistency after the cleaning pipeline ran.
</p>

<div class="quality-summary">

<div class="progress-label">
<span>Overall Data Quality</span>
<span>{quality_report["overall_score"]}%</span>
</div>

<div class="progress-bar">
<div
class="progress-fill"
style="
width:{quality_report['overall_score']}%;
background:{progress_color};
">
</div>
</div>

<div class="grade" style="background:{grade_color}22; color:{grade_color};">
Grade: {quality_report["grade"]}
</div>

</div>

<div class="clean-grid">

<div class="clean-card">
<h3>Completeness</h3>
<h1>{quality_report["completeness"]}</h1>
</div>

<div class="clean-card">
<h3>Duplicates</h3>
<h1>{quality_report["duplicates"]}</h1>
</div>

<div class="clean-card">
<h3>Standardization</h3>
<h1>{quality_report["standardization"]}</h1>
</div>

<div class="clean-card">
<h3>Missing Values</h3>
<h1>{quality_report["missing_values"]}</h1>
</div>

<div class="clean-card">
<h3>Consistency</h3>
<h1>{quality_report["consistency"]}</h1>
</div>

</div>

</div>

<div class="card">
<h2>📊 Revenue by Product Category</h2>
<div class="chart">
{product_chart}
</div>
</div>

<div class="card">
<h2>👥 Revenue by Customer</h2>
<div class="chart">
{customer_chart}
</div>
</div>

<div class="card">
<h2>🥧 Product Sales Distribution</h2>
<div class="chart">
{distribution_chart}
</div>
</div>

<div class="card">
<h2>📅 Revenue Trend ({trend_period})</h2>
<div class="chart">
{trend_chart}
</div>
</div>

<div class="footer">

<hr style="margin-bottom:25px;">

<p>
{metadata["footer_text"]}
</p>

<p>
<strong>{metadata["dashboard_name"]}</strong>
</p>

<p>
Version {metadata["version"]}
</p>

{author_html}

<p>
Generated on {metadata["generated_at"]} {metadata["generated_time"]}
</p>

</div>

</div>

</body>
</html>
"""

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        html,
        encoding="utf-8",
    )

    return output_path