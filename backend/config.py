"""Settings, read from backend/.env (created on first run)."""
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

if not ENV_FILE.exists() and not os.getenv("JWT_SECRET"):
    template = (BASE_DIR / ".env.example").read_text(encoding="utf-8")
    ENV_FILE.write_text(
        template.replace("put-a-long-random-value-here", secrets.token_hex(32)),
        encoding="utf-8",
    )

load_dotenv(ENV_FILE)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "travel_packages")
JWT_SECRET = os.environ["JWT_SECRET"]
JWT_EXPIRES_HOURS = int(os.getenv("JWT_EXPIRES_HOURS", "24"))
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
UPLOAD_DIR = BASE_DIR / "uploads"
MAX_IMAGE_BYTES = 5 * 1024 * 1024
