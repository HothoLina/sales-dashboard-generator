import pandas as pd


def calculate_completeness(df: pd.DataFrame) -> int:
    """
    Calculate the percentage of non-missing cells.
    """

    total_cells = df.shape[0] * df.shape[1]

    if total_cells == 0:
        return 100

    filled_cells = df.notna().sum().sum()

    return round((filled_cells / total_cells) * 100)


def calculate_duplicate_score(
    cleaning_report: dict,
) -> int:
    """
    Calculate a score based on duplicate removal.
    """

    rows_before = cleaning_report["rows_before_cleaning"]

    duplicates = cleaning_report["duplicates_removed"]

    if rows_before == 0:
        return 100

    score = 100 - ((duplicates / rows_before) * 100)

    return max(0, round(score))


def calculate_standardization_score(
    cleaning_report: dict,
) -> int:
    """
    Score based on column and text normalization.
    """

    issues = (
        cleaning_report["columns_trimmed"]
        + cleaning_report["text_values_trimmed"]
    )

    score = 100 - min(issues, 20)

    return max(score, 0)


def calculate_missing_value_score(
    df: pd.DataFrame,
) -> int:
    """
    Score based on missing values.
    """

    return calculate_completeness(df)


def calculate_consistency_score() -> int:
    """
    Placeholder consistency score.

    Later we'll inspect data types,
    invalid dates,
    invalid numeric values, etc.
    """

    return 95


def generate_quality_report(
    df: pd.DataFrame,
    cleaning_report: dict,
) -> dict:
    """
    Generate a commercial-style data quality report.
    """

    completeness = calculate_completeness(df)

    duplicate_score = calculate_duplicate_score(
        cleaning_report
    )

    standardization = calculate_standardization_score(
        cleaning_report
    )

    missing = calculate_missing_value_score(df)

    consistency = calculate_consistency_score()

    overall = round(
        (
            completeness
            + duplicate_score
            + standardization
            + missing
            + consistency
        )
        / 5
    )

    if overall >= 95:
        grade = "Excellent"

    elif overall >= 85:
        grade = "Good"

    elif overall >= 70:
        grade = "Fair"

    else:
        grade = "Poor"

    return {
        "overall_score": overall,
        "grade": grade,
        "completeness": completeness,
        "duplicates": duplicate_score,
        "standardization": standardization,
        "missing_values": missing,
        "consistency": consistency,
    }