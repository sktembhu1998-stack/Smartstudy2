const rawBase = import.meta.env.VITE_API_BASE_URL;
const API_BASE = rawBase !== undefined ? rawBase : "http://localhost:5000";

let cachedCsrfToken: string | null = null;

async function ensureCsrfToken(): Promise<string> {
  if (cachedCsrfToken) return cachedCsrfToken;
  const res = await fetch(`${API_BASE}/api/auth/csrf-token`, { credentials: "include" });
  const data = await res.json();
  cachedCsrfToken = data.csrf_token;
  return data.csrf_token;
}

export function clearCsrfCache() {
  cachedCsrfToken = null;
}

export async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const method = (options.method || "GET").toUpperCase();
  const headers: Record<string, string> = { ...(options.headers as Record<string, string>) };

  if (!(options.body instanceof FormData) && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }

  if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
    headers["X-CSRFToken"] = await ensureCsrfToken();
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    method,
    headers,
    credentials: "include",
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (res.status === 400 && String(data?.message || data?.error || "").includes("CSRF")) {
      clearCsrfCache();
    }
    throw new Error(data.error || data.message || `Request failed (${res.status})`);
  }
  return data as T;
}

export function getFileUrl(relativePath: string): string {
  return `${API_BASE}${relativePath}`;
}
