// Texto do pôster: frase inteira ou nada de reticências de continuação.
// O limite é alvo de seleção de frases; se a primeira frase passa dele,
// ela entra inteira e o quadro cresce — cortar no meio com "…" foi o
// defeito visto em Gênesis 12 adulto (2026-12-27).
export function fitPosterText(value: string, limit: number): string {
  const text = value.replace(/\s+/g, " ").trim().replace(/(?:…|\.\.\.)\s*$/, "").trim();
  if (text.length <= limit) return text;
  const sentences = text.match(/[^.!?…]+[.!?…]+["”)]?\s*/g) ?? [];
  let summary = "";
  for (const sentence of sentences) {
    if ((summary + sentence).trim().length > limit) break;
    summary += sentence;
  }
  if (summary.trim()) return summary.trim();
  // Sem frase completa dentro do alvo: primeira frase inteira (ou o texto
  // inteiro sem pontuação final), nunca fragmento com reticências.
  return (sentences[0] ?? text).trim();
}
