"""
Professional-level move execution with precise control
Handles any grid size and complex move sequences
"""
import pyautogui
import time
import logging
import cv2
import numpy as np
from typing import Tuple, List, Dict, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class MoveSequence:
    """Represents a sequence of moves to execute"""
    moves: List[Dict]
    expected_outcome: str
    priority: int
    requires_timing: bool = False


class ProfessionalMoveExecutor:
    """Professional-level move executor for any game configuration"""

    def __init__(self):
        """Initialize professional executor"""
        # Enhanced timing controls
        self.base_move_delay = 0.8
        self.drag_duration = 0.4
        self.precision_offset = 2  # Pixel precision for targeting

        # Move validation
        self.last_successful_move = None
        self.failed_moves_history = []

        # Professional settings
        self.human_like_timing = True
        self.adaptive_speed = True

        logger.info("Professional move executor initialized")

    def execute_move_sequence(self, sequence: MoveSequence, grid_config,
                              capture_system) -> Dict:
        """Execute a sequence of moves professionally"""
        try:
            results = []

            for i, move in enumerate(sequence.moves):
                logger.info(f"Executing move {i + 1}/{len(sequence.moves)}: {move}")

                # Pre-move validation
                if not self._validate_move_feasibility(move, grid_config):
                    logger.warning(f"Move {i + 1} failed feasibility check")
                    continue

                # Execute single move with professional timing
                result = self._execute_single_move_professional(
                    move, grid_config, capture_system
                )
                results.append(result)

                # Post-move validation and timing
                if result['success']:
                    self._post_move_timing(sequence.requires_timing)
                else:
                    logger.warning(f"Move {i + 1} execution failed")
                    break

            return {
                'success': all(r['success'] for r in results),
                'moves_executed': len(results),
                'results': results,
                'sequence_type': sequence.expected_outcome
            }

        except Exception as e:
            logger.error(f"Error executing move sequence: {e}")
            return {'success': False, 'error': str(e)}

    def _execute_single_move_professional(self, move: Dict, grid_config,
                                          capture_system) -> Dict:
        """Execute a single move with professional precision"""
        try:
            start_pos = move['start']
            end_pos = move['end']

            # Get precise screen coordinates
            start_coords = self._get_precise_coordinates(start_pos, grid_config)
            end_coords = self._get_precise_coordinates(end_pos, grid_config)

            if not start_coords or not end_coords:
                return {'success': False, 'error': 'Invalid coordinates'}

            # Pre-move screenshot for validation
            pre_screenshot = capture_system.capture_game_board()

            # Execute move with human-like precision
            success = self._perform_professional_drag(start_coords, end_coords)

            if success:
                # Wait for animations and effects
                self._wait_for_move_completion()

                # Post-move validation
                post_screenshot = capture_system.capture_game_board()
                move_validated = self._validate_move_execution(
                    pre_screenshot, post_screenshot, move
                )

                return {
                    'success': move_validated,
                    'start_coords': start_coords,
                    'end_coords': end_coords,
                    'execution_time': time.time()
                }
            else:
                return {'success': False, 'error': 'Drag operation failed'}

        except Exception as e:
            logger.error(f"Error in professional move execution: {e}")
            return {'success': False, 'error': str(e)}

    def _get_precise_coordinates(self, grid_pos: Tuple[int, int],
                                 grid_config) -> Optional[Tuple[int, int]]:
        """Get precise screen coordinates for grid position"""
        try:
            row, col = grid_pos

            # Calculate center of cell with precision offset
            x = grid_config.grid_bounds[0] + (col + 0.5) * grid_config.cell_width
            y = grid_config.grid_bounds[1] + (row + 0.5) * grid_config.cell_height

            # Add small random offset for human-like precision
            if self.human_like_timing:
                import random
                x += random.uniform(-self.precision_offset, self.precision_offset)
                y += random.uniform(-self.precision_offset, self.precision_offset)

            return (int(x), int(y))

        except Exception as e:
            logger.error(f"Error calculating coordinates: {e}")
            return None

    def _perform_professional_drag(self, start_coords: Tuple[int, int],
                                   end_coords: Tuple[int, int]) -> bool:
        """Perform drag operation with professional timing"""
        try:
            start_x, start_y = start_coords
            end_x, end_y = end_coords

            # Move to start position with slight pause
            pyautogui.moveTo(start_x, start_y, duration=0.1)
            time.sleep(0.05)

            # Press and hold
            pyautogui.mouseDown(button='left')
            time.sleep(0.05)

            # Drag to end position with natural curve if far
            distance = ((end_x - start_x) ** 2 + (end_y - start_y) ** 2) ** 0.5
            if distance > 100:
                # Add slight curve for long drags (more human-like)
                mid_x = (start_x + end_x) // 2 + (10 if distance > 150 else 0)
                mid_y = (start_y + end_y) // 2
                pyautogui.moveTo(mid_x, mid_y, duration=self.drag_duration / 2)
                pyautogui.moveTo(end_x, end_y, duration=self.drag_duration / 2)
            else:
                pyautogui.moveTo(end_x, end_y, duration=self.drag_duration)

            time.sleep(0.05)

            # Release
            pyautogui.mouseUp(button='left')

            return True

        except Exception as e:
            logger.error(f"Error in drag operation: {e}")
            return False

    def _wait_for_move_completion(self):
        """Wait for move animations and cascades to complete"""
        # Base delay for move animation
        time.sleep(self.base_move_delay)

        # Additional time for potential cascades
        if self.adaptive_speed:
            time.sleep(0.5)  # Allow for cascade effects

    def _validate_move_execution(self, pre_image: np.ndarray,
                                 post_image: np.ndarray, move: Dict) -> bool:
        """Validate that move was executed correctly"""
        try:
            # Simple validation - check if images are different
            if pre_image is None or post_image is None:
                return False

            # Calculate difference between before/after
            diff = cv2.absdiff(pre_image, post_image)
            diff_score = np.sum(diff) / (diff.shape[0] * diff.shape[1] * diff.shape[2])

            # If significant change occurred, move likely succeeded
            return diff_score > 10  # Threshold for "significant change"

        except Exception as e:
            logger.error(f"Error validating move: {e}")
            return False

    def _validate_move_feasibility(self, move: Dict, grid_config) -> bool:
        """Check if move is feasible given current grid configuration"""
        start_row, start_col = move['start']
        end_row, end_col = move['end']

        # Check bounds
        if not (0 <= start_row < grid_config.rows and 0 <= start_col < grid_config.cols):
            return False
        if not (0 <= end_row < grid_config.rows and 0 <= end_col < grid_config.cols):
            return False

        # Check if move is adjacent (only horizontal or vertical)
        row_diff = abs(end_row - start_row)
        col_diff = abs(end_col - start_col)

        if not ((row_diff == 1 and col_diff == 0) or (row_diff == 0 and col_diff == 1)):
            return False

        # Check if cells are not blocked
        if (start_row, start_col) in grid_config.blocked_cells:
            return False
        if (end_row, end_col) in grid_config.blocked_cells:
            return False

        return True

    def _post_move_timing(self, requires_special_timing: bool):
        """Handle post-move timing for professional play"""
        if requires_special_timing:
            time.sleep(1.0)  # Extra wait for special moves
        elif self.human_like_timing:
            import random
            # Random slight delay to appear more human
            time.sleep(random.uniform(0.1, 0.3))
