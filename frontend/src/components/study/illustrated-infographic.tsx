"use client";

import { useRef } from "react";

type Props = { study: any; sceneImages: Record<number, { url: string; title: string }> };

function str(value: unknown): string {
  if (typeof value === "string") return value.trim();
  if (typeof value === "number") return String(value);
  return "";
}
function arr(value: unknown): any[] {
  return Array.isArray(value) ? value : [];
}
function first(...values: unknown[]): string {
  for (const value of values) {
    const found = str(value);
    if (found) return found;
  }
  return "";
}
function Icon({ name, className = "" }: { name: string; className?: string }) {
  if (["bible", "quill", "calendar", "pin", "scroll", "lamp"].includes(name)) {
    return <span className={`illustrated-watercolor-icon watercolor-${name} ${className}`} aria-hidden="true" />;
  }
  return <svg className={className} viewBox="0 0 100 100" aria-hidden="true"><use href={`/illustrations/infographic-icons.svg#${name}`} /></svg>;
}

export function IllustratedInfographic({ study, sceneImages }: Props) {
  const context = study?.interpretive_context ?? {};
  const structure = arr(study?.structure);
  const scenes = arr(study?.visual_scenes);
  const steps = (scenes.length ? scenes : structure).slice(0, 7);
  const topics = arr(study?.theological_topics);
  const characters = arr(study?.characters);
  const observations = arr(study?.text_observations);
  const history = arr(study?.historical_context);
  const crossRefs = arr(study?.cross_references);
  const reflections = arr(study?.pastoral_reflections);
  const traditions = arr(study?.traditions_and_evidence);
  const hero = sceneImages[0] ?? Object.entries(sceneImages).sort(([a], [b]) => Number(a) - Number(b))[0]?.[1];
  const mainTopic = topics[0];
  const authorText = first(study?.author, study?.author_name, context.author, context.speaker_and_audience, "A autoria ou os destinatários não estão identificados com segurança.");
  const periodText = first(study?.period, study?.historical_period, history.map((item: any) => first(item.period, item.date_label)).filter(Boolean).slice(0, 2).join(" · "), "Datação aproximada ou discutida conforme as fontes.");
  const contextText = first(context.historical_cultural_context, context.geographical_context, context.book_context, context.literary_context, study?.summary);
  const topicText = first(mainTopic?.topic, study?.visual_purpose, context.original_meaning, "Tema central da passagem");
  const keyVerse = Array.isArray(study?.key_verses) ? study.key_verses[0] : study?.key_verse;
  const keyVerseReference = first(typeof keyVerse === "string" ? keyVerse : "", keyVerse?.reference, keyVerse?.verse, study?.key_verse_reference, structure[0]?.reference, study?.passage_label);
  const keyVerseText = first(keyVerse?.text, keyVerse?.content, keyVerse?.excerpt, study?.key_verse_text, study?.verse_key_text);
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
        <div><strong>Infográfico ilustrado</strong><span>Modelo inspirado na prancha de referência · página única horizontal</span></div>
        <button type="button" onClick={exportPdf}>Exportar / salvar em PDF</button>
      </div>
      <article ref={pageRef} className="infographic-illustrated">
        <div className="illustrated-reference-top">
          <section className="illustrated-ref-panel illustrated-where">
            <h3>ONDE ESTAMOS?</h3><Icon name="bible" className="illustrated-ref-icon"/>
            <p>{first(context.literary_context, context.book_context, study?.summary)}</p>
          </section>
          <header className="illustrated-ref-hero">
            {hero && <img src={hero.url} alt={hero.title || "Ilustração principal do estudo"}/>}
            <div className="illustrated-ref-title"><span>BÍBLIA EM PROFUNDIDADE · {str(study?.passage_label)}</span><h2>{first(study?.title, "Estudo bíblico")}</h2><p>{first(study?.subtitle, "Leitura bíblica contextualizada")}</p></div>
          </header>
          <section className="illustrated-ref-panel illustrated-purpose">
            <h3>PROPÓSITO DO CAPÍTULO</h3><Icon name="target" className="illustrated-ref-icon"/>
            <p>{first(study?.visual_purpose, context.original_meaning, mainTopic?.description, study?.summary)}</p>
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
              <div><Icon name="bible"/><p><b>Versículo-chave · {keyVerseReference}</b>{keyVerseText || "Referência em destaque para orientar a leitura."}</p></div>
            </div>
          </section>
          <section className="illustrated-ref-panel illustrated-summary">
            <h3>RESUMO DO CAPÍTULO</h3>
            <p>{first(study?.summary, context.original_meaning, study?.visual_purpose)}</p>
            {context.original_meaning && <p><b>Sentido original:</b> {str(context.original_meaning)}</p>}
          </section>
          <section className="illustrated-ref-panel illustrated-people">
            <h3>PERSONAGENS E GRUPOS</h3><Icon name="people" className="illustrated-people-icon"/>
            <div>{characters.slice(0, 5).map((item: any, i: number) => <p key={i}><b>{first(item.name, `Participante ${i + 1}`)}</b> — {first(item.role, item.notes)}</p>)}
              {!characters.length && <p>{first(context.speaker_and_audience, "Os participantes são identificados na leitura do texto.")}</p>}</div>
          </section>
        </div>

        <section className="illustrated-ref-steps">
          <h3>PASSO A PASSO · OS MOMENTOS PRINCIPAIS</h3>
          <div className="illustrated-ref-step-grid" style={{ gridTemplateColumns: `repeat(${Math.max(1, steps.length)}, minmax(0, 1fr))` }}>
            {steps.map((item: any, i: number) => <article key={i}><b className="illustrated-ref-step-label">{first(item.day, item.period, `ETAPA ${i + 1}`)}</b><span>{first(item.reference, item.references?.[0], str(study?.passage_label))}</span><h4>{first(item.title, item.topic, `Momento ${i + 1}`)}</h4><p>{first(item.description, item.explanation, item.content)}</p></article>)}
            {!steps.length && <p>O estudo não apresenta uma sequência narrativa dividida em etapas.</p>}
          </div>
        </section>

        <div className="illustrated-reference-bottom">
          <section className="illustrated-ref-panel illustrated-bottom-topics"><h3>TEMAS PRINCIPAIS</h3><Icon name="scroll" className="illustrated-bottom-icon"/>
            {topics.slice(0, 4).map((item: any, i: number) => <p key={i}><b>{str(item.topic)}</b> — {first(arr(item.interpretations).map((x: any) => first(x.explanation, x.position)).join(" "), item.description)}</p>)}
          </section>
          <section className="illustrated-ref-panel illustrated-bottom-lessons"><h3>LIÇÕES QUE APRENDEMOS</h3><Icon name="leaf" className="illustrated-bottom-icon"/>
            {reflections.slice(0, 5).map((item: any, i: number) => <p key={i}>• {str(item)}</p>)}
            {traditions.slice(0, 1).map((item: any, i: number) => <p key={i}><b>Tradição:</b> {str(item.tradition_or_claim)} — {str(item.assessment)}</p>)}
          </section>
          <section className="illustrated-ref-panel illustrated-bottom-verses"><h3>VERSÍCULOS-CHAVE</h3><Icon name="bible" className="illustrated-bottom-icon"/>
            {crossRefs.slice(0, 4).map((item: any, i: number) => <p key={i}><b>{str(item.reference)}</b> — {str(item.relationship)}</p>)}
            {observations.slice(0, 2).map((item: any, i: number) => <p key={`o${i}`}><b>{str(item.title)}</b> — {str(item.content)}</p>)}
          </section>
          <section className="illustrated-ref-panel illustrated-bottom-reflect"><h3>PARA REFLETIR</h3><Icon name="target" className="illustrated-bottom-icon"/>
            {reflections.slice(0, 3).map((item: any, i: number) => <p key={i}>{str(item)}</p>)}
            {!reflections.length && observations.slice(0, 3).map((item: any, i: number) => <p key={i}>{str(item.content)}</p>)}
          </section>
        </div>
        <footer className="illustrated-ref-footer"><span>{str(study?.passage_label)} · Estudo contextualizado</span><span>{first(context.interpretive_limits, "As interpretações respeitam o contexto literário e histórico.")}</span><b>BÍBLIA EM PROFUNDIDADE</b></footer>
      </article>
    </section>
  );
}
