"""
Repository responsable de la lecture et de l'écriture des projets
dans un fichier JSON.

Responsabilités
---------------
- Sauvegarder les projets
- Charger les projets
- Créer automatiquement le dossier data/
- Gérer les erreurs de lecture JSON
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from backend.models.project import Project

logger = logging.getLogger(__name__)


class ProjectRepository:
    """
    Repository de persistance des projets.
    """

    def __init__(
        self,
        file_path: str = "data/projects.json",
    ) -> None:
        self.file_path = Path(file_path)

        # Création automatique du dossier data/
        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def save_all(
        self,
        projects: list[Project],
    ) -> None:
        """
        Sauvegarde une liste de projets.

        Parameters
        ----------
        projects : list[Project]
            Liste des projets à sauvegarder.
        """

        if not isinstance(projects, list):
            raise TypeError(
                "projects doit être une liste de Project."
            )

        for project in projects:
            if not isinstance(project, Project):
                raise TypeError(
                    "Tous les éléments doivent être des instances de Project."
                )

        data = [
            project.to_dict()
            for project in projects
        ]

        with self.file_path.open(
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False,
            )

        logger.info(
            "%d projets sauvegardés dans %s.",
            len(projects),
            self.file_path,
        )

    def load_all(self) -> list[Project]:
        """
        Charge tous les projets.

        Returns
        -------
        list[Project]
            Liste des projets chargés.
        """

        if not self.file_path.exists():
            logger.warning(
                "Le fichier %s est introuvable.",
                self.file_path,
            )
            return []

        try:
            with self.file_path.open(
                "r",
                encoding="utf-8",
            ) as file:
                data = json.load(file)

            if not isinstance(data, list):
                logger.error(
                    "Le fichier JSON %s ne contient pas une liste de projets.",
                    self.file_path,
                )
                return []

            projects = [
                Project(**item)
                for item in data
            ]

            logger.info(
                "%d projets chargés depuis %s.",
                len(projects),
                self.file_path,
            )

            return projects

        except json.JSONDecodeError:
            logger.exception(
                "Erreur de lecture du fichier JSON : %s",
                self.file_path,
            )
            return []

        except TypeError:
            logger.exception(
                "Les données JSON ne correspondent pas au modèle Project."
            )
            return []

        except Exception:
            logger.exception(
                "Erreur inattendue lors du chargement des projets."
            )
            return []