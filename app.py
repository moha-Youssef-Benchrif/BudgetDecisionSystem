"""Budget Decision System — fast enterprise Streamlit application."""

from __future__ import annotations

import json
import math
import unicodedata
from datetime import datetime, timezone
from html import escape
from io import BytesIO
from textwrap import dedent
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from backend.models.portfolio import Portfolio
from backend.models.project import Project
from backend.repositories.project_repository import ProjectRepository
from backend.services.budget_service import BudgetService
from backend.validators.project_validator import ProjectValidator
from ui.charts import (
    ACCENT,
    CHART_CONFIG,
    REJECTED,
    SELECTED,
    allocation_chart,
    budget_gauge,
    chart_layout,
    monte_carlo_cdf,
    monte_carlo_distribution,
    pareto_chart,
)


st.set_page_config(
    page_title="Budget Decision System",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get help": None,
        "Report a bug": None,
        "About": "Enterprise portfolio allocation and decision intelligence.",
    },
)


APP_CSS = r"""
<style>
:root {
  --ink: #102235;
  --muted: #66778a;
  --line: #e2e8f0;
  --canvas: #f4f7fb;
  --surface: #ffffff;
  --navy: #0b2137;
  --navy-2: #123a5a;
  --blue: #4f6ef7;
  --teal: #14a28b;
  --green: #16845f;
  --amber: #b47718;
  --red: #c24656;
}

html, body, [class*="st-"] {
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont,
    "Segoe UI", sans-serif;
}

/* Keep Streamlit's icon glyphs on their own font: the rule above would otherwise
   render icon names (e.g. "expand_more") as plain text. */
[data-testid="stIconMaterial"],
[data-testid="stIconMaterial"] * {
  font-family: "Material Symbols Rounded", "Material Symbols Outlined" !important;
}

.stApp { background: var(--canvas); color: var(--ink); }
[data-testid="stHeader"] { background: rgba(244,247,251,.82); backdrop-filter: blur(12px); }
[data-testid="stMainBlockContainer"] { max-width: 1480px; padding-top: 4.5rem; padding-bottom: 2.5rem; }
#MainMenu, footer { visibility: hidden; }

[data-testid="stSidebar"] {
  background:
    radial-gradient(circle at 12% -2%, rgba(89,119,255,.22), transparent 18rem),
    linear-gradient(180deg, #081d31 0%, #0c2b46 100%);
  border-right: 1px solid rgba(255,255,255,.08);
}
[data-testid="stSidebar"] > div:first-child { padding: .9rem .78rem 1rem; }
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span { color: #d5e0ea; }

.bds-brand {
  border: 1px solid rgba(255,255,255,.12);
  border-radius: 17px;
  background: linear-gradient(145deg, rgba(255,255,255,.10), rgba(255,255,255,.035));
  box-shadow: 0 18px 40px rgba(0,0,0,.17);
  padding: 1rem;
  margin-bottom: 1rem;
}
.bds-brand__row { display:flex; align-items:center; gap:.78rem; }
.bds-brand__mark {
  width:44px; height:44px; display:grid; place-items:center; border-radius:13px;
  background: linear-gradient(135deg, #5f7dff, #3860dd 55%, #17a894);
  color:#fff; font-weight:850; box-shadow:0 10px 24px rgba(56,96,221,.34);
}
.bds-brand__name { color:#fff; font-weight:800; letter-spacing:-.02em; font-size:.96rem; }
.bds-brand__sub { color:#9fb2c4; font-size:.66rem; margin-top:.12rem; }
.bds-brand__meta { border-top:1px solid rgba(255,255,255,.09); margin-top:.8rem; padding-top:.7rem; display:flex; justify-content:space-between; }
.bds-brand__meta span { font-size:.58rem; text-transform:uppercase; letter-spacing:.08em; color:#84a0b7; font-weight:750; }
.bds-live { color:#70dcc7 !important; }

.bds-side-label { margin:.9rem .18rem .36rem; color:#7f99b0; font-size:.59rem; font-weight:800; text-transform:uppercase; letter-spacing:.13em; }
[data-testid="stSidebar"] [role="radiogroup"] { gap:.22rem; }
[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-child { display:none; }
[data-testid="stSidebar"] [data-baseweb="radio"] {
  width:100%; min-height:42px; border:1px solid transparent; border-radius:11px;
  padding:.55rem .68rem; transition:.15s ease;
}
[data-testid="stSidebar"] [data-baseweb="radio"] p { margin:0; font-size:.76rem; font-weight:640; color:#c7d4df; }
[data-testid="stSidebar"] [data-baseweb="radio"]:hover { background:rgba(255,255,255,.07); transform:translateX(2px); }
[data-testid="stSidebar"] [data-baseweb="radio"]:has(input:checked) {
  background:linear-gradient(90deg, rgba(81,112,247,.26), rgba(20,162,139,.08));
  border-color:rgba(103,132,255,.25); box-shadow:inset 3px 0 0 #7390ff;
}
[data-testid="stSidebar"] [data-baseweb="radio"]:has(input:checked) p { color:#fff; font-weight:760; }

.bds-status {
  margin-top:.4rem; border:1px solid rgba(255,255,255,.11); border-radius:14px;
  background:rgba(255,255,255,.055); padding:.88rem;
}
.bds-status__top { display:flex; justify-content:space-between; align-items:center; }
.bds-status__title { color:#f4f8fb; font-size:.73rem; font-weight:730; }
.bds-status__badge { padding:.18rem .42rem; border-radius:99px; font-size:.55rem; font-weight:820; text-transform:uppercase; letter-spacing:.05em; background:rgba(44,194,165,.12); color:#70ddc7; border:1px solid rgba(69,214,188,.16); }
.bds-status__grid { display:grid; grid-template-columns:1fr 1fr; gap:.7rem; margin-top:.75rem; padding-top:.7rem; border-top:1px solid rgba(255,255,255,.08); }
.bds-status__value { display:block; color:#fff; font-size:1.1rem; font-weight:800; }
.bds-status__label { display:block; color:#829cb3; font-size:.55rem; text-transform:uppercase; letter-spacing:.08em; margin-top:.16rem; }
.bds-side-footer { margin:1.1rem .2rem 0; padding-top:.8rem; border-top:1px solid rgba(255,255,255,.08); color:#6e8aa2; font-size:.57rem; }

.bds-topbar { display:flex; align-items:center; justify-content:space-between; margin-bottom:1rem; }
.bds-workspace { color:#7a8898; font-size:.65rem; font-weight:780; letter-spacing:.12em; text-transform:uppercase; }
.bds-page-name { color:var(--ink); font-size:1.02rem; font-weight:790; margin-top:.18rem; letter-spacing:-.02em; }
[data-testid="stMainBlockContainer"] [data-testid="stPopover"] { max-width:270px; margin-left:auto; }
[data-testid="stMainBlockContainer"] [data-testid="stPopover"] button p { white-space:nowrap; }
[data-testid="stMainBlockContainer"] [data-testid="stPopover"] button {
  min-height:44px; border:1px solid #dce4ee; border-radius:13px; background:#fff;
  color:#17304a; font-size:.76rem; font-weight:720; box-shadow:0 8px 24px rgba(18,40,63,.08);
}
.bds-account { display:flex; align-items:center; gap:.8rem; min-width:255px; padding:.2rem 0 .5rem; }
.bds-account__avatar { width:48px; height:48px; display:grid; place-items:center; border-radius:15px; color:#fff; font-weight:850; background:linear-gradient(135deg,#5878ff,#315bd6 55%,#16a58f); box-shadow:0 10px 24px rgba(49,91,214,.25); }
.bds-account__name { color:var(--ink); font-weight:790; font-size:.91rem; }
.bds-account__role { color:#52667a; font-size:.69rem; font-weight:650; margin-top:.12rem; }
.bds-account__email { color:#8a98a7; font-size:.62rem; margin-top:.12rem; }

.bds-hero {
  border-radius:22px; padding:1.5rem 1.6rem; color:#fff; margin-bottom:1.15rem;
  background:
    radial-gradient(circle at 88% 5%, rgba(74,223,200,.23), transparent 18rem),
    linear-gradient(135deg,#0a2138 0%,#123c5d 58%,#145c65 100%);
  box-shadow:0 18px 44px rgba(16,42,66,.18);
}
.bds-hero__eyebrow { font-size:.64rem; font-weight:800; letter-spacing:.13em; text-transform:uppercase; color:#8fe1d2; }
.bds-hero__title { font-size:2rem; font-weight:840; letter-spacing:-.035em; line-height:1.12; margin-top:.38rem; }
.bds-hero__text { font-size:.88rem; color:#c7dbe8; max-width:760px; margin-top:.48rem; line-height:1.55; }

.bds-metrics { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:.8rem; margin:.9rem 0 1.2rem; }
.bds-metric { border:1px solid var(--line); border-radius:15px; background:#fff; padding:1rem 1.05rem; box-shadow:0 8px 28px rgba(18,40,63,.055); }
.bds-metric__label { color:#748396; font-size:.62rem; font-weight:800; text-transform:uppercase; letter-spacing:.09em; }
.bds-metric__value { color:var(--ink); font-size:1.35rem; line-height:1.15; font-weight:820; margin-top:.38rem; font-variant-numeric:tabular-nums; }
.bds-metric__note { color:#8b98a7; font-size:.61rem; margin-top:.32rem; }
.bds-metric--positive { border-top:3px solid var(--green); }
.bds-metric--accent { border-top:3px solid var(--blue); }
.bds-metric--warning { border-top:3px solid var(--amber); }

.bds-section { margin:1.25rem 0 .65rem; }
.bds-section__kicker { color:#758496; font-size:.59rem; font-weight:800; text-transform:uppercase; letter-spacing:.12em; }
.bds-section__title { color:var(--ink); font-size:1.05rem; font-weight:800; margin-top:.13rem; }
.bds-section__text { color:#718094; font-size:.72rem; margin-top:.18rem; }

[data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"] > div {
  border-color:var(--line); border-radius:16px; background:#fff;
}
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:13px; overflow:hidden; }
.stButton > button, .stDownloadButton > button { border-radius:10px; font-weight:700; min-height:40px; }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] { background:var(--blue); border-color:var(--blue); }

.bds-empty { border:1px dashed #cfd8e3; border-radius:16px; background:#fff; padding:2rem; text-align:center; color:#718094; }
.bds-empty strong { display:block; color:var(--ink); font-size:1rem; margin-bottom:.3rem; }
.bds-footer { color:#8997a5; font-size:.58rem; text-align:center; border-top:1px solid var(--line); padding-top:.9rem; margin-top:1.8rem; }

@media (max-width: 1050px) { .bds-metrics { grid-template-columns:repeat(2,minmax(0,1fr)); } }
@media (max-width: 700px) { .bds-metrics { grid-template-columns:1fr; } .bds-hero__title { font-size:1.55rem; } }
</style>
"""

NAVIGATION = {
    "Executive overview": ("◫", "overview"),
    "Optimize portfolio": ("◎", "optimize"),
    "Portfolio data": ("▤", "data"),
    "Decision report": ("▥", "report"),
}

ALGORITHMS = {
    "Exact Knapsack": "knapsack",
    "Fast Greedy": "greedy",
    "Pareto frontier": "pareto",
    "Monte Carlo": "monte_carlo",
}

APPROACHES = ("Agile", "Waterfall", "Scrum", "Kanban", "Hybrid")
REQUIRED_COLUMNS = {"project_id", "name", "approach", "cost", "margin", "risk"}
COLUMN_ALIASES = {
    "code": "project_id",
    "id": "project_id",
    "project id": "project_id",
    "project_id": "project_id",
    "nom": "name",
    "projet": "name",
    "name": "name",
    "approche": "approach",
    "methode": "approach",
    "method": "approach",
    "approach": "approach",
    "cout": "cost",
    "budget": "cost",
    "cost": "cost",
    "marge": "margin",
    "profit": "margin",
    "margin": "margin",
    "risque": "risk",
    "risk": "risk",
    "charge": "operational_load",
    "charge operationnelle": "operational_load",
    "operational load": "operational_load",
    "operational_load": "operational_load",
}


def render_html(markup: str) -> None:
    """Render dedented HTML safely in Streamlit."""
    st.html(dedent(markup).strip())


def fmt_money(value: float) -> str:
    return f"{value:,.0f} €".replace(",", "\u202f")


def fmt_percent(value: float) -> str:
    return f"{value:.1f} %"


def normalize_column(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value).strip().casefold())
    text = "".join(character for character in text if not unicodedata.combining(character))
    return " ".join(text.replace("_", " ").split())


def get_repository() -> ProjectRepository:
    return ProjectRepository()


def load_projects(force: bool = False) -> list[Project]:
    if force or "projects" not in st.session_state:
        st.session_state.projects = get_repository().load_all()
    return list(st.session_state.projects)


def save_projects(projects: list[Project]) -> None:
    ProjectValidator.validate_portfolio(Portfolio(projects=list(projects)))
    get_repository().save_all(projects)
    st.session_state.projects = list(projects)
    clear_result()


def clear_result() -> None:
    for key in ("optimization_result", "optimization_time", "optimization_config"):
        st.session_state.pop(key, None)


def get_result() -> Any | None:
    return st.session_state.get("optimization_result")


def projects_dataframe(projects: list[Project], selected_ids: set[str] | None = None) -> pd.DataFrame:
    selected_ids = selected_ids or set()
    return pd.DataFrame(
        [
            {
                "Code": project.project_id,
                "Project": project.name,
                "Approach": project.approach,
                "Cost": project.cost,
                "Margin": project.margin,
                "Risk": project.risk,
                "Operational load": project.operational_load,
                "ROI": project.profitability * 100,
                "Decision": "Selected" if project.project_id in selected_ids else "Available",
            }
            for project in projects
        ]
    )


def render_dataframe(df: pd.DataFrame, *, key: str) -> None:
    if df.empty:
        return
    st.dataframe(
        df,
        width="stretch",
        hide_index=True,
        key=key,
        column_config={
            "Code": st.column_config.TextColumn("Code", width="small"),
            "Approach": st.column_config.TextColumn("Approach", width="small"),
            "Cost": st.column_config.NumberColumn("Cost (€)", format="localized", width="small"),
            "Margin": st.column_config.NumberColumn("Margin (€)", format="localized", width="small"),
            "Risk": st.column_config.NumberColumn("Risk", format="%.1f %%", width="small"),
            "Operational load": st.column_config.NumberColumn(
                "Load",
                format="%.1f %%",
                width="small",
                help="Operational load",
            ),
            "ROI": st.column_config.NumberColumn("ROI", format="%.1f %%", width="small"),
            "Decision": st.column_config.TextColumn("Decision", width="small"),
        },
    )


def section_header(kicker: str, title: str, text: str = "") -> None:
    render_html(
        f"""
        <div class="bds-section">
          <div class="bds-section__kicker">{escape(kicker)}</div>
          <div class="bds-section__title">{escape(title)}</div>
          <div class="bds-section__text">{escape(text)}</div>
        </div>
        """
    )


def metric_cards(cards: list[tuple[str, str, str, str]]) -> None:
    blocks = "".join(
        f"""
        <div class="bds-metric bds-metric--{tone}">
          <div class="bds-metric__label">{escape(label)}</div>
          <div class="bds-metric__value">{escape(value)}</div>
          <div class="bds-metric__note">{escape(note)}</div>
        </div>
        """
        for label, value, note, tone in cards
    )
    render_html(f'<div class="bds-metrics">{blocks}</div>')


def render_hero(title: str, text: str, eyebrow: str) -> None:
    render_html(
        f"""
        <div class="bds-hero">
          <div class="bds-hero__eyebrow">{escape(eyebrow)}</div>
          <div class="bds-hero__title">{escape(title)}</div>
          <div class="bds-hero__text">{escape(text)}</div>
        </div>
        """
    )


def render_user_profile() -> None:
    profile = st.session_state.setdefault(
        "user_profile",
        {
            "name": "Portfolio Manager",
            "email": "portfolio.manager@company.com",
            "role": "Investment Governance",
        },
    )
    name = str(profile.get("name", "Portfolio Manager"))
    email = str(profile.get("email", ""))
    role = str(profile.get("role", "Investment Governance"))

    with st.popover(f"👤  {name}", width="stretch"):
        render_html(
            f"""
            <div class="bds-account">
              <div class="bds-account__avatar">{escape(name[:1].upper() or "U")}</div>
              <div>
                <div class="bds-account__name">{escape(name)}</div>
                <div class="bds-account__role">{escape(role)}</div>
                <div class="bds-account__email">{escape(email)}</div>
              </div>
            </div>
            """
        )
        st.divider()
        with st.form("profile_form"):
            updated_name = st.text_input("Display name", value=name)
            updated_email = st.text_input("Email", value=email)
            updated_role = st.text_input("Role", value=role)
            if st.form_submit_button("Save profile", width="stretch"):
                st.session_state.user_profile = {
                    "name": updated_name.strip() or "Portfolio Manager",
                    "email": updated_email.strip(),
                    "role": updated_role.strip() or "Investment Governance",
                }
                st.rerun()


def render_topbar(page_label: str) -> None:
    left, right = st.columns([4.2, 2.4])
    with left:
        icon = NAVIGATION[page_label][0]
        render_html(
            f"""
            <div class="bds-topbar">
              <div>
                <div class="bds-workspace">Enterprise portfolio workspace</div>
                <div class="bds-page-name">{escape(icon)} {escape(page_label)}</div>
              </div>
            </div>
            """
        )
    with right:
        render_user_profile()


def render_sidebar() -> str:
    projects = load_projects()
    result = get_result()
    selected = result.total_items if result is not None else 0

    with st.sidebar:
        render_html(
            """
            <div class="bds-brand">
              <div class="bds-brand__row">
                <div class="bds-brand__mark">BD</div>
                <div>
                  <div class="bds-brand__name">Budget Decision</div>
                  <div class="bds-brand__sub">Enterprise Portfolio Intelligence</div>
                </div>
              </div>
              <div class="bds-brand__meta">
                <span>Decision workspace</span><span class="bds-live">● Live</span>
              </div>
            </div>
            """
        )
        render_html('<div class="bds-side-label">Navigation</div>')
        page = st.radio(
            "Navigation",
            list(NAVIGATION),
            format_func=lambda label: f"{NAVIGATION[label][0]}  {label}",
            label_visibility="collapsed",
            key="navigation",
        )
        render_html('<div class="bds-side-label">Portfolio status</div>')
        render_html(
            f"""
            <div class="bds-status">
              <div class="bds-status__top">
                <span class="bds-status__title">Current portfolio</span>
                <span class="bds-status__badge">{"Optimized" if result else "Ready"}</span>
              </div>
              <div class="bds-status__grid">
                <div><span class="bds-status__value">{len(projects)}</span><span class="bds-status__label">Projects</span></div>
                <div><span class="bds-status__value">{selected if result else "—"}</span><span class="bds-status__label">Selected</span></div>
              </div>
            </div>
            """
        )
        render_html('<div class="bds-side-footer">Version 2.0 · Local secure storage</div>')
    return page


def render_overview(projects: list[Project]) -> None:
    render_hero(
        "Portfolio intelligence for confident capital allocation",
        "A fast executive view of investment demand, expected margin, risk exposure and current allocation status.",
        "Executive decision cockpit",
    )
    if not projects:
        render_html('<div class="bds-empty"><strong>No portfolio data</strong>Import an Excel workbook from Portfolio data.</div>')
        return

    result = get_result()
    selected_ids = {item.id for item in result.selected_items} if result else set()
    total_cost = sum(project.cost for project in projects)
    total_margin = sum(project.margin for project in projects)
    average_risk = sum(project.risk for project in projects) / len(projects)
    roi = total_margin / total_cost * 100 if total_cost else 0.0

    metric_cards(
        [
            ("Available projects", str(len(projects)), "Active investment candidates", "accent"),
            ("Capital demand", fmt_money(total_cost), "Total requested investment", "accent"),
            ("Potential margin", fmt_money(total_margin), f"Portfolio ROI {roi:.1f}%", "positive"),
            ("Average risk", fmt_percent(average_risk), "Before portfolio optimization", "warning"),
        ]
    )

    df = projects_dataframe(projects, selected_ids)
    left, right = st.columns([1.35, 1])
    with left:
        scatter = px.scatter(
            df,
            x="Risk",
            y="Margin",
            size="Cost",
            color="Decision" if result else "Approach",
            hover_name="Project",
            hover_data={"Code": True, "Cost": ":,.0f", "ROI": ":.1f"},
            color_discrete_map={"Selected": SELECTED, "Available": REJECTED},
        )
        chart_layout(scatter, "Margin / risk positioning")
        st.plotly_chart(scatter, width="stretch", config=CHART_CONFIG, key="overview_scatter")
    with right:
        top = df.nlargest(min(10, len(df)), "ROI").sort_values("ROI")
        bar = px.bar(top, x="ROI", y="Project", orientation="h", color="ROI", color_continuous_scale=[REJECTED, ACCENT])
        bar.update_layout(coloraxis_showscale=False)
        chart_layout(bar, "Top projects by expected ROI")
        st.plotly_chart(bar, width="stretch", config=CHART_CONFIG, key="overview_roi")

    section_header("Portfolio register", "Investment candidates", "Fast, unstyled data grid for responsive navigation.")
    render_dataframe(df, key="overview_table")


def run_optimization(projects: list[Project], budget: float, algorithm: str, risk_aversion: float, iterations: int) -> Any:
    kwargs: dict[str, Any] = {}
    if algorithm == "monte_carlo":
        kwargs.update(iterations=iterations, seed=42)
    return BudgetService.optimize_portfolio(
        portfolio=Portfolio(projects=projects),
        budget=budget,
        optimizer_name=algorithm,
        risk_aversion=risk_aversion,
        **kwargs,
    )


def render_result_summary(projects: list[Project], result: Any) -> None:
    selected_ids = {item.id for item in result.selected_items}
    selected_projects = [project for project in projects if project.project_id in selected_ids]
    selected_cost = sum(project.cost for project in selected_projects)
    selected_margin = sum(project.margin for project in selected_projects)
    average_risk = sum(project.risk for project in selected_projects) / len(selected_projects) if selected_projects else 0.0
    budget = float(result.metadata.get("budget", 0.0))
    utilization = selected_cost / budget * 100 if budget else 0.0

    metric_cards(
        [
            ("Selected projects", str(len(selected_projects)), f"From {len(projects)} candidates", "accent"),
            ("Capital allocated", fmt_money(selected_cost), f"{utilization:.1f}% of approved budget", "accent"),
            ("Expected margin", fmt_money(selected_margin), "Actual business margin", "positive"),
            ("Average risk", fmt_percent(average_risk), "Selected portfolio exposure", "warning"),
        ]
    )

    st.plotly_chart(budget_gauge(selected_cost, budget), width="stretch", config=CHART_CONFIG, key="budget_gauge")
    allocation_df = projects_dataframe(projects, selected_ids)
    st.plotly_chart(
        allocation_chart(allocation_df, selected_ids),
        width="stretch",
        config=CHART_CONFIG,
        key="allocation_chart",
    )

    section_header("Selection rationale", "Why each project was kept or left out", "Reasons are derived from the approved budget and the risk-adjusted return.")
    st.dataframe(
        selection_rationale(projects, result),
        width="stretch",
        hide_index=True,
        key="rationale_table",
        column_config={
            "Cost": st.column_config.NumberColumn("Cost (€)", format="localized"),
            "Margin": st.column_config.NumberColumn("Margin (€)", format="localized"),
            "Risk": st.column_config.ProgressColumn("Risk", format="%.1f %%", min_value=0, max_value=100),
            "ROI": st.column_config.NumberColumn("ROI", format="%.1f %%"),
            "Why": st.column_config.TextColumn("Why", width="large"),
        },
    )

    if result.algorithm == "pareto" and result.pareto_front:
        render_pareto_section(projects, result, selected_ids)

    if result.algorithm == "monte_carlo":
        values = result.metadata.get("simulated_values", [])
        if values:
            distribution_tab, cumulative_tab = st.tabs(["Distribution", "Cumulative"])
            with distribution_tab:
                st.plotly_chart(
                    monte_carlo_distribution(values, result.total_value),
                    width="stretch",
                    config=CHART_CONFIG,
                    key="monte_carlo_result",
                )
            with cumulative_tab:
                st.plotly_chart(
                    monte_carlo_cdf(values, result.total_value),
                    width="stretch",
                    config=CHART_CONFIG,
                    key="monte_carlo_cdf",
                )
            st.caption(
                "Each sample is a random feasible portfolio within budget; values are risk-adjusted. "
                "The distribution shows how far the selected portfolio sits above random choices."
            )


def selection_rationale(projects: list[Project], result: Any) -> pd.DataFrame:
    """One row per project with a plain-language reason for its decision."""
    selected_ids = {item.id for item in result.selected_items}
    budget = float(result.metadata.get("budget", 0.0))
    risk_aversion = float(result.metadata.get("risk_aversion", 0.0))
    spent = sum(project.cost for project in projects if project.project_id in selected_ids)
    remaining = max(budget - spent, 0.0)

    def adjusted_return(project: Project) -> float:
        value = project.margin * (1 - risk_aversion * project.risk / 100)
        return value / project.cost if project.cost else math.inf

    cutoff = min(
        (adjusted_return(project) for project in projects if project.project_id in selected_ids),
        default=0.0,
    )

    rows: list[dict[str, Any]] = []
    for project in projects:
        chosen = project.project_id in selected_ids
        if chosen:
            why = f"Risk-adjusted return {adjusted_return(project):.2f}× on cost, fits the budget."
        elif project.cost > budget:
            why = "Cost exceeds the whole approved budget."
        elif project.cost > remaining:
            why = f"Does not fit the remaining budget ({fmt_money(remaining)} left)."
        elif adjusted_return(project) < cutoff:
            why = "Lower risk-adjusted return than the selected projects."
        else:
            why = "Fits the budget, but is not part of the best combination found."
        rows.append(
            {
                "Code": project.project_id,
                "Project": project.name,
                "Decision": "Selected" if chosen else "Not selected",
                "Cost": project.cost,
                "Margin": project.margin,
                "Risk": project.risk,
                "ROI": project.profitability * 100,
                "Why": why,
            }
        )
    frame = pd.DataFrame(rows)
    return frame.sort_values(["Decision", "ROI"], ascending=[False, False], ignore_index=True)


def render_pareto_section(projects: list[Project], result: Any, selected_ids: set[str]) -> None:
    front_df = pd.DataFrame(
        [
            {
                "Solution": f"S{index}",
                "Cost": solution["total_weight"],
                "Margin": solution["total_value"],
                "Average risk": solution.get("average_risk", 0.0),
                "Projects": ", ".join(item.id for item in solution["selected_items"]),
            }
            for index, solution in enumerate(result.pareto_front, start=1)
        ]
    )
    recommended = next(
        (
            position
            for position, solution in enumerate(result.pareto_front)
            if {item.id for item in solution["selected_items"]} == selected_ids
        ),
        None,
    )

    inspected: int | None = None
    try:
        for point in st.session_state["pareto_result"]["selection"]["points"]:
            if point.get("curve_number") == 0 and 0 <= point.get("point_index", -1) < len(front_df):
                inspected = int(point["point_index"])
                break
    except (KeyError, TypeError):
        inspected = None

    st.plotly_chart(
        pareto_chart(front_df, recommended, inspected),
        width="stretch",
        config=CHART_CONFIG,
        key="pareto_result",
        on_select="rerun",
        selection_mode="points",
    )
    st.caption("Click a bubble to inspect that portfolio. Bubble size is cost; the step line marks the efficient edge of risk vs margin.")

    if inspected is not None:
        solution = result.pareto_front[inspected]
        ids = {item.id for item in solution["selected_items"]}
        chosen_projects = [project for project in projects if project.project_id in ids]
        st.markdown(
            f"**{front_df.iloc[inspected]['Solution']}** · {len(chosen_projects)} projects · "
            f"cost {fmt_money(solution['total_weight'])} · margin {fmt_money(solution['total_value'])} · "
            f"average risk {fmt_percent(solution.get('average_risk', 0.0))}"
        )
        render_dataframe(projects_dataframe(chosen_projects, ids), key="pareto_inspected_table")


def render_optimize(projects: list[Project]) -> None:
    render_hero(
        "Build an investment recommendation",
        "Optimization runs only when you submit the form, eliminating unnecessary recalculation during every Streamlit rerun.",
        "Portfolio allocation",
    )
    if not projects:
        st.warning("Import portfolio data before running an optimization.")
        return

    total_cost = sum(project.cost for project in projects)
    default_budget = max(round(total_cost * 0.55, -3), 1_000.0)

    with st.form("optimization_form", border=True):
        cols = st.columns([1.25, 1, 1])
        budget = cols[0].number_input(
            "Approved budget (€)",
            min_value=0.0,
            value=float(default_budget),
            step=max(round(total_cost / 100, -2), 1_000.0),
        )
        algorithm_label = cols[1].selectbox("Optimization method", list(ALGORITHMS))
        risk_aversion = cols[2].slider(
            "Risk aversion",
            min_value=0.0,
            max_value=1.0,
            value=0.25,
            step=0.05,
            help="0 maximizes margin only; 1 applies the strongest risk penalty.",
        )
        iterations = 3_000
        if ALGORITHMS[algorithm_label] == "monte_carlo":
            iterations = st.slider("Monte Carlo iterations", 500, 20_000, 3_000, 500)
        submitted = st.form_submit_button("Run portfolio optimization", type="primary", width="stretch")

    if submitted:
        try:
            with st.spinner("Building the recommended portfolio…"):
                result = run_optimization(
                    projects,
                    budget,
                    ALGORITHMS[algorithm_label],
                    risk_aversion,
                    iterations,
                )
            st.session_state.pop("pareto_result", None)
            st.session_state.optimization_result = result
            st.session_state.optimization_time = datetime.now(timezone.utc).isoformat()
            st.session_state.optimization_config = {
                "algorithm_label": algorithm_label,
                "budget": budget,
                "risk_aversion": risk_aversion,
                "iterations": iterations if ALGORITHMS[algorithm_label] == "monte_carlo" else None,
            }
            st.success("Recommendation generated successfully.")
        except Exception as exc:
            st.error(f"Optimization failed: {exc}")

    result = get_result()
    if result is None:
        render_html('<div class="bds-empty"><strong>No recommendation yet</strong>Configure the portfolio and run the optimization.</div>')
        return

    section_header("Latest recommendation", "Optimized allocation", "The result is retained in session and reused across pages.")
    render_result_summary(projects, result)


def dataframe_to_projects(df: pd.DataFrame) -> tuple[list[Project], list[str]]:
    renamed: dict[object, str] = {}
    for column in df.columns:
        normalized = normalize_column(column)
        renamed[column] = COLUMN_ALIASES.get(normalized, normalized.replace(" ", "_"))
    normalized_df = df.rename(columns=renamed)

    missing = sorted(REQUIRED_COLUMNS - set(normalized_df.columns))
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))

    imported: list[Project] = []
    warnings: list[str] = []
    seen: set[str] = set()

    for row_number, (_, row) in enumerate(normalized_df.iterrows(), start=2):
        try:
            project_id = str(row["project_id"]).strip()
            if not project_id or project_id.casefold() in seen:
                raise ValueError("empty or duplicated project_id")
            project = Project(
                project_id=project_id,
                name=str(row["name"]).strip(),
                approach=str(row["approach"]).strip() or "Hybrid",
                cost=float(row["cost"]),
                margin=float(row["margin"]),
                risk=float(row["risk"]),
                operational_load=float(row.get("operational_load", 0.0) or 0.0),
            )
            ProjectValidator.validate_project(project)
            imported.append(project)
            seen.add(project_id.casefold())
        except Exception as exc:
            warnings.append(f"Row {row_number}: {exc}")
    return imported, warnings


@st.cache_data(show_spinner=False)
def workbook_sheet_names(file_bytes: bytes) -> list[str]:
    return pd.ExcelFile(BytesIO(file_bytes), engine="openpyxl").sheet_names


@st.cache_data(show_spinner=False)
def read_uploaded_table(file_bytes: bytes, filename: str, sheet_name: str | None) -> pd.DataFrame:
    buffer = BytesIO(file_bytes)
    if filename.lower().endswith(".csv"):
        return pd.read_csv(buffer)
    return pd.read_excel(buffer, sheet_name=sheet_name, engine="openpyxl")


@st.cache_data(show_spinner=False)
def excel_template() -> bytes:
    frame = pd.DataFrame(
        [
            {
                "project_id": "P001",
                "name": "Global finance transformation",
                "approach": "Agile",
                "cost": 120000,
                "margin": 185000,
                "risk": 24,
                "operational_load": 35,
            }
        ]
    )
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        frame.to_excel(writer, index=False, sheet_name="Projects")
    return output.getvalue()


@st.cache_data(show_spinner=False)
def export_projects_excel(rows: tuple[tuple[Any, ...], ...]) -> bytes:
    frame = pd.DataFrame(
        rows,
        columns=["project_id", "name", "approach", "cost", "margin", "risk", "operational_load"],
    )
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        frame.to_excel(writer, index=False, sheet_name="Projects")
    return output.getvalue()


def render_data(projects: list[Project]) -> None:
    render_hero(
        "Controlled portfolio data management",
        "Import Excel as the primary data source, validate every row, and persist a clean JSON portfolio for all optimization methods.",
        "Data governance",
    )

    import_tab, manual_tab, register_tab = st.tabs(["Import Excel", "Add project", "Portfolio register"])

    with import_tab:
        left, right = st.columns([1.4, 1])
        with left:
            uploaded = st.file_uploader("Excel workbook or CSV", type=["xlsx", "csv"])
        with right:
            st.download_button(
                "Download Excel template",
                data=excel_template(),
                file_name="portfolio_template.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch",
            )

        if uploaded is not None:
            file_bytes = uploaded.getvalue()
            sheet_name: str | None = None
            if uploaded.name.lower().endswith(".xlsx"):
                sheets = workbook_sheet_names(file_bytes)
                sheet_name = st.selectbox("Workbook sheet", sheets)
            imported_df = read_uploaded_table(file_bytes, uploaded.name, sheet_name)
            st.caption(f"{len(imported_df)} rows · {len(imported_df.columns)} columns detected")
            st.dataframe(imported_df.head(12), width="stretch", hide_index=True)

            mode = st.radio(
                "Import mode",
                ["Replace current portfolio", "Merge and update by project_id"],
                horizontal=True,
            )
            if st.button("Validate and import data", type="primary", width="stretch"):
                try:
                    imported_projects, warnings = dataframe_to_projects(imported_df)
                    if not imported_projects:
                        st.error("No valid projects were found in the uploaded file.")
                    else:
                        if mode.startswith("Replace"):
                            final_projects = imported_projects
                        else:
                            merged = {project.project_id.casefold(): project for project in projects}
                            for project in imported_projects:
                                merged[project.project_id.casefold()] = project
                            final_projects = list(merged.values())
                        save_projects(final_projects)
                        st.success(f"{len(imported_projects)} valid projects imported.")
                        if warnings:
                            with st.expander(f"Import warnings ({len(warnings)})"):
                                st.write("\n".join(f"- {warning}" for warning in warnings))
                        st.rerun()
                except Exception as exc:
                    st.error(f"Import failed: {exc}")

    with manual_tab:
        with st.form("new_project_form", clear_on_submit=True, border=True):
            row1 = st.columns([1, 2, 1])
            project_id = row1[0].text_input("Project ID", placeholder="P-2026-001")
            name = row1[1].text_input("Project name", placeholder="ERP modernization")
            approach = row1[2].selectbox("Approach", APPROACHES)
            row2 = st.columns(4)
            cost = row2[0].number_input("Cost (€)", min_value=0.0, step=5_000.0)
            margin = row2[1].number_input("Margin (€)", min_value=0.0, step=5_000.0)
            risk = row2[2].number_input("Risk (%)", min_value=0.0, max_value=100.0, value=20.0)
            load = row2[3].number_input("Load (%)", min_value=0.0, max_value=100.0, value=30.0)
            add_project = st.form_submit_button("Add project", type="primary", width="stretch")
        if add_project:
            try:
                new_project = Project(project_id, name, approach, cost, margin, risk, load)
                ProjectValidator.validate_project(new_project)
                if any(project.project_id.casefold() == new_project.project_id.casefold() for project in projects):
                    raise ValueError("This project ID already exists.")
                save_projects(projects + [new_project])
                st.success("Project added.")
                st.rerun()
            except Exception as exc:
                st.error(f"Unable to add project: {exc}")

    with register_tab:
        if not projects:
            st.info("The portfolio is empty.")
        else:
            render_dataframe(projects_dataframe(projects), key="register_table")
            rows = tuple(
                (
                    project.project_id,
                    project.name,
                    project.approach,
                    project.cost,
                    project.margin,
                    project.risk,
                    project.operational_load,
                )
                for project in projects
            )
            export_col, delete_col = st.columns([1, 1.4])
            export_col.download_button(
                "Export portfolio to Excel",
                data=export_projects_excel(rows),
                file_name="budget_portfolio.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch",
            )
            delete_ids = delete_col.multiselect(
                "Select projects to delete",
                options=[project.project_id for project in projects],
                placeholder="Choose project IDs",
            )
            if delete_ids and st.button("Delete selected projects", type="secondary"):
                delete_set = {value.casefold() for value in delete_ids}
                save_projects([project for project in projects if project.project_id.casefold() not in delete_set])
                st.rerun()


def render_report(projects: list[Project]) -> None:
    render_hero(
        "Decision-ready portfolio report",
        "A concise executive recommendation with transparent assumptions, selected initiatives and downloadable evidence.",
        "Investment governance",
    )
    result = get_result()
    if result is None:
        render_html('<div class="bds-empty"><strong>No decision report</strong>Run an optimization first.</div>')
        return

    render_result_summary(projects, result)
    selected_ids = {item.id for item in result.selected_items}
    selected_projects = [project for project in projects if project.project_id in selected_ids]
    config = st.session_state.get("optimization_config", {})
    timestamp = st.session_state.get("optimization_time", "")

    section_header("Executive rationale", "Recommendation narrative", "Automatically generated from the latest optimization run.")
    st.markdown(
        f"""
        The **{config.get('algorithm_label', result.algorithm)}** method recommends **{len(selected_projects)} project(s)**
        within an approved budget of **{fmt_money(float(result.metadata.get('budget', 0)))}**.
        The selected portfolio generates an expected margin of **{fmt_money(float(result.metadata.get('actual_total_margin', 0)))}**
        with an average risk of **{fmt_percent(float(result.metadata.get('average_risk', 0)))}**.
        """
    )

    payload = result.to_dict()
    payload["run_timestamp_utc"] = timestamp
    payload["configuration"] = config
    payload["selected_projects"] = [project.to_dict() for project in selected_projects]

    csv_data = projects_dataframe(selected_projects, selected_ids).to_csv(index=False).encode("utf-8-sig")
    json_data = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    col1, col2 = st.columns(2)
    col1.download_button("Download selected portfolio CSV", csv_data, "selected_portfolio.csv", "text/csv", width="stretch")
    col2.download_button("Download decision evidence JSON", json_data, "decision_evidence.json", "application/json", width="stretch")


def main() -> None:
    render_html(APP_CSS)
    projects = load_projects()
    page_label = render_sidebar()
    render_topbar(page_label)
    page = NAVIGATION[page_label][1]

    if page == "overview":
        render_overview(projects)
    elif page == "optimize":
        render_optimize(projects)
    elif page == "data":
        render_data(projects)
    elif page == "report":
        render_report(projects)

    render_html('<div class="bds-footer">Budget Decision System · Enterprise portfolio intelligence · Local data storage</div>')


if __name__ == "__main__":
    main()
