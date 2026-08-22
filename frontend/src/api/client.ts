const DEFAULT_BASE = "http://127.0.0.1:8000";

export function apiBaseUrl() {
  return (import.meta.env.VITE_API_BASE_URL || localStorage.getItem("eab_api_base") || DEFAULT_BASE).replace(/\/+$/, "");
}

export function setApiBaseUrl(value: string) {
  localStorage.setItem("eab_api_base", value.replace(/\/+$/, ""));
}

export function getToken() {
  return localStorage.getItem("eab_access_token");
}

export function setToken(token: string) {
  localStorage.setItem("eab_access_token", token);
}

export function clearToken() {
  localStorage.removeItem("eab_access_token");
}

export async function request<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const token = getToken();
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token) headers.set("Authorization", `Bearer ${token}`);

  const response = await fetch(`${apiBaseUrl()}${path.startsWith("/") ? path : `/${path}`}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      if (typeof body?.detail === "string") message = body.detail;
      else if (Array.isArray(body?.detail)) message = body.detail.map((x: any) => x.msg).join(", ");
    } catch {}
    const error = new Error(message) as Error & { status?: number };
    error.status = response.status;
    throw error;
  }

  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}
