"""
Quick fix for window capture issues
"""
import sys
from pathlib import Path
import cv2
import numpy as np
import pyautogui
import time

sys.path.insert(0, str(Path(__file__).parent))

from computer_vision.screen_capture import DesktopScreenCapture


def test_fixed_capture():
    """Test the fixed capture method"""
    print("🔧 Testing Fixed Window Capture...")

    capture = DesktopScreenCapture()

    # Step 1: Find game window
    if not capture.is_app_running():
        print("❌ Candy Crush not running")
        return False

    if not capture.find_candy_crush_window():
        print("❌ Could not find game window")
        return False

    print("✅ Game window found")

    # Step 2: Get window region and fix coordinates
    region = capture.get_window_region(capture.app_window_handle)
    if region:
        left, top, width, height = region
        print(f"📐 Original region: ({left}, {top}, {width}, {height})")

        # Fix negative coordinates
        screen_width, screen_height = pyautogui.size()

        if left < 0:
            width += left
            left = 0
        if top < 0:
            height += top
            top = 0

        width = min(width, screen_width - left)
        height = min(height, screen_height - top)

        print(f"📐 Fixed region: ({left}, {top}, {width}, {height})")

        # Step 3: Test capture with fixed coordinates
        if width > 0 and height > 0:
            try:
                # Click on window to focus it
                center_x = left + width // 2
                center_y = top + height // 2
                pyautogui.click(center_x, center_y)
                time.sleep(0.5)

                # Capture screenshot
                screenshot = pyautogui.screenshot(region=(left, top, width, height))
                screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

                # Save test screenshot
                cv2.imwrite("test_capture_fixed.png", screenshot_cv)
                print(f"✅ Capture successful! Size: {screenshot_cv.shape}")
                print("📁 Screenshot saved as 'test_capture_fixed.png'")
                return True

            except Exception as e:
                print(f"❌ Capture failed: {e}")

    return False


if __name__ == "__main__":
    print("🎮 Candy Crush AI - Window Capture Fix")
    print("=" * 45)

    input("1. Make sure Candy Crush is open and visible\n2. Press Enter to test...")

    if test_fixed_capture():
        print("\n🎉 Window capture fixed! You can now run the full AI.")
    else:
        print("\n⚠️ Still having issues. Try repositioning the game window.")
