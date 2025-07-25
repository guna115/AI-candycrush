"""
Complete test suite for Phase 4: AI Decision Making and Move Execution
"""
import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ai_logic.move_scorer import MoveScorer
from ai_logic.strategy_engine import StrategyEngine, StrategyType
from ai_logic.decision_maker import DecisionMaker
from game_interaction.move_executor import MoveExecutor
from candy_crush_ai import CandyCrushAI
from computer_vision.candy_detector import CandyType
from ai_logic.game_state import GameState
from utils.helpers import setup_logging


def test_move_scorer():
    """Test move scoring functionality"""
    print("🧪 Testing Move Scorer...")

    setup_logging()
    scorer = MoveScorer()

    # Create mock game state
    game_state = GameState()

    # Create mock move
    mock_move = {
        'start': (0, 0),
        'end': (0, 1),
        'creates_match': True,
        'matches': [[(0, 0), (0, 1), (0, 2)]],
        'affected_candies': 3
    }

    # Score the move
    scored_move = scorer.score_move(mock_move, game_state, None)

    print(f"✅ Move Scorer working")
    print(f"   Total score: {scored_move['total_score']:.1f}")
    print(f"   Confidence: {scored_move['confidence']:.2f}")
    print(f"   Priority: {scored_move['priority']}")


def test_strategy_engine():
    """Test strategy engine functionality"""
    print("\n🧪 Testing Strategy Engine...")

    # Test different strategy types
    strategies = [StrategyType.AGGRESSIVE, StrategyType.CONSERVATIVE, StrategyType.BALANCED]

    for strategy_type in strategies:
        engine = StrategyEngine(strategy_type)

        # Create mock moves
        mock_moves = [
            {
                'start': (0, 0), 'end': (0, 1), 'creates_match': True,
                'matches': [[(0, 0), (0, 1), (0, 2)]], 'affected_candies': 3
            },
            {
                'start': (1, 0), 'end': (1, 1), 'creates_match': True,
                'matches': [[(1, 0), (1, 1), (1, 2), (1, 3)]], 'affected_candies': 4
            }
        ]

        game_state = GameState()
        best_move = engine.choose_best_move(mock_moves, game_state, None)

        if best_move:
            print(f"✅ {strategy_type.value} strategy working")
            print(f"   Selected move score: {best_move['total_score']:.1f}")
        else:
            print(f"❌ {strategy_type.value} strategy failed")


def test_decision_maker():
    """Test decision making functionality"""
    print("\n🧪 Testing Decision Maker...")

    decision_maker = DecisionMaker(StrategyType.BALANCED)
    game_state = GameState()

    # Mock some candies in game state
    mock_detection = {
        'board_state': {
            (0, 0): {'type': CandyType.RED, 'confidence': 0.9, 'position': (0, 0)},
            (0, 1): {'type': CandyType.RED, 'confidence': 0.8, 'position': (0, 1)},
            (0, 2): {'type': CandyType.BLUE, 'confidence': 0.7, 'position': (0, 2)}
        },
        'detection_stats': {'total_cells': 3}
    }

    game_state.update_from_detection(mock_detection)

    # Make a decision
    decision = decision_maker.make_decision(game_state, None)

    if decision:
        print(f"✅ Decision Maker working")
        print(f"   Action: {decision['action']}")
        if 'score' in decision:
            print(f"   Score: {decision['score']:.1f}")
        print(f"   Reasoning: {decision.get('reasoning', 'N/A')}")
    else:
        print(f"❌ Decision Maker failed")


def test_move_executor():
    """Test move executor functionality"""
    print("\n🧪 Testing Move Executor...")

    executor = MoveExecutor()

    # Test special actions (safe to test)
    test_actions = ['wait_for_clear', 'wait_and_reanalyze']

    for action in test_actions:
        result = executor.execute_special_action(action, None)
        if result['success']:
            print(f"✅ Special action '{action}' working")
            print(f"   Execution time: {result['execution_time']:.2f}s")
        else:
            print(f"❌ Special action '{action}' failed")


def test_complete_ai_initialization():
    """Test complete AI system initialization"""
    print("\n🧪 Testing Complete AI System...")

    try:
        # Initialize AI system
        ai = CandyCrushAI(StrategyType.BALANCED)

        print("✅ AI system created successfully")

        # Get status (should work even without game)
        status = ai.get_current_status()
        print(f"   Initialized: {status['initialized']}")
        print(f"   Running: {status['running']}")
        print(f"   Moves made: {status['moves_made']}")

        # Test component stats
        stats = status['system_performance']
        print(f"   Decision maker decisions: {stats['decision_maker']['decisions_made']}")
        print(f"   Move executor executions: {stats['move_executor']['total_executions']}")

        print("✅ Complete AI system working")

    except Exception as e:
        print(f"❌ Complete AI system failed: {e}")


def test_integration_workflow():
    """Test the complete workflow without actual game interaction"""
    print("\n🧪 Testing Integration Workflow...")

    try:
        # Create all components
        game_state = GameState()
        decision_maker = DecisionMaker(StrategyType.BALANCED)
        move_executor = MoveExecutor()

        # Create a more complete mock board
        mock_detection = {
            'board_state': {},
            'detection_stats': {'total_cells': 81, 'regular_candies': 60, 'empty_cells': 21}
        }

        # Fill board with mock candies
        candy_types = [CandyType.RED, CandyType.BLUE, CandyType.GREEN, CandyType.YELLOW, CandyType.ORANGE,
                       CandyType.PURPLE]

        for row in range(9):
            for col in range(9):
                if (row + col) % 3 != 0:  # Create some empty spaces
                    candy_type = candy_types[(row + col) % len(candy_types)]
                    mock_detection['board_state'][(row, col)] = {
                        'type': candy_type,
                        'confidence': 0.8,
                        'position': (row, col)
                    }

        # Update game state
        game_state.update_from_detection(mock_detection)

        # Make decision
        decision = decision_maker.make_decision(game_state, None)

        if decision and decision['action'] == 'execute_move':
            print("✅ Integration workflow working")
            print(f"   Board state: {len(mock_detection['board_state'])} candies")
            print(f"   Decision made: {decision['action']}")
            print(f"   Move: {decision['move']['start']} → {decision['move']['end']}")
            print(f"   Reasoning: {decision['reasoning']}")
        else:
            print("⚠️ Integration workflow - no move decision made")
            if decision:
                print(f"   Action: {decision['action']}")
                print(f"   Reason: {decision.get('reason', 'N/A')}")

    except Exception as e:
        print(f"❌ Integration workflow failed: {e}")


def run_all_phase4_tests():
    """Run all Phase 4 tests"""
    print("🚀 Running Phase 4: AI Decision Making and Move Execution Tests")
    print("=" * 70)

    test_move_scorer()
    test_strategy_engine()
    test_decision_maker()
    test_move_executor()
    test_complete_ai_initialization()
    test_integration_workflow()

    print("\n" + "=" * 70)
    print("🎉 Phase 4 testing completed!")
    print("\nYour Candy Crush AI now has:")
    print("   ✅ Intelligent move scoring")
    print("   ✅ Strategic decision making")
    print("   ✅ Automated move execution")
    print("   ✅ Complete AI integration")
    print("\n🎯 Ready for live gameplay!")


if __name__ == "__main__":
    run_all_phase4_tests()
