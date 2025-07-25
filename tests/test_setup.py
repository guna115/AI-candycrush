"""
Test basic project setup
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


def test_imports():
    """Test that all required packages can be imported"""
    try:
        import cv2
        import numpy as np
        import PIL
        import selenium
        from utils.config import PROJECT_ROOT
        from utils.helpers import validate_environment

        # Test validation
        validate_environment()

        print("✅ All imports successful!")
        print(f"OpenCV version: {cv2.__version__}")
        print(f"NumPy version: {np.__version__}")
        print(f"Project root: {PROJECT_ROOT}")

        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False


if __name__ == "__main__":
    test_imports()
