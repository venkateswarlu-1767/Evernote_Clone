
import os
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "change-this-secret-key"
    )

    DATABASE_URL = os.environ.get(
        "DATABASE_URL",
        ""
    ).strip()

    UPLOAD_FOLDER = os.path.join(
        BASE_DIR, "static", "uploads"
    )

    MAX_CONTENT_LENGTH = 20 * 1024 * 1024
