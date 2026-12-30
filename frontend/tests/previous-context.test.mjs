import assert from "node:assert";
import { derivePreviousStoryContext } from "../src/lib/previous-context.ts";

// Gênesis 15: caixa vem de preceding_events, nunca da geografia vazia.
const genesis15 = derivePreviousStoryContext({
  interpretive_context: {
    geographical_context: "O capítulo não nomeia o lugar da visão.",
  },
  editorial_infographics: { illustrated: { where: "Lugar não nomeado." } },
  near_context: { preceding_events: [
    { reference: "Gn 14,17-24",
      event: "Abrão vence os reis, é abençoado por Melquisedeque e recusa o despojo.",
      connection: "Abrão volta ainda sem filho e sem herdeiro." },
  ] },
});
assert.equal(genesis15.status, "pronto");
assert.match(genesis15.text, /Melquisedeque/);
assert.match(genesis15.text, /sem filho/);
assert.doesNotMatch(genesis15.text, /não nomeia o lugar/);

// Só geografia: pendente, sem reetiquetar.
const pending = derivePreviousStoryContext({
  interpretive_context: { geographical_context: "Perto de Hebrom." },
  near_context: { preceding_events: [] },
});
assert.equal(pending.status, "pendente");
assert.equal(pending.text, "");

// Começo real deriva do book_context já revisado.
const beginning = derivePreviousStoryContext({
  interpretive_context: {
    book_context: "Gênesis abre a Bíblia: é o primeiro livro e o começo de tudo.",
  },
  near_context: { preceding_events: [] },
});
assert.equal(beginning.status, "derivado");

// Projeção do servidor (vitrine pública sem near_context inteiro).
const projected = derivePreviousStoryContext({
  previous_story_context: "Depois do resgate de Ló, Abrão segue sem filho.",
  previous_story_context_status: "pronto",
  previous_story_context_source: "near_context.preceding_events",
});
assert.equal(projected.status, "pronto");
assert.match(projected.text, /resgate de Ló/);

console.log("previous-context: ok");
