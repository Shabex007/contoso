"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "database": os.getenv("DB_NAME", "contoso"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
    "schema": os.getenv("DB_SCHEMA", "public"),
}

SQL_DIR = BASE_DIR / "sql"
REPORTS_DIR = BASE_DIR / "reports"
PHASE_1_REPORTS_DIR = REPORTS_DIR / "phase_1"
PHASE_2_REPORTS_DIR = REPORTS_DIR / "phase_2"
PHASE_3_REPORTS_DIR = REPORTS_DIR / "phase_3"
PHASE_4_REPORTS_DIR = REPORTS_DIR / "phase_4"
PHASE_5_REPORTS_DIR = REPORTS_DIR / "phase_5"
PHASE_6_REPORTS_DIR = REPORTS_DIR / "phase_6"
MODELS_DIR = BASE_DIR / "models"

for directory in (
    REPORTS_DIR,
    PHASE_1_REPORTS_DIR,
    PHASE_2_REPORTS_DIR,
    PHASE_3_REPORTS_DIR,
    PHASE_4_REPORTS_DIR,
    PHASE_5_REPORTS_DIR,
    PHASE_6_REPORTS_DIR,
    MODELS_DIR,
):
    directory.mkdir(parents=True, exist_ok=True)
