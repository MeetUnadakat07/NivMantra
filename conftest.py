"""
Root-level pytest configuration.

Ensures required environment variables exist before the app modules are
imported during test collection, so `pytest` works out of the box in CI
and on a fresh clone without requiring a real `.env` file.

This ONLY sets safe defaults for the test session — it never overrides
values already present in the environment (e.g. from a real `.env`).
"""
import os

os.environ.setdefault("JWT_SECRET_KEY", "test-only-secret-do-not-use-in-production")
os.environ.setdefault("NIVMANTRA_DB_PATH", "sqlite:///./test_nivmantra.db")
