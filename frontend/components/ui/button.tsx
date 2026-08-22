import { type ButtonHTMLAttributes, forwardRef } from "react";
import { cn } from "@/lib/utils";

type Variant = "primary" | "secondary" | "ghost" | "outline" | "danger";
type Size = "sm" | "md" | "lg";

const variantClasses: Record<Variant, string> = {
  primary:
    "bg-ink-950 text-paper hover:bg-ink-800 border border-ink-950 disabled:opacity-40",
  secondary:
    "bg-amber-300 text-ink-950 hover:bg-amber-400 border border-amber-400 disabled:opacity-40",
  outline:
    "bg-transparent text-ink-900 border border-ink-300 hover:border-ink-950 hover:bg-ink-50 disabled:opacity-40",
  ghost:
    "bg-transparent text-ink-600 hover:text-ink-950 hover:bg-ink-50 border border-transparent disabled:opacity-40",
  danger:
    "bg-transparent text-risk-critical border border-risk-critical/40 hover:bg-risk-critical/10 disabled:opacity-40",
};

const sizeClasses: Record<Size, string> = {
  sm: "text-xs px-2.5 py-1.5 gap-1.5 rounded-md",
  md: "text-sm px-3.5 py-2 gap-2 rounded-lg",
  lg: "text-base px-5 py-2.5 gap-2 rounded-lg",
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
          "inline-flex items-center justify-center font-medium transition-colors duration-150 disabled:cursor-not-allowed whitespace-nowrap",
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
