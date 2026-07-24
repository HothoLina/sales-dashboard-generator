from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.upload_service import save_uploaded_file

router = APIRouter(prefix="/upload", tags=["Upload"])


@router.post("/")
def upload_excel(file: UploadFile = File(...)):
    try:
        saved_path = save_uploaded_file(file)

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
        "saved_to": str(saved_path),
    }