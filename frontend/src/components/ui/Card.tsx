import React from "react";

interface CardProps {
  children: React.ReactNode;
  className?: string;
}

export const Card: React.FC<CardProps> = ({ children, className = "" }) => (
  <div className={`rounded-2xl border border-slate-200 bg-white shadow-card ${className}`}>
    {children}
  </div>
);

export const CardHeader: React.FC<{
  title: string;
  subtitle?: string;
  action?: React.ReactNode;
  className?: string;
}> = ({ title, subtitle, action, className = "" }) => (
  <div className={`flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 px-6 py-5 ${className}`}>
    <div>
      <h2 className="text-xl font-bold text-navy-900">{title}</h2>
      {subtitle && <p className="mt-1 text-[15px] text-slate-600">{subtitle}</p>}
    </div>
    {action && <div className="shrink-0">{action}</div>}
  </div>
);

export const CardBody: React.FC<{ children: React.ReactNode; className?: string }> = ({
  children,
  className = "",
}) => <div className={`p-6 text-base leading-relaxed ${className}`}>{children}</div>;
