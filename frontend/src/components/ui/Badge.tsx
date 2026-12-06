import React from "react";

type Tone = "slate" | "blue" | "indigo" | "emerald" | "amber" | "rose";

const toneClasses: Record<Tone, string> = {
  slate: "bg-slate-100 text-slate-800 border-slate-200/80",
  blue: "bg-blue-50 text-blue-900 border-blue-200/80",
  indigo: "bg-indigo-50 text-indigo-900 border-indigo-200/80",
  emerald: "bg-emerald-50 text-emerald-900 border-emerald-200/80",
  amber: "bg-amber-50 text-amber-900 border-amber-200/80",
  rose: "bg-rose-50 text-rose-900 border-rose-200/80",
};

export const Badge: React.FC<{
  children: React.ReactNode;
  tone?: Tone;
  className?: string;
}> = ({ children, tone = "slate", className = "" }) => (
  <span
    className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1 text-sm font-medium ${toneClasses[tone]} ${className}`}
  >
    {children}
  </span>
);
