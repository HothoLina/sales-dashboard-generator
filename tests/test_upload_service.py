from io import BytesIO

import pandas as pd
from fastapi import UploadFile

from app.config import settings
from app.services.upload_service import save_uploaded_file


def test_save_uploaded_file_cleans_and_saves_workbook(tmp_path, monkeypatch):
    raw_dir = tmp_path / "raw"
    cleaned_dir = tmp_path / "cleaned"
    monkeypatch.setattr(settings, "RAW_DATA_DIR", raw_dir)
    monkeypatch.setattr(settings, "CLEANED_DATA_DIR", cleaned_dir)

    dataframe = pd.DataFrame(
        {
            "  Region  ": [" North ", "North", " South ", ""],
            "  Sales  ": [100, 100, 200, None],
        }
    )
    dataframe.loc[3] = [None, None]

    buffer = BytesIO()
    dataframe.to_excel(buffer, index=False, engine="openpyxl")
    buffer.seek(0)

    upload_file = UploadFile(filename="sales.xlsx", file=buffer)

    result = save_uploaded_file(upload_file)

    cleaned_path = cleaned_dir / "sales.xlsx"

    assert cleaned_path.exists()
    assert result["rows"] == 2
    assert result["columns"] == 2
    assert result["cleaning_report"]["duplicates_removed"] == 1
    assert result["cleaning_report"]["empty_rows_removed"] == 1
    assert result["cleaning_report"]["columns_trimmed"] == 2
    assert result["cleaning_report"]["text_values_trimmed"] >= 2

    cleaned_dataframe = pd.read_excel(cleaned_path)
    assert cleaned_dataframe.columns.tolist() == ["Region", "Sales"]
