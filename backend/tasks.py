from flask import Blueprint, jsonify, request

from .models import Project, Task, db

tasks_bp = Blueprint("tasks", __name__)
# Validate allowed task states before saving.
STATUSES = ("open", "in_progress", "done")


def payload():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def valid_text(value, limit):
    return isinstance(value, str) and 0 < len(value.strip()) <= limit


@tasks_bp.get("/tasks/<int:task_id>")
def get_task(task_id):
    return db.get_or_404(Task, task_id).as_dict()


@tasks_bp.post("/tasks")
@tasks_bp.put("/tasks/<int:task_id>")
def save_task(task_id=None):
    task = db.get_or_404(Task, task_id) if task_id is not None else Task(status="open")
    data = payload()
    title = data.get("title", task.title)
    status = data.get("status", task.status)
    project_id = data.get("project_id", task.project_id)
    if not data or not valid_text(title, 200) or status not in STATUSES:
        return {"error": "invalid task"}, 400
    if type(project_id) is not int or db.session.get(Project, project_id) is None:
        return {"error": "invalid project_id"}, 400
    task.title, task.status, task.project_id = title.strip(), status, project_id
    db.session.add(task)
    db.session.commit()
    return jsonify(task.as_dict()), 201 if task_id is None else 200


@tasks_bp.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    db.session.delete(db.get_or_404(Task, task_id))
    db.session.commit()
    return "", 204
