"""
Desktop Candy Crush setup and testing utility
"""
import sys
from pathlib import Path
import subprocess
import time

sys.path.insert(0, str(Path(__file__).parent))

from utils.helpers import setup_logging
from computer_vision.screen_capture import DesktopScreenCapture


def launch_candy_crush():
    """Attempt to launch Candy Crush app"""
    print("🍭 Looking for Candy Crush installation...")

    # Common installation paths
    possible_paths = [
        "C:\\Program Files\\WindowsApps\\king.com.CandyCrushSaga*\\CandyCrushSaga.exe",
        "C:\\Users\\%USERNAME%\\AppData\\Local\\Microsoft\\WindowsApps\\CandyCrushSaga.exe"
    ]

    print("📝 Please launch Candy Crush manually from:")
    print("   - Start Menu → Candy Crush Saga")
    print("   - Microsoft Store → Candy Crush Saga")
    print("   - Desktop shortcut (if available)")

    return True


def setup_desktop_game():
    """Set up desktop Candy Crush for AI testing"""
    print("🎮 Desktop Candy Crush AI Setup")
    print("=" * 40)

    setup_logging()
    capture = DesktopScreenCapture()

    # Step 1: Check if app is running
    if not capture.is_app_running():
        print("📱 Candy Crush app not detected")
        launch_candy_crush()

        print("\n⏳ Waiting for Candy Crush to start...")
        if not capture.wait_for_app(timeout=60):
            print("❌ Candy Crush not detected. Please start the app manually.")
            return False

    # Step 2: Find and capture app
    print("\n🔍 Detecting app window...")
    if capture.find_candy_crush_window():
        print("✅ App window found!")

        # Capture app
        screenshot = capture.capture_app_window()
        if screenshot is not None:
            capture.save_screenshot(screenshot, "setup_app_capture.png")
            print("✅ App captured successfully")

    # Step 3: Detect game board
    print("\n🎯 Detecting game board...")
    board_region = capture.detect_game_board_in_app()

    if board_region:
        print("✅ Game board detected and ready!")

        # Show app info
        info = capture.get_app_info()
        print(f"\n📊 App Information:")
        for key, value in info.items():
            print(f"   {key}: {value}")

        # Test capture
        print("\n📸 Testing game board capture...")
        board_shot = capture.capture_game_board()
        if board_shot is not None:
            capture.save_screenshot(board_shot, "setup_board_capture.png")
            print("✅ Game board capture successful!")

    print("\n🎉 Desktop setup complete!")
    print("📁 Screenshots saved to data/screenshots/")
    return True


if __name__ == "__main__":
    setup_desktop_game()
