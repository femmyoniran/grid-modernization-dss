"""
Grid Modernization Decision Support System
Main Streamlit application entry point.
"""

import streamlit as st

from src.sample_data import load_sample_projects
from src.models import Project

# ── Page Config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Grid Modernization DSS",
    page_icon="G",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session-State Initialization ────────────────────────────────────────────
if "projects" not in st.session_state:
    st.session_state.projects = []
if "sample_loaded" not in st.session_state:
    st.session_state.sample_loaded = False


def _load_samples():
    st.session_state.projects = load_sample_projects()
    st.session_state.sample_loaded = True


# ── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("Grid Mod DSS")
    st.caption("Open-Source Decision Support System for Grid Modernization")
    st.divider()

    st.metric("Projects Loaded", len(st.session_state.projects))

    if not st.session_state.sample_loaded:
        st.button(
            "Load Sample Projects",
            on_click=_load_samples,
            use_container_width=True,
        )
    else:
        st.success("Sample data loaded")

    if st.session_state.projects:
        total_cap = sum(p.capital_cost for p in st.session_state.projects)
        total_om = sum(p.annual_om_cost for p in st.session_state.projects)
        st.metric("Total Capital ($M)", f"${total_cap:,.1f}")
        st.metric("Total Annual O&M ($M)", f"${total_om:,.1f}")

    st.divider()
    st.markdown(
        "**Navigate** using the sidebar pages:\n"
        "1. Project Intake\n"
        "2. Scoring Dashboard\n"
        "3. Portfolio Optimizer\n"
        "4. Report Export"
    )

# ── Main Page ───────────────────────────────────────────────────────────────
st.title("Grid Modernization Decision Support System")
st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.header("Welcome")
    st.markdown(
        """
        This open-source platform helps utilities **prioritize grid modernization
        investments** using a rigorous multi-criteria decision analysis (MCDA)
        framework aligned with DOE Loan Programs Office requirements.

        ### Key Capabilities

        - **Multi-Criteria Scoring** — Evaluate projects across reliability,
          resilience, decarbonization, equity, cost-effectiveness, and regulatory
          alignment
        - **Budget-Constrained Optimization** — Find the best portfolio of
          projects that fits within capital and O&M budgets using knapsack
          algorithms
        - **DOE LPO Reports** — Export professional PDF and Excel reports
          formatted for DOE Loan Programs Office applications
        """
    )

with col2:
    st.header("Quick Start")
    st.markdown(
        """
        1. **Load sample data** or add your own projects via the
           *Project Intake* page
        2. **Adjust scoring weights** on the *Scoring Dashboard*
        3. **Set budget constraints** and optimize on the
           *Portfolio Optimizer* page
        4. **Export reports** in DOE LPO format from the
           *Report Export* page
        """
    )

    if not st.session_state.projects:
        st.info("Click **Load Sample Projects** in the sidebar to get started.")
    else:
        st.success(
            f"{len(st.session_state.projects)} projects loaded. "
            "Use the sidebar to navigate to analysis pages."
        )

# ── Summary cards (if data loaded) ──────────────────────────────────────────
if st.session_state.projects:
    st.markdown("---")
    st.subheader("Portfolio Snapshot")

    projects = st.session_state.projects
    categories = set(p.category for p in projects)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Projects", len(projects))
    m2.metric("Categories", len(categories))
    m3.metric("Total Capital", f"${sum(p.capital_cost for p in projects):,.0f}M")
    m4.metric("Avg Lifetime", f"{sum(p.expected_lifetime for p in projects)/len(projects):.0f} yrs")

    # Category breakdown
    st.markdown("#### Projects by Category")
    cat_counts = {}
    for p in projects:
        cat_counts[p.category] = cat_counts.get(p.category, 0) + 1

    import plotly.express as px

    fig = px.bar(
        x=list(cat_counts.values()),
        y=list(cat_counts.keys()),
        orientation="h",
        labels={"x": "Count", "y": "Category"},
        color=list(cat_counts.values()),
        color_continuous_scale="Blues",
    )
    fig.update_layout(
        height=350,
        showlegend=False,
        coloraxis_showscale=False,
        yaxis=dict(autorange="reversed"),
        margin=dict(l=10, r=10, t=10, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)
