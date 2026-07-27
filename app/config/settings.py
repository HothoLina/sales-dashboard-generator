import os
from pathlib import Path
from dotenv import load_dotenv

# 1. Load the environment variables from your .env file
load_dotenv()

# 2. Define the Settings class
class Settings:
    APP_NAME = os.getenv("APP_NAME", "Sales Analytics Dashboard Generator")
    APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
    DEBUG = os.getenv("DEBUG", "False") == "True"
    MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", 25))
    
    # Define a base data directory to fix the DATA_DIR error
    BASE_DIR = Path(".")
    DATA_DIR = BASE_DIR / "data"
    
    # Define your paths using the base directories
    RAW_DATA_DIR = Path(os.getenv("RAW_DATA_DIR", "data/raw"))
    CLEANED_DATA_DIR = Path(os.getenv("CLEANED_DATA_DIR", "data/cleaned"))
    LOG_DIR = Path(os.getenv("LOG_DIR", "logs"))
    
    # Safely create reports and charts subdirectories
    REPORTS_DIR = Path(os.getenv("REPORTS_DIR", DATA_DIR / "reports"))
    CHARTS_DIR = REPORTS_DIR / "charts"

# 3. Initialize your settings object
settings = Settings()

# 4. Use the initialized object to safely create the directory
settings.CHARTS_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

print(f"Successfully created directory at: {settings.CHARTS_DIR.resolve()}")
