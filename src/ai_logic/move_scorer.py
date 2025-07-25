"""
Move scoring and evaluation system for Candy Crush AI
Evaluates the quality and potential of different moves
"""
import logging
import numpy as np
from typing import Dict, List, Tuple, Optional
from computer_vision.candy_detector import CandyType

logger = logging.getLogger(__name__)


class MoveScorer:
    """Evaluates and scores potential moves based on multiple criteria"""

    def __init__(self):
        """Initialize move scorer with scoring weights"""
        self.scoring_weights = {
            'immediate_matches': 1.0,  # Base score for direct matches
            'cascade_potential': 0.8,  # Bonus for potential chain reactions
            'special_candy_creation': 1.5,  # Bonus for creating special candies
            'special_candy_activation': 2.0,  # Bonus for using special candies
            'board_clearing': 0.6,  # Bonus for creating space
            'corner_penalty': -0.3,  # Penalty for moves in corners
            'edge_bonus': 0.2,  # Small bonus for edge moves
            'color_diversity': 0.4,  # Bonus for maintaining color balance
            'cluster_formation': 0.5  # Bonus for creating candy clusters
        }

        # Special candy scoring values
        self.special_candy_values = {
            CandyType.STRIPED_HORIZONTAL: 150,
            CandyType.STRIPED_VERTICAL: 150,
            CandyType.WRAPPED: 200,
            CandyType.COLOR_BOMB: 300
        }

        self.scoring_count = 0
        logger.info("Move scorer initialized")

    def score_move(self, move: Dict, game_state, grid_analyzer) -> Dict:
        """
        Score a single move based on multiple criteria
        Args:
            move: Move dictionary from game_state.get_possible_moves()
            game_state: Current GameState instance
            grid_analyzer: GridAnalyzer instance
        Returns:
            Dictionary with detailed scoring breakdown
        """
        try:
            self.scoring_count += 1

            start_pos = move['start']
            end_pos = move['end']
            matches = move['matches']
            affected_candies = move['affected_candies']

            score_breakdown = {}
            total_score = 0

            # 1. Base score for immediate matches
            immediate_score = self._score_immediate_matches(matches, affected_candies)
            score_breakdown['immediate_matches'] = immediate_score
            total_score += immediate_score * self.scoring_weights['immediate_matches']

            # 2. Cascade potential scoring
            cascade_score = self._score_cascade_potential(move, game_state)
            score_breakdown['cascade_potential'] = cascade_score
            total_score += cascade_score * self.scoring_weights['cascade_potential']

            # 3. Special candy creation/activation
            special_score = self._score_special_candies(move, game_state)
            score_breakdown['special_candies'] = special_score
            total_score += special_score * self.scoring_weights['special_candy_creation']

            # 4. Board position scoring
            position_score = self._score_board_position(start_pos, end_pos, game_state)
            score_breakdown['position'] = position_score
            total_score += position_score

            # 5. Strategic value
            strategic_score = self._score_strategic_value(move, game_state)
            score_breakdown['strategic'] = strategic_score
            total_score += strategic_score

            # 6. Color diversity impact
            diversity_score = self._score_color_diversity(move, game_state)
            score_breakdown['color_diversity'] = diversity_score
            total_score += diversity_score * self.scoring_weights['color_diversity']

            return {
                'total_score': total_score,
                'score_breakdown': score_breakdown,
                'move': move,
                'confidence': self._calculate_confidence(score_breakdown),
                'priority': self._determine_priority(total_score, score_breakdown)
            }

        except Exception as e:
            logger.error(f"Error scoring move: {e}")
            return {
                'total_score': 0,
                'score_breakdown': {},
                'move': move,
                'confidence': 0.0,
                'priority': 'low'
            }

    def _score_immediate_matches(self, matches: List, affected_candies: int) -> float:
        """Score the immediate matches created by this move"""
        if not matches:
            return 0

        base_score = 0

        for match in matches:
            match_length = len(match)

            # Base scoring by match length
            if match_length == 3:
                base_score += 10
            elif match_length == 4:
                base_score += 25  # Creates striped candy
            elif match_length == 5:
                base_score += 50  # Creates color bomb
            else:
                base_score += 60  # Large matches

        # Bonus for multiple matches
        if len(matches) > 1:
            base_score *= 1.5

        # Bonus for total candies affected
        base_score += affected_candies * 2

        return base_score

    def _score_cascade_potential(self, move: Dict, game_state) -> float:
        """Score the potential for cascade effects"""
        start_row, start_col = move['start']
        end_row, end_col = move['end']

        cascade_score = 0

        # Check for candies above the move that could fall
        for check_row in range(min(start_row, end_row)):
            for check_col in [start_col, end_col]:
                if game_state.get_candy_at(check_row, check_col) != CandyType.EMPTY:
                    cascade_score += 2

        # Check for potential matches after candies fall
        affected_columns = [start_col, end_col]
        for col in affected_columns:
            # Count non-empty candies above
            falling_candies = 0
            for row in range(game_state.grid_size[0]):
                if game_state.get_candy_at(row, col) != CandyType.EMPTY:
                    falling_candies += 1

            # More falling candies = higher cascade potential
            cascade_score += falling_candies * 1.5

        return cascade_score

    def _score_special_candies(self, move: Dict, game_state) -> float:
        """Score special candy creation and activation"""
        special_score = 0

        start_row, start_col = move['start']
        end_row, end_col = move['end']

        # Check if moving special candies
        start_candy = game_state.get_candy_at(start_row, start_col)
        end_candy = game_state.get_candy_at(end_row, end_col)

        for candy in [start_candy, end_candy]:
            if candy in self.special_candy_values:
                special_score += self.special_candy_values[candy]

        # Check for special candy creation potential
        for match in move.get('matches', []):
            match_length = len(match)
            if match_length == 4:
                special_score += 100  # Striped candy creation
            elif match_length == 5:
                special_score += 200  # Color bomb creation
            elif match_length >= 6:
                special_score += 250  # Large special candy

        return special_score

    def _score_board_position(self, start_pos: Tuple, end_pos: Tuple, game_state) -> float:
        """Score based on board position (corners, edges, center)"""
        position_score = 0

        rows, cols = game_state.grid_size

        for pos in [start_pos, end_pos]:
            row, col = pos

            # Corner penalty
            if (row in [0, rows - 1]) and (col in [0, cols - 1]):
                position_score += self.scoring_weights['corner_penalty'] * 10

            # Edge bonus (but not corners)
            elif (row in [0, rows - 1]) or (col in [0, cols - 1]):
                position_score += self.scoring_weights['edge_bonus'] * 5

            # Center bonus
            elif 2 <= row <= rows - 3 and 2 <= col <= cols - 3:
                position_score += 5

        return position_score

    def _score_strategic_value(self, move: Dict, game_state) -> float:
        """Score strategic value like board clearing and cluster formation"""
        strategic_score = 0

        # Count empty spaces created
        empty_spaces_created = move.get('affected_candies', 0)
        strategic_score += empty_spaces_created * self.scoring_weights['board_clearing']

        # Check for cluster formation potential
        start_row, start_col = move['start']
        end_row, end_col = move['end']

        # Look for similar candies nearby
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                for base_row, base_col in [(start_row, start_col), (end_row, end_col)]:
                    check_row, check_col = base_row + dr, base_col + dc

                    if (0 <= check_row < game_state.grid_size[0] and
                            0 <= check_col < game_state.grid_size[1]):

                        nearby_candy = game_state.get_candy_at(check_row, check_col)
                        if nearby_candy != CandyType.EMPTY:
                            strategic_score += self.scoring_weights['cluster_formation']

        return strategic_score

    def _score_color_diversity(self, move: Dict, game_state) -> float:
        """Score impact on color diversity"""
        # Count color distribution after the move
        candy_counts = game_state.count_candy_types()

        # Remove empty and unknown from count
        candy_counts.pop(CandyType.EMPTY, None)
        candy_counts.pop(CandyType.UNKNOWN, None)

        if not candy_counts:
            return 0

        # Calculate diversity (higher is better)
        total_candies = sum(candy_counts.values())
        if total_candies == 0:
            return 0

        # Use entropy-like measure for diversity
        diversity = 0
        for count in candy_counts.values():
            if count > 0:
                proportion = count / total_candies
                diversity -= proportion * np.log2(proportion)

        return diversity * 10  # Scale up the score

    def _calculate_confidence(self, score_breakdown: Dict) -> float:
        """Calculate confidence level for the move"""
        immediate_score = score_breakdown.get('immediate_matches', 0)
        special_score = score_breakdown.get('special_candies', 0)
        cascade_score = score_breakdown.get('cascade_potential', 0)

        # High confidence if immediate high-value matches
        if immediate_score >= 50 or special_score >= 100:
            return 0.9
        elif immediate_score >= 25 or cascade_score >= 20:
            return 0.7
        elif immediate_score >= 10:
            return 0.5
        else:
            return 0.3

    def _determine_priority(self, total_score: float, score_breakdown: Dict) -> str:
        """Determine move priority level"""
        special_score = score_breakdown.get('special_candies', 0)
        immediate_score = score_breakdown.get('immediate_matches', 0)

        if special_score >= 200 or total_score >= 100:
            return 'critical'
        elif special_score >= 100 or total_score >= 60:
            return 'high'
        elif immediate_score >= 25 or total_score >= 30:
            return 'medium'
        else:
            return 'low'

    def score_all_moves(self, possible_moves: List[Dict], game_state, grid_analyzer) -> List[Dict]:
        """Score all possible moves and return sorted by score"""
        try:
            scored_moves = []

            logger.info(f"Scoring {len(possible_moves)} possible moves...")

            for move in possible_moves:
                scored_move = self.score_move(move, game_state, grid_analyzer)
                scored_moves.append(scored_move)

            # Sort by total score (descending)
            scored_moves.sort(key=lambda x: x['total_score'], reverse=True)

            logger.info(
                f"Move scoring completed - Best score: {scored_moves[0]['total_score']:.1f}" if scored_moves else "No moves to score")

            return scored_moves

        except Exception as e:
            logger.error(f"Error scoring all moves: {e}")
            return []

    def get_scorer_stats(self) -> Dict:
        """Get scorer statistics"""
        return {
            'moves_scored': self.scoring_count,
            'scoring_weights': self.scoring_weights,
            'special_candy_values': {k.name: v for k, v in self.special_candy_values.items()}
        }
