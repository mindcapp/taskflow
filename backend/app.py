import logging
import os
from pathlib import Path

from flask import Flask, jsonify
from sqlalchemy import event

from .auth import auth_bp, bcrypt
from .models import Task, db

from .projects import projects_bp
from .tasks import tasks_bp

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("TASKFLOW_DATABASE_URI", "sqlite:///taskflow.db")
db.init_app(app)
app.register_blueprint(tasks_bp)
bcrypt.init_app(app)
app.register_blueprint(auth_bp)
app.register_blueprint(projects_bp)

with app.app_context():
    @event.listens_for(db.engine, "connect")
    def enable_foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys = ON")

    db.create_all()
    with db.engine.begin() as connection:
        connection.exec_driver_sql(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))


@app.get("/tasks")
def get_tasks():
    tasks = Task.query.order_by(Task.id).all()
    return jsonify([task.as_dict() for task in tasks])


@app.errorhandler(404)
def not_found(error):
    return {"error": "not found"}, 404


Path(app.instance_path).mkdir(parents=True, exist_ok=True)
handler = logging.FileHandler(Path(app.instance_path) / "app.log", encoding="utf-8")
handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
app.logger.addHandler(handler)
app.logger.setLevel(logging.INFO)
app.logger.info("TaskFlow started")


@app.errorhandler(500)
def server_error(error):
    db.session.rollback()
    app.logger.error("Request failed")
    return {"error": "internal server error"}, 500
