"""
Main decision making engine for Candy Crush AI
Coordinates all AI components to make intelligent decisions
"""
import logging
import time
from typing import Dict, List, Tuple, Optional
from datetime import datetime

from ai_logic.strategy_engine import StrategyEngine, StrategyType
from ai_logic.move_scorer import MoveScorer
from computer_vision.candy_detector import CandyType

logger = logging.getLogger(__name__)


class DecisionMaker:
    """Main AI decision making coordinator"""

    def __init__(self, strategy_type: StrategyType = StrategyType.BALANCED):
        """Initialize decision maker with strategy"""
        self.strategy_engine = StrategyEngine(strategy_type)
        self.move_scorer = MoveScorer()

        # Decision making parameters
        self.max_thinking_time = 5.0  # Maximum time to spend deciding
        self.min_move_confidence = 0.3  # Minimum confidence to execute move

        # Performance tracking
        self.decisions_made = 0
        self.decision_times = []
        self.successful_decisions = 0

        logger.info(f"Decision maker initialized with {strategy_type.value} strategy")

    def make_decision(self, game_state, grid_analyzer) -> Optional[Dict]:
        """
        Make a decision about the next move
        Args:
            game_state: Current GameState instance
            grid_analyzer: GridAnalyzer instance
        Returns:
            Decision dictionary with move and reasoning
        """
        try:
            start_time = time.time()
            self.decisions_made += 1

            logger.info(f"Making decision #{self.decisions_made}...")

            # Step 1: Analyze current board situation
            board_analysis = self.strategy_engine.analyze_board_situation(game_state)
            logger.info(f"Board state: {board_analysis['board_state']}")

            # Step 2: Get all possible moves
            possible_moves = game_state.get_possible_moves()
            logger.info(f"Found {len(possible_moves)} possible moves")

            if not possible_moves:
                return self._handle_no_moves(game_state, board_analysis)

            # Step 3: Choose best move using strategy
            best_move = self.strategy_engine.choose_best_move(possible_moves, game_state, grid_analyzer)

            if not best_move:
                return self._handle_no_good_moves(possible_moves, game_state)

            # Step 4: Validate move confidence
            if best_move['confidence'] < self.min_move_confidence:
                logger.warning(f"Best move confidence ({best_move['confidence']:.2f}) below threshold")
                return self._handle_low_confidence_move(best_move, game_state)

            # Step 5: Create decision
            decision_time = time.time() - start_time
            self.decision_times.append(decision_time)

            decision = self._create_decision(best_move, board_analysis, decision_time)

            logger.info(f"Decision made in {decision_time:.2f}s - Score: {best_move['total_score']:.1f}")
            return decision

        except Exception as e:
            logger.error(f"Error making decision: {e}")
            return None

    def _handle_no_moves(self, game_state, board_analysis: Dict) -> Optional[Dict]:
        """Handle situation when no moves are available"""
        logger.warning("No possible moves found")

        # Check if there are existing matches that should be cleared first
        current_matches = game_state.find_matches()
        if current_matches:
            return {
                'action': 'wait_for_clear',
                'reason': 'Existing matches need to be cleared first',
                'matches_to_clear': len(current_matches),
                'confidence': 1.0,
                'execution_time': 0
            }

        # Check if board needs shuffling
        return {
            'action': 'request_shuffle',
            'reason': 'No valid moves available - board may need shuffling',
            'board_state': board_analysis['board_state'],
            'confidence': 0.8,
            'execution_time': 0
        }

    def _handle_no_good_moves(self, possible_moves: List[Dict], game_state) -> Optional[Dict]:
        """Handle when moves exist but none are scored well"""
        logger.warning("No well-scored moves found")

        if possible_moves:
            # Take the best of the available moves anyway
            return {
                'action': 'execute_best_available',
                'move': possible_moves[0],  # First move from possible moves
                'reason': 'No optimal moves found - executing best available',
                'confidence': 0.2,
                'execution_time': 0
            }

        return None

    def _handle_low_confidence_move(self, best_move: Dict, game_state) -> Optional[Dict]:
        """Handle when best move has low confidence"""
        confidence = best_move['confidence']

        # If confidence is very low, consider waiting
        if confidence < 0.2:
            return {
                'action': 'wait_and_reanalyze',
                'reason': f'Move confidence too low ({confidence:.2f})',
                'suggested_wait_time': 2.0,
                'confidence': 0.1,
                'execution_time': 0
            }

        # If moderately low, execute with caution
        return self._create_decision(best_move, {}, 0, cautious=True)

    def _create_decision(self, best_move: Dict, board_analysis: Dict, decision_time: float,
                         cautious: bool = False) -> Dict:
        """Create a formatted decision dictionary"""
        move_data = best_move['move']

        decision = {
            'action': 'execute_move',
            'move': {
                'start': move_data['start'],
                'end': move_data['end'],
                'creates_match': move_data.get('creates_match', False),
                'affected_candies': move_data.get('affected_candies', 0)
            },
            'score': best_move['total_score'],
            'confidence': best_move['confidence'],
            'priority': best_move['priority'],
            'reasoning': self._generate_reasoning(best_move, board_analysis),
            'score_breakdown': best_move['score_breakdown'],
            'decision_time': decision_time,
            'cautious': cautious,
            'execution_time': time.time()
        }

        return decision

    def _generate_reasoning(self, best_move: Dict, board_analysis: Dict) -> str:
        """Generate human-readable reasoning for the decision"""
        score_breakdown = best_move['score_breakdown']
        move_data = best_move['move']

        reasons = []

        # Immediate matches
        immediate_score = score_breakdown.get('immediate_matches', 0)
        if immediate_score > 30:
            reasons.append(f"High immediate match value ({immediate_score:.1f})")
        elif immediate_score > 15:
            reasons.append(f"Good immediate matches ({immediate_score:.1f})")

        # Special candies
        special_score = score_breakdown.get('special_candies', 0)
        if special_score > 100:
            reasons.append("Involves special candy activation")
        elif special_score > 50:
            reasons.append("Creates or uses special candies")

        # Cascade potential
        cascade_score = score_breakdown.get('cascade_potential', 0)
        if cascade_score > 20:
            reasons.append("High cascade potential")

        # Match information
        matches = move_data.get('matches', [])
        if matches:
            total_affected = sum(len(match) for match in matches)
            if len(matches) > 1:
                reasons.append(f"Creates {len(matches)} matches affecting {total_affected} candies")
            else:
                match_size = len(matches[0])
                if match_size >= 5:
                    reasons.append(f"Creates large match ({match_size} candies)")
                elif match_size == 4:
                    reasons.append("Creates 4-match (striped candy)")
                else:
                    reasons.append(f"Creates {match_size}-match")

        # Priority
        priority = best_move.get('priority', 'medium')
        if priority == 'critical':
            reasons.append("Critical priority move")
        elif priority == 'high':
            reasons.append("High priority move")

        # Board state consideration
        board_state = board_analysis.get('board_state', '')
        if board_state == 'highly_active':
            reasons.append("Board is highly active - maximizing opportunities")
        elif board_state == 'limited_options':
            reasons.append("Limited options available")

        if not reasons:
            reasons.append("Best available move")

        return "; ".join(reasons)

    def evaluate_decision_outcome(self, decision: Dict, outcome: Dict) -> Dict:
        """
        Evaluate how well a decision performed
        Args:
            decision: The decision that was made
            outcome: The actual result of executing the decision
        Returns:
            Evaluation results
        """
        try:
            predicted_score = decision.get('score', 0)
            actual_score = outcome.get('score_gained', 0)

            predicted_matches = decision['move'].get('affected_candies', 0)
            actual_matches = outcome.get('candies_cleared', 0)

            # Calculate accuracy metrics
            score_accuracy = 1.0 - abs(predicted_score - actual_score) / max(predicted_score, actual_score, 1)
            match_accuracy = 1.0 - abs(predicted_matches - actual_matches) / max(predicted_matches, actual_matches, 1)

            success = outcome.get('successful', False)
            if success:
                self.successful_decisions += 1

            # Update strategy performance
            self.strategy_engine.update_strategy_performance(outcome)

            evaluation = {
                'success': success,
                'score_accuracy': max(0, score_accuracy),
                'match_accuracy': max(0, match_accuracy),
                'predicted_score': predicted_score,
                'actual_score': actual_score,
                'predicted_matches': predicted_matches,
                'actual_matches': actual_matches,
                'decision_quality': self._assess_decision_quality(score_accuracy, match_accuracy, success)
            }

            logger.info(f"Decision evaluation - Success: {success}, Score accuracy: {score_accuracy:.2f}")
            return evaluation

        except Exception as e:
            logger.error(f"Error evaluating decision outcome: {e}")
            return {'success': False, 'error': str(e)}

    def _assess_decision_quality(self, score_accuracy: float, match_accuracy: float, success: bool) -> str:
        """Assess overall decision quality"""
        if not success:
            return 'poor'

        avg_accuracy = (score_accuracy + match_accuracy) / 2

        if avg_accuracy >= 0.8:
            return 'excellent'
        elif avg_accuracy >= 0.6:
            return 'good'
        elif avg_accuracy >= 0.4:
            return 'fair'
        else:
            return 'poor'

    def get_decision_stats(self) -> Dict:
        """Get decision making statistics"""
        avg_decision_time = sum(self.decision_times) / len(self.decision_times) if self.decision_times else 0
        success_rate = self.successful_decisions / self.decisions_made if self.decisions_made > 0 else 0

        return {
            'decisions_made': self.decisions_made,
            'successful_decisions': self.successful_decisions,
            'success_rate': success_rate,
            'average_decision_time': avg_decision_time,
            'max_thinking_time': self.max_thinking_time,
            'min_move_confidence': self.min_move_confidence,
            'strategy_stats': self.strategy_engine.get_strategy_stats()
        }

    def adjust_parameters(self, performance_data: Dict):
        """Adjust decision making parameters based on performance"""
        success_rate = performance_data.get('success_rate', 0)
        avg_decision_time = performance_data.get('avg_decision_time', 0)

        # Adjust confidence threshold based on success rate
        if success_rate < 0.4:
            self.min_move_confidence = min(0.5, self.min_move_confidence + 0.1)
            logger.info(f"Increasing confidence threshold to {self.min_move_confidence}")
        elif success_rate > 0.8:
            self.min_move_confidence = max(0.2, self.min_move_confidence - 0.05)
            logger.info(f"Decreasing confidence threshold to {self.min_move_confidence}")

        # Adjust thinking time based on decision speed
        if avg_decision_time > self.max_thinking_time * 0.8:
            self.max_thinking_time = min(10.0, self.max_thinking_time + 1.0)
            logger.info(f"Increasing max thinking time to {self.max_thinking_time}")
