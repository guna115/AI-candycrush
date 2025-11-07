"""
Test connection to live Candy Crush game
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from candy_crush_ai_optimized import OptimizedCandyCrushAI
from ai_logic.strategy_engine import StrategyType


def test_live_connection():
    """Test connection to live game"""
    print("🎮 Testing Live Game Connection...")

    # Initialize AI
    ai = OptimizedCandyCrushAI(StrategyType.BALANCED)

    try:
        # Attempt to connect
        print("1. Looking for Candy Crush window...")
        if ai.capture.is_app_running():
            print("✅ Candy Crush app detected!")

            print("2. Attempting to capture game window...")
            if ai.capture.find_candy_crush_window():
                print("✅ Game window found!")

                print("3. Testing screenshot capture...")
                screenshot = ai.capture.capture_game_board()
                if screenshot is not None:
                    print(f"✅ Screenshot captured - Size: {screenshot.shape}")

                    print("4. Testing grid detection...")
                    processed = ai.processor.preprocess_game_board_optimized(screenshot)
                    grid_detected, grid_info = ai.grid_analyzer.detect_grid(processed)

                    if grid_detected:
                        print("✅ Game grid detected successfully!")
                        print(f"   Method: {grid_info['detection_method']}")
                        print(f"   Cell size: {grid_info['average_cell_size']:.1f}")
                        return True
                    else:
                        print("❌ Could not detect game grid")
                else:
                    print("❌ Could not capture screenshot")
            else:
                print("❌ Could not find game window")
        else:
            print("❌ Candy Crush app not running")

    except Exception as e:
        print(f"❌ Connection failed: {e}")

    finally:
        ai.cleanup()

    return False


if __name__ == "__main__":
    success = test_live_connection()
    if success:
        print("\n🎉 Connection successful! Ready for live gameplay.")
    else:
        print("\n⚠️ Connection failed. Check setup and try again.")
