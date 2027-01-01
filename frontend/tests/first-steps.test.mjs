import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { initialStep, trailProgressPercent } from "../src/lib/first-steps.ts";

const read = (p) => fs.readFileSync(new URL(p, import.meta.url), "utf8");

const trail = {
  total_steps: 10, steps_with_content: 10, completed_count: 3,
  next_step: 4, logged_in: true, steps: [],
};

test("passo inicial: URL manda, senão próximo não feito", () => {
  assert.equal(initialStep(trail, "7"), 7);
  assert.equal(initialStep(trail, null), 4);
  assert.equal(initialStep(trail, "99"), 4);
  assert.equal(initialStep({ ...trail, next_step: null }, null), 1);
  assert.equal(trailProgressPercent(trail), 30);
});

test("tela da trilha: área separada, prática, perguntas e pontes", () => {
  const page = read("../src/app/primeiros-passos/page.tsx");
  assert.match(page, /Começando a caminhar/);
  assert.match(page, /\/api\/v1\/first-steps/);
  assert.match(page, /Marcar como feito/);
  assert.match(page, /PRÁTICA DA SEMANA/);
  assert.match(page, /PARA CONVERSAR COM QUEM DISCIPULA VOCÊ/);
  assert.match(page, /href="\/plano-365"/);
  assert.match(page, /href=\{`\/estudo\/\$\{study\.id\}`\}/);
  const header = read("../src/components/layout/app-header.tsx");
  assert.match(header, /href="\/primeiros-passos".*>Primeiros passos</);
});

import { canManageFirstSteps, parseFirstStepContent } from "../src/lib/first-steps.ts";

const validContent = {
  objective: "Conhecer Jesus.",
  introduction: "Primeiro parágrafo.\n\nSegundo parágrafo.",
  practical_truth: "Jesus é o centro.",
  weekly_practice: "Ler João 1 esta semana.",
  questions: ["Quem é Jesus para você?", "O que mudou?", "Qual o próximo passo?"],
};

test("editorial: JSON válido, com ou sem cerca de código", () => {
  assert.deepEqual(parseFirstStepContent(JSON.stringify(validContent)).content, validContent);
  const fenced = "```json\n" + JSON.stringify(validContent) + "\n```";
  assert.deepEqual(parseFirstStepContent(fenced).content, validContent);
});

test("editorial: erro de JSON claro em pt-BR, sem salvar nada", () => {
  assert.match(parseFirstStepContent("").error, /Cole o JSON/);
  assert.match(parseFirstStepContent("{quebrado").error, /não é um JSON válido/);
  assert.match(parseFirstStepContent(JSON.stringify({ objective: "x" })).error, /Faltando no JSON/);
  assert.match(
    parseFirstStepContent(JSON.stringify({ ...validContent, questions: "oi" })).error,
    /perguntas/);
  assert.match(
    parseFirstStepContent(JSON.stringify({ ...validContent, objective: "x".repeat(601) })).error,
    /longo demais/);
});

test("editorial: só quem tem studies.manage vê a tela", () => {
  assert.equal(canManageFirstSteps({ permissions: ["studies.manage"] }), true);
  assert.equal(canManageFirstSteps({ permissions: ["studies.read"] }), false);
  assert.equal(canManageFirstSteps({ roles: ["editor_admin"] }), true);
  assert.equal(canManageFirstSteps({ roles: ["reader"] }), false);
  assert.equal(canManageFirstSteps(null), false);
  const page = read("../src/app/primeiros-passos/page.tsx");
  assert.match(page, /ÁREA EDITORIAL/);
  assert.match(page, /separado de Novo estudo/);
  assert.match(page, /Copiar prompt do passo/);
  assert.match(page, /\/api\/v1\/first-steps\/steps\/\$\{entry\.step\}\/prompt/);
  assert.match(page, /\/api\/v1\/first-steps\/steps\/\$\{entry\.step\}\/content/);
  assert.match(page, /accept="\.json,application\/json"/);
  assert.match(page, /PRÉVIA — CONFIRA ANTES DE SALVAR/);
  assert.match(page, /conteúdo atual continua no ar até você salvar/);
});

import { firstStepSharePath, firstStepShareText } from "../src/lib/first-steps.ts";

test("compartilhar passo: link direto, sem progresso pessoal", () => {
  const step = {
    step: 6, title: "Igreja: família da fé", reference: "Atos 2,41-47",
    objective: "Ninguém segue Jesus sozinho.", completed: true,
  };
  assert.equal(firstStepSharePath(step), "/primeiros-passos?passo=6");
  const text = firstStepShareText(step);
  assert.match(text, /Primeiros Passos 6 — Igreja: família da fé \(Atos 2,41-47\)/);
  assert.doesNotMatch(text, /feito|progresso|%/i);
  const page = read("../src/app/primeiros-passos/page.tsx");
  assert.match(page, /Compartilhar este passo/);
  assert.match(page, /navigator\.share/);
  assert.match(page, /wa\.me/);
  assert.match(page, /Copiar link/);
  assert.match(page, /<ShareFirstStep step=\{step\} \/>/);
});
