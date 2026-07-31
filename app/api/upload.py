from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.upload_service import save_uploaded_file

router = APIRouter(prefix="/upload", tags=["Upload"])


@router.post("/", response_model=dict[str, object])
def upload_excel(file: UploadFile = File(...)) -> dict[str, object]:
    try:
        result = save_uploaded_file(file)

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    # result["charts"] includes "figure" (a Plotly Figure object) and the
    # full inline chart "html" for building the dashboard/PDF — neither is
    # JSON-serializable / appropriate to send back in an API response, so
    # only "path" and "image" go out to the client.
    charts_summary = {
        name: {"path": data["path"], "image": data["image"]}
        for name, data in result["charts"].items()
    }

    return {
        "success": True,
        "filename": file.filename,
        "worksheet": result["worksheet"],
        "rows": result["rows"],
        "columns": result["columns"],
        "cleaning_report": result["cleaning_report"],
        "kpi_report": result["kpi_report"],
        "quality_report": result["quality_report"],
        "metadata": result["metadata"],
        "executive_insights": result["executive_insights"],
        "charts": charts_summary,
        "report": result["report"],
        "pdf_report": result["pdf_report"],
    }