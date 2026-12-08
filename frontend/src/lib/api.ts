export function getApiBaseUrl(): string {
  const configuredUrl = process.env.NEXT_PUBLIC_API_URL?.trim();
  if (typeof window === "undefined") return configuredUrl || "http://localhost:8001";

  if (configuredUrl) {
    try {
      const configuredHost = new URL(configuredUrl).hostname;
      if (configuredHost !== "localhost" && configuredHost !== "127.0.0.1") {
        return configuredUrl.replace(/\/$/, "");
      }
    } catch {
      // Usa o host atual do navegador quando a variável estiver inválida.
    }
  }
  return `${window.location.protocol}//${window.location.hostname}:8001`;
}

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem("bep_access_token");
}

export function saveSession(token: string, user: unknown): void {
  window.localStorage.setItem("bep_access_token", token);
  window.localStorage.setItem("bep_user", JSON.stringify(user));
}

export function clearSession(): void {
  window.localStorage.removeItem("bep_access_token");
  window.localStorage.removeItem("bep_user");
}

export async function apiFetch(path: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers);
  const token = getAccessToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (init.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  return fetch(`${getApiBaseUrl()}${path}`, { ...init, headers });
}
