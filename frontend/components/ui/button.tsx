import { type ButtonHTMLAttributes, forwardRef } from "react";
import { cn } from "@/lib/utils";

type Variant = "primary" | "secondary" | "ghost" | "outline" | "danger";
type Size = "sm" | "md" | "lg";

const variantClasses: Record<Variant, string> = {
  primary:
    "bg-gradient-to-r from-amber-400 to-amber-500 text-white shadow-pill hover:from-amber-500 hover:to-amber-600 disabled:opacity-40 disabled:shadow-none",
  secondary:
    "bg-white text-ink-900 border border-ink-100 shadow-card hover:border-amber-300 disabled:opacity-40",
  outline:
    "bg-white/70 text-ink-800 border border-ink-200 hover:border-ink-400 hover:bg-white disabled:opacity-40",
  ghost:
    "bg-transparent text-ink-600 hover:text-ink-950 hover:bg-white/60 border border-transparent disabled:opacity-40",
  danger:
    "bg-transparent text-risk-critical border border-risk-critical/30 hover:bg-risk-critical/10 disabled:opacity-40",
};

const sizeClasses: Record<Size, string> = {
  sm: "text-xs px-3.5 py-1.5 gap-1.5 rounded-full",
  md: "text-sm px-5 py-2.5 gap-2 rounded-full",
  lg: "text-base px-6 py-3 gap-2 rounded-full",
};

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "primary", size = "md", ...props }, ref) => {
    return (
      <button
        ref={ref}
        className={cn(
          "inline-flex items-center justify-center font-semibold transition-all duration-150 disabled:cursor-not-allowed whitespace-nowrap",
          variantClasses[variant],
          sizeClasses[size],
          className
        )}
        {...props}
      />
    );
  }
);
Button.displayName = "Button";
