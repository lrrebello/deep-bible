import assert from "node:assert";
import { readFileSync } from "node:fs";

// Regressão (iPhone, 2026-12-26): na linha do tempo do estudo (ex.: Gênesis
// 11), a calibragem inicial centrava o marco e rolava para além dos
// rótulos das faixas — "Registros" e "Gerações posteriores ao dilúvio"
// sumiam cortados à esquerda. O rótulo tem que ser sticky (acompanha a
// rolagem horizontal), com fundo opaco para as barras passarem por baixo,
// e a regra precisa vir depois do layout absoluto antigo (cascata).
const css = readFileSync(new URL("../src/app/globals.css", import.meta.url), "utf8");

const laneGrid = css.indexOf(
  ".timeline-unified-graph .timeline-unified-lane {\n  display: grid;",
);
assert.ok(laneGrid >= 0, "faixa gráfica deve ser grade rótulo + pista");

const stickyLabel = css.indexOf(
  ".timeline-unified-graph .timeline-unified-lane > strong {",
  laneGrid,
);
assert.ok(stickyLabel > laneGrid, "rótulo da faixa deve ter regra própria");
const labelBlock = css.slice(stickyLabel, css.indexOf("}", stickyLabel));
assert.ok(labelBlock.includes("position: sticky"), "rótulo deve acompanhar a rolagem (sticky)");
assert.ok(labelBlock.includes("left: 0"), "rótulo fixo na borda esquerda");
assert.ok(labelBlock.includes("background: var(--panel)"), "fundo opaco: barras passam por baixo");
assert.ok(labelBlock.includes("grid-column: 1 / -1"),
  "rótulo precisa da largura inteira da faixa para o sticky poder viajar");

const oldAbsolute = css.indexOf(".timeline-unified-lane>strong{position:absolute");
assert.ok(oldAbsolute >= 0 && stickyLabel > oldAbsolute,
  "regra sticky precisa vir depois do absoluto antigo para vencer a cascata");

const mobileLane = css.indexOf(
  ".timeline-unified-graph .timeline-unified-lane { grid-template-columns: 145px",
  stickyLabel,
);
assert.ok(mobileLane > stickyLabel, "celular mantém coluna de rótulo de 145px");

console.log("timeline-lane-labels: ok");
