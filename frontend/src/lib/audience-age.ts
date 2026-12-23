// Faixas etárias do Bereia (definição do Lucas, 2026-12-23):
//   infantil (child): até 11 anos completos   (idade <= 11)
//   jovem    (youth): de 12 a 18 anos completos, inclusive
//   adulto   (adult): a partir de 19 anos completos (idade >= 19)
// A faixa serve só como filtro inicial da biblioteca: nunca esconde
// estudo publicado de quem quer ver outra faixa (o filtro é visível e
// pode ser trocado/limpo na tela).
export type AudienceAgeGroup = "child" | "youth" | "adult";

export const AUDIENCE_AGE_LABELS: Record<AudienceAgeGroup, string> = {
  child: "Crianças (até 11 anos)",
  youth: "Jovens (12 a 18 anos)",
  adult: "Adultos (19 anos ou mais)",
};

const AUDIENCE_ALIASES: Record<string, AudienceAgeGroup> = {
  child: "child", crianca: "child", "criança": "child", infantil: "child", kids: "child",
  youth: "youth", jovem: "youth", jovens: "youth", teen: "youth", adolescente: "youth",
  adult: "adult", adulto: "adult", adultos: "adult",
};

/** Normaliza um valor qualquer de faixa ("child", "infantil", …) ou devolve null. */
export function normalizeAudienceAgeGroup(value: unknown): AudienceAgeGroup | null {
  if (typeof value !== "string") return null;
  return AUDIENCE_ALIASES[value.trim().toLowerCase()] ?? null;
}

/**
 * Idade em anos completos na data de referência (aniversário conta:
 * no dia em que faz 12 já é jovem; no dia em que faz 19 já é adulto).
 * Aceita "AAAA-MM-DD" (e ISO com hora, usando só a parte da data).
 * Data inválida, inexistente (ex.: 30 de fevereiro) ou futura: null.
 * Quem nasceu em 29 de fevereiro faz aniversário em 1º de março nos
 * anos sem 29 de fevereiro.
 */
export function ageOn(birthDate: unknown, today: Date = new Date()): number | null {
  if (typeof birthDate !== "string") return null;
  const match = birthDate.trim().match(/^(\d{4})-(\d{2})-(\d{2})(?:[T ].*)?$/);
  if (!match) return null;
  const year = Number(match[1]);
  const month = Number(match[2]);
  const day = Number(match[3]);
  // Confere se a data existe de verdade (sem rolar 30/02 para março).
  const check = new Date(Date.UTC(year, month - 1, day));
  if (check.getUTCFullYear() !== year || check.getUTCMonth() !== month - 1 || check.getUTCDate() !== day) {
    return null;
  }
  const todayYear = today.getFullYear();
  const todayMonth = today.getMonth() + 1;
  const todayDay = today.getDate();
  if (year > todayYear
    || (year === todayYear && (month > todayMonth || (month === todayMonth && day > todayDay)))) {
    return null; // nascimento no futuro: dado inválido, não chuta faixa
  }
  // Aniversário neste ano (29/02 vira 01/03 em ano não bissexto).
  let birthdayMonth = month;
  let birthdayDay = day;
  if (month === 2 && day === 29 && new Date(Date.UTC(todayYear, 1, 29)).getUTCMonth() !== 1) {
    birthdayMonth = 3;
    birthdayDay = 1;
  }
  let age = todayYear - year;
  if (todayMonth < birthdayMonth || (todayMonth === birthdayMonth && todayDay < birthdayDay)) {
    age -= 1;
  }
  return age >= 0 ? age : null;
}

/** Faixa pela idade completa: <=11 infantil, 12–18 jovem, >=19 adulto. */
export function audienceForAge(age: number | null | undefined): AudienceAgeGroup | null {
  if (typeof age !== "number" || !Number.isFinite(age) || age < 0) return null;
  if (age <= 11) return "child";
  if (age <= 18) return "youth";
  return "adult";
}

/**
 * Faixa do usuário logado a partir do /me, consumindo defensivamente o
 * que o backend expuser: `birth_date` (preferido — a idade muda com o
 * tempo e o cálculo aqui acompanha o aniversário) ou, sem data válida,
 * `audience_age_group` já calculado. Sem nenhum dos dois: null, e a
 * biblioteca abre mostrando tudo (visitante idem).
 */
export function audienceFromUser(user: unknown, today: Date = new Date()): AudienceAgeGroup | null {
  if (!user || typeof user !== "object") return null;
  const record = user as Record<string, unknown>;
  const birthDate = record.birth_date ?? record.birthDate ?? record.date_of_birth;
  const fromBirthDate = audienceForAge(ageOn(birthDate, today));
  if (fromBirthDate) return fromBirthDate;
  return normalizeAudienceAgeGroup(record.audience_age_group ?? record.audienceAgeGroup);
}
