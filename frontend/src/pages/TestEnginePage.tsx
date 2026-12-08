import React, { useEffect, useRef, useState } from "react";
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
