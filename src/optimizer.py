"""
Grid Modernization DSS — Portfolio Optimizer
Budget-constrained project selection using a knapsack-style dynamic approach
and a greedy heuristic for fast approximation.
"""

from __future__ import annotations

from typing import Dict, List, Optional

import numpy as np

from config import CRITERIA, DEFAULT_CAPITAL_BUDGET, DEFAULT_OM_BUDGET
from src.models import Portfolio, Project
from src.scoring import normalize_weights


# ── Greedy heuristic (score-per-dollar) ─────────────────────────────────────

def greedy_optimize(
    projects: List[Project],
    capital_budget: float = DEFAULT_CAPITAL_BUDGET,
    om_budget: float = DEFAULT_OM_BUDGET,
    weights: Optional[Dict[str, float]] = None,
    mandatory_ids: Optional[List[str]] = None,
    excluded_ids: Optional[List[str]] = None,
) -> Portfolio:
    """
    Greedy knapsack: sort by score/cost, then pack projects that fit.
    Mandatory projects are included first; excluded projects are skipped.
    """
    w = normalize_weights(weights or {k: v["weight"] for k, v in CRITERIA.items()})
    mandatory_ids = set(mandatory_ids or [])
    excluded_ids = set(excluded_ids or [])

    # Separate mandatory from optional
    mandatory = [p for p in projects if p.id in mandatory_ids]
    optional = [
        p for p in projects
        if p.id not in mandatory_ids and p.id not in excluded_ids
    ]

    selected: List[Project] = []
    remaining_cap = capital_budget
    remaining_om = om_budget

    # Include mandatory first
    for p in mandatory:
        if p.capital_cost <= remaining_cap and p.annual_om_cost <= remaining_om:
            selected.append(p)
            remaining_cap -= p.capital_cost
            remaining_om -= p.annual_om_cost

    # Score and sort optional projects by value density
    scored = []
    for p in optional:
        ws = sum(p.scores.get(k, 0) * w.get(k, 0) for k in CRITERIA)
        density = ws / p.capital_cost if p.capital_cost > 0 else 0
        scored.append((density, ws, p))
    scored.sort(key=lambda x: x[0], reverse=True)

    for density, ws, p in scored:
        if p.capital_cost <= remaining_cap and p.annual_om_cost <= remaining_om:
            selected.append(p)
            remaining_cap -= p.capital_cost
            remaining_om -= p.annual_om_cost

    # Sort selected by weighted score descending for ranking
    selected.sort(
        key=lambda p: sum(p.scores.get(k, 0) * w.get(k, 0) for k in CRITERIA),
        reverse=True,
    )

    return Portfolio(
        name="Optimized Portfolio (Greedy)",
        projects=selected,
        capital_budget=capital_budget,
        om_budget=om_budget,
    )


# ── 0/1 Knapsack DP (two-constraint) ───────────────────────────────────────

def knapsack_optimize(
    projects: List[Project],
    capital_budget: float = DEFAULT_CAPITAL_BUDGET,
    om_budget: float = DEFAULT_OM_BUDGET,
    weights: Optional[Dict[str, float]] = None,
    granularity: float = 1.0,
    mandatory_ids: Optional[List[str]] = None,
    excluded_ids: Optional[List[str]] = None,
) -> Portfolio:
    """
    Two-dimensional 0/1 knapsack via dynamic programming.
    `granularity` controls discretization (e.g., 1.0 = $1M increments).
    Falls back to greedy if the DP table would be too large (>50M cells).
    """
    w = normalize_weights(weights or {k: v["weight"] for k, v in CRITERIA.items()})
    mandatory_ids = set(mandatory_ids or [])
    excluded_ids = set(excluded_ids or [])

    mandatory = [p for p in projects if p.id in mandatory_ids]
    optional = [
        p for p in projects
        if p.id not in mandatory_ids and p.id not in excluded_ids
    ]

    # Consume mandatory budget
    remaining_cap = capital_budget
    remaining_om = om_budget
    forced: List[Project] = []
    for p in mandatory:
        if p.capital_cost <= remaining_cap and p.annual_om_cost <= remaining_om:
            forced.append(p)
            remaining_cap -= p.capital_cost
            remaining_om -= p.annual_om_cost

    n = len(optional)
    cap_slots = int(remaining_cap / granularity) + 1
    om_slots = int(remaining_om / granularity) + 1

    # Guard against memory blow-up
    if n * cap_slots * om_slots > 50_000_000:
        return greedy_optimize(
            projects, capital_budget, om_budget, weights, list(mandatory_ids), list(excluded_ids)
        )

    # Values (weighted scores)
    values = []
    cap_costs = []
    om_costs = []
    for p in optional:
        values.append(sum(p.scores.get(k, 0) * w.get(k, 0) for k in CRITERIA))
        cap_costs.append(int(p.capital_cost / granularity))
        om_costs.append(int(p.annual_om_cost / granularity))

    # DP table
    dp = np.zeros((cap_slots, om_slots), dtype=np.float64)
    keep = np.zeros((n, cap_slots, om_slots), dtype=np.bool_)

    for i in range(n):
        # Iterate backwards to avoid reuse
        for c in range(cap_slots - 1, cap_costs[i] - 1, -1):
            for o in range(om_slots - 1, om_costs[i] - 1, -1):
                new_val = dp[c - cap_costs[i]][o - om_costs[i]] + values[i]
                if new_val > dp[c][o]:
                    dp[c][o] = new_val
                    keep[i][c][o] = True

    # Trace back
    selected_optional: List[Project] = []
    c, o = cap_slots - 1, om_slots - 1
    for i in range(n - 1, -1, -1):
        if keep[i][c][o]:
            selected_optional.append(optional[i])
            c -= cap_costs[i]
            o -= om_costs[i]

    all_selected = forced + selected_optional
    all_selected.sort(
        key=lambda p: sum(p.scores.get(k, 0) * w.get(k, 0) for k in CRITERIA),
        reverse=True,
    )

    return Portfolio(
        name="Optimized Portfolio (Knapsack DP)",
        projects=all_selected,
        capital_budget=capital_budget,
        om_budget=om_budget,
    )


# ── Public convenience function ─────────────────────────────────────────────

def optimize_portfolio(
    projects: List[Project],
    capital_budget: float = DEFAULT_CAPITAL_BUDGET,
    om_budget: float = DEFAULT_OM_BUDGET,
    weights: Optional[Dict[str, float]] = None,
    method: str = "knapsack",
    mandatory_ids: Optional[List[str]] = None,
    excluded_ids: Optional[List[str]] = None,
) -> Portfolio:
    """
    Main entry point for portfolio optimization.
    method: 'knapsack' | 'greedy'
    """
    if method == "greedy":
        return greedy_optimize(
            projects=projects,
            capital_budget=capital_budget,
            om_budget=om_budget,
            weights=weights,
            mandatory_ids=mandatory_ids,
            excluded_ids=excluded_ids,
        )
    return knapsack_optimize(
        projects=projects,
        capital_budget=capital_budget,
        om_budget=om_budget,
        weights=weights,
        mandatory_ids=mandatory_ids,
        excluded_ids=excluded_ids,
    )
