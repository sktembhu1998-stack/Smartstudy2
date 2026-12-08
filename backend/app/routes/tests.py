from datetime import datetime, timezone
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
