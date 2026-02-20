"""
Grid Modernization DSS — Data Models
Dataclass-based models for projects, criteria scores, and portfolios.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional

import pandas as pd

from config import CRITERIA, SCORE_MIN, SCORE_MAX


# ── Project ─────────────────────────────────────────────────────────────────

@dataclass
class Project:
    """A single grid modernization investment project."""

    name: str
    category: str
    description: str
    capital_cost: float          # $ millions
    annual_om_cost: float        # $ millions/year
    expected_lifetime: int       # years
    timeline: str                # implementation timeline bucket
    risk_level: str              # Low / Medium / High
    location: str = ""
    scores: Dict[str, float] = field(default_factory=dict)
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    created_date: str = field(default_factory=lambda: date.today().isoformat())

    # ── helpers ──────────────────────────────────────────────────────────

    def validate_scores(self) -> bool:
        """Return True if all criteria have valid scores."""
        for key in CRITERIA:
            score = self.scores.get(key)
            if score is None or not (SCORE_MIN <= score <= SCORE_MAX):
                return False
        return True

    def weighted_score(self, weights: Optional[Dict[str, float]] = None) -> float:
        """Calculate the weighted composite score."""
        w = weights or {k: v["weight"] for k, v in CRITERIA.items()}
        total_weight = sum(w.values())
        if total_weight == 0:
            return 0.0
        return sum(self.scores.get(k, 0) * w.get(k, 0) for k in CRITERIA) / total_weight

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "capital_cost": self.capital_cost,
            "annual_om_cost": self.annual_om_cost,
            "expected_lifetime": self.expected_lifetime,
            "timeline": self.timeline,
            "risk_level": self.risk_level,
            "location": self.location,
            "created_date": self.created_date,
            **{f"score_{k}": self.scores.get(k, 0) for k in CRITERIA},
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Project":
        scores = {}
        for k in CRITERIA:
            col = f"score_{k}"
            if col in d:
                scores[k] = float(d[col])
        return cls(
            name=d["name"],
            category=d["category"],
            description=d.get("description", ""),
            capital_cost=float(d["capital_cost"]),
            annual_om_cost=float(d["annual_om_cost"]),
            expected_lifetime=int(d.get("expected_lifetime", 20)),
            timeline=d.get("timeline", "12-24 months"),
            risk_level=d.get("risk_level", "Medium"),
            location=d.get("location", ""),
            scores=scores,
            id=d.get("id", uuid.uuid4().hex[:8]),
            created_date=d.get("created_date", date.today().isoformat()),
        )


# ── Portfolio ───────────────────────────────────────────────────────────────

@dataclass
class Portfolio:
    """A ranked collection of projects under budget constraints."""

    name: str
    projects: List[Project] = field(default_factory=list)
    capital_budget: float = 0.0
    om_budget: float = 0.0

    @property
    def total_capital(self) -> float:
        return sum(p.capital_cost for p in self.projects)

    @property
    def total_om(self) -> float:
        return sum(p.annual_om_cost for p in self.projects)

    @property
    def capital_utilization(self) -> float:
        if self.capital_budget <= 0:
            return 0.0
        return self.total_capital / self.capital_budget * 100

    @property
    def om_utilization(self) -> float:
        if self.om_budget <= 0:
            return 0.0
        return self.total_om / self.om_budget * 100

    def avg_weighted_score(self, weights: Optional[Dict[str, float]] = None) -> float:
        if not self.projects:
            return 0.0
        return sum(p.weighted_score(weights) for p in self.projects) / len(self.projects)

    def to_dataframe(self, weights: Optional[Dict[str, float]] = None) -> pd.DataFrame:
        rows = []
        for rank, p in enumerate(self.projects, 1):
            row = p.to_dict()
            row["rank"] = rank
            row["weighted_score"] = round(p.weighted_score(weights), 2)
            rows.append(row)
        return pd.DataFrame(rows)
