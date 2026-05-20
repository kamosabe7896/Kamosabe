"""
Logger ayarları - dosyaya ve konsola yaz.
"""
import logging
import os
from pathlib import Path
from datetime import datetime


def setup_logger() -> logging.Logger:
    """Uygulama loglarını hazırlar."""
    log_dir = Path.home() / "KemosabeX5" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / f"kemosabe_{datetime.now():%Y%m%d_%H%M%S}.log"

    fmt = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    logging.basicConfig(
        level=logging.INFO,
        format=fmt,
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )

    # PyQt'nin gereksiz mesajlarını kıs
    logging.getLogger("PyQt6").setLevel(logging.WARNING)

    logger = logging.getLogger("kemosabe")
    logger.info("Log dosyası: %s", log_file)
    return logger
