from backend.models.project import Project
from backend.repositories.project_repository import ProjectRepository


def test_save_and_load_projects(tmp_path):
    repository = ProjectRepository(tmp_path / "projects.json")
    projects = [
        Project("P001", "Cloud migration", "Agile", 150_000, 240_000, 22, 35),
        Project("P002", "CRM renewal", "Scrum", 90_000, 130_000, 28, 25),
    ]

    repository.save_all(projects)
    loaded = repository.load_all()

    assert [project.project_id for project in loaded] == ["P001", "P002"]
    assert loaded[0].cost == 150_000
    assert loaded[1].operational_load == 25
