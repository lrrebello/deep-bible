// Contexto anterior do pôster ("Onde estamos na história?").
//
// Espelho de backend/app/services/studies/previous_context.py: a fonte
// canônica já existe no estudo (near_context.preceding_events, o "O que
// veio antes" do estudo completo) e a caixa deriva dela, sem duplicar
// campo nem gerar texto novo. Sem fonte adequada, a caixa some do
// pôster — geografia nunca é reetiquetada como contexto anterior; ela
// continua no mapa e no estudo completo, e a pendência aparece na
// manutenção editorial.

export type PreviousStoryContext = {
  text: string;
  source: string;
  status: "pronto" | "derivado" | "pendente";
  detail: string;
};

const POSTER_LIMIT = 320;
const ABSENCE = /^(não informado|nao informado|não incluído|sem informação|não identificado|desconhecido|não se aplica)/i;
const RAW_EXCERPT = /^\d{1,3}\.\s/;
const VERSE_MARKERS = /(?:^|\s)\d{1,3}\.\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ]/g;
const GENERIC_CONNECTIONS = new Set([
  "contexto imediato da passagem estudada",
  "contexto imediato da passagem estudada.",
]);
const PREVIOUS_MARKERS = /(depois d|após |antes d|até aqui|já tinha|já havia|já tinha sido|vem depois|fica entre|logo antes|capítulo anterior|capítulos anteriores|história iniciada|continua a história|retoma |abertura d|abre a bíblia|começo d|primeiro livro|porta de entrada|antes das histórias|antes de famílias|no começo|epílogo depois|depois dos|depois das|depois do|depois da|antes que|precede|anteriormente)/i;
const FUTURE_MARKERS = /(logo depois|capítulo seguinte|depois, em|em seguida, o capítulo|vai contar|contará|prepara o capítulo seguinte)/i;

function clean(value: unknown): string {
  if (typeof value === "string") return value.replace(/\s+/g, " ").trim();
  if (typeof value === "number") return String(value);
  return "";
}

function known(value: unknown): string {
  const text = clean(value);
  return !text || ABSENCE.test(text) ? "" : text;
}

function sentences(text: string): string[] {
  return (text.match(/[^.!?…]+[.!?…]+["”)]?|[^.!?…]+$/g) ?? [])
    .map((part) => part.trim())
    .filter(Boolean);
}

function fitSentences(list: string[], limit = POSTER_LIMIT): string {
  const chosen: string[] = [];
  let total = 0;
  for (const sentence of list) {
    const extra = sentence.length + (chosen.length ? 1 : 0);
    if (chosen.length && total + extra > limit) break;
    chosen.push(sentence);
    total += extra;
    if (total >= limit) break;
  }
  return chosen.join(" ").trim();
}

function isRawExcerpt(event: string, connection: string): boolean {
  if (GENERIC_CONNECTIONS.has(connection.toLowerCase())) return true;
  return RAW_EXCERPT.test(event) && (event.match(VERSE_MARKERS) ?? []).length >= 2;
}

type PrecedingEvent = { reference: string; event: string; connection: string };

function precedingEvents(content: any): PrecedingEvent[] {
  const near = content?.near_context;
  if (!near || typeof near !== "object") return [];
  const events: PrecedingEvent[] = [];
  const seen = new Set<string>();
  for (const item of Array.isArray(near.preceding_events) ? near.preceding_events : []) {
    if (!item || typeof item !== "object") continue;
    const event = known(item.event);
    const connection = known(item.connection);
    if (event.length < 20 || event.length > 420) continue;
    if (isRawExcerpt(event, connection)) continue;
    const key = event.toLowerCase();
    if (seen.has(key)) continue;
    seen.add(key);
    events.push({ reference: clean(item.reference), event, connection });
  }
  return events;
}

function fromPrecedingEvents(content: any): string {
  const events = precedingEvents(content);
  if (!events.length) return "";
  // O acontecimento imediato anterior e a conexão dele (a tensão que a
  // passagem encontra) têm prioridade no orçamento da caixa; os
  // anteriores entram antes deles só se couberem inteiros.
  const last = events[events.length - 1];
  const lastSentences = sentences(last.event);
  if (last.connection && !GENERIC_CONNECTIONS.has(last.connection.toLowerCase())) {
    for (const sentence of sentences(last.connection)) {
      if (!lastSentences.includes(sentence)) lastSentences.push(sentence);
    }
  }
  let text = fitSentences(lastSentences);
  if (lastSentences.join(" ").length <= POSTER_LIMIT) {
    let earlier: string[] = [];
    for (const item of [...events.slice(0, -1)].reverse()) {
      const candidate = [...sentences(item.event), ...earlier, ...lastSentences];
      if (candidate.join(" ").length <= POSTER_LIMIT) {
        earlier = [...sentences(item.event), ...earlier];
      }
    }
    text = [...earlier, ...lastSentences].join(" ").trim();
  }
  return text;
}

function markedSentences(value: unknown): string[] {
  const text = known(value);
  if (!text) return [];
  return sentences(text).filter(
    (sentence) => PREVIOUS_MARKERS.test(sentence) && !FUTURE_MARKERS.test(sentence),
  );
}

export function derivePreviousStoryContext(content: any): PreviousStoryContext {
  const study = content && typeof content === "object" ? content : {};

  // Projeção do servidor (vitrine pública): já derivada da mesma fonte.
  const projected = known(study.previous_story_context);
  if (projected.length >= 20) {
    return {
      text: fitSentences(sentences(projected)),
      source: clean(study.previous_story_context_source) || "previous_story_context",
      status: study.previous_story_context_status === "derivado" ? "derivado" : "pronto",
      detail: "Contexto anterior derivado pelo servidor da fonte revisada do estudo.",
    };
  }

  const illustrated = study.editorial_infographics?.illustrated;
  const storySoFar = known(illustrated?.story_so_far);
  if (storySoFar.length >= 20) {
    return {
      text: fitSentences(sentences(storySoFar)),
      source: "editorial_infographics.illustrated.story_so_far",
      status: "pronto",
      detail: "Contexto anterior do infográfico editorial.",
    };
  }

  const text = fromPrecedingEvents(study);
  if (text) {
    return {
      text,
      source: "near_context.preceding_events",
      status: "pronto",
      detail: "Derivado de “O que veio antes” (near_context.preceding_events), sem texto novo.",
    };
  }

  const context = study.interpretive_context ?? {};
  for (const [field, label] of [
    ["book_context", "contexto do livro"],
    ["literary_context", "contexto literário"],
  ] as const) {
    const marked = markedSentences(context[field]);
    if (marked.length) {
      return {
        text: fitSentences(marked.slice(0, 2)),
        source: `interpretive_context.${field}`,
        status: "derivado",
        detail: `Sem acontecimentos anteriores aproveitáveis; caixa derivada de frase de contexto anterior já revisada no ${label}.`,
      };
    }
  }

  const trajectories = Array.isArray(study.near_context?.character_trajectories)
    ? study.near_context.character_trajectories
    : [];
  for (const item of trajectories) {
    if (!item || typeof item !== "object") continue;
    const prior = known(item.prior_history);
    if (prior.length >= 30 && !isRawExcerpt(prior, "")) {
      return {
        text: fitSentences(sentences(prior)),
        source: "near_context.character_trajectories.prior_history",
        status: "derivado",
        detail: `Sem acontecimentos anteriores aproveitáveis; caixa derivada do histórico anterior já revisado de ${clean(item.character) || "personagem"}.`,
      };
    }
  }

  return {
    text: "",
    source: "pendente",
    status: "pendente",
    detail:
      "Sem contexto anterior aproveitável: preencha “O que veio antes” (near_context.preceding_events) na edição estruturada. A geografia não foi reetiquetada como contexto anterior.",
  };
}
