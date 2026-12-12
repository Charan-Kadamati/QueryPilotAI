import * as React from "react";
import { cn } from "@/lib/utils";

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "outline" | "ghost" | "danger";
  size?: "sm" | "md" | "lg";
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "primary", size = "md", ...props }, ref) => {
    const variants: Record<NonNullable<ButtonProps["variant"]>, string> = {
      primary:
        "bg-blue-600 text-white hover:bg-blue-500 border border-blue-500/40 shadow-sm disabled:opacity-50",
      secondary:
        "bg-[var(--surface-muted)] text-[var(--text)] hover:bg-slate-500/15 border border-[var(--border)] disabled:opacity-50",
      outline:
        "bg-transparent text-[var(--text)] hover:bg-[var(--surface-muted)] border border-[var(--border)] disabled:opacity-50",
      ghost:
        "bg-transparent text-[var(--text-muted)] hover:text-[var(--text)] hover:bg-[var(--surface-muted)] border border-transparent disabled:opacity-50",
      danger:
        "bg-red-600/15 text-red-400 hover:bg-red-600/25 border border-red-500/30 disabled:opacity-50",
    };

    const sizes: Record<NonNullable<ButtonProps["size"]>, string> = {
      sm: "h-8 px-3 text-xs rounded-lg gap-1.5",
      md: "h-9 px-4 text-sm rounded-lg gap-2",
      lg: "h-11 px-5 text-sm rounded-xl gap-2",
    };

    return (
      <button
        ref={ref}
        className={cn(
          "inline-flex items-center justify-center font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500/70 disabled:pointer-events-none cursor-pointer",
          variants[variant],
          sizes[size],
          className
        )}
        {...props}
      />
    );
  }
);
Button.displayName = "Button";

export function Card({
  className,
  ...props
}: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "rounded-xl border border-[var(--border)] bg-[var(--surface)] shadow-sm",
        className
      )}
      {...props}
    />
  );
}

export function Badge({
  className,
  variant = "neutral",
  ...props
}: React.HTMLAttributes<HTMLSpanElement> & {
  variant?: "neutral" | "blue" | "purple" | "green" | "amber" | "red";
}) {
  const styles: Record<string, string> = {
    neutral:
      "bg-[var(--surface-muted)] text-[var(--text-muted)] border-[var(--border)]",
    blue: "bg-blue-500/10 text-blue-400 border-blue-500/25",
    purple: "bg-purple-500/10 text-purple-400 border-purple-500/25",
    green: "bg-emerald-500/10 text-emerald-400 border-emerald-500/25",
    amber: "bg-amber-500/10 text-amber-400 border-amber-500/25",
    red: "bg-red-500/10 text-red-400 border-red-500/25",
  };
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-md border px-2 py-0.5 text-[11px] font-medium",
        styles[variant],
        className
      )}
      {...props}
    />
  );
}
