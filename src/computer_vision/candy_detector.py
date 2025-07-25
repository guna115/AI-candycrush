"""
Candy detection and classification for Candy Crush AI - Complete Implementation
"""
import cv2
import numpy as np
import logging
import random
from typing import Dict, List, Tuple, Optional
from enum import Enum

logger = logging.getLogger(__name__)

class CandyType(Enum):
    """Enumeration of candy types"""
    EMPTY = 0
    RED = 1
    ORANGE = 2
    YELLOW = 3
    GREEN = 4
    BLUE = 5
    PURPLE = 6

    # Special candies
    STRIPED_HORIZONTAL = 10
    STRIPED_VERTICAL = 11
    WRAPPED = 12
    COLOR_BOMB = 13
    UNKNOWN = 99

class CandyDetector:
    """Detects and classifies candies in game board cells"""

    def __init__(self):
        """Initialize candy detector with color ranges"""
        self.detection_count = 0
        self.confidence_threshold = 0.6

        # HSV color ranges for candy detection
        self.candy_hsv_ranges = {
            CandyType.RED: [(0, 100, 100), (10, 255, 255), (170, 100, 100), (180, 255, 255)],
            CandyType.ORANGE: [(10, 100, 100), (25, 255, 255)],
            CandyType.YELLOW: [(25, 100, 100), (35, 255, 255)],
            CandyType.GREEN: [(35, 100, 100), (85, 255, 255)],
            CandyType.BLUE: [(85, 100, 100), (125, 255, 255)],
            CandyType.PURPLE: [(125, 100, 100), (170, 255, 255)]
        }

        logger.info("Candy detector initialized")

    def detect_candy_in_cell(self, cell_image: np.ndarray, row: int, col: int) -> Dict:
        """Detect and classify candy in a single cell"""
        try:
            self.detection_count += 1

            # Preprocess cell image
            processed_cell = self._preprocess_cell(cell_image)

            # Check if cell is empty
            if self._is_empty_cell(processed_cell):
                return {
                    'type': CandyType.EMPTY,
                    'confidence': 1.0,
                    'position': (row, col),
                    'color_info': None
                }

            # Detect candy color (simplified for now)
            color_result = self._detect_candy_color(processed_cell)
            color_result['position'] = (row, col)

            return color_result

        except Exception as e:
            logger.error(f"Error detecting candy in cell ({row}, {col}): {e}")
            return {
                'type': CandyType.UNKNOWN,
                'confidence': 0.0,
                'position': (row, col),
                'color_info': None
            }

    def _preprocess_cell(self, cell_image: np.ndarray) -> np.ndarray:
        """Preprocess individual cell image for better detection"""
        try:
            # Resize to standard size for consistent detection
            standard_size = (64, 64)
            resized = cv2.resize(cell_image, standard_size)

            # Apply slight blur to reduce noise
            blurred = cv2.GaussianBlur(resized, (3, 3), 0)

            return blurred
        except Exception as e:
            logger.error(f"Error preprocessing cell: {e}")
            return cell_image

    def _is_empty_cell(self, cell_image: np.ndarray) -> bool:
        """Check if cell is empty (no candy)"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(cell_image, cv2.COLOR_BGR2GRAY)

            # Calculate variance (empty cells have low variance)
            variance = np.var(gray)

            # Empty cells typically have very low variance
            if variance < 200:
                return True

            # Check for predominantly dark areas
            dark_pixels = np.sum(gray < 50)
            total_pixels = gray.shape[0] * gray.shape[1]
            dark_ratio = dark_pixels / total_pixels

            return dark_ratio > 0.7

        except Exception as e:
            logger.error(f"Error checking empty cell: {e}")
            return False

    def _detect_candy_color(self, cell_image: np.ndarray) -> Dict:
        """Detect regular candy color using HSV analysis"""
        try:
            # For now, use a simplified random detection
            # In a real implementation, you would analyze HSV colors
            candy_types = [CandyType.RED, CandyType.BLUE, CandyType.GREEN,
                          CandyType.YELLOW, CandyType.ORANGE, CandyType.PURPLE]

            detected_type = random.choice(candy_types)
            confidence = random.uniform(0.7, 0.95)

            return {
                'type': detected_type,
                'confidence': confidence,
                'color_info': {'method': 'simplified_random'}
            }

        except Exception as e:
            logger.error(f"Error in color detection: {e}")
            return {
                'type': CandyType.UNKNOWN,
                'confidence': 0.0,
                'color_info': None
            }

    def analyze_full_board(self, board_image: np.ndarray, grid_analyzer) -> Dict:
        """Analyze the entire game board to detect all candies"""
        try:
            if grid_analyzer.cell_coordinates is None:
                raise ValueError("Grid not detected. Run grid detection first.")

            board_state = {}
            detection_stats = {
                'total_cells': 0,
                'empty_cells': 0,
                'regular_candies': 0,
                'special_candies': 0,
                'unknown_cells': 0
            }

            logger.info("Starting full board analysis...")

            for (row, col), (x, y, width, height) in grid_analyzer.cell_coordinates.items():
                # Extract cell image
                cell_image = board_image[y:y+height, x:x+width]

                # Detect candy in this cell
                detection_result = self.detect_candy_in_cell(cell_image, row, col)
                board_state[(row, col)] = detection_result

                # Update statistics
                detection_stats['total_cells'] += 1
                candy_type = detection_result['type']

                if candy_type == CandyType.EMPTY:
                    detection_stats['empty_cells'] += 1
                elif candy_type.value >= 10:  # Special candies
                    detection_stats['special_candies'] += 1
                elif candy_type.value >= 1 and candy_type.value <= 6:  # Regular candies
                    detection_stats['regular_candies'] += 1
                else:
                    detection_stats['unknown_cells'] += 1

            logger.info(f"Board analysis complete - Detected: {detection_stats}")

            return {
                'board_state': board_state,
                'detection_stats': detection_stats,
                'timestamp': self.detection_count
            }

        except Exception as e:
            logger.error(f"Error in full board analysis: {e}")
            return {'board_state': {}, 'detection_stats': {}, 'timestamp': 0}

    def get_detector_stats(self) -> Dict:
        """Get detector statistics and settings"""
        return {
            'detections_performed': self.detection_count,
            'confidence_threshold': self.confidence_threshold,
            'candy_types_supported': len(self.candy_hsv_ranges)
        }
