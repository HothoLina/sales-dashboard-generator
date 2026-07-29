from pathlib import Path
import pandas as pd
import plotly.express as px


def generate_revenue_by_product_chart(
    df: pd.DataFrame,
    output_path: Path,
) -> dict:
    """Generate an interactive revenue-by-product bar chart.

    Returns:
        dict containing path and raw HTML.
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

    chart_html = figure.to_html(
        full_html=False,
        include_plotlyjs=True,
        config={
            "displaylogo": False,
        },
    )

    figure.write_html(output_path)

    return {
        "path": str(output_path),
        "html": chart_html,
    }


def generate_revenue_by_customer_chart(
    df: pd.DataFrame,
    output_path: Path,
) -> dict:
    """Generate an interactive revenue-by-customer bar chart.

    Returns:
        dict containing path and raw HTML.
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

    chart_html = figure.to_html(
        full_html=False,
        include_plotlyjs=True,
        config={
            "displaylogo": False,
        },
    )

    figure.write_html(output_path)

    return {
        "path": str(output_path),
        "html": chart_html,
    }


def generate_product_distribution_chart(
    df: pd.DataFrame,
    output_path: Path,
) -> dict:
    """Generate an interactive product-distribution pie chart.

    Based on total quantity sold per product.

    Returns:
        dict containing path and raw HTML.
    """
    distribution = df.groupby("Product", as_index=False)["Quantity"].sum()

    figure = px.pie(
        distribution,
        names="Product",
        values="Quantity",
        title="",
    )

    chart_html = figure.to_html(
        full_html=False,
        include_plotlyjs=True,
        config={
            "displaylogo": False,
        },
    )

    figure.write_html(output_path)

    return {
        "path": str(output_path),
        "html": chart_html,
    }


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


def generate_revenue_trend_chart(
    df: pd.DataFrame,
    output_path: Path,
    period: str = "ME",
) -> dict:
    """
    Generate an interactive revenue trend line chart.
    """

    revenue = aggregate_revenue_by_period(
        df,
        period=period,
    )

    if period == "D":
        revenue["Date"] = revenue["Date"].dt.strftime("%d %b %Y")

    elif period == "W":
        revenue["Date"] = revenue["Date"].dt.strftime("Week %U\n%b %Y")

    else:
        revenue["Date"] = revenue["Date"].dt.strftime("%b %Y")

    figure = px.line(
        revenue,
        x="Date",
        y="Revenue",
        title="",
        markers=True,
    )

    figure.update_layout(
        xaxis_title="Date",
        yaxis_title="Revenue",
        hovermode="x unified",
    )

    chart_html = figure.to_html(
        full_html=False,
        include_plotlyjs="cdn",
        config={
            "displaylogo": False,
        },
    )

    figure.write_html(output_path)

    return {
        "path": str(output_path),
        "html": chart_html,
    }


def generate_visualization_report(
    df: pd.DataFrame,
    output_directory: Path,
) -> dict:
    """Generate every chart for a cleaned DataFrame and return their paths.

    This is the single entry point visualization callers should use — it
    hides the fact that there are (currently) four charts behind one call,
    so adding another chart later never touches the caller.

    Returns:
        Dictionary containing each chart's file path and embeddable HTML.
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
    )

    return {
        "revenue_by_product": product_chart,
        "revenue_by_customer": customer_chart,
        "product_distribution": product_distribution,
        "revenue_trend": revenue_trend,
    }