"""
Grid detection and analysis for Candy Crush AI - Complete Implementation
"""
import cv2
import numpy as np
import logging
import math
from typing import Tuple, List, Optional, Dict

from utils.config import GRID_DETECTION, GRID_SIZE

logger = logging.getLogger(__name__)

class GridAnalyzer:
    """Analyzes game board to detect and map the candy grid"""

    def __init__(self):
        """Initialize grid analyzer"""
        self.grid_size = GRID_SIZE
        self.cell_coordinates = None
        self.grid_bounds = None
        self.cell_size = None
        self.analysis_count = 0

        logger.info(f"Grid analyzer initialized for {self.grid_size} grid")

    def detect_grid(self, image: np.ndarray) -> Tuple[bool, Dict]:
        """Detect the candy grid in the preprocessed image"""
        try:
            self.analysis_count += 1
            logger.info(f"Starting grid detection (#{self.analysis_count})")

            # Try edge-based detection first
            grid_detected, grid_info = self._detect_grid_by_edges(image)

            if not grid_detected:
                # Fallback to uniform division
                logger.warning("Edge-based detection failed, using uniform division")
                grid_detected, grid_info = self._detect_grid_uniform(image)

            if grid_detected:
                self.cell_coordinates = grid_info['cell_coordinates']
                self.grid_bounds = grid_info['grid_bounds']
                self.cell_size = grid_info['average_cell_size']

                logger.info(f"Grid detection successful - Cell size: {self.cell_size}")
                return True, grid_info
            else:
                logger.error("Grid detection failed with all methods")
                return False, {}

        except Exception as e:
            logger.error(f"Error in grid detection: {e}")
            return False, {}

    def _detect_grid_by_edges(self, image: np.ndarray) -> Tuple[bool, Dict]:
        """Detect grid using edge detection and line detection"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)

            # Edge detection
            edges = cv2.Canny(blurred,
                            GRID_DETECTION.get("canny_low_threshold", 50),
                            GRID_DETECTION.get("canny_high_threshold", 150))

            # Detect lines using Hough Transform
            lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100,
                                  minLineLength=50, maxLineGap=10)

            if lines is None:
                return False, {}

            # Separate horizontal and vertical lines
            horizontal_lines = []
            vertical_lines = []

            for line in lines:
                x1, y1, x2, y2 = line[0]

                # Calculate angle
                angle = math.atan2(y2 - y1, x2 - x1) * 180 / math.pi

                if abs(angle) < 10:  # Nearly horizontal
                    horizontal_lines.append((y1 + y2) // 2)
                elif abs(abs(angle) - 90) < 10:  # Nearly vertical
                    vertical_lines.append((x1 + x2) // 2)

            # Remove duplicates and sort
            horizontal_lines = sorted(list(set(horizontal_lines)))
            vertical_lines = sorted(list(set(vertical_lines)))

            # Filter lines to get grid lines
            h_lines = self._filter_grid_lines(horizontal_lines, expected_count=10)
            v_lines = self._filter_grid_lines(vertical_lines, expected_count=10)

            if len(h_lines) >= 3 and len(v_lines) >= 3:
                # Generate cell coordinates
                cell_coords = self._generate_cell_coordinates(h_lines, v_lines)

                # Calculate grid bounds
                grid_bounds = (min(v_lines), min(h_lines),
                             max(v_lines) - min(v_lines),
                             max(h_lines) - min(h_lines))

                # Calculate average cell size
                avg_cell_width = (max(v_lines) - min(v_lines)) / (len(v_lines) - 1)
                avg_cell_height = (max(h_lines) - min(h_lines)) / (len(h_lines) - 1)
                avg_cell_size = (avg_cell_width + avg_cell_height) / 2

                grid_info = {
                    'cell_coordinates': cell_coords,
                    'grid_bounds': grid_bounds,
                    'horizontal_lines': h_lines,
                    'vertical_lines': v_lines,
                    'average_cell_size': avg_cell_size,
                    'detection_method': 'edge_based'
                }

                logger.info(f"Edge-based grid detection successful - {len(h_lines)}x{len(v_lines)} lines")
                return True, grid_info

            return False, {}

        except Exception as e:
            logger.error(f"Error in edge-based grid detection: {e}")
            return False, {}

    def _detect_grid_uniform(self, image: np.ndarray) -> Tuple[bool, Dict]:
        """Fallback method: divide image uniformly into grid"""
        try:
            height, width = image.shape[:2]

            # Calculate cell dimensions
            cell_width = width / self.grid_size[1]
            cell_height = height / self.grid_size[0]

            # Generate uniform grid lines
            v_lines = [int(i * cell_width) for i in range(self.grid_size[1] + 1)]
            h_lines = [int(i * cell_height) for i in range(self.grid_size[0] + 1)]

            # Generate cell coordinates
            cell_coords = self._generate_cell_coordinates(h_lines, v_lines)

            # Grid bounds
            grid_bounds = (0, 0, width, height)

            # Average cell size
            avg_cell_size = (cell_width + cell_height) / 2

            grid_info = {
                'cell_coordinates': cell_coords,
                'grid_bounds': grid_bounds,
                'horizontal_lines': h_lines,
                'vertical_lines': v_lines,
                'average_cell_size': avg_cell_size,
                'detection_method': 'uniform_division'
            }

            logger.info(f"Uniform grid division successful - Cell size: {avg_cell_size:.1f}")
            return True, grid_info

        except Exception as e:
            logger.error(f"Error in uniform grid detection: {e}")
            return False, {}

    def _filter_grid_lines(self, lines: List[int], expected_count: int) -> List[int]:
        """Filter detected lines to get the most likely grid lines"""
        if len(lines) <= expected_count:
            return lines

        # If we have too many lines, return the first expected_count
        if len(lines) < expected_count * 2:
            return lines[:expected_count]

        # Calculate spacing between consecutive lines
        spacings = [lines[i+1] - lines[i] for i in range(len(lines)-1)]
        median_spacing = np.median(spacings)

        # Filter lines with spacing close to median
        filtered_lines = [lines[0]]

        for i in range(1, len(lines)):
            spacing = lines[i] - filtered_lines[-1]
            if abs(spacing - median_spacing) / median_spacing < 0.3:
                filtered_lines.append(lines[i])

            if len(filtered_lines) >= expected_count:
                break

        return filtered_lines[:expected_count]

    def _generate_cell_coordinates(self, h_lines: List[int], v_lines: List[int]) -> Dict:
        """Generate coordinates for each cell in the grid"""
        cell_coords = {}

        for row in range(len(h_lines) - 1):
            for col in range(len(v_lines) - 1):
                x = v_lines[col]
                y = h_lines[row]
                width = v_lines[col + 1] - v_lines[col]
                height = h_lines[row + 1] - h_lines[row]

                cell_coords[(row, col)] = (x, y, width, height)

        return cell_coords

    def get_cell_center(self, row: int, col: int) -> Tuple[int, int]:
        """Get the center coordinates of a specific cell"""
        if self.cell_coordinates is None:
            raise ValueError("Grid not detected yet. Call detect_grid() first.")

        if (row, col) not in self.cell_coordinates:
            raise ValueError(f"Invalid cell coordinates: ({row}, {col})")

        x, y, width, height = self.cell_coordinates[(row, col)]
        center_x = x + width // 2
        center_y = y + height // 2

        return (center_x, center_y)

    def get_cell_region(self, row: int, col: int) -> Tuple[int, int, int, int]:
        """Get the bounding box of a specific cell"""
        if self.cell_coordinates is None:
            raise ValueError("Grid not detected yet. Call detect_grid() first.")

        if (row, col) not in self.cell_coordinates:
            raise ValueError(f"Invalid cell coordinates: ({row}, {col})")

        return self.cell_coordinates[(row, col)]

    def visualize_grid(self, image: np.ndarray, save_path: Optional[str] = None) -> np.ndarray:
        """Draw grid lines and cell numbers on the image for visualization"""
        try:
            if self.cell_coordinates is None:
                logger.warning("No grid detected for visualization")
                return image

            # Create a copy for drawing
            vis_image = image.copy()

            # Draw grid lines
            for (row, col), (x, y, width, height) in self.cell_coordinates.items():
                # Draw cell boundary
                cv2.rectangle(vis_image, (x, y), (x + width, y + height), (0, 255, 0), 1)

                # Draw cell center
                center_x, center_y = self.get_cell_center(row, col)
                cv2.circle(vis_image, (center_x, center_y), 3, (255, 0, 0), -1)

                # Draw cell coordinates
                cv2.putText(vis_image, f"{row},{col}",
                          (x + 5, y + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 255, 255), 1)

            # Save visualization if path provided
            if save_path:
                cv2.imwrite(save_path, vis_image)
                logger.info(f"Grid visualization saved to: {save_path}")

            return vis_image

        except Exception as e:
            logger.error(f"Error in grid visualization: {e}")
            return image

    def validate_grid(self) -> bool:
        """Validate that the detected grid is reasonable"""
        try:
            if self.cell_coordinates is None:
                return False

            # Check if we have the right number of cells
            expected_cells = self.grid_size[0] * self.grid_size[1]
            actual_cells = len(self.cell_coordinates)

            if actual_cells != expected_cells:
                logger.warning(f"Cell count mismatch: expected {expected_cells}, got {actual_cells}")
                return False

            logger.info("Grid validation passed")
            return True

        except Exception as e:
            logger.error(f"Error in grid validation: {e}")
            return False

    def get_grid_stats(self) -> Dict:
        """Get statistics about the detected grid"""
        if self.cell_coordinates is None:
            return {"status": "no_grid_detected"}

        return {
            "status": "grid_detected",
            "total_cells": len(self.cell_coordinates),
            "grid_bounds": self.grid_bounds,
            "analysis_count": self.analysis_count
        }
