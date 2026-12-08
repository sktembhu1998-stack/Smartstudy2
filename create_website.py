
from pathlib import Path

BASE_DIR = Path("smart-study-2-app")

FILES = {}

# ==========================================
# BACKEND FILES
# ==========================================
FILES["backend/requirements.txt"] = r'''Flask==3.0.3
Flask-SQLAlchemy==3.1.1
Flask-Migrate==4.0.7
Flask-WTF==1.2.1
Flask-CORS==4.0.1
Flask-Limiter==3.8.0
SQLAlchemy==2.0.31
alembic==1.13.2
psycopg2-binary==2.9.9
Werkzeug==3.0.3
razorpay==1.4.2
python-dotenv==1.0.1
email-validator==2.2.0
gunicorn==23.0.0
'''

FILES["backend/.env.example"] = r'''FLASK_ENV=development
SECRET_KEY=change-this-to-a-64-char-random-cryptographic-string
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/smart_study_2
FRONTEND_URL=http://localhost:5173
SESSION_COOKIE_SECURE=False
SESSION_COOKIE_SAMESITE=Lax
UPLOAD_FOLDER=./uploads
MAX_CONTENT_LENGTH=16777216

RAZORPAY_KEY_ID=rzp_test_your_key_id
RAZORPAY_KEY_SECRET=your_razorpay_key_secret
RAZORPAY_WEBHOOK_SECRET=your_razorpay_webhook_secret

ADMIN_EMAIL=admin@smartstudy2.com
ADMIN_PASSWORD=Admin@SmartStudy2!
'''

FILES["backend/app/config.py"] = r'''import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/smart_study_2"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True, "pool_recycle": 300}

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = os.getenv("SESSION_COOKIE_SAMESITE", "Lax")
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    WTF_CSRF_TIME_LIMIT = 3600
    WTF_CSRF_HEADERS = ["X-CSRFToken", "X-CSRF-Token"]
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

    UPLOAD_FOLDER = os.path.abspath(os.getenv("UPLOAD_FOLDER", "./uploads"))
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", 16 * 1024 * 1024))
    ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "webp"}

    RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID", "")
    RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET", "")
    RAZORPAY_WEBHOOK_SECRET = os.getenv("RAZORPAY_WEBHOOK_SECRET", "")

    PLANS = {
        "1_month": {"name": "1 Month Plan", "amount_inr": 50, "amount_paise": 5000, "days": 30},
        "3_months": {"name": "3 Months Plan", "amount_inr": 120, "amount_paise": 12000, "days": 90},
        "6_months": {"name": "6 Months Plan", "amount_inr": 200, "amount_paise": 20000, "days": 180},
        "1_year": {"name": "1 Year Plan", "amount_inr": 300, "amount_paise": 30000, "days": 365},
    }
'''

FILES["backend/app/extensions.py"] = r'''from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

db = SQLAlchemy()
migrate = Migrate()
csrf = CSRFProtect()
limiter = Limiter(key_func=get_remote_address, default_limits=["200 per hour"])
'''

FILES["backend/app/models.py"] = r'''from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    mobile = db.Column(db.String(20), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student", index=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    reset_token = db.Column(db.String(128), nullable=True, index=True)
    reset_token_expires_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    profile = db.relationship("StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    memberships = db.relationship("Membership", back_populates="user", cascade="all, delete-orphan")
    payment_orders = db.relationship("PaymentOrder", back_populates="user", cascade="all, delete-orphan")
    test_attempts = db.relationship("TestAttempt", back_populates="user", cascade="all, delete-orphan")


class Board(db.Model):
    __tablename__ = "boards"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    slug = db.Column(db.String(80), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    classes = db.relationship("SchoolClass", back_populates="board", cascade="all, delete-orphan")


class SchoolClass(db.Model):
    __tablename__ = "classes"
    __table_args__ = (db.UniqueConstraint("board_id", "slug", name="uq_board_class_slug"),)

    id = db.Column(db.Integer, primary_key=True)
    board_id = db.Column(db.Integer, db.ForeignKey("boards.id", ondelete="CASCADE"), nullable=False, index=True)
    name = db.Column(db.String(80), nullable=False)
    slug = db.Column(db.String(80), nullable=False, index=True)
    display_order = db.Column(db.Integer, nullable=False, default=1)

    board = db.relationship("Board", back_populates="classes")
    subjects = db.relationship("Subject", back_populates="school_class", cascade="all, delete-orphan")


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    state = db.Column(db.String(80), nullable=False)
    board_id = db.Column(db.Integer, db.ForeignKey("boards.id", ondelete="SET NULL"), nullable=True, index=True)
    class_id = db.Column(db.Integer, db.ForeignKey("classes.id", ondelete="SET NULL"), nullable=True, index=True)
    trial_started_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    trial_expires_at = db.Column(db.DateTime(timezone=True), nullable=False, index=True)

    user = db.relationship("User", back_populates="profile")
    board = db.relationship("Board")
    school_class = db.relationship("SchoolClass")


class Subject(db.Model):
    __tablename__ = "subjects"
    __table_args__ = (db.UniqueConstraint("class_id", "slug", name="uq_class_subject_slug"),)

    id = db.Column(db.Integer, primary_key=True)
    class_id = db.Column(db.Integer, db.ForeignKey("classes.id", ondelete="CASCADE"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    slug = db.Column(db.String(100), nullable=False, index=True)
    section_category = db.Column(db.String(80), nullable=True)
    description = db.Column(db.Text, nullable=True)

    school_class = db.relationship("SchoolClass", back_populates="subjects")
    chapters = db.relationship("Chapter", back_populates="subject", cascade="all, delete-orphan")
    tests = db.relationship("Test", back_populates="subject", cascade="all, delete-orphan")


class Chapter(db.Model):
    __tablename__ = "chapters"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    chapter_number = db.Column(db.Integer, nullable=False, default=1)
    summary = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    subject = db.relationship("Subject", back_populates="chapters")
    notes = db.relationship("Note", back_populates="chapter", cascade="all, delete-orphan")
    questions = db.relationship("Question", back_populates="chapter", cascade="all, delete-orphan")
    tests = db.relationship("Test", back_populates="chapter", cascade="all, delete-orphan")


class Note(db.Model):
    __tablename__ = "notes"

    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    resource_type = db.Column(db.String(40), nullable=False, default="notes")
    language = db.Column(db.String(10), nullable=False, default="en", index=True)
    content_text = db.Column(db.Text, nullable=True)
    file_path = db.Column(db.String(300), nullable=True)
    file_mime = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    chapter = db.relationship("Chapter", back_populates="notes")


class Test(db.Model):
    __tablename__ = "tests"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey("chapters.id", ondelete="SET NULL"), nullable=True, index=True)
    title = db.Column(db.String(200), nullable=False)
    test_type = db.Column(db.String(40), nullable=False, default="chapter_test", index=True)
    duration_minutes = db.Column(db.Integer, nullable=False, default=20)
    total_marks = db.Column(db.Integer, nullable=False, default=10)
    is_published = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    subject = db.relationship("Subject", back_populates="tests")
    chapter = db.relationship("Chapter", back_populates="tests")
    questions = db.relationship("Question", back_populates="test", cascade="all, delete-orphan")
    attempts = db.relationship("TestAttempt", back_populates="test", cascade="all, delete-orphan")


class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey("chapters.id", ondelete="SET NULL"), nullable=True, index=True)
    test_id = db.Column(db.Integer, db.ForeignKey("tests.id", ondelete="CASCADE"), nullable=True, index=True)
    question_text_en = db.Column(db.Text, nullable=False)
    question_text_hi = db.Column(db.Text, nullable=True)
    option_a = db.Column(db.String(400), nullable=False)
    option_b = db.Column(db.String(400), nullable=False)
    option_c = db.Column(db.String(400), nullable=False)
    option_d = db.Column(db.String(400), nullable=False)
    correct_option = db.Column(db.String(1), nullable=False)
    explanation = db.Column(db.Text, nullable=True)
    marks = db.Column(db.Integer, nullable=False, default=1)
    category = db.Column(db.String(40), nullable=False, default="mcq")

    chapter = db.relationship("Chapter", back_populates="questions")
    test = db.relationship("Test", back_populates="questions")


class TestAttempt(db.Model):
    __tablename__ = "test_attempts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    test_id = db.Column(db.Integer, db.ForeignKey("tests.id", ondelete="CASCADE"), nullable=False, index=True)
    total_questions = db.Column(db.Integer, nullable=False)
    correct_count = db.Column(db.Integer, nullable=False, default=0)
    wrong_count = db.Column(db.Integer, nullable=False, default=0)
    unattempted_count = db.Column(db.Integer, nullable=False, default=0)
    score = db.Column(db.Integer, nullable=False, default=0)
    max_score = db.Column(db.Integer, nullable=False, default=0)
    percentage = db.Column(db.Float, nullable=False, default=0.0)
    started_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    submitted_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    user = db.relationship("User", back_populates="test_attempts")
    test = db.relationship("Test", back_populates="attempts")
    answers = db.relationship("TestAnswer", back_populates="attempt", cascade="all, delete-orphan")


class TestAnswer(db.Model):
    __tablename__ = "test_answers"
    __table_args__ = (db.UniqueConstraint("attempt_id", "question_id", name="uq_attempt_question"),)

    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("test_attempts.id", ondelete="CASCADE"), nullable=False, index=True)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id", ondelete="CASCADE"), nullable=False, index=True)
    selected_option = db.Column(db.String(1), nullable=True)
    is_correct = db.Column(db.Boolean, nullable=False, default=False)

    attempt = db.relationship("TestAttempt", back_populates="answers")
    question = db.relationship("Question")


class Membership(db.Model):
    __tablename__ = "memberships"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    plan_code = db.Column(db.String(30), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="active", index=True)
    starts_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False, index=True)
    payment_order_id = db.Column(db.Integer, db.ForeignKey("payment_orders.id", ondelete="SET NULL"), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    user = db.relationship("User", back_populates="memberships")
    payment_order = db.relationship("PaymentOrder")


class PaymentOrder(db.Model):
    __tablename__ = "payment_orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    plan_code = db.Column(db.String(30), nullable=False)
    amount_paise = db.Column(db.Integer, nullable=False)
    currency = db.Column(db.String(10), nullable=False, default="INR")
    razorpay_order_id = db.Column(db.String(100), unique=True, nullable=False, index=True)
    razorpay_payment_id = db.Column(db.String(100), unique=True, nullable=True, index=True)
    razorpay_signature = db.Column(db.String(256), nullable=True)
    status = db.Column(db.String(30), nullable=False, default="created", index=True)
    receipt = db.Column(db.String(80), unique=True, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    paid_at = db.Column(db.DateTime(timezone=True), nullable=True)

    user = db.relationship("User", back_populates="payment_orders")


class PaymentEvent(db.Model):
    __tablename__ = "payment_events"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.String(120), unique=True, nullable=False, index=True)
    event_type = db.Column(db.String(80), nullable=False)
    razorpay_order_id = db.Column(db.String(100), nullable=True, index=True)
    razorpay_payment_id = db.Column(db.String(100), nullable=True, index=True)
    payload_json = db.Column(db.Text, nullable=False)
    processed = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
'''

FILES["backend/app/security.py"] = r'''import os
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
'''

FILES["backend/app/routes/__init__.py"] = ""

FILES["backend/app/routes/auth.py"] = r'''import re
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
'''

FILES["backend/app/routes/content.py"] = r'''import os
from flask import Blueprint, jsonify, request, send_from_directory, current_app
from app.models import Board, SchoolClass, Subject, Chapter, Note, Question, Test
from app.security import active_access_required

content_bp = Blueprint("content", __name__, url_prefix="/api/content")


@content_bp.get("/boards")
def list_boards():
    boards = Board.query.order_by(Board.id.asc()).all()
    result = []
    for b in boards:
        classes = SchoolClass.query.filter_by(board_id=b.id).order_by(SchoolClass.display_order.asc()).all()
        result.append({
            "id": b.id,
            "name": b.name,
            "slug": b.slug,
            "description": b.description,
            "classes": [{"id": c.id, "name": c.name, "slug": c.slug, "display_order": c.display_order} for c in classes],
        })
    return jsonify({"boards": result})


@content_bp.get("/classes/<int:class_id>/subjects")
@active_access_required
def list_subjects(user, class_id):
    sc = SchoolClass.query.get_or_404(class_id)
    subjects = Subject.query.filter_by(class_id=class_id).order_by(Subject.id.asc()).all()
    return jsonify({
        "class": {"id": sc.id, "name": sc.name, "board_name": sc.board.name},
        "subjects": [
            {
                "id": s.id,
                "name": s.name,
                "slug": s.slug,
                "section_category": s.section_category,
                "description": s.description,
                "chapter_count": len(s.chapters),
                "test_count": len(s.tests),
            }
            for s in subjects
        ],
    })


@content_bp.get("/subjects/<int:subject_id>/details")
@active_access_required
def subject_details(user, subject_id):
    subject = Subject.query.get_or_404(subject_id)
    chapters = Chapter.query.filter_by(subject_id=subject_id).order_by(Chapter.chapter_number.asc()).all()
    tests = Test.query.filter_by(subject_id=subject_id, is_published=True).order_by(Test.id.asc()).all()
    return jsonify({
        "subject": {
            "id": subject.id,
            "name": subject.name,
            "section_category": subject.section_category,
            "class_name": subject.school_class.name,
            "board_name": subject.school_class.board.name,
        },
        "chapters": [
            {
                "id": ch.id,
                "chapter_number": ch.chapter_number,
                "title": ch.title,
                "summary": ch.summary,
                "notes_count": len(ch.notes),
            }
            for ch in chapters
        ],
        "tests": [
            {
                "id": t.id,
                "title": t.title,
                "test_type": t.test_type,
                "chapter_id": t.chapter_id,
                "duration_minutes": t.duration_minutes,
                "total_marks": t.total_marks,
                "question_count": len(t.questions),
            }
            for t in tests
        ],
    })


@content_bp.get("/chapters/<int:chapter_id>/materials")
@active_access_required
def chapter_materials(user, chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    lang = request.args.get("lang")

    notes_query = Note.query.filter_by(chapter_id=chapter_id)
    if lang in ("en", "hi"):
        notes_query = notes_query.filter_by(language=lang)
    notes = notes_query.order_by(Note.id.asc()).all()

    questions = Question.query.filter_by(chapter_id=chapter_id).order_by(Question.id.asc()).all()
    chapter_tests = Test.query.filter_by(chapter_id=chapter_id, is_published=True).all()

    return jsonify({
        "chapter": {
            "id": chapter.id,
            "chapter_number": chapter.chapter_number,
            "title": chapter.title,
            "summary": chapter.summary,
            "subject_name": chapter.subject.name,
        },
        "notes": [
            {
                "id": n.id,
                "title": n.title,
                "resource_type": n.resource_type,
                "language": n.language,
                "content_text": n.content_text,
                "has_file": bool(n.file_path),
                "file_url": f"/api/content/files/{n.file_path}" if n.file_path else None,
                "file_mime": n.file_mime,
            }
            for n in notes
        ],
        "practice_questions": [
            {
                "id": q.id,
                "question_text_en": q.question_text_en,
                "question_text_hi": q.question_text_hi,
                "option_a": q.option_a,
                "option_b": q.option_b,
                "option_c": q.option_c,
                "option_d": q.option_d,
                "correct_option": q.correct_option,
                "explanation": q.explanation,
                "category": q.category,
            }
            for q in questions
        ],
        "tests": [
            {
                "id": t.id,
                "title": t.title,
                "test_type": t.test_type,
                "duration_minutes": t.duration_minutes,
                "total_marks": t.total_marks,
                "question_count": len(t.questions),
            }
            for t in chapter_tests
        ],
    })


@content_bp.get("/files/<path:filename>")
@active_access_required
def serve_material_file(user, filename):
    safe_name = os.path.basename(filename)
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], safe_name)
'''

FILES["backend/app/routes/tests.py"] = r'''from datetime import datetime, timezone
from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models import Test, Question, TestAttempt, TestAnswer, Subject
from app.security import active_access_required, login_required

tests_bp = Blueprint("tests", __name__, url_prefix="/api/tests")


@tests_bp.get("/class/<int:class_id>")
@active_access_required
def list_class_tests(user, class_id):
    tests = (
        Test.query.join(Subject)
        .filter(Subject.class_id == class_id, Test.is_published.is_(True))
        .order_by(Test.id.desc())
        .all()
    )
    return jsonify({
        "tests": [
            {
                "id": t.id,
                "title": t.title,
                "test_type": t.test_type,
                "subject_name": t.subject.name,
                "chapter_title": t.chapter.title if t.chapter else None,
                "duration_minutes": t.duration_minutes,
                "total_marks": t.total_marks,
                "question_count": len(t.questions),
            }
            for t in tests
        ]
    })


@tests_bp.get("/<int:test_id>/start")
@active_access_required
def start_test(user, test_id):
    test = Test.query.filter_by(id=test_id, is_published=True).first_or_404()
    questions = Question.query.filter_by(test_id=test.id).order_by(Question.id.asc()).all()
    return jsonify({
        "test": {
            "id": test.id,
            "title": test.title,
            "test_type": test.test_type,
            "subject_name": test.subject.name,
            "duration_minutes": test.duration_minutes,
            "total_marks": test.total_marks,
            "started_at": datetime.now(timezone.utc).isoformat(),
        },
        "questions": [
            {
                "id": q.id,
                "question_text_en": q.question_text_en,
                "question_text_hi": q.question_text_hi,
                "option_a": q.option_a,
                "option_b": q.option_b,
                "option_c": q.option_c,
                "option_d": q.option_d,
                "marks": q.marks,
            }
            for q in questions
        ],
    })


@tests_bp.post("/<int:test_id>/submit")
@active_access_required
def submit_test(user, test_id):
    test = Test.query.filter_by(id=test_id, is_published=True).first_or_404()
    data = request.get_json(silent=True) or {}
    submitted_answers = data.get("answers") or {}
    started_at_str = data.get("started_at")

    try:
        started_at = datetime.fromisoformat(started_at_str) if started_at_str else datetime.now(timezone.utc)
    except ValueError:
        started_at = datetime.now(timezone.utc)

    questions = Question.query.filter_by(test_id=test.id).order_by(Question.id.asc()).all()
    if not questions:
        return jsonify({"error": "This test has no questions."}), 400

    correct_count = 0
    wrong_count = 0
    unattempted_count = 0
    score = 0
    max_score = sum(q.marks for q in questions)

    attempt = TestAttempt(
        user_id=user.id,
        test_id=test.id,
        total_questions=len(questions),
        started_at=started_at,
        submitted_at=datetime.now(timezone.utc),
    )
    db.session.add(attempt)
    db.session.flush()

    detailed_solutions = []
    for q in questions:
        sel = submitted_answers.get(str(q.id)) or submitted_answers.get(q.id)
        if sel:
            sel = str(sel).upper()
        if sel not in ("A", "B", "C", "D"):
            sel = None
            unattempted_count += 1
            is_correct = False
        elif sel == q.correct_option:
            correct_count += 1
            score += q.marks
            is_correct = True
        else:
            wrong_count += 1
            is_correct = False

        db.session.add(
            TestAnswer(
                attempt_id=attempt.id,
                question_id=q.id,
                selected_option=sel,
                is_correct=is_correct,
            )
        )
        detailed_solutions.append({
            "question_id": q.id,
            "question_text_en": q.question_text_en,
            "question_text_hi": q.question_text_hi,
            "option_a": q.option_a,
            "option_b": q.option_b,
            "option_c": q.option_c,
            "option_d": q.option_d,
            "selected_option": sel,
            "correct_option": q.correct_option,
            "is_correct": is_correct,
            "explanation": q.explanation,
        })

    percentage = round((score / max_score) * 100, 2) if max_score > 0 else 0.0
    attempt.correct_count = correct_count
    attempt.wrong_count = wrong_count
    attempt.unattempted_count = unattempted_count
    attempt.score = score
    attempt.max_score = max_score
    attempt.percentage = percentage
    db.session.commit()

    return jsonify({
        "result": {
            "attempt_id": attempt.id,
            "test_id": test.id,
            "test_title": test.title,
            "total_questions": attempt.total_questions,
            "correct_count": correct_count,
            "wrong_count": wrong_count,
            "unattempted_count": unattempted_count,
            "score": score,
            "max_score": max_score,
            "percentage": percentage,
            "submitted_at": attempt.submitted_at.isoformat(),
        },
        "solutions": detailed_solutions,
    }), 201


@tests_bp.get("/my-results")
@login_required
def my_results(user):
    attempts = (
        TestAttempt.query.filter_by(user_id=user.id)
        .order_by(TestAttempt.submitted_at.desc())
        .all()
    )
    avg_percentage = (
        round(sum(a.percentage for a in attempts) / len(attempts), 2) if attempts else 0.0
    )
    return jsonify({
        "summary": {
            "tests_taken": len(attempts),
            "average_percentage": avg_percentage,
            "best_percentage": max((a.percentage for a in attempts), default=0.0),
        },
        "attempts": [
            {
                "attempt_id": a.id,
                "test_id": a.test_id,
                "test_title": a.test.title,
                "test_type": a.test.test_type,
                "subject_name": a.test.subject.name,
                "total_questions": a.total_questions,
                "correct_count": a.correct_count,
                "wrong_count": a.wrong_count,
                "unattempted_count": a.unattempted_count,
                "score": a.score,
                "max_score": a.max_score,
                "percentage": a.percentage,
                "submitted_at": a.submitted_at.isoformat(),
            }
            for a in attempts
        ],
    })
'''

FILES["backend/app/routes/payments.py"] = r'''import json
import uuid
from datetime import datetime, timedelta, timezone
import razorpay
from flask import Blueprint, request, jsonify, current_app
from app.extensions import db, csrf
from app.models import PaymentOrder, PaymentEvent, Membership
from app.security import login_required

payments_bp = Blueprint("payments", __name__, url_prefix="/api/payments")


def _get_razorpay_client():
    key_id = current_app.config["RAZORPAY_KEY_ID"]
    key_secret = current_app.config["RAZORPAY_KEY_SECRET"]
    if not key_id or not key_secret:
        raise RuntimeError("Razorpay credentials are not configured on the server.")
    return razorpay.Client(auth=(key_id, key_secret))


def _activate_membership_idempotent(order: PaymentOrder, payment_id: str, signature: str = None):
    if order.status == "paid":
        return Membership.query.filter_by(payment_order_id=order.id).first()

    plan = current_app.config["PLANS"].get(order.plan_code)
    if not plan:
        raise ValueError("Invalid plan in order.")

    now = datetime.now(timezone.utc)
    latest_active = (
        Membership.query.filter(
            Membership.user_id == order.user_id,
            Membership.status == "active",
            Membership.expires_at > now,
        )
        .order_by(Membership.expires_at.desc())
        .first()
    )
    starts_at = latest_active.expires_at if latest_active else now
    if starts_at.tzinfo is None:
        starts_at = starts_at.replace(tzinfo=timezone.utc)
    expires_at = starts_at + timedelta(days=plan["days"])

    order.status = "paid"
    order.razorpay_payment_id = payment_id
    if signature:
        order.razorpay_signature = signature
    order.paid_at = now

    membership = Membership(
        user_id=order.user_id,
        plan_code=order.plan_code,
        status="active",
        starts_at=starts_at,
        expires_at=expires_at,
        payment_order_id=order.id,
    )
    db.session.add(membership)
    db.session.commit()
    return membership


@payments_bp.get("/plans")
def list_plans():
    return jsonify({"plans": [{"code": k, **v} for k, v in current_app.config["PLANS"].items()]})


@payments_bp.post("/create-order")
@login_required
def create_order(user):
    data = request.get_json(silent=True) or {}
    plan_code = data.get("plan_code")
    plan = current_app.config["PLANS"].get(plan_code)
    if not plan:
        return jsonify({"error": "Invalid membership plan selected."}), 400

    try:
        client = _get_razorpay_client()
        receipt = f"ss2_{user.id}_{uuid.uuid4().hex[:10]}"
        rzp_order = client.order.create({
            "amount": plan["amount_paise"],
            "currency": "INR",
            "receipt": receipt,
            "notes": {"user_id": str(user.id), "plan_code": plan_code},
        })
    except Exception as exc:
        return jsonify({"error": f"Failed to create Razorpay order: {str(exc)}"}), 502

    order = PaymentOrder(
        user_id=user.id,
        plan_code=plan_code,
        amount_paise=plan["amount_paise"],
        currency="INR",
        razorpay_order_id=rzp_order["id"],
        status="created",
        receipt=receipt,
    )
    db.session.add(order)
    db.session.commit()

    return jsonify({
        "order_id": rzp_order["id"],
        "amount": plan["amount_paise"],
        "currency": "INR",
        "key_id": current_app.config["RAZORPAY_KEY_ID"],
        "plan": {"code": plan_code, **plan},
        "prefill": {"name": user.name, "email": user.email, "contact": user.mobile},
    }), 201


@payments_bp.post("/verify")
@login_required
def verify_payment(user):
    data = request.get_json(silent=True) or {}
    rzp_order_id = data.get("razorpay_order_id")
    rzp_payment_id = data.get("razorpay_payment_id")
    rzp_signature = data.get("razorpay_signature")

    if not all([rzp_order_id, rzp_payment_id, rzp_signature]):
        return jsonify({"error": "Missing payment verification fields."}), 400

    order = PaymentOrder.query.filter_by(razorpay_order_id=rzp_order_id, user_id=user.id).first()
    if not order:
        return jsonify({"error": "Payment order not found."}), 404

    if order.status == "paid":
        return jsonify({"message": "Payment already verified and membership active."})

    try:
        client = _get_razorpay_client()
        client.utility.verify_payment_signature({
            "razorpay_order_id": rzp_order_id,
            "razorpay_payment_id": rzp_payment_id,
            "razorpay_signature": rzp_signature,
        })
    except Exception:
        order.status = "failed"
        db.session.commit()
        return jsonify({"error": "Invalid payment signature. Membership not activated."}), 400

    membership = _activate_membership_idempotent(order, rzp_payment_id, rzp_signature)
    return jsonify({
        "message": "Payment verified successfully! Membership is now active.",
        "membership": {
            "plan_code": membership.plan_code,
            "status": membership.status,
            "starts_at": membership.starts_at.isoformat(),
            "expires_at": membership.expires_at.isoformat(),
        },
    })


@payments_bp.post("/webhook")
@csrf.exempt
def razorpay_webhook():
    payload_bytes = request.get_data()
    signature = request.headers.get("X-Razorpay-Signature", "")
    webhook_secret = current_app.config["RAZORPAY_WEBHOOK_SECRET"]

    if not webhook_secret:
        return jsonify({"error": "Webhook secret not configured"}), 500

    try:
        client = _get_razorpay_client()
        client.utility.verify_webhook_signature(
            payload_bytes.decode("utf-8"), signature, webhook_secret
        )
    except Exception:
        return jsonify({"error": "Invalid webhook signature"}), 400

    payload = json.loads(payload_bytes.decode("utf-8"))
    event_type = payload.get("event", "")
    payment_entity = payload.get("payload", {}).get("payment", {}).get("entity", {})
    rzp_order_id = payment_entity.get("order_id")
    rzp_payment_id = payment_entity.get("id")
    event_id = request.headers.get("X-Razorpay-Event-Id") or f"{event_type}:{rzp_payment_id}"

    existing_event = PaymentEvent.query.filter_by(event_id=event_id).first()
    if existing_event and existing_event.processed:
        return jsonify({"status": "already_processed"}), 200

    if not existing_event:
        existing_event = PaymentEvent(
            event_id=event_id,
            event_type=event_type,
            razorpay_order_id=rzp_order_id,
            razorpay_payment_id=rzp_payment_id,
            payload_json=payload_bytes.decode("utf-8"),
            processed=False,
        )
        db.session.add(existing_event)
        db.session.flush()

    if event_type in ("payment.captured", "order.paid") and rzp_order_id and rzp_payment_id:
        order = PaymentOrder.query.filter_by(razorpay_order_id=rzp_order_id).first()
        if order:
            _activate_membership_idempotent(order, rzp_payment_id)
    elif event_type == "payment.failed" and rzp_order_id:
        order = PaymentOrder.query.filter_by(razorpay_order_id=rzp_order_id).first()
        if order and order.status == "created":
            order.status = "failed"

    existing_event.processed = True
    db.session.commit()
    return jsonify({"status": "ok"}), 200


@payments_bp.get("/history")
@login_required
def payment_history(user):
    orders = PaymentOrder.query.filter_by(user_id=user.id).order_by(PaymentOrder.created_at.desc()).all()
    memberships = Membership.query.filter_by(user_id=user.id).order_by(Membership.created_at.desc()).all()
    return jsonify({
        "orders": [
            {
                "id": o.id,
                "plan_code": o.plan_code,
                "amount_inr": o.amount_paise // 100,
                "razorpay_order_id": o.razorpay_order_id,
                "razorpay_payment_id": o.razorpay_payment_id,
                "status": o.status,
                "created_at": o.created_at.isoformat(),
                "paid_at": o.paid_at.isoformat() if o.paid_at else None,
            }
            for o in orders
        ],
        "memberships": [
            {
                "id": m.id,
                "plan_code": m.plan_code,
                "status": m.status,
                "starts_at": m.starts_at.isoformat(),
                "expires_at": m.expires_at.isoformat(),
            }
            for m in memberships
        ],
    })
'''

FILES["backend/app/routes/admin.py"] = r'''from datetime import datetime, timedelta, timezone
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import (
    User, StudentProfile, Board, SchoolClass, Subject,
    Chapter, Note, Question, Test, TestAttempt, Membership, PaymentOrder
)
from app.security import admin_required, hash_password, save_uploaded_file, get_access_status

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/overview")
@admin_required
def overview(admin):
    total_students = User.query.filter_by(role="student").count()
    active_memberships = Membership.query.filter(
        Membership.status == "active", Membership.expires_at > datetime.now(timezone.utc)
    ).count()
    total_revenue_paise = db.session.query(
        db.func.coalesce(db.func.sum(PaymentOrder.amount_paise), 0)
    ).filter(PaymentOrder.status == "paid").scalar()
    return jsonify({
        "stats": {
            "total_students": total_students,
            "active_memberships": active_memberships,
            "total_revenue_inr": total_revenue_paise // 100,
            "total_tests": Test.query.count(),
            "total_attempts": TestAttempt.query.count(),
        }
    })


@admin_bp.get("/students")
@admin_required
def list_students(admin):
    students = User.query.filter_by(role="student").order_by(User.created_at.desc()).all()
    return jsonify({
        "students": [
            {
                "id": s.id,
                "name": s.name,
                "email": s.email,
                "mobile": s.mobile,
                "is_active": s.is_active,
                "state": s.profile.state if s.profile else None,
                "board_name": s.profile.board.name if s.profile and s.profile.board else None,
                "class_name": s.profile.school_class.name if s.profile and s.profile.school_class else None,
                "access": get_access_status(s),
                "created_at": s.created_at.isoformat(),
            }
            for s in students
        ]
    })


@admin_bp.post("/students")
@admin_required
def add_student(admin):
    data = request.get_json(silent=True) or {}
    required = ["name", "email", "mobile", "password", "state", "board_id", "class_id"]
    if not all(data.get(k) for k in required):
        return jsonify({"error": "All student fields are required."}), 400
    if User.query.filter((User.email == data["email"].lower()) | (User.mobile == data["mobile"])).first():
        return jsonify({"error": "Email or mobile already exists."}), 409

    now = datetime.now(timezone.utc)
    user = User(
        name=data["name"].strip(),
        email=data["email"].strip().lower(),
        mobile=data["mobile"].strip(),
        password_hash=hash_password(data["password"]),
        role="student",
        created_at=now,
    )
    db.session.add(user)
    db.session.flush()
    db.session.add(StudentProfile(
        user_id=user.id,
        state=data["state"].strip(),
        board_id=data["board_id"],
        class_id=data["class_id"],
        trial_started_at=now,
        trial_expires_at=now + timedelta(hours=72),
    ))
    db.session.commit()
    return jsonify({"message": "Student added successfully", "id": user.id}), 201


@admin_bp.post("/boards")
@admin_required
def create_board(admin):
    data = request.get_json(silent=True) or {}
    board = Board(name=data["name"], slug=data["slug"], description=data.get("description"))
    db.session.add(board)
    db.session.commit()
    return jsonify({"id": board.id, "name": board.name}), 201


@admin_bp.post("/classes")
@admin_required
def create_class(admin):
    data = request.get_json(silent=True) or {}
    sc = SchoolClass(
        board_id=data["board_id"],
        name=data["name"],
        slug=data["slug"],
        display_order=int(data.get("display_order", 1)),
    )
    db.session.add(sc)
    db.session.commit()
    return jsonify({"id": sc.id, "name": sc.name}), 201


@admin_bp.get("/subjects")
@admin_required
def get_all_subjects(admin):
    subjects = Subject.query.order_by(Subject.id.asc()).all()
    return jsonify({
        "subjects": [
            {
                "id": s.id,
                "class_id": s.class_id,
                "class_name": s.school_class.name,
                "board_name": s.school_class.board.name,
                "name": s.name,
                "slug": s.slug,
                "section_category": s.section_category,
            }
            for s in subjects
        ]
    })


@admin_bp.post("/subjects")
@admin_required
def create_subject(admin):
    data = request.get_json(silent=True) or {}
    subject = Subject(
        class_id=data["class_id"],
        name=data["name"],
        slug=data["slug"],
        section_category=data.get("section_category"),
        description=data.get("description"),
    )
    db.session.add(subject)
    db.session.commit()
    return jsonify({"id": subject.id, "name": subject.name}), 201


@admin_bp.get("/chapters")
@admin_required
def list_chapters(admin):
    chapters = Chapter.query.order_by(Chapter.subject_id.asc(), Chapter.chapter_number.asc()).all()
    return jsonify({
        "chapters": [
            {
                "id": ch.id,
                "subject_id": ch.subject_id,
                "subject_name": ch.subject.name,
                "class_name": ch.subject.school_class.name,
                "board_name": ch.subject.school_class.board.name,
                "chapter_number": ch.chapter_number,
                "title": ch.title,
                "summary": ch.summary,
            }
            for ch in chapters
        ]
    })


@admin_bp.post("/chapters")
@admin_required
def add_chapter(admin):
    data = request.get_json(silent=True) or {}
    ch = Chapter(
        subject_id=data["subject_id"],
        title=data["title"],
        chapter_number=int(data.get("chapter_number", 1)),
        summary=data.get("summary"),
    )
    db.session.add(ch)
    db.session.commit()
    return jsonify({"id": ch.id, "title": ch.title}), 201


@admin_bp.put("/chapters/<int:chapter_id>")
@admin_required
def edit_chapter(admin, chapter_id):
    ch = Chapter.query.get_or_404(chapter_id)
    data = request.get_json(silent=True) or {}
    if "title" in data:
        ch.title = data["title"]
    if "chapter_number" in data:
        ch.chapter_number = int(data["chapter_number"])
    if "summary" in data:
        ch.summary = data["summary"]
    db.session.commit()
    return jsonify({"message": "Chapter updated", "id": ch.id})


@admin_bp.post("/notes")
@admin_required
def upload_note(admin):
    chapter_id = request.form.get("chapter_id", type=int)
    title = request.form.get("title")
    resource_type = request.form.get("resource_type", "notes")
    language = request.form.get("language", "en")
    content_text = request.form.get("content_text", "")
    file_obj = request.files.get("file")

    if not chapter_id or not title:
        return jsonify({"error": "chapter_id and title are required."}), 400

    try:
        file_path, file_mime = save_uploaded_file(file_obj)
    except ValueError as err:
        return jsonify({"error": str(err)}), 400

    note = Note(
        chapter_id=chapter_id,
        title=title,
        resource_type=resource_type,
        language=language,
        content_text=content_text,
        file_path=file_path,
        file_mime=file_mime,
    )
    db.session.add(note)
    db.session.commit()
    return jsonify({"message": "Note uploaded successfully", "id": note.id}), 201


@admin_bp.get("/tests")
@admin_required
def admin_list_tests(admin):
    tests = Test.query.order_by(Test.id.desc()).all()
    return jsonify({
        "tests": [
            {
                "id": t.id,
                "title": t.title,
                "test_type": t.test_type,
                "subject_name": t.subject.name,
                "class_name": t.subject.school_class.name,
                "duration_minutes": t.duration_minutes,
                "total_marks": t.total_marks,
                "question_count": len(t.questions),
            }
            for t in tests
        ]
    })


@admin_bp.post("/tests")
@admin_required
def create_test(admin):
    data = request.get_json(silent=True) or {}
    test = Test(
        subject_id=data["subject_id"],
        chapter_id=data.get("chapter_id") or None,
        title=data["title"],
        test_type=data.get("test_type", "chapter_test"),
        duration_minutes=int(data.get("duration_minutes", 20)),
        total_marks=int(data.get("total_marks", 10)),
        is_published=True,
    )
    db.session.add(test)
    db.session.commit()
    return jsonify({"id": test.id, "title": test.title}), 201


@admin_bp.post("/questions")
@admin_required
def add_question(admin):
    data = request.get_json(silent=True) or {}
    q = Question(
        chapter_id=data.get("chapter_id") or None,
        test_id=data.get("test_id") or None,
        question_text_en=data["question_text_en"],
        question_text_hi=data.get("question_text_hi"),
        option_a=data["option_a"],
        option_b=data["option_b"],
        option_c=data["option_c"],
        option_d=data["option_d"],
        correct_option=data["correct_option"].upper(),
        explanation=data.get("explanation"),
        marks=int(data.get("marks", 1)),
        category=data.get("category", "mcq"),
    )
    db.session.add(q)
    if q.test_id:
        test = Test.query.get(q.test_id)
        if test:
            test.total_marks = sum(item.marks for item in test.questions) + q.marks
    db.session.commit()
    return jsonify({"id": q.id}), 201


@admin_bp.get("/results")
@admin_required
def view_all_results(admin):
    attempts = TestAttempt.query.order_by(TestAttempt.submitted_at.desc()).limit(200).all()
    return jsonify({
        "results": [
            {
                "id": a.id,
                "student_name": a.user.name,
                "student_email": a.user.email,
                "test_title": a.test.title,
                "score": a.score,
                "max_score": a.max_score,
                "percentage": a.percentage,
                "submitted_at": a.submitted_at.isoformat(),
            }
            for a in attempts
        ]
    })


@admin_bp.get("/payments")
@admin_required
def view_all_payments(admin):
    orders = PaymentOrder.query.order_by(PaymentOrder.created_at.desc()).limit(200).all()
    return jsonify({
        "payments": [
            {
                "id": o.id,
                "student_name": o.user.name,
                "student_email": o.user.email,
                "plan_code": o.plan_code,
                "amount_inr": o.amount_paise // 100,
                "razorpay_order_id": o.razorpay_order_id,
                "razorpay_payment_id": o.razorpay_payment_id,
                "status": o.status,
                "created_at": o.created_at.isoformat(),
            }
            for o in orders
        ]
    })


@admin_bp.get("/memberships")
@admin_required
def view_memberships(admin):
    memberships = Membership.query.order_by(Membership.created_at.desc()).all()
    return jsonify({
        "memberships": [
            {
                "id": m.id,
                "user_id": m.user_id,
                "student_name": m.user.name,
                "student_email": m.user.email,
                "plan_code": m.plan_code,
                "status": m.status,
                "starts_at": m.starts_at.isoformat(),
                "expires_at": m.expires_at.isoformat(),
            }
            for m in memberships
        ]
    })


@admin_bp.put("/memberships/<int:membership_id>")
@admin_required
def update_membership(admin, membership_id):
    m = Membership.query.get_or_404(membership_id)
    data = request.get_json(silent=True) or {}
    if data.get("status") in ("active", "expired", "cancelled"):
        m.status = data["status"]
    if data.get("extend_days"):
        m.expires_at = m.expires_at + timedelta(days=int(data["extend_days"]))
    db.session.commit()
    return jsonify({"message": "Membership updated"})
'''

FILES["backend/app/seed.py"] = r'''import os
from datetime import datetime, timezone
from app.extensions import db
from app.models import User, Board, SchoolClass, Subject, Chapter, Note, Test, Question
from app.security import hash_password


def seed_database():
    admin_email = os.getenv("ADMIN_EMAIL", "admin@smartstudy2.com")
    if not User.query.filter_by(email=admin_email).first():
        db.session.add(
            User(
                name="Smart Study Admin",
                email=admin_email,
                mobile="9999999999",
                password_hash=hash_password(os.getenv("ADMIN_PASSWORD", "Admin@SmartStudy2!")),
                role="admin",
                created_at=datetime.now(timezone.utc),
            )
        )

    if Board.query.first():
        db.session.commit()
        return

    mh = Board(
        name="Maharashtra State Board",
        slug="maharashtra-board",
        description="Complete SSC & HSC curriculum for Classes 1 to 12 in English & Hindi.",
    )
    cbse = Board(
        name="CBSE Board",
        slug="cbse-board",
        description="NCERT aligned curriculum, notes, and MCQ mock tests for Classes 1 to 12.",
    )
    jnv = Board(
        name="Navodaya Entrance Preparation",
        slug="navodaya-entrance",
        description="Jawahar Navodaya Vidyalaya Selection Test (JNVST) for Class 6 & Class 9.",
    )
    db.session.add_all([mh, cbse, jnv])
    db.session.flush()

    for board in (mh, cbse):
        for grade in range(1, 13):
            sc = SchoolClass(
                board_id=board.id,
                name=f"Class {grade}",
                slug=f"class-{grade}",
                display_order=grade,
            )
            db.session.add(sc)
            db.session.flush()
            subj_names = (
                ["Mathematics", "Science", "English", "Hindi", "Social Science"]
                if grade <= 10
                else ["Physics", "Chemistry", "Mathematics", "Biology", "English"]
            )
            for idx, sname in enumerate(subj_names, start=1):
                subj = Subject(
                    class_id=sc.id,
                    name=sname,
                    slug=f"{sname.lower().replace(' ', '-')}-{grade}",
                    description=f"{board.name} Class {grade} {sname} complete study package.",
                )
                db.session.add(subj)
                db.session.flush()
                if idx <= 2:
                    _seed_sample_chapter_and_test(subj, board.name, grade)

    jnv6 = SchoolClass(
        board_id=jnv.id, name="Class 6 Entrance Exam", slug="navodaya-class-6", display_order=1
    )
    db.session.add(jnv6)
    db.session.flush()
    for sname in ["Mental Ability", "Arithmetic", "Language Test"]:
        subj = Subject(
            class_id=jnv6.id,
            name=sname,
            slug=f"jnv6-{sname.lower().replace(' ', '-')}",
            section_category=sname,
            description=f"JNVST Class 6 {sname} - Notes, Chapter Tests, Mock Tests & PYQs.",
        )
        db.session.add(subj)
        db.session.flush()
        _seed_navodaya_content(subj, grade=6)

    jnv9 = SchoolClass(
        board_id=jnv.id, name="Class 9 Entrance Exam", slug="navodaya-class-9", display_order=2
    )
    db.session.add(jnv9)
    db.session.flush()
    for sname in ["Mathematics", "General Science", "English", "Hindi"]:
        subj = Subject(
            class_id=jnv9.id,
            name=sname,
            slug=f"jnv9-{sname.lower().replace(' ', '-')}",
            section_category=sname,
            description=f"JNVST Class 9 Lateral Entry {sname} - Notes, Mock Tests & PYQs.",
        )
        db.session.add(subj)
        db.session.flush()
        _seed_navodaya_content(subj, grade=9)

    db.session.commit()


def _seed_sample_chapter_and_test(subj: Subject, board_name: str, grade: int):
    ch = Chapter(
        subject_id=subj.id,
        chapter_number=1,
        title=f"Chapter 1: Fundamentals of {subj.name}",
        summary=f"Core concepts, formulas, important questions, and solved examples for {board_name} Class {grade}.",
    )
    db.session.add(ch)
    db.session.flush()

    db.session.add_all([
        Note(
            chapter_id=ch.id,
            title=f"{subj.name} Chapter 1 Revision Notes (English)",
            resource_type="notes",
            language="en",
            content_text=f"Key concepts for {subj.name} (Class {grade}):\n1. Understand core definitions.\n2. Practice step-by-step problem solving.\n3. Revise formulas daily.",
        ),
        Note(
            chapter_id=ch.id,
            title=f"{subj.name} अध्याय 1 संक्षिप्त नोट्स (Hindi)",
            resource_type="notes",
            language="hi",
            content_text=f"{subj.name} (कक्षा {grade}) के मुख्य बिंदु:\n1. सभी मूल परिभाषाओं को समझें।\n2. प्रश्नों का अभ्यास करें।\n3. सूत्रों की पुनरावृत्ति करें।",
        ),
        Note(
            chapter_id=ch.id,
            title="Important Questions & Solutions",
            resource_type="important_questions",
            language="en",
            content_text="Q1. Explain the core concept with a neat example.\nAns: State definitions clearly and solve step by step.",
        ),
    ])

    test = Test(
        subject_id=subj.id,
        chapter_id=ch.id,
        title=f"{subj.name} - Chapter 1 Practice MCQ Test",
        test_type="chapter_test",
        duration_minutes=15,
        total_marks=3,
    )
    db.session.add(test)
    db.session.flush()
    _add_sample_questions(ch.id, test.id, subj.name)


def _seed_navodaya_content(subj: Subject, grade: int):
    ch = Chapter(
        subject_id=subj.id,
        chapter_number=1,
        title=f"Unit 1: {subj.name} Core Concepts (JNV Class {grade})",
        summary=f"Exam-oriented tricks, solved examples, and previous year questions for Navodaya Class {grade}.",
    )
    db.session.add(ch)
    db.session.flush()

    db.session.add_all([
        Note(
            chapter_id=ch.id,
            title=f"Navodaya Class {grade} {subj.name} Notes (English)",
            resource_type="notes",
            language="en",
            content_text=f"JNVST Class {grade} {subj.name} Strategy:\n- Focus on accuracy and speed.\n- Solve 25 practice questions daily.",
        ),
        Note(
            chapter_id=ch.id,
            title=f"नवोदय कक्षा {grade} {subj.name} नोट्स (Hindi)",
            resource_type="notes",
            language="hi",
            content_text=f"नवोदय विद्यालय प्रवेश परीक्षा कक्षा {grade} ({subj.name}):\n- सटीकता और समय प्रबंधन पर ध्यान दें।\n- प्रतिदिन 25 प्रश्नों का अभ्यास करें।",
        ),
    ])

    for ttype, label in [("chapter_test", "Chapter Test"), ("mock_test", "Full Mock Test"), ("pyq", "Previous Year Paper (2024)")]:
        t = Test(
            subject_id=subj.id,
            chapter_id=ch.id if ttype == "chapter_test" else None,
            title=f"Navodaya Class {grade} {subj.name} - {label}",
            test_type=ttype,
            duration_minutes=20,
            total_marks=3,
        )
        db.session.add(t)
        db.session.flush()
        _add_sample_questions(ch.id, t.id, subj.name)


def _add_sample_questions(chapter_id: int, test_id: int, subj_name: str):
    db.session.add_all([
        Question(
            chapter_id=chapter_id,
            test_id=test_id,
            question_text_en=f"[{subj_name}] What is the value of 15 x 12 + 20?",
            question_text_hi=f"[{subj_name}] 15 x 12 + 20 का मान क्या है?",
            option_a="180",
            option_b="200",
            option_c="210",
            option_d="190",
            correct_option="B",
            explanation="By BODMAS: 15 x 12 = 180, then 180 + 20 = 200.",
            marks=1,
            category="mcq",
        ),
        Question(
            chapter_id=chapter_id,
            test_id=test_id,
            question_text_en=f"[{subj_name}] Which number completes the pattern: 2, 6, 12, 20, 30, ?",
            question_text_hi=f"[{subj_name}] श्रेणी को पूरा करें: 2, 6, 12, 20, 30, ?",
            option_a="40",
            option_b="42",
            option_c="44",
            option_d="36",
            correct_option="B",
            explanation="Differences are +4, +6, +8, +10, so next is +12: 30 + 12 = 42.",
            marks=1,
            category="mcq",
        ),
        Question(
            chapter_id=chapter_id,
            test_id=test_id,
            question_text_en=f"[{subj_name}] Consistent daily revision improves memory retention by:",
            question_text_hi=f"[{subj_name}] नियमित दैनिक पुनरावृत्ति से स्मरण शक्ति में सुधार होता है:",
            option_a="Active recall & spaced repetition",
            option_b="Skipping practice tests",
            option_c="Reading without notes",
            option_d="Last minute cramming",
            correct_option="A",
            explanation="Active recall combined with spaced repetition maximizes retention.",
            marks=1,
            category="mcq",
        ),
    ])
'''

FILES["backend/app/__init__.py"] = r'''from flask import Flask, jsonify
from flask_cors import CORS
from app.config import Config
from app.extensions import db, migrate, csrf, limiter


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    limiter.init_app(app)

    CORS(
        app,
        origins=[app.config["FRONTEND_URL"]],
        supports_credentials=True,
        allow_headers=["Content-Type", "X-CSRFToken", "X-CSRF-Token"],
    )

    from app.routes.auth import auth_bp
    from app.routes.content import content_bp
    from app.routes.tests import tests_bp
    from app.routes.payments import payments_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(content_bp)
    app.register_blueprint(tests_bp)
    app.register_blueprint(payments_bp)
    app.register_blueprint(admin_bp)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "app": "SMART STUDY 2"})

    return app
'''

FILES["backend/run.py"] = r'''from app import create_app
from app.seed import seed_database

app = create_app()


@app.cli.command("seed")
def seed_cmd():
    seed_database()
    print("Database seeded successfully.")


if __name__ == "__main__":
    with app.app_context():
        seed_database()
    app.run(host="0.0.0.0", port=5000, debug=True)
'''

FILES["backend/alembic.ini"] = r'''[alembic]
script_location = migrations
prepend_sys_path = .
sqlalchemy.url =

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console

[logger_sqlalchemy]
level = WARN
handlers =

[logger_alembic]
level = INFO
handlers =

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
'''

FILES["backend/migrations/env.py"] = r'''from logging.config import fileConfig
from flask import current_app
from alembic import context

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = current_app.extensions["migrate"].db.metadata


def run_migrations_offline():
    url = current_app.config["SQLALCHEMY_DATABASE_URI"]
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    connectable = current_app.extensions["migrate"].db.engine
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
'''

FILES["backend/migrations/script.py.mako"] = r'''"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade():
    ${upgrades if upgrades else "pass"}


def downgrade():
    ${downgrades if downgrades else "pass"}
'''

FILES["backend/migrations/versions/001_initial_schema.py"] = r'''"""Initial schema for SMART STUDY 2

Revision ID: 001_initial
Revises:
Create Date: 2026-12-08
"""
from alembic import op
import sqlalchemy as sa

revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(160), nullable=False),
        sa.Column("mobile", sa.String(20), nullable=False),
        sa.Column("password_hash", sa.String(256), nullable=False),
        sa.Column("role", sa.String(20), nullable=False, server_default="student"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("reset_token", sa.String(128), nullable=True),
        sa.Column("reset_token_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_mobile", "users", ["mobile"], unique=True)
    op.create_index("ix_users_role", "users", ["role"])

    op.create_table(
        "boards",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False, unique=True),
        sa.Column("slug", sa.String(80), nullable=False, unique=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "classes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("board_id", sa.Integer(), sa.ForeignKey("boards.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("slug", sa.String(80), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="1"),
        sa.UniqueConstraint("board_id", "slug", name="uq_board_class_slug"),
    )

    op.create_table(
        "student_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("state", sa.String(80), nullable=False),
        sa.Column("board_id", sa.Integer(), sa.ForeignKey("boards.id", ondelete="SET NULL"), nullable=True),
        sa.Column("class_id", sa.Integer(), sa.ForeignKey("classes.id", ondelete="SET NULL"), nullable=True),
        sa.Column("trial_started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("trial_expires_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "subjects",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("class_id", sa.Integer(), sa.ForeignKey("classes.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("slug", sa.String(100), nullable=False),
        sa.Column("section_category", sa.String(80), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.UniqueConstraint("class_id", "slug", name="uq_class_subject_slug"),
    )

    op.create_table(
        "chapters",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("subject_id", sa.Integer(), sa.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("chapter_number", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "notes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("chapter_id", sa.Integer(), sa.ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("resource_type", sa.String(40), nullable=False, server_default="notes"),
        sa.Column("language", sa.String(10), nullable=False, server_default="en"),
        sa.Column("content_text", sa.Text(), nullable=True),
        sa.Column("file_path", sa.String(300), nullable=True),
        sa.Column("file_mime", sa.String(100), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "tests",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("subject_id", sa.Integer(), sa.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("chapter_id", sa.Integer(), sa.ForeignKey("chapters.id", ondelete="SET NULL"), nullable=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("test_type", sa.String(40), nullable=False, server_default="chapter_test"),
        sa.Column("duration_minutes", sa.Integer(), nullable=False, server_default="20"),
        sa.Column("total_marks", sa.Integer(), nullable=False, server_default="10"),
        sa.Column("is_published", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "questions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("chapter_id", sa.Integer(), sa.ForeignKey("chapters.id", ondelete="SET NULL"), nullable=True),
        sa.Column("test_id", sa.Integer(), sa.ForeignKey("tests.id", ondelete="CASCADE"), nullable=True),
        sa.Column("question_text_en", sa.Text(), nullable=False),
        sa.Column("question_text_hi", sa.Text(), nullable=True),
        sa.Column("option_a", sa.String(400), nullable=False),
        sa.Column("option_b", sa.String(400), nullable=False),
        sa.Column("option_c", sa.String(400), nullable=False),
        sa.Column("option_d", sa.String(400), nullable=False),
        sa.Column("correct_option", sa.String(1), nullable=False),
        sa.Column("explanation", sa.Text(), nullable=True),
        sa.Column("marks", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("category", sa.String(40), nullable=False, server_default="mcq"),
    )

    op.create_table(
        "test_attempts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("test_id", sa.Integer(), sa.ForeignKey("tests.id", ondelete="CASCADE"), nullable=False),
        sa.Column("total_questions", sa.Integer(), nullable=False),
        sa.Column("correct_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("wrong_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("unattempted_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("score", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_score", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("percentage", sa.Float(), nullable=False, server_default="0"),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "test_answers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("attempt_id", sa.Integer(), sa.ForeignKey("test_attempts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("question_id", sa.Integer(), sa.ForeignKey("questions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("selected_option", sa.String(1), nullable=True),
        sa.Column("is_correct", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.UniqueConstraint("attempt_id", "question_id", name="uq_attempt_question"),
    )

    op.create_table(
        "payment_orders",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("plan_code", sa.String(30), nullable=False),
        sa.Column("amount_paise", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(10), nullable=False, server_default="INR"),
        sa.Column("razorpay_order_id", sa.String(100), nullable=False, unique=True),
        sa.Column("razorpay_payment_id", sa.String(100), nullable=True, unique=True),
        sa.Column("razorpay_signature", sa.String(256), nullable=True),
        sa.Column("status", sa.String(30), nullable=False, server_default="created"),
        sa.Column("receipt", sa.String(80), nullable=False, unique=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
    )

    op.create_table(
        "memberships",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("plan_code", sa.String(30), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="active"),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("payment_order_id", sa.Integer(), sa.ForeignKey("payment_orders.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "payment_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("event_id", sa.String(120), nullable=False, unique=True),
        sa.Column("event_type", sa.String(80), nullable=False),
        sa.Column("razorpay_order_id", sa.String(100), nullable=True),
        sa.Column("razorpay_payment_id", sa.String(100), nullable=True),
        sa.Column("payload_json", sa.Text(), nullable=False),
        sa.Column("processed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade():
    for tbl in [
        "payment_events", "memberships", "payment_orders", "test_answers",
        "test_attempts", "questions", "tests", "notes", "chapters",
        "subjects", "student_profiles", "classes", "boards", "users",
    ]:
        op.drop_table(tbl)
'''

# ==========================================
# FRONTEND FILES
# ==========================================
FILES["frontend/package.json"] = r'''{
  "name": "smart-study-2-frontend",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "lucide-react": "^0.453.0",
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-router-dom": "^6.26.2"
  },
  "devDependencies": {
    "@types/react": "^18.3.11",
    "@types/react-dom": "^18.3.1",
    "@vitejs/plugin-react": "^4.3.3",
    "autoprefixer": "^10.4.20",
    "postcss": "^10.4.20",
    "tailwindcss": "^3.4.14",
    "typescript": "^5.6.3",
    "vite": "^5.4.9"
  }
}
'''

FILES["frontend/.env.example"] = r'''VITE_API_BASE_URL=http://localhost:5000
'''

FILES["frontend/index.html"] = r'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>SMART STUDY 2 — Smart Learning, Better Future.</title>
    <script src="https://checkout.razorpay.com/v1/checkout.js"></script>
  </head>
  <body class="bg-slate-50 text-slate-900 antialiased">
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
'''

FILES["frontend/tailwind.config.js"] = r'''export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: { brand: { blue: "#2563EB", purple: "#7C3AED", dark: "#1E1B4B" } },
    },
  },
  plugins: [],
};
'''

FILES["frontend/postcss.config.js"] = r'''export default { plugins: { tailwindcss: {}, autoprefixer: {} } };
'''

FILES["frontend/tsconfig.json"] = r'''{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true
  },
  "include": ["src"]
}
'''

FILES["frontend/vite.config.ts"] = r'''import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: { port: 5173 },
});
'''

FILES["frontend/src/index.css"] = r'''@tailwind base;
@tailwind components;
@tailwind utilities;
'''

FILES["frontend/src/types/index.ts"] = r'''export interface AccessStatus {
  has_access: boolean;
  access_type: "trial" | "membership" | "expired" | "admin";
  trial_active: boolean;
  trial_remaining_seconds: number;
  trial_expires_at: string | null;
  membership_active: boolean;
  membership_plan: string | null;
  membership_expires_at: string | null;
}

export interface UserProfile {
  state: string;
  board_id: number | null;
  board_name: string | null;
  board_slug: string | null;
  class_id: number | null;
  class_name: string | null;
  class_slug: string | null;
}

export interface User {
  id: number;
  name: string;
  email: string;
  mobile: string;
  role: "student" | "admin";
  profile: UserProfile | null;
  access: AccessStatus;
}

export interface BoardClass {
  id: number;
  name: string;
  slug: string;
  display_order: number;
}

export interface Board {
  id: number;
  name: string;
  slug: string;
  description: string;
  classes: BoardClass[];
}

export interface Subject {
  id: number;
  name: string;
  slug: string;
  section_category: string | null;
  description: string | null;
  chapter_count: number;
  test_count: number;
}

export interface Plan {
  code: string;
  name: string;
  amount_inr: number;
  amount_paise: number;
  days: number;
}
'''

FILES["frontend/src/api/client.ts"] = r'''const rawBase = import.meta.env.VITE_API_BASE_URL;
const API_BASE = rawBase !== undefined ? rawBase : "http://localhost:5000";

let cachedCsrfToken: string | null = null;

async function ensureCsrfToken(): Promise<string> {
  if (cachedCsrfToken) return cachedCsrfToken;
  const res = await fetch(`${API_BASE}/api/auth/csrf-token`, { credentials: "include" });
  const data = await res.json();
  cachedCsrfToken = data.csrf_token;
  return data.csrf_token;
}

export function clearCsrfCache() {
  cachedCsrfToken = null;
}

export async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const method = (options.method || "GET").toUpperCase();
  const headers: Record<string, string> = { ...(options.headers as Record<string, string>) };

  if (!(options.body instanceof FormData) && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }

  if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
    headers["X-CSRFToken"] = await ensureCsrfToken();
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    method,
    headers,
    credentials: "include",
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (res.status === 400 && String(data?.message || data?.error || "").includes("CSRF")) {
      clearCsrfCache();
    }
    throw new Error(data.error || data.message || `Request failed (${res.status})`);
  }
  return data as T;
}

export function getFileUrl(relativePath: string): string {
  return `${API_BASE}${relativePath}`;
}
'''

FILES["frontend/src/context/AuthContext.tsx"] = r'''import React, { createContext, useContext, useEffect, useState } from "react";
import { apiRequest, clearCsrfCache } from "../api/client";
import { User } from "../types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  refreshUser: () => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue>({
  user: null,
  loading: true,
  refreshUser: async () => {},
  logout: async () => {},
});

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = async () => {
    try {
      const data = await apiRequest<{ user: User | null }>("/api/auth/me");
      setUser(data.user);
    } catch {
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  const logout = async () => {
    await apiRequest("/api/auth/logout", { method: "POST" });
    clearCsrfCache();
    setUser(null);
  };

  useEffect(() => {
    refreshUser();
  }, []);

  return (
    <AuthContext.Provider value={{ user, loading, refreshUser, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
'''

FILES["frontend/src/components/Navbar.tsx"] = r'''import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { GraduationCap, Menu, X, ShieldCheck, LogOut, LayoutDashboard } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export const Navbar: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-blue-600 to-purple-600 text-white shadow-md">
            <GraduationCap className="h-6 w-6" />
          </div>
          <div>
            <span className="block text-lg font-extrabold tracking-tight bg-gradient-to-r from-blue-700 to-purple-700 bg-clip-text text-transparent">
              SMART STUDY 2
            </span>
            <span className="block text-[10px] font-medium uppercase tracking-wider text-slate-500">
              Smart Learning, Better Future.
            </span>
          </div>
        </Link>

        <nav className="hidden items-center gap-6 text-sm font-semibold text-slate-700 md:flex">
          <a href="/#categories" className="hover:text-blue-600">Categories</a>
          <a href="/#plans" className="hover:text-blue-600">Plans</a>
          <a href="/#features" className="hover:text-blue-600">Features</a>
          <a href="/#about" className="hover:text-blue-600">About</a>
          <a href="/#contact" className="hover:text-blue-600">Contact</a>
        </nav>

        <div className="hidden items-center gap-3 md:flex">
          {user ? (
            <>
              <Link
                to={user.role === "admin" ? "/admin" : "/dashboard"}
                className="inline-flex items-center gap-1.5 rounded-lg bg-blue-50 px-3.5 py-2 text-sm font-semibold text-blue-700 hover:bg-blue-100"
              >
                {user.role === "admin" ? <ShieldCheck className="h-4 w-4" /> : <LayoutDashboard className="h-4 w-4" />}
                {user.role === "admin" ? "Admin Panel" : "Dashboard"}
              </Link>
              <button
                onClick={handleLogout}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-3.5 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-100"
              >
                <LogOut className="h-4 w-4" /> Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="rounded-lg px-4 py-2 text-sm font-semibold text-blue-700 hover:bg-blue-50">
                Login
              </Link>
              <Link
                to="/register"
                className="rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 px-4 py-2 text-sm font-semibold text-white shadow hover:opacity-95"
              >
                Register (3-Day Free Trial)
              </Link>
            </>
          )}
        </div>

        <button onClick={() => setOpen(!open)} className="rounded-lg p-2 text-slate-700 md:hidden">
          {open ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </div>

      {open && (
        <div className="border-t border-slate-200 bg-white px-4 py-4 space-y-3 md:hidden">
          <div className="flex flex-col gap-2 text-sm font-semibold text-slate-700">
            <a href="/#categories" onClick={() => setOpen(false)}>Categories</a>
            <a href="/#plans" onClick={() => setOpen(false)}>Membership Plans</a>
            <a href="/#features" onClick={() => setOpen(false)}>Features</a>
            <a href="/#contact" onClick={() => setOpen(false)}>Contact Us</a>
          </div>
          <div className="flex flex-col gap-2 pt-2 border-t">
            {user ? (
              <>
                <Link to={user.role === "admin" ? "/admin" : "/dashboard"} className="rounded-lg bg-blue-600 py-2 text-center text-sm font-semibold text-white">
                  Dashboard
                </Link>
                <button onClick={handleLogout} className="rounded-lg border py-2 text-sm font-semibold text-slate-700">
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="rounded-lg border border-blue-600 py-2 text-center text-sm font-semibold text-blue-600">Login</Link>
                <Link to="/register" className="rounded-lg bg-gradient-to-r from-blue-600 to-purple-600 py-2 text-center text-sm font-semibold text-white">Register Free</Link>
              </>
            )}
          </div>
        </div>
      )}
    </header>
  );
};
'''

FILES["frontend/src/components/Footer.tsx"] = r'''import React from "react";
import { GraduationCap } from "lucide-react";

export const Footer: React.FC = () => (
  <footer className="border-t border-slate-200 bg-slate-900 text-slate-300">
    <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-4 py-8 sm:flex-row sm:px-6">
      <div className="flex items-center gap-2">
        <GraduationCap className="h-6 w-6 text-purple-400" />
        <span className="font-bold text-white">SMART STUDY 2</span>
        <span className="text-xs text-slate-400">— Smart Learning, Better Future.</span>
      </div>
      <p className="text-xs text-slate-400">
        © {new Date().getFullYear()} SMART STUDY 2. Maharashtra Board • CBSE • Navodaya Preparation.
      </p>
    </div>
  </footer>
);
'''

FILES["frontend/src/components/ProtectedRoute.tsx"] = r'''import React from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export const ProtectedRoute: React.FC<{ children: React.ReactNode; requireAdmin?: boolean }> = ({
  children,
  requireAdmin = false,
}) => {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <div className="h-10 w-10 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  if (requireAdmin && user.role !== "admin") return <Navigate to="/dashboard" replace />;
  return <>{children}</>;
};
'''

FILES["frontend/src/components/RazorpayCheckout.tsx"] = r'''import { apiRequest } from "../api/client";

declare global {
  interface Window {
    Razorpay: any;
  }
}

export async function initiateRazorpayPayment(
  planCode: string,
  onSuccess: () => void,
  onError: (msg: string) => void
) {
  try {
    const orderData = await apiRequest<{
      order_id: string;
      amount: number;
      currency: string;
      key_id: string;
      plan: { name: string };
      prefill: { name: string; email: string; contact: string };
    }>("/api/payments/create-order", {
      method: "POST",
      body: JSON.stringify({ plan_code: planCode }),
    });

    if (!window.Razorpay) {
      onError("Razorpay checkout SDK failed to load. Check internet connection.");
      return;
    }

    const rzp = new window.Razorpay({
      key: orderData.key_id,
      amount: orderData.amount,
      currency: orderData.currency,
      name: "SMART STUDY 2",
      description: orderData.plan.name,
      order_id: orderData.order_id,
      prefill: orderData.prefill,
      theme: { color: "#4F46E5" },
      handler: async (response: {
        razorpay_order_id: string;
        razorpay_payment_id: string;
        razorpay_signature: string;
      }) => {
        try {
          await apiRequest("/api/payments/verify", {
            method: "POST",
            body: JSON.stringify(response),
          });
          onSuccess();
        } catch (err: any) {
          onError(err.message || "Payment signature verification failed.");
        }
      },
      modal: {
        ondismiss: () => onError("Payment cancelled before completion."),
      },
    });
    rzp.open();
  } catch (err: any) {
    onError(err.message || "Unable to initiate payment.");
  }
}
'''

FILES["frontend/src/pages/HomePage.tsx"] = r'''import React from "react";
import { Link } from "react-router-dom";
import {
  Award, Clock, CheckCircle2, Sparkles, Mail, Phone, MapPin, ArrowRight, FileText, BrainCircuit
} from "lucide-react";

const PLANS = [
  { code: "1_month", name: "1 Month", price: "₹50", desc: "Full access for 30 days" },
  { code: "3_months", name: "3 Months", price: "₹120", desc: "Save ₹30 • 90 days access" },
  { code: "6_months", name: "6 Months", price: "₹200", desc: "Most Popular • 180 days access", popular: true },
  { code: "1_year", name: "1 Year", price: "₹300", desc: "Best Value • 365 days access" },
];

export const HomePage: React.FC = () => {
  return (
    <div>
      <section className="relative overflow-hidden bg-gradient-to-br from-blue-700 via-indigo-700 to-purple-700 text-white">
        <div className="mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:py-28">
          <div className="max-w-3xl">
            <span className="inline-flex items-center gap-2 rounded-full bg-white/15 px-4 py-1.5 text-xs font-semibold tracking-wide backdrop-blur">
              <Sparkles className="h-4 w-4 text-yellow-300" /> 3 Days Full Free Access on Registration
            </span>
            <h1 className="mt-5 text-4xl font-extrabold tracking-tight sm:text-6xl">
              SMART STUDY 2
            </h1>
            <p className="mt-2 text-xl font-semibold text-purple-200">
              Smart Learning, Better Future.
            </p>
            <p className="mt-4 text-base text-blue-100 sm:text-lg">
              India's structured digital learning platform for Maharashtra State Board (Classes 1–12),
              CBSE Board (Classes 1–12), and Jawahar Navodaya Vidyalaya Entrance (Class 6 & Class 9).
              Bilingual Notes (Hindi & English), Chapter Tests, Mock Tests & Instant Analytics.
            </p>
            <div className="mt-8 flex flex-wrap gap-4">
              <Link
                to="/register"
                className="inline-flex items-center gap-2 rounded-xl bg-white px-6 py-3.5 text-sm font-bold text-blue-700 shadow-lg hover:bg-blue-50"
              >
                Start 3-Day Free Trial <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/login"
                className="inline-flex items-center gap-2 rounded-xl border border-white/40 bg-white/10 px-6 py-3.5 text-sm font-bold text-white hover:bg-white/20"
              >
                Student Login
              </Link>
            </div>
          </div>
        </div>
      </section>

      <section id="categories" className="mx-auto max-w-7xl px-4 py-16 sm:px-6">
        <div className="text-center">
          <h2 className="text-3xl font-extrabold text-slate-900">Education Categories</h2>
          <p className="mt-2 text-slate-600">Structured notes, important questions, and online test series for every learner.</p>
        </div>
        <div className="mt-10 grid gap-6 md:grid-cols-3">
          {[
            {
              title: "Maharashtra State Board",
              sub: "Classes 1 to 12 (SSC & HSC)",
              desc: "Chapter-wise bilingual notes, textbook solutions, board exam important questions, and MCQ tests.",
              badge: "Classes 1–12",
              color: "from-blue-600 to-blue-700",
            },
            {
              title: "CBSE Board",
              sub: "Classes 1 to 12 (NCERT Aligned)",
              desc: "Comprehensive NCERT chapter notes in English & Hindi, PDF guides, practice sheets, and timed tests.",
              badge: "Classes 1–12",
              color: "from-indigo-600 to-purple-600",
            },
            {
              title: "Navodaya Entrance Preparation",
              sub: "Class 6 & Class 9 Entrance Exams",
              desc: "Dedicated Mental Ability, Arithmetic, Language Test (Class 6) & Maths, Science, English, Hindi (Class 9) + PYQs.",
              badge: "Class 6 & 9",
              color: "from-purple-600 to-fuchsia-600",
            },
          ].map((cat) => (
            <div key={cat.title} className="group rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:-translate-y-1 hover:shadow-lg">
              <div className={`inline-flex rounded-xl bg-gradient-to-r ${cat.color} px-3 py-1 text-xs font-bold text-white`}>
                {cat.badge}
              </div>
              <h3 className="mt-4 text-xl font-bold text-slate-900">{cat.title}</h3>
              <p className="text-sm font-semibold text-blue-600">{cat.sub}</p>
              <p className="mt-3 text-sm text-slate-600">{cat.desc}</p>
              <Link to="/register" className="mt-5 inline-flex items-center gap-1 text-sm font-bold text-purple-700 hover:underline">
                Explore Curriculum <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          ))}
        </div>
      </section>

      <section id="features" className="bg-slate-100/80 py-16">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <h2 className="text-center text-3xl font-extrabold text-slate-900">Why Students Love SMART STUDY 2</h2>
          <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {[
              { icon: Clock, title: "3-Day Full Free Trial", desc: "Instant 72-hour unrestricted access to all notes, mock tests, and PDFs." },
              { icon: FileText, title: "Hindi & English Notes", desc: "Switch languages effortlessly with downloadable PDF & image resources." },
              { icon: BrainCircuit, title: "Smart Online Test Engine", desc: "Timed MCQs, question palette navigation, instant scoring & solutions." },
              { icon: Award, title: "Progress Tracking", desc: "Track test scores, accuracy percentages, and chapter-wise mastery." },
            ].map((f) => (
              <div key={f.title} className="rounded-2xl bg-white p-6 shadow-sm border border-slate-200/70">
                <f.icon className="h-8 w-8 text-blue-600" />
                <h3 className="mt-4 font-bold text-slate-900">{f.title}</h3>
                <p className="mt-2 text-sm text-slate-600">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="plans" className="mx-auto max-w-7xl px-4 py-16 sm:px-6">
        <div className="text-center">
          <h2 className="text-3xl font-extrabold text-slate-900">Affordable Membership Plans</h2>
          <p className="mt-2 text-slate-600">Start with 3 days free. Upgrade anytime with secure Razorpay checkout.</p>
        </div>
        <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {PLANS.map((p) => (
            <div
              key={p.code}
              className={`rounded-2xl border p-6 shadow-sm ${
                p.popular
                  ? "border-purple-600 bg-gradient-to-b from-purple-50 to-white ring-2 ring-purple-600/20"
                  : "border-slate-200 bg-white"
              }`}
            >
              {p.popular && (
                <span className="rounded-full bg-purple-600 px-3 py-1 text-xs font-bold text-white">POPULAR</span>
              )}
              <h3 className="mt-3 text-lg font-bold text-slate-900">{p.name}</h3>
              <div className="mt-2 text-4xl font-extrabold text-blue-700">{p.price}</div>
              <p className="mt-1 text-xs text-slate-500">{p.desc}</p>
              <ul className="mt-5 space-y-2 text-sm text-slate-700">
                <li className="flex items-center gap-2"><CheckCircle2 className="h-4 w-4 text-green-600" /> All Notes & PDFs</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="h-4 w-4 text-green-600" /> Chapter & Mock Tests</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="h-4 w-4 text-green-600" /> Detailed Solutions</li>
              </ul>
              <Link
                to="/register"
                className="mt-6 block rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 py-2.5 text-center text-sm font-bold text-white hover:opacity-95"
              >
                Get Started
              </Link>
            </div>
          ))}
        </div>
      </section>

      <section id="about" className="border-t border-slate-200 bg-white py-16">
        <div className="mx-auto grid max-w-7xl gap-10 px-4 sm:px-6 md:grid-cols-2">
          <div>
            <h2 className="text-2xl font-extrabold text-slate-900">About SMART STUDY 2</h2>
            <p className="mt-4 text-sm leading-relaxed text-slate-600">
              SMART STUDY 2 is dedicated to making high-quality school and entrance exam preparation accessible
              to every student across India at pocket-friendly prices. Whether preparing for Maharashtra Board,
              CBSE Board, or cracking the Navodaya Entrance Test, our structured notes and real-time MCQ engine
              empower students to build confidence and excel.
            </p>
          </div>
          <div id="contact" className="rounded-2xl bg-slate-50 p-6 border border-slate-200">
            <h2 className="text-2xl font-extrabold text-slate-900">Contact Us</h2>
            <div className="mt-4 space-y-3 text-sm text-slate-700">
              <p className="flex items-center gap-2"><Mail className="h-4 w-4 text-blue-600" /> support@smartstudy2.com</p>
              <p className="flex items-center gap-2"><Phone className="h-4 w-4 text-blue-600" /> +91 98765 43210</p>
              <p className="flex items-center gap-2"><MapPin className="h-4 w-4 text-blue-600" /> Pune, Maharashtra, India</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};
'''

FILES["frontend/src/pages/AuthPages.tsx"] = r'''import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiRequest } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Board } from "../types";

export const RegisterPage: React.FC = () => {
  const { refreshUser } = useAuth();
  const navigate = useNavigate();
  const [boards, setBoards] = useState<Board[]>([]);
  const [form, setForm] = useState({
    name: "", mobile: "", email: "", password: "", state: "Maharashtra", board_id: "", class_id: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    apiRequest<{ boards: Board[] }>("/api/content/boards").then((d) => {
      setBoards(d.boards);
      if (d.boards.length > 0) {
        const b = d.boards[0];
        setForm((prev) => ({
          ...prev,
          board_id: String(b.id),
          class_id: b.classes[0] ? String(b.classes[0].id) : "",
        }));
      }
    });
  }, []);

  const selectedBoard = boards.find((b) => String(b.id) === form.board_id);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await apiRequest("/api/auth/register", {
        method: "POST",
        body: JSON.stringify({
          ...form,
          board_id: Number(form.board_id),
          class_id: Number(form.class_id),
        }),
      });
      await refreshUser();
      navigate("/dashboard");
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-lg px-4 py-12">
      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-extrabold text-slate-900">Student Registration</h1>
        <p className="mt-1 text-sm text-purple-700 font-semibold">Includes 3 Days Full Free Access immediately!</p>
        {error && <div className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div>}
        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <input className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="Full Name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <div className="grid gap-4 sm:grid-cols-2">
            <input className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="Mobile Number (10 digits)" required value={form.mobile} onChange={(e) => setForm({ ...form, mobile: e.target.value })} />
            <input type="email" className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="Email Address" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <input type="password" className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="Password (min 6 chars)" required value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
            <input className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="State (e.g., Maharashtra)" required value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} />
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600">Select Board / Exam</label>
              <select
                className="w-full rounded-xl border px-3 py-2.5 text-sm"
                value={form.board_id}
                onChange={(e) => {
                  const b = boards.find((item) => String(item.id) === e.target.value);
                  setForm({ ...form, board_id: e.target.value, class_id: b?.classes[0] ? String(b.classes[0].id) : "" });
                }}
              >
                {boards.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600">Select Class</label>
              <select
                className="w-full rounded-xl border px-3 py-2.5 text-sm"
                value={form.class_id}
                onChange={(e) => setForm({ ...form, class_id: e.target.value })}
              >
                {selectedBoard?.classes.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
          </div>
          <button disabled={loading} className="w-full rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 py-3 text-sm font-bold text-white shadow hover:opacity-95 disabled:opacity-60">
            {loading ? "Creating Account..." : "Register & Start 3-Day Free Trial"}
          </button>
        </form>
        <p className="mt-4 text-center text-sm text-slate-600">
          Already have an account? <Link to="/login" className="font-bold text-blue-600">Login</Link>
        </p>
      </div>
    </div>
  );
};

export const LoginPage: React.FC = () => {
  const { refreshUser } = useAuth();
  const navigate = useNavigate();
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      const res = await apiRequest<{ user: { role: string } }>("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ email: identifier, password }),
      });
      await refreshUser();
      navigate(res.user.role === "admin" ? "/admin" : "/dashboard");
    } catch (err: any) {
      setError(err.message);
    }
  };

  return (
    <div className="mx-auto max-w-md px-4 py-16">
      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-extrabold text-slate-900">Welcome Back</h1>
        <p className="mt-1 text-sm text-slate-600">Login to SMART STUDY 2</p>
        {error && <div className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div>}
        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <input className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="Email or Mobile Number" required value={identifier} onChange={(e) => setIdentifier(e.target.value)} />
          <input type="password" className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="Password" required value={password} onChange={(e) => setPassword(e.target.value)} />
          <button className="w-full rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 py-3 text-sm font-bold text-white">Login</button>
        </form>
        <div className="mt-4 flex justify-between text-xs font-semibold">
          <Link to="/forgot-password" className="text-blue-600 hover:underline">Forgot Password?</Link>
          <Link to="/register" className="text-purple-700 hover:underline">New Student? Register</Link>
        </div>
      </div>
    </div>
  );
};

export const ForgotResetPasswordPage: React.FC = () => {
  const [email, setEmail] = useState("");
  const [token, setToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const requestReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    try {
      const res = await apiRequest<{ message: string; reset_token_preview?: string }>("/api/auth/forgot-password", {
        method: "POST",
        body: JSON.stringify({ email }),
      });
      setMsg(res.message + (res.reset_token_preview ? ` Token: ${res.reset_token_preview}` : ""));
      if (res.reset_token_preview) setToken(res.reset_token_preview);
    } catch (e: any) { setErr(e.message); }
  };

  const confirmReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    try {
      const res = await apiRequest<{ message: string }>("/api/auth/reset-password", {
        method: "POST",
        body: JSON.stringify({ token, new_password: newPassword }),
      });
      setMsg(res.message);
    } catch (e: any) { setErr(e.message); }
  };

  return (
    <div className="mx-auto max-w-md px-4 py-12 space-y-6">
      <div className="rounded-2xl border bg-white p-6 shadow-sm">
        <h2 className="text-xl font-bold">Forgot Password</h2>
        {msg && <div className="mt-3 rounded-lg bg-green-50 p-3 text-xs text-green-800 break-all">{msg}</div>}
        {err && <div className="mt-3 rounded-lg bg-red-50 p-3 text-xs text-red-700">{err}</div>}
        <form onSubmit={requestReset} className="mt-4 space-y-3">
          <input type="email" className="w-full rounded-xl border px-3 py-2 text-sm" placeholder="Registered Email" required value={email} onChange={(e) => setEmail(e.target.value)} />
          <button className="w-full rounded-xl bg-blue-600 py-2.5 text-sm font-bold text-white">Generate Reset Token</button>
        </form>
        <form onSubmit={confirmReset} className="mt-6 space-y-3 border-t pt-4">
          <h3 className="text-sm font-bold">Reset Password with Token</h3>
          <input className="w-full rounded-xl border px-3 py-2 text-sm" placeholder="Reset Token" required value={token} onChange={(e) => setToken(e.target.value)} />
          <input type="password" className="w-full rounded-xl border px-3 py-2 text-sm" placeholder="New Password" required value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
          <button className="w-full rounded-xl bg-purple-600 py-2.5 text-sm font-bold text-white">Reset Password</button>
        </form>
      </div>
    </div>
  );
};
'''

FILES["frontend/src/pages/DashboardPage.tsx"] = r'''import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Clock, BookOpen, CheckSquare, TrendingUp, Lock, CreditCard, Award } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { apiRequest } from "../api/client";
import { Subject } from "../types";

function formatRemaining(seconds: number): string {
  if (seconds <= 0) return "Expired";
  const d = Math.floor(seconds / 86400);
  const h = Math.floor((seconds % 86400) / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  return `${d}d ${h}h ${m}m ${s}s`;
}

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [tests, setTests] = useState<any[]>([]);
  const [results, setResults] = useState<{ summary: any; attempts: any[] }>({
    summary: { tests_taken: 0, average_percentage: 0, best_percentage: 0 },
    attempts: [],
  });
  const [countdown, setCountdown] = useState(user?.access.trial_remaining_seconds || 0);

  useEffect(() => {
    setCountdown(user?.access.trial_remaining_seconds || 0);
  }, [user]);

  useEffect(() => {
    if (countdown <= 0) return;
    const t = setInterval(() => setCountdown((c) => Math.max(0, c - 1)), 1000);
    return () => clearInterval(t);
  }, [countdown > 0]);

  useEffect(() => {
    if (!user?.profile?.class_id) return;
    if (user.access.has_access) {
      apiRequest<{ subjects: Subject[] }>(`/api/content/classes/${user.profile.class_id}/subjects`)
        .then((d) => setSubjects(d.subjects))
        .catch(() => {});
      apiRequest<{ tests: any[] }>(`/api/tests/class/${user.profile.class_id}`)
        .then((d) => setTests(d.tests))
        .catch(() => {});
    }
    apiRequest<{ summary: any; attempts: any[] }>("/api/tests/my-results")
      .then((d) => setResults(d))
      .catch(() => {});
  }, [user]);

  if (!user) return null;

  const chapterTests = tests.filter((t) => t.test_type === "chapter_test");
  const mockTests = tests.filter((t) => t.test_type !== "chapter_test");

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 space-y-8">
      <div className="rounded-2xl bg-gradient-to-r from-blue-700 to-purple-700 p-6 text-white shadow-md flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-blue-200">Student Dashboard</p>
          <h1 className="mt-1 text-2xl font-extrabold">Hello, {user.name}</h1>
          <p className="mt-1 text-sm text-blue-100">
            {user.profile?.board_name || "Board"} • {user.profile?.class_name || "Class"} • {user.profile?.state}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          {user.access.membership_active ? (
            <div className="rounded-xl bg-emerald-500/20 border border-emerald-300/40 px-4 py-2.5">
              <div className="text-xs text-emerald-100 font-semibold">Membership Active</div>
              <div className="text-sm font-bold">{user.access.membership_plan?.replace("_", " ").toUpperCase()}</div>
            </div>
          ) : user.access.trial_active ? (
            <div className="rounded-xl bg-white/15 border border-white/25 px-4 py-2.5">
              <div className="flex items-center gap-1.5 text-xs text-yellow-200 font-semibold">
                <Clock className="h-3.5 w-3.5" /> 3-Day Free Trial Remaining
              </div>
              <div className="text-base font-extrabold tabular-nums">{formatRemaining(countdown)}</div>
            </div>
          ) : (
            <div className="rounded-xl bg-red-500/25 border border-red-300/50 px-4 py-2.5">
              <div className="text-xs font-semibold text-red-100">Trial Expired</div>
              <div className="text-sm font-bold">Upgrade Required</div>
            </div>
          )}
          <Link
            to="/pricing"
            className="inline-flex items-center gap-1.5 rounded-xl bg-white px-4 py-2.5 text-sm font-bold text-blue-700 shadow hover:bg-blue-50"
          >
            <CreditCard className="h-4 w-4" /> Membership Plans
          </Link>
        </div>
      </div>

      {!user.access.has_access && (
        <div className="rounded-2xl border-2 border-red-200 bg-red-50 p-6 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <Lock className="h-8 w-8 text-red-600 shrink-0" />
            <div>
              <h2 className="font-bold text-red-900">Your 72-Hour Free Trial Has Ended</h2>
              <p className="text-sm text-red-700">Unlock all notes, chapters, MCQ tests, and mock papers starting at just ₹50/month.</p>
            </div>
          </div>
          <Link to="/pricing" className="rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 px-5 py-2.5 text-sm font-bold text-white">
            Activate Membership
          </Link>
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 text-sm font-semibold">Tests Completed <CheckSquare className="h-5 w-5 text-blue-600" /></div>
          <div className="mt-2 text-3xl font-extrabold text-slate-900">{results.summary.tests_taken}</div>
        </div>
        <div className="rounded-2xl border bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 text-sm font-semibold">Average Score <TrendingUp className="h-5 w-5 text-purple-600" /></div>
          <div className="mt-2 text-3xl font-extrabold text-slate-900">{results.summary.average_percentage}%</div>
        </div>
        <div className="rounded-2xl border bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 text-sm font-semibold">Best Score <Award className="h-5 w-5 text-emerald-600" /></div>
          <div className="mt-2 text-3xl font-extrabold text-slate-900">{results.summary.best_percentage}%</div>
        </div>
      </div>

      <section>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-extrabold text-slate-900">Your Subjects & Notes</h2>
          <Link to="/study" className="text-sm font-bold text-blue-600 hover:underline">Browse All Boards & Navodaya</Link>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {subjects.map((s) => (
            <Link
              key={s.id}
              to={`/study?subjectId=${s.id}`}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm hover:border-blue-400 hover:shadow-md transition"
            >
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
                  <BookOpen className="h-5 w-5" />
                </div>
                <div>
                  <h3 className="font-bold text-slate-900">{s.name}</h3>
                  <p className="text-xs text-slate-500">{s.chapter_count} Chapters • {s.test_count} Tests</p>
                </div>
              </div>
            </Link>
          ))}
        </div>
      </section>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-2xl border bg-white p-6 shadow-sm">
          <h3 className="text-lg font-extrabold text-slate-900">Chapter Tests</h3>
          <div className="mt-4 space-y-3">
            {chapterTests.length === 0 && <p className="text-sm text-slate-500">No chapter tests available yet.</p>}
            {chapterTests.map((t) => (
              <div key={t.id} className="flex items-center justify-between rounded-xl border p-3.5">
                <div>
                  <div className="font-semibold text-sm">{t.title}</div>
                  <div className="text-xs text-slate-500">{t.question_count} Qs • {t.duration_minutes} mins</div>
                </div>
                <Link to={`/test/${t.id}`} className="rounded-lg bg-blue-600 px-3 py-1.5 text-xs font-bold text-white">Start</Link>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-2xl border bg-white p-6 shadow-sm">
          <h3 className="text-lg font-extrabold text-slate-900">Mock Tests & Previous Year Papers</h3>
          <div className="mt-4 space-y-3">
            {mockTests.length === 0 && <p className="text-sm text-slate-500">Select Navodaya or explore tests in Study Material.</p>}
            {mockTests.map((t) => (
              <div key={t.id} className="flex items-center justify-between rounded-xl border p-3.5">
                <div>
                  <div className="font-semibold text-sm">{t.title}</div>
                  <div className="text-xs text-purple-600 font-semibold uppercase">{t.test_type.replace("_", " ")} • {t.duration_minutes} mins</div>
                </div>
                <Link to={`/test/${t.id}`} className="rounded-lg bg-purple-600 px-3 py-1.5 text-xs font-bold text-white">Attempt</Link>
              </div>
            ))}
          </div>
        </div>
      </div>

      <section className="rounded-2xl border bg-white p-6 shadow-sm">
        <h3 className="text-lg font-extrabold text-slate-900">Previous Test Results</h3>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b text-xs uppercase text-slate-500">
                <th className="py-2">Test</th>
                <th className="py-2">Subject</th>
                <th className="py-2">Score</th>
                <th className="py-2">Percentage</th>
                <th className="py-2">Date</th>
              </tr>
            </thead>
            <tbody>
              {results.attempts.length === 0 && (
                <tr><td colSpan={5} className="py-4 text-center text-slate-500">No tests attempted yet.</td></tr>
              )}
              {results.attempts.map((a) => (
                <tr key={a.attempt_id} className="border-b last:border-0">
                  <td className="py-3 font-semibold">{a.test_title}</td>
                  <td className="py-3 text-slate-600">{a.subject_name}</td>
                  <td className="py-3">{a.score}/{a.max_score}</td>
                  <td className="py-3 font-bold text-blue-700">{a.percentage}%</td>
                  <td className="py-3 text-slate-500">{new Date(a.submitted_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
};
'''

FILES["frontend/src/pages/StudyMaterialPage.tsx"] = r'''import React, { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { FileText, Download, Languages, PlayCircle } from "lucide-react";
import { apiRequest, getFileUrl } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Board, Subject } from "../types";

export const StudyMaterialPage: React.FC = () => {
  const { user } = useAuth();
  const [searchParams] = useSearchParams();
  const [boards, setBoards] = useState<Board[]>([]);
  const [selectedBoardId, setSelectedBoardId] = useState<number | null>(null);
  const [selectedClassId, setSelectedClassId] = useState<number | null>(null);
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [selectedSubjectId, setSelectedSubjectId] = useState<number | null>(null);
  const [chapters, setChapters] = useState<any[]>([]);
  const [subjectTests, setSubjectTests] = useState<any[]>([]);
  const [selectedChapterId, setSelectedChapterId] = useState<number | null>(null);
  const [materials, setMaterials] = useState<any>(null);
  const [lang, setLang] = useState<"all" | "en" | "hi">("all");
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest<{ boards: Board[] }>("/api/content/boards").then((d) => {
      setBoards(d.boards);
      const bId = user?.profile?.board_id || d.boards[0]?.id || null;
      const cId = user?.profile?.class_id || d.boards[0]?.classes[0]?.id || null;
      setSelectedBoardId(bId);
      setSelectedClassId(cId);
    });
  }, [user]);

  useEffect(() => {
    const paramSubj = searchParams.get("subjectId");
    if (paramSubj) setSelectedSubjectId(Number(paramSubj));
  }, [searchParams]);

  useEffect(() => {
    if (!selectedClassId) return;
    setError("");
    apiRequest<{ subjects: Subject[] }>(`/api/content/classes/${selectedClassId}/subjects`)
      .then((d) => {
        setSubjects(d.subjects);
        if (d.subjects.length > 0 && !searchParams.get("subjectId")) {
          setSelectedSubjectId(d.subjects[0].id);
        }
      })
      .catch((e) => setError(e.message));
  }, [selectedClassId]);

  useEffect(() => {
    if (!selectedSubjectId) return;
    apiRequest<{ chapters: any[]; tests: any[] }>(`/api/content/subjects/${selectedSubjectId}/details`)
      .then((d) => {
        setChapters(d.chapters);
        setSubjectTests(d.tests);
        setSelectedChapterId(d.chapters[0]?.id || null);
      })
      .catch((e) => setError(e.message));
  }, [selectedSubjectId]);

  useEffect(() => {
    if (!selectedChapterId) return;
    const q = lang === "all" ? "" : `?lang=${lang}`;
    apiRequest(`/api/content/chapters/${selectedChapterId}/materials${q}`)
      .then((d) => setMaterials(d))
      .catch((e) => setError(e.message));
  }, [selectedChapterId, lang]);

  const currentBoard = boards.find((b) => b.id === selectedBoardId);

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-extrabold text-slate-900">Study Materials & Chapter Hub</h1>
        <div className="flex items-center gap-2 rounded-xl border bg-white p-1">
          <Languages className="ml-2 h-4 w-4 text-purple-600" />
          {(["all", "en", "hi"] as const).map((l) => (
            <button
              key={l}
              onClick={() => setLang(l)}
              className={`rounded-lg px-3 py-1.5 text-xs font-bold ${
                lang === l ? "bg-blue-600 text-white" : "text-slate-600 hover:bg-slate-100"
              }`}
            >
              {l === "all" ? "All Languages" : l === "en" ? "English" : "हिंदी (Hindi)"}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700 flex justify-between items-center">
          <span>{error}</span>
          <Link to="/pricing" className="rounded-lg bg-red-600 px-3 py-1.5 text-xs font-bold text-white">Upgrade Plan</Link>
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-3 rounded-2xl border bg-white p-4 shadow-sm">
        <div>
          <label className="text-xs font-bold text-slate-500">Board / Entrance</label>
          <select
            className="mt-1 w-full rounded-xl border px-3 py-2 text-sm"
            value={selectedBoardId || ""}
            onChange={(e) => {
              const id = Number(e.target.value);
              setSelectedBoardId(id);
              const b = boards.find((x) => x.id === id);
              setSelectedClassId(b?.classes[0]?.id || null);
            }}
          >
            {boards.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
          </select>
        </div>
        <div>
          <label className="text-xs font-bold text-slate-500">Class / Exam Level</label>
          <select
            className="mt-1 w-full rounded-xl border px-3 py-2 text-sm"
            value={selectedClassId || ""}
            onChange={(e) => setSelectedClassId(Number(e.target.value))}
          >
            {currentBoard?.classes.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </div>
        <div>
          <label className="text-xs font-bold text-slate-500">Subject</label>
          <select
            className="mt-1 w-full rounded-xl border px-3 py-2 text-sm"
            value={selectedSubjectId || ""}
            onChange={(e) => setSelectedSubjectId(Number(e.target.value))}
          >
            {subjects.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
          </select>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-4">
        <div className="space-y-2">
          <h3 className="text-sm font-bold uppercase text-slate-500">Chapters</h3>
          {chapters.map((ch) => (
            <button
              key={ch.id}
              onClick={() => setSelectedChapterId(ch.id)}
              className={`w-full rounded-xl border p-3 text-left text-sm transition ${
                selectedChapterId === ch.id
                  ? "border-blue-600 bg-blue-50 font-bold text-blue-800"
                  : "bg-white text-slate-700 hover:bg-slate-50"
              }`}
            >
              Ch {ch.chapter_number}: {ch.title}
            </button>
          ))}
          <div className="pt-4">
            <h3 className="text-sm font-bold uppercase text-slate-500 mb-2">Subject Tests</h3>
            {subjectTests.map((t) => (
              <Link
                key={t.id}
                to={`/test/${t.id}`}
                className="mb-2 flex items-center justify-between rounded-xl border border-purple-200 bg-purple-50 p-3 text-xs font-bold text-purple-800 hover:bg-purple-100"
              >
                <span>{t.title}</span>
                <PlayCircle className="h-4 w-4 shrink-0" />
              </Link>
            ))}
          </div>
        </div>

        <div className="lg:col-span-3 space-y-6">
          {materials ? (
            <>
              <div className="rounded-2xl border bg-white p-6 shadow-sm">
                <h2 className="text-xl font-extrabold text-slate-900">{materials.chapter.title}</h2>
                <p className="mt-1 text-sm text-slate-600">{materials.chapter.summary}</p>
              </div>

              <div className="space-y-4">
                <h3 className="text-lg font-bold text-slate-900">Notes, Important Questions & PDFs</h3>
                {materials.notes.map((n: any) => (
                  <div key={n.id} className="rounded-2xl border bg-white p-5 shadow-sm">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <FileText className="h-5 w-5 text-blue-600" />
                        <h4 className="font-bold text-slate-900">{n.title}</h4>
                      </div>
                      <div className="flex gap-2">
                        <span className="rounded-full bg-purple-100 px-2.5 py-0.5 text-xs font-bold text-purple-700 uppercase">
                          {n.language === "hi" ? "Hindi" : "English"}
                        </span>
                        <span className="rounded-full bg-blue-100 px-2.5 py-0.5 text-xs font-bold text-blue-700 uppercase">
                          {n.resource_type.replace("_", " ")}
                        </span>
                      </div>
                    </div>
                    {n.content_text && (
                      <pre className="mt-3 whitespace-pre-wrap font-sans text-sm text-slate-700 leading-relaxed">
                        {n.content_text}
                      </pre>
                    )}
                    {n.has_file && n.file_url && (
                      <div className="mt-4">
                        {n.file_mime?.startsWith("image/") ? (
                          <img src={getFileUrl(n.file_url)} alt={n.title} className="max-h-96 rounded-xl border" />
                        ) : (
                          <a
                            href={getFileUrl(n.file_url)}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2 text-xs font-bold text-white"
                          >
                            <Download className="h-4 w-4" /> Open / Download PDF Resource
                          </a>
                        )}
                      </div>
                    )}
                  </div>
                ))}
              </div>

              {materials.practice_questions.length > 0 && (
                <div className="rounded-2xl border bg-white p-6 shadow-sm space-y-4">
                  <h3 className="text-lg font-bold text-slate-900">Practice Questions & Solutions</h3>
                  {materials.practice_questions.map((q: any, idx: number) => (
                    <div key={q.id} className="rounded-xl border p-4 bg-slate-50">
                      <p className="font-semibold text-sm text-slate-900">Q{idx + 1}. {q.question_text_en}</p>
                      {q.question_text_hi && <p className="mt-1 text-sm text-slate-700">{q.question_text_hi}</p>}
                      <p className="mt-2 text-xs font-bold text-emerald-700">Answer: Option {q.correct_option}</p>
                      {q.explanation && <p className="mt-1 text-xs text-slate-600">Solution: {q.explanation}</p>}
                    </div>
                  ))}
                </div>
              )}
            </>
          ) : (
            <div className="rounded-2xl border bg-white p-8 text-center text-slate-500">
              Select a chapter to view notes, PDFs, important questions, and practice exercises.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
'''

FILES["frontend/src/pages/TestEnginePage.tsx"] = r'''import React, { useEffect, useRef, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { Clock, CheckCircle2, XCircle, MinusCircle, ChevronLeft, ChevronRight } from "lucide-react";
import { apiRequest } from "../api/client";

export const TestEnginePage: React.FC = () => {
  const { testId } = useParams();
  const [testInfo, setTestInfo] = useState<any>(null);
  const [questions, setQuestions] = useState<any[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const answersRef = useRef<Record<number, string>>({});
  const [secondsLeft, setSecondsLeft] = useState(0);
  const [resultData, setResultData] = useState<any>(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    answersRef.current = answers;
  }, [answers]);

  useEffect(() => {
    apiRequest<{ test: any; questions: any[] }>(`/api/tests/${testId}/start`)
      .then((d) => {
        setTestInfo(d.test);
        setQuestions(d.questions);
        setSecondsLeft(d.test.duration_minutes * 60);
      })
      .catch((e) => setError(e.message));
  }, [testId]);

  const handleSubmit = async () => {
    if (submitting || resultData || !testInfo) return;
    setSubmitting(true);
    try {
      const res = await apiRequest(`/api/tests/${testId}/submit`, {
        method: "POST",
        body: JSON.stringify({ answers: answersRef.current, started_at: testInfo.started_at }),
      });
      setResultData(res);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setSubmitting(false);
    }
  };

  useEffect(() => {
    if (!testInfo || resultData || secondsLeft <= 0) return;
    const timer = setInterval(() => {
      setSecondsLeft((prev) => {
        if (prev <= 1) {
          clearInterval(timer);
          handleSubmit();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(timer);
  }, [testInfo, resultData]);

  if (error) {
    return (
      <div className="mx-auto max-w-xl px-4 py-12 text-center">
        <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-red-800">
          <p className="font-bold">{error}</p>
          <Link to="/pricing" className="mt-4 inline-block rounded-xl bg-blue-600 px-4 py-2 text-sm font-bold text-white">
            View Membership Plans
          </Link>
        </div>
      </div>
    );
  }

  if (resultData) {
    const { result, solutions } = resultData;
    return (
      <div className="mx-auto max-w-4xl px-4 py-8 space-y-6">
        <div className="rounded-2xl bg-gradient-to-r from-blue-700 to-purple-700 p-6 text-white shadow-md">
          <h1 className="text-2xl font-extrabold">{result.test_title} — Result</h1>
          <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-5">
            <div className="rounded-xl bg-white/15 p-3"><div className="text-xs">Score</div><div className="text-xl font-extrabold">{result.score}/{result.max_score}</div></div>
            <div className="rounded-xl bg-white/15 p-3"><div className="text-xs">Percentage</div><div className="text-xl font-extrabold">{result.percentage}%</div></div>
            <div className="rounded-xl bg-emerald-500/30 p-3"><div className="text-xs">Correct</div><div className="text-xl font-extrabold">{result.correct_count}</div></div>
            <div className="rounded-xl bg-red-500/30 p-3"><div className="text-xs">Wrong</div><div className="text-xl font-extrabold">{result.wrong_count}</div></div>
            <div className="rounded-xl bg-white/15 p-3"><div className="text-xs">Unattempted</div><div className="text-xl font-extrabold">{result.unattempted_count}</div></div>
          </div>
        </div>

        <div className="space-y-4">
          <h2 className="text-xl font-extrabold">Detailed Solutions</h2>
          {solutions.map((s: any, i: number) => (
            <div key={s.question_id} className="rounded-2xl border bg-white p-5 shadow-sm">
              <div className="flex items-start justify-between gap-2">
                <p className="font-bold text-slate-900">Q{i + 1}. {s.question_text_en}</p>
                {s.is_correct ? (
                  <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0" />
                ) : s.selected_option ? (
                  <XCircle className="h-5 w-5 text-red-600 shrink-0" />
                ) : (
                  <MinusCircle className="h-5 w-5 text-slate-400 shrink-0" />
                )}
              </div>
              {s.question_text_hi && <p className="mt-1 text-sm text-slate-700">{s.question_text_hi}</p>}
              <div className="mt-3 grid gap-2 sm:grid-cols-2 text-sm">
                {(["A", "B", "C", "D"] as const).map((opt) => {
                  const text = s[`option_${opt.toLowerCase()}`];
                  const isCorrect = s.correct_option === opt;
                  const isSelected = s.selected_option === opt;
                  return (
                    <div
                      key={opt}
                      className={`rounded-lg border px-3 py-2 ${
                        isCorrect
                          ? "border-emerald-500 bg-emerald-50 font-semibold text-emerald-900"
                          : isSelected
                          ? "border-red-400 bg-red-50 text-red-900"
                          : "border-slate-200"
                      }`}
                    >
                      {opt}. {text}
                    </div>
                  );
                })}
              </div>
              {s.explanation && (
                <div className="mt-3 rounded-lg bg-blue-50 p-3 text-xs text-blue-900">
                  <strong>Explanation:</strong> {s.explanation}
                </div>
              )}
            </div>
          ))}
        </div>
        <Link to="/dashboard" className="inline-block rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-bold text-white">
          Back to Dashboard
        </Link>
      </div>
    );
  }

  if (!testInfo || questions.length === 0) {
    return <div className="p-12 text-center text-slate-500">Loading test...</div>;
  }

  const q = questions[currentIndex];
  const mins = Math.floor(secondsLeft / 60);
  const secs = secondsLeft % 60;

  return (
    <div className="mx-auto max-w-6xl px-4 py-8 grid gap-6 lg:grid-cols-4">
      <div className="lg:col-span-3 rounded-2xl border bg-white p-6 shadow-sm space-y-6">
        <div className="flex items-center justify-between border-b pb-4">
          <div>
            <h1 className="font-extrabold text-lg text-slate-900">{testInfo.title}</h1>
            <p className="text-xs text-slate-500">Question {currentIndex + 1} of {questions.length}</p>
          </div>
          <div className="flex items-center gap-2 rounded-xl bg-purple-100 px-3.5 py-2 text-sm font-extrabold text-purple-800 tabular-nums">
            <Clock className="h-4 w-4" /> {String(mins).padStart(2, "0")}:{String(secs).padStart(2, "0")}
          </div>
        </div>

        <div>
          <p className="text-base font-bold text-slate-900">{q.question_text_en}</p>
          {q.question_text_hi && <p className="mt-1 text-sm text-slate-700">{q.question_text_hi}</p>}
        </div>

        <div className="space-y-3">
          {(["A", "B", "C", "D"] as const).map((opt) => {
            const label = q[`option_${opt.toLowerCase()}`];
            const selected = answers[q.id] === opt;
            return (
              <button
                key={opt}
                onClick={() => setAnswers({ ...answers, [q.id]: opt })}
                className={`w-full rounded-xl border p-4 text-left text-sm transition ${
                  selected
                    ? "border-blue-600 bg-blue-50 font-bold text-blue-900 ring-2 ring-blue-600/20"
                    : "border-slate-200 hover:bg-slate-50"
                }`}
              >
                <span className="mr-3 inline-flex h-6 w-6 items-center justify-center rounded-full bg-slate-100 text-xs font-bold">
                  {opt}
                </span>
                {label}
              </button>
            );
          })}
        </div>

        <div className="flex items-center justify-between border-t pt-4">
          <button
            disabled={currentIndex === 0}
            onClick={() => setCurrentIndex((i) => i - 1)}
            className="inline-flex items-center gap-1 rounded-xl border px-4 py-2 text-sm font-semibold disabled:opacity-40"
          >
            <ChevronLeft className="h-4 w-4" /> Previous
          </button>
          <div className="flex gap-3">
            {currentIndex < questions.length - 1 ? (
              <button
                onClick={() => setCurrentIndex((i) => i + 1)}
                className="inline-flex items-center gap-1 rounded-xl bg-blue-600 px-5 py-2 text-sm font-bold text-white"
              >
                Next <ChevronRight className="h-4 w-4" />
              </button>
            ) : (
              <button
                onClick={handleSubmit}
                disabled={submitting}
                className="rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 px-6 py-2 text-sm font-bold text-white"
              >
                {submitting ? "Submitting..." : "Submit Test"}
              </button>
            )}
          </div>
        </div>
      </div>

      <div className="rounded-2xl border bg-white p-5 shadow-sm h-fit space-y-4">
        <h3 className="text-sm font-extrabold text-slate-900">Question Palette</h3>
        <div className="grid grid-cols-5 gap-2">
          {questions.map((item, idx) => {
            const answered = Boolean(answers[item.id]);
            const active = idx === currentIndex;
            return (
              <button
                key={item.id}
                onClick={() => setCurrentIndex(idx)}
                className={`h-9 rounded-lg text-xs font-bold border ${
                  active
                    ? "border-purple-600 bg-purple-600 text-white"
                    : answered
                    ? "border-emerald-500 bg-emerald-100 text-emerald-800"
                    : "border-slate-200 bg-slate-50 text-slate-700"
                }`}
              >
                {idx + 1}
              </button>
            );
          })}
        </div>
        <button
          onClick={handleSubmit}
          disabled={submitting}
          className="w-full rounded-xl bg-emerald-600 py-2.5 text-sm font-bold text-white hover:bg-emerald-700"
        >
          Finish & Submit Test
        </button>
      </div>
    </div>
  );
};
'''

FILES["frontend/src/pages/PricingPaymentsPage.tsx"] = r'''import React, { useEffect, useState } from "react";
import { CheckCircle2, CreditCard } from "lucide-react";
import { apiRequest } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { initiateRazorpayPayment } from "../components/RazorpayCheckout";
import { Plan } from "../types";

export const PricingPaymentsPage: React.FC = () => {
  const { refreshUser } = useAuth();
  const [plans, setPlans] = useState<Plan[]>([]);
  const [history, setHistory] = useState<{ orders: any[]; memberships: any[] }>({ orders: [], memberships: [] });
  const [statusMsg, setStatusMsg] = useState("");
  const [errMsg, setErrMsg] = useState("");

  const loadData = () => {
    apiRequest<{ plans: Plan[] }>("/api/payments/plans").then((d) => setPlans(d.plans));
    apiRequest<{ orders: any[]; memberships: any[] }>("/api/payments/history").then((d) => setHistory(d));
  };

  useEffect(() => { loadData(); }, []);

  const handlePay = (planCode: string) => {
    setStatusMsg("");
    setErrMsg("");
    initiateRazorpayPayment(
      planCode,
      async () => {
        setStatusMsg("Payment verified! Your membership is now active.");
        await refreshUser();
        loadData();
      },
      (msg) => setErrMsg(msg)
    );
  };

  return (
    <div className="mx-auto max-w-6xl px-4 py-10 space-y-10">
      <div className="text-center">
        <h1 className="text-3xl font-extrabold text-slate-900">Membership Plans</h1>
        <p className="mt-2 text-slate-600">Instant activation via Razorpay verified checkout.</p>
      </div>

      {statusMsg && <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-4 text-sm font-bold text-emerald-800">{statusMsg}</div>}
      {errMsg && <div className="rounded-xl bg-red-50 border border-red-200 p-4 text-sm font-bold text-red-700">{errMsg}</div>}

      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {plans.map((p) => (
          <div key={p.code} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm flex flex-col justify-between">
            <div>
              <h3 className="text-lg font-bold text-slate-900">{p.name}</h3>
              <div className="mt-2 text-4xl font-extrabold text-blue-700">₹{p.amount_inr}</div>
              <p className="text-xs text-slate-500 mt-1">{p.days} days full access</p>
              <ul className="mt-4 space-y-2 text-xs text-slate-700">
                <li className="flex items-center gap-1.5"><CheckCircle2 className="h-4 w-4 text-green-600" /> Unlimited Notes & PDFs</li>
                <li className="flex items-center gap-1.5"><CheckCircle2 className="h-4 w-4 text-green-600" /> All Chapter & Mock Tests</li>
              </ul>
            </div>
            <button
              onClick={() => handlePay(p.code)}
              className="mt-6 inline-flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 py-2.5 text-sm font-bold text-white"
            >
              <CreditCard className="h-4 w-4" /> Pay ₹{p.amount_inr}
            </button>
          </div>
        ))}
      </div>

      <div className="rounded-2xl border bg-white p-6 shadow-sm">
        <h2 className="text-xl font-extrabold text-slate-900">Payment History</h2>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b text-xs uppercase text-slate-500">
                <th className="py-2">Order ID</th>
                <th className="py-2">Plan</th>
                <th className="py-2">Amount</th>
                <th className="py-2">Status</th>
                <th className="py-2">Date</th>
              </tr>
            </thead>
            <tbody>
              {history.orders.length === 0 && (
                <tr><td colSpan={5} className="py-4 text-center text-slate-500">No payments yet.</td></tr>
              )}
              {history.orders.map((o) => (
                <tr key={o.id} className="border-b last:border-0">
                  <td className="py-3 font-mono text-xs">{o.razorpay_order_id}</td>
                  <td className="py-3 font-semibold">{o.plan_code}</td>
                  <td className="py-3">₹{o.amount_inr}</td>
                  <td className="py-3">
                    <span className={`rounded-full px-2.5 py-0.5 text-xs font-bold uppercase ${
                      o.status === "paid" ? "bg-emerald-100 text-emerald-800" : "bg-slate-100 text-slate-700"
                    }`}>{o.status}</span>
                  </td>
                  <td className="py-3 text-slate-500">{new Date(o.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
'''

FILES["frontend/src/pages/AdminDashboardPage.tsx"] = r'''import React, { useEffect, useState } from "react";
import { apiRequest } from "../api/client";
import { Board } from "../types";

export const AdminDashboardPage: React.FC = () => {
  const [tab, setTab] = useState<"overview" | "students" | "curriculum" | "notes" | "tests" | "payments">("overview");
  const [stats, setStats] = useState<any>({});
  const [students, setStudents] = useState<any[]>([]);
  const [boards, setBoards] = useState<Board[]>([]);
  const [subjects, setSubjects] = useState<any[]>([]);
  const [chapters, setChapters] = useState<any[]>([]);
  const [tests, setTests] = useState<any[]>([]);
  const [results, setResults] = useState<any[]>([]);
  const [payments, setPayments] = useState<any[]>([]);
  const [memberships, setMemberships] = useState<any[]>([]);
  const [msg, setMsg] = useState("");

  const [newStudent, setNewStudent] = useState({ name: "", email: "", mobile: "", password: "", state: "Maharashtra", board_id: "", class_id: "" });
  const [newBoard, setNewBoard] = useState({ name: "", slug: "", description: "" });
  const [newClass, setNewClass] = useState({ board_id: "", name: "", slug: "", display_order: "1" });
  const [newSubject, setNewSubject] = useState({ class_id: "", name: "", slug: "", section_category: "" });
  const [newChapter, setNewChapter] = useState({ subject_id: "", chapter_number: "1", title: "", summary: "" });
  const [editChapter, setEditChapter] = useState({ id: "", title: "", chapter_number: "1", summary: "" });
  const [newNote, setNewNote] = useState<{ chapter_id: string; title: string; resource_type: string; language: string; content_text: string; file: File | null }>({
    chapter_id: "", title: "", resource_type: "notes", language: "en", content_text: "", file: null,
  });
  const [newTest, setNewTest] = useState({ subject_id: "", chapter_id: "", title: "", test_type: "chapter_test", duration_minutes: "20" });
  const [newQ, setNewQ] = useState({ test_id: "", chapter_id: "", question_text_en: "", question_text_hi: "", option_a: "", option_b: "", option_c: "", option_d: "", correct_option: "A", explanation: "" });

  const loadAll = async () => {
    const [ov, st, bd, sb, ch, ts, rs, py, mb] = await Promise.all([
      apiRequest<{ stats: any }>("/api/admin/overview"),
      apiRequest<{ students: any[] }>("/api/admin/students"),
      apiRequest<{ boards: Board[] }>("/api/content/boards"),
      apiRequest<{ subjects: any[] }>("/api/admin/subjects"),
      apiRequest<{ chapters: any[] }>("/api/admin/chapters"),
      apiRequest<{ tests: any[] }>("/api/admin/tests"),
      apiRequest<{ results: any[] }>("/api/admin/results"),
      apiRequest<{ payments: any[] }>("/api/admin/payments"),
      apiRequest<{ memberships: any[] }>("/api/admin/memberships"),
    ]);
    setStats(ov.stats);
    setStudents(st.students);
    setBoards(bd.boards);
    setSubjects(sb.subjects);
    setChapters(ch.chapters);
    setTests(ts.tests);
    setResults(rs.results);
    setPayments(py.payments);
    setMemberships(mb.memberships);
  };

  useEffect(() => { loadAll(); }, []);

  const notify = (m: string) => { setMsg(m); loadAll(); };

  const handleAddStudent = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/api/admin/students", { method: "POST", body: JSON.stringify({ ...newStudent, board_id: Number(newStudent.board_id), class_id: Number(newStudent.class_id) }) });
    notify("Student added!");
  };

  const handleAddBoard = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/api/admin/boards", { method: "POST", body: JSON.stringify(newBoard) });
    notify("Board added!");
  };

  const handleAddClass = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/api/admin/classes", { method: "POST", body: JSON.stringify({ ...newClass, board_id: Number(newClass.board_id), display_order: Number(newClass.display_order) }) });
    notify("Class added!");
  };

  const handleAddSubject = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/api/admin/subjects", { method: "POST", body: JSON.stringify({ ...newSubject, class_id: Number(newSubject.class_id) }) });
    notify("Subject added!");
  };

  const handleAddChapter = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/api/admin/chapters", { method: "POST", body: JSON.stringify({ ...newChapter, subject_id: Number(newChapter.subject_id), chapter_number: Number(newChapter.chapter_number) }) });
    notify("Chapter added!");
  };

  const handleEditChapter = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest(`/api/admin/chapters/${editChapter.id}`, { method: "PUT", body: JSON.stringify({ title: editChapter.title, chapter_number: Number(editChapter.chapter_number), summary: editChapter.summary }) });
    notify("Chapter updated!");
  };

  const handleUploadNote = async (e: React.FormEvent) => {
    e.preventDefault();
    const fd = new FormData();
    fd.append("chapter_id", newNote.chapter_id);
    fd.append("title", newNote.title);
    fd.append("resource_type", newNote.resource_type);
    fd.append("language", newNote.language);
    fd.append("content_text", newNote.content_text);
    if (newNote.file) fd.append("file", newNote.file);
    await apiRequest("/api/admin/notes", { method: "POST", body: fd });
    notify("Note / PDF uploaded!");
  };

  const handleCreateTest = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/api/admin/tests", { method: "POST", body: JSON.stringify({ ...newTest, subject_id: Number(newTest.subject_id), chapter_id: newTest.chapter_id ? Number(newTest.chapter_id) : null, duration_minutes: Number(newTest.duration_minutes) }) });
    notify("Test created!");
  };

  const handleAddQuestion = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/api/admin/questions", { method: "POST", body: JSON.stringify({ ...newQ, test_id: newQ.test_id ? Number(newQ.test_id) : null, chapter_id: newQ.chapter_id ? Number(newQ.chapter_id) : null }) });
    notify("MCQ Question added!");
  };

  const toggleMembership = async (id: number, status: string) => {
    await apiRequest(`/api/admin/memberships/${id}`, { method: "PUT", body: JSON.stringify({ status }) });
    notify("Membership updated!");
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-extrabold text-slate-900">SMART STUDY 2 — Admin Control Panel</h1>
        <div className="flex flex-wrap gap-2">
          {(["overview", "students", "curriculum", "notes", "tests", "payments"] as const).map((t) => (
            <button key={t} onClick={() => setTab(t)} className={`rounded-xl px-3.5 py-2 text-xs font-bold uppercase ${tab === t ? "bg-blue-600 text-white" : "bg-white border text-slate-700"}`}>
              {t}
            </button>
          ))}
        </div>
      </div>

      {msg && <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-3 text-sm font-bold text-emerald-800">{msg}</div>}

      {tab === "overview" && (
        <div className="grid gap-4 sm:grid-cols-5">
          {[
            ["Total Students", stats.total_students],
            ["Active Memberships", stats.active_memberships],
            ["Revenue (INR)", `₹${stats.total_revenue_inr || 0}`],
            ["Total Tests", stats.total_tests],
            ["Test Attempts", stats.total_attempts],
          ].map(([k, v]) => (
            <div key={String(k)} className="rounded-2xl border bg-white p-5 shadow-sm">
              <div className="text-xs font-bold text-slate-500">{k}</div>
              <div className="mt-2 text-2xl font-extrabold text-blue-700">{v ?? 0}</div>
            </div>
          ))}
        </div>
      )}

      {tab === "students" && (
        <div className="grid gap-6 lg:grid-cols-3">
          <form onSubmit={handleAddStudent} className="rounded-2xl border bg-white p-5 space-y-3 h-fit">
            <h3 className="font-bold">Add Student</h3>
            <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Name" required onChange={(e) => setNewStudent({ ...newStudent, name: e.target.value })} />
            <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Email" required onChange={(e) => setNewStudent({ ...newStudent, email: e.target.value })} />
            <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Mobile" required onChange={(e) => setNewStudent({ ...newStudent, mobile: e.target.value })} />
            <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Password" type="password" required onChange={(e) => setNewStudent({ ...newStudent, password: e.target.value })} />
            <select className="w-full rounded-lg border px-3 py-2 text-sm" required onChange={(e) => setNewStudent({ ...newStudent, board_id: e.target.value })}>
              <option value="">Select Board</option>
              {boards.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
            </select>
            <select className="w-full rounded-lg border px-3 py-2 text-sm" required onChange={(e) => setNewStudent({ ...newStudent, class_id: e.target.value })}>
              <option value="">Select Class</option>
              {boards.find((b) => String(b.id) === newStudent.board_id)?.classes.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
            <button className="w-full rounded-xl bg-blue-600 py-2.5 text-sm font-bold text-white">Create Student</button>
          </form>
          <div className="lg:col-span-2 rounded-2xl border bg-white p-5 overflow-x-auto">
            <h3 className="font-bold mb-3">Registered Students ({students.length})</h3>
            <table className="w-full text-xs text-left">
              <thead><tr className="border-b text-slate-500"><th>Name</th><th>Email / Mobile</th><th>Board & Class</th><th>Access</th></tr></thead>
              <tbody>
                {students.map((s) => (
                  <tr key={s.id} className="border-b"><td className="py-2 font-bold">{s.name}</td><td>{s.email}<br/>{s.mobile}</td><td>{s.board_name} • {s.class_name}</td><td className="uppercase font-bold text-purple-700">{s.access.access_type}</td></tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === "curriculum" && (
        <div className="space-y-6">
          <div className="grid gap-4 lg:grid-cols-3">
            <form onSubmit={handleAddBoard} className="rounded-2xl border bg-white p-4 space-y-2.5">
              <h3 className="font-bold text-sm">Add Board</h3>
              <input className="w-full rounded-lg border px-3 py-2 text-xs" placeholder="Board Name" required onChange={(e) => setNewBoard({ ...newBoard, name: e.target.value })} />
              <input className="w-full rounded-lg border px-3 py-2 text-xs" placeholder="Slug (e.g. icse-board)" required onChange={(e) => setNewBoard({ ...newBoard, slug: e.target.value })} />
              <button className="w-full rounded-lg bg-blue-600 py-2 text-xs font-bold text-white">Save Board</button>
            </form>
            <form onSubmit={handleAddClass} className="rounded-2xl border bg-white p-4 space-y-2.5">
              <h3 className="font-bold text-sm">Add Class</h3>
              <select className="w-full rounded-lg border px-3 py-2 text-xs" required onChange={(e) => setNewClass({ ...newClass, board_id: e.target.value })}>
                <option value="">Select Board</option>
                {boards.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
              </select>
              <input className="w-full rounded-lg border px-3 py-2 text-xs" placeholder="Class Name (e.g. Class 10)" required onChange={(e) => setNewClass({ ...newClass, name: e.target.value })} />
              <input className="w-full rounded-lg border px-3 py-2 text-xs" placeholder="Slug (e.g. class-10)" required onChange={(e) => setNewClass({ ...newClass, slug: e.target.value })} />
              <button className="w-full rounded-lg bg-indigo-600 py-2 text-xs font-bold text-white">Save Class</button>
            </form>
            <form onSubmit={handleAddSubject} className="rounded-2xl border bg-white p-4 space-y-2.5">
              <h3 className="font-bold text-sm">Add Subject</h3>
              <select className="w-full rounded-lg border px-3 py-2 text-xs" required onChange={(e) => setNewSubject({ ...newSubject, class_id: e.target.value })}>
                <option value="">Select Board & Class</option>
                {boards.flatMap((b) => b.classes.map((c) => <option key={c.id} value={c.id}>{b.name} • {c.name}</option>))}
              </select>
              <input className="w-full rounded-lg border px-3 py-2 text-xs" placeholder="Subject Name" required onChange={(e) => setNewSubject({ ...newSubject, name: e.target.value })} />
              <input className="w-full rounded-lg border px-3 py-2 text-xs" placeholder="Slug (unique per class)" required onChange={(e) => setNewSubject({ ...newSubject, slug: e.target.value })} />
              <button className="w-full rounded-lg bg-purple-600 py-2 text-xs font-bold text-white">Save Subject</button>
            </form>
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <form onSubmit={handleAddChapter} className="rounded-2xl border bg-white p-5 space-y-3">
              <h3 className="font-bold">Add Chapter</h3>
              <select className="w-full rounded-lg border px-3 py-2 text-sm" required onChange={(e) => setNewChapter({ ...newChapter, subject_id: e.target.value })}>
                <option value="">Select Subject</option>
                {subjects.map((s) => <option key={s.id} value={s.id}>{s.board_name} • {s.class_name} • {s.name}</option>)}
              </select>
              <input type="number" className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Chapter Number" value={newChapter.chapter_number} onChange={(e) => setNewChapter({ ...newChapter, chapter_number: e.target.value })} />
              <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Chapter Title" required onChange={(e) => setNewChapter({ ...newChapter, title: e.target.value })} />
              <textarea className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Summary" onChange={(e) => setNewChapter({ ...newChapter, summary: e.target.value })} />
              <button className="w-full rounded-xl bg-blue-600 py-2.5 text-sm font-bold text-white">Add Chapter</button>
            </form>

            <form onSubmit={handleEditChapter} className="rounded-2xl border bg-white p-5 space-y-3">
              <h3 className="font-bold">Edit Existing Chapter</h3>
              <select className="w-full rounded-lg border px-3 py-2 text-sm" required onChange={(e) => {
                const found = chapters.find((x) => String(x.id) === e.target.value);
                if (found) setEditChapter({ id: String(found.id), title: found.title, chapter_number: String(found.chapter_number), summary: found.summary || "" });
              }}>
                <option value="">Select Chapter to Edit</option>
                {chapters.map((c) => <option key={c.id} value={c.id}>{c.board_name} • {c.class_name} • Ch {c.chapter_number}: {c.title}</option>)}
              </select>
              <input type="number" className="w-full rounded-lg border px-3 py-2 text-sm" value={editChapter.chapter_number} onChange={(e) => setEditChapter({ ...editChapter, chapter_number: e.target.value })} />
              <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Updated Title" required value={editChapter.title} onChange={(e) => setEditChapter({ ...editChapter, title: e.target.value })} />
              <textarea className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Updated Summary" value={editChapter.summary} onChange={(e) => setEditChapter({ ...editChapter, summary: e.target.value })} />
              <button className="w-full rounded-xl bg-emerald-600 py-2.5 text-sm font-bold text-white">Update Chapter</button>
            </form>
          </div>
        </div>
      )}

      {tab === "notes" && (
        <form onSubmit={handleUploadNote} className="max-w-2xl rounded-2xl border bg-white p-6 space-y-4">
          <h3 className="font-bold text-lg">Upload Notes / PDF / Image Resource</h3>
          <select className="w-full rounded-lg border px-3 py-2 text-sm" required onChange={(e) => setNewNote({ ...newNote, chapter_id: e.target.value })}>
            <option value="">Select Chapter</option>
            {chapters.map((c) => <option key={c.id} value={c.id}>{c.board_name} • {c.class_name} • {c.subject_name} • {c.title}</option>)}
          </select>
          <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Resource Title" required onChange={(e) => setNewNote({ ...newNote, title: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <select className="rounded-lg border px-3 py-2 text-sm" value={newNote.resource_type} onChange={(e) => setNewNote({ ...newNote, resource_type: e.target.value })}>
              <option value="notes">Chapter Notes</option>
              <option value="important_questions">Important Questions</option>
              <option value="practice_questions">Practice Questions</option>
              <option value="solutions">Solutions</option>
              <option value="pyq">Previous Year Paper</option>
            </select>
            <select className="rounded-lg border px-3 py-2 text-sm" value={newNote.language} onChange={(e) => setNewNote({ ...newNote, language: e.target.value })}>
              <option value="en">English</option>
              <option value="hi">Hindi (हिंदी)</option>
            </select>
          </div>
          <textarea rows={4} className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Note text content" onChange={(e) => setNewNote({ ...newNote, content_text: e.target.value })} />
          <input type="file" accept=".pdf,.png,.jpg,.jpeg,.webp" onChange={(e) => setNewNote({ ...newNote, file: e.target.files?.[0] || null })} />
          <button className="w-full rounded-xl bg-purple-600 py-2.5 text-sm font-bold text-white">Upload Note / File</button>
        </form>
      )}

      {tab === "tests" && (
        <div className="grid gap-6 lg:grid-cols-2">
          <form onSubmit={handleCreateTest} className="rounded-2xl border bg-white p-5 space-y-3">
            <h3 className="font-bold">Create Chapter / Mock / PYQ Test</h3>
            <select className="w-full rounded-lg border px-3 py-2 text-sm" required onChange={(e) => setNewTest({ ...newTest, subject_id: e.target.value })}>
              <option value="">Select Subject</option>
              {subjects.map((s) => <option key={s.id} value={s.id}>{s.board_name} • {s.class_name} • {s.name}</option>)}
            </select>
            <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Test Title" required onChange={(e) => setNewTest({ ...newTest, title: e.target.value })} />
            <div className="grid grid-cols-2 gap-3">
              <select className="rounded-lg border px-3 py-2 text-sm" value={newTest.test_type} onChange={(e) => setNewTest({ ...newTest, test_type: e.target.value })}>
                <option value="chapter_test">Chapter Test</option>
                <option value="mock_test">Mock Test</option>
                <option value="pyq">Previous Year Paper</option>
              </select>
              <input type="number" className="rounded-lg border px-3 py-2 text-sm" placeholder="Minutes" value={newTest.duration_minutes} onChange={(e) => setNewTest({ ...newTest, duration_minutes: e.target.value })} />
            </div>
            <button className="w-full rounded-xl bg-blue-600 py-2.5 text-sm font-bold text-white">Create Test</button>
          </form>

          <form onSubmit={handleAddQuestion} className="rounded-2xl border bg-white p-5 space-y-3">
            <h3 className="font-bold">Add MCQ Question</h3>
            <select className="w-full rounded-lg border px-3 py-2 text-sm" required onChange={(e) => setNewQ({ ...newQ, test_id: e.target.value })}>
              <option value="">Assign to Test</option>
              {tests.map((t) => <option key={t.id} value={t.id}>{t.title} ({t.class_name})</option>)}
            </select>
            <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Question (English)" required onChange={(e) => setNewQ({ ...newQ, question_text_en: e.target.value })} />
            <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Question (Hindi - Optional)" onChange={(e) => setNewQ({ ...newQ, question_text_hi: e.target.value })} />
            <div className="grid grid-cols-2 gap-2">
              <input className="rounded-lg border px-3 py-1.5 text-sm" placeholder="Option A" required onChange={(e) => setNewQ({ ...newQ, option_a: e.target.value })} />
              <input className="rounded-lg border px-3 py-1.5 text-sm" placeholder="Option B" required onChange={(e) => setNewQ({ ...newQ, option_b: e.target.value })} />
              <input className="rounded-lg border px-3 py-1.5 text-sm" placeholder="Option C" required onChange={(e) => setNewQ({ ...newQ, option_c: e.target.value })} />
              <input className="rounded-lg border px-3 py-1.5 text-sm" placeholder="Option D" required onChange={(e) => setNewQ({ ...newQ, option_d: e.target.value })} />
            </div>
            <select className="w-full rounded-lg border px-3 py-2 text-sm" value={newQ.correct_option} onChange={(e) => setNewQ({ ...newQ, correct_option: e.target.value })}>
              <option value="A">Correct: A</option><option value="B">Correct: B</option><option value="C">Correct: C</option><option value="D">Correct: D</option>
            </select>
            <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Solution Explanation" onChange={(e) => setNewQ({ ...newQ, explanation: e.target.value })} />
            <button className="w-full rounded-xl bg-purple-600 py-2.5 text-sm font-bold text-white">Add MCQ</button>
          </form>
        </div>
      )}

      {tab === "payments" && (
        <div className="space-y-6">
          <div className="rounded-2xl border bg-white p-5 overflow-x-auto">
            <h3 className="font-bold mb-3">Razorpay Payment Orders</h3>
            <table className="w-full text-xs text-left">
              <thead><tr className="border-b text-slate-500"><th>Student</th><th>Plan</th><th>Amount</th><th>Order ID</th><th>Status</th></tr></thead>
              <tbody>{payments.map((p) => <tr key={p.id} className="border-b"><td className="py-2">{p.student_name}</td><td>{p.plan_code}</td><td>₹{p.amount_inr}</td><td>{p.razorpay_order_id}</td><td className="font-bold uppercase">{p.status}</td></tr>)}</tbody>
            </table>
          </div>
          <div className="rounded-2xl border bg-white p-5 overflow-x-auto">
            <h3 className="font-bold mb-3">Memberships & Results</h3>
            <table className="w-full text-xs text-left">
              <thead><tr className="border-b text-slate-500"><th>Student</th><th>Plan</th><th>Expires</th><th>Status</th><th>Action</th></tr></thead>
              <tbody>{memberships.map((m) => (
                <tr key={m.id} className="border-b">
                  <td className="py-2">{m.student_name}</td><td>{m.plan_code}</td><td>{new Date(m.expires_at).toLocaleDateString()}</td><td className="font-bold">{m.status}</td>
                  <td><button onClick={() => toggleMembership(m.id, m.status === "active" ? "cancelled" : "active")} className="text-blue-600 underline">Toggle</button></td>
                </tr>
              ))}</tbody>
            </table>
            <h4 className="font-bold mt-6 mb-2">Recent Student Test Results</h4>
            {results.map((r) => <div key={r.id} className="text-xs py-1 border-b">{r.student_name} — {r.test_title}: <strong>{r.score}/{r.max_score} ({r.percentage}%)</strong></div>)}
          </div>
        </div>
      )}
    </div>
  );
};
'''

FILES["frontend/src/App.tsx"] = r'''import React from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { Navbar } from "./components/Navbar";
import { Footer } from "./components/Footer";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { HomePage } from "./pages/HomePage";
import { LoginPage, RegisterPage, ForgotResetPasswordPage } from "./pages/AuthPages";
import { DashboardPage } from "./pages/DashboardPage";
import { StudyMaterialPage } from "./pages/StudyMaterialPage";
import { TestEnginePage } from "./pages/TestEnginePage";
import { PricingPaymentsPage } from "./pages/PricingPaymentsPage";
import { AdminDashboardPage } from "./pages/AdminDashboardPage";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <div className="flex min-h-screen flex-col">
          <Navbar />
          <main className="flex-1">
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/forgot-password" element={<ForgotResetPasswordPage />} />
              <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
              <Route path="/study" element={<ProtectedRoute><StudyMaterialPage /></ProtectedRoute>} />
              <Route path="/test/:testId" element={<ProtectedRoute><TestEnginePage /></ProtectedRoute>} />
              <Route path="/pricing" element={<ProtectedRoute><PricingPaymentsPage /></ProtectedRoute>} />
              <Route path="/admin" element={<ProtectedRoute requireAdmin><AdminDashboardPage /></ProtectedRoute>} />
            </Routes>
          </main>
          <Footer />
        </div>
      </BrowserRouter>
    </AuthProvider>
  );
}
'''

FILES["frontend/src/main.tsx"] = r'''import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./index.css";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
'''


def main():
    for rel_path, content in FILES.items():
        full_path = BASE_DIR / rel_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content, encoding="utf-8")
    (BASE_DIR / "backend/uploads").mkdir(parents=True, exist_ok=True)
    print("SMART STUDY 2 generated successfully in:", BASE_DIR.resolve())


if __name__ == "__main__":
    main()

Save Karne ke Baad:

Jab Commit changes ho jaye, toh ek screenshot bhej dein — phir hum next step
(sirf 1 click mein saare folders GitHub mein generate karne ka) karenge!
