import React from "react";

type Variant = "primary" | "accent" | "secondary" | "outline" | "ghost" | "danger";
type Size = "sm" | "md" | "lg";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
  loading?: boolean;
}

const variantClasses: Record<Variant, string> = {
  primary:
    "bg-[#0B1324] text-white hover:bg-[#172036] shadow-sm disabled:opacity-60",
  accent:
    "bg-[#1D4ED8] text-white hover:bg-[#1E40AF] shadow-sm disabled:opacity-60",
  secondary: "bg-slate-100 text-navy-900 hover:bg-slate-200 disabled:opacity-60",
  outline:
    "border border-slate-300 bg-white text-navy-900 hover:bg-slate-50 hover:border-slate-400 disabled:opacity-50",
  ghost: "text-slate-700 hover:bg-slate-100 hover:text-navy-900 disabled:opacity-50",
  danger: "bg-rose-600 text-white hover:bg-rose-700 shadow-sm disabled:opacity-60",
};

const sizeClasses: Record<Size, string> = {
  sm: "px-4 py-2 text-sm font-semibold rounded-lg",
  md: "px-5 py-2.5 text-[15px] font-semibold rounded-xl",
  lg: "px-6 py-3.5 text-base font-semibold rounded-xl",
};

export const Button: React.FC<ButtonProps> = ({
  variant = "primary",
  size = "md",
  loading = false,
  disabled,
  className = "",
  children,
  type = "button",
  ...props
}) => (
  <button
    type={type}
    disabled={disabled || loading}
    className={`inline-flex items-center justify-center gap-2 transition-colors duration-150 cursor-pointer disabled:cursor-not-allowed ${variantClasses[variant]} ${sizeClasses[size]} ${className}`}
    {...props}
  >
    {loading && (
      <span
        className="h-4 w-4 animate-spin rounded-full border-2 border-current border-t-transparent"
        aria-hidden="true"
      />
    )}
    {children}
  </button>
);
