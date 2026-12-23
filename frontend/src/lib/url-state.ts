/**
 * Estado de tela na URL (aba do estudo, época do atlas, fila editorial):
 * voltar/avançar do navegador preserva o contexto em vez de resetar a
 * tela. Escrita via history API direta (sem recarregar nem remontar a
 * página); quem escuta é o `popstate` de cada tela.
 */

export function readUrlParam(name: string): string | null {
  if (typeof window === "undefined") return null;
  return new URLSearchParams(window.location.search).get(name);
}

/**
 * Atualiza parâmetros da URL atual preservando os demais. Valor null ou
 * vazio remove o parâmetro. `push` cria entrada no histórico (voltar
 * desfaz); `replace` só corrige a URL (digitação em busca, por exemplo).
 */
export function writeUrlParams(
  updates: Record<string, string | null>,
  mode: "push" | "replace" = "replace",
): void {
  if (typeof window === "undefined") return;
  const url = new URL(window.location.href);
  for (const [name, value] of Object.entries(updates)) {
    if (value === null || value === "") url.searchParams.delete(name);
    else url.searchParams.set(name, value);
  }
  const next = `${url.pathname}${url.search}${url.hash}`;
  const current = `${window.location.pathname}${window.location.search}${window.location.hash}`;
  if (next === current) return;
  if (mode === "push") window.history.pushState(null, "", next);
  else window.history.replaceState(null, "", next);
}
