import React, { useEffect, useState } from "react";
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
