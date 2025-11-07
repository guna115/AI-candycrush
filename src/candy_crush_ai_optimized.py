"""
Optimized Candy Crush AI System - Phase 5 Complete
High-performance, learning-enabled AI with error recovery
"""
import sys
import time
import logging
from pathlib import Path
from typing import Dict, Optional, List
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

# Import optimized components
from computer_vision.screen_capture import DesktopScreenCapture
from computer_vision.optimized_processor import OptimizedImageProcessor
from computer_vision.grid_analyzer import GridAnalyzer
from computer_vision.candy_detector import CandyDetector
from ai_logic.game_state import GameState
from ai_logic.decision_maker import DecisionMaker
from ai_logic.strategy_engine import StrategyType
from ai_logic.learning_system import LearningSystem
from game_interaction.move_executor import MoveExecutor
from utils.performance_monitor import PerformanceMonitor
from utils.error_recovery import ErrorRecoverySystem, ErrorType, RecoveryAction
from utils.helpers import setup_logging

logger = logging.getLogger(__name__)

class OptimizedCandyCrushAI:
    """High-performance Candy Crush AI with learning and optimization"""

    def __init__(self, strategy_type: StrategyType = StrategyType.ADAPTIVE):
        """Initialize the optimized AI system"""
        setup_logging()

        # Initialize monitoring and recovery systems
        self.performance_monitor = PerformanceMonitor()
        self.error_recovery = ErrorRecoverySystem()
        self.learning_system = LearningSystem(Path("data/learning"))

        # Initialize optimized components
        self.capture = DesktopScreenCapture()
        self.processor = OptimizedImageProcessor(self.performance_monitor)
        self.grid_analyzer = GridAnalyzer()
        self.candy_detector = CandyDetector()
        self.game_state = GameState()
        self.decision_maker = DecisionMaker(strategy_type)
        self.move_executor = MoveExecutor()

        # System state
        self.initialized = False
        self.running = False
        self.moves_made = 0
        self.learning_enabled = True

        # Performance tracking
        self.session_stats = {
            'session_start': None,
            'frames_processed': 0,
            'moves_attempted': 0,
            'moves_successful': 0,
            'errors_encountered': 0,
            'adaptations_made': 0
        }

        # Start monitoring systems
        self.performance_monitor.start_system_monitoring()
        self.error_recovery.start_system_monitoring()

        logger.info(f"Optimized Candy Crush AI initialized with {strategy_type.value} strategy")

    def initialize(self) -> bool:
        """Initialize the optimized AI system"""
        try:
            logger.info("Initializing optimized Candy Crush AI system...")

            # Check if game is running
            if not self.capture.is_app_running():
                error_msg = "Candy Crush app not running"
                self.error_recovery.register_error(ErrorType.GAME_WINDOW_LOST, error_msg, "capture")
                print("❌ Please start Candy Crush and try again")
                return False

            # Initialize screen capture with error recovery
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    if self.capture.find_candy_crush_window():
                        break
                except Exception as e:
                    if attempt == max_retries - 1:
                        self.error_recovery.register_error(ErrorType.SCREEN_CAPTURE_FAILURE, str(e), "capture")
                        print("❌ Could not locate Candy Crush window")
                        return False
                    time.sleep(2)

            # Capture and analyze initial board with error recovery
            board_image = self._safe_capture_board()
            if board_image is None:
                return False

            # Process image with optimized pipeline
            processed_image = self.processor.preprocess_game_board_optimized(board_image)

            # Detect grid with error recovery
            grid_detected, grid_info = self._safe_detect_grid(processed_image)
            if not grid_detected:
                return False

            # Initial candy detection
            detection_result = self._safe_detect_candies(processed_image)
            if not detection_result or not self.game_state.update_from_detection(detection_result):
                self.error_recovery.register_error(ErrorType.CANDY_DETECTION_FAILURE, "Failed to initialize game state", "candy_detector")
                return False

            self.initialized = True
            self.session_stats['session_start'] = datetime.now()

            logger.info("Optimized AI system initialization completed successfully")
            print("✅ Optimized Candy Crush AI initialized and ready!")
            return True

        except Exception as e:
            self.error_recovery.register_error(ErrorType.UNEXPECTED_ERROR, str(e), "initialization")
            logger.error(f"Error initializing optimized AI system: {e}")
            print(f"❌ Initialization failed: {e}")
            return False

    @PerformanceMonitor().timer("board_capture")
    def _safe_capture_board(self) -> Optional:
        """Safely capture board with error recovery"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                board_image = self.capture.capture_game_board()
                if board_image is not None:
                    return board_image
            except Exception as e:
                if attempt == max_retries - 1:
                    self.error_recovery.register_error(ErrorType.SCREEN_CAPTURE_FAILURE, str(e), "capture")
                    return None
                time.sleep(1)
        return None

    @PerformanceMonitor().timer("grid_detection")
    def _safe_detect_grid(self, processed_image) -> tuple:
        """Safely detect grid with error recovery"""
        try:
            grid_detected, grid_info = self.grid_analyzer.detect_grid(processed_image)
            if not grid_detected:
                self.error_recovery.register_error(ErrorType.GRID_DETECTION_FAILURE, "Grid detection failed", "grid_analyzer")
                return False, {}
            return grid_detected, grid_info
        except Exception as e:
            self.error_recovery.register_error(ErrorType.GRID_DETECTION_FAILURE, str(e), "grid_analyzer")
            return False, {}

    @PerformanceMonitor().timer("candy_detection")
    def _safe_detect_candies(self, processed_image) -> Optional[Dict]:
        """Safely detect candies with error recovery"""
        try:
            detection_result = self.candy_detector.analyze_full_board(processed_image, self.grid_analyzer)
            if not detection_result or not detection_result.get('board_state'):
                self.error_recovery.register_error(ErrorType.CANDY_DETECTION_FAILURE, "No candies detected", "candy_detector")
                return None
            return detection_result
        except Exception as e:
            self.error_recovery.register_error(ErrorType.CANDY_DETECTION_FAILURE, str(e), "candy_detector")
            return None

    def play_optimized_move(self) -> Dict:
        """Play a single move with optimizations and learning"""
        try:
            if not self.initialized:
                return {'success': False, 'error': 'AI not initialized'}

            # Start performance timing
            self.performance_monitor.start_frame_timing()
            move_start_time = time.time()

            # Step 1: Capture and analyze current board
            board_image = self._safe_capture_board()
            if board_image is None:
                return {'success': False, 'error': 'Failed to capture board'}

            # Step 2: Process with optimized pipeline
            processed_image = self.processor.preprocess_game_board_optimized(board_image)
            detection_result = self._safe_detect_candies(processed_image)

            if not detection_result or not self.game_state.update_from_detection(detection_result):
                return {'success': False, 'error': 'Failed to update game state'}

            # Step 3: Make decision with learning integration
            if self.learning_enabled:
                # Use adapted move scorer from learning system
                adapted_scorer = self.learning_system.get_adapted_move_scorer()
                self.decision_maker.move_scorer = adapted_scorer

            decision = self.decision_maker.make_decision(self.game_state, self.grid_analyzer)
            if not decision:
                return {'success': False, 'error': 'No decision could be made'}

            # Step 4: Predict outcome using learning system
            if decision['action'] == 'execute_move' and self.learning_enabled:
                prediction = self.learning_system.predict_move_outcome(
                    detection_result['board_state'], decision['move']
                )
                decision['learning_prediction'] = prediction

            # Step 5: Execute decision with error recovery
            execution_result = self._safe_execute_decision(decision)

            # Step 6: Learn from experience
            if self.learning_enabled and execution_result.get('success', False):
                self._record_learning_experience(decision, execution_result, detection_result)

            # Step 7: Update statistics
            self.session_stats['moves_attempted'] += 1
            self.session_stats['frames_processed'] += 1

            if execution_result.get('success', False):
                self.session_stats['moves_successful'] += 1
                self.moves_made += 1
                self.performance_monitor.record_move_result(True)
            else:
                self.performance_monitor.record_move_result(False)

            move_time = time.time() - move_start_time

            return {
                'success': True,
                'move_number': self.moves_made,
                'decision': decision,
                'execution_result': execution_result,
                'total_time': move_time,
                'performance_stats': self.performance_monitor.get_performance_stats(),
                'learning_active': self.learning_enabled
            }

        except Exception as e:
            self.error_recovery.register_error(ErrorType.UNEXPECTED_ERROR, str(e), "play_move")
            logger.error(f"Error playing optimized move: {e}")
            return {'success': False, 'error': str(e)}

    def _safe_execute_decision(self, decision: Dict) -> Dict:
        """Safely execute decision with error recovery"""
        max_retries = 3

        for attempt in range(max_retries):
            try:
                if decision['action'] == 'execute_move':
                    result = self.move_executor.execute_move(
                        decision['move'], self.grid_analyzer, self.capture
                    )
                else:
                    result = self.move_executor.execute_special_action(
                        decision['action'], self.capture
                    )

                if result.get('success', False):
                    return result

            except Exception as e:
                if attempt == max_retries - 1:
                    self.error_recovery.register_error(ErrorType.MOVE_EXECUTION_FAILURE, str(e), "move_executor")

            time.sleep(1)  # Brief delay before retry

        return {'success': False, 'error': 'Move execution failed after retries'}

    def _record_learning_experience(self, decision: Dict, execution_result: Dict, detection_result: Dict):
        """Record experience for learning system"""
        try:
            experience = {
                'board_state': detection_result.get('board_state', {}),
                'move': decision.get('move', {}),
                'predicted_score': decision.get('score', 0),
                'actual_score': execution_result.get('score_gained', 0),
                'success': execution_result.get('success', False),
                'level': 1,  # Would be detected from game
                'moves_remaining': 30,  # Would be detected from game
                'special_candies_created': 0  # Would be calculated
            }

            self.learning_system.record_move_experience(experience)

        except Exception as e:
            logger.error(f"Error recording learning experience: {e}")

    def play_optimized_session(self, max_moves: int = 100, max_time: int = 600, enable_learning: bool = True) -> Dict:
        """Play an optimized session with learning and adaptation"""
        try:
            if not self.initialized:
                return {'success': False, 'error': 'AI not initialized'}

            self.learning_enabled = enable_learning
            logger.info(f"Starting optimized session - Max moves: {max_moves}, Max time: {max_time}s, Learning: {enable_learning}")

            self.running = True
            session_start = time.time()
            move_results = []

            # Periodic learning adaptation
            last_adaptation_time = time.time()
            adaptation_interval = 60  # Adapt every 60 seconds

            while (self.running and
                   self.moves_made < max_moves and
                   (time.time() - session_start) < max_time):

                # Check if safe mode is active
                if self.error_recovery.is_safe_mode_active():
                    logger.warning("Safe mode active - reduced performance")
                    time.sleep(2)

                # Play single move
                move_result = self.play_optimized_move()
                move_results.append(move_result)

                # Handle move result
                if move_result['success']:
                    decision = move_result['decision']
                    execution = move_result['execution_result']

                    print(f"Move {self.moves_made}: {decision.get('reasoning', 'N/A')} "
                          f"(Score: {decision.get('score', 0):.1f}, "
                          f"FPS: {move_result.get('performance_stats', {}).get('current_fps', 0):.1f})")

                    if not execution['success']:
                        print(f"   ⚠️ Execution failed: {execution.get('error', 'Unknown error')}")
                        # Handle execution failure with recovery
                        recovery_action = self.error_recovery.register_error(
                            ErrorType.MOVE_EXECUTION_FAILURE,
                            execution.get('error', 'Unknown error'),
                            "move_executor"
                        )
                        if recovery_action != RecoveryAction.RETRY_OPERATION:
                            time.sleep(3)

                else:
                    error = move_result.get('error', 'Unknown error')
                    print(f"❌ Move failed: {error}")
                    self.session_stats['errors_encountered'] += 1
                    time.sleep(2)

                # Periodic learning adaptation
                if (enable_learning and
                    time.time() - last_adaptation_time > adaptation_interval):

                    self.learning_system.adapt_scoring_weights()
                    self.session_stats['adaptations_made'] += 1
                    last_adaptation_time = time.time()

                # Brief pause between moves
                time.sleep(0.5)

            session_time = time.time() - session_start
            self.running = False

            # Save learning data
            if enable_learning:
                self.learning_system.save_learning_data()

            # Generate comprehensive results
            session_results = self._calculate_optimized_session_results(move_results, session_time)

            logger.info(f"Optimized session completed - {self.moves_made} moves in {session_time:.1f}s")
            print(f"\n🎯 Optimized session completed: {self.moves_made} moves in {session_time:.1f}s")

            return session_results

        except KeyboardInterrupt:
            logger.info("Optimized session interrupted by user")
            print("\n⏹️ Session stopped by user")
            self.running = False
            return {'success': True, 'interrupted': True}

        except Exception as e:
            logger.error(f"Error in optimized session: {e}")
            self.running = False
            return {'success': False, 'error': str(e)}

    def _calculate_optimized_session_results(self, move_results: List[Dict], session_time: float) -> Dict:
        """Calculate comprehensive session statistics with optimizations"""
        successful_moves = sum(1 for result in move_results if result.get('success', False))

        # Performance statistics
        perf_stats = self.performance_monitor.get_performance_stats()
        learning_stats = self.learning_system.get_learning_stats() if self.learning_enabled else {}
        error_summary = self.error_recovery.get_error_summary()

        return {
            'success': True,
            'session_time': session_time,
            'total_moves_attempted': len(move_results),
            'successful_moves': successful_moves,
            'success_rate': successful_moves / len(move_results) if move_results else 0,
            'average_fps': perf_stats.get('average_fps', 0),
            'peak_memory_mb': perf_stats.get('peak_memory_mb', 0),
            'moves_per_minute': (successful_moves / session_time) * 60 if session_time > 0 else 0,
            'performance_stats': perf_stats,
            'learning_stats': learning_stats,
            'error_summary': error_summary,
            'session_stats': self.session_stats.copy(),
            'optimization_level': 'high_performance'
        }

    def cleanup(self):
        """Clean up system resources"""
        try:
            self.running = False

            # Stop monitoring systems
            self.performance_monitor.stop_system_monitoring()
            self.error_recovery.stop_system_monitoring()

            # Save learning data
            if self.learning_enabled:
                self.learning_system.save_learning_data()

            # Clean up components
            if hasattr(self.processor, 'cleanup'):
                self.processor.cleanup()

            logger.info("Optimized AI system cleaned up")

        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

    def get_system_status(self) -> Dict:
        """Get comprehensive system status"""
        return {
            'initialized': self.initialized,
            'running': self.running,
            'moves_made': self.moves_made,
            'learning_enabled': self.learning_enabled,
            'safe_mode_active': self.error_recovery.is_safe_mode_active(),
            'performance_stats': self.performance_monitor.get_performance_stats(),
            'learning_stats': self.learning_system.get_learning_stats() if self.learning_enabled else {},
            'error_summary': self.error_recovery.get_error_summary(),
            'session_stats': self.session_stats.copy(),
            'optimization_features': [
                'high_performance_processing',
                'adaptive_learning',
                'error_recovery',
                'resource_monitoring',
                'pattern_recognition'
            ]
        }

def main():
    """Main function for testing the optimized AI system"""
    print("🍭 Candy Crush AI - Phase 5 Optimized System")
    print("=" * 55)

    # Initialize optimized AI
    ai = OptimizedCandyCrushAI(StrategyType.ADAPTIVE)

    try:
        if not ai.initialize():
            print("Failed to initialize optimized AI system")
            return

        # Show system status
        status = ai.get_system_status()
        print(f"\n📊 System Status:")
        print(f"   Learning enabled: {status['learning_enabled']}")
        print(f"   Optimization features: {len(status['optimization_features'])}")
        print(f"   Current FPS: {status['performance_stats'].get('current_fps', 0):.1f}")
        print(f"   Memory usage: {status['performance_stats'].get('current_memory_mb', 0):.1f} MB")

        # Test single optimized move
        print("\n🎯 Testing optimized move...")
        move_result = ai.play_optimized_move()

        if move_result['success']:
            print(f"✅ Optimized move executed successfully!")
            print(f"   Performance: {move_result['total_time']:.3f}s")
            print(f"   FPS: {move_result['performance_stats'].get('current_fps', 0):.1f}")

        # Ask for optimized session
        choice = input("\nStart optimized session? (y/n): ").lower()
        if choice == 'y':
            max_moves = int(input("Maximum moves (default 20): ") or "20")
            session_result = ai.play_optimized_session(max_moves=max_moves, max_time=180, enable_learning=True)

            if session_result.get('success'):
                print(f"\n📈 Optimized Session Results:")
                print(f"   Success rate: {session_result['success_rate']:.1%}")
                print(f"   Average FPS: {session_result['average_fps']:.1f}")
                print(f"   Peak memory: {session_result['peak_memory_mb']:.1f} MB")
                print(f"   Moves per minute: {session_result['moves_per_minute']:.1f}")
                print(f"   Learning adaptations: {session_result['session_stats']['adaptations_made']}")
                print(f"   Errors handled: {session_result['error_summary']['total_errors']}")

    finally:
        ai.cleanup()

    print("\n🎉 Phase 5 optimized testing completed!")

if __name__ == "__main__":
    main()
