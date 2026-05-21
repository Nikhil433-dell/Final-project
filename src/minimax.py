"""
minimax.py - Building Battles with Minimax AI
==============================================
Implements alpha-beta pruning minimax for turn-based battles
between the player and AI over building sustainability.
"""

import random
from typing import Dict, Any, Tuple


class GameState:
    """Represents a single state in the building battle game."""

    def __init__(
        self,
        sustain_score: int,
        waste_score: int,
        player_turns_left: int,
        ai_turns_left: int,
        building_importance: int,
        energy_impact: int,
    ):
        self.sustain_score = sustain_score
        self.waste_score = waste_score
        self.player_turns_left = player_turns_left
        self.ai_turns_left = ai_turns_left
        self.building_importance = building_importance
        self.energy_impact = energy_impact

    def copy(self):
        """Return a copy of this state."""
        return GameState(
            sustain_score=self.sustain_score,
            waste_score=self.waste_score,
            player_turns_left=self.player_turns_left,
            ai_turns_left=self.ai_turns_left,
            building_importance=self.building_importance,
            energy_impact=self.energy_impact,
        )

    def is_terminal(self) -> bool:
        """Check if no more moves are available."""
        return self.player_turns_left == 0 and self.ai_turns_left == 0


def get_player_actions() -> list:
    """Return available actions for the player (maximizing agent)."""
    return [
        {"name": "solar_panel", "sustain_delta": 2, "waste_delta": 0},
        {"name": "compost", "sustain_delta": 1, "waste_delta": -1},
        {"name": "recruit_students", "sustain_delta": 1, "waste_delta": 0},
    ]


def get_ai_actions() -> list:
    """Return available actions for the AI (minimizing agent)."""
    return [
        {"name": "litter_campaign", "sustain_delta": -2, "waste_delta": 2},
        {"name": "energy_demand", "sustain_delta": -2, "waste_delta": 1},
        {"name": "block_recycling", "sustain_delta": -3, "waste_delta": 0},
    ]


def apply_action(
    state: GameState, action: Dict[str, Any], trivia_callback, is_player: bool
) -> GameState:
    """
    Apply an action to the state, incorporating trivia results.
    Returns a new GameState with modified scores.
    """
    new_state = state.copy()

    # Call trivia before applying action
    trivia_result = trivia_callback(action["name"], interactive=False)

    # Apply base action effects
    sustain_delta = action["sustain_delta"]
    waste_delta = action["waste_delta"]

    # Modify based on trivia result
    if trivia_result["success"]:
        # Bonus on success
        sustain_delta = int(sustain_delta * trivia_result["cost_modifier"])
    else:
        # Penalty on failure: action costs extra or is less effective
        sustain_delta = int(sustain_delta / trivia_result["cost_modifier"])
        waste_delta = int(waste_delta * trivia_result["cost_modifier"])

    # Apply the modified deltas
    new_state.sustain_score += sustain_delta
    new_state.waste_score += waste_delta

    # Clamp scores to valid ranges
    new_state.sustain_score = max(0, new_state.sustain_score)
    new_state.waste_score = max(0, new_state.waste_score)

    # Decrement turn counter
    if is_player:
        new_state.player_turns_left -= 1
    else:
        new_state.ai_turns_left -= 1

    return new_state


def evaluate(state: GameState) -> float:
    """
    Simple evaluation function: net benefit to player.
    Higher sustain is good, higher waste is bad.
    """
    value = state.sustain_score - state.waste_score
    return float(value)


def minimax(
    state: GameState,
    depth: int,
    alpha: float,
    beta: float,
    is_maximizing: bool,
    trivia_callback,
) -> Tuple[float, list, GameState]:
    """
    Minimax with alpha-beta pruning.
    Returns: (evaluation_score, best_action_sequence, final_state_after_best_moves)
    """
    # Terminal node or max depth reached
    if depth == 0 or state.is_terminal():
        return evaluate(state), [], state

    if is_maximizing:
        # Player's turn (maximizing)
        if state.player_turns_left == 0:
            # No moves for player, switch to AI
            return minimax(state, depth, alpha, beta, False, trivia_callback)

        max_eval = float("-inf")
        best_moves = []
        best_state = state.copy()

        for action in get_player_actions():
            next_state = apply_action(state, action, trivia_callback, is_player=True)
            eval_score, moves, final_state = minimax(
                next_state, depth - 1, alpha, beta, False, trivia_callback
            )

            if eval_score > max_eval:
                max_eval = eval_score
                best_moves = [action] + moves
                best_state = final_state

            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break  # Beta cutoff

        return max_eval, best_moves, best_state

    else:
        # AI's turn (minimizing)
        if state.ai_turns_left == 0:
            # No moves for AI, switch to player
            return minimax(state, depth, alpha, beta, True, trivia_callback)

        min_eval = float("inf")
        best_moves = []
        best_state = state.copy()

        for action in get_ai_actions():
            next_state = apply_action(state, action, trivia_callback, is_player=False)
            eval_score, moves, final_state = minimax(
                next_state, depth - 1, alpha, beta, True, trivia_callback
            )

            if eval_score < min_eval:
                min_eval = eval_score
                best_moves = [action] + moves
                best_state = final_state

            beta = min(beta, eval_score)
            if beta <= alpha:
                break  # Alpha cutoff

        return min_eval, best_moves, best_state


def run_battle(building, potential, waste_start, importance, impact, trivia_callback):
    """
    Run a building battle using minimax with alpha-beta pruning.
    Player always goes first.

    Args:
        building: Building name (for reference)
        potential: Potential score of the building
        waste_start: Initial waste level (0-5)
        importance: Building importance factor
        impact: Energy impact factor
        trivia_callback: Function to call for trivia questions

    Returns:
        Dictionary with winner, final sustain/waste scores, and evaluation.
    """
    # Initialize game state
    initial_sustain = potential * 8  # Player starts with moderate advantage
    initial_waste = waste_start + 1  # Start with some waste

    state = GameState(
        sustain_score=initial_sustain,
        waste_score=initial_waste,
        player_turns_left=2,
        ai_turns_left=2,
        building_importance=importance,
        energy_impact=impact,
    )

    # Run minimax - randomly choose who goes first for variance
    player_first = random.choice([True, False])
    
    alpha = float("-inf")
    beta = float("inf")
    best_eval, best_moves, final_state = minimax(
        state, depth=4, alpha=alpha, beta=beta, is_maximizing=player_first, trivia_callback=trivia_callback
    )
    
    # If AI went first, negate evaluation for consistency with "player value" perspective
    if not player_first:
        best_eval = -best_eval

    # Use final state directly from minimax
    winner = "player" if best_eval > 0 else "ai"

    return {
        "winner": winner,
        "sustain": final_state.sustain_score,
        "waste": final_state.waste_score,
        "building": building,
        "evaluation": best_eval,
    }
