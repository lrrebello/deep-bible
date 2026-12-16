/**
 * Plantas esquemáticas de cidades antigas por época (começando por Jerusalém).
 *
 * Como nos mapas das Bíblias de estudo: muralhas e bairros como polígonos
 * esquemáticos sobre as coordenadas reais, marcos com selo de confiança e
 * áreas discutidas como área provável — nunca precisão falsa. O desenho é
 * uma reconstrução aproximada a partir da arqueologia publicada e das fontes
 * antigas (Josefo para o século I); trechos sem evidência são rotulados
 * como conjecturais. Extensível: outra cidade = nova entrada em CITY_PLANS.
 */

export type CityPlanConfidence = "estabelecido" | "provavel" | "discutido";

export type CityPlanArea = {
  name: string;
  kind: "muralha" | "bairro" | "templo" | "palacio" | "agua" | "vale" | "discutida";
  polygon: [number, number][];
  confidence: CityPlanConfidence;
  note: string;
};

export type CityPlanMark = {
  name: string;
  lat: number;
  lng: number;
  confidence: CityPlanConfidence;
  note: string;
  /** Raio da área provável (m) quando a localização é discutida. */
  radiusM?: number;
};

export type CityPlan = {
  city: string;
  eraId: string; // id da época do atlas (eras.py)
  title: string;
  periodLabel: string;
  summary: string;
  center: [number, number];
  zoom: number;
  areas: CityPlanArea[];
  marks: CityPlanMark[];
  sources: string[];
};

const SOURCES = [
  "Escavações da Cidade de Davi e do Ofel (Kenyon; Shiloh; Reich & Shukron; Mazar) — extensão e datações debatidas",
  "Muralha Larga e túnel de Ezequias (séc. VIII a.C.), achados expostos no Bairro Judeu e em Siloé",
  "Josefo, Guerra dos Judeus 5 — descrição das três muralhas e dos bairros no séc. I d.C.",
  "Modelo da Jerusalém do Segundo Templo (Avi-Yonah, Museu de Israel) como referência de conjunto",
];

export const CITY_PLANS: CityPlan[] = [
  {
    city: "Jerusalém",
    eraId: "monarquia-unida",
    title: "Jerusalém de Davi e Salomão",
    periodLabel: "c. 1000–930 a.C. (reconstrução discutida)",
    summary:
      "Cidade pequena na crista oriental: Cidade de Davi ao sul, Ofel e a área do templo/palácio ao norte, fonte de Giom no vale do Cedrom. A extensão exata e as construções de Salomão são debatidas entre arqueólogos.",
    center: [31.7755, 35.2345],
    zoom: 15,
    areas: [
      { name: "Cidade de Davi", kind: "bairro", confidence: "provavel",
        polygon: [[31.7765,35.2338],[31.7768,35.2362],[31.7725,35.2368],[31.7698,35.2352],[31.7715,35.2335]],
        note: "Núcleo antigo sobre a crista entre o Cedrom e o Tiropeão; muralha da época é conjectural." },
      { name: "Ofel e área do templo/palácio", kind: "templo", confidence: "discutido",
        polygon: [[31.7795,35.2338],[31.7798,35.2365],[31.7768,35.2362],[31.7765,35.2338]],
        note: "Templo e palácio de Salomão (1Rs 6–7) sem escavação direta; forma e extensão conjecturais." },
      { name: "Vale do Cedrom", kind: "vale", confidence: "estabelecido",
        polygon: [[31.7805,35.2375],[31.7805,35.2400],[31.7680,35.2385],[31.7680,35.2368]],
        note: "Vale a leste da cidade, com a fonte de Giom." },
    ],
    marks: [
      { name: "Fonte de Giom", lat: 31.7735, lng: 35.2370, confidence: "estabelecido", note: "Principal fonte de água da cidade antiga." },
      { name: "Estrutura de Pedras Escalonadas", lat: 31.7748, lng: 35.2358, confidence: "discutido", radiusM: 90, note: "Sustentação de grande edifício; datação e identificação (palácio de Davi?) debatidas." },
    ],
    sources: SOURCES,
  },
  {
    city: "Jerusalém",
    eraId: "reinos-divididos",
    title: "Jerusalém dos reis de Judá (Ezequias)",
    periodLabel: "séc. VIII a.C., antes de 701 a.C.",
    summary:
      "A cidade cresce para a colina ocidental: a Muralha Larga de Ezequias protege o bairro novo, e o túnel leva a água de Giom ao tanque de Siloé dentro das muralhas.",
    center: [31.7760, 35.2325],
    zoom: 15,
    areas: [
      { name: "Cidade murada (traçado aproximado)", kind: "muralha", confidence: "provavel",
        polygon: [[31.7798,35.2305],[31.7798,35.2365],[31.7768,35.2368],[31.7698,35.2352],[31.7705,35.2300],[31.7745,35.2288]],
        note: "Traçado reconstruído; só trechos foram escavados (Muralha Larga no Bairro Judeu)." },
      { name: "Bairro da colina ocidental (Misné)", kind: "bairro", confidence: "provavel",
        polygon: [[31.7790,35.2288],[31.7790,35.2330],[31.7735,35.2332],[31.7720,35.2295]],
        note: "Expansão do séc. VIII a.C., talvez com refugiados do reino do Norte." },
      { name: "Cidade de Davi e Ofel", kind: "bairro", confidence: "provavel",
        polygon: [[31.7798,35.2338],[31.7798,35.2365],[31.7698,35.2352],[31.7715,35.2335]],
        note: "Núcleo antigo, templo e palácio real." },
    ],
    marks: [
      { name: "Muralha Larga", lat: 31.7770, lng: 35.2310, confidence: "estabelecido", note: "Trecho de ~7 m de largura exposto; ligado à preparação de Ezequias (2Cr 32:5)." },
      { name: "Fonte de Giom", lat: 31.7735, lng: 35.2370, confidence: "estabelecido", note: "Entrada do túnel de Ezequias." },
      { name: "Tanque de Siloé", lat: 31.7690, lng: 35.2350, confidence: "estabelecido", note: "Saída do túnel, dentro da área murada." },
      { name: "Túmulos de Siloé (outro lado do Cedrom)", lat: 31.7725, lng: 35.2385, confidence: "provavel", radiusM: 120, note: "Necrópole de elite do período do Primeiro Templo." },
    ],
    sources: SOURCES,
  },
  {
    city: "Jerusalém",
    eraId: "helenistico",
    title: "Jerusalém do Segundo Templo (antes de Herodes)",
    periodLabel: "período persa–hasmoneu, séc. V–I a.C.",
    summary:
      "Depois do exílio a cidade se recompõe menor, em torno do templo reconstruído; no período hasmoneu volta a ocupar a colina ocidental. Traçados deste período são especialmente aproximados.",
    center: [31.7765, 35.2325],
    zoom: 15,
    areas: [
      { name: "Cidade murada (traçado aproximado)", kind: "muralha", confidence: "discutido",
        polygon: [[31.7798,35.2298],[31.7798,35.2365],[31.7705,35.2350],[31.7715,35.2298]],
        note: "Muralhas de Neemias e hasmoneias: extensão debatida (minimalistas × maximalistas)." },
      { name: "Área do templo", kind: "templo", confidence: "provavel",
        polygon: [[31.7798,35.2338],[31.7798,35.2368],[31.7765,35.2365],[31.7765,35.2338]],
        note: "Segundo Templo, menor que a plataforma herodiana posterior." },
    ],
    marks: [
      { name: "Tanque de Siloé", lat: 31.7690, lng: 35.2350, confidence: "estabelecido", note: "Continua em uso." },
      { name: "Acra (fortaleza selêucida)", lat: 31.7755, lng: 35.2355, confidence: "discutido", radiusM: 180, note: "Localização debatida entre Ofel e Cidade de Davi." },
    ],
    sources: SOURCES,
  },
  {
    city: "Jerusalém",
    eraId: "romano-nt",
    title: "Jerusalém de Herodes e do século I",
    periodLabel: "c. 20 a.C.–70 d.C.",
    summary:
      "A cidade no auge: plataforma do templo ampliada por Herodes, cidade alta a oeste com o palácio real, fortaleza Antônia ao norte do templo, Betesda, Siloé e o bairro novo (Bezeta) ao norte. É a Jerusalém dos evangelhos e de Atos.",
    center: [31.7775, 35.2320],
    zoom: 15,
    areas: [
      { name: "Plataforma do templo (Herodes)", kind: "templo", confidence: "estabelecido",
        polygon: [[31.7803,35.2338],[31.7803,35.2378],[31.7762,35.2375],[31.7762,35.2338]],
        note: "Muros de contenção herodianos ainda visíveis (Muro Ocidental)." },
      { name: "Cidade alta (oeste)", kind: "bairro", confidence: "provavel",
        polygon: [[31.7795,35.2278],[31.7795,35.2330],[31.7740,35.2332],[31.7735,35.2285]],
        note: "Casas da elite e palácio de Herodes; escavações no Bairro Judeu/Armenio." },
      { name: "Cidade baixa e Cidade de Davi", kind: "bairro", confidence: "provavel",
        polygon: [[31.7762,35.2330],[31.7762,35.2365],[31.7690,35.2350],[31.7705,35.2315]],
        note: "Bairros populares na encosta e no núcleo antigo." },
      { name: "Bezeta — cidade nova (norte)", kind: "bairro", confidence: "discutido",
        polygon: [[31.7835,35.2295],[31.7835,35.2360],[31.7803,35.2360],[31.7803,35.2305]],
        note: "Bairro ao norte, cercado pela terceira muralha (Agripa I); traçado debatido." },
      { name: "Primeira e segunda muralhas (traçado aproximado)", kind: "muralha", confidence: "discutido",
        polygon: [[31.7803,35.2280],[31.7808,35.2338],[31.7762,35.2375],[31.7690,35.2350],[31.7710,35.2282]],
        note: "Descrição de Josefo; a segunda muralha quase não deixou vestígios localizados." },
    ],
    marks: [
      { name: "Fortaleza Antônia", lat: 31.7806, lng: 35.2342, confidence: "provavel", radiusM: 110, note: "No canto noroeste da plataforma do templo; forma exata debatida." },
      { name: "Tanques de Betesda", lat: 31.7816, lng: 35.2356, confidence: "estabelecido", note: "Complexo de piscinas ao norte do templo (Jo 5)." },
      { name: "Palácio de Herodes", lat: 31.7766, lng: 35.2286, confidence: "provavel", radiusM: 130, note: "Junto às três torres (Hípico, Fasael, Mariamne), lado oeste." },
      { name: "Tanque de Siloé", lat: 31.7690, lng: 35.2350, confidence: "estabelecido", note: "Piscina monumental do séc. I escavada na saída do túnel (Jo 9)." },
      { name: "Gólgota — área discutida", lat: 31.7784, lng: 35.2296, confidence: "discutido", radiusM: 220, note: "Tradição do Santo Sepulcro fora da segunda muralha; localização exata debatida — área provável, não ponto." },
      { name: "Vale do Cedrom", lat: 31.7770, lng: 35.2388, confidence: "estabelecido", note: "Entre a cidade e o monte das Oliveiras." },
    ],
    sources: SOURCES,
  },
];

export function cityPlanForEra(eraId: string | null | undefined): CityPlan | null {
  if (!eraId) return null;
  return CITY_PLANS.find((plan) => plan.eraId === eraId) ?? null;
}

export const CITY_PLAN_CONFIDENCE_LABEL: Record<CityPlanConfidence, string> = {
  estabelecido: "bem estabelecido",
  provavel: "provável",
  discutido: "discutido",
};

/** Planta de uma cidade pelo nome (ex.: etapa "Jerusalém" do mapa do estudo). */
export function cityPlansForCity(city: string): CityPlan[] {
  const norm = city.trim().toLocaleLowerCase("pt-BR");
  return CITY_PLANS.filter((plan) => plan.city.toLocaleLowerCase("pt-BR") === norm);
}

/**
 * Escolhe a planta pela datação do estudo quando houver sinal: ano a.C./d.C.
 * ou nomes de época no texto (título/período/descrição). Sem sinal, devolve a
 * planta mais recente com inferred=false, para a legenda declarar isso — no
 * mapa do estudo não há seletor de época (comparar épocas é papel do atlas).
 */
export function suggestCityPlan(
  plans: CityPlan[],
  hintText: string,
): { plan: CityPlan; inferred: boolean } | null {
  if (!plans.length) return null;
  const text = hintText.toLocaleLowerCase("pt-BR");
  const byEra = (eraId: string) => plans.find((plan) => plan.eraId === eraId) ?? null;
  const inferred = (plan: CityPlan | null) =>
    plan ? { plan, inferred: true } : { plan: plans[plans.length - 1], inferred: false };
  const yearMatch = text.match(/(\d{1,4})\s*(a\.c\.|d\.c\.)/);
  if (yearMatch) {
    const year = Number(yearMatch[1]);
    if (yearMatch[2] === "d.c." || year <= 63) return inferred(byEra("romano-nt"));
    if (year >= 930) return inferred(byEra("monarquia-unida"));
    if (year >= 586) return inferred(byEra("reinos-divididos"));
    return inferred(byEra("helenistico"));
  }
  if (/herodes|jesus|cristo|século i|seculo i|novo testamento|romano|antônia|antonia|gólgota|golgota/.test(text)) return inferred(byEra("romano-nt"));
  if (/ezequias|isaías|isaias|muralha larga|reinos divididos|judá|juda/.test(text)) return inferred(byEra("reinos-divididos"));
  if (/davi|salomão|salomao|monarquia unida/.test(text)) return inferred(byEra("monarquia-unida"));
  if (/persa|hasmoneu|helenístic|helenistic|macabeu|esdras|neemias/.test(text)) return inferred(byEra("helenistico"));
  return { plan: plans[plans.length - 1], inferred: false };
}
