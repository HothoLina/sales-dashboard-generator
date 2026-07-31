def _pluralize(count: int, noun: str) -> str:
    """'1 duplicate row' vs '2 duplicate rows'."""
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def _revenue_insight(kpi_report: dict) -> str:
    return (
        f"Revenue totaled ${kpi_report['total_revenue']:,.2f} "
        f"across {kpi_report['total_orders']:,} customer orders."
    )


def _product_insight(kpi_report: dict) -> str:
    return (
        f"{kpi_report['best_selling_product']} was the best-selling product "
        f"with {kpi_report['total_products_sold']:,} units sold."
    )


def _customer_insight(kpi_report: dict) -> str:
    return (
        f"{kpi_report['top_customer']} generated the highest customer revenue."
    )


def _cleaning_insight(cleaning_report: dict) -> str:
    duplicates = _pluralize(
        cleaning_report["duplicates_removed"],
        "duplicate row",
    )
    empty_rows = _pluralize(
        cleaning_report["empty_rows_removed"],
        "empty row",
    )
    return f"Data cleaning removed {duplicates} and {empty_rows}."


def _quality_insight(quality_report: dict) -> str:
    return (
        f"Overall data quality was rated {quality_report['grade']} "
        f"with a score of {quality_report['overall_score']}%."
    )


def _recommendation(quality_report: dict) -> str:
    score = quality_report["overall_score"]

    if score >= 90:
        return "The dataset is ready for business reporting."

    elif score >= 80:
        return "Minor data quality improvements are recommended."

    elif score >= 60:
        return "Review missing values and inconsistencies before making business decisions."

    else:
        return "Significant data quality issues should be addressed before analysis."


def generate_executive_insights(
    kpi_report: dict,
    cleaning_report: dict,
    quality_report: dict,
) -> list[str]:
    """
    Generate a concise, plain-language executive summary of the most
    important findings, so users see the key takeaways immediately
    instead of having to interpret charts and tables themselves.

    Returns:
        A list of insight sentences, e.g.:
            [
                "Revenue totaled $250,510.00 across 299 customer orders.",
                "Mouse was the best-selling product with 630 units sold.",
                "Alice generated the highest customer revenue.",
                "Data cleaning removed 29 duplicate rows and 1 empty row.",
                "Overall data quality was rated Good with a score of 94%.",
                "The dataset is ready for business reporting.",
            ]
    """

    return [
        _revenue_insight(kpi_report),
        _product_insight(kpi_report),
        _customer_insight(kpi_report),
        _cleaning_insight(cleaning_report),
        _quality_insight(quality_report),
        _recommendation(quality_report),
    ]