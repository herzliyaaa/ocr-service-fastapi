from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "OCR Service")
    ocr_lang: str = os.getenv("OCR_LANG", "en")
    ocr_enabled: bool = os.getenv("OCR_ENABLED", "true").strip().lower() in {"1", "true", "yes", "on"}
    upload_dir: Path = BASE_DIR / "uploads"
    mongo_uri: str = os.getenv("MONGO_URI") or os.getenv("MONGODB_URL") or os.getenv("DATABASE_URL", "")
    database_name: str = os.getenv("DATABASE", "ocr_service")
    secret_key: str = os.getenv("SECRET_KEY", "change-me")


settings = Settings()
settings.upload_dir.mkdir(parents=True, exist_ok=True)