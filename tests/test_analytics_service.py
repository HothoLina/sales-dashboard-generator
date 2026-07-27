import pandas as pd

from app.services.analytics_service import (
    calculate_best_selling_product,
    calculate_top_customer,
)


def test_calculate_best_selling_product_raises_for_empty_dataframe():
    df = pd.DataFrame(
        columns=["Product", "Quantity", "Revenue", "Customer"]
    )

    try:
        calculate_best_selling_product(df)
        assert False, "Expected ValueError for empty DataFrame"
    except ValueError as error:
        assert "Cannot determine best selling product" in str(error)


def test_calculate_top_customer_raises_for_empty_dataframe():
    df = pd.DataFrame(
        columns=["Product", "Quantity", "Revenue", "Customer"]
    )

    try:
        calculate_top_customer(df)
        assert False, "Expected ValueError for empty DataFrame"
    except ValueError as error:
        assert "Cannot determine top customer" in str(error)


def test_calculate_best_selling_product_raises_for_all_nan_quantities():
    df = pd.DataFrame(
        {
            "Product": ["A", "B"],
            "Quantity": [None, None],
            "Revenue": [10, 20],
            "Customer": ["X", "Y"],
        }
    )

    try:
        calculate_best_selling_product(df)
        assert False, "Expected ValueError for all-NaN quantities"
    except ValueError as error:
        assert "Cannot determine best selling product" in str(error)


def test_calculate_top_customer_raises_for_all_nan_revenue():
    df = pd.DataFrame(
        {
            "Product": ["A", "B"],
            "Quantity": [1, 2],
            "Revenue": [None, None],
            "Customer": ["X", "Y"],
        }
    )

    try:
        calculate_top_customer(df)
        assert False, "Expected ValueError for all-NaN revenue"
    except ValueError as error:
        assert "Cannot determine top customer" in str(error)
