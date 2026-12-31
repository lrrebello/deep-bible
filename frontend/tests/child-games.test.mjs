import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import {
  CHILD_DEFAULT_LEVEL, CHILD_GAME_KEYS, CHILD_GAME_LABELS, CHILD_MEMORY_MODE_LABELS,
  CROSSWORD_LEVELS,
  HANGMAN_LEVELS, MEMORY_LEVELS, PUZZLE_EDGE_CROP, PUZZLE_LEVELS, QUIZ_LEVELS,
  WHO_AM_I_LEVELS, WORD_SEARCH_LEVELS, buildChildGameUrl, buildChildQuiz,
  buildCrossword, buildHangmanPool, buildWhoAmI, buildWordSearch,
  childImageThumb, childSceneShortLabel, childWords, isChildGameKey, memoryPairs, planChildGameCardLayout, puzzleGridDimensions,
  sanitizeChildResult, wordSearchLayout,
} from "../src/lib/child-games.ts";

const read = (p) => fs.readFileSync(new URL(p, import.meta.url), "utf8");
const EMOJI = /[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}]/u;

function seeded(seed = 42) {
  let state = seed;
  return () => {
    state = (state * 1103515245 + 12345) % 2147483648;
    return state / 2147483648;
  };
}

const study = {
  title: "A arca de Noé",
  summary: "Noé construiu uma arca e os animais entraram. A pomba voltou "
    + "com um ramo de oliveira e o arco apareceu no céu sobre o mar.",
  characters: [
    { name: "Noé", role: "Construiu a arca obedecendo a Deus 🚢" },
    { name: "Sem", role: "Filho de Noé" },
    { name: "Nome Comprido Demais Para Grade", role: "Aparece na história" },
  ],
  geography: [{ place_name: "Ararate" }],
  structure: [
    { title: "Deus manda construir", explanation: "Noé faz a arca de madeira" },
    { title: "Os animais entram", explanation: "Dois de cada animal na arca" },
    { title: "A pomba volta", explanation: "Com um ramo de oliveira no bico" },
    { title: "O arco no céu", explanation: "Sinal da promessa sobre as águas" },
  ],
  visual_scenes: [{ title: "A arca no mar", description: "arca flutuando" }],
};
const library = [
  { word: "arca", emoji: "🚢" }, { word: "pomba", emoji: "🕊️" },
  { word: "animais", emoji: "🦁" }, { word: "oliveira", emoji: "🌿" },
  { word: "madeira", emoji: "🪵" }, { word: "mar", emoji: "🌊" },
  { word: "ramo", emoji: "🌱" }, { word: "arco", emoji: "🌈" },
  { word: "céu", emoji: "☁️" }, { word: "ele", emoji: "👤" },
  { word: "Noé", emoji: "🧔" },
];

test("jogos infantis só no estudo infantil publicado, fora do PDF", () => {
  const view = read("../src/components/study/study-view.tsx");
  assert.ok(view.includes("ChildGames"));
  assert.ok(view.includes('isChildStudy && result.status === "published"'));
  assert.ok(view.includes("!exportingStudyPdf"));
  // PDF da história é download: visitante recebe convite, não o arquivo.
  assert.ok(view.includes("canDownloadPdf={!fullStudyLocked}"));
});

test("jogar é público, sem nome, nota ou ranking guardados", () => {
  const games = read("../src/components/study/child-games.tsx");
  assert.ok(games.includes("Sem login, sem nota e sem ranking"));
  assert.ok(!games.includes("localStorage"));
  assert.ok(!games.includes("ranking público"));
  for (const label of Object.values(CHILD_GAME_LABELS)) {
    assert.ok(read("../src/lib/child-games.ts").includes(label), label);
  }
});

test("paridade Ecclesia: oito jogos com rótulos pt-BR", () => {
  assert.deepEqual([...CHILD_GAME_KEYS], [
    "memoria", "quebra", "caca", "cruzadas", "forca", "quiz", "quem", "ordem",
  ]);
  assert.equal(CHILD_GAME_LABELS.caca, "Caça-palavras");
  assert.equal(CHILD_GAME_LABELS.cruzadas, "Palavras cruzadas");
  assert.equal(CHILD_GAME_LABELS.forca, "Jogo da forca");
  assert.equal(CHILD_GAME_LABELS.quem, "Quem sou eu?");
  assert.ok(isChildGameKey("caca") && !isChildGameKey("xadrez"));
});

test("níveis espelham o Ecclesia Kids", () => {
  assert.deepEqual(MEMORY_LEVELS, {
    facil: { pairs: 4, peekMs: 3000, peeks: null },
    medio: { pairs: 6, peekMs: 1800, peeks: 3 },
    dificil: { pairs: 8, peekMs: 1000, peeks: 1 },
  });
  assert.deepEqual(
    [PUZZLE_LEVELS.facil.size, PUZZLE_LEVELS.medio.size, PUZZLE_LEVELS.dificil.size],
    [3, 4, 5]);
  assert.equal(WORD_SEARCH_LEVELS.facil.words, 4);
  assert.equal(WORD_SEARCH_LEVELS.facil.hints, null);
  assert.equal(WORD_SEARCH_LEVELS.medio.words, 6);
  assert.equal(WORD_SEARCH_LEVELS.medio.hints, 3);
  assert.equal(WORD_SEARCH_LEVELS.dificil.words, 12);
  assert.equal(WORD_SEARCH_LEVELS.dificil.hints, 1);
  assert.ok(WORD_SEARCH_LEVELS.dificil.reversed);
  assert.deepEqual(
    [CROSSWORD_LEVELS.facil.maxWords, CROSSWORD_LEVELS.medio.maxWords,
      CROSSWORD_LEVELS.dificil.maxWords], [4, 6, 8]);
  assert.deepEqual(HANGMAN_LEVELS, {
    facil: { maxErrors: 8, maxLetters: 6 },
    medio: { maxErrors: 6, maxLetters: 8 },
    dificil: { maxErrors: 5, maxLetters: 12 },
  });
  assert.deepEqual(QUIZ_LEVELS, {
    facil: { questions: 4 }, medio: { questions: 6 }, dificil: { questions: null },
  });
  assert.deepEqual(WHO_AM_I_LEVELS, {
    facil: { rounds: 4, options: 3 },
    medio: { rounds: 6, options: 4 },
    dificil: { rounds: null, options: 5 },
  });
  // Padrão fácil, memória médio como no Ecclesia.
  assert.equal(CHILD_DEFAULT_LEVEL.memoria, "medio");
  assert.equal(CHILD_DEFAULT_LEVEL.caca, "facil");
});

test("palavras da história: personagem, lugar e biblioteca, sem entregar", () => {
  const words = childWords(study, library);
  const byWord = new Map(words.map((item) => [item.word, item]));
  // Personagem chamado "Sem" não cai no bloqueio de pronome/preposição.
  assert.ok(byWord.has("Sem"));
  assert.equal(byWord.get("Ararate").hint, "É um lugar desta história.");
  // Emoji da biblioteca acompanha, mas a dica nunca tem emoji nem a palavra.
  assert.equal(byWord.get("arca").emoji, "🚢");
  assert.equal(byWord.get("Noé").emoji, "🧔");
  for (const item of words) {
    assert.ok(!EMOJI.test(item.hint), `dica com emoji: ${item.word}`);
    assert.ok(!item.hint.toLowerCase().includes(item.word.toLowerCase()),
      `dica revela a palavra: ${item.word} → ${item.hint}`);
  }
  // Pronome da biblioteca não vira palavra de jogo.
  assert.ok(!words.some((item) => item.letters === "ELE"));
  // Nome composto longo: fora dos jogos de letra, dentro de memória/quem.
  const long = byWord.get("Nome Comprido Demais Para Grade");
  assert.ok(long && !long.letterEligible);
  // Sem duplicar por acento/caixa.
  const letters = words.map((item) => item.letters);
  assert.equal(new Set(letters).size, letters.length);
  // Sem biblioteca, personagem e lugar continuam alimentando os jogos.
  const bare = childWords(study, []);
  assert.ok(bare.some((item) => item.word === "Noé"));
  assert.ok(!bare.some((item) => item.word === "arca"));
});

test("caça-palavras: posições garantidas e direções por nível", () => {
  const words = childWords(study, library);
  const facil = buildWordSearch(words, "facil", seeded());
  assert.equal(facil.placements.length, 4);
  assert.ok(facil.placements.every((p) => p.dr === 0 && p.dc === 1));
  const medio = buildWordSearch(words, "medio", seeded());
  assert.equal(medio.placements.length, 6);
  assert.equal(medio.placements.filter((p) => p.dr === 1).length, 3);
  const many = [...words,
    ...["sol", "lua", "rio", "flor", "pedra", "casa", "livro", "peixe"]
      .map((word) => ({ word, hint: "Aparece nesta história.", kind: "palavra",
        letters: word.toUpperCase(), letterEligible: true }))];
  const dificil = buildWordSearch(many, "dificil", seeded(7));
  assert.equal(dificil.placements.length, 12);
  const reversed = dificil.placements.filter((p) => p.dr === -1 || p.dc === -1);
  assert.equal(reversed.length, 4, "um terço invertidas no difícil");
  for (const puzzle of [facil, medio, dificil]) {
    assert.equal(puzzle.grid.length, puzzle.rows);
    assert.ok(puzzle.grid.every((row) => row.length === puzzle.size));
    for (const placement of puzzle.placements) {
      const spelled = placement.cells
        .map((cell) => puzzle.grid[cell.row][cell.col]).join("");
      assert.equal(spelled, placement.letters, placement.word);
    }
  }
});

test("cruzadas: cruzam perpendicular, dica sem emoji nem palavra", () => {
  const words = childWords(study, library);
  for (const [level, max] of [["facil", 4], ["medio", 6], ["dificil", 8]]) {
    const puzzle = buildCrossword(words, level, seeded());
    assert.ok(puzzle.entries.length >= 3 && puzzle.entries.length <= max, level);
    for (const entry of puzzle.entries) {
      const spelled = entry.cells
        .map((cell) => puzzle.grid[cell.row][cell.col]).join("");
      assert.equal(spelled, entry.letters, entry.word);
      assert.ok(entry.number >= 1);
      assert.ok(!EMOJI.test(entry.hint), entry.word);
      assert.ok(!entry.hint.toLowerCase().includes(entry.word.toLowerCase()), entry.word);
    }
  }
});

test("forca: filtro suave de tamanho por nível", () => {
  const words = childWords(study, library);
  const facil = buildHangmanPool(words, "facil");
  assert.ok(facil.length >= 2);
  assert.ok(facil.every((item) => item.letters.length <= 6));
  const longOnly = [
    { word: "oliveira", hint: "x", kind: "palavra", letters: "OLIVEIRA", letterEligible: true },
    { word: "animais", hint: "x", kind: "palavra", letters: "ANIMAIS", letterEligible: true },
  ];
  // Só palavra grande: a forca fácil não fica vazia.
  assert.equal(buildHangmanPool(longOnly, "facil").length, 2);
});

test("quem sou eu: rodadas, opções e dica sem emoji", () => {
  const words = childWords(study, library);
  const facil = buildWhoAmI(words, "facil", seeded());
  assert.equal(facil.length, 4);
  for (const round of facil) {
    assert.equal(round.options.length, 3);
    assert.ok(round.options.includes(round.word));
    assert.equal(new Set(round.options).size, 3);
    assert.ok(!EMOJI.test(round.hint), round.word);
  }
  const dificil = buildWhoAmI(words, "dificil", seeded());
  assert.ok(dificil.every((round) => round.options.length === 5));
});

test("memória prefere emoji grande; cena é opção ou complemento", () => {
  const words = childWords(study, library);
  const images = [
    { url: "/api/v1/img/cena-1.jpg", title: "Cena um" },
    { url: "/api/v1/img/cena-2.jpg", title: "Cena dois" },
    { url: "/api/v1/img/cena-3.jpg", title: "Cena três" },
  ];
  // Padrão: emoji grande + palavra; nenhuma cena encolhida confundindo.
  const dificil = memoryPairs(images, words, "dificil");
  assert.equal(dificil.length, 8);
  assert.ok(dificil.every((pair) => pair.kind === "emoji" && pair.emoji && pair.label));
  assert.ok(dificil.every((pair) => !pair.imageUrl));
  assert.equal(new Set(dificil.map((pair) => pair.emoji)).size, 8, "emoji não repete");
  // Opção explícita: cenas primeiro, emojis completam.
  const cenas = memoryPairs(images, words, "dificil", "cenas");
  assert.deepEqual(cenas.slice(0, 3).map((pair) => pair.imageUrl),
    images.map((image) => image.url));
  assert.ok(cenas.slice(0, 3).every((pair) => pair.kind === "cena"));
  assert.ok(cenas.slice(3).every((pair) => pair.kind === "emoji"));
  // Poucas palavras: cena só entra como complemento, depois do emoji/inicial.
  const few = memoryPairs(images, [
    { word: "arca", hint: "", kind: "palavra", letters: "ARCA", emoji: "🚢" },
  ], "facil");
  assert.equal(few[0].kind, "emoji");
  assert.ok(few.findIndex((pair) => pair.kind === "cena")
    > few.findLastIndex((pair) => pair.kind !== "cena"));
  // Sem biblioteca e sem imagem: inicial grande com a palavra embaixo.
  const bare = memoryPairs([], childWords(study, []), "facil");
  assert.ok(bare.length >= 3);
  assert.ok(bare.every((pair) => pair.kind === "inicial" && pair.initial && pair.label));
  // Emoji ganha da imagem da mesma palavra (mais visual na carta pequena).
  const withImage = memoryPairs([], childWords(study, [
    { word: "arca", emoji: "🚢", image_url: "/api/v1/word-images/1.png" },
  ]), "facil");
  const arca = withImage.find((pair) => pair.label === "arca");
  assert.equal(arca.emoji, "🚢");
  assert.equal(arca.imageUrl, undefined);
  // Caso do print: título-frase não vira texto sobre a imagem.
  assert.equal(
    childSceneShortLabel("Os filhos de Jafé foram morar em terras perto do mar."),
    "Os filhos de Jafé");
  const longScenes = memoryPairs([
    { url: "/api/v1/img/jafe.jpg", title: "Os filhos de Jafé foram morar em terras perto do mar." },
    { url: "/api/v1/img/jafe-2.jpg", title: "Os filhos de Jafé espalharam-se pelas ilhas." },
  ], [], "facil", "cenas");
  assert.equal(longScenes.filter((pair) => pair.kind === "cena").length, 2,
    "rótulo curto repetido não derruba cena");
  assert.ok(longScenes.every((pair) => pair.label.length <= 28));
  // Tela: padrão emojis, opção cenas, emoji grande no CSS; cena limpa
  // com rótulo curto ABAIXO da imagem, nunca legenda sobreposta.
  assert.deepEqual(Object.keys(CHILD_MEMORY_MODE_LABELS), ["emojis", "cenas"]);
  const games = read("../src/components/study/child-games.tsx");
  assert.ok(games.includes('useState<ChildMemoryMode>("emojis")'));
  assert.ok(games.includes("Cartas da memória"));
  assert.ok(games.includes('className="child-memory-scene"'));
  const css = read("../src/app/globals.css");
  assert.ok(css.includes("clamp(48px, 11vw, 76px)"), "emoji grande");
  assert.ok(css.includes(".child-memory-scene { display: grid; grid-template-rows: minmax(0, 1fr) auto;"));
  assert.ok(!/\.child-memory-scene-label \{[^}]*position: absolute/.test(css),
    "sem legenda sobreposta à imagem");
});

test("quiz respeita o nível", () => {
  assert.ok(buildChildQuiz(study, "facil", seeded()).length <= 4);
  assert.ok(buildChildQuiz(study, "dificil", seeded()).length
    >= buildChildQuiz(study, "facil", seeded()).length);
});

test("compartilhar no fim: cartão assinado e link no jogo certo", () => {
  const lib = read("../src/lib/child-games.ts");
  assert.ok(lib.includes("Bereia · © 2026 Lucas Rebello"));
  assert.ok(lib.includes("createChildGameCard"));
  assert.ok(lib.includes("imageUrl"), "cartão aceita a cena da história");
  const games = read("../src/components/study/child-games.tsx");
  assert.ok(games.includes("Compartilhar resultado"));
  assert.ok(games.includes("Baixar cartão"));
  assert.ok(games.includes("Alguém terminou um jogo desta história!"));
  // Com arquivo, link dentro do texto e SEM title (Facebook descarta).
  assert.ok(games.includes("text: `${shareText}\\n${url}`, files: [card]"));
  assert.ok(!games.includes("share({ title"), "payload de arquivo sem title");
});

test("cartão dinâmico: rodapé nunca sobrepõe resultado longo", () => {
  // Caso do print: cena + título 1 linha + resultado em 2 linhas.
  for (const input of [
    { hasScene: true, titleLines: 1, resultLines: 2, hasPassage: true },
    { hasScene: true, titleLines: 2, resultLines: 3, hasPassage: true },
    { hasScene: true, titleLines: 2, resultLines: 1, hasPassage: false },
    { hasScene: false, titleLines: 3, resultLines: 3, hasPassage: true },
    { hasScene: false, titleLines: 1, resultLines: 1, hasPassage: false },
  ]) {
    const layout = planChildGameCardLayout(input);
    const resultBottom = layout.resultY
      + (input.resultLines - 1) * layout.resultLineHeight;
    assert.ok(layout.footerY > resultBottom + 40,
      `rodapé depois do resultado: ${JSON.stringify(input)}`);
    assert.ok(layout.signatureY > layout.footerY + 40);
    assert.ok(layout.signatureY <= layout.cardBottom - 30,
      `assinatura dentro do cartão: ${JSON.stringify(input)}`);
    if (input.hasScene) {
      assert.ok(layout.sceneHeight >= 240 && layout.sceneHeight <= 470);
      assert.ok(layout.headingY > layout.sceneY + layout.sceneHeight);
    }
  }
  const lib = read("../src/lib/child-games.ts");
  assert.ok(!lib.includes("540, 1135") && !lib.includes("540, 1205"),
    "sem rodapé em posição fixa");
});

test("link do jogo leva resultado sanitizado e truncado", () => {
  const url = buildChildGameUrl("https://bereia.example/", 17, "caca",
    "Achou <b>4</b> palavras!");
  assert.equal(url,
    "https://bereia.example/estudo/17?jogo=caca&resultado=Achou%204%20palavras!#jogos");
  assert.equal(buildChildGameUrl("https://bereia.example", 17, "forca"),
    "https://bereia.example/estudo/17?jogo=forca#jogos");
  assert.equal(sanitizeChildResult("<script>x</script>  oi\n"), "x oi");
  assert.ok(sanitizeChildResult("a".repeat(300)).length <= 120);
});

test("quebra-cabeça arrasta, escolhe imagem e só entrega no fácil", () => {
  const games = read("../src/components/study/child-games.tsx");
  assert.ok(games.includes("onPointerDown") && games.includes("onPointerMove")
    && games.includes("onPointerUp"), "arrastar com Pointer Events");
  assert.ok(games.includes("child-puzzle-ghost"), "fantasma segue o dedo");
  assert.ok(games.includes("is-drop-target"), "casa alvo destacada");
  assert.ok(games.includes("data-puzzle-position"));
  assert.ok(games.includes("child-puzzle-thumb"), "escolher imagem");
  assert.ok(games.includes("Ver a imagem"));
  // Borda verde na peça certa só no fácil; margem interna de 7%.
  assert.ok(games.includes('level === "facil" && tile === position'));
  assert.ok(games.includes("PUZZLE_EDGE_CROP"));
});

test("componente busca a biblioteca pública e esconde jogo sem material", () => {
  const games = read("../src/components/study/child-games.tsx");
  assert.ok(games.includes('fetch(resolveApiUrl("/api/v1/library/word-images"))'));
  assert.ok(games.includes("LevelSelector"));
  assert.ok(games.includes("letters.length >= 4"), "caça exige palavras");
  assert.ok(games.includes("Espiar"), "memória espia por nível");
  // Anti-entrega na tela: lista do caça e opções do quem só com palavra.
  assert.ok(!games.includes("placement.emoji"));
  assert.ok(!games.includes("current.emoji"));
});

test("metadados OG do jogo compartilhado, sem jogo intacto", () => {
  const page = read("../src/app/estudo/[id]/page.tsx");
  assert.ok(page.includes("searchParams"));
  assert.ok(page.includes("isChildGameKey"));
  assert.ok(page.includes("sanitizeChildResult(resultParam, 120)"));
  assert.ok(page.includes("share-image.png?formato=og"));
  assert.ok(page.includes("CHILD_GAME_LABELS[game]"));
});

test("manutenção editorial da biblioteca e link no menu", () => {
  const admin = read("../src/app/admin/palavras-kids/page.tsx");
  assert.ok(admin.includes("AppHeader"));
  assert.ok(admin.includes("admin-shell") && admin.includes("admin-panel"));
  assert.ok(admin.includes('apiFetch("/api/v1/editorial/word-images")'));
  assert.ok(admin.includes('method: "POST"') && admin.includes('method: "PATCH"')
    && admin.includes('method: "DELETE"'));
  assert.ok(admin.includes("/upload") && admin.includes("FormData")
    && admin.includes("getAccessToken") && admin.includes("resolveApiUrl"));
  assert.ok(admin.includes("detail"), "erro vem de data.detail");
  const header = read("../src/components/layout/app-header.tsx");
  assert.ok(header.includes('href="/admin/palavras-kids"'));
  assert.ok(header.includes("canUseEditorial"), "só papéis editoriais veem");
});

test("CSS dos jogos novos: claro, escuro, mobile e print", () => {
  const css = read("../src/app/globals.css");
  for (const cls of [
    ".child-level-selector", ".child-memory-emoji", ".child-memory-initial",
    ".child-puzzle-ghost", ".child-puzzle-thumb", ".child-wordsearch-grid",
    ".child-crossword-grid", ".child-hangman-svg", ".child-admin-item",
  ]) {
    assert.ok(css.includes(cls), cls);
  }
  assert.ok(css.includes(':root[data-theme="dark"] .child-'));
  assert.ok(css.includes("@media print { .child-games"));
});

test("PDF do leitor é endpoint próprio, exportação segue administrativa", () => {
  const games = read("../src/components/study/child-games.tsx");
  assert.ok(games.includes("/historia-infantil.pdf"));
  assert.ok(games.includes("Baixar o PDF é para quem tem conta"));
  assert.ok(!games.includes("kids-story.pdf"));
});

test("carta da memória usa miniatura e pré-carrega antes do toque", () => {
  assert.equal(childImageThumb("/api/v1/library/images/cena.jpg", 480),
    "/api/v1/library/images/cena.jpg?w=480");
  assert.equal(
    childImageThumb("https://bereia.hopto.org/api/v1/library/word-images/files/word-1.png", 480),
    "https://bereia.hopto.org/api/v1/library/word-images/files/word-1.png?w=480");
  assert.equal(childImageThumb("https://exemplo.com/foto.jpg", 480),
    "https://exemplo.com/foto.jpg");
  assert.equal(childImageThumb("/api/v1/library/images/cena.jpg?w=768", 480),
    "/api/v1/library/images/cena.jpg?w=768");
  const component = read("../src/components/study/child-games.tsx");
  assert.match(component, /usePreloadImages\(pairs\.map/);
  assert.match(component, /childImageThumb\(card\.imageUrl, 480\)/);
  assert.match(component, /childImageThumb\(image\.url, 768\)/);
  assert.doesNotMatch(component, /<img src=\{card\.imageUrl\}/);
});

test("beta: quebra sem espaço entre quadrinhos, igual Ecclesia", () => {
  const css = read("../src/app/globals.css");
  assert.ok(css.includes(".child-puzzle-grid { display: grid;"), "grade");
  assert.match(css, /\.child-puzzle-grid \{[^}]*gap: 0;/, "peças encostadas");
  assert.match(css, /\.child-puzzle-tile \{[^}]*border: 1px solid rgba\(255,255,255,\.45\); border-radius: 0;/,
    "só borda fina, sem raio");
  assert.ok(!/\.child-puzzle-grid \{[^}]*gap: 4px/.test(css), "sem gap antigo");
});

test("beta iPhone: caça cabe na tela e difícil tem zoom no quadro", () => {
  assert.deepEqual(wordSearchLayout("facil", true),
    { size: 8, rows: 6, maxWordLength: 7, zoom: false });
  assert.deepEqual(wordSearchLayout("medio", true),
    { size: 8, rows: 9, maxWordLength: 7, zoom: false });
  assert.deepEqual(wordSearchLayout("dificil", true),
    { size: 13, rows: 13, maxWordLength: 12, zoom: true });
  assert.equal(wordSearchLayout("dificil", false).zoom, false, "desktop sem zoom");
  const words = childWords(study, library);
  for (const [level, cols] of [["facil", 8], ["medio", 8]]) {
    const puzzle = buildWordSearch(words, level, seeded(), true);
    assert.equal(puzzle.size, cols, `${level} 8 colunas no celular`);
    assert.ok(puzzle.placements.length >= 4, level);
    assert.ok(puzzle.placements.every((pl) => pl.letters.length <= 7), level);
    for (const pl of puzzle.placements) {
      assert.equal(pl.cells.map((c) => puzzle.grid[c.row][c.col]).join(""),
        pl.letters, pl.word);
    }
  }
  const many = [...words,
    ...["sol", "lua", "rio", "flor", "pedra", "casa", "livro", "peixe"]
      .map((word) => ({ word, hint: "Aparece nesta história.", kind: "palavra",
        letters: word.toUpperCase(), letterEligible: true }))];
  const dificil = buildWordSearch(many, "dificil", seeded(7), true);
  assert.equal(dificil.size, 13);
  assert.equal(dificil.rows, 13);
  assert.equal(dificil.placements.length, 12);
  const games = read("../src/components/study/child-games.tsx");
  assert.ok(games.includes('matchMedia("(max-width: 640px)")'), "compacto no celular");
  assert.ok(games.includes("child-wordsearch-viewport"), "quadro de zoom");
  assert.ok(games.includes("Mover quadro") && games.includes("Aproximar"),
    "controles de zoom/mover");
  assert.ok(games.includes('"pinch"'), "pinça dentro do quadro");
  const css = read("../src/app/globals.css");
  assert.match(css, /\.child-wordsearch-viewport \{[^}]*overflow: hidden;[^}]*touch-action: none;/);
  assert.ok(!css.includes(".child-wordsearch-scroll"), "sem rolagem lateral do caça");
  assert.ok(!/\.child-wordsearch-grid \{[^}]*min-width: 320px/.test(css));
});

test("beta iPhone: cruzadas sem zoom automático do Safari", () => {
  const css = read("../src/app/globals.css");
  // Campo com fonte < 16px faz o iOS ampliar a página ao focar.
  assert.match(css, /\.child-crossword-cell input \{[^}]*font-size: clamp\(16px,/,
    "letra nunca abaixo de 16px");
  assert.ok(!/\.child-crossword-grid \{[^}]*min-width: 320px/.test(css),
    "grade cabe na tela");
  const games = read("../src/components/study/child-games.tsx");
  assert.ok(games.includes("repeat(${puzzle.cols}, minmax(0, 1fr))"),
    "colunas encolhem para caber");
  assert.ok(!games.includes("minmax(34px"), "sem largura mínima empurrando");
});

test("beta: trocar imagem do quebra mantém proporção natural no arrasto", () => {
  const games = read("../src/components/study/child-games.tsx");
  const css = read("../src/app/globals.css");
  // Mede a proporção natural de todas as imagens do seletor.
  assert.match(games, /naturalWidth/);
  assert.match(games, /naturalHeight/);
  assert.match(games, /"--child-puzzle-ratio": imageRatio/);
  assert.match(games, /aspectRatio: `\$\{imageRatio\} \/ 1`/);
  assert.match(games, /gridTemplateColumns: `repeat\(\$\{cols\}, minmax\(0, 1fr\)\)`/);
  assert.match(games, /gridTemplateRows: `repeat\(\$\{rows\}, minmax\(0, 1fr\)\)`/);
  // Fundo sem esticar: largura em %, altura automática (Ecclesia).
  assert.match(games, /backgroundSize: `\$\{scaleX \* 100\}% auto`/);
  assert.doesNotMatch(games, /backgroundSize: `\$\{scaleX \* 100\}% \$\{scaleY \* 100\}%`/);
  // Fantasma guarda largura E altura da peça (retrato/paisagem).
  assert.match(games, /tileWidth: rect\.width, tileHeight: rect\.height/);
  assert.match(games, /width: drag\.tileWidth, height: drag\.tileHeight/);
  assert.doesNotMatch(games, /tileSize/);
  // Troca recomeça partida e limpa resultado/prévia/arrasto anteriores.
  assert.match(games, /setShowPreview\(false\);[\s\S]{0,160}onReset\(\);/);
  assert.match(games, /onReset=\{\(\) => setResult\(""\)\}/);
  assert.match(games, /key=\{image\.url\} className="child-puzzle-grid"/);
  // Um dedo por vez: segundo toque não rouba o arrasto em curso.
  assert.match(games, /press\.pointerId !== event\.pointerId/);
  // CSS: tabuleiro pela proporção com limite de altura, peça sem
  // quadrado forçado, peças encostadas e borda fina preservados.
  assert.match(css, /\.child-puzzle-grid \{[^}]*gap: 0;[^}]*72dvh \* var\(--child-puzzle-ratio, 1\)/);
  assert.match(css, /\.child-puzzle-grid, \.child-puzzle-preview \{[^}]*62dvh \* var\(--child-puzzle-ratio, 1\)/);
  assert.doesNotMatch(css, /\.child-puzzle-tile \{ aspect-ratio: 1;/);
  assert.match(css, /\.child-puzzle-tile \{ width: 100%; height: 100%; border: 1px solid/);
  assert.match(css, /\.child-puzzle-thumb img \{[^}]*object-fit: cover;/);
  assert.match(css, /\.child-puzzle-preview img \{[^}]*object-fit: cover;[^}]*transform: scale\(1\.1628\);/);
});

test("beta iPad: grade do quebra acompanha a proporção, sem tira achatada", () => {
  // Quadrada mantém o nível clássico 3/4/5.
  assert.deepEqual(puzzleGridDimensions(3, 1), { cols: 3, rows: 3 });
  assert.deepEqual(puzzleGridDimensions(4, 1), { cols: 4, rows: 4 });
  assert.deepEqual(puzzleGridDimensions(5, 1), { cols: 5, rows: 5 });
  // Panorâmica do print (Gênesis 1, ~2,09): peças perto do quadrado,
  // não tiras 2:1; total perto do nível.
  assert.deepEqual(puzzleGridDimensions(5, 2.09), { cols: 7, rows: 3 });
  assert.deepEqual(puzzleGridDimensions(4, 2.09), { cols: 6, rows: 3 });
  assert.deepEqual(puzzleGridDimensions(3, 2.09), { cols: 4, rows: 2 });
  // Retrato espelha a panorâmica.
  assert.deepEqual(puzzleGridDimensions(5, 0.48), { cols: 3, rows: 7 });
  assert.deepEqual(puzzleGridDimensions(3, 0.5), { cols: 2, rows: 4 });
  // Peça perto do quadrado em qualquer proporção/nível razoável.
  for (const size of [3, 4, 5]) {
    for (const ratio of [0.4, 0.67, 1, 1.5, 2.09, 2.5]) {
      const { cols, rows } = puzzleGridDimensions(size, ratio);
      const tileRatio = ratio * rows / cols;
      assert.ok(tileRatio > 0.55 && tileRatio < 1.8,
        `peça ${tileRatio} em nível ${size} proporção ${ratio}`);
    }
  }
  assert.equal(PUZZLE_EDGE_CROP, 0.07);
  const games = read("../src/components/study/child-games.tsx");
  const css = read("../src/app/globals.css");
  // Miniatura na proporção natural, sem quadrado com faixa preta.
  assert.match(games, /aspectRatio: `\$\{thumbRatio\} \/ 1`/);
  assert.doesNotMatch(css, /\.child-puzzle-thumb \{ width: 64px; height: 64px;/);
  // Prévia no mesmo enquadramento/largura do tabuleiro.
  assert.match(games, /className="child-puzzle-preview"/);
  assert.match(css, /\.child-puzzle-preview \{[^}]*720px[^}]*72dvh \* var\(--child-puzzle-ratio, 1\)/);
  assert.match(css, /\.child-puzzle-grid \{[^}]*720px[^}]*72dvh \* var\(--child-puzzle-ratio, 1\)/);
});
