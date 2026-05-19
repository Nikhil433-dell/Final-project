"""
Constraint Satisfaction Problem (CSP) Module for UST Eco Clash.

This module is responsible for analyzing the campus map (buildings and edges)
along with available energy assets to assign a "sustainability potential"
score to each building. It uses a reconciliation lookup table
(data/ust-clear_building_names.csv) to normalize the different naming
conventions used across the project's CSV files into canonical full names,
then filters to only the 16 selected game-node buildings.
"""

import csv
import os
import pandas as pd
import constraint  # from python-constraint package



def _load_reconciliation_lookup(csv_path="data/ust_clear_building_names.csv"):
    """Load the short-name -> full-name reconciliation table from CSV.

    Returns a dict mapping each Short Name to its Full Name.  The file is
    read as UTF-8.  Any stray Windows-1252 right-single-quote characters
    (\\x92) are replaced with a standard apostrophe so names match the
    canonical forms in ust_selected_game_nodes.csv.
    """
    lookup = {}
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            short = row["Short Name"].strip()
            full = row["Full Name"].strip().replace("\x92", "'")
            lookup[short] = full
    return lookup


# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------

def _normalize_to_formal_name(identifier, reconciliation, game_buildings_set):
    """Resolve an identifier to a canonical game-building name, or None.

    Strategy (in order):
      1. Look up *identifier* in the reconciliation dict (short -> full).
         If the reconciled full name is one of the 16 game buildings,
         return it; otherwise return None (valid name but not a game node).
      2. If *identifier* is already an exact match for a game building,
         return it directly.
      3. Otherwise return None.

    Args:
        identifier:          A string from any data file.
        reconciliation:      dict  {short_name: full_name}  from the CSV.
        game_buildings_set:  set of the 16 canonical game-building names.

    Returns:
        The matching game-building name (str), or None.
    """
    if not identifier or not isinstance(identifier, str):
        return None

    identifier = identifier.strip()

    # # 1. Reconciliation lookup
    # if identifier in reconciliation:
    #     full = reconciliation[identifier]
    #     return full if full in game_buildings_set else None

    # 1. If already a game building short name, return it directly
    if identifier in game_buildings_set:
        return identifier

    # # 2. Already a game-building formal name
    # if identifier in game_buildings_set:
    #     return identifier

    # 2. Reconciliation lookup - check if short name maps to this full name
    for short, full in reconciliation.items():
        if full == identifier and short in game_buildings_set:
            return short
    return None


# ---------------------------------------------------------------------------
# Fallback ladder
# ---------------------------------------------------------------------------

def _solve_with_fallback(problem_builder, game_names, default_budget,
                         min_high_buildings):
    """Try progressively relaxed constraint configurations until one solves.

    Ladder (in order):
      Attempt 1: All constraints (BUDGET=default, MIN_HIGH=3)
      Attempt 2: Drop min-high   (BUDGET=default)
      Attempt 3: Drop min-high,  BUDGET=38
      Attempt 4: Drop min-high,  BUDGET=44
      Attempt 5: Final fallback  -> {building: 1 for all}

    Args:
        problem_builder:    callable(drop_min_high, budget_override) that
                            returns (Problem, constraint_count, eff_budget).
        game_names:         list of the 16 building name strings.
        default_budget:     the original BUDGET constant.
        min_high_buildings: the original MIN_HIGH_BUILDINGS constant.

    Returns:
        (solution_dict, budget_used)  where budget_used is the effective
        budget that produced the solution (or default_budget for the
        final all-ones fallback).
    """

    attempts = [
        # (label, drop_min_high, budget_override)
        ("Attempt 1: all constraints",          False, None),
        ("Attempt 2: drop min-high",            True,  None),
        ("Attempt 3: drop min-high, BUDGET=38", True,  38),
        ("Attempt 4: drop min-high, BUDGET=44", True,  44),
    ]

    for label, drop_mh, budget_ovr in attempts:
        prob, cc, eff_budget = problem_builder(
            drop_min_high=drop_mh, budget_override=budget_ovr
        )
        desc_parts = [f"budget={eff_budget}"]
        if not drop_mh:
            desc_parts.append(f"min_high={min_high_buildings}")
        desc_parts.append(f"{cc} constraints")
        print(f"{label}  ({', '.join(desc_parts)})")

        sol = prob.getSolution()

        if sol is not None:
            print("  -> Solution found: YES")
            print()
            return sol, eff_budget

        print("  -> Solution found: NO")

        # Print fallback notice before next attempt
        if label == attempts[0][0]:
            print("[FALLBACK] Original constraints unsolvable, "
                  "dropping min-high requirement.")
        elif budget_ovr is None:
            print("[FALLBACK] Still unsolvable, raising budget to 38.")
        elif budget_ovr == 38:
            print("[FALLBACK] Still unsolvable, raising budget to 44.")

    # Attempt 5: final fallback
    print()
    print("[FALLBACK] All constraint configurations failed.")
    print("[FALLBACK] Returning uniform potential = 1 for all buildings.")
    print()
    fallback = {name: 1 for name in game_names}
    return fallback, default_budget


# ---------------------------------------------------------------------------
# Solution report
# ---------------------------------------------------------------------------

def _print_solution_report(solution, budget_used, default_budget,
                           min_high_buildings, energy_buildings,
                           normalized_edges, buildings_with_energy,
                           game_names):
    """Print a detailed verification report for a CSP solution."""

    # Check for the all-ones fallback case
    is_fallback = all(v == 1 for v in solution.values())
    if is_fallback and len(solution) == len(game_names):
        print("--- SOLUTION (uniform fallback) ---")
        print(f"  All {len(game_names)} buildings set to potential 1.")
        print(f"  Budget used: {budget_used}")
        print()
        return

    count_1 = sum(1 for v in solution.values() if v == 1)
    count_2 = sum(1 for v in solution.values() if v == 2)
    count_3 = sum(1 for v in solution.values() if v == 3)
    total_sum = sum(solution.values())

    energy_at_2_plus = sum(
        1 for b in energy_buildings if solution.get(b, 0) >= 2
    )

    adj_both_3 = 0
    for src, tgt, _dist in normalized_edges:
        if solution.get(src) == 3 and solution.get(tgt) == 3:
            adj_both_3 += 1

    print("--- DISTRIBUTION ---")
    print(f"  Potential 1: {count_1} buildings")
    print(f"  Potential 2: {count_2} buildings")
    print(f"  Potential 3: {count_3} buildings")
    print()
    print("--- VERIFICATION ---")
    print(f"  Budget used by solver:       {budget_used}")
    print(f"  Sum of potentials:           {total_sum}  "
          f"(<= {budget_used}? "
          f"{'YES' if total_sum <= budget_used else 'NO'})")
    print(f"  Energy buildings at >= 2:    {energy_at_2_plus} / "
          f"{len(energy_buildings)}  "
          f"({'OK' if energy_at_2_plus == len(energy_buildings) else 'FAIL'})")
    print(f"  Adjacent pairs both at 3:    {adj_both_3}  "
          f"({'OK' if adj_both_3 == 0 else 'FAIL'})")
    print(f"  Buildings at potential 3:     {count_3}  "
          f"(>= {min_high_buildings}? "
          f"{'YES' if count_3 >= min_high_buildings else 'NO'})")
    print()

    # Full assignment sorted by potential descending, then name
    print("--- FULL ASSIGNMENT (sorted by potential desc) ---")
    for name, pot in sorted(solution.items(), key=lambda x: (-x[1], x[0])):
        energy_tag = " [energy]" if name in buildings_with_energy else ""
        print(f"  {name:<45} -> {pot}{energy_tag}")
    print()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def assign_potential(buildings, edges, energy_assets):
    """Assign sustainability potential scores to buildings using a CSP solver.

    Uses the python-constraint library to find a valid assignment of
    potential values (1, 2, or 3) to each of the 16 game buildings,
    subject to four constraints:

      1. Budget:           sum of all potentials <= BUDGET
      2. Energy-importance: buildings with energy assets must have potential >= 2
      3. Adjacency:        no two adjacent buildings may both have potential 3
      4. Min-high:         at least MIN_HIGH_BUILDINGS must have potential 3

    If the full constraint set is unsolvable, a fallback ladder progressively
    relaxes constraints until a valid assignment is found.

    Args:
        buildings: list of (building_name, code) tuples from the nodes CSV.
        edges:     list of (Source, Target, Distance) tuples from edges CSV.
        energy_assets: list of dicts (one per row) from energy assets CSV.

    Returns:
        dict mapping each formal building name to an integer potential
        (1, 2, or 3).  Always returns a dict (never None) thanks to the
        fallback ladder.
    """

    # BUDGET = 34 was chosen because with 16 buildings and domain [1,2,3]:
    #   - minimum possible sum = 16 (all at 1)
    #   - maximum possible sum = 48 (all at 3)
    # 34 leaves room for ~3 high-potential buildings (at 3) and ~8 medium
    # (at 2) without being trivially easy to satisfy.
    BUDGET = 34
    MIN_HIGH_BUILDINGS = 3

    # --- Derive the set of 16 game-building names ---
    game_names = []
    for item in buildings:
        if isinstance(item, (tuple, list)) and len(item) >= 2:
            game_names.append(item[0])
        else:
            game_names.append(item)
    game_buildings_set = set(game_names)

    # --- Load reconciliation table ---
    reconciliation = _load_reconciliation_lookup()

    print("=" * 60)
    print("  CSP NORMALIZATION REPORT")
    print("=" * 60)

    # ------------------------------------------------------------------
    # Normalize edges
    # ------------------------------------------------------------------
    print(f"\n--- EDGE NORMALIZATION ({len(edges)} raw edges) ---\n")
    normalized_edges = []
    dropped_edges = []

    for edge in edges:
        src, tgt = edge[0], edge[1]
        dist = edge[2] if len(edge) > 2 else None

        src_formal = _normalize_to_formal_name(src, reconciliation, game_buildings_set)
        tgt_formal = _normalize_to_formal_name(tgt, reconciliation, game_buildings_set)

        if src_formal and tgt_formal:
            normalized_edges.append((src_formal, tgt_formal, dist))
        else:
            dropped_edges.append((src, tgt, src_formal, tgt_formal))

    print(f"Edges surviving filter: {len(normalized_edges)} / {len(edges)}")
    print()
    for src, tgt, dist in normalized_edges:
        print(f"  {src:<45} <-> {tgt}")
    print()
    if dropped_edges:
        print(f"Edges DROPPED ({len(dropped_edges)}):")
        for src, tgt, src_f, tgt_f in dropped_edges:
            src_status = src_f if src_f else f"'{src}' -> NO MATCH"
            tgt_status = tgt_f if tgt_f else f"'{tgt}' -> NO MATCH"
            print(f"  {src_status:<45} | {tgt_status}")
        print()

    # ------------------------------------------------------------------
    # Normalize energy assets
    # ------------------------------------------------------------------
    print(f"--- ENERGY ASSET NORMALIZATION ({len(energy_assets)} raw records) ---\n")
    matched_assets = []
    unmatched_assets = []

    for asset in energy_assets:
        loc = asset.get("location_name", "")
        formal = _normalize_to_formal_name(loc, reconciliation, game_buildings_set)
        if formal:
            matched_assets.append((loc, formal,
                                   asset.get("asset_type", ""),
                                   asset.get("designation_or_feature", "")))
        else:
            unmatched_assets.append((loc,
                                    asset.get("asset_type", ""),
                                    asset.get("designation_or_feature", "")))

    print(f"Matched to a game building: {len(matched_assets)} / {len(energy_assets)}")
    for loc, formal, atype, feat in matched_assets:
        tag = "" if loc == formal else f"  (from '{loc}')"
        print(f"  {formal:<45} [{atype}] {feat}{tag}")
    print()

    if unmatched_assets:
        print(f"NOT matched to any game building ({len(unmatched_assets)}):")
        for loc, atype, feat in unmatched_assets:
            print(f"  '{loc}' [{atype}] {feat}")
        print()

    # ------------------------------------------------------------------
    # Coverage report
    # ------------------------------------------------------------------
    buildings_with_energy = {m[1] for m in matched_assets}
    buildings_without_energy = game_buildings_set - buildings_with_energy

    print("--- COVERAGE ---\n")
    print(f"Buildings WITH energy data:    {len(buildings_with_energy)}")
    for b in sorted(buildings_with_energy):
        print(f"  + {b}")
    print(f"\nBuildings WITHOUT energy data: {len(buildings_without_energy)}")
    for b in sorted(buildings_without_energy):
        print(f"  - {b}")

    print()
    print("=" * 60)

    # ==================================================================
    # CSP SOLVER (with fallback ladder)
    # ==================================================================
    print()
    print("=" * 60)
    print("  CSP SOLVER")
    print("=" * 60)
    print()

    energy_buildings = sorted(buildings_with_energy)

    # ---- problem_builder closure ------------------------------------
    def problem_builder(drop_min_high=False, budget_override=None):
        """Build a fresh constraint.Problem with the given settings.

        Args:
            drop_min_high:   If True, omit constraint (d) min-high.
            budget_override: If set, use this value instead of BUDGET.

        Returns:
            (problem, constraint_count, effective_budget)
        """
        effective_budget = budget_override if budget_override is not None else BUDGET

        prob = constraint.Problem()

        # Variables: one per game building, domain [1, 2, 3]
        for name in game_names:
            prob.addVariable(name, [1, 2, 3])

        cc = 0

        # Constraint (a): Budget -- sum <= effective_budget
        prob.addConstraint(
            constraint.MaxSumConstraint(effective_budget),
            game_names
        )
        cc += 1

        # Constraint (b): Energy-importance -- each energy building >= 2
        for bldg in energy_buildings:
            prob.addConstraint(lambda p: p >= 2, [bldg])
            cc += 1

        # Constraint (c): Adjacency -- no adjacent pair both at 3
        for src, tgt, _dist in normalized_edges:
            prob.addConstraint(
                lambda a, b: not (a == 3 and b == 3), [src, tgt]
            )
            cc += 1

        # Constraint (d): Min-high (optional)
        if not drop_min_high:
            prob.addConstraint(
                lambda *vals: sum(1 for v in vals if v == 3) >= MIN_HIGH_BUILDINGS,
                game_names
            )
            cc += 1

        return prob, cc, effective_budget

    # ---- Solve with fallback ladder ---------------------------------
    solution, budget_used = _solve_with_fallback(
        problem_builder, game_names, BUDGET, MIN_HIGH_BUILDINGS
    )

    # ---- Print solution report --------------------------------------
    _print_solution_report(
        solution, budget_used, BUDGET, MIN_HIGH_BUILDINGS,
        energy_buildings, normalized_edges, buildings_with_energy, game_names
    )

    return solution
