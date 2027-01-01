export type FirstStepStudy = {
  id: number;
  title: string;
  passage_label: string;
};

export type FirstStep = {
  step: number;
  title: string;
  reference: string;
  objective: string | null;
  introduction: string | null;
  practical_truth: string | null;
  weekly_practice: string | null;
  questions: string[];
  has_content: boolean;
  studies: FirstStepStudy[];
  completed: boolean;
};

export type FirstStepsTrail = {
  total_steps: number;
  steps_with_content: number;
  completed_count: number;
  next_step: number | null;
  logged_in: boolean;
  steps: FirstStep[];
};

/** Passo que a tela abre: o pedido na URL, senão o próximo não feito. */
export function initialStep(trail: FirstStepsTrail, requested: string | null): number {
  const parsed = Number(requested);
  if (Number.isInteger(parsed) && parsed >= 1 && parsed <= trail.total_steps) {
    return parsed;
  }
  return trail.next_step ?? 1;
}

export function trailProgressPercent(trail: FirstStepsTrail): number {
  if (!trail.total_steps) return 0;
  return Math.round((trail.completed_count / trail.total_steps) * 100);
}

/** Conteúdo de um passo gerado fora (Claude pago) e colado na tela editorial. */
export type FirstStepContent = {
  objective: string;
  introduction: string;
  practical_truth: string;
  weekly_practice: string;
  questions: string[];
};

const FIELD_LABELS: Record<string, string> = {
  objective: "objetivo (objective)",
  introduction: "introdução (introduction)",
  practical_truth: "verdade prática (practical_truth)",
  weekly_practice: "prática da semana (weekly_practice)",
  questions: "perguntas (questions)",
};

const FIELD_LIMITS: Record<string, number> = {
  objective: 600, introduction: 4000,
  practical_truth: 1000, weekly_practice: 1000,
};

/**
 * Lê e valida o JSON colado/enviado na tela editorial da trilha.
 * Aceita o JSON puro ou cercado por ```json ... ``` (como as IAs
 * costumam devolver). Erro sempre em pt-BR, dizendo o que falta;
 * nada é salvo enquanto isto não passar.
 */
export function parseFirstStepContent(
  raw: string,
): { content: FirstStepContent } | { error: string } {
  const text = raw.trim()
    .replace(/^```(?:json)?\s*/i, "")
    .replace(/\s*```$/, "")
    .trim();
  if (!text) return { error: "Cole o JSON gerado ou envie o arquivo .json antes de salvar." };
  let data: unknown;
  try {
    data = JSON.parse(text);
  } catch {
    return { error: "O texto colado não é um JSON válido. Confira se copiou a resposta inteira da IA, sem cortar o começo nem o fim." };
  }
  if (!data || typeof data !== "object" || Array.isArray(data)) {
    return { error: "O JSON precisa ser um objeto com objective, introduction, practical_truth, weekly_practice e questions." };
  }
  const record = data as Record<string, unknown>;
  const missing: string[] = [];
  const content = {} as Record<string, unknown>;
  for (const field of ["objective", "introduction", "practical_truth", "weekly_practice"]) {
    const value = record[field];
    if (typeof value !== "string" || !value.trim()) {
      missing.push(FIELD_LABELS[field]);
    } else if (value.trim().length > FIELD_LIMITS[field]) {
      return { error: `O campo ${FIELD_LABELS[field]} ficou longo demais (${value.trim().length} caracteres; o limite é ${FIELD_LIMITS[field]}). Encurte esse campo e cole de novo.` };
    } else {
      content[field] = value.trim();
    }
  }
  const questions = record.questions;
  if (!Array.isArray(questions)
      || questions.some((q) => typeof q !== "string" || !q.trim())) {
    missing.push(FIELD_LABELS.questions);
  } else if (questions.length > 5) {
    return { error: `São ${questions.length} perguntas; o limite é 5. Deixe só as principais e cole de novo.` };
  } else {
    content.questions = questions.map((q) => (q as string).trim());
  }
  if (missing.length) {
    return { error: `Faltando no JSON: ${missing.join(", ")}. Gere de novo com o prompt do passo ou complete esses campos.` };
  }
  return { content: content as unknown as FirstStepContent };
}

/**
 * Quem vê a tela editorial da trilha: quem tem studies.manage.
 * O /me pode expor permissões ou só papéis; editor_admin/superadmin
 * são os papéis com essa permissão. Isto é só apresentação: o
 * backend continua exigindo studies.manage em prompt e conteúdo.
 */
export function canManageFirstSteps(user: unknown): boolean {
  if (!user || typeof user !== "object") return false;
  const record = user as Record<string, unknown>;
  if (Array.isArray(record.permissions)) {
    const slugs = record.permissions
      .map((item) => (typeof item === "string"
        ? item : (item as { slug?: unknown })?.slug))
      .filter((slug): slug is string => typeof slug === "string");
    if (slugs.length) return slugs.includes("studies.manage");
  }
  const roles = Array.isArray(record.roles) ? record.roles : [];
  return roles.some((role) => role === "editor_admin" || role === "superadmin");
}

/**
 * Texto de compartilhar um passo da trilha: tema, passagem e objetivo.
 * Nunca leva progresso pessoal nem dado de quem compartilha; o link
 * direto do passo é montado na tela a partir da origem.
 */
export function firstStepShareText(step: FirstStep): string {
  const heading = `Primeiros Passos ${step.step} — ${step.title} (${step.reference})`;
  const objective = (step.objective ?? "").replace(/\s+/g, " ").trim();
  return objective ? `${heading}\n${objective}` : heading;
}

export function firstStepSharePath(step: FirstStep): string {
  return `/primeiros-passos?passo=${step.step}`;
}
