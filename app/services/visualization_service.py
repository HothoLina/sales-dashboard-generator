from pathlib import Path

import pandas as pd
import plotly.express as px


def generate_revenue_by_product_chart(
    df: pd.DataFrame,
    output_path: Path,
) -> Path:
    """
    Generate an interactive revenue-by-product bar chart.

    Returns:
        Path to the generated HTML file.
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
        title="Revenue by Product",
        text_auto=True,
    )

    figure.update_layout(
        xaxis_title="Product",
        yaxis_title="Revenue",
    )

    figure.write_html(output_path)

    return output_path


def generate_revenue_by_customer_chart(
    df: pd.DataFrame,
    output_path: Path,
) -> Path:
    """
    Generate an interactive revenue-by-customer bar chart.

    Returns:
        Path to the generated HTML file.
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
        title="Revenue by Customer",
        text_auto=True,
    )

    figure.update_layout(
        xaxis_title="Customer",
        yaxis_title="Revenue",
    )

    figure.write_html(output_path)

    return output_path


def generate_visualization_report(
    df: pd.DataFrame,
    output_directory: Path,
) -> dict:
    """
    Generate every chart for a cleaned DataFrame and return their paths.

    This is the single entry point visualization callers should use —
    it hides the fact that there are (currently) three charts behind
    one call, so adding a fourth chart later never touches the caller.

    Returns:
        dict mapping chart name -> path to the generated HTML file (as str).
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

    return {
        "revenue_by_product": str(product_chart),
        "revenue_by_customer": str(customer_chart),
        "product_distribution": str(product_distribution),
    }


def generate_product_distribution_chart(
    df: pd.DataFrame,
    output_path: Path,
) -> Path:
    """
    Generate an interactive product-distribution pie chart, based on
    total quantity sold per product.

    Returns:
        Path to the generated HTML file.
    """

    distribution = (
        df.groupby("Product", as_index=False)["Quantity"]
        .sum()
    )

    figure = px.pie(
        distribution,
        names="Product",
        values="Quantity",
        title="Product Distribution",
    )

    figure.write_html(output_path)

    return output_path