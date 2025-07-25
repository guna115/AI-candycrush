"""
Main entry point for Candy Crush AI
"""
import sys
from pathlib import Path

# Add src directory to Python path
sys.path.append(str(Path(__file__).parent))

from utils.config import PROJECT_ROOT
from utils.helpers import setup_logging


def main():
    """Main function to start the Candy Crush AI"""
    print("🍭 Candy Crush AI Starting...")
    print(f"Project Root: {PROJECT_ROOT}")

    # Setup logging
    setup_logging()

    print("✅ Setup complete! Ready to begin development.")
    print("\nNext steps:")
    print("1. Implement screen capture functionality")
    print("2. Create candy detection system")
    print("3. Build game interaction module")


if __name__ == "__main__":
    main()
