import { useEffect, useMemo, useRef, useState } from "react";
import { apiFetch, getApiBaseUrl } from "@/lib/api";
import { Background, Controls, MiniMap, ReactFlow, type Edge, type Node } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { InfographicSummary } from "@/components/study/infographic-summary";
import { IllustratedInfographic } from "@/components/study/illustrated-infographic";
import { HistoricalAtlas } from "@/components/maps/historical-atlas";
import { HistoricalJourneyMap } from "@/components/maps/historical-journey-map";
import { DynamicStudyMap } from "@/components/maps/dynamic-study-map";

export type StudyResult = { study_id: string; status: string; reused?: boolean; study: any; visualizations?: any; origin?: "generated" | "library"; editorialPreview?: boolean; map_generation?: {status:"queued"|"not_needed"|"provider_unavailable"|"not_available"} };
type Tab = "map" | "infographic" | "timeline" | "geography" | "commentary";

function editorialText(value: any): string {
  if (typeof value === "string" || typeof value === "number") return String(value);
  if (value && typeof value === "object") {
    for (const key of ["reflection", "text", "content", "description", "note", "limitation"]) {
      if (typeof value[key] === "string" && value[key].trim()) return value[key];
    }
    return Object.values(value).filter((part) => typeof part === "string" && part.trim()).join(" · ");
  }
  return "";
}
const TAB_LABELS: [Tab, string, string][] = [["infographic", "Infográfico", "01"], ["geography", "Mapa geográfico", "02"], ["timeline", "Linha do tempo", "03"], ["map", "Mapa mental", "04"], ["commentary", "Teologia", "05"]];

function buildMindMap(study: any) {
  const visual = study?.visualizations?.mind_map;
  if (visual?.nodes?.length) return visual;
  const nodes: Node[] = [{ id: "root", position: { x: 360, y: 20 }, data: { label: study?.title ?? "Estudo bíblico", description: study?.summary ?? "" } }];
  const edges: Edge[] = [];
  const items = [...(study?.structure ?? []).map((x: any) => ({ label: x.title, description: x.explanation })), ...(study?.theological_topics ?? []).map((x: any) => ({ label: x.topic, description: (x.interpretations ?? []).map((p: any) => p.explanation).join(" ") }))].slice(0, 15);
  items.forEach((item: any, i: number) => {
    const id = `node-${i}`;
    nodes.push({ id, position: { x: 30 + (i % 3) * 280, y: 180 + Math.floor(i / 3) * 180 }, data: { label: item.label, description: item.description } });
    edges.push({ id: `edge-${i}`, source: "root", target: id });
  });
  return { nodes, edges };
}

const STATUS_LABELS: Record<string, string> = {
  draft: "RASCUNHO PRIVADO", in_review: "AGUARDANDO REVISÃO", changes_requested: "DEVOLVIDO PARA CORREÇÃO",
  published: "ESTUDO PUBLICADO", archived: "ARQUIVADO", generating: "GERANDO ESTUDO",
};
function isCompositionTimelineItem(item: any) { return String(item?.id ?? "").startsWith("nt-"); }
function isHistoricalContextTimelineItem(item: any) { return item?.record_type === "historical_context"; }
function timelineEventMarkerClass(item: any) { return isCompositionTimelineItem(item) ? "is-composition" : isHistoricalContextTimelineItem(item) ? "is-historical-context" : "is-biblical-event"; }

// --- Sincronia mapa narrativo <-> texto do estudo ---------------------------
// O estudo não tem âncoras de versículo no DOM; as referências aparecem como
// textos curtos (span/strong/small/li) nas seções. O casamento é pela
// referência completa ou pelo par capítulo:versículo com livro compatível
// ("João 18:1" casa com "Jo 18,1", mas não com "Sl 18:1"). Limite conhecido:
// referência citada só dentro de parágrafo longo não é destacada nem clicável.
function normalizeReferenceText(value: string): string {
  return value
    .toLocaleLowerCase("pt-BR")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/\s+/g, " ")
    .trim();
}
function referenceMatchesText(passage: string, text: string): boolean {
  if (!passage) return false;
  const normalizedPassage = normalizeReferenceText(passage);
  const normalizedText = normalizeReferenceText(text);
  if (normalizedPassage.length >= 4 && normalizedText.includes(normalizedPassage)) return true;
  const passageMatch = normalizedPassage.match(/([a-z]{2,})\.?\s*(\d+)\s*[:.,]\s*(\d+)/);
  const passageToken = passageMatch
    ? `${passageMatch[2]}:${passageMatch[3]}`
    : (normalizedPassage.match(/(\d+)\s*[:.,]\s*(\d+)/) ?? []).slice(1).join(":");
  if (!passageToken || passageToken === ":") return false;
  const passageBook = passageMatch?.[1] ?? "";
  for (const match of normalizedText.matchAll(/(\d+)\s*[:.,]\s*(\d+)/g)) {
    if (`${match[1]}:${match[2]}` !== passageToken) continue;
    const before = normalizedText.slice(Math.max(0, (match.index ?? 0) - 14), match.index ?? 0);
    const textBook = before.match(/([a-z]{2,})\.?\s*$/)?.[1] ?? "";
    if (!textBook || !passageBook) return true;
    // "jo" ~ "joao", "mt" !~ "joao": um é prefixo do outro.
    if (passageBook.startsWith(textBook) || textBook.startsWith(passageBook)) return true;
  }
  return false;
}

function statusLabel(status: string | undefined, origin?: string) {
  const label = STATUS_LABELS[status ?? ""] ?? (status ?? "").toUpperCase();
  return origin === "library" ? label : `ESTUDO GERADO · ${label}`;
}

/** Exibe um estudo completo (abas, mapa mental, infográfico, linha do tempo, geografia, teologia). */
export function StudyView({ result, onStatusChange }: { result: StudyResult; onStatusChange?: (status: string) => void }) {
  const [activeTab, setActiveTab] = useState<Tab>("infographic");
  const [infographicMode, setInfographicMode] = useState<"current" | "illustrated">("illustrated");
  const [workflowBusy, setWorkflowBusy] = useState(false);
  const [workflowMessage, setWorkflowMessage] = useState("");
  const [exportingStudyPdf, setExportingStudyPdf] = useState(false);
  useEffect(() => {
    if (!exportingStudyPdf) return;
    const timer = window.setTimeout(() => window.print(), 900);
    const finish = () => setExportingStudyPdf(false);
    window.addEventListener("afterprint", finish);
    return () => { window.clearTimeout(timer); window.removeEventListener("afterprint", finish); };
  }, [exportingStudyPdf]);
  const study = result?.study;
  const [sceneImages, setSceneImages] = useState<Record<number, { url: string; title: string }>>({});
  const [publishedMaps, setPublishedMaps] = useState<any[]>([]);
  const [selectedNarrativeStageId, setSelectedNarrativeStageId] = useState<string | null>(null);
  const [globalTimeline, setGlobalTimeline] = useState<any>(null);
  const [timelineLoading, setTimelineLoading] = useState(false);
  const [timelineError, setTimelineError] = useState("");
  const [timelineView, setTimelineView] = useState<"detailed" | "compact" | "graphical">("graphical");
  const [selectedCompactEventId, setSelectedCompactEventId] = useState<string>("");
  const [selectedGraphicalItem, setSelectedGraphicalItem] = useState<{type:"span"|"event";id:string}|null>(null);
  const [timelineCursorYear, setTimelineCursorYear] = useState<number | null>(null);
  const [timelineEraFilter, setTimelineEraFilter] = useState("auto");
  const [timelineCategories, setTimelineCategories] = useState({ rulers: true, prophets: true, events: true, empires: false, other: true });
  const timelineGraphScrollRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    // Só imagens APROVADAS de estudos publicados (endpoint público). Falha silenciosa: o estudo continua legível sem imagens.
    const id = result?.study_id;
    if (!id || result?.status !== "published") { setSceneImages({}); return; }
    let cancelled = false;
    fetch(`${getApiBaseUrl()}/api/v1/library/studies/${id}/images`).then((r) => (r.ok ? r.json() : [])).then((rows: any[]) => {
      if (cancelled) return;
      const map: Record<number, { url: string; title: string }> = {};
      rows.forEach((row) => { map[row.scene_index] = { url: `${getApiBaseUrl()}${row.public_url}`, title: row.title }; });
      setSceneImages(map);
    }).catch(() => undefined);
    return () => { cancelled = true; };
  }, [result?.study_id, result?.status]);
  useEffect(() => {
    const id = result?.study_id;
    if (!id || result?.status !== "published") { setPublishedMaps([]); return; }
    let cancelled = false;
    fetch(`${getApiBaseUrl()}/api/v1/library/studies/${id}/maps`)
      .then((response) => response.ok ? response.json() : [])
      .then((rows: any[]) => { if (!cancelled) setPublishedMaps(rows.map((row) => ({...row, image_url: `${getApiBaseUrl()}${row.public_url}`}))); })
      .catch(() => { if (!cancelled) setPublishedMaps([]); });
    return () => { cancelled = true; };
  }, [result?.study_id, result?.status]);
  useEffect(() => {
    const passage = study?.passage_label;
    if (!passage) { setGlobalTimeline(null); return; }
    let cancelled = false;
    setGlobalTimeline(null);
    setTimelineLoading(true);
    setTimelineError("");
    apiFetch(`/api/v1/timeline?passage_label=${encodeURIComponent(passage)}`)
      .then(async (response) => {
        if (!response.ok) throw new Error("Não foi possível carregar a linha do tempo histórica.");
        return response.json();
      })
      .then((data) => { if (!cancelled) setGlobalTimeline(data); })
      .catch((error) => { if (!cancelled) setTimelineError(error instanceof Error ? error.message : "Falha ao carregar a cronologia."); })
      .finally(() => { if (!cancelled) setTimelineLoading(false); });
    return () => { cancelled = true; };
  }, [study?.passage_label]);
  useEffect(() => {
    if (!globalTimeline) return;
    const highlightedIds = new Set<string>(globalTimeline.highlighted_event_ids ?? []);
    const highlightedSpanIds = new Set<string>(globalTimeline.highlighted_span_ids ?? []);
    const focusedSpan = (globalTimeline.spans ?? []).find((span: any) => highlightedSpanIds.has(span.id));
    const highlightedEvents = (globalTimeline.events ?? []).filter((event: any) => highlightedIds.has(event.id));
    const focusedEvent =
      highlightedEvents.find((event: any) => event.era_id === focusedSpan?.era_id && (Number.isFinite(event.year) || Number.isFinite(event.sequence_order))) ??
      highlightedEvents.find((event: any) => Number.isFinite(event.year) || Number.isFinite(event.sequence_order));
    if (focusedEvent) {
      // O cursor respeita o eixo próprio da era: ano histórico, sequência narrativa ou ano relativo.
      const era = (globalTimeline.eras ?? []).find((item: any) => item.id === focusedEvent.era_id);
      const eventPosition = era?.axis_mode === "sequence" ? focusedEvent.sequence_order : focusedEvent.year;
      if (Number.isFinite(eventPosition)) setTimelineCursorYear(eventPosition);
      setSelectedCompactEventId(focusedEvent.id);
      setSelectedGraphicalItem({ type: "event", id: focusedEvent.id });
    } else {
      setTimelineCursorYear(null);
      setSelectedCompactEventId("");
      setSelectedGraphicalItem(null);
    }
  }, [globalTimeline, study?.passage_label]);
  useEffect(() => {
    if (timelineView !== "graphical" || !selectedGraphicalItem) return;
    const container = timelineGraphScrollRef.current;
    if (!container) return;
    const marker = container.querySelector<HTMLElement>(".timeline-unified-event-marker.is-selected, .timeline-public-bar.is-selected");
    if (!marker) return;
    const containerRect = container.getBoundingClientRect();
    const markerRect = marker.getBoundingClientRect();
    const targetLeft = markerRect.left - containerRect.left + container.scrollLeft + markerRect.width / 2 - container.clientWidth / 2;
    container.scrollTo({ left: Math.max(0, targetLeft), behavior: "smooth" });
  }, [timelineView, selectedGraphicalItem, timelineEraFilter, globalTimeline]);
  const visualizations = result?.visualizations ?? study?.visualizations ?? {};
  const mindMap = useMemo(() => buildMindMap(study), [study]);
  const highlightedTimelineIds = new Set<string>(globalTimeline?.highlighted_event_ids ?? []);
  const highlightedTimelineSpanIds = new Set<string>(globalTimeline?.highlighted_span_ids ?? []);
  const timelineEvents = globalTimeline?.events ?? [];
  const visibleTimelineEvents = timelineCategories.events ? timelineEvents : [];
  const timelineSpans = globalTimeline?.spans ?? [];
  // Mesma escala segmentada da cronologia pública: cada era conserva sua própria base histórica.
  const studyTimelineSegments = (globalTimeline?.eras ?? []).filter((era: any) => era.id !== "genealogias").map((era: any, index: number, rows: any[]) => ({
    id: era.id,
    title: era.id === "origens" && (globalTimeline?.eras ?? []).some((item: any) => item.id === "genealogias") ? "Mundo primevo e genealogias" : era.title,
    period: era.id === "origens" && (globalTimeline?.eras ?? []).some((item: any) => item.id === "genealogias") ? "Gênesis 1–11" : era.period,
    eraIds: era.id === "origens" && (globalTimeline?.eras ?? []).some((item: any) => item.id === "genealogias") ? ["origens", "genealogias"] : [era.id],
    index,
    left: index / Math.max(1, rows.length) * 100,
    width: 100 / Math.max(1, rows.length),
  }));
  const studyTimelineScaleByEra = new Map<string, { min: number; max: number; mode: string }>();
  (globalTimeline?.eras ?? []).forEach((era: any) => {
    const axis = era.axis_mode ?? "year";
    const items = [...timelineSpans.filter((item: any) => item.era_id === era.id), ...timelineEvents.filter((item: any) => item.era_id === era.id)];
    const values = items.flatMap((item: any) => axis === "sequence"
      ? [item.sequence_start, item.sequence_end, item.sequence_order]
      : [item.start_year, item.end_year, item.year]).filter((value: any) => typeof value === "number" && Number.isFinite(value));
    studyTimelineScaleByEra.set(era.id, { min: values.length ? Math.min(...values) : 0, max: values.length ? Math.max(...values) : 1, mode: axis });
  });
  const studyTimelinePositionOf = (item: any) => {
    const segment = studyTimelineSegments.find((row: any) => row.eraIds.includes(item.era_id));
    const scale = studyTimelineScaleByEra.get(item.era_id);
    if (!segment || !scale) return 0;
    const value = scale.mode === "sequence" ? item.sequence_order : item.year;
    if (typeof value !== "number" || !Number.isFinite(value)) {
      const siblings = timelineEvents.filter((row: any) => row.era_id === item.era_id).sort((a: any, b: any) => (a.order ?? 0) - (b.order ?? 0));
      const index = siblings.findIndex((row: any) => row.id === item.id);
      return segment.left + ((index + 1) / (siblings.length + 1)) * segment.width;
    }
    const local = (value - scale.min) / Math.max(1, scale.max - scale.min);
    return segment.left + Math.max(0, Math.min(1, local)) * segment.width;
  };
  const studyCompactEvents = [...timelineEvents].sort((a: any, b: any) => studyTimelinePositionOf(a) - studyTimelinePositionOf(b));
  const compactCursorEvent = studyCompactEvents.find((item: any) => item.id === selectedCompactEventId) ?? studyCompactEvents.find((item: any) => highlightedTimelineIds.has(item.id));
  const compactCursorPosition = compactCursorEvent ? studyTimelinePositionOf(compactCursorEvent) : null;
  const erasWithSpans = new Set<string>(timelineSpans.map((span: any) => span.era_id));
  const highlightedEraId = timelineSpans.find((span: any) => highlightedTimelineSpanIds.has(span.id))?.era_id ?? timelineEvents.find((event: any) => highlightedTimelineIds.has(event.id))?.era_id;
  const selectedEventEraId = selectedGraphicalItem?.type === "event" ? timelineEvents.find((event: any) => event.id === selectedGraphicalItem.id)?.era_id : null;
  const activeTimelineEraId = timelineEraFilter === "auto"
    ? (exportingStudyPdf && !selectedEventEraId && !highlightedEraId ? "" : (selectedEventEraId ?? highlightedEraId ?? globalTimeline?.eras?.[0]?.id ?? ""))
    : timelineEraFilter;
  const activeTimelineEra = (globalTimeline?.eras ?? []).find((era: any) => era.id === activeTimelineEraId);
  const allEraSpans = timelineSpans.filter((span: any) => span.era_id === activeTimelineEraId);
  const activeEraAxisMode = activeTimelineEra?.axis_mode ?? "year";
  const allActiveEraEvents = timelineEvents.filter((event: any) => event.era_id === activeTimelineEraId && (activeEraAxisMode === "sequence" ? Number.isFinite(event.sequence_order) : Number.isFinite(event.year)));
  const studyRelevantEvents = allActiveEraEvents.filter((event: any) => highlightedTimelineIds.has(event.id));
  const studyEventValues = studyRelevantEvents.map((event: any) => activeEraAxisMode === "sequence" ? event.sequence_order : event.year).filter((value: any) => Number.isFinite(value));
  const studyEventMin = studyEventValues.length ? Math.min(...studyEventValues) : null;
  const studyEventMax = studyEventValues.length ? Math.max(...studyEventValues) : null;
  const activeEraEvents = exportingStudyPdf
    ? studyRelevantEvents
    : allActiveEraEvents;
  const activeEraSpans = [...allEraSpans.filter((span: any) => {
    if (!exportingStudyPdf || studyEventMin === null || studyEventMax === null) return true;
    const start = activeEraAxisMode === "sequence" ? span.sequence_start : span.start_year;
    const end = activeEraAxisMode === "sequence" ? span.sequence_end : span.end_year;
    return Number.isFinite(start) && Number.isFinite(end) && start <= studyEventMax + 2 && end >= studyEventMin - 2;
  })].sort((a: any, b: any) => activeEraAxisMode === "sequence" ? (a.sequence_start ?? 0) - (b.sequence_start ?? 0) : a.start_year - b.start_year);
  const timelineValues = activeEraAxisMode === "sequence" ? [...allEraSpans.flatMap((span: any) => [span.sequence_start, span.sequence_end]), ...activeEraEvents.map((event: any) => event.sequence_order)] : [...allEraSpans.flatMap((span: any) => [span.start_year, span.end_year]), ...activeEraEvents.map((event: any) => event.year)];
  const validTimelineValues = timelineValues.filter((value: any) => Number.isFinite(value));
  const timelineMinYear = validTimelineValues.length ? Math.min(...validTimelineValues) : 0;
  const timelineMaxYear = validTimelineValues.length ? Math.max(...validTimelineValues) : 1;
  const timelineYearRange = Math.max(1, timelineMaxYear - timelineMinYear);
  const formatTimelineYear = (year: number) => activeEraAxisMode === "sequence" ? `Etapa ${Math.max(1,Math.round(year/10))}` : activeEraAxisMode === "relative_year" ? `Ano ${Math.round(year)} desde a criação` : year === 0 ? "Transição entre eras" : year < 0 ? `${Math.abs(year)} a.C.` : `${year} d.C.`;
  const cursorYear = timelineCursorYear === null ? timelineMinYear : Math.min(timelineMaxYear, Math.max(timelineMinYear, timelineCursorYear));
  const cursorPosition = ((cursorYear - timelineMinYear) / timelineYearRange) * 100;
  const cursorActiveSpans = activeEraSpans.filter((span:any) => activeEraAxisMode === "sequence" ? span.sequence_start <= cursorYear && span.sequence_end >= cursorYear : span.start_year <= cursorYear && span.end_year >= cursorYear);
  const cursorActiveEvents = activeEraEvents.filter((event:any) => (activeEraAxisMode === "sequence" ? event.sequence_order : event.year) === cursorYear);
  const cursorGroups = [
    {label:"Reis de Israel — Reino do Norte",items:cursorActiveSpans.filter((item:any)=>item.category==="rulers"&&item.kingdom==="north")},
    {label:"Reis de Judá — Reino do Sul",items:cursorActiveSpans.filter((item:any)=>item.category==="rulers"&&item.kingdom==="south")},
    {label:"Reis — Monarquia unida",items:cursorActiveSpans.filter((item:any)=>item.category==="rulers"&&item.kingdom==="united")},
    {label:"Profetas — Reino do Norte",items:cursorActiveSpans.filter((item:any)=>item.category==="prophets"&&item.ministry_region==="north")},
    {label:"Profetas — Reino do Sul",items:cursorActiveSpans.filter((item:any)=>item.category==="prophets"&&item.ministry_region==="south")},
    {label:"Profetas — atuação nos dois reinos",items:cursorActiveSpans.filter((item:any)=>item.category==="prophets"&&item.ministry_region==="both")},
    {label:"Profetas — monarquia unida",items:cursorActiveSpans.filter((item:any)=>item.category==="prophets"&&item.ministry_region==="united")},
    {label:"Profetas — exílio",items:cursorActiveSpans.filter((item:any)=>item.category==="prophets"&&item.ministry_region==="exile")},
    {label:"Profetas — enviados a outros povos",items:cursorActiveSpans.filter((item:any)=>item.category==="prophets"&&item.ministry_region==="foreign")},
    {label:"Profetas — região não classificada",items:cursorActiveSpans.filter((item:any)=>item.category==="prophets"&&!["north","south","both","united","exile","foreign"].includes(item.ministry_region))},
    {label:"Impérios e períodos",items:cursorActiveSpans.filter((item:any)=>item.category==="empires")},
    {label:activeEraAxisMode==="relative_year"?"Personagens vivos nesta cronologia":"Personagens e lideranças",items:cursorActiveSpans.filter((item:any)=>item.category==="other"||item.category==="leaders")},
    {label:"Acontecimentos",items:cursorActiveEvents}
  ].filter((group:any)=>group.items.length>0);

  const geography = visualizations.geography;
  // Etapas do mapa aprovado, com o MESMO id que dynamic-study-map deriva
  // (item.id || item.name || índice) — é essa chave que liga texto e mapa.
  const narrativeStages: { id: string; name: string; passage: string }[] = (
    publishedMaps[0]?.map_plan?.verified_locations ?? []
  ).map((item: any, index: number) => ({
    id: String(item.id || item.name || index),
    name: String(item.name || ""),
    passage: String(item.passage || item.reference || ""),
  }));
  const selectedNarrativeStage =
    narrativeStages.find((stage) => stage.id === selectedNarrativeStageId) ?? null;
  // Etapa selecionada no mapa destaca a referência correspondente no texto
  // (elementos curtos fora do próprio mapa), enquanto a aba de geografia
  // estiver ativa.
  useEffect(() => {
    const root = document.getElementById("estudo-gerado");
    if (!root) return;
    const clear = () =>
      root
        .querySelectorAll(".narrative-map-text-highlight")
        .forEach((el) => el.classList.remove("narrative-map-text-highlight"));
    clear();
    if (activeTab !== "geography" || !selectedNarrativeStage) return;
    let highlighted = 0;
    root.querySelectorAll("span, strong, small, h4, li").forEach((el) => {
      if (highlighted >= 6 || el.closest(".narrative-map")) return;
      const text = (el.textContent || "").trim();
      if (text.length < 3 || text.length > 140) return;
      const matches = selectedNarrativeStage.passage
        ? referenceMatchesText(selectedNarrativeStage.passage, text)
        : selectedNarrativeStage.name.length >= 4 &&
          normalizeReferenceText(text).includes(normalizeReferenceText(selectedNarrativeStage.name));
      if (matches) {
        el.classList.add("narrative-map-text-highlight");
        highlighted += 1;
      }
    });
    return clear;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeTab, selectedNarrativeStageId, publishedMaps]);
  // Clicar numa referência curta do estudo que corresponda a uma etapa
  // seleciona a etapa e abre a aba do mapa. Botões/links/inputs ficam de fora
  // para não sequestrar a navegação existente.
  const handleNarrativeReferenceClick = (event: any) => {
    if (!narrativeStages.length) return;
    const target = event.target as HTMLElement;
    if (target.closest(".narrative-map, button, a, input, select, textarea, label, summary")) return;
    let element: HTMLElement | null = target;
    for (let depth = 0; element && depth < 4; depth += 1, element = element.parentElement) {
      const text = (element.textContent || "").trim();
      if (text.length < 3 || text.length > 140) continue;
      const stage = narrativeStages.find((item) => referenceMatchesText(item.passage, text));
      if (stage) {
        setSelectedNarrativeStageId(stage.id);
        setActiveTab("geography");
        return;
      }
    }
  };
  async function submitStudyForReview() {
    if (!result?.study_id) return;
    setWorkflowBusy(true);
    setWorkflowMessage("");
    try {
      const response = await apiFetch(`/api/v1/editorial/studies/${result.study_id}/submit`, { method: "POST" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Não foi possível enviar para revisão.");
      onStatusChange?.("in_review");
      setWorkflowMessage("Estudo enviado para a fila de revisão editorial.");
    } catch (error) {
      setWorkflowMessage(error instanceof Error ? error.message : "Falha ao enviar para revisão.");
    } finally {
      setWorkflowBusy(false);
    }
  }

  return (
        <section id="estudo-gerado" onClick={handleNarrativeReferenceClick} className={`study-workspace ${exportingStudyPdf ? "study-pdf-export" : ""}`}>
          <section className="study-heading"><div><div className="eyebrow">{statusLabel(result.status, result.origin)}</div><h2>{study.title}</h2><p>{study.summary}</p><div className="study-heading-actions"><button type="button" className="secondary-action study-export-button" disabled={exportingStudyPdf} onClick={() => {setTimelineView("graphical");setTimelineEraFilter("auto");setInfographicMode("current");setActiveTab("timeline");setExportingStudyPdf(true);}}>Exportar estudo completo em PDF</button>{!result.editorialPreview && (result.status === "draft" || result.status === "changes_requested") && <button type="button" className="primary-action" disabled={workflowBusy} onClick={submitStudyForReview}>{workflowBusy ? "Enviando…" : "Enviar para revisão editorial"}</button>}</div>{workflowMessage && <p role="status" className="notice">{workflowMessage}</p>}</div><span className="study-tag">{result.origin === "library" ? "BIBLIOTECA" : result.reused ? "RECUPERADO" : "NOVO ESTUDO"}</span>{study.audience_label && <span className="audience-tag">{study.audience_label}</span>}</section>
          {study.subtitle && <p className="study-subtitle">{study.subtitle}</p>}
          <nav className="tabbar" aria-label="Seções do estudo">{TAB_LABELS.map(([id, label, number]) => <button key={id} type="button" aria-current={activeTab === id ? "page" : undefined} className={activeTab === id ? "tab active" : "tab"} onClick={() => setActiveTab(id)}><span className="tab-number">{number}</span>{label}</button>)}</nav>
          <p className="mobile-nav-hint">No celular, deslize a navegação para acessar as cinco áreas do estudo.</p>

          {(activeTab === "map" || exportingStudyPdf) && <section className="panel"><div className="panel-heading"><div><h3>Mapa mental interativo</h3><p>Os tópicos foram organizados a partir da estrutura, dos temas e dos personagens do estudo.</p></div><span className="panel-hint">INTERATIVO</span></div>{mindMap.nodes.length > 1 ? <div className="flow-wrap"><ReactFlow nodes={mindMap.nodes} edges={mindMap.edges} fitView fitViewOptions={{ padding: 0.22, minZoom: 0.25, maxZoom: 1.25 }} minZoom={0.2} maxZoom={1.8} nodesDraggable panOnDrag zoomOnPinch zoomOnDoubleClick><Background color="#a8a29e" gap={22} /><MiniMap /><Controls /></ReactFlow></div> : <p className="notice">O estudo não trouxe divisões suficientes para montar um mapa mental. Consulte as observações e a estrutura textual abaixo.</p>}</section>}

          {(activeTab === "infographic" || exportingStudyPdf) && <section className="infographic-options">
            <div className="infographic-mode-switch" role="group" aria-label="Modelo de infográfico">
              <button type="button" className={infographicMode === "illustrated" ? "is-active" : ""} onClick={() => setInfographicMode("illustrated")}>Ilustrado · PDF paisagem</button>
              <button type="button" className={infographicMode === "current" ? "is-active" : ""} onClick={() => setInfographicMode("current")}>Infográfico atual</button>
            </div>
            {infographicMode === "current" ? <InfographicSummary study={study} visualizations={visualizations} sceneImages={sceneImages} /> : <IllustratedInfographic study={study} sceneImages={sceneImages} />}
          </section>}

          {(activeTab === "timeline" || exportingStudyPdf) && <section className="panel global-history-timeline">
            <div className="panel-heading"><div><h3>Linha do tempo bíblica e história da Igreja</h3><p>Uma cronologia compartilhada por todos os estudos. O período relacionado à passagem atual aparece destacado.</p></div><a className="timeline-open-full" href={`/linha-do-tempo?periodo=${encodeURIComponent(activeTimelineEraId || highlightedEraId || "")}`}>Abrir cronologia completa ↗</a><span className="panel-hint">CRONOLOGIA GLOBAL</span></div>
            {timelineLoading && <p className="notice">Carregando cronologia histórica…</p>}
            {timelineError && <p className="notice">{timelineError}</p>}
            {!timelineLoading && !timelineError && globalTimeline && <>
              {highlightedTimelineIds.size > 0 ? <div className="timeline-current-study"><strong>Seu estudo nesta linha do tempo</strong><p>{study.passage_label}</p><small>{highlightedTimelineIds.size} marco(s) relacionado(s) à referência bíblica foram destacados. A associação é feita por livro e capítulo, não por uma data inventada pela IA.</small></div> : <div className="timeline-current-study"><strong>Referência atual: {study.passage_label}</strong><p>Não encontramos um marco diretamente associado a este livro e capítulo na base atual. A cronologia geral continua disponível abaixo.</p></div>}
              <div className="timeline-view-switch" role="group" aria-label="Modo de visualização da linha do tempo">
                <button type="button" className={timelineView === "graphical" ? "is-active" : ""} onClick={() => setTimelineView("graphical")}>Gráfica</button>
                <button type="button" className={timelineView === "compact" ? "is-active" : ""} onClick={() => setTimelineView("compact")}>Resumida</button>
                <button type="button" className={timelineView === "detailed" ? "is-active" : ""} onClick={() => setTimelineView("detailed")}>Completa</button>
              </div>
              {timelineView === "graphical" && <>
                <div className="timeline-graph-controls">
                  <label className="timeline-era-select"><span>Período em foco</span><select value={timelineEraFilter} onChange={(event) => {setTimelineEraFilter(event.target.value); setSelectedGraphicalItem(null);}}><option value="auto">Automático — relacionado ao estudo</option>{(globalTimeline.eras ?? []).filter((era: any) => erasWithSpans.has(era.id)).map((era: any) => <option key={era.id} value={era.id}>{era.title}</option>)}</select></label>
                </div>
                <div className="timeline-public-filters study-timeline-filters">
                  {([["events","Acontecimentos"],["rulers","Reis e governantes"],["prophets","Profetas"],["empires","Impérios"],["other","Outras figuras"]] as const).map(([key,label])=><label key={key}><input type="checkbox" checked={timelineCategories[key]} onChange={(event)=>setTimelineCategories((current)=>({...current,[key]:event.target.checked}))}/>{label}</label>)}
                </div>
                {activeTimelineEraId && activeEraSpans.length === 0 && <p className="timeline-no-spans">Ainda não há marcos catalogados para este período.</p>}
                {!activeTimelineEraId && <p className="timeline-no-spans">Selecione um período para explorar a cronologia.</p>}
                {activeTimelineEraId && <section className="timeline-graphical" aria-label="Linha do tempo histórica em faixas paralelas">
                  <div className="timeline-graphical-heading"><div><h4>{activeTimelineEra?.title ?? "Período selecionado"}</h4><p>{activeEraAxisMode==="sequence"?"A ordem é narrativa e não representa anos, idades ou durações históricas. Toque em um nome para consultar suas referências.":"O mesmo eixo cronológico é compartilhado por todas as faixas. Toque em um nome para consultar suas referências."}</p></div></div>
                  <div className="timeline-graphical-legend" aria-label="Legenda">
                    {activeEraSpans.some((span:any)=>span.category==="empires")&&<span><i className="empire"/>Impérios e períodos</span>}
                    {activeEraSpans.some((span:any)=>span.category==="rulers"&&span.kingdom==="united")&&<span><i className="united"/>Monarquia unida</span>}
                    {activeEraSpans.some((span:any)=>span.category==="rulers"&&span.kingdom==="north")&&<span><i className="north"/>Reis de Israel</span>}
                    {activeEraSpans.some((span:any)=>span.category==="rulers"&&span.kingdom==="south")&&<span><i className="south"/>Reis de Judá</span>}
                    {activeEraSpans.some((span:any)=>span.category==="prophets"&&span.ministry_region==="north")&&<span><i className="prophet-north"/>Profetas — Norte</span>}
                    {activeEraSpans.some((span:any)=>span.category==="prophets"&&span.ministry_region==="south")&&<span><i className="prophet-south"/>Profetas — Sul</span>}
                    {activeEraSpans.some((span:any)=>span.category==="prophets"&&span.ministry_region==="both")&&<span><i className="prophet-both"/>Profetas — ambos</span>}
                    {activeEraSpans.some((span:any)=>span.category==="prophets"&&span.ministry_region==="united")&&<span><i className="prophet-united"/>Profetas — monarquia unida</span>}
                    {activeEraSpans.some((span:any)=>span.category==="prophets"&&span.ministry_region==="exile")&&<span><i className="prophet-exile"/>Profetas — exílio</span>}
                    {activeEraSpans.some((span:any)=>span.category==="prophets"&&span.ministry_region==="foreign")&&<span><i className="prophet-foreign"/>Profetas — outros povos</span>}
                    {activeEraEvents.length>0&&<span><i className="event"/>Acontecimentos</span>}
                    {activeEraSpans.some((span:any)=>span.category==="other"||span.category==="leaders")&&<span><i className="other"/>Personagens e lideranças</span>}
                  </div>
                  <div className="timeline-cursor-control"><label htmlFor="timeline-period-slider">{activeEraAxisMode==="sequence"?"Percorrer a sequência narrativa":activeEraAxisMode==="relative_year"?"Percorrer os anos relativos":"Percorrer o tempo"} <strong>{formatTimelineYear(cursorYear)}</strong></label><input id="timeline-period-slider" type="range" min={timelineMinYear} max={timelineMaxYear} step={activeEraAxisMode==="sequence"?5:1} value={cursorYear} onChange={(event)=>setTimelineCursorYear(Number(event.target.value))}/></div>
                  <div className="timeline-cursor-summary" aria-live="polite"><div className="timeline-cursor-summary-title"><strong>{formatTimelineYear(cursorYear)}</strong><span>{activeEraAxisMode==="sequence"?"Quem aparece nesta etapa?":activeEraAxisMode==="relative_year"?"Quem estava vivo segundo este cálculo?":"Quem estava atuando neste período?"}</span></div>{cursorGroups.length===0?<p>Nenhum personagem ou acontecimento cadastrado para este ponto da linha.</p>:cursorGroups.map((group:any)=><p key={group.label}><strong>{group.label}:</strong> {group.items.map((item:any)=>item.name??item.title).join(", ")}</p>)}</div>
                  <div className="timeline-unified-graph-scroll" ref={timelineGraphScrollRef}>
                    <div className="timeline-unified-graph study-timeline-unified-graph" style={{ minWidth: "1050px" }}>
                      <div className="timeline-unified-graph-rows">
                        {timelineCategories.events && activeEraEvents.length > 0 && <div className="timeline-unified-lane timeline-event-index-lane">
                          <strong>Acontecimentos</strong>
                          <div className="timeline-unified-track timeline-unified-events">
                            <div className="timeline-unified-track-cursor" style={{ left: cursorPosition + "%" }}/>
                            {activeEraEvents.map((event: any, index: number) => {
                              const value = activeEraAxisMode === "sequence" ? event.sequence_order : event.year;
                              const left = ((value - timelineMinYear) / timelineYearRange) * 100;
                              const selected = selectedGraphicalItem?.type === "event" && selectedGraphicalItem.id === event.id;
                              const current = highlightedTimelineIds.has(event.id);
                              return <button type="button" key={event.id} className={`timeline-unified-event-marker ${current ? "is-current " : ""}${selected ? "is-selected" : ""}`} style={{ left: left + "%", top: (7 + (index % 3) * 20) + "px" }} title={event.title} onClick={() => { setSelectedGraphicalItem({ type: "event", id: event.id }); setTimelineCursorYear(value); }}>{event.title}</button>;
                            })}
                          </div>
                        </div>}
                        {[
                          {id:"empires",label:"Impérios e períodos",color:"empire",filter:"empires",items:activeEraSpans.filter((item:any)=>item.category==="empires")},
                          {id:"united",label:"Monarquia unida",color:"united",filter:"rulers",items:activeEraSpans.filter((item:any)=>item.category==="rulers"&&item.kingdom==="united")},
                          {id:"north",label:"Reis — Reino do Norte",color:"north",filter:"rulers",items:activeEraSpans.filter((item:any)=>item.category==="rulers"&&item.kingdom==="north")},
                          {id:"south",label:"Reis — Reino do Sul",color:"south",filter:"rulers",items:activeEraSpans.filter((item:any)=>item.category==="rulers"&&item.kingdom==="south")},
                          {id:"prophets-north",label:"Profetas — Reino do Norte",color:"prophet-north",filter:"prophets",items:activeEraSpans.filter((item:any)=>item.category==="prophets"&&item.ministry_region==="north")},
                          {id:"prophets-south",label:"Profetas — Reino do Sul",color:"prophet-south",filter:"prophets",items:activeEraSpans.filter((item:any)=>item.category==="prophets"&&item.ministry_region==="south")},
                          {id:"prophets-both",label:"Profetas — Israel e Judá",color:"prophet-both",filter:"prophets",items:activeEraSpans.filter((item:any)=>item.category==="prophets"&&item.ministry_region==="both")},
                          {id:"prophets-united",label:"Profetas — monarquia unida",color:"prophet-united",filter:"prophets",items:activeEraSpans.filter((item:any)=>item.category==="prophets"&&item.ministry_region==="united")},
                          {id:"prophets-exile",label:"Profetas — exílio",color:"prophet-exile",filter:"prophets",items:activeEraSpans.filter((item:any)=>item.category==="prophets"&&item.ministry_region==="exile")},
                          {id:"prophets-foreign",label:"Profetas — outros povos",color:"prophet-foreign",filter:"prophets",items:activeEraSpans.filter((item:any)=>item.category==="prophets"&&item.ministry_region==="foreign")},
                          {id:"prophets-unclassified",label:"Profetas — região não classificada",color:"prophet-unclassified",filter:"prophets",items:activeEraSpans.filter((item:any)=>item.category==="prophets"&&!["north","south","both","united","exile","foreign"].includes(item.ministry_region))},
                          {id:"antediluvian",label:"Gerações anteriores ao dilúvio",color:"other",filter:"other",items:activeEraSpans.filter((item:any)=>item.genealogical_group==="antediluvian")},
                          {id:"postdiluvian",label:"Gerações posteriores ao dilúvio",color:"other",filter:"other",items:activeEraSpans.filter((item:any)=>item.genealogical_group==="postdiluvian")},
                          {id:"other",label:"Outras figuras e lideranças",color:"other",filter:"other",items:activeEraSpans.filter((item:any)=>(item.category==="other"||item.category==="leaders")&&!item.genealogical_group)}
                        ].filter((lane:any)=>lane.items.length>0&&timelineCategories[lane.filter as keyof typeof timelineCategories]).map((lane:any)=>{
                          const rows:number[]=[];
                          const positioned=lane.items.map((item:any)=>{
                            const rawStart=activeEraAxisMode==="sequence"?item.sequence_start:item.start_year;
                            const rawEnd=activeEraAxisMode==="sequence"?item.sequence_end:item.end_year;
                            const start=Number.isFinite(rawStart)?rawStart:timelineMinYear;
                            const end=Number.isFinite(rawEnd)?rawEnd:start;
                            const left=((start-timelineMinYear)/timelineYearRange)*100;
                            const right=((end-timelineMinYear)/timelineYearRange)*100;
                            return {item,left,width:Math.max(0.7,right-left)};
                          }).sort((a:any,b:any)=>a.left-b.left);
                          const items=positioned.map(({item,left,width}:any)=>{
                            let row=rows.findIndex((rowEnd)=>rowEnd<=left);
                            if(row<0)row=rows.length;
                            rows[row]=left+Math.max(width,2.8)+0.6;
                            return {item,left,width,row};
                          });
                          return <div className="timeline-unified-lane" key={lane.id}>
                            <strong>{lane.label}</strong>
                            <div className="timeline-unified-track" style={{height:`${Math.max(1,rows.length)*36+12}px`}}>
                              <div className="timeline-unified-track-cursor" style={{left:cursorPosition+"%"}}/>
                              {items.map(({item,left,width,row}:any)=>{
                                const selected=selectedGraphicalItem?.type==="span"&&selectedGraphicalItem.id===item.id;
                                const current=highlightedTimelineSpanIds.has(item.id);
                                return <button type="button" key={item.id} title={item.name} className={`timeline-public-bar ${lane.color} ${current?"is-current ":""}${selected?"is-selected":""}`} style={{left:left+"%",width:width+"%",top:(row*36+6)+"px"}} onClick={()=>{setSelectedGraphicalItem(selected?null:{type:"span",id:item.id});setTimelineCursorYear((activeEraAxisMode==="sequence"?item.sequence_start:item.start_year));}}>{item.name}</button>;
                              })}
                            </div>
                          </div>;
                        })}
                      </div>
                    </div>
                  </div>
                  {(() => {
                    const selectedSpan=selectedGraphicalItem?.type==="span"?activeEraSpans.find((item:any)=>item.id===selectedGraphicalItem.id):null;
                    const selectedEvent=selectedGraphicalItem?.type==="event"?activeEraEvents.find((item:any)=>item.id===selectedGraphicalItem.id):null;
                    const selected=selectedSpan??selectedEvent;
                    if(!selected)return <p className="timeline-graphical-hint">Selecione um marco na linha do tempo para abrir os detalhes.</p>;
                    return <article className="timeline-graphical-detail">
                      <div className="timeline-graphical-detail-heading"><div><small>{selectedEvent?"ACONTECIMENTO":"PERSONAGEM OU PERÍODO"}</small><h5>{selected.name??selected.title}</h5></div><button type="button" onClick={()=>setSelectedGraphicalItem(null)} aria-label="Fechar detalhes">×</button></div>
                      <p className="timeline-graphical-detail-date">{selected.date_label}</p>
                      {selected.category==="prophets"&&selected.ministry_region&&<p><strong>Área de atuação:</strong> {({north:"Reino do Norte (Israel)",south:"Reino do Sul (Judá)",both:"Israel e Judá",united:"Monarquia unida",exile:"Comunidade no exílio",foreign:"Outros povos"} as Record<string,string>)[selected.ministry_region]}</p>}
                      <p>{selected.note??selected.description}</p>
                      {selected.lifespan_years!=null&&<p><strong>Idade total registrada:</strong> {selected.lifespan_years} anos</p>}{selected.chronology_basis&&<p><strong>Como foi calculado:</strong> {selected.chronology_basis}</p>}{selected.references?.length>0&&<p><strong>Referências bíblicas:</strong> {selected.references.join(" · ")}</p>}
                      {selected.sources?.length>0&&<p><strong>Fontes cronológicas:</strong> {selected.sources.join(" · ")}</p>}
                      {selected.historical_context_note&&<p>{selected.historical_context_note}</p>}
                    </article>;
                  })()}
                  <p className="timeline-lane-caveat">{globalTimeline.dating_note} As barras indicam intervalos aproximados; não significam necessariamente atuação contínua nem resolvem por si mesmas corregências ou datas debatidas.</p>
                </section>}
              </>}
              {timelineView === "compact" ? <>
                {timelineCategories.events ? <div className="timeline-unified-compact-scroll">
                  <div className="timeline-unified-compact study-timeline-unified-compact" style={{ minWidth: `${Math.max(studyTimelineSegments.length * 190, 1100)}px` }}>
                    <div className="timeline-unified-era-band">{studyTimelineSegments.map((segment: any) => <div key={segment.id} style={{ left: `${segment.left}%`, width: `${segment.width}%` }}><strong>{segment.title}</strong><small>{segment.period}</small></div>)}</div>
                    <div className="timeline-unified-event-track">
                      <div className="timeline-unified-main-line"/>
                      {compactCursorPosition !== null && <div className="timeline-study-compact-cursor" style={{ left: `${compactCursorPosition}%` }} aria-label="Posição histórica do acontecimento relacionado ao estudo"/>}
                      {studyCompactEvents.map((event: any, index: number) => {
                        const era = (globalTimeline.eras ?? []).find((item: any) => item.id === event.era_id);
                        const active = highlightedTimelineIds.has(event.id);
                        const selected = selectedCompactEventId === event.id;
                        return <button type="button" key={event.id} title={(era?.title ?? "") + " — " + event.title} className={`timeline-unified-event ${index % 2 ? "below" : "above"} ${timelineEventMarkerClass(event)} ${active ? "is-current" : ""} ${selected ? "is-selected" : ""}`} style={{ left: `${studyTimelinePositionOf(event)}%` }} onClick={() => setSelectedCompactEventId(selected ? "" : event.id)} aria-pressed={selected}>
                          <i/><span><small>{event.date_label}</small><strong>{event.title}</strong></span>
                        </button>;
                      })}
                    </div>
                  </div>
                </div> : <p className="compact-timeline-hint">A camada de acontecimentos está desativada. Ative-a para exibir os marcos bíblicos.</p>}
                {(() => {
                  const selected=visibleTimelineEvents.find((event:any)=>event.id===selectedCompactEventId);
                  if (!selected) return <p className="compact-timeline-hint">Selecione um acontecimento na linha para consultar sua descrição, referências e estimativas.</p>;
                  return <article className="compact-timeline-detail">
                    <div className="compact-timeline-detail-heading"><div><small>ACONTECIMENTO SELECIONADO</small><h4>{selected.title}</h4></div><button type="button" onClick={()=>setSelectedCompactEventId("")} aria-label="Fechar detalhes">×</button></div>
                    <p className="compact-timeline-detail-date">{selected.date_label}</p><p>{selected.description}</p>
                    {selected.historical_context_note && <p>{selected.historical_context_note}</p>}
                    {selected.historical_figures?.length>0 && <div className="timeline-historical-figures"><strong>Reis e profetas do período</strong><ul>{selected.historical_figures.map((figure:any,index:number)=><li key={index}><b>{figure.name}</b> — {figure.role} <small>{figure.references}</small></li>)}</ul></div>}
                    {selected.references?.length>0 && <small><strong>Referências bíblicas:</strong> {selected.references.join(" · ")}</small>}
                    {selected.sources?.length>0 && <small><strong>Base cronológica:</strong> {selected.sources.join(" · ")}</small>}
                    {selected.dating_explanation && <p>{selected.dating_explanation}</p>}
                    {selected.chronology_steps?.length>0 && <ol>{selected.chronology_steps.map((step:any,index:number)=><li key={index}><strong>{step.label}</strong><span>{step.duration}</span><small><b>Base bíblica:</b> {step.basis}</small><p>{step.note}</p></li>)}</ol>}
                  </article>;
                })()}
              </> : timelineView === "detailed" && timelineCategories.events ? <div className="global-timeline-eras">{(globalTimeline.eras ?? []).map((era:any, eraIndex:number) => {
                const events=visibleTimelineEvents.filter((event:any)=>event.era_id===era.id);
                const hasMatch=events.some((event:any)=>highlightedTimelineIds.has(event.id));
                return <details className={`global-timeline-era ${hasMatch ? "has-current-event" : ""}`} key={era.id} open={hasMatch || eraIndex===0}>
                  <summary><span className="global-timeline-era-number">{String(eraIndex+1).padStart(2,"0")}</span><span className="global-timeline-era-title"><strong>{era.title}</strong><small>{era.period}</small></span><span className="global-timeline-era-count">{events.length} marcos</span></summary>
                  <p className="global-timeline-era-description">{era.description}</p>
                  <div className="global-timeline-events">{events.map((event:any)=> {
                    const active=highlightedTimelineIds.has(event.id);
                    return <article className={`global-timeline-event ${active ? "is-current" : ""}`} key={event.id}>
                      <div className="global-timeline-event-marker" aria-hidden="true"/>
                      <div className="global-timeline-event-content"><div className="global-timeline-event-meta"><time>{event.date_label}</time>{active && <span>RELACIONADO AO ESTUDO</span>}{event.precision==="disputed" || event.precision==="approximate_disputed" ? <em>DATA DISCUTIDA</em> : event.precision==="undated" ? <em>SEM DATA ABSOLUTA</em> : event.precision==="approximate" ? <em>APROXIMADA</em> : null}</div>
                        <h4>{event.title}</h4><p>{event.description}</p>
                        {event.historical_context_note && <p>{event.historical_context_note}</p>}
                        {event.historical_figures?.length>0 && <div className="timeline-historical-figures"><strong>Reis e profetas do período</strong><ul>{event.historical_figures.map((figure:any,index:number)=><li key={index}><b>{figure.name}</b> — {figure.role} <small>{figure.references}</small></li>)}</ul></div>}
                        {event.references?.length>0 && <small><strong>Referências bíblicas:</strong> {event.references.join(" · ")}</small>}
                        {event.sources?.length>0 && <small className="global-timeline-source"><strong>Base cronológica:</strong> {event.sources.join(" · ")}</small>}
                        {(event.chronology_steps?.length>0 || event.dating_explanation) && <details className="global-timeline-event-details">
                          <summary>Como reconstruímos esta sequência?</summary>
                          {event.dating_explanation && <p>{event.dating_explanation}</p>}
                          {event.chronology_steps?.length>0 && <ol>{event.chronology_steps.map((step:any,index:number)=><li key={index}><strong>{step.label}</strong><span>{step.duration}</span><small><b>Base bíblica:</b> {step.basis}</small><p>{step.note}</p></li>)}</ol>}
                        </details>}
                      </div>
                    </article>;
                  })}</div>
                </details>;
              })}</div> : timelineView === "detailed" && !timelineCategories.events ? <p className="compact-timeline-hint">A camada de acontecimentos está desativada. Ative-a para consultar a cronologia completa.</p> : null}
              <p className="global-timeline-dating-note">{globalTimeline.dating_note}</p>
            </>}
          </section>}

          {(activeTab === "geography" || exportingStudyPdf) && <section className="panel"><div className="panel-heading"><div><h3>Mapas bíblicos e geográficos</h3><p>Jornadas sobre a geografia atual e mapas históricos esquemáticos para reinos e territórios antigos.</p></div><span className="panel-hint">MAPA DE ÉPOCA</span></div>{publishedMaps.length > 0 ? <div className="published-historical-map"><article className="published-map-card"><div className="panel-heading"><div><h4>{publishedMaps[0].title}</h4><p>{publishedMaps[0].event_description}</p></div><span className="panel-hint">MAPA APROVADO</span></div>{publishedMaps[0].map_plan?.verified_locations?.length ? <><DynamicStudyMap title={publishedMaps[0].title} eventDescription={publishedMaps[0].event_description} mapPlan={publishedMaps[0].map_plan} selectedPointId={selectedNarrativeStageId} onStageSelect={(point) => setSelectedNarrativeStageId(point.id)} /><p className="narrative-map-reference-hint">Mapa e texto caminham juntos: percorra as etapas na ordem da narrativa e a referência correspondente é destacada no estudo; clicar numa referência do estudo que corresponda a uma etapa seleciona essa etapa aqui.</p></> : (publishedMaps[0].map_plan?.atlas_key || geography?.historical_atlas?.key) === "abraham-journey" ? <HistoricalJourneyMap atlasKey="abraham-journey" eventContext={publishedMaps[0].map_plan} /> : (publishedMaps[0].map_plan?.atlas_key || geography?.historical_atlas?.key) ? <HistoricalAtlas atlasKey={(publishedMaps[0].map_plan?.atlas_key || geography?.historical_atlas?.key) as any} eventContext={publishedMaps[0].map_plan} /> : <p className="notice">Este mapa foi criado em um formato anterior e ainda não possui uma camada geográfica identificada.</p>}</article></div> : <div className="notice"><strong>Este estudo ainda não possui um mapa histórico aprovado.</strong><p>{result.map_generation?.status === "queued" ? "A proposta de mapa está sendo preparada em segundo plano e ficará pendente de avaliação na Central Editorial. Ela só será exibida aqui depois de aprovada." : result.map_generation?.status === "provider_unavailable" ? "Este estudo tem um acontecimento geográfico relevante, mas a geração automática de mapas não está configurada ou ativa. A equipe poderá gerar a proposta depois de configurar o provedor de imagens." : result.map_generation?.status === "not_available" ? "Este estudo tem um acontecimento geográfico relevante, mas ainda não existe uma proposta de mapa disponível para esta versão. A equipe editorial poderá prepará-la." : "Quando houver um acontecimento geográfico relevante, a equipe editorial poderá gerar uma proposta com IA. O mapa só será exibido aqui depois de aprovado, e suas localidades e hipóteses serão apresentadas separadamente."}</p></div>}</section>}

          {(activeTab === "commentary" || exportingStudyPdf) && <section className="panel"><div className="panel-heading"><div><h3>Temas e perspectivas teológicas</h3><p>As posições abaixo são sínteses geradas a partir do estudo, não citações literais de autores.</p></div><span className="panel-hint">ANÁLISE TEOLÓGICA</span></div><div className="commentary-grid">{(study.theological_topics ?? []).filter((item:any)=>item?.topic&&item?.interpretations?.some((position:any)=>position?.explanation?.trim())).map((item: any, index: number) => <article className="commentary-card" key={`${item.topic}-${index}`}><span className="commentary-tradition">TEMA TEOLÓGICO</span><h4>{item.topic}</h4>{(item.interpretations ?? []).filter((position:any)=>position?.explanation?.trim()).map((position: any, i: number) => <p key={i}><strong>{position.position||"Perspectiva"}:</strong> {position.explanation}</p>)}</article>)}</div>{!study.theological_topics?.some((item:any)=>item?.topic&&item?.interpretations?.some((position:any)=>position?.explanation?.trim())) && <p className="notice">Ainda não há análises teológicas desenvolvidas para este estudo. Gere novamente a área teológica na Central Editorial.</p>}
            {(study.historical_interpretations ?? []).some((item:any)=>item?.author&&item?.summary?.trim()&&item?.connection_to_passage?.trim()) && <section className="historical-commentary"><div className="panel-heading"><div><h3>História da interpretação cristã</h3><p>Leituras de autores de diferentes períodos da história da Igreja, apresentadas como sínteses e não como citações literais.</p></div><span className="panel-hint">REFERÊNCIAS A CONFERIR</span></div>{study.historical_interpretations.filter((item:any)=>item?.author&&item?.summary?.trim()&&item?.connection_to_passage?.trim()).map((item: any, i: number) => <article className="historical-commentary-card" key={i}><div><span>{[item.period,item.tradition].filter(Boolean).join(" · ")}</span><h4>{item.author}</h4><small>{item.work}{item.locator ? ` · ${item.locator}` : ""}</small></div><p>{item.summary}</p><p><strong>Relação com a passagem:</strong> {item.connection_to_passage}</p>{item.research_note&&<p className="historical-research-note"><strong>Conferência editorial:</strong> {item.research_note} A referência ainda não foi verificada na obra original.</p>}</article>)}</section>}
            {(study.traditions_and_evidence ?? []).some((item:any)=>item?.tradition_or_claim&&item?.description?.trim()&&item?.evidence?.trim()) && <section className="historical-commentary"><div className="panel-heading"><div><h3>Tradições e evidências históricas</h3><p>Registro de como cada tradição é transmitida e do que as fontes permitem afirmar. A documentação de uma tradição não comprova automaticamente o acontecimento narrado por ela.</p></div><span className="panel-hint">FONTES E EVIDÊNCIAS</span></div>{study.traditions_and_evidence.filter((item:any)=>item?.tradition_or_claim&&item?.description?.trim()&&item?.evidence?.trim()).map((item:any,i:number)=><article className="historical-commentary-card" key={i}><div><span>{item.source_type?.replaceAll("_"," ")} · {item.confidence}</span><h4>{item.tradition_or_claim}</h4></div><p>{item.description}</p>{item.earliest_attestation&&<p><strong>Primeiro testemunho conhecido:</strong> {item.earliest_attestation}</p>}<p><strong>Evidências:</strong> {item.evidence}</p>{item.assessment&&<p><strong>Avaliação e limites:</strong> {item.assessment}</p>}{item.references?.length>0 && <ul>{item.references.filter((ref:any)=>ref?.source?.trim()).map((ref:any,j:number)=><li key={j}><strong>{ref.source}</strong>{ref.locator ? ` · ${ref.locator}` : ""}{ref.url ? <> · <a href={ref.url} target="_blank" rel="noreferrer">Consultar fonte</a></> : ""}</li>)}</ul>}</article>)}</section>}
            <div className="source-note">As interpretações devem ser conferidas com as fontes indicadas. Não atribuímos opiniões a autores sem referência verificável.</div></section>}

          {study.interpretive_context && <section className="panel interpretive-context-panel"><div className="panel-heading"><div><h3>Leitura contextual obrigatória</h3><p>A interpretação começa pelo contexto original do texto; esta leitura orienta todas as demais partes do estudo.</p></div><span className="panel-hint">BASE EXEGÉTICA</span></div><div className="context-grid">{[["Contexto literário",study.interpretive_context.literary_context],["Contexto do livro",study.interpretive_context.book_context],["Quem fala e a quem",study.interpretive_context.speaker_and_audience],["Cenário histórico e cultural",study.interpretive_context.historical_cultural_context],["Contexto geográfico",study.interpretive_context.geographical_context],["Relações bíblicas",study.interpretive_context.biblical_canonical_context],["Contexto teológico",study.interpretive_context.theological_context],["Sentido no contexto original",study.interpretive_context.original_meaning],["Limites da interpretação",study.interpretive_context.interpretive_limits]].filter((entry)=>entry[1]).map(([title,content])=><article className="context-card" key={title as string}><h4>{title}</h4><p>{content as string}</p></article>)}</div></section>}
           {study.near_context && ((study.near_context.preceding_events ?? []).length > 0 || (study.near_context.later_developments ?? []).length > 0 || (study.near_context.character_trajectories ?? []).length > 0 || (study.near_context.narrative_echoes ?? []).length > 0) && <section className="panel near-context-panel"><div className="panel-heading"><div><h3>O que aconteceu antes e depois?</h3><p>A trajetória dos acontecimentos e dos personagens ajuda a compreender o peso desta passagem.</p></div><span className="panel-hint">CONTEXTO NARRATIVO</span></div>{(study.near_context.preceding_events ?? []).length > 0 && <article className="context-card"><h4>O que veio antes</h4>{study.near_context.preceding_events.map((item:any,i:number)=><div key={i}><strong>{item.reference} · {item.event}</strong><p>{item.connection}</p><small>{({explicit:"Explícito no texto",strong_narrative_link:"Conexão narrativa forte",inference:"Inferência interpretativa",uncertain:"Incerto"} as Record<string,string>)[item.evidence_level] ?? item.evidence_level}</small></div>)}</article>}{(study.near_context.character_trajectories ?? []).length > 0 && <div className="context-grid">{study.near_context.character_trajectories.map((item:any,i:number)=><article className="context-card" key={i}><h4>Trajetória de {item.character}</h4><p><strong>Histórico:</strong> {item.prior_history}</p><p><strong>Relação com a passagem:</strong> {item.relation_to_passage}</p>{item.textual_emotional_evidence && <p><strong>O que o texto revela:</strong> {item.textual_emotional_evidence}</p>}{item.cautious_inference && <p><strong>Inferência cautelosa:</strong> {item.cautious_inference}</p>}</article>)}</div>}{(study.near_context.narrative_echoes ?? []).length > 0 && <div className="context-grid">{study.near_context.narrative_echoes.map((item:any,i:number)=><article className="context-card" key={i}><h4>Conexão narrativa</h4><p><strong>{item.earlier_reference}</strong> ↔ <strong>{item.current_reference}</strong></p><p>{item.shared_detail}</p><p>{item.interpretive_significance}</p><small>{({explicit:"Explícito no texto",strong_narrative_link:"Conexão narrativa forte",inference:"Inferência interpretativa",uncertain:"Incerto"} as Record<string,string>)[item.evidence_level] ?? item.evidence_level}</small></article>)}</div>}{(study.near_context.later_developments ?? []).length > 0 && <article className="context-card"><h4>O que acontece depois</h4>{study.near_context.later_developments.map((item:any,i:number)=><div key={i}><strong>{item.reference} · {item.development}</strong><p>{item.connection}</p><small>{({explicit:"Explícito no texto",strong_narrative_link:"Conexão narrativa forte",inference:"Inferência interpretativa",uncertain:"Incerto"} as Record<string,string>)[item.evidence_level] ?? item.evidence_level}</small></div>)}</article>}</section>}
           {study.exegetical_analysis && <section className="panel exegetical-analysis-panel"><div className="panel-heading"><div><h3>Análise exegética</h3><p>Como as evidências do texto sustentam sua interpretação.</p></div><span className="panel-hint">ARGUMENTO DO TEXTO</span></div>{study.exegetical_analysis.central_question && <article className="context-card"><h4>Questão central</h4><p>{study.exegetical_analysis.central_question}</p></article>}{study.exegetical_analysis.main_thesis && <article className="context-card"><h4>Tese interpretativa</h4><p>{study.exegetical_analysis.main_thesis}</p></article>}<div className="context-grid">{(study.exegetical_analysis.development ?? []).map((item:any,i:number)=><article className="context-card exegetical-step" key={i}><span>{item.reference || `Movimento ${i+1}`}</span><h4>{item.observation}</h4><p><strong>Raciocínio:</strong> {item.reasoning}</p><p><strong>Interpretação:</strong> {item.interpretation}</p>{item.limits && <p><strong>Limites:</strong> {item.limits}</p>}</article>)}</div>{(study.exegetical_analysis.alternative_readings ?? []).length > 0 && <div className="exegetical-alternatives"><h4>Leituras alternativas relevantes</h4>{study.exegetical_analysis.alternative_readings.map((item:any,i:number)=><article className="context-card" key={i}><h4>{item.reading}</h4><p><strong>Argumentos:</strong> {item.arguments}</p><p><strong>Avaliação:</strong> {item.assessment}</p></article>)}</div>}</section>}
          <section className="context-grid">{(study.historical_context ?? []).map((item: any, index: number) => <article className="context-card" key={`${item.title}-${index}`}><span>CONTEXTO · {item.confidence ?? "A VERIFICAR"}</span><h4>{item.title}</h4><p>{item.content}</p></article>)}</section>
          {(study.original_language_notes ?? []).length > 0 && <section className="panel original-language-panel"><div className="panel-heading"><div><h3>Idiomas originais: o que o texto revela</h3><p>Nuances do hebraico, aramaico e grego que ajudam a perceber aspectos nem sempre evidentes nas traduções.</p></div><span className="panel-hint">ANÁLISE LINGUÍSTICA</span></div><div className="context-grid">{study.original_language_notes.map((item: any, i: number) => <article className="context-card original-language-card" key={i}><div className="original-language-meta"><span>{({greek:"GREGO KOINÉ",hebrew:"HEBRAICO",aramaic:"ARAMAICO"} as Record<string,string>)[item.language] ?? item.language}</span><span>{({lexical:"VOCABULÁRIO",grammatical:"GRAMÁTICA",literary:"RECURSO LITERÁRIO",textual_variant:"VARIANTE TEXTUAL"} as Record<string,string>)[item.kind] ?? item.kind}</span><span>{({clear:"BEM ESTABELECIDO",probable:"PROVÁVEL",disputed:"DISCUTIDO"} as Record<string,string>)[item.confidence] ?? item.confidence}</span></div><h4>{item.original_text}{item.transliteration ? ` · ${item.transliteration}` : ""}</h4>{item.grammatical_form && <p><strong>Forma:</strong> {item.grammatical_form}</p>}<p><strong>Sentido no contexto:</strong> {item.contextual_meaning}</p><p><strong>O que a tradução pode não mostrar:</strong> {item.translation_note}</p><p><strong>Importância para a interpretação:</strong> {item.interpretive_significance}</p>{item.references?.length > 0 && <small>Referências: {item.references.join(" · ")}</small>}</article>)}</div></section>}
          {(study.text_observations ?? []).length > 0 && <section className="panel"><div className="panel-heading"><div><h3>Observações do texto</h3><p>Leitura orientada pelas referências bíblicas fornecidas.</p></div></div>{study.text_observations.map((item: any, i: number) => <article className="context-card" key={i}><h4>{item.title}</h4><p>{item.content}</p>{item.references?.length > 0 && <small>{item.references.join(" · ")}</small>}</article>)}</section>}
          {(study.cross_references ?? []).length > 0 && <section className="panel"><div className="panel-heading"><div><h3>Referências cruzadas</h3></div></div><ul>{study.cross_references.map((item: any, i: number) => <li key={i}><strong>{item.reference}:</strong> {item.relationship}</li>)}</ul></section>}
          {(study.pastoral_reflections ?? []).length > 0 && <section className="panel"><div className="panel-heading"><div><h3>Reflexões pastorais</h3></div></div><ul>{study.pastoral_reflections.map((item: any, i: number) => <li key={i}>{editorialText(item)}</li>)}</ul></section>}
          {(study.limitations ?? []).length > 0 && <p className="notice"><strong>Limitações e pontos de atenção</strong><ul>{study.limitations.map((item: any, i: number) => <li key={i}>{editorialText(item)}</li>)}</ul></p>}
          <p className="disclaimer">{result.status === "draft" ? "Este estudo está salvo como rascunho privado e ainda precisa passar pela revisão editorial antes de ser publicado na biblioteca compartilhada." : "Conteúdo de apoio ao estudo bíblico. Confira as referências e fontes indicadas."}</p>
        </section>
  );
}
