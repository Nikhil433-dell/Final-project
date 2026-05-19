"""
monte_carlo.py  —  Deliverable 2: Monte Carlo Simulation
=========================================================
UST Eco Clash — Strategy Testing Under Uncertainty

Aligned with CISC440 course pattern:
  - Environment modeled as stochastic transitions (like Reach-10 MDP/RL)
  - Two strategies compared via repeated simulation (like Misere Nim MC)
  - Randomness added on top of real dataset values
  - Results: average, best case, worst case, variability

Run from project root:
    python MC.py

Two Strategies Compared
-----------------------
  Strategy 1 (Sustainable A*):
      cost = distance + energy_penalty(v) - green_bonus(v)
      Routes through LEED-certified buildings, avoids high-energy nodes.

  Strategy 2 (Shortest Path):
      cost = distance only — no sustainability awareness.

Uncertainty (grounded in real dataset values)
----------------------------------------------
  1. Energy variation:   base_energy * random.uniform(0.8, 1.5)
     Source: ust_energy_assets.csv
  2. Travel variation:   distance   * random.uniform(0.9, 1.8)
     Source: ust_building_edges.csv
  3. Trivia outcome:     0.5 (correct, 70%) or 2.0 (wrong, 30%)
     Source: trivia.py interface

Placeholders — replace when teammates finish
--------------------------------------------
  _mock_trivia()  -> ask_trivia_for_move()  from src/trivia.py

"""

import os
import sys
import math
import random
import statistics

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

# -----------------------------------------------------------------------
# Path setup — works when run from project root
# -----------------------------------------------------------------------
sys.path.insert(0, "src")

from astar import (
    find_path,
    ENERGY_PENALTY,
    LEED_BONUS,
    RESOURCE_BONUS,
    COMPOST_BONUS,
    POLLINATOR_BONUS,
)
from csp import assign_potential

# -----------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------
NUM_RUNS    = 500
START_NODE  = "OSS"
GOAL_NODE   = "FreyHall"
DATA_DIR    = "data"
RANDOM_SEED = 42


# -----------------------------------------------------------------------
# Environment — stochastic transition model
# mirrors Reach10RLEnvironment from course RL.ipynb
# -----------------------------------------------------------------------

class CampusEnvironment:
    """
    UST campus as a stochastic navigation environment.

    Transition model (mirrors Reach-10 MDP):
      - 80% chance: normal travel cost
      - 20% chance: increased cost (congestion / high demand)
    """

    def __init__(self, graph, distance_matrix, success_probability=0.8):
        self.graph               = graph
        self.distance_matrix     = distance_matrix
        self.success_probability = success_probability

    def step(self, current, next_node, strategy, potential_map):
        """ Compute the stochastic cost of moving current -> next_node. """
        
        # Base distance from real CSV data
        if self.graph.has_edge(current, next_node) and \
                self.graph[current][next_node].get("weight"):
            dist = float(self.graph[current][next_node]["weight"])
        elif self.distance_matrix is not None:
            try:
                dist = float(self.distance_matrix.loc[current, next_node])
            except Exception:
                dist = 0.001
        else:
            dist = 0.001

        # Travel variation — models congestion (ust_building_edges.csv)
        if random.random() < self.success_probability:
            varied_dist = dist * random.uniform(0.9, 1.2)   # normal
        else:
            varied_dist = dist * random.uniform(1.2, 1.8)   # congested

        if strategy == "sustainable":
            # Energy variation (ust_energy_assets.csv)
            base_penalty   = ENERGY_PENALTY.get(next_node, 0.0)
            varied_penalty = base_penalty * random.uniform(0.8, 1.5)

            # Green bonus from real LEED / resource data
            bonus = (LEED_BONUS.get(next_node, 0.0) +
                     RESOURCE_BONUS.get(next_node, 0.0) +
                     COMPOST_BONUS.get(next_node, 0.0) +
                     POLLINATOR_BONUS.get(next_node, 0.0))

            # CSP potential bonus (from csp.py output)
            csp = potential_map.get(next_node, 0)
            if csp >= 3:
                bonus += 3.0
            elif csp == 2:
                bonus += 1.0

            return max(varied_dist + varied_penalty - bonus, 1e-6)

        else:
            # Shortest path: distance only
            return max(varied_dist, 1e-6)


# -----------------------------------------------------------------------
# Mock functions — replace with real module calls when teammates finish
# -----------------------------------------------------------------------

def _mock_trivia():
    """
    Mock trivia outcome.
    Replace with: ask_trivia_for_move() from src/trivia.py
    70% correct rate. Returns cost multiplier.
    """
    return 0.5 if random.random() < 0.7 else 2.0




# -----------------------------------------------------------------------
# One simulation run
# mirrors simulate_random_game / rollout_value from Homework 9
# -----------------------------------------------------------------------

def simulate_one_run(env, graph, start, goal, strategy, potential_map):
    """
    Simulate one game round: navigate from start to goal.
    Returns total_cost (float).
    """
    if strategy == "sustainable":
        path, _ = find_path(graph, start, goal, potential_map, {},
                            env.distance_matrix)
    else:
        path, _ = find_path(graph, start, goal, {}, {},
                            env.distance_matrix)

    if not path or len(path) < 2:
        return math.inf

    total_cost = 0.0
    for i in range(len(path) - 1):
        u, v   = path[i], path[i + 1]
        step   = env.step(u, v, strategy, potential_map)
        step  *= _mock_trivia()   # trivia affects movement cost
        total_cost += step

    return total_cost


# -----------------------------------------------------------------------
# Run full simulation
# mirrors run_tournament from Homework 9
# -----------------------------------------------------------------------

def run_simulation(env, graph, potential_map_csp):
    """
    Run NUM_RUNS simulations for each strategy.
    Returns (sustainable_costs, shortest_costs).
    """
    print(f"\nRunning {NUM_RUNS} simulations...")
    print(f"Route: {START_NODE}  ->  {GOAL_NODE}\n")

    sustainable_costs = []
    shortest_costs    = []
    # buildings         = list(graph.nodes())

    for i in range(NUM_RUNS):
        # CSP potential map computed once before simulation (campus resources are fixed...)
        potential_map = potential_map_csp

        c1 = simulate_one_run(env, graph, START_NODE, GOAL_NODE,
                               "sustainable", potential_map)
        c2 = simulate_one_run(env, graph, START_NODE, GOAL_NODE,
                               "shortest",    potential_map)

        if c1 != math.inf:
            sustainable_costs.append(c1)
        if c2 != math.inf:
            shortest_costs.append(c2)

        if (i + 1) % 100 == 0:
            print(f"  Completed {i + 1}/{NUM_RUNS} runs...")

    return sustainable_costs, shortest_costs


# -----------------------------------------------------------------------
# Analysis
# mirrors analysis section from Homework 9
# -----------------------------------------------------------------------

def analyze(costs, label):
    """Print summary statistics for one strategy."""
    print(f"\n--- {label} ---")
    print(f"  Runs       : {len(costs)}")
    print(f"  Average    : {statistics.mean(costs):.6f}")
    print(f"  Best case  : {min(costs):.6f}")
    print(f"  Worst case : {max(costs):.6f}")
    print(f"  Std dev    : {statistics.stdev(costs):.6f}")
    return {
        "label": label,
        "mean":  statistics.mean(costs),
        "best":  min(costs),
        "worst": max(costs),
        "stdev": statistics.stdev(costs),
        "costs": costs,
    }


# -----------------------------------------------------------------------
# Plots
# -----------------------------------------------------------------------

def plot_results(s_stats, d_stats):
    """Three plots: distribution, comparison bar chart, cost over runs."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    fig.suptitle("UST Eco Clash — Monte Carlo Simulation (500 runs)",
                 fontsize=14)

    # Plot 1: Cost distribution
    axes[0].hist(s_stats["costs"], bins=30, alpha=0.6,
                 color="green", label="Sustainable A*")
    axes[0].hist(d_stats["costs"], bins=30, alpha=0.6,
                 color="red",   label="Shortest Path")
    axes[0].set_title("Cost Distribution")
    axes[0].set_xlabel("Total Cost")
    axes[0].set_ylabel("Frequency")
    axes[0].legend()

    # Plot 2: Average / Best / Worst comparison
    labels   = ["Average", "Best Case", "Worst Case"]
    s_values = [s_stats["mean"], s_stats["best"], s_stats["worst"]]
    d_values = [d_stats["mean"], d_stats["best"], d_stats["worst"]]
    x = range(len(labels))
    axes[1].bar([i - 0.2 for i in x], s_values, width=0.4,
                color="green", label="Sustainable A*")
    axes[1].bar([i + 0.2 for i in x], d_values, width=0.4,
                color="red",   label="Shortest Path")
    axes[1].set_title("Strategy Comparison")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels)
    axes[1].set_ylabel("Cost")
    axes[1].legend()

    # Plot 3: Cost over first 100 runs
    axes[2].plot(s_stats["costs"][:100], color="green",
                 alpha=0.7, label="Sustainable A*")
    axes[2].plot(d_stats["costs"][:100], color="red",
                 alpha=0.7, label="Shortest Path")
    axes[2].set_title("Cost Over First 100 Runs")
    axes[2].set_xlabel("Run")
    axes[2].set_ylabel("Cost")
    axes[2].legend()

    plt.tight_layout()
    plt.savefig("monte_carlo_results.png", dpi=150, bbox_inches="tight")
    print("\nPlot saved as monte_carlo_results.png")
    plt.show()


# -----------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------

def main():
    random.seed(RANDOM_SEED)

    # Load real data
    edges_df = pd.read_csv(os.path.join(DATA_DIR, "ust_building_edges.csv"))
    dist_df  = pd.read_csv(os.path.join(DATA_DIR, "ust_distance_matrix.csv"),
                           index_col=0)

    graph = nx.Graph()
    for _, row in edges_df.iterrows():
        graph.add_edge(row["Source"], row["Target"], weight=row["Distance"])

    
    # Load CSP data
    energy_assets_df = pd.read_csv(os.path.join(DATA_DIR, "ust_energy_assets.csv"))
    energy_assets_list = energy_assets_df.to_dict(orient="records")
    edges_list = [(row["Source"], row["Target"], row["Distance"])
                  for _, row in edges_df.iterrows()]
    nodes_df = pd.read_csv(os.path.join(DATA_DIR, "ust_selected_game_nodes.csv"))
    buildings_list = list(nodes_df["code"].dropna())

    # Real CSP call
    print("Starting CSP...")
    potential_map_csp = assign_potential(buildings_list, edges_list, energy_assets_list)
    print("CSP done!")
    print(potential_map_csp)


    env = CampusEnvironment(graph, dist_df, success_probability=0.8)

    # Run simulation
    sustainable_costs, shortest_costs = run_simulation(env, graph, potential_map_csp)

    # Analyze
    s_stats = analyze(sustainable_costs, "Sustainable A*")
    d_stats = analyze(shortest_costs,    "Shortest Path")

    # Conclusion
    print("\n" + "=" * 55)
    print("  CONCLUSION")
    print("=" * 55)
    if s_stats["mean"] < d_stats["mean"]:
        diff = ((d_stats["mean"] - s_stats["mean"]) / d_stats["mean"]) * 100
        print(f"  Sustainable A* performs BETTER on average")
        print(f"  ({diff:.1f}% lower cost than shortest path)")
    else:
        diff = ((s_stats["mean"] - d_stats["mean"]) / s_stats["mean"]) * 100
        print(f"  Shortest path performs BETTER on average")
        print(f"  ({diff:.1f}% lower cost than sustainable)")

    if s_stats["stdev"] < d_stats["stdev"]:
        print("  Sustainable A* is MORE STABLE under uncertainty")
    else:
        print("  Shortest path is MORE STABLE under uncertainty")

    print(f"\n  Sustainable std dev : {s_stats['stdev']:.6f}")
    print(f"  Shortest std dev    : {d_stats['stdev']:.6f}")
    print("=" * 55)

    plot_results(s_stats, d_stats)


if __name__ == "__main__":
    main()