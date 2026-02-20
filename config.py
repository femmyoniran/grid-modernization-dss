"""
Grid Modernization DSS — Application Configuration
"""

# ── Scoring Criteria & Default Weights ──────────────────────────────────────
CRITERIA = {
    "reliability": {
        "label": "Reliability",
        "description": "Reduction in SAIDI/SAIFI, outage frequency & duration improvements",
        "weight": 0.20,
    },
    "resilience": {
        "label": "Resilience",
        "description": "Ability to withstand and recover from extreme weather, cyber, and physical threats",
        "weight": 0.15,
    },
    "decarbonization": {
        "label": "Decarbonization",
        "description": "CO₂ reduction potential, renewable energy integration capacity",
        "weight": 0.20,
    },
    "equity": {
        "label": "Equity (Justice40)",
        "description": "Benefits directed to disadvantaged communities per Justice40 initiative",
        "weight": 0.15,
    },
    "cost_effectiveness": {
        "label": "Cost-Effectiveness",
        "description": "Benefit-cost ratio, net present value, payback period",
        "weight": 0.20,
    },
    "regulatory_alignment": {
        "label": "Regulatory Alignment",
        "description": "Alignment with state PUC mandates, federal IRA/BIL programs",
        "weight": 0.10,
    },
}

# ── Budget Defaults (millions USD) ──────────────────────────────────────────
DEFAULT_CAPITAL_BUDGET = 500.0   # $500M capital budget
DEFAULT_OM_BUDGET = 50.0         # $50M annual O&M budget

# ── Scoring Scale ───────────────────────────────────────────────────────────
SCORE_MIN = 1
SCORE_MAX = 10

# ── DOE LPO Report Settings ────────────────────────────────────────────────
DOE_LPO_PROGRAM_TYPES = [
    "Title 17 Clean Energy Financing",
    "Advanced Technology Vehicles Manufacturing (ATVM)",
    "Tribal Energy Loan Guarantee Program",
    "Energy Infrastructure Reinvestment (Section 1706)",
    "Carbon Dioxide Transportation Infrastructure",
]

REPORT_TITLE = "Grid Modernization Investment Portfolio"
REPORT_SUBTITLE = "Decision Support System — DOE LPO Application Package"
ORGANIZATION_PLACEHOLDER = "Utility / Applicant Name"

# ── Project Categories ──────────────────────────────────────────────────────
PROJECT_CATEGORIES = [
    "Advanced Metering Infrastructure (AMI)",
    "Distribution Automation",
    "Grid-Scale Battery Storage",
    "Distributed Energy Resources (DER)",
    "Transmission Upgrades",
    "Substation Modernization",
    "Cybersecurity Enhancement",
    "Microgrid Development",
    "EV Charging Infrastructure",
    "Vegetation Management / Wildfire Mitigation",
    "Workforce Development",
    "Other",
]

# ── Risk Levels ─────────────────────────────────────────────────────────────
RISK_LEVELS = ["Low", "Medium", "High"]

# ── Implementation Timeline ────────────────────────────────────────────────
TIMELINE_OPTIONS = [
    "0-12 months",
    "12-24 months",
    "24-36 months",
    "36-60 months",
    "60+ months",
]
