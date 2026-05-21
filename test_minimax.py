"""Simple test for the minimax module."""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from minimax import run_battle

# Mock trivia callback
def mock_trivia(action_type, interactive=False):
    """Mock trivia that always succeeds 70% of the time."""
    import random
    success = random.random() < 0.7
    return {
        "success": success,
        "cost_modifier": 1.0 if success else 2.0,
        "score_delta": 2 if success else -2,
        "reason": "trivia_passed" if success else "trivia_failed",
    }

# Test the battle
print("Testing Minimax Battle Module")
print("-" * 50)

result = run_battle(
    building="Freeman Hall",
    potential=3,
    waste_start=2,
    importance=5,
    impact=4,
    trivia_callback=mock_trivia
)

print(f"Battle Result:")
print(f"  Building: {result['building']}")
print(f"  Winner: {result['winner']}")
print(f"  Final Sustain Score: {result['sustain']}")
print(f"  Final Waste Score: {result['waste']}")
print(f"  Evaluation Score: {result['evaluation']}")
print("-" * 50)
print("✓ Minimax module test passed!")
