from flask import Blueprint
from sqlalchemy.exc import IntegrityError

from .models import Comment, Project, Task, db
from .tasks import payload, valid_text

projects_bp = Blueprint("projects", __name__)


@projects_bp.post("/projects")
def create_project():
    name = payload().get("name")
    if not valid_text(name, 120):
        return {"error": "invalid name"}, 400
    project = Project(name=name.strip())
    db.session.add(project)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return {"error": "project already exists"}, 409
    return {"id": project.id, "name": project.name}, 201


@projects_bp.get("/projects/<int:project_id>/tasks")
def project_tasks(project_id):
    db.get_or_404(Project, project_id)
    return [t.as_dict() for t in Task.query.filter_by(project_id=project_id).order_by(Task.id)]


@projects_bp.post("/tasks/<int:task_id>/comments")
def add_comment(task_id):
    task = db.get_or_404(Task, task_id)
    text = payload().get("text")
    if not valid_text(text, 300):
        return {"error": "invalid text"}, 400
    comment = Comment(task=task, text=text.strip())
    db.session.add(comment)
    db.session.commit()
    return {"id": comment.id, "task_id": task.id, "text": comment.text}, 201


@projects_bp.get("/tasks/<int:task_id>/comments")
def get_comments(task_id):
    db.get_or_404(Task, task_id)
    return [{"id": c.id, "task_id": c.task_id, "text": c.text}
            for c in Comment.query.filter_by(task_id=task_id).order_by(Comment.id)]
