"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import {
  FESTIVAL_KIND_LABEL, JESUS_LINK_LABEL, JEWISH_FESTIVALS, JEWISH_MONTHS,
  festivalAngle, studiesForFestival, type CalendarStudy, type JewishFestival,
} from "@/lib/jewish-calendar";
import { apiFetch } from "@/lib/api";

const SIZE = 920;
const CENTER = SIZE / 2;
const SEASON_COLORS: Record<string, string> = {
  primavera: "#bbf7d0", "primavera–verão": "#d9f99d", verão: "#fde68a",
  "verão–outono": "#fed7aa", outono: "#fdba74", "outono–inverno": "#e7e5e4",
  inverno: "#bfdbfe", "inverno–primavera": "#a5f3fc",
};
function polar(angleDeg: number, radius: number) {
  const rad = ((angleDeg - 90) * Math.PI) / 180;
  return { x: CENTER + radius * Math.cos(rad), y: CENTER + radius * Math.sin(rad) };
}
function arcPath(start: number, end: number, rOuter: number, rInner: number) {
  const a = polar(start, rOuter), b = polar(end, rOuter), c = polar(end, rInner), d = polar(start, rInner);
  return `M ${a.x} ${a.y} A ${rOuter} ${rOuter} 0 0 1 ${b.x} ${b.y} L ${c.x} ${c.y} A ${rInner} ${rInner} 0 0 0 ${d.x} ${d.y} Z`;
}
const AUDIENCE_LABEL: Record<string, string> = { child: "Crianças", youth: "Jovens", adult: "Adultos" };

export function JewishCalendarExplorer() {
  const [selectedId, setSelectedId] = useState("pessach");
  const [studies, setStudies] = useState<CalendarStudy[] | null>(null);
  const [studiesFailed, setStudiesFailed] = useState(false);
  const [scale, setScale] = useState(1);
  const [smooth, setSmooth] = useState(false);
  const [fullscreen, setFullscreen] = useState(false);
  const frameRef = useRef<HTMLDivElement>(null);
  const viewportRef = useRef<HTMLDivElement>(null);
  const pointers = useRef(new Map<number, { x: number; y: number }>());
  const pinch = useRef<{ distance: number; scale: number } | null>(null);
  const drag = useRef<{ x: number; y: number; left: number; top: number } | null>(null);

  const selected = JEWISH_FESTIVALS.find((festival) => festival.id === selectedId) ?? JEWISH_FESTIVALS[0];
  const matched = useMemo(
    () => (studies ? studiesForFestival(selected, studies) : []),
    [selected, studies],
  );

  useEffect(() => {
    let alive = true;
    apiFetch("/api/v1/library/studies?sort=bible&limit=100&offset=0")
      .then((response) => (response.ok ? response.json() : Promise.reject(new Error("studies"))))
      .then((data) => { if (alive) setStudies(Array.isArray(data) ? data : data.items ?? []); })
      .catch(() => { if (alive) setStudiesFailed(true); });
    return () => { alive = false; };
  }, []);

  const zoomTo = (next: number) => {
    setSmooth(true);
    setScale(Math.min(3, Math.max(0.5, next)));
  };
  const toggleFullscreen = async () => {
    const frame = frameRef.current;
    if (!frame) return;
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else if (frame.requestFullscreen) await frame.requestFullscreen();
      else setFullscreen((value) => !value);
    } catch { setFullscreen((value) => !value); }
  };
  useEffect(() => {
    const onChange = () => { if (!document.fullscreenElement) setFullscreen(false); };
    document.addEventListener("fullscreenchange", onChange);
    return () => document.removeEventListener("fullscreenchange", onChange);
  }, []);

  const onPointerDown = (event: React.PointerEvent<HTMLDivElement>) => {
    (event.target as HTMLElement).setPointerCapture?.(event.pointerId);
    pointers.current.set(event.pointerId, { x: event.clientX, y: event.clientY });
    const viewport = viewportRef.current;
    if (pointers.current.size === 2) {
      const [a, b] = [...pointers.current.values()];
      pinch.current = { distance: Math.hypot(a.x - b.x, a.y - b.y), scale };
      drag.current = null;
    } else if (viewport) {
      drag.current = { x: event.clientX, y: event.clientY, left: viewport.scrollLeft, top: viewport.scrollTop };
    }
  };
  const onPointerMove = (event: React.PointerEvent<HTMLDivElement>) => {
    if (!pointers.current.has(event.pointerId)) return;
    pointers.current.set(event.pointerId, { x: event.clientX, y: event.clientY });
    const viewport = viewportRef.current;
    if (pointers.current.size === 2 && pinch.current && pinch.current.distance > 0) {
      const [a, b] = [...pointers.current.values()];
      const distance = Math.hypot(a.x - b.x, a.y - b.y);
      setSmooth(false);
      setScale(Math.min(3, Math.max(0.5, pinch.current.scale * (distance / pinch.current.distance))));
    } else if (drag.current && viewport) {
      viewport.scrollLeft = drag.current.left - (event.clientX - drag.current.x);
      viewport.scrollTop = drag.current.top - (event.clientY - drag.current.y);
    }
  };
  const endPointer = (event: React.PointerEvent<HTMLDivElement>) => {
    pointers.current.delete(event.pointerId);
    if (pointers.current.size < 2) pinch.current = null;
    if (pointers.current.size === 0) drag.current = null;
  };

  const monthNote = selected.month !== null ? JEWISH_MONTHS[selected.month] : null;

  return (
    <section className="calendar-shell">
      <p className="genealogy-band-static">REFERÊNCIAS</p>
      <h1>Calendário judaico</h1>
      <p className="genealogy-lead">
        O ano das festas em círculo, a partir de Nisã, o mês da saída do Egito (Êx 12,2).
        Toque numa festa para ver a data, o sentido, onde Jesus aparece nela e os estudos
        publicados dessas passagens. Festa que nasceu depois da Torá vem marcada como
        posterior — Chanucá e Purim não são mandamento de Moisés, e o círculo não esconde isso.
      </p>
      <div ref={frameRef} className={`genealogy-frame${fullscreen ? " genealogy-fullscreen" : ""}`}>
        <div className="genealogy-toolbar">
          <button type="button" aria-label="Diminuir zoom" onClick={() => zoomTo(scale / 1.3)}>−</button>
          <span>{Math.round(scale * 100)}%</span>
          <button type="button" aria-label="Aumentar zoom" onClick={() => zoomTo(scale * 1.3)}>+</button>
          <button type="button" onClick={() => zoomTo(1)}>Ver tudo</button>
          <button type="button" onClick={toggleFullscreen}>Tela cheia</button>
          <span className="genealogy-hint">Pinça para ampliar, arraste para mover, toque numa festa</span>
        </div>
        <div
          ref={viewportRef} className="genealogy-viewport calendar-viewport"
          onPointerDown={onPointerDown} onPointerMove={onPointerMove}
          onPointerUp={endPointer} onPointerCancel={endPointer}
        >
          <div className="genealogy-canvas-sizer" style={{ width: SIZE * scale, height: SIZE * scale }}>
            <div
              className={`genealogy-canvas${smooth ? " smooth" : ""}`}
              style={{ width: SIZE, height: SIZE, transform: `scale(${scale})` }}
            >
              <svg viewBox={`0 0 ${SIZE} ${SIZE}`} width={SIZE} height={SIZE} role="img" aria-label="Círculo do ano judaico com meses e festas">
                {JEWISH_MONTHS.map((month, index) => {
                  const label = polar(index * 30 + 15, 392);
                  const greg = polar(index * 30 + 15, 362);
                  return (
                    <g key={month.id}>
                      <path d={arcPath(index * 30 + 0.6, index * 30 + 29.4, 432, 322)}
                        fill={SEASON_COLORS[month.season] ?? "#e7e5e4"} stroke="#8a6d3b" strokeWidth="1.5" />
                      <text x={label.x} y={label.y} textAnchor="middle" className="calendar-month-name">{month.name}</text>
                      <text x={greg.x} y={greg.y} textAnchor="middle" className="calendar-month-greg">{month.gregorian}</text>
                    </g>
                  );
                })}
                <circle cx={CENTER} cy={CENTER} r={318} className="calendar-inner" />
                <text x={CENTER} y={CENTER - 58} textAnchor="middle" className="calendar-center-title">O ano das festas</text>
                <text x={CENTER} y={CENTER - 28} textAnchor="middle" className="calendar-center-note">Nisã no topo · ano civil começa em Tisri</text>
                <text x={CENTER} y={CENTER + 6} textAnchor="middle" className="calendar-center-note">Shabat toda semana · lua nova todo mês</text>
                <text x={CENTER} y={CENTER + 40} textAnchor="middle" className="calendar-center-note">Ano lunissolar: em ano bissexto entra Adar II</text>
                {JEWISH_FESTIVALS.map((festival) => {
                  const angle = festivalAngle(festival);
                  if (angle === null) return null;
                  const point = polar(angle, 272);
                  const labelPoint = polar(angle, 232);
                  const active = festival.id === selected.id;
                  return (
                    <g key={festival.id} className="calendar-festival" onClick={() => setSelectedId(festival.id)}>
                      <line x1={polar(angle, 320).x} y1={polar(angle, 320).y} x2={point.x} y2={point.y}
                        stroke={festival.color} strokeWidth={active ? 4 : 2} />
                      <circle cx={point.x} cy={point.y} r={active ? 17 : 13}
                        fill={festival.color} stroke={active ? "#8a6d3b" : "#fff8ea"} strokeWidth={active ? 5 : 3} />
                      <text x={labelPoint.x} y={labelPoint.y} textAnchor="middle"
                        className={`calendar-festival-name${active ? " active" : ""}`}>
                        {festival.name.split(" (")[0]}
                      </text>
                    </g>
                  );
                })}
              </svg>
            </div>
          </div>
        </div>
        <ul className="genealogy-legend">
          <li><i style={{ background: "#bbf7d0", borderColor: "#15803d" }} /> Primavera</li>
          <li><i style={{ background: "#fde68a", borderColor: "#b45309" }} /> Verão</li>
          <li><i style={{ background: "#fdba74", borderColor: "#c2410c" }} /> Outono</li>
          <li><i style={{ background: "#bfdbfe", borderColor: "#2563eb" }} /> Inverno</li>
          <li>Equivalente gregoriano é aproximado: a data hebraica passeia pelo ano.</li>
        </ul>
      </div>

      <div className="calendar-chips" role="group" aria-label="Todas as festas">
        {JEWISH_FESTIVALS.map((festival) => (
          <button key={festival.id} type="button"
            className={festival.id === selected.id ? "active" : ""}
            onClick={() => setSelectedId(festival.id)}>
            <i style={{ background: festival.color }} />{festival.name}
          </button>
        ))}
      </div>

      <article className="genealogy-detail calendar-detail" aria-live="polite">
        <p className="genealogy-note">{FESTIVAL_KIND_LABEL[selected.kind]} · {selected.dateLabel}</p>
        <h2>{selected.name} <span className="calendar-hebrew">{selected.hebrew}</span></h2>
        {monthNote ? <p className="genealogy-note">{monthNote.name} ({monthNote.hebrew}) · {monthNote.season} · cerca de {monthNote.gregorian}. {monthNote.note}</p> : null}
        <h3>O sentido</h3>
        <p>{selected.meaning}</p>
        <h3>Jesus e esta festa <span className="calendar-badge">{JESUS_LINK_LABEL[selected.jesusLink]}</span></h3>
        <p>{selected.jesus}</p>
        <h3>Onde aparece</h3>
        <ul className="genealogy-passages">
          {selected.references.map((reference) => <li key={reference}>{reference}</li>)}
        </ul>
        <h3>Estudos publicados</h3>
        {studies === null && !studiesFailed
          ? <p className="genealogy-note">Procurando estudos dessa passagem…</p>
          : matched.length
            ? <ul className="genealogy-study-list">
                {matched.map((study) => (
                  <li key={study.id}>
                    <Link href={`/estudo/${study.id}`}>{study.title}</Link>
                    <span>{study.passage_label ?? ""}{study.audience_age_group ? ` · ${AUDIENCE_LABEL[study.audience_age_group] ?? study.audience_age_group}` : ""}</span>
                  </li>
                ))}
              </ul>
            : <p className="genealogy-note">{studiesFailed
                ? "Não foi possível conferir os estudos agora."
                : "Ainda não há estudo publicado dessa passagem na biblioteca."}</p>}
        <p className="genealogy-link-row">
          <Link className="genealogy-link-button" href="/biblioteca">Buscar na biblioteca</Link>
          <Link className="genealogy-link-button" href={`/linha-do-tempo?busca=${encodeURIComponent(selected.name.split(" (")[0])}`}>Ver na linha do tempo</Link>
        </p>
      </article>
    </section>
  );
}
