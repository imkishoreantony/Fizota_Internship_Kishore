"""Register and login APIs, plus the @login_required check used by packages."""
import re
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from bson import ObjectId
from flask import Blueprint, current_app, g, jsonify, request
from pymongo.errors import DuplicateKeyError
from werkzeug.security import check_password_hash, generate_password_hash

import config

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def create_token(user):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user["_id"]),
        "iat": now,
        "exp": now + timedelta(hours=config.JWT_EXPIRES_HOURS),
    }
    return jwt.encode(payload, config.JWT_SECRET, algorithm="HS256")


def login_required(view):
    """Allow the request only with a valid 'Authorization: Bearer <token>' header."""

    @wraps(view)
    def wrapper(*args, **kwargs):
        scheme, _, token = request.headers.get("Authorization", "").partition(" ")
        if scheme.lower() != "bearer" or not token:
            return jsonify(message="Please log in first."), 401
        try:
            payload = jwt.decode(
                token,
                config.JWT_SECRET,
                algorithms=["HS256"],
                options={"require": ["sub", "exp"]},
            )
        except jwt.ExpiredSignatureError:
            return jsonify(message="Your session has expired. Please log in again."), 401
        except jwt.InvalidTokenError:
            return jsonify(message="Invalid token. Please log in again."), 401

        user = None
        if ObjectId.is_valid(payload["sub"]):
            user = current_app.db.users.find_one({"_id": ObjectId(payload["sub"])})
        if user is None:
            return jsonify(message="This account no longer exists."), 401
        g.user = user
        return view(*args, **kwargs)

    return wrapper


def user_json(user):
    return {"id": str(user["_id"]), "name": user["name"], "email": user["email"]}


def read_fields(*names):
    """Read text fields from the JSON body; anything that isn't text becomes ''."""
    data = request.get_json(silent=True)
    data = data if isinstance(data, dict) else {}
    return [data[n] if isinstance(data.get(n), str) else "" for n in names]


@auth_bp.post("/register")
def register():
    name, email, password = read_fields("name", "email", "password")
    name, email = name.strip(), email.strip().lower()

    errors = {}
    if not name:
        errors["name"] = "Enter your name."
    if not EMAIL_RE.match(email):
        errors["email"] = "Enter a valid email address."
    if len(password) < 8:
        errors["password"] = "Password must be at least 8 characters."
    if errors:
        return jsonify(message="Please check the form.", errors=errors), 400

    user = {
        "name": name,
        "email": email,
        "password_hash": generate_password_hash(password),
        "created_at": datetime.now(timezone.utc),
    }
    try:
        current_app.db.users.insert_one(user)
    except DuplicateKeyError:
        message = "An account with this email already exists."
        return jsonify(message=message, errors={"email": message}), 409
    return jsonify(message="Registered successfully.", user=user_json(user)), 201


@auth_bp.post("/login")
def login():
    email, password = read_fields("email", "password")
    user = current_app.db.users.find_one({"email": email.strip().lower()})
    if user is None or not check_password_hash(user["password_hash"], password):
        return jsonify(message="Wrong email or password."), 401
    return jsonify(message="Logged in.", token=create_token(user), user=user_json(user))
