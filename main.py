"""
Budget Decision System — Interface console.

Point d'entrée en ligne de commande de l'outil d'aide à la décision
budgétaire. Cette interface s'appuie exclusivement sur la couche
`backend` (repository / service / modèles) et ne contient aucune
logique métier.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Sequence

sys.path.append(str(Path(__file__).parent))

from backend.models.portfolio import Portfolio
from backend.models.project import Project
from backend.repositories.project_repository import ProjectRepository
from backend.services.budget_service import BudgetService

# ==============================================================
# Constantes d'affichage
# ==============================================================

APP_TITLE = "BUDGET DECISION SYSTEM"
APP_SUBTITLE = "Aide à la décision — Optimisation de portefeuille de projets"

_SUPPORTS_COLOR = sys.stdout.isatty()

_APPROACHES = ("Agile", "Waterfall", "Scrum", "Kanban", "Hybride")

_ALGORITHMS: dict[str, tuple[str, str]] = {
    "1": ("knapsack", "Knapsack (optimum exact sous contrainte budgétaire)"),
    "2": ("greedy", "Greedy (heuristique rapide, tri par ratio marge/coût)"),
    "3": ("pareto", "Pareto (front des solutions non dominées)"),
    "4": ("monte_carlo", "Monte Carlo (simulation probabiliste)"),
}


class Color:
    """Codes ANSI utilisés uniquement si le terminal les supporte."""

    RESET = "\033[0m" if _SUPPORTS_COLOR else ""
    BOLD = "\033[1m" if _SUPPORTS_COLOR else ""
    DIM = "\033[2m" if _SUPPORTS_COLOR else ""
    BLUE = "\033[34m" if _SUPPORTS_COLOR else ""
    GREEN = "\033[32m" if _SUPPORTS_COLOR else ""
    RED = "\033[31m" if _SUPPORTS_COLOR else ""
    AMBER = "\033[33m" if _SUPPORTS_COLOR else ""


def _c(text: str, *codes: str) -> str:
    """Applique un ou plusieurs styles ANSI à un texte."""

    return f"{''.join(codes)}{text}{Color.RESET}"


# ==============================================================
# Formatage
# ==============================================================

def fmt_money(value: float) -> str:
    return f"{value:,.0f} €".replace(",", "\u202f")


def fmt_percent(value: float) -> str:
    return f"{value:.2f} %"


# ==============================================================
# Rendu de tableaux (box-drawing Unicode)
# ==============================================================

def render_table(
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    aligns: Sequence[str] | None = None,
) -> str:
    """
    Construit un tableau texte aligné avec bordures Unicode.

    Parameters
    ----------
    headers : Sequence[str]
        Intitulés de colonnes.
    rows : Sequence[Sequence[str]]
        Lignes de données (déjà formatées en texte).
    aligns : Sequence[str] | None
        Alignement par colonne : "l" (gauche) ou "r" (droite).
    """

    n_cols = len(headers)
    aligns = aligns or ["l"] * n_cols

    widths = [len(header) for header in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(str(cell)))

    def _pad(cell: str, width: int, align: str) -> str:
        return cell.rjust(width) if align == "r" else cell.ljust(width)

    def _line(left: str, mid: str, right: str, fill: str = "─") -> str:
        return left + mid.join(fill * (w + 2) for w in widths) + right

    lines = [_line("┌", "┬", "┐")]

    header_cells = [
        _pad(headers[i], widths[i], aligns[i]) for i in range(n_cols)
    ]
    lines.append(
        "│ " + " │ ".join(_c(cell, Color.BOLD) for cell in header_cells) + " │"
    )
    lines.append(_line("├", "┼", "┤"))

    if not rows:
        empty_msg = "Aucune donnée à afficher"
        lines.append("│ " + _c(empty_msg.ljust(sum(widths) + 3 * (n_cols - 1)), Color.DIM) + " │")
    else:
        for row in rows:
            cells = [
                _pad(str(row[i]), widths[i], aligns[i]) for i in range(n_cols)
            ]
            lines.append("│ " + " │ ".join(cells) + " │")

    lines.append(_line("└", "┴", "┘"))
    return "\n".join(lines)


# ==============================================================
# Saisie utilisateur robuste
# ==============================================================

def prompt_text(label: str, *, required: bool = True) -> str:
    while True:
        value = input(f"{label} : ").strip()
        if value or not required:
            return value
        print(_c("  ↳ Ce champ est obligatoire.", Color.RED))


def prompt_choice(label: str, options: Sequence[str]) -> str:
    while True:
        value = input(f"{label} ({'/'.join(options)}) : ").strip()
        if value in options:
            return value
        print(_c(f"  ↳ Valeur attendue parmi : {', '.join(options)}", Color.RED))


def prompt_float(label: str, *, minimum: float | None = 0.0) -> float:
    while True:
        raw = input(f"{label} : ").strip().replace(",", ".")
        try:
            value = float(raw)
        except ValueError:
            print(_c("  ↳ Merci de saisir un nombre valide.", Color.RED))
            continue
        if minimum is not None and value < minimum:
            print(_c(f"  ↳ La valeur doit être ≥ {minimum}.", Color.RED))
            continue
        return value


def prompt_int(label: str, *, minimum: int | None = None) -> int:
    while True:
        raw = input(f"{label} : ").strip()
        try:
            value = int(raw)
        except ValueError:
            print(_c("  ↳ Merci de saisir un entier valide.", Color.RED))
            continue
        if minimum is not None and value < minimum:
            print(_c(f"  ↳ La valeur doit être ≥ {minimum}.", Color.RED))
            continue
        return value


def prompt_optional_int(label: str) -> int | None:
    raw = input(f"{label} (laisser vide si aucune) : ").strip()
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError:
        print(_c("  ↳ Valeur ignorée (entier invalide).", Color.AMBER))
        return None


# ==============================================================
# En-têtes / sections
# ==============================================================

def print_header() -> None:
    width = 62
    print()
    print(_c("═" * width, Color.BLUE))
    print(_c(APP_TITLE.center(width), Color.BOLD, Color.BLUE))
    print(_c(APP_SUBTITLE.center(width), Color.DIM))
    print(_c("═" * width, Color.BLUE))


def print_section(title: str) -> None:
    print()
    print(_c(f"── {title} ", Color.BOLD) + "─" * max(0, 58 - len(title)))


# ==============================================================
# Actions du menu
# ==============================================================

def action_list_projects(repo: ProjectRepository) -> None:
    print_section("Portefeuille de projets")

    projects = repo.load_all()
    if not projects:
        print(_c("  Aucun projet enregistré pour le moment.", Color.AMBER))
        return

    headers = ["Code", "Nom", "Approche", "Coût", "Marge", "Risque"]
    rows = [
        [
            p.project_id,
            p.name,
            p.approach,
            fmt_money(p.cost),
            fmt_money(p.margin),
            fmt_percent(p.risk),
        ]
        for p in projects
    ]
    print(render_table(headers, rows, aligns=["l", "l", "l", "r", "r", "r"]))
    print(f"\n  Total : {len(projects)} projet(s) | "
          f"Coût cumulé : {fmt_money(sum(p.cost for p in projects))} | "
          f"Marge cumulée : {fmt_money(sum(p.margin for p in projects))}")


def action_add_project(repo: ProjectRepository) -> None:
    print_section("Ajouter un projet")

    projects = repo.load_all()
    existing_ids = {p.project_id.strip() for p in projects}

    while True:
        project_id = prompt_text("Code projet (ex: P003)")
        if project_id not in existing_ids:
            break
        print(_c("  ↳ Ce code projet existe déjà.", Color.RED))

    name = prompt_text("Nom du projet")
    approach = prompt_choice("Approche", _APPROACHES)
    cost = prompt_float("Coût estimé (€)")
    margin = prompt_float("Marge estimée (€)")
    risk = prompt_float("Risque estimé (%)", minimum=0.0)

    project = Project(
        project_id=project_id,
        name=name,
        approach=approach,
        cost=cost,
        margin=margin,
        risk=risk,
    )

    projects.append(project)
    repo.save_all(projects)

    print()
    print(_c(f"  ✓ Projet « {project.name} » ajouté et sauvegardé.", Color.GREEN, Color.BOLD))


@dataclass(frozen=True)
class OptimizationRequest:
    budget: float
    optimizer_name: str
    kwargs: dict[str, object]


def _configure_optimization() -> OptimizationRequest | None:
    budget = prompt_float("Budget maximum disponible (€)")

    print_section("Algorithme d'optimisation")
    for key, (_, description) in _ALGORITHMS.items():
        print(f"  {key}. {description}")

    choice = input("Choisissez un algorithme (1-4) : ").strip()
    optimizer_name, _ = _ALGORITHMS.get(choice, _ALGORITHMS["1"])

    kwargs: dict[str, object] = {}
    if optimizer_name == "monte_carlo":
        print_section("Paramètres Monte Carlo")
        kwargs["iterations"] = prompt_int("Nombre d'itérations (ex: 5000)", minimum=1)
        kwargs["seed"] = prompt_optional_int("Seed aléatoire")

    return OptimizationRequest(budget=budget, optimizer_name=optimizer_name, kwargs=kwargs)


def action_optimize(repo: ProjectRepository) -> None:
    print_section("Optimisation budgétaire")

    projects = repo.load_all()
    if not projects:
        print(_c("  Impossible d'optimiser : aucun projet en mémoire.", Color.AMBER))
        return

    request = _configure_optimization()
    if request is None:
        return

    portfolio = Portfolio(projects=projects)

    try:
        result = BudgetService.optimize_portfolio(
            portfolio=portfolio,
            budget=request.budget,
            optimizer_name=request.optimizer_name,
            **request.kwargs,
        )
    except Exception as exc:  # noqa: BLE001 — restitution contrôlée à l'utilisateur
        print()
        print(_c(f"  ✗ Échec de l'optimisation : {exc}", Color.RED, Color.BOLD))
        return

    selected_ids = {item.id for item in result.selected_items}
    selected_projects = [p for p in projects if p.project_id in selected_ids]

    print()
    print_section(f"Résultat — {result.algorithm}")
    print(f"  Budget disponible : {fmt_money(request.budget)}")

    if not selected_projects:
        print(_c("  Aucun projet n'a été sélectionné.", Color.AMBER))
        return

    headers = ["Code", "Nom", "Coût", "Marge", "Risque"]
    rows = [
        [p.project_id, p.name, fmt_money(p.cost), fmt_money(p.margin), fmt_percent(p.risk)]
        for p in selected_projects
    ]
    print(render_table(headers, rows, aligns=["l", "l", "r", "r", "r"]))

    total_cost = sum(p.cost for p in selected_projects)
    total_margin = sum(p.margin for p in selected_projects)
    usage_rate = (total_cost / request.budget * 100) if request.budget > 0 else 0.0

    print()
    print(f"  Coût total retenu     : {_c(fmt_money(total_cost), Color.BOLD)}")
    print(f"  Marge totale générée  : {_c(fmt_money(total_margin), Color.BOLD, Color.GREEN)}")
    print(f"  Taux d'usage budget   : {usage_rate:.1f} %")

    if result.metadata:
        print_section("Métadonnées de l'optimisation")
        for key, value in result.metadata.items():
            if key in {"simulated_values", "simulated_weights"}:
                continue
            print(f"  - {key} : {value}")

    if request.optimizer_name == "pareto" and result.pareto_front:
        print_section("Front de Pareto")
        headers = ["Solution", "Coût total", "Valeur totale", "Nb projets", "Projets"]
        rows = []
        for idx, solution in enumerate(result.pareto_front, start=1):
            item_ids = [item.id for item in solution["selected_items"]]
            rows.append(
                [
                    f"S{idx}",
                    fmt_money(solution["total_weight"]),
                    fmt_money(solution["total_value"]),
                    str(len(solution["selected_items"])),
                    ", ".join(item_ids),
                ]
            )
        print(render_table(headers, rows, aligns=["l", "r", "r", "r", "l"]))


# ==============================================================
# Boucle principale
# ==============================================================

_MENU_ACTIONS: dict[str, tuple[str, Callable[[ProjectRepository], None]]] = {
    "1": ("Voir tous les projets sauvegardés", action_list_projects),
    "2": ("Ajouter un nouveau projet", action_add_project),
    "3": ("Calculer l'optimisation budgétaire", action_optimize),
}


def print_menu() -> None:
    print_section("Menu principal")
    for key, (label, _) in _MENU_ACTIONS.items():
        print(f"  {key}. {label}")
    print("  4. Quitter")


def main() -> None:
    repo = ProjectRepository()
    print_header()

    while True:
        print_menu()
        choice = input("\nChoisissez une option (1-4) : ").strip()

        if choice == "4":
            print()
            print(_c("Merci d'avoir utilisé Budget Decision System. Au revoir !", Color.BOLD))
            break

        action = _MENU_ACTIONS.get(choice)
        if action is None:
            print(_c("\n  ↳ Option invalide, veuillez recommencer.", Color.RED))
            continue

        _, handler = action
        try:
            handler(repo)
        except KeyboardInterrupt:
            raise
        except Exception as exc:  # noqa: BLE001 — l'appli console ne doit jamais crasher
            print()
            print(_c(f"  ✗ Erreur inattendue : {exc}", Color.RED, Color.BOLD))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        print(_c("Interruption utilisateur — fermeture propre.", Color.AMBER))
        sys.exit(0)