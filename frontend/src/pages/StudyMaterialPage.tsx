import React, { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { FileText, Download, Languages, PlayCircle, Video } from "lucide-react";
import { apiRequest, getFileUrl } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Board, Subject } from "../types";

function getYouTubeEmbedUrl(url: string): string | null {
  try {
    const u = new URL(url);
    if (u.hostname.includes("youtu.be")) {
      const id = u.pathname.replace("/", "");
      return id ? `https://www.youtube.com/embed/${id}` : null;
    }
    if (u.hostname.includes("youtube.com")) {
      if (u.pathname.startsWith("/embed/")) return url;
      if (u.pathname.startsWith("/shorts/")) {
        const id = u.pathname.split("/shorts/")[1]?.split("/")[0];
        return id ? `https://www.youtube.com/embed/${id}` : null;
      }
      const id = u.searchParams.get("v");
      return id ? `https://www.youtube.com/embed/${id}` : null;
    }
    return null;
  } catch {
    return null;
  }
}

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
  const chapterVideos = (materials?.notes || []).filter(
    (n: any) => n.resource_type === "video" || Boolean(n.video_url) || n.file_mime?.startsWith("video/")
  );
  const chapterNotes = (materials?.notes || []).filter(
    (n: any) => n.resource_type !== "video"
  );

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-extrabold text-slate-900">Study Materials, Videos & Chapter Hub</h1>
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
      <h3 className="flex items-center gap-2 text-lg font-bold text-slate-900">
        <Video className="h-5 w-5 text-purple-600" /> Chapter Video Lectures
      </h3>
      {chapterVideos.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-5 text-sm text-slate-500">
Is chapter ka video abhi upload nahi hua hai. Admin Panel se YouTube ya MP4 video link add kiya ja sakta hai.
        </div>
      ) : (
        chapterVideos.map((v: any) => {
const embedUrl = v.video_url ? getYouTubeEmbedUrl(v.video_url) : null;
const directVideoUrl = v.has_file && v.file_url ? getFileUrl(v.file_url) : v.video_url;
return (
  <div key={v.id} className="rounded-2xl border bg-white p-5 shadow-sm space-y-3">
    <div className="flex items-center justify-between">
      <h4 className="font-bold text-slate-900">{v.title}</h4>
      <span className="rounded-full bg-purple-100 px-2.5 py-0.5 text-xs font-bold text-purple-700 uppercase">
        {v.language === "hi" ? "Hindi" : "English"}
      </span>
    </div>
    {embedUrl ? (
      <div className="aspect-video w-full overflow-hidden rounded-xl border bg-black">
        <iframe src={embedUrl} title={v.title} className="h-full w-full" allowFullScreen />
      </div>
    ) : directVideoUrl ? (
      <video controls className="w-full max-h-96 rounded-xl border bg-black" src={directVideoUrl} />
    ) : null}
    {v.content_text && <p className="text-sm text-slate-600">{v.content_text}</p>}
  </div>
);
        })
      )}
    </div>

    <div className="space-y-4">
      <h3 className="text-lg font-bold text-slate-900">Notes, Important Questions & PDFs</h3>
      {chapterNotes.map((n: any) => (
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
{n.has_file && n.file_url && !n.file_mime?.startsWith("video/") && (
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
    Select a chapter to view videos, notes, PDFs, important questions, and practice exercises.
  </div>
)}
        </div>
      </div>
    </div>
  );
};
