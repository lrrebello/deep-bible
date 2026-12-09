// Guarda no navegador apenas a referência do último estudo aberto (nunca o conteúdo).
const KEY = "bep_last_study";
export type LastStudy = { id: number; title: string; passage: string; at: string };

export function saveLastStudy(entry: { id: number | string; title: string; passage?: string }) {
  if (typeof window === "undefined") return;
  const id = Number(entry.id);
  if (!Number.isInteger(id)) return;
  const value: LastStudy = { id, title: entry.title, passage: entry.passage ?? "", at: new Date().toISOString() };
  try { window.localStorage.setItem(KEY, JSON.stringify(value)); } catch { /* armazenamento indisponível */ }
}

export function readLastStudy(): LastStudy | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.localStorage.getItem(KEY);
    if (!raw) return null;
    const data = JSON.parse(raw);
    return Number.isInteger(data?.id) && typeof data?.title === "string" ? (data as LastStudy) : null;
  } catch { return null; }
}
