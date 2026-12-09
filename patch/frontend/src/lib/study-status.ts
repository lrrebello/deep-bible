// Textos dos estados editoriais, espelhando exatamente os valores do backend (shared_studies.status).
export const STUDY_STATUS: Record<string, { label: string; tone: "ok" | "wait" | "alert" | "muted" }> = {
  draft: { label: "Rascunho privado", tone: "muted" },
  generating: { label: "Gerando estudo", tone: "wait" },
  in_review: { label: "Aguardando revisão", tone: "wait" },
  changes_requested: { label: "Devolvido para correção", tone: "alert" },
  published: { label: "Publicado", tone: "ok" },
  archived: { label: "Arquivado", tone: "muted" },
};
export function statusInfo(status?: string) {
  return STUDY_STATUS[status ?? ""] ?? { label: status ?? "—", tone: "muted" as const };
}
