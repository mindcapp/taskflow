from .app import app
from .models import Project, Task, db

SEED = {
    "Учебный проект": [("Создать базу данных", "done"), ("Добавить модели", "in_progress"),
                       ("Проверить GET /tasks", "open")],
    "Личные задачи": [("Подготовить отчёт", "open"), ("Ответить на вопросы", "open")],
}


def seed():
    for name, items in SEED.items():
        project = Project.query.filter_by(name=name).first()
        if project is None:
            project = Project(name=name)
            db.session.add(project)
        for title, status in items:
            if all(task.title != title for task in project.tasks):
                db.session.add(Task(project=project, title=title, status=status))
    db.session.commit()


if __name__ == "__main__":
    with app.app_context():
        seed()
