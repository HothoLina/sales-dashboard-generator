import pandas as pd


def remove_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    Remove duplicate rows.

    Returns:
        tuple:
            Cleaned DataFrame
            Number of duplicates removed
    """
    before = len(df)

    cleaned_df = df.drop_duplicates()

    removed = before - len(cleaned_df)

    return cleaned_df, removed


def remove_empty_rows(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    Remove rows where every column is empty.

    Returns:
        tuple:
            Cleaned DataFrame
            Number of empty rows removed
    """
    before = len(df)

    cleaned_df = df.dropna(how="all")

    removed = before - len(cleaned_df)

    return cleaned_df, removed


def trim_column_names(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    Remove leading and trailing whitespace from column names.

    Returns:
        tuple:
            Cleaned DataFrame
            Number of column names modified
    """
    original_columns = list(df.columns)

    cleaned_df = df.copy()

    cleaned_df.columns = [
        str(column).strip()
        for column in cleaned_df.columns
    ]

    trimmed = sum(
        old != new
        for old, new in zip(original_columns, cleaned_df.columns)
    )

    return cleaned_df, trimmed


def trim_text_values(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    Remove leading and trailing whitespace from text values only.

    Returns:
        tuple:
            Cleaned DataFrame
            Number of text values modified
    """
    cleaned_df = df.copy()

    trimmed = 0

    object_columns = cleaned_df.select_dtypes(include=["object"]).columns

    for column in object_columns:

        cleaned_df[column] = cleaned_df[column].apply(
            lambda value: value.strip()
            if isinstance(value, str)
            else value
        )

        original_series = df[column]

        cleaned_series = cleaned_df[column]

        trimmed += (
            (original_series != cleaned_series)
            & original_series.notna()
        ).sum()

    return cleaned_df, int(trimmed)


def clean_dataframe(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, dict]:
    """
    Execute the complete cleaning pipeline.

    Cleaning Steps:
        1. Remove duplicate rows
        2. Remove completely empty rows
        3. Trim column names
        4. Trim text values

    Returns:
        tuple:
            Cleaned DataFrame
            Cleaning report
    """

    working_df = df.copy()

    report = {}

    working_df, duplicates_removed = remove_duplicates(
        working_df
    )

    report["duplicates_removed"] = duplicates_removed

    working_df, empty_rows_removed = remove_empty_rows(
        working_df
    )

    report["empty_rows_removed"] = empty_rows_removed

    working_df, columns_trimmed = trim_column_names(
        working_df
    )

    report["columns_trimmed"] = columns_trimmed

    working_df, text_values_trimmed = trim_text_values(
        working_df
    )

    report["text_values_trimmed"] = text_values_trimmed

    return working_df, report