import { NextRequest, NextResponse } from "next/server";

const BACKEND_BASE_URL =
  process.env.WISSAI_API_BASE_URL ??
  process.env.NEXT_PUBLIC_WISSAI_API_BASE_URL ??
  "http://localhost:8080";

type RouteContext = {
  params: Promise<{
    path: string[];
  }>;
};

async function proxy(request: NextRequest, context: RouteContext): Promise<NextResponse> {
  const params = await context.params;
  const pathname = `/${params.path.join("/")}`;
  const target = new URL(pathname, BACKEND_BASE_URL);
  target.search = request.nextUrl.search;

  const body =
    request.method === "GET" || request.method === "HEAD" ? undefined : await request.text();

  try {
    const response = await fetch(target, {
      method: request.method,
      headers: {
        Accept: "application/json",
        ...(request.headers.get("content-type")
          ? { "Content-Type": request.headers.get("content-type") as string }
          : {}),
      },
      body,
      cache: "no-store",
    });

    const text = await response.text();
    return new NextResponse(text, {
      status: response.status,
      headers: {
        "Content-Type": response.headers.get("content-type") ?? "application/json",
        "Cache-Control": "no-store",
      },
    });
  } catch (error) {
    const message = error instanceof Error ? error.message : "Backend proxy request failed.";
    return NextResponse.json({ detail: message }, { status: 502 });
  }
}

export const GET = proxy;
export const POST = proxy;
