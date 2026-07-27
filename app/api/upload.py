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

    return {
    "success": True,
    "filename": file.filename,
    "worksheet": result["worksheet"],
    "rows": result["rows"],
    "columns": result["columns"],
    "cleaning_report": result["cleaning_report"],
    "kpi_report": result["kpi_report"],
}
