"""
Configuration settings for Candy Crush AI - Complete Version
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
GAME_PLATFORM = "desktop"
GAME_EXECUTABLE = "CandyCrushSaga.exe"
GRID_SIZE = (9, 9)

# Desktop App Detection Settings
DESKTOP_APP_DETECTION = {
    "window_title_patterns": [
        "Candy Crush Saga",
        "Candy Crush",
        "King"
    ],
    "process_names": [
        "CandyCrushSaga.exe",
        "CandyCrushSoda.exe"
    ]
}

# Computer Vision Settings
SCREENSHOT_REGION = None
CANDY_COLORS = {
    1: "red",
    2: "orange",
    3: "yellow",
    4: "green",
    5: "blue",
    6: "purple"
}

# Grid Detection Settings
GRID_DETECTION = {
    "expected_grid_size": (9, 9),
    "cell_size_tolerance": 0.15,
    "min_cell_size": 30,
    "max_cell_size": 120,
    "canny_low_threshold": 50,
    "canny_high_threshold": 150,
    "min_game_area": 50000
}

# Image Processing Settings
IMAGE_PROCESSING = {
    "contrast_alpha": 1.2,
    "brightness_beta": 10,
    "blur_kernel_size": (3, 3),
    "clahe_clip_limit": 2.0,
    "clahe_tile_grid": (8, 8),
    "bilateral_d": 9,
    "bilateral_sigma_color": 75,
    "bilateral_sigma_space": 75,
    "canny_low_threshold": 50,
    "canny_high_threshold": 150
}

# AI Settings
MOVE_DELAY = 0.8
MAX_THINKING_TIME = 5.0
CAPTURE_FREQUENCY = 0.3

# Debug Settings
SAVE_DEBUG_SCREENSHOTS = True
DEBUG_SCREENSHOTS_LIMIT = 50
