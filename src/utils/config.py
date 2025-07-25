"""
Configuration settings for Candy Crush AI
"""
import os
from pathlib import Path

# Project Paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SCREENSHOTS_DIR = DATA_DIR / "screenshots"
MODELS_DIR = DATA_DIR / "models"
TRAINING_IMAGES_DIR = DATA_DIR / "training_images"

# Ensure directories exist
SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)
TRAINING_IMAGES_DIR.mkdir(parents=True, exist_ok=True)

# Game Configuration
GAME_PLATFORM = "web"  # Options: "web", "mobile", "desktop"
GAME_URL = "https://king.com/game/candycrushsaga"
GRID_SIZE = (9, 9)  # Standard Candy Crush grid

# Computer Vision Settings
SCREENSHOT_REGION = None  # Will be set dynamically
CANDY_COLORS = {
    1: "red",
    2: "orange",
    3: "yellow",
    4: "green",
    5: "blue",
    6: "purple"
}

# AI Settings
MOVE_DELAY = 1.0  # Seconds between moves
MAX_THINKING_TIME = 5.0  # Maximum time to decide on a move
