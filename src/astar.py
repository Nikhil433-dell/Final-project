"""
astar.py - A* Search for UST Eco Clash
====================================== 
Uses the course search.py kit (Problem, Node, astar_search, ucs).

f(n) = g(n) + h(n) 
    g(n) = distance + energy penalty - green bonus (sustainability cost) 
    h(n) = 0.5 * straight-line distance to goal (admissible heuristic) 
"""

import math

import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from search import Problem, astar_search, ucs

# ============================================
# Sustainability weights - from real UST CSVs
# ============================================

LEED_BONUS = {
    "FreyHall":    4.0,   # LEED Platinum 2020  (energy_assets.csv)
    "Anderson":    2.0,   # LEED Gold
    "Schoenecker": 2.0,   # LEED Gold 2024
    "McNeely":     1.0,   # LEED Silver
    "Brady":       1.0,   # First solar panels 2012
}

RESOURCE_BONUS = {
    "Anderson": 1.5,   # EV charging + bike storage  (campus_resources.csv)
    "FreyHall": 1.5,   # EV + bike repair + bike wash
    "McNeely":  1.0,   # EV + bike repair
    "OEC":      0.5,   # Office of Sustainability
}

COMPOST_BONUS = {
    "Murray": 1.0,     # Dining/compost hub  (campus_resources.csv)
}

POLLINATOR_BONUS = {
    "Chapel":    1.5,  # Pollinator path  (sustainability_factors.csv)
    "GraceHall": 1.0,
    "Terrace":   1.0,
    "Track":     0.5,
}

ENERGY_PENALTY = {
    "OSS": 5.0,   # Science hall — high energy  (selected_game_nodes.csv)
    "OEC": 2.0,
    "ARC": 3.0,
}


# ============================================
# Problem subclass
# ============================================

class CampusSearchProblem(Problem):
    """
    UST campus navigation as a search problem.
    Subclasses the course Problem from search.py.
    """

    def __init__(self, graph, initial, goal,
                 potential_map, energy_assets, distance_matrix):
        super().__init__(initial, goal)
        self.graph           = graph
        self.potential_map   = potential_map
        self.energy_assets   = energy_assets
        self.distance_matrix = distance_matrix

    def actions(self, state):
        return list(self.graph.neighbors(state))

    def result(self, state, action):
        return action

    def goal_test(self, state):
        return state == self.goal

    def path_cost(self, cost_so_far, state, action, next_state):
        # best distance
        if self.graph.has_edge(state, next_state) and \
                self.graph[state][next_state].get("weight"):
            dist = float(self.graph[state][next_state]["weight"])
        elif self.distance_matrix is not None:
            try:
                dist = float(self.distance_matrix.loc[state, next_state])
            except Exception:
                dist = 0.001
        else:
            dist = 0.001

        step = max(dist + self._penalty(next_state) - self._bonus(next_state), 1e-6)
        return cost_so_far + step

    
    def h(self, node):
        """ Admissible heuristic: 0.5 * distance to goal. """
        if self.distance_matrix is None:
            return 0.0
        try:
            return float(self.distance_matrix.loc[node.state, self.goal]) * 0.5
        except Exception:
            return 0.0

    def _bonus(self, node):
        b  = LEED_BONUS.get(node, 0.0)
        b += RESOURCE_BONUS.get(node, 0.0)
        b += COMPOST_BONUS. get(node, 0.0)
        b += POLLINATOR_BONUS.get(node, 0.0)
        csp = self.potential_map.get(node, 0)
        if csp >= 3:
            b += 3.0
        elif csp ==2:
            b += 1.0
        return b

    def _penalty(self, node):
        if self.energy_assets:
            level = self.energy_assets.get(node, {}).get("energy_level", "low")
            return {"high": 5.0, "medium": 2.5}.get(level, 0.0)
        return ENERGY_PENALTY.get(node, 0.0)
    


# ============================================
# Public API
# ============================================

def find_path(graph, start, goal, potential_map, energy_assets, distance_matrix):
    """ Run A* and return (path, cost). Returns ([], inf} if no path. """
    if start == goal:
        return [start], 0.0
    if start not in graph:
        print(f"[A*] Warning: '{start}' not in campus graph.")
        return [], math.inf
    if goal not in graph:
        print(f"[A*] Warning: '{goal}' not in campus graph.")
        return [], math.inf

    problem = CampusSearchProblem(graph, start, goal,
                                  potential_map, energy_assets, distance_matrix)
    goal_node = astar_search(problem)


    if goal_node is None:
        print(f"[A*] No path found from '{start}' to '{goal}'.")
        return [], math.inf

    path = [n.state for n in goal_node.path()]
    cost = goal_node.path_cost

    print(f"\n[A*] Sustainable path : {' -> '.join(path)}")
    print(f"[A*] Total cost         : {cost:.6f}")
    _print_breakdown(goal_node, problem)

    return path, cost

def get_next_move(graph, current, goal, potential_map, energy_assets, distance_matrix):
    """ Return the next single building to step to. Used by the game loop. """
    if current == goal:
        return None
    path, _ = find_path(graph, current, goal, potential_map, energy_assets, distance_matrix)
    return path[1] if len(path) >= 2 else None

def move_with_trivia(current, next_node, trivia_callback,
                     graph, potential_map, energy_assets, distance_matrix):
    """ 
    Compute step cost then apply trivia multiplier from trivia.py.
    trivia_callback return 0.5 (correct) or 2.0 (wrong).
    """
    problem = CampusSearchProblem(graph, current, next_node,
                                   potential_map, energy_assets, distance_matrix)
    base_cost = problem.path_cost(0.0, current, next_node, next_node)

    if trivia_callback is None:
        return base_cost

    multiplier = trivia_callback()
    adjusted = base_cost * multiplier
    status = "CORRECT -- cost halved" if multiplier < 1.0 else "INCORRECT -- cost doubled"
    print(f"[A* Trivia] {status} | base={base_cost:.6f} adjusted={adjusted:.6f}")
    return adjusted
    
def compare_paths(graph, start, goal, potential_map, energy_assets, distance_matrix):
    """ Compare sustainable A* vs shortest-distance UCS. Used in Monte Carlo. """
    print("\n" + "=" * 60)
    print("  PATH STRATEGY COMPARISON")
    print("=" * 60)

    print("\n[Strategy 1] Sustainable A*")
    s_path, s_cost = find_path(graph, start, goal,
                               potential_map, energy_assets, distance_matrix)

    print("\n[Strategy 2] Shortest distance (UCS, no sustainability.)")
    problem_plain = CampusSearchProblem(graph, start, goal, {}, {}, distance_matrix)
    goal_node = ucs(problem_plain)
    d_path = [n.state for n in goal_node.path()] if goal_node else []
    d_cost = goal_node.path_cost if goal_node else math.inf
    if d_path:
        print(f"[UCS] Path : {' -> '.join(d_path)}")
        print(f"[UCS] Cost : {d_cost:.6f}")

    print("\n" + "-" * 60)
    print(f"  Sustainable : {s_cost:.6f} ({len(s_path)} hops)")
    print(f"  Shortest    : {d_cost:.6f} ({len(d_path)} hops)")
    print("  => Paths DIFFER" if s_path != d_path else " => Same route.")
    print("=" * 60 + "\n")

    return {
        "sustainable": {"path": s_path, "cost": s_cost},
        "shortest":    {"path": d_path, "cost": d_cost},
    }


# ============================================
# Internal: breakdown table
# ============================================

def _print_breakdown(goal_node, problem):
    nodes = goal_node.path()
    print("\n Step-by-step breakdown:")
    print(f" {'From':<22} {'To':<22} {'Dist':>9} {'Penalty':>8} {'Bonus':>7} {'Net':>9}")
    print(" " + "-" * 80)
    for i in range(len(nodes) - 1):
        u, v = nodes[i].state, nodes[i+1].state
        if problem.graph.has_edge(u, v) and problem.graph[u][v].get("weight"):
            dist = float(problem.graph[u][v]["weight"])
        elif problem.distance_matrix is not None:
            try:
                dist = float(problem.distance_matrix.loc[u, v])
            except Exception:
                dist = 0.001
        else:
            dist = 0.001
        pen   = problem._penalty(v)
        bonus = problem._bonus(v)
        net   = max(dist + pen - bonus, 1e-6)
        print(f"  {u:<22} {v:<22} { dist:>9.6f} {pen:>8.1f} {bonus:>7.1f} {net:>9.6f}")
    print()