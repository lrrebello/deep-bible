import assert from "node:assert";
import { readFileSync } from "node:fs";

// Regressão 2026-12-28: enquanto a ilustração real carregava, a vinheta
// genérica (paisagem, cidade, barco) aparecia por baixo e parecia imagem
// trocada. Carregando é skeleton neutro; vinheta só sem imagem ou no erro.
const poster = readFileSync(
  new URL("../src/components/study/illustrated-infographic.tsx", import.meta.url), "utf8");
assert.ok(poster.includes('className="poster-image-skeleton"'),
  "sem skeleton neutro no carregamento da ilustração");
assert.ok(poster.includes('state === "error"'),
  "vinheta genérica precisa ficar só para ausência/erro de imagem");
assert.ok(!poster.includes("<HeroFallback />\n            {hero &&"),
  "hero genérico ainda renderizado por baixo da imagem real");
assert.ok(!poster.includes("<StepFallback index={i} />\n                    {image &&"),
  "etapa genérica ainda renderizada por baixo da imagem real");
assert.ok(poster.includes("is-loaded"), "imagem sem fade-in ao carregar");

const css = readFileSync(new URL("../src/app/globals.css", import.meta.url), "utf8");
assert.ok(css.includes(".poster-image-skeleton{position:absolute;inset:0"),
  "skeleton precisa cobrir a área da imagem");
assert.ok(css.includes("prefers-reduced-motion"), "skeleton sem respeito a reduced-motion");
assert.ok(css.includes("@media print{.poster-image-skeleton{display:none!important}"),
  "skeleton vazando para a impressão do pôster");
console.log("poster-image-skeleton: ok");
