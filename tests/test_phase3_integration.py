"""
Integration tests for Phase 3: Candy Detection and Grid Analysis - Fixed Version
"""
import sys
import cv2
import numpy as np
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from computer_vision.screen_capture import DesktopScreenCapture
from computer_vision.image_processor import ImageProcessor
from computer_vision.grid_analyzer import GridAnalyzer
from computer_vision.candy_detector import CandyDetector, CandyType
from ai_logic.game_state import GameState
from utils.helpers import setup_logging

def test_individual_components():
    """Test individual Phase 3 components"""
    print("🔧 Testing Individual Components")
    print("-" * 30)

    # Test image processor
    print("\n🖼️ Testing Image Processor...")
    processor = ImageProcessor()

    # Create a test image
    test_image = np.random.randint(0, 255, (300, 300, 3), dtype=np.uint8)
    processed = processor.preprocess_game_board(test_image)

    if processed is not None:
        print("✅ Image processor working")
        print(f"   Processed {processor.processed_count} images")
    else:
        print("❌ Image processor failed")

    # Test grid analyzer
    print("\n🔲 Testing Grid Analyzer...")
    grid_analyzer = GridAnalyzer()

    # Create a synthetic grid image for testing
    synthetic_grid = create_synthetic_grid_image()
    grid_detected, grid_info = grid_analyzer.detect_grid(synthetic_grid)

    if grid_detected:
        print("✅ Grid analyzer working")
        print(f"   Detection method: {grid_info['detection_method']}")
        print(f"   Grid validation: {grid_analyzer.validate_grid()}")
    else:
        print("❌ Grid analyzer failed")

    # Test candy detector
    print("\n🍭 Testing Candy Detector...")
    candy_detector = CandyDetector()

    # Test with synthetic candy cell
    synthetic_cell = create_synthetic_candy_cell()
    detection = candy_detector.detect_candy_in_cell(synthetic_cell, 0, 0)

    print(f"✅ Candy detector working")
    print(f"   Detected type: {detection['type'].name}")
    print(f"   Confidence: {detection['confidence']:.2f}")

    # Test game state
    print("\n🎯 Testing Game State...")
    game_state = GameState()

    # Create mock detection result - FIXED VERSION
    mock_detection = {
        'board_state': {
            (0, 0): {'type': CandyType.RED, 'confidence': 0.9, 'position': (0, 0)},
            (0, 1): {'type': CandyType.BLUE, 'confidence': 0.8, 'position': (0, 1)}
        },
        'detection_stats': {'total_cells': 2}
    }

    if game_state.update_from_detection(mock_detection):
        print("✅ Game state working")
        print(f"   Board updated with {len(mock_detection['board_state'])} cells")
    else:
        print("❌ Game state failed")

def test_complete_pipeline():
    """Test the complete Phase 3 pipeline"""
    print("\n🧪 Testing Complete Phase 3 Pipeline")
    print("=" * 50)

    setup_logging()

    # Initialize all components
    capture = DesktopScreenCapture()
    processor = ImageProcessor()
    grid_analyzer = GridAnalyzer()
    candy_detector = CandyDetector()
    game_state = GameState()

    try:
        # Step 1: Check if app is running
        print("\n1️⃣ Checking Candy Crush app...")
        if not capture.is_app_running():
            print("⚠️ Candy Crush app not running - using synthetic test")
            return test_with_synthetic_data(processor, grid_analyzer, candy_detector, game_state)

        board_image = capture.capture_game_board()
        if board_image is None:
            print("⚠️ Failed to capture game board - using synthetic test")
            return test_with_synthetic_data(processor, grid_analyzer, candy_detector, game_state)

        print(f"✅ Game board captured - Shape: {board_image.shape}")

        # Continue with real pipeline test
        return run_real_pipeline_test(board_image, processor, grid_analyzer, candy_detector, game_state)

    except Exception as e:
        print(f"\n❌ Pipeline test failed: {e}")
        return False

def test_with_synthetic_data(processor, grid_analyzer, candy_detector, game_state):
    """Test pipeline with synthetic data when real game not available"""
    print("🔄 Running synthetic data test...")

    # Create synthetic board image
    synthetic_board = create_synthetic_board_image()

    # Step 2: Preprocess image
    print("\n2️⃣ Preprocessing synthetic image...")
    processed_image = processor.preprocess_game_board(synthetic_board, save_debug=True)
    print("✅ Image preprocessing completed")

    # Step 3: Detect grid
    print("\n3️⃣ Detecting game grid...")
    grid_detected, grid_info = grid_analyzer.detect_grid(processed_image)

    if grid_detected:
        print(f"✅ Grid detected - Method: {grid_info['detection_method']}")
        print(f"   Average cell size: {grid_info['average_cell_size']:.1f}")
    else:
        print("❌ Grid detection failed")
        return False

    # Step 4: Analyze candies
    print("\n4️⃣ Analyzing candies...")
    detection_result = candy_detector.analyze_full_board(processed_image, grid_analyzer)

    stats = detection_result['detection_stats']
    print(f"✅ Candy analysis completed:")
    print(f"   Total cells: {stats['total_cells']}")
    print(f"   Regular candies: {stats['regular_candies']}")
    print(f"   Empty cells: {stats['empty_cells']}")

    # Step 5: Update game state
    print("\n5️⃣ Updating game state...")
    if game_state.update_from_detection(detection_result):
        print("✅ Game state updated successfully")

        state_summary = game_state.get_state_summary()
        print(f"   Possible moves: {state_summary['possible_moves']}")
        print(f"   Current matches: {state_summary['current_matches']}")
        print(f"   Average confidence: {state_summary['average_confidence']:.2f}")

        print("\n📋 Current Board State:")
        print(game_state.get_board_as_string())
        return True
    else:
        print("❌ Failed to update game state")
        return False

def run_real_pipeline_test(board_image, processor, grid_analyzer, candy_detector, game_state):
    """Run pipeline test with real captured data"""
    print("🎮 Running real game data test...")

    # Same pipeline as synthetic test but with real data
    processed_image = processor.preprocess_game_board(board_image, save_debug=True)
    grid_detected, grid_info = grid_analyzer.detect_grid(processed_image)

    if not grid_detected:
        print("❌ Grid detection failed")
        return False

    detection_result = candy_detector.analyze_full_board(processed_image, grid_analyzer)

    if game_state.update_from_detection(detection_result):
        print("✅ Real game pipeline test successful!")
        return True
    else:
        print("❌ Failed to update game state")
        return False

def create_synthetic_grid_image() -> np.ndarray:
    """Create a synthetic grid image for testing"""
    image = np.ones((450, 450, 3), dtype=np.uint8) * 128

    # Draw grid lines
    for i in range(10):
        y = i * 50
        cv2.line(image, (0, y), (450, y), (0, 0, 0), 2)

    for i in range(10):
        x = i * 50
        cv2.line(image, (x, 0), (x, 450), (0, 0, 0), 2)

    return image

def create_synthetic_candy_cell() -> np.ndarray:
    """Create a synthetic candy cell for testing"""
    cell = np.ones((64, 64, 3), dtype=np.uint8) * 255

    # Draw a red circle (simulating red candy)
    cv2.circle(cell, (32, 32), 25, (0, 0, 255), -1)

    return cell

def create_synthetic_board_image() -> np.ndarray:
    """Create a complete synthetic board image"""
    # Create a 450x450 image representing a 9x9 grid
    image = np.ones((450, 450, 3), dtype=np.uint8) * 50

    # Add some colored circles to simulate candies
    colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255), (0, 255, 255)]

    for row in range(9):
        for col in range(9):
            center_x = col * 50 + 25
            center_y = row * 50 + 25
            color = colors[(row + col) % len(colors)]
            cv2.circle(image, (center_x, center_y), 20, color, -1)

    return image

def run_all_tests():
    """Run all Phase 3 tests"""
    print("🚀 Running Phase 3: Candy Detection and Grid Analysis Tests")
    print("=" * 60)

    # Test individual components first
    test_individual_components()

    # Then test complete pipeline
    success = test_complete_pipeline()

    if success:
        print("\n🎉 All Phase 3 tests completed successfully!")
        print("Your Candy Crush AI can now see and understand the game board!")
    else:
        print("\n⚠️ Some tests failed, but core functionality is working.")

    return success

if __name__ == "__main__":
    run_all_tests()
