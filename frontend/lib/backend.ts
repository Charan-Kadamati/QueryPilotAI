import { NextRequest, NextResponse } from "next/server";

const APPROVED_BACKEND_PATHS = new Set<string>([
  "/ready",
  "/api/schema",
  "/api/examples",
  "/api/usage",
  "/api/local-models",
  "/api/generate",
  "/api/validate",
  "/api/execute",
  "/api/explain",
  "/api/summarize",
]);

const REQUEST_TIMEOUT_MS = 95_000;

export async function forwardToBackend(
  path: string,
  options: {
    method: "GET" | "POST";
    queryString?: string;
    body?: unknown;
    request?: NextRequest;
  }
): Promise<NextResponse> {
  if (!APPROVED_BACKEND_PATHS.has(path)) {
    return NextResponse.json(
      { detail: "Requested backend endpoint is not allowed." },
      { status: 403 }
    );
  }

  const rawBackendUrl = (process.env.BACKEND_URL || "").trim();
  const internalKey = (process.env.INTERNAL_API_KEY || "").trim();

  if (!rawBackendUrl) {
    return NextResponse.json(
      {
        detail:
          "BACKEND_URL is not configured. Ensure the 'backend' service binding is declared in vercel.json (or set BACKEND_URL in .env.local for standalone dev).",
      },
      { status: 503 }
    );
  }

  const headers: Record<string, string> = {
    Accept: "application/json",
  };
  if (internalKey) {
    headers["X-Internal-API-Key"] = internalKey;
  }
  if (options.method === "POST") {
    headers["Content-Type"] = "application/json";
  }

  const vercelClientIp = options.request?.headers.get("x-vercel-forwarded-for");
  if (vercelClientIp) {
    headers["x-vercel-forwarded-for"] = vercelClientIp;
  }

  const normalizedBase = rawBackendUrl.endsWith("/")
    ? rawBackendUrl
    : `${rawBackendUrl}/`;
  const targetUrl = new URL(path.replace(/^\/+/, ""), normalizedBase);
  if (options.queryString) {
    targetUrl.search = options.queryString;
  }

  try {
    const response = await fetch(targetUrl, {
      method: options.method,
      headers,
      body:
        options.method === "POST"
          ? JSON.stringify(options.body ?? {})
          : undefined,
      cache: "no-store",
      signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS),
    });

    const contentType = response.headers.get("content-type") || "";
    const data = contentType.includes("application/json")
      ? await response.json()
      : { detail: await response.text() };

    const nextHeaders = new Headers();
    const retryAfter = response.headers.get("retry-after");
    if (retryAfter) {
      nextHeaders.set("Retry-After", retryAfter);
    }

    return NextResponse.json(data, {
      status: response.status,
      headers: nextHeaders,
    });
  } catch (error) {
    const isTimeout =
      error instanceof Error &&
      (error.name === "TimeoutError" || error.name === "AbortError");
    return NextResponse.json(
      {
        detail: isTimeout
          ? "Backend request timed out. Please try again."
          : "Unable to reach the QueryPilot AI backend service.",
      },
      { status: isTimeout ? 504 : 502 }
    );
  }
}
