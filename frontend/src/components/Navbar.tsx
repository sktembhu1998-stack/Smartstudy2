import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { GraduationCap, Menu, X, ShieldCheck, LogOut, LayoutDashboard } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export const Navbar: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-blue-600 to-purple-600 text-white shadow-md">
            <GraduationCap className="h-6 w-6" />
          </div>
          <div>
            <span className="block text-lg font-extrabold tracking-tight bg-gradient-to-r from-blue-700 to-purple-700 bg-clip-text text-transparent">
              SMART STUDY 2
            </span>
            <span className="block text-[10px] font-medium uppercase tracking-wider text-slate-500">
              Smart Learning, Better Future.
            </span>
          </div>
        </Link>

        <nav className="hidden items-center gap-6 text-sm font-semibold text-slate-700 md:flex">
          <a href="/#categories" className="hover:text-blue-600">Categories</a>
          <a href="/#plans" className="hover:text-blue-600">Plans</a>
          <a href="/#features" className="hover:text-blue-600">Features</a>
          <a href="/#about" className="hover:text-blue-600">About</a>
          <a href="/#contact" className="hover:text-blue-600">Contact</a>
        </nav>

        <div className="hidden items-center gap-3 md:flex">
          {user ? (
            <>
              <Link
                to={user.role === "admin" ? "/admin" : "/dashboard"}
                className="inline-flex items-center gap-1.5 rounded-lg bg-blue-50 px-3.5 py-2 text-sm font-semibold text-blue-700 hover:bg-blue-100"
              >
                {user.role === "admin" ? <ShieldCheck className="h-4 w-4" /> : <LayoutDashboard className="h-4 w-4" />}
                {user.role === "admin" ? "Admin Panel" : "Dashboard"}
              </Link>
              <button
                onClick={handleLogout}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-3.5 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-100"
              >
                <LogOut className="h-4 w-4" /> Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="rounded-lg px-4 py-2 text-sm font-semibold text-blue-700 hover:bg-blue-50">
                Login
              </Link>
              <Link
                to="/register"
                className="rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 px-4 py-2 text-sm font-semibold text-white shadow hover:opacity-95"
              >
                Register (3-Day Free Trial)
              </Link>
            </>
          )}
        </div>

        <button onClick={() => setOpen(!open)} className="rounded-lg p-2 text-slate-700 md:hidden">
          {open ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </div>

      {open && (
        <div className="border-t border-slate-200 bg-white px-4 py-4 space-y-3 md:hidden">
          <div className="flex flex-col gap-2 text-sm font-semibold text-slate-700">
            <a href="/#categories" onClick={() => setOpen(false)}>Categories</a>
            <a href="/#plans" onClick={() => setOpen(false)}>Membership Plans</a>
            <a href="/#features" onClick={() => setOpen(false)}>Features</a>
            <a href="/#contact" onClick={() => setOpen(false)}>Contact Us</a>
          </div>
          <div className="flex flex-col gap-2 pt-2 border-t">
            {user ? (
              <>
                <Link to={user.role === "admin" ? "/admin" : "/dashboard"} className="rounded-lg bg-blue-600 py-2 text-center text-sm font-semibold text-white">
                  Dashboard
                </Link>
                <button onClick={handleLogout} className="rounded-lg border py-2 text-sm font-semibold text-slate-700">
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="rounded-lg border border-blue-600 py-2 text-center text-sm font-semibold text-blue-600">Login</Link>
                <Link to="/register" className="rounded-lg bg-gradient-to-r from-blue-600 to-purple-600 py-2 text-center text-sm font-semibold text-white">Register Free</Link>
              </>
            )}
          </div>
        </div>
      )}
    </header>
  );
};
