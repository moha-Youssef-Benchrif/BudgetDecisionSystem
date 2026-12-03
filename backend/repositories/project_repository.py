"""JSON repository for investment projects."""

from __future__ import annotations

import json
from pathlib import Path

from backend.models.portfolio import Portfolio
from backend.models.project import Project
from backend.validators.project_validator import ProjectValidator


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_PATH = PROJECT_ROOT / "data" / "projects.json"


class ProjectRepository:
    """Persist projects in a stable repository-relative JSON file."""

    def __init__(self, file_path: str | Path | None = None) -> None:
        self.file_path = Path(file_path) if file_path else DEFAULT_DATA_PATH
        self.file_path = self.file_path.expanduser().resolve()
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def save_all(self, projects: list[Project]) -> None:
        if not isinstance(projects, list):
            raise TypeError("projects doit être une liste de Project.")

        portfolio = Portfolio(projects=list(projects))
        ProjectValidator.validate_portfolio(portfolio)

        payload = [project.to_dict() for project in projects]
        temporary_path = self.file_path.with_suffix(self.file_path.suffix + ".tmp")
        temporary_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        temporary_path.replace(self.file_path)

    def load_all(self) -> list[Project]:
        if not self.file_path.exists():
            return []

        try:
            payload = json.loads(self.file_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Le fichier {self.file_path} contient un JSON invalide."
            ) from exc

        if not isinstance(payload, list):
            raise ValueError("Le fichier projets doit contenir une liste JSON.")

        projects: list[Project] = []
        for index, row in enumerate(payload, start=1):
            if not isinstance(row, dict):
                raise ValueError(f"La ligne JSON {index} n'est pas un objet.")
            try:
                projects.append(Project(**row))
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Projet invalide à la ligne JSON {index}: {exc}"
                ) from exc

        ProjectValidator.validate_portfolio(Portfolio(projects=projects))
        return projects
