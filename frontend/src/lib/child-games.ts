// Jogos da faixa infantil do Bereia (decisão do Lucas, 2026-12-30):
// o destino público é o Bereia, não o Ecclesia institucional. Os jogos
// nascem do estudo infantil PUBLICADO e usam só o que a vitrine já
// mostra (etapas, personagens, lugares e imagens aprovadas), mais a
// biblioteca pública palavra→emoji/imagem que completa a memória e os
// jogos de palavra (paridade com o Ecclesia Kids, 2026-12-30). Jogar
// não pede login e não guarda nota, nome nem resultado no servidor.
// Baixar o PDF da história continua sendo download: só para quem tem
// conta, como manda a vitrine. O cartão de resultado vai assinado,
// com a cena da história, para a autoria viajar junto quando a
// família postar.
//
// Regra anti-entrega (aprendida no beta do Ecclesia Kids): emoji e
// imagem NUNCA aparecem onde a criança precisa descobrir a palavra
// (caça-palavras, cruzadas, forca, quem sou eu?). Emoji/imagem são o
// visual da memória; dica de jogo de palavra é só texto, e o texto da
// dica também não contém a própria palavra.

export const CHILD_GAME_KEYS = [
  "memoria", "quebra", "caca", "cruzadas", "forca", "quiz", "quem", "ordem",
] as const;
export type ChildGameKey = (typeof CHILD_GAME_KEYS)[number];

export const CHILD_GAME_LABELS: Record<ChildGameKey, string> = {
  memoria: "Jogo da memória",
  quebra: "Quebra-cabeça",
  caca: "Caça-palavras",
  cruzadas: "Palavras cruzadas",
  forca: "Jogo da forca",
  quiz: "Quiz da história",
  quem: "Quem sou eu?",
  ordem: "Ordenar a história",
};

export const BEREIA_SIGNATURE = "Bereia · © 2026 Lucas Rebello";

/**
 * Miniatura da imagem pública do Bereia (``?w=`` no servidor, WebP em
 * cache). A cena aprovada tem ~1 MB e até 2048 px; a carta da memória
 * mostra ~150 px, então baixar o original no primeiro toque enrosca.
 * URL de fora do Bereia (ou já com ``w``) volta intacta.
 */
export function childImageThumb(url: string | undefined, width: 320 | 480 | 768 | 1024): string | undefined {
  if (!url) return url;
  if (!/\/api\/v1\/library\/(images|word-images\/files)\/[^/?#]+/.test(url)) return url;
  if (/[?&]w=/.test(url)) return url;
  return `${url}${url.includes("?") ? "&" : "?"}w=${width}`;
}

export function isChildGameKey(value: unknown): value is ChildGameKey {
  return typeof value === "string"
    && (CHILD_GAME_KEYS as readonly string[]).includes(value);
}

// --- Níveis (espelham o Ecclesia Kids) ---------------------------------

export const CHILD_LEVELS = ["facil", "medio", "dificil"] as const;
export type ChildLevel = (typeof CHILD_LEVELS)[number];

export const CHILD_LEVEL_LABELS: Record<ChildLevel, string> = {
  facil: "Fácil",
  medio: "Médio",
  dificil: "Difícil",
};

export function isChildLevel(value: unknown): value is ChildLevel {
  return typeof value === "string"
    && (CHILD_LEVELS as readonly string[]).includes(value);
}

/** Nível padrão ao abrir: fácil, menos a memória (médio, como no Ecclesia). */
export const CHILD_DEFAULT_LEVEL: Record<ChildGameKey, ChildLevel> = {
  memoria: "medio",
  quebra: "facil",
  caca: "facil",
  cruzadas: "facil",
  forca: "facil",
  quiz: "facil",
  quem: "facil",
  ordem: "facil",
};

/** Jogos que têm seletor de nível (ordenar é um só). */
export const CHILD_LEVELED_GAMES: readonly ChildGameKey[] = [
  "memoria", "quebra", "caca", "cruzadas", "forca", "quiz", "quem",
];

// peeks/hints/questions/rounds = null significa "sem limite" / "todas".
export const MEMORY_LEVELS: Record<ChildLevel, {
  pairs: number; peekMs: number; peeks: number | null;
}> = {
  facil: { pairs: 4, peekMs: 3000, peeks: null },
  medio: { pairs: 6, peekMs: 1800, peeks: 3 },
  dificil: { pairs: 8, peekMs: 1000, peeks: 1 },
};

export const PUZZLE_LEVELS: Record<ChildLevel, { size: number }> = {
  facil: { size: 3 },
  medio: { size: 4 },
  dificil: { size: 5 },
};

// Margem interna do quebra-cabeça: as peças usam os 86% do meio da
// imagem (7% de cada lado), para a moldura da ilustração não entregar
// as peças de borda/canto. É regra do jogo, igual ao Ecclesia — a
// prévia mostra o mesmo enquadramento do tabuleiro, para a criança
// comparar peça e imagem sem o canto "sumir" entre uma e outra.
export const PUZZLE_EDGE_CROP = 0.07;

// Grade proporcional à imagem: nível 3/4/5 é a base (3×3, 4×4, 5×5
// numa imagem quadrada), mas numa panorâmica 5×5 vira tiras achatadas
// de 2:1 e numa retrato vira tiras em pé — o beta leu isso como
// "imagem achatada" (iPad, Gênesis 1). Colunas/linhas acompanham a
// proporção natural mantendo o total de peças perto do nível, então
// cada peça fica perto do quadrado em retrato, paisagem e quadrada.
export function puzzleGridDimensions(
  size: number, imageRatio: number,
): { cols: number; rows: number } {
  const ratio = Math.min(10, Math.max(0.1, imageRatio || 1));
  const cols = Math.max(2, Math.round(size * Math.sqrt(ratio)));
  const rows = Math.max(2, Math.round(size / Math.sqrt(ratio)));
  return { cols, rows };
}

export const WORD_SEARCH_LEVELS: Record<ChildLevel, {
  words: number; vertical: boolean; reversed: boolean; hints: number | null;
}> = {
  facil: { words: 4, vertical: false, reversed: false, hints: null },
  medio: { words: 6, vertical: true, reversed: false, hints: 3 },
  dificil: { words: 12, vertical: true, reversed: true, hints: 1 },
};

export const CROSSWORD_LEVELS: Record<ChildLevel, { maxWords: number }> = {
  facil: { maxWords: 4 },
  medio: { maxWords: 6 },
  dificil: { maxWords: 8 },
};

export const HANGMAN_LEVELS: Record<ChildLevel, {
  maxErrors: number; maxLetters: number;
}> = {
  facil: { maxErrors: 8, maxLetters: 6 },
  medio: { maxErrors: 6, maxLetters: 8 },
  dificil: { maxErrors: 5, maxLetters: 12 },
};

export const QUIZ_LEVELS: Record<ChildLevel, { questions: number | null }> = {
  facil: { questions: 4 },
  medio: { questions: 6 },
  dificil: { questions: null },
};

export const WHO_AM_I_LEVELS: Record<ChildLevel, {
  rounds: number | null; options: number;
}> = {
  facil: { rounds: 4, options: 3 },
  medio: { rounds: 6, options: 4 },
  dificil: { rounds: null, options: 5 },
};

/** Configuração completa por jogo/nível, para tela e testes. */
export const CHILD_LEVEL_CONFIG = {
  memoria: MEMORY_LEVELS,
  quebra: PUZZLE_LEVELS,
  caca: WORD_SEARCH_LEVELS,
  cruzadas: CROSSWORD_LEVELS,
  forca: HANGMAN_LEVELS,
  quiz: QUIZ_LEVELS,
  quem: WHO_AM_I_LEVELS,
} as const;

// --- Texto seguro para compartilhar -------------------------------------

/** Resultado que viaja no link/OG: sem HTML, sem controle, curto. */
export function sanitizeChildResult(value: unknown, maxLength = 120): string {
  return String(value ?? "")
    .replace(/<[^>]*>/g, " ")
    .replace(/[<>]/g, " ")
    .replace(/[\u0000-\u001f\u007f]/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, maxLength)
    .trim();
}

export function buildChildGameUrl(
  origin: string,
  studyId: string | number,
  game?: ChildGameKey,
  result?: string,
): string {
  const base = String(origin || "").replace(/\/+$/, "");
  const path = `/estudo/${encodeURIComponent(String(studyId))}`;
  if (!game) return `${base}${path}`;
  const clean = sanitizeChildResult(result);
  const query = clean
    ? `?jogo=${game}&resultado=${encodeURIComponent(clean)}`
    : `?jogo=${game}`;
  return `${base}${path}${query}#jogos`;
}

export function buildChildGameShareText(title: string, game: ChildGameKey, result: string): string {
  return [
    `🎉 Terminei o jogo ${CHILD_GAME_LABELS[game]} da história “${title}” no Bereia!`,
    result,
    "Quer ler a história e jogar também?",
  ].filter(Boolean).join("\n");
}

// --- Normalização de palavras -------------------------------------------

/** Sem acento, minúsculo, só letras e espaço simples (chave de comparação). */
export function normalizeChildWord(value: unknown): string {
  return String(value ?? "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z\s]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

/** Só as letras, maiúsculas e sem acento: é o que entra na grade. */
export function childWordLetters(value: unknown): string {
  return normalizeChildWord(value).replace(/\s/g, "").toUpperCase();
}

const EMOJI_RE = /[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{FE0F}\u{200D}]/gu;

/** Tira emoji de uma dica (dica que entrega a palavra não é dica). */
export function stripChildEmoji(value: unknown): string {
  return String(value ?? "").replace(EMOJI_RE, "").replace(/\s+/g, " ").trim();
}

function text(value: unknown): string {
  if (typeof value === "string") return value.trim();
  if (typeof value === "number") return String(value);
  if (value && typeof value === "object") {
    const item = value as Record<string, unknown>;
    for (const key of ["title", "name", "explanation", "description", "content", "text", "summary"]) {
      const found = text(item[key]);
      if (found) return found;
    }
  }
  return "";
}
function list(value: unknown): any[] { return Array.isArray(value) ? value : []; }

export type ChildStage = { title: string; detail: string };
export type ChildCharacter = { name: string; role: string };

/** Etapas da história a partir do conteúdo público do estudo. */
export function childStages(study: any): ChildStage[] {
  const infographicSteps = list(study?.editorial_infographics?.illustrated?.steps);
  const source = infographicSteps.length ? infographicSteps
    : list(study?.structure).length ? list(study?.structure)
    : list(study?.visual_scenes);
  const seen = new Set<string>();
  const stages: ChildStage[] = [];
  for (const item of source) {
    const title = text(item?.title ?? item?.topic ?? item?.name);
    if (!title || seen.has(title.toLowerCase())) continue;
    seen.add(title.toLowerCase());
    stages.push({
      title,
      detail: text(item?.explanation ?? item?.description ?? item?.content ?? item?.summary),
    });
    if (stages.length >= 6) break;
  }
  return stages;
}

export function childCharacters(study: any): ChildCharacter[] {
  const seen = new Set<string>();
  const characters: ChildCharacter[] = [];
  for (const item of list(study?.characters)) {
    const name = text(item?.name);
    if (!name || seen.has(name.toLowerCase())) continue;
    seen.add(name.toLowerCase());
    characters.push({ name, role: text(item?.role) });
    if (characters.length >= 6) break;
  }
  return characters;
}

/** Embaralha sem repetir a ordem original quando dá (jogo não nasce pronto). */
export function shuffled<T>(items: T[], random: () => number = Math.random): T[] {
  const result = [...items];
  for (let i = result.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1));
    [result[i], result[j]] = [result[j], result[i]];
  }
  if (result.length > 2 && result.every((item, index) => item === items[index])) {
    [result[0], result[1]] = [result[1], result[0]];
  }
  return result;
}

export type QuizQuestion = { question: string; options: string[]; answer: string };

/** Quiz só com fatos do próprio estudo: ordem das etapas e personagens. */
export function buildChildQuiz(
  study: any,
  level: ChildLevel | (() => number) = "facil",
  random: () => number = Math.random,
): QuizQuestion[] {
  // Compatibilidade: buildChildQuiz(study, random) continua valendo.
  if (typeof level === "function") { random = level; level = "facil"; }
  const stages = childStages(study);
  const characters = childCharacters(study);
  const questions: QuizQuestion[] = [];
  const stageTitles = stages.map((stage) => stage.title);
  stages.forEach((stage, index) => {
    if (index === 0 || stageTitles.length < 3) return;
    const distractors = shuffled(stageTitles.filter((t) => t !== stage.title), random).slice(0, 2);
    questions.push({
      question: `Depois de “${stages[index - 1].title}”, o que acontece na história?`,
      options: shuffled([stage.title, ...distractors], random),
      answer: stage.title,
    });
  });
  if (stages.length >= 3) {
    questions.push({
      question: "Como a história começa?",
      options: shuffled([stages[0].title, ...shuffled(stageTitles.slice(1), random).slice(0, 2)], random),
      answer: stages[0].title,
    });
  }
  const withRole = characters.filter((character) => character.role);
  if (withRole.length >= 2) {
    const target = withRole[0];
    const distractors = shuffled(withRole.slice(1).map((c) => c.role), random).slice(0, 2);
    if (distractors.length) {
      questions.push({
        question: `Quem é ${target.name} nesta história?`,
        options: shuffled([target.role, ...distractors], random),
        answer: target.role,
      });
    }
  }
  if (characters.length >= 3) {
    questions.push({
      question: "Quem aparece nesta história?",
      options: shuffled([
        characters[0].name,
        ...shuffled(characters.slice(1).map((c) => c.name), random).slice(0, 2),
      ], random),
      answer: characters[0].name,
    });
  }
  const limit = QUIZ_LEVELS[level as ChildLevel].questions;
  return limit === null ? questions : questions.slice(0, limit);
}

// --- Palavras da história (biblioteca palavra→emoji/imagem) -------------

export type ChildWordLibraryItem = {
  word: string;
  emoji?: string | null;
  image_url?: string | null;
  imageUrl?: string | null;
};

export type ChildWordKind = "personagem" | "lugar" | "palavra";

export type ChildWord = {
  /** Forma de exibição (nome do personagem, lugar ou palavra da biblioteca). */
  word: string;
  /** Dica só em texto: sem emoji e sem conter a própria palavra. */
  hint: string;
  emoji?: string;
  imageUrl?: string;
  kind: ChildWordKind;
  /** Letras da grade: maiúsculas, sem acento e sem espaço. */
  letters: string;
  /** Cabe nos jogos de letra (2–14 letras sem espaço). */
  letterEligible: boolean;
};

// Pronome, artigo, preposição e verbo curto nunca viram palavra de jogo,
// mesmo se um dia entrarem na biblioteca por engano.
const BLOCKED_WORDS = new Set((
  "a o as os um uma uns umas de da do das dos em no na nos nas ao aos aas "
  + "que com sem por pelo pela pelos pelas para pra como mais mas muito muita "
  + "foi era eram sao esta estava estavam ser ter ir ver diz disse faz fez "
  + "vai vem quer pode deve ha ele ela eles elas seu sua seus suas meu minha "
  + "este esta estes estas isso esse essa aquele aquela quando onde tambem "
  + "ja nao sim e ou se lhe lhes me te nos vos eu tu voce voces nos "
  + "sobre entre ate apos antes depois porque entao assim apenas ainda "
  + "todo toda todos todas outro outra outros outras mesmo mesma"
).split(" "));

function hintRevealsWord(hint: string, word: string): boolean {
  const letters = childWordLetters(word);
  if (!letters) return true;
  const hintTokens = normalizeChildWord(hint).split(" ").filter(Boolean);
  return hintTokens.some((token) => token.toUpperCase() === letters
    || (letters.length >= 4 && token.toUpperCase().startsWith(letters)));
}

/** Dica segura: sem emoji; se revelar a palavra, cai na dica genérica. */
function safeHint(hint: string, word: string, fallback: string): string {
  const clean = stripChildEmoji(hint);
  if (!clean || hintRevealsWord(clean, word)) return fallback;
  return clean.length > 140 ? `${clean.slice(0, 137).trim()}…` : clean;
}

function geographyNames(study: any): string[] {
  const names: string[] = [];
  const push = (value: unknown) => {
    const name = text(value);
    if (name) names.push(name);
  };
  for (const item of list(study?.geography)) push(item?.place_name ?? item?.name ?? item?.place);
  const geo = study?.geography && !Array.isArray(study.geography) ? study.geography : null;
  for (const item of list(geo?.points)) push(item?.name);
  for (const item of list(study?.visualizations?.geography?.points)) push(item?.name);
  for (const item of list(study?.places)) push(item?.name ?? item?.place_name);
  return names.slice(0, 10);
}

function publicStoryText(study: any): { all: string; stages: ChildStage[] } {
  const stages = childStages(study);
  const scenes = list(study?.visual_scenes).map((scene) => [
    text(scene?.title), text(scene?.description), text(scene?.caption),
    text(scene?.explanation), text(scene?.summary),
  ].join(" "));
  const all = [
    text(study?.title), text(study?.subtitle), text(study?.summary),
    ...stages.map((stage) => `${stage.title} ${stage.detail}`),
    ...scenes,
  ].join(" \n ");
  return { all, stages };
}

/**
 * Palavras desta história para os jogos de palavra e para completar a
 * memória: personagens (dica = papel), lugares da geografia e palavras
 * concretas do texto público que existam na biblioteca (a biblioteca é
 * quem diz o que é desenhável: emoji/imagem). Deduplicado sem acento.
 * Nome composto entra nos jogos de letra pela forma sem espaço, se
 * couber em 2–14 letras; senão fica só para memória/quem sou eu.
 */
export function childWords(
  study: any,
  library: ChildWordLibraryItem[] = [],
): ChildWord[] {
  const libraryByLetters = new Map<string, ChildWordLibraryItem>();
  for (const item of list(library)) {
    const letters = childWordLetters(item?.word);
    if (letters && !libraryByLetters.has(letters)) libraryByLetters.set(letters, item);
  }
  const words: ChildWord[] = [];
  const seen = new Set<string>();
  const add = (word: string, hint: string, kind: ChildWordKind) => {
    const display = stripChildEmoji(word).replace(/\s+/g, " ").trim();
    const letters = childWordLetters(display);
    if (!display || letters.length < 2 || seen.has(letters)) return;
    // Bloqueio é só para palavra solta do texto: personagem chamado
    // "Sem" ou lugar chamado "Mar" continuam sendo da história.
    if (kind === "palavra" && BLOCKED_WORDS.has(normalizeChildWord(display))) return;
    seen.add(letters);
    const fromLibrary = libraryByLetters.get(letters);
    const emoji = text(fromLibrary?.emoji) || undefined;
    const imageUrl = text(fromLibrary?.image_url ?? fromLibrary?.imageUrl) || undefined;
    words.push({
      word: display,
      hint,
      ...(emoji ? { emoji } : {}),
      ...(imageUrl ? { imageUrl } : {}),
      kind,
      letters,
      letterEligible: letters.length >= 2 && letters.length <= 14,
    });
  };

  for (const character of childCharacters(study)) {
    add(character.name,
      safeHint(character.role, character.name, "É um personagem desta história."),
      "personagem");
  }
  for (const place of geographyNames(study)) {
    add(place, "É um lugar desta história.", "lugar");
  }

  // Palavras concretas: só as que a biblioteca conhece (emoji/imagem),
  // encontradas no texto público da vitrine.
  const { all, stages } = publicStoryText(study);
  const tokensInOrder: string[] = [];
  const tokenSeen = new Set<string>();
  for (const raw of all.split(/[^A-Za-zÀ-ÖØ-öø-ÿ]+/)) {
    const letters = childWordLetters(raw);
    if (letters.length < 2 || tokenSeen.has(letters)) continue;
    tokenSeen.add(letters);
    tokensInOrder.push(raw);
  }
  for (const token of tokensInOrder) {
    const letters = childWordLetters(token);
    const fromLibrary = libraryByLetters.get(letters);
    if (!fromLibrary) continue;
    if (BLOCKED_WORDS.has(normalizeChildWord(token))) continue;
    const display = text(fromLibrary.word) || token;
    const stage = stages.find((item) => normalizeChildWord(`${item.title} ${item.detail}`)
      .split(" ").includes(normalizeChildWord(token)));
    const stageHint = stage && !hintRevealsWord(stage.title, display)
      ? `Aparece na parte “${stripChildEmoji(stage.title)}” da história.`
      : "Aparece nesta história.";
    add(display, stageHint, "palavra");
    if (words.length >= 28) break;
  }
  return words;
}

/** Só as que cabem nos jogos de letra (caça, cruzadas, forca). */
export function letterWords(words: ChildWord[]): ChildWord[] {
  return words.filter((item) => item.letterEligible);
}

function asChildWords(words: (ChildWord | string)[]): ChildWord[] {
  return words.map((item) => (typeof item === "string"
    ? {
        word: item,
        hint: "Aparece nesta história.",
        kind: "palavra" as ChildWordKind,
        letters: childWordLetters(item),
        letterEligible: childWordLetters(item).length >= 2
          && childWordLetters(item).length <= 14,
      }
    : item));
}

// --- Caça-palavras -------------------------------------------------------

export type WordSearchPlacement = {
  word: string;
  hint: string;
  letters: string;
  row: number;
  col: number;
  dr: number;
  dc: number;
  cells: { row: number; col: number }[];
};

export type WordSearch = {
  size: number;
  rows: number;
  grid: string[][];
  placements: WordSearchPlacement[];
};

/**
 * Caça-palavras no celular (mesma correção do Ecclesia Kids): fácil e
 * médio em grade estreita de 8 colunas que cabe inteira na tela, com
 * letras grandes e palavras curtas; difícil em grade maior com zoom e
 * mover dentro do próprio quadro, sem rolar nem ampliar a página.
 * No desktop, grade como antes.
 */
export function wordSearchLayout(level: ChildLevel, compact: boolean) {
  if (!compact) return { size: 0, rows: 0, maxWordLength: 14, zoom: false };
  return {
    facil: { size: 8, rows: 6, maxWordLength: 7, zoom: false },
    medio: { size: 8, rows: 9, maxWordLength: 7, zoom: false },
    dificil: { size: 13, rows: 13, maxWordLength: 12, zoom: true },
  }[level];
}

/**
 * Grade do caça-palavras com posições garantidas: fácil só horizontal,
 * médio metade vertical, difícil um terço invertidas. Se não couber,
 * a grade alarga e tenta de novo; palavra que mesmo assim não entra
 * fica fora (a tela lista só as colocadas).
 */
export function buildWordSearch(
  words: (ChildWord | string)[],
  level: ChildLevel = "facil",
  random: () => number = Math.random,
  compact = false,
): WordSearch {
  const config = WORD_SEARCH_LEVELS[level];
  const layout = wordSearchLayout(level, compact);
  const all = letterWords(asChildWords(words))
    .filter((item) => item.letters.length <= 14);
  const pool = all.filter((item) => item.letters.length <= layout.maxWordLength);
  let selected = shuffled(pool, random)
    .sort((a, b) => b.letters.length - a.letters.length)
    .slice(0, config.words);
  // História só com palavras longas no celular: usa as mais curtas e
  // alarga a grade o mínimo necessário, em vez de o jogo sumir.
  if (compact && selected.length < 2 && all.length > selected.length) {
    selected = [...all]
      .sort((a, b) => a.letters.length - b.letters.length)
      .slice(0, config.words);
  }
  if (!selected.length) return { size: 0, rows: 0, grid: [], placements: [] };

  const directionFor = (index: number): [number, number] => {
    if (!config.vertical) return [0, 1];
    if (!config.reversed) return index % 2 === 1 ? [1, 0] : [0, 1];
    // Difícil: ciclo H, V, H-invertida, V, H, V-invertida → 1/3 invertidas.
    const cycle: [number, number][] = [[0, 1], [1, 0], [0, -1], [1, 0], [0, 1], [-1, 0]];
    return cycle[index % cycle.length];
  };

  const longest = Math.max(...selected.map((item) => item.letters.length));
  const totalLetters = selected.reduce((sum, item) => sum + item.letters.length, 0);
  let size = Math.max(longest + 1, Math.ceil(Math.sqrt(totalLetters * 1.9)), 7);
  if (level === "facil") size = Math.max(longest + 1, 8);
  let rows = size;
  if (compact) {
    size = Math.max(layout.size, longest + 1);
    rows = Math.max(layout.rows, config.vertical ? longest : 0);
  }

  for (let attempt = 0; attempt < 8; attempt += 1) {
    const grid: (string | null)[][] = Array.from(
      { length: rows }, () => Array<string | null>(size).fill(null));
    const placements: WordSearchPlacement[] = [];
    let allPlaced = true;
    selected.forEach((item, index) => {
      const [dr, dc] = directionFor(index);
      const len = item.letters.length;
      const rowRange = dr === 1 ? rows - len : dr === -1 ? rows - len : rows - 1;
      const colRange = dc === 1 ? size - len : dc === -1 ? size - len : size - 1;
      let placed = false;
      for (let tries = 0; tries < 300 && !placed; tries += 1) {
        const row = (dr === -1 ? len - 1 : 0) + Math.floor(random() * (rowRange + 1));
        const col = (dc === -1 ? len - 1 : 0) + Math.floor(random() * (colRange + 1));
        let fits = true;
        for (let i = 0; i < len; i += 1) {
          const cell = grid[row + dr * i][col + dc * i];
          if (cell !== null && cell !== item.letters[i]) { fits = false; break; }
        }
        if (!fits) continue;
        const cells = Array.from({ length: len }, (_, i) => ({
          row: row + dr * i, col: col + dc * i,
        }));
        cells.forEach((cell, i) => { grid[cell.row][cell.col] = item.letters[i]; });
        placements.push({
          word: item.word, hint: item.hint, letters: item.letters,
          row, col, dr, dc, cells,
        });
        placed = true;
      }
      if (!placed) allPlaced = false;
    });
    if (allPlaced || attempt === 7) {
      const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
      const filled = grid.map((row) => row.map((cell) => cell
        ?? alphabet[Math.floor(random() * alphabet.length)]));
      // Só devolve as colocadas; se alguma ficou fora na grade maior,
      // ela simplesmente não entra na lista da criança.
      return { size, rows, grid: filled, placements };
    }
    // Fallback: alarga e tenta de novo. No celular fácil/médio cresce
    // para baixo (a largura continua cabendo na tela); no difícil e no
    // desktop a grade é quadrada e cresce dos dois lados.
    if (compact && !layout.zoom) rows += 1;
    else { size += 1; rows += 1; }
  }
  return { size: 0, rows: 0, grid: [], placements: [] };
}

// --- Palavras cruzadas ---------------------------------------------------

export type CrosswordEntry = {
  word: string;
  hint: string;
  letters: string;
  row: number;
  col: number;
  direction: "across" | "down";
  number: number;
  cells: { row: number; col: number }[];
};

export type Crossword = {
  rows: number;
  cols: number;
  grid: (string | null)[][];
  entries: CrosswordEntry[];
};

/**
 * Cruzadas cruzando perpendicular, sem colar palavra sem dica (vizinho
 * paralelo encostado é proibido). Quem não cruza com nenhuma vai para
 * uma linha própria, separada por uma linha vazia — continua jogável.
 */
export function buildCrossword(
  words: (ChildWord | string)[],
  level: ChildLevel = "facil",
  random: () => number = Math.random,
): Crossword {
  const maxWords = CROSSWORD_LEVELS[level].maxWords;
  const pool = letterWords(asChildWords(words));
  const selected = shuffled(pool, random)
    .sort((a, b) => b.letters.length - a.letters.length)
    .slice(0, maxWords);
  if (!selected.length) return { rows: 0, cols: 0, grid: [], entries: [] };

  type Placed = {
    item: ChildWord; row: number; col: number; direction: "across" | "down";
  };
  const placed: Placed[] = [];
  const occupied = new Map<string, string>();
  const key = (row: number, col: number) => `${row},${col}`;

  const canPlace = (item: ChildWord, row: number, col: number,
    direction: "across" | "down"): number => {
    const dr = direction === "down" ? 1 : 0;
    const dc = direction === "across" ? 1 : 0;
    // Ponta antes/depois precisa estar vazia (não vira palavra maior).
    if (occupied.has(key(row - dr, col - dc))) return -1;
    if (occupied.has(key(row + dr * item.letters.length, col + dc * item.letters.length))) return -1;
    let crossings = 0;
    for (let i = 0; i < item.letters.length; i += 1) {
      const r = row + dr * i;
      const c = col + dc * i;
      const existing = occupied.get(key(r, c));
      if (existing !== undefined) {
        if (existing !== item.letters[i]) return -1;
        crossings += 1;
      } else {
        // Vizinhos perpendiculares vazios: nada de palavra colada sem dica.
        if (occupied.has(key(r + dc, c + dr)) || occupied.has(key(r - dc, c - dr))) return -1;
      }
    }
    return crossings;
  };
  const place = (item: ChildWord, row: number, col: number,
    direction: "across" | "down") => {
    const dr = direction === "down" ? 1 : 0;
    const dc = direction === "across" ? 1 : 0;
    for (let i = 0; i < item.letters.length; i += 1) {
      occupied.set(key(row + dr * i, col + dc * i), item.letters[i]);
    }
    placed.push({ item, row, col, direction });
  };

  place(selected[0], 0, 0, "across");
  for (const item of selected.slice(1)) {
    let best: { row: number; col: number; direction: "across" | "down"; crossings: number } | null = null;
    for (const other of placed) {
      const direction = other.direction === "across" ? "down" : "across";
      const odr = other.direction === "down" ? 1 : 0;
      const odc = other.direction === "across" ? 1 : 0;
      for (let i = 0; i < other.item.letters.length; i += 1) {
        for (let j = 0; j < item.letters.length; j += 1) {
          if (other.item.letters[i] !== item.letters[j]) continue;
          const row = other.row + odr * i - (direction === "down" ? j : 0);
          const col = other.col + odc * i - (direction === "across" ? j : 0);
          const crossings = canPlace(item, row, col, direction);
          if (crossings > 0 && (!best || crossings > best.crossings)) {
            best = { row, col, direction, crossings };
          }
        }
      }
    }
    if (best) {
      place(item, best.row, best.col, best.direction);
    } else {
      // Linha própria: abaixo de tudo, com uma linha vazia de respiro.
      const maxRow = Math.max(...[...occupied.keys()].map((k) => Number(k.split(",")[0])));
      place(item, maxRow + 2, 0, "across");
    }
  }

  const rowsAt = [...occupied.keys()].map((k) => k.split(",").map(Number));
  const minRow = Math.min(...rowsAt.map(([r]) => r));
  const minCol = Math.min(...rowsAt.map(([, c]) => c));
  const maxRow = Math.max(...rowsAt.map(([r]) => r));
  const maxCol = Math.max(...rowsAt.map(([, c]) => c));
  const rows = maxRow - minRow + 1;
  const cols = maxCol - minCol + 1;
  const grid: (string | null)[][] = Array.from(
    { length: rows }, () => Array<string | null>(cols).fill(null));
  for (const [k, letter] of occupied) {
    const [r, c] = k.split(",").map(Number);
    grid[r - minRow][c - minCol] = letter;
  }
  const entries: CrosswordEntry[] = placed.map((entry) => {
    const dr = entry.direction === "down" ? 1 : 0;
    const dc = entry.direction === "across" ? 1 : 0;
    return {
      word: entry.item.word,
      hint: safeHint(entry.item.hint, entry.item.word, "Aparece nesta história."),
      letters: entry.item.letters,
      row: entry.row - minRow,
      col: entry.col - minCol,
      direction: entry.direction,
      number: 0,
      cells: Array.from({ length: entry.item.letters.length }, (_, i) => ({
        row: entry.row - minRow + dr * i,
        col: entry.col - minCol + dc * i,
      })),
    };
  });
  // Numeração clássica: ordem de leitura da casa inicial.
  const starts = [...new Map(entries.map((entry) => [
    `${entry.row},${entry.col}`, entry,
  ])).values()].sort((a, b) => a.row - b.row || a.col - b.col);
  starts.forEach((entry, index) => {
    entries.filter((item) => item.row === entry.row && item.col === entry.col)
      .forEach((item) => { item.number = index + 1; });
  });
  entries.sort((a, b) => a.number - b.number
    || (a.direction === "across" ? -1 : 1));
  return { rows, cols, grid, entries };
}

// --- Forca e Quem sou eu? -------------------------------------------------

/**
 * Palavras da forca no nível: prefere até o tamanho do nível (filtro
 * suave — história só com palavra grande não fica sem forca).
 */
export function buildHangmanPool(
  words: (ChildWord | string)[],
  level: ChildLevel = "facil",
): ChildWord[] {
  const maxLetters = HANGMAN_LEVELS[level].maxLetters;
  const pool = letterWords(asChildWords(words))
    .filter((item) => item.letters.length >= 3);
  const fitting = pool.filter((item) => item.letters.length <= maxLetters);
  const chosen = fitting.length >= 2 ? fitting : pool;
  return chosen.map((item) => ({
    ...item,
    hint: safeHint(item.hint, item.word, "Aparece nesta história."),
  }));
}

export type WhoAmIRound = { word: string; hint: string; options: string[] };

/**
 * Quem sou eu?: dica só em texto (nunca emoji — entregaria a palavra),
 * opções só com a palavra. Personagem/lugar primeiro, que têm dica de
 * verdade; palavra concreta entra com a dica da etapa.
 */
export function buildWhoAmI(
  words: (ChildWord | string)[],
  level: ChildLevel = "facil",
  random: () => number = Math.random,
): WhoAmIRound[] {
  const config = WHO_AM_I_LEVELS[level];
  const pool = asChildWords(words).filter((item) => item.word.trim());
  if (pool.length < 2) return [];
  const optionCount = Math.min(config.options, pool.length);
  const priority = (item: ChildWord) => (item.kind === "palavra" ? 1 : 0);
  const targets = shuffled(pool, random)
    .sort((a, b) => priority(a) - priority(b));
  const roundCount = config.rounds === null
    ? targets.length
    : Math.min(config.rounds, targets.length);
  return targets.slice(0, roundCount).map((target) => {
    const distractors = shuffled(
      pool.filter((item) => item.letters !== target.letters), random,
    ).slice(0, optionCount - 1).map((item) => item.word);
    return {
      word: target.word,
      hint: safeHint(target.hint, target.word, "Apareço nesta história."),
      options: shuffled([target.word, ...distractors], random),
    };
  });
}

// --- Memória ---------------------------------------------------------------

export type MemoryPair = {
  pair: string;
  label: string;
  imageUrl?: string;
  emoji?: string;
  /** Inicial grande (palavra nova sem visual), com a palavra embaixo. */
  initial?: string;
  /** Origem do visual, para a tela e os testes distinguirem o modo. */
  kind: "emoji" | "biblioteca" | "inicial" | "cena";
};

/**
 * Como a memória monta as cartas. O padrão é "emojis": emoji grande
 * com a palavra embaixo é mais visual e fácil de distinguir numa
 * carta pequena do que a cena inteira encolhida (observação do Lucas,
 * 2026-12-30). "cenas" é a opção para quem quer jogar com as
 * ilustrações da história.
 */
export type ChildMemoryMode = "emojis" | "cenas";
export const CHILD_MEMORY_MODE_LABELS: Record<ChildMemoryMode, string> = {
  emojis: "😊 Emojis grandes",
  cenas: "🖼️ Cenas da história",
};

/**
 * Rótulo curto da carta de cena. O título aprovado pode ser uma frase
 * inteira ("Os filhos de Jafé foram morar em terras perto do mar.");
 * na carta pequena isso vira texto sobre a imagem e fica impossível
 * (print do Lucas, 2026-12-30). A imagem fica limpa e só um rótulo
 * curto vai abaixo dela: primeira oração, até 4 palavras/28 letras.
 */
export function childSceneShortLabel(value: unknown, fallback = "Cena"): string {
  const clean = text(value).replace(/\s+/g, " ").trim();
  if (!clean) return fallback;
  const firstClause = clean.split(/[.!?;:]/)[0].trim() || clean;
  const words: string[] = [];
  for (const word of firstClause.split(" ")) {
    const next = [...words, word].join(" ");
    if (words.length >= 4 || (words.length && next.length > 28)) break;
    words.push(word);
  }
  const short = (words.join(" ") || firstClause).replace(/[,–—-]+$/, "").trim();
  return short.length > 28 ? `${short.slice(0, 27).trimEnd()}…` : short || fallback;
}

/**
 * Pares da memória até o nível. No modo padrão, palavras da biblioteca
 * com emoji vêm primeiro (emoji grande + palavra), depois imagem
 * própria da biblioteca, inicial grande e, só como complemento quando
 * falta material, as cenas aprovadas. No modo "cenas", as cenas vêm
 * primeiro e os emojis completam. Visual único por par: o mesmo
 * emoji/imagem nunca aparece em dois pares.
 */
export function memoryPairs(
  images: ({ url?: string; imageUrl?: string; title?: string; label?: string } | string)[],
  words: ChildWord[],
  level: ChildLevel = "medio",
  mode: ChildMemoryMode = "emojis",
): MemoryPair[] {
  const target = MEMORY_LEVELS[level].pairs;
  const pairs: MemoryPair[] = [];
  const usedVisuals = new Set<string>();
  const usedLabels = new Set<string>();
  const push = (pair: MemoryPair, visual: string, allowDuplicateLabel = false) => {
    if (pairs.length >= target || usedVisuals.has(visual)) return;
    const labelKey = childWordLetters(pair.label);
    if (!allowDuplicateLabel && labelKey && usedLabels.has(labelKey)) return;
    usedVisuals.add(visual);
    if (labelKey) usedLabels.add(labelKey);
    pairs.push(pair);
  };
  const pushScenes = () => {
    list(images).forEach((image, index) => {
      const url = typeof image === "string" ? image : text(image?.url ?? image?.imageUrl);
      if (!url) return;
      const rawLabel = typeof image === "string"
        ? `Cena ${index + 1}`
        : text(image?.title ?? image?.label) || `Cena ${index + 1}`;
      // Rótulo curto abaixo da imagem limpa; duas cenas podem encurtar
      // para o mesmo começo sem uma derrubar a outra do jogo.
      const label = childSceneShortLabel(rawLabel, `Cena ${index + 1}`);
      push({ pair: `img-${index}`, label, imageUrl: url, kind: "cena" }, `img:${url}`, true);
    });
  };
  const pushEmojis = () => {
    for (const item of words) {
      if (!item.emoji) continue;
      // Emoji ganha da imagem da mesma palavra: grande e distinguível.
      push({ pair: `word-${item.letters}`, label: item.word, emoji: item.emoji, kind: "emoji" },
        `emoji:${item.emoji}`);
    }
  };
  const pushLibraryImages = () => {
    for (const item of words) {
      if (!item.imageUrl) continue;
      push({ pair: `word-${item.letters}`, label: item.word, imageUrl: item.imageUrl, kind: "biblioteca" },
        `img:${item.imageUrl}`);
    }
  };
  const pushInitials = () => {
    for (const item of words) {
      const initial = (normalizeChildWord(item.word)[0] || "?").toUpperCase();
      push({ pair: `word-${item.letters}`, label: item.word, initial, kind: "inicial" },
        `initial:${item.letters}`);
    }
  };

  if (mode === "cenas") {
    pushScenes(); pushEmojis(); pushLibraryImages(); pushInitials();
  } else {
    pushEmojis(); pushLibraryImages(); pushInitials(); pushScenes();
  }
  return pairs;
}

// --- Cartão de resultado ---------------------------------------------------

function wrapText(ctx: CanvasRenderingContext2D, value: string, maxWidth: number): string[] {
  const lines: string[] = [];
  let line = "";
  for (const word of String(value || "").split(/\s+/).filter(Boolean)) {
    const next = line ? `${line} ${word}` : word;
    if (ctx.measureText(next).width <= maxWidth || !line) line = next;
    else { lines.push(line); line = word; }
  }
  if (line) lines.push(line);
  return lines;
}

/**
 * Carrega a cena para o cartão só se for da mesma origem (relativa ou
 * mesmo host): imagem de outra origem sujaria o canvas e o PNG não
 * sairia. Falhou ou demorou → null, e o cartão sai sem foto.
 */
function loadCardImage(imageUrl?: string): Promise<HTMLImageElement | null> {
  if (!imageUrl || typeof Image === "undefined" || typeof window === "undefined") {
    return Promise.resolve(null);
  }
  let url: URL;
  try {
    url = new URL(imageUrl, window.location.href);
  } catch {
    return Promise.resolve(null);
  }
  if (url.origin !== window.location.origin) return Promise.resolve(null);
  return new Promise((resolve) => {
    const image = new Image();
    const timer = window.setTimeout(() => resolve(null), 4000);
    image.onload = () => { window.clearTimeout(timer); resolve(image); };
    image.onerror = () => { window.clearTimeout(timer); resolve(null); };
    image.src = url.href;
  });
}

function drawCoverImage(
  ctx: CanvasRenderingContext2D, image: HTMLImageElement,
  x: number, y: number, width: number, height: number, radius: number,
) {
  const scale = Math.max(width / image.naturalWidth, height / image.naturalHeight);
  const drawWidth = image.naturalWidth * scale;
  const drawHeight = image.naturalHeight * scale;
  ctx.save();
  ctx.beginPath();
  ctx.roundRect(x, y, width, height, radius);
  ctx.clip();
  ctx.drawImage(image, x + (width - drawWidth) / 2, y + (height - drawHeight) / 2,
    drawWidth, drawHeight);
  ctx.restore();
}

/**
 * Layout dinâmico do cartão: cada bloco empilha depois do anterior e
 * o rodapé (“Ler a história…” + assinatura) nasce DEPOIS do resultado,
 * nunca em posição fixa — era o rodapé fixo que o resultado em duas
 * linhas atravessava (“movimentos.” sobreposto, print do Lucas em
 * 2026-12-30). Se o conteúdo cresce (título/resultados longos), a cena
 * encolhe primeiro; sem cena, o bloco centraliza no cartão.
 */
export function planChildGameCardLayout(input: {
  hasScene: boolean;
  titleLines: number;
  resultLines: number;
  hasPassage: boolean;
}) {
  const cardTop = 90;
  const cardBottom = 1260;
  const titleLineHeight = input.hasScene ? 72 : 90;
  const resultLineHeight = 70;
  // Altura do título “Jogo terminado!” (linha de base) até a assinatura.
  const afterHeading =
    (input.hasScene ? 78 : 130)
    + Math.max(1, input.titleLines) * titleLineHeight
    + (input.hasPassage ? 76 : 0)
    + 148 // nome do jogo
    + Math.max(1, input.resultLines) * resultLineHeight
    + 10 // respiro antes do rodapé
    + 70; // assinatura
  let sceneHeight = 0;
  let sceneY = 0;
  let startY: number;
  if (input.hasScene) {
    sceneY = 140;
    const available = cardBottom - 45 - sceneY - 72 - afterHeading;
    sceneHeight = Math.max(240, Math.min(470, available));
    startY = sceneY + sceneHeight + 72;
  } else {
    const total = 52 + afterHeading;
    startY = Math.max(cardTop + 115, cardTop + (cardBottom - cardTop - total) / 2 + 52);
  }
  let y = startY;
  const headingY = y;
  y += input.hasScene ? 78 : 130;
  const titleY = y;
  y += Math.max(1, input.titleLines) * titleLineHeight;
  const passageY = input.hasPassage ? y + 4 : null;
  if (input.hasPassage) y += 76;
  const gameY = y + 52;
  y += 148;
  const resultY = y;
  y += Math.max(1, input.resultLines) * resultLineHeight;
  const footerY = y + 10;
  const signatureY = footerY + 70;
  return {
    sceneY, sceneHeight, headingY, titleY, titleLineHeight,
    passageY, gameY, resultY, resultLineHeight, footerY, signatureY,
    cardBottom,
  };
}

/**
 * Cartão de resultado (PNG 1080×1350), sem nome da criança, assinado e
 * com a cena da história quando a imagem carrega (é a imagem que faz a
 * família postar; sem ela o Facebook mostrava só texto).
 */
export async function createChildGameCard(input: {
  title: string;
  passageLabel?: string;
  game: ChildGameKey;
  result: string;
  imageUrl?: string;
}): Promise<File | null> {
  if (typeof document === "undefined") return null;
  const scene = await loadCardImage(input.imageUrl);
  const canvas = document.createElement("canvas");
  canvas.width = 1080;
  canvas.height = 1350;
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;
  const gradient = ctx.createLinearGradient(0, 0, 1080, 1350);
  gradient.addColorStop(0, "#315c46");
  gradient.addColorStop(0.55, "#98733b");
  gradient.addColorStop(1, "#1d3a2a");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 1080, 1350);
  ctx.fillStyle = "#fffaf0";
  ctx.beginPath();
  ctx.roundRect(70, 90, 940, 1170, 56);
  ctx.fill();
  ctx.textAlign = "center";

  ctx.font = `900 ${scene ? 60 : 74}px Georgia, serif`;
  const titleLines = wrapText(ctx, input.title, 820).slice(0, scene ? 2 : 3);
  ctx.font = "700 52px system-ui, sans-serif";
  const resultLines = wrapText(ctx, input.result, 800).slice(0, 3);
  const layout = planChildGameCardLayout({
    hasScene: Boolean(scene),
    titleLines: titleLines.length,
    resultLines: resultLines.length,
    hasPassage: Boolean(input.passageLabel),
  });
  if (scene) {
    drawCoverImage(ctx, scene, 120, layout.sceneY, 840, layout.sceneHeight, 36);
  }
  ctx.fillStyle = "#315c46";
  ctx.font = "900 52px system-ui, sans-serif";
  ctx.fillText("🎉 Jogo terminado!", 540, layout.headingY);
  ctx.fillStyle = "#2b2118";
  ctx.font = `900 ${scene ? 60 : 74}px Georgia, serif`;
  titleLines.forEach((line, index) => {
    ctx.fillText(line, 540, layout.titleY + index * layout.titleLineHeight);
  });
  if (input.passageLabel && layout.passageY !== null) {
    ctx.fillStyle = "#5d4f42";
    ctx.font = "600 44px system-ui, sans-serif";
    ctx.fillText(input.passageLabel, 540, layout.passageY);
  }
  ctx.fillStyle = "#98733b";
  ctx.font = "800 56px system-ui, sans-serif";
  ctx.fillText(CHILD_GAME_LABELS[input.game], 540, layout.gameY);
  ctx.fillStyle = "#2b2118";
  ctx.font = "700 52px system-ui, sans-serif";
  resultLines.forEach((line, index) => {
    ctx.fillText(line, 540, layout.resultY + index * layout.resultLineHeight);
  });
  ctx.fillStyle = "#315c46";
  ctx.font = "800 46px system-ui, sans-serif";
  ctx.fillText("📖 Ler a história e jogar também", 540, layout.footerY);
  ctx.fillStyle = "#5d4f42";
  ctx.font = "600 40px system-ui, sans-serif";
  ctx.fillText(BEREIA_SIGNATURE, 540, layout.signatureY);
  const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/png"));
  return blob ? new File([blob], "resultado-bereia-infantil.png", { type: "image/png" }) : null;
}
