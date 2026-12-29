import assert from "node:assert";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const explorer = readFileSync(
  new URL("../src/components/timeline/timeline-explorer.tsx", import.meta.url),
  "utf8",
);
const css = readFileSync(
  new URL("../src/app/globals.css", import.meta.url),
  "utf8",
);

test("faixa de épocas do gráfico mostra os anos de referência do período", () => {
  assert.match(explorer, /className="timeline-era-years">\{segment\.period\}/);
  // o tipo de eixo continua nomeado no title, sem roubar o lugar dos anos
  assert.match(explorer, /segment\.period\} \(\$\{segment\.labels\.join\(" \+ "\)\}\)/);
  assert.match(css, /\.timeline-era-years/);
});

test("chips de período mostram o rótulo curto de anos", () => {
  assert.match(explorer, /shortPeriodLabel\(segment\.period\)/);
  assert.match(explorer, /className="timeline-period-years"/);
  // período só descritivo e longo não inventa data no chip
  assert.match(explorer, /head\.length <= 30 \? head : ""/);
});

test("slider saiu de vez; navegação é por chips e toque nas faixas", () => {
  assert.ok(!explorer.includes("timeline-global-cursor"), "bloco da barra amarela removido");
  assert.ok(!explorer.includes("Percorrer toda a cronologia"));
  // nenhum slider disfarçado dentro do cartão do ponto
  assert.ok(!explorer.includes("public-timeline-slider"), "slider removido");
  assert.ok(!explorer.includes('type="range"'), "sem input range na linha do tempo pública");
  assert.ok(!explorer.includes("timeline-cursor-adjust"), "sem bloco de ajuste do ponto");
  assert.ok(!css.includes("timeline-cursor-adjust"), "sem CSS do slider removido");
  // chips de período e toque numa faixa do gráfico movem o ponto
  assert.match(explorer, /onClick=\{\(\) => goToSegment\(segment\)\}/);
  assert.match(explorer, /onClick=\{moveCursorFromTrackClick\}/);
  assert.match(explorer, /toque numa faixa para mover o ponto/);
});

test("cartão do ponto mostra período e ano aproximado só com eixo de anos", () => {
  assert.match(explorer, /className="timeline-cursor-period"/);
  assert.match(explorer, /axis_mode \?\? "year"\) === "year"/);
  assert.match(explorer, /formatCursorYear/);
  assert.match(explorer, /a\.C\./);
});
