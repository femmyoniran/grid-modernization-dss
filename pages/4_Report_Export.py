"""
Page 4 — Report Export
Generate DOE LPO-formatted PDF and Excel reports.
"""

import streamlit as st

from config import CRITERIA, DOE_LPO_PROGRAM_TYPES, ORGANIZATION_PLACEHOLDER
from src.optimizer import optimize_portfolio
from src.report_generator import generate_excel_report, generate_pdf_report
from src.scoring import normalize_weights
from src.models import Portfolio
from src.sample_data import load_sample_projects

st.set_page_config(page_title="Report Export -- Grid Mod DSS", page_icon="R", layout="wide")

if "projects" not in st.session_state:
    st.session_state.projects = []
if "sample_loaded" not in st.session_state:
    st.session_state.sample_loaded = False
if "optimized_portfolio" not in st.session_state:
    st.session_state.optimized_portfolio = None

st.title("DOE LPO Report Export")
st.markdown("Generate professional reports formatted for Department of Energy Loan Programs Office applications.")
st.divider()

if not st.session_state.projects:
    st.warning("No projects loaded. Go to **Project Intake** first.")
    if st.button("Load Sample Projects", type="primary"):
        st.session_state.projects = load_sample_projects()
        st.session_state.sample_loaded = True
        st.rerun()
    st.stop()

# ═══════════════════════════════════════════════════════════════════════════
#  Report Configuration
# ═══════════════════════════════════════════════════════════════════════════
st.subheader("Report Configuration")

col1, col2 = st.columns(2)
with col1:
    org_name = st.text_input(
        "Organization / Applicant Name",
        value=ORGANIZATION_PLACEHOLDER,
        placeholder="Enter your utility or organization name",
    )
    program_type = st.selectbox(
        "DOE LPO Program Type",
        DOE_LPO_PROGRAM_TYPES,
    )

with col2:
    executive_summary = st.text_area(
        "Executive Summary (optional)",
        placeholder=(
            "Provide a brief executive summary for the report. "
            "If left empty, one will be auto-generated based on portfolio data."
        ),
        height=130,
    )

# ── Select portfolio source ─────────────────────────────────────────────
st.divider()
st.subheader("Portfolio Source")

portfolio_source = st.radio(
    "Which projects to include in the report?",
    [
        "Optimized Portfolio (from Portfolio Optimizer page)",
        "All Loaded Projects",
    ],
    horizontal=True,
)

# Gather weights
with st.expander("Criteria Weights for Report Scoring", expanded=False):
    w_cols = st.columns(len(CRITERIA))
    custom_w = {}
    for i, (key, cfg) in enumerate(CRITERIA.items()):
        with w_cols[i]:
            custom_w[key] = st.slider(
                cfg['label'],
                0, 100,
                int(cfg["weight"] * 100),
                5,
                key=f"rpt_w_{key}",
            )
    weights = normalize_weights({k: v / 100 for k, v in custom_w.items()})

# Determine the portfolio
if portfolio_source.startswith("Optimized") and st.session_state.optimized_portfolio:
    portfolio = st.session_state.optimized_portfolio
elif portfolio_source.startswith("Optimized"):
    st.info("No optimized portfolio found. Run the **Portfolio Optimizer** first, or select 'All Loaded Projects'.")
    portfolio = None
else:
    projects = st.session_state.projects
    portfolio = Portfolio(
        name="All Projects",
        projects=projects,
        capital_budget=sum(p.capital_cost for p in projects) * 1.2,
        om_budget=sum(p.annual_om_cost for p in projects) * 1.2,
    )

# ── Portfolio preview ────────────────────────────────────────────────────
if portfolio and portfolio.projects:
    st.divider()
    st.subheader("Portfolio Preview")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Projects", len(portfolio.projects))
    k2.metric("Total Capital", f"${portfolio.total_capital:,.1f}M")
    k3.metric("Total O&M", f"${portfolio.total_om:,.1f}M")
    k4.metric("Avg Score", f"{portfolio.avg_weighted_score(weights):.2f}")

    df = portfolio.to_dataframe(weights)
    display_cols = ["rank", "name", "category", "weighted_score", "capital_cost", "annual_om_cost"]
    rename_map = {
        "rank": "Rank",
        "name": "Project",
        "category": "Category",
        "weighted_score": "Score",
        "capital_cost": "Capital ($M)",
        "annual_om_cost": "O&M ($M)",
    }
    st.dataframe(
        df[display_cols].rename(columns=rename_map),
        use_container_width=True,
        hide_index=True,
    )

    # ═══════════════════════════════════════════════════════════════════
    #  Generate & Download Reports
    # ═══════════════════════════════════════════════════════════════════
    st.divider()
    st.subheader("Download Reports")

    dl_col1, dl_col2 = st.columns(2)

    with dl_col1:
        st.markdown("#### PDF Report")
        st.caption("DOE LPO-formatted PDF with full project details, scoring methodology, and budget summary.")
        if st.button("Generate PDF Report", type="primary", use_container_width=True, key="gen_pdf"):
            with st.spinner("Generating PDF report..."):
                pdf_bytes = generate_pdf_report(
                    portfolio=portfolio,
                    weights=weights,
                    org_name=org_name,
                    program_type=program_type,
                    executive_summary=executive_summary,
                )
            st.download_button(
                label="Download PDF",
                data=pdf_bytes,
                file_name="grid_modernization_doe_lpo_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
            st.success("PDF report generated!")

    with dl_col2:
        st.markdown("#### Excel Report")
        st.caption("Multi-sheet workbook with portfolio summary, criteria weights, budget analysis, and applicant info.")
        if st.button("Generate Excel Report", type="primary", use_container_width=True, key="gen_xlsx"):
            with st.spinner("Generating Excel report..."):
                xlsx_bytes = generate_excel_report(
                    portfolio=portfolio,
                    weights=weights,
                    org_name=org_name,
                )
            st.download_button(
                label="Download Excel",
                data=xlsx_bytes,
                file_name="grid_modernization_doe_lpo_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
            st.success("Excel report generated!")
else:
    if portfolio is not None:
        st.warning("The selected portfolio has no projects.")
