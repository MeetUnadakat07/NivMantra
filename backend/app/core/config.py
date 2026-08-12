"""
Global Application Configuration Settings.
"""
import os
from typing import List


class Settings:
    PROJECT_NAME: str = "NivMantra Portfolio Intelligence API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

    # CORS Origins allowed
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost",
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
    ]



settings = Settings()
