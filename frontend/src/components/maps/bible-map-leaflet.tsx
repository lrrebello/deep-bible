"use client";

/**
 * Mapa como narrativa da passagem (visual de atlas, rigor de estudo).
 *
 * - Etapas numeradas na ordem do texto (visit_order), lista clicável,
 *   anterior/seguinte e painel do lugar (versículo, nota, selo de confiança,
 *   base da identificação e fontes).
 * - Incerteza honesta: confiança "high" é pino firme numerado;
 *   approximate/disputed é ÁREA provável (círculo tracejado), nunca um ponto
 *   exato; symbolic é marcador de região rotulado como simbólico.
 * - BASE DESENHADA, não mapa moderno: a base é a base de atlas ÚNICA
 *   compartilhada (atlas-base.tsx, a mesma do atlas por épocas e da edição)
 *   em modo narrativo — terra/costa, mar, rios, lagos, relevo sombreado e
 *   nomes da época por faixa de zoom (Mar Grande, Mar Salgado, Mar de
 *   Quinerete, Jordão, Judeia, Samaria, Galileia...). Costa/rios são
 *   simplificados e rotulados como esquemáticos na legenda. Nenhum tile
 *   moderno entra por padrão.
 * - Camadas ligáveis: relevo sombreado da base, linha das etapas (ordem dos
 *   acontecimentos, NÃO estrada) e então/hoje — só aí entram os tiles
 *   modernos do OpenStreetMap, com opacidade, desligados por padrão.
 * - Distância e tempo a pé entre etapas (do dado, quando vier; senão
 *   haversine no cliente, rotulado como linha reta/estimativa). Deslocamento
 *   acima de 40 km é nomeado como salto de região.
 *
 * Sincronia com o texto: quem monta o mapa pode controlar a etapa via
 * `selectedPointId` e ouvir seleções via `onSelectPoint` (ver study-view).
 */

import { Fragment, useEffect, useMemo, useRef, useState } from "react";
import L from "leaflet";
import { Circle, CircleMarker, MapContainer, Polygon, Polyline, Popup, Tooltip, useMap, useMapEvents } from "react-leaflet";
import { CITY_PLAN_CONFIDENCE_LABEL, CITY_PLANS, cityPlansForCity, suggestCityPlan, type CityPlan } from "@/components/maps/city-plans";
import { addAtlasBase, type AtlasBaseHandle } from "@/components/maps/atlas-base";
import type { BiblicalRoute, LocationConfidence, MapPoint } from "@/types/geography";

const basisLabels: Record<string, string> = {
  biblical_text: "Lugar citado no texto bíblico",
  ancient_historical_source: "Identificação apoiada por fonte histórica antiga",
  archaeological_identification: "Identificação arqueológica",
  religious_tradition: "Identificação segundo tradição religiosa",
  local_tradition: "Identificação segundo tradição local",
  academic_consensus: "Identificação predominante na pesquisa acadêmica",
  scholarly_hypothesis: "Hipótese acadêmica",
  regional_marker: "Marcador regional aproximado",
};

const confidenceLabels: Record<LocationConfidence, string> = {
  high: "Localização bem estabelecida",
  approximate: "Localização aproximada — área provável",
  disputed: "Localização debatida — área provável",
  symbolic: "Representação simbólica — região, não ponto",
};

/** Raio padrão da área provável quando o dado não traz uncertainty_radius_m. */
const defaultUncertaintyRadiusM: Record<LocationConfidence, number> = {
  high: 0,
  approximate: 3000,
  disputed: 8000,
  symbolic: 15000,
};

const REGION_JUMP_KM = 40;
const WALKING_KM_PER_HOUR = 4.5;
const WALKING_HOURS_PER_DAY = 8;

function uncertaintyRadiusM(point: MapPoint): number {
  if (point.location_confidence === "high") return 0;
  const fromData = Number(point.uncertainty_radius_m);
  return Number.isFinite(fromData) && fromData > 0
    ? fromData
    : defaultUncertaintyRadiusM[point.location_confidence];
}

function haversineKm(a: MapPoint, b: MapPoint): number {
  const rad = (deg: number) => (deg * Math.PI) / 180;
  const dLat = rad(b.latitude - a.latitude);
  const dLng = rad(b.longitude - a.longitude);
  const h =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(rad(a.latitude)) * Math.cos(rad(b.latitude)) * Math.sin(dLng / 2) ** 2;
  return 6371 * 2 * Math.asin(Math.min(1, Math.sqrt(h)));
}

type Leg = { km: number; hours: number; fromData: boolean; regionJump: boolean };

/**
 * Número vindo do dado, ou null quando ausente. null/undefined/"" são
 * ausência, não zero: Number(null) e Number("") valem 0, e foi assim que
 * etapa sem distância cadastrada aparecia como "no mesmo lugar" em vez de
 * cair na estimativa por haversine.
 */
function dataNumber(value: unknown): number | null {
  if (value === null || value === undefined || typeof value === "boolean") return null;
  if (typeof value === "string" && value.trim() === "") return null;
  const parsed = Number(value);
  return Number.isFinite(parsed) && parsed >= 0 ? parsed : null;
}

function legFromPrevious(previous: MapPoint, point: MapPoint): Leg {
  const kmFromData = dataNumber(point.distance_from_previous_km);
  const hoursFromData = dataNumber(point.walking_hours_from_previous);
  const km = kmFromData ?? haversineKm(previous, point);
  const hours = hoursFromData ?? km / WALKING_KM_PER_HOUR;
  return { km, hours, fromData: kmFromData !== null, regionJump: km > REGION_JUMP_KM };
}

function formatKm(km: number): string {
  if (km < 0.05) return "no mesmo lugar";
  if (km < 1) return `≈ ${Math.round(km * 1000)} m`;
  return `≈ ${km < 10 ? km.toFixed(1).replace(".", ",") : Math.round(km)} km`;
}

function formatWalkingTime(hours: number): string {
  if (hours < 1 / 60) return "minutos a pé";
  if (hours < 1) return `≈ ${Math.max(1, Math.round(hours * 60))} min a pé`;
  if (hours < WALKING_HOURS_PER_DAY * 1.5) {
    const rounded = Math.round(hours * 2) / 2;
    return `≈ ${String(rounded).replace(".", ",")} h a pé`;
  }
  const days = hours / WALKING_HOURS_PER_DAY;
  return `≈ ${days < 10 ? days.toFixed(1).replace(".", ",") : Math.round(days)} dias a pé`;
}

// ---------------------------------------------------------------------------
// Base de atlas: a base ÚNICA compartilhada (atlas-base.tsx), a mesma do
// atlas por épocas e do modo edição — não há mais uma segunda base desenhada
// aqui. O modo "narrative" preserva o comportamento deste mapa: nomes de
// região/rio por faixa de zoom; relevo e então/hoje são camadas ligáveis.
// ---------------------------------------------------------------------------
function SharedAtlasBase({
  relief,
  modern,
  zoom,
}: {
  relief: boolean;
  modern: boolean;
  zoom: number;
}) {
  const map = useMap();
  const handleRef = useRef<AtlasBaseHandle | null>(null);
  const reliefRef = useRef(relief);
  reliefRef.current = relief;
  const modernRef = useRef(modern);
  modernRef.current = modern;

  useEffect(() => {
    const handle = addAtlasBase(L, map, {
      labelMode: "narrative",
      reliefVisible: reliefRef.current,
      modernOpacity: 0.85,
    });
    handle.setZoom(map.getZoom());
    handle.setModernLayerVisible(modernRef.current);
    handleRef.current = handle;
    return () => {
      handle.remove();
      handleRef.current = null;
    };
  }, [map]);

  useEffect(() => { handleRef.current?.setReliefVisible(relief); }, [relief]);
  useEffect(() => { handleRef.current?.setModernLayerVisible(modern); }, [modern]);
  useEffect(() => { handleRef.current?.setZoom(zoom); }, [zoom]);
  return null;
}

function ZoomWatcher({ onZoom }: { onZoom: (zoom: number) => void }) {
  const map = useMapEvents({ zoomend: () => onZoom(map.getZoom()) });
  useEffect(() => {
    onZoom(map.getZoom());
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [map]);
  return null;
}

const cityPlanColors: Record<string, string> = { muralha: "#7c2d12", bairro: "#b7791f", templo: "#92400e", palacio: "#6d28d9", agua: "#0369a1", vale: "#4d7c0f", discutida: "#be123c" };

/**
 * Reconhece a cidade com planta de uma etapa do estudo, qualquer que seja
 * ela em CITY_PLANS (não só Jerusalém): nome normalizado (sem acentos, sem
 * caixa), variantes óbvias (grafia antiga/inglesa, pt-PT) e, como reserva,
 * proximidade das coordenadas do centro da planta — assim "Templo de
 * Jerusalém", "Jerusalem" e um marco dentro da cidade acendem a planta.
 */
function normalizePlaceName(value: string): string {
  return value
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLocaleLowerCase("pt-BR")
    .replace(/[^a-z0-9]+/g, " ")
    .trim()
    .replace(/\s+/g, " ");
}

/** Variante normalizada -> nome normalizado como consta em CITY_PLANS. */
const CITY_NAME_ALIASES: Record<string, string> = {
  babylon: "babilonia", babilonia: "babilonia",
  nineveh: "ninive", ephesus: "efeso", corinth: "corinto",
  athens: "atenas", rome: "roma", damascus: "damasco",
  tyre: "tiro", sidon: "sidom", ashkelon: "ascalom", ascalon: "ascalom",
  hebron: "hebrom", bethlehem: "belem", nazareth: "nazare",
  capernaum: "cafarnaum", jericho: "jerico", shechem: "siquem",
  caesarea: "cesareia", antioch: "antioquia", tarsus: "tarso",
  sardis: "sardes", pergamum: "pergamo", laodicea: "laodiceia",
  philadelphia: "filadelfia", smyrna: "esmirna", thebes: "tebas",
  memphis: "menfis", byblos: "biblos", ugarit: "ugarite",
  lachish: "laquis", megiddo: "megido", hazor: "hazor",
  "beth shean": "bete sea", bethshean: "bete sea",
  joppa: "jope", jaffa: "jope",
};

/** Troca variantes por palavras inteiras, também dentro de frases
 * ("Templo de Babylon" -> "templo de babilonia"). */
function canonicalPlaceName(normalized: string): string {
  let result = ` ${normalized} `;
  for (const [alias, canonical] of Object.entries(CITY_NAME_ALIASES)) {
    result = result.split(` ${alias} `).join(` ${canonical} `);
  }
  return result.trim();
}

/** Cidades com planta, uma vez cada, no nome canônico de CITY_PLANS. */
const CITIES_WITH_PLANS: string[] = [...new Set(CITY_PLANS.map((plan) => plan.city))];

/** A frase `haystack` contém `needle` como palavras inteiras? */
function containsPhrase(haystack: string, needle: string): boolean {
  return needle.length >= 3 && ` ${haystack} `.includes(` ${needle} `);
}

function cityWithPlanForStage(point: MapPoint): string | null {
  const stageName = canonicalPlaceName(normalizePlaceName(point.name));
  // Nome: igual, contido na etapa ("Templo de Jerusalém") ou contendo a
  // etapa ("Antioquia" para a planta "Antioquia da Síria"). Vence a
  // correspondência mais longa, para "Cesareia Marítima" não cair em
  // outra "Cesareia" mais curta se ambas tiverem planta.
  let best: { city: string; score: number } | null = null;
  for (const city of CITIES_WITH_PLANS) {
    const cityName = canonicalPlaceName(normalizePlaceName(city));
    const score = stageName === cityName
      ? cityName.length + 100
      : containsPhrase(stageName, cityName)
        ? cityName.length
        : containsPhrase(cityName, stageName)
          ? stageName.length
          : 0;
    if (score > 0 && (!best || score > best.score)) best = { city, score };
  }
  if (best) return best.city;
  // Reserva por coordenadas: marco dentro da cidade (ex.: Gólgota) cuja
  // etapa não traz o nome dela. Só bem perto do centro da planta, para
  // uma cidade vizinha sem planta não herdar a planta da outra.
  let nearest: { city: string; km: number } | null = null;
  for (const plan of CITY_PLANS) {
    const km = haversineKm(point, {
      latitude: plan.center[0], longitude: plan.center[1],
    } as MapPoint);
    if (km <= 3 && (!nearest || km < nearest.km)) nearest = { city: plan.city, km };
  }
  return nearest?.city ?? null;
}

function FlyToCityPlan({ plan, nonce }: { plan: CityPlan | null; nonce: number }) {
  const map = useMap();
  useEffect(() => {
    // nonce 0 = planta ligada por padrão num estudo de rota: desenha sem
    // sequestrar o enquadramento geral das etapas.
    if (plan && nonce > 0) map.flyTo(plan.center, plan.zoom);
  }, [map, plan, nonce]);
  return null;
}

/** Limites que incluem a área tracejada inteira, não só o centro visual. */
function boundsForPoints(points: MapPoint[]): [number, number][] {
  return points.flatMap((point) => {
    const radiusM = uncertaintyRadiusM(point);
    if (!radiusM) return [[point.latitude, point.longitude] as [number, number]];
    const latDelta = radiusM / 111_320;
    const lngDelta = radiusM / (111_320 * Math.max(0.2, Math.cos((point.latitude * Math.PI) / 180)));
    return [
      [point.latitude - latDelta, point.longitude - lngDelta] as [number, number],
      [point.latitude + latDelta, point.longitude + lngDelta] as [number, number],
    ];
  });
}

function FitStages({ points }: { points: MapPoint[] }) {
  const map = useMap();
  const fittedFor = useRef<string>("");
  useEffect(() => {
    const key = points.map((point) => `${point.id}:${uncertaintyRadiusM(point)}`).join("|");
    if (!points.length || fittedFor.current === key) return;
    fittedFor.current = key;
    map.fitBounds(boundsForPoints(points), { padding: [36, 36], maxZoom: 10 });
  }, [map, points]);
  return null;
}

/** Ao trocar de etapa (clique, anterior/seguinte ou seleção vinda do texto), leva o mapa até ela. */
function FocusStage({
  point,
  previous,
  leg,
  nonce,
}: {
  point: MapPoint;
  previous: MapPoint | null;
  leg: Leg | null;
  nonce: number;
}) {
  const map = useMap();
  useEffect(() => {
    if (nonce === 0) return; // montagem: quem enquadra é o FitStages
    if (previous && leg?.regionJump) {
      // Salto de região: mostra a origem e o destino para o deslocamento ser sentido.
      map.flyToBounds(
        [
          [previous.latitude, previous.longitude],
          [point.latitude, point.longitude],
        ],
        { padding: [48, 48], maxZoom: 9, duration: 0.7 },
      );
      return;
    }
    if (uncertaintyRadiusM(point) >= 10_000) {
      // Área possível ampla (ex.: Beer-Laai-Roi, 35 km): enquadra o círculo
      // inteiro em vez de voar para o centro como se fosse ponto exato.
      map.flyToBounds(boundsForPoints([point]), {
        padding: [42, 42],
        maxZoom: 10,
        duration: 0.6,
      });
      return;
    }
    const targetZoom =
      point.location_confidence === "symbolic"
        ? 9
        : point.location_confidence === "disputed"
          ? 11
          : point.location_confidence === "approximate"
            ? 12
            : 13;
    map.flyTo([point.latitude, point.longitude], Math.max(map.getZoom(), targetZoom), {
      duration: 0.6,
    });
    // Só reage à troca de etapa (nonce), não a cada render.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [map, nonce]);
  return null;
}

export type BibleMapLeafletProps = {
  routeData: BiblicalRoute;
  /** Etapa selecionada vinda de fora (ex.: clique numa referência do estudo). */
  selectedPointId?: string | null;
  /** Avisa quem monta o mapa quando o leitor troca de etapa aqui dentro. */
  onSelectPoint?: (point: MapPoint) => void;
};

export function BibleMapLeaflet({ routeData, selectedPointId, onSelectPoint }: BibleMapLeafletProps) {
  const hasVisitOrder = (routeData.points ?? []).some(
    (point) => Number.isInteger(point.visit_order) && Number(point.visit_order) > 0,
  );
  const stages = useMemo(() => {
    const points = routeData.points ?? [];
    // Com visit_order, é itinerário e a ordem é a do texto. Sem visit_order,
    // é mapa de contexto: o lugar da narrativa abre selecionado e âncoras de
    // orientação vêm depois, sem virar paradas de uma rota que o texto não diz.
    const contextRank = (point: MapPoint) =>
      point.geographic_role === "narrative_setting" ? 0 : 1;
    return points
      .map((point, index) => ({ point, index }))
      .sort((a, b) => {
        const orderA = Number.isInteger(a.point.visit_order) ? Number(a.point.visit_order) : null;
        const orderB = Number.isInteger(b.point.visit_order) ? Number(b.point.visit_order) : null;
        if (orderA !== null && orderB !== null) return orderA - orderB || a.index - b.index;
        if (orderA !== null) return -1;
        if (orderB !== null) return 1;
        if (!hasVisitOrder) {
          return contextRank(a.point) - contextRank(b.point) || a.index - b.index;
        }
        return a.index - b.index;
      })
      .map(({ point }) => point);
  }, [routeData.points, hasVisitOrder]);

  const legs = useMemo(
    () =>
      hasVisitOrder
        ? stages.map((point, index) =>
            index === 0 ? null : legFromPrevious(stages[index - 1], point),
          )
        : stages.map(() => null),
    [stages, hasVisitOrder],
  );

  const [selectedIndex, setSelectedIndex] = useState(0);
  const [focusNonce, setFocusNonce] = useState(0);
  // Padrão pedido pelo Lucas: as três camadas ligadas ao abrir o estudo.
  const [layers, setLayers] = useState({ relief: true, route: true, modern: true });
  // Planta de qualquer cidade com planta em CITY_PLANS que apareça como
  // etapa. Se o estudo passar por mais de uma, a planta mostrada é a da
  // etapa selecionada; em etapa sem planta, fica a primeira do estudo
  // (desenhada no lugar dela, sem sequestrar o enquadramento da rota).
  const stageCities = useMemo(() => stages.map(cityWithPlanForStage), [stages]);
  const planCities = useMemo(
    () => [...new Set(stageCities.filter((city): city is string => Boolean(city)))],
    [stageCities],
  );
  const safeSelectedIndex = stages.length
    ? Math.min(selectedIndex, stages.length - 1)
    : 0;
  const selectedStageCity = stageCities[safeSelectedIndex] ?? null;
  // Em mapa de contexto, âncora com planta (ex.: Berseba) não desenha a
  // planta por cima do mapa regional; ela só aparece ao selecionar a âncora.
  const activePlanCity =
    selectedStageCity ?? (hasVisitOrder ? (planCities[0] ?? null) : null);
  const cityPlans = useMemo(
    () => (activePlanCity ? cityPlansForCity(activePlanCity) : []),
    [activePlanCity],
  );
  // No estudo, só a planta do período do estudo — sem seletor de época;
  // comparar plantas de épocas diferentes é papel do atlas da linha do tempo.
  const suggestedPlan = useMemo(
    () => suggestCityPlan(cityPlans, `${routeData.title} ${routeData.period} ${routeData.description}`),
    [cityPlans, routeData.title, routeData.period, routeData.description],
  );
  // Planta ligada por padrão (só existe quando há cidade com planta).
  // O voo inicial só acontece em estudo focado na cidade; em estudo de
  // rota ela já vem desenhada, mas quem enquadra é o FitStages.
  const [cityPlanOn, setCityPlanOn] = useState(true);
  const cityPlan = suggestedPlan?.plan ?? null;
  const cityFocusedStudy =
    stages.length > 0 &&
    cityPlan !== null &&
    stages.every(
      (point) =>
        Math.abs(point.latitude - cityPlan.center[0]) < 0.08 &&
        Math.abs(point.longitude - cityPlan.center[1]) < 0.08,
    );
  const [cityPlanFlyNonce, setCityPlanFlyNonce] = useState(cityFocusedStudy ? 1 : 0);
  // Ao selecionar uma etapa de outra cidade com planta, a planta troca e
  // o mapa voa para ela (o FlyToCityPlan roda depois do FocusStage e
  // enquadra a planta). Trocar de etapa dentro da mesma cidade, ou para
  // etapa sem planta, não mexe no voo: quem enquadra é o FocusStage.
  const cityPlanOnRef = useRef(cityPlanOn);
  cityPlanOnRef.current = cityPlanOn;
  const previousPlanCityRef = useRef<string | null | undefined>(undefined);
  useEffect(() => {
    const previousCity = previousPlanCityRef.current;
    previousPlanCityRef.current = activePlanCity;
    if (
      previousCity !== undefined &&
      activePlanCity &&
      activePlanCity !== previousCity &&
      cityPlanOnRef.current
    ) {
      setCityPlanFlyNonce((nonce) => nonce + 1);
    }
  }, [activePlanCity]);
  const [mapZoom, setMapZoom] = useState(7);
  const selectedIndexRef = useRef(0);
  selectedIndexRef.current = selectedIndex;

  // Seleção vinda do texto (study-view). Não chama onSelectPoint: evita eco.
  useEffect(() => {
    if (!selectedPointId) return;
    const index = stages.findIndex((point) => point.id === selectedPointId);
    if (index >= 0 && index !== selectedIndexRef.current) {
      setSelectedIndex(index);
      setFocusNonce((nonce) => nonce + 1);
    }
  }, [selectedPointId, stages]);

  if (!stages.length) return <p className="notice">Não há coordenadas verificadas para exibir.</p>;

  const safeIndex = Math.min(selectedIndex, stages.length - 1);
  const selected = stages[safeIndex];
  const selectedLeg = legs[safeIndex];
  const previous = hasVisitOrder && safeIndex > 0 ? stages[safeIndex - 1] : null;
  const displayNumber = (point: MapPoint, index: number) =>
    Number.isInteger(point.visit_order) && Number(point.visit_order) > 0
      ? Number(point.visit_order)
      : hasVisitOrder
        ? index + 1
        : "•";
  const contextRoleLabel = (point: MapPoint) =>
    point.geographic_role === "narrative_setting"
      ? "lugar da narrativa"
      : point.geographic_role === "historical_reference"
        ? "âncora de orientação"
        : "referência no mapa";

  const selectStage = (index: number) => {
    const clamped = Math.max(0, Math.min(stages.length - 1, index));
    setSelectedIndex(clamped);
    setFocusNonce((nonce) => nonce + 1);
    onSelectPoint?.(stages[clamped]);
  };

  const toggleLayer = (layer: keyof typeof layers) =>
    setLayers((current) => ({ ...current, [layer]: !current[layer] }));

  return (
    <div className="map-section narrative-map">
      {/* Título e descrição do mapa aparecem uma vez só, aqui no componente
          do mapa — quem monta a página não os repete acima. */}
      <div className="map-caption">
        <strong>{routeData.title}</strong>
        <span>{routeData.period}</span>
        {routeData.description && routeData.description.trim() !== routeData.title.trim() && (
          <p>{routeData.description}</p>
        )}
      </div>

      <div className="narrative-map-layout">
        <aside
          className="narrative-map-stages"
          aria-label={hasVisitOrder ? "Etapas na ordem do texto" : "Lugares e âncoras no mapa"}
        >
          <h4 className="narrative-map-heading">
            {hasVisitOrder ? "Etapas na ordem do texto" : "Lugares e âncoras no mapa"}
          </h4>
          <ol className="narrative-map-stage-list">
            {stages.map((point, index) => {
              const leg = legs[index];
              return (
                <li key={point.id}>
                  <button
                    type="button"
                    className={`narrative-map-stage${index === safeIndex ? " is-active" : ""}`}
                    aria-current={
                      index === safeIndex ? (hasVisitOrder ? "step" : true) : undefined
                    }
                    onClick={() => selectStage(index)}
                  >
                    <span
                      className={`narrative-map-stage-number confidence-${point.location_confidence}`}
                      aria-hidden="true"
                    >
                      {displayNumber(point, index)}
                    </span>
                    <span className="narrative-map-stage-text">
                      <strong>{point.name}</strong>
                      <small>
                        {point.passage &&
                        point.passage.toLocaleLowerCase("pt-BR") !==
                          contextRoleLabel(point).toLocaleLowerCase("pt-BR")
                          ? `${point.passage} · `
                          : ""}
                        {!hasVisitOrder
                          ? contextRoleLabel(point)
                          : index === 0
                            ? "primeira etapa"
                            : leg
                              ? `${formatKm(leg.km)} · ${formatWalkingTime(leg.hours)}`
                              : ""}
                      </small>
                      {leg?.regionJump && (
                        <small className="narrative-map-jump-badge">
                          Salto de região{previous && index > 0 ? `: ${stages[index - 1].name} → ${point.name}` : ""}
                        </small>
                      )}
                      {point.location_confidence !== "high" && (
                        <small className={`narrative-map-confidence confidence-${point.location_confidence}`}>
                          {confidenceLabels[point.location_confidence]}
                        </small>
                      )}
                    </span>
                  </button>
                </li>
              );
            })}
          </ol>

          <div className="narrative-map-nav">
            <button type="button" disabled={safeIndex === 0} onClick={() => selectStage(safeIndex - 1)}>
              ← Anterior
            </button>
            <span aria-live="polite">
              {safeIndex + 1} de {stages.length}
            </span>
            <button
              type="button"
              disabled={safeIndex === stages.length - 1}
              onClick={() => selectStage(safeIndex + 1)}
            >
              Seguinte →
            </button>
          </div>

          <fieldset className="narrative-map-layers">
            <legend className="narrative-map-heading">Camadas</legend>
            <label>
              <input
                type="checkbox"
                checked={layers.relief}
                onChange={() => toggleLayer("relief")}
              />
              <span>
                Relevo sombreado
                <small>Relevo contínuo do regional à cidade, com véu de atlas sobre a base desenhada.</small>
              </span>
            </label>
            {hasVisitOrder && stages.length > 1 && (
              <label>
                <input
                  type="checkbox"
                  checked={layers.route}
                  onChange={() => toggleLayer("route")}
                />
                <span>
                  Linha das etapas
                  <small>Ordem dos acontecimentos — não é o traçado de uma estrada.</small>
                </span>
              </label>
            )}
            <label>
              <input
                type="checkbox"
                checked={layers.modern}
                onChange={() => toggleLayer("modern")}
              />
              <span>
                Então / hoje
                <small>Ruas e nomes atuais sobre o cenário antigo, para comparar.</small>
              </span>
            </label>
            {cityPlan && (
              <label>
                <input
                  type="checkbox"
                  checked={cityPlanOn}
                  onChange={() => {
                    if (!cityPlanOn) setCityPlanFlyNonce((nonce) => nonce + 1);
                    setCityPlanOn((value) => !value);
                  }}
                />
                <span>
                  Planta da cidade nesta época
                  <small>
                    {cityPlan.city} desenhada como nas Bíblias de estudo: muralhas, bairros e marcos do período do estudo, com o discutido marcado.
                    {planCities.length > 1
                      ? ` Este estudo passa por ${planCities.join(", ")} — a planta mostrada é a da etapa selecionada.`
                      : ""}
                  </small>
                </span>
              </label>
            )}
          </fieldset>
        </aside>

        <div className="narrative-map-main">
          <div className="map-frame narrative-map-frame">
            <MapContainer
              center={[stages[0].latitude, stages[0].longitude]}
              zoom={7}
              scrollWheelZoom={false}
              touchZoom
              doubleClickZoom
              dragging
              className="leaflet-map"
            >
              <SharedAtlasBase relief={layers.relief} modern={layers.modern} zoom={mapZoom} />
              <ZoomWatcher onZoom={setMapZoom} />
              <FitStages points={stages} />
              <FocusStage point={selected} previous={previous} leg={selectedLeg} nonce={focusNonce} />

              {layers.route && hasVisitOrder && stages.length > 1 && (
                <>
                  <Polyline
                    positions={stages.map(
                      (point) => [point.latitude, point.longitude] as [number, number],
                    )}
                    pathOptions={{ color: "#b7791f", weight: 3.5, dashArray: "8 7", opacity: 0.9 }}
                  />
                  {stages.map((point, index) => {
                    const leg = legs[index];
                    if (index === 0 || !leg || leg.km < 5) return null;
                    const from = stages[index - 1];
                    return (
                      <CircleMarker
                        key={`segment-${point.id}`}
                        center={[
                          (from.latitude + point.latitude) / 2,
                          (from.longitude + point.longitude) / 2,
                        ]}
                        radius={1}
                        pathOptions={{ opacity: 0, fillOpacity: 0 }}
                        interactive={false}
                      >
                        <Tooltip
                          permanent
                          direction="center"
                          className="narrative-map-segment-label"
                          opacity={1}
                        >
                          {leg.regionJump
                            ? `${formatKm(leg.km)} · salto de região`
                            : formatKm(leg.km)}
                        </Tooltip>
                      </CircleMarker>
                    );
                  })}
                </>
              )}

              {cityPlanOn && cityPlan && (
                <>
                  <FlyToCityPlan plan={cityPlan} nonce={cityPlanFlyNonce} />
                  {cityPlan.areas.map((area) => (
                    <Polygon
                      key={`cityplan-${cityPlan.city}-${cityPlan.eraId}-area-${area.name}`}
                      positions={area.polygon}
                      pathOptions={{
                        color: cityPlanColors[area.kind],
                        weight: area.kind === "muralha" ? 3 : 2,
                        dashArray: area.confidence === "estabelecido" ? undefined : "6 5",
                        fillColor: cityPlanColors[area.kind],
                        fillOpacity: area.kind === "vale" ? 0.1 : 0.22,
                      }}
                    >
                      <Tooltip permanent direction="center" className="era-atlas-territory-label" opacity={1}>
                        {area.name}
                      </Tooltip>
                      <Popup>
                        <strong>{area.name}</strong>
                        <p>Planta esquemática · {CITY_PLAN_CONFIDENCE_LABEL[area.confidence]}</p>
                        <p>{area.note}</p>
                      </Popup>
                    </Polygon>
                  ))}
                  {cityPlan.marks.map((mark) => (
                    <Fragment key={`cityplan-${cityPlan.city}-${cityPlan.eraId}-mark-${mark.name}`}>
                      {mark.confidence !== "estabelecido" && (
                        <Circle
                          center={[mark.lat, mark.lng]}
                          radius={mark.radiusM ?? 150}
                          pathOptions={{ color: "#be123c", weight: 2, dashArray: "5 5", fillColor: "#f43f5e", fillOpacity: 0.15 }}
                        />
                      )}
                      <CircleMarker
                        center={[mark.lat, mark.lng]}
                        radius={5}
                        pathOptions={{
                          color: "#7c2d12", weight: 2,
                          fillColor: mark.confidence === "estabelecido" ? "#7c2d12" : "#fffdf8",
                          fillOpacity: 0.95,
                        }}
                      >
                        <Tooltip permanent direction="right" offset={[8, 0]} className="era-atlas-city-label" opacity={1}>
                          {mark.name}
                        </Tooltip>
                        <Popup>
                          <strong>{mark.name}</strong>
                          <p>{CITY_PLAN_CONFIDENCE_LABEL[mark.confidence]}{mark.confidence !== "estabelecido" ? " — área provável, não ponto exato" : ""}</p>
                          <p>{mark.note}</p>
                        </Popup>
                      </CircleMarker>
                    </Fragment>
                  ))}
                </>
              )}

              {stages.map((point, index) => {
                const isSelected = index === safeIndex;
                const radiusM = uncertaintyRadiusM(point);
                const center: [number, number] = [point.latitude, point.longitude];
                const areaColor =
                  point.location_confidence === "symbolic"
                    ? "#6d5ba8"
                    : point.location_confidence === "disputed"
                      ? "#b03a2e"
                      : "#b7791f";
                return (
                  <Fragment key={point.id}>
                    {radiusM > 0 && (
                      <Circle
                        center={center}
                        radius={radiusM}
                        pathOptions={{
                          color: areaColor,
                          weight: isSelected ? 2.5 : 1.8,
                          dashArray: "6 5",
                          fillColor: areaColor,
                          fillOpacity: isSelected ? 0.22 : 0.13,
                        }}
                        eventHandlers={{ click: () => selectStage(index) }}
                      >
                        {point.location_confidence === "symbolic" && (
                          <Tooltip
                            permanent
                            direction="top"
                            offset={[0, -14]}
                            className="narrative-map-region-label"
                            opacity={1}
                          >
                            {point.name} · região simbólica
                          </Tooltip>
                        )}
                      </Circle>
                    )}
                    {isSelected && (
                      <CircleMarker
                        center={center}
                        radius={21}
                        pathOptions={{ color: "#7c2d12", weight: 2, fillOpacity: 0 }}
                        interactive={false}
                      />
                    )}
                    <CircleMarker
                      center={center}
                      radius={isSelected ? 14 : 12}
                      pathOptions={
                        point.location_confidence === "high"
                          ? {
                              color: "#7c2d12",
                              weight: 2,
                              fillColor: isSelected ? "#7c2d12" : "#f59e0b",
                              fillOpacity: 0.95,
                            }
                          : {
                              // Centro vazado e tracejado: o número orienta a leitura,
                              // mas não afirma um ponto exato dentro da área provável.
                              color: areaColor,
                              weight: 2,
                              dashArray: "3 3",
                              fillColor: isSelected ? areaColor : "#fffdf8",
                              fillOpacity: isSelected ? 0.9 : 0.75,
                            }
                      }
                      eventHandlers={{ click: () => selectStage(index) }}
                    >
                      <Tooltip
                        permanent
                        direction="center"
                        className={`narrative-map-pin-number${point.location_confidence !== "high" && !isSelected ? " is-uncertain" : ""}`}
                        opacity={1}
                      >
                        {displayNumber(point, index)}
                      </Tooltip>
                    </CircleMarker>
                    {isSelected && point.location_confidence !== "symbolic" && (
                      <CircleMarker
                        center={center}
                        radius={1}
                        pathOptions={{ opacity: 0, fillOpacity: 0 }}
                        interactive={false}
                      >
                        <Tooltip
                          permanent
                          direction="top"
                          offset={[0, -18]}
                          className="narrative-map-place-label"
                          opacity={1}
                        >
                          {point.name}
                        </Tooltip>
                      </CircleMarker>
                    )}
                  </Fragment>
                );
              })}
            </MapContainer>
          </div>

          {/* Legenda do leitor: duas frases. Detalhe de planta/fontes fica
              no bloco recolhível abaixo, não na legenda. */}
          <p className="map-warning narrative-map-legend">
            Pino firme é lugar bem estabelecido; área tracejada é localização
            provável ou debatida, não um ponto exato
            {hasVisitOrder && stages.length > 1
              ? ", e a linha liga as etapas na ordem do texto, sem ser estrada"
              : ""}
            .{" "}
            {!hasVisitOrder
              ? "Toque num lugar para ver referência, nota e fontes. Âncoras servem para orientação; não são paradas nem rota."
              : legs.some((leg) => leg && !leg.fromData)
                ? "Distâncias são em linha reta entre as etapas e tempos a pé são estimativas — toque numa etapa para ver versículo, nota e fontes."
                : "Toque numa etapa para ver versículo, nota, distância e fontes."}
          </p>
          {cityPlanOn && cityPlan && (
            <details className="map-warning narrative-map-legend">
              <summary>Planta da cidade: incerteza e fontes</summary>
              <p>
                <strong>{cityPlan.title}</strong> ({cityPlan.periodLabel}). {cityPlan.summary}
                {suggestedPlan && !suggestedPlan.inferred
                  ? " Sem sinal de datação no estudo, é mostrada a planta mais recente disponível; as plantas das demais épocas ficam no atlas da linha do tempo."
                  : ""}{" "}
                Planta esquemática aproximada, baseada em arqueologia publicada —
                tracejado é reconstrução, área rosada é localização discutida.
                Fontes: {cityPlan.sources.join("; ")}.
              </p>
            </details>
          )}
        </div>

        <aside className="narrative-map-panel" aria-label="Detalhes do lugar selecionado" aria-live="polite">
          <h4 className="narrative-map-heading">
            {hasVisitOrder
              ? `Etapa ${displayNumber(selected, safeIndex)} de ${stages.length}`
              : `Lugar ${safeIndex + 1} de ${stages.length} · ${contextRoleLabel(selected)}`}
          </h4>
          <h5 className="narrative-map-panel-title">{selected.name}</h5>
          {(selected.modern_name || selected.modern_region) && (
            <p className="narrative-map-panel-modern">
              Hoje: {[selected.modern_name, selected.modern_region].filter(Boolean).join(" · ")}
            </p>
          )}
          <p className="narrative-map-badges">
            <span className={`narrative-map-badge confidence-${selected.location_confidence}`}>
              {confidenceLabels[selected.location_confidence]}
            </span>
            {selected.passage && <span className="narrative-map-badge">{selected.passage}</span>}
          </p>

          {selected.verse_text ? (
            <blockquote className="narrative-map-verse">
              {selected.verse_text}
              {selected.passage && <cite>{selected.passage}</cite>}
            </blockquote>
          ) : selected.passage ? (
            <p className="narrative-map-verse narrative-map-verse-reference">
              {hasVisitOrder ? "Referência da etapa" : "Referência do lugar"}: <strong>{selected.passage}</strong>
            </p>
          ) : null}

          {selected.note && <p className="narrative-map-panel-note">{selected.note}</p>}

          {selectedLeg && previous ? (
            <p className="narrative-map-panel-distance">
              {selectedLeg.regionJump ? (
                <>
                  <strong>Salto de região:</strong> de {previous.name} para {selected.name},{" "}
                  {formatKm(selectedLeg.km)} — {formatWalkingTime(selectedLeg.hours)}.
                  A narrativa muda de região entre estas etapas.
                </>
              ) : (
                <>
                  <strong>Da etapa anterior</strong> ({previous.name}): {formatKm(selectedLeg.km)},{" "}
                  {formatWalkingTime(selectedLeg.hours)}.
                </>
              )}
              {!selectedLeg.fromData && (
                <small> Distância em linha reta; tempo estimado a pé.</small>
              )}
            </p>
          ) : hasVisitOrder ? (
            <p className="narrative-map-panel-distance">Primeira etapa da narrativa.</p>
          ) : (
            <p className="narrative-map-panel-distance">
              Mapa de contexto: este lugar situa a narrativa; âncoras ao redor
              ajudam a se orientar e não afirmam uma rota.
            </p>
          )}

          {selected.location_confidence !== "high" && (
            <p className="narrative-map-panel-uncertainty">
              {selected.location_confidence === "symbolic"
                ? "O marcador indica uma região simbólica, não um local que se possa apontar no terreno."
                : `A área tracejada (raio de ${formatKm(uncertaintyRadiusM(selected) / 1000)}) mostra onde o lugar provavelmente ficava. O centro é apenas referência visual — não é um ponto exato.`}
            </p>
          )}

          {selected.identification_basis && basisLabels[selected.identification_basis] && (
            <p className="narrative-map-panel-basis">
              <strong>Base da identificação:</strong>{" "}
              {basisLabels[selected.identification_basis]}
              {selected.identification_basis === "religious_tradition" ||
              selected.identification_basis === "local_tradition"
                ? " — tradição é registrada como tradição, sem autoridade arqueológica emprestada."
                : ""}
            </p>
          )}

          {selected.sources && selected.sources.length > 0 && (
            <div className="map-source-list narrative-map-sources">
              <strong>Fontes e identificação</strong>
              <ul>
                {selected.sources.map((source) => (
                  <li key={source.url}>
                    <a href={source.url} target="_blank" rel="noreferrer">
                      {source.label}
                    </a>
                    {source.note && <small> — {source.note}</small>}
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="narrative-map-nav">
            <button type="button" disabled={safeIndex === 0} onClick={() => selectStage(safeIndex - 1)}>
              ← Anterior
            </button>
            <button
              type="button"
              disabled={safeIndex === stages.length - 1}
              onClick={() => selectStage(safeIndex + 1)}
            >
              Seguinte →
            </button>
          </div>
        </aside>
      </div>
    </div>
  );
}
