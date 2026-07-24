from pathlib import Path

import pandas as pd


def validate_excel_file(file_path: Path) -> None:
    """
    Validate an uploaded Excel workbook.

    Raises:
        ValueError: If the workbook is invalid.
    """

    try:
        with pd.ExcelFile(file_path) as excel_file:
            if not excel_file.sheet_names:
                raise ValueError(
                    "The workbook does not contain any worksheets."
                )

            has_data = False

            for sheet in excel_file.sheet_names:
                dataframe = pd.read_excel(
                    file_path,
                    sheet_name=sheet,
                )

                if not dataframe.empty:
                    has_data = True
                    break

            if not has_data:
                raise ValueError(
                    "The workbook does not contain any data."
                )

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            "The uploaded file is not a valid Excel workbook."
        ) from error