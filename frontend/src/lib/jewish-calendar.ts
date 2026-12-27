/* Calendário judaico curado: meses a partir de Nisã (Êx 12,2, «primeiro
   mês» do ano das festas; o ano civil começa em Tisri). Datas são do
   calendário hebraico; o equivalente gregoriano muda a cada ano porque o
   ano é lunissolar, com mês extra (Adar II) em anos bissextos. Festa
   posterior à Torá é marcada como posterior, sem vender como mandamento. */
export type JewishMonth = { id: string; name: string; hebrew: string; season: string; gregorian: string; note: string };
export const JEWISH_MONTHS: JewishMonth[] = [
  { id: "nisa", name: "Nisã", hebrew: "נִיסָן", season: "primavera", gregorian: "março–abril", note: "Mês da saída do Egito: «este mês vos será o principal dos meses» (Êx 12,2). Colheita da cevada." },
  { id: "iyar", name: "Iyar", hebrew: "אִיָּר", season: "primavera", gregorian: "abril–maio", note: "Mês da contagem do ômer, entre Pessach e Shavuot." },
  { id: "siva", name: "Sivã", hebrew: "סִיוָן", season: "primavera–verão", gregorian: "maio–junho", note: "Mês de Shavuot e, na tradição, da entrega da Torá no Sinai." },
  { id: "tamuz", name: "Tamuz", hebrew: "תַּמּוּז", season: "verão", gregorian: "junho–julho", note: "Começo do verão seco; jejum do dia 17 lembra a brecha nos muros de Jerusalém." },
  { id: "av", name: "Av", hebrew: "אָב", season: "verão", gregorian: "julho–agosto", note: "Mês do luto pelo templo destruído (9 de Av) e também de consolo nas leituras das semanas seguintes." },
  { id: "elul", name: "Elul", hebrew: "אֱלוּל", season: "verão–outono", gregorian: "agosto–setembro", note: "Mês de arrependimento e preparação para as festas de Tisri; toca-se o shofar nas manhãs." },
  { id: "tisri", name: "Tisri", hebrew: "תִּשְׁרֵי", season: "outono", gregorian: "setembro–outubro", note: "Começo do ano civil e mês mais cheio: trombetas, expiação e cabanas. Colheita das frutas e do vinho." },
  { id: "cheshvan", name: "Cheshvan", hebrew: "חֶשְׁוָן", season: "outono", gregorian: "outubro–novembro", note: "Mês sem festa maior; começam as chuvas e a semeadura." },
  { id: "kislev", name: "Kislev", hebrew: "כִּסְלֵו", season: "outono–inverno", gregorian: "novembro–dezembro", note: "Mês de Chanucá, a festa da dedicação do templo no inverno." },
  { id: "tevet", name: "Tevet", hebrew: "טֵבֵת", season: "inverno", gregorian: "dezembro–janeiro", note: "Jejum do dia 10 lembra o começo do cerco de Jerusalém por Nabucodonosor." },
  { id: "shevat", name: "Shevat", hebrew: "שְׁבָט", season: "inverno", gregorian: "janeiro–fevereiro", note: "Meio do inverno; dia 15 é o ano novo das árvores na tradição rabínica." },
  { id: "adar", name: "Adar", hebrew: "אֲדָר", season: "inverno–primavera", gregorian: "fevereiro–março", note: "Mês de Purim e da alegria. Em ano bissexto hebraico entra Adar II antes de Nisã, para Pessach cair na primavera." },
];
export type FestivalKind = "biblica" | "posterior" | "jejum" | "ritmo";
export type JesusLink = "participou" | "tematica" | "sem-registro" | "posterior";
export type JewishFestival = {
  id: string; name: string; hebrew: string; month: number | null; day: number | null;
  dateLabel: string; kind: FestivalKind; color: string;
  meaning: string; jesus: string; jesusLink: JesusLink; references: string[]; terms: string[];
};
const f = (x: JewishFestival) => x;
export const JEWISH_FESTIVALS: JewishFestival[] = [
  f({ id: "pessach", name: "Pessach (Páscoa)", hebrew: "פֶּסַח", month: 0, day: 15, dateLabel: "15–21 de Nisã", kind: "biblica", color: "#b45309",
    meaning: "Memória da saída do Egito: o cordeiro, o sangue nas ombreiras e a pressa da libertação. Com os pães sem fermento, forma a grande festa da primavera; a família conta a história à mesa para os filhos perguntarem.",
    jesus: "Jesus celebrou a Páscoa com os discípulos na última ceia (Mt 26,17-30) e foi crucificado nessa festa; Paulo o chama «nosso Cordeiro pascal» (1Co 5,7). Os sinóticos e João datam a ceia e a crucificação em relação ao dia 15 com ênfases diferentes — divergência antiga, nomeada, sem harmonização forçada.",
    jesusLink: "participou", references: ["Êx 12,1-28", "Lv 23,4-8", "Dt 16,1-8", "Mt 26,17-30", "Jo 19,14", "1Co 5,7"], terms: ["pessach", "páscoa", "cordeiro pascal", "pães sem fermento"] }),
  f({ id: "primicias", name: "Primícias (Ômer)", hebrew: "עֹמֶר", month: 0, day: 16, dateLabel: "16 de Nisã (contagem de 49 dias)", kind: "biblica", color: "#65a30d",
    meaning: "Primeiro feixe da cevada levado ao sacerdote; daí contam-se sete semanas até Shavuot. A data exata era debatida entre fariseus e saduceus: «no dia seguinte ao sábado» (Lv 23,11) lia-se de dois jeitos.",
    jesus: "Paulo chama Cristo ressuscitado de «primícias dos que dormem» (1Co 15,20-23): o primeiro feixe que garante a colheita inteira. Ligação temática do Novo Testamento, não registro de Jesus celebrando o rito.",
    jesusLink: "tematica", references: ["Lv 23,9-14", "1Co 15,20-23"], terms: ["primícias", "ômer", "omer"] }),
  f({ id: "lag-baomer", name: "Lag BaOmer", hebrew: "לַ״ג בָּעוֹמֶר", month: 1, day: 18, dateLabel: "18 de Iyar", kind: "posterior", color: "#84cc16",
    meaning: "Dia 33 da contagem do ômer. Festa menor da tradição rabínica posterior, ligada a memórias dos discípulos de Rabi Akiva e, mais tarde, a fogueiras. Não está na Torá.",
    jesus: "Sem registro no Novo Testamento; é tradição posterior ao tempo de Jesus nas suas formas conhecidas.",
    jesusLink: "posterior", references: ["Lv 23,15-16"], terms: ["lag baomer"] }),
  f({ id: "shavuot", name: "Shavuot (Pentecostes)", hebrew: "שָׁבוּעוֹת", month: 2, day: 6, dateLabel: "6 de Sivã", kind: "biblica", color: "#ca8a04",
    meaning: "Festa das Semanas: fim da colheita do trigo, pães novos oferecidos e alegria com o estrangeiro, o órfão e a viúva (Dt 16,11). Na tradição judaica, também celebra a entrega da Torá no Sinai.",
    jesus: "É no Pentecostes, com judeus reunidos em Jerusalém para a festa, que o Espírito desce e Pedro prega (At 2). Jesus já tinha subido; a festa é o palco do nascimento público da igreja.",
    jesusLink: "tematica", references: ["Lv 23,15-21", "Dt 16,9-12", "Êx 19,1-20", "At 2,1-41"], terms: ["shavuot", "pentecostes", "festa das semanas"] }),
  f({ id: "jejum-tamuz", name: "Jejum de 17 de Tamuz", hebrew: "שִׁבְעָה עָשָׂר בְּתַמּוּז", month: 3, day: 17, dateLabel: "17 de Tamuz", kind: "jejum", color: "#57534e",
    meaning: "Jejum que abre três semanas de luto até 9 de Av: lembra a brecha aberta nos muros de Jerusalém no cerco babilônico (Jr 52,6-7) e, na tradição, também o cerco romano.",
    jesus: "Sem registro de Jesus guardando esse jejum; ele chorou sobre Jerusalém e anunciou a queda da cidade (Lc 19,41-44), o que a leitura cristã liga tematicamente ao luto, sem virar participação na data.",
    jesusLink: "sem-registro", references: ["Jr 52,6-7", "Zc 8,19", "Lc 19,41-44"], terms: ["17 de tamuz"] }),
  f({ id: "tisha-bav", name: "Tisha B'Av (9 de Av)", hebrew: "תִּשְׁעָה בְּאָב", month: 4, day: 9, dateLabel: "9 de Av", kind: "jejum", color: "#44403c",
    meaning: "O jejum mais pesado do ano: luto pela destruição do primeiro templo pelos babilônios (2Rs 25,8-9) e, na tradição, do segundo pelos romanos na mesma data. Lê-se Lamentações sentado no chão.",
    jesus: "Jesus anunciou que do templo «não ficará pedra sobre pedra» (Mt 24,2), décadas antes da destruição de 70 d.C. Ele não viveu a data como luto pelo segundo templo; a ligação é profética e temática.",
    jesusLink: "tematica", references: ["2Rs 25,8-9", "Lm 1,1-22", "Mt 24,1-2"], terms: ["tisha", "9 de av", "nove de av"] }),
  f({ id: "rosh-hashana", name: "Rosh Hashaná (Trombetas)", hebrew: "רֹאשׁ הַשָּׁנָה", month: 6, day: 1, dateLabel: "1–2 de Tisri", kind: "biblica", color: "#7c3aed",
    meaning: "«Memorial com toque de trombetas» (Lv 23,24): começo do ano civil, dia de descanso e shofar, abrindo dez dias de arrependimento até o Yom Kippur. Na tradição, também dia de juízo e coroação de Deus como Rei.",
    jesus: "Sem registro de Jesus celebrando a data nos evangelhos. A trombeta final que reúne os eleitos (Mt 24,31; 1Ts 4,16) é ligação temática posterior, marcada como leitura temática e não como prova de calendário.",
    jesusLink: "tematica", references: ["Lv 23,23-25", "Nm 29,1-6", "Mt 24,31", "1Ts 4,16"], terms: ["rosh hashaná", "trombetas", "shofar"] }),
  f({ id: "yom-kippur", name: "Yom Kippur (Expiação)", hebrew: "יוֹם כִּפּוּר", month: 6, day: 10, dateLabel: "10 de Tisri", kind: "biblica", color: "#6d28d9",
    meaning: "O dia mais santo do ano: jejum, descanso e o sumo sacerdote entrando uma vez por ano no Santo dos Santos com sangue, pelo povo e pelo santuário; o bode emissário levava os pecados para o deserto (Lv 16).",
    jesus: "Hebreus lê Jesus como sumo sacerdote que entrou «uma vez por todas» com o próprio sangue (Hb 9,11-14). É interpretação do Novo Testamento sobre o rito, não registro de Jesus participando do serviço do templo nesse dia.",
    jesusLink: "tematica", references: ["Lv 16,1-34", "Lv 23,26-32", "Hb 9,11-14", "Hb 10,19-22"], terms: ["yom kippur", "expiação", "bode emissário"] }),
  f({ id: "sucot", name: "Sucot (Cabanas)", hebrew: "סֻכּוֹת", month: 6, day: 15, dateLabel: "15–21 de Tisri", kind: "biblica", color: "#15803d",
    meaning: "Sete dias morando em cabanas de ramos, para lembrar que Israel morou em tendas no deserto depois do Egito (Lv 23,42-43). É também a festa da colheita final, a mais alegre do ano, com ramos e frutas nas mãos.",
    jesus: "João mostra Jesus em Jerusalém na festa das Cabanas, ensinando no templo e gritando «se alguém tem sede, venha a mim e beba» no último dia (Jo 7,2.14.37). João 1,14 diz que o Verbo «armou sua tenda» entre nós — eco temático da festa.",
    jesusLink: "participou", references: ["Lv 23,33-43", "Dt 16,13-15", "Jo 7,2-39", "Jo 1,14", "Ap 21,3"], terms: ["sucot", "cabanas", "tabernáculos", "festa das cabanas"] }),
  f({ id: "shemini-atzeret", name: "Shemini Atzeret / Simchat Torá", hebrew: "שְׁמִינִי עֲצֶרֶת", month: 6, day: 22, dateLabel: "22–23 de Tisri", kind: "posterior", color: "#16a34a",
    meaning: "O oitavo dia de assembleia solene fecha Sucot (Lv 23,36); na tradição posterior, Simchat Torá celebra terminar e recomeçar a leitura anual da Torá, dançando com os rolos.",
    jesus: "O «último dia, o grande dia da festa» em que Jesus oferece água viva (Jo 7,37) é esse fechamento de Sucot. A forma Simchat Torá é posterior.",
    jesusLink: "participou", references: ["Lv 23,36", "Nm 29,35-38", "Jo 7,37-39"], terms: ["shemini atzeret", "simchat torá"] }),
  f({ id: "chanuca", name: "Chanucá (Dedicação)", hebrew: "חֲנֻכָּה", month: 8, day: 25, dateLabel: "25 de Kislev – 2 de Tevet", kind: "posterior", color: "#2563eb",
    meaning: "Oito noites de velas lembrando a purificação e dedicação do templo depois da revolta dos macabeus contra Antíoco IV (1Mac 4,36-59). Não é festa da Torá: nasce no período intertestamentário.",
    jesus: "João registra Jesus em Jerusalém «na festa da Dedicação», no inverno, andando no pórtico de Salomão (Jo 10,22-23) — a festa já existia e ele estava lá.",
    jesusLink: "participou", references: ["1Mac 4,36-59", "Jo 10,22-23"], terms: ["chanucá", "hanucá", "dedicação", "festa das luzes"] }),
  f({ id: "jejum-tevet", name: "Jejum de 10 de Tevet", hebrew: "עֲשָׂרָה בְּטֵבֵת", month: 9, day: 10, dateLabel: "10 de Tevet", kind: "jejum", color: "#57534e",
    meaning: "Jejum que lembra o dia em que Nabucodonosor começou o cerco de Jerusalém (2Rs 25,1; Ez 24,1-2), caminho para a destruição lembrada em 9 de Av.",
    jesus: "Sem registro no Novo Testamento: nenhum evangelho mostra Jesus guardando esse jejum, e a ficha diz isso em vez de inventar ligação.",
    jesusLink: "sem-registro", references: ["2Rs 25,1", "Ez 24,1-2", "Zc 8,19"], terms: ["10 de tevet"] }),
  f({ id: "tu-bishvat", name: "Tu Bishvat (Árvores)", hebrew: "ט״וּ בִּשְׁבָט", month: 10, day: 15, dateLabel: "15 de Shevat", kind: "posterior", color: "#059669",
    meaning: "Ano novo das árvores na tradição rabínica: marca a idade das árvores frutíferas para dízimos e virou celebração da terra e dos frutos. Não é festa da Torá.",
    jesus: "Sem registro no Novo Testamento; é tradição rabínica posterior nas suas formas conhecidas.",
    jesusLink: "posterior", references: ["Lv 19,23-25"], terms: ["tu bishvat", "ano novo das árvores"] }),
  f({ id: "purim", name: "Purim", hebrew: "פּוּרִים", month: 11, day: 14, dateLabel: "14 de Adar (15 em Susã)", kind: "posterior", color: "#db2777",
    meaning: "Festa da virada no livro de Ester: o decreto de extermínio contra os judeus no império persa se volta contra Hamã. Lê-se Ester inteira, com barulho a cada nome de Hamã, presentes de comida e esmolas (Et 9,20-22). Nasce depois da Torá, no exílio.",
    jesus: "Sem registro de Jesus celebrando Purim nos evangelhos. A «festa dos judeus» de João 5,1 é debatida e não é identificada aqui como Purim sem prova.",
    jesusLink: "sem-registro", references: ["Et 9,20-32", "Jo 5,1"], terms: ["purim", "ester", "hamã"] }),
  f({ id: "shabat", name: "Shabat (sábado semanal)", hebrew: "שַׁבָּת", month: null, day: null, dateLabel: "toda semana, do pôr do sol de sexta ao de sábado", kind: "ritmo", color: "#92400e",
    meaning: "O ritmo que sustenta o ano inteiro: descanso, mesa em família e memória dupla — da criação (Êx 20,8-11) e da libertação do Egito (Dt 5,12-15). Não é uma data do círculo porque volta toda semana.",
    jesus: "Jesus ia à sinagoga no sábado «segundo o seu costume» (Lc 4,16), curou no sábado e disse que «o sábado foi feito por causa do homem» (Mc 2,27).",
    jesusLink: "participou", references: ["Êx 20,8-11", "Dt 5,12-15", "Lc 4,16", "Mc 2,27-28"], terms: ["shabat", "sábado"] }),
  f({ id: "rosh-chodesh", name: "Rosh Chodesh (lua nova)", hebrew: "רֹאשׁ חֹדֶשׁ", month: null, day: 1, dateLabel: "dia 1 de cada mês", kind: "ritmo", color: "#78716c",
    meaning: "Começo de cada mês lunar, com ofertas próprias (Nm 28,11-15) e trombetas (Nm 10,10). É o relógio do calendário: as festas caem em dias fixos do mês, e por isso passeiam pelo calendário gregoriano.",
    jesus: "Paulo cita «festa, lua nova ou sábados» como sombra das coisas que haviam de vir (Cl 2,16-17). Sem registro de Jesus marcando uma lua nova específica.",
    jesusLink: "tematica", references: ["Nm 28,11-15", "Nm 10,10", "Cl 2,16-17"], terms: ["rosh chodesh", "lua nova"] }),
];
export const FESTIVAL_KIND_LABEL: Record<FestivalKind, string> = {
  biblica: "Festa da Torá", posterior: "Posterior à Torá", jejum: "Jejum de luto", ritmo: "Ritmo do ano",
};
export const JESUS_LINK_LABEL: Record<JesusLink, string> = {
  participou: "Jesus participou", tematica: "Ligação temática", "sem-registro": "Sem registro no NT", posterior: "Tradição posterior",
};
/** Ângulo no círculo: Nisã no topo, meses no sentido horário. */
export function festivalAngle(festival: JewishFestival): number | null {
  if (festival.month === null || festival.day === null) return null;
  return festival.month * 30 + ((festival.day - 1) / 30) * 30;
}
export type CalendarStudy = {
  id: number; title: string; passage_label?: string | null; subtitle?: string | null;
  summary?: string | null; audience_age_group?: string | null;
};
const normalizeText = (value: string) =>
  value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLocaleLowerCase("pt-BR");
const BOOK_BY_ABBREV: Record<string, string> = {
  gn: "genesis", ex: "exodo", lv: "levitico", nm: "numeros", dt: "deuteronomio",
  js: "josue", et: "ester", "2rs": "2 reis", jr: "jeremias", ez: "ezequiel",
  lm: "lamentacoes", zc: "zacarias", mt: "mateus", mc: "marcos", lc: "lucas",
  jo: "joao", at: "atos", "1co": "1 corintios", "1ts": "1 tessalonicenses",
  cl: "colossenses", hb: "hebreus", ap: "apocalipse",
};
type PassageRange = { book: string; from: number; to: number };
function referenceRange(reference: string): PassageRange | null {
  const match = reference.trim().match(/^([1-3]?\s?[A-Za-zÀ-ÿ]{1,3})\s+(\d+)(?:,(\d+))?(?:\s*[-–]\s*(?:(\d+),)?(\d+))?/);
  if (!match) return null;
  const book = BOOK_BY_ABBREV[normalizeText(match[1].replace(/\s/g, ""))];
  if (!book) return null;
  const from = Number(match[2]);
  const to = match[4] ? Number(match[4]) : match[3] ? from : match[5] ? Number(match[5]) : from;
  return { book, from, to: Math.max(from, to) };
}
function passageLabelRange(label: string): PassageRange | null {
  const match = label.trim().match(/^(.+?)\s+(\d+)(?:\s*[-–]\s*(\d+))?(?:,.*)?$/);
  if (!match) return null;
  const from = Number(match[2]);
  return { book: normalizeText(match[1]), from, to: match[3] ? Math.max(from, Number(match[3])) : from };
}
/** Estudos publicados da passagem da festa, ou que a nomeiam. */
export function studiesForFestival(festival: JewishFestival, studies: CalendarStudy[], limit = 12): CalendarStudy[] {
  const ranges = festival.references.map(referenceRange).filter((range): range is PassageRange => Boolean(range));
  const terms = festival.terms.map((term) => new RegExp(`\\b${normalizeText(term).replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}`));
  return studies
    .map((study, index) => {
      const range = study.passage_label ? passageLabelRange(study.passage_label) : null;
      const passageHit = Boolean(range && ranges.some((ref) => ref.book === range.book && range.from <= ref.to && ref.from <= range.to));
      const nameHit = terms.some((term) => term.test(normalizeText(`${study.title} ${study.subtitle ?? ""} ${study.summary ?? ""}`)));
      return { study, index, score: (passageHit ? 2 : 0) + (nameHit ? 1 : 0) };
    })
    .filter((entry) => entry.score > 0)
    .sort((a, b) => b.score - a.score || a.index - b.index)
    .slice(0, limit)
    .map((entry) => entry.study);
}
