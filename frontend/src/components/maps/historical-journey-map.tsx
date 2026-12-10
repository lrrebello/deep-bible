"use client";

import { BibleMap } from "@/components/maps/bible-map";
import type { BiblicalRoute } from "@/types/geography";

const ABRAHAM_JOURNEY: BiblicalRoute = {
  id: "abraham-journey-modern-geography",
  title: "As jornadas de Abraão",
  description: "Mapa geográfico atual usado como referência para localizar lugares do relato bíblico. A linha conecta etapas narrativas; não representa uma estrada antiga comprovada nem um itinerário exato.",
  period: "Período patriarcal · identificações tradicionais e aproximações geográficas",
  passage_references: ["Gênesis 11:27–32", "Gênesis 12:1–20", "Gênesis 13:1–18"],
  route_is_schematic: true,
  points: [
    {
      id: "ur-of-chaldeans",
      name: "Ur dos caldeus", modern_name: "Tell el-Muqayyar", modern_region: "Sul do Iraque",
      latitude: 30.9626,
      longitude: 46.1031,
      passage: "Gênesis 11:28, 31; 15:7",
      note: "Tradicionalmente identificada com Tell el-Muqayyar, no sul da atual região do Iraque. A identificação é amplamente usada, mas não determina o caminho percorrido pela família.",
      location_confidence: "approximate",
    },
    {
      id: "haran",
      name: "Harã", modern_name: "Harran", modern_region: "Província de Şanlıurfa, Turquia",
      latitude: 36.8641,
      longitude: 39.0318,
      passage: "Gênesis 11:31–32; 12:4–5",
      note: "Associada à região de Harran, no sudeste da atual Turquia. O texto apresenta Harã como local de permanência antes da partida de Abrão.",
      location_confidence: "high",
    },
    {
      id: "shechem",
      name: "Siquém", modern_name: "Nablus (área de Tell Balata)", modern_region: "Cisjordânia",
      latitude: 32.2132,
      longitude: 35.2820,
      passage: "Gênesis 12:6–7",
      note: "Localidade identificada com a região de Tell Balata, próxima à atual Nablus.",
      location_confidence: "high",
    },
    {
      id: "bethel-ai",
      name: "Região de Betel e Ai", modern_name: "Beitin (identificação de Betel)", modern_region: "Cisjordânia; identificação debatida",
      latitude: 31.9300,
      longitude: 35.2300,
      passage: "Gênesis 12:8; 13:3–4",
      note: "Área aproximada associada às localidades de Betel e Ai; as identificações arqueológicas específicas são debatidas.",
      location_confidence: "approximate",
    },
    {
      id: "egypt-delta-region",
      name: "Egito", modern_name: "Delta oriental do Nilo", modern_region: "Norte do Egito; região aproximada, sem cidade identificada no texto",
      latitude: 30.9000,
      longitude: 31.2000,
      passage: "Gênesis 12:10–20",
      note: "O texto informa que Abrão desceu ao Egito, mas não identifica a cidade ou o ponto de entrada. O marcador representa apenas uma região ampla e ilustrativa.",
      location_confidence: "symbolic",
    },
    {
      id: "negev",
      name: "Neguebe", modern_name: "Deserto do Negev", modern_region: "Sul de Israel",
      latitude: 30.8500,
      longitude: 34.8000,
      passage: "Gênesis 13:1",
      note: "Região ao sul de Canaã mencionada no retorno de Abrão do Egito.",
      location_confidence: "approximate",
    },
    {
      id: "bethel-return",
      name: "Betel (retorno à região)", modern_name: "Beitin (identificação de Betel)", modern_region: "Cisjordânia; identificação debatida",
      latitude: 31.9300,
      longitude: 35.2300,
      passage: "Gênesis 13:3–4",
      note: "O relato situa Abrão no lugar do altar entre Betel e Ai. O ponto é regional, não uma coordenada exata do acampamento.",
      location_confidence: "approximate",
    },
  ],
};

type Props = { atlasKey: string; eventContext?: any };

export function HistoricalJourneyMap({ atlasKey, eventContext }: Props) {
  if (atlasKey === "abraham-journey") {
    return (
      <section className="historical-journey-map">
        <BibleMap routeData={ABRAHAM_JOURNEY} />
        <div className="historical-atlas-notes">
          <p><strong>Como ler este mapa:</strong> o fundo mostra a geografia atual para facilitar a orientação. Os marcadores apontam identificações antigas ou regiões aproximadas; a linha apenas conecta a sequência narrativa.</p>
          <p>O texto bíblico não fornece uma rota rodoviária nem coordenadas para todas as etapas. Em especial, a passagem pelo Egito não especifica uma cidade, por isso o marcador representa uma região ampla.</p>
          {eventContext?.uncertainty_note && <p>{eventContext.uncertainty_note}</p>}
        </div>
      </section>
    );
  }

  return null;
}
