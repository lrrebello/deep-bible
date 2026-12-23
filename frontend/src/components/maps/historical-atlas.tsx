"use client";

import type { ReactNode } from "react";

type AtlasKey = "united-monarchy" | "divided-kingdom" | "abraham-journey" | "exodus" | "paul-first-journey";
type Props = { atlasKey: AtlasKey; modernMap?: ReactNode; eventContext?: any };

const atlases = {
  "united-monarchy": {
    title: "A monarquia unida",
    period: "Saul, Davi e Salomão · período da monarquia unida",
    map_type: "territory",
    subtitle: "Do núcleo israelita à expansão política e à esfera de influência atribuída ao reinado de Salomão.",
    references: "2 Samuel 5–10; 1 Crônicas 18–20; 1 Reis 4:21–24",
    note: "A área central representa de modo esquemático o núcleo do reino. A faixa tracejada indica a esfera de influência descrita em 1 Reis 4, que não deve ser confundida com administração direta e uniforme. Os limites exatos são debatidos.",
    legend: [["core","Núcleo do reino"],["tributary","Reinos tributários / esfera de influência"],["neighbor","Povos e reinos vizinhos"]],
  },
  "abraham-journey": {
    title: "As jornadas de Abraão",
    period: "Período patriarcal · cronologia e identificações antigas debatidas",
    map_type: "itinerary",
    subtitle: "Uma visão esquemática do percurso narrado em Gênesis, da Mesopotâmia até Canaã, com a passagem pelo Egito.",
    references: "Gênesis 11:27–32; 12:1–20; 13:1–18",
    note: "Ur é tradicionalmente identificada no sul da Mesopotâmia e Harã no norte. O traçado não representa uma estrada comprovada; as etapas e a localização de alguns lugares antigos são aproximadas.",
    legend: [["route","Percurso narrativo aproximado"],["neighbor","Regiões de referência"]],
  },
  "exodus": {
    title: "O Êxodo e a travessia do mar",
    period: "Saída do Egito e caminho pelo deserto · localização debatida",
    map_type: "itinerary_with_hypotheses",
    subtitle: "O texto descreve a saída do Egito e a travessia das águas; a identificação do corpo d’água e do ponto exato permanece discutida.",
    references: "Êxodo 12–15; Números 33",
    note: "As linhas tracejadas indicam possibilidades gerais discutidas na pesquisa e na tradição, não rotas comprovadas. A expressão hebraica Yam Suph é traduzida de diferentes maneiras; propostas incluem áreas ao norte do golfo de Suez e regiões de lagos/águas rasas. Não há consenso sobre o local exato.",
    legend: [["route","Percurso esquemático"],["hypothesis","Alternativas de localização da travessia"]],
  },
  "paul-first-journey": {
    title: "A primeira viagem missionária de Paulo",
    period: "Atos 13–14 · cronologia aproximada",
    map_type: "itinerary",
    subtitle: "Percurso missionário a partir de Antioquia da Síria, passando por Chipre e cidades da Ásia Menor.",
    references: "Atos 13–14",
    note: "As cidades são identificações geográficas conhecidas, mas a linha é uma conexão didática entre localidades citadas, não a reconstrução de estradas antigas. Distâncias e trajetos marítimos exatos não estão representados em escala.",
    legend: [["route","Sequência de localidades citadas"],["neighbor","Regiões de referência"]],
  },
  "divided-kingdom": {
    title: "Os reinos de Israel e Judá",
    period: "Depois da ruptura do reino unido · monarquia dividida",
    map_type: "territory",
    subtitle: "O reino do Norte (Israel) e o reino do Sul (Judá), com capitais e povos vizinhos.",
    references: "1 Reis 12; 2 Reis 14–17; 2 Crônicas 10–13",
    note: "A divisão é representada de forma didática, não como levantamento cadastral. As fronteiras variaram ao longo dos séculos e foram alteradas por guerras, alianças e expansão assíria. A posição de algumas localidades e linhas de fronteira é aproximada.",
    legend: [["north","Reino do Norte — Israel"],["south","Reino do Sul — Judá"],["neighbor","Povos e reinos vizinhos"]],
  },
} as const;

const CONFIDENCE_LABELS: Record<string, string> = {
  high: "localização bem estabelecida", approximate: "localização aproximada",
  disputed: "localização debatida", symbolic: "representação simbólica",
  biblical: "referência bíblica", historical: "identificação histórica",
  traditional: "tradição antiga",
};
function confidenceLabel(value: any): string {
  return CONFIDENCE_LABELS[String(value ?? "").toLowerCase().trim()] ?? "";
}

export function HistoricalAtlas({ atlasKey, modernMap, eventContext }: Props) {
  const atlas = atlases[atlasKey];
  return <section className="historical-atlas">
    <header className="historical-atlas-heading">
      <div><span className="historical-atlas-kicker">ATLAS BÍBLICO · RECONSTRUÇÃO HISTÓRICA</span><h3>{atlas.title}</h3><p>{atlas.period}</p></div>
      <span className="historical-atlas-reference">{atlas.map_type === "itinerary" || atlas.map_type === "itinerary_with_hypotheses" ? "ESQUEMA" : "NORTE ↑"}</span>
    </header>
    <p className="historical-atlas-subtitle">{eventContext?.event || atlas.subtitle}</p>
    <div className="historical-atlas-frame">
      <svg viewBox="0 0 820 610" role="img" aria-label={atlas.title + ". Mapa esquemático do Levante antigo."}>
        <defs>
          <pattern id="atlas-hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><path d="M0 0V9" stroke="#9b7541" strokeWidth="2" opacity=".55"/></pattern>
          <pattern id="atlas-dots" width="10" height="10" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.5" fill="#9b7541" opacity=".7"/></pattern>
        </defs>
        <rect width="820" height="610" fill="#e9dfc7"/>
        <path d="M0 0H820V610H0Z" fill="#e9dfc7"/>
        <path d="M0 0H270L255 90 270 160 245 230 265 310 235 390 260 470 230 610H0Z" fill="#b9c9c1"/>
        <path d="M270 0L255 90 270 160 245 230 265 310 235 390 260 470 230 610" fill="none" stroke="#728c82" strokeWidth="3"/>
        <path d="M315 30 Q350 90 330 145 T345 250 T330 355 T350 465" fill="none" stroke="#9ab6ae" strokeWidth="15" opacity=".7"/>
        <path d="M510 130 Q490 200 505 265 T490 355" fill="none" stroke="#a2b9ae" strokeWidth="5" opacity=".8"/>
        <path d="M355 290 Q375 330 365 365 T375 420" fill="none" stroke="#8aa89f" strokeWidth="11" opacity=".8"/>
        <path d="M355 290 Q375 330 365 365 T375 420" fill="none" stroke="#e9dfc7" strokeWidth="5"/>
        <path d="M365 430 Q390 455 380 490" fill="none" stroke="#9ab6ae" strokeWidth="8"/>
        <path d="M330 40 Q430 10 535 65 L620 150 590 250 540 310 500 390 455 470 405 520 340 490 300 410 315 320 295 235 315 145Z" fill="#d7c6a3" stroke="#a58d64" strokeWidth="2"/>
        <path d="M620 0H820V610H590L610 510 580 420 615 330 590 250 620 150Z" fill="#d9cdb5" opacity=".7"/>
        <path d="M260 500 Q360 520 470 510 T650 530" fill="none" stroke="#9b8a69" strokeWidth="2" strokeDasharray="5 7"/>
        <text x="90" y="290" className="atlas-water-label" transform="rotate(-90 90 290)">MAR MEDITERRÂNEO</text>
        <text x="705" y="110" className="atlas-region-label">ARÃ / SÍRIA</text>
        <text x="690" y="470" className="atlas-region-label">DESERTO</text>
        <text x="300" y="565" className="atlas-region-label">SINAI</text>
        <text x="430" y="80" className="atlas-region-label">FENÍCIA</text>
        {atlasKey === "paul-first-journey" ? <>
          <path d="M600 180 Q530 220 475 275 T365 350 T275 400" fill="none" stroke="#9b7541" strokeWidth="5" strokeDasharray="9 7" strokeLinecap="round"/>
          <path d="M600 180 Q650 225 615 285 T540 345 T470 390" fill="none" stroke="#9b7541" strokeWidth="5" strokeDasharray="9 7" strokeLinecap="round"/>
          <text x="590" y="95" className="atlas-region-label">ÁSIA MENOR</text><text x="160" y="240" className="atlas-region-label">CHIPRE</text><text x="510" y="480" className="atlas-region-label">MAR MEDITERRÂNEO</text>
          <g className="atlas-city"><circle cx="600" cy="180" r="6"/><text x="612" y="176">Antioquia da Síria</text></g>
          <g className="atlas-city"><circle cx="475" cy="275" r="6"/><text x="487" y="271">Selêucia</text></g>
          <g className="atlas-city"><circle cx="275" cy="400" r="6"/><text x="287" y="396">Salamina</text></g>
          <g className="atlas-city"><circle cx="220" cy="430" r="6"/><text x="232" y="426">Pafos</text></g>
          <g className="atlas-city"><circle cx="365" cy="350" r="6"/><text x="377" y="346">Perge</text></g>
          <g className="atlas-city"><circle cx="470" cy="390" r="6"/><text x="482" y="386">Antioquia da Pisídia</text></g>
          <g className="atlas-city"><circle cx="540" cy="345" r="5"/><text x="552" y="341">Icônio / Listra</text></g>
          
        </> : atlasKey === "abraham-journey" ? <>
          <path d="M470 130 Q430 180 385 220 T340 310 T390 390 T320 470" fill="none" stroke="#9b7541" strokeWidth="5" strokeDasharray="10 7" strokeLinecap="round"/>
          <path d="M470 130 Q430 180 385 220 T340 310 T390 390 T320 470" fill="none" stroke="#fff4d9" strokeWidth="1.5"/>
          <text x="515" y="95" className="atlas-region-label">MESOPOTÂMIA</text><text x="390" y="285" className="atlas-region-label">SÍRIA</text><text x="260" y="430" className="atlas-region-label">EGITO</text><text x="420" y="470" className="atlas-territory-label">CANAÃ</text>
          <g className="atlas-city"><circle cx="470" cy="130" r="6"/><text x="482" y="126">Ur</text></g>
          <g className="atlas-city"><circle cx="425" cy="205" r="6"/><text x="437" y="201">Harã</text></g>
          <text x="390" y="285" className="atlas-region-label">REGIÃO DA SÍRIA</text>
          <g className="atlas-city"><circle cx="390" cy="390" r="6"/><text x="402" y="386">Canaã</text></g>
          <g className="atlas-city"><circle cx="320" cy="470" r="6"/><text x="332" y="466">Egito</text></g>
          <g className="atlas-city"><circle cx="405" cy="420" r="5"/><text x="417" y="436">Betel / Ai</text></g>
          <path d="M320 470 Q350 450 390 390" fill="none" stroke="#9b7541" strokeWidth="4" strokeDasharray="6 6"/>
          
        </> : atlasKey === "exodus" ? <>
          <path d="M220 130 Q310 145 355 220 T390 340 T450 455" fill="none" stroke="#9b7541" strokeWidth="5" strokeDasharray="10 7" strokeLinecap="round"/>
          <path d="M350 280 Q410 260 465 300" fill="none" stroke="#a65c3b" strokeWidth="4" strokeDasharray="7 7"/>
          <path d="M350 280 Q390 330 455 350" fill="none" stroke="#557f91" strokeWidth="4" strokeDasharray="7 7"/>
          <text x="115" y="90" className="atlas-region-label">DELTA DO NILO</text><text x="500" y="145" className="atlas-region-label">CANAÃ</text><text x="500" y="480" className="atlas-region-label">PENÍNSULA DO SINAI</text>
          <path d="M335 250 Q365 290 345 345" fill="none" stroke="#729baf" strokeWidth="18" opacity=".55"/>
          <path d="M335 250 Q365 290 345 345" fill="none" stroke="#e9dfc7" strokeWidth="7"/>
          <g className="atlas-city"><circle cx="220" cy="130" r="6"/><text x="232" y="126">Região de Gósen</text></g>
          <g className="atlas-city"><circle cx="355" cy="220" r="6"/><text x="367" y="216">Etapas iniciais</text></g>
          <g className="atlas-city"><circle cx="350" cy="280" r="7"/><text x="365" y="272">Travessia?</text></g>
          <g className="atlas-city"><circle cx="450" cy="455" r="6"/><text x="462" y="451">Região do Sinai</text></g>
          <text x="455" y="295" className="atlas-region-label">HIPÓTESE A</text><text x="455" y="355" className="atlas-region-label">HIPÓTESE B</text>
          
        </> : atlasKey === "united-monarchy" ? <>
          <path d="M300 190 Q365 150 435 180 L465 255 440 325 465 395 430 460 365 450 330 385 315 300Z" fill="#8da58a" stroke="#3f644d" strokeWidth="4"/>
          <path d="M435 175 Q525 145 620 190 L650 260 600 325 520 300 465 255Z" fill="url(#atlas-hatch)" stroke="#9b7541" strokeWidth="3" strokeDasharray="9 7"/>
          <path d="M330 390 Q400 430 465 395 L520 430 490 500 405 520 340 480Z" fill="url(#atlas-dots)" stroke="#9b7541" strokeWidth="2" strokeDasharray="5 6"/>
          <text x="360" y="255" className="atlas-territory-label">ISRAEL</text><text x="535" y="235" className="atlas-territory-label">ÁREAS DE</text><text x="535" y="255" className="atlas-territory-label">INFLUÊNCIA</text>
          <g className="atlas-city"><circle cx="390" cy="340" r="6"/><text x="402" y="344">Jerusalém</text></g>
          <g className="atlas-city"><circle cx="355" cy="390" r="5"/><text x="275" y="408">Hebrom</text></g>
          <g className="atlas-city"><circle cx="575" cy="205" r="5"/><text x="588" y="209">Damasco</text></g>
          <g className="atlas-city"><circle cx="500" cy="310" r="5"/><text x="512" y="314">Rabá</text></g>
          <g className="atlas-city"><circle cx="450" cy="150" r="5"/><text x="462" y="154">Hamate</text></g>
          <g className="atlas-city"><circle cx="300" cy="320" r="5"/><text x="230" y="325">Gate</text></g>
        </> : <>
          <path d="M300 175 Q365 145 430 175 L460 245 435 310 465 360 425 400 365 385 330 320 315 245Z" fill="#789c8a" stroke="#315f4c" strokeWidth="4"/>
          <path d="M325 385 Q370 390 425 400 L465 440 445 490 390 500 340 470 315 430Z" fill="#c18a65" stroke="#844e35" strokeWidth="4"/>
          <path d="M280 160 Q315 130 355 135" fill="none" stroke="#9b7541" strokeWidth="2" strokeDasharray="5 6"/>
          <text x="360" y="245" className="atlas-territory-label">ISRAEL</text><text x="355" y="445" className="atlas-territory-label">JUDÁ</text>
          <g className="atlas-city"><circle cx="390" cy="340" r="6"/><text x="402" y="344">Jerusalém</text></g>
          <g className="atlas-city"><circle cx="370" cy="240" r="6"/><text x="382" y="244">Samaria</text></g>
          <g className="atlas-city"><circle cx="420" cy="185" r="5"/><text x="432" y="189">Jezreel</text></g>
          <g className="atlas-city"><circle cx="355" cy="430" r="5"/><text x="285" y="448">Hebrom</text></g>
          <g className="atlas-city"><circle cx="300" cy="315" r="5"/><text x="235" y="309">Filístia</text></g>
          <g className="atlas-city"><circle cx="575" cy="205" r="5"/><text x="588" y="209">Arã-Damasco</text></g>
          <g className="atlas-city"><circle cx="520" cy="330" r="5"/><text x="532" y="334">Amom</text></g>
          <g className="atlas-city"><circle cx="470" cy="465" r="5"/><text x="482" y="469">Edom</text></g>
        </>}
        {(atlasKey === "united-monarchy" || atlasKey === "divided-kingdom") && <><text x="350" y="120" className="atlas-water-label">MAR DA GALILEIA</text><text x="410" y="385" className="atlas-water-label">MAR MORTO</text></>}
        
      </svg>
    </div>
    <div className="historical-atlas-legend">{atlas.legend.map(([kind,label])=><span key={kind}><i className={"atlas-legend-swatch "+kind}/>{label}</span>)}</div>
    <div className="historical-atlas-notes"><p>{atlas.note}</p><small>Referências bíblicas para orientação: {atlas.references}. O desenho é uma síntese editorial e não uma delimitação cartográfica exata.</small></div>
    {eventContext?.route_stages?.length > 0 && <div className="historical-atlas-event-stages"><h4>Etapas identificadas no estudo</h4><ol>{eventContext.route_stages.map((stage: any, index: number) => <li key={index}><strong>{stage.place}</strong>{stage.reference && <small>{stage.reference}</small>}{stage.note && <p>{stage.note}</p>}<em>{stage.confidence === "biblical" ? "Referência bíblica" : stage.confidence === "historical" ? "Identificação histórica" : stage.confidence === "traditional" ? "Tradição" : "Localização discutida"}</em></li>)}</ol></div>}
    {eventContext?.context_places?.length > 0 && <div className="historical-atlas-event-stages"><h4>Localidades de contexto</h4><ul>{eventContext.context_places.map((place: any, index: number) => <li key={index}><strong>{place.name}</strong>{place.reference && <small>{place.reference}</small>}{place.note && <p>{place.note}</p>}</li>)}</ul></div>}
    {eventContext?.alternative_routes?.length > 0 && <div className="historical-atlas-alternatives"><h4>Outras hipóteses consideradas</h4>{eventContext.alternative_routes.map((item: any, index: number) => <p key={index}><strong>{item.name}:</strong> {item.description} {confidenceLabel(item.confidence) && <small>({confidenceLabel(item.confidence)})</small>}</p>)}</div>}
    {eventContext?.uncertainty_note && <p className="historical-atlas-ai-note">{eventContext.uncertainty_note}</p>}
    {modernMap && <details className="historical-atlas-modern"><summary>Consultar também a localização geográfica atual</summary>{modernMap}</details>}
  </section>;
}
