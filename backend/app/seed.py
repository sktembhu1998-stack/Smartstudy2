import os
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
