"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { labelWidthPercent, packAlternating } from "@/lib/timeline-layout";
import { apiFetch } from "@/lib/api";
import { readUrlParam, writeUrlParams } from "@/lib/url-state";
import {
  EraAtlasMap,
  fetchEraAtlasSummaries,
  type EraAtlasPlaceSelection,
  type EraAtlasSummary,
} from "@/components/maps/era-atlas-map";
import {
  TimelineEventDetail,
  type TimelineEventDetailData,
} from "@/components/timeline/timeline-event-detail";
import {
  TimelinePersonDetail,
  type TimelinePersonDetailData,
} from "@/components/timeline/timeline-person-detail";

type TimelineMode = "compact" | "detailed" | "graphical";
type TimelineItem = {
  id: string; era_id: string; order?: number; record_type?: string; name?: string; title?: string; description?: string;
  role?: string; note?: string; references?: string[]; sources?: string[];
  date_label?: string; year?: number | null; sequence_order?: number;
  sequence_start?: number; sequence_end?: number; start_year?: number; end_year?: number;
  category?: string; kingdom?: string; ministry_region?: string; genealogical_group?: string;
  precision?: string; lifespan_years?: number; chronology_basis?: string; end_kind?: string;
  historical_figures?: { name: string; role?: string; references?: string }[];
  chronology_steps?: { label: string; duration?: string; basis?: string; note?: string }[];
  dating_explanation?: string; historical_context_note?: string;
  detail?: TimelineEventDetailData;
  person_detail?: TimelinePersonDetailData;
};
type TimelineEra = { id: string; title: string; period: string; description?: string; axis_mode?: "year" | "sequence" | "relative_year" };
type TimelineData = { eras: TimelineEra[]; events: TimelineItem[]; spans: TimelineItem[]; dating_note?: string; version?: string };
type Segment = { id: string; title: string; period: string; description?: string; eraIds: string[]; index: number; left: number; width: number };

const PROPHET_REGIONS: Record<string, string> = {
  north: "Profetas — Reino do Norte",
  south: "Profetas — Reino do Sul",
  both: "Profetas — Norte e Sul",
  united: "Profetas — monarquia unida",
  exile: "Profetas — exílio",
  foreign: "Profetas — outros povos",
};
const REGION_LABELS: Record<string, string> = {
  north: "Reino do Norte (Israel)", south: "Reino do Sul (Judá)", both: "Israel e Judá",
  united: "Monarquia unida", exile: "Comunidade no exílio", foreign: "Outros povos",
};
const GENEALOGY_ERA_ID = "genealogias";
function isCompositionItem(item: TimelineItem) { return item.id.startsWith("nt-"); }
function isHistoricalContextItem(item: TimelineItem) { return item.record_type === "historical_context"; }
// Períodos posteriores ao Novo Testamento: os registros são história da
// Igreja (concílios, Reforma, missões...), não acontecimentos bíblicos —
// mesmo quando citam uma referência bíblica relacionada.
const POST_BIBLICAL_ERA_IDS = new Set(["igreja_antiga", "medieval", "reforma", "pos_reforma", "moderna", "contemporanea"]);
function isChurchHistoryItem(item: TimelineItem) { return POST_BIBLICAL_ERA_IDS.has(item.era_id); }
function itemKindLabel(item: TimelineItem) {
  if (isCompositionItem(item)) return "Composição do texto";
  if (isChurchHistoryItem(item)) return "História da Igreja";
  if (isHistoricalContextItem(item)) return "Contexto histórico / arqueológico";
  return "Acontecimento bíblico";
}
function itemKindClass(item: TimelineItem) {
  if (isCompositionItem(item)) return "is-composition";
  if (isChurchHistoryItem(item)) return "is-church-history";
  if (isHistoricalContextItem(item)) return "is-historical-context";
  return "is-biblical-event";
}

// Rótulo curto de referência do período para chips e faixa de épocas:
// a parte antes do ";" (anos ou passagem), sem a ressalva longa. Período
// só descritivo e comprido (ex.: Israel no Egito) não ganha chip de anos —
// inventar data onde a cronologia não fixa nenhuma seria pior que omitir.
function shortPeriodLabel(period: string) {
  const head = period.split(";")[0].trim();
  return head.length <= 30 ? head : "";
}
function formatCursorYear(value: number) {
  const year = Math.round(value);
  if (year < 0) return `≈ ${Math.abs(year)} a.C.`;
  if (year === 0) return "≈ virada da era";
  return `≈ ${year} d.C.`;
}



function itemRange(item: TimelineItem, mode: string) {
  if (mode === "sequence") {
    const point = item.sequence_order;
    return {
      start: typeof item.sequence_start === "number" ? item.sequence_start : point,
      end: typeof item.sequence_end === "number" ? item.sequence_end : point,
      point,
    };
  }
  const point = item.year;
  return {
    start: typeof item.start_year === "number" ? item.start_year : point,
    end: typeof item.end_year === "number" ? item.end_year : point,
    point,
  };
}

export function TimelineExplorer() {
  const [data, setData] = useState<TimelineData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [mode, setMode] = useState<TimelineMode>("graphical");
  const [selected, setSelected] = useState<TimelineItem | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [eventsSegmentId, setEventsSegmentId] = useState<string | null>(null);
  const [focusedEraId, setFocusedEraId] = useState<string | null>(null);
  const [cursor, setCursor] = useState(0);
  const [filters, setFilters] = useState({ events: true, rulers: true, prophets: true, empires: true, other: true });
  // Atlas por épocas: resumos do backend, sub-época escolhida (chips) e
  // destaque vindo do clique num lugar do mapa (sincronia inversa).
  const [atlasEras, setAtlasEras] = useState<EraAtlasSummary[] | null>(null);
  const [atlasFailed, setAtlasFailed] = useState(false);
  const [selectedAtlasId, setSelectedAtlasId] = useState<string | null>(null);
  const [atlasHighlight, setAtlasHighlight] = useState<string | null>(null);
  const [atlasNotice, setAtlasNotice] = useState<{ text: string; segmentId: string } | null>(null);
  // Aviso quando o período pedido não tem mapa de atlas e mostramos a época
  // mais próxima que tem (ex.: mundo primevo -> patriarcas).
  const [atlasRedirect, setAtlasRedirect] = useState<{ text: string; segmentId: string } | null>(null);
  const atlasSectionRef = useRef<HTMLElement | null>(null);
  const eventsDialogRef = useRef<HTMLElement | null>(null);
  const eventsOpenerRef = useRef<HTMLElement | null>(null);
  useEffect(() => {
    if (!eventsSegmentId) return;
    eventsOpenerRef.current = document.activeElement as HTMLElement | null;
    const dialog = eventsDialogRef.current;
    const focusables = () => Array.from(
      dialog?.querySelectorAll<HTMLElement>("button:not([disabled])") ?? []);
    focusables()[0]?.focus();
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") { setEventsSegmentId(null); return; }
      if (event.key !== "Tab") return;
      const items = focusables();
      if (!items.length) return;
      const first = items[0]; const last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      eventsOpenerRef.current?.focus?.();
    };
  }, [eventsSegmentId]);
  const graphScrollRef = useRef<HTMLDivElement | null>(null);
  const compactScrollRef = useRef<HTMLDivElement | null>(null);
  const [showBackToTop, setShowBackToTop] = useState(false);
  useEffect(() => {
    const onScroll = () => setShowBackToTop(window.scrollY > 700);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    apiFetch("/api/v1/timeline")
      .then(async (response) => {
        if (!response.ok) throw new Error("Não foi possível carregar a cronologia.");
        return response.json();
      })
      .then((result) => {
        setData(result);
        // Busca vinda de outra referência (ex.: ficha da árvore genealógica):
        // abre já procurando a pessoa, sem obrigar a digitar de novo.
        const requestedSearch = new URLSearchParams(window.location.search).get("busca");
        if (requestedSearch) setSearchQuery(requestedSearch);
        const requested = new URLSearchParams(window.location.search).get("periodo");
        if (requested) {
          const requestedEra = requested === GENEALOGY_ERA_ID ? "origens" : requested;
          const eraIndex = result.eras.filter((era: TimelineEra) => era.id !== GENEALOGY_ERA_ID).findIndex((era: TimelineEra) => era.id === requestedEra);
          if (eraIndex >= 0) setCursor(eraIndex * 1000 + 500);
        }
      })
      .catch((reason) => setError(reason instanceof Error ? reason.message : "Falha ao carregar a linha do tempo."))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    let cancelled = false;
    fetchEraAtlasSummaries()
      .then((eras) => { if (!cancelled) setAtlasEras(eras); })
      .catch(() => { if (!cancelled) setAtlasFailed(true); });
    return () => { cancelled = true; };
  }, []);

  // Gênesis 5 e 11 é uma camada de cálculo relativo sobre o mesmo bloco primevo,
  // não um período posterior aos acontecimentos de Gênesis 1–11.
  const segments = useMemo<Segment[]>(() => {
    if (!data) return [];
    const sourceEras = data.eras.filter((era) => era.id !== GENEALOGY_ERA_ID);
    const grouped = sourceEras.map((era) => ({
      era,
      eraIds: era.id === "origens" && data.eras.some((item) => item.id === GENEALOGY_ERA_ID)
        ? ["origens", GENEALOGY_ERA_ID] : [era.id],
    }));
    const count = grouped.length || 1;
    return grouped.map(({ era, eraIds }, index) => ({
      id: era.id,
      title: era.id === "origens" && eraIds.includes(GENEALOGY_ERA_ID) ? "Mundo primevo e genealogias" : era.title,
      period: era.id === "origens" && eraIds.includes(GENEALOGY_ERA_ID) ? "Gênesis 1–11" : era.period,
      description: era.description,
      eraIds,
      index,
      left: index / count * 100,
      width: 100 / count,
    }));
  }, [data]);

  const eraById = useMemo(() => new Map((data?.eras ?? []).map((era) => [era.id, era])), [data]);
  const segmentByEraId = useMemo(() => {
    const map = new Map<string, Segment>();
    segments.forEach((segment) => segment.eraIds.forEach((id) => map.set(id, segment)));
    return map;
  }, [segments]);

  const appliedUrlEraRef = useRef(false);
  useEffect(() => {
    if (appliedUrlEraRef.current || !atlasEras || !segments.length) return;
    const era = atlasEras.find((item) => item.id === readUrlParam("epoca"));
    if (!era) { appliedUrlEraRef.current = true; return; }
    const segment = segmentByEraId.get(era.timeline_era_id)
      ?? segments.find((item) => item.id === era.timeline_era_id);
    appliedUrlEraRef.current = true;
    if (segment) {
      setFocusedEraId(segment.id);
      setCursor(segment.index * 1000 + 500);
      setSelectedAtlasId(era.id);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [atlasEras, segments]);

  const scaleByEra = useMemo(() => {
    const map = new Map<string, { min: number; max: number; mode: string }>();
    if (!data) return map;
    for (const era of data.eras) {
      const axis = era.axis_mode ?? "year";
      const items = [
        ...(data.spans ?? []).filter((item) => item.era_id === era.id),
        ...(data.events ?? []).filter((item) => item.era_id === era.id),
      ];
      const values = items.flatMap((item) => {
        const range = itemRange(item, axis);
        return [range.start, range.end, range.point].filter((value): value is number => typeof value === "number" && Number.isFinite(value));
      });
      map.set(era.id, { min: values.length ? Math.min(...values) : 0, max: values.length ? Math.max(...values) : 1, mode: axis });
    }
    return map;
  }, [data]);

  const positionOf = (item: TimelineItem, isEvent = false) => {
    const segment = segmentByEraId.get(item.era_id);
    const scale = scaleByEra.get(item.era_id);
    if (!segment || !scale) return { left: 0, width: 0, center: 0 };
    const range = itemRange(item, scale.mode);
    const from = isEvent ? range.point : range.start;
    const to = isEvent ? range.point : range.end;
    if (typeof from !== "number" || typeof to !== "number") {
      if (isEvent && data) {
        const eraEvents = data.events.filter((entry) => entry.era_id === item.era_id).sort((a, b) => (a.order ?? 0) - (b.order ?? 0));
        const eventIndex = eraEvents.findIndex((entry) => entry.id === item.id);
        const local = (eventIndex + 1) / (eraEvents.length + 1);
        const left = segment.left + local * segment.width;
        return { left, width: 0, center: left };
      }
      return { left: segment.left, width: 0, center: segment.left };
    }
    const span = Math.max(1, scale.max - scale.min);
    const localLeft = Math.max(0, Math.min(1, (from - scale.min) / span));
    const localRight = Math.max(localLeft, Math.min(1, (to - scale.min) / span));
    const left = segment.left + localLeft * segment.width;
    const width = Math.max(0.12, (localRight - localLeft) * segment.width);
    return { left, width, center: left + width / 2 };
  };

  const allSpans = data?.spans ?? [];
  const allEvents = data?.events ?? [];
  const sortedEvents = useMemo(() => [...allEvents].sort((a, b) => {
    const pa = positionOf(a, true).center;
    const pb = positionOf(b, true).center;
    return pa - pb;
  }), [data, segments, scaleByEra]);
  const selectedEraForCursor = segments.length ? Math.min(segments.length - 1, Math.floor(cursor / 1000)) : 0;
  const activeSegment = segments[selectedEraForCursor];
  const localCursor = Math.max(0, Math.min(1, (cursor - selectedEraForCursor * 1000) / 1000));
  const activeEraIds = activeSegment?.eraIds ?? [];
  // Ano aproximado do ponto atual, só quando o período tem eixo de anos
  // históricos; sequência narrativa e anos relativos não viram data a.C./d.C.
  const cursorYearEraId = activeEraIds.find((id) => (eraById.get(id)?.axis_mode ?? "year") === "year");
  const cursorYearScale = cursorYearEraId ? scaleByEra.get(cursorYearEraId) : undefined;
  const cursorYearLabel = cursorYearScale
    ? formatCursorYear(cursorYearScale.min + localCursor * Math.max(1, cursorYearScale.max - cursorYearScale.min))
    : "";
  const cursorActiveSpans = allSpans.filter((item) => {
    if (!activeEraIds.includes(item.era_id)) return false;
    const scale = scaleByEra.get(item.era_id);
    if (!scale) return false;
    const value = scale.min + localCursor * Math.max(1, scale.max - scale.min);
    const range = itemRange(item, scale.mode);
    return typeof range.start === "number" && typeof range.end === "number" && range.start <= value && range.end >= value;
  });
  const cursorActiveEvents = allEvents.filter((item) => {
    if (!activeEraIds.includes(item.era_id)) return false;
    const scale = scaleByEra.get(item.era_id);
    if (!scale) return false;
    const value = scale.min + localCursor * Math.max(1, scale.max - scale.min);
    const range = itemRange(item, scale.mode);
    return typeof range.point === "number" && Math.abs(range.point - value) < Math.max(1, (scale.max - scale.min) / 100);
  });
  const genealogyCursorSpans = cursorActiveSpans.filter((item) => item.era_id === GENEALOGY_ERA_ID);
  const otherCursorSpans = cursorActiveSpans.filter((item) => item.era_id !== GENEALOGY_ERA_ID);
  const cursorGroups = [
    { label: "Reis de Israel — Reino do Norte", items: otherCursorSpans.filter((item) => item.category === "rulers" && item.kingdom === "north") },
    { label: "Reis de Judá — Reino do Sul", items: otherCursorSpans.filter((item) => item.category === "rulers" && item.kingdom === "south") },
    { label: "Reis — Monarquia unida", items: otherCursorSpans.filter((item) => item.category === "rulers" && item.kingdom === "united") },
    ...Object.entries(PROPHET_REGIONS).map(([region, label]) => ({ label, items: otherCursorSpans.filter((item) => item.category === "prophets" && item.ministry_region === region) })),
    { label: "Impérios e períodos", items: otherCursorSpans.filter((item) => item.category === "empires") },
    { label: "Personagens e lideranças", items: otherCursorSpans.filter((item) => item.category === "other" || item.category === "leaders") },
    { label: "Acontecimentos", items: cursorActiveEvents },
  ].filter((group) => group.items.length > 0);

  // Personagens já apresentados na camada genealógica ou nos acontecimentos
  // primevos não devem reaparecer como uma segunda barra em "Outras figuras".
  const primevalDuplicates = new Set(["adam-eve", "cain-abel-figures", "seth", "enoch", "noah", "noahs-sons"]);
  const lanes = [
    { id: "empires", label: "Impérios e períodos", color: "empire", items: allSpans.filter((item) => item.category === "empires"), filter: "empires" as const },
    { id: "united", label: "Monarquia unida", color: "united", items: allSpans.filter((item) => item.category === "rulers" && item.kingdom === "united"), filter: "rulers" as const },
    { id: "north", label: "Reis — Reino do Norte", color: "north", items: allSpans.filter((item) => item.category === "rulers" && item.kingdom === "north"), filter: "rulers" as const },
    { id: "south", label: "Reis — Reino do Sul", color: "south", items: allSpans.filter((item) => item.category === "rulers" && item.kingdom === "south"), filter: "rulers" as const },
    ...Object.entries(PROPHET_REGIONS).map(([region, label]) => ({ id: `prophets-${region}`, label, color: `prophet-${region}`, items: allSpans.filter((item) => item.category === "prophets" && item.ministry_region === region), filter: "prophets" as const })),
    { id: "prophets-other", label: "Profetas — região não classificada", color: "prophet-unclassified", items: allSpans.filter((item) => item.category === "prophets" && !Object.keys(PROPHET_REGIONS).includes(item.ministry_region ?? "")), filter: "prophets" as const },
    { id: "antediluvian", label: "Gerações anteriores ao dilúvio", color: "other", items: allSpans.filter((item) => item.genealogical_group === "antediluvian"), filter: "other" as const },
    { id: "postdiluvian", label: "Gerações posteriores ao dilúvio", color: "other", items: allSpans.filter((item) => item.genealogical_group === "postdiluvian"), filter: "other" as const },
    { id: "other", label: "Outras figuras e lideranças", color: "other", items: allSpans.filter((item) => (item.category === "other" || item.category === "leaders") && !item.genealogical_group && !primevalDuplicates.has(item.id)), filter: "other" as const },
  ].filter((lane) => lane.items.length > 0 && filters[lane.filter]);

  const focusedSegment = focusedEraId ? segments.find((segment) => segment.id === focusedEraId) ?? null : null;
  const graphSegments = focusedSegment ? [{ ...focusedSegment, left: 0, width: 100 }] : segments;
  const graphEraIds = focusedSegment?.eraIds ?? segments.flatMap((segment) => segment.eraIds);
  const graphPositionOf = (item: TimelineItem, isEvent = false) => {
    const position = positionOf(item, isEvent);
    if (!focusedSegment) return position;
    return {
      left: ((position.left - focusedSegment.left) / focusedSegment.width) * 100,
      width: (position.width / focusedSegment.width) * 100,
      center: ((position.center - focusedSegment.left) / focusedSegment.width) * 100,
    };
  };
  const graphLanes = lanes
    .map((lane) => {
      const rowEnds: number[] = [];
      const items = lane.items.filter((item) => graphEraIds.includes(item.era_id))
        .map((item) => ({ item, position: graphPositionOf(item) }))
        .sort((a, b) => a.position.left - b.position.left)
        .map(({ item, position }) => {
          const start = position.left;
          const end = position.left + Math.max(position.width, labelWidthPercent(item.name ?? "", Math.max(860, segments.length * 380 - 190), 5.4, 12));
          let row = rowEnds.findIndex((rowEnd) => rowEnd <= start);
          if (row < 0) row = rowEnds.length;
          rowEnds[row] = end + 0.6;
          return { item, position, row };
        });
      return { ...lane, items, rowCount: rowEnds.length };
    })
    .filter((lane) => lane.items.length > 0)
    .sort((a, b) => Math.min(...a.items.map((entry) => entry.position.left)) - Math.min(...b.items.map((entry) => entry.position.left)));
  const eventCountByEra = useMemo(() => new Map(segments.map((segment) => [
    segment.id,
    allEvents.filter((item) => segment.eraIds.includes(item.era_id)).length,
  ])), [segments, allEvents]);
  const eventsSegment = eventsSegmentId ? segments.find((segment) => segment.id === eventsSegmentId) ?? null : null;
  const eventsForSegment = eventsSegment
    ? allEvents.filter((item) => eventsSegment.eraIds.includes(item.era_id)).sort((a, b) => {
        const eraA = eventsSegment.eraIds.indexOf(a.era_id);
        const eraB = eventsSegment.eraIds.indexOf(b.era_id);
        return eraA - eraB || (a.order ?? 0) - (b.order ?? 0);
      })
    : [];

  const normalizeSearch = (value: unknown) => String(value ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const searchTerms = normalizeSearch(searchQuery).trim().split(/\s+/).filter(Boolean);
  const searchResults = searchTerms.length ? [...allEvents, ...(data?.spans ?? [])]
    .map((item) => {
      const era = eraById.get(item.era_id);
      const haystack = normalizeSearch([item.title, item.name, item.description, item.role, item.note, item.date_label, era?.title, era?.period, ...(item.references ?? []), ...(item.sources ?? []), ...(item.historical_figures ?? []).flatMap((f) => [f.name, f.role]), item.detail ? JSON.stringify(item.detail) : "", item.person_detail ? JSON.stringify(item.person_detail) : ""].join(" "));
      const title = normalizeSearch(item.title ?? item.name);
      const score = searchTerms.reduce((sum, term) => sum + (title.includes(term) ? 4 : haystack.includes(term) ? 1 : -100), 0) + (item.detail || item.person_detail ? 2 : 0);
      return { item, score };
    }).filter(({score}) => score > 0).sort((a,b) => b.score-a.score || (a.item.year ?? a.item.start_year ?? 9999)-(b.item.year ?? b.item.start_year ?? 9999)).slice(0,30).map(({item}) => item) : [];

  const allAxisSegments = graphSegments.map((segment) => {
    const ids = segment.eraIds;
    const labels = ids.map((id) => eraById.get(id)).filter(Boolean).map((era) => era!.axis_mode === "relative_year" ? "Anos relativos" : era!.axis_mode === "sequence" ? "Sequência narrativa" : "Anos históricos");
    return { ...segment, labels: [...new Set(labels)] };
  });

  function selectEraItem(item: TimelineItem) {
    const segment = segmentByEraId.get(item.era_id);
    if (segment && segments.length) {
      const isEvent = allEvents.some((entry) => entry.id === item.id);
      const position = positionOf(item, isEvent);
      const totalSteps = Math.max(1, segments.length * 1000 - 1);
      const nextCursor = Math.round(Math.max(0, Math.min(100, position.center)) / 100 * totalSteps);
      setCursor(nextCursor);
    }
    setAtlasHighlight(null);
    setAtlasNotice(null);
    setAtlasRedirect(null);
    setSelected(item);
  }

  // Época "atual" para o atlas: evento/personagem selecionado manda; depois
  // o período ampliado (foco); por fim, onde o cursor da cronologia está.
  const atlasSegment = (selected ? segmentByEraId.get(selected.era_id) : undefined)
    ?? focusedSegment ?? activeSegment ?? null;
  // Israel no Egito usa o atlas do êxodo/conquista (mesma geografia da
  // narrativa); os demais períodos bíblicos têm época própria.
  const atlasEraIdsFor = (segment: Segment) =>
    segment.id === "egito" ? [...segment.eraIds, "exodo"] : segment.eraIds;
  // Evento com rota ligada selecionado: o mapa é o da rota (época do
  // atlas onde ela vive, via route_links do backend), não o mapa geral —
  // mesmo o evento morando noutro período da cronologia (ex.: viagens de
  // Paulo no período romano, rotas na época igreja-primitiva).
  const selectedRouteEraId = selected
    ? (atlasEras ?? []).find((era) =>
        [...(era.route_links ?? []), ...(era.place_links ?? [])].some((link) =>
          link.timeline_event_ids.includes(selected.id)))?.id ?? null
    : null;
  const atlasCandidates = atlasSegment
    ? (atlasEras ?? []).filter((era) =>
        atlasEraIdsFor(atlasSegment).includes(era.timeline_era_id)
        || era.id === selectedRouteEraId)
    : [];
  const atlasCandidateKey = atlasCandidates.map((era) => era.id).join("|");

  // Nem todo período da cronologia tem época de atlas: mundo primevo e
  // genealogias, Israel no Egito e os períodos pós-Igreja antiga (medieval
  // em diante) não têm mapa próprio. Para esses, o acesso leva à época com
  // mapa mais próxima na linha do tempo, com explicação — nunca a um painel
  // vazio sem dizer por quê.
  const atlasCandidatesFor = (segment: Segment) =>
    (atlasEras ?? []).filter((era) => atlasEraIdsFor(segment).includes(era.timeline_era_id));
  const segmentHasAtlas = (segment: Segment) => atlasCandidatesFor(segment).length > 0;
  function nearestSegmentWithAtlas(segment: Segment): Segment | null {
    let best: Segment | null = null;
    for (const candidate of segments) {
      if (!segmentHasAtlas(candidate)) continue;
      if (!best) { best = candidate; continue; }
      const distance = Math.abs(candidate.index - segment.index);
      const bestDistance = Math.abs(best.index - segment.index);
      // Empate (ex.: Egito entre patriarcas e êxodo): segue a narrativa,
      // para a época seguinte.
      if (distance < bestDistance
        || (distance === bestDistance && candidate.index > segment.index)) {
        best = candidate;
      }
    }
    return best;
  }
  const atlasNearestSegment = atlasSegment && atlasEras && !atlasCandidates.length
    ? nearestSegmentWithAtlas(atlasSegment) : null;

  // Ao trocar de época, escolhe a primeira sub-época do atlas (ex.: monarquia
  // unida antes dos reinos divididos) e limpa o destaque vindo do mapa.
  // Os avisos (clique no mapa / época mais próxima) não são limpos aqui:
  // eles são definidos junto com a troca de época e só aparecem enquanto o
  // atlas estiver na época a que se referem.
  useEffect(() => {
    const candidates = atlasCandidateKey ? atlasCandidateKey.split("|") : [];
    setSelectedAtlasId((current) =>
      selectedRouteEraId && candidates.includes(selectedRouteEraId)
        ? selectedRouteEraId
        : current && candidates.includes(current) ? current
        // Igreja antiga (c. 100–590): o atlas padrão do período é o
        // patrístico; o da igreja primitiva (séc. I) fica na aba ao lado
        // e abre sozinho quando o evento selecionado mora nele.
        : candidates.includes("igreja-patristica") ? "igreja-patristica"
        : candidates[0] ?? null);
    setAtlasHighlight(null);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [atlasCandidateKey, selectedRouteEraId]);

  function goToSegment(segment: Segment) {
    setCursor(segment.index * 1000 + 500);
    if (mode === "detailed") {
      // Focar abre o details deste período (os demais ficam fechados) e
      // só então rola até ele, já com a altura final.
      setFocusedEraId(segment.id);
      requestAnimationFrame(() => {
        document.getElementById(`periodo-${segment.id}`)?.scrollIntoView({ behavior: "smooth", block: "start" });
      });
      return;
    }
    if (mode === "compact") {
      // Resumida mostra só o período focado: trocar de período troca o foco.
      setFocusedEraId(segment.id);
      return;
    }
    setFocusedEraId(segment.id);
    setSelected(null);
    requestAnimationFrame(() => graphScrollRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }));
  }

  function focusSegment(segment: Segment) {
    setFocusedEraId(segment.id);
    setCursor(segment.index * 1000 + 500);
  }

  // Acesso ao atlas a partir de um período (aba Completa, linha gráfica e
  // detalhe do evento): foca a época, rola até o painel já sincronizado e,
  // se o período não tiver mapa próprio, mostra a época mais próxima que
  // tem, explicando a troca.
  function openAtlasForSegment(segment: Segment, keepSelection = false) {
    if (!keepSelection) setSelected(null);
    setAtlasNotice(null);
    if (segmentHasAtlas(segment) || !atlasEras) {
      setAtlasRedirect(null);
      focusSegment(segment);
    } else {
      const nearest = nearestSegmentWithAtlas(segment);
      if (nearest) {
        focusSegment(nearest);
        setAtlasRedirect({
          segmentId: nearest.id,
          text: `${segment.title} (${segment.period}) ainda não tem mapa de atlas próprio, `
            + `então mostramos ${nearest.title} (${nearest.period}), a época mais próxima com mapa.`,
        });
      } else {
        setAtlasRedirect(null);
        focusSegment(segment);
      }
    }
    // Rola depois da re-renderização (o painel muda de altura quando o mapa
    // monta), para a rolagem parar no Atlas da época, não no meio da lista.
    requestAnimationFrame(() => requestAnimationFrame(() => {
      atlasSectionRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    }));
  }

  // Sincronia inversa: clicar num território/cidade/rota foca a era na linha
  // do tempo e oferece os registros daquele período.
  function handleAtlasSelectPlace(selection: EraAtlasPlaceSelection) {
    const segment = segmentByEraId.get(selection.timelineEraId)
      ?? segments.find((item) => item.id === selection.timelineEraId);
    setAtlasHighlight(selection.name);
    if (!segment) return;
    setAtlasRedirect(null);
    focusSegment(segment);
    const count = eventCountByEra.get(segment.id) ?? 0;
    setAtlasNotice({
      segmentId: segment.id,
      text: `Você clicou em ${selection.name}. A linha do tempo foi focada em `
        + `${segment.title} (${segment.period})`
        + (count ? `, com ${count} ${count === 1 ? "registro" : "registros"} neste período.` : "."),
    });
  }

  function moveCursorFromTrackClick(event: React.MouseEvent<HTMLDivElement>) {
    const rect = event.currentTarget.getBoundingClientRect();
    if (!rect.width || !segments.length) return;
    const ratio = Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width));
    const nextCursor = focusedSegment
      ? focusedSegment.index * 1000 + Math.round(ratio * 999)
      : Math.round(ratio * Math.max(1, segments.length * 1000 - 1));
    setCursor(nextCursor);
  }

  return (
    <section className="timeline-explorer">
      <section className="timeline-public-hero">
        <h1>Linha do tempo bíblica e história da Igreja</h1>
        <p>Uma única linha atravessa todos os períodos, com acontecimentos, governantes, profetas, impérios e gerações. Cada bloco tem escala própria: a posição mostra a sequência, não a duração comparada entre períodos.</p>
        {/* A ressalva de escala mora uma vez só: resumo curto acima e o
            detalhe em parágrafos aqui — sem repetir nos modos nem no rodapé. */}
        <details className="timeline-reading-note">
          <summary>Como ler esta cronologia</summary>
          <p>Como os primeiros relatos não possuem uma datação absoluta consensual, cada bloco conserva sua escala própria, sem transformar sequência narrativa ou anos relativos em datas históricas. As gerações de Gênesis 5 e 11, por exemplo, usam anos relativos do texto massorético e não são alinhadas numericamente à sequência narrativa de Gênesis 1–11.</p>
          <p>Por isso, blocos vizinhos não têm a mesma duração por centímetro: comparar larguras entre períodos diferentes engana. Dentro de cada bloco, a escala é a adequada às suas fontes.</p>
          {data?.dating_note && <p>{data.dating_note}</p>}
        </details>
      </section>

      {loading && <p className="loading">Carregando cronologia histórica…</p>}
      {error && <div className="error-banner">{error}</div>}
      {data && <>
        <section className="panel timeline-public-panel">
          <div className="timeline-public-controls">
            <div className="timeline-view-switch" role="group" aria-label="Modo de visualização">
              <button type="button" className={mode === "graphical" ? "is-active" : ""} onClick={() => setMode("graphical")}>Gráfica</button>
              <button type="button" className={mode === "compact" ? "is-active" : ""} onClick={() => setMode("compact")}>Resumida</button>
              <button type="button" className={mode === "detailed" ? "is-active" : ""} onClick={() => setMode("detailed")}>Completa</button>
            </div>
          </div>

          <div className="timeline-search">
            <label htmlFor="timeline-search-input">Buscar na linha do tempo e no atlas</label>
            <input id="timeline-search-input" type="search" value={searchQuery} onChange={(event)=>setSearchQuery(event.target.value)} placeholder="Evento, autor, lugar ou assunto — ex.: Agostinho, Niceia, cânon, Patmos" />
            {searchQuery.trim() && <div className="timeline-search-results" aria-live="polite">
              <p>{searchResults.length ? `${searchResults.length} resultado${searchResults.length===1?"":"s"}` : "Nenhum resultado para essa busca."}</p>
              {searchResults.map((item)=><button type="button" key={`${item.era_id}-${item.id}`} onClick={()=>{selectEraItem(item); const seg=segmentByEraId.get(item.era_id); if(seg) setFocusedEraId(seg.id);}}>
                <small>{item.date_label} · {eraById.get(item.era_id)?.title}</small>
                <strong>{item.title ?? item.name}</strong>
                {item.detail && <em>Conteúdo completo no evento</em>}{item.person_detail && <em>Ficha completa da pessoa</em>}
                <span>{item.description ?? item.role ?? item.note}</span>
              </button>)}
            </div>}
          </div>

          <nav className="timeline-period-index" aria-label="Índice de períodos da linha do tempo">
            <span className="timeline-period-index-label">Ir para o período:</span>
            {mode === "graphical" && focusedSegment && <button type="button" onClick={() => setFocusedEraId(null)}>Todos os períodos</button>}
            {segments.map((segment) => (
              <button key={segment.id} type="button"
                className={(focusedSegment?.id ?? activeSegment?.id) === segment.id ? "is-active" : ""}
                aria-current={(focusedSegment?.id ?? activeSegment?.id) === segment.id ? "true" : undefined}
                title={`${segment.title} — ${segment.period} (${eventCountByEra.get(segment.id) ?? 0} registros)`}
                onClick={() => goToSegment(segment)}>
                <b>{String(segment.index + 1).padStart(2, "0")}</b> {segment.title}
                {shortPeriodLabel(segment.period) && <small className="timeline-period-years">{shortPeriodLabel(segment.period)}</small>}
              </button>
            ))}
          </nav>

          {mode === "compact" && (() => {
            // Resumida é o resumo de UM período: o focado (ou onde o cursor
            // está). Os marcos dos demais períodos não entram — para trocar,
            // use o índice de períodos acima.
            const compactSegment = focusedSegment ?? activeSegment;
            if (!compactSegment) return null;
            const compactEvents = filters.events
              ? sortedEvents.filter((item) => compactSegment.eraIds.includes(item.era_id))
              : [];
            const localCenter = (item: TimelineItem) =>
              ((positionOf(item, true).center - compactSegment.left) / compactSegment.width) * 100;
            const compactWidth = Math.max(900, compactEvents.length * 110);
            const cardWidth = (150 / compactWidth) * 100;
            const { placements, aboveLevels, belowLevels } = packAlternating(
              compactEvents.map((item) => ({ left: Math.min(Math.max(localCenter(item), 0), Math.max(0, 100 - cardWidth)), width: cardWidth })));
            const lineTop = 132 + (aboveLevels - 1) * 102;
            return <>
            <div className="timeline-graph-focus-tools"><span>Resumida: marcos principais de <strong>{compactSegment.title}</strong> ({compactSegment.period}). Escolha outro período no índice acima.</span></div>
            <div className="timeline-unified-compact-scroll" ref={compactScrollRef}><div className="timeline-unified-compact" style={{ minWidth: `${compactWidth}px` }}>
            <div className="timeline-unified-era-band"><div className="era-atlas-focused-era" style={{ left: "0%", width: "100%" }}><strong>{compactSegment.title}</strong><small>{compactSegment.period}</small></div></div>
            <div className="timeline-unified-event-track" style={{ height: `${270 + (aboveLevels - 1) * 102 + (belowLevels - 1) * 102}px`, ["--tl-line-top" as any]: `${lineTop}px` }}><div className="timeline-unified-main-line"/>{compactEvents.map((item, index) => { const placement = placements[index]; return <button type="button" key={item.id} className={`timeline-unified-event ${placement.side} ${itemKindClass(item)}`} style={{ left: `${Math.min(Math.max(localCenter(item), 0), Math.max(0, 100 - cardWidth))}%`, ["--tl-level" as any]: placement.level }} onClick={() => selectEraItem(item)} title={item.title}><i/><span><small>{item.date_label}</small><em className="timeline-kind-label">{itemKindLabel(item)}</em><strong>{item.title}</strong></span></button>; })}</div>
            {compactEvents.length === 0 && <p className="notice">Nenhum marco cadastrado neste período.</p>}
          </div></div>
            </>;
          })()}

          {mode === "detailed" && <div className="timeline-unified-detailed">
            {/* Completa sem parede de texto: um details por período, fechado
                exceto o período focado (índice acima troca o foco). */}
            {segments.map((segment) => {
              const segmentEvents = segment.eraIds.flatMap((id) => allEvents.filter((item) => item.era_id === id));
              const isFocused = segment.id === (focusedSegment?.id ?? activeSegment?.id);
              return <section key={segment.id} id={`periodo-${segment.id}`} className={`timeline-unified-period${segment.id === atlasSegment?.id ? " era-atlas-focused-era" : ""}`}>
              <header><span>{String(segment.index + 1).padStart(2, "0")}</span><div><h3>{segment.title}</h3><small>{segment.period}</small><p>{segment.description}</p><button type="button" className="era-atlas-era-action" onClick={() => openAtlasForSegment(segment)}>{atlasEras && !segmentHasAtlas(segment) ? "Ver mapa da época mais próxima" : "Ver mapa da época"}</button></div></header>
              <details open={isFocused}>
                <summary>{segmentEvents.length} {segmentEvents.length === 1 ? "registro" : "registros"} neste período</summary>
                {segmentEvents.map((item) => <article key={item.id} className={`timeline-unified-detail-event ${itemKindClass(item)}`}><small>{item.date_label}</small><em className="timeline-kind-label">{itemKindLabel(item)}</em><h4>{item.title}</h4><p>{item.description}</p>{item.historical_context_note && <p>{item.historical_context_note}</p>}{item.historical_figures?.length ? <ul>{item.historical_figures.map((figure, index) => <li key={index}><strong>{figure.name}</strong> — {figure.role}</li>)}</ul> : null}{item.detail && <TimelineEventDetail detail={item.detail} eventId={item.id} eventTitle={item.title} />}{item.references?.length ? <p><strong>Referências:</strong> {item.references.join(" · ")}</p> : null}</article>)}{segment.eraIds.flatMap((id) => allSpans.filter((item) => item.era_id === id && item.person_detail)).map((item) => <article key={item.id} className={`timeline-unified-detail-event ${itemKindClass(item)}`}><small>{item.date_label}</small><em className="timeline-kind-label">Pessoa — ficha completa</em><h4>{item.name}</h4><p>{item.role}</p>{item.person_detail && <TimelinePersonDetail detail={item.person_detail} personId={item.id} personName={item.name} />}{item.references?.length ? <p><strong>Referências:</strong> {item.references.join(" · ")}</p> : null}</article>)}
              </details>
            </section>;
            })}
          </div>}

          {mode === "graphical" && <>
            <div className="timeline-public-filters">
              {([["events", "Marcos bíblicos"], ["rulers", "Reis e governantes"], ["prophets", "Profetas"], ["empires", "Impérios"], ["other", "Outras figuras"]] as const).map(([key, label]) => <label key={key}><input type="checkbox" checked={filters[key]} onChange={(event) => setFilters((current) => ({ ...current, [key]: event.target.checked }))} />{label}</label>)}
            </div>
            <div className="timeline-cursor-summary" aria-live="polite">
              <div className="timeline-cursor-summary-title"><strong>{activeSegment?.title ?? "Cronologia"}</strong>{activeSegment?.period && <span className="timeline-cursor-period">{activeSegment.period}{cursorYearLabel ? ` · ponto ${cursorYearLabel}` : ""}</span>}<span>Quem aparece neste ponto da linha?</span></div>
              {cursorGroups.length === 0 && genealogyCursorSpans.length === 0 ? <p>Nenhum personagem ou acontecimento cadastrado neste ponto.</p> : cursorGroups.map((group) => <p key={group.label}><strong>{group.label}:</strong> {group.items.map((item) => item.name ?? item.title).join(", ")}</p>)}
              {genealogyCursorSpans.some((item) => item.genealogical_group === "antediluvian") && <p><strong>Genealogias — antes do dilúvio (anos relativos):</strong> {genealogyCursorSpans.filter((item) => item.genealogical_group === "antediluvian").map((item) => item.name).join(", ")}</p>}
              {genealogyCursorSpans.some((item) => item.genealogical_group === "postdiluvian") && <p><strong>Genealogias — depois do dilúvio (anos relativos):</strong> {genealogyCursorSpans.filter((item) => item.genealogical_group === "postdiluvian").map((item) => item.name).join(", ")}</p>}
              {/* Ajuste fino do ponto, discreto e junto do resultado: a
                  navegação principal é pelos períodos/faixas do gráfico
                  abaixo (toque move o ponto); este controle mantém o
                  percurso fino e o acesso por teclado sem a barra amarela
                  dominando a tela. */}
              <div className="timeline-cursor-adjust">
                <label htmlFor="public-timeline-slider">Ajustar o ponto {focusedSegment ? "neste período" : "na cronologia"} <span>ou toque numa faixa do gráfico abaixo</span></label>
                <input id="public-timeline-slider" type="range" min={focusedSegment ? focusedSegment.index * 1000 : 0} max={focusedSegment ? focusedSegment.index * 1000 + 999 : Math.max(1, segments.length * 1000 - 1)} step={1} value={cursor} aria-valuetext={`${activeSegment?.title ?? ""} — ${activeSegment?.period ?? ""}${cursorYearLabel ? `, ponto ${cursorYearLabel}` : ""}`} onChange={(event) => setCursor(Number(event.target.value))}/>
                <div className="timeline-cursor-adjust-ends"><span>{focusedSegment ? shortPeriodLabel(focusedSegment.period) || "Início do período" : "Início"}</span><span>{focusedSegment ? "Fim do período" : "Atualidade"}</span></div>
              </div>
            </div>
            <div className="timeline-graph-focus-tools">{focusedSegment ? <><span>Visualização ampliada: <strong>{focusedSegment.title}</strong></span><button type="button" onClick={() => setFocusedEraId(null)}>Voltar à cronologia completa</button></> : <span>Toque ou clique no nome de um período para ampliá-lo; toque numa faixa para mover o ponto da cronologia.</span>}{(focusedSegment ?? activeSegment) && <button type="button" className="era-atlas-era-action" onClick={() => openAtlasForSegment((focusedSegment ?? activeSegment)!)}>{atlasEras && !segmentHasAtlas((focusedSegment ?? activeSegment)!) ? `Ver mapa da época mais próxima de ${(focusedSegment ?? activeSegment)!.title}` : `Ver mapa da época — ${(focusedSegment ?? activeSegment)!.title}`}</button>}</div>
            <div className="timeline-unified-graph-scroll" ref={graphScrollRef}><div className={`timeline-unified-graph ${focusedSegment ? "is-focused" : ""}`} style={{ minWidth: `${focusedSegment ? 1050 : Math.max(segments.length * 380, 1500)}px` }}>
              <div className="timeline-unified-era-band">{allAxisSegments.map((segment) => <button type="button" key={segment.id} className={segment.id === atlasSegment?.id ? "era-atlas-focused-era" : undefined} aria-expanded={focusedEraId === segment.id} title={`${segment.title} — ${segment.period} (${segment.labels.join(" + ")})`} onClick={() => { setFocusedEraId(segment.id); setCursor(segment.index * 1000 + 500); setSelected(null); setAtlasNotice(null); setAtlasRedirect(null); }} style={{ left: `${segment.left}%`, width: `${segment.width}%` }}><strong>{segment.title}</strong><small className="timeline-era-years">{segment.period}</small><em>Ampliar período</em></button>)}</div>
              <div className="timeline-unified-graph-rows">
              {filters.events && <div className="timeline-unified-lane timeline-event-index-lane"><strong>Registros</strong><div className="timeline-event-period-index">{graphSegments.map((segment) => {
                const count = eventCountByEra.get(segment.id) ?? 0;
                return <button type="button" key={segment.id} disabled={!count} onClick={() => setEventsSegmentId(segment.id)} style={{ left: segment.left + "%", width: segment.width + "%" }}>
                  <b>{count} {count === 1 ? "registro" : "registros"}</b><span>{count ? "Abrir lista do período" : "Sem eventos cadastrados"}</span>
                </button>;
              })}</div></div>}
              {graphLanes.map((lane) => <div className="timeline-unified-lane" key={lane.id}><strong>{lane.label}</strong><div className="timeline-unified-track" style={{ height: `${Math.max(1, lane.rowCount) * 36 + 12}px` }} onClick={moveCursorFromTrackClick} role="presentation"><div className="timeline-unified-track-cursor" style={{ left: `${focusedSegment ? localCursor * 100 : cursor / Math.max(1, segments.length * 1000) * 100}%` }}/>{lane.items.map(({ item, position, row }) => <button type="button" key={item.id} title={item.date_label ? `${item.name} — ${item.date_label}` : item.name} className={`timeline-public-bar ${lane.color}`} style={{ left: `${position.left}%`, width: `${position.width}%`, top: `${row * 36 + 6}px` }} onClick={() => selectEraItem(item)}>{item.name}</button>)}</div></div>)}
              </div>

            </div></div>
          </>}

          {eventsSegment && <div className="timeline-events-overlay" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setEventsSegmentId(null); }}>
            <section ref={eventsDialogRef} className="timeline-events-dialog" role="dialog" aria-modal="true" aria-labelledby="timeline-events-title">
              <header><div><small>{eventsSegment.period}</small><h3 id="timeline-events-title">Registros cronológicos — {eventsSegment.title}</h3><p>{eventsForSegment.length} registros nesta etapa, incluindo acontecimentos e composição de escritos.</p></div><button type="button" onClick={() => setEventsSegmentId(null)} aria-label="Fechar lista">×</button></header>
              <div className="timeline-events-list">{eventsForSegment.map((item) => <button type="button" key={item.id} className={itemKindClass(item)} onClick={() => { selectEraItem(item); setEventsSegmentId(null); }}>
                <small>{item.date_label}</small><em className="timeline-kind-label">{itemKindLabel(item)}</em><strong>{item.title}</strong>{item.detail && <em className="timeline-kind-label">Conteúdo completo no evento</em>}<span>{item.description}</span>{item.references?.length ? <em>{item.references.join(" · ")}</em> : null}
              </button>)}</div>
            </section>
          </div>}
          {selected && <aside className={`timeline-public-detail ${itemKindClass(selected)}`}><button type="button" onClick={() => setSelected(null)} aria-label="Fechar detalhe">×</button><small>{selected.date_label || eraById.get(selected.era_id)?.title}</small><em className="timeline-kind-label">{itemKindLabel(selected)}</em><h3>{selected.name || selected.title}</h3>{selected.role && <p>{selected.role}</p>}{selected.description && <p>{selected.description}</p>}{selected.note && <p>{selected.note}</p>}{selected.historical_context_note && <p>{selected.historical_context_note}</p>}{selected.dating_explanation && <p>{selected.dating_explanation}</p>}{selected.chronology_basis && <p>{selected.chronology_basis}</p>}{selected.lifespan_years != null && <p><strong>Duração de vida:</strong> {selected.lifespan_years} anos.</p>}{selected.end_kind === "translation" && <p>O texto descreve uma transladação, não uma morte registrada.</p>}{selected.historical_figures?.length ? <div className="timeline-public-steps"><strong>Personagens relacionados</strong>{selected.historical_figures.map((figure, index) => <p key={index}><b>{figure.name}</b>{figure.role ? ` — ${figure.role}` : ""}{figure.references ? ` · ${figure.references}` : ""}</p>)}</div> : null}{selected.chronology_steps?.length ? <div className="timeline-public-steps"><strong>Etapas e durações textuais</strong>{selected.chronology_steps.map((step, index) => <p key={index}><b>{step.label}</b>{step.duration ? ` — ${step.duration}` : ""}{step.basis ? ` (${step.basis})` : ""}{step.note ? ` ${step.note}` : ""}</p>)}</div> : null}{selected.detail && <TimelineEventDetail detail={selected.detail} eventId={selected.id} eventTitle={selected.title} />}{selected.person_detail && <TimelinePersonDetail detail={selected.person_detail} personId={selected.id} personName={selected.name} />}{selected.references?.length ? <p><strong>Referências:</strong> {selected.references.join("; ")}</p> : null}{selected.sources?.length ? <p><strong>Fontes:</strong> {selected.sources.join("; ")}</p> : null}{segmentByEraId.get(selected.era_id) && <button type="button" className="era-atlas-era-action" onClick={() => openAtlasForSegment(segmentByEraId.get(selected.era_id)!, true)}>{atlasEras && !segmentHasAtlas(segmentByEraId.get(selected.era_id)!) ? "Ver mapa da época mais próxima" : "Ver mapa da época"}</button>}</aside>}
          <section className="era-atlas-panel" ref={atlasSectionRef} aria-label="Atlas da época">
            <div className="era-atlas-panel-head">
              <div>
                <h2>Atlas da época</h2>
                <p>
                  Territórios, cidades e rotas do período em foco
                  {atlasSegment ? <> — <strong>{atlasSegment.title}</strong> ({atlasSegment.period})</> : null}.
                </p>
              </div>
              <label className="era-atlas-era-picker">
                Época
                <select
                  value={atlasSegment?.id ?? ""}
                  onChange={(event) => {
                    const segment = segments.find((item) => item.id === event.target.value);
                    if (!segment) return;
                    setSelected(null);
                    setAtlasNotice(null);
                    setAtlasRedirect(null);
                    focusSegment(segment);
                  }}
                >
                  {segments.map((segment) => (
                    <option key={segment.id} value={segment.id}>
                      {segment.title} · {segment.period}
                    </option>
                  ))}
                </select>
              </label>
            </div>
            {atlasCandidates.length > 1 && (
              <div className="era-atlas-chips" role="group" aria-label="Sub-épocas do atlas neste período">
                {atlasCandidates.map((era) => (
                  <button
                    key={era.id}
                    type="button"
                    className={`era-atlas-chip${era.id === selectedAtlasId ? " is-active" : ""}`}
                    aria-pressed={era.id === selectedAtlasId}
                    onClick={() => { setSelectedAtlasId(era.id); writeUrlParams({ epoca: era.id }, "push"); setAtlasHighlight(null); setAtlasNotice(null); setAtlasRedirect(null); }}
                  >
                    {era.title} <small>{era.period_label}</small>
                  </button>
                ))}
              </div>
            )}
            {atlasRedirect && atlasSegment?.id === atlasRedirect.segmentId && (
              <p className="era-atlas-notice" role="status">{atlasRedirect.text}</p>
            )}
            {atlasNotice && atlasSegment?.id === atlasNotice.segmentId && (
              <p className="era-atlas-notice" role="status">
                {atlasNotice.text}{" "}
                <button type="button" className="era-atlas-notice-action"
                  onClick={() => setEventsSegmentId(atlasNotice.segmentId)}>
                  Ver registros do período
                </button>
              </p>
            )}
            {atlasFailed
              ? <p className="era-atlas-empty" role="status">
                  O atlas por épocas não pôde ser carregado agora. A linha do
                  tempo continua funcionando normalmente.
                </p>
              : atlasEras && atlasSegment && !atlasCandidates.length
              ? <p className="era-atlas-empty" role="status">
                  {atlasSegment.title} ({atlasSegment.period}) ainda não tem
                  mapa de atlas próprio
                  {atlasNearestSegment
                    ? <>. A época mais próxima com mapa é{" "}
                        <strong>{atlasNearestSegment.title}</strong> ({atlasNearestSegment.period}).{" "}
                        <button type="button" className="era-atlas-notice-action"
                          onClick={() => openAtlasForSegment(atlasSegment)}>
                          Ver o atlas de {atlasNearestSegment.title}
                        </button>
                      </>
                    : ". A linha do tempo continua disponível acima."}
                </p>
              : <EraAtlasMap
                  eraId={selectedAtlasId}
                  highlightedPlaceName={atlasHighlight}
                  onSelectPlace={handleAtlasSelectPlace}
                  journeyEventId={selected?.id ?? null}
                />}
          </section>

        </section>
      </>}
      <footer><span>✦ Bereia · Bíblia em Profundidade</span></footer>
      {showBackToTop && <button type="button" className="timeline-back-to-top" onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>↑ Voltar ao topo</button>}
    </section>
  );
}
