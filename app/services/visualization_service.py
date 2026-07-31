from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def build_revenue_by_product_figure(
    df: pd.DataFrame,
) -> go.Figure:
    """
    Build the Revenue by Product Plotly figure.
    """

    revenue = (
        df.groupby("Product", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
    )

    figure = px.bar(
        revenue,
        x="Product",
        y="Revenue",
        title="",
        text_auto=True,
    )

    figure.update_layout(
        xaxis_title="Product",
        yaxis_title="Revenue",
    )

    return figure


def build_revenue_by_customer_figure(
    df: pd.DataFrame,
) -> go.Figure:
    """
    Build the Revenue by Customer Plotly figure.
    """

    customer_revenue = (
        df.groupby("Customer", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
    )

    figure = px.bar(
        customer_revenue,
        x="Customer",
        y="Revenue",
        title="",
        text_auto=True,
    )

    figure.update_layout(
        xaxis_title="Customer",
        yaxis_title="Revenue",
    )

    return figure


def build_product_distribution_figure(
    df: pd.DataFrame,
) -> go.Figure:
    """
    Build the Product Distribution Plotly figure.
    """

    distribution = df.groupby("Product", as_index=False)["Quantity"].sum()

    figure = px.pie(
        distribution,
        names="Product",
        values="Quantity",
        title="",
    )

    return figure


def aggregate_revenue_by_period(
    df: pd.DataFrame,
    period: str = "ME",
) -> pd.DataFrame:
    """
    Aggregate revenue by a selected time period.

    Supported periods (pandas offset aliases):
        D  = Daily
        W  = Weekly
        ME = Month End (default) — use "M" instead if on pandas < 2.2
    """

    working_df = df.copy()

    working_df["Date"] = pd.to_datetime(
        working_df["Date"],
        unit="D",
        origin="1899-12-30",
        errors="coerce",
    )

    working_df = working_df.dropna(
        subset=["Date"]
    )

    revenue = (
        working_df
        .groupby(
            pd.Grouper(
                key="Date",
                freq=period,
            )
        )["Revenue"]
        .sum()
        .reset_index()
    )

    return revenue


PERIOD_TO_FREQ = {
    "daily": "D",
    "weekly": "W",
    "monthly": "ME",
}

PERIOD_TO_TITLE = {
    "daily": "Daily Revenue Trend",
    "weekly": "Weekly Revenue Trend",
    "monthly": "Monthly Revenue Trend",
}


def build_revenue_trend_figure(
    df: pd.DataFrame,
    period: str = "monthly",
) -> go.Figure:
    """
    Build the Revenue Trend Plotly figure.

    Args:
        period: one of "daily", "weekly", "monthly" (default).
    """

    if period not in PERIOD_TO_FREQ:
        raise ValueError(
            f"Invalid period '{period}'. Must be one of: "
            f"{sorted(PERIOD_TO_FREQ.keys())}"
        )

    revenue = aggregate_revenue_by_period(
        df,
        period=PERIOD_TO_FREQ[period],
    )

    if period == "daily":
        revenue["Date"] = revenue["Date"].dt.strftime("%d %b")

    elif period == "weekly":
        revenue["Date"] = (
            "Week " + revenue["Date"].dt.isocalendar().week.astype(str)
        )

    else:
        revenue["Date"] = revenue["Date"].dt.strftime("%b %Y")

    figure = px.line(
        revenue,
        x="Date",
        y="Revenue",
        title=PERIOD_TO_TITLE[period],
        markers=True,
    )

    figure.update_layout(
        xaxis_title="Date",
        yaxis_title="Revenue",
        hovermode="x unified",
    )

    return figure


def _export_chart(
    figure: go.Figure,
    output_path: Path,
    image_filename: str,
) -> dict:
    """
    Shared export logic for every chart: writes the interactive HTML file,
    renders a static PNG (used later for the PDF report), and returns a
    dict with everything a caller might need — path, image, embeddable
    HTML, and the raw figure object itself (e.g. for further processing).

    All four chart functions funnel through here so they can never drift
    out of sync with each other in what they return.
    """

    chart_html = figure.to_html(
        full_html=False,
        include_plotlyjs="cdn",
        config={
            "displaylogo": False,
        },
    )

    figure.write_html(output_path)

    image_directory = output_path.parent.parent / "images"

    image_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    image_path = image_directory / image_filename

    figure.write_image(
        image_path,
        width=1400,
        height=800,
        scale=2,
    )

    return {
        "path": str(output_path),
        "image": str(image_path),
        "html": chart_html,
        "figure": figure,
    }


def generate_revenue_by_product_chart(
    df: pd.DataFrame,
    output_path: Path,
) -> dict:
    """Generate an interactive revenue-by-product bar chart, plus a PNG.

    Returns:
        dict with "path", "image", "html", and "figure".
    """

    figure = build_revenue_by_product_figure(df)

    return _export_chart(
        figure,
        output_path,
        "revenue_by_product.png",
    )


def generate_revenue_by_customer_chart(
    df: pd.DataFrame,
    output_path: Path,
) -> dict:
    """Generate an interactive revenue-by-customer bar chart, plus a PNG.

    Returns:
        dict with "path", "image", "html", and "figure".
    """

    figure = build_revenue_by_customer_figure(df)

    return _export_chart(
        figure,
        output_path,
        "revenue_by_customer.png",
    )


def generate_product_distribution_chart(
    df: pd.DataFrame,
    output_path: Path,
) -> dict:
    """Generate an interactive product-distribution pie chart, plus a PNG.

    Based on total quantity sold per product.

    Returns:
        dict with "path", "image", "html", and "figure".
    """

    figure = build_product_distribution_figure(df)

    return _export_chart(
        figure,
        output_path,
        "product_distribution.png",
    )


def generate_revenue_trend_chart(
    df: pd.DataFrame,
    output_path: Path,
    period: str = "monthly",
) -> dict:
    """Generate an interactive revenue trend line chart, plus a PNG.

    Args:
        period: one of "daily", "weekly", "monthly" (default).

    Returns:
        dict with "path", "image", "html", and "figure".
    """

    figure = build_revenue_trend_figure(df, period=period)

    return _export_chart(
        figure,
        output_path,
        "revenue_trend.png",
    )


def generate_visualization_report(
    df: pd.DataFrame,
    output_directory: Path,
    trend_period: str = "monthly",
) -> dict:
    """Generate every chart for a cleaned DataFrame and return their details.

    This is the single entry point visualization callers should use — it
    hides the fact that there are (currently) four charts behind one call,
    so adding another chart later never touches the caller.

    Args:
        trend_period: one of "daily", "weekly", "monthly" (default) —
            forwarded to the revenue trend chart.

    Returns:
        Dictionary mapping chart name -> {"path", "image", "html", "figure"}.
    """
    output_directory.mkdir(parents=True, exist_ok=True)

    product_chart = generate_revenue_by_product_chart(
        df,
        output_directory / "revenue_by_product.html",
    )

    customer_chart = generate_revenue_by_customer_chart(
        df,
        output_directory / "revenue_by_customer.html",
    )

    product_distribution = generate_product_distribution_chart(
        df,
        output_directory / "product_distribution.html",
    )

    revenue_trend = generate_revenue_trend_chart(
        df,
        output_directory / "revenue_trend.html",
        period=trend_period,
    )

    return {
        "revenue_by_product": product_chart,
        "revenue_by_customer": customer_chart,
        "product_distribution": product_distribution,
        "revenue_trend": revenue_trend,
    }