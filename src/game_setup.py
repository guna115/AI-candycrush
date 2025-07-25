"""
Helper script to set up Candy Crush for testing
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from utils.helpers import open_candy_crush_web, setup_game_environment, setup_logging
from computer_vision.screen_capture import ScreenCapture


def main():
    """Set up and test with actual Candy Crush game"""
    setup_logging()

    print("🍭 Candy Crush AI - Game Setup & Testing")
    print("=" * 50)

    # Step 1: Open the game
    choice = input("Do you want to open Candy Crush in browser? (y/n): ").lower()
    if choice == 'y':
        open_candy_crush_web()

    # Step 2: Wait for setup
    setup_game_environment()

    # Step 3: Test screen capture with game
    print("\n🔍 Testing screen capture with game...")
    capture = ScreenCapture()

    # Capture current screen
    screenshot = capture.capture_full_screen()
    if screenshot:
        capture.save_screenshot(screenshot, "game_test_fullscreen.png")
        print("✅ Full screen with game captured")

    # Try to detect game region
    print("\n🎯 Attempting to detect game region...")
    region = capture.detect_game_region()

    if region:
        print(f"✅ Game region detected: {region}")
        game_shot = capture.capture_game_region(region)
        if game_shot is not None:
            capture.save_screenshot(game_shot, "game_detected_region.png")
            print("✅ Game region captured successfully")

        # Show preview
        print("\n📺 Starting 5-second preview of game region...")
        capture.preview_capture(duration=5)

    else:
        print("⚠️ Game region not auto-detected")
        print("📝 Manual setup may be needed in next phase")

    print("\n✅ Game setup and testing completed!")
    print("📁 Check screenshots folder for captured images")


if __name__ == "__main__":
    main()
