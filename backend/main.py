"""Entry point kept at the old path so existing run instructions still work.

Run with: uvicorn main:app --reload --port 8000   (from the backend folder)
"""

from app.main import app  # noqa: F401

__all__ = ["app"]
