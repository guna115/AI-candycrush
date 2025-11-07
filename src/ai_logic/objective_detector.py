"""
Level objective detection and goal-oriented strategy system
Recognizes different level types and adapts strategy accordingly
"""
import cv2
import numpy as np
import logging
from typing import Dict, List, Optional, Union
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class LevelType(Enum):
    """Different types of Candy Crush levels"""
    SCORE_TARGET = "score_target"  # Reach target score
    INGREDIENT_DROP = "ingredient_drop"  # Drop ingredients to bottom
    JELLY_CLEAR = "jelly_clear"  # Clear all jelly
    ORDER_FULFILLMENT = "order_fulfillment"  # Collect specific candies
    TIME_LIMIT = "time_limit"  # Beat level within time
    MOVES_LIMIT = "moves_limit"  # Beat level within moves
    MIXED_OBJECTIVES = "mixed_objectives"  # Multiple goals


@dataclass
class LevelObjective:
    """Represents a level's objectives"""
    level_type: LevelType
    target_score: Optional[int] = None
    moves_remaining: Optional[int] = None
    time_remaining: Optional[int] = None
    ingredients_remaining: Optional[int] = None
    jelly_tiles_remaining: Optional[int] = None
    candy_orders: Optional[Dict[str, int]] = None  # {"red": 10, "blue": 15}
    special_requirements: Optional[List[str]] = None


class ObjectiveDetector:
    """Detects and tracks level objectives"""

    def __init__(self):
        """Initialize objective detector"""
        self.current_objective = None
        self.objective_history = []

    def detect_level_objectives(self, game_screen: np.ndarray) -> Optional[LevelObjective]:
        """Detect current level objectives from game screen"""
        try:
            # Extract UI areas that contain objective information
            objective_areas = self._extract_objective_ui(game_screen)

            # Analyze different UI elements
            level_type = self._detect_level_type(objective_areas)
            moves_remaining = self._detect_moves_remaining(objective_areas)
            target_score = self._detect_target_score(objective_areas)

            # Create objective object
            objective = LevelObjective(
                level_type=level_type,
                target_score=target_score,
                moves_remaining=moves_remaining
            )

            self.current_objective = objective
            return objective

        except Exception as e:
            logger.error(f"Error detecting objectives: {e}")
            return None

    def _extract_objective_ui(self, image: np.ndarray) -> Dict[str, np.ndarray]:
        """Extract UI areas containing objective information"""
        h, w = image.shape[:2]

        # Common UI areas in Candy Crush
        ui_areas = {
            'top_bar': image[0:int(h * 0.15), :],  # Score, moves
            'left_panel': image[:, 0:int(w * 0.2)],  # Objectives panel
            'right_panel': image[:, int(w * 0.8):],  # Lives, boosters
            'bottom_bar': image[int(h * 0.85):, :]  # Shuffle, pause
        }

        return ui_areas

    def _detect_level_type(self, ui_areas: Dict[str, np.ndarray]) -> LevelType:
        """Detect the type of level from UI elements"""
        try:
            # Look for specific UI indicators
            top_bar = ui_areas['top_bar']
            left_panel = ui_areas['left_panel']

            # Simple heuristic - would be more sophisticated with OCR
            # Look for characteristic colors/shapes of different level types

            # Check for ingredient indicators (cherries, nuts icons)
            if self._has_ingredient_indicators(left_panel):
                return LevelType.INGREDIENT_DROP

            # Check for jelly patterns
            if self._has_jelly_indicators(left_panel):
                return LevelType.JELLY_CLEAR

            # Check for order indicators (candy collection goals)
            if self._has_order_indicators(left_panel):
                return LevelType.ORDER_FULFILLMENT

            # Default to score target
            return LevelType.SCORE_TARGET

        except Exception as e:
            logger.error(f"Error detecting level type: {e}")
            return LevelType.SCORE_TARGET

    def _has_ingredient_indicators(self, panel: np.ndarray) -> bool:
        """Check for ingredient drop level indicators"""
        # Look for cherry/nut-like circular objects
        gray = cv2.cvtColor(panel, cv2.COLOR_BGR2GRAY)
        circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, 1, 20,
                                   param1=50, param2=30, minRadius=10, maxRadius=30)
        return circles is not None and len(circles[0]) > 0

    def _has_jelly_indicators(self, panel: np.ndarray) -> bool:
        """Check for jelly clear level indicators"""
        # Look for jelly-like translucent overlays (specific color ranges)
        hsv = cv2.cvtColor(panel, cv2.COLOR_BGR2HSV)
        # Jelly often appears as light blue/purple overlays
        jelly_mask = cv2.inRange(hsv, (100, 50, 100), (140, 255, 255))
        return np.sum(jelly_mask) > 500  # Arbitrary threshold

    def _has_order_indicators(self, panel: np.ndarray) -> bool:
        """Check for order fulfillment level indicators"""
        # Look for numbered candy icons
        # This would typically require OCR for the numbers
        return False  # Simplified for now

    def _detect_moves_remaining(self, ui_areas: Dict[str, np.ndarray]) -> Optional[int]:
        """Detect remaining moves from UI"""
        # This would require OCR to read the moves number
        # For now, return a default estimate
        return 30  # Placeholder

    def _detect_target_score(self, ui_areas: Dict[str, np.ndarray]) -> Optional[int]:
        """Detect target score from UI"""
        # This would require OCR to read the score
        # For now, return a default estimate
        return 50000  # Placeholder
