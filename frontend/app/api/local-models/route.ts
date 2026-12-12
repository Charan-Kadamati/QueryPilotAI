import { NextRequest } from "next/server";
import { forwardToBackend } from "@/lib/backend";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  const baseUrl = request.nextUrl.searchParams.get("base_url");
  const queryString = baseUrl
    ? new URLSearchParams({ base_url: baseUrl }).toString()
    : undefined;
  return forwardToBackend("/api/local-models", {
    method: "GET",
    queryString,
    request,
  });
}
