import os
import uuid
from functools import wraps
from datetime import datetime, timezone
from flask import session, jsonify, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from app.models import User, Membership


def hash_password(password: str) -> str:
    return generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)


def verify_password(password: str, password_hash: str) -> bool:
    return check_password_hash(password_hash, password)


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    user = User.query.get(user_id)
    if not user or not user.is_active:
        session.clear()
        return None
    return user


def get_access_status(user: User) -> dict:
    now = datetime.now(timezone.utc)

    if user.role == "admin":
        return {
            "has_access": True,
            "access_type": "admin",
            "trial_active": False,
            "trial_remaining_seconds": 0,
            "trial_expires_at": None,
            "membership_active": True,
            "membership_plan": "admin",
            "membership_expires_at": None,
        }

    active_membership = (
        Membership.query.filter(
            Membership.user_id == user.id,
            Membership.status == "active",
            Membership.expires_at > now,
        )
        .order_by(Membership.expires_at.desc())
        .first()
    )

    trial_active = False
    trial_remaining_seconds = 0
    trial_expires_at = None

    if user.profile and user.profile.trial_expires_at:
        exp = user.profile.trial_expires_at
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        trial_expires_at = exp.isoformat()
        diff = int((exp - now).total_seconds())
        if diff > 0:
            trial_active = True
            trial_remaining_seconds = diff

    membership_active = active_membership is not None
    has_access = membership_active or trial_active
    access_type = "membership" if membership_active else ("trial" if trial_active else "expired")

    return {
        "has_access": has_access,
        "access_type": access_type,
        "trial_active": trial_active,
        "trial_remaining_seconds": trial_remaining_seconds,
        "trial_expires_at": trial_expires_at,
        "membership_active": membership_active,
        "membership_plan": active_membership.plan_code if active_membership else None,
        "membership_expires_at": (
            active_membership.expires_at.replace(tzinfo=timezone.utc).isoformat()
            if active_membership and active_membership.expires_at.tzinfo is None
            else (active_membership.expires_at.isoformat() if active_membership else None)
        ),
    }


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({"error": "Authentication required"}), 401
        return fn(user, *args, **kwargs)
    return wrapper


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({"error": "Authentication required"}), 401
        if user.role != "admin":
            return jsonify({"error": "Admin privileges required"}), 403
        return fn(user, *args, **kwargs)
    return wrapper


def active_access_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({"error": "Authentication required"}), 401
        status = get_access_status(user)
        if not status["has_access"]:
            return jsonify({
                "error": "Your 3-day free trial has expired. Please purchase a membership plan to continue.",
                "code": "ACCESS_EXPIRED",
                "access_status": status,
            }), 403
        return fn(user, *args, **kwargs)
    return wrapper


def save_uploaded_file(file_storage):
    if not file_storage or not file_storage.filename:
        return None, None
    filename = secure_filename(file_storage.filename)
    if "." not in filename:
        raise ValueError("File must have a valid extension.")
    ext = filename.rsplit(".", 1)[1].lower()
    if ext not in current_app.config["ALLOWED_EXTENSIONS"]:
        raise ValueError("Unsupported file type. Allowed: PDF, PNG, JPG, JPEG, WEBP.")
    os.makedirs(current_app.config["UPLOAD_FOLDER"], exist_ok=True)
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    full_path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)
    file_storage.save(full_path)
    return unique_name, file_storage.mimetype
