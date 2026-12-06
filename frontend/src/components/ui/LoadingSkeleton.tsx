import React from "react";

export const LoadingSkeleton: React.FC<{ lines?: number; className?: string }> = ({
  lines = 4,
  className = "",
}) => (
  <div className={`animate-pulse space-y-3 rounded-2xl border border-slate-200 bg-white p-6 ${className}`}>
    <div className="h-5 w-1/3 rounded bg-slate-200" />
    {Array.from({ length: lines }).map((_, idx) => (
      <div key={idx} className="h-4 rounded bg-slate-100" style={{ width: `${92 - idx * 10}%` }} />
    ))}
  </div>
);
