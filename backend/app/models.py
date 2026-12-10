from datetime import datetime, timezone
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
    video_url = db.Column(db.String(500), nullable=True)
    pdf_url = db.Column(db.String(500), nullable=True)
    video_position = db.Column(db.String(20), nullable=False, default="top")
    file_data = db.Column(db.LargeBinary, nullable=True)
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
