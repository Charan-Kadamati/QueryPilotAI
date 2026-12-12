import { NextRequest } from "next/server";
import { forwardToBackend } from "@/lib/backend";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  return forwardToBackend("/api/examples", { method: "GET", request });
}
