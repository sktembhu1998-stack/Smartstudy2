import React, { useEffect, useState } from "react";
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
  const [newNote, setNewNote] = useState<{ chapter_id: string; title: string; resource_type: string; language: string; content_text: string; video_url: string; pdf_url: string; video_position: string; file: File | null }>({
    chapter_id: "", title: "", resource_type: "book", language: "en", content_text: "", video_url: "", pdf_url: "", video_position: "top", file: null,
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
    if (newNote.video_url) fd.append("video_url", newNote.video_url);
    if (newNote.pdf_url) fd.append("pdf_url", newNote.pdf_url);
    fd.append("video_position", newNote.video_position);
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
              <option value="book">Digital Book (PDF / Images Reader)</option>
              <option value="notes">Chapter Notes</option>
              <option value="video">Chapter Video Lecture</option>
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
          <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="YouTube Video Link (Optional)" value={newNote.video_url} onChange={(e) => setNewNote({ ...newNote, video_url: e.target.value })} />
          <select className="w-full rounded-lg border px-3 py-2 text-sm" value={newNote.video_position} onChange={(e) => setNewNote({ ...newNote, video_position: e.target.value })}>
            <option value="top">Video Jagah: Chapter ke Upar (Top)</option>
            <option value="bottom">Video Jagah: Chapter ke Niche (Bottom)</option>
          </select>
          <input className="w-full rounded-lg border px-3 py-2 text-sm" placeholder="Google Drive PDF Book Link (Optional - Badi Books ke liye)" value={newNote.pdf_url} onChange={(e) => setNewNote({ ...newNote, pdf_url: e.target.value })} />
          <p className="text-xs text-slate-500">8 MB tak ki PDF upload karne par apne aap Page-by-Page Digital Book ban jayegi (permanent save). Badi PDF books ke liye Google Drive link daalein.</p>
          <input type="file" accept=".pdf,.png,.jpg,.jpeg,.webp,.mp4,.webm" onChange={(e) => setNewNote({ ...newNote, file: e.target.files?.[0] || null })} />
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
