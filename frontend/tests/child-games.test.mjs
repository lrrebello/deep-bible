import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";

const read = (p) => fs.readFileSync(new URL(p, import.meta.url), "utf8");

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
  for (const label of ["Jogo da memória", "Quebra-cabeça", "Quiz da história", "Ordenar a história"]) {
    assert.ok(read("../src/lib/child-games.ts").includes(label), label);
  }
});

test("compartilhar no fim: cartão assinado e link no jogo certo", () => {
  const lib = read("../src/lib/child-games.ts");
  assert.ok(lib.includes("Bereia · © 2026 Lucas Rebello"));
  assert.ok(lib.includes("?jogo=${game}#jogos"));
  assert.ok(lib.includes("createChildGameCard"));
  const games = read("../src/components/study/child-games.tsx");
  assert.ok(games.includes("Compartilhar resultado"));
  assert.ok(games.includes("Baixar cartão"));
  assert.ok(games.includes("Alguém terminou um jogo desta história!"));
  // Com arquivo, link dentro do texto (Facebook não fica só com um).
  assert.ok(games.includes("text: `${shareText}\\n${url}`, files: [card]"));
});

test("PDF do leitor é endpoint próprio, exportação segue administrativa", () => {
  const games = read("../src/components/study/child-games.tsx");
  assert.ok(games.includes("/historia-infantil.pdf"));
  assert.ok(games.includes("Baixar o PDF é para quem tem conta"));
  assert.ok(!games.includes("kids-story.pdf"));
});
