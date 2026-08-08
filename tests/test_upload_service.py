from io import BytesIO

import pandas as pd
from fastapi import UploadFile

from app.config.settings import settings
from app.services.upload_service import save_uploaded_file


def test_save_uploaded_file_cleans_and_saves_workbook(tmp_path, monkeypatch):
    # Isolate every directory the pipeline touches so this test never
    # writes into the real project's data/ folder.
    raw_dir = tmp_path / "raw"
    cleaned_dir = tmp_path / "cleaned"
    reports_dir = tmp_path / "reports"
    charts_dir = tmp_path / "reports" / "charts"

    monkeypatch.setattr(settings, "RAW_DATA_DIR", raw_dir)
    monkeypatch.setattr(settings, "CLEANED_DATA_DIR", cleaned_dir)
    monkeypatch.setattr(settings, "REPORTS_DIR", reports_dir)
    monkeypatch.setattr(settings, "CHARTS_DIR", charts_dir)

    # Chart rendering (Kaleido/Chrome) and PDF generation are heavy,
    # slow, and depend on a browser being installed — not something a
    # "does the cleaning logic work" test should require. Stub them
    # with lightweight fakes that satisfy the same contract.
    def fake_generate_visualization_report(
        df, output_directory, trend_period="monthly"
    ):
        output_directory.mkdir(parents=True, exist_ok=True)
        fake_chart = {
            "path": "fake.html",
            "image": "fake.png",
            "html": "<div>fake</div>",
        }
        return {
            "revenue_by_product": fake_chart,
            "revenue_by_customer": fake_chart,
            "product_distribution": fake_chart,
            "revenue_trend": fake_chart,
        }

    def fake_generate_dashboard_report(**kwargs):
        output_path = kwargs["output_path"]
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text("<html>fake dashboard</html>", encoding="utf-8")
        return output_path

    def fake_generate_pdf_report(
        cleaning_report, kpi_report, quality_report, charts, output_path, **kwargs
    ):
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(b"%PDF-fake")
        return output_path

    monkeypatch.setattr(
        "app.services.upload_service.generate_visualization_report",
        fake_generate_visualization_report,
    )
    monkeypatch.setattr(
        "app.services.upload_service.generate_dashboard_report",
        fake_generate_dashboard_report,
    )
    monkeypatch.setattr(
        "app.services.upload_service.generate_pdf_report",
        fake_generate_pdf_report,
    )

    # Realistic sales-schema columns (Product/Customer/Revenue/Quantity)
    # are required — KPI, quality, and insights generation all depend
    # on these column names existing. Row 0 and row 1 are an exact
    # duplicate; row 2 is fully empty; column names and one text value
    # carry extra whitespace, to exercise every cleaning step.
    #
    # NOTE: the empty row is deliberately placed in the MIDDLE, not
    # last. A fully-blank trailing row isn't preserved by openpyxl when
    # writing to .xlsx — it falls outside the worksheet's detected
    # "used range" and silently disappears on the Excel round trip,
    # before the cleaning code ever sees it (verified: a trailing
    # all-None row written via to_excel() does not come back from
    # read_excel() at all). A blank row anywhere before the last row
    # survives correctly.
    dataframe = pd.DataFrame(
        {
            "  Product  ": ["Widget", "Widget", None, "Gadget"],
            "  Customer  ": [" Alice ", " Alice ", None, " Bob "],
            "  Revenue  ": [100, 100, None, 200],
            "  Quantity  ": [1, 1, None, 2],
        }
    )

    buffer = BytesIO()
    dataframe.to_excel(buffer, index=False, engine="openpyxl")
    buffer.seek(0)

    upload_file = UploadFile(filename="sales.xlsx", file=buffer)

    result = save_uploaded_file(upload_file)

    cleaned_path = cleaned_dir / result["path"].name

    assert cleaned_path.exists()
    assert result["rows"] == 2
    assert result["columns"] == 4
    assert result["cleaning_report"]["duplicates_removed"] == 1
    assert result["cleaning_report"]["empty_rows_removed"] == 1
    assert result["cleaning_report"]["columns_trimmed"] == 4
    assert result["cleaning_report"]["text_values_trimmed"] >= 2

    cleaned_dataframe = pd.read_excel(cleaned_path)
    assert cleaned_dataframe.columns.tolist() == [
        "Product",
        "Customer",
        "Revenue",
        "Quantity",
    ]

    # Sanity-check that the rest of the pipeline actually ran and
    # produced the shape the API contract now promises.
    assert "quality_report" in result
    assert "metadata" in result
    assert "executive_insights" in result
    assert "charts" in result
    assert "report" in result
    assert "pdf_report" in result
