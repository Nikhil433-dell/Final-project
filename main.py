import random

import networkx as nx
import pandas as pd

from src.astar import find_path
from src.csp import assign_potential
from src.minimax import run_battle
from src.trivia import ask_trivia_for_action, ask_trivia_for_move


def load_data():
    nodes = pd.read_csv("data/ust_selected_game_nodes.csv")
    edges = pd.read_csv("data/ust_building_edges.csv")
    return nodes, edges


def build_graph(edges_df):
    graph = nx.Graph()
    for _, row in edges_df.iterrows():
        graph.add_edge(row["Source"], row["Target"], weight=row["Distance"])
    return graph


def main():
    print("UST Eco Clash Starting...\n")

    # Load datasets
    nodes_df, edges_df = load_data()

    # Build graph
    graph = build_graph(edges_df)
    dist_df = pd.read_csv("data/ust_distance_matrix.csv", index_col=0)

    # Convert node dataframe into list
    buildings = list(nodes_df["building_name"])
    print("Buildings:")
    print(buildings)
    print()

    print("Edges:")
    print(list(graph.edges()))
    print()

    # CSP MODULE
    potential_map = assign_potential(buildings, list(graph.edges()), {})
    print("Potential Map:")
    print(potential_map)
    print()

    # A* MODULE
    path, cost = find_path(graph, "OSS", "FreyHall", potential_map, {}, dist_df)
    print("Path:")
    print(path)
    print("Cost:")
    print(cost)
    print()

    # TRIVIA MOVE TEST
    move_modifier = ask_trivia_for_move()

    print("Move Modifier:")
    print(move_modifier)
    print()

    # TRIVIA ACTION TEST
    trivia_result = ask_trivia_for_action("solar_panel")

    print("Trivia Action Result:")
    print(trivia_result)
    print()

    # MINIMAX MODULE - Run building battles
    print("-" * 70)
    print("MINIMAX MODULE - Building Sustainability Battles")
    print("-" * 70)
    
    # Randomly select 3 buildings for battles (different each run)
    selected_buildings = random.sample(buildings, min(3, len(buildings)))
    
    # Define battle parameters for each building
    battle_config = {
        building_name: {
            "potential": potential_map.get(building_name, random.randint(1, 5)),
            "importance": random.randint(2, 10),
            "energy_impact": random.randint(1, 8),
        }
        for building_name in selected_buildings
    }

    battle_results = []
    
    for building_name, config in battle_config.items():
        print(f"\n[BATTLE] {building_name}")
        print(f"  Potential: {config['potential']}")
        print(f"  Building Importance: {config['importance']}")
        print(f"  Energy Impact: {config['energy_impact']}")
        
        # Generate random initial waste level (0-5)
        waste_start = random.randint(0, 5)
        
        # Run the battle
        result = run_battle(
            building=building_name,
            potential=config['potential'],
            waste_start=waste_start,
            importance=config['importance'],
            impact=config['energy_impact'],
            trivia_callback=ask_trivia_for_action,
        )
        
        battle_results.append(result)
        
        print(f"  RESULT: {result['winner'].upper()} WINS!")
        print(f"    Final Sustainability: {result['sustain']}")
        print(f"    Final Waste Level: {result['waste']}")
        print(f"    Evaluation Score: {result['evaluation']:.1f}")


if __name__ == "__main__":
    main()
