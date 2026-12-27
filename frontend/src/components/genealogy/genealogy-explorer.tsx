"use client";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { GENEALOGY_ERAS, GENEALOGY_PEOPLE, peopleUntilEra, type GenealogyPerson } from "@/lib/genealogy";

/* Diagrama visual (como o quadro de Jacó e Esaú): irmãos lado a lado,
   casais ligados, filhos em fileira agrupados e coloridos pela mãe/casa.
   O quadro é largo de propósito: no iPhone desliza na horizontal, com
   zoom de pinça, botões e tela cheia; no desktop aproveita a largura. */
const CANVAS_W = 2320;
const CANVAS_H = [330, 510, 720, 1020];
const NODE_W = 148;
const NODE_H = 66;
const CHILD_W = 112;
const CHILD_H = 60;

type Pos = { x: number; y: number; w?: number; h?: number };
const childRow = (ids: string[], startIndex: number): Record<string, Pos> =>
  Object.fromEntries(ids.map((id, i) => [id, { x: 30 + (startIndex + i) * 124, y: 740, w: CHILD_W, h: CHILD_H }]));
const POS: Record<string, Pos> = {
  tera: { x: 1201, y: 16 },
  lo: { x: 240, y: 150 },
  abraao: { x: 940, y: 150 }, sara: { x: 1120, y: 150 }, hagar: { x: 1300, y: 150 }, quetura: { x: 1480, y: 150 },
  isaque: { x: 1030, y: 300 }, rebeca: { x: 1210, y: 300 }, ismael: { x: 1560, y: 300 }, "filhos-quetura": { x: 1740, y: 300 },
  jaco: { x: 626, y: 450 }, esau: { x: 1776, y: 450 },
  lia: { x: 384, y: 590 }, bila: { x: 942, y: 590 }, zilpa: { x: 1190, y: 590 }, raquel: { x: 1438, y: 590 },
  ada: { x: 1600, y: 590 }, basemate: { x: 1760, y: 590 }, oolibama: { x: 1996, y: 590 },
  ...childRow(["ruben", "simeao", "levi", "juda", "issacar", "zebulom", "dina"], 0),
  ...childRow(["da", "naftali"], 7),
  ...childRow(["gade", "aser"], 9),
  ...childRow(["jose", "benjamim"], 11),
  ...childRow(["elifaz", "reuel", "jeus", "jala", "core"], 13),
  efraim: { x: 1320, y: 880, w: CHILD_W, h: CHILD_H },
  manasses: { x: 1460, y: 880, w: CHILD_W, h: CHILD_H },
};
const center = (id: string) => { const p = POS[id]; return { x: p.x + (p.w ?? NODE_W) / 2, y: p.y + (p.h ?? NODE_H) / 2, top: p.y, bottom: p.y + (p.h ?? NODE_H) }; };

/* cor = mãe/casa, como no quadro de referência */
const FAMILY_COLORS: Record<string, [string, string, string]> = {
  origem: ["#e7ddc8", "#4a3d22", "#a68f5f"], promessa: ["#f3e2b8", "#4a3512", "#a67c2e"],
  familia: ["#e5e7eb", "#374151", "#9ca3af"], israel: ["#1d4e79", "#ffffff", "#123a5c"],
  edom: ["#9c4a1f", "#ffffff", "#6e3011"], lia: ["#d7e9fb", "#17365d", "#7aa7d9"],
  bila: ["#e9e2fb", "#3b2a6d", "#a78bdb"], zilpa: ["#d9f0dc", "#1e4d2b", "#7fbf8a"],
  raquel: ["#ffe3c2", "#6b3a12", "#e0a35c"], ada: ["#fbdcdc", "#6d1f1f", "#d98a8a"],
  basemate: ["#fbe0ef", "#6d2450", "#d98ab8"], oolibama: ["#fdf0c2", "#66500f", "#d9bc5c"],
  hagar: ["#e2e8f0", "#334155", "#94a3b8"], quetura: ["#e6f4c8", "#3f6212", "#a3c96b"],
  ismael: ["#dbe4ff", "#2b3a67", "#8aa0d9"],
};
const LEGEND: [string, string][] = [
  ["israel", "Jacó (Israel)"], ["edom", "Esaú (Edom)"], ["lia", "Filhos de Lia"], ["bila", "Filhos de Bila"],
  ["zilpa", "Filhos de Zilpa"], ["raquel", "Filhos de Raquel"], ["ada", "Casa de Ada"],
  ["basemate", "Casa de Basemate"], ["oolibama", "Casa de Oolibama"],
];

type Union = { parents: string[]; children: string[]; source: "couple" | "mother" | "father" };
const UNIONS: Union[] = [
  { parents: ["tera"], children: ["abraao"], source: "father" },
  { parents: ["abraao", "sara"], children: ["isaque"], source: "couple" },
  { parents: ["abraao", "hagar"], children: ["ismael"], source: "couple" },
  { parents: ["abraao", "quetura"], children: ["filhos-quetura"], source: "couple" },
  { parents: ["isaque", "rebeca"], children: ["jaco", "esau"], source: "couple" },
  { parents: ["jaco", "lia"], children: ["ruben", "simeao", "levi", "juda", "issacar", "zebulom", "dina"], source: "mother" },
  { parents: ["jaco", "bila"], children: ["da", "naftali"], source: "mother" },
  { parents: ["jaco", "zilpa"], children: ["gade", "aser"], source: "mother" },
  { parents: ["jaco", "raquel"], children: ["jose", "benjamim"], source: "mother" },
  { parents: ["esau", "ada"], children: ["elifaz"], source: "mother" },
  { parents: ["esau", "basemate"], children: ["reuel"], source: "mother" },
  { parents: ["esau", "oolibama"], children: ["jeus", "jala", "core"], source: "mother" },
  { parents: ["jose"], children: ["efraim", "manasses"], source: "father" },
];
const SPOUSE_ROWS: [string, string[]][] = [
  ["jaco", ["lia", "bila", "zilpa", "raquel"]],
  ["esau", ["ada", "basemate", "oolibama"]],
];

function busPath(sourceX: number, sourceY: number, children: string[]) {
  const busY = Math.min(...children.map((id) => POS[id].y)) - 30;
  const xs = children.map((id) => center(id).x);
  const left = Math.min(sourceX, ...xs), right = Math.max(sourceX, ...xs);
  let d = `M ${sourceX} ${sourceY} V ${busY}`;
  if (right > left) d += ` M ${left} ${busY} H ${right}`;
  for (const id of children) d += ` M ${center(id).x} ${busY} V ${POS[id].y}`;
  return d;
}

export function GenealogyExplorer() {
  const [era, setEra] = useState(3);
  const [selectedId, setSelectedId] = useState("jaco");
  const [query, setQuery] = useState("");
  const [zoom, setZoom] = useState(0.72);
  const [smooth, setSmooth] = useState(true);
  const [fullscreen, setFullscreen] = useState(false);
  const viewportRef = useRef<HTMLDivElement>(null);
  const frameRef = useRef<HTMLDivElement>(null);
  const pointers = useRef(new Map<number, { x: number; y: number }>());
  const gesture = useRef<{ mode: "pan" | "pinch"; startX: number; startY: number; scrollLeft: number; scrollTop: number; distance: number; zoom: number; moved: boolean } | null>(null);

  const visible = useMemo(() => peopleUntilEra(era), [era]);
  const visibleIds = useMemo(() => new Set(visible.map((p) => p.id)), [visible]);
  const normalizedQuery = query.trim().toLocaleLowerCase("pt-BR");
  const matches = useMemo(
    () => (normalizedQuery ? visible.filter((p) => p.name.toLocaleLowerCase("pt-BR").includes(normalizedQuery)) : []),
    [visible, normalizedQuery],
  );
  const matchIds = useMemo(() => new Set(matches.map((p) => p.id)), [matches]);
  const selected = GENEALOGY_PEOPLE.find((p) => p.id === selectedId) ?? visible[0];
  const canvasH = CANVAS_H[era];

  const scrollToPoint = useCallback((x: number, y: number, z: number, behavior: ScrollBehavior = "smooth") => {
    const el = viewportRef.current; if (!el) return;
    el.scrollTo({ left: x * z - el.clientWidth / 2, top: Math.max(0, y * z - el.clientHeight / 2), behavior });
  }, []);
  const scrollToPerson = useCallback((id: string, z = zoom) => {
    const c = center(id); scrollToPoint(c.x, c.y, z);
  }, [scrollToPoint, zoom]);

  /* zoom mantendo o centro da tela no mesmo ponto do quadro, com transição suave */
  const zoomTo = useCallback((next: number) => {
    const el = viewportRef.current;
    const clamped = Math.min(1.6, Math.max(0.18, next));
    if (!el) { setZoom(clamped); return; }
    const cx = (el.scrollLeft + el.clientWidth / 2) / zoom;
    const cy = (el.scrollTop + el.clientHeight / 2) / zoom;
    setSmooth(true); setZoom(clamped);
    requestAnimationFrame(() => scrollToPoint(cx, cy, clamped));
  }, [zoom, scrollToPoint]);

  const fitAll = useCallback(() => {
    const el = viewportRef.current; if (!el) return;
    const z = Math.min(1, (el.clientWidth - 16) / CANVAS_W);
    setSmooth(true); setZoom(z);
    requestAnimationFrame(() => el.scrollTo({ left: 0, top: 0, behavior: "smooth" }));
  }, []);

  useEffect(() => {
    const person = new URLSearchParams(window.location.search).get("pessoa");
    const found = GENEALOGY_PEOPLE.find((item) => item.id === person);
    const initialZoom = window.innerWidth < 700 ? 0.66 : window.innerWidth < 1200 ? 0.72 : 0.8;
    setZoom(initialZoom);
    if (found) { setSelectedId(found.id); setEra((e) => Math.max(e, found.era)); }
    const target = found ? center(found.id) : { x: 1275, y: 430 };
    const t = setTimeout(() => scrollToPoint(target.x, target.y, initialZoom, "auto"), 60);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    const onChange = () => setFullscreen(Boolean(document.fullscreenElement));
    document.addEventListener("fullscreenchange", onChange);
    return () => document.removeEventListener("fullscreenchange", onChange);
  }, []);

  const toggleFullscreen = async () => {
    const frame = frameRef.current; if (!frame) return;
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else if (frame.requestFullscreen) await frame.requestFullscreen();
      else setFullscreen((v) => !v); // iPhone: tela cheia simulada em CSS
    } catch { setFullscreen((v) => !v); }
    setTimeout(() => scrollToPerson(selectedId), 250);
  };

  /* arrastar para mover + pinça para zoom (touch e mouse), sem rolar a página */
  const onPointerDown = (event: React.PointerEvent) => {
    const el = viewportRef.current; if (!el) return;
    pointers.current.set(event.pointerId, { x: event.clientX, y: event.clientY });
    el.setPointerCapture?.(event.pointerId);
    setSmooth(false);
    if (pointers.current.size === 2) {
      const [a, b] = [...pointers.current.values()];
      gesture.current = { mode: "pinch", startX: (a.x + b.x) / 2, startY: (a.y + b.y) / 2, scrollLeft: el.scrollLeft, scrollTop: el.scrollTop, distance: Math.hypot(a.x - b.x, a.y - b.y), zoom, moved: true };
    } else {
      gesture.current = { mode: "pan", startX: event.clientX, startY: event.clientY, scrollLeft: el.scrollLeft, scrollTop: el.scrollTop, distance: 0, zoom, moved: false };
    }
  };
  const onPointerMove = (event: React.PointerEvent) => {
    const el = viewportRef.current; const g = gesture.current;
    if (!el || !g || !pointers.current.has(event.pointerId)) return;
    pointers.current.set(event.pointerId, { x: event.clientX, y: event.clientY });
    if (g.mode === "pinch" && pointers.current.size === 2) {
      const [a, b] = [...pointers.current.values()];
      const distance = Math.hypot(a.x - b.x, a.y - b.y);
      const next = Math.min(1.6, Math.max(0.18, g.zoom * (distance / Math.max(1, g.distance))));
      const rect = el.getBoundingClientRect();
      const midX = (a.x + b.x) / 2 - rect.left, midY = (a.y + b.y) / 2 - rect.top;
      const contentX = (g.scrollLeft + midX) / g.zoom, contentY = (g.scrollTop + midY) / g.zoom;
      setZoom(next);
      requestAnimationFrame(() => { el.scrollLeft = contentX * next - midX; el.scrollTop = contentY * next - midY; });
    } else if (g.mode === "pan") {
      const dx = event.clientX - g.startX, dy = event.clientY - g.startY;
      if (Math.hypot(dx, dy) > 6) g.moved = true;
      if (g.moved) { el.scrollLeft = g.scrollLeft - dx; el.scrollTop = g.scrollTop - dy; }
    }
  };
  const endPointer = (event: React.PointerEvent) => {
    pointers.current.delete(event.pointerId);
    if (pointers.current.size === 0) { setTimeout(() => { gesture.current = null; }, 0); setSmooth(true); }
  };
  const onClickCapture = (event: React.MouseEvent) => {
    if (gesture.current?.moved) { event.preventDefault(); event.stopPropagation(); }
  };
  const onWheel = (event: React.WheelEvent) => {
    if (event.ctrlKey || event.metaKey) { event.preventDefault(); zoomTo(zoom * (event.deltaY < 0 ? 1.12 : 0.89)); }
  };

  const subtitle = (person: GenealogyPerson) =>
    person.id === "lo" ? "sobrinho de Abrão"
    : person.mother ? `${person.branch} · mãe ${person.mother}`
    : person.spouse && person.spouse !== "—" ? `${person.branch} · com ${person.spouse.split(";")[0]}`
    : person.branch;

  const connectors: { d: string; dashed?: boolean }[] = [];
  for (const union of UNIONS) {
    const children = union.children.filter((id) => visibleIds.has(id));
    if (!children.length || !union.parents.every((id) => visibleIds.has(id))) continue;
    if (union.source === "couple") {
      const [a, b] = union.parents.map(center);
      connectors.push({ d: `M ${a.x} ${a.y} H ${b.x}` });
      connectors.push({ d: busPath((a.x + b.x) / 2, a.y, children) });
    } else {
      const sourceId = union.source === "mother" ? union.parents[1] : union.parents[0];
      const c = center(sourceId);
      connectors.push({ d: busPath(c.x, c.bottom, children) });
    }
  }
  for (const [husband, wives] of SPOUSE_ROWS) {
    const visibleWives = wives.filter((id) => visibleIds.has(id));
    if (visibleIds.has(husband) && visibleWives.length) {
      const c = center(husband);
      connectors.push({ d: busPath(c.x, c.bottom, visibleWives) });
    }
  }

  const childrenOf = (id: string) => GENEALOGY_PEOPLE.filter((p) => p.parents?.includes(id) && visibleIds.has(p.id));
  const pick = (id: string) => { setSelectedId(id); scrollToPerson(id); };

  return <section className="genealogy-shell">
    <div className="eyebrow">REFERÊNCIAS · FAMÍLIAS DA BÍBLIA</div>
    <h1>Árvore genealógica</h1>
    <p className="genealogy-lead">A árvore avança junto com a história: escolha até que época quer ver, como na linha do tempo. Irmãos lado a lado, filhos agrupados pela mãe — cada cor é uma casa. No celular, deslize o quadro, use a pinça ou os botões de zoom.</p>
    <div className="genealogy-era-tabs" role="tablist" aria-label="Época da árvore">
      {GENEALOGY_ERAS.map((item, index) => <button key={item.id} type="button" role="tab" aria-selected={era === index} className={era === index ? "active" : ""} onClick={() => setEra(index)}><strong>{item.label}</strong><span>{item.range}</span></button>)}
    </div>
    <p className="genealogy-summary"><strong>Até {GENEALOGY_ERAS[era].label}:</strong> {GENEALOGY_ERAS[era].summary}</p>
    <label className="genealogy-search">Buscar pessoa<input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Ex.: Jacó, Esaú, José…" /></label>
    {normalizedQuery && <div className="genealogy-matches" aria-live="polite">
      {matches.length ? matches.map((p) => <button key={p.id} type="button" onClick={() => pick(p.id)}>{p.name}</button>) : <span>Nenhuma pessoa com esse nome nesta época.</span>}
    </div>}

    <div ref={frameRef} className={fullscreen ? "genealogy-frame genealogy-fullscreen" : "genealogy-frame"}>
      <div className="genealogy-toolbar" aria-label="Zoom da árvore">
        <button type="button" onClick={() => zoomTo(zoom / 1.25)} aria-label="Diminuir zoom">−</button>
        <span aria-live="polite">{Math.round(zoom * 100)}%</span>
        <button type="button" onClick={() => zoomTo(zoom * 1.25)} aria-label="Aumentar zoom">+</button>
        <button type="button" onClick={fitAll}>Ver tudo</button>
        <button type="button" onClick={() => { setSmooth(true); setZoom(window.innerWidth < 700 ? 0.66 : 0.8); setTimeout(() => scrollToPerson(selectedId, window.innerWidth < 700 ? 0.66 : 0.8), 60); }}>Centralizar</button>
        <button type="button" onClick={toggleFullscreen} aria-pressed={fullscreen}>{fullscreen ? "Sair da tela cheia" : "Tela cheia"}</button>
        <span className="genealogy-hint">Arraste para mover · pinça para zoom</span>
      </div>
      <div ref={viewportRef} className="genealogy-viewport" role="region" aria-label="Quadro da árvore genealógica, deslize para explorar"
        onPointerDown={onPointerDown} onPointerMove={onPointerMove} onPointerUp={endPointer} onPointerCancel={endPointer}
        onClickCapture={onClickCapture} onWheel={onWheel}>
        <div className="genealogy-canvas-sizer" style={{ width: CANVAS_W * zoom, height: canvasH * zoom }}>
          <div className={smooth ? "genealogy-canvas smooth" : "genealogy-canvas"} style={{ width: CANVAS_W, height: canvasH, transform: `scale(${zoom})` }}>
            <svg className="genealogy-connectors" width={CANVAS_W} height={canvasH} aria-hidden="true">
              {connectors.map((c, i) => <path key={i} d={c.d} fill="none" strokeWidth={2.5} strokeDasharray={c.dashed ? "7 6" : undefined} />)}
            </svg>
            {visible.map((person) => {
              const pos = POS[person.id]; if (!pos) return null;
              const [bg, fg, border] = FAMILY_COLORS[person.family] ?? FAMILY_COLORS.familia;
              const dimmed = normalizedQuery && !matchIds.has(person.id);
              return <button key={person.id} type="button" onClick={() => setSelectedId(person.id)}
                aria-label={`${person.name}, ${subtitle(person)}`} aria-pressed={selected?.id === person.id}
                className={`genealogy-node${selected?.id === person.id ? " active" : ""}${dimmed ? " dimmed" : ""}${matchIds.has(person.id) ? " match" : ""}`}
                style={{ left: pos.x, top: pos.y, width: pos.w ?? NODE_W, minHeight: pos.h ?? NODE_H, ["--node-bg" as string]: bg, ["--node-fg" as string]: fg, ["--node-border" as string]: border }}>
                <strong>{person.name}</strong><span>{subtitle(person)}</span>
              </button>;
            })}
          </div>
        </div>
      </div>
      <ul className="genealogy-legend" aria-label="Legenda de cores por mãe e casa">
        {LEGEND.map(([family, label]) => <li key={family}><i style={{ background: FAMILY_COLORS[family][0], borderColor: FAMILY_COLORS[family][2] }} />{label}</li>)}
      </ul>
    </div>

    {selected && <div className="genealogy-below">
      <aside className="genealogy-detail"><div className="eyebrow">{selected.branch.toUpperCase()} · {GENEALOGY_ERAS[selected.era].label.toUpperCase()}</div><h2>{selected.name}</h2><p>{selected.note}</p>
        {selected.mother && <p><strong>Mãe:</strong> {selected.mother}</p>}
        {selected.parents?.length ? <p><strong>Pais na árvore:</strong> {selected.parents.map((id) => GENEALOGY_PEOPLE.find((p) => p.id === id)?.name ?? id).join(" e ")}</p> : null}
        {selected.spouse && selected.spouse !== "—" && <p><strong>Cônjuge(s):</strong> {selected.spouse}</p>}
        {childrenOf(selected.id).length > 0 && <><h3>Filhos na árvore</h3><div className="genealogy-matches">{childrenOf(selected.id).map((child) => <button key={child.id} type="button" onClick={() => pick(child.id)}>{child.name}</button>)}</div></>}
        <h3>Fontes</h3><ul>{selected.references.map((ref) => <li key={ref}>{ref}</li>)}</ul>
        <p className="genealogy-note">Nomes e parentescos vêm do texto bíblico citado. Quando uma lista resume várias casas, isso está dito na nota, sem transformar resumo em pessoa única.</p>
      </aside>
    </div>}
  </section>;
}
