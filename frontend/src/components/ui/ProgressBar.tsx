import React from "react";

export const ProgressBar: React.FC<{
  value: number;
  label?: string;
  tone?: "blue" | "emerald" | "indigo" | "amber";
}> = ({ value, label, tone = "blue" }) => {
  const clamped = Math.max(0, Math.min(100, value));
  const fillMap = {
    blue: "bg-blue-700",
    emerald: "bg-emerald-600",
    indigo: "bg-indigo-600",
    amber: "bg-amber-500",
  };
  return (
    <div>
      {label && (
        <div className="mb-2 flex items-center justify-between text-[15px] font-medium text-slate-700">
          <span>{label}</span>
          <span className="font-bold text-navy-900">{clamped.toFixed(0)}%</span>
        </div>
      )}
      <div className="h-3 w-full overflow-hidden rounded-full bg-slate-200/80">
        <div
          className={`h-full rounded-full ${fillMap[tone]} transition-all duration-300`}
          style={{ width: `${clamped}%` }}
        />
      </div>
    </div>
  );
};
