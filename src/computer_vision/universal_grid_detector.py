"""
Universal grid detection for any Candy Crush level configuration
Handles various grid sizes, shapes, and special level layouts
"""
import cv2
import numpy as np
import logging
from typing import Tuple, Dict, List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class GridConfiguration:
    """Configuration for detected grid"""
    rows: int
    cols: int
    cell_width: float
    cell_height: float
    grid_bounds: Tuple[int, int, int, int]  # x, y, width, height
    blocked_cells: List[Tuple[int, int]]  # Non-playable cells
    special_areas: Dict[str, List[Tuple[int, int]]]  # Chocolate, licorice, etc.


class UniversalGridDetector:
    """Detects any type of Candy Crush grid configuration"""

    def __init__(self):
        """Initialize universal grid detector"""
        self.last_detected_config = None
        self.detection_confidence = 0.0

    def detect_any_grid(self, image: np.ndarray) -> Optional[GridConfiguration]:
        """Detect grid of any size and configuration"""
        try:
            # Method 1: Try common grid sizes first
            for rows in range(6, 15):  # 6x6 to 14x14
                for cols in range(6, 15):
                    config = self._test_grid_size(image, rows, cols)
                    if config and self._validate_grid_config(config, image):
                        logger.info(f"Detected {rows}x{cols} grid")
                        self.last_detected_config = config
                        return config

            # Method 2: Advanced edge detection for irregular grids
            return self._detect_irregular_grid(image)

        except Exception as e:
            logger.error(f"Error in universal grid detection: {e}")
            return None

    def _test_grid_size(self, image: np.ndarray, rows: int, cols: int) -> Optional[GridConfiguration]:
        """Test specific grid size"""
        h, w = image.shape[:2]

        # Calculate expected cell size
        cell_height = h / rows
        cell_width = w / cols

        # Check if cells are reasonable size (20-120 pixels)
        if not (20 <= cell_width <= 120 and 20 <= cell_height <= 120):
            return None

        # Look for grid lines or candy patterns
        if self._detect_grid_pattern(image, rows, cols, cell_width, cell_height):
            return GridConfiguration(
                rows=rows,
                cols=cols,
                cell_width=cell_width,
                cell_height=cell_height,
                grid_bounds=(0, 0, w, h),
                blocked_cells=[],
                special_areas={}
            )

        return None

    def _detect_grid_pattern(self, image: np.ndarray, rows: int, cols: int,
                             cell_w: float, cell_h: float) -> bool:
        """Detect if image matches expected grid pattern"""
        try:
            # Sample key points in the grid
            sample_points = []
            for r in range(1, rows - 1, 2):  # Sample every other row/col
                for c in range(1, cols - 1, 2):
                    x = int(c * cell_w + cell_w / 2)
                    y = int(r * cell_h + cell_h / 2)
                    sample_points.append((x, y))

            # Check if sample points contain candy-like colors
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            candy_colors_found = 0

            for x, y in sample_points:
                if 0 <= x < image.shape[1] and 0 <= y < image.shape[0]:
                    pixel_hsv = hsv[y, x]
                    if self._is_candy_color(pixel_hsv):
                        candy_colors_found += 1

            # If enough candy colors found, likely a valid grid
            return candy_colors_found >= len(sample_points) * 0.6

        except Exception as e:
            logger.error(f"Error detecting grid pattern: {e}")
            return False

    def _is_candy_color(self, hsv_pixel: np.ndarray) -> bool:
        """Check if pixel represents a candy color"""
        h, s, v = hsv_pixel

        # Candy colors typically have good saturation and brightness
        return s > 50 and v > 50

    def _detect_irregular_grid(self, image: np.ndarray) -> Optional[GridConfiguration]:
        """Detect irregular or special-shaped grids"""
        # For now, return None - this would be implemented for very complex levels
        return None

    def _validate_grid_config(self, config: GridConfiguration, image: np.ndarray) -> bool:
        """Validate that detected configuration makes sense"""
        # Check grid bounds are reasonable
        if config.rows < 6 or config.cols < 6:
            return False
        if config.rows > 14 or config.cols > 14:
            return False

        # Check cell sizes are reasonable
        if config.cell_width < 20 or config.cell_height < 20:
            return False
        if config.cell_width > 120 or config.cell_height > 120:
            return False

        return True
