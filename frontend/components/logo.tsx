import { cn } from "@/lib/utils";

export function QueryPilotLogo({
  className,
  showTagline = false,
}: {
  className?: string;
  showTagline?: boolean;
}) {
  return (
    <div className={cn("inline-flex items-center gap-2.5", className)}>
      <div className="relative flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-blue-500/30 bg-gradient-to-br from-blue-600/20 via-indigo-600/15 to-purple-600/20 shadow-sm">
        <svg
          width="22"
          height="22"
          viewBox="0 0 24 24"
          fill="none"
          aria-hidden="true"
          className="text-blue-400"
        >
          <ellipse
            cx="12"
            cy="6"
            rx="7"
            ry="2.5"
            stroke="currentColor"
            strokeWidth="1.75"
          />
          <path
            d="M5 6v5c0 1.38 3.13 2.5 7 2.5s7-1.12 7-2.5V6"
            stroke="currentColor"
            strokeWidth="1.75"
          />
          <path
            d="M5 11v5c0 1.38 3.13 2.5 7 2.5 1.15 0 2.23-.1 3.18-.28"
            stroke="currentColor"
            strokeWidth="1.75"
            strokeLinecap="round"
          />
          <path
            d="M17.5 13.5l1.1 2.4 2.4 1.1-2.4 1.1-1.1 2.4-1.1-2.4-2.4-1.1 2.4-1.1 1.1-2.4z"
            fill="#a78bfa"
          />
        </svg>
      </div>
      <div className="flex flex-col leading-none">
        <span className="text-base font-semibold tracking-tight text-[var(--text)]">
          QueryPilot <span className="text-blue-500">AI</span>
        </span>
        {showTagline ? (
          <span className="mt-1 text-[11px] font-medium text-[var(--text-muted)]">
            Ask in English. Get answers in SQL.
          </span>
        ) : null}
      </div>
    </div>
  );
}
