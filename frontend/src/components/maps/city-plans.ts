/**
 * Plantas esquemáticas de cidades antigas por época, em ordem cronológica
 * das épocas do atlas (patriarcas → igreja primitiva).
 *
 * Como nos mapas das Bíblias de estudo: muralhas e bairros como polígonos
 * esquemáticos sobre as coordenadas reais aproximadas do sítio, marcos com
 * selo de confiança e áreas discutidas como área provável (radiusM) — nunca
 * precisão falsa. O desenho é uma reconstrução aproximada a partir da
 * arqueologia publicada e das fontes antigas (Josefo para o século I);
 * trechos sem evidência são rotulados como conjecturais, e onde a tradição
 * não tem escavação que a confirme (ex.: santuário de Jeroboão em Betel,
 * jardins suspensos da Babilônia) a planta diz isso em vez de marcar ponto.
 * Extensível: outra cidade/época = nova entrada em CITY_PLANS, na posição
 * cronológica da sua época.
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
    city: "Hebrom",
    eraId: "patriarcas",
    title: "Hebrom do Bronze Médio (Tel Rumeida)",
    periodLabel: "c. 1800–1550 a.C. (cidade cananeia fortificada)",
    summary:
      "Cidade fortificada do Bronze Médio em Tel Rumeida, a oeste do vale onde depois cresceu a Hebrom moderna. A caverna de Macpela (Gn 23) é localizada pela tradição no recinto monumental a leste, mas as cavernas nunca foram escavadas — a ligação com os patriarcas é tradição, não achado.",
    center: [31.5290, 35.1050],
    zoom: 14,
    areas: [
      { name: "Tel Rumeida — cidade fortificada", kind: "muralha", confidence: "provavel",
        polygon: [[31.5278,35.1000],[31.5278,35.1048],[31.5238,35.1052],[31.5232,35.1005]],
        note: "Muralhas maciças do Bronze Médio escavadas no tel; traçado completo aproximado." },
      { name: "Encosta e bairro baixo", kind: "bairro", confidence: "discutido",
        polygon: [[31.5278,35.1048],[31.5270,35.1085],[31.5235,35.1085],[31.5238,35.1052]],
        note: "Extensão da ocupação fora do tel nesta época é pouco conhecida." },
      { name: "Macpela — área da tradição", kind: "discutida", confidence: "discutido",
        polygon: [[31.5258,35.1093],[31.5258,35.1122],[31.5236,35.1122],[31.5236,35.1093]],
        note: "Recinto herodiano posterior marca o local tradicional da caverna; sem escavação das cavernas." },
    ],
    marks: [
      { name: "Muralha do Bronze Médio (Tel Rumeida)", lat: 31.5252, lng: 35.1020, confidence: "provavel", radiusM: 160, note: "Trechos de muralha ciclópea expostos nas escavações do tel." },
      { name: "Caverna de Macpela (tradição)", lat: 31.5247, lng: 35.1107, confidence: "discutido", radiusM: 120, note: "Sepultura dos patriarcas segundo a tradição (Gn 23; 49); identificação não verificada por escavação." },
      { name: "Mamre / Ramat el-Khalil (tradição)", lat: 31.5410, lng: 35.1040, confidence: "discutido", radiusM: 300, note: "Recinto herodiano ao norte associado aos carvalhos de Mamre (Gn 13; 18); associação tradicional." },
    ],
    sources: [
      "Escavações de Tel Rumeida/Tel Hebrom (Hammond nos anos 1960; Eisenberg e Ben-Shlomo, Autoridade de Antiguidades de Israel)",
      "New Encyclopedia of Archaeological Excavations in the Holy Land, verbete “Hebron”",
    ],
  },
  {
    city: "Jericó",
    eraId: "patriarcas",
    title: "Jericó do Bronze Médio (Tell es-Sultan)",
    periodLabel: "c. 1700–1550 a.C. (maior extensão da cidade cananeia)",
    summary:
      "Cidade cananeia fortificada junto à fonte de Ein es-Sultan, com rampa e muralha de tijolos de barro. É esta cidade — não uma do Bronze Tardio — que a arqueologia encontra fortificada: para o período normalmente associado a Josué não há consenso de uma Jericó murada, e a planta não finge que há.",
    center: [31.8711, 35.4445],
    zoom: 16,
    areas: [
      { name: "Tell es-Sultan — cidade murada", kind: "muralha", confidence: "provavel",
        polygon: [[31.8732,35.4422],[31.8730,35.4458],[31.8708,35.4468],[31.8688,35.4452],[31.8692,35.4420]],
        note: "Contorno do tel; sistema de rampa e muralha do Bronze Médio reconstruído por trechos escavados." },
      { name: "Bairro intramuros", kind: "bairro", confidence: "provavel",
        polygon: [[31.8726,35.4428],[31.8724,35.4452],[31.8702,35.4458],[31.8696,35.4430]],
        note: "Casas e ruas do Bronze Médio expostas em áreas limitadas do tel." },
      { name: "Fonte de Ein es-Sultan", kind: "agua", confidence: "estabelecido",
        polygon: [[31.8716,35.4468],[31.8716,35.4482],[31.8696,35.4482],[31.8698,35.4468]],
        note: "Fonte perene a leste do tel, razão da ocupação milenar do lugar." },
      { name: "Ocupação do Bronze Tardio — área discutida", kind: "discutida", confidence: "discutido",
        polygon: [[31.8722,35.4432],[31.8720,35.4450],[31.8704,35.4454],[31.8702,35.4434]],
        note: "Vestígios escassos e debatidos; sem cidade fortificada do Bronze Tardio consensual (debate Josué/Jericó)." },
    ],
    marks: [
      { name: "Fonte de Ein es-Sultan", lat: 31.8703, lng: 35.4470, confidence: "estabelecido", note: "Tradicionalmente a “fonte de Eliseu” (2Rs 2); a fonte em si é certa, o nome é tradição." },
      { name: "Muralha caída do Bronze Médio", lat: 31.8702, lng: 35.4446, confidence: "discutido", radiusM: 160, note: "Tijolos caídos ao pé da rampa; Kenyon datou a destruição c. 1550 a.C., Garstang a ligara a Josué — datação debatida." },
      { name: "Torre neolítica (muito anterior)", lat: 31.8719, lng: 35.4429, confidence: "estabelecido", note: "Torre de pedra de c. 8000 a.C. da trincheira de Kenyon; não pertence a esta época, só marca a antiguidade do sítio." },
    ],
    sources: [
      "Escavações de Kathleen Kenyon (1952–1958) e de John Garstang (1930–1936) em Tell es-Sultan",
      "Expedição ítalo-palestina (Universidade Sapienza de Roma e Ministério Palestino) e dossiê UNESCO de Tell es-Sultan",
    ],
  },
  {
    city: "Hazor",
    eraId: "exodo-conquista",
    title: "Hazor cananeia do Bronze Tardio",
    periodLabel: "c. 1400–1200 a.C.; destruição no séc. XIII a.C. debatida",
    summary:
      "A maior cidade cananeia do norte: tel alto com palácio cerimonial e uma cidade baixa enorme ao norte, protegida por rampa de terra e fosso. A destruição violenta do séc. XIII a.C. é fato escavado; ligá-la à campanha de Josué (Js 11) é hipótese debatida, e a planta separa as duas coisas.",
    center: [33.0210, 35.5680],
    zoom: 14,
    areas: [
      { name: "Cidade baixa (planalto norte)", kind: "muralha", confidence: "provavel",
        polygon: [[33.0265,35.5625],[33.0262,35.5735],[33.0195,35.5738],[33.0196,35.5628]],
        note: "Rampa de terra e fosso a oeste, encostas reforçadas nos demais lados; maior área urbana do Bronze na região." },
      { name: "Tel alto — palácios e templos", kind: "palacio", confidence: "provavel",
        polygon: [[33.0192,35.5642],[33.0190,35.5702],[33.0158,35.5704],[33.0156,35.5644]],
        note: "Acrópole com palácio cerimonial de basalto e área cultual." },
      { name: "Bairros da cidade baixa", kind: "bairro", confidence: "discutido",
        polygon: [[33.0258,35.5635],[33.0255,35.5725],[33.0202,35.5728],[33.0204,35.5638]],
        note: "Casas e ruas conhecidas só em áreas escavadas pontuais; densidade é conjectural." },
      { name: "Vale de Hula (leste)", kind: "vale", confidence: "estabelecido",
        polygon: [[33.0280,35.5738],[33.0278,35.5840],[33.0140,35.5842],[33.0142,35.5740]],
        note: "Planície fértil e rota norte–sul que explicam a riqueza de Hazor." },
    ],
    marks: [
      { name: "Palácio cerimonial (tel alto)", lat: 33.0178, lng: 35.5668, confidence: "provavel", radiusM: 100, note: "Palácio de entrada monumental em basalto, destruído por fogo intenso." },
      { name: "Templo da área H (cidade baixa)", lat: 33.0248, lng: 35.5685, confidence: "provavel", radiusM: 110, note: "Templo com estelas e estátuas na extremidade norte da cidade baixa." },
      { name: "Porta da cidade baixa (leste)", lat: 33.0225, lng: 35.5728, confidence: "provavel", radiusM: 120, note: "Porta fortificada do Bronze Médio/Tardio no lado oriental." },
      { name: "Destruição do séc. XIII a.C. — autoria discutida", lat: 33.0185, lng: 35.5680, confidence: "discutido", radiusM: 380, note: "Camada de destruição e estátuas mutiladas são escavadas; atribuí-las a Josué, a revolta interna ou a outro agente é o debate." },
    ],
    sources: [
      "Expedição de Yigael Yadin (Universidade Hebraica, 1955–1958 e 1968)",
      "Escavações renovadas de Amnon Ben-Tor e colegas (Universidade Hebraica, desde 1990)",
    ],
  },
  {
    city: "Siquém",
    eraId: "juizes",
    title: "Siquém de Tell Balata (Bronze Tardio–Ferro I)",
    periodLabel: "c. 1400–1150 a.C.; cidade de Abimeleque (Jz 9) discutida",
    summary:
      "Cidade-estado cananeia no passo entre os montes Ebal (norte) e Gerizim (sul), herdando as fortificações e o templo-fortaleza do Bronze Médio. A identificação do templo escavado com o de Baal-Berite (Jz 9) e a ligação da camada de destruição a Abimeleque são propostas, não consensos.",
    center: [32.2145, 35.2800],
    zoom: 14,
    areas: [
      { name: "Tell Balata — cidade fortificada", kind: "muralha", confidence: "provavel",
        polygon: [[32.2158,35.2793],[32.2156,35.2848],[32.2116,35.2850],[32.2114,35.2796]],
        note: "Muralhas ciclópeas e rampa do Bronze Médio reutilizadas; contorno aproximado do tel." },
      { name: "Acrópole e templo-fortaleza", kind: "templo", confidence: "provavel",
        polygon: [[32.2148,35.2812],[32.2148,35.2832],[32.2128,35.2832],[32.2128,35.2812]],
        note: "Grande edifício de paredes grossas (templo migdal) na acrópole." },
      { name: "Passo entre Ebal e Gerizim", kind: "vale", confidence: "estabelecido",
        polygon: [[32.2200,35.2720],[32.2200,35.2880],[32.2080,35.2880],[32.2080,35.2720]],
        note: "Vale estreito leste–oeste que explica a posição estratégica de Siquém." },
    ],
    marks: [
      { name: "Templo-fortaleza (migdal)", lat: 32.2138, lng: 35.2822, confidence: "discutido", radiusM: 100, note: "Edifício escavado é certo; identificá-lo com o templo de Baal-Berite/El-Berite (Jz 9) é hipótese debatida." },
      { name: "Porta leste", lat: 32.2134, lng: 35.2842, confidence: "estabelecido", note: "Complexo de porta do Bronze Médio/Tardio exposto nas escavações." },
      { name: "Massebah junto ao templo", lat: 32.2136, lng: 35.2826, confidence: "provavel", radiusM: 60, note: "Pedra ereta encontrada perto da entrada do templo-fortaleza e reerguida pelos escavadores." },
      { name: "Monte Gerizim", lat: 32.1990, lng: 35.2730, confidence: "estabelecido", note: "Monte ao sul do passo (Dt 11; Js 8; Jz 9:7)." },
      { name: "Monte Ebal", lat: 32.2310, lng: 35.2730, confidence: "estabelecido", note: "Monte ao norte do passo (Dt 11; Js 8)." },
    ],
    sources: [
      "Escavações alemãs de Ernst Sellin (1913–1934) e expedição Drew-McCormick de G. Ernest Wright (1956–1964)",
      "Parque Arqueológico de Tell Balata (Ministério Palestino, Universidade de Leiden e UNESCO)",
    ],
  },
  {
    city: "Geser",
    eraId: "monarquia-unida",
    title: "Geser do Ferro IIA (porta de seis câmaras)",
    periodLabel: "séc. X–IX a.C.; atribuição a Salomão discutida",
    summary:
      "Cidade fortificada na borda da Sefelá, sobre a rota costeira. A porta de seis câmaras e a muralha casamata foram ligadas por Yadin às obras de Salomão (1Rs 9:15), como Hazor e Megido; a datação exata (séc. X ou IX) continua debatida, e o lugar alto de massebot e o sistema de água são cananeus, anteriores.",
    center: [31.8590, 34.9190],
    zoom: 15,
    areas: [
      { name: "Tel Geser — cidade fortificada", kind: "muralha", confidence: "provavel",
        polygon: [[31.8606,34.9158],[31.8604,34.9222],[31.8578,34.9224],[31.8576,34.9160]],
        note: "Tel alongado leste–oeste; muralha casamata do Ferro IIA reconstruída por trechos." },
      { name: "Bairro e edifícios administrativos", kind: "bairro", confidence: "discutido",
        polygon: [[31.8602,34.9170],[31.8600,34.9212],[31.8582,34.9214],[31.8582,34.9172]],
        note: "Densidade e traçado das casas desta fase são conjecturais." },
      { name: "Lugar alto cananeu (massebot)", kind: "templo", confidence: "provavel",
        polygon: [[31.8608,34.9162],[31.8608,34.9180],[31.8596,34.9180],[31.8596,34.9162]],
        note: "Fileira de pedras eretas monumentais do Bronze Médio, na colina ocidental." },
    ],
    marks: [
      { name: "Porta de seis câmaras", lat: 31.8594, lng: 34.9188, confidence: "discutido", radiusM: 100, note: "Porta escavada é certa; datá-la de Salomão (séc. X) ou do séc. IX é o debate." },
      { name: "Sistema de água cananeu", lat: 31.8584, lng: 34.9206, confidence: "provavel", radiusM: 100, note: "Túnel escavado na rocha até o lençol freático; datação (Bronze Médio?) debatida." },
      { name: "Pedras limítrofes de Geser", lat: 31.8590, lng: 34.9190, confidence: "discutido", radiusM: 450, note: "Inscrições “limite de Geser” achadas ao redor do tel identificaram o sítio; área provável, não ponto." },
    ],
    sources: [
      "Escavações de R. A. S. Macalister para o Palestine Exploration Fund (1902–1909)",
      "Expedição do Hebrew Union College (Wright, Dever, Seger) e projeto Tel Gezer de Ortiz e Wolff (2006–2017)",
    ],
  },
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
    city: "Samaria",
    eraId: "reinos-divididos",
    title: "Samaria de Onri e Acabe",
    periodLabel: "c. 884–722 a.C. (capital do reino do Norte)",
    summary:
      "Capital fundada por Onri numa colina comprada de Semer (1Rs 16:24): recinto real sobre plataforma na acrópole, palácio de cantaria, marfins de estilo fenício e óstracos administrativos. A cidade baixa nas encostas foi pouco escavada, e o templo de Baal de Acabe não foi localizado com segurança.",
    center: [32.2762, 35.1925],
    zoom: 15,
    areas: [
      { name: "Recinto real (acrópole)", kind: "palacio", confidence: "provavel",
        polygon: [[32.2776,35.1872],[32.2776,35.1918],[32.2752,35.1918],[32.2752,35.1872]],
        note: "Plataforma e muralha casamata do recinto real escavadas na acrópole." },
      { name: "Cidade nas encostas", kind: "bairro", confidence: "discutido",
        polygon: [[32.2795,35.1880],[32.2790,35.1975],[32.2728,35.1978],[32.2732,35.1885]],
        note: "Extensão da cidade israelita fora da acrópole é mal conhecida; contorno conjectural." },
    ],
    marks: [
      { name: "Palácio de Onri/Acabe", lat: 32.2766, lng: 35.1895, confidence: "provavel", radiusM: 120, note: "Palácio de cantaria sob o templo herodiano posterior; fases atribuídas a Onri e Acabe." },
      { name: "Marfins de Samaria (área do achado)", lat: 32.2772, lng: 35.1902, confidence: "discutido", radiusM: 110, note: "Centenas de marfins fenícios achados em entulho ao norte do palácio; a “casa de marfim” (1Rs 22:39) é associação provável, não provada." },
      { name: "Óstracos de Samaria (edifício administrativo)", lat: 32.2762, lng: 35.1884, confidence: "discutido", radiusM: 110, note: "Registros de entregas de vinho e óleo, provavelmente do séc. VIII a.C." },
      { name: "Templo de Baal de Acabe — não localizado", lat: 32.2764, lng: 35.1935, confidence: "discutido", radiusM: 280, note: "1Rs 16:32 menciona o templo; nenhuma estrutura escavada foi identificada com ele com segurança." },
    ],
    sources: [
      "Expedição de Harvard (Reisner, Fisher e Lyon, 1908–1910)",
      "Expedição conjunta de Crowfoot e Kenyon (1931–1935), relatórios Samaria-Sebaste",
    ],
  },
  {
    city: "Megido",
    eraId: "reinos-divididos",
    title: "Megido israelita (séc. IX–VIII a.C.)",
    periodLabel: "Ferro II; porta e “estábulos” de datação debatida",
    summary:
      "Cidade fortificada guardando o passo de Megido na rota costeira–Jezreel. Porta de seis câmaras, grandes edifícios de pilares (estábulos ou armazéns) e sistema de água escavado na rocha; a atribuição a Salomão recuou, na leitura majoritária atual, para os onridas ou o séc. VIII.",
    center: [32.5853, 35.1844],
    zoom: 16,
    areas: [
      { name: "Tel Megido — cidade fortificada", kind: "muralha", confidence: "provavel",
        polygon: [[32.5872,35.1818],[32.5870,35.1868],[32.5836,35.1870],[32.5834,35.1820]],
        note: "Contorno do tel; muralhas do Ferro II reconstruídas por trechos escavados." },
      { name: "Área palacial/administrativa (norte)", kind: "palacio", confidence: "provavel",
        polygon: [[32.5870,35.1824],[32.5868,35.1858],[32.5854,35.1858],[32.5856,35.1826]],
        note: "Palácios de cantaria do Ferro IIA junto à porta norte." },
      { name: "Edifícios de pilares (sul e norte)", kind: "discutida", confidence: "discutido",
        polygon: [[32.5852,35.1824],[32.5850,35.1862],[32.5838,35.1862],[32.5838,35.1826]],
        note: "“Estábulos de Salomão” na leitura antiga; função (estábulo/armazém) e data (séc. IX–VIII) debatidas." },
    ],
    marks: [
      { name: "Porta de seis câmaras (norte)", lat: 32.5866, lng: 35.1849, confidence: "discutido", radiusM: 80, note: "Porta escavada é certa; Salomão (séc. X) × onridas/Jeroboão II é o debate de datação." },
      { name: "Sistema de água", lat: 32.5850, lng: 35.1862, confidence: "estabelecido", note: "Poço vertical e túnel até a fonte fora da muralha, no lado leste." },
      { name: "Silo de grãos", lat: 32.5859, lng: 35.1834, confidence: "provavel", radiusM: 60, note: "Grande fosso revestido para armazenar grãos em caso de cerco." },
      { name: "Altar circular cananeu (anterior)", lat: 32.5862, lng: 35.1838, confidence: "provavel", radiusM: 60, note: "Estrutura circular do Bronze, anterior a esta época; marca a antiguidade cultual do tel." },
    ],
    sources: [
      "Escavações do Oriental Institute de Chicago (1925–1939) e de Yadin (Universidade Hebraica)",
      "Expedição Megido da Universidade de Tel Aviv (Finkelstein, Ussishkin e colegas, desde 1994)",
    ],
  },
  {
    city: "Hazor",
    eraId: "reinos-divididos",
    title: "Hazor israelita (séc. IX–VIII a.C.)",
    periodLabel: "Ferro II; cidade só no tel alto",
    summary:
      "Depois da grande cidade cananeia, a Hazor israelita ocupou só o tel alto: muralha casamata, porta de seis câmaras, cidadela a oeste e sistema de água profundo. A cidade baixa cananeia ao norte não foi reocupada — o contraste de tamanho é parte da história do sítio.",
    center: [33.0185, 35.5675],
    zoom: 14,
    areas: [
      { name: "Tel alto — cidade fortificada", kind: "muralha", confidence: "provavel",
        polygon: [[33.0192,35.5642],[33.0190,35.5702],[33.0158,35.5704],[33.0156,35.5644]],
        note: "Muralha casamata do Ferro II no tel alto; traçado aproximado." },
      { name: "Cidadela ocidental", kind: "palacio", confidence: "provavel",
        polygon: [[33.0188,35.5644],[33.0186,35.5668],[33.0162,35.5668],[33.0160,35.5646]],
        note: "Grande edifício administrativo/fortaleza na metade ocidental do tel." },
      { name: "Cidade baixa cananeia (abandonada)", kind: "discutida", confidence: "discutido",
        polygon: [[33.0265,35.5625],[33.0262,35.5735],[33.0195,35.5738],[33.0196,35.5628]],
        note: "Planalto da cidade do Bronze ao norte; nesta época estava vazio — contorno só para escala." },
    ],
    marks: [
      { name: "Porta de seis câmaras (leste)", lat: 33.0176, lng: 35.5696, confidence: "discutido", radiusM: 90, note: "Porta escavada é certa; Salomão (Yadin) × onridas é o debate, como em Megido e Geser." },
      { name: "Sistema de água israelita", lat: 33.0166, lng: 35.5676, confidence: "provavel", radiusM: 80, note: "Poço e túnel profundos até o lençol freático, dentro da cidade." },
      { name: "Palácio cerimonial cananeu (anterior)", lat: 33.0178, lng: 35.5668, confidence: "provavel", radiusM: 90, note: "Palácio do Bronze Tardio destruído no séc. XIII a.C., sob a cidade israelita; destruição ligada a Josué 11 é debatida." },
    ],
    sources: [
      "Expedição de Yigael Yadin (Universidade Hebraica, 1955–1958 e 1968)",
      "Escavações renovadas de Amnon Ben-Tor e colegas (Universidade Hebraica, desde 1990)",
    ],
  },
  {
    city: "Betel",
    eraId: "reinos-divididos",
    title: "Betel de Beitin (santuário não encontrado)",
    periodLabel: "séc. X–VIII a.C.; santuário de Jeroboão discutido",
    summary:
      "Betel é identificada pela maioria com Beitin, na estrada da crista ao norte de Jerusalém, com ocupação do Bronze e do Ferro sob a vila moderna. O santuário do bezerro de ouro de Jeroboão I (1Rs 12) nunca foi encontrado: a planta marca a área discutida — inclusive a proposta da colina a leste — sem inventar um templo.",
    center: [31.9305, 35.2245],
    zoom: 14,
    areas: [
      { name: "Beitin — tel sob a vila moderna", kind: "bairro", confidence: "provavel",
        polygon: [[31.9330,35.2182],[31.9328,35.2238],[31.9282,35.2240],[31.9280,35.2184]],
        note: "Identificação majoritária, sem inscrição que a prove; boa parte do tel está sob casas modernas." },
      { name: "Santuário de Jeroboão — área discutida", kind: "discutida", confidence: "discutido",
        polygon: [[31.9330,35.2225],[31.9326,35.2325],[31.9280,35.2328],[31.9282,35.2228]],
        note: "Do tel de Beitin à colina oriental (ponto 914): nenhuma estrutura foi identificada como o santuário." },
    ],
    marks: [
      { name: "Tel de Beitin (Betel provável)", lat: 31.9305, lng: 35.2210, confidence: "provavel", radiusM: 220, note: "Muralhas do Bronze Médio e ocupação do Ferro escavadas por Albright e Kelso." },
      { name: "Colina oriental (ponto 914) — proposta", lat: 31.9300, lng: 35.2300, confidence: "discutido", radiusM: 250, note: "Proposta recente de santuário ao ar livre fora da cidade; achados iniciais, sem prova." },
      { name: "Muralha do Bronze Médio", lat: 31.9312, lng: 35.2202, confidence: "provavel", radiusM: 150, note: "Fortificação anterior a esta época, exposta nas escavações." },
    ],
    sources: [
      "Escavações de Albright e Kelso (American Schools of Oriental Research, 1934–1960; relatório de 1968)",
      "Sondagens de Aharon Tavger no ponto 914 e debate sobre a localização do santuário",
    ],
  },
  {
    city: "Berseba",
    eraId: "reinos-divididos",
    title: "Berseba judaíta planejada (Tel Be'er Sheva)",
    periodLabel: "séc. IX–VIII a.C. (cidade administrativa de Judá)",
    summary:
      "Pequena cidade fortificada e planejada na fronteira do Neguebe: muralha casamata oval, rua anelar interna, porta de quatro câmaras, armazéns e reservatório subterrâneo. O altar de chifres desmontado e reaproveitado numa parede é ligado, como hipótese, à reforma cultual de Ezequias.",
    center: [31.2447, 34.8408],
    zoom: 16,
    areas: [
      { name: "Cidade murada (muralha casamata)", kind: "muralha", confidence: "estabelecido",
        polygon: [[31.2458,34.8398],[31.2456,34.8419],[31.2438,34.8421],[31.2436,34.8400]],
        note: "Plano oval escavado em grande parte; um dos planos urbanos do Ferro II mais bem conhecidos." },
      { name: "Bairros e rua anelar", kind: "bairro", confidence: "provavel",
        polygon: [[31.2454,34.8402],[31.2452,34.8414],[31.2440,34.8416],[31.2440,34.8404]],
        note: "Casas encostadas na muralha e rua periférica interna." },
      { name: "Reservatório subterrâneo (nordeste)", kind: "agua", confidence: "estabelecido",
        polygon: [[31.2460,34.8410],[31.2460,34.8422],[31.2450,34.8422],[31.2450,34.8410]],
        note: "Sistema de captação e cisterna escavados na rocha, acessível de dentro da cidade." },
    ],
    marks: [
      { name: "Porta de quatro câmaras (leste)", lat: 31.2448, lng: 34.8419, confidence: "estabelecido", note: "Porta principal com praça externa, no lado leste." },
      { name: "Poço fora da porta", lat: 31.2449, lng: 34.8424, confidence: "provavel", radiusM: 60, note: "Poço profundo junto à porta; ligá-lo aos poços patriarcais (Gn 21; 26) é tradição, o poço é do Ferro." },
      { name: "Altar de chifres desmontado", lat: 31.2445, lng: 34.8412, confidence: "discutido", radiusM: 80, note: "Pedras de grande altar reaproveitadas num armazém; hipótese da reforma de Ezequias (2Rs 18:4) é debatida." },
      { name: "Armazéns junto à porta", lat: 31.2446, lng: 34.8415, confidence: "provavel", radiusM: 70, note: "Edifícios de pilares para armazenamento administrativo." },
    ],
    sources: [
      "Escavações de Yohanan Aharoni e Ze'ev Herzog (Universidade de Tel Aviv, 1969–1976; sistema de água 1993–1995)",
    ],
  },
  {
    city: "Laquis",
    eraId: "reinos-divididos",
    title: "Laquis antes do cerco de Senaqueribe",
    periodLabel: "séc. VIII a.C., até 701 a.C.",
    summary:
      "A maior fortaleza de Judá depois de Jerusalém, guardando a Sefelá: muralha dupla, porta monumental e palácio-fortaleza sobre plataforma central. Em 701 a.C. os assírios construíram a rampa de cerco ainda visível no canto sudoeste — o episódio é contado também nos relevos do palácio de Senaqueribe em Nínive.",
    center: [31.5650, 34.8489],
    zoom: 15,
    areas: [
      { name: "Tel Laquis — cidade murada", kind: "muralha", confidence: "provavel",
        polygon: [[31.5672,34.8458],[31.5670,34.8518],[31.5628,34.8520],[31.5626,34.8460]],
        note: "Muralha dupla sobre o glacis do tel; traçado reconstruído por trechos." },
      { name: "Palácio-fortaleza (plataforma central)", kind: "palacio", confidence: "provavel",
        polygon: [[31.5662,34.8478],[31.5660,34.8502],[31.5642,34.8504],[31.5642,34.8480]],
        note: "Plataforma monumental no centro do tel, sede do comando judaíta." },
      { name: "Rampa de cerco assíria (sudoeste)", kind: "muralha", confidence: "estabelecido",
        polygon: [[31.5646,34.8454],[31.5644,34.8472],[31.5628,34.8474],[31.5628,34.8456]],
        note: "Rampa de pedra e terra de 701 a.C. contra o canto sudoeste, escavada e ainda visível." },
      { name: "Bairro intramuros", kind: "bairro", confidence: "discutido",
        polygon: [[31.5668,34.8464],[31.5666,34.8512],[31.5634,34.8514],[31.5634,34.8466]],
        note: "Casas do nível III conhecidas só em áreas limitadas." },
    ],
    marks: [
      { name: "Porta principal (oeste)", lat: 31.5656, lng: 34.8464, confidence: "estabelecido", note: "Complexo de porta na encosta ocidental, alvo do assalto assírio." },
      { name: "Rampa de Senaqueribe", lat: 31.5638, lng: 34.8466, confidence: "estabelecido", note: "Única rampa de cerco assíria escavada conhecida; pontas de flecha concentradas no topo." },
      { name: "Jarras reais LMLK (área do achado)", lat: 31.5652, lng: 34.8490, confidence: "provavel", radiusM: 150, note: "Centenas de alças carimbadas do reinado de Ezequias achadas no tel." },
      { name: "Cartas de Laquis (nível posterior)", lat: 31.5654, lng: 34.8468, confidence: "discutido", radiusM: 120, note: "Óstracos de c. 586 a.C. achados na porta — um século depois desta planta." },
    ],
    sources: [
      "Escavações de Starkey e Tufnell (1932–1938) e escavações renovadas de David Ussishkin (Universidade de Tel Aviv, 1973–1994)",
      "Relevos do cerco de Laquis do palácio de Senaqueribe, hoje no Museu Britânico",
    ],
  },
  {
    city: "Nínive",
    eraId: "reinos-divididos",
    title: "Nínive de Senaqueribe e Assurbanipal",
    periodLabel: "c. 700–612 a.C. (capital assíria)",
    summary:
      "Capital do império assírio na margem leste do Tigre: circuito de muralhas de uns 12 km, palácio de Senaqueribe e biblioteca de Assurbanipal no monte Kuyunjik, arsenal em Nebi Yunus. É a cidade dos relevos do cerco de Laquis e, na narrativa bíblica, a de Jonas e Naum — o túmulo de Jonas em Nebi Yunus é tradição posterior.",
    center: [36.3545, 43.1555],
    zoom: 13,
    areas: [
      { name: "Circuito de muralhas", kind: "muralha", confidence: "provavel",
        polygon: [[36.3700,43.1400],[36.3680,43.1700],[36.3500,43.1800],[36.3380,43.1680],[36.3400,43.1420]],
        note: "Muralha dupla de Senaqueribe com quinze portas; traçado conhecido, trechos reconstruídos e danificados." },
      { name: "Kuyunjik — palácios e templos", kind: "palacio", confidence: "provavel",
        polygon: [[36.3630,43.1470],[36.3628,43.1580],[36.3560,43.1582],[36.3562,43.1472]],
        note: "Monte da cidadela ao norte do rio Khosr." },
      { name: "Nebi Yunus — arsenal real", kind: "palacio", confidence: "discutido",
        polygon: [[36.3520,43.1560],[36.3518,43.1660],[36.3450,43.1662],[36.3452,43.1562]],
        note: "Monte ao sul, pouco escavado por estar sob ocupação moderna e o santuário de Jonas." },
      { name: "Rio Tigre (margem oeste)", kind: "agua", confidence: "estabelecido",
        polygon: [[36.3720,43.1280],[36.3720,43.1420],[36.3360,43.1440],[36.3360,43.1300]],
        note: "O Tigre banhava o lado ocidental da cidade, diante de Mossul." },
    ],
    marks: [
      { name: "Palácio de Senaqueribe", lat: 36.3594, lng: 43.1528, confidence: "estabelecido", note: "“Palácio sem rival”, com os relevos do cerco de Laquis (Museu Britânico)." },
      { name: "Biblioteca de Assurbanipal (área)", lat: 36.3610, lng: 43.1545, confidence: "discutido", radiusM: 220, note: "Milhares de tabuinhas achadas nos palácios de Kuyunjik; local exato de depósito é reconstruído." },
      { name: "Nebi Yunus — tradição de Jonas", lat: 36.3485, lng: 43.1610, confidence: "discutido", radiusM: 260, note: "Santuário do profeta Jonas sobre o arsenal assírio; tradição medieval, não achado do séc. VII a.C." },
      { name: "Porta de Halzi (sudeste)", lat: 36.3435, lng: 43.1690, confidence: "provavel", radiusM: 200, note: "Porta escavada com sinais de combate da queda de 612 a.C." },
    ],
    sources: [
      "Escavações de Layard e Rassam para o Museu Britânico (séc. XIX) e de David Stronach (Berkeley, 1987–1990)",
      "Expedição arqueológica ítalo-iraquiana (Universidade de Bolonha e autoridade iraquiana, desde 2019)",
    ],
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
    city: "Babilônia",
    eraId: "exilio",
    title: "Babilônia de Nabucodonosor II",
    periodLabel: "c. 605–539 a.C. (capital do império neobabilônico)",
    summary:
      "A cidade para onde os exilados de Judá foram levados: muralha dupla, porta de Ishtar e via processional de tijolos vitrificados, palácio sul e o zigurate Etemenanki junto ao templo de Marduk. Os jardins suspensos não têm localização estabelecida — nem é certo que ficassem em Babilônia — e por isso são área discutida, não ponto.",
    center: [32.5395, 44.4235],
    zoom: 13,
    areas: [
      { name: "Cidade interna murada", kind: "muralha", confidence: "provavel",
        polygon: [[32.5520,44.4080],[32.5500,44.4380],[32.5260,44.4400],[32.5240,44.4100]],
        note: "Muralha dupla de Nabucodonosor; só trechos foram escavados e grande parte do sítio segue inexplorada." },
      { name: "Palácios do norte (porta de Ishtar)", kind: "palacio", confidence: "provavel",
        polygon: [[32.5480,44.4130],[32.5478,44.4280],[32.5400,44.4282],[32.5402,44.4132]],
        note: "Palácio sul, via processional e porta de Ishtar no setor norte." },
      { name: "Esagila e Etemenanki (templo e zigurate)", kind: "templo", confidence: "provavel",
        polygon: [[32.5395,44.4140],[32.5393,44.4270],[32.5315,44.4272],[32.5317,44.4142]],
        note: "Recinto de Marduk ao sul da via processional; o zigurate resta só na fundação." },
      { name: "Rio Eufrates", kind: "agua", confidence: "estabelecido",
        polygon: [[32.5540,44.3980],[32.5540,44.4110],[32.5220,44.4130],[32.5220,44.4000]],
        note: "O rio atravessava a cidade; o curso atual é um braço do Eufrates antigo." },
      { name: "Bairros orientais (pouco escavados)", kind: "discutida", confidence: "discutido",
        polygon: [[32.5480,44.4280],[32.5460,44.4420],[32.5280,44.4430],[32.5280,44.4282]],
        note: "Moradia comum da época é conhecida sobretudo por textos, não por escavação extensa." },
    ],
    marks: [
      { name: "Porta de Ishtar", lat: 32.5435, lng: 44.4208, confidence: "estabelecido", note: "Porta norte de tijolos vitrificados; reconstrução com os fragmentos originais no Museu Pergamon, Berlim." },
      { name: "Via Processional", lat: 32.5410, lng: 44.4210, confidence: "estabelecido", note: "Avenida cerimonial de leões vitrificados entre a porta e o templo de Marduk." },
      { name: "Etemenanki (zigurate)", lat: 32.5365, lng: 44.4200, confidence: "provavel", radiusM: 160, note: "Fundação quadrada escavada; altura e forma vêm de textos e descrições antigas." },
      { name: "Jardins suspensos — localização discutida", lat: 32.5430, lng: 44.4240, confidence: "discutido", radiusM: 650, note: "Nenhuma estrutura foi identificada com segurança; há quem os situe em Nínive. Área ampla de propósito." },
    ],
    sources: [
      "Escavações de Robert Koldewey para a Deutsche Orient-Gesellschaft (1899–1917)",
      "Dossiê UNESCO da Babilônia e reconstruções do Museu Pergamon (Berlim)",
    ],
  },
  {
    city: "Sidom",
    eraId: "persa",
    title: "Sidom fenícia sob o império persa",
    periodLabel: "c. 539–333 a.C. (principal cidade fenícia do período)",
    summary:
      "Porto fenício em promontório com dois ancoradouros, frota a serviço dos reis persas e indústria da púrpura. O monumento mais bem preservado fica fora da cidade: o santuário de Eshmun, deus da cura, junto ao rio Awali, construído e ampliado pelos reis sidônios do período aquemênida.",
    center: [33.5700, 35.3840],
    zoom: 13,
    areas: [
      { name: "Cidade no promontório", kind: "bairro", confidence: "discutido",
        polygon: [[33.5660,35.3680],[33.5658,35.3820],[33.5545,35.3822],[33.5548,35.3682]],
        note: "A Sidom antiga está sob a Saida moderna; extensão exata nesta época é reconstruída." },
      { name: "Portos norte e sul", kind: "agua", confidence: "provavel",
        polygon: [[33.5690,35.3620],[33.5688,35.3720],[33.5510,35.3740],[33.5512,35.3640]],
        note: "Ancoradouros protegidos por ilhotas e quebra-mares; vestígios submersos estudados por prospecção." },
      { name: "Santuário de Eshmun", kind: "templo", confidence: "estabelecido",
        polygon: [[33.5872,35.3952],[33.5870,35.4008],[33.5838,35.4010],[33.5840,35.3954]],
        note: "Pódio monumental e bacias rituais em Bustan esh-Sheikh, a nordeste da cidade." },
    ],
    marks: [
      { name: "Templo de Eshmun", lat: 33.5856, lng: 35.3981, confidence: "estabelecido", note: "Santuário do deus da cura, com inscrições dos reis Eshmunazar II e Bodashtart." },
      { name: "Porto norte", lat: 33.5650, lng: 35.3710, confidence: "provavel", radiusM: 280, note: "Ancoradouro principal, hoje área do porto de Saida." },
      { name: "Monte de conchas de murex (púrpura)", lat: 33.5545, lng: 35.3755, confidence: "provavel", radiusM: 220, note: "Acúmulo de conchas da indústria da púrpura junto ao porto sul." },
      { name: "Necrópole real (sarcófagos)", lat: 33.5600, lng: 35.3860, confidence: "discutido", radiusM: 350, note: "Sarcófagos de Eshmunazar II e dos reis sidônios achados a leste da cidade; área aproximada." },
    ],
    sources: [
      "Escavações do santuário de Eshmun em Bustan esh-Sheikh e inscrições reais sidônias publicadas",
      "Prospecções dos portos antigos de Sidom e sarcófagos sidônios (Louvre e Museus de Arqueologia de Istambul)",
    ],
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
    city: "Tiro",
    eraId: "helenistico",
    title: "Tiro insular e o cerco de Alexandre",
    periodLabel: "332 a.C. (queda da cidade-ilha)",
    summary:
      "Cidade fenícia numa ilha a algumas centenas de metros da costa, com a povoação de Ushu no continente. Alexandre, o Grande, tomou-a após sete meses construindo um dique com os escombros da cidade continental; o assoreamento transformou o dique na península atual. A Tiro fenícia está em grande parte sob a cidade moderna.",
    center: [33.2695, 35.2035],
    zoom: 14,
    areas: [
      { name: "Cidade-ilha", kind: "muralha", confidence: "discutido",
        polygon: [[33.2755,35.1880],[33.2752,35.2010],[33.2638,35.2012],[33.2640,35.1882]],
        note: "Contorno da ilha antiga reconstruído; muralhas fenícias pouco expostas sob a Tiro moderna." },
      { name: "Dique de Alexandre", kind: "muralha", confidence: "provavel",
        polygon: [[33.2715,35.2005],[33.2712,35.2105],[33.2668,35.2108],[33.2670,35.2008]],
        note: "Aterro do cerco de 332 a.C., depois alargado pelo assoreamento até virar península." },
      { name: "Ushu — povoação continental", kind: "bairro", confidence: "discutido",
        polygon: [[33.2725,35.2105],[33.2722,35.2195],[33.2635,35.2198],[33.2638,35.2108]],
        note: "Assentamento do continente (área de Al-Bass), demolido para o dique segundo as fontes." },
      { name: "Portos da ilha", kind: "agua", confidence: "provavel",
        polygon: [[33.2770,35.1900],[33.2768,35.2020],[33.2615,35.2022],[33.2618,35.1902]],
        note: "Ancoradouros norte e sul da ilha; instalações portuárias fenícias parcialmente submersas." },
    ],
    marks: [
      { name: "Ilha de Tiro (cidade fenícia)", lat: 33.2708, lng: 35.1961, confidence: "provavel", radiusM: 320, note: "Núcleo antigo sob a cidade moderna de Sur; escavações expõem sobretudo fases helenísticas e romanas." },
      { name: "Dique de Alexandre (eixo)", lat: 33.2690, lng: 35.2055, confidence: "provavel", radiusM: 280, note: "Eixo aproximado do aterro de 332 a.C. sobre o baixio entre ilha e costa." },
      { name: "Templo de Melqart — não localizado", lat: 33.2715, lng: 35.1945, confidence: "discutido", radiusM: 420, note: "Santuário principal da cidade, citado no cerco; nenhuma estrutura escavada foi identificada com ele." },
      { name: "Al-Mina (porto sul, fases posteriores)", lat: 33.2650, lng: 35.2000, confidence: "provavel", radiusM: 200, note: "Área escavada ao sul da península, com banhos e ruas romanas sobre o porto antigo." },
    ],
    sources: [
      "Escavações de Maurice Chéhab (desde 1946) nas áreas de Al-Mina e Al-Bass; dossiê UNESCO de Tiro",
      "Trabalhos arqueológicos e topográficos franco-libaneses recentes (equipe de Pierre-Louis Gatier)",
    ],
  },
  {
    city: "Sardes",
    eraId: "helenistico",
    title: "Sardes helenística (templo de Ártemis)",
    periodLabel: "séc. III–I a.C.; acrópole lídia e cidade baixa grega",
    summary:
      "Antiga capital da Lídia sob o monte Tmolo, refeita como cidade grega no período helenístico: ginásio, teatro e o enorme templo de Ártemis, iniciado e nunca concluído. A sinagoga monumental e o complexo de banhos visíveis hoje são romanos tardios, séculos depois — a planta os marca como posteriores.",
    center: [38.4845, 28.0385],
    zoom: 14,
    areas: [
      { name: "Acrópole (cidadela lídia)", kind: "muralha", confidence: "provavel",
        polygon: [[38.4825,28.0395],[38.4822,28.0485],[38.4765,28.0488],[38.4768,28.0398]],
        note: "Espora íngreme do Tmolo com terraços de cantaria; fortificação famosa pela dificuldade de assalto." },
      { name: "Templo de Ártemis e recinto", kind: "templo", confidence: "estabelecido",
        polygon: [[38.4832,28.0312],[38.4830,28.0372],[38.4800,28.0374],[38.4802,28.0314]],
        note: "Templo jônico monumental junto ao rio Pactolo, iniciado no helenístico." },
      { name: "Cidade baixa", kind: "bairro", confidence: "discutido",
        polygon: [[38.4915,28.0335],[38.4912,28.0465],[38.4835,28.0468],[38.4838,28.0338]],
        note: "Bairros e edifícios públicos conhecidos por escavações pontuais; traçado geral aproximado." },
      { name: "Vale do Hermo (norte)", kind: "vale", confidence: "estabelecido",
        polygon: [[38.4960,28.0280],[38.4960,28.0520],[38.4915,28.0520],[38.4915,28.0280]],
        note: "Planície do rio Hermo (Gediz) ao norte da cidade." },
    ],
    marks: [
      { name: "Templo de Ártemis", lat: 38.4815, lng: 28.0345, confidence: "estabelecido", note: "Um dos maiores templos helenísticos; colunas ainda de pé, obra nunca concluída." },
      { name: "Acrópole de Sardes", lat: 38.4795, lng: 28.0440, confidence: "provavel", radiusM: 280, note: "Cidadela tomada por Ciro (546 a.C.) e cercada sem sucesso por Antíoco III." },
      { name: "Rio Pactolo (ouro lídio)", lat: 38.4820, lng: 28.0320, confidence: "provavel", radiusM: 180, note: "Riacho junto ao templo, ligado à cunhagem e ao refino de ouro lídio." },
      { name: "Ginásio e sinagoga (romanos, posteriores)", lat: 38.4883, lng: 28.0403, confidence: "estabelecido", note: "Complexo dos séc. II–III d.C. com a maior sinagoga antiga conhecida; comunidade judaica é anterior, o edifício não." },
    ],
    sources: [
      "Expedição de Princeton de Howard Crosby Butler (1910–1914)",
      "Archaeological Exploration of Sardis (Harvard e Cornell, desde 1958; direção de Nicholas Cahill)",
    ],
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
  {
    city: "Hebrom",
    eraId: "romano-nt",
    title: "Hebrom herodiana (recinto de Macpela)",
    periodLabel: "fim do séc. I a.C.–séc. I d.C.",
    summary:
      "Herodes cercou a caverna tradicional dos patriarcas com um recinto monumental de cantaria que sobrevive inteiro — a estrutura herodiana mais bem preservada fora de Jerusalém. A povoação judaica do Segundo Templo ocupava Tel Rumeida e o vale; as cavernas sob o recinto nunca foram escavadas.",
    center: [31.5258, 35.1060],
    zoom: 15,
    areas: [
      { name: "Recinto herodiano de Macpela", kind: "templo", confidence: "estabelecido",
        polygon: [[31.5256,35.1098],[31.5256,35.1117],[31.5239,35.1117],[31.5239,35.1098]],
        note: "Muros herodianos ainda de pé, hoje incorporados ao santuário de Abraão/Mesquita Ibrahimi." },
      { name: "Bairro do Segundo Templo (Tel Rumeida)", kind: "bairro", confidence: "provavel",
        polygon: [[31.5278,35.1000],[31.5276,35.1048],[31.5238,35.1052],[31.5234,35.1004]],
        note: "Casas e banhos rituais (mikvaot) escavados no tel." },
      { name: "Cidade do vale", kind: "bairro", confidence: "discutido",
        polygon: [[31.5272,35.1048],[31.5270,35.1098],[31.5236,35.1098],[31.5238,35.1052]],
        note: "Extensão da povoação no vale nesta época é aproximada." },
    ],
    marks: [
      { name: "Recinto de Herodes sobre Macpela", lat: 31.5247, lng: 35.1107, confidence: "estabelecido", note: "Estrutura herodiana íntegra; a caverna sob ela é tradição não escavada." },
      { name: "Bairro judaico de Tel Hebron", lat: 31.5252, lng: 35.1022, confidence: "provavel", radiusM: 160, note: "Bairro doméstico e industrial do período do Segundo Templo." },
      { name: "Mamre (recinto herodiano ao norte)", lat: 31.5410, lng: 35.1040, confidence: "discutido", radiusM: 300, note: "Outro recinto herodiano associado pela tradição aos carvalhos de Mamre." },
    ],
    sources: [
      "Escavações de Tel Hebron (Eisenberg, Ben-Shlomo e colegas, Autoridade de Antiguidades de Israel)",
      "Josefo, Antiguidades Judaicas — referências a Hebrom e Macpela",
    ],
  },
  {
    city: "Samaria",
    eraId: "romano-nt",
    title: "Sebaste herodiana (Samaria refundada)",
    periodLabel: "c. 27 a.C.–séc. I d.C.",
    summary:
      "Herodes refundou Samaria como Sebaste, em honra de Augusto: templo do imperador sobre a antiga acrópole israelita, cidade murada nas encostas e estádio. Fórum e teatro visíveis são em boa parte de fases romanas posteriores; a tradição do túmulo de João Batista é medieval.",
    center: [32.2762, 35.1935],
    zoom: 15,
    areas: [
      { name: "Augusteum (templo de Augusto)", kind: "templo", confidence: "provavel",
        polygon: [[32.2776,35.1874],[32.2776,35.1916],[32.2754,35.1916],[32.2754,35.1874]],
        note: "Templo herodiano sobre plataforma na acrópole, sobre o palácio israelita." },
      { name: "Cidade herodiana murada", kind: "muralha", confidence: "discutido",
        polygon: [[32.2805,35.1865],[32.2800,35.2005],[32.2718,35.2008],[32.2722,35.1870]],
        note: "Circuito herodiano reconstruído por trechos; contorno aproximado." },
      { name: "Bairros e edifícios públicos (leste)", kind: "bairro", confidence: "provavel",
        polygon: [[32.2785,35.1916],[32.2782,35.1995],[32.2730,35.1998],[32.2732,35.1918]],
        note: "Fórum, basílica e teatro nas encostas orientais, com fases dos séc. II–III d.C." },
    ],
    marks: [
      { name: "Templo de Augusto (Augusteum)", lat: 32.2766, lng: 35.1895, confidence: "provavel", radiusM: 110, note: "Escadaria e plataforma escavadas; elevação do templo é reconstruída." },
      { name: "Estádio", lat: 32.2792, lng: 35.1930, confidence: "provavel", radiusM: 160, note: "Pista ao norte da acrópole, de época herodiana/romana." },
      { name: "Fórum e teatro (fases posteriores)", lat: 32.2748, lng: 35.1975, confidence: "provavel", radiusM: 160, note: "Edifícios romanos dos séc. II–III d.C. sobre a cidade herodiana." },
      { name: "Túmulo de João Batista (tradição)", lat: 32.2758, lng: 35.1955, confidence: "discutido", radiusM: 220, note: "Tradição medieval ligada a Sebastia; sem confirmação arqueológica do séc. I." },
    ],
    sources: [
      "Expedição de Harvard (1908–1910) e expedição conjunta de Crowfoot e Kenyon (1931–1935)",
      "Josefo, Antiguidades Judaicas e Guerra dos Judeus — refundação de Sebaste por Herodes",
    ],
  },
  {
    city: "Cesareia Marítima",
    eraId: "romano-nt",
    title: "Cesareia de Herodes (porto de Sebastos)",
    periodLabel: "c. 22 a.C.–séc. I d.C.",
    summary:
      "Cidade-porto construída por Herodes sobre a antiga Torre de Estratão: quebra-mares de concreto hidráulico formando o maior porto artificial do Mediterrâneo oriental, templo de Roma e Augusto voltado ao mar, palácio sobre promontório, teatro e hipódromo. É a Cesareia de Atos e da inscrição de Pilatos.",
    center: [32.5000, 34.8915],
    zoom: 15,
    areas: [
      { name: "Porto de Sebastos", kind: "agua", confidence: "estabelecido",
        polygon: [[32.5045,34.8835],[32.5042,34.8910],[32.4975,34.8912],[32.4978,34.8838]],
        note: "Bacia entre os quebra-mares norte e sul, hoje em grande parte submersos." },
      { name: "Plataforma do templo de Roma e Augusto", kind: "templo", confidence: "provavel",
        polygon: [[32.5018,34.8912],[32.5016,34.8942],[32.4998,34.8944],[32.5000,34.8914]],
        note: "Templo sobre plataforma diante do porto, escavado nas fundações." },
      { name: "Palácio do promontório", kind: "palacio", confidence: "provavel",
        polygon: [[32.4998,34.8878],[32.4996,34.8914],[32.4972,34.8916],[32.4974,34.8880]],
        note: "Palácio de Herodes avançando sobre o mar, com piscina decorativa." },
      { name: "Cidade, teatro e hipódromo", kind: "bairro", confidence: "provavel",
        polygon: [[32.5045,34.8910],[32.5042,34.8975],[32.4935,34.8978],[32.4938,34.8912]],
        note: "Malha urbana herodiana e romana; teatro ao sul e hipódromo junto à costa." },
    ],
    marks: [
      { name: "Quebra-mares de Sebastos", lat: 32.5010, lng: 34.8875, confidence: "estabelecido", note: "Estruturas de concreto com pozolana importada, mapeadas sob a água." },
      { name: "Teatro herodiano", lat: 32.4958, lng: 34.8922, confidence: "estabelecido", note: "Teatro voltado ao Mediterrâneo, ainda usado para espetáculos." },
      { name: "Palácio do promontório (pretório?)", lat: 32.4985, lng: 34.8895, confidence: "discutido", radiusM: 140, note: "Residência de Herodes e depois dos governadores; identificar salas com episódios de Atos é conjectura." },
      { name: "Inscrição de Pilatos (Tiberieum)", lat: 32.5006, lng: 34.8936, confidence: "discutido", radiusM: 160, note: "Bloco reutilizado com o nome e título de Pôncio Pilatos, achado no teatro; edifício original é reconstruído." },
      { name: "Aqueduto (norte)", lat: 32.5062, lng: 34.8952, confidence: "estabelecido", note: "Aqueduto elevado trazendo água das fontes do Carmelo." },
    ],
    sources: [
      "Escavações de Cesareia (Levine e Netzer, Sociedade de Exploração de Israel; equipes israelenses e norte-americanas)",
      "Josefo, Antiguidades Judaicas 15 e Guerra dos Judeus 1 — construção de Cesareia e do porto",
    ],
  },
  {
    city: "Cafarnaum",
    eraId: "romano-nt",
    title: "Cafarnaum do século I (vila de pescadores)",
    periodLabel: "séc. I a.C.–I d.C.; sinagoga visível é posterior",
    summary:
      "Vila judaica de basalto na margem norte do mar da Galileia, feita de quarteirões de casas em torno de pátios (insulae). A sinagoga branca visível hoje é dos séc. IV–V, sobre fundações de basalto mais antigas; a casa sob a igreja octogonal é venerada desde cedo como casa de Pedro, sem prova do proprietário.",
    center: [32.8811, 35.5752],
    zoom: 16,
    areas: [
      { name: "Bairro de insulae (basalto)", kind: "bairro", confidence: "estabelecido",
        polygon: [[32.8822,35.5732],[32.8820,35.5772],[32.8798,35.5774],[32.8800,35.5734]],
        note: "Quarteirões domésticos escavados dos dois lados da rua principal norte–sul." },
      { name: "Área da sinagoga", kind: "templo", confidence: "provavel",
        polygon: [[32.8820,35.5746],[32.8819,35.5760],[32.8810,35.5761],[32.8811,35.5747]],
        note: "Sinagoga de calcário dos séc. IV–V sobre fundações de basalto anteriores, talvez do séc. I." },
      { name: "Margem do lago e ancoradouro", kind: "agua", confidence: "provavel",
        polygon: [[32.8800,35.5728],[32.8798,35.5780],[32.8782,35.5782],[32.8784,35.5730]],
        note: "Margem com instalações de pesca e pequenos molhes de basalto." },
    ],
    marks: [
      { name: "Sinagoga (fundação antiga sob a atual)", lat: 32.8815, lng: 35.5753, confidence: "provavel", radiusM: 60, note: "O edifício branco é tardio; as fundações de basalto podem ser da sinagoga do séc. I (Lc 7)." },
      { name: "Casa de Pedro (tradição)", lat: 32.8805, lng: 35.5754, confidence: "discutido", radiusM: 60, note: "Casa do séc. I sob a igreja octogonal bizantina, venerada desde o séc. IV; proprietário não comprovado." },
      { name: "Rua principal da vila", lat: 32.8810, lng: 35.5762, confidence: "provavel", radiusM: 90, note: "Eixo norte–sul entre sinagoga, casas e margem do lago." },
      { name: "Bairro oriental (setor grego ortodoxo)", lat: 32.8812, lng: 35.5782, confidence: "provavel", radiusM: 130, note: "Ocupação romana e bizantina escavada no setor oriental." },
    ],
    sources: [
      "Escavações franciscanas da Custódia da Terra Santa (Corbo e Loffreda, 1968–1986)",
      "Escavações do setor oriental (Tzaferis, Autoridade de Antiguidades de Israel)",
    ],
  },
  {
    city: "Damasco",
    eraId: "romano-nt",
    title: "Damasco romana (Rua Direita)",
    periodLabel: "séc. I a.C.–I d.C.; portas atuais são posteriores",
    summary:
      "Cidade antiga no oásis do rio Barada, refeita com malha ortogonal grega e romana: a Rua Direita (Via Recta) cruza a cidade de leste a oeste e o grande recinto do templo de Júpiter — antes de Hadad, depois mesquita omíada — domina o noroeste. É a Damasco de Atos 9; a casa de Ananias é tradição localizada sem prova.",
    center: [33.5105, 36.3085],
    zoom: 14,
    areas: [
      { name: "Cidade murada (oval romana)", kind: "muralha", confidence: "provavel",
        polygon: [[33.5145,36.3005],[33.5142,36.3175],[33.5058,36.3178],[33.5060,36.3008]],
        note: "Contorno da cidade antiga preservado no traçado da cidade velha atual." },
      { name: "Recinto do templo de Júpiter", kind: "templo", confidence: "estabelecido",
        polygon: [[33.5128,36.3022],[33.5126,36.3088],[33.5102,36.3090],[33.5104,36.3024]],
        note: "Grande recinto sagrado reutilizado pela mesquita omíada; propileus romano ainda de pé a oeste." },
      { name: "Eixo da Rua Direita", kind: "bairro", confidence: "provavel",
        polygon: [[33.5102,36.3008],[33.5100,36.3178],[33.5086,36.3178],[33.5088,36.3008]],
        note: "Avenida colunada leste–oeste; o traçado atual segue o romano, alguns metros acima do nível antigo." },
      { name: "Rio Barada (norte)", kind: "agua", confidence: "estabelecido",
        polygon: [[33.5165,36.2980],[33.5162,36.3190],[33.5145,36.3192],[33.5148,36.2982]],
        note: "Rio que irriga o oásis de Damasco, ao norte da cidade antiga." },
    ],
    marks: [
      { name: "Propileus do templo de Júpiter", lat: 33.5116, lng: 36.3038, confidence: "estabelecido", note: "Colunas da entrada monumental do recinto, na extremidade do souq." },
      { name: "Rua Direita (Via Recta)", lat: 33.5093, lng: 36.3130, confidence: "estabelecido", note: "Rua de Atos 9:11; colunas romanas ainda visíveis no trecho oriental." },
      { name: "Porta oriental (Bab Sharqi)", lat: 33.5094, lng: 36.3178, confidence: "estabelecido", note: "Porta romana no fim da Rua Direita; a forma atual é do séc. III d.C." },
      { name: "Casa de Ananias (tradição)", lat: 33.5088, lng: 36.3152, confidence: "discutido", radiusM: 260, note: "Capela tradicional junto à muralha oriental; localização sem confirmação arqueológica." },
      { name: "Templo de Hadad (sob o recinto)", lat: 33.5114, lng: 36.3066, confidence: "discutido", radiusM: 220, note: "Santuário arameu anterior sob o recinto romano/omíada, conhecido sobretudo por textos." },
    ],
    sources: [
      "Dossiê UNESCO da cidade antiga de Damasco e topografia da cidade romana",
      "Atos 9 e Josefo — referências à Damasco do séc. I",
    ],
  },
  {
    city: "Antioquia da Síria",
    eraId: "igreja-primitiva",
    title: "Antioquia do Orontes (igreja de Atos)",
    periodLabel: "séc. I d.C.; cidade em grande parte soterrada",
    summary:
      "Capital selêucida e depois romana entre o rio Orontes e o monte Sílpio, com grande rua colunada e bairro na ilha do rio. Quase tudo está sob a Antakya moderna e sedimentos do rio: a planta é reconstrução topográfica, e lugares como a caverna de Pedro são tradição, não achado do séc. I.",
    center: [36.2020, 36.1720],
    zoom: 14,
    areas: [
      { name: "Cidade na planície (sob Antakya)", kind: "discutida", confidence: "discutido",
        polygon: [[36.2120,36.1550],[36.2115,36.1780],[36.1960,36.1785],[36.1965,36.1555]],
        note: "Malha urbana helenística e romana soterrada; contorno reconstruído por fontes e sondagens." },
      { name: "Muralhas do monte Sílpio", kind: "muralha", confidence: "provavel",
        polygon: [[36.2080,36.1760],[36.2075,36.1920],[36.1900,36.1925],[36.1905,36.1765]],
        note: "Trechos de muralha ainda visíveis subindo a encosta oriental." },
      { name: "Rio Orontes e ilha", kind: "agua", confidence: "provavel",
        polygon: [[36.2160,36.1460],[36.2155,36.1620],[36.1940,36.1625],[36.1945,36.1465]],
        note: "O rio bordejava a cidade a oeste; o bairro da ilha, ao norte, abrigou palácio e circo em fases posteriores." },
    ],
    marks: [
      { name: "Rua colunada principal (eixo)", lat: 36.2020, lng: 36.1650, confidence: "discutido", radiusM: 450, note: "Grande avenida norte–sul pavimentada e colunada (Herodes e Tibério, segundo Josefo); eixo aproximado sob a cidade atual." },
      { name: "Bairro da ilha do Orontes", lat: 36.2105, lng: 36.1585, confidence: "discutido", radiusM: 420, note: "Terceiro recinto murado na ilha; edifícios imperiais são sobretudo posteriores ao séc. I." },
      { name: "Caverna de Pedro (tradição)", lat: 36.2097, lng: 36.1778, confidence: "discutido", radiusM: 220, note: "Igreja-caverna na encosta do Sílpio ligada pela tradição à comunidade primitiva; sem prova do séc. I." },
      { name: "Cidadela do Sílpio", lat: 36.1955, lng: 36.1845, confidence: "provavel", radiusM: 320, note: "Fortaleza no alto do monte, sobre a cidade." },
    ],
    sources: [
      "Expedição de Princeton a Antioquia (1932–1939) — rua colunada, mosaicos e topografia",
      "Josefo e Libânio — descrições da cidade e da rua principal",
    ],
  },
  {
    city: "Corinto",
    eraId: "igreja-primitiva",
    title: "Corinto romana de Paulo",
    periodLabel: "c. 50 d.C. (colônia romana refundada)",
    summary:
      "Colônia romana sobre a antiga cidade grega, entre os portos de Lequeu e Cencreia, sob a cidadela do Acrocorinto. Fórum, templo de Apolo arcaico ainda de pé e o bema — plataforma de julgamento onde Paulo compareceu diante de Gálio (At 18), na identificação plausível dos escavadores.",
    center: [37.9000, 22.8755],
    zoom: 14,
    areas: [
      { name: "Fórum romano e lojas", kind: "bairro", confidence: "estabelecido",
        polygon: [[37.9068,22.8762],[37.9066,22.8812],[37.9046,22.8814],[37.9048,22.8764]],
        note: "Praça cívica escavada da colônia, com lojas e edifícios administrativos." },
      { name: "Colina do templo de Apolo", kind: "templo", confidence: "estabelecido",
        polygon: [[37.9066,22.8752],[37.9064,22.8782],[37.9050,22.8784],[37.9052,22.8754]],
        note: "Templo dórico do séc. VI a.C. dominando o fórum pelo norte." },
      { name: "Acrocorinto (cidadela)", kind: "muralha", confidence: "estabelecido",
        polygon: [[37.8925,22.8652],[37.8922,22.8762],[37.8862,22.8765],[37.8865,22.8655]],
        note: "Rocha fortificada ao sul, com fonte e santuários no topo." },
      { name: "Estrada de Lequeu (norte)", kind: "bairro", confidence: "provavel",
        polygon: [[37.9105,22.8772],[37.9102,22.8792],[37.9066,22.8794],[37.9068,22.8774]],
        note: "Via pavimentada do porto de Lequeu entrando no fórum pelo propileu." },
    ],
    marks: [
      { name: "Bema (tribunal)", lat: 37.9058, lng: 22.8786, confidence: "provavel", radiusM: 70, note: "Plataforma escavada no fórum; ligá-la ao julgamento de Paulo (At 18:12) é plausível, não provado." },
      { name: "Templo de Apolo", lat: 37.9059, lng: 22.8775, confidence: "estabelecido", note: "Sete colunas dóricas arcaicas ainda de pé." },
      { name: "Fonte de Pirene", lat: 37.9055, lng: 22.8798, confidence: "estabelecido", note: "Fonte monumental junto ao fórum, abastecida por reservatórios subterrâneos." },
      { name: "Inscrição de Erasto (área)", lat: 37.9066, lng: 22.8810, confidence: "discutido", radiusM: 160, note: "Pavimento doado por “Erasto, edil”, junto ao teatro; identificar com o Erasto de Rm 16:23 é hipótese conhecida." },
      { name: "Acrocorinto", lat: 37.8895, lng: 22.8705, confidence: "estabelecido", note: "Cidadela que guardava o istmo, visível de toda a cidade." },
    ],
    sources: [
      "Corinth Excavations da American School of Classical Studies at Athens (desde 1896)",
    ],
  },
  {
    city: "Atenas",
    eraId: "igreja-primitiva",
    title: "Atenas do século I (Areópago)",
    periodLabel: "c. 50 d.C.; monumentos clássicos ainda de pé",
    summary:
      "Cidade grega sob domínio romano, menor que no auge clássico e sem muralha plena nesta época: Acrópole com o Partenon, ágora antiga ao noroeste, ágora romana a leste e a rocha do Areópago entre as duas — o cenário do discurso de Paulo em Atos 17. A sinagoga mencionada no texto não foi localizada.",
    center: [37.9725, 23.7250],
    zoom: 15,
    areas: [
      { name: "Acrópole", kind: "templo", confidence: "estabelecido",
        polygon: [[37.9728,23.7228],[37.9726,23.7282],[37.9702,23.7284],[37.9704,23.7230]],
        note: "Rocha sagrada com Partenon, Erecteion e Propileus." },
      { name: "Ágora antiga", kind: "bairro", confidence: "estabelecido",
        polygon: [[37.9762,23.7202],[37.9760,23.7248],[37.9732,23.7250],[37.9734,23.7204]],
        note: "Praça cívica e comercial escavada, com o templo de Hefesto na colina ocidental." },
      { name: "Ágora romana", kind: "bairro", confidence: "estabelecido",
        polygon: [[37.9752,23.7258],[37.9750,23.7288],[37.9734,23.7290],[37.9736,23.7260]],
        note: "Mercado romano financiado por César e Augusto, com a Torre dos Ventos." },
      { name: "Circuito clássico das muralhas", kind: "muralha", confidence: "discutido",
        polygon: [[37.9795,23.7145],[37.9788,23.7365],[37.9648,23.7370],[37.9655,23.7150]],
        note: "Traçado clássico para escala; no séc. I a cidade não tinha muralha completa em uso." },
    ],
    marks: [
      { name: "Areópago", lat: 37.9724, lng: 23.7231, confidence: "estabelecido", note: "Rocha a oeste da Acrópole, sede tradicional do conselho; cenário de At 17." },
      { name: "Partenon", lat: 37.9715, lng: 23.7257, confidence: "estabelecido", note: "Templo de Atena do séc. V a.C., intacto nesta época." },
      { name: "Ágora antiga (estoa de Átalo)", lat: 37.9747, lng: 23.7224, confidence: "estabelecido", note: "Centro cívico onde Paulo “discutia cada dia” (At 17:17), na leitura usual do texto." },
      { name: "Torre dos Ventos", lat: 37.9742, lng: 23.7270, confidence: "estabelecido", note: "Relógio de água e de sol helenístico junto à ágora romana." },
      { name: "Sinagoga de Atenas — não localizada", lat: 37.9740, lng: 23.7240, confidence: "discutido", radiusM: 350, note: "At 17:17 menciona a sinagoga; nenhum edifício foi identificado com ela." },
    ],
    sources: [
      "Escavações da ágora pela American School of Classical Studies at Athens (desde 1931)",
      "Serviço Arqueológico grego — Acrópole e ágora romana",
    ],
  },
  {
    city: "Éfeso",
    eraId: "igreja-primitiva",
    title: "Éfeso romana de Paulo",
    periodLabel: "c. 52–57 d.C. e séc. I–II; porto em assoreamento",
    summary:
      "Capital da província da Ásia entre os montes Pion e Coresso, com grande teatro, ágoras e rua do porto; o Artemísion, uma das maravilhas do mundo antigo, ficava fora da cidade, a nordeste. A biblioteca de Celso é do séc. II, posterior a Paulo — a planta a marca como tal.",
    center: [37.9425, 27.3495],
    zoom: 14,
    areas: [
      { name: "Cidade baixa (Curetes e ágora)", kind: "bairro", confidence: "estabelecido",
        polygon: [[37.9432,27.3362],[37.9428,27.3452],[37.9372,27.3455],[37.9376,27.3365]],
        note: "Rua principal, casas em terraço da elite e ágora comercial escavadas." },
      { name: "Artemísion (fora da cidade)", kind: "templo", confidence: "estabelecido",
        polygon: [[37.9510,27.3608],[37.9508,27.3668],[37.9478,27.3670],[37.9480,27.3610]],
        note: "Recinto do templo de Ártemis a nordeste, hoje uma coluna reerguida em área alagada." },
      { name: "Porto e rua do porto", kind: "agua", confidence: "provavel",
        polygon: [[37.9445,27.3262],[37.9442,27.3372],[37.9402,27.3375],[37.9405,27.3265]],
        note: "Bacia portuária assoreada pelo rio Caístro; a costa atual fica quilômetros a oeste." },
      { name: "Cidade alta (ágora estatal)", kind: "bairro", confidence: "provavel",
        polygon: [[37.9402,27.3392],[37.9400,27.3462],[37.9362,27.3465],[37.9364,27.3395]],
        note: "Ágora superior, pritaneu e templos imperiais na encosta sul." },
    ],
    marks: [
      { name: "Grande teatro", lat: 37.9417, lng: 27.3419, confidence: "estabelecido", note: "Teatro para dezenas de milhares, cenário do tumulto de Atos 19." },
      { name: "Ágora comercial (Tetrágonos)", lat: 37.9405, lng: 27.3410, confidence: "estabelecido", note: "Praça de mercado junto à rua do porto." },
      { name: "Artemísion", lat: 37.9495, lng: 27.3638, confidence: "estabelecido", note: "Fundação escavada do templo de Ártemis; a imagem e o culto são o pano de fundo de At 19." },
      { name: "Casas em terraço (elite)", lat: 37.9390, lng: 27.3415, confidence: "estabelecido", note: "Mansões romanas com mosaicos e afrescos sobre a rua dos Curetes." },
      { name: "Biblioteca de Celso (posterior)", lat: 37.9392, lng: 27.3419, confidence: "estabelecido", note: "Fachada de 114–117 d.C., décadas depois da estadia de Paulo." },
    ],
    sources: [
      "Escavações do Instituto Arqueológico Austríaco em Éfeso (desde 1895)",
      "Escavação do Artemísion por John Turtle Wood para o Museu Britânico (1863–1874)",
    ],
  },
  {
    city: "Roma",
    eraId: "igreja-primitiva",
    title: "Roma do século I (comunidade de Romanos)",
    periodLabel: "c. 57–64 d.C.; Coliseu ainda não existia",
    summary:
      "Capital do império em torno do Fórum, do Palatino dos imperadores e do Capitolino, com o Tibre a oeste e o bairro de Trastevere do outro lado do rio, onde vivia boa parte da comunidade judaica — e, provavelmente, os primeiros cristãos. O Coliseu só seria inaugurado em 80 d.C., depois de Paulo.",
    center: [41.8895, 12.4815],
    zoom: 14,
    areas: [
      { name: "Fórum Romano e fóruns imperiais", kind: "bairro", confidence: "estabelecido",
        polygon: [[41.8945,12.4812],[41.8942,12.4892],[41.8912,12.4895],[41.8915,12.4815]],
        note: "Vale cívico entre Capitolino e Palatino, com templos, basílicas e a Cúria." },
      { name: "Palatino (palácios imperiais)", kind: "palacio", confidence: "estabelecido",
        polygon: [[41.8902,12.4818],[41.8900,12.4902],[41.8862,12.4905],[41.8865,12.4820]],
        note: "Colina das residências de Augusto e dos imperadores seguintes." },
      { name: "Capitolino (templo de Júpiter)", kind: "templo", confidence: "provavel",
        polygon: [[41.8942,12.4792],[41.8940,12.4832],[41.8920,12.4834],[41.8922,12.4794]],
        note: "Colina sagrada com o templo de Júpiter Ótimo Máximo, refeito várias vezes." },
      { name: "Trastevere (além do Tibre)", kind: "discutida", confidence: "discutido",
        polygon: [[41.8925,12.4642],[41.8922,12.4742],[41.8855,12.4745],[41.8858,12.4645]],
        note: "Bairro popular e de imigrantes; presença judaica antiga é atestada, limites exatos são reconstruídos." },
      { name: "Rio Tibre e ilha Tiberina", kind: "agua", confidence: "estabelecido",
        polygon: [[41.8955,12.4732],[41.8952,12.4782],[41.8835,12.4785],[41.8838,12.4735]],
        note: "O rio bordejava o centro monumental e separava Trastevere." },
    ],
    marks: [
      { name: "Fórum Romano", lat: 41.8922, lng: 12.4852, confidence: "estabelecido", note: "Coração político e religioso da cidade." },
      { name: "Palatino", lat: 41.8883, lng: 12.4869, confidence: "estabelecido", note: "Palácios imperiais sobre o Circo Máximo." },
      { name: "Circo Máximo", lat: 41.8859, lng: 12.4857, confidence: "estabelecido", note: "Grande hipódromo entre Palatino e Aventino." },
      { name: "Comunidade judaica/cristã (Trastevere)", lat: 41.8890, lng: 12.4690, confidence: "discutido", radiusM: 520, note: "Área provável das primeiras comunidades; nenhum edifício do séc. I foi identificado." },
      { name: "Coliseu (posterior a Paulo)", lat: 41.8902, lng: 12.4922, confidence: "estabelecido", note: "Anfiteatro flaviano inaugurado em 80 d.C.; no tempo de Paulo havia ali o lago da Casa Dourada de Nero." },
    ],
    sources: [
      "Escavações e topografia do Fórum, Palatino e Capitolino (Parque Arqueológico do Coliseu)",
      "Josefo, Tácito e Suetônio — referências à comunidade judaica e aos cristãos em Roma",
    ],
  },
];

/** Épocas do atlas em ordem cronológica (ids de eras.py no backend). */
export const CITY_PLAN_ERA_ORDER = [
  "patriarcas",
  "exodo-conquista",
  "juizes",
  "monarquia-unida",
  "reinos-divididos",
  "exilio",
  "persa",
  "helenistico",
  "romano-nt",
  "igreja-primitiva",
] as const;

function eraIndex(eraId: string): number {
  const index = (CITY_PLAN_ERA_ORDER as readonly string[]).indexOf(eraId);
  return index === -1 ? CITY_PLAN_ERA_ORDER.length : index;
}

/**
 * Planta representativa de uma época para o atlas. Jerusalém tem prioridade
 * quando existe planta dela na época (comportamento original do atlas);
 * nas demais épocas, a primeira planta da época em ordem cronológica.
 */
export function cityPlanForEra(eraId: string | null | undefined): CityPlan | null {
  if (!eraId) return null;
  const plans = CITY_PLANS.filter((plan) => plan.eraId === eraId);
  return plans.find((plan) => plan.city === "Jerusalém") ?? plans[0] ?? null;
}

export const CITY_PLAN_CONFIDENCE_LABEL: Record<CityPlanConfidence, string> = {
  estabelecido: "bem estabelecido",
  provavel: "provável",
  discutido: "discutido",
};

function normalizeName(name: string): string {
  return name
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .trim()
    .toLocaleLowerCase("pt-BR");
}

/**
 * Plantas de uma cidade pelo nome (ex.: etapa "Jerusalém" do mapa do estudo),
 * em ordem cronológica. Aceita variação de acento/caixa e, se não houver
 * nome exato, um prefixo inequívoco ("Cesareia" → "Cesareia Marítima",
 * "Antioquia" → "Antioquia da Síria").
 */
export function cityPlansForCity(city: string): CityPlan[] {
  const norm = normalizeName(city);
  if (!norm) return [];
  const exact = CITY_PLANS.filter((plan) => normalizeName(plan.city) === norm);
  const matches = exact.length
    ? exact
    : CITY_PLANS.filter((plan) => {
        const planCity = normalizeName(plan.city);
        return planCity.startsWith(`${norm} `) || norm.startsWith(`${planCity} `);
      });
  // Prefixo que aponta para mais de uma cidade é ambíguo: não adivinhar.
  if (!exact.length && new Set(matches.map((plan) => plan.city)).size > 1) return [];
  return [...matches].sort((a, b) => eraIndex(a.eraId) - eraIndex(b.eraId));
}

/** Ano assinado (a.C. negativo) → época do atlas, pelos limites de eras.py. */
function eraForYear(signedYear: number): string {
  if (signedYear < -1450) return "patriarcas";
  if (signedYear < -1200) return "exodo-conquista";
  if (signedYear < -1050) return "juizes";
  if (signedYear < -931) return "monarquia-unida";
  if (signedYear < -586) return "reinos-divididos";
  if (signedYear < -539) return "exilio";
  if (signedYear < -332) return "persa";
  if (signedYear < -63) return "helenistico";
  if (signedYear < 30) return "romano-nt";
  return "igreja-primitiva";
}

const ROMAN_CENTURIES: Record<string, number> = {
  i: 1, ii: 2, iii: 3, iv: 4, v: 5, vi: 6, vii: 7, viii: 8, ix: 9, x: 10,
  xi: 11, xii: 12, xiii: 13, xiv: 14, xv: 15, xvi: 16, xvii: 17, xviii: 18,
};

/** Extrai um ano assinado de "701 a.C.", "50 d.C." ou "século VIII a.C.". */
function yearFromHint(text: string): number | null {
  // Intervalo "1000–930 a.C.": vale o meio do intervalo, não o ano final.
  const rangeMatch = text.match(/(\d{1,4})\s*[\u2013\u2014-]\s*(\d{1,4})\s*(a\.?\s?c\.?|d\.?\s?c\.?)/);
  if (rangeMatch) {
    const midYear = Math.round((Number(rangeMatch[1]) + Number(rangeMatch[2])) / 2);
    return rangeMatch[3].startsWith("a") ? -midYear : midYear;
  }
  const yearMatch = text.match(/(\d{1,4})\s*(a\.?\s?c\.?|d\.?\s?c\.?)/);
  if (yearMatch) {
    const year = Number(yearMatch[1]);
    return yearMatch[2].startsWith("a") ? -year : year;
  }
  const centuryMatch = text.match(
    /(?:seculo|sec\.?)\s+(xviii|xvii|xvi|xv|xiv|xiii|xii|xi|x|ix|viii|vii|vi|v|iv|iii|ii|i|\d{1,2})\s*(a\.?\s?c\.?|d\.?\s?c\.?)?/,
  );
  if (centuryMatch) {
    const century = ROMAN_CENTURIES[centuryMatch[1]] ?? Number(centuryMatch[1]);
    if (!century) return null;
    // Meio do século como ano representativo; sem a.C./d.C., século I é d.C.
    // e os demais são lidos como a.C. (uso comum nos estudos do Antigo Testamento).
    const isBc = centuryMatch[2] ? centuryMatch[2].startsWith("a") : century > 1;
    const midYear = (century - 1) * 100 + 50;
    return isBc ? -midYear : midYear;
  }
  return null;
}

/**
 * Sinais textuais de época, do mais específico ao mais genérico. O texto já
 * vem normalizado sem acentos. "Jesus/Herodes" aponta para romano-nt mesmo
 * em cidade cuja planta mais próxima é a da igreja primitiva (e vice-versa
 * com Paulo/Atos): quem resolve é a distância cronológica entre épocas.
 */
const ERA_HINTS: [RegExp, string][] = [
  [/igreja primitiva|atos dos apostolos|apostolo paulo|paulo|apocalipse|cartas de paulo|primeiros cristaos/, "igreja-primitiva"],
  [/herodes|jesus|cristo|evangelho|novo testamento|pilatos|romano|antonia|golgota/, "romano-nt"],
  [/helenistic|hasmoneu|macabeu|alexandre|seleucida|ptolomaic/, "helenistico"],
  [/persa|aquemenida|esdras|neemias|ciro|dario|retorno do exilio/, "persa"],
  [/exilio|cativeiro|nabucodonosor|babilonico/, "exilio"],
  [/reinos divididos|onri|acabe|jeroboao|ezequias|isaias|muralha larga|senaqueribe|assirio|reino do norte|reino de juda/, "reinos-divididos"],
  [/monarquia unida|davi|salomao|saul/, "monarquia-unida"],
  [/juizes|debora|gideao|sansao|samuel|abimeleque|ferro i\b/, "juizes"],
  [/exodo|moises|josue|conquista|bronze tardio/, "exodo-conquista"],
  [/patriarca|abraao|isaque|jaco|bronze medio/, "patriarcas"],
];

/**
 * Escolhe a planta pela datação do estudo quando houver sinal: ano/século
 * a.C./d.C. ou nomes de época no texto (título/período/descrição), mapeados
 * para a época do atlas. Se a cidade não tiver planta daquela época, vale a
 * cronologicamente mais próxima entre as disponíveis (empate: a mais antiga).
 * Sem sinal, devolve a planta mais recente com inferred=false, para a legenda
 * declarar isso — no mapa do estudo não há seletor de época (comparar épocas
 * é papel do atlas).
 */
export function suggestCityPlan(
  plans: CityPlan[],
  hintText: string,
): { plan: CityPlan; inferred: boolean } | null {
  if (!plans.length) return null;
  const sorted = [...plans].sort((a, b) => eraIndex(a.eraId) - eraIndex(b.eraId));
  const text = normalizeName(hintText);
  const year = yearFromHint(text);
  const targetEra =
    year !== null
      ? eraForYear(year)
      : (ERA_HINTS.find(([pattern]) => pattern.test(text))?.[1] ?? null);
  if (!targetEra) return { plan: sorted[sorted.length - 1], inferred: false };
  const target = eraIndex(targetEra);
  const closest = sorted.reduce((best, plan) =>
    Math.abs(eraIndex(plan.eraId) - target) < Math.abs(eraIndex(best.eraId) - target)
      ? plan
      : best,
  );
  return { plan: closest, inferred: true };
}
