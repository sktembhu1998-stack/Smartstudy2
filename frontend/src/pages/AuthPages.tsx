import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiRequest } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Board } from "../types";

export const RegisterPage: React.FC = () => {
  const { refreshUser } = useAuth();
  const navigate = useNavigate();
  const [boards, setBoards] = useState<Board[]>([]);
  const [form, setForm] = useState({
    name: "", mobile: "", email: "", password: "", state: "Maharashtra", board_id: "", class_id: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    apiRequest<{ boards: Board[] }>("/api/content/boards").then((d) => {
      setBoards(d.boards);
      if (d.boards.length > 0) {
        const b = d.boards[0];
        setForm((prev) => ({
          ...prev,
          board_id: String(b.id),
          class_id: b.classes[0] ? String(b.classes[0].id) : "",
        }));
      }
    });
  }, []);

  const selectedBoard = boards.find((b) => String(b.id) === form.board_id);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await apiRequest("/api/auth/register", {
        method: "POST",
        body: JSON.stringify({
          ...form,
          board_id: Number(form.board_id),
          class_id: Number(form.class_id),
        }),
      });
      await refreshUser();
      navigate("/dashboard");
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-lg px-4 py-12">
      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-extrabold text-slate-900">Student Registration</h1>
        <p className="mt-1 text-sm text-purple-700 font-semibold">Includes 3 Days Full Free Access immediately!</p>
        {error && <div className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div>}
        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <input className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="Full Name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <div className="grid gap-4 sm:grid-cols-2">
            <input className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="Mobile Number (10 digits)" required value={form.mobile} onChange={(e) => setForm({ ...form, mobile: e.target.value })} />
            <input type="email" className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="Email Address" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <input type="password" className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="Password (min 6 chars)" required value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
            <input className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="State (e.g., Maharashtra)" required value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} />
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600">Select Board / Exam</label>
              <select
                className="w-full rounded-xl border px-3 py-2.5 text-sm"
                value={form.board_id}
                onChange={(e) => {
                  const b = boards.find((item) => String(item.id) === e.target.value);
                  setForm({ ...form, board_id: e.target.value, class_id: b?.classes[0] ? String(b.classes[0].id) : "" });
                }}
              >
                {boards.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600">Select Class</label>
              <select
                className="w-full rounded-xl border px-3 py-2.5 text-sm"
                value={form.class_id}
                onChange={(e) => setForm({ ...form, class_id: e.target.value })}
              >
                {selectedBoard?.classes.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
          </div>
          <button disabled={loading} className="w-full rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 py-3 text-sm font-bold text-white shadow hover:opacity-95 disabled:opacity-60">
            {loading ? "Creating Account..." : "Register & Start 3-Day Free Trial"}
          </button>
        </form>
        <p className="mt-4 text-center text-sm text-slate-600">
          Already have an account? <Link to="/login" className="font-bold text-blue-600">Login</Link>
        </p>
      </div>
    </div>
  );
};

export const LoginPage: React.FC = () => {
  const { refreshUser } = useAuth();
  const navigate = useNavigate();
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      const res = await apiRequest<{ user: { role: string } }>("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ email: identifier, password }),
      });
      await refreshUser();
      navigate(res.user.role === "admin" ? "/admin" : "/dashboard");
    } catch (err: any) {
      setError(err.message);
    }
  };

  return (
    <div className="mx-auto max-w-md px-4 py-16">
      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-extrabold text-slate-900">Welcome Back</h1>
        <p className="mt-1 text-sm text-slate-600">Login to SMART STUDY 2</p>
        {error && <div className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div>}
        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <input className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="Email or Mobile Number" required value={identifier} onChange={(e) => setIdentifier(e.target.value)} />
          <input type="password" className="w-full rounded-xl border px-4 py-2.5 text-sm" placeholder="Password" required value={password} onChange={(e) => setPassword(e.target.value)} />
          <button className="w-full rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 py-3 text-sm font-bold text-white">Login</button>
        </form>
        <div className="mt-4 flex justify-between text-xs font-semibold">
          <Link to="/forgot-password" className="text-blue-600 hover:underline">Forgot Password?</Link>
          <Link to="/register" className="text-purple-700 hover:underline">New Student? Register</Link>
        </div>
      </div>
    </div>
  );
};

export const ForgotResetPasswordPage: React.FC = () => {
  const [email, setEmail] = useState("");
  const [token, setToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const requestReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    try {
      const res = await apiRequest<{ message: string; reset_token_preview?: string }>("/api/auth/forgot-password", {
        method: "POST",
        body: JSON.stringify({ email }),
      });
      setMsg(res.message + (res.reset_token_preview ? ` Token: ${res.reset_token_preview}` : ""));
      if (res.reset_token_preview) setToken(res.reset_token_preview);
    } catch (e: any) { setErr(e.message); }
  };

  const confirmReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    try {
      const res = await apiRequest<{ message: string }>("/api/auth/reset-password", {
        method: "POST",
        body: JSON.stringify({ token, new_password: newPassword }),
      });
      setMsg(res.message);
    } catch (e: any) { setErr(e.message); }
  };

  return (
    <div className="mx-auto max-w-md px-4 py-12 space-y-6">
      <div className="rounded-2xl border bg-white p-6 shadow-sm">
        <h2 className="text-xl font-bold">Forgot Password</h2>
        {msg && <div className="mt-3 rounded-lg bg-green-50 p-3 text-xs text-green-800 break-all">{msg}</div>}
        {err && <div className="mt-3 rounded-lg bg-red-50 p-3 text-xs text-red-700">{err}</div>}
        <form onSubmit={requestReset} className="mt-4 space-y-3">
          <input type="email" className="w-full rounded-xl border px-3 py-2 text-sm" placeholder="Registered Email" required value={email} onChange={(e) => setEmail(e.target.value)} />
          <button className="w-full rounded-xl bg-blue-600 py-2.5 text-sm font-bold text-white">Generate Reset Token</button>
        </form>
        <form onSubmit={confirmReset} className="mt-6 space-y-3 border-t pt-4">
          <h3 className="text-sm font-bold">Reset Password with Token</h3>
          <input className="w-full rounded-xl border px-3 py-2 text-sm" placeholder="Reset Token" required value={token} onChange={(e) => setToken(e.target.value)} />
          <input type="password" className="w-full rounded-xl border px-3 py-2 text-sm" placeholder="New Password" required value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
          <button className="w-full rounded-xl bg-purple-600 py-2.5 text-sm font-bold text-white">Reset Password</button>
        </form>
      </div>
    </div>
  );
};
