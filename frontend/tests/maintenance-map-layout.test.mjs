import assert from "node:assert";
import { readFileSync } from "node:fs";

// Regressão (iPad, 2026-12-26): a galeria do cartão largo da manutenção vira
// 2 colunas (761–1099px) e 3 no desktop para as imagens, mas o cartão do
// mapa ocupava uma coluna só e o mapa interno espremia numa faixa (~55px
// em 820px, ~2px no desktop). O cartão do mapa tem que ocupar a linha
// inteira da galeria, com a regra depois das colunas da galeria (cascata).
const css = readFileSync(new URL("../src/app/globals.css", import.meta.url), "utf8");

const mapSpan = css.indexOf(
  ".admin-maint-card .scene-gallery-grid > .scene-map-card { grid-column: 1 / -1;",
);
assert.ok(mapSpan >= 0, "cartão do mapa deve ocupar a linha inteira da galeria");

const galleryTwoCols = css.indexOf(
  ".admin-maint-card.is-wide .scene-gallery-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }",
);
const galleryThreeCols = css.indexOf(
  ".admin-maint-card.is-wide .scene-gallery-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }",
);
assert.ok(galleryTwoCols >= 0 && galleryThreeCols >= 0, "galeria de imagens mantém 2–3 colunas");
assert.ok(mapSpan > galleryTwoCols && mapSpan > galleryThreeCols,
  "regra do mapa precisa vir depois das colunas da galeria para vencer a cascata");

console.log("maintenance-map-layout: ok");
