import assert from "node:assert";
import { readFileSync } from "node:fs";
import { JEWISH_MONTHS, JEWISH_FESTIVALS, festivalAngle, studiesForFestival } from "../src/lib/jewish-calendar.ts";

assert.equal(JEWISH_MONTHS.length, 12);
assert.equal(JEWISH_MONTHS[0].name, "Nisã");
assert.equal(JEWISH_MONTHS[6].name, "Tisri");
const byId = Object.fromEntries(JEWISH_FESTIVALS.map((f) => [f.id, f]));
// Festas da Torá e posteriores não se misturam sem selo.
for (const id of ["pessach", "shavuot", "rosh-hashana", "yom-kippur", "sucot"]) assert.equal(byId[id].kind, "biblica", id);
for (const id of ["chanuca", "purim", "lag-baomer", "tu-bishvat"]) assert.equal(byId[id].kind, "posterior", id);
// Jesus: participação só onde o NT registra; Purim sem registro, sem forçar João 5.
assert.equal(byId["sucot"].jesusLink, "participou");
assert.equal(byId["chanuca"].jesusLink, "participou");
assert.equal(byId["purim"].jesusLink, "sem-registro");
assert.equal(byId["yom-kippur"].jesusLink, "tematica");
// Ângulos: Nisã no topo, Tisri embaixo, ordem do ano crescente.
assert.ok(festivalAngle(byId["pessach"]) < 30);
assert.ok(festivalAngle(byId["rosh-hashana"]) >= 180 && festivalAngle(byId["rosh-hashana"]) < 210);
assert.equal(festivalAngle(byId["shabat"]), null);
for (const festival of JEWISH_FESTIVALS) {
  assert.ok(festival.references.length >= 1, festival.id);
  assert.ok(festival.meaning.length > 60 && festival.jesus.length > 40, festival.id);
}
// Estudos casam por passagem e por nome.
const studies = [
  { id: 1, title: "A porta que Deus fechou", passage_label: "Gênesis 7" },
  { id: 2, title: "Jesus na festa das Cabanas", passage_label: "João 7" },
  { id: 3, title: "O arco", passage_label: "Gênesis 9", summary: "aliança" },
  { id: 4, title: "Ceia", passage_label: "Mateus 26", summary: "Páscoa com os discípulos" },
];
assert.deepEqual(studiesForFestival(byId["sucot"], studies).map((s) => s.id), [2]);
assert.deepEqual(studiesForFestival(byId["pessach"], studies).map((s) => s.id), [4]);
// Tela: círculo, pinça, zoom com transição e ficha.
const comp = readFileSync(new URL("../src/components/calendar/jewish-calendar-explorer.tsx", import.meta.url), "utf8");
for (const needle of ["pinch", "Ver tudo", "Tela cheia", "smooth", "Onde aparece", "Estudos publicados", "Jesus e esta festa"]) assert.ok(comp.includes(needle), needle);
const header = readFileSync(new URL("../src/components/layout/app-header.tsx", import.meta.url), "utf8");
assert.ok(header.includes("/calendario-judaico"));
console.log("jewish-calendar ok", JEWISH_FESTIVALS.length, "festas");
