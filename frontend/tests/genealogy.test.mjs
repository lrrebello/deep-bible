import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
const data=readFileSync(new URL("../src/lib/genealogy.ts",import.meta.url),"utf8");
const explorer=readFileSync(new URL("../src/components/genealogy/genealogy-explorer.tsx",import.meta.url),"utf8");
const css=readFileSync(new URL("../src/app/globals.css",import.meta.url),"utf8");
const header=readFileSync(new URL("../src/components/layout/app-header.tsx",import.meta.url),"utf8");
const study=readFileSync(new URL("../src/components/study/study-view.tsx",import.meta.url),"utf8");
test("árvore avança por época de Adão a Jesus com fontes",()=>{
  for(const label of ["Adão a Noé","Noé a Abraão","Abraão","Isaque","Jacó e Esaú","Filhos de Jacó e Esaú","Judá a Davi","Davi ao exílio","Exílio a Jesus"]) assert.ok(data.includes(label),label);
  for(const ref of ["Gn 5,1-5","Gn 10,21-31","Gn 12,1-4","Gn 35,23-26","Gn 36,9-14","Rt 4,18-22","Mt 1,8-11","Mt 1,13-15","Lc 3,23-38"]) assert.ok(data.includes(ref),ref);
  for(const name of ['"adao", "Adão"','"noe", "Noé"','"davi", "Davi"','"maria", "Maria"','"jesus", "Jesus"']) assert.ok(data.includes(name),name);
  assert.ok(explorer.includes("peopleUntilEra"));
  assert.ok(explorer.includes("Fontes"));
});
test("divergências Mateus e Lucas nomeadas, sem harmonização forçada",()=>{
  // Cainã só na LXX/Lucas, reis omitidos por Mateus, pais de José e de Salatiel
  for(const token of ["caina-lxx","LXX · Lc 3,36","omitido em Mt 1","acazias","joas","amazias","jeoaquim","salatiel-mt","salatiel-lc","jaco-pai-jose","eli-lc","Admim e Arni","como se cuidava"]) assert.ok(data.includes(token),token);
  for(const token of ["DASHED_EDGES","person.dashed","dashed: true"]) assert.ok(explorer.includes(token)||data.includes(token),token);
  assert.ok(css.includes(".genealogy-node.dashed{border-style:dashed}"));
  // Mateus e Lucas lado a lado convergindo em José/Maria/Jesus
  assert.ok(explorer.includes('chainPos(["salatiel-mt"'));
  assert.ok(explorer.includes('"eli-lc"], 1250, 3992'));
  assert.ok(explorer.includes('put("jesus", 990, 7700'));
});
test("diagrama visual: irmãos lado a lado, mães coloridas e conectores",()=>{
  for(const mother of ['"lia", "Lia"','"bila", "Bila"','"zilpa", "Zilpa"','"raquel", "Raquel"','"ada", "Ada"','"basemate", "Basemate"','"oolibama", "Oolibama"','"tamar", "Tamar"','"raabe", "Raabe"','"rute", "Rute"']) assert.ok(data.includes(mother),mother);
  assert.ok(data.includes("mother"));
  for(const token of ["MOTHER_GROUPS","SPOUSE_ROWS","busPath","genealogy-connectors","FAMILY_COLORS","LEGEND","BANDS","genealogy-band"]) assert.ok(explorer.includes(token),token);
  // Jacó e Esaú na mesma fileira, filhos em fileira agrupados por mãe
  assert.ok(explorer.includes('put("jaco", 626, 450 + S); put("esau", 1776, 450 + S)'));
  assert.ok(explorer.includes("childRow"));
  assert.ok(css.includes(".genealogy-node{position:absolute"));
  assert.ok(css.includes(".genealogy-band{position:absolute"));
});
test("zoom de pinça, botões, tela cheia e transição suave",()=>{
  for(const token of ["onPointerDown","onPointerMove","pinch","zoomTo","fitAll","requestFullscreen","Tela cheia","Ver tudo","Centralizar","pickEra"]) assert.ok(explorer.includes(token),token);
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
test("subtítulo do nó não repete palavra (Tamar: Judá · com Judá)",()=>{
  assert.ok(data.includes("export function genealogySubtitle"));
  assert.ok(explorer.includes("genealogySubtitle"));
  // ramo que é o próprio cônjuge/mãe ou já está no nome não entra duas vezes
  for(const token of ["branchRedundant","person.name.includes(person.branch)","relationName"]) assert.ok(data.includes(token),token);
  // rótulos curados onde ramo = nome ou resumo
  for(const label of ['subtitle: "pai de Sem, Cam e Jafé"','subtitle: "filho de Noé"','subtitle: "resumo de Gênesis 10"','subtitle: "casa de Abraão"','subtitle: "sobrinho de Abrão"']) assert.ok(data.includes(label),label);
});
