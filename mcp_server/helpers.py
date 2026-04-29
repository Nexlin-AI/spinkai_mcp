"""Utility helpers for local serialization."""

import json
from typing import Any

from .logger import logger


def to_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, default=_serialize)


def error_json(msg: str) -> str:
    logger.error(msg)
    return json.dumps({"error": msg})


def _serialize(obj):
    if isinstance(obj, set):
        return sorted(obj)
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
