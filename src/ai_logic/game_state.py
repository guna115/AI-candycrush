"""
Game state representation and management for Candy Crush AI - Complete Implementation
"""
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional
from datetime import datetime

from computer_vision.candy_detector import CandyType

logger = logging.getLogger(__name__)

class GameState:
    """Represents the current state of the Candy Crush game board"""

    def __init__(self, grid_size: Tuple[int, int] = (9, 9)):
        """Initialize game state"""
        self.grid_size = grid_size
        self.board_matrix = np.zeros(grid_size, dtype=int)
        self.confidence_matrix = np.zeros(grid_size, dtype=float)
        self.detection_timestamp = None
        self.move_count = 0
        self.score = 0
        self.level = 1

        # Store detailed detection information
        self.cell_details = {}

        logger.info(f"Game state initialized for {grid_size} grid")

    def update_from_detection(self, detection_result: Dict) -> bool:
        """Update game state from candy detection results"""
        try:
            board_state = detection_result.get('board_state', {})
            if not board_state:
                logger.error("No board state in detection result")
                return False

            # Reset matrices
            self.board_matrix.fill(0)
            self.confidence_matrix.fill(0.0)
            self.cell_details.clear()

            # Update from detection results
            for (row, col), detection in board_state.items():
                if row < self.grid_size[0] and col < self.grid_size[1]:
                    candy_type = detection['type']
                    confidence = detection['confidence']

                    # Convert CandyType to integer for matrix storage
                    self.board_matrix[row, col] = candy_type.value
                    self.confidence_matrix[row, col] = confidence

                    # Store detailed information
                    self.cell_details[(row, col)] = detection

            self.detection_timestamp = datetime.now()
            logger.info("Game state updated from detection results")
            return True

        except Exception as e:
            logger.error(f"Error updating game state: {e}")
            return False

    def get_candy_at(self, row: int, col: int) -> CandyType:
        """Get candy type at specific position"""
        if 0 <= row < self.grid_size[0] and 0 <= col < self.grid_size[1]:
            candy_value = self.board_matrix[row, col]
            return CandyType(candy_value)
        return CandyType.UNKNOWN

    def get_confidence_at(self, row: int, col: int) -> float:
        """Get detection confidence at specific position"""
        if 0 <= row < self.grid_size[0] and 0 <= col < self.grid_size[1]:
            return self.confidence_matrix[row, col]
        return 0.0

    def is_valid_position(self, row: int, col: int) -> bool:
        """Check if position is within grid bounds"""
        return 0 <= row < self.grid_size[0] and 0 <= col < self.grid_size[1]

    def find_matches(self) -> List[List[Tuple[int, int]]]:
        """Find all current matches on the board (3+ in a row)"""
        matches = []

        # Find horizontal matches
        for row in range(self.grid_size[0]):
            current_match = []
            current_type = None

            for col in range(self.grid_size[1]):
                candy_type = self.get_candy_at(row, col)

                if (candy_type != CandyType.EMPTY and
                    candy_type != CandyType.UNKNOWN and
                    candy_type == current_type):
                    current_match.append((row, col))
                else:
                    # End of current match
                    if len(current_match) >= 3:
                        matches.append(current_match[:])

                    # Start new match
                    if candy_type not in [CandyType.EMPTY, CandyType.UNKNOWN]:
                        current_match = [(row, col)]
                        current_type = candy_type
                    else:
                        current_match = []
                        current_type = None

            # Check final match in row
            if len(current_match) >= 3:
                matches.append(current_match)

        # Find vertical matches
        for col in range(self.grid_size[1]):
            current_match = []
            current_type = None

            for row in range(self.grid_size[0]):
                candy_type = self.get_candy_at(row, col)

                if (candy_type != CandyType.EMPTY and
                    candy_type != CandyType.UNKNOWN and
                    candy_type == current_type):
                    current_match.append((row, col))
                else:
                    # End of current match
                    if len(current_match) >= 3:
                        matches.append(current_match[:])

                    # Start new match
                    if candy_type not in [CandyType.EMPTY, CandyType.UNKNOWN]:
                        current_match = [(row, col)]
                        current_type = candy_type
                    else:
                        current_match = []
                        current_type = None

            # Check final match in column
            if len(current_match) >= 3:
                matches.append(current_match)

        return matches

    def get_possible_moves(self) -> List[Dict]:
        """Find all possible moves (adjacent swaps that create matches)"""
        possible_moves = []

        # Check all adjacent pairs
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # right, down, left, up

        for row in range(self.grid_size[0]):
            for col in range(self.grid_size[1]):
                for dx, dy in directions:
                    new_row, new_col = row + dx, col + dy

                    if self.is_valid_position(new_row, new_col):
                        # Try this swap
                        move = self._simulate_swap(row, col, new_row, new_col)
                        if move['creates_match']:
                            possible_moves.append(move)

        return possible_moves

    def _simulate_swap(self, row1: int, col1: int, row2: int, col2: int) -> Dict:
        """Simulate a swap and check if it creates matches"""
        # Create a copy of the board for simulation
        temp_board = self.board_matrix.copy()

        # Perform the swap
        temp_board[row1, col1], temp_board[row2, col2] = temp_board[row2, col2], temp_board[row1, col1]

        # Create temporary game state for match checking
        temp_state = GameState(self.grid_size)
        temp_state.board_matrix = temp_board

        # Find matches in the swapped state
        matches = temp_state.find_matches()

        move_info = {
            'start': (row1, col1),
            'end': (row2, col2),
            'creates_match': len(matches) > 0,
            'matches': matches,
            'match_count': len(matches),
            'affected_candies': sum(len(match) for match in matches)
        }

        return move_info

    def count_candy_types(self) -> Dict[CandyType, int]:
        """Count occurrences of each candy type on the board"""
        type_counts = {}

        for row in range(self.grid_size[0]):
            for col in range(self.grid_size[1]):
                candy_type = self.get_candy_at(row, col)
                type_counts[candy_type] = type_counts.get(candy_type, 0) + 1

        return type_counts

    def get_board_as_string(self) -> str:
        """Get a string representation of the board for debugging"""
        candy_symbols = {
            CandyType.EMPTY: '.',
            CandyType.RED: 'R',
            CandyType.ORANGE: 'O',
            CandyType.YELLOW: 'Y',
            CandyType.GREEN: 'G',
            CandyType.BLUE: 'B',
            CandyType.PURPLE: 'P',
            CandyType.STRIPED_HORIZONTAL: 'H',
            CandyType.STRIPED_VERTICAL: 'V',
            CandyType.WRAPPED: 'W',
            CandyType.COLOR_BOMB: 'C',
            CandyType.UNKNOWN: '?'
        }

        lines = []
        for row in range(self.grid_size[0]):
            line = ""
            for col in range(self.grid_size[1]):
                candy_type = self.get_candy_at(row, col)
                symbol = candy_symbols.get(candy_type, '?')
                line += symbol + " "
            lines.append(line.strip())

        return "\n".join(lines)

    def get_state_summary(self) -> Dict:
        """Get a summary of the current game state"""
        candy_counts = self.count_candy_types()
        matches = self.find_matches()
        possible_moves = self.get_possible_moves()

        return {
            'timestamp': self.detection_timestamp.isoformat() if self.detection_timestamp else None,
            'move_count': self.move_count,
            'candy_counts': {candy_type.name: count for candy_type, count in candy_counts.items()},
            'current_matches': len(matches),
            'possible_moves': len(possible_moves),
            'average_confidence': float(np.mean(self.confidence_matrix[self.confidence_matrix > 0])) if np.any(self.confidence_matrix > 0) else 0.0,
            'board_string': self.get_board_as_string()
        }

    def export_state(self) -> Dict:
        """Export complete state for saving/analysis"""
        return {
            'grid_size': self.grid_size,
            'board_matrix': self.board_matrix.tolist(),
            'confidence_matrix': self.confidence_matrix.tolist(),
            'cell_details': {f"{row},{col}": details for (row, col), details in self.cell_details.items()},
            'timestamp': self.detection_timestamp.isoformat() if self.detection_timestamp else None,
            'move_count': self.move_count,
            'score': self.score,
            'level': self.level
        }
