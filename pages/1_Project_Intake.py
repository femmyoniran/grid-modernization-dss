"""
Page 1 — Project Intake
Add, edit, and manage grid modernization projects.
"""

import streamlit as st

from config import (
    CRITERIA,
    PROJECT_CATEGORIES,
    RISK_LEVELS,
    SCORE_MAX,
    SCORE_MIN,
    TIMELINE_OPTIONS,
)
from src.models import Project
from src.sample_data import load_sample_projects

st.set_page_config(page_title="Project Intake -- Grid Mod DSS", page_icon="P", layout="wide")

# ── Session-state bootstrapping ─────────────────────────────────────────────
if "projects" not in st.session_state:
    st.session_state.projects = []
if "sample_loaded" not in st.session_state:
    st.session_state.sample_loaded = False

st.title("Project Intake")
st.markdown("Add new grid modernization projects or manage existing ones.")
st.divider()

# ── Quick-load sample data ──────────────────────────────────────────────────
if not st.session_state.sample_loaded:
    if st.button("Load Sample Projects", type="primary"):
        st.session_state.projects = load_sample_projects()
        st.session_state.sample_loaded = True
        st.rerun()

# ═══════════════════════════════════════════════════════════════════════════
#  Add New Project Form
# ═══════════════════════════════════════════════════════════════════════════
st.subheader("Add New Project")

with st.form("new_project_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Project Name *", placeholder="e.g., Metro AMI Deployment")
        category = st.selectbox("Category *", PROJECT_CATEGORIES)
        description = st.text_area(
            "Description",
            placeholder="Describe the project scope, goals, and expected outcomes...",
            height=100,
        )
        location = st.text_input("Location", placeholder="e.g., Metro Service Territory")

    with col2:
        capital_cost = st.number_input("Capital Cost ($M) *", min_value=0.1, value=50.0, step=5.0)
        annual_om = st.number_input("Annual O&M Cost ($M) *", min_value=0.0, value=3.0, step=0.5)
        lifetime = st.number_input("Expected Lifetime (years)", min_value=1, value=20, step=1)
        timeline = st.selectbox("Implementation Timeline", TIMELINE_OPTIONS)
        risk_level = st.selectbox("Risk Level", RISK_LEVELS, index=1)

    st.markdown("#### Criteria Scores (1–10)")
    score_cols = st.columns(len(CRITERIA))
    scores = {}
    for i, (key, cfg) in enumerate(CRITERIA.items()):
        with score_cols[i]:
            scores[key] = st.slider(
                cfg['label'],
                min_value=SCORE_MIN,
                max_value=SCORE_MAX,
                value=5,
                key=f"new_score_{key}",
            )

    submitted = st.form_submit_button("Add Project", type="primary", use_container_width=True)

    if submitted:
        if not name.strip():
            st.error("Project name is required.")
        else:
            project = Project(
                name=name.strip(),
                category=category,
                description=description,
                capital_cost=capital_cost,
                annual_om_cost=annual_om,
                expected_lifetime=lifetime,
                timeline=timeline,
                risk_level=risk_level,
                location=location,
                scores=scores,
            )
            st.session_state.projects.append(project)
            st.success(f"Added **{name}** to the portfolio.")
            st.rerun()

# ═══════════════════════════════════════════════════════════════════════════
#  Current Projects Table
# ═══════════════════════════════════════════════════════════════════════════
st.divider()
st.subheader(f"Current Projects ({len(st.session_state.projects)})")

if not st.session_state.projects:
    st.info("No projects yet. Add one above or load sample data.")
else:
    import pandas as pd

    data = []
    for p in st.session_state.projects:
        row = {
            "Name": p.name,
            "Category": p.category,
            "Capital ($M)": p.capital_cost,
            "O&M ($M)": p.annual_om_cost,
            "Lifetime (yr)": p.expected_lifetime,
            "Timeline": p.timeline,
            "Risk": p.risk_level,
        }
        for key, cfg in CRITERIA.items():
            row[cfg["label"]] = p.scores.get(key, 0)
        data.append(row)

    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # ── Delete a project ─────────────────────────────────────────────────
    st.markdown("#### Remove a Project")
    project_names = [p.name for p in st.session_state.projects]
    to_delete = st.selectbox("Select project to remove", ["(none)"] + project_names)
    if to_delete != "(none)":
        if st.button(f"Remove **{to_delete}**", type="secondary"):
            st.session_state.projects = [
                p for p in st.session_state.projects if p.name != to_delete
            ]
            st.success(f"Removed {to_delete}.")
            st.rerun()

    # ── Clear all ────────────────────────────────────────────────────────
    st.divider()
    if st.button("Clear All Projects", type="secondary"):
        st.session_state.projects = []
        st.session_state.sample_loaded = False
        st.rerun()
