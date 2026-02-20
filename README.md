# Grid Modernization Decision Support System

An open-source, Python-based web application that helps utilities prioritize grid modernization investments. Built with Streamlit, it provides multi-criteria scoring dashboards, project ranking under budget constraints, and exportable reports aligned with DOE Loan Programs Office (LPO) application formats.

## Features

- **Multi-Criteria Scoring Dashboard** — Score projects across reliability, resilience, decarbonization, equity, cost-effectiveness, and regulatory alignment criteria
- **Budget-Constrained Project Ranking** — Optimize project portfolios using knapsack-style optimization under capital and O&M budget constraints
- **DOE LPO Report Export** — Generate PDF and Excel reports formatted for DOE Loan Programs Office applications
- **Interactive Visualizations** — Plotly-powered charts for comparative analysis, sensitivity exploration, and portfolio composition
- **Sample Data & Templates** — Pre-loaded sample projects based on realistic grid modernization scenarios

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the application

```bash
streamlit run app.py
```

The application will open at `http://localhost:8501`.

## Project Structure

```
grid-modernization-dss/
├── app.py                  # Streamlit application entry point
├── requirements.txt        # Python dependencies
├── config.py               # Application configuration & criteria weights
├── src/
│   ├── __init__.py
│   ├── models.py           # Data models for projects & portfolios
│   ├── scoring.py          # Multi-criteria scoring engine
│   ├── optimizer.py        # Budget-constrained portfolio optimizer
│   ├── report_generator.py # DOE LPO PDF & Excel report generation
│   └── sample_data.py      # Sample grid modernization projects
├── pages/
│   ├── 1_Project_Intake.py       # Add/edit projects
│   ├── 2_Scoring_Dashboard.py    # Multi-criteria scoring
│   ├── 3_Portfolio_Optimizer.py  # Budget-constrained ranking
│   └── 4_Report_Export.py        # DOE LPO report generation
└── README.md
```

## Criteria Definitions

| Criterion | Description | Weight (default) |
|---|---|---|
| Reliability | Reduction in SAIDI/SAIFI, outage duration | 20% |
| Resilience | Ability to withstand extreme events | 15% |
| Decarbonization | CO₂ reduction, renewable integration | 20% |
| Equity | Benefits to disadvantaged communities (Justice40) | 15% |
| Cost-Effectiveness | Benefit-cost ratio, payback period | 20% |
| Regulatory Alignment | Alignment with state/federal mandates | 10% |

## License

This project is released under the MIT License.
