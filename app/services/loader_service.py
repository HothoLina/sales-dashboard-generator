from pathlib import Path

import pandas as pd


def load_excel_data(file_path: Path) -> tuple[pd.DataFrame, str]:
    """
    Load the first worksheet from a validated Excel workbook.
    """

    with pd.ExcelFile(file_path) as excel_file:
        worksheet = excel_file.sheet_names[0]

        dataframe = pd.read_excel(
            excel_file,
            sheet_name=worksheet,
        )

    return dataframe, worksheet