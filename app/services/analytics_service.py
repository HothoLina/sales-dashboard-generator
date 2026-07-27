import pandas as pd


REQUIRED_COLUMNS = {
    "Product",
    "Quantity",
    "Revenue",
    "Customer",
}


def validate_required_columns(df: pd.DataFrame) -> None:
    """
    Validate that all required columns exist.
    """

    missing = REQUIRED_COLUMNS - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {', '.join(sorted(missing))}"
        )


def calculate_total_revenue(df: pd.DataFrame) -> float:
    """
    Calculate total revenue.
    """
    return float(df["Revenue"].sum())


def calculate_total_orders(df: pd.DataFrame) -> int:
    """
    Calculate total number of orders.
    """
    return int(len(df))


def calculate_total_products_sold(df: pd.DataFrame) -> int:
    """
    Calculate total quantity sold.
    """
    return int(df["Quantity"].sum())


def calculate_average_order_value(df: pd.DataFrame) -> float:
    """
    Calculate average revenue per order.
    """
    return float(df["Revenue"].mean())


def calculate_best_selling_product(df: pd.DataFrame) -> str:
    """
    Return the product with the highest quantity sold.
    """

    validate_required_columns(df)

    if df.empty:
        raise ValueError(
            "Cannot determine best selling product from empty data."
        )

    valid_quantity = df["Quantity"].notna()
    if not valid_quantity.any():
        raise ValueError(
            "Cannot determine best selling product from the provided data."
        )

    grouped = (
        df[valid_quantity]
        .groupby("Product")["Quantity"]
        .sum()
    )

    if grouped.empty:
        raise ValueError(
            "Cannot determine best selling product from the provided data."
        )

    return grouped.idxmax()


def calculate_top_customer(df: pd.DataFrame) -> str:
    """
    Return the customer with the highest revenue.
    """
    validate_required_columns(df)

    if df.empty:
        raise ValueError(
            "Cannot determine top customer from empty data."
        )

    valid_revenue = df["Revenue"].notna()
    if not valid_revenue.any():
        raise ValueError(
            "Cannot determine top customer from the provided data."
        )

    grouped = (
        df[valid_revenue]
        .groupby("Customer")["Revenue"]
        .sum()
    )

    if grouped.empty:
        raise ValueError(
            "Cannot determine top customer from the provided data."
        )

    return grouped.idxmax()


def generate_kpi_report(df: pd.DataFrame) -> dict:
    """
    Generate all business KPIs.
    """
    print("Columns:", df.columns.tolist())
    print(df.head())

    validate_required_columns(df)

    return {
        "total_revenue": calculate_total_revenue(df),
        "total_orders": calculate_total_orders(df),
        "total_products_sold": calculate_total_products_sold(df),
        "average_order_value": calculate_average_order_value(df),
        "best_selling_product": calculate_best_selling_product(df),
        "top_customer": calculate_top_customer(df),
        
    }