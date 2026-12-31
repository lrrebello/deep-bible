"use client";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { GENEALOGY_ERAS, GENEALOGY_PEOPLE, genealogyPersonLinks, genealogySearchMatches, genealogySubtitle, peopleUntilEra, resolveGenealogyPerson, studiesForGenealogyPerson, type GenealogyPerson, type GenealogyStudy } from "@/lib/genealogy";
import { apiFetch } from "@/lib/api";

const AUDIENCE_LABELS: Record<string, string> = { adult: "Adultos", youth: "Jovens", child: "Crianças" };

/* Diagrama visual de Adão a Jesus, no formato aprovado do quadro de Jacó e
   Esaú: irmãos lado a lado, casais ligados, filhos agrupados e coloridos
   pela mãe/casa. O quadro avança por épocas cumulativas e é largo e alto de
   propósito: no iPhone desliza, com zoom de pinça, botões e tela cheia; no
   desktop aproveita a largura. Mateus e Lucas descem lado a lado no fim,
   divergência nomeada, sem harmonização forçada. */
const CANVAS_W = 2320;
const CANVAS_H = [980, 1950, 2230, 2410, 2620, 2920, 3960, 5620, 7850];
const ERA_TOP = [0, 940, 2030, 2180, 2330, 2620, 2820, 3880, 5540];
const NODE_W = 148;
const NODE_H = 66;
const CHILD_W = 112;
const CHILD_H = 60;
const LAST_ERA = GENEALOGY_ERAS.length - 1;

type Pos = { x: number; y: number; w?: number; h?: number };
const POS: Record<string, Pos> = {};
const put = (id: string, x: number, y: number, w = NODE_W, h = NODE_H) => { POS[id] = { x, y, w, h }; };
const chainPos = (ids: string[], x: number, y0: number, dy = 92) => ids.forEach((id, i) => put(id, x, y0 + i * dy));
const childRow = (ids: string[], startIndex: number, y: number) =>
  ids.forEach((id, i) => put(id, 30 + (startIndex + i) * 124, y, CHILD_W, CHILD_H));

/* Adão a Noé */
put("adao", 1000, 16); put("eva", 1180, 16);
put("caim", 520, 108); put("abel", 760, 108); put("sete", 1080, 108);
put("desc-caim", 220, 220, 240); put("outros-filhos", 1420, 220, 240);
chainPos(["enos", "caina-enos", "maalalel", "jarede", "enoque", "metusalem", "lameque-sete", "noe"], 1080, 200);
/* Noé a Abraão */
put("jafe", 420, 960); put("cam", 700, 960); put("sem", 1080, 960);
put("povos-jafe", 180, 1076, 240); put("povos-cam", 520, 1076, 260); put("povos-sem", 1420, 1076, 240);
chainPos(["arfacade", "caina-lxx", "sala", "heber", "pelegue", "re", "serugue", "naor-tera", "tera"], 1080, 1076);
/* Patriarcas (bloco aprovado, deslocado para baixo das épocas novas) */
const S = 1900;
put("lo", 240, 150 + S);
put("abraao", 940, 150 + S); put("sara", 1120, 150 + S); put("hagar", 1300, 150 + S); put("quetura", 1480, 150 + S);
put("isaque", 1030, 300 + S); put("rebeca", 1210, 300 + S); put("ismael", 1560, 300 + S); put("filhos-quetura", 1740, 300 + S);
put("jaco", 626, 450 + S); put("esau", 1776, 450 + S);
put("lia", 384, 590 + S); put("bila", 942, 590 + S); put("zilpa", 1190, 590 + S); put("raquel", 1438, 590 + S);
put("ada", 1600, 590 + S); put("basemate", 1760, 590 + S); put("oolibama", 1996, 590 + S);
childRow(["ruben", "simeao", "levi", "juda", "issacar", "zebulom", "dina"], 0, 740 + S);
childRow(["da", "naftali"], 7, 740 + S);
childRow(["gade", "aser"], 9, 740 + S);
childRow(["jose", "benjamim"], 11, 740 + S);
childRow(["elifaz", "reuel", "jeus", "jala", "core"], 13, 740 + S);
put("efraim", 1320, 880 + S, CHILD_W, CHILD_H);
put("manasses", 1460, 880 + S, CHILD_W, CHILD_H);
/* Judá a Davi, com a casa de Levi ao lado */
put("tamar", 700, 2840); put("zera", 700, 2980, CHILD_W, CHILD_H);
chainPos(["perez", "esrom", "rao", "aminadabe", "naassom", "salmom", "boaz", "obede", "jesse", "davi"], 900, 2980);
put("raabe", 1080, 3440); put("rute", 1080, 3532); put("bate-seba", 1080, 3808);
put("coate", 240, 2980); put("anrao", 240, 3072); put("joquebede", 420, 3072);
put("moises", 110, 3164); put("arao", 300, 3164); put("miria", 490, 3164);
/* Davi ao exílio: reis de Judá; Lucas começa por Natã, à direita */
chainPos(["salomao", "roboao", "abias", "asa", "josafa", "jorao", "acazias", "joas", "amazias", "uzias", "jotao", "acaz", "ezequias", "manasses-rei", "amom", "josias", "jeoaquim", "jeconias"], 900, 3900);
put("reis-israel", 1500, 4100, 280, 90);
put("nata", 1250, 3900);
chainPos(["matata", "mena", "melea", "eliaquim-lc", "jona", "jose-lc1", "juda-lc", "simeao-lc", "levi-lc1", "matate-lc1", "jorim", "eliezer", "josue-lc", "er-lc", "elmada", "cosa", "adi", "melqui-lc1", "neri", "salatiel-lc", "zorobabel-lc", "resa", "joana-lc", "joda", "joseque", "semei", "matatias-lc1", "maate", "nagai", "esli", "naum", "amos", "matatias-lc2", "jose-lc2", "janai", "melqui-lc2", "levi-lc2", "matate-lc2", "eli-lc"], 1250, 3992);
/* Exílio a Jesus: Mateus à esquerda, convergindo em José e Maria */
chainPos(["salatiel-mt", "zorobabel-mt", "abiude", "eliaquim-mt", "azor", "sadoque", "aquim", "eliude", "eleazar", "mata", "jaco-pai-jose"], 620, 5560);
put("jose-nt", 900, 7580); put("maria", 1080, 7580); put("jesus", 990, 7700, 200, 84);

const BANDS: { era: number; label: string; x: number; y: number }[] = [
  { era: 0, label: "ADÃO A NOÉ · GN 4–5", x: 30, y: 16 },
  { era: 1, label: "NOÉ A ABRAÃO · GN 9–11", x: 30, y: 960 },
  { era: 2, label: "ABRAÃO", x: 30, y: 2050 },
  { era: 4, label: "JACÓ E ESAÚ", x: 30, y: 2350 },
  { era: 6, label: "JUDÁ A DAVI · CASA DE LEVI AO LADO", x: 30, y: 2840 },
  { era: 7, label: "DAVI AO EXÍLIO · REIS DE JUDÁ", x: 30, y: 3900 },
  { era: 8, label: "LINHA DE LUCAS · LC 3", x: 1250, y: 3846 },
  { era: 8, label: "EXÍLIO A JESUS · LINHA DE MATEUS · MT 1", x: 30, y: 5560 },
];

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
  adao: ["#f6e7c9", "#5b4315", "#c49a3f"], sete: ["#dcebd2", "#2f5226", "#7ba468"],
  caim: ["#e8d5d5", "#5f2b2b", "#b07a7a"], noe: ["#cfe3f2", "#1d4468", "#6d9cc4"],
  sem: ["#e3ecd2", "#42551f", "#93ad5f"], cam: ["#f2ddc4", "#6b4218", "#c08d4e"],
  jafe: ["#dcd6f2", "#3d3570", "#8f84c4"], juda: ["#1d4e79", "#ffffff", "#123a5c"],
  tamar: ["#fbe0ef", "#6d2450", "#d98ab8"], raabe: ["#fbdcdc", "#6d1f1f", "#d98a8a"],
  rute: ["#d9f0dc", "#1e4d2b", "#7fbf8a"], "bate-seba": ["#ffe3c2", "#6b3a12", "#e0a35c"],
  "levi-casa": ["#e9e2fb", "#3b2a6d", "#a78bdb"], joquebede: ["#e9e2fb", "#3b2a6d", "#a78bdb"],
  davi: ["#8a6d1f", "#ffffff", "#5f4a10"], reis: ["#5b4a8a", "#ffffff", "#3d3166"],
  mateus: ["#d7e9fb", "#17365d", "#7aa7d9"], lucas: ["#d9f0dc", "#1e4d2b", "#7fbf8a"],
  maria: ["#fbe0ef", "#6d2450", "#d98ab8"], jesus: ["#f3c94f", "#4a3205", "#a67c2e"],
};
const LEGEND: [string, string][] = [
  ["adao", "Adão e Eva"], ["sete", "Linha de Sete"], ["caim", "Linha de Caim"], ["noe", "Noé"],
  ["sem", "Sem"], ["cam", "Cam"], ["jafe", "Jafé"],
  ["israel", "Jacó (Israel)"], ["edom", "Esaú (Edom)"], ["lia", "Filhos de Lia"], ["bila", "Filhos de Bila"],
  ["zilpa", "Filhos de Zilpa"], ["raquel", "Filhos de Raquel"], ["ada", "Casa de Ada"],
  ["basemate", "Casa de Basemate"], ["oolibama", "Casa de Oolibama"],
  ["juda", "Judá"], ["levi-casa", "Casa de Levi"], ["davi", "Davi"], ["reis", "Reis de Judá"],
  ["mateus", "Linha de Mateus"], ["lucas", "Linha de Lucas"], ["jesus", "Jesus"],
];

/* filhos agrupados pela mãe (quadro aprovado), não pelo casal */
const MOTHER_GROUPS = new Set(["jaco|lia", "jaco|bila", "jaco|zilpa", "jaco|raquel", "esau|ada", "esau|basemate", "esau|oolibama", "juda|tamar"]);
const SPOUSE_ROWS: [string, string[]][] = [
  ["jaco", ["lia", "bila", "zilpa", "raquel"]],
  ["esau", ["ada", "basemate", "oolibama"]],
];
/* nós cuja ligação é divergência/resumo: conector tracejado próprio */
const DASHED_EDGES: [string, string][] = [
  ["arfacade", "caina-lxx"], ["caina-lxx", "sala"],
  ["salomao", "reis-israel"], ["eli-lc", "jose-nt"], ["jose-nt", "jesus"],
];
const SKIP_DERIVED = new Set(["caina-lxx", "reis-israel"]);

function busPath(sourceX: number, sourceY: number, children: string[]) {
  const busY = Math.min(...children.map((id) => POS[id].y)) - 30;
  const xs = children.map((id) => center(id).x);
  const left = Math.min(sourceX, ...xs), right = Math.max(sourceX, ...xs);
  let d = `M ${sourceX} ${sourceY} V ${busY}`;
  if (right > left) d += ` M ${left} ${busY} H ${right}`;
  for (const id of children) d += ` M ${center(id).x} ${busY} V ${POS[id].y}`;
  return d;
}
function elbowPath(fromId: string, toId: string) {
  const a = center(fromId), b = center(toId);
  const midY = Math.max(a.bottom + 18, b.top - 30);
  return `M ${a.x} ${a.bottom} V ${midY} H ${b.x} V ${b.top}`;
}

export function GenealogyExplorer() {
  const [era, setEra] = useState(LAST_ERA);
  const [selectedId, setSelectedId] = useState("jesus");
  const [query, setQuery] = useState("");
  const [zoom, setZoom] = useState(0.72);
  const [smooth, setSmooth] = useState(true);
  const [fullscreen, setFullscreen] = useState(false);
  const [studies, setStudies] = useState<GenealogyStudy[] | null>(null);
  const [studiesFailed, setStudiesFailed] = useState(false);
  const viewportRef = useRef<HTMLDivElement>(null);
  const frameRef = useRef<HTMLDivElement>(null);
  const pointers = useRef(new Map<number, { x: number; y: number }>());
  const gesture = useRef<{ mode: "pan" | "pinch"; startX: number; startY: number; scrollLeft: number; scrollTop: number; distance: number; zoom: number; moved: boolean } | null>(null);

  const visible = useMemo(() => peopleUntilEra(era), [era]);
  const visibleIds = useMemo(() => new Set(visible.map((p) => p.id)), [visible]);
  const normalizedQuery = query.trim().toLocaleLowerCase("pt-BR");
  const matches = useMemo(() => genealogySearchMatches(query), [query]);
  const matchIds = useMemo(() => new Set(matches.map((p) => p.id)), [matches]);
  const selected = GENEALOGY_PEOPLE.find((p) => p.id === selectedId) ?? visible[0];
  const canvasH = CANVAS_H[era];
  const legend = LEGEND.filter(([family]) => visible.some((p) => p.family === family));
  const personLinks = selected ? genealogyPersonLinks(selected) : null;
  const personStudies = useMemo(
    () => (selected && studies ? studiesForGenealogyPerson(selected, studies) : []),
    [selected, studies],
  );

  /* Estudos publicados uma vez só; a ficha casa pela passagem/nome da pessoa. */
  useEffect(() => {
    let cancelled = false;
    apiFetch("/api/v1/library/studies?sort=bible&limit=100&offset=0")
      .then((response) => (response.ok ? response.json() : Promise.reject(new Error("studies"))))
      .then((rows: GenealogyStudy[]) => { if (!cancelled) setStudies(Array.isArray(rows) ? rows : []); })
      .catch(() => { if (!cancelled) setStudiesFailed(true); });
    return () => { cancelled = true; };
  }, []);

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
    const clamped = Math.min(1.6, Math.max(0.08, next));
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
    const found = resolveGenealogyPerson(person);
    const initialZoom = window.innerWidth < 700 ? 0.66 : window.innerWidth < 1200 ? 0.72 : 0.8;
    setZoom(initialZoom);
    if (found) { setSelectedId(found.id); setEra(found.era); }
    const target = found ? center(found.id) : center("jesus");
    // A época da pessoa encolhe o quadro (Abraão fica perto do fim da dele):
    // recentrar depois que época/zoom assentam, senão a rolagem é cortada
    // pelo tamanho antigo e a pessoa nasce fora do centro.
    const timers = [60, 250, 600].map((delay) =>
      setTimeout(() => scrollToPoint(target.x, target.y, initialZoom, "auto"), delay));
    return () => timers.forEach(clearTimeout);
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
      const next = Math.min(1.6, Math.max(0.08, g.zoom * (distance / Math.max(1, g.distance))));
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

  const subtitle = genealogySubtitle;

  /* conectores derivados dos pais declarados nos dados */
  const connectors: { d: string; dashed?: boolean }[] = [];
  const groups = new Map<string, { parents: string[]; children: string[] }>();
  for (const person of visible) {
    if (!person.parents?.length || SKIP_DERIVED.has(person.id)) continue;
    if (!person.parents.every((id) => visibleIds.has(id))) continue;
    const key = person.parents.join("|");
    const group = groups.get(key) ?? { parents: person.parents, children: [] };
    group.children.push(person.id);
    groups.set(key, group);
  }
  for (const { parents, children } of groups.values()) {
    if (parents.length === 2 && MOTHER_GROUPS.has(parents.join("|"))) {
      const c = center(parents[1]);
      connectors.push({ d: busPath(c.x, c.bottom, children) });
    } else if (parents.length === 2) {
      const [a, b] = parents.map(center);
      connectors.push({ d: `M ${a.x} ${a.y} H ${b.x}` });
      connectors.push({ d: busPath((a.x + b.x) / 2, a.y, children) });
    } else {
      const c = center(parents[0]);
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
  if (visibleIds.has("jose-nt") && visibleIds.has("maria")) {
    const a = center("jose-nt"), b = center("maria");
    connectors.push({ d: `M ${a.x} ${a.y} H ${b.x}` });
  }
  for (const [from, to] of DASHED_EDGES) {
    if (visibleIds.has(from) && visibleIds.has(to)) connectors.push({ d: elbowPath(from, to), dashed: true });
  }

  const childrenOf = (id: string) => GENEALOGY_PEOPLE.filter((p) => p.parents?.includes(id));
  const pick = (id: string) => {
    const person = GENEALOGY_PEOPLE.find((p) => p.id === id);
    if (person && person.era > era) setEra(person.era);
    setSelectedId(id);
    setTimeout(() => scrollToPerson(id), 60);
  };
  const pickEra = (index: number) => {
    setEra(index);
    const el = viewportRef.current;
    if (el) setTimeout(() => el.scrollTo({ left: Math.max(0, 1160 * zoom - el.clientWidth / 2), top: Math.max(0, ERA_TOP[index] * zoom - 24), behavior: "smooth" }), 60);
  };

  return <section className="genealogy-shell">
    <div className="eyebrow">REFERÊNCIAS · FAMÍLIAS DA BÍBLIA</div>
    <h1>Árvore genealógica</h1>
    <p className="genealogy-lead">De Adão a Jesus, a árvore avança junto com a história: escolha até que época quer ver, como na linha do tempo. Irmãos lado a lado, filhos agrupados pela mãe — cada cor é uma casa. No fim, Mateus e Lucas descem lado a lado, com a divergência nomeada. No celular, deslize o quadro, use a pinça ou os botões de zoom.</p>
    <div className="genealogy-era-tabs" role="tablist" aria-label="Época da árvore">
      {GENEALOGY_ERAS.map((item, index) => <button key={item.id} type="button" role="tab" aria-selected={era === index} className={era === index ? "active" : ""} onClick={() => pickEra(index)}><strong>{item.label}</strong><span>{item.range}</span></button>)}
    </div>
    <p className="genealogy-summary"><strong>Até {GENEALOGY_ERAS[era].label}:</strong> {GENEALOGY_ERAS[era].summary}</p>
    <label className="genealogy-search">Buscar pessoa<input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Ex.: Adão, Davi, Maria, Jesus…" /></label>
    {normalizedQuery && <div className="genealogy-matches" aria-live="polite">
      {matches.length ? matches.map((p) => <button key={p.id} type="button" onClick={() => pick(p.id)}>{p.name} · {GENEALOGY_ERAS[p.era].label}</button>) : <span>Nenhuma pessoa com esse nome na árvore.</span>}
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
      <div ref={viewportRef} className="genealogy-viewport" role="region" aria-label="Quadro da árvore genealógica de Adão a Jesus, deslize para explorar"
        onPointerDown={onPointerDown} onPointerMove={onPointerMove} onPointerUp={endPointer} onPointerCancel={endPointer}
        onClickCapture={onClickCapture} onWheel={onWheel}>
        <div className="genealogy-canvas-sizer" style={{ width: CANVAS_W * zoom, height: (canvasH + 480) * zoom }}>
          <div className={smooth ? "genealogy-canvas smooth" : "genealogy-canvas"} style={{ width: CANVAS_W, height: canvasH, transform: `scale(${zoom})` }}>
            <svg className="genealogy-connectors" width={CANVAS_W} height={canvasH} aria-hidden="true">
              {connectors.map((c, i) => <path key={i} d={c.d} fill="none" strokeWidth={2.5} strokeDasharray={c.dashed ? "7 6" : undefined} />)}
            </svg>
            {BANDS.filter((band) => band.era <= era).map((band) => <div key={band.label} className="genealogy-band" style={{ left: band.x, top: band.y }}>{band.label}</div>)}
            {visible.map((person) => {
              const pos = POS[person.id]; if (!pos) return null;
              const [bg, fg, border] = FAMILY_COLORS[person.family] ?? FAMILY_COLORS.familia;
              const dimmed = normalizedQuery && !matchIds.has(person.id);
              return <button key={person.id} type="button" onClick={() => setSelectedId(person.id)}
                aria-label={`${person.name}, ${subtitle(person)}`} aria-pressed={selected?.id === person.id}
                className={`genealogy-node${selected?.id === person.id ? " active" : ""}${dimmed ? " dimmed" : ""}${matchIds.has(person.id) ? " match" : ""}${person.dashed ? " dashed" : ""}`}
                style={{ left: pos.x, top: pos.y, width: pos.w ?? NODE_W, minHeight: pos.h ?? NODE_H, ["--node-bg" as string]: bg, ["--node-fg" as string]: fg, ["--node-border" as string]: border }}>
                <strong>{person.name}</strong><span>{subtitle(person)}</span>
              </button>;
            })}
          </div>
        </div>
      </div>
      <ul className="genealogy-legend" aria-label="Legenda de cores por mãe e casa">
        {legend.map(([family, label]) => <li key={family}><i style={{ background: FAMILY_COLORS[family][0], borderColor: FAMILY_COLORS[family][2] }} />{label}</li>)}
        <li><i className="genealogy-legend-dashed" />Tracejado: divergência ou omissão nomeada</li>
      </ul>
    </div>

    {selected && <div className="genealogy-below">
      <aside className="genealogy-detail"><div className="eyebrow">{selected.branch.toUpperCase()} · {GENEALOGY_ERAS[selected.era].label.toUpperCase()}</div><h2>{selected.name}</h2><p>{selected.note}</p>
        {selected.mother && <p><strong>Mãe:</strong> {selected.mother}</p>}
        {selected.parents?.length ? <p><strong>Pais na árvore:</strong> {selected.parents.map((id) => GENEALOGY_PEOPLE.find((p) => p.id === id)?.name ?? id).join(" e ")}</p> : null}
        {selected.spouse && selected.spouse !== "—" && <p><strong>Cônjuge(s):</strong> {selected.spouse}</p>}
        {childrenOf(selected.id).length > 0 && <><h3>Filhos na árvore</h3><div className="genealogy-matches">{childrenOf(selected.id).map((child) => <button key={child.id} type="button" onClick={() => pick(child.id)}>{child.name}</button>)}</div></>}
        <h3>Onde {personLinks?.query} aparece</h3>
        <p><strong>Passagens:</strong></p>
        <ul className="genealogy-passages">{selected.references.map((ref) => <li key={ref}>{ref}</li>)}</ul>
        <h3>Estudos publicados</h3>
        {studies === null && !studiesFailed
          ? <p className="genealogy-note">Procurando estudos dessa passagem…</p>
          : personStudies.length > 0
            ? <ul className="genealogy-study-list">{personStudies.map((study) => <li key={study.id}>
                <a href={`/estudo/${study.id}`}>{study.passage_label ? `${study.passage_label} · ` : ""}{study.title}</a>
                <span>{AUDIENCE_LABELS[study.audience_age_group ?? "adult"] ?? study.audience_age_group}</span>
              </li>)}</ul>
            : <p className="genealogy-note">{studiesFailed
                ? "Não foi possível conferir os estudos agora."
                : "Ainda não há estudo publicado dessa passagem ou nomeando esta pessoa."}</p>}
        {personLinks && <p><a className="genealogy-inline-link" href={`/biblioteca?q=${encodeURIComponent(personLinks.query)}`}>Buscar na biblioteca →</a></p>}
        <h3>Mapa e linha do tempo</h3>
        {personLinks && <div className="genealogy-link-row">
          {personLinks.atlasEra
            ? <a className="genealogy-link-button" href={`/atlas?epoca=${personLinks.atlasEra}`}>Mapa da época: {personLinks.atlasLabel} →</a>
            : <span className="genealogy-note">Sem mapa próprio: os lugares do mundo primevo não têm identificação segura, e lugar sem identificação não ganha pino.</span>}
          <a className="genealogy-link-button" href={`/linha-do-tempo?periodo=${personLinks.timelinePeriod}&busca=${encodeURIComponent(personLinks.query)}`}>Linha do tempo: {personLinks.timelineLabel} →</a>
        </div>}
        <p className="genealogy-note">Nomes e parentescos vêm do texto bíblico citado nas passagens. Quando uma lista resume várias casas, omite reis ou diverge de outra lista, isso está dito na nota e marcado tracejado, sem transformar resumo em pessoa única nem harmonizar à força.</p>
      </aside>
    </div>}
  </section>;
}
