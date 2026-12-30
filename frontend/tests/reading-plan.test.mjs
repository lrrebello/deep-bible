import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import {
  audienceLabel, groupDaysByBook, initialDay, progressPercent,
} from "../src/lib/reading-plan.ts";

const read = (p) => fs.readFileSync(new URL(p, import.meta.url), "utf8");

function day(number, bookOrder, bookName, completed = false) {
  return {
    day: number, book_order: bookOrder, book_name: bookName,
    book_abbreviation: "Gn", testament: "AT", chapter_start: 1,
    chapter_end: 4, chapter_count: 4, reference: `${bookName} 1–4`,
    title: null, summary: null, introduction: null, reflection: null,
    practical_truths: [], has_content: false,
    studies: [], completed,
  };
}

const plan = {
  total_days: 365, days_with_content: 14, completed_count: 73,
  next_day: 74, logged_in: true,
  days: [day(1, 1, "Gênesis", true), day(2, 1, "Gênesis"), day(15, 2, "Êxodo")],
};

test("agrupa dias por livro na ordem do plano", () => {
  const groups = groupDaysByBook(plan.days);
  assert.equal(groups.length, 2);
  assert.equal(groups[0].book_name, "Gênesis");
  assert.equal(groups[0].completed_count, 1);
  assert.equal(groups[1].days[0].day, 15);
});

test("dia inicial: URL manda, senão próximo não lido", () => {
  assert.equal(initialDay(plan, "15"), 15);
  assert.equal(initialDay(plan, null), 74);
  assert.equal(initialDay(plan, "999"), 74);
  assert.equal(initialDay({ ...plan, next_day: null }, null), 1);
});

test("progresso e faixa do estudo ligado", () => {
  assert.equal(progressPercent(plan), 20);
  assert.equal(audienceLabel("child"), "Crianças");
  assert.equal(audienceLabel("youth"), "Jovens");
  assert.equal(audienceLabel("adult"), "Adultos");
});

test("tela do plano: área separada, progresso e estudo profundo", () => {
  const page = read("../src/app/plano-365/page.tsx");
  assert.match(page, /A Bíblia toda em/);
  assert.match(page, /\/api\/v1\/reading-plan/);
  assert.match(page, /Marcar como lido/);
  assert.match(page, /ANTES DE LER/);
  assert.match(page, /VERDADES PRÁTICAS/);
  assert.match(page, /ESTUDO APROFUNDADO GERADO POR IA/);
  assert.match(page, /href=\{`\/estudo\/\$\{study\.id\}`\}/);
  assert.match(page, /introdução deste dia ainda está em preparação/);
  const header = read("../src/components/layout/app-header.tsx");
  assert.match(header, /href="\/plano-365".*>Plano 365 dias</);
});

test("plano filtra estudos pela faixa e introdução em parágrafos", () => {
  const lib = read("../src/lib/reading-plan.ts");
  assert.match(lib, /audience_age_group\?: string \| null/);
  const page = read("../src/app/plano-365/page.tsx");
  // Resumo maior renderiza parágrafo a parágrafo, sem bloco único.
  assert.match(page, /split\(\/\\n\\s\*\\n\/\)/);
});
