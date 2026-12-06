import React from "react";
import { AlertCircle, CheckCircle2, Info, AlertTriangle } from "lucide-react";

type AlertVariant = "info" | "success" | "warning" | "error";

const styles: Record<AlertVariant, { box: string; icon: React.ReactNode }> = {
  info: {
    box: "border-blue-200 bg-blue-50/70 text-slate-900",
    icon: <Info className="h-5 w-5 shrink-0 text-blue-700" />,
  },
  success: {
    box: "border-emerald-200 bg-emerald-50/70 text-emerald-950",
    icon: <CheckCircle2 className="h-5 w-5 shrink-0 text-emerald-700" />,
  },
  warning: {
    box: "border-amber-200 bg-amber-50/70 text-amber-950",
    icon: <AlertTriangle className="h-5 w-5 shrink-0 text-amber-700" />,
  },
  error: {
    box: "border-rose-200 bg-rose-50/70 text-rose-950",
    icon: <AlertCircle className="h-5 w-5 shrink-0 text-rose-700" />,
  },
};

export const Alert: React.FC<{
  variant?: AlertVariant;
  title?: string;
  children: React.ReactNode;
  className?: string;
}> = ({ variant = "info", title, children, className = "" }) => {
  const s = styles[variant];
  return (
    <div role="status" className={`flex items-start gap-3.5 rounded-xl border px-5 py-4 text-[15px] leading-relaxed ${s.box} ${className}`}>
      <div className="mt-0.5">{s.icon}</div>
      <div className="min-w-0 flex-1">
        {title && <p className="font-semibold text-navy-900">{title}</p>}
        <div className={title ? "mt-1 text-slate-700" : ""}>{children}</div>
      </div>
    </div>
  );
};
