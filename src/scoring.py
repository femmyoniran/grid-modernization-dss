"""
Grid Modernization DSS — Multi-Criteria Scoring Engine
Handles weight normalization, composite scoring, sensitivity analysis,
and comparative analytics.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from config import CRITERIA, SCORE_MAX, SCORE_MIN
from src.models import Project


def normalize_weights(weights: Dict[str, float]) -> Dict[str, float]:
    """Normalize weights so they sum to 1.0."""
    total = sum(weights.values())
    if total == 0:
        n = len(weights)
        return {k: 1.0 / n for k in weights}
    return {k: v / total for k, v in weights.items()}


def compute_weighted_scores(
    projects: List[Project],
    weights: Optional[Dict[str, float]] = None,
) -> pd.DataFrame:
    """
    Compute weighted composite scores for all projects.
    Returns a DataFrame sorted by weighted_score descending.
    """
    w = normalize_weights(weights or {k: v["weight"] for k, v in CRITERIA.items()})
    rows = []
    for p in projects:
        row = {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "capital_cost": p.capital_cost,
            "annual_om_cost": p.annual_om_cost,
        }
        for key in CRITERIA:
            row[f"score_{key}"] = p.scores.get(key, 0)
        row["weighted_score"] = sum(
            p.scores.get(k, 0) * w.get(k, 0) for k in CRITERIA
        )
        row["score_per_dollar"] = (
            row["weighted_score"] / p.capital_cost if p.capital_cost > 0 else 0
        )
        rows.append(row)

    df = pd.DataFrame(rows)
    df = df.sort_values("weighted_score", ascending=False).reset_index(drop=True)
    df["rank"] = df.index + 1
    return df


def sensitivity_analysis(
    projects: List[Project],
    base_weights: Optional[Dict[str, float]] = None,
    criterion: str = "reliability",
    steps: int = 11,
) -> pd.DataFrame:
    """
    Vary one criterion's weight from 0 to 1 while proportionally adjusting others.
    Returns a DataFrame of (weight_value, project_name, weighted_score).
    """
    base = base_weights or {k: v["weight"] for k, v in CRITERIA.items()}
    base = normalize_weights(base)
    results = []

    for w_val in np.linspace(0, 1, steps):
        # Distribute remaining weight proportionally among other criteria
        remaining = 1.0 - w_val
        other_total = sum(v for k, v in base.items() if k != criterion)
        adjusted = {}
        for k, v in base.items():
            if k == criterion:
                adjusted[k] = w_val
            else:
                adjusted[k] = (v / other_total * remaining) if other_total > 0 else 0

        for p in projects:
            ws = sum(p.scores.get(k, 0) * adjusted.get(k, 0) for k in CRITERIA)
            results.append({
                "weight_value": round(w_val, 2),
                "project": p.name,
                "weighted_score": round(ws, 3),
            })

    return pd.DataFrame(results)


def category_summary(
    projects: List[Project],
    weights: Optional[Dict[str, float]] = None,
) -> pd.DataFrame:
    """Aggregate scoring statistics by project category."""
    df = compute_weighted_scores(projects, weights)
    summary = (
        df.groupby("category")
        .agg(
            project_count=("name", "count"),
            avg_score=("weighted_score", "mean"),
            total_capital=("capital_cost", "sum"),
            total_om=("annual_om_cost", "sum"),
            avg_score_per_dollar=("score_per_dollar", "mean"),
        )
        .round(2)
        .sort_values("avg_score", ascending=False)
        .reset_index()
    )
    return summary


def criteria_correlation(projects: List[Project]) -> pd.DataFrame:
    """Return the correlation matrix among all criteria scores."""
    data = {
        CRITERIA[k]["label"]: [p.scores.get(k, 0) for p in projects]
        for k in CRITERIA
    }
    df = pd.DataFrame(data)
    return df.corr().round(3)


def rank_projects(
    projects: List[Project],
    weights: Optional[Dict[str, float]] = None,
) -> List[Tuple[int, Project, float]]:
    """Return projects ranked by weighted score: [(rank, project, score), ...]."""
    w = normalize_weights(weights or {k: v["weight"] for k, v in CRITERIA.items()})
    scored = [(p, p.weighted_score(w)) for p in projects]
    scored.sort(key=lambda x: x[1], reverse=True)
    return [(i + 1, p, s) for i, (p, s) in enumerate(scored)]
