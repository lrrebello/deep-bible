"use client";

import { useRef, useState } from "react";

type Props = { study: any; sceneImages: Record<number, { url: string; title: string }> };

function str(value: unknown): string {
  if (typeof value === "string") return value.trim();
  if (typeof value === "number") return String(value);
  return "";
}
function arr(value: unknown): any[] { return Array.isArray(value) ? value : []; }
function first(...values: unknown[]): string {
  for (const value of values) { const found = str(value); if (found) return found; }
  return "";
}
function plain(value: unknown): string {
  if (typeof value === "string" || typeof value === "number") return String(value);
  if (value && typeof value === "object") {
    const item = value as Record<string, unknown>;
    return first(item.explanation, item.description, item.content, item.notes, item.role, item.position, item.text, item.summary);
  }
  return "";
}
function fit(value: unknown, limit: number): string {
  const text = plain(value).replace(/\s+/g, " ").trim();
  if (text.length <= limit) return text;
  const cut = text.slice(0, limit + 1);
  const boundary = cut.lastIndexOf(" ");
  return (cut.slice(0, boundary > limit * 0.65 ? boundary : limit).replace(/[ ,;:.–—-]+$/, "") + "…");
}
// Texto real sobreposto: corta para caber no quadro, com expansão na tela.
function FitText({ value, limit, className = "" }: { value: unknown; limit: number; className?: string }) {
  const [open, setOpen] = useState(false);
  const full = plain(value).replace(/\s+/g, " ").trim();
  if (!full) return null;
  const cut = fit(full, limit);
  const truncated = cut.length < full.length;
  return <span className={className}>{open ? full : cut}{truncated && <> <button type="button" className="illustrated-expand" aria-expanded={open} onClick={() => setOpen(!open)}>{open ? "ver menos" : "ver mais"}</button></>}</span>;
}
function Icon({ name, className = "" }: { name: string; className?: string }) {
  if (["bible", "quill", "calendar", "pin", "people", "crown", "branch", "target", "cross", "scroll", "tree", "lamp", "patriarchs", "teaching", "gate", "floral"].includes(name)) {
    return <span className={`illustrated-watercolor-icon watercolor-${name} ${className}`} aria-hidden="true" />;
  }
  return <svg className={className} viewBox="0 0 100 100" aria-hidden="true"><use href={`/illustrations/infographic-icons.svg#${name}`} /></svg>;
}

export function IllustratedInfographic({ study, sceneImages }: Props) {
  const context = study?.interpretive_context ?? {};
  const infographic = study?.editorial_infographics?.illustrated ?? {};
  const structure = arr(study?.structure);
  const scenes = arr(study?.visual_scenes);
  const steps = (arr(infographic.steps).length ? arr(infographic.steps) : (scenes.length ? scenes : structure)).slice(0, 7);
  const topics = arr(study?.theological_topics);
  const characters = arr(study?.characters);
  const observations = arr(study?.text_observations);
  const history = arr(study?.historical_context);
  const crossRefs = arr(study?.cross_references);
  const reflections = arr(study?.pastoral_reflections);
  const hero = sceneImages[0] ?? Object.entries(sceneImages).sort(([a], [b]) => Number(a) - Number(b))[0]?.[1];

  const authorText = fit(first(infographic.author, study?.author, study?.author_name, context.author, context.speaker_and_audience, "Não informado neste estudo."), 105);
  const periodText = fit(first(infographic.period, study?.period, study?.historical_period, history.map((item: any) => first(item.period, item.date_label)).filter(Boolean).slice(0, 2).join(" · "), "Não informado neste estudo."), 88);
  const contextText = fit(first(infographic.context, context.historical_cultural_context, context.geographical_context, context.book_context, context.literary_context, study?.summary), 115);
  const mainTopic = topics[0];
  const topicText = fit(first(infographic.main_topic, mainTopic?.topic, study?.visual_purpose, context.original_meaning, "Não informado neste estudo."), 88);
  const keyVerse = study?.key_verse ?? arr(study?.key_verses)[0];
  const keyVerseReference = first(infographic.key_verse_reference, typeof keyVerse === "string" ? keyVerse : "", keyVerse?.reference, keyVerse?.verse, study?.key_verse_reference, structure[0]?.reference, study?.passage_label);
  const keyVerseText = fit(first(infographic.key_verse_text, keyVerse?.text, keyVerse?.content, keyVerse?.excerpt, study?.key_verse_text, study?.verse_key_text), 90);
  const whereText = fit(first(infographic.where, context.literary_context, context.book_context, study?.passage_label), 125);
  const purposeText = fit(first(infographic.purpose, study?.visual_purpose, context.original_meaning, mainTopic?.description, study?.summary), 150);
  const summaryText = fit(first(infographic.summary, study?.summary, context.original_meaning, study?.visual_purpose), 560);
  const originalMeaning = fit(first(infographic.original_meaning, context.original_meaning), 260);

  const topicItems = (arr(infographic.topics).length ? arr(infographic.topics) : topics.slice(0, 4)).slice(0, 4).map((item: any) => ({
    title: fit(first(item.title, item.topic, "Tema"), 48),
    body: fit(first(item.body, arr(item.interpretations).map(plain).find(Boolean), item.description), 115),
  }));
  const lessonItems = (arr(infographic.lessons).length ? arr(infographic.lessons) : reflections).slice(0, 4).map((item: any) => fit(item, 145)).filter(Boolean);
  const observationItems = (arr(infographic.observations).length ? arr(infographic.observations) : observations.slice(0, 3)).map((item: any) => ({
    title: fit(first(item.title, item.reference, "Observação"), 42),
    body: fit(first(item.body, item.content, item.description, item.explanation, item.note), 125),
  })).filter((item: any) => item.body);
  const verseItems = (arr(infographic.verses).length ? arr(infographic.verses) : [
    ...(keyVerseReference ? [{ reference: keyVerseReference, body: keyVerseText }] : []),
    ...crossRefs.slice(0, 3).map((item: any) => ({ reference: item.reference, body: item.relationship })),
  ]).slice(0, 4).map((item: any) => ({ reference: fit(item.reference, 42), body: fit(item.body ?? item.relationship, 105) }));
  const reflectionSource = arr(infographic.reflections).length ? arr(infographic.reflections)
    : [...reflections, ...observations].map((item: any) => first(item?.question, item?.reflection, item?.application)).filter(Boolean);
  const reflectionItems = reflectionSource.slice(0, 3).map((item: any) => fit(item, 130)).filter(Boolean);

  const pageRef = useRef<HTMLElement | null>(null);
  function exportPdf() {
    const page = pageRef.current;
    if (!page) return;
    const oldTitle = document.title;
    const passage = str(study?.passage_label) || "Estudo";
    const title = first(study?.title, "Infografico");
    const id = first(study?.id, study?.study_id);
    const safe = (value: string) => value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-zA-Z0-9._ -]/g, "").replace(/\s+/g, " ").trim().replaceAll(" ", "-");
    document.title = `Biblia-em-Profundidade-${safe(passage)}-${safe(title)}${id ? `-ID-${safe(id)}` : ""}`;
    const restore = () => { document.title = oldTitle; window.removeEventListener("afterprint", restore); };
    window.addEventListener("afterprint", restore);
    window.print();
  }

  return (
    <section className="infographic-illustrated-wrap" aria-label="Infográfico ilustrado para PDF">
      <div className="infographic-illustrated-toolbar">
        <div><strong>Infográfico ilustrado</strong><span>Prancha única horizontal · conteúdo dimensionado para cada quadro</span></div>
        <button type="button" onClick={exportPdf}>Exportar / salvar em PDF</button>
      </div>
      <article ref={pageRef} className="infographic-illustrated">
        <div className="illustrated-reference-top">
          <section className="illustrated-ref-panel illustrated-where">
            <h3>ONDE ESTAMOS?</h3><Icon name="bible" className="illustrated-ref-icon"/>
            <p>{whereText}</p>
          </section>
          <header className="illustrated-ref-hero">
            {hero ? <img src={hero.url} alt={hero.title || "Ilustração principal do estudo"}/> : (
              <svg className="illustrated-hero-fallback" viewBox="0 0 600 300" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
                <rect width="600" height="300" fill="#cfe4ea"/><circle cx="480" cy="62" r="34" fill="#f4cf7a" opacity=".9"/>
                <path d="M0 210 Q140 120 300 190 T600 170 V300 H0 Z" fill="#9db98f" opacity=".85"/>
                <path d="M0 250 Q180 180 360 235 T600 225 V300 H0 Z" fill="#6f9464" opacity=".9"/>
                <path d="M250 300 Q300 240 285 205 Q340 245 390 300 Z" fill="#7fb3c8" opacity=".85"/>
              </svg>)}
            <div className="illustrated-ref-title"><span>BÍBLIA EM PROFUNDIDADE · {str(study?.passage_label)}</span><h2>{fit(first(study?.title, "Estudo bíblico"), 100)}</h2><p>{fit(first(study?.subtitle, "Leitura bíblica contextualizada"), 120)}</p></div>
          </header>
          <section className="illustrated-ref-panel illustrated-purpose">
            <h3>PROPÓSITO DO CAPÍTULO</h3><Icon name="target" className="illustrated-ref-icon"/>
            <p>{purposeText}</p>
          </section>
        </div>

        <div className="illustrated-reference-middle">
          <section className="illustrated-ref-panel illustrated-data">
            <h3>DADOS IMPORTANTES</h3>
            <div className="illustrated-data-list">
              <div><Icon name="quill"/><p><b>Autor e destinatários</b>{authorText}</p></div>
              <div><Icon name="calendar"/><p><b>Período</b>{periodText}</p></div>
              <div><Icon name="pin"/><p><b>Contexto</b>{contextText}</p></div>
              <div><Icon name="crown"/><p><b>Tema principal</b>{topicText}</p></div>
              <div><Icon name="bible"/><p><b>Versículo-chave · {keyVerseReference}</b>{keyVerseText || "Texto do versículo não incluído neste estudo."}</p></div>
            </div>
          </section>
          <section className="illustrated-ref-panel illustrated-summary">
            <h3>RESUMO DO CAPÍTULO</h3>
            <p><FitText value={first(infographic.summary, study?.summary, context.original_meaning, study?.visual_purpose)} limit={560} /></p>
            {originalMeaning && <p><b>Sentido original:</b> {originalMeaning}</p>}
          </section>
          <section className="illustrated-ref-panel illustrated-people">
            <h3>PERSONAGENS E GRUPOS</h3><Icon name="people" className="illustrated-people-icon"/>
            <div>{characters.slice(0, 5).map((item: any, i: number) => <p key={i}><b>{fit(first(item.name, `Participante ${i + 1}`), 40)}</b> — {fit(first(item.role, item.notes), 95)}</p>)}
              {!characters.length && <p>{fit(first(context.speaker_and_audience, "Personagens não listados neste estudo."), 145)}</p>}</div>
          </section>
        </div>

        <section className="illustrated-ref-steps">
          <h3>OS MOMENTOS PRINCIPAIS · PASSO A PASSO</h3>
          <div className="illustrated-ref-step-grid" style={{ gridTemplateColumns: `repeat(${Math.max(1, steps.length)}, minmax(0, 1fr))` }}>
            {steps.map((item: any, i: number) => <article key={i}><b className="illustrated-ref-step-label">{fit(first(item.period, item.day, `ETAPA ${i + 1}`), 28)}</b><span>{fit(first(item.reference, item.references?.[0], str(study?.passage_label)), 38)}</span><h4>{fit(first(item.title, item.topic, `Momento ${i + 1}`), 52)}</h4><p><FitText value={first(item.description, item.explanation, item.content)} limit={145} /></p></article>)}
            {!steps.length && <p>O estudo não apresenta uma sequência narrativa dividida em etapas.</p>}
          </div>
        </section>

        <div className="illustrated-reference-bottom">
          <section className="illustrated-ref-panel illustrated-bottom-topics"><h3>TEMAS PRINCIPAIS</h3><Icon name="scroll" className="illustrated-bottom-icon"/>
            {topicItems.map((item, i) => <p key={i}><b>{item.title}</b>{item.body ? ` — ${item.body}` : ""}</p>)}
          </section>
          <section className="illustrated-ref-panel illustrated-bottom-lessons"><h3>LIÇÕES QUE APRENDEMOS</h3><Icon name="leaf" className="illustrated-bottom-icon"/>
            {lessonItems.map((item, i) => <p key={i}>• {item}</p>)}
            {!lessonItems.length && <p>{fit(context.contemporary_application, 180) || "Lições não registradas neste estudo."}</p>}
          </section>
          <section className="illustrated-ref-panel illustrated-bottom-verses"><h3>VERSÍCULOS-CHAVE</h3><Icon name="bible" className="illustrated-bottom-icon"/>
            {verseItems.map((item, i) => <p key={i}><b>{item.reference}</b>{item.body ? ` — ${item.body}` : ""}</p>)}
            {!verseItems.length && <p>{str(study?.passage_label)}</p>}
          </section>
          <section className="illustrated-ref-panel illustrated-bottom-reflect"><h3>PARA REFLETIR</h3><Icon name="lamp" className="illustrated-bottom-icon"/>
            {observationItems.map((item: any, i: number) => <p key={i}><b>{item.title}</b> — {item.body}</p>)}
            {!observationItems.length && reflectionItems.map((item, i) => <p key={i}>{item}</p>)}
            {!observationItems.length && !reflectionItems.length && <p>Observe o contexto, os participantes e a progressão do argumento bíblico.</p>}
          </section>
        </div>
        <footer className="illustrated-ref-footer"><span>{str(study?.passage_label)} · Estudo contextualizado</span><span>{fit(first(infographic.limits, context.interpretive_limits), 150) || "Confira as interpretações no texto completo do estudo."}</span><b>BÍBLIA EM PROFUNDIDADE</b></footer>
      </article>
    </section>
  );
}
