"use client";

import { useEffect, useMemo, useState } from "react";
import { apiFetch } from "@/lib/api";

type TimelineMode = "compact" | "detailed" | "graphical";
type TimelineItem = { id: string; name?: string; title?: string; description?: string; role?: string; note?: string; references?: string[]; sources?: string[]; dating_explanation?: string; historical_figures?: { name: string; role?: string; references?: string }[]; chronology_steps?: { label: string; duration?: string; basis?: string; note?: string }[]; date_label?: string; year?: number | null; sequence_order?: number; sequence_start?: number; sequence_end?: number; start_year?: number; end_year?: number; category?: string; kingdom?: string; ministry_region?: string; genealogical_group?: string; precision?: string; era_id?: string; lifespan_years?: number; chronology_basis?: string; end_kind?: string };
type TimelineEra = { id: string; title: string; period: string; description?: string; axis_mode?: "year" | "sequence" | "relative_year" };
type TimelineData = { eras: TimelineEra[]; events: TimelineItem[]; spans: TimelineItem[]; dating_note?: string; version?: string };

const PROPHET_REGIONS: Record<string, string> = {
  north: "Profetas — Reino do Norte",
  south: "Profetas — Reino do Sul",
  both: "Profetas — Norte e Sul",
  united: "Profetas — monarquia unida",
  exile: "Profetas — exílio",
  foreign: "Profetas — outros povos",
};

function displayYear(value: number, mode: string) {
  if (mode === "sequence") return `Etapa ${Math.max(1, Math.round(value / 10))}`;
  if (mode === "relative_year") return `Ano ${Math.round(value)} desde a criação`;
  if (value === 0) return "Transição entre eras";
  return value < 0 ? `${Math.abs(Math.round(value))} a.C.` : `${Math.round(value)} d.C.`;
}

export function TimelineExplorer() {
  const [data, setData] = useState<TimelineData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [eraId, setEraId] = useState("");
  const [mode, setMode] = useState<TimelineMode>("compact");
  const [selected, setSelected] = useState<TimelineItem | null>(null);
  const [cursor, setCursor] = useState<number | null>(null);
  const [filters, setFilters] = useState({ events: true, rulers: true, prophets: true, empires: true, other: true });

  useEffect(() => {
    const requested = new URLSearchParams(window.location.search).get("periodo");
    if (requested) setEraId(requested);
    apiFetch("/api/v1/timeline")
      .then(async (response) => {
        if (!response.ok) throw new Error("Não foi possível carregar a cronologia.");
        return response.json();
      })
      .then((result) => {
        setData(result);
        setEraId((current) => { const desired = current || requested; return result.eras?.some((era) => era.id === desired) ? desired : ""; });
      })
      .catch((reason) => setError(reason instanceof Error ? reason.message : "Falha ao carregar a linha do tempo."))
      .finally(() => setLoading(false));
  }, []);

  const era = data?.eras?.find((item) => item.id === eraId);
  const axisMode = era?.axis_mode ?? "year";
  const events = useMemo(() => (data?.events ?? []).filter((item) => item.era_id === eraId), [data, eraId]);
  const spans = useMemo(() => (data?.spans ?? []).filter((item) => item.era_id === eraId), [data, eraId]);
  const sortedEvents = [...events].sort((a, b) => axisMode === "sequence" ? (a.sequence_order ?? 0) - (b.sequence_order ?? 0) : (a.year ?? 0) - (b.year ?? 0));
  const graphEvents = events.filter((item) => axisMode === "sequence" ? Number.isFinite(item.sequence_order) : Number.isFinite(item.year));
  const values = axisMode === "sequence"
    ? [...spans.flatMap((item) => [item.sequence_start, item.sequence_end]), ...graphEvents.map((item) => item.sequence_order)]
    : [...spans.flatMap((item) => [item.start_year, item.end_year]), ...graphEvents.map((item) => item.year)];
  const validValues = values.filter((value): value is number => typeof value === "number" && Number.isFinite(value));
  const min = validValues.length ? Math.min(...validValues) : 0;
  const max = validValues.length ? Math.max(...validValues) : 1;
  const range = Math.max(1, max - min);
  const current = cursor === null ? min : Math.max(min, Math.min(max, cursor));
  const currentSpans = spans.filter((item) => axisMode === "sequence"
    ? (item.sequence_start ?? Infinity) <= current && (item.sequence_end ?? -Infinity) >= current
    : (item.start_year ?? Infinity) <= current && (item.end_year ?? -Infinity) >= current);
  const currentEvents = graphEvents.filter((item) => (axisMode === "sequence" ? item.sequence_order : item.year) === current);

  const lanes = [
    { id: "empire", label: "Impérios e períodos", color: "empire", items: spans.filter((item) => item.category === "empires") },
    { id: "united", label: "Monarquia unida", color: "united", items: spans.filter((item) => item.category === "rulers" && item.kingdom === "united") },
    { id: "north", label: "Reis — Reino do Norte", color: "north", items: spans.filter((item) => item.category === "rulers" && item.kingdom === "north") },
    { id: "south", label: "Reis — Reino do Sul", color: "south", items: spans.filter((item) => item.category === "rulers" && item.kingdom === "south") },
    ...Object.entries(PROPHET_REGIONS).map(([region, label]) => ({ id: `prophets-${region}`, label, color: `prophet-${region}`, items: spans.filter((item) => item.category === "prophets" && item.ministry_region === region) })),
    { id: "prophets-other", label: "Profetas — região não classificada", color: "prophet-unclassified", items: spans.filter((item) => item.category === "prophets" && !Object.keys(PROPHET_REGIONS).includes(item.ministry_region ?? "")) },
    { id: "antediluvian", label: "Gerações anteriores ao dilúvio", color: "other", items: spans.filter((item) => item.genealogical_group === "antediluvian") },
    { id: "postdiluvian", label: "Gerações posteriores ao dilúvio", color: "other", items: spans.filter((item) => item.genealogical_group === "postdiluvian") },
    { id: "other", label: "Outras figuras e lideranças", color: "other", items: spans.filter((item) => (item.category === "other" || item.category === "leaders") && !item.genealogical_group) },
  ].filter((lane) => lane.items.length > 0 && (lane.id.startsWith("prophets") ? filters.prophets : lane.id === "empire" ? filters.empires : ["north", "south", "united"].includes(lane.id) ? filters.rulers : filters.other));

  function itemPosition(item: TimelineItem) {
    const start = axisMode === "sequence" ? item.sequence_start : item.start_year;
    const end = axisMode === "sequence" ? item.sequence_end : item.end_year;
    const point = axisMode === "sequence" ? item.sequence_order : item.year;
    const from = typeof start === "number" ? start : typeof point === "number" ? point : min;
    const to = typeof end === "number" ? end : from;
    return { left: ((from - min) / range) * 100, width: Math.max(0.7, ((to - from) / range) * 100) };
  }

  return (
    <section className="timeline-explorer">
      <section className="timeline-public-hero">
        <div className="eyebrow">CRONOLOGIA COMPARTILHADA</div>
        <h1>Linha do tempo bíblica e história da Igreja</h1>
        <p>Explore a sequência das narrativas bíblicas, os períodos históricos, os reis, os profetas e personagens que viveram na mesma época. As datas aproximadas e as hipóteses são identificadas como tais.</p>
      </section>

      {loading && <p className="loading">Carregando cronologia histórica…</p>}
      {error && <div className="error-banner">{error}</div>}
      {data && <>
        <section className="panel timeline-public-panel">
          <div className="timeline-public-controls">
            <label className="timeline-era-select"><span>Período histórico</span><select value={eraId} onChange={(event) => { setEraId(event.target.value); setSelected(null); setCursor(null); }}>
              <option value="">Todos os períodos — visão geral</option>
              {data.eras.map((item) => <option key={item.id} value={item.id}>{item.title} — {item.period}</option>)}
            </select></label>
            <div className="timeline-view-switch" role="group" aria-label="Modo de visualização">
              <button type="button" className={mode === "compact" ? "is-active" : ""} onClick={() => setMode("compact")}>Resumida</button>
              <button type="button" className={mode === "detailed" ? "is-active" : ""} onClick={() => setMode("detailed")}>Completa</button>
              <button type="button" className={mode === "graphical" ? "is-active" : ""} onClick={() => setMode("graphical")}>Gráfica</button>
            </div>
          </div>
          {!eraId && <div className="timeline-public-overview"><div><h3>Uma visão de toda a cronologia</h3><p>Escolha um período para explorar seus acontecimentos, personagens e sobreposições históricas. A navegação mantém a mesma base cronológica usada dentro dos estudos.</p></div><div className="timeline-public-era-grid">{data.eras.map((item) => { const eventCount = (data.events ?? []).filter((entry) => entry.era_id === item.id).length; const figureCount = (data.spans ?? []).filter((entry) => entry.era_id === item.id).length; return <button type="button" className="timeline-public-era-card" key={item.id} onClick={() => { setEraId(item.id); setSelected(null); setCursor(null); }}><span>{item.period}</span><strong>{item.title}</strong><small>{eventCount} acontecimentos · {figureCount} personagens e períodos</small><p>{item.description}</p><b>Explorar período →</b></button>; })}</div></div>}
          {era && <div className="timeline-current-study"><strong>{era.title}</strong><p>{era.period}</p><small>{era.description}</small></div>}

          {eraId && mode === "compact" && <div className="timeline-public-list">
            {filters.events && sortedEvents.map((item) => <button type="button" className="timeline-public-event" key={item.id} onClick={() => setSelected(item)}>
              <span>{item.date_label || (typeof item.year === "number" ? displayYear(item.year, axisMode) : "Sem data absoluta")}</span><strong>{item.title}</strong><small>{item.description}</small>
            </button>)}
            {sortedEvents.length === 0 && <p className="timeline-no-spans">Não há acontecimentos cadastrados para este período.</p>}
          </div>}

          {eraId && mode === "detailed" && <div className="timeline-public-detailed">
            <div className="timeline-public-column"><h3>Acontecimentos</h3>{sortedEvents.filter(() => filters.events).map((item) => <button type="button" key={item.id} onClick={() => setSelected(item)}><small>{item.date_label || displayYear(item.year ?? 0, axisMode)}</small><strong>{item.title}</strong><span>{item.description}</span></button>)}</div>
            <div className="timeline-public-column"><h3>Personagens e períodos</h3>{spans.filter((item) => item.category === "rulers" ? filters.rulers : item.category === "prophets" ? filters.prophets : item.category === "empires" ? filters.empires : filters.other).map((item) => <button type="button" key={item.id} onClick={() => setSelected(item)}><small>{item.date_label}</small><strong>{item.name}</strong><span>{item.role || item.note}</span></button>)}</div>
          </div>}

          {eraId && mode === "graphical" && <>
            <div className="timeline-public-filters">
              {([["events", "Acontecimentos"], ["rulers", "Reis e governantes"], ["prophets", "Profetas"], ["empires", "Impérios"], ["other", "Outras figuras"]] as const).map(([key, label]) => <label key={key}><input type="checkbox" checked={filters[key]} onChange={(event) => setFilters((current) => ({ ...current, [key]: event.target.checked }))} />{label}</label>)}
            </div>
            <div className="timeline-cursor-control"><label htmlFor="public-timeline-slider">{axisMode === "sequence" ? "Percorrer a sequência narrativa" : axisMode === "relative_year" ? "Percorrer os anos relativos" : "Percorrer o tempo"} <strong>{displayYear(current, axisMode)}</strong></label><input id="public-timeline-slider" type="range" min={min} max={max} step={axisMode === "sequence" ? 5 : 1} value={current} onChange={(event) => setCursor(Number(event.target.value))} /></div>
            <div className="timeline-cursor-summary" aria-live="polite">
              <div className="timeline-cursor-summary-title"><strong>{displayYear(current, axisMode)}</strong><span>{axisMode === "relative_year" ? "Quem estava vivo segundo este cálculo?" : axisMode === "sequence" ? "Quem aparece nesta etapa?" : "Quem estava atuando neste período?"}</span></div>
              {currentSpans.length === 0 && currentEvents.length === 0 ? <p>Nenhum personagem ou acontecimento cadastrado neste ponto.</p> : <>
                {[
                  { label: "Reis de Israel — Reino do Norte", items: currentSpans.filter((item) => item.category === "rulers" && item.kingdom === "north") },
                  { label: "Reis de Judá — Reino do Sul", items: currentSpans.filter((item) => item.category === "rulers" && item.kingdom === "south") },
                  { label: "Reis — Monarquia unida", items: currentSpans.filter((item) => item.category === "rulers" && item.kingdom === "united") },
                  ...Object.entries(PROPHET_REGIONS).map(([region, label]) => ({ label, items: currentSpans.filter((item) => item.category === "prophets" && item.ministry_region === region) })),
                  { label: "Profetas — região não classificada", items: currentSpans.filter((item) => item.category === "prophets" && !Object.keys(PROPHET_REGIONS).includes(item.ministry_region ?? "")) },
                  { label: "Impérios e períodos", items: currentSpans.filter((item) => item.category === "empires") },
                  { label: "Personagens e lideranças", items: currentSpans.filter((item) => item.category === "other" || item.category === "leaders") },
                ].filter((group) => group.items.length > 0).map((group) => <p key={group.label}><strong>{group.label}:</strong> {group.items.map((item) => item.name).join(", ")}</p>)}
                {currentEvents.length > 0 && <p><strong>Acontecimentos:</strong> {currentEvents.map((item) => item.title).join(", ")}</p>}
              </>}
            </div>
            <div className="timeline-public-graph-scroll"><div className="timeline-public-graph" style={{ minWidth: axisMode === "sequence" ? 760 : 900 }}>
              <div className="timeline-public-axis"><span>{displayYear(min, axisMode)}</span><span>{displayYear(min + range * .25, axisMode)}</span><span>{displayYear(min + range * .5, axisMode)}</span><span>{displayYear(min + range * .75, axisMode)}</span><span>{displayYear(max, axisMode)}</span></div>
              <div className="timeline-graphical-cursor" style={{ left: `${((current - min) / range) * 100}%` }} />
              {lanes.map((lane) => <div className="timeline-public-lane" key={lane.id}><strong>{lane.label}</strong><div className="timeline-public-track">{lane.items.map((item) => { const pos = itemPosition(item); return <button type="button" key={item.id} title={item.name} className={`timeline-public-bar ${lane.color}`} style={{ left: `${pos.left}%`, width: `${pos.width}%` }} onClick={() => setSelected(item)}>{item.name}</button>; })}</div></div>)}
              {filters.events && <div className="timeline-public-lane"><strong>Acontecimentos</strong><div className="timeline-public-track timeline-public-event-track">{graphEvents.map((item) => { const pos = itemPosition(item); return <button type="button" key={item.id} title={item.title} className="timeline-public-event-dot" style={{ left: `${pos.left}%` }} onClick={() => setSelected(item)}>{item.title}</button>; })}</div></div>}
            </div></div>
          </>}

          {selected && <aside className="timeline-public-detail"><button type="button" onClick={() => setSelected(null)} aria-label="Fechar detalhe">×</button><small>{selected.date_label || (selected.year != null ? displayYear(selected.year, axisMode) : era?.title)}</small><h3>{selected.name || selected.title}</h3>{selected.role && <p>{selected.role}</p>}{selected.description && <p>{selected.description}</p>}{selected.note && <p>{selected.note}</p>}{selected.dating_explanation && <p>{selected.dating_explanation}</p>}{selected.chronology_basis && <p>{selected.chronology_basis}</p>}{selected.chronology_steps?.length ? <div className="timeline-public-steps"><strong>Etapas e durações textuais</strong>{selected.chronology_steps.map((step, index) => <p key={index}><b>{step.label}</b>{step.duration ? ` — ${step.duration}` : ""}{step.basis ? ` (${step.basis})` : ""}{step.note ? ` ${step.note}` : ""}</p>)}</div> : null}{selected.historical_figures?.length ? <div className="timeline-public-steps"><strong>Personagens relacionados</strong>{selected.historical_figures.map((figure, index) => <p key={index}><b>{figure.name}</b>{figure.role ? ` — ${figure.role}` : ""}{figure.references ? ` · ${figure.references}` : ""}</p>)}</div> : null}{selected.lifespan_years != null && <p><strong>Idade ao morrer:</strong> {selected.lifespan_years} anos.</p>}{selected.end_kind === "translation" && <p>O texto descreve uma transladação, não uma morte registrada.</p>}{selected.references?.length ? <p><strong>Referências:</strong> {selected.references.join("; ")}</p> : null}{selected.sources?.length ? <p><strong>Fontes:</strong> {selected.sources.join("; ")}</p> : null}</aside>}
        </section>
        {data.dating_note && <p className="source-note">{data.dating_note}</p>}
      </>}
      <footer><span>✦ Bíblia em Profundidade</span><span>A cronologia distingue dados textuais, reconstruções e hipóteses históricas.</span></footer>
    </section>
  );
}
