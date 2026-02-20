"""
Grid Modernization DSS — Report Generator
Produces PDF and Excel reports formatted for DOE Loan Programs Office applications.
"""

from __future__ import annotations

import io
from datetime import datetime
from typing import Dict, List, Optional

import pandas as pd
from fpdf import FPDF

from config import (
    CRITERIA,
    DOE_LPO_PROGRAM_TYPES,
    ORGANIZATION_PLACEHOLDER,
    REPORT_SUBTITLE,
    REPORT_TITLE,
)
from src.models import Portfolio, Project
from src.scoring import compute_weighted_scores, normalize_weights


# ═══════════════════════════════════════════════════════════════════════════
#  PDF Report — DOE LPO Format
# ═══════════════════════════════════════════════════════════════════════════

class LPOReport(FPDF):
    """Custom FPDF subclass with DOE LPO-style headers/footers."""

    def __init__(self, org_name: str = ORGANIZATION_PLACEHOLDER, **kwargs):
        super().__init__(**kwargs)
        self.org_name = org_name
        self.set_auto_page_break(auto=True, margin=25)

    # ── header / footer ─────────────────────────────────────────────────

    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(0, 51, 102)
        self.cell(0, 6, "U.S. Department of Energy - Loan Programs Office", align="L")
        self.ln(4)
        self.set_draw_color(0, 51, 102)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(6)

    def footer(self):
        self.set_y(-20)
        self.set_draw_color(180, 180, 180)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(3)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 5, f"{self.org_name}  |  Generated {datetime.now():%B %d, %Y}", align="L")
        self.cell(0, 5, f"Page {self.page_no()}/{{nb}}", align="R")

    # ── helpers ──────────────────────────────────────────────────────────

    def section_title(self, title: str):
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(0, 51, 102)
        self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def sub_title(self, title: str):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(51, 51, 51)
        self.cell(0, 8, self._sanitize(title), new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def body_text(self, text: str):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(33, 33, 33)
        self.multi_cell(0, 5, self._sanitize(text))
        self.ln(2)

    @staticmethod
    def _sanitize(text: str) -> str:
        """Replace Unicode chars unsupported by core PDF fonts."""
        replacements = {
            "\u2014": "--",   # em dash
            "\u2013": "-",    # en dash
            "\u2018": "'",    # left single quote
            "\u2019": "'",    # right single quote
            "\u201c": '"',    # left double quote
            "\u201d": '"',    # right double quote
            "\u2026": "...",  # ellipsis
            "\u2022": "*",    # bullet
            "\u00b2": "2",    # superscript 2
            "\u2082": "2",    # subscript 2
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        # Fallback: strip any remaining non-latin-1
        return text.encode("latin-1", errors="replace").decode("latin-1")

    def key_value(self, key: str, value: str):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(51, 51, 51)
        self.cell(55, 6, self._sanitize(key) + ":")
        self.set_font("Helvetica", "", 10)
        self.cell(0, 6, self._sanitize(value), new_x="LMARGIN", new_y="NEXT")


def generate_pdf_report(
    portfolio: Portfolio,
    weights: Optional[Dict[str, float]] = None,
    org_name: str = ORGANIZATION_PLACEHOLDER,
    program_type: str = DOE_LPO_PROGRAM_TYPES[0],
    executive_summary: str = "",
) -> bytes:
    """Generate a DOE LPO-formatted PDF report and return bytes."""
    w = normalize_weights(weights or {k: v["weight"] for k, v in CRITERIA.items()})

    pdf = LPOReport(org_name=org_name, orientation="P", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.add_page()

    # ── Cover section ────────────────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(0, 51, 102)
    pdf.ln(15)
    pdf.cell(0, 12, REPORT_TITLE, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_font("Helvetica", "", 13)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 8, LPOReport._sanitize(REPORT_SUBTITLE), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)

    pdf.key_value("Applicant", org_name)
    pdf.key_value("Program", program_type)
    pdf.key_value("Date", datetime.now().strftime("%B %d, %Y"))
    pdf.key_value("Portfolio Size", f"{len(portfolio.projects)} projects")
    pdf.key_value("Total Capital Request", f"${portfolio.total_capital:,.1f}M")
    pdf.key_value("Annual O&M Estimate", f"${portfolio.total_om:,.1f}M")
    pdf.ln(8)

    # ── Executive Summary ────────────────────────────────────────────────
    pdf.section_title("1. Executive Summary")
    if executive_summary:
        pdf.body_text(executive_summary)
    else:
        pdf.body_text(
            f"This portfolio comprises {len(portfolio.projects)} grid modernization "
            f"projects with a combined capital investment of ${portfolio.total_capital:,.1f}M "
            f"and annual operating costs of ${portfolio.total_om:,.1f}M. Projects were "
            f"evaluated across {len(CRITERIA)} criteria using a multi-criteria decision "
            f"analysis framework aligned with DOE LPO evaluation standards. The "
            f"portfolio achieves an average weighted score of "
            f"{portfolio.avg_weighted_score(w):.2f}/10.0."
        )
    pdf.ln(4)

    # ── Scoring Methodology ──────────────────────────────────────────────
    pdf.section_title("2. Multi-Criteria Scoring Methodology")
    pdf.body_text(
        "Projects were scored on a 1-10 scale across the following criteria, "
        "with weights reflecting the applicant's strategic priorities and DOE "
        "LPO program objectives:"
    )
    for key, cfg in CRITERIA.items():
        weight_pct = w.get(key, 0) * 100
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(0, 51, 102)
        label_text = LPOReport._sanitize(f"  {cfg['label']} ({weight_pct:.0f}%)")
        pdf.cell(60, 6, label_text)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(80, 80, 80)
        pdf.cell(0, 6, LPOReport._sanitize(cfg["description"]), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # ── Project Details ──────────────────────────────────────────────────
    pdf.section_title("3. Project Portfolio Details")

    for rank, proj in enumerate(portfolio.projects, 1):
        # Check if we need a new page (at least 60mm remaining)
        if pdf.get_y() > 230:
            pdf.add_page()

        ws = proj.weighted_score(w)
        pdf.sub_title(f"3.{rank}  {proj.name}")
        pdf.key_value("Category", proj.category)
        pdf.key_value("Capital Cost", f"${proj.capital_cost:,.1f}M")
        pdf.key_value("Annual O&M", f"${proj.annual_om_cost:,.1f}M")
        pdf.key_value("Timeline", proj.timeline)
        pdf.key_value("Risk Level", proj.risk_level)
        pdf.key_value("Weighted Score", f"{ws:.2f} / 10.0")
        if proj.location:
            pdf.key_value("Location", proj.location)
        pdf.ln(1)
        pdf.body_text(proj.description)

        # Individual criteria scores
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(100, 100, 100)
        score_parts = []
        for k, cfg in CRITERIA.items():
            score_parts.append(f"{cfg['label']}: {proj.scores.get(k, 0)}/10")
        scores_line = LPOReport._sanitize("  |  ".join(score_parts))
        pdf.cell(0, 5, scores_line, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(6)

    # ── Budget Summary ───────────────────────────────────────────────────
    if pdf.get_y() > 220:
        pdf.add_page()
    pdf.section_title("4. Budget Summary")
    pdf.key_value("Capital Budget", f"${portfolio.capital_budget:,.1f}M")
    pdf.key_value("Capital Used", f"${portfolio.total_capital:,.1f}M ({portfolio.capital_utilization:.1f}%)")
    pdf.key_value("O&M Budget", f"${portfolio.om_budget:,.1f}M")
    pdf.key_value("O&M Used", f"${portfolio.total_om:,.1f}M ({portfolio.om_utilization:.1f}%)")
    pdf.ln(6)

    # ── Alignment Statement ──────────────────────────────────────────────
    pdf.section_title("5. DOE LPO Program Alignment")
    pdf.body_text(
        f"This portfolio has been evaluated for alignment with the {program_type} "
        f"program. The multi-criteria framework ensures that investments address "
        f"grid reliability, resilience, decarbonization, and equity — consistent "
        f"with DOE's mission to deploy clean energy at scale while delivering "
        f"benefits to disadvantaged communities under the Justice40 initiative."
    )

    return bytes(pdf.output())


# ═══════════════════════════════════════════════════════════════════════════
#  Excel Report
# ═══════════════════════════════════════════════════════════════════════════

def generate_excel_report(
    portfolio: Portfolio,
    weights: Optional[Dict[str, float]] = None,
    org_name: str = ORGANIZATION_PLACEHOLDER,
) -> bytes:
    """Generate a multi-sheet Excel workbook and return bytes."""
    w = normalize_weights(weights or {k: v["weight"] for k, v in CRITERIA.items()})
    buf = io.BytesIO()

    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        # Sheet 1: Portfolio Summary
        df = portfolio.to_dataframe(w)
        col_rename = {f"score_{k}": CRITERIA[k]["label"] for k in CRITERIA}
        df = df.rename(columns=col_rename)
        df.to_excel(writer, sheet_name="Portfolio Summary", index=False)

        # Sheet 2: Criteria Weights
        weight_df = pd.DataFrame([
            {
                "Criterion": cfg["label"],
                "Weight": w.get(key, 0),
                "Weight %": f"{w.get(key, 0) * 100:.1f}%",
                "Description": cfg["description"],
            }
            for key, cfg in CRITERIA.items()
        ])
        weight_df.to_excel(writer, sheet_name="Criteria Weights", index=False)

        # Sheet 3: Budget Summary
        budget_data = {
            "Metric": [
                "Capital Budget ($M)",
                "Capital Utilized ($M)",
                "Capital Utilization %",
                "O&M Budget ($M)",
                "O&M Utilized ($M)",
                "O&M Utilization %",
                "Number of Projects",
                "Average Weighted Score",
            ],
            "Value": [
                portfolio.capital_budget,
                portfolio.total_capital,
                portfolio.capital_utilization,
                portfolio.om_budget,
                portfolio.total_om,
                portfolio.om_utilization,
                len(portfolio.projects),
                portfolio.avg_weighted_score(w),
            ],
        }
        pd.DataFrame(budget_data).to_excel(
            writer, sheet_name="Budget Summary", index=False
        )

        # Sheet 4: Applicant Info
        info_df = pd.DataFrame({
            "Field": ["Organization", "Generated", "Report Type"],
            "Value": [org_name, datetime.now().strftime("%Y-%m-%d %H:%M"), "DOE LPO Application Package"],
        })
        info_df.to_excel(writer, sheet_name="Applicant Info", index=False)

    return buf.getvalue()
