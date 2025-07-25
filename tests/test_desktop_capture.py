"""
Test desktop app screen capture functionality
"""
import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from computer_vision.screen_capture import DesktopScreenCapture
from utils.helpers import setup_logging


def test_app_detection():
    """Test Candy Crush app detection"""
    print("🧪 Testing Candy Crush app detection...")

    setup_logging()
    capture = DesktopScreenCapture()

    # Check if app is running
    app_running = capture.is_app_running()
    print(f"📱 App running: {app_running}")

    if not app_running:
        print("⚠️ Candy Crush app not detected")
        print("📝 Please start the Candy Crush app and try again")
        return False

    # Find app window
    window_handle = capture.find_candy_crush_window()
    if window_handle:
        print(f"✅ Found app window: Handle {window_handle}")

        # Get window region
        region = capture.get_window_region(window_handle)
        if region:
            print(f"✅ Window region: {region}")

        return True
    else:
        print("❌ Could not find app window")
        return False


def test_app_capture():
    """Test capturing the app window"""
    print("\n🧪 Testing app window capture...")

    capture = DesktopScreenCapture()

    # Capture app window
    screenshot = capture.capture_app_window()
    if screenshot is not None:
        print(f"✅ App window captured - Shape: {screenshot.shape}")

        # Save screenshot
        saved_path = capture.save_screenshot(screenshot, "test_desktop_app.png")
        if saved_path:
            print(f"✅ Screenshot saved: {saved_path}")

        return True
    else:
        print("❌ Failed to capture app window")
        return False


def test_game_board_detection():
    """Test game board detection within app"""
    print("\n🧪 Testing game board detection...")

    capture = DesktopScreenCapture()

    # Detect game board
    board_region = capture.detect_game_board_in_app()
    if board_region:
        print(f"✅ Game board detected: {board_region}")

        # Capture just the game board
        board_screenshot = capture.capture_game_board()
        if board_screenshot is not None:
            print(f"✅ Game board captured - Shape: {board_screenshot.shape}")
            capture.save_screenshot(board_screenshot, "test_game_board.png")

        return True
    else:
        print("⚠️ Game board not detected")
        return False


def run_desktop_tests():
    """Run all desktop app tests"""
    print("🚀 Running Desktop Candy Crush Tests")
    print("=" * 50)

    try:
        # Test 1: App detection
        if not test_app_detection():
            print("\n❌ Please start Candy Crush desktop app first!")
            return False

        # Test 2: App capture
        test_app_capture()

        # Test 3: Game board detection
        test_game_board_detection()

        print("\n" + "=" * 50)
        print("✅ All desktop tests completed!")
        print("📁 Check data/screenshots/ for captured images")

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False

    return True


if __name__ == "__main__":
    run_desktop_tests()
