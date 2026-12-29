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

test("barra amarela de percorrer saiu; ajuste fino discreto mantém a navegação", () => {
  assert.ok(!explorer.includes("timeline-global-cursor"), "bloco da barra amarela removido");
  assert.ok(!explorer.includes("Percorrer toda a cronologia"));
  // o controle continua existindo (teclado + percurso fino), dentro do cartão do ponto
  assert.match(explorer, /className="timeline-cursor-adjust"/);
  assert.match(explorer, /id="public-timeline-slider" type="range"/);
  assert.match(explorer, /aria-valuetext=/);
  // e tocar numa faixa do gráfico segue movendo o ponto
  assert.match(explorer, /onClick=\{moveCursorFromTrackClick\}/);
  assert.match(explorer, /toque numa faixa para mover o ponto/);
});

test("cartão do ponto mostra período e ano aproximado só com eixo de anos", () => {
  assert.match(explorer, /className="timeline-cursor-period"/);
  assert.match(explorer, /axis_mode \?\? "year"\) === "year"/);
  assert.match(explorer, /formatCursorYear/);
  assert.match(explorer, /a\.C\./);
});
