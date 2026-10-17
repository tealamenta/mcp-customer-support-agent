"""Console + daily file logging under ``logs/``."""

import logging
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

LOG_DIR = Path(os.getenv("LOG_DIR", "logs"))
LOG_DIR.mkdir(parents=True, exist_ok=True)


def setup_logging(name: str = "agent") -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if logger.handlers:  # already configured (e.g. called twice in tests)
        return logger

    console = logging.StreamHandler(sys.stdout)
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)s - %(message)s"))

    log_file = LOG_DIR / f"{name}_{datetime.now(UTC).strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)s [%(name)s] - %(message)s"))

    logger.addHandler(console)
    logger.addHandler(file_handler)

    return logger


logger = setup_logging()
