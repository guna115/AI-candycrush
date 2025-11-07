"""
Learning and adaptation system for Candy Crush AI
Learns from gameplay experience to improve performance
"""
import json
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, deque
import pickle

from computer_vision.candy_detector import CandyType
from ai_logic.move_scorer import MoveScorer

logger = logging.getLogger(__name__)

class LearningSystem:
    """Learns from gameplay experience and adapts strategies"""

    def __init__(self, data_dir: Path):
        """Initialize learning system"""
        self.data_dir = data_dir
        self.data_dir.mkdir(exist_ok=True)

        # Learning data storage
        self.move_history = deque(maxlen=10000)
        self.pattern_database = defaultdict(list)
        self.strategy_performance = defaultdict(lambda: {'wins': 0, 'attempts': 0, 'scores': []})

        # Adaptive parameters
        self.scoring_weights = {
            'immediate_matches': 1.0,
            'cascade_potential': 0.8,
            'special_candy_creation': 1.5,
            'board_position': 0.4
        }

        # Learning statistics
        self.learning_sessions = 0
        self.patterns_learned = 0
        self.adaptations_made = 0

        # Load existing data
        self._load_learning_data()

        logger.info("Learning system initialized")

    def record_move_experience(self, experience: Dict):
        """Record a move experience for learning"""
        try:
            # Standardize experience format
            standardized_exp = {
                'timestamp': datetime.now().isoformat(),
                'board_state': experience.get('board_state'),
                'move': experience.get('move'),
                'predicted_score': experience.get('predicted_score', 0),
                'actual_score': experience.get('actual_score', 0),
                'success': experience.get('success', False),
                'level': experience.get('level', 1),
                'moves_remaining': experience.get('moves_remaining', 30),
                'special_candies_created': experience.get('special_candies_created', 0)
            }

            self.move_history.append(standardized_exp)

            # Extract patterns for learning
            self._extract_board_patterns(standardized_exp)

            logger.debug(f"Recorded move experience - Success: {standardized_exp['success']}")

        except Exception as e:
            logger.error(f"Error recording move experience: {e}")

    def _extract_board_patterns(self, experience: Dict):
        """Extract and store board patterns for pattern recognition"""
        try:
            board_state = experience.get('board_state')
            if not board_state:
                return

            move = experience.get('move')
            success = experience.get('success', False)
            actual_score = experience.get('actual_score', 0)

            # Create pattern key based on local board configuration
            pattern_key = self._create_pattern_key(board_state, move)

            pattern_data = {
                'success': success,
                'score': actual_score,
                'timestamp': experience['timestamp'],
                'context': {
                    'level': experience.get('level', 1),
                    'moves_remaining': experience.get('moves_remaining', 30)
                }
            }

            self.pattern_database[pattern_key].append(pattern_data)

            # Keep only recent patterns
            if len(self.pattern_database[pattern_key]) > 100:
                self.pattern_database[pattern_key] = self.pattern_database[pattern_key][-50:]

            self.patterns_learned += 1

        except Exception as e:
            logger.error(f"Error extracting patterns: {e}")

    def _create_pattern_key(self, board_state: Dict, move: Dict) -> str:
        """Create a pattern key from board state and move"""
        try:
            start_pos = move.get('start', (0, 0))
            end_pos = move.get('end', (0, 0))

            # Get local 5x5 area around the move
            local_pattern = []
            center_row = (start_pos[0] + end_pos[0]) // 2
            center_col = (start_pos[1] + end_pos[1]) // 2

            for dr in range(-2, 3):
                row_pattern = []
                for dc in range(-2, 3):
                    pos = (center_row + dr, center_col + dc)
                    candy_info = board_state.get(pos, {'type': CandyType.EMPTY})
                    candy_type = candy_info.get('type', CandyType.EMPTY)
                    row_pattern.append(candy_type.value if hasattr(candy_type, 'value') else 0)
                local_pattern.append(tuple(row_pattern))

            # Create pattern signature
            pattern_signature = hash(tuple(local_pattern))
            move_type = f"{start_pos[0] - end_pos[0]}_{start_pos[1] - end_pos[1]}"

            return f"{pattern_signature}_{move_type}"

        except Exception as e:
            logger.error(f"Error creating pattern key: {e}")
            return "unknown_pattern"

    def predict_move_outcome(self, board_state: Dict, move: Dict) -> Dict:
        """Predict move outcome based on learned patterns"""
        try:
            pattern_key = self._create_pattern_key(board_state, move)

            if pattern_key in self.pattern_database:
                patterns = self.pattern_database[pattern_key]

                if len(patterns) >= 3:  # Need minimum samples
                    # Calculate statistics from historical data
                    successes = sum(1 for p in patterns if p['success'])
                    total_attempts = len(patterns)
                    success_rate = successes / total_attempts

                    avg_score = np.mean([p['score'] for p in patterns])
                    score_std = np.std([p['score'] for p in patterns])

                    # Weight recent patterns more heavily
                    recent_patterns = [p for p in patterns[-10:]]
                    if recent_patterns:
                        recent_success_rate = sum(1 for p in recent_patterns if p['success']) / len(recent_patterns)
                        recent_avg_score = np.mean([p['score'] for p in recent_patterns])

                        # Blend historical and recent data
                        blended_success_rate = 0.7 * recent_success_rate + 0.3 * success_rate
                        blended_score = 0.7 * recent_avg_score + 0.3 * avg_score
                    else:
                        blended_success_rate = success_rate
                        blended_score = avg_score

                    return {
                        'pattern_found': True,
                        'predicted_success_rate': blended_success_rate,
                        'predicted_score': blended_score,
                        'confidence': min(total_attempts / 10.0, 1.0),  # Confidence based on sample size
                        'sample_size': total_attempts
                    }

            # No pattern found - return default prediction
            return {
                'pattern_found': False,
                'predicted_success_rate': 0.5,
                'predicted_score': 10.0,
                'confidence': 0.1,
                'sample_size': 0
            }

        except Exception as e:
            logger.error(f"Error predicting move outcome: {e}")
            return {'pattern_found': False, 'predicted_success_rate': 0.5, 'predicted_score': 10.0, 'confidence': 0.1}

    def adapt_scoring_weights(self):
        """Adapt scoring weights based on learning experience"""
        try:
            if len(self.move_history) < 100:
                return  # Need sufficient data

            # Analyze recent performance
            recent_moves = list(self.move_history)[-100:]

            # Calculate correlation between predicted and actual scores
            predictions = []
            actuals = []

            for move in recent_moves:
                pred = move.get('predicted_score', 0)
                actual = move.get('actual_score', 0)
                if pred > 0 and actual >= 0:
                    predictions.append(pred)
                    actuals.append(actual)

            if len(predictions) < 20:
                return

            # Calculate prediction accuracy
            predictions = np.array(predictions)
            actuals = np.array(actuals)

            # Find which types of moves are consistently over/under-estimated
            accuracy = 1.0 - np.mean(np.abs(predictions - actuals) / np.maximum(predictions, 1.0))

            if accuracy < 0.7:  # Poor prediction accuracy
                # Adjust weights to improve accuracy
                self._adjust_weights_for_accuracy(recent_moves)
                self.adaptations_made += 1
                logger.info(f"Adapted scoring weights - Accuracy: {accuracy:.2f}")

        except Exception as e:
            logger.error(f"Error adapting scoring weights: {e}")

    def _adjust_weights_for_accuracy(self, recent_moves: List[Dict]):
        """Adjust scoring weights to improve prediction accuracy"""
        try:
            # Make conservative adjustments
            adjustment_factor = 0.1

            # Example adaptive logic (would be more sophisticated in practice)
            recent_success_rate = sum(1 for m in recent_moves if m.get('success', False)) / len(recent_moves)

            if recent_success_rate < 0.6:
                # Increase weight on immediate matches (more conservative)
                self.scoring_weights['immediate_matches'] = min(1.5, self.scoring_weights['immediate_matches'] + adjustment_factor)
                self.scoring_weights['cascade_potential'] = max(0.5, self.scoring_weights['cascade_potential'] - adjustment_factor)
            elif recent_success_rate > 0.8:
                # Increase weight on cascade potential (more aggressive)
                self.scoring_weights['cascade_potential'] = min(1.2, self.scoring_weights['cascade_potential'] + adjustment_factor)

        except Exception as e:
            logger.error(f"Error adjusting weights: {e}")

    def get_adapted_move_scorer(self) -> MoveScorer:
        """Get a move scorer with adapted weights"""
        scorer = MoveScorer()
        scorer.scoring_weights.update(self.scoring_weights)
        return scorer

    def save_learning_data(self):
        """Save learning data to disk"""
        try:
            # Save move history
            history_file = self.data_dir / "move_history.json"
            with open(history_file, 'w') as f:
                # Convert deque to list for JSON serialization
                json.dump(list(self.move_history), f, default=str, indent=2)

            # Save pattern database
            patterns_file = self.data_dir / "pattern_database.pkl"
            with open(patterns_file, 'wb') as f:
                pickle.dump(dict(self.pattern_database), f)

            # Save scoring weights
            weights_file = self.data_dir / "scoring_weights.json"
            with open(weights_file, 'w') as f:
                json.dump(self.scoring_weights, f, indent=2)

            # Save learning stats
            stats_file = self.data_dir / "learning_stats.json"
            stats = {
                'learning_sessions': self.learning_sessions,
                'patterns_learned': self.patterns_learned,
                'adaptations_made': self.adaptations_made,
                'last_save': datetime.now().isoformat()
            }
            with open(stats_file, 'w') as f:
                json.dump(stats, f, indent=2)

            logger.info("Learning data saved successfully")

        except Exception as e:
            logger.error(f"Error saving learning data: {e}")

    def _load_learning_data(self):
        """Load existing learning data from disk"""
        try:
            # Load move history
            history_file = self.data_dir / "move_history.json"
            if history_file.exists():
                with open(history_file, 'r') as f:
                    history_data = json.load(f)
                    self.move_history.extend(history_data[-1000:])  # Load recent history

            # Load pattern database
            patterns_file = self.data_dir / "pattern_database.pkl"
            if patterns_file.exists():
                with open(patterns_file, 'rb') as f:
                    pattern_data = pickle.load(f)
                    self.pattern_database.update(pattern_data)

            # Load scoring weights
            weights_file = self.data_dir / "scoring_weights.json"
            if weights_file.exists():
                with open(weights_file, 'r') as f:
                    saved_weights = json.load(f)
                    self.scoring_weights.update(saved_weights)

            # Load learning stats
            stats_file = self.data_dir / "learning_stats.json"
            if stats_file.exists():
                with open(stats_file, 'r') as f:
                    stats = json.load(f)
                    self.learning_sessions = stats.get('learning_sessions', 0)
                    self.patterns_learned = stats.get('patterns_learned', 0)
                    self.adaptations_made = stats.get('adaptations_made', 0)

            logger.info(f"Learning data loaded - {len(self.move_history)} moves, {len(self.pattern_database)} patterns")

        except Exception as e:
            logger.error(f"Error loading learning data: {e}")

    def get_learning_stats(self) -> Dict:
        """Get learning system statistics"""
        return {
            'move_history_size': len(self.move_history),
            'patterns_in_database': len(self.pattern_database),
            'learning_sessions': self.learning_sessions,
            'patterns_learned': self.patterns_learned,
            'adaptations_made': self.adaptations_made,
            'current_scoring_weights': self.scoring_weights.copy(),
            'data_directory': str(self.data_dir)
        }
