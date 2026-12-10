import os
import io
from flask import Blueprint, jsonify, request, send_from_directory, send_file, current_app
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
                "has_file": bool(n.file_path or n.file_data),
                "file_url": f"/api/content/files/{n.file_path}" if n.file_path else None,
                "file_mime": n.file_mime,
                "video_url": n.video_url,
                "pdf_url": n.pdf_url,
                "video_position": n.video_position or "top",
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
    disk_path = os.path.join(current_app.config["UPLOAD_FOLDER"], safe_name)
    if os.path.exists(disk_path):
        return send_from_directory(current_app.config["UPLOAD_FOLDER"], safe_name)
    from app.models import Note
    note = Note.query.filter_by(file_path=safe_name).first_or_404()
    if not note.file_data:
        return jsonify({"error": "File not found"}), 404
    return send_file(io.BytesIO(note.file_data), mimetype=note.file_mime or "application/pdf")
