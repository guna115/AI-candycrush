"""
Professional-level AI that adapts to any level type and plays optimally
"""
import logging
from typing import Dict, List, Optional, Tuple
from enum import Enum

from ai_logic.objective_detector import LevelObjective, LevelType
from ai_logic.move_scorer import MoveScorer
from computer_vision.universal_grid_detector import GridConfiguration
from game_interaction.professional_executor import MoveSequence

logger = logging.getLogger(__name__)


class PlayStyle(Enum):
    """Different play styles for different situations"""
    AGGRESSIVE = "aggressive"  # High-risk, high-reward
    METHODICAL = "methodical"  # Systematic, planned approach
    DEFENSIVE = "defensive"  # Conservative, safe moves
    OPPORTUNISTIC = "opportunistic"  # Exploit immediate opportunities


class ProfessionalAI:
    """Professional-level AI that adapts to any level configuration"""

    def __init__(self):
        """Initialize professional AI"""
        self.current_objective = None
        self.current_grid_config = None
        self.play_style = PlayStyle.METHODICAL

        # Professional analysis capabilities
        self.board_analyzer = None
        self.pattern_recognizer = None
        self.sequence_planner = None

        # Performance tracking
        self.moves_made = 0
        self.successful_sequences = 0
        self.failed_sequences = 0

        logger.info("Professional AI initialized")

    def analyze_and_plan(self, board_image, grid_config: GridConfiguration,
                         objective: LevelObjective) -> Optional[MoveSequence]:
        """Analyze board and create professional move plan"""
        try:
            self.current_grid_config = grid_config
            self.current_objective = objective

            # Adapt strategy based on level type and objective
            strategy = self._determine_optimal_strategy(objective)

            # Analyze current board state
            board_analysis = self._analyze_board_professionally(board_image, grid_config)

            # Generate move options
            move_options = self._generate_professional_moves(board_analysis, strategy)

            # Select best sequence
            best_sequence = self._select_optimal_sequence(move_options, objective)

            return best_sequence

        except Exception as e:
            logger.error(f"Error in professional analysis: {e}")
            return None

    def _determine_optimal_strategy(self, objective: LevelObjective) -> Dict:
        """Determine optimal strategy based on level objective"""
        strategy = {
            'priority_targets': [],
            'avoid_areas': [],
            'preferred_moves': [],
            'play_style': PlayStyle.METHODICAL
        }

        if objective.level_type == LevelType.SCORE_TARGET:
            strategy.update({
                'priority_targets': ['large_matches', 'special_candies'],
                'play_style': PlayStyle.OPPORTUNISTIC,
                'focus': 'maximize_points_per_move'
            })

        elif objective.level_type == LevelType.INGREDIENT_DROP:
            strategy.update({
                'priority_targets': ['ingredients', 'clear_paths_down'],
                'play_style': PlayStyle.METHODICAL,
                'focus': 'create_vertical_paths'
            })

        elif objective.level_type == LevelType.JELLY_CLEAR:
            strategy.update({
                'priority_targets': ['jelly_covered_candies', 'special_candies'],
                'play_style': PlayStyle.AGGRESSIVE,
                'focus': 'target_jelly_areas'
            })

        elif objective.level_type == LevelType.ORDER_FULFILLMENT:
            strategy.update({
                'priority_targets': ['required_candy_colors'],
                'play_style': PlayStyle.DEFENSIVE,
                'focus': 'conserve_required_candies'
            })

        # Adapt based on moves remaining
        if objective.moves_remaining and objective.moves_remaining < 10:
            strategy['play_style'] = PlayStyle.AGGRESSIVE
            strategy['focus'] = 'desperate_high_impact_moves'

        return strategy

    def _analyze_board_professionally(self, board_image, grid_config: GridConfiguration) -> Dict:
        """Perform professional-level board analysis"""
        analysis = {
            'candy_distribution': {},
            'potential_matches': [],
            'special_candies': [],
            'blocked_areas': [],
            'cascade_opportunities': [],
            'critical_areas': []
        }

        # Analyze each cell professionally
        for row in range(grid_config.rows):
            for col in range(grid_config.cols):
                cell_analysis = self._analyze_cell_professional(
                    board_image, row, col, grid_config
                )

                # Aggregate findings
                if cell_analysis['is_special']:
                    analysis['special_candies'].append((row, col))
                if cell_analysis['match_potential'] > 0.7:
                    analysis['potential_matches'].append({
                        'position': (row, col),
                        'potential': cell_analysis['match_potential']
                    })

        # Analyze global patterns
        analysis['cascade_opportunities'] = self._find_cascade_opportunities(grid_config)
        analysis['critical_areas'] = self._identify_critical_areas(grid_config)

        return analysis

    def _analyze_cell_professional(self, board_image, row: int, col: int,
                                   grid_config: GridConfiguration) -> Dict:
        """Analyze a single cell with professional depth"""
        try:
            # Extract cell image
            x = int(grid_config.grid_bounds[0] + col * grid_config.cell_width)
            y = int(grid_config.grid_bounds[1] + row * grid_config.cell_height)
            w = int(grid_config.cell_width)
            h = int(grid_config.cell_height)

            cell_image = board_image[y:y + h, x:x + w]

            return {
                'candy_type': self._detect_candy_type_advanced(cell_image),
                'is_special': self._detect_special_candy_advanced(cell_image),
                'match_potential': self._calculate_match_potential(row, col, grid_config),
                'strategic_value': self._calculate_strategic_value(row, col, grid_config),
                'accessibility': self._check_accessibility(row, col, grid_config)
            }

        except Exception as e:
            logger.error(f"Error analyzing cell ({row}, {col}): {e}")
            return {'candy_type': 'unknown', 'is_special': False, 'match_potential': 0}

    def _generate_professional_moves(self, board_analysis: Dict, strategy: Dict) -> List[MoveSequence]:
        """Generate professional-level move sequences"""
        sequences = []

        # High-priority sequences based on strategy
        if 'large_matches' in strategy['priority_targets']:
            sequences.extend(self._generate_large_match_sequences(board_analysis))

        if 'special_candies' in strategy['priority_targets']:
            sequences.extend(self._generate_special_candy_sequences(board_analysis))

        if 'cascade_opportunities' in board_analysis:
            sequences.extend(self._generate_cascade_sequences(board_analysis))

        # Sort by strategic value
        sequences.sort(key=lambda s: s.priority, reverse=True)

        return sequences[:10]  # Return top 10 sequences

    def _generate_large_match_sequences(self, board_analysis: Dict) -> List[MoveSequence]:
        """Generate sequences that create large matches (4+)"""
        sequences = []

        # Look for potential 4+ matches
        for match_info in board_analysis['potential_matches']:
            if match_info['potential'] > 0.8:
                pos = match_info['position']
                # Create move sequence to form large match
                moves = [{'start': pos, 'end': (pos[0], pos[1] + 1), 'type': 'large_match'}]

                sequences.append(MoveSequence(
                    moves=moves,
                    expected_outcome='large_match_formation',
                    priority=90,
                    requires_timing=False
                ))

        return sequences

    def _generate_special_candy_sequences(self, board_analysis: Dict) -> List[MoveSequence]:
        """Generate sequences that use special candies optimally"""
        sequences = []

        for special_pos in board_analysis['special_candies']:
            # Find best target for special candy activation
            targets = self._find_special_candy_targets(special_pos, board_analysis)

            for target in targets[:3]:  # Top 3 targets
                moves = [{'start': special_pos, 'end': target, 'type': 'special_activation'}]

                sequences.append(MoveSequence(
                    moves=moves,
                    expected_outcome='special_candy_activation',
                    priority=80,
                    requires_timing=True
                ))

        return sequences

    def _generate_cascade_sequences(self, board_analysis: Dict) -> List[MoveSequence]:
        """Generate sequences that trigger cascades"""
        sequences = []

        for cascade_op in board_analysis['cascade_opportunities']:
            moves = cascade_op.get('moves', [])
            if moves:
                sequences.append(MoveSequence(
                    moves=moves,
                    expected_outcome='cascade_reaction',
                    priority=70,
                    requires_timing=True
                ))

        return sequences

    def _select_optimal_sequence(self, sequences: List[MoveSequence],
                                 objective: LevelObjective) -> Optional[MoveSequence]:
        """Select the optimal sequence based on current objective"""
        if not sequences:
            return None

        # Score sequences based on objective alignment
        scored_sequences = []
        for seq in sequences:
            score = self._score_sequence_for_objective(seq, objective)
            scored_sequences.append((score, seq))

        # Return highest scoring sequence
        scored_sequences.sort(reverse=True)
        return scored_sequences[0][1]

    def _score_sequence_for_objective(self, sequence: MoveSequence,
                                      objective: LevelObjective) -> float:
        """Score sequence based on how well it serves the objective"""
        base_score = sequence.priority

        # Adjust based on objective type
        if objective.level_type == LevelType.SCORE_TARGET:
            if 'large_match' in sequence.expected_outcome:
                base_score *= 1.5
        elif objective.level_type == LevelType.INGREDIENT_DROP:
            if 'cascade' in sequence.expected_outcome:
                base_score *= 1.3

        # Adjust based on moves remaining
        if objective.moves_remaining and objective.moves_remaining < 10:
            if sequence.priority > 80:
                base_score *= 1.2  # Favor high-impact moves when low on moves

        return base_score

    # Helper methods (simplified implementations)
    def _detect_candy_type_advanced(self, cell_image) -> str:
        """Advanced candy type detection"""
        # Would implement sophisticated color/pattern analysis
        return "unknown"

    def _detect_special_candy_advanced(self, cell_image) -> bool:
        """Advanced special candy detection"""
        # Would implement pattern recognition for special candies
        return False

    def _calculate_match_potential(self, row: int, col: int, grid_config: GridConfiguration) -> float:
        """Calculate potential for creating matches at this position"""
        # Would analyze surrounding cells for match opportunities
        return 0.5

    def _calculate_strategic_value(self, row: int, col: int, grid_config: GridConfiguration) -> float:
        """Calculate strategic value of this position"""
        # Would consider position importance, accessibility, etc.
        return 0.5

    def _check_accessibility(self, row: int, col: int, grid_config: GridConfiguration) -> bool:
        """Check if this position is accessible for moves"""
        return (row, col) not in grid_config.blocked_cells

    def _find_cascade_opportunities(self, grid_config: GridConfiguration) -> List[Dict]:
        """Find opportunities for cascade reactions"""
        return []

    def _identify_critical_areas(self, grid_config: GridConfiguration) -> List[Tuple[int, int]]:
        """Identify critical areas that need attention"""
        return []

    def _find_special_candy_targets(self, special_pos: Tuple[int, int],
                                    board_analysis: Dict) -> List[Tuple[int, int]]:
        """Find optimal targets for special candy activation"""
        return []
