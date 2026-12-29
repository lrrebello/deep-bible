import assert from "node:assert";
import { readFileSync } from "node:fs";

// Regressão (2026-12-29): estudo infantil nasce sem línguas originais e
// tradições de propósito; a Central Editorial contava "4 de 6 seções" e
// pedia confirmação ao publicar. Seção que não se aplica à faixa fica fora
// do checklist, sem botão de gerar e sem aviso.
const page = readFileSync(
  new URL("../src/app/admin/editorial/page.tsx", import.meta.url), "utf8");

assert.ok(page.includes('const childOptionalBlocks = new Set(["linguas_originais", "tradicoes"])'),
  "blocos opcionais do infantil declarados");
assert.ok(page.includes('nao_aplicavel: "Não se aplica à faixa"'),
  "selo de não se aplica existe");
assert.ok(page.includes('b.itens > 0 || b.estado === "nao_aplicavel"'),
  "checklist derivado não cobra seção que não se aplica");
assert.ok(page.includes('bloco.estado !== "nao_aplicavel" && ('),
  "sem botão de gerar para seção que não se aplica");
assert.ok(page.includes("fora do checklist e sem aviso ao publicar"),
  "cartão explica que não é pendência");

console.log("checklist-infantil: ok");
