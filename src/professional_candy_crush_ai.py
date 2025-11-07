"""
Professional Candy Crush AI that can handle any level and play like a pro
Adapts to any grid size, recognizes objectives, and plays optimally
"""
import cv2  # Add this line at the top with other imports

import sys
import time
import logging
from pathlib import Path
from typing import Dict, Optional

sys.path.insert(0, str(Path(__file__).parent))

from computer_vision.universal_grid_detector import UniversalGridDetector, GridConfiguration
from ai_logic.objective_detector import ObjectiveDetector, LevelObjective
from ai_logic.professional_ai import ProfessionalAI, PlayStyle
from game_interaction.professional_executor import ProfessionalMoveExecutor
from computer_vision.screen_capture import DesktopScreenCapture
from computer_vision.optimized_processor import OptimizedImageProcessor
from utils.performance_monitor import PerformanceMonitor
from utils.error_recovery import ErrorRecoverySystem
from utils.helpers import setup_logging

logger = logging.getLogger(__name__)

class ProfessionalCandyCrushAI:
    """Professional AI that plays Candy Crush at expert level"""

    def __init__(self):
        """Initialize professional AI system"""
        setup_logging()

        # Core AI components
        self.grid_detector = UniversalGridDetector()
        self.objective_detector = ObjectiveDetector()
        self.professional_ai = ProfessionalAI()
        self.move_executor = ProfessionalMoveExecutor()

        # Vision and capture systems
        self.capture = DesktopScreenCapture()
        self.processor = OptimizedImageProcessor()

        # Monitoring and recovery
        self.performance_monitor = PerformanceMonitor()
        self.error_recovery = ErrorRecoverySystem()

        # Current game state
        self.current_grid_config = None
        self.current_objective = None
        self.game_active = False

        # Professional statistics
        self.levels_completed = 0
        self.total_moves_made = 0
        self.success_rate = 0.0

        logger.info("Professional Candy Crush AI initialized")

    def connect_to_game(self) -> bool:
        """Connect to any active Candy Crush game"""
        try:
            print("🎮 Connecting to Candy Crush game...")

            # Step 1: Detect game window
            if not self.capture.is_app_running():
                print("❌ Candy Crush not running. Please start the game.")
                return False

            if not self.capture.find_candy_crush_window():
                print("❌ Could not locate game window.")
                return False

            print("✅ Game window detected")

            # Step 2: Capture current screen
            game_screen = self.capture.capture_game_board()
            if game_screen is None:
                print("❌ Could not capture game screen")
                return False

            # Step 3: Detect grid configuration
            processed_screen = self.processor.preprocess_game_board_optimized(game_screen)
            grid_config = self.grid_detector.detect_any_grid(processed_screen)

            if not grid_config:
                print("❌ Could not detect game grid")
                return False

            self.current_grid_config = grid_config
            print(f"✅ Detected {grid_config.rows}x{grid_config.cols} grid")

            # Step 4: Detect level objectives
            objective = self.objective_detector.detect_level_objectives(game_screen)
            if objective:
                self.current_objective = objective
                print(f"✅ Level type: {objective.level_type.value}")
                if objective.moves_remaining:
                    print(f"   Moves remaining: {objective.moves_remaining}")
                if objective.target_score:
                    print(f"   Target score: {objective.target_score:,}")

            self.game_active = True
            return True

        except Exception as e:
            logger.error(f"Error connecting to game: {e}")
            print(f"❌ Connection failed: {e}")
            return False

    def play_current_level(self, max_moves: int = 100) -> Dict:
        """Play the current level professionally until completion"""
        try:
            if not self.game_active:
                return {'success': False, 'error': 'Not connected to game'}

            print(f"\n🎯 Starting professional gameplay on {self.current_grid_config.rows}x{self.current_grid_config.cols} level")
            print(f"   Objective: {self.current_objective.level_type.value}")

            moves_made = 0
            level_start_time = time.time()

            while moves_made < max_moves:
                # Capture current game state
                game_screen = self.capture.capture_game_board()
                if game_screen is None:
                    break

                # Update grid and objectives (may change during play)
                self._update_game_state(game_screen)

                # Check if level is complete
                if self._check_level_completion(game_screen):
                    level_time = time.time() - level_start_time
                    self.levels_completed += 1

                    print(f"\n🎉 Level completed!")
                    print(f"   Moves used: {moves_made}")
                    print(f"   Time taken: {level_time:.1f}s")
                    print(f"   Success rate: {self.success_rate:.1%}")

                    return {
                        'success': True,
                        'level_completed': True,
                        'moves_used': moves_made,
                        'time_taken': level_time
                    }

                # Professional AI analysis and move planning
                move_sequence = self.professional_ai.analyze_and_plan(
                    game_screen, self.current_grid_config, self.current_objective
                )

                if not move_sequence:
                    print("⚠️ No good moves found")
                    break

                # Execute move sequence
                execution_result = self.move_executor.execute_move_sequence(
                    move_sequence, self.current_grid_config, self.capture
                )

                if execution_result['success']:
                    moves_made += execution_result['moves_executed']
                    self.total_moves_made += execution_result['moves_executed']

                    print(f"Move {moves_made}: {move_sequence.expected_outcome} "
                          f"({execution_result['moves_executed']} moves)")

                    # Update success rate
                    self.success_rate = self.levels_completed / max(self.total_moves_made, 1)

                else:
                    print(f"❌ Move execution failed: {execution_result.get('error', 'Unknown error')}")
                    # Try to recover
                    time.sleep(2)

                # Brief pause between move sequences
                time.sleep(0.5)

            # Level not completed within move limit
            return {
                'success': True,
                'level_completed': False,
                'moves_used': moves_made,
                'reason': 'Move limit reached'
            }

        except Exception as e:
            logger.error(f"Error during gameplay: {e}")
            return {'success': False, 'error': str(e)}

    def _update_game_state(self, game_screen):
        """Update grid configuration and objectives during play"""
        try:
            # Re-detect grid (may change due to special effects)
            processed_screen = self.processor.preprocess_game_board_optimized(game_screen)
            new_grid_config = self.grid_detector.detect_any_grid(processed_screen)

            if new_grid_config:
                self.current_grid_config = new_grid_config

            # Update objectives (moves remaining, score, etc.)
            new_objective = self.objective_detector.detect_level_objectives(game_screen)
            if new_objective:
                self.current_objective = new_objective

        except Exception as e:
            logger.error(f"Error updating game state: {e}")

    def _check_level_completion(self, game_screen) -> bool:
        """Check if current level is completed"""
        try:
            # Look for completion indicators
            # This would analyze the screen for "Level Complete", "Tasty!", etc.

            # Simple heuristic: look for celebration colors/patterns
            hsv = cv2.cvtColor(game_screen, cv2.COLOR_BGR2HSV)

            # Look for bright, saturated colors typical of completion screens
            celebration_mask = cv2.inRange(hsv, (0, 200, 200), (180, 255, 255))
            celebration_pixels = np.sum(celebration_mask > 0)

            # If a significant portion is celebration colors, level might be complete
            total_pixels = game_screen.shape[0] * game_screen.shape[1]
            celebration_ratio = celebration_pixels / total_pixels

            return celebration_ratio > 0.1  # Threshold for completion detection

        except Exception as e:
            logger.error(f"Error checking level completion: {e}")
            return False

    def play_continuously(self, max_levels: int = 10, max_time_minutes: int = 30) -> Dict:
        """Play continuously across multiple levels"""
        try:
            print(f"\n🚀 Starting continuous professional gameplay")
            print(f"   Max levels: {max_levels}")
            print(f"   Max time: {max_time_minutes} minutes")

            session_start = time.time()
            levels_played = 0
            session_results = []

            while (levels_played < max_levels and
                   (time.time() - session_start) < max_time_minutes * 60):

                # Connect/reconnect to current level
                if not self.connect_to_game():
                    print("❌ Could not connect to game, stopping session")
                    break

                # Play current level
                level_result = self.play_current_level()
                session_results.append(level_result)
                levels_played += 1

                if level_result['level_completed']:
                    print(f"✅ Level {levels_played} completed")

                    # Wait for next level to load
                    time.sleep(3)

                    # Handle level transition (next level, map screen, etc.)
                    self._handle_level_transition()

                else:
                    print(f"⚠️ Level {levels_played} not completed")
                    # Decide whether to retry or move on
                    break

            session_time = time.time() - session_start
            completed_levels = sum(1 for r in session_results if r.get('level_completed', False))

            return {
                'success': True,
                'session_time_minutes': session_time / 60,
                'levels_played': levels_played,
                'levels_completed': completed_levels,
                'completion_rate': completed_levels / max(levels_played, 1),
                'total_moves': self.total_moves_made,
                'results': session_results
            }

        except Exception as e:
            logger.error(f"Error in continuous play: {e}")
            return {'success': False, 'error': str(e)}

    def _handle_level_transition(self):
        """Handle transitions between levels (map, dialogs, etc.)"""
        try:
            # Wait for transition animations
            time.sleep(2)

            # Look for "Next Level" or "Continue" buttons
            game_screen = self.capture.capture_game_board()
            if game_screen is not None:
                # Simple approach: click center-bottom area where "Next" usually is
                h, w = game_screen.shape[:2]
                next_button_area = (w//2, int(h*0.8))

                import pyautogui
                pyautogui.click(next_button_area[0], next_button_area[1])
                time.sleep(2)

        except Exception as e:
            logger.error(f"Error handling level transition: {e}")

    def get_professional_stats(self) -> Dict:
        """Get comprehensive professional gameplay statistics"""
        return {
            'levels_completed': self.levels_completed,
            'total_moves_made': self.total_moves_made,
            'success_rate': self.success_rate,
            'current_grid_config': {
                'rows': self.current_grid_config.rows if self.current_grid_config else 0,
                'cols': self.current_grid_config.cols if self.current_grid_config else 0,
                'cell_size': f"{self.current_grid_config.cell_width:.1f}x{self.current_grid_config.cell_height:.1f}" if self.current_grid_config else "N/A"
            },
            'current_objective': {
                'type': self.current_objective.level_type.value if self.current_objective else "Unknown",
                'moves_remaining': self.current_objective.moves_remaining if self.current_objective else 0,
                'target_score': self.current_objective.target_score if self.current_objective else 0
            },
            'game_active': self.game_active
        }

def main():
    """Main function for professional AI demonstration"""
    print("🍭 Professional Candy Crush AI - Universal Level Solver")
    print("=" * 60)

    # Initialize professional AI
    pro_ai = ProfessionalCandyCrushAI()

    try:
        # Connect to current game
        if not pro_ai.connect_to_game():
            print("\n📋 Setup Instructions:")
            print("1. Open Candy Crush Saga desktop app")
            print("2. Navigate to any level (any grid size)")
            print("3. Position window clearly visible")
            print("4. Run this script again")
            return

        # Show current game state
        stats = pro_ai.get_professional_stats()
        print(f"\n📊 Current Game State:")
        print(f"   Grid: {stats['current_grid_config']['rows']}x{stats['current_grid_config']['cols']}")
        print(f"   Objective: {stats['current_objective']['type']}")
        print(f"   Moves remaining: {stats['current_objective']['moves_remaining']}")

        # Ask user what to do
        print(f"\n🎯 Choose mode:")
        print("1. Play current level")
        print("2. Play continuously (multiple levels)")
        print("3. Test connection only")

        choice = input("Enter choice (1-3): ").strip()

        if choice == "1":
            print("\n🎮 Playing current level...")
            result = pro_ai.play_current_level()

            if result['level_completed']:
                print(f"🎉 Level completed in {result['moves_used']} moves!")
            else:
                print(f"⚠️ Level not completed: {result.get('reason', 'Unknown')}")

        elif choice == "2":
            max_levels = int(input("Max levels to play (default 5): ") or "5")
            max_time = int(input("Max time in minutes (default 15): ") or "15")

            print(f"\n🚀 Starting continuous play...")
            session_result = pro_ai.play_continuously(max_levels, max_time)

            print(f"\n📊 Session Results:")
            print(f"   Levels completed: {session_result['levels_completed']}/{session_result['levels_played']}")
            print(f"   Completion rate: {session_result['completion_rate']:.1%}")
            print(f"   Total time: {session_result['session_time_minutes']:.1f} minutes")
            print(f"   Total moves: {session_result['total_moves']}")

        elif choice == "3":
            print("✅ Connection test successful!")
            final_stats = pro_ai.get_professional_stats()
            print(f"   Grid detected: {final_stats['current_grid_config']['rows']}x{final_stats['current_grid_config']['cols']}")
            print(f"   Level type: {final_stats['current_objective']['type']}")

    except KeyboardInterrupt:
        print("\n⏹️ Professional AI stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")

    print("\n🎉 Professional Candy Crush AI session complete!")

if __name__ == "__main__":
    main()
