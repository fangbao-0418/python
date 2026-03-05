"""Backward-compatible alias for task controller."""
from app.controllers.tasks import router

__all__ = ["router"]
