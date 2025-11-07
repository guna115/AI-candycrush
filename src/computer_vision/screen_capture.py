"""
Screen capture functionality for Candy Crush AI - Desktop App Version
"""
import cv2
import numpy as np
import pyautogui
import time
from pathlib import Path
import logging
from typing import Tuple, Optional, Dict, List
from datetime import datetime
import psutil
import win32gui
import win32ui
import win32con

from utils.config import SCREENSHOTS_DIR, SCREENSHOT_REGION, DESKTOP_APP_DETECTION

logger = logging.getLogger(__name__)

class DesktopScreenCapture:
    """Enhanced screen capture for desktop Candy Crush application"""

    def __init__(self):
        """Initialize screen capture with desktop app detection"""
        # PyAutoGUI safety settings
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1

        # Desktop app specific attributes
        self.app_window_handle = None
        self.app_window_rect = None
        self.game_region = SCREENSHOT_REGION
        self.last_screenshot = None
        self.screenshot_count = 0
        self.screen_resolution = pyautogui.size()

        logger.info(f"Desktop screen capture initialized - Resolution: {self.screen_resolution}")

    def find_candy_crush_window(self) -> Optional[int]:
        """Find the Candy Crush desktop app window"""
        def enum_window_callback(hwnd, windows):
            if win32gui.IsWindowVisible(hwnd):
                window_title = win32gui.GetWindowText(hwnd)
                for pattern in DESKTOP_APP_DETECTION["window_title_patterns"]:
                    if pattern.lower() in window_title.lower():
                        windows.append((hwnd, window_title))
            return True

        windows = []
        win32gui.EnumWindows(enum_window_callback, windows)

        if windows:
            # Return the first matching window
            self.app_window_handle = windows[0][0]
            window_title = windows[0][1]
            logger.info(f"Found Candy Crush window: '{window_title}'")
            return self.app_window_handle

        logger.warning("Candy Crush window not found")
        return None

    def get_window_region(self, hwnd: int) -> Tuple[int, int, int, int]:
        """Get the window coordinates and dimensions"""
        try:
            rect = win32gui.GetWindowRect(hwnd)
            left, top, right, bottom = rect
            width = right - left
            height = bottom - top

            self.app_window_rect = (left, top, width, height)
            logger.info(f"Window region: {self.app_window_rect}")
            return self.app_window_rect

        except Exception as e:
            logger.error(f"Error getting window region: {e}")
            return None

        def capture_app_window(self) -> np.ndarray:
            """Capture the Candy Crush app window - FIXED VERSION"""
            try:
                if not self.app_window_handle:
                    if not self.find_candy_crush_window():
                        return None

                if not self.app_window_rect:
                    if not self.get_window_region(self.app_window_handle):
                        return None

                # Get window coordinates with safety checks
                left, top, width, height = self.app_window_rect
                screen_width, screen_height = pyautogui.size()

                # Fix negative coordinates
                if left < 0:
                    width += left
                    left = 0
                if top < 0:
                    height += top
                    top = 0

                # Ensure valid dimensions
                width = max(10, min(width, screen_width - left))
                height = max(10, min(height, screen_height - top))

                # Capture without SetForegroundWindow
                screenshot = pyautogui.screenshot(region=(left, top, width, height))
                screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

                self.last_screenshot = screenshot_cv
                self.screenshot_count += 1
                return screenshot_cv

            except Exception as e:
                logger.error(f"Error capturing app window: {e}")
                return None

    def detect_game_board_in_app(self) -> Tuple[int, int, int, int]:
        """Detect the game board region within the app window"""
        try:
            app_screenshot = self.capture_app_window()
            if app_screenshot is None:
                return None

            # Convert to HSV for better game board detection
            hsv = cv2.cvtColor(app_screenshot, cv2.COLOR_BGR2HSV)

            # Desktop Candy Crush typically has a darker game board area
            lower_board = np.array([200, 30, 30])
            upper_board = np.array([220, 255, 200])

            # Create mask
            mask = cv2.inRange(hsv, lower_board, upper_board)

            # Find contours
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            if contours:
                # Find the largest roughly square contour
                for contour in sorted(contours, key=cv2.contourArea, reverse=True):
                    area = cv2.contourArea(contour)
                    if area < 20000:  # Too small
                        continue

                    x, y, w, h = cv2.boundingRect(contour)
                    aspect_ratio = w / h

                    # Game board should be roughly square
                    if 0.7 <= aspect_ratio <= 1.3:
                        # Convert to screen coordinates
                        screen_x = self.app_window_rect[0] + x
                        screen_y = self.app_window_rect[1] + y

                        self.game_region = (screen_x, screen_y, w, h)
                        logger.info(f"Game board detected in app: {self.game_region}")
                        return self.game_region

            logger.warning("Could not detect game board in app")
            return None

        except Exception as e:
            logger.error(f"Error detecting game board: {e}")
            return None

    def capture_game_board(self) -> np.ndarray:
        """Capture just the game board area"""
        try:
            if not self.game_region:
                if not self.detect_game_board_in_app():
                    # Fallback to full app window
                    return self.capture_app_window()

            # Capture the game board region
            left, top, width, height = self.game_region
            screenshot = pyautogui.screenshot(region=(left, top, width, height))

            # Convert to OpenCV format
            screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

            self.last_screenshot = screenshot_cv
            self.screenshot_count += 1
            logger.debug(f"Game board captured: {self.game_region}")
            return screenshot_cv

        except Exception as e:
            logger.error(f"Failed to capture game board: {e}")
            return None

    def is_app_running(self) -> bool:
        """Check if Candy Crush app is currently running"""
        for process in psutil.process_iter(['name']):
            try:
                if any(proc_name.lower() in process.info['name'].lower()
                      for proc_name in DESKTOP_APP_DETECTION["process_names"]):
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return False

    def wait_for_app(self, timeout: int = 30) -> bool:
        """Wait for the Candy Crush app to be running"""
        logger.info(f"Waiting for Candy Crush app (timeout: {timeout}s)")

        start_time = time.time()
        while (time.time() - start_time) < timeout:
            if self.is_app_running():
                logger.info("Candy Crush app detected!")
                time.sleep(2)  # Give it time to fully load
                return True
            time.sleep(1)

        logger.warning("Candy Crush app not detected within timeout")
        return False

    def save_screenshot(self, image: np.ndarray, filename: Optional[str] = None) -> str:
        """Save screenshot to disk"""
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
                filename = f"desktop_screenshot_{timestamp}.png"

            filepath = SCREENSHOTS_DIR / filename
            success = cv2.imwrite(str(filepath), image)

            if success:
                logger.info(f"Screenshot saved: {filepath}")
                return str(filepath)
            else:
                logger.error("Failed to save screenshot")
                return None

        except Exception as e:
            logger.error(f"Error saving screenshot: {e}")
            return None

    def get_app_info(self) -> Dict:
        """Get information about the Candy Crush app"""
        return {
            "app_running": self.is_app_running(),
            "window_handle": self.app_window_handle,
            "window_region": self.app_window_rect,
            "game_board_region": self.game_region,
            "screenshots_taken": self.screenshot_count,
            "screen_resolution": self.screen_resolution
        }
