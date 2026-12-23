import assert from "node:assert";
import { ageOn, audienceForAge, audienceFromUser, normalizeAudienceAgeGroup } from "../src/lib/audience-age.ts";

// Faixas do Lucas: infantil até 11, jovem 12–18 inclusive, adulto 19+.
assert.equal(audienceForAge(0), "child");
assert.equal(audienceForAge(11), "child");
assert.equal(audienceForAge(12), "youth");
assert.equal(audienceForAge(18), "youth");
assert.equal(audienceForAge(19), "adult");
assert.equal(audienceForAge(41), "adult");
assert.equal(audienceForAge(null), null);
assert.equal(audienceForAge(-1), null);

// Aniversário conta no dia: véspera x dia de fazer 12 e de fazer 19.
assert.equal(ageOn("2014-12-23", new Date(2026, 11, 22)), 11);
assert.equal(ageOn("2014-12-23", new Date(2026, 11, 23)), 12);
assert.equal(audienceFromUser({ birth_date: "2014-12-23" }, new Date(2026, 11, 23)), "youth");
assert.equal(ageOn("2007-12-23", new Date(2026, 11, 22)), 18);
assert.equal(ageOn("2007-12-23", new Date(2026, 11, 23)), 19);
assert.equal(audienceFromUser({ birth_date: "2007-12-23" }, new Date(2026, 11, 22)), "youth");
assert.equal(audienceFromUser({ birth_date: "2007-12-23" }, new Date(2026, 11, 23)), "adult");
// Quem tem 18 o ano inteiro continua jovem até a véspera dos 19.
assert.equal(audienceFromUser({ birth_date: "2008-01-01" }, new Date(2026, 11, 31)), "youth");

// 29 de fevereiro: em ano sem 29/02, aniversário em 1º de março.
assert.equal(ageOn("2016-02-29", new Date(2027, 1, 28)), 10);
assert.equal(ageOn("2016-02-29", new Date(2027, 2, 1)), 11);
assert.equal(ageOn("2016-02-29", new Date(2028, 1, 29)), 12);

// Data inválida/futura/ausente não chuta faixa.
assert.equal(ageOn("2026-02-30", new Date(2026, 11, 23)), null);
assert.equal(ageOn("2030-01-01", new Date(2026, 11, 23)), null);
assert.equal(ageOn("23/12/2014", new Date(2026, 11, 23)), null);
assert.equal(ageOn(null), null);
assert.equal(ageOn(undefined), null);
assert.equal(ageOn("2014-12-23T00:00:00Z", new Date(2026, 11, 23)), 12);

// /me defensivo: birth_date manda; sem data válida cai para
// audience_age_group; sem nenhum dos dois, null (biblioteca mostra tudo).
assert.equal(audienceFromUser({ birth_date: "2017-06-01", audience_age_group: "adult" }, new Date(2026, 11, 23)), "child");
assert.equal(audienceFromUser({ audience_age_group: "youth" }), "youth");
assert.equal(audienceFromUser({ birth_date: "lixo", audience_age_group: "child" }), "child");
assert.equal(audienceFromUser({}), null);
assert.equal(audienceFromUser(null), null);
assert.equal(normalizeAudienceAgeGroup("infantil"), "child");
assert.equal(normalizeAudienceAgeGroup(" Adulto "), "adult");
assert.equal(normalizeAudienceAgeGroup("outro"), null);

console.log("audience-age: ok");
