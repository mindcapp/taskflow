from flask import Blueprint
from flask_bcrypt import Bcrypt
from sqlalchemy.exc import IntegrityError

from .models import User, db
from .tasks import payload, valid_text

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
bcrypt = Bcrypt()


@auth_bp.post("/register")
def register():
    data = payload()
    name, email, password = (data.get(key) for key in ("username", "email", "password"))
    if not valid_text(name, 80) or not valid_text(email, 120) or "@" not in email:
        return {"error": "invalid registration data"}, 400
    if not isinstance(password, str) or len(password) < 6 or len(password.encode()) > 72:
        return {"error": "invalid registration data"}, 400
    user = User(username=name.strip(), email=email.strip().lower(),
                password_hash=bcrypt.generate_password_hash(password).decode())
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return {"error": "account already exists"}, 409
    return {"id": user.id, "username": user.username}, 201


@auth_bp.post("/login")
def login():
    data = payload()
    email, password = data.get("email"), data.get("password")
    if isinstance(email, str) and isinstance(password, str) and len(password.encode()) <= 72:
        user = User.query.filter_by(email=email.strip().lower()).first()
        if user and bcrypt.check_password_hash(user.password_hash, password):
            return {"message": "login successful", "user_id": user.id}
    return {"error": "invalid credentials"}, 401
