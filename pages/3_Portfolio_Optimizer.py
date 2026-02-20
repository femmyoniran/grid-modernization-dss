"""
Page 3 — Portfolio Optimizer
Budget-constrained project ranking and selection.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from config import CRITERIA, DEFAULT_CAPITAL_BUDGET, DEFAULT_OM_BUDGET
from src.optimizer import optimize_portfolio
from src.scoring import normalize_weights
from src.sample_data import load_sample_projects

st.set_page_config(page_title="Portfolio Optimizer -- Grid Mod DSS", page_icon="O", layout="wide")

if "projects" not in st.session_state:
    st.session_state.projects = []
if "sample_loaded" not in st.session_state:
    st.session_state.sample_loaded = False
if "optimized_portfolio" not in st.session_state:
    st.session_state.optimized_portfolio = None

st.title("Portfolio Optimizer")
st.markdown("Optimize project selection under capital and O&M budget constraints.")
st.divider()

if not st.session_state.projects:
    st.warning("No projects loaded. Go to **Project Intake** first.")
    if st.button("Load Sample Projects", type="primary"):
        st.session_state.projects = load_sample_projects()
        st.session_state.sample_loaded = True
        st.rerun()
    st.stop()

projects = st.session_state.projects

# ═══════════════════════════════════════════════════════════════════════════
#  Optimization Parameters
# ═══════════════════════════════════════════════════════════════════════════
st.subheader("Optimization Parameters")

col_b1, col_b2, col_b3 = st.columns(3)
with col_b1:
    capital_budget = st.number_input(
        "Capital Budget ($M)",
        min_value=10.0,
        value=DEFAULT_CAPITAL_BUDGET,
        step=25.0,
    )
with col_b2:
    om_budget = st.number_input(
        "Annual O&M Budget ($M)",
        min_value=1.0,
        value=DEFAULT_OM_BUDGET,
        step=5.0,
    )
with col_b3:
    method = st.selectbox(
        "Optimization Method",
        ["knapsack", "greedy"],
        format_func=lambda m: "Knapsack DP (Optimal)" if m == "knapsack" else "Greedy (Fast)",
    )

# ── Weight overrides ─────────────────────────────────────────────────────
with st.expander("Adjust Criteria Weights", expanded=False):
    w_cols = st.columns(len(CRITERIA))
    custom_w = {}
    for i, (key, cfg) in enumerate(CRITERIA.items()):
        with w_cols[i]:
            custom_w[key] = st.slider(
                cfg['label'],
                0, 100,
                int(cfg["weight"] * 100),
                5,
                key=f"opt_w_{key}",
            )
    weights = normalize_weights({k: v / 100 for k, v in custom_w.items()})

# ── Mandatory / Excluded ────────────────────────────────────────────────
with st.expander("Mandatory & Excluded Projects", expanded=False):
    all_names = {p.name: p.id for p in projects}
    mandatory_names = st.multiselect(
        "Mandatory (must include)",
        list(all_names.keys()),
        key="mandatory",
    )
    excluded_names = st.multiselect(
        "Excluded (do not include)",
        [n for n in all_names if n not in mandatory_names],
        key="excluded",
    )
    mandatory_ids = [all_names[n] for n in mandatory_names]
    excluded_ids = [all_names[n] for n in excluded_names]

# ── Run Optimization ────────────────────────────────────────────────────
if st.button("Optimize Portfolio", type="primary", use_container_width=True):
    portfolio = optimize_portfolio(
        projects=projects,
        capital_budget=capital_budget,
        om_budget=om_budget,
        weights=weights,
        method=method,
        mandatory_ids=mandatory_ids,
        excluded_ids=excluded_ids,
    )
    st.session_state.optimized_portfolio = portfolio
    st.success(
        f"Optimized! Selected **{len(portfolio.projects)}** projects "
        f"(${portfolio.total_capital:,.1f}M capital, ${portfolio.total_om:,.1f}M O&M)"
    )

# ═══════════════════════════════════════════════════════════════════════════
#  Results
# ═══════════════════════════════════════════════════════════════════════════
portfolio = st.session_state.optimized_portfolio

if portfolio and portfolio.projects:
    st.divider()
    st.subheader("Optimized Portfolio")

    # ── KPIs ─────────────────────────────────────────────────────────────
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Projects Selected", f"{len(portfolio.projects)} / {len(projects)}")
    k2.metric("Capital Used", f"${portfolio.total_capital:,.1f}M / ${portfolio.capital_budget:,.0f}M")
    k3.metric("O&M Used", f"${portfolio.total_om:,.1f}M / ${portfolio.om_budget:,.0f}M")
    k4.metric("Avg Score", f"{portfolio.avg_weighted_score(weights):.2f}")

    # ── Budget gauges ────────────────────────────────────────────────────
    g1, g2 = st.columns(2)
    with g1:
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=portfolio.total_capital,
            delta={"reference": portfolio.capital_budget, "relative": False, "valueformat": ".1f"},
            title={"text": "Capital Budget Utilization ($M)"},
            gauge={
                "axis": {"range": [0, portfolio.capital_budget]},
                "bar": {"color": "#1f77b4"},
                "steps": [
                    {"range": [0, portfolio.capital_budget * 0.7], "color": "#e8f4f8"},
                    {"range": [portfolio.capital_budget * 0.7, portfolio.capital_budget * 0.9], "color": "#b8daff"},
                    {"range": [portfolio.capital_budget * 0.9, portfolio.capital_budget], "color": "#ffd699"},
                ],
                "threshold": {
                    "line": {"color": "red", "width": 2},
                    "thickness": 0.75,
                    "value": portfolio.capital_budget,
                },
            },
        ))
        fig.update_layout(height=280, margin=dict(l=20, r=20, t=50, b=10))
        st.plotly_chart(fig, use_container_width=True)

    with g2:
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=portfolio.total_om,
            delta={"reference": portfolio.om_budget, "relative": False, "valueformat": ".1f"},
            title={"text": "O&M Budget Utilization ($M)"},
            gauge={
                "axis": {"range": [0, portfolio.om_budget]},
                "bar": {"color": "#2ca02c"},
                "steps": [
                    {"range": [0, portfolio.om_budget * 0.7], "color": "#e8f8e8"},
                    {"range": [portfolio.om_budget * 0.7, portfolio.om_budget * 0.9], "color": "#b8ffb8"},
                    {"range": [portfolio.om_budget * 0.9, portfolio.om_budget], "color": "#ffd699"},
                ],
                "threshold": {
                    "line": {"color": "red", "width": 2},
                    "thickness": 0.75,
                    "value": portfolio.om_budget,
                },
            },
        ))
        fig.update_layout(height=280, margin=dict(l=20, r=20, t=50, b=10))
        st.plotly_chart(fig, use_container_width=True)

    # ── Selected projects table ──────────────────────────────────────────
    df = portfolio.to_dataframe(weights)
    rename_map = {f"score_{k}": cfg["label"] for k, cfg in CRITERIA.items()}
    rename_map.update({
        "rank": "Rank",
        "name": "Project",
        "category": "Category",
        "weighted_score": "Score",
        "capital_cost": "Capital ($M)",
        "annual_om_cost": "O&M ($M)",
    })
    display_cols = ["rank", "name", "category", "weighted_score", "capital_cost", "annual_om_cost"]
    df_display = df[display_cols].rename(columns=rename_map)
    st.dataframe(
        df_display.style.background_gradient(subset=["Score"], cmap="Greens"),
        use_container_width=True,
        hide_index=True,
    )

    # ── What's In vs Out ─────────────────────────────────────────────────
    st.divider()
    st.subheader("Included vs. Excluded Analysis")

    selected_ids = {p.id for p in portfolio.projects}
    excluded_projects = [p for p in projects if p.id not in selected_ids]

    if excluded_projects:
        in_out_data = []
        for p in projects:
            ws = sum(p.scores.get(k, 0) * weights.get(k, 0) for k in CRITERIA)
            in_out_data.append({
                "Project": p.name,
                "Status": "Selected" if p.id in selected_ids else "Excluded",
                "Capital ($M)": p.capital_cost,
                "O&M ($M)": p.annual_om_cost,
                "Score": round(ws, 2),
            })
        df_io = pd.DataFrame(in_out_data)

        fig = px.scatter(
            df_io,
            x="Capital ($M)",
            y="Score",
            color="Status",
            size="O&M ($M)",
            hover_name="Project",
            title="Selected vs. Excluded Projects (Score vs. Cost)",
            color_discrete_map={"Selected": "#2ca02c", "Excluded": "#d62728"},
            size_max=20,
        )
        fig.update_layout(height=400, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("All projects fit within the budget!")

    # ── Portfolio composition treemap ────────────────────────────────────
    st.subheader("Portfolio Composition")
    tree_data = []
    for p in portfolio.projects:
        tree_data.append({
            "Project": p.name,
            "Category": p.category,
            "Capital ($M)": p.capital_cost,
        })
    df_tree = pd.DataFrame(tree_data)
    fig = px.treemap(
        df_tree,
        path=["Category", "Project"],
        values="Capital ($M)",
        title="Capital Allocation by Category & Project",
        color="Capital ($M)",
        color_continuous_scale="Blues",
    )
    fig.update_layout(height=450, margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig, use_container_width=True)

elif portfolio is not None:
    st.warning("No projects could be selected within the budget constraints. Try increasing budgets.")
