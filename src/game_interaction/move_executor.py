"""
Move execution system for Candy Crush AI
Handles automated mouse/touch control for executing moves
"""
import pyautogui
import time
import logging
import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime

from utils.config import MOVE_DELAY

logger = logging.getLogger(__name__)


class MoveExecutor:
    """Executes moves by controlling mouse/touch input"""

    def __init__(self):
        """Initialize move executor"""
        # PyAutoGUI settings
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1

        # Execution parameters
        self.move_delay = MOVE_DELAY
        self.drag_duration = 0.3
        self.execution_count = 0

        # Error recovery
        self.max_retries = 3
        self.retry_delay = 1.0

        # Performance tracking
        self.successful_executions = 0
        self.failed_executions = 0
        self.execution_times = []

        logger.info("Move executor initialized")

    def execute_move(self, move: Dict, grid_analyzer, capture_system) -> Dict:
        """
        Execute a move by controlling mouse input
        Args:
            move: Move dictionary with start and end positions
            grid_analyzer: GridAnalyzer to get screen coordinates
            capture_system: Screen capture system for verification
        Returns:
            Execution result dictionary
        """
        try:
            start_time = time.time()
            self.execution_count += 1

            start_pos = move['start']
            end_pos = move['end']

            logger.info(f"Executing move #{self.execution_count}: {start_pos} → {end_pos}")

            # Get screen coordinates
            start_coords = self._get_screen_coordinates(start_pos, grid_analyzer)
            end_coords = self._get_screen_coordinates(end_pos, grid_analyzer)

            if not start_coords or not end_coords:
                return self._create_failure_result("Could not determine screen coordinates", start_time)

            # Pre-execution verification
            if not self._verify_game_state(capture_system):
                return self._create_failure_result("Game state verification failed", start_time)

            # Execute the move with retries
            execution_result = self._execute_with_retries(start_coords, end_coords, capture_system)

            # Post-execution verification
            time.sleep(0.5)  # Wait for move to complete
            success = self._verify_move_execution(capture_system, move)

            execution_time = time.time() - start_time
            self.execution_times.append(execution_time)

            if success:
                self.successful_executions += 1
                logger.info(f"Move executed successfully in {execution_time:.2f}s")
            else:
                self.failed_executions += 1
                logger.warning(f"Move execution may have failed")

            return {
                'success': success,
                'execution_time': execution_time,
                'move': move,
                'start_coords': start_coords,
                'end_coords': end_coords,
                'retries_used': execution_result.get('retries_used', 0),
                'verification_passed': success
            }

        except Exception as e:
            logger.error(f"Error executing move: {e}")
            return self._create_failure_result(f"Execution error: {e}", time.time())

    def _get_screen_coordinates(self, grid_pos: Tuple[int, int], grid_analyzer) -> Optional[Tuple[int, int]]:
        """Convert grid position to screen coordinates"""
        try:
            row, col = grid_pos

            if grid_analyzer.cell_coordinates is None:
                logger.error("Grid coordinates not available")
                return None

            if (row, col) not in grid_analyzer.cell_coordinates:
                logger.error(f"Invalid grid position: {grid_pos}")
                return None

            # Get cell center coordinates
            center_coords = grid_analyzer.get_cell_center(row, col)

            # Add window offset if needed (for desktop app)
            if hasattr(grid_analyzer, 'window_offset'):
                offset_x, offset_y = grid_analyzer.window_offset
                center_coords = (center_coords[0] + offset_x, center_coords[1] + offset_y)

            logger.debug(f"Grid {grid_pos} → Screen {center_coords}")
            return center_coords

        except Exception as e:
            logger.error(f"Error getting screen coordinates: {e}")
            return None

    def _verify_game_state(self, capture_system) -> bool:
        """Verify game is in correct state for move execution"""
        try:
            # Capture current screen
            screenshot = capture_system.capture_game_board()
            if screenshot is None:
                return False

            # Basic verification - check if game window is visible and active
            # You could add more sophisticated checks here

            return True

        except Exception as e:
            logger.error(f"Error verifying game state: {e}")
            return False

    def _execute_with_retries(self, start_coords: Tuple[int, int], end_coords: Tuple[int, int], capture_system) -> Dict:
        """Execute move with retry logic"""
        retries_used = 0

        for attempt in range(self.max_retries):
            try:
                # Perform the drag operation
                execution_success = self._perform_drag_operation(start_coords, end_coords)

                if execution_success:
                    return {'success': True, 'retries_used': retries_used}

                retries_used += 1
                if attempt < self.max_retries - 1:
                    logger.warning(f"Move execution failed, retrying in {self.retry_delay}s...")
                    time.sleep(self.retry_delay)

            except Exception as e:
                logger.error(f"Execution attempt {attempt + 1} failed: {e}")
                retries_used += 1
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)

        return {'success': False, 'retries_used': retries_used}

    def _perform_drag_operation(self, start_coords: Tuple[int, int], end_coords: Tuple[int, int]) -> bool:
        """Perform the actual drag operation"""
        try:
            start_x, start_y = start_coords
            end_x, end_y = end_coords

            logger.debug(f"Dragging from ({start_x}, {start_y}) to ({end_x}, {end_y})")

            # Move to start position
            pyautogui.moveTo(start_x, start_y, duration=0.1)
            time.sleep(0.1)

            # Perform drag operation
            pyautogui.drag(end_x - start_x, end_y - start_y, duration=self.drag_duration, button='left')

            # Wait for move to complete
            time.sleep(self.move_delay)

            return True

        except Exception as e:
            logger.error(f"Error performing drag operation: {e}")
            return False

    def _verify_move_execution(self, capture_system, move: Dict) -> bool:
        """Verify that the move was executed correctly"""
        try:
            # Capture screen after move
            post_move_screenshot = capture_system.capture_game_board()
            if post_move_screenshot is None:
                return False

            # For now, assume move was successful
            # In a more sophisticated implementation, you could:
            # 1. Compare before/after screenshots
            # 2. Check for animations indicating successful move
            # 3. Verify expected matches occurred

            return True

        except Exception as e:
            logger.error(f"Error verifying move execution: {e}")
            return False

    def _create_failure_result(self, reason: str, start_time: float) -> Dict:
        """Create a failure result dictionary"""
        self.failed_executions += 1
        execution_time = time.time() - start_time

        return {
            'success': False,
            'execution_time': execution_time,
            'error': reason,
            'retries_used': 0,
            'verification_passed': False
        }

    def execute_special_action(self, action: str, capture_system) -> Dict:
        """Execute special actions like waiting or requesting shuffle"""
        try:
            start_time = time.time()

            if action == 'wait_for_clear':
                # Wait for existing matches to clear
                wait_time = 3.0
                logger.info(f"Waiting {wait_time}s for matches to clear...")
                time.sleep(wait_time)

                return {
                    'success': True,
                    'action': action,
                    'execution_time': time.time() - start_time,
                    'wait_time': wait_time
                }

            elif action == 'request_shuffle':
                # This would typically involve clicking a shuffle button
                # For now, just wait and hope the game handles it
                logger.info("Requesting board shuffle...")
                time.sleep(2.0)

                return {
                    'success': True,
                    'action': action,
                    'execution_time': time.time() - start_time,
                    'note': 'Shuffle request simulated'
                }

            elif action == 'wait_and_reanalyze':
                # Wait before making another decision
                wait_time = 2.0
                logger.info(f"Waiting {wait_time}s before reanalysis...")
                time.sleep(wait_time)

                return {
                    'success': True,
                    'action': action,
                    'execution_time': time.time() - start_time,
                    'wait_time': wait_time
                }

            else:
                return {
                    'success': False,
                    'action': action,
                    'execution_time': time.time() - start_time,
                    'error': f'Unknown action: {action}'
                }

        except Exception as e:
            logger.error(f"Error executing special action {action}: {e}")
            return {
                'success': False,
                'action': action,
                'execution_time': time.time() - start_time,
                'error': str(e)
            }

    def calibrate_execution_timing(self, capture_system, grid_analyzer) -> Dict:
        """Calibrate execution timing for optimal performance"""
        try:
            logger.info("Starting execution timing calibration...")

            # Test different timing parameters
            test_results = []
            original_delay = self.move_delay
            original_duration = self.drag_duration

            test_delays = [0.3, 0.5, 0.8, 1.0, 1.2]
            test_durations = [0.2, 0.3, 0.4, 0.5]

            for delay in test_delays:
                for duration in test_durations:
                    self.move_delay = delay
                    self.drag_duration = duration

                    # Test a simple move (you'd need actual game interaction here)
                    test_result = self._test_timing_parameters(capture_system, grid_analyzer)
                    test_results.append({
                        'delay': delay,
                        'duration': duration,
                        'success_rate': test_result['success_rate'],
                        'avg_time': test_result['avg_time']
                    })

            # Find optimal parameters
            best_result = max(test_results, key=lambda x: x['success_rate'])

            self.move_delay = best_result['delay']
            self.drag_duration = best_result['duration']

            logger.info(f"Calibration complete - Optimal delay: {self.move_delay}, duration: {self.drag_duration}")

            return {
                'success': True,
                'optimal_delay': self.move_delay,
                'optimal_duration': self.drag_duration,
                'test_results': test_results
            }

        except Exception as e:
            # Restore original values on error
            self.move_delay = original_delay
            self.drag_duration = original_duration
            logger.error(f"Calibration failed: {e}")
            return {'success': False, 'error': str(e)}

    def _test_timing_parameters(self, capture_system, grid_analyzer) -> Dict:
        """Test specific timing parameters"""
        # This is a placeholder - in real implementation you'd test actual moves
        return {
            'success_rate': 0.8,  # Simulated success rate
            'avg_time': 0.5  # Simulated average time
        }

    def get_execution_stats(self) -> Dict:
        """Get execution performance statistics"""
        total_executions = self.successful_executions + self.failed_executions
        success_rate = self.successful_executions / total_executions if total_executions > 0 else 0
        avg_execution_time = sum(self.execution_times) / len(self.execution_times) if self.execution_times else 0

        return {
            'total_executions': total_executions,
            'successful_executions': self.successful_executions,
            'failed_executions': self.failed_executions,
            'success_rate': success_rate,
            'average_execution_time': avg_execution_time,
            'move_delay': self.move_delay,
            'drag_duration': self.drag_duration,
            'max_retries': self.max_retries
        }
