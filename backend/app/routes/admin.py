from datetime import datetime, timedelta, timezone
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
    video_url = (request.form.get("video_url") or "").strip() or None
    pdf_url = (request.form.get("pdf_url") or "").strip() or None
    video_position = (request.form.get("video_position") or "top").strip()
    if video_position not in ("top", "bottom"):
        video_position = "top"
    file_obj = request.files.get("file")

    if not chapter_id or not title:
        return jsonify({"error": "chapter_id and title are required."}), 400

    file_data = None
    if file_obj and file_obj.filename:
        raw_bytes = file_obj.read()
        if len(raw_bytes) <= 8 * 1024 * 1024:
            file_data = raw_bytes
        file_obj.seek(0)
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
        video_url=video_url,
        pdf_url=pdf_url,
        video_position=video_position,
        file_data=file_data,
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
