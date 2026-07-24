from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config.settings import settings

from app.api.upload import router as upload_router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    openapi_tags=[
        {
            "name": "Health",
            "description": "Application health and status checks.",
        },
        {
            "name": "Upload",
            "description": "Excel upload endpoint.",
        },
    ],
)


@app.exception_handler(ValueError)
async def value_error_exception_handler(
    request: Request,
    exc: ValueError,
):
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)},
    )


@app.get("/health", tags=["Health"])
def health():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


app.include_router(upload_router)