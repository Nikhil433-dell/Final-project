"""Test multiple minimax battles to check balance."""

import sys
import os
import random

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from minimax import run_battle

# Mock trivia callback
def mock_trivia(action_type, interactive=False):
    """Mock trivia that always succeeds 70% of the time."""
    success = random.random() < 0.7
    return {
        "success": success,
        "cost_modifier": 1.0 if success else 2.0,
        "score_delta": 2 if success else -2,
        "reason": "trivia_passed" if success else "trivia_failed",
    }

print("=" * 60)
print("Running 5 Battles to Test Win/Loss Balance")
print("=" * 60)

player_wins = 0
ai_wins = 0

for i in range(5):
    result = run_battle(
        building=f"Building {i+1}",
        potential=random.randint(2, 4),
        waste_start=random.randint(0, 5),
        importance=random.randint(2, 10),
        impact=random.randint(1, 8),
        trivia_callback=mock_trivia
    )
    
    winner = result['winner'].upper()
    if result['winner'] == 'player':
        player_wins += 1
    else:
        ai_wins += 1
    
    print(f"\nBattle {i+1}: {winner}")
    print(f"  Sustain: {result['sustain']}, Waste: {result['waste']}")
    print(f"  Eval: {result['evaluation']:.1f}")

print("\n" + "=" * 60)
print(f"FINAL TALLY: Player {player_wins} - {ai_wins} AI")
print("=" * 60)
