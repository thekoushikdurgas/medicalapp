import type { ApiHealth, ApiReady, GraphQLResponse } from "../../../packages/contracts/src/index";

const DEFAULT_API_BASE = "http://localhost:8000";

export function getApiBaseUrl(): string {
  return (process.env.NEXT_PUBLIC_API_URL || DEFAULT_API_BASE).replace(/\/+$/, "");
}

export class ApiClientError extends Error {
  readonly code: string;
  readonly status: number;
  readonly correlationId?: string;

  constructor(message: string, options: { code?: string; status?: number; correlationId?: string } = {}) {
    super(message);
    this.name = "ApiClientError";
    this.code = options.code ?? "API_ERROR";
    this.status = options.status ?? 500;
    this.correlationId = options.correlationId;
  }
}

export async function fetchHealth(signal?: AbortSignal): Promise<ApiHealth> {
  const res = await fetch(`${getApiBaseUrl()}/health`, { cache: "no-store", signal });
  if (!res.ok) {
    throw new ApiClientError(`Health check failed (${res.status})`, { status: res.status });
  }
  return (await res.json()) as ApiHealth;
}

export async function fetchReady(signal?: AbortSignal): Promise<ApiReady> {
  const res = await fetch(`${getApiBaseUrl()}/ready`, { cache: "no-store", signal });
  const body = (await res.json()) as ApiReady;
  if (!res.ok) {
    throw new ApiClientError(`Readiness check failed (${res.status})`, { status: res.status });
  }
  return body;
}

export async function graphqlRequest<TData = unknown, TVariables extends Record<string, unknown> = Record<string, unknown>>(
  query: string,
  variables?: TVariables,
  options: {
    operationName?: string;
    token?: string | null;
    signal?: AbortSignal;
  } = {}
): Promise<TData> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (options.token) {
    headers.Authorization = `Bearer ${options.token}`;
  }

  const res = await fetch(`${getApiBaseUrl()}/graphql`, {
    method: "POST",
    headers,
    cache: "no-store",
    signal: options.signal,
    body: JSON.stringify({
      query,
      variables: variables ?? {},
      ...(options.operationName ? { operationName: options.operationName } : {}),
    }),
  });

  const correlationId = res.headers.get("x-correlation-id") ?? undefined;
  const payload = (await res.json()) as GraphQLResponse<TData>;

  if (!res.ok || (payload.errors && payload.errors.length > 0)) {
    const first = payload.errors?.[0];
    throw new ApiClientError(first?.message ?? `GraphQL request failed (${res.status})`, {
      code: first?.extensions?.code ?? "GRAPHQL_ERROR",
      status: res.status,
      correlationId: first?.extensions?.correlationId ?? correlationId,
    });
  }

  if (payload.data === undefined || payload.data === null) {
    throw new ApiClientError("GraphQL response returned no data.", {
      code: "EMPTY_DATA",
      status: res.status,
      correlationId,
    });
  }

  return payload.data;
}

export function getFileDownloadUrl(fileId: string): string {
  return `${getApiBaseUrl()}/v1/files/${encodeURIComponent(fileId)}/content`;
}
