"""Plotly figures for the Budget Decision System.

Colour meaning is fixed across the app: green = selected, gray = not selected,
blue = neutral/accent, red = risk.
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np
import pandas as pd
import plotly.graph_objects as go

SELECTED = "#16845f"
REJECTED = "#b4bfcb"
ACCENT = "#4f6ef7"
RISK = "#c24656"
INK = "#102235"
MUTED = "#66778a"

CHART_CONFIG: dict[str, Any] = {
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
    "toImageButtonOptions": {"format": "png", "scale": 2},
}


def chart_layout(fig: go.Figure, title: str, height: int = 410) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        title=dict(text=title, x=0.02, xanchor="left", font=dict(size=17, color=INK)),
        height=height,
        margin=dict(l=30, r=20, t=58, b=30),
        font=dict(family="Inter, Arial, sans-serif", color="#31465b"),
        legend=dict(orientation="h", y=1.08, x=1, xanchor="right"),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
    )
    fig.update_xaxes(gridcolor="#e8edf3", zeroline=False)
    fig.update_yaxes(gridcolor="#e8edf3", zeroline=False)
    return fig


def _eur(value: float) -> str:
    return f"{value:,.0f} €".replace(",", " ")


def budget_gauge(used: float, budget: float) -> go.Figure:
    """Bullet gauge of allocated capital against the approved budget."""
    share = used / budget * 100 if budget else 0.0
    fig = go.Figure(
        go.Indicator(
            mode="number+gauge",
            value=used,
            number=dict(suffix=" €", valueformat=",.0f", font=dict(size=20, color=INK)),
            title=dict(
                text=(
                    "Budget used"
                    f"<br><span style='font-size:.72em;color:{MUTED}'>"
                    f"{share:.0f} % of {_eur(budget)}</span>"
                ),
                font=dict(size=14, color=INK),
            ),
            # Leave room on the right for the value label so it never collides
            # with the budget threshold line.
            domain=dict(x=[0.2, 0.8], y=[0.15, 0.85]),
            gauge=dict(
                shape="bullet",
                axis=dict(range=[0, max(budget, used, 1.0)], tickformat=",.0f"),
                bar=dict(color=SELECTED, thickness=0.6),
                bgcolor="#eef2f7",
                borderwidth=0,
                threshold=dict(line=dict(color=INK, width=3), thickness=0.85, value=budget),
            ),
        )
    )
    fig.update_layout(
        height=130,
        margin=dict(l=10, r=30, t=10, b=10),
        paper_bgcolor="#ffffff",
        font=dict(family="Inter, Arial, sans-serif"),
    )
    return fig


def allocation_chart(df: pd.DataFrame, selected_ids: set[str]) -> go.Figure:
    """Horizontal margin bars: selected projects in green, the rest in gray."""
    frame = df.copy()
    frame["Label"] = frame["Code"].astype(str) + " · " + frame["Project"].astype(str)
    frame = frame.sort_values("Margin", ascending=True)
    chosen = frame["Code"].isin(selected_ids)

    fig = go.Figure()
    for name, mask, colour in (
        ("Selected", chosen, SELECTED),
        ("Not selected", ~chosen, REJECTED),
    ):
        part = frame[mask]
        if part.empty:
            continue
        fig.add_bar(
            x=part["Margin"],
            y=part["Label"],
            orientation="h",
            name=name,
            marker_color=colour,
            text=[_eur(value) for value in part["Margin"]],
            textposition="outside",
            cliponaxis=False,
            customdata=part[["Cost", "Risk", "ROI"]].to_numpy(),
            hovertemplate=(
                "<b>%{y}</b><br>Margin: %{x:,.0f} €<br>Cost: %{customdata[0]:,.0f} €"
                "<br>Risk: %{customdata[1]:.1f} %<br>ROI: %{customdata[2]:.1f} %"
                f"<extra>{name}</extra>"
            ),
        )
    fig.update_yaxes(categoryorder="array", categoryarray=list(frame["Label"]))
    # Pad the axis so the outside value label of the longest bar is not clipped.
    top = float(frame["Margin"].max()) if len(frame) else 1.0
    fig.update_xaxes(
        title_text="Expected margin (€)",
        tickformat=",.0f",
        range=[0, top * 1.25],
    )
    fig.update_layout(barmode="overlay", bargap=0.28)
    count = int(chosen.sum())
    height = max(320, 90 + 36 * len(frame))
    chart_layout(fig, f"{count} of {len(frame)} projects selected", height=height)
    # Keep the legend in its own band above the plot so it never covers a bar.
    fig.update_layout(
        margin=dict(l=30, r=20, t=90, b=30),
        legend=dict(orientation="h", y=1.0, yanchor="bottom", x=1, xanchor="right"),
    )
    return fig


def _front_envelope(risks: Sequence[float], margins: Sequence[float]) -> tuple[list[float], list[float]]:
    """2-D non-dominated points (lower risk, higher margin) as a step line."""
    order = sorted(range(len(risks)), key=lambda i: (risks[i], -margins[i]))
    xs: list[float] = []
    ys: list[float] = []
    best = float("-inf")
    for index in order:
        if margins[index] > best + 1e-9:
            xs.append(risks[index])
            ys.append(margins[index])
            best = margins[index]
    return xs, ys


def pareto_chart(
    front: pd.DataFrame,
    recommended: int | None,
    inspected: int | None = None,
) -> go.Figure:
    """Pareto alternatives: risk vs margin, bubble size = cost.

    Trace 0 holds every solution so click selection maps to the row position.
    """
    cost = front["Cost"].to_numpy(dtype=float)
    span = cost.max() - cost.min()
    sizes = 11 + 24 * (cost - cost.min()) / span if span > 0 else np.full(len(cost), 18.0)

    fig = go.Figure()
    fig.add_scatter(
        x=front["Average risk"],
        y=front["Margin"],
        mode="markers",
        name="Alternatives",
        marker=dict(size=sizes, color=ACCENT, opacity=0.55, line=dict(color="#ffffff", width=1)),
        customdata=front[["Solution", "Cost", "Projects"]].to_numpy(),
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>Margin: %{y:,.0f} €<br>Average risk: %{x:.1f} %"
            "<br>Cost: %{customdata[1]:,.0f} €<br>%{customdata[2]}<extra></extra>"
        ),
    )

    xs, ys = _front_envelope(list(front["Average risk"]), list(front["Margin"]))
    if len(xs) > 1:
        fig.add_scatter(
            x=xs,
            y=ys,
            mode="lines",
            name="Efficient edge",
            line=dict(color=ACCENT, width=2, shape="hv"),
            hoverinfo="skip",
        )

    for position, label, symbol, colour, size in (
        (recommended, "Recommended", "star", SELECTED, 22),
        (inspected, "Inspected", "circle-open", RISK, 30),
    ):
        if position is None or not 0 <= position < len(front):
            continue
        row = front.iloc[position]
        fig.add_scatter(
            x=[row["Average risk"]],
            y=[row["Margin"]],
            mode="markers",
            name=label,
            marker=dict(size=size, symbol=symbol, color=colour, line=dict(color=colour, width=3)),
            hoverinfo="skip",
        )

    fig.update_xaxes(title_text="Average risk (%)", ticksuffix=" %")
    fig.update_yaxes(title_text="Expected margin (€)", tickformat=",.0f")
    fig.update_layout(clickmode="event+select")
    return chart_layout(fig, f"{len(front)} non-dominated portfolio alternatives", height=460)


def _vline(fig: go.Figure, value: float, top: float, name: str, colour: str, dash: str) -> None:
    fig.add_scatter(
        x=[value, value],
        y=[0, top],
        mode="lines",
        name=f"{name} · {_eur(value)}",
        line=dict(color=colour, width=2.5, dash=dash),
        hoverinfo="skip",
    )


def monte_carlo_distribution(values: Sequence[float], best_value: float) -> go.Figure:
    """Histogram of randomly drawn feasible portfolios with reference lines."""
    data = np.asarray(values, dtype=float)
    counts, edges = np.histogram(data, bins=30)
    centers = (edges[:-1] + edges[1:]) / 2
    top = float(counts.max()) * 1.1 if counts.size else 1.0

    fig = go.Figure()
    fig.add_bar(
        x=centers,
        y=counts,
        width=np.diff(edges),
        name="Random portfolios",
        marker=dict(color=ACCENT, opacity=0.7, line=dict(color="#ffffff", width=1)),
        hovertemplate="Value ≈ %{x:,.0f} €<br>%{y} portfolios<extra></extra>",
    )
    _vline(fig, float(data.mean()), top, "Mean", MUTED, "dot")
    _vline(fig, float(np.percentile(data, 50)), top, "Median", INK, "dash")
    _vline(fig, float(np.percentile(data, 90)), top, "P90", RISK, "dash")
    _vline(fig, best_value, top, "Selected portfolio", SELECTED, "solid")

    beaten = float((data <= best_value + 1e-9).mean() * 100)
    fig.update_xaxes(title_text="Risk-adjusted portfolio value (€)", tickformat=",.0f")
    fig.update_yaxes(title_text="Portfolios")
    fig.update_layout(legend=dict(orientation="h", y=-0.22, x=0, xanchor="left"), bargap=0)
    return chart_layout(
        fig,
        f"The selected portfolio beats {beaten:.0f} % of {len(data):,} random alternatives".replace(",", " "),
        height=440,
    )


def monte_carlo_cdf(values: Sequence[float], best_value: float) -> go.Figure:
    """Cumulative share of random portfolios at or below a given value."""
    data = np.sort(np.asarray(values, dtype=float))
    share = np.arange(1, len(data) + 1) / len(data) * 100
    rank = float((data <= best_value + 1e-9).mean() * 100)

    fig = go.Figure()
    fig.add_scatter(
        x=data,
        y=share,
        mode="lines",
        name="Random portfolios",
        line=dict(color=ACCENT, width=3),
        hovertemplate="%{y:.0f} % of portfolios ≤ %{x:,.0f} €<extra></extra>",
    )
    fig.add_scatter(
        x=[best_value],
        y=[rank],
        mode="markers",
        name="Selected portfolio",
        marker=dict(size=16, color=SELECTED, symbol="star"),
        hovertemplate=f"Selected: {_eur(best_value)}<br>Beats {rank:.0f} %<extra></extra>",
    )
    fig.update_xaxes(title_text="Risk-adjusted portfolio value (€)", tickformat=",.0f")
    fig.update_yaxes(title_text="Cumulative share (%)", ticksuffix=" %", range=[0, 102])
    return chart_layout(fig, "Cumulative distribution of random portfolios", height=400)
