import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { apiFetch, downloadApiFile, kidsStoryMissingWarning, kidsStoryReadiness, resolveApiUrl } from "@/lib/api";
import { IllustratedInfographic } from "@/components/study/illustrated-infographic";
import { ShareStudy } from "@/components/study/share-study";
import { PassageText } from "@/components/study/passage-text";
import { ChildGames } from "@/components/study/child-games";
import { HistoricalAtlas } from "@/components/maps/historical-atlas";
import { HistoricalJourneyMap } from "@/components/maps/historical-journey-map";
import { DynamicStudyMap } from "@/components/maps/dynamic-study-map";
import { initialTimelineScrollLeft, labelWidthPercent, packAlternating } from "@/lib/timeline-layout";
import { normalizeAudienceAgeGroup } from "@/lib/audience-age";
import { canExportStudy } from "@/lib/export-access";
import { genealogyPersonForStudy } from "@/lib/genealogy";

export type StudyResult = { study_id: string; status: string; reused?: boolean; study: any; visualizations?: any; origin?: "generated" | "library"; editorialPreview?: boolean; access_level?: "public" | "full"; full_study_locked?: boolean; map_generation?: {status:"queued"|"not_needed"|"provider_unavailable"|"not_available"} };
type Tab = "infographic" | "timeline" | "geography" | "commentary";
export type StudyTab = Tab;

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
function hasText(value: any): boolean { return typeof value === "string" && value.trim().length > 0; }
const CONFIDENCE_LABELS: Record<string, string> = {
  clear: "BEM ESTABELECIDO", well_attested: "BEM ATESTADO", high: "ALTA CONFIANÇA",
  probable: "PROVÁVEL", plausible: "PLAUSÍVEL", approximate: "APROXIMADO",
  disputed: "EM DEBATE", discutido: "EM DEBATE", unverified: "NÃO VERIFICADO",
  estabelecido: "ESTABELECIDO", "provável": "PROVÁVEL", symbolic: "SIMBÓLICO",
};
function confidenceLabel(value: any): string {
  return hasText(value) ? (CONFIDENCE_LABELS[String(value).trim().toLowerCase()] ?? "") : "";
}
const SOURCE_TYPE_LABELS: Record<string, string> = {
  biblical_text: "TEXTO BÍBLICO", ancient_literary: "FONTE LITERÁRIA ANTIGA",
  historical_record: "REGISTRO HISTÓRICO", archaeological: "ARQUEOLOGIA",
  liturgical: "TRADIÇÃO LITÚRGICA", oral_or_local_tradition: "TRADIÇÃO ORAL OU LOCAL",
  modern_scholarship: "PESQUISA MODERNA",
};
const EVIDENCE_LEVEL_LABELS: Record<string, string> = {
  explicit: "Explícito no texto", strong_narrative_link: "Conexão narrativa forte",
  inference: "Inferência interpretativa", uncertain: "Incerto",
};
const TAB_ICONS: Record<Tab, ReactNode> = {
  infographic: <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2" /><circle cx="9" cy="10" r="2" /><path d="M3 17l5-4 4 3 3-2 6 4" /></svg>,
  geography: <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true"><path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2-6-2z" /><path d="M9 4v14M15 6v14" /></svg>,
  timeline: <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true"><path d="M3 12h18" /><circle cx="7" cy="12" r="2" /><circle cx="17" cy="12" r="2" /><path d="M7 12V6M17 12v6" /></svg>,
  commentary: <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true"><path d="M12 6c-2-1.6-4.6-2.2-7.5-1.8v13.6c2.9-.4 5.5.2 7.5 1.8 2-1.6 4.6-2.2 7.5-1.8V4.2C16.6 3.8 14 4.4 12 6z" /><path d="M12 6v13.6" /></svg>,
};
const TAB_LABELS: [Tab, string, string][] = [["infographic", "Infográfico", "01"], ["geography", "Mapa geográfico", "02"], ["timeline", "Linha do tempo", "03"], ["commentary", "Teologia", "04"]];


const STATUS_LABELS: Record<string, string> = {
  draft: "RASCUNHO PRIVADO", in_review: "AGUARDANDO REVISÃO", changes_requested: "DEVOLVIDO PARA CORREÇÃO",
  published: "ESTUDO PUBLICADO", archived: "ARQUIVADO", generating: "GERANDO ESTUDO",
};
function isCompositionTimelineItem(item: any) { return String(item?.id ?? "").startsWith("nt-"); }
function isHistoricalContextTimelineItem(item: any) { return item?.record_type === "historical_context"; }
function timelineEventMarkerClass(item: any) { return isCompositionTimelineItem(item) ? "is-composition" : isHistoricalContextTimelineItem(item) ? "is-historical-context" : "is-biblical-event"; }
function timelineEventKindLabel(item: any) { return isCompositionTimelineItem(item) ? "Composição do texto" : isHistoricalContextTimelineItem(item) ? "Contexto histórico / arqueológico" : "Acontecimento bíblico"; }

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

/** Exibe um estudo completo (abas, infográfico, linha do tempo, geografia, teologia). */
export function StudyView({ result, onStatusChange, initialTab, onTabChange }: { result: StudyResult; onStatusChange?: (status: string) => void; initialTab?: Tab; onTabChange?: (tab: Tab) => void }) {
  const [activeTab, setActiveTab] = useState<Tab>(initialTab ?? "infographic");
  // Aba na URL (quem manda é a página do estudo): voltar/avançar troca a
  // aba sem remontar; clique do leitor avisa a página para gravar na URL.
  // Exportar PDF troca a aba só internamente, sem mexer no histórico.
  useEffect(() => {
    if (initialTab) setActiveTab(initialTab);
  }, [initialTab]);
  const selectTab = (tab: Tab) => { setActiveTab(tab); onTabChange?.(tab); };
  const [workflowBusy, setWorkflowBusy] = useState(false);
  const [workflowMessage, setWorkflowMessage] = useState("");
  const [exportingStudyPdf, setExportingStudyPdf] = useState(false);
  const [exportingKidsPdf, setExportingKidsPdf] = useState(false);
  const [actionsMessage, setActionsMessage] = useState("");
  const [posterMessage, setPosterMessage] = useState("");
  // Exportação Ecclesia/PDF é administrativa: nasce escondida e só
  // aparece para editor_admin/superadmin (leitor nem vê a seção).
  const [canExport, setCanExport] = useState(false);
  useEffect(() => {
    if (result?.status !== "published" || result?.editorialPreview) { setCanExport(false); return; }
    let cancelled = false;
    apiFetch("/api/v1/auth/me")
      .then((r) => (r.ok ? r.json() : null))
      .then((user) => { if (!cancelled) setCanExport(canExportStudy(user)); })
      .catch(() => { if (!cancelled) setCanExport(false); });
    return () => { cancelled = true; };
  }, [result?.status, result?.editorialPreview]);
  const [fullStudyOpen, setFullStudyOpen] = useState(false);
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
  const [timelineCategories, setTimelineCategories] = useState({ rulers: true, prophets: true, events: true, empires: false, other: true });
  const timelineGraphScrollRef = useRef<HTMLDivElement>(null);
  const timelineGraphCalibratedRef = useRef(false);
  const timelineCompactScrollRef = useRef<HTMLDivElement>(null);
  const [studyEventsListOpen, setStudyEventsListOpen] = useState(false);
  const studyEventsDialogRef = useRef<HTMLElement | null>(null);
  const studyEventsOpenerRef = useRef<HTMLElement | null>(null);
  useEffect(() => {
    if (!studyEventsListOpen) return;
    studyEventsOpenerRef.current = document.activeElement as HTMLElement | null;
    const dialog = studyEventsDialogRef.current;
    const focusables = () => Array.from(dialog?.querySelectorAll<HTMLElement>("button:not([disabled])") ?? []);
    const currentEvent = dialog?.querySelector<HTMLElement>(".is-current-study-event");
    (currentEvent ?? focusables()[0])?.focus();
    currentEvent?.scrollIntoView({ block: "center" });
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") { setStudyEventsListOpen(false); return; }
      if (event.key !== "Tab") return;
      const items = focusables();
      if (!items.length) return;
      const first = items[0]; const last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    };
    document.addEventListener("keydown", onKey);
    return () => { document.removeEventListener("keydown", onKey); studyEventsOpenerRef.current?.focus?.(); };
  }, [studyEventsListOpen]);
  useEffect(() => {
    // Só imagens APROVADAS de estudos publicados (endpoint público). Falha silenciosa: o estudo continua legível sem imagens.
    const id = result?.study_id;
    // Limpa antes de buscar: imagem do estudo anterior nunca pode aparecer
    // neste, nem durante a busca nem se ela falhar.
    setSceneImages({});
    if (!id || result?.status !== "published") { return; }
    let cancelled = false;
    fetch(resolveApiUrl(`/api/v1/library/studies/${id}/images`)).then((r) => (r.ok ? r.json() : [])).then((rows: any[]) => {
      if (cancelled) return;
      const map: Record<number, { url: string; title: string }> = {};
      rows.forEach((row) => { map[row.scene_index] = { url: resolveApiUrl(row.public_url), title: row.title }; });
      setSceneImages(map);
    }).catch(() => { if (!cancelled) setSceneImages({}); });
    return () => { cancelled = true; };
  }, [result?.study_id, result?.status]);
  useEffect(() => {
    const id = result?.study_id;
    setPublishedMaps([]);
    if (!id) { return; }
    let cancelled = false;
    // Publicado: endpoint público (visitante e admin veem o mesmo mapa).
    // Não publicado: endpoint autenticado do dono/equipe editorial, para o
    // mapa aprovado aparecer também na prévia e no estudo do próprio autor.
    const request = result?.status === "published"
      ? fetch(resolveApiUrl(`/api/v1/library/studies/${id}/maps`))
      : apiFetch(`/api/v1/library/my-studies/${id}/maps`);
    request
      .then((response) => response.ok ? response.json() : [])
      // Mapa vetorial não tem arquivo: public_url vem null e resolveApiUrl
      // quebraria aqui, zerando a lista no catch — era o mapa invisível.
      .then((rows: any[]) => { if (!cancelled) setPublishedMaps(rows.map((row) => ({...row, image_url: row.public_url ? resolveApiUrl(row.public_url) : null}))); })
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
    // Calibragem só ao abrir a aba/visão: recentrar a cada clique numa
    // barra fazia o gráfico deslizar para a esquerda e cortar os
    // rótulos das faixas ("Registros"…) no iPhone.
    if (activeTab !== "timeline" || timelineView !== "graphical") {
      timelineGraphCalibratedRef.current = false;
      return;
    }
    if (timelineGraphCalibratedRef.current || !globalTimeline) return;
    const container = timelineGraphScrollRef.current;
    if (!container) return;
    // Ao abrir, posiciona no cursor (marco do estudo); barra selecionada
    // tem prioridade. O centro é o da área ao lado do rótulo fixo da
    // faixa, não o da largura total — senão o rótulo sai da tela.
    const marker = container.querySelector<HTMLElement>(".timeline-public-bar.is-selected")
      ?? container.querySelector<HTMLElement>(".timeline-unified-track-cursor");
    if (!marker) return;
    const containerRect = container.getBoundingClientRect();
    const markerRect = marker.getBoundingClientRect();
    const label = container.querySelector<HTMLElement>(".timeline-unified-lane > strong");
    const targetLeft = initialTimelineScrollLeft({
      markerCenterPx: markerRect.left - containerRect.left + container.scrollLeft + markerRect.width / 2,
      containerWidthPx: container.clientWidth,
      labelWidthPx: label?.offsetWidth ?? 0,
      maxScrollLeftPx: container.scrollWidth - container.clientWidth,
    });
    container.scrollTo({ left: targetLeft, behavior: "auto" });
    timelineGraphCalibratedRef.current = true;
  }, [activeTab, timelineView, globalTimeline]);
  useEffect(() => {
    if (activeTab !== "timeline" || timelineView !== "compact") return;
    const container = timelineCompactScrollRef.current;
    if (!container) return;
    const marker = container.querySelector<HTMLElement>(".timeline-unified-event.is-selected")
      ?? container.querySelector<HTMLElement>(".timeline-unified-event.is-current");
    if (!marker) return;
    const containerRect = container.getBoundingClientRect();
    const markerRect = marker.getBoundingClientRect();
    const targetLeft = markerRect.left - containerRect.left + container.scrollLeft + markerRect.width / 2 - container.clientWidth / 2;
    container.scrollTo({ left: Math.max(0, targetLeft), behavior: "smooth" });
  }, [activeTab, timelineView, globalTimeline]); // clique num cartão não recentra a rolagem
  const visualizations = result?.visualizations ?? study?.visualizations ?? {};
  const highlightedTimelineIds = new Set<string>(globalTimeline?.highlighted_event_ids ?? []);
  const highlightedTimelineSpanIds = new Set<string>(globalTimeline?.highlighted_span_ids ?? []);
  const timelineEvents = globalTimeline?.events ?? [];
  const visibleTimelineEvents = timelineCategories.events ? timelineEvents : [];
  const timelineSpans = globalTimeline?.spans ?? [];
  // Dentro do estudo, só o período da passagem: a cronologia inteira mora
  // na página própria (/linha-do-tempo), acessível pelo link do painel.
  const highlightedEraId = timelineSpans.find((span: any) => highlightedTimelineSpanIds.has(span.id))?.era_id ?? timelineEvents.find((event: any) => highlightedTimelineIds.has(event.id))?.era_id;
  const activeTimelineEraId = highlightedEraId ?? "";
  const studyEraIds = activeTimelineEraId === "origens" || activeTimelineEraId === "genealogias" ? ["origens", "genealogias"] : [activeTimelineEraId];
  const studyTimelineSegments = (globalTimeline?.eras ?? []).filter((era: any) => era.id !== "genealogias" && studyEraIds.includes(era.id)).map((era: any, index: number, rows: any[]) => ({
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
  const studyCompactAllEvents = timelineEvents.filter((event: any) => studyEraIds.includes(event.era_id)).sort((a: any, b: any) => studyTimelinePositionOf(a) - studyTimelinePositionOf(b));
  // Resumida do estudo: só os marcos do estudo e os vizinhos imediatos
  // (2 antes, 2 depois); a era inteira fica na gráfica/completa e na
  // cronologia geral. Sem marco associado, mantém a era para não esvaziar.
  const studyCompactEvents = (() => {
    const highlightedIndexes = studyCompactAllEvents
      .map((event: any, index: number) => highlightedTimelineIds.has(event.id) ? index : -1)
      .filter((index: number) => index >= 0);
    if (!highlightedIndexes.length) return studyCompactAllEvents;
    const keep = new Set<number>();
    highlightedIndexes.forEach((index: number) => {
      for (let offset = -2; offset <= 2; offset += 1) {
        if (index + offset >= 0 && index + offset < studyCompactAllEvents.length) keep.add(index + offset);
      }
    });
    return studyCompactAllEvents.filter((_: any, index: number) => keep.has(index));
  })();
  const compactCursorEvent = studyCompactEvents.find((item: any) => item.id === selectedCompactEventId) ?? studyCompactEvents.find((item: any) => highlightedTimelineIds.has(item.id));
  const compactCursorPosition = compactCursorEvent ? studyTimelinePositionOf(compactCursorEvent) : null;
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
  // Visitante do estudo publicado não vê bastidores editoriais.
  const isPublicView = result.status === "published" && !result.editorialPreview;
  const theologicalTopics = (study?.theological_topics ?? []).filter((item: any) => hasText(item?.topic) && (item?.interpretations ?? []).some((position: any) => hasText(position?.explanation)));
  const historicalInterpretations = (study?.historical_interpretations ?? []).filter((item: any) => hasText(item?.author) && hasText(item?.summary) && hasText(item?.connection_to_passage));
  const traditionsAndEvidence = (study?.traditions_and_evidence ?? []).filter((item: any) => hasText(item?.tradition_or_claim) && hasText(item?.description) && hasText(item?.evidence));
  // "Contexto teológico" resumido não repete a aba Teologia (análise completa lá).
  const contextEntries: [string, string][] = ([
    ["Contexto literário", study?.interpretive_context?.literary_context],
    ["Contexto do livro", study?.interpretive_context?.book_context],
    ["Quem fala e a quem", study?.interpretive_context?.speaker_and_audience],
    ["Cenário histórico e cultural", study?.interpretive_context?.historical_cultural_context],
    ["Contexto geográfico", study?.interpretive_context?.geographical_context],
    ["Relações bíblicas", study?.interpretive_context?.biblical_canonical_context],
    ...(theologicalTopics.length ? [] : [["Contexto teológico", study?.interpretive_context?.theological_context] as [string, string]]),
    ["Limites da interpretação", study?.interpretive_context?.interpretive_limits],
  ] as [string, any][]).filter((entry) => hasText(entry[1]));
  const historicalContextItems = (study?.historical_context ?? []).filter((item: any) => hasText(item?.title) && hasText(item?.content));
  const originalLanguageItems = (study?.original_language_notes ?? []).filter((item: any) => hasText(item?.original_text) && hasText(item?.contextual_meaning));
  const textObservations = (study?.text_observations ?? []).filter((item: any) => hasText(item?.title) && hasText(item?.content));
  const crossReferences = (study?.cross_references ?? []).filter((item: any) => hasText(item?.reference) && hasText(item?.relationship));
  const allPastoralReflections = (study?.pastoral_reflections ?? []).map((item: any) => editorialText(item)).filter((item: string) => item.trim());
  // A primeira reflexão é a conclusão do infográfico; abaixo, sem repetir.
  const pastoralReflections = allPastoralReflections.slice(1);
  const alternativeReadings = (study?.exegetical_analysis?.alternative_readings ?? []).filter((item: any) => {
    if (!hasText(item?.reading)) return false;
    const reading = normalizeReferenceText(item.reading);
    // Debate já tratado como tema teológico não reaparece abaixo das abas.
    return !theologicalTopics.some((topic: any) => {
      const title = normalizeReferenceText(topic.topic);
      return title.length >= 8 && (reading.includes(title) || title.includes(reading));
    });
  });
  const limitationItems = (study?.limitations ?? []).map((item: any) => editorialText(item)).filter((item: string) => item.trim());
  const hasNearContext = Boolean(study.near_context && ((study.near_context.preceding_events ?? []).some((item: any) => hasText(item?.event)) || (study.near_context.later_developments ?? []).some((item: any) => hasText(item?.development)) || (study.near_context.character_trajectories ?? []).some((item: any) => hasText(item?.character) && (hasText(item?.prior_history) || hasText(item?.relation_to_passage))) || (study.near_context.narrative_echoes ?? []).some((item: any) => hasText(item?.shared_detail))));
  const hasExegesis = Boolean(study.exegetical_analysis && (hasText(study.exegetical_analysis.central_question) || hasText(study.exegetical_analysis.main_thesis) || (study.exegetical_analysis.development ?? []).some((item: any) => hasText(item?.observation))));
  // Lugares do estudo para a aba de geografia sem mapa aprovado.
  const geographyPlaces: { name: string; detail: string }[] = (() => {
    const rows: { name: string; detail: string }[] = [];
    const seen = new Set<string>();
    const push = (name: any, detailParts: any[]) => {
      if (!hasText(name)) return;
      const key = normalizeReferenceText(String(name));
      if (seen.has(key)) return;
      seen.add(key);
      rows.push({ name: String(name), detail: detailParts.filter(hasText).join(" · ") });
    };
    (geography?.points ?? []).forEach((item: any) => push(item?.name, [item?.modern_name, item?.passage, item?.note]));
    (geography?.map_plan?.route_stages ?? []).forEach((item: any) => push(item?.place, [item?.modern_equivalent, item?.reference, item?.note]));
    (study?.geography ?? []).forEach((item: any) => push(item?.place_name ?? item?.name, [item?.reference, item?.note]));
    (geography?.contextual_references ?? []).forEach((item: any) => push(item?.name, [item?.reference, item?.note]));
    (geography?.unresolved_places ?? []).forEach((item: any) => push(item?.name, [item?.reference, item?.note]));
    return rows.slice(0, 12);
  })();
  const hasUsableMap = publishedMaps.length > 0 && Boolean(
    publishedMaps[0].map_plan?.verified_locations?.length
    || publishedMaps[0].map_plan?.atlas_key || geography?.historical_atlas?.key);
  const fullStudySections: [string, string][] = ([
    contextEntries.length ? ["leitura-contextual", "Leitura contextual"] : null,
    hasNearContext ? ["contexto-narrativo", "Antes e depois"] : null,
    hasExegesis ? ["analise-exegetica", "Análise exegética"] : null,
    historicalContextItems.length ? ["contexto-historico", "Contexto histórico"] : null,
    originalLanguageItems.length ? ["idiomas-originais", "Idiomas originais"] : null,
    textObservations.length ? ["observacoes-texto", "Observações do texto"] : null,
    crossReferences.length ? ["referencias-cruzadas", "Referências cruzadas"] : null,
    pastoralReflections.length ? ["reflexoes-pastorais", "Reflexões pastorais"] : null,
    limitationItems.length ? ["limitacoes", "Limitações"] : null,
  ] as ([string, string] | null)[]).filter(Boolean) as [string, string][];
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
    // Só a referência sublinhada (affordance visível) leva ao mapa:
    // clicar em texto comum do estudo nunca pula de aba de surpresa.
    const marked = target.closest(".narrative-map-reference-link") as HTMLElement | null;
    if (!marked || marked.closest(".narrative-map, button, a, input, select, textarea, label, summary")) return;
    const stage = narrativeStages.find((item) => item.id === marked.dataset.stageId);
    if (stage) {
      setSelectedNarrativeStageId(stage.id);
      selectTab("geography");
    }
  };
  const handleNarrativeReferenceKey = (event: any) => {
    if (event.key !== "Enter" && event.key !== " ") return;
    const target = event.target as HTMLElement;
    if (!target.classList?.contains("narrative-map-reference-link")) return;
    event.preventDefault();
    handleNarrativeReferenceClick(event);
  };
  // Marca as referências que correspondem a uma etapa do mapa: sublinhado
  // pontilhado + título explicando o destino, focável pelo teclado.
  useEffect(() => {
    const root = document.getElementById("estudo-gerado");
    if (!root || !narrativeStages.length) return;
    const marked: HTMLElement[] = [];
    root.querySelectorAll("span, strong, small, h4, li").forEach((node) => {
      const el = node as HTMLElement;
      if (el.closest(".narrative-map, .tabbar, .study-heading, .poster-infographic, button, a, summary")) return;
      if (el.querySelector(".narrative-map-reference-link")) return;
      const text = (el.textContent || "").trim();
      if (text.length < 3 || text.length > 140) return;
      const stage = narrativeStages.find((item) => referenceMatchesText(item.passage, text));
      if (!stage) return;
      // Não marca o pai se um filho curto já carrega a referência.
      const childCarries = Array.from(el.children).some((child) => {
        const childText = (child.textContent || "").trim();
        return childText.length >= 3 && childText.length <= 140
          && narrativeStages.some((item) => referenceMatchesText(item.passage, childText));
      });
      if (childCarries) return;
      el.classList.add("narrative-map-reference-link");
      el.dataset.stageId = stage.id;
      el.title = `Ver no mapa: ${stage.name || stage.passage}`;
      if (!el.hasAttribute("tabindex")) el.tabIndex = 0;
      marked.push(el);
    });
    return () => marked.forEach((el) => {
      el.classList.remove("narrative-map-reference-link");
      delete el.dataset.stageId;
      el.removeAttribute("title");
      el.removeAttribute("tabindex");
    });
  });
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

  async function exportKidsStory() {
    if (!result?.study_id) return;
    setExportingKidsPdf(true);
    setActionsMessage("");
    try {
      const readiness = await kidsStoryReadiness(result.study_id);
      const warning = kidsStoryMissingWarning(readiness);
      if (warning && !window.confirm(warning)) return;
      const filename = await downloadApiFile(
        `/api/v1/library/studies/${result.study_id}/kids-story.pdf`,
        readiness.filename || "historia-kids.pdf");
      setActionsMessage(`História exportada (${filename}), pronta para importar no Ecclesia.`);
    } catch (error) {
      setActionsMessage(error instanceof Error ? error.message : "Falha ao exportar a história.");
    } finally {
      setExportingKidsPdf(false);
    }
  }

  // Pôster do infográfico: um botão só (em "Mais ações"). Abre a aba do
  // infográfico se preciso e imprime a prancha, nomeando o arquivo.
  function exportPosterPdf() {
    setPosterMessage("");
    const printPoster = () => {
      if (!document.querySelector(".poster-infographic")) {
        setPosterMessage("Não foi possível preparar o pôster agora. Abra a aba Infográfico e tente de novo.");
        return;
      }
      const oldTitle = document.title;
      const safe = (value: string) => value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-zA-Z0-9._ -]/g, "").replace(/\s+/g, " ").trim().replaceAll(" ", "-");
      document.title = `Biblia-em-Profundidade-${safe(study?.passage_label || "Estudo")}-${safe(study?.title || "Infografico")}${result?.study_id ? `-ID-${safe(String(result.study_id))}` : ""}`;
      const restore = () => { document.title = oldTitle; window.removeEventListener("afterprint", restore); };
      window.addEventListener("afterprint", restore);
      window.print();
    };
    if (activeTab === "infographic") { printPoster(); return; }
    selectTab("infographic");
    window.setTimeout(printPoster, 350);
  }

  const audienceRaw = String(study?.audience_age_group
    || study?.generation_metadata?.audience_age_group || "adult").toLowerCase();
  // História Kids só faz sentido no estudo infantil (até 11 anos).
  const isChildStudy = normalizeAudienceAgeGroup(audienceRaw) === "child";
  const genealogyPerson = genealogyPersonForStudy({
    passageLabel: study?.passage_label, title: study?.title, summary: study?.summary,
    characters: study?.characters,
  });
  // Vitrine pública: visitante vê infográfico e abas; estudo completo,
  // passagem e downloads são de quem está logado (o servidor nem manda
  // o conteúdo completo para visitante — aqui é só a tela do convite).
  const fullStudyLocked = result.status === "published" && !result.editorialPreview
    && result.full_study_locked === true;
  const studyReturn = `/estudo/${result.study_id}`;
  const loginHref = `/login?voltar=${encodeURIComponent(studyReturn)}`;
  const registerHref = `/login?modo=cadastro&voltar=${encodeURIComponent(studyReturn)}`;
  const childStoryScenes = (study?.visual_scenes ?? []).filter((scene: any) => hasText(scene?.description));
  const childStorySteps = (study?.structure ?? []).filter((step: any) => hasText(step?.title) || hasText(step?.explanation));
  const childCharacters = (study?.characters ?? []).filter((item: any) => hasText(item?.name));
  const lockedInvite = (
    <section id="estudo-completo" className="full-study-locked" aria-label={isChildStudy ? "Passagem e PDF da história para quem tem conta" : "Estudo completo para quem tem conta"}>
      <div className="full-study-locked-copy">
        <span className="full-study-locked-kicker">{isChildStudy ? "PARA LER JUNTO" : "ESTUDO COMPLETO"}</span>
        <h3>{isChildStudy ? "Leia a passagem e baixe a história" : "Continue além do infográfico"}</h3>
        <p>
          {isChildStudy
            ? "A história e os jogos já estão aqui. Com uma conta gratuita você lê a passagem da Bíblia dentro do estudo e baixa a história ilustrada em PDF para ler junto."
            : "Você já viu o panorama e as abas. Com uma conta gratuita você lê o estudo completo — contexto, análise do texto, línguas originais, referências e reflexões —, lê a passagem dentro do estudo e baixa as imagens e os PDFs."}
        </p>
      </div>
      <div className="full-study-locked-actions">
        <a className="primary-action" href={registerHref}>Criar conta gratuita</a>
        <a className="secondary-action" href={loginHref}>Já tenho conta · Entrar</a>
      </div>
    </section>
  );

  return (
        <section id="estudo-gerado" onClick={handleNarrativeReferenceClick} onKeyDown={handleNarrativeReferenceKey} className={`study-workspace ${exportingStudyPdf ? "study-pdf-export" : ""}`}>
          {/* Cabeçalho limpo: título e estado. Compartilhar/exportar ficam
              em "Mais ações", depois do infográfico — leitura primeiro. */}
          <section className="study-heading">
            <div>
              <div className="eyebrow">{statusLabel(result.status, result.origin)}</div>
              <h2>{study.title}</h2>
              {!result.editorialPreview && (result.status === "draft" || result.status === "changes_requested") && (
                <div className="study-heading-actions">
                  <button type="button" className="primary-action" disabled={workflowBusy} onClick={submitStudyForReview}>
                    {workflowBusy ? "Enviando…" : "Enviar para revisão editorial"}
                  </button>
                </div>
              )}
              {workflowMessage && <p role="status" className="notice">{workflowMessage}</p>}
            </div>
            <span className="study-tag">{result.origin === "library" ? "BIBLIOTECA" : result.reused ? "RECUPERADO" : "NOVO ESTUDO"}</span>
            {study.audience_label && <span className="audience-tag">{study.audience_label}</span>}
            {genealogyPerson && <a className="genealogy-study-link" href={`/arvore-genealogica?pessoa=${genealogyPerson}`}>Ver família na árvore genealógica →</a>}
          </section>
          {!isChildStudy && !fullStudyLocked && <PassageText studyId={result.study_id} status={result.status} editorialPreview={result.editorialPreview} passageLabel={study.passage_label} translationLabel={typeof study.translation === "string" ? study.translation : undefined} />}
          {!isChildStudy && <div className="tabbar" role="tablist" aria-label="Seções do estudo" onKeyDown={(event) => {
            const keys = ["ArrowRight", "ArrowLeft", "Home", "End"];
            if (!keys.includes(event.key)) return;
            event.preventDefault();
            const index = TAB_LABELS.findIndex(([id]) => id === activeTab);
            const next = event.key === "Home" ? 0
              : event.key === "End" ? TAB_LABELS.length - 1
              : (index + (event.key === "ArrowRight" ? 1 : -1) + TAB_LABELS.length) % TAB_LABELS.length;
            selectTab(TAB_LABELS[next][0]);
            document.getElementById(`study-tab-${TAB_LABELS[next][0]}`)?.focus();
          }}>{TAB_LABELS.map(([id, label, number]) => <button key={id} id={`study-tab-${id}`} type="button" role="tab" aria-selected={activeTab === id} aria-controls={`study-panel-${id}`} tabIndex={activeTab === id ? 0 : -1} className={activeTab === id ? "tab active" : "tab"} onClick={() => selectTab(id)}><span className="tab-number">{number}</span><span className="tab-icon">{TAB_ICONS[id]}</span>{label}</button>)}</div>}


          {!exportingStudyPdf && (
            <details className="study-actions-more">
              <summary aria-label="Compartilhar e PDFs"><svg className="share-icon" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M12 3v13" /><path d="m7 8 5-5 5 5" /><path d="M5 15v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4" /></svg> Compartilhar · PDF</summary>
              <div className="study-actions-body">
                {result.status === "published" && !result.editorialPreview && (
                  <ShareStudy studyId={result.study_id} title={study.title} passageLabel={study.passage_label} summary={study.summary} canDownload={!fullStudyLocked} />
                )}
                {fullStudyLocked ? (
                  <p className="study-actions-locked">
                    Baixar imagens e PDFs é para quem tem conta.{" "}
                    <a href={registerHref}>Criar conta gratuita</a> ou{" "}
                    <a href={loginHref}>entrar</a> para liberar.
                  </p>
                ) : (
                <div className="study-actions-pdfs">
                  <div className="study-actions-pdf">
                    <button type="button" className="secondary-action study-export-button" onClick={exportPosterPdf}>
                      Pôster do infográfico (PDF)
                    </button>
                    <small>Só a prancha ilustrada, em uma página — para imprimir ou mandar como resumo visual.</small>
                  </div>
                  {!isChildStudy && <div className="study-actions-pdf">
                    <button type="button" className="secondary-action study-export-button" disabled={exportingStudyPdf}
                      onClick={() => { setTimelineView("graphical"); selectTab("timeline"); setExportingStudyPdf(true); }}>
                      Estudo completo (PDF)
                    </button>
                    <small>O estudo inteiro: infográfico, linha do tempo, mapa, teologia e o texto completo.</small>
                  </div>}
                  {isChildStudy && (
                    <div className="study-actions-pdf">
                      <span className="study-actions-pdf-note">A história ilustrada em PDF fica junto dos jogos, logo abaixo do infográfico.</span>
                    </div>
                  )}
                </div>
                )}
                {posterMessage && <p role="status" className="notice">{posterMessage}</p>}
              </div>
            </details>
          )}

          {(isChildStudy || activeTab === "infographic" || exportingStudyPdf) && <div id="study-panel-infographic" role="tabpanel" aria-labelledby="study-tab-infographic"><IllustratedInfographic study={study} sceneImages={sceneImages} hideExportButton canDownload={!fullStudyLocked} loginHref={loginHref} /></div>}

          {/* Jogos infantis: destino público é o Bereia (2026-12-30).
              Jogar não pede login e usa só a vitrine; o PDF da história
              é download e segue atrás de conta, como os demais. */}
          {isChildStudy && result.status === "published" && !result.editorialPreview && !exportingStudyPdf && (
            <ChildGames studyId={String(result.study_id)} study={study} sceneImages={sceneImages}
              canDownloadPdf={!fullStudyLocked} registerHref={registerHref} loginHref={loginHref} />
          )}

          {isChildStudy && (
            <section className="panel child-story" aria-label="História curta">
              <div className="panel-heading"><div><h3>📖 A história</h3><p>Contada em poucas palavras, do começo ao fim.</p></div><span className="panel-hint">PARA CRIANÇAS</span></div>
              {childCharacters.length > 0 && <p className="child-story-characters"><strong>Quem aparece:</strong> {childCharacters.map((item: any) => hasText(item.role) ? `${item.name} (${item.role})` : item.name).join(" · ")}</p>}
              {childStoryScenes.length > 0 ? <ol className="child-story-steps">
                {childStoryScenes.map((scene: any, index: number) => <li key={index}>
                  {hasText(scene.title) && <h4>{scene.title}</h4>}
                  <p>{scene.description}</p>
                  {hasText(scene.reference) && <small>{scene.reference}</small>}
                </li>)}
              </ol> : childStorySteps.length > 0 ? <ol className="child-story-steps">
                {childStorySteps.map((step: any, index: number) => <li key={index}>
                  {hasText(step.title) && <h4>{step.title}</h4>}
                  {hasText(step.explanation) && <p>{step.explanation}</p>}
                  {hasText(step.reference) && <small>{step.reference}</small>}
                </li>)}
              </ol> : hasText(study.summary) && <p>{study.summary}</p>}
              {historicalContextItems.slice(0, 2).map((item: any, index: number) => <article className="context-card" key={index}><h4>{item.title}</h4><p>{item.content}</p></article>)}
              {allPastoralReflections.length > 1 && <div className="child-story-think"><h4>💭 Para pensar</h4><ul>{allPastoralReflections.slice(1).map((item: string, index: number) => <li key={index}>{item}</li>)}</ul></div>}
            </section>
          )}
          {isChildStudy && !fullStudyLocked && !exportingStudyPdf && <PassageText studyId={result.study_id} status={result.status} editorialPreview={result.editorialPreview} passageLabel={study.passage_label} translationLabel={typeof study.translation === "string" ? study.translation : undefined} />}
          {isChildStudy && fullStudyLocked && lockedInvite}

          {!isChildStudy && (activeTab === "timeline" || exportingStudyPdf) && <section id="study-panel-timeline" role="tabpanel" aria-labelledby="study-tab-timeline" className="panel global-history-timeline">
            <div className="panel-heading"><div><h3>Linha do tempo do período do estudo</h3><p>Só o período da passagem, com os marcos relacionados destacados. A cronologia completa fica na página própria.</p></div><a className="timeline-open-full" href={`/linha-do-tempo?periodo=${encodeURIComponent(activeTimelineEraId || highlightedEraId || "")}`}>Abrir cronologia completa ↗</a><span className="panel-hint">PERÍODO DO ESTUDO</span></div>
            {timelineLoading && <p className="notice">Carregando cronologia histórica…</p>}
            {timelineError && <p className="notice">{timelineError}</p>}
            {!timelineLoading && !timelineError && globalTimeline && <>
              {highlightedTimelineIds.size > 0 ? <div className="timeline-current-study"><strong>Seu estudo nesta linha do tempo</strong><p>{study.passage_label}</p><small>{highlightedTimelineIds.size} marco(s) relacionado(s) à referência bíblica foram destacados. A associação é feita por livro e capítulo, não por uma data inventada pela IA.</small></div> : <div className="timeline-current-study"><strong>Referência atual: {study.passage_label}</strong><p>Não encontramos um marco diretamente associado a este livro e capítulo na base atual. A cronologia completa continua disponível na página própria, pelo link acima.</p></div>}
              <div className="timeline-view-switch" role="group" aria-label="Modo de visualização da linha do tempo">
                <button type="button" className={timelineView === "graphical" ? "is-active" : ""} onClick={() => setTimelineView("graphical")}>Gráfica</button>
                <button type="button" className={timelineView === "compact" ? "is-active" : ""} onClick={() => setTimelineView("compact")}>Resumida</button>
                <button type="button" className={timelineView === "detailed" ? "is-active" : ""} onClick={() => setTimelineView("detailed")}>Completa</button>
              </div>
              <div className="timeline-public-filters study-timeline-filters">
                {([["events","Acontecimentos"],["rulers","Reis e governantes"],["prophets","Profetas"],["empires","Impérios"],["other","Outras figuras"]] as const).map(([key,label])=><label key={key}><input type="checkbox" checked={timelineCategories[key]} onChange={(event)=>setTimelineCategories((current)=>({...current,[key]:event.target.checked}))}/>{label}</label>)}
              </div>
              {timelineView === "graphical" && <>
                {activeTimelineEraId && activeEraSpans.length === 0 && <p className="timeline-no-spans">Ainda não há marcos catalogados para este período.</p>}
                {!activeTimelineEraId && <p className="timeline-no-spans">Sem marco associado a esta passagem, não há período para focar aqui. Use “Abrir cronologia completa” acima para explorar todos os períodos.</p>}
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
                        {timelineCategories.events && activeEraEvents.length > 0 && (
                          // Mesmo desenho da cronologia geral: os acontecimentos
                          // não viram um marcador por título (num período denso
                          // isso empilhava dezenas de fileiras e a faixa ficava
                          // gigante). A faixa resume a contagem do período e a
                          // lista abre ao tocar, como em /linha-do-tempo.
                          <div className="timeline-unified-lane timeline-event-index-lane">
                            <strong>Registros</strong>
                            <div className="timeline-event-period-index">
                              <button type="button" onClick={() => setStudyEventsListOpen(true)} style={{ left: "0%", width: "100%" }} aria-haspopup="dialog">
                                <b>{activeEraEvents.length} {activeEraEvents.length === 1 ? "registro" : "registros"}</b>
                                <span>Abrir lista do período{studyRelevantEvents.length > 0 ? ` · ${studyRelevantEvents.length} relacionado${studyRelevantEvents.length === 1 ? "" : "s"} ao estudo` : ""}</span>
                              </button>
                            </div>
                          </div>
                        )}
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
                            rows[row]=left+Math.max(width,labelWidthPercent(String(item.name ?? ""),860,5.4,12))+0.6;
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
                  {studyEventsListOpen && <div className="timeline-events-overlay" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setStudyEventsListOpen(false); }}>
                    <section ref={studyEventsDialogRef} className="timeline-events-dialog" role="dialog" aria-modal="true" aria-labelledby="study-timeline-events-title">
                      <header><div><small>{activeTimelineEra?.period}</small><h3 id="study-timeline-events-title">Registros cronológicos — {activeTimelineEra?.title ?? "Período do estudo"}</h3><p>{activeEraEvents.length} registros nesta etapa, incluindo acontecimentos e composição de escritos.{studyRelevantEvents.length > 0 ? ` ${studyRelevantEvents.length} relacionado${studyRelevantEvents.length === 1 ? "" : "s"} a este estudo.` : ""}</p></div><button type="button" onClick={() => setStudyEventsListOpen(false)} aria-label="Fechar lista">×</button></header>
                      <div className="timeline-events-list">{[...activeEraEvents].sort((a: any, b: any) => (a.order ?? 0) - (b.order ?? 0)).map((event: any) => {
                        const current = highlightedTimelineIds.has(event.id);
                        const value = activeEraAxisMode === "sequence" ? event.sequence_order : event.year;
                        return <button type="button" key={event.id} className={`${timelineEventMarkerClass(event)}${current ? " is-current-study-event" : ""}`} aria-current={current ? "true" : undefined} onClick={() => { setSelectedGraphicalItem({ type: "event", id: event.id }); if (Number.isFinite(value)) setTimelineCursorYear(value); setStudyEventsListOpen(false); }}>
                          <small>{event.date_label}</small><em className="timeline-kind-label">{timelineEventKindLabel(event)}</em>{current && <em className="timeline-study-event-badge">Relacionado ao estudo</em>}<strong>{event.title}</strong><span>{event.description}</span>{event.references?.length ? <em>{event.references.join(" · ")}</em> : null}
                        </button>;
                      })}</div>
                    </section>
                  </div>}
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
                </section>}
              </>}
              {timelineView === "compact" ? <>
                {timelineCategories.events ? <div className="timeline-unified-compact-scroll" ref={timelineCompactScrollRef}>
                  {(() => {
                    // Cartões de 142px: a largura cresce com a densidade e os
                    // cartões empacotam em níveis acima/abaixo sem sobrepor.
                    // Antes alternavam acima/abaixo por índice e colidiam.
                    const compactWidth = Math.max(studyTimelineSegments.length * 190, 1100, studyCompactEvents.length * 82);
                    const cardWidth = (150 / compactWidth) * 100;
                    const { placements, aboveLevels, belowLevels } = packAlternating(
                      studyCompactEvents.map((event: any) => ({ left: Math.min(studyTimelinePositionOf(event), Math.max(0, 100 - cardWidth)), width: cardWidth })));
                    const lineTop = 132 + (aboveLevels - 1) * 102;
                    return <div className="timeline-unified-compact study-timeline-unified-compact" style={{ minWidth: `${compactWidth}px` }}>
                    <div className="timeline-unified-era-band">{studyTimelineSegments.map((segment: any) => <div key={segment.id} style={{ left: `${segment.left}%`, width: `${segment.width}%` }}><strong>{segment.title}</strong><small>{segment.period}</small></div>)}</div>
                    <div className="timeline-unified-event-track" style={{ height: `${270 + (aboveLevels - 1) * 102 + (belowLevels - 1) * 102}px`, ["--tl-line-top" as any]: `${lineTop}px` }}>
                      <div className="timeline-unified-main-line"/>
                      {compactCursorPosition !== null && <div className="timeline-study-compact-cursor" style={{ left: `${compactCursorPosition}%` }} aria-label="Posição histórica do acontecimento relacionado ao estudo"/>}
                      {studyCompactEvents.map((event: any, index: number) => {
                        const era = (globalTimeline.eras ?? []).find((item: any) => item.id === event.era_id);
                        const active = highlightedTimelineIds.has(event.id);
                        const selected = selectedCompactEventId === event.id;
                        const placement = placements[index];
                        return <button type="button" key={event.id} title={(era?.title ?? "") + " — " + event.title} className={`timeline-unified-event ${placement.side} ${timelineEventMarkerClass(event)} ${active ? "is-current" : ""} ${selected ? "is-selected" : ""}`} style={{ left: `${Math.min(studyTimelinePositionOf(event), Math.max(0, 100 - cardWidth))}%`, ["--tl-level" as any]: placement.level }} onClick={() => setSelectedCompactEventId(selected ? "" : event.id)} aria-pressed={selected}>
                          <i/><span><small>{event.date_label}</small><strong>{event.title}</strong></span>
                        </button>;
                      })}
                    </div>
                  </div>;
                  })()}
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
              </> : timelineView === "detailed" && timelineCategories.events ? <div className="global-timeline-eras">{(globalTimeline.eras ?? []).filter((era:any) => studyEraIds.includes(era.id)).map((era:any, eraIndex:number) => {
                const events=visibleTimelineEvents.filter((event:any)=>event.era_id===era.id);
                const hasMatch=events.some((event:any)=>highlightedTimelineIds.has(event.id));
                return <details className={`global-timeline-era ${hasMatch ? "has-current-event" : ""}`} key={era.id} open={hasMatch || eraIndex===0}>
                  <summary><span className="global-timeline-era-number">{String(eraIndex+1).padStart(2,"0")}</span><span className="global-timeline-era-title"><strong>{era.title}</strong><small>{era.period}</small></span><span className="global-timeline-era-count">{events.length} marcos</span></summary>
                  <p className="global-timeline-era-description">{era.description}</p>
                  <div className="global-timeline-events">{events.map((event:any)=> {
                    const active=highlightedTimelineIds.has(event.id);
                    return <article className={`global-timeline-event ${active ? "is-current" : ""}`} key={event.id}>
                      <div className="global-timeline-event-marker" aria-hidden="true"/>
                      <div className="global-timeline-event-content"><div className="global-timeline-event-meta"><time>{event.date_label}</time>{active && <span>RELACIONADO AO ESTUDO</span>}{event.precision==="disputed" || event.precision==="approximate_disputed" ? <em>DATA EM DEBATE</em> : event.precision==="undated" ? <em>SEM DATA ABSOLUTA</em> : event.precision==="approximate" ? <em>APROXIMADA</em> : null}</div>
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
              })}</div> : timelineView === "detailed" && !timelineCategories.events ? <p className="compact-timeline-hint">A camada de acontecimentos está desativada. Ative-a para consultar os marcos do período.</p> : null}
              {(() => {
                const notes = studyEraIds.map((eraId: string) => globalTimeline.era_dating_notes?.[eraId]).filter(hasText);
                if (!notes.length) return null;
                return <details className="timeline-reading-note">
                  <summary>Como ler esta cronologia</summary>
                  {notes.map((note: string, index: number) => <p key={index}>{note}</p>)}
                  <p>As barras indicam intervalos aproximados. A metodologia completa está na <a href="/linha-do-tempo">cronologia geral</a>.</p>
                </details>;
              })()}
            </>}
          </section>}

          {((isChildStudy && hasUsableMap) || (!isChildStudy && (activeTab === "geography" || exportingStudyPdf))) && <section id="study-panel-geography" role="tabpanel" aria-labelledby="study-tab-geography" className="panel">
            <div className="panel-heading"><div>
              <h3>{isChildStudy ? "🗺️ Mapa da história" : publishedMaps.length > 0 ? publishedMaps[0].title : "Mapa geográfico"}</h3>
              {publishedMaps.length > 0 && hasText(publishedMaps[0].event_description)
                ? <p>{publishedMaps[0].event_description}</p>
                : <p>{isChildStudy ? "Onde a história aconteceu, de um jeito simples." : "Jornadas sobre a geografia atual e mapas históricos esquemáticos para reinos e territórios antigos."}</p>}
            </div></div>
            {publishedMaps.length > 0 ? <div className="published-historical-map"><article className="published-map-card">{publishedMaps[0].map_plan?.verified_locations?.length ? <><DynamicStudyMap title={publishedMaps[0].title} eventDescription={publishedMaps[0].event_description} mapPlan={publishedMaps[0].map_plan} selectedPointId={selectedNarrativeStageId} onStageSelect={(point) => setSelectedNarrativeStageId(point.id)} /><p className="narrative-map-reference-hint">Mapa e texto caminham juntos: percorra as etapas na ordem da narrativa e a referência correspondente é destacada no estudo; as referências sublinhadas no texto do estudo levam direto à etapa correspondente aqui.</p></> : (publishedMaps[0].map_plan?.atlas_key || geography?.historical_atlas?.key) === "abraham-journey" ? <HistoricalJourneyMap atlasKey="abraham-journey" eventContext={publishedMaps[0].map_plan} /> : (publishedMaps[0].map_plan?.atlas_key || geography?.historical_atlas?.key) ? <HistoricalAtlas atlasKey={(publishedMaps[0].map_plan?.atlas_key || geography?.historical_atlas?.key) as any} eventContext={publishedMaps[0].map_plan} /> : <p className="notice">O mapa deste estudo não está disponível nesta versão.</p>}</article></div>
            : isPublicView ? <p className="notice">Este estudo ainda não tem um mapa histórico disponível.</p>
            : <div className="notice"><strong>Este estudo ainda não possui um mapa histórico aprovado.</strong><p>{result.map_generation?.status === "queued" ? "A proposta de mapa está sendo preparada em segundo plano e ficará pendente de avaliação na Central Editorial. Ela só será exibida aqui depois de aprovada." : result.map_generation?.status === "provider_unavailable" ? "Este estudo tem um acontecimento geográfico relevante, mas a geração automática de mapas não está configurada ou ativa. A equipe poderá gerar a proposta depois de configurar o provedor de imagens." : result.map_generation?.status === "not_available" ? "Este estudo tem um acontecimento geográfico relevante, mas ainda não existe uma proposta de mapa disponível para esta versão. A equipe editorial poderá prepará-la." : "Quando houver um acontecimento geográfico relevante, a equipe editorial poderá preparar uma proposta de mapa. O mapa só será exibido aqui depois de aprovado, e suas localidades e hipóteses serão apresentadas separadamente."}</p></div>}
            {!hasUsableMap && (hasText(study?.interpretive_context?.geographical_context) || geographyPlaces.length > 0) && <div className="geography-context-fallback">
              {hasText(study?.interpretive_context?.geographical_context) && <article className="context-card"><h4>Contexto geográfico</h4><p>{study.interpretive_context.geographical_context}</p></article>}
              {geographyPlaces.length > 0 && <article className="context-card"><h4>Lugares do estudo</h4><ul className="geography-places-list">{geographyPlaces.map((place) => <li key={place.name}><strong>{place.name}</strong>{place.detail && <span>{place.detail}</span>}</li>)}</ul></article>}
            </div>}
          </section>}

          {!isChildStudy && (activeTab === "commentary" || exportingStudyPdf) && <section id="study-panel-commentary" role="tabpanel" aria-labelledby="study-tab-commentary" className="panel"><div className="panel-heading"><div><h3>Temas e perspectivas teológicas</h3><p>Esta aba reúne a análise teológica completa do estudo. A leitura contextual que fundamenta estas posições vem logo abaixo das abas, sem repetir esta lista.</p></div><span className="panel-hint">ANÁLISE TEOLÓGICA</span></div>
            {theologicalTopics.length > 0 ? <div className="commentary-grid">{theologicalTopics.map((item: any, index: number) => <article className="commentary-card" key={`${item.topic}-${index}`}><span className="commentary-tradition">TEMA TEOLÓGICO</span><h4>{item.topic}</h4>{(item.interpretations ?? []).filter((position: any) => hasText(position?.explanation)).map((position: any, i: number) => <p key={i}><strong>{hasText(position.position) ? position.position : "Perspectiva"}:</strong>{" "}{position.explanation}</p>)}</article>)}</div>
            : isPublicView ? <p className="notice">Este estudo não traz uma seção teológica separada; a leitura contextual abaixo apresenta o sentido da passagem.</p>
            : <p className="notice">Ainda não há análises teológicas desenvolvidas para este estudo. Gere novamente a área teológica na Central Editorial.</p>}
            {fullStudyLocked
              ? <p className="notice">O aprofundamento completo abaixo das abas é para quem tem conta. <a href={registerHref}>Criar conta gratuita</a> ou <a href={loginHref}>entrar</a> para continuar.</p>
              : contextEntries.length > 0 && <p className="notice"><button type="button" className="secondary-action" onClick={() => { setFullStudyOpen(true); document.getElementById("estudo-completo")?.scrollIntoView({ behavior: "smooth" }); }}>Abrir o estudo completo abaixo das abas ↓</button></p>}
            {historicalInterpretations.length > 0 && <section className="historical-commentary"><div className="panel-heading"><div><h3>História da interpretação cristã</h3><p>Leituras de autores de diferentes períodos da história da Igreja, apresentadas como sínteses e não como citações literais.</p></div><span className="panel-hint">AO LONGO DA HISTÓRIA</span></div>{historicalInterpretations.map((item: any, i: number) => <article className="historical-commentary-card" key={i}><div>{[item.period, item.tradition].filter(hasText).length > 0 && <span>{[item.period, item.tradition].filter(hasText).join(" · ")}</span>}<h4>{item.author}</h4>{hasText(item.work) && <small>{item.work}{hasText(item.locator) ? ` · ${item.locator}` : ""}</small>}</div><p>{item.summary}</p><p><strong>Relação com a passagem:</strong>{" "}{item.connection_to_passage}</p>{!isPublicView && hasText(item.research_note) && <p className="historical-research-note"><strong>Conferência editorial:</strong>{" "}{item.research_note} A referência ainda não foi verificada na obra original.</p>}</article>)}</section>}
            {traditionsAndEvidence.length > 0 && <section className="historical-commentary"><div className="panel-heading"><div><h3>Tradições e evidências históricas</h3><p>Registro de como cada tradição é transmitida e do que as fontes permitem afirmar. A documentação de uma tradição não comprova automaticamente o acontecimento narrado por ela.</p></div><span className="panel-hint">FONTES E EVIDÊNCIAS</span></div>{traditionsAndEvidence.map((item: any, i: number) => { const meta = [SOURCE_TYPE_LABELS[item.source_type], confidenceLabel(item.confidence)].filter(Boolean).join(" · "); return <article className="historical-commentary-card" key={i}><div>{meta && <span>{meta}</span>}<h4>{item.tradition_or_claim}</h4></div><p>{item.description}</p>{hasText(item.earliest_attestation) && <p><strong>Primeiro testemunho conhecido:</strong>{" "}{item.earliest_attestation}</p>}<p><strong>Evidências:</strong>{" "}{item.evidence}</p>{hasText(item.assessment) && <p><strong>Avaliação e limites:</strong>{" "}{item.assessment}</p>}{(item.references ?? []).some((ref: any) => hasText(ref?.source)) && <ul>{item.references.filter((ref: any) => hasText(ref?.source)).map((ref: any, j: number) => <li key={j}><strong>{ref.source}</strong>{hasText(ref.locator) ? ` · ${ref.locator}` : ""}{hasText(ref.url) ? <> · <a href={ref.url} target="_blank" rel="noreferrer">Consultar fonte</a></> : ""}</li>)}</ul>}</article>; })}</section>}
            <div className="source-note">As interpretações devem ser conferidas com as fontes indicadas. Não atribuímos opiniões a autores sem referência verificável.</div></section>}

          {isChildStudy ? null : fullStudyLocked ? lockedInvite : <>
          <details id="estudo-completo" className="full-study-details" open={exportingStudyPdf || fullStudyOpen} onToggle={(event) => setFullStudyOpen((event.target as HTMLDetailsElement).open)}>
            <summary><strong>Estudo completo</strong><span>Contexto, análise, línguas originais, referências e reflexões — o aprofundamento além do infográfico.</span></summary>
          {fullStudySections.length > 1 && <nav className="full-study-index" aria-label="Índice do estudo completo">{fullStudySections.map(([id, label]) => <a key={id} href={`#${id}`}>{label}</a>)}</nav>}
          {contextEntries.length > 0 && <section id="leitura-contextual" className="panel interpretive-context-panel"><div className="panel-heading"><div><h3>Leitura contextual obrigatória</h3><p>A interpretação começa pelo contexto original do texto; esta leitura orienta todas as demais partes do estudo.</p></div><span className="panel-hint">BASE EXEGÉTICA</span></div><div className="context-grid">{contextEntries.map(([title, content]) => <article className="context-card" key={title}><h4>{title}</h4><p>{content}</p></article>)}</div></section>}
          {hasNearContext && study.near_context && ((study.near_context.preceding_events ?? []).some((item: any) => hasText(item?.event)) || (study.near_context.later_developments ?? []).some((item: any) => hasText(item?.development)) || (study.near_context.character_trajectories ?? []).some((item: any) => hasText(item?.character) && (hasText(item?.prior_history) || hasText(item?.relation_to_passage))) || (study.near_context.narrative_echoes ?? []).some((item: any) => hasText(item?.shared_detail))) && <section id="contexto-narrativo" className="panel near-context-panel"><div className="panel-heading"><div><h3>O que aconteceu antes e depois?</h3><p>A trajetória dos acontecimentos e dos personagens ajuda a compreender o peso desta passagem.</p></div><span className="panel-hint">CONTEXTO NARRATIVO</span></div>
            {(study.near_context.preceding_events ?? []).some((item: any) => hasText(item?.event)) && <article className="context-card"><h4>O que veio antes</h4>{study.near_context.preceding_events.filter((item: any) => hasText(item?.event)).map((item: any, i: number) => <div key={i}><strong>{[item.reference, item.event].filter(hasText).join(" · ")}</strong>{hasText(item.connection) && <p>{item.connection}</p>}{EVIDENCE_LEVEL_LABELS[item.evidence_level] && <small>{EVIDENCE_LEVEL_LABELS[item.evidence_level]}</small>}</div>)}</article>}
            {(study.near_context.character_trajectories ?? []).some((item: any) => hasText(item?.character) && (hasText(item?.prior_history) || hasText(item?.relation_to_passage))) && <div className="context-grid">{study.near_context.character_trajectories.filter((item: any) => hasText(item?.character) && (hasText(item?.prior_history) || hasText(item?.relation_to_passage))).map((item: any, i: number) => <article className="context-card" key={i}><h4>Trajetória de{" "}{item.character}</h4>{hasText(item.prior_history) && <p><strong>Histórico:</strong>{" "}{item.prior_history}</p>}{hasText(item.relation_to_passage) && <p><strong>Relação com a passagem:</strong>{" "}{item.relation_to_passage}</p>}{hasText(item.textual_emotional_evidence) && <p><strong>O que o texto revela:</strong>{" "}{item.textual_emotional_evidence}</p>}{hasText(item.cautious_inference) && <p><strong>Inferência cautelosa:</strong>{" "}{item.cautious_inference}</p>}</article>)}</div>}
            {(study.near_context.narrative_echoes ?? []).some((item: any) => hasText(item?.shared_detail)) && <div className="context-grid">{study.near_context.narrative_echoes.filter((item: any) => hasText(item?.shared_detail)).map((item: any, i: number) => <article className="context-card" key={i}><h4>Conexão narrativa</h4>{(hasText(item.earlier_reference) || hasText(item.current_reference)) && <p><strong>{item.earlier_reference}</strong>{hasText(item.earlier_reference) && hasText(item.current_reference) ? " ↔ " : ""}<strong>{item.current_reference}</strong></p>}<p>{item.shared_detail}</p>{hasText(item.interpretive_significance) && <p>{item.interpretive_significance}</p>}{EVIDENCE_LEVEL_LABELS[item.evidence_level] && <small>{EVIDENCE_LEVEL_LABELS[item.evidence_level]}</small>}</article>)}</div>}
            {(study.near_context.later_developments ?? []).some((item: any) => hasText(item?.development)) && <article className="context-card"><h4>O que acontece depois</h4>{study.near_context.later_developments.filter((item: any) => hasText(item?.development)).map((item: any, i: number) => <div key={i}><strong>{[item.reference, item.development].filter(hasText).join(" · ")}</strong>{hasText(item.connection) && <p>{item.connection}</p>}{EVIDENCE_LEVEL_LABELS[item.evidence_level] && <small>{EVIDENCE_LEVEL_LABELS[item.evidence_level]}</small>}</div>)}</article>}
          </section>}
          {hasExegesis && study.exegetical_analysis && (hasText(study.exegetical_analysis.central_question) || hasText(study.exegetical_analysis.main_thesis) || (study.exegetical_analysis.development ?? []).some((item: any) => hasText(item?.observation))) && <section id="analise-exegetica" className="panel exegetical-analysis-panel"><div className="panel-heading"><div><h3>Análise exegética</h3><p>Como as evidências do texto sustentam sua interpretação.</p></div><span className="panel-hint">ARGUMENTO DO TEXTO</span></div>{hasText(study.exegetical_analysis.central_question) && <article className="context-card"><h4>Questão central</h4><p>{study.exegetical_analysis.central_question}</p></article>}{hasText(study.exegetical_analysis.main_thesis) && <article className="context-card"><h4>Tese interpretativa</h4><p>{study.exegetical_analysis.main_thesis}</p></article>}<div className="context-grid">{(study.exegetical_analysis.development ?? []).filter((item: any) => hasText(item?.observation)).map((item: any, i: number) => <article className="context-card exegetical-step" key={i}><span>{hasText(item.reference) ? item.reference : `Movimento ${i + 1}`}</span><h4>{item.observation}</h4>{hasText(item.reasoning) && <p><strong>Raciocínio:</strong>{" "}{item.reasoning}</p>}{hasText(item.interpretation) && <p><strong>Interpretação:</strong>{" "}{item.interpretation}</p>}{hasText(item.limits) && <p><strong>Limites:</strong>{" "}{item.limits}</p>}</article>)}</div>{alternativeReadings.length > 0 && <div className="exegetical-alternatives"><h4>Leituras alternativas relevantes</h4>{alternativeReadings.map((item: any, i: number) => <article className="context-card" key={i}><h4>{item.reading}</h4>{hasText(item.arguments) && <p><strong>Argumentos:</strong>{" "}{item.arguments}</p>}{hasText(item.assessment) && <p><strong>Avaliação:</strong>{" "}{item.assessment}</p>}</article>)}</div>}</section>}
          {historicalContextItems.length > 0 && <section id="contexto-historico" className="context-grid">{historicalContextItems.map((item: any, index: number) => <article className="context-card" key={`${item.title}-${index}`}><span>CONTEXTO{confidenceLabel(item.confidence) ? ` · ${confidenceLabel(item.confidence)}` : ""}</span><h4>{item.title}</h4><p>{item.content}</p></article>)}</section>}
          {originalLanguageItems.length > 0 && <section id="idiomas-originais" className="panel original-language-panel"><div className="panel-heading"><div><h3>Idiomas originais: o que o texto revela</h3><p>Nuances do hebraico, aramaico e grego que ajudam a perceber aspectos nem sempre evidentes nas traduções.</p></div><span className="panel-hint">ANÁLISE LINGUÍSTICA</span></div><div className="context-grid">{originalLanguageItems.map((item: any, i: number) => { const meta = [({ greek: "GREGO KOINÉ", hebrew: "HEBRAICO", aramaic: "ARAMAICO" } as Record<string, string>)[item.language], ({ lexical: "VOCABULÁRIO", grammatical: "GRAMÁTICA", literary: "RECURSO LITERÁRIO", textual_variant: "VARIANTE TEXTUAL" } as Record<string, string>)[item.kind], confidenceLabel(item.confidence)].filter(Boolean); return <article className="context-card original-language-card" key={i}>{meta.length > 0 && <div className="original-language-meta">{meta.map((label: string) => <span key={label}>{label}</span>)}</div>}<h4>{item.original_text}{hasText(item.transliteration) ? ` · ${item.transliteration}` : ""}</h4>{hasText(item.grammatical_form) && <p><strong>Forma:</strong>{" "}{item.grammatical_form}</p>}<p><strong>Sentido no contexto:</strong>{" "}{item.contextual_meaning}</p>{hasText(item.translation_note) && <p><strong>O que a tradução pode não mostrar:</strong>{" "}{item.translation_note}</p>}{hasText(item.interpretive_significance) && <p><strong>Importância para a interpretação:</strong>{" "}{item.interpretive_significance}</p>}{(item.references ?? []).filter(hasText).length > 0 && <small>Referências: {item.references.filter(hasText).join(" · ")}</small>}</article>; })}</div></section>}
          {textObservations.length > 0 && <section id="observacoes-texto" className="panel"><div className="panel-heading"><div><h3>Observações do texto</h3><p>Leitura orientada pelas referências bíblicas fornecidas.</p></div></div>{textObservations.map((item: any, i: number) => <article className="context-card" key={i}><h4>{item.title}</h4><p>{item.content}</p>{(item.references ?? []).filter(hasText).length > 0 && <small>{item.references.filter(hasText).join(" · ")}</small>}</article>)}</section>}
          {crossReferences.length > 0 && <section id="referencias-cruzadas" className="panel"><div className="panel-heading"><div><h3>Referências cruzadas</h3></div></div><ul>{crossReferences.map((item: any, i: number) => <li key={i}><strong>{item.reference}:</strong>{" "}{item.relationship}</li>)}</ul></section>}
          {pastoralReflections.length > 0 && <section id="reflexoes-pastorais" className="panel"><div className="panel-heading"><div><h3>Reflexões pastorais</h3></div></div><ul>{pastoralReflections.map((item: string, i: number) => <li key={i}>{item}</li>)}</ul></section>}
          {limitationItems.length > 0 && <div id="limitacoes" className="notice"><strong>Limitações e pontos de atenção</strong><ul>{limitationItems.map((item: string, i: number) => <li key={i}>{item}</li>)}</ul></div>}
          {!exportingStudyPdf && <div className="full-study-close"><button type="button" className="secondary-action" onClick={() => { setFullStudyOpen(false); document.getElementById("estudo-completo")?.scrollIntoView({ behavior: "smooth", block: "start" }); }}>Fechar estudo completo ↑</button></div>}
          </details>
          </>}
          {canExport && result.status === "published" && !result.editorialPreview && !exportingStudyPdf && result.study_id && (
            <section className="study-actions-kids" aria-label="Enviar estudo para o Ecclesia">
              <h3>Exportar para o Ecclesia</h3>
              <p>
                {isChildStudy
                  ? "Envia direto para o Espaço Kids do Ecclesia, sem gerar PDF nem subir arquivo: capa, etapas com as ilustrações aprovadas e “Para pensar” entram como rascunho para a professora gerar os jogos, revisar e publicar."
                  : "Envia direto para o Ecclesia como lição em rascunho, com exercícios de reforço opcionais para quem quiser fazer — sem cobrança, sem nota e sem joguinhos. A liderança revisa antes de publicar."}
              </p>
              <div className="study-actions-kids-actions">
                <a
                  className="secondary-action study-export-button"
                  href={`${(process.env.NEXT_PUBLIC_ECCLESIA_URL || "https://newecclesia.hopto.org").replace(/\/$/, "")}/app/importar-bereia?estudo=${result.study_id}`}
                >
                  Enviar para o Ecclesia
                </a>
                {isChildStudy && (
                  <button type="button" className="secondary-action study-export-button" disabled={exportingKidsPdf} onClick={exportKidsStory}>
                    {exportingKidsPdf ? "Exportando…" : "Baixar em PDF"}
                  </button>
                )}
              </div>
              {actionsMessage && <p role="status" className="notice">{actionsMessage}</p>}
            </section>
          )}
          <p className="disclaimer">{result.status === "draft" ? "Este estudo está salvo como rascunho privado e ainda precisa passar pela revisão editorial antes de ser publicado na biblioteca compartilhada." : isChildStudy ? "História contada a partir da passagem indicada, para ler junto e conferir na Bíblia." : "Conteúdo de apoio ao estudo bíblico. Confira as referências e fontes indicadas."}</p>
        </section>
  );
}
