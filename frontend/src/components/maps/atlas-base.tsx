"use client";

/**
 * Base cartográfica própria, em estilo de atlas — a resposta ao problema
 * que travou a frente de mapas: em vez de marcar o lugar antigo sobre o
 * mapa moderno (ruas e cidades de hoje dominando a cena), a base é
 * desenhada com vetores próprios:
 *
 * - terra e mar em tons de pergaminho, costa simplificada do Mediterrâneo
 *   oriental, mar Vermelho e golfo Pérsico;
 * - rios (Nilo e delta, Jordão, Orontes, Eufrates, Tigre), mar da Galileia
 *   e mar Morto;
 * - relevo estilizado (Tauros, Líbano/Antilíbano, colinas da Judeia,
 *   planalto de Moabe/Edom, Sinai, Zagros) e desertos (Arábia, Síria,
 *   Egito) como manchas translúcidas;
 * - nomes físicos antigos/perenes (Mar Grande, Mar Salgado, Quinerete…)
 *   — nenhum nome político de época na base, porque fronteiras e nomes de
 *   territórios são camada da época, desenhada por cima por quem usa.
 *
 * As coordenadas são simplificadas à mão para leitura de atlas: é uma
 * base estilizada, não um levantamento cartográfico, e não deve ser lida
 * como fronteira nem como costa exata. Cobertura: do Egito e da Itália ao
 * golfo Pérsico (lat ~24–43, lng ~8–50); fora disso, só o mar de fundo.
 *
 * O fundo contínuo (pedido do Lucas: um único mapa que aproxima do
 * regional até a cidade, como Google Maps, sem borrar) é uma camada de
 * TILES de relevo sombreado (Esri World Shaded Relief) por baixo de tudo,
 * com véu sépia/pergaminho via CSS. A base vetorial desenhada fica por
 * cima no zoom regional (costa, rios, nomes antigos, translúcida para o
 * relevo aparecer) e some no zoom de cidade, onde quem desenha é a
 * planta esquemática da época. Se os tiles falharem (sem internet), cai
 * para as imagens locais recortadas de antes (Natural Earth/Esri em
 * frontend/public/maps/, geradas por scripts/fetch_atlas_base.py) sobre a
 * base vetorial opaca. Atribuição Esri/USGS é obrigatória pelos termos do
 * serviço e vai no controle de atribuição do mapa.
 *
 * O mapa moderno (tiles OpenStreetMap) existe apenas como camada opcional
 * "hoje", DESLIGADA por padrão, para comparação então/hoje:
 *   const base = addAtlasBase(L, map);
 *   base.setModernLayerVisible(true);  // liga a camada "hoje"
 *
 * BASE ÚNICA dos mapas novos (decisão da rodada de integração): esta é a
 * única base desenhada mantida — atlas por épocas, modo edição e mapa
 * narrativo do estudo usam todos addAtlasBase. A antiga base própria do
 * mapa do estudo (dentro de bible-map-leaflet.tsx) foi aposentada; o que
 * ela tinha de melhor virou opção aqui, sem perder comportamento:
 * - labelMode "narrative": nomes de região da época bíblica (Judeia,
 *   Samaria, Galileia…) e de rios, por faixa de zoom (tier 1 de longe,
 *   tier 2 na escala do Levante), como o mapa do estudo fazia. O modo
 *   padrão "physical" mantém só nomes físicos perenes, porque no atlas
 *   por épocas nome político na base seria anacronismo — quem nomeia
 *   territórios é a camada da época.
 * - setReliefVisible: relevo/desertos/planícies ligáveis (camada
 *   "Relevo sombreado" do mapa do estudo).
 * - setZoom: alimenta as faixas de rótulo do modo narrativo.
 * - modernOpacity: o estudo usa a camada "hoje" mais opaca que o atlas.
 * A geometria é a desta base (cobertura maior: Itália/Grécia/Chipre/Creta,
 * mais rios), não a da base aposentada.
 */

import type * as Leaflet from "leaflet";

export type AtlasBaseOptions = {
  /**
   * "physical" (padrão): só nomes físicos perenes, sempre visíveis — atlas
   * por épocas e edição. "narrative": nomes de região/rio da época bíblica
   * por faixa de zoom — mapa narrativo do estudo.
   */
  labelMode?: "physical" | "narrative";
  /** Relevo/desertos/planícies visíveis ao montar. Padrão: true. */
  reliefVisible?: boolean;
  /** Opacidade da camada opcional "hoje". Padrão: 0.55. */
  modernOpacity?: number;
};

export type AtlasBaseHandle = {
  /** Liga/desliga a camada opcional "hoje" (tiles modernos). Padrão: desligada. */
  setModernLayerVisible: (visible: boolean) => void;
  /** Liga/desliga relevo, desertos e planícies da base. */
  setReliefVisible: (visible: boolean) => void;
  /** Informa o zoom atual (faixas de rótulo do modo narrativo). */
  setZoom: (zoom: number) => void;
  remove: () => void;
};

type LatLng = [number, number];

const SEA = "#aecdd4";
const LAND = "#efe3c2";
const LAND_STROKE = "#c9b384";
const RELIEF = "#dec79c";
const DESERT = "#f2e0b4";
const PLAIN = "#e2e2ba";
const RIVER = "#6f9fb5";

/**
 * Massa de terra principal (Anatólia, Levante, Egito, Arábia, Mesopotâmia),
 * traçada no sentido horário: costa do norte da África -> Levante -> sul da
 * Turquia -> Egeu -> topo -> golfo Pérsico -> Arábia -> mar Vermelho
 * (recorte) -> Egito. Costa simplificada de propósito.
 */
const MAINLAND: LatLng[] = [
  [42, 19], [42, 50], [37, 50], [33, 49.2], [30.4, 48.7], [29.9, 48.8],
  [28.4, 48.9], [26.6, 50], [24, 50], [24, 40.6], [26, 38.2], [27.2, 37.3],
  [28.6, 35.7], [29.45, 34.95], [28.9, 34.7], [28.2, 34.55], [27.8, 34.25],
  [28.4, 33.25], [29.9, 32.55], [28.2, 32.9], [26.6, 34.9], [24, 35.9],
  [24, 19], [31.1, 19.9], [32.35, 21.9], [31.9, 25], [31.45, 27.9],
  [31.25, 29.9], [31.55, 30.9], [31.35, 32.3], [31.3, 34.2], [31.85, 34.65],
  [32.05, 34.75], [32.5, 34.9], [32.83, 35], [33.27, 35.2], [33.9, 35.5],
  [34.45, 35.83], [35.5, 35.9], [36.35, 36.05], [36.6, 36.15], [36.25, 35.95],
  [36.15, 35.9], [36.8, 34.65], [36.55, 33.9], [36.2, 32.9], [36.85, 30.7],
  [36.6, 29.6], [36.95, 27.6], [38.4, 27.1], [39.5, 26.35], [40.4, 26.6],
  [41.2, 28.9], [41.6, 33], [42, 38],
];

/** Ilhas e penínsulas fora da massa principal (simplificadas). */
const ISLANDS: { name: string; polygon: LatLng[] }[] = [
  { name: "Chipre", polygon: [[35.75, 32.35], [35.7, 33.6], [35.65, 34.55], [35.15, 34.0], [34.6, 33.3], [34.65, 32.4]] },
  { name: "Creta", polygon: [[35.65, 23.55], [35.55, 25.2], [35.1, 26.3], [35.05, 24.6], [35.3, 23.5]] },
  { name: "Rodes", polygon: [[36.45, 27.9], [36.2, 28.25], [35.9, 27.85], [36.15, 27.7]] },
  { name: "Grécia", polygon: [[41.2, 23.4], [40.7, 22.95], [39.6, 22.9], [38.4, 23.55], [37.9, 23.7], [37.4, 23.15], [36.8, 22.5], [37.15, 21.75], [38.25, 21.45], [39.5, 20.45], [40.65, 19.95], [41.45, 21.6]] },
  { name: "Itália", polygon: [[44.3, 8.2], [43.55, 10.3], [42.4, 11.0], [41.25, 13.55], [40.15, 15.5], [39.0, 16.35], [38.0, 15.7], [38.85, 16.15], [39.85, 17.05], [40.45, 18.5], [41.2, 16.85], [42.45, 14.15], [43.9, 12.45], [45.45, 13.65], [46.0, 11.0], [45.6, 8.6]] },
  { name: "Sicília", polygon: [[38.25, 12.5], [38.2, 14.2], [37.6, 15.1], [36.75, 14.2], [37.5, 12.6]] },
  { name: "Sardenha", polygon: [[41.2, 9.1], [40.9, 9.7], [39.2, 9.6], [38.9, 8.9], [40.2, 8.4]] },
];

/** Mancha elíptica (relevo/deserto/planície), opcionalmente rotacionada. */
function blob(center: LatLng, radiusLat: number, radiusLng: number, rotationDeg = 0): LatLng[] {
  const points: LatLng[] = [];
  const rotation = (rotationDeg * Math.PI) / 180;
  for (let step = 0; step < 28; step += 1) {
    const angle = (step / 28) * Math.PI * 2;
    const x = Math.cos(angle) * radiusLng;
    const y = Math.sin(angle) * radiusLat;
    points.push([
      center[0] + x * Math.sin(rotation) + y * Math.cos(rotation),
      center[1] + x * Math.cos(rotation) - y * Math.sin(rotation),
    ]);
  }
  return points;
}

/** Relevo estilizado: cadeias e planaltos como manchas translúcidas. */
const RELIEF_BLOBS: { center: LatLng; rLat: number; rLng: number; rotation?: number }[] = [
  { center: [37.35, 32.6], rLat: 0.55, rLng: 2.6, rotation: -6 },   // Tauros
  { center: [39.4, 32.5], rLat: 1.15, rLng: 3.4 },                  // planalto da Anatólia
  { center: [39.6, 42.4], rLat: 1.1, rLng: 2.2 },                   // terras altas da Armênia
  { center: [34.05, 36.05], rLat: 1.05, rLng: 0.42, rotation: 18 }, // Líbano
  { center: [33.75, 36.35], rLat: 0.95, rLng: 0.45, rotation: 15 }, // Antilíbano / Hermom
  { center: [32.95, 35.45], rLat: 0.5, rLng: 0.55 },                // Galileia
  { center: [31.65, 35.12], rLat: 0.75, rLng: 0.5, rotation: 10 },  // colinas da Judeia
  { center: [30.75, 35.8], rLat: 0.95, rLng: 0.55, rotation: 8 },   // planalto de Moabe/Edom
  { center: [28.65, 34], rLat: 0.75, rLng: 0.7 },                   // Sinai
  { center: [34.2, 46.8], rLat: 1.9, rLng: 0.95, rotation: 42 },    // Zagros
  { center: [36.4, 44.6], rLat: 1, rLng: 1.1, rotation: 30 },       // montanhas do norte da Mesopotâmia
];

/** Desertos e planícies férteis (o contraste conta a história da época). */
const DESERT_BLOBS: { center: LatLng; rLat: number; rLng: number; rotation?: number }[] = [
  { center: [27.3, 42.6], rLat: 2.5, rLng: 4.6 },                   // deserto da Arábia
  { center: [33.4, 40.2], rLat: 1.55, rLng: 2.5 },                  // deserto da Síria
  { center: [28.2, 29.2], rLat: 2.6, rLng: 2.7 },                   // deserto ocidental (Egito)
  { center: [27.6, 33.6], rLat: 1.7, rLng: 0.85, rotation: 12 },    // deserto oriental (Egito)
  { center: [30.1, 36.6], rLat: 0.9, rLng: 1.15 },                  // Neguebe / deserto do sul
];
const PLAIN_BLOBS: { center: LatLng; rLat: number; rLng: number; rotation?: number }[] = [
  { center: [32.6, 45.2], rLat: 1.9, rLng: 1.65, rotation: 38 },    // planície da Mesopotâmia
  { center: [30.55, 31.15], rLat: 0.75, rLng: 0.95 },               // delta do Nilo
];

const RIVERS: { name: string; points: LatLng[]; weight?: number }[] = [
  { name: "Nilo", weight: 3, points: [[24, 32.9], [25.7, 32.65], [27.2, 31.1], [28.6, 30.85], [29.95, 31.25], [30.55, 31.15]] },
  { name: "braço de Roseta", points: [[30.55, 31.15], [31.05, 30.55], [31.5, 30.42]] },
  { name: "braço de Damieta", points: [[30.55, 31.15], [31.05, 31.7], [31.45, 31.85]] },
  { name: "Jordão", weight: 2.5, points: [[33.25, 35.62], [32.88, 35.6], [32.55, 35.55], [32.1, 35.58], [31.78, 35.55], [31.45, 35.55]] },
  { name: "Orontes", points: [[33.95, 36.35], [34.7, 36.5], [35.55, 36.45], [36.15, 36.12]] },
  { name: "Litani", points: [[33.95, 36.05], [33.55, 35.6], [33.32, 35.25]] },
  { name: "Eufrates", weight: 3, points: [[38.7, 39.4], [37.6, 38.2], [36.95, 38.05], [35.95, 39.1], [35.35, 40.45], [34.45, 41.6], [33.4, 44.05], [32.1, 45.2], [31.05, 46.95], [30.25, 48.45]] },
  { name: "Tigre", weight: 3, points: [[38.3, 40.6], [37.75, 41.9], [37.3, 42.2], [36.35, 43.15], [35.2, 43.4], [34.2, 43.9], [33.35, 44.42], [32.2, 45.7], [31.05, 47.35], [30.25, 48.45]] },
  { name: "Jaboque", points: [[32.25, 36.25], [32.15, 35.85], [32.12, 35.6]] },
  { name: "Arnom", points: [[31.45, 36.1], [31.48, 35.8], [31.47, 35.58]] },
];

const LAKES: { name: string; polygon: LatLng[]; fill: string }[] = [
  { name: "Mar da Galileia", fill: "#9fc6d2", polygon: [[32.9, 35.52], [32.87, 35.63], [32.72, 35.62], [32.7, 35.54], [32.8, 35.5]] },
  { name: "Mar Morto", fill: "#b7d3d8", polygon: [[31.72, 35.48], [31.68, 35.58], [31.2, 35.57], [31.05, 35.5], [31.25, 35.44], [31.6, 35.44]] },
  { name: "Lago de Vã", fill: "#9fc6d2", polygon: blob([38.6, 42.9], 0.32, 0.75) },
];

/**
 * Nomes físicos antigos/perenes da base. Nenhum nome político: quem nomeia
 * reinos e fronteiras é a camada da época, por cima.
 */
const BASE_LABELS: {
  text: string; at: LatLng; kind: "sea" | "river" | "region" | "relief"; rotate?: number;
}[] = [
  { text: "MAR GRANDE", at: [34.6, 30.6], kind: "sea" },
  { text: "Mar Egeu", at: [38.6, 25.2], kind: "sea" },
  { text: "MAR VERMELHO", at: [25.6, 37.6], kind: "sea", rotate: -38 },
  { text: "Golfo Pérsico", at: [28.1, 50.7], kind: "sea", rotate: -42 },
  { text: "Mar da Galileia\n(Quinerete)", at: [32.82, 35.98], kind: "river" },
  { text: "Mar Salgado\n(mar Morto)", at: [31.38, 35.95], kind: "river" },
  { text: "rio Nilo", at: [27.6, 31.75], kind: "river", rotate: -72 },
  { text: "rio Jordão", at: [32.05, 35.32], kind: "river", rotate: -84 },
  { text: "rio Orontes", at: [35.15, 36.85], kind: "river", rotate: -78 },
  { text: "rio Eufrates", at: [34.9, 41.15], kind: "river", rotate: -38 },
  { text: "rio Tigre", at: [34.9, 43.95], kind: "river", rotate: -62 },
  { text: "montes do Líbano", at: [34.15, 35.62], kind: "relief", rotate: -72 },
  { text: "Tauros", at: [37.75, 32.6], kind: "relief" },
  { text: "Zagros", at: [34.6, 47.6], kind: "relief", rotate: -48 },
  { text: "Sinai", at: [28.7, 33.55], kind: "relief" },
  { text: "deserto da Arábia", at: [27.2, 42.6], kind: "region" },
  { text: "deserto da Síria", at: [33.3, 40.2], kind: "region" },
  { text: "planície da Mesopotâmia", at: [32.1, 45.9], kind: "region", rotate: -38 },
];

/**
 * Rótulos do modo narrativo (mapa do estudo), herdados da antiga base do
 * bible-map-leaflet: tier 1 = mares e grandes regiões (zoom <= 8);
 * tier 2 = regiões locais e rios (7 < zoom <= 10, escala do Levante).
 * Fora dessas faixas os nomes somem para não virar borrão sobre os pontos.
 */
const NARRATIVE_LABELS: {
  text: string; at: LatLng; kind: "sea" | "region" | "local" | "river"; tier: 1 | 2;
}[] = [
  { text: "MAR GRANDE", at: [34.1, 30.9], kind: "sea", tier: 1 },
  { text: "Mar Vermelho", at: [26.2, 36.6], kind: "sea", tier: 1 },
  { text: "Golfo Pérsico", at: [27.6, 50.6], kind: "sea", tier: 1 },
  { text: "ÁSIA MENOR", at: [38.9, 31.6], kind: "region", tier: 1 },
  { text: "EGITO", at: [28.6, 29.6], kind: "region", tier: 1 },
  { text: "MESOPOTÂMIA", at: [35.7, 41.9], kind: "region", tier: 1 },
  { text: "ASSÍRIA", at: [36.5, 43.2], kind: "region", tier: 1 },
  { text: "BABILÔNIA", at: [32.1, 44.9], kind: "region", tier: 1 },
  { text: "ARÃ", at: [34.9, 37.6], kind: "region", tier: 1 },
  { text: "ARÁBIA", at: [28.2, 40.5], kind: "region", tier: 1 },
  { text: "PÉRSIA", at: [32.6, 48.7], kind: "region", tier: 1 },
  { text: "Fenícia", at: [34.25, 36.05], kind: "local", tier: 2 },
  { text: "Galileia", at: [32.82, 35.22], kind: "local", tier: 2 },
  { text: "Samaria", at: [32.28, 35.13], kind: "local", tier: 2 },
  { text: "Judeia", at: [31.62, 35.08], kind: "local", tier: 2 },
  { text: "Filístia", at: [31.62, 34.42], kind: "local", tier: 2 },
  { text: "Basã", at: [32.78, 36.18], kind: "local", tier: 2 },
  { text: "Amom", at: [31.98, 36.08], kind: "local", tier: 2 },
  { text: "Moabe", at: [31.32, 35.92], kind: "local", tier: 2 },
  { text: "Edom", at: [30.55, 35.62], kind: "local", tier: 2 },
  { text: "Mar Salgado", at: [31.38, 35.92], kind: "sea", tier: 2 },
  { text: "Mar de Quinerete", at: [32.98, 35.85], kind: "sea", tier: 2 },
  { text: "Rio Jordão", at: [32.22, 35.78], kind: "river", tier: 2 },
  { text: "Rio Orontes · Litani", at: [35.15, 36.75], kind: "river", tier: 2 },
  { text: "Rio Nilo", at: [27.6, 31.15], kind: "river", tier: 2 },
  { text: "Rio Eufrates", at: [34.6, 41.6], kind: "river", tier: 2 },
  { text: "Rio Tigre", at: [35.6, 43.35], kind: "river", tier: 2 },
];

/**
 * Terra local do Levante, com costa mais detalhada que a massa principal.
 * Existe como garantia de leitura no zoom fechado (ex.: Jerusalém, zoom
 * 10–13): é um polígono pequeno e simples, desenhado por cima do mar e da
 * massa principal, então terra firme nunca aparece como mar azul vazio —
 * mesmo se a imagem Natural Earth falhar/não existir na instalação.
 */
const LEVANT_LAND: LatLng[] = [
  [29.4, 34.9], [30.4, 34.35], [31.25, 34.22], [31.55, 34.55],
  [31.85, 34.65], [32.05, 34.75], [32.5, 34.9], [32.83, 35.0],
  [33.27, 35.2], [33.9, 35.5], [34.45, 35.83], [35.5, 35.9],
  [36.35, 36.05], [36.6, 36.15], [37.2, 37.5], [37.2, 40.5],
  [33.5, 40.5], [31.5, 39.5], [29.4, 38.5],
];

/**
 * Estradas antigas esquemáticas do Levante (traçado de atlas, não estrada
 * moderna nem levantamento): aparecem no zoom fechado para dar leitura de
 * terreno/caminho onde a imagem de fundo já não resolve detalhe.
 */
const ANCIENT_ROADS: { name: string; points: LatLng[] }[] = [
  { name: "Via Maris", points: [[31.35, 34.3], [31.8, 34.65], [32.5, 34.9], [32.83, 35.0], [33.0, 35.35], [33.5, 36.0], [34.2, 36.2]] },
  { name: "Estrada Real", points: [[30.3, 35.65], [31.0, 35.75], [31.75, 35.93], [32.35, 36.05], [33.1, 36.25]] },
  { name: "Jerusalém–Jope", points: [[31.78, 35.22], [31.82, 34.95], [32.05, 34.75]] },
  { name: "Jerusalém–Jericó", points: [[31.78, 35.22], [31.82, 35.42], [31.87, 35.46]] },
  { name: "Jerusalém–Hebrom", points: [[31.78, 35.22], [31.7, 35.2], [31.53, 35.1]] },
  { name: "Jerusalém–Siquém", points: [[31.78, 35.22], [32.0, 35.25], [32.21, 35.28]] },
];

export const ATLAS_BASE_BOUNDS: [LatLng, LatLng] = [[23.5, 7.5], [43.5, 51.5]];

function escapeHtml(value: string): string {
  return value.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

/**
 * Desenha a base de atlas no mapa e devolve os controles de camada
 * ("hoje", relevo e faixa de rótulos por zoom).
 * Panes próprios garantem a ordem: base (210) < tiles modernos (260) <
 * rótulos da base (350) < dados da época/estudo (overlayPane padrão, 400)
 * < rótulos de cidade (600).
 */
export function addAtlasBase(
  L: typeof Leaflet,
  map: Leaflet.Map,
  options: AtlasBaseOptions = {},
): AtlasBaseHandle {
  const labelMode = options.labelMode ?? "physical";
  const modernOpacity = options.modernOpacity ?? 0.55;
  const tilesPane = map.createPane("eraAtlasTiles");
  tilesPane.style.zIndex = "205";
  // Pane próprio para o hillshade: o mix-blend-mode: multiply precisa
  // ficar no pane (o contêiner de tiles do Leaflet isolaria a mistura
  // se ela ficasse em cada imagem).
  const hillshadePane = map.createPane("eraAtlasHillshade");
  hillshadePane.style.zIndex = "206";
  hillshadePane.style.transition = "opacity .35s ease";
  hillshadePane.classList.add("atlas-hillshade-pane");
  const basePane = map.createPane("eraAtlasBase");
  basePane.style.zIndex = "210";
  basePane.style.transition = "opacity .35s ease";
  const modernPane = map.createPane("eraAtlasModern");
  modernPane.style.zIndex = "260";
  const labelPane = map.createPane("eraAtlasBaseLabels");
  labelPane.style.zIndex = "350";
  labelPane.style.pointerEvents = "none";

  const group = L.layerGroup().addTo(map);
  const pane = "eraAtlasBase";

  // Mar de fundo + grade discreta de atlas. As classes atlas-base-* deixam
  // o CSS adaptar a base ao tema escuro onde isso já existia (mapa do
  // estudo); sem regra de CSS, valem as cores de pergaminho daqui.
  L.rectangle(ATLAS_BASE_BOUNDS, {
    pane, stroke: false, fillColor: SEA, fillOpacity: 1, interactive: false,
    className: "atlas-base-sea",
  }).addTo(group);
  for (let lat = 25; lat <= 42.5; lat += 2.5) {
    L.polyline([[lat, ATLAS_BASE_BOUNDS[0][1]], [lat, ATLAS_BASE_BOUNDS[1][1]]], {
      pane, color: "#ffffff", weight: 0.6, opacity: 0.22, interactive: false,
    }).addTo(group);
  }
  for (let lng = 10; lng <= 50; lng += 2.5) {
    L.polyline([[ATLAS_BASE_BOUNDS[0][0], lng], [ATLAS_BASE_BOUNDS[1][0], lng]], {
      pane, color: "#ffffff", weight: 0.6, opacity: 0.22, interactive: false,
    }).addTo(group);
  }

  // Terra firme e ilhas.
  const landOptions: Leaflet.PolylineOptions = {
    pane, color: LAND_STROKE, weight: 1.4, fillColor: LAND, fillOpacity: 1,
    interactive: false, className: "atlas-base-land",
  };
  L.polygon(MAINLAND, landOptions).addTo(group);
  for (const island of ISLANDS) L.polygon(island.polygon, landOptions).addTo(group);
  // Garantia de terra firme no zoom fechado (ver LEVANT_LAND).
  L.polygon(LEVANT_LAND, { ...landOptions, weight: 1 }).addTo(group);

  // Estradas antigas esquemáticas: só no zoom fechado, por cima da terra e
  // da imagem de fundo (pane de rótulos da base, abaixo dos dados).
  const roadsGroup = L.layerGroup();
  for (const road of ANCIENT_ROADS) {
    L.polyline(road.points, {
      pane: "eraAtlasBaseLabels", color: "#a5814f", weight: 2, opacity: 0.75,
      dashArray: "5 5", interactive: false, className: "atlas-base-road",
    }).addTo(roadsGroup);
  }

  // Desertos, planícies e relevo (manchas translúcidas, sem borda dura) num
  // grupo próprio: é a camada ligável "Relevo sombreado" do mapa do estudo.
  const reliefGroup = L.layerGroup();
  for (const desert of DESERT_BLOBS) {
    L.polygon(blob(desert.center, desert.rLat, desert.rLng, desert.rotation), {
      pane, stroke: false, fillColor: DESERT, fillOpacity: 0.75, interactive: false,
      className: "atlas-base-desert",
    }).addTo(reliefGroup);
  }
  for (const plain of PLAIN_BLOBS) {
    L.polygon(blob(plain.center, plain.rLat, plain.rLng, plain.rotation), {
      pane, stroke: false, fillColor: PLAIN, fillOpacity: 0.65, interactive: false,
      className: "atlas-base-plain",
    }).addTo(reliefGroup);
  }
  for (const relief of RELIEF_BLOBS) {
    L.polygon(blob(relief.center, relief.rLat, relief.rLng, relief.rotation), {
      pane, stroke: false, fillColor: RELIEF, fillOpacity: 0.62, interactive: false,
      className: "atlas-base-relief",
    }).addTo(reliefGroup);
  }
  let reliefVisible = options.reliefVisible ?? true;
  if (reliefVisible) reliefGroup.addTo(map);

  // Lagos e rios.
  for (const lake of LAKES) {
    L.polygon(lake.polygon, {
      pane, color: RIVER, weight: 1, fillColor: lake.fill, fillOpacity: 1,
      interactive: false, className: "atlas-base-lake",
    }).addTo(group);
  }
  // Vale verde do Nilo acompanhando o rio.
  L.polyline(RIVERS[0].points, {
    pane, color: "#b9c48d", weight: 7, opacity: 0.45, interactive: false,
    className: "atlas-base-valley",
  }).addTo(group);
  for (const river of RIVERS) {
    L.polyline(river.points, {
      pane, color: RIVER, weight: river.weight ?? 2, opacity: 0.9,
      interactive: false, className: "atlas-base-river",
    }).addTo(group);
  }

  // Fundo contínuo: tiles de relevo sombreado (Esri World Shaded Relief)
  // por baixo de tudo — um único mapa do regional até a cidade, sem o
  // borrão dos recortes de imagem única. O serviço é público, sem chave,
  // com zoom nativo até 13 (relevo SRTM de ~90 m fora dos EUA); além
  // disso o Leaflet amplia o tile do zoom 13. Sozinho, esse relevo é
  // claro demais na escala da cidade e o véu de atlas o lavava de vez
  // (print do Lucas em Jerusalém): por isso o véu afrouxa conforme o
  // zoom aproxima (CSS por faixa, via data-atlas-zoom no pane) e entra
  // uma segunda camada, Esri World Hillshade (nativa até 16 na região),
  // multiplicada sobre o relevo para dar sombra de verdade às colinas
  // e vales sob a planta esquemática. Atribuição obrigatória pelos
  // termos da Esri ("Powered by Esri" + fontes), no controle do mapa.
  const tilesAttribution =
    'Relevo: <a href="https://goto.arcgisonline.com/maps/World_Shaded_Relief">Esri World Shaded Relief</a> · <a href="https://goto.arcgisonline.com/maps/World_Hillshade">Esri World Hillshade</a> · Powered by Esri · dados USGS (GTOPO30, SRTM, NED) e Esri, Vantor, Airbus DS, NGA, NASA, CGIAR, N Robinson, NCEAS, NLS, OS, NMA, Geodatastyrelsen, Rijkswaterstaat, GSA, Geoland, FEMA, Intermap e a comunidade GIS';
  let tilesFailed = false;
  let tileLoads = 0;
  let tileErrors = 0;
  const reliefTiles = L.tileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Shaded_Relief/MapServer/tile/{z}/{y}/{x}",
    {
      pane: "eraAtlasTiles",
      maxNativeZoom: 13,
      maxZoom: 18,
      opacity: reliefVisible ? 1 : 0.35,
      attribution: tilesAttribution,
      className: "atlas-base-tiles",
    },
  ).addTo(map);
  // Sombra de relevo multiplicada (mix-blend-mode no CSS). A opacidade
  // por faixa de zoom é aplicada em syncBaseForZoom: quase nada no
  // regional (a cara de atlas manda), 0,45 na cidade — valor conferido
  // compondo tiles reais de Jerusalém: sombra legível sem competir com
  // muralhas e rótulos da planta.
  const hillshadeTiles = L.tileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/Elevation/World_Hillshade/MapServer/tile/{z}/{y}/{x}",
    {
      pane: "eraAtlasHillshade",
      maxNativeZoom: 16,
      maxZoom: 18,
      className: "atlas-hillshade-tiles",
    },
  ).addTo(map);

  // Fallback sem internet: as imagens locais recortadas de antes
  // (Natural Earth II domínio público + recortes Esri, geradas por
  // scripts/fetch_atlas_base.py em frontend/public/maps/), criadas só se
  // os tiles falharem de vez — nenhum tile carregou e vários erroraram.
  // Aí a base vetorial volta a ser opaca e as imagens entram sobre ela,
  // como era antes dos tiles.
  const imageAttribution =
    'Base: <a href="https://www.naturalearthdata.com/">Natural Earth</a> (domínio público) · Relevo detalhado: Esri World Shaded Relief';
  const fallbackImages: { key: string; layer: Leaflet.ImageOverlay }[] = [];
  const failedImages = new Set<string>();
  const activateFallback = () => {
    if (tilesFailed) return;
    tilesFailed = true;
    reliefTiles.remove();
    hillshadeTiles.remove();
    hillshadePane.style.opacity = "0";
    const defs: [string, string, [LatLng, LatLng]][] = [
      ["wide", "/maps/atlas-base-natural-earth.jpg", [[24, 8], [43, 50]]],
      ["levante", "/maps/atlas-levante-natural-earth.jpg", [[29, 32], [37, 40]]],
      ["judeia", "/maps/atlas-judeia-natural-earth.jpg", [[31.2, 34.8], [32.0, 35.8]]],
    ];
    for (const [key, url, bounds] of defs) {
      const layer = L.imageOverlay(url, bounds, {
        pane, interactive: false, opacity: 0,
        attribution: imageAttribution, className: "atlas-base-image",
      }).addTo(group);
      layer.on("error", () => { failedImages.add(key); layer.remove(); });
      fallbackImages.push({ key, layer });
    }
    syncBaseForZoom(map.getZoom());
  };
  reliefTiles.on("tileload", () => { tileLoads += 1; });
  reliefTiles.on("tileerror", () => {
    tileErrors += 1;
    if (tileLoads === 0 && tileErrors >= 3) activateFallback();
  });

  // Rótulos da base, discretos e sem interação. No modo físico ficam
  // visíveis no zoom regional e somem no de cidade; no narrativo
  // entram/saem por faixa de zoom (tier 1/tier 2).
  const labelMarker = (
    text: string, at: LatLng, kind: string, rotate?: number,
  ) => L.marker(at, {
    pane: "eraAtlasBaseLabels",
    interactive: false,
    keyboard: false,
    icon: L.divIcon({
      className: "era-atlas-base-label-icon",
      html: `<span class="era-atlas-base-label is-${kind}"${
        rotate ? ` style="transform: translate(-50%, -50%) rotate(${rotate}deg)"` : ""
      }>${escapeHtml(text).replace(/\n/g, "<br>")}</span>`,
      iconSize: [0, 0],
    }),
  });
  const tier1Labels = L.layerGroup();
  const tier2Labels = L.layerGroup();
  const physicalLabels = L.layerGroup();
  if (labelMode === "narrative") {
    for (const label of NARRATIVE_LABELS) {
      labelMarker(label.text, label.at, label.kind)
        .addTo(label.tier === 1 ? tier1Labels : tier2Labels);
    }
  } else {
    for (const label of BASE_LABELS) {
      labelMarker(label.text, label.at, label.kind, label.rotate).addTo(physicalLabels);
    }
  }
  let currentZoom = map.getZoom();
  const syncLabelTiers = () => {
    if (labelMode === "narrative") {
      const showTier1 = currentZoom <= 8;
      const showTier2 = currentZoom > 7 && currentZoom <= 10;
      if (showTier1 && !map.hasLayer(tier1Labels)) tier1Labels.addTo(map);
      if (!showTier1 && map.hasLayer(tier1Labels)) tier1Labels.remove();
      if (showTier2 && !map.hasLayer(tier2Labels)) tier2Labels.addTo(map);
      if (!showTier2 && map.hasLayer(tier2Labels)) tier2Labels.remove();
    } else {
      const showPhysical = currentZoom <= 10;
      if (showPhysical && !map.hasLayer(physicalLabels)) physicalLabels.addTo(map);
      if (!showPhysical && map.hasLayer(physicalLabels)) physicalLabels.remove();
    }
  };

  // Quem manda em cada faixa de zoom:
  // - regional (<= 10): base vetorial desenhada por cima dos tiles,
  //   translúcida para o relevo real aparecer sob o pergaminho (costa,
  //   rios e nomes antigos continuam legíveis);
  // - cidade (>= 11): vetor some, sobra o relevo contínuo dos tiles e,
  //   por cima de tudo (panes de dados), a planta esquemática da época;
  // - fallback (tiles mortos): vetor opaco + imagens locais, como antes.
  // Estradas antigas esquemáticas só na faixa 9–12: no zoom de cidade
  // virariam linhas soltas cruzando a planta.
  const syncBaseForZoom = (zoom: number) => {
    currentZoom = zoom;
    syncLabelTiers();
    if (tilesFailed) {
      basePane.style.opacity = "1";
      basePane.style.visibility = "visible";
      for (const { key, layer } of fallbackImages) {
        if (failedImages.has(key)) continue;
        layer.setOpacity(
          key === "wide" ? (zoom <= 7 ? 1 : 0)
            : key === "levante" ? (zoom < 8 ? 0 : zoom === 8 ? 1 : zoom === 9 ? 0.9 : 0.8)
              : (zoom >= 11 ? 0.9 : 0),
        );
      }
    } else {
      const vectorOpacity =
        zoom <= 7 ? 0.55 : zoom === 8 ? 0.45 : zoom === 9 ? 0.32 : zoom === 10 ? 0.18 : 0;
      basePane.style.opacity = String(vectorOpacity);
      basePane.style.visibility = vectorOpacity === 0 ? "hidden" : "visible";
      // Faixa de zoom manda no véu dos tiles (CSS) e na força do
      // hillshade: regional = prancha de atlas; cidade = terreno com
      // contraste sob a planta. Com o relevo desligado, tudo esmaece.
      tilesPane.dataset.atlasZoom =
        zoom <= 8 ? "regional" : zoom <= 10 ? "aproximacao" : zoom <= 12 ? "cidade" : "detalhe";
      const hillshadeOpacity =
        zoom <= 8 ? 0.15 : zoom <= 10 ? 0.3 : 0.45;
      hillshadePane.style.opacity = String(
        reliefVisible ? hillshadeOpacity : hillshadeOpacity * 0.35,
      );
      reliefTiles.setOpacity(reliefVisible ? 1 : 0.35);
    }
    const showRoads = zoom >= 9 && zoom <= 12;
    if (showRoads && !map.hasLayer(roadsGroup)) roadsGroup.addTo(map);
    if (!showRoads && map.hasLayer(roadsGroup)) roadsGroup.remove();
  };
  syncBaseForZoom(map.getZoom());
  const onZoomEnd = () => syncBaseForZoom(map.getZoom());
  map.on("zoomend", onZoomEnd);

  // Camada "hoje": criada só quando ligada, translúcida sobre a base.
  let modernLayer: Leaflet.TileLayer | null = null;
  return {
    setModernLayerVisible(visible: boolean) {
      if (visible && !modernLayer) {
        modernLayer = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
          pane: "eraAtlasModern",
          opacity: modernOpacity,
          attribution: 'Camada "hoje": &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        }).addTo(map);
      } else if (!visible && modernLayer) {
        modernLayer.remove();
        modernLayer = null;
      }
    },
    setReliefVisible(visible: boolean) {
      if (visible === reliefVisible) return;
      reliefVisible = visible;
      if (visible) reliefGroup.addTo(map);
      else reliefGroup.remove();
      // A camada "Relevo sombreado" também manda nos tiles (relevo +
      // hillshade): desligada, o terreno esmaece em vez de dominar.
      if (!tilesFailed) syncBaseForZoom(map.getZoom());
    },
    setZoom(zoom: number) {
      syncBaseForZoom(zoom);
    },
    remove() {
      map.off("zoomend", onZoomEnd);
      modernLayer?.remove();
      modernLayer = null;
      reliefTiles.remove();
      hillshadeTiles.remove();
      reliefGroup.remove();
      roadsGroup.remove();
      tier1Labels.remove();
      tier2Labels.remove();
      physicalLabels.remove();
      group.remove();
    },
  };
}
