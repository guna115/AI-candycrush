"""
Strategy engine for Candy Crush AI
Implements different strategic approaches and game planning
"""
import logging
import random
from typing import Dict, List, Tuple, Optional
from enum import Enum

from computer_vision.candy_detector import CandyType
from ai_logic.move_scorer import MoveScorer

logger = logging.getLogger(__name__)


class StrategyType(Enum):
    """Different strategy approaches"""
    AGGRESSIVE = "aggressive"  # Go for highest scores immediately
    CONSERVATIVE = "conservative"  # Focus on safe, guaranteed matches
    BALANCED = "balanced"  # Mix of aggressive and conservative
    SPECIAL_FOCUS = "special_focus"  # Prioritize special candy creation
    ADAPTIVE = "adaptive"  # Adapt based on board state


class StrategyEngine:
    """Main strategy engine that determines overall approach"""

    def __init__(self, strategy_type: StrategyType = StrategyType.BALANCED):
        """Initialize strategy engine"""
        self.strategy_type = strategy_type
        self.move_scorer = MoveScorer()
        self.move_history = []
        self.strategy_stats = {
            'moves_made': 0,
            'successful_moves': 0,
            'special_candies_created': 0,
            'total_score': 0
        }

        # Strategy-specific parameters
        self.strategy_params = self._init_strategy_params()

        logger.info(f"Strategy engine initialized with {strategy_type.value} approach")

    def _init_strategy_params(self) -> Dict:
        """Initialize parameters based on strategy type"""
        if self.strategy_type == StrategyType.AGGRESSIVE:
            return {
                'risk_tolerance': 0.8,
                'min_move_score': 30,
                'special_candy_priority': 0.6,
                'cascade_importance': 0.9,
                'immediate_reward_bias': 1.2
            }
        elif self.strategy_type == StrategyType.CONSERVATIVE:
            return {
                'risk_tolerance': 0.3,
                'min_move_score': 15,
                'special_candy_priority': 0.3,
                'cascade_importance': 0.4,
                'immediate_reward_bias': 0.8
            }
        elif self.strategy_type == StrategyType.SPECIAL_FOCUS:
            return {
                'risk_tolerance': 0.6,
                'min_move_score': 20,
                'special_candy_priority': 1.5,
                'cascade_importance': 0.7,
                'immediate_reward_bias': 0.6
            }
        elif self.strategy_type == StrategyType.ADAPTIVE:
            return {
                'risk_tolerance': 0.5,
                'min_move_score': 20,
                'special_candy_priority': 0.8,
                'cascade_importance': 0.7,
                'immediate_reward_bias': 1.0
            }
        else:  # BALANCED
            return {
                'risk_tolerance': 0.5,
                'min_move_score': 20,
                'special_candy_priority': 0.8,
                'cascade_importance': 0.7,
                'immediate_reward_bias': 1.0
            }

    def choose_best_move(self, possible_moves: List[Dict], game_state, grid_analyzer) -> Optional[Dict]:
        """
        Choose the best move based on current strategy
        Args:
            possible_moves: List of possible moves from game state
            game_state: Current GameState instance
            grid_analyzer: GridAnalyzer instance
        Returns:
            Best move dictionary or None if no good moves
        """
        try:
            if not possible_moves:
                logger.warning("No possible moves available")
                return None

            # Score all moves
            scored_moves = self.move_scorer.score_all_moves(possible_moves, game_state, grid_analyzer)

            if not scored_moves:
                logger.warning("No moves could be scored")
                return None

            # Apply strategy-specific filtering and selection
            best_move = self._apply_strategy_selection(scored_moves, game_state)

            # Update strategy stats
            if best_move:
                self.strategy_stats['moves_made'] += 1
                self.move_history.append(best_move)

                # Keep only last 10 moves in history
                if len(self.move_history) > 10:
                    self.move_history.pop(0)

            logger.info(
                f"Selected move with score {best_move['total_score']:.1f} using {self.strategy_type.value} strategy")
            return best_move

        except Exception as e:
            logger.error(f"Error choosing best move: {e}")
            return None

    def _apply_strategy_selection(self, scored_moves: List[Dict], game_state) -> Optional[Dict]:
        """Apply strategy-specific move selection logic"""

        if self.strategy_type == StrategyType.AGGRESSIVE:
            return self._aggressive_selection(scored_moves, game_state)
        elif self.strategy_type == StrategyType.CONSERVATIVE:
            return self._conservative_selection(scored_moves, game_state)
        elif self.strategy_type == StrategyType.SPECIAL_FOCUS:
            return self._special_focus_selection(scored_moves, game_state)
        elif self.strategy_type == StrategyType.ADAPTIVE:
            return self._adaptive_selection(scored_moves, game_state)
        else:  # BALANCED
            return self._balanced_selection(scored_moves, game_state)

    def _aggressive_selection(self, scored_moves: List[Dict], game_state) -> Optional[Dict]:
        """Aggressive strategy: go for highest immediate scores"""
        # Filter moves by minimum score
        min_score = self.strategy_params['min_move_score']
        good_moves = [move for move in scored_moves if move['total_score'] >= min_score]

        if not good_moves:
            # If no good moves, take the best available
            return scored_moves[0] if scored_moves else None

        # Boost moves with high cascade potential
        for move in good_moves:
            cascade_score = move['score_breakdown'].get('cascade_potential', 0)
            if cascade_score > 15:
                move['total_score'] *= 1.2

        # Sort again and return best
        good_moves.sort(key=lambda x: x['total_score'], reverse=True)
        return good_moves[0]

    def _conservative_selection(self, scored_moves: List[Dict], game_state) -> Optional[Dict]:
        """Conservative strategy: prefer safe, guaranteed matches"""
        # Filter for high-confidence moves only
        safe_moves = [move for move in scored_moves if move['confidence'] >= 0.7]

        if not safe_moves:
            # Fall back to medium confidence
            safe_moves = [move for move in scored_moves if move['confidence'] >= 0.5]

        if not safe_moves:
            return scored_moves[0] if scored_moves else None

        # Prefer moves with immediate matches over potential cascades
        for move in safe_moves:
            immediate_score = move['score_breakdown'].get('immediate_matches', 0)
            if immediate_score > 20:
                move['total_score'] *= 1.1

        safe_moves.sort(key=lambda x: x['total_score'], reverse=True)
        return safe_moves[0]

    def _special_focus_selection(self, scored_moves: List[Dict], game_state) -> Optional[Dict]:
        """Special focus strategy: prioritize special candy creation/usage"""
        # Strongly prefer moves involving special candies
        special_moves = []
        regular_moves = []

        for move in scored_moves:
            special_score = move['score_breakdown'].get('special_candies', 0)
            if special_score > 50:
                special_moves.append(move)
            else:
                regular_moves.append(move)

        # If we have special candy moves, heavily favor them
        if special_moves:
            for move in special_moves:
                move['total_score'] *= 1.5
            special_moves.sort(key=lambda x: x['total_score'], reverse=True)
            return special_moves[0]

        # Otherwise, look for moves that create special candies
        creation_moves = [move for move in regular_moves if len(move['move'].get('matches', [])) > 0]
        for move in creation_moves:
            for match in move['move'].get('matches', []):
                if len(match) >= 4:  # Can create special candy
                    move['total_score'] *= 1.3

        all_moves = special_moves + regular_moves
        all_moves.sort(key=lambda x: x['total_score'], reverse=True)
        return all_moves[0] if all_moves else None

    def _balanced_selection(self, scored_moves: List[Dict], game_state) -> Optional[Dict]:
        """Balanced strategy: consider multiple factors equally"""
        if not scored_moves:
            return None

        # Apply balanced weighting
        for move in scored_moves:
            score_breakdown = move['score_breakdown']

            # Balanced weighting of different factors
            immediate = score_breakdown.get('immediate_matches', 0) * 1.0
            cascade = score_breakdown.get('cascade_potential', 0) * 0.8
            special = score_breakdown.get('special_candies', 0) * 1.2
            strategic = score_breakdown.get('strategic', 0) * 0.6

            # Recalculate total with balanced weights
            balanced_score = immediate + cascade + special + strategic
            move['balanced_score'] = balanced_score

        # Sort by balanced score
        scored_moves.sort(key=lambda x: x.get('balanced_score', x['total_score']), reverse=True)
        return scored_moves[0]

    def _adaptive_selection(self, scored_moves: List[Dict], game_state) -> Optional[Dict]:
        """Adaptive strategy: change approach based on board state"""
        if not scored_moves:
            return None

        # Analyze current board state
        candy_counts = game_state.count_candy_types()
        total_candies = sum(count for candy_type, count in candy_counts.items()
                            if candy_type not in [CandyType.EMPTY, CandyType.UNKNOWN])

        empty_count = candy_counts.get(CandyType.EMPTY, 0)
        empty_ratio = empty_count / (game_state.grid_size[0] * game_state.grid_size[1])

        # Adapt strategy based on board state
        if empty_ratio > 0.3:  # Many empty spaces - be aggressive
            return self._aggressive_selection(scored_moves, game_state)
        elif total_candies < 30:  # Few candies left - focus on special
            return self._special_focus_selection(scored_moves, game_state)
        else:  # Normal state - use balanced approach
            return self._balanced_selection(scored_moves, game_state)

    def analyze_board_situation(self, game_state) -> Dict:
        """Analyze current board situation for strategic planning"""
        candy_counts = game_state.count_candy_types()
        matches = game_state.find_matches()
        possible_moves = game_state.get_possible_moves()

        # Calculate key metrics
        total_candies = sum(count for candy_type, count in candy_counts.items()
                            if candy_type not in [CandyType.EMPTY, CandyType.UNKNOWN])

        empty_spaces = candy_counts.get(CandyType.EMPTY, 0)
        board_size = game_state.grid_size[0] * game_state.grid_size[1]

        # Determine board state
        if empty_spaces > board_size * 0.4:
            board_state = "highly_active"
        elif empty_spaces > board_size * 0.2:
            board_state = "moderately_active"
        elif len(matches) > 0:
            board_state = "matching_available"
        elif len(possible_moves) > 5:
            board_state = "many_options"
        else:
            board_state = "limited_options"

        return {
            'board_state': board_state,
            'total_candies': total_candies,
            'empty_spaces': empty_spaces,
            'fill_ratio': (board_size - empty_spaces) / board_size,
            'current_matches': len(matches),
            'possible_moves': len(possible_moves),
            'recommended_strategy': self._recommend_strategy(board_state, candy_counts)
        }

    def _recommend_strategy(self, board_state: str, candy_counts: Dict) -> str:
        """Recommend strategy based on board analysis"""
        special_candies = sum(count for candy_type, count in candy_counts.items()
                              if candy_type.value >= 10)

        if board_state == "highly_active":
            return "aggressive"
        elif special_candies > 3:
            return "special_focus"
        elif board_state == "limited_options":
            return "conservative"
        else:
            return "balanced"

    def update_strategy_performance(self, move_result: Dict):
        """Update strategy performance metrics"""
        if move_result.get('successful', False):
            self.strategy_stats['successful_moves'] += 1

        if move_result.get('special_created', False):
            self.strategy_stats['special_candies_created'] += 1

        score_gained = move_result.get('score_gained', 0)
        self.strategy_stats['total_score'] += score_gained

    def get_strategy_stats(self) -> Dict:
        """Get current strategy performance statistics"""
        success_rate = 0
        if self.strategy_stats['moves_made'] > 0:
            success_rate = self.strategy_stats['successful_moves'] / self.strategy_stats['moves_made']

        return {
            'strategy_type': self.strategy_type.value,
            'moves_made': self.strategy_stats['moves_made'],
            'success_rate': success_rate,
            'special_candies_created': self.strategy_stats['special_candies_created'],
            'total_score': self.strategy_stats['total_score'],
            'recent_moves': len(self.move_history),
            'strategy_params': self.strategy_params
        }
