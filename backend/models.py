from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Project(db.Model):
    __tablename__ = "projects"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    tasks = db.relationship("Task", back_populates="project")


class Task(db.Model):
    __tablename__ = "tasks"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), default="open", nullable=False)
    project_id = db.Column(db.ForeignKey("projects.id"), nullable=False)
    project = db.relationship("Project", back_populates="tasks")
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    __table_args__ = (
        db.Index("idx_tasks_status", "status"),
        db.Index("idx_tasks_project", "project_id"),
    )

    def as_dict(self):
        return {key: getattr(self, key) for key in ("id", "title", "status", "project_id")}


class Comment(db.Model):
    __tablename__ = "comments"
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(300), nullable=False)
    task_id = db.Column(db.ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    task = db.relationship("Task", backref=db.backref("comments", cascade="all, delete-orphan"))


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
