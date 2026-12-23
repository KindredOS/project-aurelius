import { useState } from 'react';

export const MODE: string = import.meta.env.VITE_MODE || 'LOCAL';

export const API_BASE: string =
  import.meta.env.VITE_API_URL ||
  (MODE === 'LOCAL'
    ? 'http://localhost:8000/api'
    : 'https://eduos-worker.shepherdn.workers.dev/api');

let apiUrl = API_BASE;

export const setApiUrl = (newUrl: string): void => {
  apiUrl = newUrl;
};

export const getApiUrl = (): string => apiUrl;

export const useApiUrl = (): [string, (newUrl: string) => void] => {
  const [currentApiUrl, setCurrentApiUrl] = useState<string>(apiUrl);
  const updateApiUrl = (newUrl: string): void => {
    setApiUrl(newUrl);
    setCurrentApiUrl(newUrl);
  };
  return [currentApiUrl, updateApiUrl];
};

export class ApiError extends Error {
  status: number;
  payload: unknown;

  constructor(message: string, status: number, payload?: unknown) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.payload = payload;
  }
}

export interface ApiFetchOptions extends Omit<RequestInit, 'body'> {
  body?: unknown;
  responseType?: 'json' | 'text';
  timeoutMs?: number;
}

function getAuthToken(): string | null {
  try {
    return localStorage.getItem('authToken');
  } catch {
    return null;
  }
}

function resolveUrl(pathOrUrl: string): string {
  if (/^https?:\/\//i.test(pathOrUrl)) {
    return pathOrUrl;
  }
  const base = getApiUrl().replace(/\/+$/, '');
  const path = pathOrUrl.startsWith('/') ? pathOrUrl : `/${pathOrUrl}`;
  return `${base}${path}`;
}

export async function apiFetch<T = unknown>(
  pathOrUrl: string,
  options: ApiFetchOptions = {},
): Promise<T> {
  const {
    body,
    headers: rawHeaders,
    responseType = 'json',
    timeoutMs,
    signal: externalSignal,
    ...rest
  } = options;

  const headers = new Headers(rawHeaders);
  const token = getAuthToken();
  if (token && !headers.has('Authorization')) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  let encodedBody: BodyInit | undefined;
  if (body !== undefined) {
    if (
      body instanceof FormData ||
      body instanceof Blob ||
      body instanceof URLSearchParams ||
      typeof body === 'string'
    ) {
      encodedBody = body;
    } else {
      if (!headers.has('Content-Type')) {
        headers.set('Content-Type', 'application/json');
      }
      encodedBody = JSON.stringify(body);
    }
  }

  let timeoutId: ReturnType<typeof setTimeout> | undefined;
  const controller = timeoutMs && !externalSignal ? new AbortController() : undefined;
  if (controller && timeoutMs) {
    timeoutId = setTimeout(() => controller.abort(), timeoutMs);
  }

  try {
    const response = await fetch(resolveUrl(pathOrUrl), {
      ...rest,
      headers,
      body: encodedBody,
      signal: externalSignal ?? controller?.signal,
    });

    if (!response.ok) {
      const text = await response.text().catch(() => '');
      let parsed: unknown = text;
      try {
        parsed = text ? JSON.parse(text) : text;
      } catch {
        // leave as plain text
      }
      const message =
        parsed && typeof parsed === 'object' && 'detail' in parsed
          ? String((parsed as { detail: unknown }).detail)
          : text || response.statusText || `HTTP ${response.status}`;
      throw new ApiError(message, response.status, parsed);
    }

    if (responseType === 'text') {
      return (await response.text()) as T;
    }
    return (await response.json()) as T;
  } finally {
    if (timeoutId !== undefined) {
      clearTimeout(timeoutId);
    }
  }
}
