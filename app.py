"""
Budget Decision System — Interface Web (Streamlit).

Dashboard d'aide à la décision budgétaire destiné à une direction
financière : synthèse exécutive en un coup d'œil, puis niveaux de
détail croissants (simulation, portefeuille complet, journal
d'exécution de l'algorithme).
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from backend.models.portfolio import Portfolio
from backend.models.project import Project
from backend.repositories.project_repository import ProjectRepository
from backend.services.budget_service import BudgetService

# ==================================================================
# Design tokens
# ==================================================================

INK = "#10233F"
NAVY = "#1B3A63"
NAVY_LIGHT = "#3A5A8A"
BRONZE = "#9C7A3C"
BG = "#F5F6F8"
SURFACE = "#FFFFFF"
BORDER = "#E1E4EA"
SUCCESS = "#1E7145"
SUCCESS_BG = "#E7F3EC"
DANGER = "#B23A48"
DANGER_BG = "#FBEAEC"
MUTED = "#5B6472"

DECISION_RETAINED = "Retenu"
DECISION_REJECTED = "Non retenu"

APPROACHES = ("Agile", "Waterfall", "Scrum", "Kanban", "Hybride")

ALGORITHM_LABELS = {
    "knapsack": "Knapsack",
    "greedy": "Greedy",
    "pareto": "Pareto",
    "monte_carlo": "Monte Carlo",
}
ALGORITHM_MAP = {v: k for k, v in ALGORITHM_LABELS.items()}


# ==================================================================
# Configuration de page
# ==================================================================

st.set_page_config(
    page_title="Budget Decision System",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_css() -> None:
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
    color: {INK};
}}

.stApp {{
    background-color: {BG};
}}

h1, h2, h3 {{
    font-family: 'Fraunces', serif;
    font-weight: 600;
    color: {INK};
    letter-spacing: -0.01em;
}}

[data-testid="stSidebar"] {{
    background-color: {SURFACE};
    border-right: 1px solid {BORDER};
}}

[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {{
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: {MUTED};
}}

/* -------- En-tête -------- */
.bds-eyebrow {{
    font-family: 'Inter', sans-serif;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    color: {BRONZE};
    margin-bottom: 0.2rem;
}}
.bds-subtitle {{
    color: {MUTED};
    font-size: 0.95rem;
    margin-top: -0.4rem;
}}

/* -------- Bandeau KPI -------- */
.kpi-strip {{
    display: flex;
    gap: 0;
    border-top: 2px solid {INK};
    border-bottom: 1px solid {BORDER};
    margin: 1.1rem 0 1.6rem 0;
}}
.kpi-card {{
    flex: 1;
    padding: 0.9rem 1.2rem;
    border-right: 1px solid {BORDER};
}}
.kpi-card:last-child {{ border-right: none; }}
.kpi-label {{
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: {MUTED};
    margin-bottom: 0.35rem;
}}
.kpi-value {{
    font-family: 'IBM Plex Mono', monospace;
    font-variant-numeric: tabular-nums;
    font-size: 1.55rem;
    font-weight: 600;
    color: {INK};
    line-height: 1.1;
}}
.kpi-value-sub {{
    font-size: 0.95rem;
    font-weight: 400;
    color: {MUTED};
}}
.kpi-delta {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.78rem;
    margin-top: 0.3rem;
    font-weight: 500;
}}
.kpi-delta--pos {{ color: {SUCCESS}; }}
.kpi-delta--warn {{ color: {BRONZE}; }}
.kpi-delta--neg {{ color: {DANGER}; }}

/* -------- Section dividers -------- */
.bds-section-label {{
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: {MUTED};
    border-bottom: 1px solid {BORDER};
    padding-bottom: 0.4rem;
    margin: 1.4rem 0 0.8rem 0;
}}

/* -------- Badges de décision -------- */
.bds-badge {{
    display: inline-block;
    font-family: 'Inter', sans-serif;
    font-size: 0.72rem;
    font-weight: 600;
    padding: 0.15rem 0.55rem;
    border-radius: 3px;
    letter-spacing: 0.02em;
}}
.bds-badge--retained {{ background-color: {SUCCESS_BG}; color: {SUCCESS}; }}
.bds-badge--rejected {{ background-color: {DANGER_BG}; color: {DANGER}; }}

/* -------- Boutons -------- */
div.stButton > button, div.stDownloadButton > button {{
    background-color: {NAVY};
    color: {SURFACE};
    border: none;
    border-radius: 4px;
    font-weight: 500;
}}
div.stButton > button:hover, div.stDownloadButton > button:hover {{
    background-color: {BRONZE};
    color: {SURFACE};
}}

/* -------- Métriques natives restants -------- */
div[data-testid="stMetricValue"] {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.4rem;
}}

/* -------- DataFrames -------- */
[data-testid="stDataFrame"] {{
    border: 1px solid {BORDER};
}}

hr {{ border-color: {BORDER}; }}
</style>
""",
        unsafe_allow_html=True,
    )


# ==================================================================
# Formatage
# ==================================================================

def fmt_money(value: float) -> str:
    return f"{value:,.0f} €".replace(",", "\u202f")


def fmt_percent(value: float) -> str:
    return f"{value:.2f} %"


# ==================================================================
# Chargement des données
# ==================================================================

@st.cache_data(ttl=60)
def load_projects() -> list[Project]:
    repository = ProjectRepository()
    return repository.load_all()


def projects_to_dataframe(
    projects: list[Project],
    selected_ids: set[str],
) -> pd.DataFrame:
    rows = [
        {
            "Code": p.project_id,
            "Nom": p.name,
            "Approche": p.approach,
            "Coût (€)": p.cost,
            "Marge (€)": p.margin,
            "Risque (%)": p.risk,
            "Rentabilité": p.margin / p.cost if p.cost > 0 else 0.0,
            "Décision": DECISION_RETAINED if p.project_id in selected_ids else DECISION_REJECTED,
        }
        for p in projects
    ]
    return pd.DataFrame(rows)


# ==================================================================
# Composants UI
# ==================================================================

def kpi_card_html(label: str, value: str, delta: str = "", delta_class: str = "") -> str:
    delta_html = f'<div class="kpi-delta {delta_class}">{delta}</div>' if delta else ""
    return f"""
<div class="kpi-card">
    <div class="kpi-label">{label}</div>
    <div class="kpi-value">{value}</div>
    {delta_html}
</div>
"""


def render_kpi_strip(cards_html: list[str]) -> None:
    st.markdown(f'<div class="kpi-strip">{"".join(cards_html)}</div>', unsafe_allow_html=True)


def render_section_label(text: str) -> None:
    st.markdown(f'<div class="bds-section-label">{text}</div>', unsafe_allow_html=True)


def render_badge(text: str) -> str:
    css_class = "bds-badge--retained" if text == DECISION_RETAINED else "bds-badge--rejected"
    return f'<span class="bds-badge {css_class}">{text}</span>'


def style_projects_table(df: pd.DataFrame) -> "pd.io.formats.style.Styler":
    """
    Applique le style de manière rétrocompatible (Pandas 1.x et 2.x) 
    et défensive contre les colonnes absentes.
    """
    format_rules = {}
    if "Coût (€)" in df.columns:
        format_rules["Coût (€)"] = lambda v: fmt_money(v) if isinstance(v, (int, float)) else v
    if "Marge (€)" in df.columns:
        format_rules["Marge (€)"] = lambda v: fmt_money(v) if isinstance(v, (int, float)) else v
    if "Risque (%)" in df.columns:
        format_rules["Risque (%)"] = lambda v: fmt_percent(v) if isinstance(v, (int, float)) else v
    if "Rentabilité" in df.columns:
        format_rules["Rentabilité"] = "{:.2f}"

    styler = df.style.format(format_rules, na_rep="")

    if "Coût (€)" in df.columns:
        styler = styler.bar(subset=["Coût (€)"], color=NAVY_LIGHT, vmin=0)
    if "Marge (€)" in df.columns:
        styler = styler.bar(subset=["Marge (€)"], color=SUCCESS, vmin=0)
    if "Risque (%)" in df.columns:
        styler = styler.background_gradient(subset=["Risque (%)"], cmap="Reds")
        
    if "Décision" in df.columns:
        def style_func(v):
            if v == DECISION_RETAINED:
                return f"background-color: {SUCCESS_BG}; color: {SUCCESS}; font-weight: 600;"
            return f"background-color: {DANGER_BG}; color: {DANGER}; font-weight: 600;"

        # Gestion adaptative de la version de Pandas (map vs applymap)
        if hasattr(styler, "map"):
            styler = styler.map(style_func, subset=["Décision"])
        else:
            styler = styler.applymap(style_func, subset=["Décision"])
            
    return styler


# ==================================================================
# Graphiques
# ==================================================================

def apply_base_layout(fig: go.Figure, title: str, height: int = 520) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        title=dict(text=title, x=0.02, xanchor="left", font=dict(family="Fraunces, serif", size=18, color=INK)),
        font=dict(family="Inter, sans-serif", color=INK),
        height=height,
        margin=dict(l=40, r=30, t=60, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor=SURFACE,
        paper_bgcolor=SURFACE,
    )
    return fig


def build_quadrant_scatter(df: pd.DataFrame) -> go.Figure:
    median_risk = df["Risque (%)"].median() if "Risque (%)" in df.columns and not df.empty else 50
    median_margin = df["Marge (€)"].median() if "Marge (€)" in df.columns and not df.empty else 50000

    fig = go.Figure()

    for decision, color in ((DECISION_RETAINED, SUCCESS), (DECISION_REJECTED, MUTED)):
        subset = df[df["Décision"] == decision]
        if subset.empty:
            continue
        fig.add_trace(
            go.Scatter(
                x=subset["Risque (%)"] if "Risque (%)" in subset.columns else [0]*len(subset),
                y=subset["Marge (€)"] if "Marge (€)" in subset.columns else [0]*len(subset),
                mode="markers",
                name=decision,
                marker=dict(
                    size=(subset["Coût (€)"] / max(df["Coût (€)"].max(), 1)) * 32 + 10 if "Coût (€)" in subset.columns else 12,
                    color=color,
                    line=dict(color=INK, width=1),
                    opacity=0.88,
                ),
                text=subset["Nom"],
                customdata=subset[["Code", "Approche", "Coût (€)"]] if all(c in subset.columns for c in ["Code", "Approche", "Coût (€)"]) else None,
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    "Marge : %{y:,.0f} €<br>"
                    "Risque : %{x:.2f}%<extra></extra>"
                ),
            )
        )

    fig.add_vline(x=median_risk, line_dash="dot", line_color=BORDER, line_width=1.5)
    fig.add_hline(y=median_margin, line_dash="dot", line_color=BORDER, line_width=1.5)

    annotations = [
        ("Quick wins", "paper", 0.02, 0.98, "left", "top"),
        ("Paris stratégiques", "paper", 0.98, 0.98, "right", "top"),
        ("À reconsidérer", "paper", 0.02, 0.02, "left", "bottom"),
        ("Risque non rémunéré", "paper", 0.98, 0.02, "right", "bottom"),
    ]
    for label, ref, x, y, ha, va in annotations:
        fig.add_annotation(
            xref=ref, yref=ref, x=x, y=y, text=label, showarrow=False,
            font=dict(size=10.5, color=MUTED), xanchor=ha, yanchor=va,
        )

    fig.update_xaxes(title="Risque (%)", gridcolor=BORDER)
    fig.update_yaxes(title="Marge estimée (€)", gridcolor=BORDER, tickformat=",.0f")

    return apply_base_layout(fig, "Cartographie marge / risque (taille = coût)")


def build_budget_bar(used: float, budget: float) -> go.Figure:
    remaining = max(budget - used, 0)
    overshoot = max(used - budget, 0)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=["Budget"], x=[min(used, budget)], name="Utilisé", orientation="h",
            marker_color=NAVY, hovertemplate="Utilisé : %{x:,.0f} €<extra></extra>",
        )
    )
    if remaining > 0:
        fig.add_trace(
            go.Bar(
                y=["Budget"], x=[remaining], name="Disponible", orientation="h",
                marker_color=BORDER, hovertemplate="Disponible : %{x:,.0f} €<extra></extra>",
            )
        )
    if overshoot > 0:
        fig.add_trace(
            go.Bar(
                y=["Budget"], x=[overshoot], name="Dépassement", orientation="h",
                marker_color=DANGER, hovertemplate="Dépassement : %{x:,.0f} €<extra></extra>",
            )
        )

    fig.update_layout(barmode="stack")
    fig.update_xaxes(title="€", gridcolor=BORDER, tickformat=",.0f")
    fig.update_yaxes(visible=False)
    return apply_base_layout(fig, "Consommation du budget", height=200)


def build_composition_donut(selected_df: pd.DataFrame) -> go.Figure:
    composition = selected_df.groupby("Approche")["Coût (€)"].sum().reset_index()
    palette = [NAVY, BRONZE, SUCCESS, NAVY_LIGHT, MUTED]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=composition["Approche"],
                values=composition["Coût (€)"],
                hole=0.62,
                marker=dict(colors=palette, line=dict(color=SURFACE, width=2)),
                textinfo="label+percent",
                hovertemplate="%{label} : %{value:,.0f} €<extra></extra>",
            )
        ]
    )
    return apply_base_layout(fig, "Répartition du budget retenu par approche", height=420)


def build_pareto_chart(pareto_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure(
        data=[
            go.Scatter(
                x=pareto_df["Coût total (€)"],
                y=pareto_df["Valeur totale (€)"],
                mode="markers+lines",
                marker=dict(size=12, color=BRONZE, line=dict(color=INK, width=1)),
                line=dict(color=BORDER, dash="dot"),
                text=pareto_df["Solution"],
                customdata=pareto_df["Projets"] if "Projets" in pareto_df.columns else None,
                hovertemplate=(
                    "<b>%{text}</b><br>Coût : %{x:,.0f} €<br>Valeur : %{y:,.0f} €<extra></extra>"
                ),
            )
        ]
    )
    fig.update_xaxes(title="Coût total (€)", gridcolor=BORDER, tickformat=",.0f")
    fig.update_yaxes(title="Valeur totale (€)", gridcolor=BORDER, tickformat=",.0f")
    return apply_base_layout(fig, "Front de Pareto — solutions non dominées")


def build_histogram(values: list[float], label: str, color: str) -> go.Figure:
    fig = go.Figure(
        data=[go.Histogram(x=values, nbinsx=30, marker_color=color, opacity=0.85)]
    )
    fig.update_xaxes(title=label, gridcolor=BORDER, tickformat=",.0f")
    fig.update_yaxes(title="Fréquence", gridcolor=BORDER)
    return apply_base_layout(fig, f"Distribution simulée — {label}", height=420)


# ==================================================================
# Sidebar
# ==================================================================

def render_sidebar(projects: list[Project]) -> dict[str, Any]:
    st.sidebar.markdown("## Configuration")

    total_cost = sum(p.cost for p in projects)
    max_budget = max(int(total_cost * 1.20), 1) if total_cost > 0 else 1_000_000
    default_budget = max(int(total_cost * 0.50), 1) if total_cost > 0 else 500_000

    budget = st.sidebar.slider(
        "Budget maximum (€)", min_value=0, max_value=max_budget,
        value=default_budget, step=5000,
    )

    st.sidebar.markdown("---")
    col_a, col_b = st.sidebar.columns(2)
    col_a.metric("Projets", len(projects))
    col_b.metric("Coût dispo.", fmt_money(total_cost))

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Algorithme d'optimisation")

    algorithm_label = st.sidebar.selectbox(
        "Choisir un algorithme", list(ALGORITHM_LABELS.values()), index=0,
        label_visibility="collapsed",
    )
    optimizer_name = ALGORITHM_MAP[algorithm_label]

    optimize_kwargs: dict[str, object] = {}
    if optimizer_name == "monte_carlo":
        st.sidebar.markdown("**Paramètres Monte Carlo**")
        iterations = st.sidebar.number_input(
            "Nombre d'itérations", min_value=100, max_value=50000, value=5000, step=100,
        )
        seed = st.sidebar.number_input("Seed aléatoire", min_value=0, value=42, step=1)
        optimize_kwargs["iterations"] = int(iterations)
        optimize_kwargs["seed"] = int(seed)

    st.sidebar.markdown("---")
    with st.sidebar.expander("➕ Ajouter un projet"):
        render_add_project_form(projects)

    return {
        "budget": budget,
        "optimizer_name": optimizer_name,
        "algorithm_label": algorithm_label,
        "optimize_kwargs": optimize_kwargs,
    }


def render_add_project_form(projects: list[Project]) -> None:
    with st.form("add_project_form", clear_on_submit=True):
        project_id = st.text_input("Code Projet")
        name = st.text_input("Nom du projet")
        approach = st.selectbox("Approche", APPROACHES)
        cost = st.number_input("Coût estimé (€)", min_value=0.0, step=1000.0)
        margin = st.number_input("Marge estimée (€)", min_value=0.0, step=1000.0)
        risk = st.slider("Risque (%)", min_value=0, max_value=100, value=20)
        submitted = st.form_submit_button("Ajouter le projet")

    if not submitted:
        return

    if not project_id.strip() or not name.strip():
        st.error("Le code projet et le nom sont obligatoires.")
        return

    if any(p.project_id == project_id.strip() for p in projects):
        st.error("Ce code projet existe déjà.")
        return

    repository = ProjectRepository()
    current_projects = repository.load_all()
    current_projects.append(
        Project(
            project_id=project_id.strip(), name=name.strip(), approach=approach,
            cost=cost, margin=margin, risk=risk,
        )
    )
    repository.save_all(current_projects)

    st.success("Projet ajouté avec succès.")
    st.cache_data.clear()
    st.rerun()


# ==================================================================
# Application Main Execution
# ==================================================================

def main() -> None:
    inject_css()

    projects = load_projects()

    st.markdown('<div class="bds-eyebrow">Direction financière — Aide à la décision</div>', unsafe_allow_html=True)
    st.title("Budget Decision System")
    st.markdown(
        '<div class="bds-subtitle">Sélection optimale du portefeuille de projets '
        "sous contrainte budgétaire — arbitrage marge / risque.</div>",
        unsafe_allow_html=True,
    )

    if not projects:
        st.warning("Aucun projet n'a été trouvé dans la base. "
                    "Ajoutez un premier projet depuis le panneau de configuration.")
        render_sidebar(projects)
        st.stop()

    config = render_sidebar(projects)
    budget = config["budget"]
    optimizer_name = config["optimizer_name"]
    algorithm_label = config["algorithm_label"]

    portfolio = Portfolio(projects=projects)

    try:
        # Appel statique conforme à l'architecture immuable du backend
        result = BudgetService.optimize_portfolio(
            portfolio=portfolio, budget=budget, optimizer_name=optimizer_name,
            **config["optimize_kwargs"],
        )
    except Exception as exc:
        st.error(f"Échec de l'optimisation : {exc}")
        st.stop()

    selected_ids = {item.id for item in result.selected_items}
    selected_projects = [p for p in projects if p.project_id in selected_ids]

    df = projects_to_dataframe(projects, selected_ids)
    selected_df = df[df["Décision"] == DECISION_RETAINED]

    selected_cost = sum(p.cost for p in selected_projects)
    selected_margin = sum(p.margin for p in selected_projects)
    average_risk = (
        sum(p.risk for p in selected_projects) / len(selected_projects)
        if selected_projects else 0.0
    )
    roi = (selected_margin / selected_cost * 100) if selected_cost > 0 else 0.0
    usage_rate = (selected_cost / budget * 100) if budget > 0 else 0.0

    # ---------------------------------------------------------
    # Bandeau KPI
    # ---------------------------------------------------------
    usage_class = "kpi-delta--pos" if usage_rate <= 100 else "kpi-delta--neg"
    render_kpi_strip(
        [
            kpi_card_html(
                "Projets retenus", f"{len(selected_projects)}"
                f'<span class="kpi-value-sub"> / {len(projects)}</span>',
            ),
            kpi_card_html(
                "Budget utilisé", fmt_money(selected_cost),
                f"{usage_rate:.1f} % du budget alloué", usage_class,
            ),
            kpi_card_html(
                "Marge totale", fmt_money(selected_margin),
                "▲ générée par la sélection", "kpi-delta--pos",
            ),
            kpi_card_html(
                "Risque moyen", fmt_percent(average_risk),
                ("Maîtrisé" if average_risk <= 35 else "À surveiller"),
                "kpi-delta--pos" if average_risk <= 35 else "kpi-delta--warn",
            ),
            kpi_card_html("ROI moyen", fmt_percent(roi)),
        ]
    )

    # ---------------------------------------------------------
    # Onglets Métier
    # ---------------------------------------------------------
    tab_exec, tab_sim, tab_portfolio, tab_journal = st.tabs(
        ["Vue exécutive", "Simulation", "Portefeuille", "Journal d'exécution"]
    )

    with tab_exec:
        render_section_label("Consommation budgétaire")
        st.plotly_chart(build_budget_bar(selected_cost, budget), use_container_width=True, config={"displayModeBar": False})

        col_left, col_right = st.columns([1.4, 1])
        with col_left:
            render_section_label("Arbitrage marge / risque")
            st.plotly_chart(build_quadrant_scatter(df), use_container_width=True)
        with col_right:
            render_section_label("Composition du portefeuille retenu")
            if not selected_df.empty:
                st.plotly_chart(build_composition_donut(selected_df), use_container_width=True)
            else:
                st.info("Aucun projet retenu pour ce budget.")

    with tab_sim:
        if optimizer_name == "pareto" and result.pareto_front:
            render_section_label("Front de Pareto")
            pareto_rows = []
            for idx, solution in enumerate(result.pareto_front, start=1):
                item_ids = [item.id for item in solution["selected_items"]]
                pareto_rows.append(
                    {
                        "Solution": f"S{idx}",
                        "Coût total (€)": solution["total_weight"],
                        "Valeur totale (€)": solution["total_value"],
                        "Nb projets": len(solution["selected_items"]),
                        "Projets": ", ".join(item_ids),
                    }
                )
            pareto_df = pd.DataFrame(pareto_rows)
            st.plotly_chart(build_pareto_chart(pareto_df), use_container_width=True)
            st.dataframe(pareto_df, use_container_width=True, hide_index=True)

        elif optimizer_name == "monte_carlo":
            simulated_values = result.metadata.get("simulated_values", [])
            simulated_weights = result.metadata.get("simulated_weights", [])

            col1, col2 = st.columns(2)
            if simulated_values:
                with col1:
                    render_section_label("Distribution des marges simulées")
                    st.plotly_chart(build_histogram(simulated_values, "Marge simulée (€)", NAVY), use_container_width=True)
            if simulated_weights:
                with col2:
                    render_section_label("Distribution des budgets consommés")
                    st.plotly_chart(build_histogram(simulated_weights, "Budget consommé (€)", BRONZE), use_container_width=True)

        else:
            st.info(
                "La vue de simulation détaillée est disponible pour les algorithmes "
                "**Pareto** (front des solutions non dominées) et **Monte Carlo** "
                "(distribution probabiliste). Sélectionnez l'un de ces algorithmes "
                "dans le panneau de configuration."
            )

        render_section_label("Classement par rentabilité (marge / coût)")
        ranking_df = df.sort_values("Rentabilité", ascending=False).reset_index(drop=True)
        
        # Sélection sécurisée des colonnes pour éviter tout KeyError
        cols_simulation = [c for c in ["Code", "Nom", "Approche", "Coût (€)", "Marge (€)", "Rentabilité", "Décision"] if c in ranking_df.columns]
        st.dataframe(
            style_projects_table(ranking_df[cols_simulation]),
            use_container_width=True, hide_index=True,
        )

    with tab_portfolio:
        render_section_label(f"Portefeuille complet ({len(projects)} projets)")
        # Utilisation de errors="ignore" pour blinder la suppression de colonne
        st.dataframe(style_projects_table(df.drop(columns=["Rentabilité"], errors="ignore")), use_container_width=True, hide_index=True)

        st.download_button(
            "Exporter le portefeuille (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name=f"budget_decision_system_{datetime.now():%Y%m%d_%H%M}.csv",
            mime="text/csv",
        )

    with tab_journal:
        render_section_label("Paramètres d'exécution")
        st.markdown(
            f"- **Algorithme :** {algorithm_label}\n"
            f"- **Budget maximum :** {fmt_money(budget)}\n"
            f"- **Projets sélectionnés :** {len(selected_projects)} / {len(projects)}\n"
            f"- **Horodatage :** {datetime.now():%d/%m/%Y %H:%M}"
        )

        metadata_rows = [
            {"Indicateur": key, "Valeur": value}
            for key, value in (result.metadata or {}).items()
            if key not in {"simulated_values", "simulated_weights"}
        ]
        if metadata_rows:
            render_section_label("Métadonnées de l'optimiseur")
            st.dataframe(pd.DataFrame(metadata_rows), use_container_width=True, hide_index=True)

        if selected_projects:
            render_section_label("Détail des projets retenus")
            # Sécurisation complète de l'affichage du sous-ensemble
            st.dataframe(
                style_projects_table(selected_df.drop(columns=["Rentabilité"], errors="ignore")),
                use_container_width=True, hide_index=True,
            )

    st.divider()
    st.markdown(
        f"**Synthèse** — l'algorithme **{algorithm_label}** retient "
        f"**{len(selected_projects)} projet(s)** pour une marge totale de "
        f"**{fmt_money(selected_margin)}**, soit un usage de "
        f"**{usage_rate:.1f}%** du budget alloué."
    )


if __name__ == "__main__":
    main()