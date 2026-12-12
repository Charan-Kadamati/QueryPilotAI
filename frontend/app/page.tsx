"use client";

import Link from "next/link";
import {
  ArrowRight,
  BarChart3,
  BrainCircuit,
  Moon,
  ShieldCheck,
  Sun,
} from "lucide-react";
import { QueryPilotLogo } from "@/components/logo";
import { useTheme } from "@/components/theme-provider";
import { LandingPreview } from "@/components/landing-preview";
import { Badge, Button, Card } from "@/components/ui/primitives";

const HIGHLIGHTS = [
  {
    icon: BrainCircuit,
    title: "Gemini, Claude, ChatGPT & Local LLMs",
    description:
      "Use the free-tier Gemini default, bring your own Claude or ChatGPT API key, or run privately against a local Ollama/LM Studio model.",
  },
  {
    icon: ShieldCheck,
    title: "AST-Verified Read-Only SQL",
    description:
      "SQLGlot parses every generated or edited query into an AST, blocking writes and system tables before SQLite/MySQL executes.",
  },
  {
    icon: BarChart3,
    title: "Real Data, Charts & Safe CSV",
    description:
      "Inspect paginated results, execution timing, plain-English explanations, auto-detected Recharts graphs, and formula-safe CSV exports.",
  },
];

const STACK_PILLS = [
  "Next.js App Router",
  "TypeScript",
  "Tailwind CSS",
  "Recharts",
  "FastAPI",
  "Pydantic",
  "SQLGlot AST",
  "SQLite / MySQL",
  "Upstash Redis",
];

export default function LandingPage() {
  const { theme, toggleTheme } = useTheme();

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="sticky top-0 z-30 border-b border-[var(--border)] bg-[var(--bg)]/85 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
          <Link href="/" className="focus:outline-none">
            <QueryPilotLogo showTagline />
          </Link>

          <div className="flex items-center gap-2">
            <a href="#preview" className="hidden sm:inline-block">
              <Button type="button" variant="ghost" size="sm">
                Live Preview
              </Button>
            </a>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              onClick={toggleTheme}
              aria-label="Toggle color theme"
            >
              {theme === "dark" ? (
                <Sun className="h-4 w-4" />
              ) : (
                <Moon className="h-4 w-4" />
              )}
            </Button>
            <Link href="/dashboard">
              <Button type="button" size="sm">
                Launch Workspace
                <ArrowRight className="h-3.5 w-3.5" />
              </Button>
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1">
        {/* Hero */}
        <section className="mx-auto max-w-6xl px-4 pt-14 pb-12 sm:px-6 lg:pt-20">
          <div className="mx-auto max-w-2xl text-center space-y-5">
            <div className="inline-flex flex-wrap items-center justify-center gap-2">
              <Badge variant="blue">AI SQL Copilot</Badge>
              <Badge variant="purple">Read-Only AST Validated</Badge>
              <Badge variant="green">Local &amp; Cloud LLMs</Badge>
            </div>

            <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
              Ask in English.{" "}
              <span className="bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                Get answers in SQL.
              </span>
            </h1>

            <p className="text-base text-[var(--text-muted)] sm:text-lg">
              Turn plain-English questions into validated, read-only SQL queries,
              run them against a live e-commerce database, and explore real
              tables, explanations, and charts.
            </p>

            <div className="flex flex-wrap items-center justify-center gap-3 pt-2">
              <Link href="/dashboard">
                <Button type="button" size="lg">
                  Launch Workspace
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <a href="#preview">
                <Button type="button" variant="outline" size="lg">
                  Try Live SQL Preview
                </Button>
              </a>
            </div>
          </div>

          {/* 3 Clean Highlights */}
          <div className="mt-14 grid gap-4 md:grid-cols-3">
            {HIGHLIGHTS.map((item) => {
              const Icon = item.icon;
              return (
                <Card key={item.title} className="p-5 space-y-2.5">
                  <div className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-blue-500/25 bg-blue-500/10 text-blue-400">
                    <Icon className="h-4 w-4" />
                  </div>
                  <h2 className="text-sm font-semibold">{item.title}</h2>
                  <p className="text-xs leading-relaxed text-[var(--text-muted)]">
                    {item.description}
                  </p>
                </Card>
              );
            })}
          </div>
        </section>

        {/* Interactive Preview */}
        <section id="preview" className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
          <div className="mb-5 flex flex-wrap items-end justify-between gap-2">
            <div>
              <h2 className="text-xl font-bold tracking-tight">
                Try it live on the demo database
              </h2>
              <p className="text-xs text-[var(--text-muted)]">
                Executes real validated SQL against SQLite with zero AI quota used.
              </p>
            </div>
            <Link href="/dashboard" className="text-xs font-medium text-blue-400 hover:underline">
              Open full copilot →
            </Link>
          </div>
          <LandingPreview />
        </section>

        {/* Compact Tech Stack */}
        <section className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
          <div className="flex flex-wrap items-center justify-center gap-2">
            {STACK_PILLS.map((tech) => (
              <Badge key={tech} variant="neutral" className="px-3 py-1 text-xs">
                {tech}
              </Badge>
            ))}
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-[var(--border)] bg-[var(--surface)]/60 py-6">
        <div className="mx-auto flex max-w-6xl flex-col gap-2 px-4 text-xs text-[var(--text-muted)] sm:flex-row sm:items-center sm:justify-between sm:px-6">
          <p>
            <span className="font-semibold text-[var(--text)]">QueryPilot AI</span>{" "}
            — Natural language questions are sent only to your selected AI provider. API keys remain in browser memory only.
          </p>
          <Link href="/dashboard" className="text-blue-400 hover:underline shrink-0">
            Launch Workspace
          </Link>
        </div>
      </footer>
    </div>
  );
}
