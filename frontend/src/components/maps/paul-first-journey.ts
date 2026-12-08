import type { BiblicalMapRoute } from "./types";

/**
 * Rota demonstrativa da primeira viagem missionária de Paulo.
 * Coordenadas são aproximadas para fins de visualização.
 * A ordem geral segue Atos 13–14; detalhes e identificação de alguns locais
 * devem ser tratados com as notas históricas do estudo.
 */
export const paulFirstJourney: BiblicalMapRoute = {
  id: "paul-first-journey",
  title: "Primeira viagem missionária de Paulo",
  description:
    "Percurso associado a Atos 13–14. A rota é esquemática e as posições dos marcadores são aproximadas.",
  places: [
    {
      id: "antioch-syria",
      name: "Antioquia da Síria",
      modernName: "Próxima à atual Antáquia, Turquia",
      latitude: 36.20,
      longitude: 36.16,
      description:
        "Ponto de partida da viagem missionária de Barnabé e Saulo, enviados pela igreja de Antioquia.",
      references: ["Atos 13:1–3", "Atos 14:26–28"],
      certainty: "high",
    },
    {
      id: "seleucia",
      name: "Selêucia",
      modernName: "Área do antigo porto, perto de Samandağ, Turquia",
      latitude: 36.13,
      longitude: 35.93,
      description: "Porto de onde partiram em direção a Chipre.",
      references: ["Atos 13:4"],
      certainty: "high",
    },
    {
      id: "salamis",
      name: "Salamina",
      modernName: "Leste da atual ilha de Chipre",
      latitude: 35.18,
      longitude: 33.90,
      description: "Cidade de Chipre onde anunciaram a palavra nas sinagogas.",
      references: ["Atos 13:5"],
      certainty: "high",
    },
    {
      id: "paphos",
      name: "Pafos",
      modernName: "Pafos, Chipre",
      latitude: 34.76,
      longitude: 32.41,
      description:
        "Local do encontro com o procônsul Sérgio Paulo e o mágico Elimas.",
      references: ["Atos 13:6–12"],
      certainty: "high",
    },
    {
      id: "perga",
      name: "Perge",
      modernName: "Sítio arqueológico perto de Antália, Turquia",
      latitude: 36.96,
      longitude: 30.85,
      description:
        "Cidade da Panfília. João Marcos se separou do grupo e voltou a Jerusalém.",
      references: ["Atos 13:13", "Atos 14:24–25"],
      certainty: "high",
    },
    {
      id: "pisidian-antioch",
      name: "Antioquia da Pisídia",
      modernName: "Yalvaç, Turquia",
      latitude: 38.30,
      longitude: 31.19,
      description:
        "Paulo pregou na sinagoga; Atos registra oposição e a recepção da mensagem por muitos gentios.",
      references: ["Atos 13:14–52"],
      certainty: "high",
    },
    {
      id: "iconium",
      name: "Icônio",
      modernName: "Konya, Turquia",
      latitude: 37.87,
      longitude: 32.48,
      description:
        "Paulo e Barnabé anunciaram na sinagoga; houve divisão entre os habitantes.",
      references: ["Atos 14:1–6"],
      certainty: "high",
    },
    {
      id: "lystra",
      name: "Listra",
      modernName: "Perto de Hatunsaray, Turquia",
      latitude: 37.58,
      longitude: 32.00,
      description:
        "Local da cura do homem aleijado e da reação da multidão, que inicialmente quis honrar os missionários como deuses.",
      references: ["Atos 14:8–20"],
      certainty: "high",
    },
    {
      id: "derbe",
      name: "Derbe",
      modernName: "Região de Kerti Hüyük, Turquia",
      latitude: 37.35,
      longitude: 33.27,
      description:
        "Paulo e Barnabé anunciaram o evangelho e fizeram muitos discípulos.",
      references: ["Atos 14:20–21"],
      certainty: "medium",
    },
  ],
};
