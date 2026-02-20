"""
Page 2 — Scoring Dashboard
Multi-criteria scoring visualization, weight adjustment, and sensitivity analysis.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from config import CRITERIA
from src.scoring import (
    compute_weighted_scores,
    sensitivity_analysis,
    category_summary,
    criteria_correlation,
    normalize_weights,
)
from src.sample_data import load_sample_projects

st.set_page_config(page_title="Scoring Dashboard -- Grid Mod DSS", page_icon="S", layout="wide")

if "projects" not in st.session_state:
    st.session_state.projects = []
if "sample_loaded" not in st.session_state:
    st.session_state.sample_loaded = False

st.title("Multi-Criteria Scoring Dashboard")
st.divider()

if not st.session_state.projects:
    st.warning("No projects loaded. Go to **Project Intake** to add projects or load sample data.")
    if st.button("Load Sample Projects", type="primary"):
        st.session_state.projects = load_sample_projects()
        st.session_state.sample_loaded = True
        st.rerun()
    st.stop()

projects = st.session_state.projects

# ═══════════════════════════════════════════════════════════════════════════
#  Weight Adjustment Sidebar
# ═══════════════════════════════════════════════════════════════════════════
st.sidebar.header("Criteria Weights")
st.sidebar.caption("Adjust weights; they will be normalized to sum to 100%.")

custom_weights = {}
for key, cfg in CRITERIA.items():
    custom_weights[key] = st.sidebar.slider(
        cfg['label'],
        min_value=0,
        max_value=100,
        value=int(cfg["weight"] * 100),
        step=5,
        key=f"weight_{key}",
    )

# Convert to 0-1 scale
weights_raw = {k: v / 100 for k, v in custom_weights.items()}
weights = normalize_weights(weights_raw)

# Show normalized weights
st.sidebar.divider()
st.sidebar.markdown("**Normalized Weights:**")
for key, cfg in CRITERIA.items():
    st.sidebar.write(f"{cfg['label']}: **{weights[key]*100:.1f}%**")

# ═══════════════════════════════════════════════════════════════════════════
#  Ranked Projects Table
# ═══════════════════════════════════════════════════════════════════════════
st.subheader("Project Rankings")

df_scores = compute_weighted_scores(projects, weights)
display_cols = ["rank", "name", "category", "weighted_score", "capital_cost", "annual_om_cost", "score_per_dollar"]
for k, cfg in CRITERIA.items():
    display_cols.append(f"score_{k}")
rename_map = {f"score_{k}": cfg["label"] for k, cfg in CRITERIA.items()}
rename_map.update({
    "rank": "Rank",
    "name": "Project",
    "category": "Category",
    "weighted_score": "Weighted Score",
    "capital_cost": "Capital ($M)",
    "annual_om_cost": "O&M ($M)",
    "score_per_dollar": "Score/$M",
})

df_display = df_scores[display_cols].rename(columns=rename_map)
st.dataframe(
    df_display.style.background_gradient(subset=["Weighted Score"], cmap="Greens"),
    use_container_width=True,
    hide_index=True,
)

# ═══════════════════════════════════════════════════════════════════════════
#  Visualizations
# ═══════════════════════════════════════════════════════════════════════════
st.divider()
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Score Comparison",
    "Radar Chart",
    "Sensitivity Analysis",
    "Category Summary",
    "Criteria Correlation",
])

# ── Tab 1: Score comparison bar chart ────────────────────────────────────
with tab1:
    fig = px.bar(
        df_scores.sort_values("weighted_score", ascending=True),
        x="weighted_score",
        y="name",
        orientation="h",
        color="weighted_score",
        color_continuous_scale="Viridis",
        labels={"weighted_score": "Weighted Score", "name": "Project"},
        title="Projects Ranked by Weighted Score",
    )
    fig.update_layout(
        height=max(350, len(projects) * 45),
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(l=10, r=10, t=40, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 2: Radar chart ──────────────────────────────────────────────────
with tab2:
    criteria_labels = [cfg["label"] for cfg in CRITERIA.values()]
    criteria_keys = list(CRITERIA.keys())

    # Let user select projects to compare
    selected_names = st.multiselect(
        "Select projects to compare",
        [p.name for p in projects],
        default=[p.name for p in projects[:3]],
        key="radar_selection",
    )

    if selected_names:
        fig = go.Figure()
        for p in projects:
            if p.name in selected_names:
                vals = [p.scores.get(k, 0) for k in criteria_keys]
                vals.append(vals[0])  # close the polygon
                fig.add_trace(go.Scatterpolar(
                    r=vals,
                    theta=criteria_labels + [criteria_labels[0]],
                    name=p.name,
                    fill="toself",
                    opacity=0.6,
                ))
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
            title="Criteria Score Comparison (Radar)",
            height=500,
        )
        st.plotly_chart(fig, use_container_width=True)

# ── Tab 3: Sensitivity analysis ─────────────────────────────────────────
with tab3:
    st.markdown("Vary one criterion's weight from 0% to 100% to see how rankings shift.")
    sens_criterion = st.selectbox(
        "Criterion to vary",
        list(CRITERIA.keys()),
        format_func=lambda k: CRITERIA[k]["label"],
    )
    df_sens = sensitivity_analysis(projects, weights, criterion=sens_criterion, steps=21)

    fig = px.line(
        df_sens,
        x="weight_value",
        y="weighted_score",
        color="project",
        labels={
            "weight_value": f"{CRITERIA[sens_criterion]['label']} Weight",
            "weighted_score": "Weighted Score",
            "project": "Project",
        },
        title=f"Sensitivity Analysis — {CRITERIA[sens_criterion]['label']}",
    )
    fig.update_layout(
        height=450,
        xaxis_tickformat=".0%",
        margin=dict(l=10, r=10, t=40, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 4: Category summary ─────────────────────────────────────────────
with tab4:
    df_cat = category_summary(projects, weights)
    st.dataframe(df_cat, use_container_width=True, hide_index=True)

    fig = px.scatter(
        df_cat,
        x="total_capital",
        y="avg_score",
        size="project_count",
        color="category",
        labels={
            "total_capital": "Total Capital ($M)",
            "avg_score": "Avg Weighted Score",
            "project_count": "# Projects",
        },
        title="Category: Score vs. Investment",
        size_max=40,
    )
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 5: Criteria correlation ──────────────────────────────────────────
with tab5:
    df_corr = criteria_correlation(projects)
    fig = px.imshow(
        df_corr,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Criteria Score Correlation Matrix",
    )
    fig.update_layout(height=450, margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig, use_container_width=True)
