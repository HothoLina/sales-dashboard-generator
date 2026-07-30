from datetime import datetime
from pathlib import Path


def generate_dashboard_report(
    cleaning_report: dict,
    kpi_report: dict,
    quality_report: dict,
    charts: dict,
    output_path: Path,
    worksheet: str = "N/A",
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

    generated_at = datetime.now().strftime(
        "%B %d, %Y • %I:%M %p"
    )

    product_chart = charts["revenue_by_product"]["html"]
    customer_chart = charts["revenue_by_customer"]["html"]
    distribution_chart = charts["product_distribution"]["html"]
    trend_chart = charts["revenue_trend"]["html"]

    quality_score = quality_report["overall_score"]

    if quality_score >= 90:
        progress_color = "#22c55e"      # Green

    elif quality_score >= 75:
        progress_color = "#3b82f6"      # Blue

    elif quality_score >= 60:
        progress_color = "#f59e0b"      # Orange

    else:
        progress_color = "#ef4444"      # Red

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta
    name="viewport"
    content="width=device-width, initial-scale=1.0"
>
<title>Sales Dashboard Report</title>

<style>

* {{
    margin:0;
    padding:0;
    box-sizing:border-box;
}}

body {{
    font-family:Arial, Helvetica, sans-serif;
    background:linear-gradient(
        180deg,
        #eef5ff,
        #f8fbff
    );
    color:#222;
    padding:40px;
}}

.container {{
    max-width:1400px;
    margin:auto;
}}

.header {{
    background:linear-gradient(
        135deg,
        #2563eb,
        #1d4ed8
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
    grid-template-columns:repeat(3, 1fr);
    gap:24px;
    margin-bottom:40px;
}}

.kpi-card {{
    background:white;
    border-radius:12px;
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
    transform:translateY(-6px);
    box-shadow:0 15px 30px rgba(0,0,0,.12);
}}

.kpi-card h3 {{
    color:#555;
    margin-bottom:15px;
}}

.kpi-card h1{{
    font-size:40px;
    margin-top:10px;
    font-weight:700;
}}

.revenue{{
    color:#16a34a;
}}

.orders{{
    color:#2563eb;
}}

.products{{
    color:#9333ea;
}}

.average{{
    color:#FFD700;
}}

.product{{
    color:#000000;
}}

.customer{{
    color:#0891b2;
}}

.cleaning-problems{{
    color:#f59e0b;
}}

.errors{{
    color:#ef4444;
}}

.card{{
    background:white;
    padding:35px;
    margin-bottom:35px;
    border-radius:18px;
    box-shadow:0 10px 25px rgba(0,0,0,.08);
    transition:all .25s ease;
}}

.card:hover{{
    box-shadow:0 15px 30px rgba(0,0,0,.10);
}}

.card h2 {{
    margin-bottom:20px;
    color:#2563eb;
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
    background:#e5e7eb;
    border-radius:50px;
    overflow:hidden;
}}

.progress-fill{{
    height:100%;
    border-radius:50px;
    transition:width 1.5s ease;
}}

.grade{{
    margin-top:12px;
    font-size:20px;
    font-weight:bold;
}}

table {{
    width:100%;
    border-collapse:collapse;
}}

th, td {{
    padding:12px;
    border-bottom:1px solid #ddd;
    text-align:left;
}}

.chart{{
    margin-top:30px;
}}

.clean-grid{{
    display:grid;
    grid-template-columns:repeat(3,1fr);
    gap:20px;
}}

.clean-card{{
    background:#f8fafc;
    border-radius:12px;
    padding:22px;
    text-align:center;
    transition:.25s;
}}

.clean-card:hover{{
    transform:translateY(-4px);
    background:white;
    box-shadow:0 8px 18px rgba(0,0,0,.08);
}}

.clean-card h3{{
    color:#555;
    margin-bottom:12px;
}}

.clean-card h1{{
    color:#2563eb;
    font-size:32px;
}}

.footer {{
    margin-top:40px;
    text-align:center;
    color:#666;
}}

.footer p {{
    margin-bottom:6px;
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

.header{{
    background:#2563eb !important;
    color:white;
}}

}}

</style>
</head>
<body>

<div class="container">

<div class="header">

<div style="font-size:14px;opacity:.8">
Client Logo / Company Name
</div>

<h1>📊 Sales Dashboard Report</h1>
<p>
Automatically generated by the Sales Dashboard Generator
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
<strong>{generated_at}</strong>
</p>

</div>

<div class="kpi-grid">

<div class="kpi-card">
<h3>Total Revenue</h3>
<h1 class="revenue">
${kpi_report["total_revenue"]:,.2f}
</h1>
</div>

<div class="kpi-card">
<h3>Total Orders</h3>
<h1 class="orders">
{kpi_report["total_orders"]:,}
</h1>
</div>

<div class="kpi-card">
<h3>Units Sold</h3>
<h1 class="products">
{kpi_report["total_products_sold"]:,}
</h1>
</div>

<div class="kpi-card">
<h3>Average Order Value</h3>
<h1 class="average">
${kpi_report["average_order_value"]:,.2f}
</h1>
</div>

<div class="kpi-card">
<h3>Best Product</h3>
<h1 class="product">
{kpi_report["best_selling_product"]}
</h1>
</div>

<div class="kpi-card">
<h3>Top Customer</h3>
<h1 class="customer">
{kpi_report["top_customer"]}
</h1>
</div>

</div>

<div class="card">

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

<div class="card">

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

<div class="grade" style="color:{progress_color};">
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

<div class="card">

<h2>📄 Report Information</h2>

<table>

<tr>
<td>Worksheet</td>
<td>{worksheet}</td>
</tr>

<tr>
<td>Rows Processed</td>
<td>{cleaning_report["rows_after_cleaning"]:,}</td>
</tr>

<tr>
<td>Generated</td>
<td>{generated_at}</td>
</tr>

<tr>
<td>Application</td>
<td>Sales Dashboard Generator v1.0</td>
</tr>

</table>

</div>

<div class="footer">

<hr style="margin-bottom:25px;">

<p>
<strong>Sales Dashboard Generator</strong>
</p>

<p>
Version 1.0
</p>

<p>
Python • FastAPI • Pandas • Plotly
</p>

<p>
Generated on {generated_at}
</p>

</div>

</div>

<script>

window.addEventListener("load", () => {{

    const bar = document.querySelector(".progress-fill");

    const target = bar.style.width;

    bar.style.width = "0%";

    setTimeout(() => {{

        bar.style.width = target;

    }} 200);

}});

</script>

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