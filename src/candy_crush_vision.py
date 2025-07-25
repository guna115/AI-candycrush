"""
Main integration module for Candy Crush AI computer vision system
Combines all Phase 3 components into a unified system
"""
import sys
from pathlib import Path
import cv2
import time
import logging
from typing import Dict, Optional

sys.path.insert(0, str(Path(__file__).parent))

from computer_vision.screen_capture import DesktopScreenCapture
from computer_vision.image_processor import ImageProcessor
from computer_vision.grid_analyzer import GridAnalyzer
from computer_vision.candy_detector import CandyDetector
from ai_logic.game_state import GameState
from utils.helpers import setup_logging

logger = logging.getLogger(__name__)


class CandyCrushVision:
    """Main vision system for Candy Crush AI"""

    def __init__(self):
        """Initialize the complete vision system"""
        setup_logging()

        # Initialize all components
        self.capture = DesktopScreenCapture()
        self.processor = ImageProcessor()
        self.grid_analyzer = GridAnalyzer()
        self.candy_detector = CandyDetector()
        self.game_state = GameState()

        # System state
        self.initialized = False
        self.last_analysis_time = None
        self.analysis_count = 0

        logger.info("Candy Crush Vision system initialized")

    def initialize_system(self) -> bool:
        """
        Initialize the vision system with the current game
        Returns:
            True if initialization successful
        """
        try:
            logger.info("Initializing vision system...")

            # Check if game is running
            if not self.capture.is_app_running():
                logger.error("Candy Crush app not running")
                return False

            # Capture initial board
            board_image = self.capture.capture_game_board()
            if board_image is None:
                logger.error("Failed to capture initial board")
                return False

            # Process and detect grid
            processed_image = self.processor.preprocess_game_board(board_image)
            grid_detected, grid_info = self.grid_analyzer.detect_grid(processed_image)

            if not grid_detected:
                logger.error("Failed to detect game grid")
                return False

            # Validate grid
            if not self.grid_analyzer.validate_grid():
                logger.warning("Grid validation failed, but continuing...")

            self.initialized = True
            logger.info("Vision system initialization completed successfully")
            return True

        except Exception as e:
            logger.error(f"Error initializing vision system: {e}")
            return False

    def analyze_current_board(self, save_debug: bool = False) -> Optional[Dict]:
        """
        Analyze the current game board state
        Args:
            save_debug: Whether to save debug images
        Returns:
            Dictionary with complete analysis results
        """
        try:
            if not self.initialized:
                logger.error("Vision system not initialized. Call initialize_system() first.")
                return None

            self.analysis_count += 1
            start_time = time.time()
            logger.info(f"Starting board analysis #{self.analysis_count}")

            # Step 1: Capture current board
            board_image = self.capture.capture_game_board()
            if board_image is None:
                logger.error("Failed to capture board")
                return None

            # Step 2: Preprocess image
            processed_image = self.processor.preprocess_game_board(board_image, save_debug=save_debug)

            # Step 3: Detect candies (grid is already detected)
            detection_result = self.candy_detector.analyze_full_board(processed_image, self.grid_analyzer)

            # Step 4: Update game state
            if not self.game_state.update_from_detection(detection_result):
                logger.error("Failed to update game state")
                return None

            # Calculate analysis time
            analysis_time = time.time() - start_time
            self.last_analysis_time = analysis_time

            # Compile complete results
            results = {
                'analysis_id': self.analysis_count,
                'analysis_time': analysis_time,
                'images': {
                    'original': board_image,
                    'processed': processed_image
                },
                'detection_result': detection_result,
                'game_state': self.game_state.get_state_summary(),
                'possible_moves': self.game_state.get_possible_moves(),
                'current_matches': self.game_state.find_matches(),
                'system_stats': self.get_system_stats()
            }

            logger.info(f"Board analysis completed in {analysis_time:.2f}s")
            return results

        except Exception as e:
            logger.error(f"Error in board analysis: {e}")
            return None

    def get_best_move(self) -> Optional[Dict]:
        """
        Get the best recommended move based on current board state
        Returns:
            Dictionary with move recommendation
        """
        try:
            if not self.initialized:
                return None

            possible_moves = self.game_state.get_possible_moves()

            if not possible_moves:
                return None

            # Simple scoring: prioritize moves that clear more candies
            best_move = max(possible_moves, key=lambda m: m['affected_candies'])

            return {
                'move': best_move,
                'score': best_move['affected_candies'],
                'confidence': 'high' if best_move['affected_candies'] >= 6 else 'medium'
            }

        except Exception as e:
            logger.error(f"Error getting best move: {e}")
            return None

    def continuous_monitoring(self, duration: int = 60, interval: float = 2.0):
        """
        Continuously monitor and analyze the game board
        Args:
            duration: How long to monitor (seconds)
            interval: Time between analyses (seconds)
        """
        try:
            if not self.initialized:
                logger.error("System not initialized")
                return

            logger.info(f"Starting continuous monitoring for {duration}s")
            start_time = time.time()

            while (time.time() - start_time) < duration:
                # Analyze current board
                results = self.analyze_current_board()

                if results:
                    # Get best move recommendation
                    best_move = self.get_best_move()

                    # Log current status
                    game_state = results['game_state']
                    logger.info(f"Analysis #{results['analysis_id']}: "
                                f"Moves: {game_state['possible_moves']}, "
                                f"Matches: {game_state['current_matches']}")

                    if best_move:
                        move = best_move['move']
                        logger.info(f"Best move: {move['start']} -> {move['end']} "
                                    f"(affects {move['affected_candies']} candies)")

                # Wait before next analysis
                time.sleep(interval)

            logger.info("Continuous monitoring completed")

        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
        except Exception as e:
            logger.error(f"Error in continuous monitoring: {e}")

    def get_system_stats(self) -> Dict:
        """Get comprehensive system statistics"""
        return {
            'initialized': self.initialized,
            'analyses_performed': self.analysis_count,
            'last_analysis_time': self.last_analysis_time,
            'capture_stats': self.capture.get_app_info(),
            'processor_stats': self.processor.get_processing_stats(),
            'grid_stats': self.grid_analyzer.get_grid_stats(),
            'detector_stats': self.candy_detector.get_detector_stats()
        }

    def save_current_state(self, filename: Optional[str] = None) -> str:
        """Save current system state to file"""
        try:
            import json
            from datetime import datetime

            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"vision_state_{timestamp}.json"

            state_data = {
                'system_stats': self.get_system_stats(),
                'game_state': self.game_state.export_state() if self.initialized else None,
                'timestamp': datetime.now().isoformat()
            }

            filepath = Path("data") / "states" / filename
            filepath.parent.mkdir(exist_ok=True)

            with open(filepath, 'w') as f:
                json.dump(state_data, f, indent=2, default=str)

            logger.info(f"System state saved to {filepath}")
            return str(filepath)

        except Exception as e:
            logger.error(f"Error saving system state: {e}")
            return ""


def main():
    """Main function for testing the complete vision system"""
    print("🍭 Candy Crush AI - Vision System")
    print("=" * 40)

    # Initialize vision system
    vision = CandyCrushVision()

    if not vision.initialize_system():
        print("❌ Failed to initialize vision system")
        print("   Make sure Candy Crush is running and visible")
        return

    print("✅ Vision system initialized successfully!")

    # Analyze current board
    print("\n🔍 Analyzing current board...")
    results = vision.analyze_current_board(save_debug=True)

    if results:
        print("✅ Board analysis completed!")

        # Display results
        game_state = results['game_state']
        print(f"\n📊 Analysis Results:")
        print(f"   Possible moves: {game_state['possible_moves']}")
        print(f"   Current matches: {game_state['current_matches']}")
        print(f"   Analysis time: {results['analysis_time']:.2f}s")

        # Show board state
        print(f"\n📋 Current Board:")
        print(results['game_state']['board_string'])

        # Get move recommendation
        best_move = vision.get_best_move()
        if best_move:
            move = best_move['move']
            print(f"\n🎯 Recommended Move:")
            print(f"   From: {move['start']} To: {move['end']}")
            print(f"   Will affect: {move['affected_candies']} candies")

        # Save state
        state_file = vision.save_current_state()
        print(f"\n💾 System state saved to: {state_file}")

    print("\n🎉 Vision system test completed!")


if __name__ == "__main__":
    main()
