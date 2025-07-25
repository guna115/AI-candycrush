"""
Test runner for Candy Crush AI project
"""
import sys
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import and run tests
from tests.test_screen_capture import run_all_tests

if __name__ == "__main__":
    print("🚀 Running Candy Crush AI Tests")
    print("=" * 50)
    run_all_tests()
