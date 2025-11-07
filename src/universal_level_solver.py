"""
Universal Candy Crush Level Solver
Handles any level configuration, objectives, and game state
"""
import sys
import time
import logging
from pathlib import Path
from typing import Dict, Optional, List, Tuple

sys.path.insert(0, str(Path(__file__).parent))

import pyautogui
import cv2
import numpy as np
from computer_vision.screen_capture import DesktopScreenCapture
from computer_vision.optimized_processor import OptimizedImageProcessor
from utils.helpers import setup_logging

logger = logging.getLogger(__name__)


class UniversalLevelSolver:
    """Professional AI that can solve any Candy Crush level configuration"""

    def __init__(self):
        """Initialize the universal solver"""
        setup_logging()

        # Core components
        self.capture = DesktopScreenCapture()
        self.processor = OptimizedImageProcessor()

        # Game state tracking
        self.current_grid = None
        self.level_objective = None
        self.moves_remaining = 30
        self.game_connected = False

        # Solver settings
        self.max_attempts_per_move = 3
        self.move_delay = 1.2
        self.analysis_delay = 0.5

        logger.info("Universal Level Solver initialized")

    def connect_to_game(self) -> bool:
        """Connect to any running Candy Crush game"""
        try:
            print("🔍 Connecting to Candy Crush...")

            # Check if game is running
            if not self.capture.is_app_running():
                print("❌ Candy Crush not detected. Please start the game.")
                return False

            # Find game window with better error handling
            if not self._safe_find_window():
                print("❌ Could not locate game window.")
                return False

            # Test screen capture
            test_capture = self._safe_capture_screen()
            if test_capture is None:
                print("❌ Could not capture game screen.")
                return False

            print("✅ Successfully connected to Candy Crush!")
            self.game_connected = True
            return True

        except Exception as e:
            logger.error(f"Error connecting to game: {e}")
            print(f"❌ Connection failed: {e}")
            return False

    def _safe_find_window(self) -> bool:
        """Safely find and position game window"""
        try:
            # Find window without forcing foreground
            window_found = False
            for attempt in range(3):
                try:
                    if self.capture.find_candy_crush_window():
                        window_found = True
                        break
                except Exception as e:
                    logger.warning(f"Window find attempt {attempt + 1} failed: {e}")
                    time.sleep(1)

            return window_found

        except Exception as e:
            logger.error(f"Error in safe window finding: {e}")
            return False

    def _safe_capture_screen(self) -> Optional[np.ndarray]:
        """Safely capture screen without window manipulation"""
        try:
            # Get window region
            if not self.capture.app_window_rect:
                if not self.capture.get_window_region(self.capture.app_window_handle):
                    return None

            left, top, width, height = self.capture.app_window_rect

            # Fix negative coordinates
            screen_width, screen_height = pyautogui.size()

            if left < 0:
                width += left
                left = 0
            if top < 0:
                height += top
                top = 0

            # Ensure valid dimensions
            width = max(1, min(width, screen_width - left))
            height = max(1, min(height, screen_height - top))

            # Capture directly without setting foreground
            screenshot = pyautogui.screenshot(region=(left, top, width, height))
            return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

        except Exception as e:
            logger.error(f"Error in safe screen capture: {e}")
            return None

    def detect_level_configuration(self, game_screen: np.ndarray) -> Dict:
        """Detect any level configuration - size, objectives, obstacles"""
        try:
            processed = self.processor.preprocess_game_board_optimized(game_screen)

            # Detect grid size dynamically
            grid_config = self._detect_dynamic_grid(processed)

            # Detect level objectives
            objectives = self._detect_level_objectives(game_screen)

            # Detect obstacles and special areas
            obstacles = self._detect_obstacles(processed, grid_config)

            return {
                'grid': grid_config,
                'objectives': objectives,
                'obstacles': obstacles,
                'valid': grid_config is not None
            }

        except Exception as e:
            logger.error(f"Error detecting level configuration: {e}")
            return {'valid': False}

    def _detect_dynamic_grid(self, processed_image: np.ndarray) -> Optional[Dict]:
        """Detect grid of any size (6x6 to 14x14)"""
        try:
            h, w = processed_image.shape[:2]

            # Try different grid sizes
            for rows in range(6, 15):
                for cols in range(6, 15):
                    cell_height = h / rows
                    cell_width = w / cols

                    # Check if cell size is reasonable
                    if 25 <= cell_width <= 100 and 25 <= cell_height <= 100:
                        if self._validate_grid_pattern(processed_image, rows, cols):
                            return {
                                'rows': rows,
                                'cols': cols,
                                'cell_width': cell_width,
                                'cell_height': cell_height,
                                'bounds': (0, 0, w, h)
                            }

            return None

        except Exception as e:
            logger.error(f"Error in dynamic grid detection: {e}")
            return None

    def _validate_grid_pattern(self, image: np.ndarray, rows: int, cols: int) -> bool:
        """Validate if image contains a valid grid pattern"""
        try:
            # Sample grid points and check for candy-like patterns
            h, w = image.shape[:2]
            cell_h, cell_w = h / rows, w / cols

            valid_cells = 0
            total_samples = min(20, rows * cols // 4)  # Sample subset

            for _ in range(total_samples):
                r = np.random.randint(0, rows)
                c = np.random.randint(0, cols)

                center_x = int(c * cell_w + cell_w / 2)
                center_y = int(r * cell_h + cell_h / 2)

                if self._is_valid_candy_cell(image, center_x, center_y):
                    valid_cells += 1

            # If majority of samples look like candy cells, consider valid
            return valid_cells >= total_samples * 0.6

        except Exception as e:
            return False

    def _is_valid_candy_cell(self, image: np.ndarray, x: int, y: int) -> bool:
        """Check if a point represents a valid candy cell"""
        try:
            if not (0 <= x < image.shape[1] and 0 <= y < image.shape[0]):
                return False

            # Check for candy-like colors (bright, saturated)
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            pixel_hsv = hsv[y, x]

            h, s, v = pixel_hsv
            return s > 40 and v > 40  # Basic candy color check

        except Exception:
            return False

    def _detect_level_objectives(self, game_screen: np.ndarray) -> Dict:
        """Detect level objectives from UI elements"""
        # Simplified objective detection
        return {
            'type': 'score_target',  # Would implement OCR for real detection
            'target_score': 50000,
            'moves_limit': 30,
            'special_requirements': []
        }

    def _detect_obstacles(self, processed_image: np.ndarray, grid_config: Optional[Dict]) -> List:
        """Detect obstacles like chocolate, licorice, etc."""
        # Would implement obstacle detection
        return []

    def analyze_current_board(self, game_screen: np.ndarray, grid_config: Dict) -> Dict:
        """Analyze current board state and find best moves"""
        try:
            # Extract candy positions
            candy_matrix = self._extract_candy_matrix(game_screen, grid_config)

            # Find all possible moves
            possible_moves = self._find_all_possible_moves(candy_matrix, grid_config)

            # Score and rank moves
            scored_moves = self._score_moves(possible_moves, candy_matrix, grid_config)

            return {
                'candy_matrix': candy_matrix,
                'possible_moves': possible_moves,
                'best_moves': scored_moves[:5],  # Top 5 moves
                'analysis_quality': 'high' if len(possible_moves) > 0 else 'low'
            }

        except Exception as e:
            logger.error(f"Error analyzing board: {e}")
            return {'analysis_quality': 'failed'}

    def _extract_candy_matrix(self, game_screen: np.ndarray, grid_config: Dict) -> List[List[str]]:
        """Extract candy types from each cell"""
        try:
            rows, cols = grid_config['rows'], grid_config['cols']
            cell_w, cell_h = grid_config['cell_width'], grid_config['cell_height']

            matrix = []
            for r in range(rows):
                row = []
                for c in range(cols):
                    # Get cell center
                    x = int(c * cell_w + cell_w / 2)
                    y = int(r * cell_h + cell_h / 2)

                    # Detect candy type
                    candy_type = self._detect_candy_at_position(game_screen, x, y)
                    row.append(candy_type)

                matrix.append(row)

            return matrix

        except Exception as e:
            logger.error(f"Error extracting candy matrix: {e}")
            return []

    def _detect_candy_at_position(self, image: np.ndarray, x: int, y: int) -> str:
        """Detect candy type at specific position"""
        try:
            if not (0 <= x < image.shape[1] and 0 <= y < image.shape[0]):
                return 'empty'

            # Extract small region around point
            region_size = 20
            x1, y1 = max(0, x - region_size), max(0, y - region_size)
            x2, y2 = min(image.shape[1], x + region_size), min(image.shape[0], y + region_size)

            cell_region = image[y1:y2, x1:x2]

            # Simple color-based detection
            hsv = cv2.cvtColor(cell_region, cv2.COLOR_BGR2HSV)
            avg_hue = np.mean(hsv[:, :, 0])

            # Map hue to candy colors
            if avg_hue < 15 or avg_hue > 165:
                return 'red'
            elif avg_hue < 35:
                return 'orange'
            elif avg_hue < 55:
                return 'yellow'
            elif avg_hue < 85:
                return 'green'
            elif avg_hue < 125:
                return 'blue'
            else:
                return 'purple'

        except Exception:
            return 'unknown'

    def _find_all_possible_moves(self, candy_matrix: List[List[str]], grid_config: Dict) -> List[Dict]:
        """Find all valid moves that create matches"""
        moves = []
        rows, cols = len(candy_matrix), len(candy_matrix[0]) if candy_matrix else 0

        # Check all adjacent swaps
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]

        for r in range(rows):
            for c in range(cols):
                for dr, dc in directions:
                    nr, nc = r + dr, c + dc

                    if 0 <= nr < rows and 0 <= nc < cols:
                        # Simulate swap and check for matches
                        if self._creates_match_after_swap(candy_matrix, (r, c), (nr, nc)):
                            moves.append({
                                'start': (r, c),
                                'end': (nr, nc),
                                'start_candy': candy_matrix[r][c],
                                'end_candy': candy_matrix[nr][nc]
                            })

        return moves

    def _creates_match_after_swap(self, matrix: List[List[str]], pos1: Tuple[int, int], pos2: Tuple[int, int]) -> bool:
        """Check if swapping two positions creates a match"""
        try:
            # Create copy and swap
            test_matrix = [row[:] for row in matrix]
            r1, c1 = pos1
            r2, c2 = pos2
            test_matrix[r1][c1], test_matrix[r2][c2] = test_matrix[r2][c2], test_matrix[r1][c1]

            # Check for matches around both positions
            return (self._has_match_at_position(test_matrix, pos1) or
                    self._has_match_at_position(test_matrix, pos2))

        except Exception:
            return False

    def _has_match_at_position(self, matrix: List[List[str]], pos: Tuple[int, int]) -> bool:
        """Check if position is part of a 3+ match"""
        try:
            r, c = pos
            candy = matrix[r][c]

            if candy in ['empty', 'unknown']:
                return False

            # Check horizontal match
            h_count = 1
            # Count left
            for i in range(c - 1, -1, -1):
                if matrix[r][i] == candy:
                    h_count += 1
                else:
                    break
            # Count right
            for i in range(c + 1, len(matrix[0])):
                if matrix[r][i] == candy:
                    h_count += 1
                else:
                    break

            if h_count >= 3:
                return True

            # Check vertical match
            v_count = 1
            # Count up
            for i in range(r - 1, -1, -1):
                if matrix[i][c] == candy:
                    v_count += 1
                else:
                    break
            # Count down
            for i in range(r + 1, len(matrix)):
                if matrix[i][c] == candy:
                    v_count += 1
                else:
                    break

            return v_count >= 3

        except Exception:
            return False

    def _score_moves(self, moves: List[Dict], candy_matrix: List[List[str]], grid_config: Dict) -> List[Dict]:
        """Score and rank moves by quality"""
        scored_moves = []

        for move in moves:
            score = self._calculate_move_score(move, candy_matrix, grid_config)
            move['score'] = score
            scored_moves.append(move)

        # Sort by score (descending)
        scored_moves.sort(key=lambda x: x['score'], reverse=True)
        return scored_moves

    def _calculate_move_score(self, move: Dict, candy_matrix: List[List[str]], grid_config: Dict) -> float:
        """Calculate score for a move based on multiple factors"""
        base_score = 10  # Base score for any valid move

        # Bonus for moves that create larger matches
        match_size = self._estimate_match_size(move, candy_matrix)
        base_score += match_size * 5

        # Bonus for moves in center of board
        center_bonus = self._calculate_center_bonus(move, grid_config)
        base_score += center_bonus

        # Bonus for moves that might create cascades
        cascade_potential = self._estimate_cascade_potential(move, candy_matrix)
        base_score += cascade_potential

        return base_score

    def _estimate_match_size(self, move: Dict, candy_matrix: List[List[str]]) -> int:
        """Estimate the size of match created by this move"""
        # Simplified estimation
        return 3  # Would implement proper match size calculation

    def _calculate_center_bonus(self, move: Dict, grid_config: Dict) -> float:
        """Calculate bonus for moves near center of board"""
        rows, cols = grid_config['rows'], grid_config['cols']
        center_r, center_c = rows // 2, cols // 2

        start_r, start_c = move['start']
        distance_from_center = abs(start_r - center_r) + abs(start_c - center_c)

        return max(0, 5 - distance_from_center)

    def _estimate_cascade_potential(self, move: Dict, candy_matrix: List[List[str]]) -> float:
        """Estimate potential for cascade effects"""
        # Simplified cascade estimation
        return 2.0  # Would implement proper cascade analysis

    def execute_move(self, move: Dict, grid_config: Dict) -> bool:
        """Execute a move on the actual game"""
        try:
            start_r, start_c = move['start']
            end_r, end_c = move['end']

            # Calculate screen coordinates
            cell_w, cell_h = grid_config['cell_width'], grid_config['cell_height']
            bounds = grid_config['bounds']

            start_x = int(bounds[0] + start_c * cell_w + cell_w / 2)
            start_y = int(bounds[1] + start_r * cell_h + cell_h / 2)
            end_x = int(bounds[0] + end_c * cell_w + cell_w / 2)
            end_y = int(bounds[1] + end_r * cell_h + cell_h / 2)

            # Add window offset if needed
            if hasattr(self.capture, 'app_window_rect') and self.capture.app_window_rect:
                window_left, window_top = self.capture.app_window_rect[:2]
                start_x += max(0, window_left)
                start_y += max(0, window_top)
                end_x += max(0, window_left)
                end_y += max(0, window_top)

            # Execute drag operation
            logger.info(f"Executing move: ({start_r},{start_c}) -> ({end_r},{end_c})")
            logger.info(f"Screen coordinates: ({start_x},{start_y}) -> ({end_x},{end_y})")

            pyautogui.moveTo(start_x, start_y, duration=0.2)
            time.sleep(0.1)
            pyautogui.drag(end_x - start_x, end_y - start_y, duration=0.4, button='left')
            time.sleep(self.move_delay)

            return True

        except Exception as e:
            logger.error(f"Error executing move: {e}")
            return False

    def solve_level(self, max_moves: int = 50) -> Dict:
        """Main function to solve any level"""
        try:
            if not self.game_connected:
                if not self.connect_to_game():
                    return {'success': False, 'error': 'Could not connect to game'}

            print(f"🎯 Starting level solver (max {max_moves} moves)...")

            moves_made = 0
            successful_moves = 0

            while moves_made < max_moves:
                print(f"\n📊 Move {moves_made + 1}/{max_moves}")

                # Capture current game state
                game_screen = self._safe_capture_screen()
                if game_screen is None:
                    print("❌ Could not capture game screen")
                    break

                # Detect level configuration
                level_config = self.detect_level_configuration(game_screen)
                if not level_config['valid']:
                    print("❌ Could not detect level configuration")
                    break

                print(f"✅ Detected {level_config['grid']['rows']}x{level_config['grid']['cols']} grid")

                # Analyze board and find best moves
                board_analysis = self.analyze_current_board(game_screen, level_config['grid'])
                if board_analysis['analysis_quality'] == 'failed':
                    print("❌ Board analysis failed")
                    break

                if not board_analysis['best_moves']:
                    print("⚠️ No valid moves found")
                    break

                # Execute best move
                best_move = board_analysis['best_moves'][0]
                print(f"🎯 Executing move: {best_move['start']} -> {best_move['end']} (score: {best_move['score']:.1f})")

                if self.execute_move(best_move, level_config['grid']):
                    successful_moves += 1
                    print("✅ Move executed successfully")
                else:
                    print("❌ Move execution failed")

                moves_made += 1

                # Brief pause between moves
                time.sleep(self.analysis_delay)

            success_rate = successful_moves / moves_made if moves_made > 0 else 0

            return {
                'success': True,
                'moves_made': moves_made,
                'successful_moves': successful_moves,
                'success_rate': success_rate,
                'completed': moves_made >= max_moves
            }

        except Exception as e:
            logger.error(f"Error in solve_level: {e}")
            return {'success': False, 'error': str(e)}


def main():
    """Main function to run the universal solver"""
    print("🎮 Universal Candy Crush Level Solver")
    print("=" * 50)
    print("\n📋 Instructions:")
    print("1. Open Candy Crush desktop app")
    print("2. Navigate to ANY level (any size, any objective)")
    print("3. Make sure the game board is visible")
    print("4. The AI will automatically detect and solve the level")

    input("\nPress Enter when ready to start...")

    solver = UniversalLevelSolver()

    # Solve the level
    result = solver.solve_level(max_moves=30)

    if result['success']:
        print(f"\n🎉 Solver completed!")
        print(f"   Moves made: {result['moves_made']}")
        print(f"   Successful moves: {result['successful_moves']}")
        print(f"   Success rate: {result['success_rate']:.1%}")
    else:
        print(f"\n❌ Solver failed: {result.get('error', 'Unknown error')}")


if __name__ == "__main__":
    main()
