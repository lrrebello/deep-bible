/**
 * Motivo pelo qual um mapa importado por JSON ainda não pode ser aprovado.
 * Proposta sem nenhum ponto resolvido (lugar fora do catálogo editorial e
 * sem coordenada consensual) não vira mapa do leitor: aprovar seria publicar
 * um mapa vazio. A tela mostra este motivo em vez de um botão morto.
 */
export function mapApprovalBlockReason(mapPlan: any): string | null {
  if (!mapPlan?.imported_proposal) return null;
  if (Array.isArray(mapPlan.verified_locations) && mapPlan.verified_locations.length > 0) return null;
  const places = (mapPlan.unresolved_places?.length ? mapPlan.unresolved_places : mapPlan.context_places || [])
    .map((place: any) => place?.name)
    .filter(Boolean);
  const names = places.length ? ` (${places.join(", ")})` : "";
  return `Este mapa ainda não pode ser aprovado: nenhum lugar da proposta${names} tem ponto no catálogo editorial, e não inventamos coordenada para lugar disputado. Gere uma nova proposta de mapa a partir destes lugares ou rejeite esta proposta.`;
}
