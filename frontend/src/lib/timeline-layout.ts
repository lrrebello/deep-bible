/**
 * Empacotamento de rótulos da linha do tempo.
 *
 * A linha do tempo geral já empacotava as barras (governantes, profetas…)
 * em fileiras, mas os acontecimentos — na gráfica do estudo e na resumida —
 * alternavam posição fixa (índice % 3, acima/abaixo) sem medir a largura do
 * rótulo: eventos próximos no tempo caíam na mesma fileira e os textos se
 * sobrepunham. Estas funções medem a largura estimada do rótulo e atribuem
 * a primeira fileira livre, como nas barras.
 */

export type PackableItem = {
  /** Posição inicial em % da largura da faixa. */
  left: number;
  /** Largura ocupada pelo rótulo/barra em % da largura da faixa. */
  width: number;
};

/** Largura estimada de um rótulo de uma linha, em % da faixa. */
export function labelWidthPercent(
  text: string,
  trackPx: number,
  charPx: number,
  paddingPx = 14,
  maxPx?: number,
): number {
  const estimated = text.length * charPx + paddingPx;
  const px = maxPx ? Math.min(estimated, maxPx) : estimated;
  return (px / Math.max(1, trackPx)) * 100;
}

/**
 * Atribui fileiras (0, 1, 2…) sem sobreposição horizontal.
 * Devolve a fileira de cada item na ordem original e o total de fileiras.
 */
export function packRows<T extends PackableItem>(
  items: T[],
  gapPercent = 0.6,
): { rows: number[]; rowCount: number } {
  const order = items
    .map((item, index) => ({ item, index }))
    .sort((a, b) => a.item.left - b.item.left);
  const rowEnds: number[] = [];
  const rows = new Array<number>(items.length).fill(0);
  for (const { item, index } of order) {
    let row = rowEnds.findIndex((end) => end <= item.left);
    if (row < 0) row = rowEnds.length;
    rowEnds[row] = item.left + item.width + gapPercent;
    rows[index] = row;
  }
  return { rows, rowCount: Math.max(1, rowEnds.length) };
}

export type AlternatingPlacement = { side: "above" | "below"; level: number };

/**
 * Para a visão resumida (cartões acima/abaixo da linha): cada cartão vai
 * para o primeiro nível livre, preferindo alternar o lado para manter o
 * visual conhecido quando não há colisão. Níveis extras empilham para
 * fora da linha em vez de sobrepor o vizinho.
 */
export function packAlternating<T extends PackableItem>(
  items: T[],
  gapPercent = 0.8,
): { placements: AlternatingPlacement[]; aboveLevels: number; belowLevels: number } {
  const order = items
    .map((item, index) => ({ item, index }))
    .sort((a, b) => a.item.left - b.item.left);
  const ends: Record<"above" | "below", number[]> = { above: [], below: [] };
  const placements = new Array<AlternatingPlacement>(items.length);
  order.forEach(({ item, index }, position) => {
    const preferred: "above" | "below" = position % 2 ? "below" : "above";
    const other: "above" | "below" = preferred === "above" ? "below" : "above";
    let placed: AlternatingPlacement | null = null;
    // Lado preferido primeiro (níveis existentes, depois abrir o lado se
    // ainda vazio, para manter a alternância), depois o outro lado; só
    // abre nível novo quando nenhum nível atual está livre.
    for (let level = 0; level < ends[preferred].length && !placed; level += 1) {
      if (ends[preferred][level] <= item.left) placed = { side: preferred, level };
    }
    if (!placed && ends[preferred].length === 0) {
      placed = { side: preferred, level: 0 };
    }
    for (let level = 0; level < ends[other].length && !placed; level += 1) {
      if (ends[other][level] <= item.left) placed = { side: other, level };
    }
    if (!placed) {
      placed = { side: preferred, level: ends[preferred].length };
    }
    ends[placed.side][placed.level] = item.left + item.width + gapPercent;
    placements[index] = placed;
  });
  return {
    placements,
    aboveLevels: Math.max(1, ends.above.length),
    belowLevels: Math.max(1, ends.below.length),
  };
}

/**
 * Calibragem inicial da rolagem horizontal da linha do tempo gráfica.
 *
 * O gráfico é mais largo que a tela (1050px+) e os rótulos das faixas
 * ("Registros", "Gerações posteriores ao dilúvio"…) ficam fixos à
 * esquerda. Centrar o marco na largura total do contêiner jogava a
 * rolagem para além dos rótulos — no iPhone eles sumiam cortados à
 * esquerda e o gráfico parecia deslocado. O centro certo é o da área
 * visível ao lado do rótulo fixo.
 */
export function initialTimelineScrollLeft(args: {
  /** Centro do marco (cursor/barra) em px, na coordenada do conteúdo. */
  markerCenterPx: number;
  containerWidthPx: number;
  /** Largura do rótulo fixo da faixa; 0 quando não há rótulo. */
  labelWidthPx: number;
  maxScrollLeftPx: number;
}): number {
  const max = Math.max(0, args.maxScrollLeftPx);
  if (max === 0) return 0;
  const label = Math.min(Math.max(0, args.labelWidthPx), args.containerWidthPx);
  const visibleCenter = label + (args.containerWidthPx - label) / 2;
  return Math.min(max, Math.max(0, args.markerCenterPx - visibleCenter));
}
