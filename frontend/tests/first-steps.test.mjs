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
