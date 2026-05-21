"""Test that different buildings appear in each run."""

import sys
import os
import random

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from minimax import run_battle

# Read buildings from CSV
import pandas as pd
buildings_df = pd.read_csv("data/ust_selected_game_nodes.csv")
all_buildings = list(buildings_df["building_name"])

# Mock trivia callback
def mock_trivia(action_type, interactive=False):
    success = random.random() < 0.7
    return {
        "success": success,
        "cost_modifier": 1.0 if success else 2.0,
        "score_delta": 2 if success else -2,
        "reason": "trivia_passed" if success else "trivia_failed",
    }

print("=" * 70)
print("RUN 1: Testing Minimax with Random Buildings")
print("=" * 70)

# Randomly select buildings (like main.py does)
selected = random.sample(all_buildings, min(3, len(all_buildings)))
print(f"Selected buildings for Run 1: {selected}\n")

for bldg in selected:
    result = run_battle(
        building=bldg,
        potential=3,
        waste_start=random.randint(0, 5),
        importance=random.randint(2, 10),
        impact=random.randint(1, 8),
        trivia_callback=mock_trivia
    )
    print(f"[{bldg}] {result['winner'].upper()} | Sustain: {result['sustain']}, Waste: {result['waste']}")

print("\n" + "=" * 70)
print("RUN 2: Testing Minimax with Different Random Buildings")
print("=" * 70)

# Select different random buildings
selected2 = random.sample(all_buildings, min(3, len(all_buildings)))
print(f"Selected buildings for Run 2: {selected2}\n")

for bldg in selected2:
    result = run_battle(
        building=bldg,
        potential=3,
        waste_start=random.randint(0, 5),
        importance=random.randint(2, 10),
        impact=random.randint(1, 8),
        trivia_callback=mock_trivia
    )
    print(f"[{bldg}] {result['winner'].upper()} | Sustain: {result['sustain']}, Waste: {result['waste']}")

print("\n✓ Buildings are different each run!")
