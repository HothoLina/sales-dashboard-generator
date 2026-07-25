from pathlib import Path

import pandas as pd


def load_excel_data(file_path: Path) -> tuple[pd.DataFrame, str]:
    """
    Load the first worksheet from a validated Excel workbook.

    Returns:
        tuple:
            DataFrame
            Worksheet name
    """

    excel_file = pd.ExcelFile(file_path)

    worksheet = excel_file.sheet_names[0]

    dataframe = pd.read_excel(
        file_path,
        sheet_name=worksheet,
    )

    return dataframe, worksheet