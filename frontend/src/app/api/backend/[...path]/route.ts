import { NextRequest } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const revalidate = 0;

const HOP_BY_HOP_HEADERS = new Set([
  "connection",
  "keep-alive",
  "proxy-authenticate",
  "proxy-authorization",
  "te",
  "trailer",
  "transfer-encoding",
  "upgrade",
  "host",
  "content-length",
  "content-encoding",
]);

const DEFAULT_MAX_BODY_BYTES = 1_000_000;

class ProxyRequestError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ProxyRequestError";
    this.status = status;
  }
}

type RouteParams = {
  path?: string[];
};

type RouteContext = {
  params: RouteParams | Promise<RouteParams>;
};

function requireEnv(name: string): string {
  const value = process.env[name]?.trim();

  if (!value) {
    throw new ProxyRequestError(`Missing required server environment variable: ${name}`, 500);
  }

  return value;
}

function optionalEnv(name: string): string | null {
  const value = process.env[name]?.trim();
  return value ? value : null;
}

function isLocalOrInternalBackendHost(hostname: string): boolean {
  return (
    hostname === "localhost" ||
    hostname === "127.0.0.1" ||
    hostname === "host.docker.internal" ||
    hostname === "wissai-api" ||
    hostname.endsWith(".svc.cluster.local")
  );
}

function normalizeBaseUrl(rawUrl: string): string {
  let parsed: URL;

  try {
    parsed = new URL(rawUrl);
  } catch {
    throw new ProxyRequestError("WISSAI_API_BASE_URL must be a valid absolute URL.", 500);
  }

  if (parsed.username || parsed.password) {
    throw new ProxyRequestError("WISSAI_API_BASE_URL must not contain credentials.", 500);
  }

  const hostname = parsed.hostname.toLowerCase();

  if (parsed.protocol !== "https:" && !isLocalOrInternalBackendHost(hostname)) {
    throw new ProxyRequestError(
      "WISSAI_API_BASE_URL must use HTTPS outside local development.",
      500,
    );
  }

  parsed.hash = "";
  return parsed.toString().replace(/\/+$/, "");
}

function parseMaxBodyBytes(): number {
  const raw = process.env.WISSAI_PROXY_MAX_BODY_BYTES?.trim();

  if (!raw) {
    return DEFAULT_MAX_BODY_BYTES;
  }

  const parsed = Number.parseInt(raw, 10);

  if (!Number.isFinite(parsed) || parsed < 1 || parsed > 5_000_000) {
    throw new ProxyRequestError("WISSAI_PROXY_MAX_BODY_BYTES must be between 1 and 5000000.", 500);
  }

  return parsed;
}

function safePathFromSegments(pathSegments: string[] | undefined): string {
  const segments = pathSegments ?? [];

  if (segments.length === 0) {
    throw new ProxyRequestError("Proxy path is empty.", 400);
  }

  return segments.map((segment) => encodeURIComponent(segment)).join("/");
}

function buildBackendUrl(request: NextRequest, pathSegments: string[] | undefined): string {
  const backendBaseUrl = normalizeBaseUrl(requireEnv("WISSAI_API_BASE_URL"));
  const safePath = safePathFromSegments(pathSegments);
  const incomingUrl = new URL(request.url);

  return `${backendBaseUrl}/${safePath}${incomingUrl.search}`;
}

function assertAllowedContentLength(request: NextRequest, maxBodyBytes: number): void {
  const contentLength = request.headers.get("content-length");

  if (!contentLength) {
    return;
  }

  const parsed = Number.parseInt(contentLength, 10);

  if (!Number.isFinite(parsed) || parsed < 0) {
    throw new ProxyRequestError("Invalid Content-Length header.", 400);
  }

  if (parsed > maxBodyBytes) {
    throw new ProxyRequestError("Request body exceeds proxy size limit.", 413);
  }
}

async function readBodyWithinLimit(request: NextRequest, maxBodyBytes: number): Promise<ArrayBuffer> {
  const body = await request.arrayBuffer();

  if (body.byteLength > maxBodyBytes) {
    throw new ProxyRequestError("Request body exceeds proxy size limit.", 413);
  }

  return body;
}

function buildForwardHeaders(request: NextRequest): Headers {
  const headers = new Headers();

  request.headers.forEach((value, key) => {
    const normalizedKey = key.toLowerCase();

    if (HOP_BY_HOP_HEADERS.has(normalizedKey)) {
      return;
    }

    if (
      normalizedKey === "x-wissai-proxy" ||
      normalizedKey === "x-wissai-proxy-token" ||
      normalizedKey === "x-wissai-proxy-version"
    ) {
      return;
    }

    headers.set(key, value);
  });

  headers.set("Accept", request.headers.get("accept") ?? "application/json");
  headers.set("X-WissAI-Proxy", "vercel-nextjs");
  headers.set("X-WissAI-Proxy-Version", "1");

  const proxyToken = optionalEnv("WISSAI_PROXY_TOKEN");

  if (proxyToken) {
    headers.set("X-WissAI-Proxy-Token", proxyToken);
  } else if (process.env.NODE_ENV === "production") {
    throw new ProxyRequestError("WISSAI_PROXY_TOKEN is required in production.", 500);
  }

  return headers;
}

function sanitizeResponseHeaders(upstreamHeaders: Headers): Headers {
  const headers = new Headers();

  upstreamHeaders.forEach((value, key) => {
    const normalizedKey = key.toLowerCase();

    if (HOP_BY_HOP_HEADERS.has(normalizedKey)) {
      return;
    }

    if (normalizedKey.startsWith("access-control-")) {
      return;
    }

    headers.set(key, value);
  });

  headers.set("X-WissAI-Proxied-By", "vercel-nextjs");
  headers.set("Cache-Control", "no-store");

  return headers;
}

function jsonError(message: string, status: number): Response {
  return Response.json(
    {
      error: {
        message,
        status,
      },
    },
    {
      status,
      headers: {
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
      },
    },
  );
}

async function proxyRequest(request: NextRequest, context: RouteContext): Promise<Response> {
  try {
    const params = await context.params;
    const maxBodyBytes = parseMaxBodyBytes();
    assertAllowedContentLength(request, maxBodyBytes);

    const backendUrl = buildBackendUrl(request, params.path);
    const method = request.method.toUpperCase();

    const init: RequestInit = {
      method,
      headers: buildForwardHeaders(request),
      cache: "no-store",
      redirect: "manual",
    };

    if (method !== "GET" && method !== "HEAD") {
      init.body = await readBodyWithinLimit(request, maxBodyBytes);
    }

    const upstreamResponse = await fetch(backendUrl, init);
    const responseHeaders = sanitizeResponseHeaders(upstreamResponse.headers);

    return new Response(upstreamResponse.body, {
      status: upstreamResponse.status,
      statusText: upstreamResponse.statusText,
      headers: responseHeaders,
    });
  } catch (error) {
    if (error instanceof ProxyRequestError) {
      return jsonError(error.message, error.status);
    }

    return jsonError("Backend proxy request failed.", 502);
  }
}

export async function GET(request: NextRequest, context: RouteContext): Promise<Response> {
  return proxyRequest(request, context);
}

export async function POST(request: NextRequest, context: RouteContext): Promise<Response> {
  return proxyRequest(request, context);
}

export async function PUT(request: NextRequest, context: RouteContext): Promise<Response> {
  return proxyRequest(request, context);
}

export async function PATCH(request: NextRequest, context: RouteContext): Promise<Response> {
  return proxyRequest(request, context);
}

export async function DELETE(request: NextRequest, context: RouteContext): Promise<Response> {
  return proxyRequest(request, context);
}

export async function OPTIONS(): Promise<Response> {
  return new Response(null, {
    status: 204,
    headers: {
      Allow: "GET,POST,PUT,PATCH,DELETE,OPTIONS",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
    },
  });
}
