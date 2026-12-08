import React from "react";
import { GraduationCap } from "lucide-react";

export const Footer: React.FC = () => (
  <footer className="border-t border-slate-200 bg-slate-900 text-slate-300">
    <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-4 py-8 sm:flex-row sm:px-6">
      <div className="flex items-center gap-2">
        <GraduationCap className="h-6 w-6 text-purple-400" />
        <span className="font-bold text-white">SMART STUDY 2</span>
        <span className="text-xs text-slate-400">— Smart Learning, Better Future.</span>
      </div>
      <p className="text-xs text-slate-400">
        © {new Date().getFullYear()} SMART STUDY 2. Maharashtra Board • CBSE • Navodaya Preparation.
      </p>
    </div>
  </footer>
);
