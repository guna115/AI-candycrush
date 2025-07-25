"""
Complete Candy Crush AI System - Phase 4 Integration
Combines all components into a fully functional AI player
"""
import sys
import time
import logging
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

# Import all components
from computer_vision.screen_capture import DesktopScreenCapture
from computer_vision.image_processor import ImageProcessor
from computer_vision.grid_analyzer import GridAnalyzer
from computer_vision.candy_detector import CandyDetector
from ai_logic.game_state import GameState
from ai_logic.decision_maker import DecisionMaker
from ai_logic.strategy_engine import StrategyType
from game_interaction.move_executor import MoveExecutor
from utils.helpers import setup_logging

logger = logging.getLogger(__name__)


class CandyCrushAI:
    """Complete Candy Crush AI system"""

    def __init__(self, strategy_type: StrategyType = StrategyType.BALANCED):
        """Initialize the complete AI system"""
        setup_logging()

        # Initialize all components
        self.capture = DesktopScreenCapture()
        self.processor = ImageProcessor()
        self.grid_analyzer = GridAnalyzer()
        self.candy_detector = CandyDetector()
        self.game_state = GameState()
        self.decision_maker = DecisionMaker(strategy_type)
        self.move_executor = MoveExecutor()

        # System state
        self.initialized = False
        self.running = False
        self.moves_made = 0
        self.session_score = 0

        # Performance tracking
        self.session_stats = {
            'session_start': None,
            'moves_attempted': 0,
            'moves_successful': 0,
            'special_candies_created': 0,
            'total_score': 0,
            'decisions_made': 0
        }

        logger.info(f"Candy Crush AI initialized with {strategy_type.value} strategy")

    def initialize(self) -> bool:
        """Initialize the AI system with the current game"""
        try:
            logger.info("Initializing Candy Crush AI system...")

            # Check if game is running
            if not self.capture.is_app_running():
                logger.error("Candy Crush app not running")
                print("❌ Please start Candy Crush and try again")
                return False

            # Initialize screen capture
            if not self.capture.find_candy_crush_window():
                logger.error("Could not find Candy Crush window")
                print("❌ Could not locate Candy Crush window")
                return False

            # Capture and analyze initial board
            board_image = self.capture.capture_game_board()
            if board_image is None:
                logger.error("Failed to capture initial board")
                return False

            # Process image and detect grid
            processed_image = self.processor.preprocess_game_board(board_image)
            grid_detected, grid_info = self.grid_analyzer.detect_grid(processed_image)

            if not grid_detected:
                logger.error("Failed to detect game grid")
                print("❌ Could not detect game grid")
                return False

            # Initial candy detection
            detection_result = self.candy_detector.analyze_full_board(processed_image, self.grid_analyzer)
            if not self.game_state.update_from_detection(detection_result):
                logger.error("Failed to initialize game state")
                return False

            self.initialized = True
            self.session_stats['session_start'] = datetime.now()

            logger.info("AI system initialization completed successfully")
            print("✅ Candy Crush AI initialized and ready!")
            return True

        except Exception as e:
            logger.error(f"Error initializing AI system: {e}")
            print(f"❌ Initialization failed: {e}")
            return False

    def play_single_move(self) -> Dict:
        """Play a single move and return result"""
        try:
            if not self.initialized:
                return {'success': False, 'error': 'AI not initialized'}

            move_start_time = time.time()

            # Step 1: Capture and analyze current board
            logger.info("Analyzing current board state...")
            board_image = self.capture.capture_game_board()
            if board_image is None:
                return {'success': False, 'error': 'Failed to capture board'}

            # Step 2: Process and update game state
            processed_image = self.processor.preprocess_game_board(board_image)
            detection_result = self.candy_detector.analyze_full_board(processed_image, self.grid_analyzer)

            if not self.game_state.update_from_detection(detection_result):
                return {'success': False, 'error': 'Failed to update game state'}

            # Step 3: Make decision
            logger.info("Making decision...")
            decision = self.decision_maker.make_decision(self.game_state, self.grid_analyzer)

            if not decision:
                return {'success': False, 'error': 'No decision could be made'}

            self.session_stats['decisions_made'] += 1

            # Step 4: Execute decision
            execution_result = {'success': False}

            if decision['action'] == 'execute_move':
                logger.info(f"Executing move: {decision['move']['start']} → {decision['move']['end']}")
                execution_result = self.move_executor.execute_move(
                    decision['move'], self.grid_analyzer, self.capture
                )

            elif decision['action'] in ['wait_for_clear', 'request_shuffle', 'wait_and_reanalyze']:
                logger.info(f"Executing special action: {decision['action']}")
                execution_result = self.move_executor.execute_special_action(
                    decision['action'], self.capture
                )

            # Step 5: Update statistics
            self.session_stats['moves_attempted'] += 1
            if execution_result.get('success', False):
                self.session_stats['moves_successful'] += 1
                self.moves_made += 1

            move_time = time.time() - move_start_time

            # Step 6: Evaluate decision outcome
            outcome = {
                'successful': execution_result.get('success', False),
                'score_gained': 0,  # Would be calculated from actual game feedback
                'candies_cleared': decision['move'].get('affected_candies', 0),
                'execution_time': execution_result.get('execution_time', 0)
            }

            evaluation = self.decision_maker.evaluate_decision_outcome(decision, outcome)

            return {
                'success': True,
                'move_number': self.moves_made,
                'decision': decision,
                'execution_result': execution_result,
                'evaluation': evaluation,
                'total_time': move_time,
                'game_state_summary': self.game_state.get_state_summary()
            }

        except Exception as e:
            logger.error(f"Error playing single move: {e}")
            return {'success': False, 'error': str(e)}

    def play_continuous(self, max_moves: int = 50, max_time: int = 300) -> Dict:
        """
        Play continuously for specified moves or time
        Args:
            max_moves: Maximum number of moves to play
            max_time: Maximum time in seconds
        Returns:
            Session results
        """
        try:
            if not self.initialized:
                logger.error("AI not initialized")
                return {'success': False, 'error': 'AI not initialized'}

            logger.info(f"Starting continuous play - Max moves: {max_moves}, Max time: {max_time}s")
            print(f"🎮 Starting continuous play (max {max_moves} moves, {max_time}s)")

            self.running = True
            session_start = time.time()
            move_results = []

            while (self.running and
                   self.moves_made < max_moves and
                   (time.time() - session_start) < max_time):

                # Play single move
                move_result = self.play_single_move()
                move_results.append(move_result)

                if move_result['success']:
                    decision = move_result['decision']
                    execution = move_result['execution_result']

                    print(f"Move {self.moves_made}: {decision['reasoning']} "
                          f"(Score: {decision['score']:.1f}, "
                          f"Confidence: {decision['confidence']:.2f})")

                    if not execution['success']:
                        print(f"   ⚠️ Execution failed: {execution.get('error', 'Unknown error')}")
                        time.sleep(2)  # Wait before retry

                else:
                    error = move_result.get('error', 'Unknown error')
                    print(f"❌ Move failed: {error}")
                    time.sleep(3)  # Wait before retry

                # Brief pause between moves
                time.sleep(1)

            session_time = time.time() - session_start
            self.running = False

            # Calculate session statistics
            session_results = self._calculate_session_results(move_results, session_time)

            logger.info(f"Continuous play session completed - {self.moves_made} moves in {session_time:.1f}s")
            print(f"\n🎯 Session completed: {self.moves_made} moves in {session_time:.1f}s")

            return session_results

        except KeyboardInterrupt:
            logger.info("Continuous play interrupted by user")
            print("\n⏹️ Session stopped by user")
            self.running = False
            return {'success': True, 'interrupted': True}

        except Exception as e:
            logger.error(f"Error in continuous play: {e}")
            self.running = False
            return {'success': False, 'error': str(e)}

    def _calculate_session_results(self, move_results: List[Dict], session_time: float) -> Dict:
        """Calculate comprehensive session statistics"""
        successful_moves = sum(1 for result in move_results if result.get('success', False))

        total_score = sum(
            result.get('decision', {}).get('score', 0)
            for result in move_results if result.get('success', False)
        )

        avg_decision_time = 0
        if move_results:
            decision_times = [
                result.get('decision', {}).get('decision_time', 0)
                for result in move_results if result.get('success', False)
            ]
            avg_decision_time = sum(decision_times) / len(decision_times) if decision_times else 0

        return {
            'success': True,
            'session_time': session_time,
            'total_moves_attempted': len(move_results),
            'successful_moves': successful_moves,
            'success_rate': successful_moves / len(move_results) if move_results else 0,
            'total_score': total_score,
            'average_score_per_move': total_score / successful_moves if successful_moves > 0 else 0,
            'average_decision_time': avg_decision_time,
            'moves_per_minute': (successful_moves / session_time) * 60 if session_time > 0 else 0,
            'component_stats': {
                'decision_maker': self.decision_maker.get_decision_stats(),
                'move_executor': self.move_executor.get_execution_stats(),
                'candy_detector': self.candy_detector.get_detector_stats(),
                'grid_analyzer': self.grid_analyzer.get_grid_stats()
            }
        }

    def stop_playing(self):
        """Stop continuous play"""
        self.running = False
        logger.info("AI play stopped")

    def get_current_status(self) -> Dict:
        """Get current AI system status"""
        return {
            'initialized': self.initialized,
            'running': self.running,
            'moves_made': self.moves_made,
            'session_stats': self.session_stats,
            'game_state': self.game_state.get_state_summary() if self.initialized else None,
            'system_performance': {
                'decision_maker': self.decision_maker.get_decision_stats(),
                'move_executor': self.move_executor.get_execution_stats()
            }
        }


def main():
    """Main function for testing the complete AI system"""
    print("🍭 Candy Crush AI - Phase 4 Complete System")
    print("=" * 50)

    # Initialize AI with balanced strategy
    ai = CandyCrushAI(StrategyType.BALANCED)

    if not ai.initialize():
        print("Failed to initialize AI system")
        return

    # Show current board state
    current_state = ai.get_current_status()
    if current_state['game_state']:
        print("\n📋 Current Board State:")
        print(current_state['game_state']['board_string'])
        print(f"Possible moves: {current_state['game_state']['possible_moves']}")

    # Test single move
    print("\n🎯 Testing single move...")
    move_result = ai.play_single_move()

    if move_result['success']:
        decision = move_result['decision']
        print(f"✅ Move executed successfully!")
        print(f"   Decision: {decision['reasoning']}")
        print(f"   Score: {decision['score']:.1f}")
        print(f"   Confidence: {decision['confidence']:.2f}")
    else:
        print(f"❌ Move failed: {move_result.get('error')}")

    # Ask user if they want continuous play
    choice = input("\nWould you like to start continuous play? (y/n): ").lower()
    if choice == 'y':
        max_moves = int(input("Maximum moves (default 10): ") or "10")
        session_result = ai.play_continuous(max_moves=max_moves, max_time=120)

        if session_result.get('success'):
            print(f"\n📊 Session Results:")
            print(f"   Success rate: {session_result['success_rate']:.1%}")
            print(f"   Total score: {session_result['total_score']:.1f}")
            print(f"   Moves per minute: {session_result['moves_per_minute']:.1f}")

    print("\n🎉 Phase 4 testing completed!")


if __name__ == "__main__":
    main()
