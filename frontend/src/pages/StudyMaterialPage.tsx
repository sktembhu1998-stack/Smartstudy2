import React, { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { FileText, Download, Languages, PlayCircle, Video, BookOpen, ChevronLeft, ChevronRight, ZoomIn, ZoomOut, ExternalLink } from "lucide-react";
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

function getGoogleDrivePreviewUrl(url: string): string | null {
  const match = url.match(/drive\.google\.com\/file\/d\/([^/]+)/);
  if (match && match[1]) {
    return `https://drive.google.com/file/d/${match[1]}/preview`;
  }
  const openMatch = url.match(/drive\.google\.com\/open\?id=([^&]+)/);
  if (openMatch && openMatch[1]) {
    return `https://drive.google.com/file/d/${openMatch[1]}/preview`;
  }
  return null;
}

const PdfBookReader: React.FC<{ url: string; title: string }> = ({ url, title }) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [pdfDoc, setPdfDoc] = useState<any>(null);
  const [pageNum, setPageNum] = useState(1);
  const [numPages, setNumPages] = useState(0);
  const [scale, setScale] = useState(1.2);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState("");

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setErr("");
    const pdfjsLib = (window as any).pdfjsLib;
    if (!pdfjsLib) {
      setErr("PDF Book Reader load nahi ho paya.");
      setLoading(false);
      return;
    }
    pdfjsLib.GlobalWorkerOptions.workerSrc = "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";
    pdfjsLib.getDocument({ url, withCredentials: true }).promise
      .then((doc: any) => {
        if (!cancelled) {
setPdfDoc(doc);
setNumPages(doc.numPages);
setPageNum(1);
setLoading(false);
        }
      })
      .catch(() => {
        if (!cancelled) {
setErr("Book render karne mein dikkat aayi — neeche Open button se kholein.");
setLoading(false);
        }
      });
    return () => { cancelled = true; };
  }, [url]);

  useEffect(() => {
    if (!pdfDoc || !canvasRef.current) return;
    pdfDoc.getPage(pageNum).then((page: any) => {
      const viewport = page.getViewport({ scale });
      const canvas = canvasRef.current;
      if (!canvas) return;
      const ctx = canvas.getContext("2d");
      canvas.height = viewport.height;
      canvas.width = viewport.width;
      page.render({ canvasContext: ctx, viewport });
    });
  }, [pdfDoc, pageNum, scale]);

  if (err) {
    return (
      <div className="rounded-xl border bg-amber-50 p-4 text-xs text-amber-800 space-y-2">
        <p>{err}</p>
        <a href={url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 rounded-lg bg-blue-600 px-3 py-1.5 font-bold text-white">
<Download className="h-3.5 w-3.5" /> Open {title}
        </a>
      </div>
    );
  }

  return (
    <div className="rounded-2xl border-2 border-indigo-200 bg-gradient-to-b from-indigo-50 to-slate-100 p-3 sm:p-4 space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2 bg-white rounded-xl p-2.5 shadow-sm border">
        <div className="flex items-center gap-1.5 text-xs font-extrabold text-indigo-800">
<BookOpen className="h-4 w-4 text-purple-600" />
<span>Page {pageNum} of {numPages || "..."}</span>
        </div>
        <div className="flex items-center gap-1.5">
<button onClick={() => setScale((s) => Math.max(0.7, Number((s - 0.2).toFixed(1))))} className="rounded-lg border p-1.5 hover:bg-slate-100" title="Zoom Out"><ZoomOut className="h-4 w-4" /></button>
<button onClick={() => setScale((s) => Math.min(2.4, Number((s + 0.2).toFixed(1))))} className="rounded-lg border p-1.5 hover:bg-slate-100" title="Zoom In"><ZoomIn className="h-4 w-4" /></button>
<button disabled={pageNum <= 1} onClick={() => setPageNum((p) => p - 1)} className="inline-flex items-center gap-1 rounded-lg bg-slate-100 px-2.5 py-1.5 text-xs font-bold disabled:opacity-40"><ChevronLeft className="h-4 w-4" /> Prev</button>
<button disabled={pageNum >= numPages} onClick={() => setPageNum((p) => p + 1)} className="inline-flex items-center gap-1 rounded-lg bg-blue-600 px-2.5 py-1.5 text-xs font-bold text-white disabled:opacity-40">Next <ChevronRight className="h-4 w-4" /></button>
        </div>
      </div>
      <div className="overflow-auto rounded-xl bg-white p-2 shadow-inner border flex justify-center min-h-[300px]">
        {loading ? <div className="py-16 text-sm font-semibold text-slate-500">Digital Book Load Ho Rahi Hai...</div> : <canvas ref={canvasRef} className="max-w-full h-auto rounded shadow" />}
      </div>
    </div>
  );
};

const VideoCard: React.FC<{ v: any }> = ({ v }) => {
  const embedUrl = v.video_url ? getYouTubeEmbedUrl(v.video_url) : null;
  const directVideoUrl = v.has_file && v.file_url ? getFileUrl(v.file_url) : v.video_url;
  return (
    <div className="rounded-2xl border border-purple-200 bg-white p-4 sm:p-5 shadow-sm space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
<Video className="h-5 w-5 text-purple-600" />
<h4 className="font-bold text-slate-900">{v.title}</h4>
        </div>
        <div className="flex items-center gap-2">
<span className="rounded-full bg-purple-100 px-2.5 py-0.5 text-xs font-bold text-purple-700 uppercase">
  {v.language === "hi" ? "Hindi" : "English"}
</span>
{v.video_url && (
  <a href={v.video_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 rounded-lg bg-red-600 px-2.5 py-1 text-xs font-bold text-white hover:bg-red-700">
    <ExternalLink className="h-3 w-3" /> YouTube Link
  </a>
)}
        </div>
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
};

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
  const allVideos = (materials?.notes || []).filter(
    (n: any) => n.resource_type === "video" || Boolean(n.video_url) || n.file_mime?.startsWith("video/")
  );
  const topVideos = allVideos.filter((v: any) => (v.video_position || "top") === "top");
  const bottomVideos = allVideos.filter((v: any) => v.video_position === "bottom");
  const chapterNotes = (materials?.notes || []).filter((n: any) => n.resource_type !== "video");

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-extrabold text-slate-900">Digital Books, Videos & Chapter Hub</h1>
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

    {/* CHAPTER KE UPAR (TOP) VIDEO LECTURES */}
    <div className="space-y-3">
      <h3 className="flex items-center gap-2 text-lg font-bold text-slate-900">
        <Video className="h-5 w-5 text-blue-600" /> Chapter Video (Upar / Intro Lecture)
      </h3>
      {topVideos.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-4 text-xs text-slate-500">
Is chapter ka Top YouTube Video abhi add nahi hua hai — Admin Panel se "Chapter ke Upar (Top)" select karke YouTube link daalein.
        </div>
      ) : (
        topVideos.map((v: any) => <VideoCard key={v.id} v={v} />)
      )}
    </div>

    {/* DIGITAL CHAPTER BOOK & NOTES */}
    <div className="space-y-4">
      <h3 className="flex items-center gap-2 text-lg font-bold text-slate-900">
        <BookOpen className="h-5 w-5 text-indigo-600" /> Digital Chapter Book, Notes & Solutions
      </h3>
      {chapterNotes.map((n: any) => {
        const driveEmbed = n.pdf_url ? getGoogleDrivePreviewUrl(n.pdf_url) : null;
        const isUploadedPdf = n.has_file && n.file_url && (n.file_mime === "application/pdf" || n.file_url.toLowerCase().endsWith(".pdf"));
        const isDirectPdfUrl = n.pdf_url && !driveEmbed;
        return (
<div key={n.id} className="rounded-2xl border bg-white p-5 shadow-sm space-y-4">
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
    <pre className="whitespace-pre-wrap font-sans text-sm text-slate-700 leading-relaxed">
      {n.content_text}
    </pre>
  )}
  {driveEmbed && (
    <div className="rounded-2xl border-2 border-indigo-200 overflow-hidden bg-slate-100">
      <iframe src={driveEmbed} title={n.title} className="w-full h-[520px]" allow="autoplay" />
    </div>
  )}
  {isUploadedPdf && n.file_url && (
    <PdfBookReader url={getFileUrl(n.file_url)} title={n.title} />
  )}
  {isDirectPdfUrl && (
    <PdfBookReader url={n.pdf_url} title={n.title} />
  )}
  {n.has_file && n.file_url && n.file_mime?.startsWith("image/") && (
    <div className="rounded-2xl border-2 border-indigo-100 bg-slate-50 p-3 flex justify-center">
      <img src={getFileUrl(n.file_url)} alt={n.title} className="max-h-[560px] rounded-xl shadow" />
    </div>
  )}
</div>
        );
      })}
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

    {/* CHAPTER KE NICHE (BOTTOM) VIDEO LECTURES */}
    <div className="space-y-3">
      <h3 className="flex items-center gap-2 text-lg font-bold text-slate-900">
        <Video className="h-5 w-5 text-purple-600" /> Chapter Video (Niche / Revision & Practice Link)
      </h3>
      {bottomVideos.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-4 text-xs text-slate-500">
Chapter ke niche wala YouTube video add karne ke liye Admin Panel mein "Chapter ke Niche (Bottom)" select karke YouTube link daalein.
        </div>
      ) : (
        bottomVideos.map((v: any) => <VideoCard key={v.id} v={v} />)
      )}
    </div>
  </>
) : (
  <div className="rounded-2xl border bg-white p-8 text-center text-slate-500">
    Select a chapter to read the Digital Book, watch Top & Bottom YouTube videos, and practice MCQs.
  </div>
)}
        </div>
      </div>
    </div>
  );
};
