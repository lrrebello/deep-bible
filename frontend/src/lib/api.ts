export function getApiBaseUrl(): string {
  const configuredUrl = process.env.NEXT_PUBLIC_API_URL?.trim().replace(/\/$/, "");
  // Produção atrás do Caddy: NEXT_PUBLIC_API_URL=/api (mesma origem).
  if (configuredUrl?.startsWith("/")) return configuredUrl;
  if (typeof window === "undefined") return configuredUrl || "http://localhost:8001";

  if (configuredUrl) {
    try {
      const configuredHost = new URL(configuredUrl).hostname;
      if (configuredHost !== "localhost" && configuredHost !== "127.0.0.1") {
        return configuredUrl;
      }
    } catch {
      // Usa o host atual do navegador quando a variável estiver inválida.
    }
  }
  return `${window.location.protocol}//${window.location.hostname}:8001`;
}

/**
 * Monta a URL final de um caminho da API (ex.: "/api/v1/...", incluindo
 * public_url de imagens/mapas) sobre a base configurada, sem duplicar o
 * prefixo: com base "/api", "/api/v1/..." continua "/api/v1/..." (o Caddy
 * faz proxy preservando o caminho); com base absoluta local, vira
 * "http://host:8001/api/v1/...".
 */
export function resolveApiUrl(path: string): string {
  if (/^https?:\/\//i.test(path)) return path;
  const base = getApiBaseUrl();
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  if (base && (normalizedPath === base || normalizedPath.startsWith(`${base}/`))) {
    return normalizedPath;
  }
  return `${base}${normalizedPath}`;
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
  const response = await fetch(resolveApiUrl(path), { ...init, headers });
  // Sessão expirada numa área que exige login: volta ao login guardando o
  // destino, em vez de mostrar erro cru ou sumir com o menu em silêncio.
  if (response.status === 401 && token && typeof window !== "undefined") {
    const here = window.location.pathname + window.location.search;
    if (here.startsWith("/admin") || here.startsWith("/novo-estudo")) {
      clearSession();
      window.location.replace(`/login?voltar=${encodeURIComponent(here)}&motivo=expirada`);
    }
  }
  return response;
}

export type KidsStoryReadiness = {
  study_id: number;
  audience_age_group: string;
  can_export: boolean;
  cover_missing: boolean;
  missing_scenes: { scene_index: number; title: string }[];
  stages: number;
  filename: string;
};

/** Prontidão da história Kids: quais cenas estão sem imagem aprovada. */
export async function kidsStoryReadiness(studyId: string | number, working = false): Promise<KidsStoryReadiness> {
  const response = await apiFetch(
    `/api/v1/library/studies/${studyId}/kids-story${working ? "?working=true" : ""}`);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || "Não foi possível conferir a história Kids deste estudo.");
  return data as KidsStoryReadiness;
}

/** Aviso humano do que sai sem imagem; vazio quando está tudo aprovado. */
export function kidsStoryMissingWarning(readiness: KidsStoryReadiness): string {
  const parts: string[] = [];
  if (readiness.cover_missing) parts.push("a capa está sem imagem central aprovada");
  if (readiness.missing_scenes.length) {
    parts.push(`sem imagem aprovada: ${readiness.missing_scenes.map((scene) => scene.title).join(", ")}`);
  }
  if (!parts.length) return "";
  return `Atenção: ${parts.join("; ")}. Essas páginas saem só com texto. Exportar mesmo assim?`;
}

/** Baixa um arquivo da API (com sessão) e devolve o nome salvo. */
export async function downloadApiFile(path: string, fallbackName: string): Promise<string> {
  const response = await apiFetch(path);
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw new Error(data.detail || "Não foi possível baixar o arquivo.");
  }
  const disposition = response.headers.get("Content-Disposition") || "";
  const filename = disposition.match(/filename="?([^";]+)"?/)?.[1] || fallbackName;
  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  return filename;
}
