import assert from "node:assert";
import {
  GENEALOGY_PEOPLE,
  genealogyPersonForStudy,
  genealogySearchMatches,
  resolveGenealogyPerson,
} from "../src/lib/genealogy.ts";

// Regressão do relato do Lucas: Gênesis 16 contém o texto "Gênesis 1" e o
// casamento antigo por pedaço de texto abria a árvore em Adão a Noé.
for (const chapter of [12, 13, 14, 15, 16, 17, 18, 19, 20]) {
  assert.equal(
    genealogyPersonForStudy({ passageLabel: `Gênesis ${chapter}`, title: "Estudo", summary: "Abrão e Sarai" }),
    "abraao",
    `Gênesis ${chapter} deve focar Abraão`,
  );
}
assert.equal(genealogyPersonForStudy({ passageLabel: "Gênesis 16,1-16", title: "O Deus que vê Agar no deserto", characters: [{ name: "Agar" }, { name: "Sarai" }, { name: "Abrão" }] }), "abraao");
assert.equal(genealogyPersonForStudy({ passageLabel: "Gênesis 1", title: "Criação" }), "adao");
assert.equal(genealogyPersonForStudy({ passageLabel: "Gênesis 10", title: "Povos" }) === "adao", false);
assert.equal(genealogyPersonForStudy({ passageLabel: "Gênesis 7", title: "Arca", characters: [{ name: "Noé" }] }), "noe");
assert.equal(genealogyPersonForStudy({ passageLabel: "Gênesis 22", title: "Isaque", summary: "Abraão e Isaque", characters: [{ name: "Isaque" }, { name: "Abraão" }] }), "isaque");
assert.equal(genealogyPersonForStudy({ passageLabel: "Gênesis 28", title: "Jacó", summary: "Filho de Isaque", characters: [{ name: "Jacó" }] }), "jaco");
assert.equal(genealogyPersonForStudy({ passageLabel: "Gênesis 37", title: "José", characters: [{ name: "José" }, { name: "Jacó" }] }), "jose");
assert.equal(genealogyPersonForStudy({ passageLabel: "Lucas 2,1-20", title: "Nascimento", characters: [{ name: "Maria" }, { name: "José" }, { name: "Jesus" }] }), "jesus");
assert.equal(genealogyPersonForStudy({ passageLabel: "Mateus 1", title: "Genealogia", summary: "Filho de Davi, filho de Abraão" }), "jesus");
assert.equal(genealogyPersonForStudy({ passageLabel: "Êxodo 3", title: "Sarça", summary: "Deus de Abraão", characters: [{ name: "Moisés" }] }), "moises");

// ?pessoa= aceita id, nome antigo e alias, sem depender de acento.
assert.equal(resolveGenealogyPerson("abraao")?.era, 2);
assert.equal(resolveGenealogyPerson("Abrão")?.id, "abraao");
assert.equal(resolveGenealogyPerson("Agar")?.id, "hagar");
assert.equal(resolveGenealogyPerson("Sarai")?.id, "sara");
assert.equal(resolveGenealogyPerson("Jesus")?.era, 8);
assert.equal(resolveGenealogyPerson("ninguem"), null);
assert.ok(genealogySearchMatches("abrão").some((person) => person.id === "abraao"));
assert.ok(genealogySearchMatches("agar").some((person) => person.id === "hagar"));

// Toda pessoa do foco precisa existir na árvore.
for (const id of ["abraao", "jesus", "isaque", "jaco", "jose", "moises", "noe", "adao"]) {
  assert.ok(GENEALOGY_PEOPLE.some((person) => person.id === id), id);
}
console.log("genealogy-focus: ok");
