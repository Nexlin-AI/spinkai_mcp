"""Logger setup — file (rotating) + console."""

import logging
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler

from .config import LOG_DIR, PROJECT_NAME, PROJECT_VERSION

LOG_DIR.mkdir(parents=True, exist_ok=True)

_start_time = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
_log_filename = f"{PROJECT_NAME}_{PROJECT_VERSION}_{_start_time}.log"

logger = logging.getLogger("spinkai_mcp")
logger.setLevel(logging.DEBUG)

_file_handler = RotatingFileHandler(
    LOG_DIR / _log_filename,
    maxBytes=10 * 1024 * 1024,
    backupCount=5,
    encoding="utf-8",
)
_file_handler.setLevel(logging.DEBUG)
_file_handler.setFormatter(logging.Formatter(
    "%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
))

_console_handler = logging.StreamHandler()
_console_handler.setLevel(logging.INFO)
_console_handler.setFormatter(logging.Formatter("%(levelname)-8s | %(message)s"))

logger.addHandler(_file_handler)
logger.addHandler(_console_handler)
