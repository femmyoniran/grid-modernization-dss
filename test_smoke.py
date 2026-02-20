"""Quick smoke test for all DSS components."""
import sys
sys.path.insert(0, ".")

# Test 1: Models
from src.models import Project, Portfolio
p = Project(
    name="Test", category="Other", description="desc",
    capital_cost=10, annual_om_cost=1, expected_lifetime=20,
    timeline="12-24 months", risk_level="Low",
    scores={"reliability":8, "resilience":7, "decarbonization":6,
            "equity":5, "cost_effectiveness":9, "regulatory_alignment":4},
)
print(f"[PASS] Model created: {p.name}, weighted_score={p.weighted_score():.2f}")

# Test 2: Sample data
from src.sample_data import load_sample_projects
projects = load_sample_projects()
print(f"[PASS] Loaded {len(projects)} sample projects")

# Test 3: Scoring engine
from src.scoring import compute_weighted_scores, sensitivity_analysis, category_summary, criteria_correlation
df = compute_weighted_scores(projects)
top = df.iloc[0]
print(f"[PASS] Scoring: top project = {top['name']} (score={top['weighted_score']:.2f})")

# Test 4: Sensitivity
df_sens = sensitivity_analysis(projects, criterion="reliability", steps=5)
print(f"[PASS] Sensitivity analysis: {len(df_sens)} rows")

# Test 5: Category summary
df_cat = category_summary(projects)
print(f"[PASS] Category summary: {len(df_cat)} categories")

# Test 6: Correlation
df_corr = criteria_correlation(projects)
print(f"[PASS] Correlation matrix: {df_corr.shape}")

# Test 7: Optimizer
from src.optimizer import optimize_portfolio
portfolio = optimize_portfolio(projects, capital_budget=300, om_budget=30)
print(f"[PASS] Optimizer: selected {len(portfolio.projects)} projects, capital=${portfolio.total_capital:.1f}M")

# Test 8: Report generator
from src.report_generator import generate_pdf_report, generate_excel_report
pdf = generate_pdf_report(portfolio, org_name="Test Utility")
print(f"[PASS] PDF report: {len(pdf)} bytes")
xlsx = generate_excel_report(portfolio, org_name="Test Utility")
print(f"[PASS] Excel report: {len(xlsx)} bytes")

print()
print("ALL TESTS PASSED")
