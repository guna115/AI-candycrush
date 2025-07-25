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


# Add these functions to the existing helpers.py file

def open_candy_crush_web():
    """Open Candy Crush in web browser for testing"""
    import webbrowser
    from .config import GAME_URL

    logger = logging.getLogger(__name__)
    logger.info(f"Opening Candy Crush at: {GAME_URL}")
    webbrowser.open(GAME_URL)

    print("🍭 Opening Candy Crush in your default browser...")
    print("⏳ Please wait for the game to load completely")
    print("📍 Position the game window where you want it")
    return True


def setup_game_environment():
    """Set up the game environment for testing"""
    print("🎮 Setting up Candy Crush game environment...")
    print("\nSteps to follow:")
    print("1. 🌐 Open Candy Crush in your browser")
    print("2. 🔧 Log in to your account (if needed)")
    print("3. 📱 Navigate to a level (any level is fine)")
    print("4. 🎯 Position the game in a visible area of your screen")
    print("5. ✨ Make sure the game board is fully visible")
    print("\nPress Enter when ready to continue...")
    input()
    return True


def cleanup_old_screenshots(max_files: int = 50):
    """Clean up old screenshot files"""
    from .config import SCREENSHOTS_DIR

    try:
        screenshot_files = list(SCREENSHOTS_DIR.glob("*.png"))
        screenshot_files.sort(key=lambda x: x.stat().st_mtime)

        if len(screenshot_files) > max_files:
            files_to_delete = screenshot_files[:-max_files]
            for file_path in files_to_delete:
                file_path.unlink()

            logger.info(f"Cleaned up {len(files_to_delete)} old screenshots")

    except Exception as e:
        logger.error(f"Error cleaning screenshots: {e}")
