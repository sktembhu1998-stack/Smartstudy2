import re
import secrets
from datetime import datetime, timedelta, timezone
from flask import Blueprint, request, jsonify, session
from flask_wtf.csrf import generate_csrf
from app.extensions import db, limiter
from app.models import User, StudentProfile, Board, SchoolClass
from app.security import hash_password, verify_password, get_current_user, get_access_status, login_required

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MOBILE_RE = re.compile(r"^[6-9]\d{9}$")


@auth_bp.get("/csrf-token")
def csrf_token():
    return jsonify({"csrf_token": generate_csrf()})


@auth_bp.post("/register")
@limiter.limit("10 per hour")
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    mobile = (data.get("mobile") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    state = (data.get("state") or "").strip()
    board_id = data.get("board_id")
    class_id = data.get("class_id")

    if not all([name, mobile, email, password, state, board_id, class_id]):
        return jsonify({"error": "All fields (name, mobile, email, password, state, board, class) are required."}), 400
    if not EMAIL_RE.match(email):
        return jsonify({"error": "Invalid email address."}), 400
    if not MOBILE_RE.match(mobile):
        return jsonify({"error": "Invalid 10-digit Indian mobile number."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters."}), 400

    board = Board.query.get(board_id)
    school_class = SchoolClass.query.filter_by(id=class_id, board_id=board_id).first()
    if not board or not school_class:
        return jsonify({"error": "Invalid board or class selection."}), 400

    if User.query.filter((User.email == email) | (User.mobile == mobile)).first():
        return jsonify({"error": "Email or mobile number is already registered."}), 409

    now = datetime.now(timezone.utc)
    trial_expires = now + timedelta(hours=72)

    user = User(
        name=name,
        email=email,
        mobile=mobile,
        password_hash=hash_password(password),
        role="student",
        created_at=now,
    )
    db.session.add(user)
    db.session.flush()

    profile = StudentProfile(
        user_id=user.id,
        state=state,
        board_id=board.id,
        class_id=school_class.id,
        trial_started_at=now,
        trial_expires_at=trial_expires,
    )
    db.session.add(profile)
    db.session.commit()

    session.clear()
    session.permanent = True
    session["user_id"] = user.id
    session["role"] = user.role

    return jsonify({
        "message": "Registration successful. Your 3-day full free trial has started!",
        "user": _serialize_user(user),
    }), 201


@auth_bp.post("/login")
@limiter.limit("20 per 15 minutes")
def login():
    data = request.get_json(silent=True) or {}
    identifier = (data.get("email") or data.get("identifier") or "").strip().lower()
    password = data.get("password") or ""

    if not identifier or not password:
        return jsonify({"error": "Email/Mobile and password are required."}), 400

    user = User.query.filter((User.email == identifier) | (User.mobile == identifier)).first()
    if not user or not verify_password(password, user.password_hash):
        return jsonify({"error": "Invalid credentials."}), 401
    if not user.is_active:
        return jsonify({"error": "Account is deactivated. Contact support."}), 403

    session.clear()
    session.permanent = True
    session["user_id"] = user.id
    session["role"] = user.role

    return jsonify({"message": "Login successful", "user": _serialize_user(user)})


@auth_bp.post("/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully"})


@auth_bp.get("/me")
def me():
    user = get_current_user()
    if not user:
        return jsonify({"user": None}), 200
    return jsonify({"user": _serialize_user(user)})


@auth_bp.put("/profile")
@login_required
def update_profile(user):
    data = request.get_json(silent=True) or {}
    if data.get("name"):
        user.name = data["name"].strip()
    if user.profile:
        if data.get("state"):
            user.profile.state = data["state"].strip()
        if data.get("board_id") and data.get("class_id"):
            sc = SchoolClass.query.filter_by(id=data["class_id"], board_id=data["board_id"]).first()
            if not sc:
                return jsonify({"error": "Invalid board/class pair."}), 400
            user.profile.board_id = data["board_id"]
            user.profile.class_id = data["class_id"]
    db.session.commit()
    return jsonify({"message": "Profile updated", "user": _serialize_user(user)})


@auth_bp.post("/forgot-password")
@limiter.limit("5 per hour")
def forgot_password():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"message": "If that email is registered, a password reset token has been generated."})
    token = secrets.token_urlsafe(24)
    user.reset_token = token
    user.reset_token_expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)
    db.session.commit()
    return jsonify({
        "message": "Password reset token generated (valid for 30 minutes).",
        "reset_token_preview": token,
    })


@auth_bp.post("/reset-password")
@limiter.limit("10 per hour")
def reset_password():
    data = request.get_json(silent=True) or {}
    token = (data.get("token") or "").strip()
    new_password = data.get("new_password") or ""
    if not token or len(new_password) < 6:
        return jsonify({"error": "Valid token and password (min 6 chars) are required."}), 400

    user = User.query.filter_by(reset_token=token).first()
    now = datetime.now(timezone.utc)
    if not user or not user.reset_token_expires_at:
        return jsonify({"error": "Invalid or expired reset token."}), 400
    exp = user.reset_token_expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp < now:
        return jsonify({"error": "Reset token has expired."}), 400

    user.password_hash = hash_password(new_password)
    user.reset_token = None
    user.reset_token_expires_at = None
    db.session.commit()
    return jsonify({"message": "Password reset successful. Please log in."})


def _serialize_user(user: User) -> dict:
    access = get_access_status(user)
    profile_data = None
    if user.profile:
        profile_data = {
            "state": user.profile.state,
            "board_id": user.profile.board_id,
            "board_name": user.profile.board.name if user.profile.board else None,
            "board_slug": user.profile.board.slug if user.profile.board else None,
            "class_id": user.profile.class_id,
            "class_name": user.profile.school_class.name if user.profile.school_class else None,
            "class_slug": user.profile.school_class.slug if user.profile.school_class else None,
            "trial_started_at": user.profile.trial_started_at.isoformat() if user.profile.trial_started_at else None,
        }
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "mobile": user.mobile,
        "role": user.role,
        "profile": profile_data,
        "access": access,
    }
