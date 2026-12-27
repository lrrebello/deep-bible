import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
const data=readFileSync(new URL("../src/lib/genealogy.ts",import.meta.url),"utf8");
const explorer=readFileSync(new URL("../src/components/genealogy/genealogy-explorer.tsx",import.meta.url),"utf8");
const header=readFileSync(new URL("../src/components/layout/app-header.tsx",import.meta.url),"utf8");
const study=readFileSync(new URL("../src/components/study/study-view.tsx",import.meta.url),"utf8");
test("árvore avança por época com patriarcas e fontes",()=>{
  for(const label of ["Abraão","Isaque","Jacó e Esaú","Filhos de Jacó e Esaú"]) assert.ok(data.includes(label));
  for(const ref of ["Gn 12,1-4","Gn 35,23-26","Gn 36,9-14"]) assert.ok(data.includes(ref));
  assert.ok(explorer.includes("peopleUntilEra"));
  assert.ok(explorer.includes("Fontes"));
});
test("referência achável e link discreto no estudo",()=>{
  assert.ok(header.includes("/arvore-genealogica"));
  assert.ok(study.includes("Ver família na árvore genealógica"));
});
