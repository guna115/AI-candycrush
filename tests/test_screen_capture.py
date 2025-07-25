"""
Test screen capture functionality
"""
import sys
import time
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Now use absolute imports instead of relative imports
from computer_vision.screen_capture import ScreenCapture
from utils.helpers import setup_logging


def test_basic_capture():
    """Test basic screen capture functionality"""
    print("🧪 Testing basic screen capture...")

    setup_logging()
    capture = ScreenCapture()

    # Test full screen capture
    screenshot = capture.capture_full_screen()
    if screenshot is not None:
        print(f"✅ Full screen capture successful - Shape: {screenshot.shape}")

        # Save test screenshot
        saved_path = capture.save_screenshot(screenshot, "test_fullscreen.png")
        if saved_path:
            print(f"✅ Screenshot saved: {saved_path}")
    else:
        print("❌ Full screen capture failed")

    # Test screen info
    info = capture.get_screen_info()
    print(f"📊 Screen info: {info}")





def test_game_region_detection():
    """Test automatic game region detection"""
    print("\n🧪 Testing game region detection...")

    capture = ScreenCapture()

    # Try to detect game region
    region = capture.detect_game_region()
    if region:
        print(f"✅ Game region detected: {region}")

        # Test capturing the detected region
        game_screenshot = capture.capture_game_region(region)
        if game_screenshot is not None:
            print(f"✅ Game region capture successful - Shape: {game_screenshot.shape}")
            capture.save_screenshot(game_screenshot, "test_game_region.png")
    else:
        print("⚠️ Game region not detected (normal if game not open)")


def test_manual_region():
    """Test manual region setting"""
    print("\n🧪 Testing manual region setting...")

    capture = ScreenCapture()

    # Set a test region (center quarter of screen)
    screen_width, screen_height = capture.screen_resolution
    test_region = (
        screen_width // 4,
        screen_height // 4,
        screen_width // 2,
        screen_height // 2
    )

    capture.set_game_region(*test_region)

    # Capture the manual region
    region_screenshot = capture.capture_game_region()
    if region_screenshot is not None:
        print(f"✅ Manual region capture successful - Shape: {region_screenshot.shape}")
        capture.save_screenshot(region_screenshot, "test_manual_region.png")


def test_preview_mode():
    """Test preview functionality"""
    print("\n🧪 Testing preview mode...")
    print("📺 Starting 3-second preview. You should see a window with live capture.")
    print("Press 'q' to quit early if needed.")

    capture = ScreenCapture()
    capture.preview_capture(duration=3)
    print("✅ Preview test completed")


def run_all_tests():
    """Run all screen capture tests"""
    print("🚀 Running Screen Capture Tests")
    print("=" * 50)

    try:
        test_basic_capture()
        test_game_region_detection()
        test_manual_region()
        test_preview_mode()

        print("\n" + "=" * 50)
        print("✅ All screen capture tests completed!")
        print("📁 Check the data/screenshots/ folder for saved test images")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        return False

    return True


if __name__ == "__main__":
    run_all_tests()
