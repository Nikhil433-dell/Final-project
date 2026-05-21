"""Simplified test of main flow without CSP/A*/trivia interactions."""

import random
import pandas as pd
from src.minimax import run_battle

# Mock trivia
def mock_trivia(action, interactive=False):
    ok = random.random() < 0.7
    return {
        "success": ok,
        "cost_modifier": 1.0 if ok else 2.0,
        "score_delta": 2 if ok else -2,
        "reason": "trivia_passed" if ok else "trivia_failed",
    }

# Load buildings
buildings_df = pd.read_csv("data/ust_selected_game_nodes.csv")
buildings = list(buildings_df["building_name"])

print("=" * 70)
print("MINIMAX MODULE - Building Sustainability Battles")
print("=" * 70)

# Randomly select 3 buildings
selected = random.sample(buildings, min(3, len(buildings)))
print(f"Selected buildings: {selected}\n")

battle_results = []

for bldg in selected:
    config = {
        "potential": random.randint(2, 4),
        "importance": random.randint(2, 10),
        "energy_impact": random.randint(1, 8),
    }
    
    print(f"[BATTLE] {bldg}")
    print(f"  Potential: {config['potential']}")
    print(f"  Building Importance: {config['importance']}")
    print(f"  Energy Impact: {config['energy_impact']}")
    
    result = run_battle(
        building=bldg,
        potential=config['potential'],
        waste_start=random.randint(0, 5),
        importance=config['importance'],
        impact=config['energy_impact'],
        trivia_callback=mock_trivia,
    )
    
    battle_results.append(result)
    
    print(f"  RESULT: {result['winner'].upper()} WINS!")
    print(f"    Sustain: {result['sustain']}, Waste: {result['waste']}")
    print()

# Summary
player_wins = sum(1 for r in battle_results if r['winner'] == 'player')
ai_wins = len(battle_results) - player_wins

print("-" * 70)
print(f"BATTLE SUMMARY: Player {player_wins} - {ai_wins} AI")
print("=" * 70)
