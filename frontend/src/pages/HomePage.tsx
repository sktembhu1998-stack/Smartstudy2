import React from "react";
import { Link } from "react-router-dom";
import {
  Award, Clock, CheckCircle2, Sparkles, Mail, Phone, MapPin, ArrowRight, FileText, BrainCircuit
} from "lucide-react";

const PLANS = [
  { code: "1_month", name: "1 Month", price: "₹50", desc: "Full access for 30 days" },
  { code: "3_months", name: "3 Months", price: "₹120", desc: "Save ₹30 • 90 days access" },
  { code: "6_months", name: "6 Months", price: "₹200", desc: "Most Popular • 180 days access", popular: true },
  { code: "1_year", name: "1 Year", price: "₹300", desc: "Best Value • 365 days access" },
];

export const HomePage: React.FC = () => {
  return (
    <div>
      <section className="relative overflow-hidden bg-gradient-to-br from-blue-700 via-indigo-700 to-purple-700 text-white">
        <div className="mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:py-28">
          <div className="max-w-3xl">
            <span className="inline-flex items-center gap-2 rounded-full bg-white/15 px-4 py-1.5 text-xs font-semibold tracking-wide backdrop-blur">
              <Sparkles className="h-4 w-4 text-yellow-300" /> 3 Days Full Free Access on Registration
            </span>
            <h1 className="mt-5 text-4xl font-extrabold tracking-tight sm:text-6xl">
              SMART STUDY 2
            </h1>
            <p className="mt-2 text-xl font-semibold text-purple-200">
              Smart Learning, Better Future.
            </p>
            <p className="mt-4 text-base text-blue-100 sm:text-lg">
              India's structured digital learning platform for Maharashtra State Board (Classes 1–12),
              CBSE Board (Classes 1–12), and Jawahar Navodaya Vidyalaya Entrance (Class 6 & Class 9).
              Bilingual Notes (Hindi & English), Chapter Tests, Mock Tests & Instant Analytics.
            </p>
            <div className="mt-8 flex flex-wrap gap-4">
              <Link
                to="/register"
                className="inline-flex items-center gap-2 rounded-xl bg-white px-6 py-3.5 text-sm font-bold text-blue-700 shadow-lg hover:bg-blue-50"
              >
                Start 3-Day Free Trial <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/login"
                className="inline-flex items-center gap-2 rounded-xl border border-white/40 bg-white/10 px-6 py-3.5 text-sm font-bold text-white hover:bg-white/20"
              >
                Student Login
              </Link>
            </div>
          </div>
        </div>
      </section>

      <section id="categories" className="mx-auto max-w-7xl px-4 py-16 sm:px-6">
        <div className="text-center">
          <h2 className="text-3xl font-extrabold text-slate-900">Education Categories</h2>
          <p className="mt-2 text-slate-600">Structured notes, important questions, and online test series for every learner.</p>
        </div>
        <div className="mt-10 grid gap-6 md:grid-cols-3">
          {[
            {
              title: "Maharashtra State Board",
              sub: "Classes 1 to 12 (SSC & HSC)",
              desc: "Chapter-wise bilingual notes, textbook solutions, board exam important questions, and MCQ tests.",
              badge: "Classes 1–12",
              color: "from-blue-600 to-blue-700",
            },
            {
              title: "CBSE Board",
              sub: "Classes 1 to 12 (NCERT Aligned)",
              desc: "Comprehensive NCERT chapter notes in English & Hindi, PDF guides, practice sheets, and timed tests.",
              badge: "Classes 1–12",
              color: "from-indigo-600 to-purple-600",
            },
            {
              title: "Navodaya Entrance Preparation",
              sub: "Class 6 & Class 9 Entrance Exams",
              desc: "Dedicated Mental Ability, Arithmetic, Language Test (Class 6) & Maths, Science, English, Hindi (Class 9) + PYQs.",
              badge: "Class 6 & 9",
              color: "from-purple-600 to-fuchsia-600",
            },
          ].map((cat) => (
            <div key={cat.title} className="group rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:-translate-y-1 hover:shadow-lg">
              <div className={`inline-flex rounded-xl bg-gradient-to-r ${cat.color} px-3 py-1 text-xs font-bold text-white`}>
                {cat.badge}
              </div>
              <h3 className="mt-4 text-xl font-bold text-slate-900">{cat.title}</h3>
              <p className="text-sm font-semibold text-blue-600">{cat.sub}</p>
              <p className="mt-3 text-sm text-slate-600">{cat.desc}</p>
              <Link to="/register" className="mt-5 inline-flex items-center gap-1 text-sm font-bold text-purple-700 hover:underline">
                Explore Curriculum <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          ))}
        </div>
      </section>

      <section id="features" className="bg-slate-100/80 py-16">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <h2 className="text-center text-3xl font-extrabold text-slate-900">Why Students Love SMART STUDY 2</h2>
          <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {[
              { icon: Clock, title: "3-Day Full Free Trial", desc: "Instant 72-hour unrestricted access to all notes, mock tests, and PDFs." },
              { icon: FileText, title: "Hindi & English Notes", desc: "Switch languages effortlessly with downloadable PDF & image resources." },
              { icon: BrainCircuit, title: "Smart Online Test Engine", desc: "Timed MCQs, question palette navigation, instant scoring & solutions." },
              { icon: Award, title: "Progress Tracking", desc: "Track test scores, accuracy percentages, and chapter-wise mastery." },
            ].map((f) => (
              <div key={f.title} className="rounded-2xl bg-white p-6 shadow-sm border border-slate-200/70">
                <f.icon className="h-8 w-8 text-blue-600" />
                <h3 className="mt-4 font-bold text-slate-900">{f.title}</h3>
                <p className="mt-2 text-sm text-slate-600">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="plans" className="mx-auto max-w-7xl px-4 py-16 sm:px-6">
        <div className="text-center">
          <h2 className="text-3xl font-extrabold text-slate-900">Affordable Membership Plans</h2>
          <p className="mt-2 text-slate-600">Start with 3 days free. Upgrade anytime with secure Razorpay checkout.</p>
        </div>
        <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {PLANS.map((p) => (
            <div
              key={p.code}
              className={`rounded-2xl border p-6 shadow-sm ${
                p.popular
                  ? "border-purple-600 bg-gradient-to-b from-purple-50 to-white ring-2 ring-purple-600/20"
                  : "border-slate-200 bg-white"
              }`}
            >
              {p.popular && (
                <span className="rounded-full bg-purple-600 px-3 py-1 text-xs font-bold text-white">POPULAR</span>
              )}
              <h3 className="mt-3 text-lg font-bold text-slate-900">{p.name}</h3>
              <div className="mt-2 text-4xl font-extrabold text-blue-700">{p.price}</div>
              <p className="mt-1 text-xs text-slate-500">{p.desc}</p>
              <ul className="mt-5 space-y-2 text-sm text-slate-700">
                <li className="flex items-center gap-2"><CheckCircle2 className="h-4 w-4 text-green-600" /> All Notes & PDFs</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="h-4 w-4 text-green-600" /> Chapter & Mock Tests</li>
                <li className="flex items-center gap-2"><CheckCircle2 className="h-4 w-4 text-green-600" /> Detailed Solutions</li>
              </ul>
              <Link
                to="/register"
                className="mt-6 block rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 py-2.5 text-center text-sm font-bold text-white hover:opacity-95"
              >
                Get Started
              </Link>
            </div>
          ))}
        </div>
      </section>

      <section id="about" className="border-t border-slate-200 bg-white py-16">
        <div className="mx-auto grid max-w-7xl gap-10 px-4 sm:px-6 md:grid-cols-2">
          <div>
            <h2 className="text-2xl font-extrabold text-slate-900">About SMART STUDY 2</h2>
            <p className="mt-4 text-sm leading-relaxed text-slate-600">
              SMART STUDY 2 is dedicated to making high-quality school and entrance exam preparation accessible
              to every student across India at pocket-friendly prices. Whether preparing for Maharashtra Board,
              CBSE Board, or cracking the Navodaya Entrance Test, our structured notes and real-time MCQ engine
              empower students to build confidence and excel.
            </p>
          </div>
          <div id="contact" className="rounded-2xl bg-slate-50 p-6 border border-slate-200">
            <h2 className="text-2xl font-extrabold text-slate-900">Contact Us</h2>
            <div className="mt-4 space-y-3 text-sm text-slate-700">
              <p className="flex items-center gap-2"><Mail className="h-4 w-4 text-blue-600" /> support@smartstudy2.com</p>
              <p className="flex items-center gap-2"><Phone className="h-4 w-4 text-blue-600" /> +91 98765 43210</p>
              <p className="flex items-center gap-2"><MapPin className="h-4 w-4 text-blue-600" /> Pune, Maharashtra, India</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};
