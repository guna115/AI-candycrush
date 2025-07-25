"""
Utility functions for the Candy Crush AI project
"""
import logging
import os
from datetime import datetime
from pathlib import Path

from .config import PROJECT_ROOT


def setup_logging():
    """Set up logging configuration"""
    log_dir = PROJECT_ROOT / "logs"
    log_dir.mkdir(exist_ok=True)

    log_filename = f"candycrush_ai_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    log_path = log_dir / log_filename

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_path),
            logging.StreamHandler()
        ]
    )

    logger = logging.getLogger(__name__)
    logger.info(f"Logging initialized. Log file: {log_path}")
    return logger


def validate_environment():
    """Validate that all required dependencies are available"""
    required_packages = [
        'cv2', 'numpy', 'PIL', 'selenium',
        'matplotlib', 'pandas'
    ]

    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        raise ImportError(f"Missing required packages: {missing_packages}")

    return True
