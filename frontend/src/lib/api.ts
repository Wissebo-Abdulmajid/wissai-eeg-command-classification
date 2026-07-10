import type {
  HealthResponse,
  MetadataResponse,
  ReadinessResponse,
  ReplayRequest,
  ReplayResponse,
  TeachingLessonsResponse,
} from "@/lib/types";

const FRONTEND_API_BASE =
  process.env.NEXT_PUBLIC_WISSAI_FRONTEND_API_BASE_URL ?? "/api/backend";

type RequestOptions = {
  method?: "GET" | "POST";
  body?: unknown;
};

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const response = await fetch(`${FRONTEND_API_BASE}${path}`, {
    method: options.method ?? "GET",
    headers:
      options.body === undefined
        ? undefined
        : {
            "Content-Type": "application/json",
          },
    body: options.body === undefined ? undefined : JSON.stringify(options.body),
    cache: "no-store",
  });

  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    try {
      const payload = (await response.json()) as { detail?: string };
      detail = payload.detail ?? detail;
    } catch {
      // Preserve the status text when the backend does not return JSON.
    }
    throw new ApiError(detail, response.status);
  }

  return (await response.json()) as T;
}

export function getHealth(): Promise<HealthResponse> {
  return request<HealthResponse>("/health");
}

export function getReadiness(): Promise<ReadinessResponse> {
  return request<ReadinessResponse>("/ready");
}

export function getMetadata(): Promise<MetadataResponse> {
  return request<MetadataResponse>("/api/v1/metadata");
}

export function getTeachingLessons(): Promise<TeachingLessonsResponse> {
  return request<TeachingLessonsResponse>("/api/v1/teaching/lessons");
}

export function runReplay(payload: ReplayRequest): Promise<ReplayResponse> {
  return request<ReplayResponse>("/api/v1/replay", {
    method: "POST",
    body: payload,
  });
}
