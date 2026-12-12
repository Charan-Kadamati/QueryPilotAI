import { NextRequest, NextResponse } from "next/server";
import { forwardToBackend } from "@/lib/backend";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    return forwardToBackend("/api/summarize", {
      method: "POST",
      body,
      request,
    });
  } catch {
    return NextResponse.json(
      { detail: "Invalid JSON request body." },
      { status: 400 }
    );
  }
}
