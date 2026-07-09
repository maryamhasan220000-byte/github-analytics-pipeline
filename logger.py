import logging 
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
# THE CONSTANTS
# THE SETTINGSS , THE CONFIG 
LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "pipeline.log"
MAX_BYTES = 5* 1024 * 1024
BACKUP_COUNT = 3
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s"
DATE_FORMAT= "%Y-%m-%d %H:%M:%S"

def get_logger(name: str) -> logging.Logger:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger 
    logger.setLevel(logging.DEBUG)
    file_handler = RotatingFileHandler(
        LOG_FILE, 
        maxBytes=MAX_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    console_handler= logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger
