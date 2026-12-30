// Jogos da faixa infantil do Bereia (decisão do Lucas, 2026-12-30):
// o destino público é o Bereia, não o Ecclesia institucional. Os jogos
// nascem do estudo infantil PUBLICADO e usam só o que a vitrine já
// mostra (etapas, personagens e imagens aprovadas) — jogar não pede
// login e não guarda nota, nome nem resultado no servidor. Baixar o
// PDF da história continua sendo download: só para quem tem conta,
// como manda a vitrine. O cartão de resultado vai assinado para a
// autoria viajar junto quando a família postar.

export const CHILD_GAME_KEYS = ["memoria", "quebra", "quiz", "ordem"] as const;
export type ChildGameKey = (typeof CHILD_GAME_KEYS)[number];

export const CHILD_GAME_LABELS: Record<ChildGameKey, string> = {
  memoria: "Jogo da memória",
  quebra: "Quebra-cabeça",
  quiz: "Quiz da história",
  ordem: "Ordenar a história",
};

export const BEREIA_SIGNATURE = "Bereia · © 2026 Lucas Rebello";

export function isChildGameKey(value: unknown): value is ChildGameKey {
  return typeof value === "string"
    && (CHILD_GAME_KEYS as readonly string[]).includes(value);
}

export function buildChildGameUrl(origin: string, studyId: string | number, game?: ChildGameKey): string {
  const base = String(origin || "").replace(/\/+$/, "");
  const path = `/estudo/${encodeURIComponent(String(studyId))}`;
  return game ? `${base}${path}?jogo=${game}#jogos` : `${base}${path}`;
}

export function buildChildGameShareText(title: string, game: ChildGameKey, result: string): string {
  return [
    `🎉 Terminei o jogo ${CHILD_GAME_LABELS[game]} da história “${title}” no Bereia!`,
    result,
    "Quer ler a história e jogar também?",
  ].filter(Boolean).join("\n");
}

function text(value: unknown): string {
  if (typeof value === "string") return value.trim();
  if (typeof value === "number") return String(value);
  if (value && typeof value === "object") {
    const item = value as Record<string, unknown>;
    for (const key of ["title", "name", "explanation", "description", "content", "text", "summary"]) {
      const found = text(item[key]);
      if (found) return found;
    }
  }
  return "";
}
function list(value: unknown): any[] { return Array.isArray(value) ? value : []; }

export type ChildStage = { title: string; detail: string };
export type ChildCharacter = { name: string; role: string };

/** Etapas da história a partir do conteúdo público do estudo. */
export function childStages(study: any): ChildStage[] {
  const infographicSteps = list(study?.editorial_infographics?.illustrated?.steps);
  const source = infographicSteps.length ? infographicSteps
    : list(study?.structure).length ? list(study?.structure)
    : list(study?.visual_scenes);
  const seen = new Set<string>();
  const stages: ChildStage[] = [];
  for (const item of source) {
    const title = text(item?.title ?? item?.topic ?? item?.name);
    if (!title || seen.has(title.toLowerCase())) continue;
    seen.add(title.toLowerCase());
    stages.push({
      title,
      detail: text(item?.explanation ?? item?.description ?? item?.content ?? item?.summary),
    });
    if (stages.length >= 6) break;
  }
  return stages;
}

export function childCharacters(study: any): ChildCharacter[] {
  const seen = new Set<string>();
  const characters: ChildCharacter[] = [];
  for (const item of list(study?.characters)) {
    const name = text(item?.name);
    if (!name || seen.has(name.toLowerCase())) continue;
    seen.add(name.toLowerCase());
    characters.push({ name, role: text(item?.role) });
    if (characters.length >= 6) break;
  }
  return characters;
}

/** Embaralha sem repetir a ordem original quando dá (jogo não nasce pronto). */
export function shuffled<T>(items: T[], random: () => number = Math.random): T[] {
  const result = [...items];
  for (let i = result.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1));
    [result[i], result[j]] = [result[j], result[i]];
  }
  if (result.length > 2 && result.every((item, index) => item === items[index])) {
    [result[0], result[1]] = [result[1], result[0]];
  }
  return result;
}

export type QuizQuestion = { question: string; options: string[]; answer: string };

/** Quiz só com fatos do próprio estudo: ordem das etapas e personagens. */
export function buildChildQuiz(study: any, random: () => number = Math.random): QuizQuestion[] {
  const stages = childStages(study);
  const characters = childCharacters(study);
  const questions: QuizQuestion[] = [];
  const stageTitles = stages.map((stage) => stage.title);
  stages.forEach((stage, index) => {
    if (index === 0 || stageTitles.length < 3) return;
    const distractors = shuffled(stageTitles.filter((t) => t !== stage.title), random).slice(0, 2);
    questions.push({
      question: `Depois de “${stages[index - 1].title}”, o que acontece na história?`,
      options: shuffled([stage.title, ...distractors], random),
      answer: stage.title,
    });
  });
  if (stages.length >= 3) {
    questions.push({
      question: "Como a história começa?",
      options: shuffled([stages[0].title, ...shuffled(stageTitles.slice(1), random).slice(0, 2)], random),
      answer: stages[0].title,
    });
  }
  const withRole = characters.filter((character) => character.role);
  if (withRole.length >= 2) {
    const target = withRole[0];
    const distractors = shuffled(withRole.slice(1).map((c) => c.role), random).slice(0, 2);
    if (distractors.length) {
      questions.push({
        question: `Quem é ${target.name} nesta história?`,
        options: shuffled([target.role, ...distractors], random),
        answer: target.role,
      });
    }
  }
  if (characters.length >= 3) {
    questions.push({
      question: "Quem aparece nesta história?",
      options: shuffled([
        characters[0].name,
        ...shuffled(characters.slice(1).map((c) => c.name), random).slice(0, 2),
      ], random),
      answer: characters[0].name,
    });
  }
  return questions.slice(0, 5);
}

function wrapText(ctx: CanvasRenderingContext2D, value: string, maxWidth: number): string[] {
  const lines: string[] = [];
  let line = "";
  for (const word of String(value || "").split(/\s+/).filter(Boolean)) {
    const next = line ? `${line} ${word}` : word;
    if (ctx.measureText(next).width <= maxWidth || !line) line = next;
    else { lines.push(line); line = word; }
  }
  if (line) lines.push(line);
  return lines;
}

/** Cartão de resultado (PNG 1080×1350), sem nome da criança, assinado. */
export async function createChildGameCard(input: {
  title: string; passageLabel?: string; game: ChildGameKey; result: string;
}): Promise<File | null> {
  if (typeof document === "undefined") return null;
  const canvas = document.createElement("canvas");
  canvas.width = 1080;
  canvas.height = 1350;
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;
  const gradient = ctx.createLinearGradient(0, 0, 1080, 1350);
  gradient.addColorStop(0, "#315c46");
  gradient.addColorStop(0.55, "#98733b");
  gradient.addColorStop(1, "#1d3a2a");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 1080, 1350);
  ctx.fillStyle = "#fffaf0";
  ctx.beginPath();
  ctx.roundRect(70, 110, 940, 1130, 56);
  ctx.fill();
  ctx.textAlign = "center";
  ctx.fillStyle = "#315c46";
  ctx.font = "900 54px system-ui, sans-serif";
  ctx.fillText("🎉 Jogo terminado!", 540, 250);
  ctx.fillStyle = "#2b2118";
  ctx.font = "900 74px Georgia, serif";
  let y = 380;
  for (const line of wrapText(ctx, input.title, 820).slice(0, 3)) {
    ctx.fillText(line, 540, y);
    y += 90;
  }
  if (input.passageLabel) {
    ctx.fillStyle = "#5d4f42";
    ctx.font = "600 46px system-ui, sans-serif";
    ctx.fillText(input.passageLabel, 540, y + 8);
    y += 88;
  }
  ctx.fillStyle = "#98733b";
  ctx.font = "800 58px system-ui, sans-serif";
  ctx.fillText(CHILD_GAME_LABELS[input.game], 540, y + 60);
  y += 170;
  ctx.fillStyle = "#2b2118";
  ctx.font = "700 56px system-ui, sans-serif";
  for (const line of wrapText(ctx, input.result, 800).slice(0, 3)) {
    ctx.fillText(line, 540, y);
    y += 76;
  }
  ctx.fillStyle = "#315c46";
  ctx.font = "800 48px system-ui, sans-serif";
  ctx.fillText("📖 Ler a história e jogar também", 540, 1080);
  ctx.fillStyle = "#5d4f42";
  ctx.font = "600 40px system-ui, sans-serif";
  ctx.fillText(BEREIA_SIGNATURE, 540, 1150);
  const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/png"));
  return blob ? new File([blob], "resultado-bereia-infantil.png", { type: "image/png" }) : null;
}
