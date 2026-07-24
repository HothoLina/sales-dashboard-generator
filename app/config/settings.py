from pathlib import Path

from dotenv import load_dotenv
import os

load_dotenv()


class Settings:
    APP_NAME = os.getenv("APP_NAME", "Sales Analytics Dashboard Generator")
    APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
    DEBUG = os.getenv("DEBUG", "False") == "True"

    MAX_UPLOAD_SIZE_MB = int(
        os.getenv("MAX_UPLOAD_SIZE_MB", 25)
    )

    RAW_DATA_DIR = Path(
        os.getenv("RAW_DATA_DIR", "data/raw")
    )

    CLEANED_DATA_DIR = Path(
        os.getenv("CLEANED_DATA_DIR", "data/cleaned")
    )

    REPORTS_DIR = Path(
        os.getenv("REPORTS_DIR", "data/reports")
    )

    LOG_DIR = Path(
        os.getenv("LOG_DIR", "logs")
    )


settings = Settings()