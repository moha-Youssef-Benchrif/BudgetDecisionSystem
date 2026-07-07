from backend.models.project import Project

project = Project(
    project_id="P001",
    name="Migration SAP",
    approach="A",
    margin=250000,
    risk=12.5,
)

print(project)