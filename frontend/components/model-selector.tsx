"use client";

import { useState } from "react";
import {
  Cpu,
  Eye,
  EyeOff,
  KeyRound,
  RefreshCw,
  Settings2,
  Sparkles,
} from "lucide-react";
import type { LLMProvider } from "@/types/querypilot";
import { Badge, Button } from "@/components/ui/primitives";

export interface ModelConfig {
  provider: LLMProvider;
  model: string;
  apiKey: string;
  localBaseUrl: string;
}

export const PROVIDER_DEFAULTS: Record<
  LLMProvider,
  {
    label: string;
    defaultModel: string;
    suggestions: string[];
    placeholderKey: string;
    helper: string;
  }
> = {
  gemini: {
    label: "Gemini",
    defaultModel: "gemini-2.5-flash",
    suggestions: ["gemini-2.5-flash", "gemini-2.5-flash-lite"],
    placeholderKey: "Optional (leave blank to use server free-tier key)",
    helper:
      "Uses server free-tier Gemini key if blank, or enter your own Google AI Studio key.",
  },
  anthropic: {
    label: "Claude",
    defaultModel: "claude-3-5-haiku-latest",
    suggestions: ["claude-3-5-haiku-latest", "claude-sonnet-4-20250514"],
    placeholderKey: "sk-ant-...",
    helper: "Enter your Anthropic API key (kept in browser memory only).",
  },
  openai: {
    label: "ChatGPT",
    defaultModel: "gpt-4o-mini",
    suggestions: ["gpt-4o-mini", "gpt-4.1-mini"],
    placeholderKey: "sk-...",
    helper: "Enter your OpenAI API key (kept in browser memory only).",
  },
  local: {
    label: "Local Model",
    defaultModel: "qwen2.5-coder:7b",
    suggestions: ["qwen2.5-coder:7b", "llama3.2", "mistral"],
    placeholderKey: "",
    helper:
      "Connects to local Ollama or LM Studio when running QueryPilot AI locally. No API key needed.",
  },
};

export function ModelSelector({
  config,
  onChange,
}: {
  config: ModelConfig;
  onChange: (next: ModelConfig) => void;
}) {
  const [expanded, setExpanded] = useState(false);
  const [showKey, setShowKey] = useState(false);
  const [checkingLocal, setCheckingLocal] = useState(false);
  const [localStatus, setLocalStatus] = useState<{
    available: boolean;
    message: string;
    models: string[];
  } | null>(null);

  const meta = PROVIDER_DEFAULTS[config.provider];

  const handleSelectProvider = (provider: LLMProvider) => {
    const nextMeta = PROVIDER_DEFAULTS[provider];
    setLocalStatus(null);
    onChange({
      ...config,
      provider,
      model: nextMeta.defaultModel,
      apiKey: provider === config.provider ? config.apiKey : "",
    });
  };

  const handleDetectLocal = async () => {
    setCheckingLocal(true);
    try {
      const qs = config.localBaseUrl.trim()
        ? `?base_url=${encodeURIComponent(config.localBaseUrl.trim())}`
        : "";
      const res = await fetch(`/api/local-models${qs}`);
      const data = await res.json();
      if (!res.ok) {
        setLocalStatus({
          available: false,
          message: data.detail || "Unable to check local LLM server.",
          models: [],
        });
        return;
      }
      setLocalStatus({
        available: Boolean(data.available),
        message: data.message || "",
        models: Array.isArray(data.models) ? data.models : [],
      });
      if (data.available && data.endpoint) {
        const nextModel =
          Array.isArray(data.models) && data.models.length > 0
            ? data.models[0]
            : config.model;
        onChange({
          ...config,
          localBaseUrl: data.endpoint,
          model: nextModel,
        });
      }
    } catch {
      setLocalStatus({
        available: false,
        message: "Failed to contact backend for local model discovery.",
        models: [],
      });
    } finally {
      setCheckingLocal(false);
    }
  };

  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--surface-muted)]/50 px-3 py-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <span className="inline-flex items-center gap-1.5 font-medium text-[var(--text)]">
            {config.provider === "local" ? (
              <Cpu className="h-3.5 w-3.5 text-emerald-400" />
            ) : (
              <Sparkles className="h-3.5 w-3.5 text-purple-400" />
            )}
            {meta.label}
          </span>
          <span className="font-mono text-[11px] text-[var(--text-muted)]">
            {config.model || meta.defaultModel}
          </span>
          {config.provider === "local" ? (
            <Badge variant="green">Local</Badge>
          ) : config.apiKey.trim() ? (
            <Badge variant="blue">
              <KeyRound className="h-3 w-3" />
              Custom Key
            </Badge>
          ) : config.provider === "gemini" ? (
            <Badge variant="purple">Server Free Tier</Badge>
          ) : (
            <Badge variant="amber">API Key Needed</Badge>
          )}
        </div>

        <Button
          type="button"
          variant="ghost"
          size="sm"
          onClick={() => setExpanded((v) => !v)}
        >
          <Settings2 className="h-3.5 w-3.5" />
          {expanded ? "Hide" : "Model & Key"}
        </Button>
      </div>

      {expanded ? (
        <div className="mt-3 space-y-3 border-t border-[var(--border)] pt-3">
          {/* Provider Pills */}
          <div className="flex flex-wrap gap-1.5">
            {(["gemini", "anthropic", "openai", "local"] as const).map(
              (prov) => (
                <button
                  key={prov}
                  type="button"
                  onClick={() => handleSelectProvider(prov)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-medium transition-colors cursor-pointer ${
                    config.provider === prov
                      ? "bg-blue-600 text-white"
                      : "border border-[var(--border)] bg-[var(--surface)] text-[var(--text-muted)] hover:text-[var(--text)]"
                  }`}
                >
                  {PROVIDER_DEFAULTS[prov].label}
                </button>
              )
            )}
          </div>

          <p className="text-[11px] text-[var(--text-muted)]">{meta.helper}</p>

          <div className="grid gap-2.5 sm:grid-cols-2">
            {/* Model Name */}
            <div className="space-y-1">
              <label className="block text-[11px] font-medium text-[var(--text-muted)]">
                Model Name
              </label>
              <input
                type="text"
                value={config.model}
                onChange={(e) => onChange({ ...config, model: e.target.value })}
                placeholder={meta.defaultModel}
                className="w-full rounded-lg border border-[var(--border)] bg-[var(--surface)] px-2.5 py-1.5 font-mono text-xs text-[var(--text)] focus:border-blue-500 focus:outline-none"
              />
              <div className="flex flex-wrap gap-1">
                {(localStatus?.models.length
                  ? localStatus.models
                  : meta.suggestions
                ).map((sug) => (
                  <button
                    key={sug}
                    type="button"
                    onClick={() => onChange({ ...config, model: sug })}
                    className="rounded bg-[var(--surface)] px-1.5 py-0.5 font-mono text-[10px] text-[var(--text-muted)] border border-[var(--border)] hover:text-[var(--text)] cursor-pointer"
                  >
                    {sug}
                  </button>
                ))}
              </div>
            </div>

            {/* API Key or Local Endpoint */}
            {config.provider === "local" ? (
              <div className="space-y-1.5">
                <label className="block text-[11px] font-medium text-[var(--text-muted)]">
                  Local Endpoint (Ollama / LM Studio)
                </label>
                <div className="flex gap-1.5">
                  <input
                    type="text"
                    value={config.localBaseUrl}
                    onChange={(e) =>
                      onChange({ ...config, localBaseUrl: e.target.value })
                    }
                    placeholder="http://127.0.0.1:11434/v1"
                    className="flex-1 rounded-lg border border-[var(--border)] bg-[var(--surface)] px-2.5 py-1.5 font-mono text-xs text-[var(--text)] focus:border-blue-500 focus:outline-none"
                  />
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={() => void handleDetectLocal()}
                    disabled={checkingLocal}
                  >
                    <RefreshCw
                      className={`h-3 w-3 ${checkingLocal ? "animate-spin" : ""}`}
                    />
                    Detect
                  </Button>
                </div>
                {localStatus ? (
                  <p
                    className={`text-[11px] ${
                      localStatus.available ? "text-emerald-400" : "text-amber-300"
                    }`}
                  >
                    {localStatus.message}
                  </p>
                ) : (
                  <p className="text-[10px] text-[var(--text-muted)]">
                    Requires Ollama (<code className="font-mono">ollama serve</code>) or LM Studio running locally.
                  </p>
                )}
              </div>
            ) : (
              <div className="space-y-1">
                <label className="block text-[11px] font-medium text-[var(--text-muted)]">
                  {meta.label} API Key
                </label>
                <div className="relative">
                  <input
                    type={showKey ? "text" : "password"}
                    value={config.apiKey}
                    onChange={(e) =>
                      onChange({ ...config, apiKey: e.target.value })
                    }
                    placeholder={meta.placeholderKey}
                    autoComplete="off"
                    className="w-full rounded-lg border border-[var(--border)] bg-[var(--surface)] pl-2.5 pr-8 py-1.5 font-mono text-xs text-[var(--text)] focus:border-blue-500 focus:outline-none"
                  />
                  <button
                    type="button"
                    onClick={() => setShowKey((s) => !s)}
                    aria-label={showKey ? "Hide API key" : "Show API key"}
                    className="absolute right-2 top-1/2 -translate-y-1/2 text-[var(--text-muted)] hover:text-[var(--text)] cursor-pointer"
                  >
                    {showKey ? (
                      <EyeOff className="h-3.5 w-3.5" />
                    ) : (
                      <Eye className="h-3.5 w-3.5" />
                    )}
                  </button>
                </div>
                <p className="text-[10px] text-[var(--text-muted)]">
                  Sent only for this session&apos;s requests; never stored or logged on the server.
                </p>
              </div>
            )}
          </div>
        </div>
      ) : null}
    </div>
  );
}
