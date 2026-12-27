import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
const data=readFileSync(new URL("../src/lib/genealogy.ts",import.meta.url),"utf8");
const explorer=readFileSync(new URL("../src/components/genealogy/genealogy-explorer.tsx",import.meta.url),"utf8");
const css=readFileSync(new URL("../src/app/globals.css",import.meta.url),"utf8");
const header=readFileSync(new URL("../src/components/layout/app-header.tsx",import.meta.url),"utf8");
const study=readFileSync(new URL("../src/components/study/study-view.tsx",import.meta.url),"utf8");
test("árvore avança por época com patriarcas e fontes",()=>{
  for(const label of ["Abraão","Isaque","Jacó e Esaú","Filhos de Jacó e Esaú"]) assert.ok(data.includes(label));
  for(const ref of ["Gn 12,1-4","Gn 35,23-26","Gn 36,9-14"]) assert.ok(data.includes(ref));
  assert.ok(explorer.includes("peopleUntilEra"));
  assert.ok(explorer.includes("Fontes"));
});
test("diagrama visual: irmãos lado a lado, mães coloridas e conectores",()=>{
  for(const mother of ['"lia","Lia"','"bila","Bila"','"zilpa","Zilpa"','"raquel","Raquel"','"ada","Ada"','"basemate","Basemate"','"oolibama","Oolibama"']) assert.ok(data.includes(mother),mother);
  assert.ok(data.includes("mother"));
  for(const token of ["UNIONS","SPOUSE_ROWS","busPath","genealogy-connectors","FAMILY_COLORS","LEGEND"]) assert.ok(explorer.includes(token),token);
  // Jacó e Esaú na mesma fileira, filhos em fileira agrupados por mãe
  assert.ok(explorer.includes('jaco: { x: 626, y: 450 }, esau: { x: 1776, y: 450 }'));
  assert.ok(explorer.includes("childRow"));
  assert.ok(css.includes(".genealogy-node{position:absolute"));
});
test("zoom de pinça, botões, tela cheia e transição suave",()=>{
  for(const token of ["onPointerDown","onPointerMove","pinch","zoomTo","fitAll","requestFullscreen","Tela cheia","Ver tudo","Centralizar"]) assert.ok(explorer.includes(token),token);
  assert.ok(css.includes("touch-action:none"));
  assert.ok(css.includes("overflow:auto"));
  assert.ok(css.includes(".genealogy-canvas.smooth{transition:transform .35s ease}"));
  assert.ok(css.includes(".genealogy-fullscreen{position:fixed"));
  assert.ok(css.includes("max-width:1680px"));
});
test("referência achável e link discreto no estudo",()=>{
  assert.ok(header.includes("/arvore-genealogica"));
  assert.ok(study.includes("Ver família na árvore genealógica"));
});
