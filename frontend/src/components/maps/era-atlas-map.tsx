"use client";

/**
 * Atlas por épocas (visual de atlas, rigor de estudo — ver MAPAS.md) e
 * painel de edição de pontos do mapa do estudo (Central Editorial).
 *
 * Contrato de API consumido (backend implementado em paralelo):
 *   GET /api/v1/geography/atlas/eras
 *     -> [{ id, timeline_era_id, title, period_label, summary }]
 *   GET /api/v1/geography/atlas/eras/{id}
 *     -> { id, timeline_era_id, title, period_label, summary,
 *          uncertainty_note, sources: [{ label, url? }],
 *          territories: [{ name, kind, color, polygon: [[lat, lng]],
 *                          confidence, note }],
 *          cities: [{ id, name, modern_name?, latitude, longitude,
 *                     confidence?, note? }],
 *          routes: [{ name, points: [[lat, lng]], note, confidence }] }
 *
 * Regras de honestidade visual (MAPAS.md):
 * - fronteira de território é reconstrução aproximada: polígono translúcido
 *   com borda tracejada, nunca limite exato; no mapa vai só o nome do
 *   território — a ressalva de fronteira aparece no clique (popup);
 * - cidade só ganha pino firme quando a identificação é bem estabelecida;
 *   aproximada/debatida/simbólica (ou sem confiança informada) vira área
 *   provável sombreada tracejada;
 * - rota é tracejada, com o nome só no clique; incerteza e fontes ficam
 *   num bloco recolhível sob a legenda.
 *
 * A base NÃO é o mapa moderno: é a base vetorial própria de atlas
 * (atlas-base.tsx — terra/mar, costa, rios, relevo e nomes antigos).
 * Tiles modernos (OpenStreetMap) só entram na camada opcional "hoje",
 * desligada por padrão, para comparação então/hoje.
 *
 * O Leaflet é carregado dinamicamente dentro de useEffect (imperativo),
 * então este arquivo é seguro para SSR sem precisar de dynamic(ssr:false).
 */

import { useEffect, useMemo, useRef, useState } from "react";
import type * as Leaflet from "leaflet";
import { apiFetch } from "@/lib/api";
import { addAtlasBase, type AtlasBaseHandle } from "@/components/maps/atlas-base";
import { CITY_PLANS, CITY_PLAN_CONFIDENCE_LABEL } from "@/components/maps/city-plans";
import { readUrlParam, writeUrlParams } from "@/lib/url-state";

/* ------------------------------------------------------------------ tipos */

export type EraAtlasSummary = {
  id: string;
  timeline_era_id: string;
  title: string;
  period_label: string;
  summary: string;
  /** Ligação rota->eventos da linha do tempo nesta época. */
  route_links?: { route_id: string; timeline_event_ids: string[] }[];
  /** Lugares de evento sem rota (ex.: composição de livro). */
  place_links?: { route_id: string; timeline_event_ids: string[] }[];
};

export type EraAtlasTerritory = {
  name: string;
  kind: string;
  color: string;
  polygon: [number, number][];
  confidence: string;
  note: string;
};

export type EraAtlasCity = {
  id: string | null;
  name: string;
  modern_name?: string | null;
  // Cidade sem identificação resolvida vem "unresolved", com coordenadas
  // null: ela existe na lista editorial, mas NUNCA ganha marcador.
  status?: string | null;
  latitude: number | null;
  longitude: number | null;
  confidence?: string | null;
  location_confidence?: string | null;
  note?: string | null;
};

export type EraAtlasRouteStop = {
  order: number;
  place_id: string;
  name: string;
  modern_name?: string | null;
  latitude: number;
  longitude: number;
  location_confidence?: string | null;
  reference?: string | null;
  note?: string | null;
  /** Só em place_links: principal x alternativa debatida + fundamento. */
  role?: string | null;
  basis?: string | null;
};

export type EraAtlasRoute = {
  name: string;
  points: [number, number][];
  note: string;
  confidence: string;
  /** Rotas ligadas a eventos da linha do tempo: título/data/descrição
   * vêm do evento existente, sem duplicar. Uma rota pode servir a mais
   * de um evento e um evento guarda-chuva reúne várias rotas. */
  id?: string | null;
  /** "places" = lugar(es) de evento sem rota; sem linha nem setas. */
  kind?: string | null;
  short_label?: string | null;
  stops?: EraAtlasRouteStop[];
  timeline_events?: EraAtlasRouteEvent[];
  timeline_event?: EraAtlasRouteEvent | null;
};

export type EraAtlasRouteEvent = {
  id: string;
  title: string;
  date_label?: string | null;
  description?: string | null;
  references?: string[];
  precision?: string | null;
};

export type EraAtlasDetail = EraAtlasSummary & {
  uncertainty_note: string;
  sources: { label: string; url?: string | null }[];
  territories: EraAtlasTerritory[];
  cities: EraAtlasCity[];
  routes: EraAtlasRoute[];
  place_links?: EraAtlasRoute[];
};

/** Clique num território/cidade/rota do atlas (sincronia mapa -> linha do tempo). */
export type EraAtlasPlaceSelection = {
  kind: "territory" | "city" | "route";
  name: string;
  timelineEraId: string;
  atlasEraId: string;
};

/* ---------------------------------------------------------------- helpers */

const CONFIDENCE_LABELS: Record<string, string> = {
  high: "bem estabelecida",
  established: "bem estabelecida",
  well_established: "bem estabelecida",
  bem_estabelecida: "bem estabelecida",
  approximate: "aproximada",
  aproximada: "aproximada",
  probable: "provável",
  provavel: "provável",
  disputed: "debatida",
  debated: "debatida",
  debatida: "debatida",
  symbolic: "simbólica",
  simbolica: "simbólica",
  traditional: "tradição antiga",
  tradicao: "tradição antiga",
  low: "baixa",
  medium: "média",
};

export function eraAtlasConfidenceLabel(confidence?: string | null): string {
  if (!confidence) return "não informada";
  return CONFIDENCE_LABELS[confidence.toLowerCase().trim()] || "identificação em estudo";
}

/** Só identificação bem estabelecida merece pino firme; o resto é área provável. */
function isFirmConfidence(confidence?: string | null): boolean {
  return ["high", "established", "well_established", "bem_estabelecida"]
    .includes(String(confidence || "").toLowerCase().trim());
}

function escapeHtml(value: unknown): string {
  return String(value ?? "")
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

/**
 * Coordenada utilizável para marcador/enquadramento.
 *
 * Rejeita null/undefined/vazio ANTES de converter: Number(null) e
 * Number("") são 0, e foi assim que cidades unresolved (Mamre, Sicar…)
 * foram plotadas em 0,0 — África Central/Congo — e arrastaram o
 * fitBounds da época até o Saara. O par 0,0 também é rejeitado: nenhum
 * lugar do atlas fica no golfo da Guiné; é sempre dado ausente disfarçado.
 */
function validLatLng(lat: unknown, lng: unknown): boolean {
  const parse = (value: unknown): number | null => {
    if (value === null || value === undefined || typeof value === "boolean") return null;
    if (typeof value === "string" && value.trim() === "") return null;
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : null;
  };
  const parsedLat = parse(lat);
  const parsedLng = parse(lng);
  if (parsedLat === null || parsedLng === null) return false;
  if (parsedLat === 0 && parsedLng === 0) return false;
  return Math.abs(parsedLat) <= 90 && Math.abs(parsedLng) <= 180;
}

/** Controle de zoom do Leaflet com títulos em pt-BR (padrão é "Zoom in/out"). */
function addZoomControlPtBr(L: typeof Leaflet, map: Leaflet.Map) {
  L.control.zoom({
    position: "topleft",
    zoomInTitle: "Aproximar",
    zoomOutTitle: "Afastar",
  }).addTo(map);
}

function validPoints(points: unknown): [number, number][] {
  if (!Array.isArray(points)) return [];
  return points
    .filter((point): point is [number, number] =>
      Array.isArray(point) && validLatLng(point[0], point[1]))
    .map((point) => [Number(point[0]), Number(point[1])] as [number, number]);
}

const KIND_LABELS: Record<string, string> = {
  kingdom: "reino", empire: "império", province: "província",
  region: "região", tribal: "território tribal", tribe: "território tribal",
  city_state: "cidade-Estado", territory: "território",
  // Kinds que o backend realmente manda (eras.py), sem acento no dado:
  // o rótulo visível é que leva o acento ("regiao" -> "região").
  reino: "reino", provincia: "província", regiao: "região", povo: "povo",
};

function kindLabel(kind?: string | null): string {
  if (!kind) return "território";
  return KIND_LABELS[kind.toLowerCase().trim()] || "território";
}

/* ------------------------------------------------------------- busca/cache */

const detailCache = new Map<string, EraAtlasDetail>();

export async function fetchEraAtlasSummaries(): Promise<EraAtlasSummary[]> {
  const response = await apiFetch("/api/v1/geography/atlas/eras");
  if (!response.ok) throw new Error("atlas indisponível");
  const data = await response.json();
  // Backend devolve { version, eras: [...] }; lista direta também aceita.
  if (Array.isArray(data)) return data;
  return Array.isArray(data?.eras) ? data.eras : [];
}

async function fetchEraAtlasDetail(eraId: string): Promise<EraAtlasDetail> {
  const cached = detailCache.get(eraId);
  if (cached) return cached;
  const response = await apiFetch(`/api/v1/geography/atlas/eras/${encodeURIComponent(eraId)}`);
  if (!response.ok) throw new Error("atlas indisponível");
  const data = (await response.json()) as EraAtlasDetail;
  detailCache.set(eraId, data);
  return data;
}

/* ---------------------------------------------------------- mapa da época */

export function EraAtlasMap({
  eraId,
  highlightedPlaceName,
  onSelectPlace,
  hint,
  journeyEventId,
}: {
  eraId: string | null;
  /** Evento da linha do tempo selecionado: se tiver rota ligada, o mapa
   * abre já filtrado só nos locais dela (evento -> ponto/rota). Evento
   * guarda-chuva com várias rotas abre o conjunto em abas. */
  journeyEventId?: string | null;
  highlightedPlaceName?: string | null;
  onSelectPlace?: (selection: EraAtlasPlaceSelection) => void;
  /** Dica sob o mapa, no contexto da página (atlas próprio ≠ linha do tempo). */
  hint?: string;
}) {
  const [detail, setDetail] = useState<EraAtlasDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);
  const [mapReady, setMapReady] = useState(0);
  const [modernLayer, setModernLayer] = useState(false);
  // Viagem selecionada (rota ligada a evento da linha do tempo) e etapa
  // atual dentro dela. A viagem fica na URL (?viagem=paulo-2) para o
  // leitor compartilhar/voltar sem perder onde estava.
  const [selectedRouteId, setSelectedRouteId] = useState<string | null>(
    () => readUrlParam("viagem"),
  );
  const [selectedStage, setSelectedStage] = useState(0);
  const fittedRouteRef = useRef<string | null>(null);
  const [cityPlanOn, setCityPlanOn] = useState(false);
  const cityLayerRef = useRef<Leaflet.LayerGroup | null>(null);
  // Todas as plantas desta época (cityPlanForEra devolve só a primeira):
  // com várias cidades, o leitor escolhe qual planta mostrar; com uma só,
  // o comportamento é o de sempre. A escolha vale enquanto a cidade tiver
  // planta na época aberta — ao trocar de época, cai para a primeira.
  const journeyRoutes = useMemo(
    () => [...(detail?.routes ?? []), ...(detail?.place_links ?? [])]
      .filter((route) => route.id && (route.timeline_events?.length ?? 0) > 0
        && (route.kind === "places" ? (route.stops?.length ?? 0) >= 1 : (route.stops?.length ?? 0) > 1)),
    [detail],
  );
  // Rotas do evento selecionado na linha do tempo (guarda-chuva = várias).
  const eventRoutes = useMemo(
    () => journeyEventId
      ? journeyRoutes.filter((route) =>
          route.timeline_events?.some((event) => event.id === journeyEventId))
          // Lugar de composição abre antes da rota de destinatários
          // (Apocalipse: Patmos primeiro, sete igrejas na aba ao lado).
          .sort((a, b) => Number(b.kind === "places") - Number(a.kind === "places"))
      : [],
    [journeyRoutes, journeyEventId],
  );
  // Place_links (composição) só aparecem pelo evento: na época inteira
  // seriam dezenas de chips; rotas narrativas continuam sempre visíveis.
  const visibleRoutes = eventRoutes.length
    ? eventRoutes
    : journeyRoutes.filter((route) => route.kind !== "places");
  const selectedRoute = journeyRoutes.find((route) => route.id === selectedRouteId) ?? null;
  const selectedEvent = selectedRoute
    ? selectedRoute.timeline_events?.find((event) => event.id === journeyEventId)
      ?? selectedRoute.timeline_event ?? null
    : null;
  const selectedStop = selectedRoute?.stops?.[selectedStage] ?? null;
  const eraCityPlans = useMemo(
    () => (detail?.id ? CITY_PLANS.filter((plan) => plan.eraId === detail.id) : []),
    [detail?.id],
  );
  const [selectedPlanCity, setSelectedPlanCity] = useState<string | null>(null);
  const cityPlan =
    eraCityPlans.find((plan) => plan.city === selectedPlanCity) ?? eraCityPlans[0] ?? null;
  const baseRef = useRef<AtlasBaseHandle | null>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<Leaflet.Map | null>(null);
  const layerRef = useRef<Leaflet.LayerGroup | null>(null);
  const leafletRef = useRef<typeof Leaflet | null>(null);
  const selectRef = useRef(onSelectPlace);
  selectRef.current = onSelectPlace;
  // Enquadramento inicial é por época: uma vez por eraId, nunca a cada
  // destaque/clique (isso desfaria o zoom que o leitor acabou de dar).
  const fittedEraRef = useRef<string | null>(null);
  const eraBoundsRef = useRef<{ eraId: string; bounds: [number, number][] } | null>(null);

  // Trocar de época começa do zero: camada "hoje" e planta de cidade são
  // escolhas da época anterior e não vazam para a próxima.
  useEffect(() => { setSelectedStage(0); fittedRouteRef.current = null; }, [selectedRouteId]);

  useEffect(() => {
    setModernLayer(false);
    setCityPlanOn(false);
    setSelectedPlanCity(null);
    fittedEraRef.current = null;
  }, [eraId]);

  useEffect(() => {
    if (!eraId) { setDetail(null); setFailed(false); setLoading(false); return; }
    let cancelled = false;
    setLoading(true); setFailed(false);
    fetchEraAtlasDetail(eraId)
      .then((data) => { if (!cancelled) setDetail(data); })
      .catch(() => { if (!cancelled) { setDetail(null); setFailed(true); } })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [eraId]);

  // Inicializa o Leaflet quando o contêiner entra no DOM. Sem eraId o
  // componente renderiza só o aviso (sem contêiner), então um efeito de
  // montagem único rodava com containerRef nulo e nunca tentava de novo:
  // título, botões e legenda apareciam, mas o mapa era um retângulo vazio.
  // Depender de hasEra (não do eraId) cria o mapa na primeira época e o
  // mantém vivo nas trocas de época seguintes.
  const hasEra = Boolean(eraId);
  useEffect(() => {
    if (!hasEra) return;
    let cancelled = false;
    import("leaflet").then((L) => {
      if (cancelled || !containerRef.current || mapRef.current) return;
      leafletRef.current = L;
      const map = L.map(containerRef.current, { scrollWheelZoom: false, zoomControl: false })
        .setView([31.8, 35.2], 7);
      addZoomControlPtBr(L, map);
      baseRef.current = addAtlasBase(L, map);
      layerRef.current = L.layerGroup().addTo(map);
      mapRef.current = map;
      // O painel fica abaixo da linha do tempo: garante o tamanho real do
      // contêiner antes do primeiro desenho/enquadramento.
      map.invalidateSize();
      setMapReady((value) => value + 1);
    }).catch(() => { if (!cancelled) setFailed(true); });
    return () => {
      cancelled = true;
      cityLayerRef.current?.remove();
      cityLayerRef.current = null;
      baseRef.current?.remove();
      baseRef.current = null;
      mapRef.current?.remove();
      mapRef.current = null;
      layerRef.current = null;
    };
  }, [hasEra]);

  useEffect(() => {
    baseRef.current?.setModernLayerVisible(modernLayer);
  }, [modernLayer, mapReady]);

  // Planta esquemática da cidade escolhida da época, sobre o atlas.
  // Trocar de cidade redesenha a planta e voa para ela (cityPlan muda).
  useEffect(() => {
    const L = leafletRef.current; const map = mapRef.current;
    if (!L || !map) return;
    cityLayerRef.current?.remove(); cityLayerRef.current = null;
    if (!cityPlanOn || !cityPlan) return;
    const layer = L.layerGroup().addTo(map); cityLayerRef.current = layer;
    const colors: Record<string,string> = { muralha:"#7c2d12", bairro:"#b7791f", templo:"#92400e", palacio:"#6d28d9", agua:"#0369a1", vale:"#4d7c0f", discutida:"#be123c" };
    for (const area of cityPlan.areas) {
      const shape = L.polygon(area.polygon, { color: colors[area.kind], weight: area.kind==="muralha"?3:2,
        dashArray: area.confidence==="estabelecido" ? undefined : "6 5",
        fillColor: colors[area.kind], fillOpacity: area.kind==="vale"?0.10:0.22 }).addTo(layer);
      shape.bindTooltip(escapeHtml(area.name), { permanent:true, direction:"center", className:"era-atlas-territory-label" });
      shape.bindPopup(`<strong>${escapeHtml(area.name)}</strong><p>Planta esquemática · ${CITY_PLAN_CONFIDENCE_LABEL[area.confidence]}</p><p>${escapeHtml(area.note)}</p>`);
    }
    for (const mark of cityPlan.marks) {
      if (mark.confidence !== "estabelecido") {
        L.circle([mark.lat, mark.lng], { radius: mark.radiusM ?? 150, color:"#be123c", weight:2, dashArray:"5 5", fillColor:"#f43f5e", fillOpacity:0.15 }).addTo(layer);
      }
      L.marker([mark.lat, mark.lng], { icon: L.divIcon({ className:"era-atlas-city-icon",
        html:`<span class="era-atlas-city-pin${mark.confidence==="estabelecido"?" is-firm":" is-approximate"}"></span><span class="era-atlas-city-label">${escapeHtml(mark.name)}</span>`, iconSize:[0,0] }),
        title: mark.name }).addTo(layer)
        .bindPopup(`<strong>${escapeHtml(mark.name)}</strong><p>${CITY_PLAN_CONFIDENCE_LABEL[mark.confidence]}${mark.confidence!=="estabelecido"?" — área provável, não ponto exato":""}</p><p>${escapeHtml(mark.note)}</p>`);
    }
    map.flyTo(cityPlan.center, cityPlan.zoom);
    return () => { layer.remove(); if (cityLayerRef.current===layer) cityLayerRef.current=null; };
  }, [cityPlanOn, cityPlan, mapReady]);

  // (Re)desenha territórios, cidades e rotas quando a época/destaque muda.
  useEffect(() => {
    const L = leafletRef.current;
    const map = mapRef.current;
    const layer = layerRef.current;
    if (!L || !map || !layer) return;
    layer.clearLayers();
    if (!detail) return;

    const bounds: [number, number][] = [];
    const select = (kind: EraAtlasPlaceSelection["kind"], name: string) =>
      selectRef.current?.({
        kind, name,
        timelineEraId: detail.timeline_era_id,
        atlasEraId: detail.id,
      });

    for (const territory of detail.territories ?? []) {
      const polygon = validPoints(territory.polygon);
      if (polygon.length < 3) continue;
      // Com viagem selecionada, quem enquadra é a rota — território da
      // época inteira não pode puxar o mapa de volta ao geral.
      if (!selectedRoute) bounds.push(...polygon);
      const highlighted = highlightedPlaceName === territory.name;
      const shape = L.polygon(polygon, {
        color: territory.color || "#b7791f",
        weight: highlighted ? 3.5 : 2,
        dashArray: "6 5",
        fillColor: territory.color || "#b7791f",
        fillOpacity: selectedRoute ? 0.07 : highlighted ? 0.34 : 0.2,
      }).addTo(layer);
      // No mapa, só o nome do território; "fronteira aproximada" e o resto
      // da ressalva aparecem no clique (popup), não em cada rótulo.
      // Vista filtrada (rota/lugar do evento): só os locais envolvidos
      // ganham rótulo; território vira fundo esmaecido sem nome por cima.
      if (!selectedRoute) {
        shape.bindTooltip(
          escapeHtml(territory.name),
          { permanent: true, direction: "center", className: "era-atlas-territory-label" },
        );
      }
      shape.bindPopup(
        `<strong>${escapeHtml(territory.name)}</strong>` +
        `<p>${escapeHtml(kindLabel(territory.kind))} · fronteira reconstruída de forma aproximada — não é um limite exato.</p>` +
        `<p>Confiança: ${escapeHtml(eraAtlasConfidenceLabel(territory.confidence))}</p>` +
        (territory.note ? `<p>${escapeHtml(territory.note)}</p>` : ""),
      );
      shape.on("click", () => select("territory", territory.name));
    }

    for (const route of detail.routes ?? []) {
      if (selectedRoute && route.id !== selectedRoute.id) continue;
      const points = validPoints(route.points);
      if (points.length < 2) continue;
      // Rota não entra no enquadramento inicial: quem enquadra a época são
      // territórios e cidades resolvidas (senão uma rota longa abre o mapa
      // em Europa/África inteiras em vez da região do período).
      const highlighted = highlightedPlaceName === route.name;
      const line = L.polyline(points, {
        color: "#7c2d12", weight: highlighted ? 5 : 3.5,
        dashArray: "2 7", lineCap: "round",
      }).addTo(layer);
      // Nome da rota só no clique (popup): rótulo permanente sobre a linha
      // polui o mapa e repete o que a legenda já sinaliza como rota.
      line.bindPopup(
        `<strong>${escapeHtml(route.name)}</strong>` +
        `<p>Rota antiga esquemática (tracejado): indica o caminho provável, não o traçado exato de uma estrada.</p>` +
        `<p>Confiança: ${escapeHtml(eraAtlasConfidenceLabel(route.confidence))}</p>` +
        (route.note ? `<p>${escapeHtml(route.note)}</p>` : ""),
      );
      line.on("click", () => select("route", route.name));
      if (selectedRoute && route.id === selectedRoute.id) {
        // Setas no meio de cada trecho: a sequência de onde foi para onde
        // se lê no próprio mapa, sem depender só da numeração.
        for (let index = 0; index < points.length - 1; index += 1) {
          const [lat1, lng1] = points[index];
          const [lat2, lng2] = points[index + 1];
          if (lat1 === lat2 && lng1 === lng2) continue;
          const angle = Math.atan2(lng2 - lng1, lat2 - lat1) * 180 / Math.PI - 90;
          L.marker([(lat1 + lat2) / 2, (lng1 + lng2) / 2], {
            interactive: false, keyboard: false,
            icon: L.divIcon({
              className: "era-atlas-route-arrow-icon",
              html: `<span class="era-atlas-route-arrow" style="transform: rotate(${angle}deg)">➤</span>`,
              iconSize: [0, 0],
            }),
          }).addTo(layer);
        }
        bounds.push(...points);
      }
    }

    if (selectedRoute?.kind === "places") {
      bounds.push(...validPoints(selectedRoute.points));
    }
    if (selectedRoute?.stops?.length) {
      // Só os locais da rota, numerados na ordem do relato. Lugar que
      // se repete (Antioquia na saída e na volta) é um marcador só, com
      // os números das duas passagens; clicar avança entre elas.
      const byPlace = new Map<string, EraAtlasRouteStop[]>();
      for (const stop of selectedRoute.stops) {
        byPlace.set(stop.place_id, [...(byPlace.get(stop.place_id) ?? []), stop]);
      }
      for (const stopsHere of byPlace.values()) {
        const stop = stopsHere[0];
        if (!validLatLng(stop.latitude, stop.longitude)) continue;
        const center: [number, number] = [Number(stop.latitude), Number(stop.longitude)];
        const firm = isFirmConfidence(stop.location_confidence);
        const isCurrent = stopsHere.some((item) => item.order - 1 === selectedStage);
        if (!firm) {
          L.circle(center, {
            radius: 14000, color: "#b7791f", weight: isCurrent ? 3 : 1.8,
            dashArray: "5 5", fillColor: "#f59e0b",
            fillOpacity: isCurrent ? 0.3 : 0.16,
          }).addTo(layer);
        }
        const isPlaces = selectedRoute.kind === "places";
        const numbers = isPlaces
          ? (stop.role === "alternativa_debatida" ? "?" : "●")
          : stopsHere.map((item) => item.order).join("/");
        const marker = L.marker(center, {
          icon: L.divIcon({
            className: "era-atlas-city-icon",
            html:
              `<span class="era-atlas-stop-pin${firm ? "" : " is-approximate"}${isCurrent ? " is-current" : ""}${stop.role === "alternativa_debatida" ? " is-alternative" : ""}">${numbers}</span>` +
              `<span class="era-atlas-city-label">${escapeHtml(stop.name)}</span>`,
            iconSize: [0, 0],
          }),
          keyboard: true,
          title: isPlaces ? stop.name : `${numbers}. ${stop.name}`,
          zIndexOffset: isCurrent ? 1000 : 0,
        }).addTo(layer);
        marker.bindPopup(
          `<strong>${isPlaces ? "" : `${numbers}. `}${escapeHtml(stop.name)}</strong>` +
          stopsHere.map((item) =>
            (item.basis ? `<p><strong>${escapeHtml(item.basis)}</strong></p>` : "") +
            (item.reference ? `<p>${escapeHtml(item.reference)}</p>` : "") +
            (item.note ? `<p>${escapeHtml(item.note)}</p>` : ""),
          ).join("") +
          `<p>Identificação: ${escapeHtml(eraAtlasConfidenceLabel(stop.location_confidence))}` +
          `${firm ? "" : " — o círculo marca a área provável, não um ponto exato."}</p>`,
        );
        marker.on("click", () => {
          const currentIndex = stopsHere.findIndex((item) => item.order - 1 === selectedStage);
          const next = stopsHere[(currentIndex + 1) % stopsHere.length];
          setSelectedStage(next.order - 1);
          select("city", stop.name);
        });
      }
    }

    for (const city of selectedRoute ? [] : detail.cities ?? []) {
      // Unresolved (latitude/longitude null) não ganha marcador nem entra
      // no enquadramento — ver validLatLng.
      if (!validLatLng(city.latitude, city.longitude)) continue;
      const center: [number, number] = [Number(city.latitude), Number(city.longitude)];
      bounds.push(center);
      const confidence = city.confidence ?? city.location_confidence;
      const firm = isFirmConfidence(confidence);
      const highlighted = highlightedPlaceName === city.name;
      if (!firm) {
        // Incerteza nunca vira precisão visual: área provável, não pino exato.
        L.circle(center, {
          radius: 14000, color: "#b7791f", weight: highlighted ? 3 : 1.8,
          dashArray: "5 5", fillColor: "#f59e0b",
          fillOpacity: highlighted ? 0.3 : 0.16,
        }).addTo(layer).on("click", () => select("city", city.name));
      }
      const marker = L.marker(center, {
        icon: L.divIcon({
          className: "era-atlas-city-icon",
          html:
            `<span class="era-atlas-city-pin${firm ? " is-firm" : " is-approximate"}${highlighted ? " is-highlighted" : ""}"></span>` +
            `<span class="era-atlas-city-label">${escapeHtml(city.name)}</span>`,
          iconSize: [0, 0],
        }),
        keyboard: true,
        title: city.name,
      }).addTo(layer);
      marker.bindPopup(
        `<strong>${escapeHtml(city.name)}</strong>` +
        (city.modern_name ? `<p>Hoje: ${escapeHtml(city.modern_name)}</p>` : "") +
        `<p>Identificação: ${escapeHtml(eraAtlasConfidenceLabel(confidence))}` +
        `${firm ? "" : " — o círculo marca a área provável, não um ponto exato."}</p>` +
        (city.note ? `<p>${escapeHtml(city.note)}</p>` : ""),
      );
      marker.on("click", () => select("city", city.name));
    }

    // Tamanho real antes de enquadrar: se o Leaflet mediu o contêiner
    // ainda sem layout final, o fitBounds enquadra errado e o desenho
    // pode ficar fora da área visível.
    map.invalidateSize();
    if (bounds.length) eraBoundsRef.current = { eraId: detail.id, bounds };
    // Abre enquadrado na região do período: fitBounds só aos territórios e
    // cidades resolvidas desta época, uma vez por época. Destaque/clique e
    // a planta ligada não reenquadram (a planta voa para a cidade; o zoom
    // do leitor não é desfeito). Sem bounds válidos, fica a vista do
    // Levante — nunca um enquadramento puxado por coordenada ausente.
    if (selectedRoute && bounds.length && fittedRouteRef.current !== selectedRoute.id) {
      fittedRouteRef.current = selectedRoute.id ?? null;
      // Lugar único (Patmos): fitBounds de um ponto fecha demais e some
      // o contexto; centra com zoom de região.
      const fitSelected = () => {
        if (selectedRoute.kind === "places" && bounds.length === 1) {
          map.setView(bounds[0], 7);
        } else {
          map.fitBounds(bounds, { padding: selectedRoute.kind === "places" ? [55, 55] : [30, 30], maxZoom: 8 });
        }
      };
      fitSelected();
      // O layout muda ao entrar a lista de etapas (mapa estreita): refaz
      // o enquadramento com o tamanho final, senão a rota fica cortada.
      window.setTimeout(() => {
        map.invalidateSize();
        fitSelected();
      }, 380);
    } else if (!selectedRoute && bounds.length && !cityPlanOn && fittedEraRef.current !== detail.id) {
      fittedEraRef.current = detail.id;
      map.fitBounds(bounds, { padding: [26, 26], maxZoom: 9 });
    }
    // O contêiner pode ter acabado de ficar visível (troca de modo/filtro).
    window.setTimeout(() => map.invalidateSize(), 60);
  }, [detail, highlightedPlaceName, mapReady, cityPlanOn, selectedRoute, selectedStage]);

  const stagePanRef = useRef<string>("");
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !selectedRoute || !selectedStop) return;
    const key = `${selectedRoute.id}:${selectedStage}`;
    if (stagePanRef.current === key) return;
    const first = stagePanRef.current === "";
    stagePanRef.current = key;
    if (first) return; // abertura da rota enquadra o trajeto inteiro
    map.panTo([selectedStop.latitude, selectedStop.longitude], { animate: true });
  }, [selectedRoute, selectedStop, selectedStage]);

  // Linha do tempo -> mapa: selecionar o evento filtra só os locais da
  // rota dele. Guarda-chuva com várias rotas: abre a primeira e as demais
  // ficam nas abas, nenhuma escondida. Evento sem rota volta ao mapa
  // geral da época.
  useEffect(() => {
    if (!journeyEventId || !detail) return;
    if (!eventRoutes.length) {
      if (selectedRouteId) chooseRoute(null);
      return;
    }
    if (!eventRoutes.some((route) => route.id === selectedRouteId)) {
      chooseRoute(eventRoutes[0].id ?? null);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [journeyEventId, eventRoutes, detail]);

  function chooseRoute(routeId: string | null) {
    setSelectedRouteId(routeId);
    stagePanRef.current = "";
    writeUrlParams({ viagem: routeId }, "push");
  }

  // Desligar a planta volta à vista da época (em vez de ficar preso no
  // zoom da cidade). Na troca de época o reset também desliga a planta,
  // mas aí os bounds guardados são da época anterior: não reenquadra.
  const wasCityPlanOnRef = useRef(false);
  useEffect(() => {
    const wasOn = wasCityPlanOnRef.current;
    wasCityPlanOnRef.current = cityPlanOn;
    const map = mapRef.current;
    const saved = eraBoundsRef.current;
    if (!wasOn || cityPlanOn || !map || !saved || saved.eraId !== eraId) return;
    map.invalidateSize();
    map.fitBounds(saved.bounds, { padding: [26, 26], maxZoom: 9 });
  }, [cityPlanOn, eraId]);

  if (!eraId) {
    return (
      <p className="era-atlas-empty">
        Ainda não há mapa de atlas para este período. Quando o atlas cobrir
        esta época, o mapa aparece aqui.
      </p>
    );
  }

  return (
    <section className="era-atlas" aria-label={detail ? `Mapa da época: ${detail.title}` : "Mapa da época"}>
      {detail && (
        <header className="era-atlas-head">
          <div>
            <h3>{detail.title}</h3>
            <small>{detail.period_label}</small>
          </div>
          <p>{detail.summary}</p>
        </header>
      )}
      {visibleRoutes.length > 0 && (
        <div className="era-atlas-journeys" role="group"
          aria-label={eventRoutes.length > 1 ? "Locais e rotas deste evento" : "Locais ligados a eventos"}>
          <span className="era-atlas-journeys-label">
            {eventRoutes.length > 1
              ? `Locais/rotas deste evento (${eventRoutes.length})`
              : eventRoutes.length === 1
                ? (eventRoutes[0].kind === "places" ? "Local deste evento" : "Rota deste evento")
                : "Rotas da época"}
          </span>
          <button type="button" aria-pressed={!selectedRoute}
            className={`era-atlas-journey-chip${!selectedRoute ? " is-on" : ""}`}
            onClick={() => chooseRoute(null)}>
            Época inteira
          </button>
          {visibleRoutes.map((route) => (
            <button key={route.id} type="button"
              aria-pressed={selectedRoute?.id === route.id}
              className={`era-atlas-journey-chip${selectedRoute?.id === route.id ? " is-on" : ""}`}
              onClick={() => chooseRoute(route.id ?? null)}>
              {route.short_label ?? route.name}
            </button>
          ))}
        </div>
      )}
      {selectedRoute && selectedEvent && (
        <div className="era-atlas-journey-head">
          <h4>{selectedEvent.title}</h4>
          <p>
            <strong>{selectedEvent.date_label}</strong>
            {" · "}{(selectedEvent.references ?? []).join(" · ")}
          </p>
          {selectedEvent.description && (
            <p>{selectedEvent.description}</p>
          )}
          {eventRoutes.length > 1 && (
            <p>
              Este evento reúne {eventRoutes.length} vistas de mapa — use
              as abas acima para ver cada uma; nenhuma fica escondida.
            </p>
          )}
          <button type="button" className="era-atlas-journey-back"
            onClick={() => chooseRoute(null)}>
            ← Voltar ao atlas geral da época
          </button>
          <p className="era-atlas-journey-note">
            {selectedRoute.kind === "places"
              ? "Só o(s) local(is) deste evento aparecem no mapa: ● é lugar principal ou exemplo nomeado de alcance regional e ? é alternativa debatida, sem linha ligando um ao outro. "
              : "Só os locais desta rota aparecem no mapa, numerados na ordem do relato, com setas de onde foi para onde. "}
            {selectedRoute.note}
          </p>
        </div>
      )}
      <div className="era-atlas-layer-tools">
        <button
          type="button"
          className={`era-atlas-modern-toggle${modernLayer ? " is-on" : ""}`}
          aria-pressed={modernLayer}
          aria-label={`Camada de hoje (mapa moderno): ${modernLayer ? "ligada" : "desligada"}`}
          title="Mapa moderno sobre a base da época, só para comparação"
          onClick={() => setModernLayer((value) => !value)}
        >
          Hoje
        </button>
        {/* Plantas como chips curtos num seletor único: uma planta por vez;
            clicar na chip ativa desliga, clicar noutra troca de cidade. */}
        {eraCityPlans.length > 0 && (
          <span className="era-atlas-city-plan-choices" role="group" aria-label="Planta de cidade nesta época">
            <span aria-hidden="true">Planta:</span>
            {eraCityPlans.map((plan) => {
              const active = cityPlanOn && cityPlan?.city === plan.city;
              return (
                <button
                  key={`${plan.city}-${plan.eraId}`}
                  type="button"
                  className={`era-atlas-modern-toggle${active ? " is-on" : ""}`}
                  aria-pressed={active}
                  aria-label={`Planta de ${plan.city} nesta época: ${active ? "ligada" : "desligada"}`}
                  title={`Planta de ${plan.city} nesta época`}
                  onClick={() => {
                    if (active) setCityPlanOn(false);
                    else { setSelectedPlanCity(plan.city); setCityPlanOn(true); }
                  }}
                >
                  {plan.city}
                </button>
              );
            })}
          </span>
        )}
      </div>
      <div className={selectedRoute ? "era-atlas-journey-layout" : undefined}>
      <div className="era-atlas-frame">
        <div ref={containerRef} className="era-atlas-map" />
        {loading && <p className="era-atlas-overlay">Carregando o mapa desta época…</p>}
        {failed && !loading && (
          <p className="era-atlas-overlay" role="status">
            O mapa desta época não pôde ser carregado agora. Tente de novo
            em instantes.
          </p>
        )}
      </div>
      {selectedRoute?.stops && selectedStop && (
        <aside className="era-atlas-stages" aria-label={selectedRoute.kind === "places" ? `Locais: ${selectedRoute.name}` : `Etapas: ${selectedRoute.name}`}>
          <div className="era-atlas-stage-current" aria-live="polite">
            <span className="era-atlas-stage-count">
              {selectedRoute.kind === "places"
                ? (selectedStop.basis ?? "Local do evento")
                : `Etapa ${selectedStop.order} de ${selectedRoute.stops.length}`}
            </span>
            <h4>{selectedRoute.kind === "places" ? selectedStop.name : `${selectedStop.order}. ${selectedStop.name}`}</h4>
            {selectedRoute.kind !== "places" && (
            <p className="era-atlas-stage-route">
              {selectedStage > 0
                ? `${selectedRoute.stops[selectedStage - 1].name} → ${selectedStop.name}`
                : `Partida: ${selectedStop.name}`}
              {selectedStage < selectedRoute.stops.length - 1
                ? ` → depois, ${selectedRoute.stops[selectedStage + 1].name}` : " · fim da rota"}
            </p>)}
            {selectedStop.reference && <p><strong>{selectedStop.reference}</strong></p>}
            {selectedStop.note && <p>{selectedStop.note}</p>}
            <p className="era-atlas-stage-meta">
              Identificação: {eraAtlasConfidenceLabel(selectedStop.location_confidence)}
              {selectedStop.modern_name ? ` · hoje: ${selectedStop.modern_name}` : ""}
              {!isFirmConfidence(selectedStop.location_confidence)
                ? " · círculo = área provável, não ponto exato" : ""}
            </p>
            <div className="era-atlas-stage-nav">
              <button type="button" disabled={selectedStage === 0}
                onClick={() => setSelectedStage((value) => Math.max(0, value - 1))}>
                {selectedRoute.kind === "places" ? "← Local anterior" : "← Anterior"}
              </button>
              <button type="button" disabled={selectedStage >= selectedRoute.stops.length - 1}
                onClick={() => setSelectedStage((value) => Math.min((selectedRoute.stops?.length ?? 1) - 1, value + 1))}>
                {selectedRoute.kind === "places" ? "Próximo local →" : "Próxima →"}
              </button>
            </div>
          </div>
          <ol className="era-atlas-stage-list">
            {selectedRoute.stops.map((stop, index) => (
              <li key={`${stop.place_id}-${stop.order}`}>
                <button type="button"
                  aria-current={index === selectedStage ? "step" : undefined}
                  className={index === selectedStage ? "is-current" : undefined}
                  onClick={() => setSelectedStage(index)}>
                  <span className="era-atlas-stage-number">{selectedRoute.kind === "places" ? (stop.role === "alternativa_debatida" ? "?" : "●") : stop.order}</span>
                  <span>
                    <strong>{stop.name}</strong>
                    {selectedRoute.kind === "places" && stop.basis && <small>{stop.basis}</small>}
                    {stop.reference && <small>{stop.reference}</small>}
                  </span>
                </button>
              </li>
            ))}
          </ol>
        </aside>
      )}
      </div>
      {detail && (
        <>
          {/* Legenda enxuta: nome do território uma vez, sem sufixo repetido
              nem parêntese dentro de parêntese — tipo de território e
              ressalva de fronteira ficam no clique de cada lugar. */}
          <div className="era-atlas-legend" aria-label="Legenda do mapa da época">
            {(detail.territories ?? []).map((territory) => (
              <span key={territory.name} className="era-atlas-legend-item">
                <i className="era-atlas-swatch" style={{ background: territory.color || "#b7791f" }} />
                {territory.name}
              </span>
            ))}
            {(detail.routes ?? []).length > 0 && (
              <span className="era-atlas-legend-item">
                <i className="era-atlas-swatch is-route" /> rota antiga
              </span>
            )}
            <span className="era-atlas-legend-item">
              <i className="era-atlas-swatch is-city" /> cidade bem estabelecida
            </span>
            <span className="era-atlas-legend-item">
              <i className="era-atlas-swatch is-area" /> área provável
            </span>
          </div>
          {(detail.uncertainty_note || (detail.sources ?? []).length > 0
            || (cityPlanOn && cityPlan)) && (
            <details className="era-atlas-uncertainty">
              <summary>Incerteza e fontes</summary>
              {cityPlanOn && cityPlan && (
                <p>
                  <strong>{cityPlan.title}</strong> ({cityPlan.periodLabel}). {cityPlan.summary}{" "}
                  Planta esquemática aproximada, baseada em arqueologia publicada — muralhas e bairros
                  tracejados são reconstrução, áreas rosadas são localização discutida. Fontes: {cityPlan.sources.join("; ")}.
                </p>
              )}
              {detail.uncertainty_note && (
                <p><strong>Incerteza:</strong> {detail.uncertainty_note}</p>
              )}
              {(detail.sources ?? []).length > 0 && (
                <p className="era-atlas-sources">
                  <strong>Fontes do mapa:</strong>{" "}
                  {detail.sources.map((source, index) => (
                    <span key={`${source.label}-${index}`}>
                      {index > 0 && " · "}
                      {source.url
                        ? <a href={source.url} target="_blank" rel="noreferrer">{source.label}</a>
                        : source.label}
                    </span>
                  ))}
                </p>
              )}
            </details>
          )}
          <p className="era-atlas-hint">
            {hint ?? "Clique num território, cidade ou rota para focar esta época na linha do tempo."}
          </p>
        </>
      )}
    </section>
  );
}

/* ------------------------------------------- edição do mapa (editorial) */

/**
 * MODO EDIÇÃO — correção de ponto do mapa do estudo:
 *   PATCH /api/v1/admin/images/maps/{map_id}/locations/{location_id}
 *   body: { name, confidence, latitude, longitude }
 * O backend cria uma NOVA proposta de mapa em estado pendente (a correção
 * NÃO altera o mapa aprovado/publicado nem vai ao ar sozinha; em estudo
 * publicado ela nasce numa revisão de trabalho fora do ar) e registra a
 * correção manual na proveniência/auditoria. A aprovação continua separada,
 * por outra pessoa, via POST .../maps/{map_id}/review. Salvar vários pontos
 * encadeia o map_id devolvido: as correções acumulam numa proposta só.
 */
const MAP_POINT_CORRECTION_ENDPOINT =
  "/api/v1/admin/images/maps/{map_id}/locations/{location_id}";

export type MapEditLocation = {
  id?: string | number | null;
  name?: string | null;
  modern_name?: string | null;
  latitude: number;
  longitude: number;
  confidence?: string | null;
  note?: string | null;
  visit_order?: number | null;
};

type EditablePoint = {
  key: string;
  locationId: string;
  name: string;
  modernName: string;
  confidence: string;
  latitude: number;
  longitude: number;
  note: string;
  visitOrder: number | null;
};

const EDITABLE_CONFIDENCES = [
  { value: "high", label: "Bem estabelecida (pino firme)" },
  { value: "approximate", label: "Aproximada (área provável)" },
  { value: "disputed", label: "Debatida (área provável)" },
  { value: "symbolic", label: "Simbólica (marcador de região)" },
];

function toEditablePoints(locations: MapEditLocation[]): EditablePoint[] {
  return locations
    .filter((location) => validLatLng(location.latitude, location.longitude))
    .map((location, index) => ({
      key: String(location.id ?? location.name ?? index),
      locationId: String(location.id ?? location.name ?? index),
      name: String(location.name || "Localidade"),
      modernName: String(location.modern_name || ""),
      confidence: EDITABLE_CONFIDENCES.some((option) => option.value === location.confidence)
        ? String(location.confidence)
        : "approximate",
      latitude: Number(location.latitude),
      longitude: Number(location.longitude),
      note: String(location.note || ""),
      visitOrder: Number.isInteger(location.visit_order) ? Number(location.visit_order) : null,
    }));
}

export function MapEditPanel({
  mapId,
  locations,
  studyPublished,
  mapStatus,
}: {
  mapId: number;
  locations: MapEditLocation[];
  studyPublished: boolean;
  mapStatus: string;
}) {
  const original = useMemo(() => toEditablePoints(locations), [locations]);
  const [points, setPoints] = useState<EditablePoint[]>(original);
  // Baseline = último estado salvo no servidor; "alterado" é o que difere dele.
  const [baseline, setBaseline] = useState<EditablePoint[]>(original);
  const [selectedKey, setSelectedKey] = useState<string | null>(original[0]?.key ?? null);
  const [savedProposal, setSavedProposal] = useState<
    { mapId: number; at: string; count: number } | null
  >(null);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState("");
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<Leaflet.Map | null>(null);
  const layerRef = useRef<Leaflet.LayerGroup | null>(null);
  const leafletRef = useRef<typeof Leaflet | null>(null);
  const [modernLayer, setModernLayer] = useState(false);
  const baseRef = useRef<AtlasBaseHandle | null>(null);
  const fittedRef = useRef(false);
  const pointsRef = useRef(points);
  pointsRef.current = points;

  const selected = points.find((point) => point.key === selectedKey) ?? null;
  const changed = points.filter((point) => {
    const before = baseline.find((item) => item.key === point.key);
    return before && (before.name !== point.name
      || before.confidence !== point.confidence
      || Math.abs(before.latitude - point.latitude) > 1e-9
      || Math.abs(before.longitude - point.longitude) > 1e-9);
  });

  function updatePoint(key: string, patch: Partial<EditablePoint>) {
    setPoints((current) => current.map((point) =>
      point.key === key ? { ...point, ...patch } : point));
  }

  useEffect(() => {
    let cancelled = false;
    import("leaflet").then((L) => {
      if (cancelled || !containerRef.current || mapRef.current) return;
      leafletRef.current = L;
      const map = L.map(containerRef.current, { scrollWheelZoom: false, zoomControl: false })
        .setView([31.8, 35.2], 7);
      addZoomControlPtBr(L, map);
      baseRef.current = addAtlasBase(L, map);
      layerRef.current = L.layerGroup().addTo(map);
      mapRef.current = map;
      drawPoints();
    }).catch(() => { if (!cancelled) setSaveError("Não foi possível carregar o mapa de edição."); });
    return () => {
      cancelled = true;
      baseRef.current?.remove();
      baseRef.current = null;
      mapRef.current?.remove();
      mapRef.current = null;
      layerRef.current = null;
    };
    // drawPoints lê o estado mais recente via pointsRef.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function drawPoints() {
    const L = leafletRef.current;
    const map = mapRef.current;
    const layer = layerRef.current;
    if (!L || !map || !layer) return;
    layer.clearLayers();
    const current = pointsRef.current;
    for (const point of current) {
      const center: [number, number] = [point.latitude, point.longitude];
      let area: Leaflet.Circle | null = null;
      if (!isFirmConfidence(point.confidence)) {
        area = L.circle(center, {
          radius: 14000, color: "#b7791f", weight: 1.8, dashArray: "5 5",
          fillColor: "#f59e0b", fillOpacity: 0.16,
        }).addTo(layer);
      }
      const marker = L.marker(center, {
        draggable: true,
        keyboard: true,
        title: `${point.name} — arraste para corrigir a posição`,
        icon: L.divIcon({
          className: "map-edit-icon",
          html:
            `<span class="map-edit-pin${point.key === selectedKey ? " is-selected" : ""}">` +
            `${point.visitOrder ?? "•"}</span>` +
            `<span class="map-edit-pin-label">${escapeHtml(point.name)}</span>`,
          iconSize: [0, 0],
        }),
      }).addTo(layer);
      marker.on("click", () => setSelectedKey(point.key));
      marker.on("drag", () => {
        const latLng = marker.getLatLng();
        area?.setLatLng(latLng);
      });
      marker.on("dragend", () => {
        const latLng = marker.getLatLng();
        setSelectedKey(point.key);
        updatePoint(point.key, { latitude: latLng.lat, longitude: latLng.lng });
      });
    }
    if (current.length && !fittedRef.current) {
      fittedRef.current = true;
      map.fitBounds(
        current.map((point) => [point.latitude, point.longitude] as [number, number]),
        { padding: [30, 30], maxZoom: 9 },
      );
    }
    window.setTimeout(() => map.invalidateSize(), 60);
  }

  // Redesenha ao trocar seleção/confiança/nome/posição salva. Durante o
  // arrasto o estado só muda no dragend, então incluir coordenadas aqui não
  // interrompe o arrasto — e faz "descartar" devolver o pino ao lugar.
  useEffect(() => {
    baseRef.current?.setModernLayerVisible(modernLayer);
  }, [modernLayer]);

  const drawSignature = points
    .map((point) => `${point.key}:${point.name}:${point.confidence}`
      + `:${point.latitude.toFixed(6)}:${point.longitude.toFixed(6)}`)
    .join("|");
  useEffect(() => { drawPoints(); }, [drawSignature, selectedKey]); // eslint-disable-line react-hooks/exhaustive-deps

  async function saveCorrections() {
    setSaveError("");
    setSaving(true);
    try {
      // Encadeia o map_id devolvido: o primeiro PATCH cria a proposta
      // pendente e os seguintes acumulam nela, em vez de empilhar propostas
      // parciais. Salvar de novo depois de editar mais continua na mesma
      // proposta enquanto ela estiver pendente.
      let currentMapId = savedProposal?.mapId ?? mapId;
      for (const point of changed) {
        const response = await apiFetch(
          MAP_POINT_CORRECTION_ENDPOINT
            .replace("{map_id}", String(currentMapId))
            .replace("{location_id}", encodeURIComponent(point.locationId)),
          {
            method: "PATCH",
            body: JSON.stringify({
              name: point.name.trim(),
              confidence: point.confidence,
              latitude: point.latitude,
              longitude: point.longitude,
            }),
          },
        );
        const data = await response.json().catch(() => null);
        if (!response.ok) {
          throw new Error(
            (data && typeof data.detail === "string" && data.detail)
            || "O servidor recusou a correção.",
          );
        }
        if (data && Number.isFinite(Number(data.map_id))) {
          currentMapId = Number(data.map_id);
        }
      }
      // Ponto sem id é localizado pelo nome: se ele foi renomeado, o próximo
      // salvamento precisa procurar pelo nome novo dentro da proposta.
      const savedPoints = points.map((point) => {
        const before = baseline.find((item) => item.key === point.key);
        return before && point.locationId === before.name
          ? { ...point, locationId: point.name.trim() }
          : point;
      });
      setPoints(savedPoints);
      setBaseline(savedPoints);
      setSavedProposal({
        mapId: currentMapId,
        at: new Date().toLocaleTimeString("pt-BR"),
        count: (savedProposal?.count ?? 0) + changed.length,
      });
    } catch (reason) {
      setSaveError(reason instanceof Error ? reason.message : "Falha ao salvar a correção.");
    } finally {
      setSaving(false);
    }
  }

  if (!original.length) {
    return (
      <p className="map-edit-empty">
        Este mapa não tem pontos com coordenadas verificadas para editar.
        Gere uma nova proposta de mapa para obter pontos editáveis.
      </p>
    );
  }

  return (
    <section className="map-edit" aria-label="Edição dos pontos do mapa">
      <p className="map-edit-rule" role="note">
        {studyPublished
          ? "Estudo publicado: corrigir ou regenerar o mapa não vai ao ar sozinho. "
            + "A revisão publicada continua fixada; a correção nasce como proposta "
            + "e só entra depois de aprovação separada e republicação."
          : "Correção de mapa não vai ao ar sozinha: ela vira proposta e precisa "
            + "da aprovação separada de outra pessoa, como o mapa gerado."}
        {mapStatus === "approved" && " Este mapa já está aprovado — a correção não altera o mapa aprovado."}
      </p>
      <p className="map-edit-hint">
        Arraste o pino (ou a área provável) para corrigir a posição e ajuste a
        identificação ao lado. Pino firme só para localização bem estabelecida;
        aproximada, debatida ou simbólica continua sendo área, nunca ponto exato.
      </p>
      <div className="map-edit-layer-tools">
        <button
          type="button"
          className={`map-edit-modern-toggle${modernLayer ? " is-on" : ""}`}
          aria-pressed={modernLayer}
          onClick={() => setModernLayer((value) => !value)}
        >
          Camada “hoje” (mapa moderno): {modernLayer ? "ligada" : "desligada"}
        </button>
        <span>Edite sobre a base de atlas; ligue o mapa de hoje só para conferir a posição atual.</span>
      </div>
      <div className="map-edit-layout">
        <div className="map-edit-frame">
          <div ref={containerRef} className="map-edit-map" />
        </div>
        <div className="map-edit-side">
          <div className="map-edit-point-list" role="listbox" aria-label="Pontos do mapa">
            {points.map((point) => (
              <button
                key={point.key}
                type="button"
                role="option"
                aria-selected={point.key === selectedKey}
                className={`map-edit-point${point.key === selectedKey ? " is-selected" : ""}`}
                onClick={() => setSelectedKey(point.key)}
              >
                <strong>{point.visitOrder ? `${point.visitOrder}. ` : ""}{point.name}</strong>
                <small>
                  {eraAtlasConfidenceLabel(point.confidence)}
                  {changed.some((item) => item.key === point.key) ? " · corrigido (não salvo)" : ""}
                </small>
              </button>
            ))}
          </div>
          {selected && (
            <div className="map-edit-form">
              <label>
                Identificação (nome do lugar)
                <input
                  type="text"
                  value={selected.name}
                  onChange={(event) => updatePoint(selected.key, { name: event.target.value })}
                />
              </label>
              {selected.modernName && (
                <p className="map-edit-modern">Nome moderno no catálogo: {selected.modernName}</p>
              )}
              <label>
                Confiança da identificação
                <select
                  value={selected.confidence}
                  onChange={(event) => updatePoint(selected.key, { confidence: event.target.value })}
                >
                  {EDITABLE_CONFIDENCES.map((option) => (
                    <option key={option.value} value={option.value}>{option.label}</option>
                  ))}
                </select>
              </label>
              <p className="map-edit-coords">
                Posição atual: {selected.latitude.toFixed(5)}, {selected.longitude.toFixed(5)}
                {" "}(arraste o pino no mapa para corrigir)
              </p>
              {selected.note && <p className="map-edit-note">{selected.note}</p>}
            </div>
          )}
          <div className="map-edit-actions">
            <button
              type="button"
              className="secondary-action"
              disabled={!changed.length || saving}
              onClick={saveCorrections}
            >
              {saving
                ? "Salvando correção…"
                : changed.length
                  ? `Salvar correção (${changed.length} ponto${changed.length > 1 ? "s" : ""})`
                  : "Salvar correção"}
            </button>
            <button
              type="button"
              className="secondary-action"
              disabled={!changed.length || saving}
              onClick={() => { setPoints(baseline); setSaveError(""); }}
            >
              Descartar correções não salvas
            </button>
          </div>
          {savedProposal && !changed.length && (
            <p className="map-edit-proposal-saved" role="status">
              Correção salva às {savedProposal.at} como proposta de mapa
              #{savedProposal.mapId}, aguardando aprovação separada de outra
              pessoa. O mapa aprovado/publicado não foi alterado
              {studyPublished
                ? " e a revisão publicada continua fixada: mesmo aprovada, a "
                  + "proposta só entra no ar na republicação do estudo."
                : "."}
            </p>
          )}
          {saveError && <p className="map-edit-error" role="alert">{saveError}</p>}
          {changed.length > 0 && (
            <details className="map-edit-payload">
              <summary>Correção que será enviada ao salvar</summary>
              <pre>{JSON.stringify(changed.map((point) => ({
                map_id: savedProposal?.mapId ?? mapId,
                location_id: point.locationId,
                name: point.name,
                confidence: point.confidence,
                latitude: Number(point.latitude.toFixed(6)),
                longitude: Number(point.longitude.toFixed(6)),
              })), null, 2)}</pre>
              <p>
                Ao salvar, o servidor cria (ou acumula numa) proposta de mapa
                pendente de aprovação separada, sem tocar no mapa aprovado, e
                registra a correção na proveniência.
              </p>
            </details>
          )}
        </div>
      </div>
    </section>
  );
}
