"use client";

import { useRef } from "react";

type Props = { study: any; sceneImages: Record<number, { url: string; title: string }> };

function text(value: unknown): string {
  if (typeof value === "string") return value.trim();
  if (typeof value === "number") return String(value);
  return "";
}
function list(value: unknown): any[] {
  return Array.isArray(value) ? value : [];
}
function firstText(...values: unknown[]): string {
  for (const value of values) {
    const result = text(value);
    if (result) return result;
  }
  return "";
}

export function IllustratedInfographic({ study, sceneImages }: Props) {
  const context = study?.interpretive_context ?? {};
  const structure = list(study?.structure);
  const topics = list(study?.theological_topics);
  const characters = list(study?.characters);
  const verses = list(study?.key_verses ?? study?.verses_to_highlight);
  const reflections = list(study?.reflection_questions ?? study?.questions_for_reflection);
  const images = Object.entries(sceneImages).sort(([a], [b]) => Number(a) - Number(b));
  const hero = images[0]?.[1];
  const pageRef = useRef<HTMLElement | null>(null);
  function exportPdf() {
    const page = pageRef.current;
    if (!page) return;
    const oldTitle = document.title;
    const passage = text(study?.passage_label) || "Estudo";
    const title = firstText(study?.title, "Infografico");
    const id = firstText(study?.id, study?.study_id);
    const fileName = ("Biblia em Profundidade - " + passage + " - " + title + (id ? " - ID-" + id : "")).replaceAll("/", "-");
    const scale = Math.min(1540 / page.offsetWidth, 1070 / page.scrollHeight, 1);
    page.style.setProperty("--pdf-scale", String(Math.max(scale, 0.05)));
    document.title = fileName;
    const restore = () => { document.title = oldTitle; page.style.removeProperty("--pdf-scale"); window.removeEventListener("afterprint", restore); };
    window.addEventListener("afterprint", restore);
    window.print();
  }

  return (
    <section className="infographic-illustrated-wrap" aria-label="Infográfico ilustrado para PDF">
      <div className="infographic-illustrated-toolbar">
        <div><strong>Infográfico ilustrado</strong><span>Formato paisagem · preparado para impressão e PDF</span></div>
        <button type="button" onClick={exportPdf}>Exportar / salvar em PDF</button>
      </div>
      <article ref={pageRef} className="infographic-illustrated">
        <header className="illustrated-hero">
          {hero && <img src={hero.url} alt={hero.title || "Ilustração principal do estudo"} />}
          <div className="illustrated-hero-shade" />
          <div className="illustrated-hero-title">
            <span>BÍBLIA EM PROFUNDIDADE · {text(study?.passage_label)}</span>
            <h2>{firstText(study?.title, "Estudo bíblico")}</h2>
            {study?.subtitle && <p>{text(study.subtitle)}</p>}
          </div>
        </header>

        <div className="illustrated-top-grid">
          <section className="illustrated-card illustrated-blue">
            <small>ONDE ESTAMOS?</small>
            <h3>Contexto da passagem</h3>
            <p>{firstText(context.literary_context, context.book_context, study?.historical_context, study?.summary)}</p>
            {context.speaker_and_audience && <p><b>Autor, interlocutores e público:</b> {text(context.speaker_and_audience)}</p>}
            {context.historical_cultural_context && <p><b>Cenário histórico e cultural:</b> {text(context.historical_cultural_context)}</p>}
          </section>
          <section className="illustrated-card illustrated-green">
            <small>PROPÓSITO DO CAPÍTULO</small>
            <h3>Ideia central</h3>
            <p>{firstText(study?.central_message, study?.visual_purpose, study?.summary)}</p>
            {context.original_meaning && <p><b>Sentido no contexto original:</b> {text(context.original_meaning)}</p>}
          </section>
          <section className="illustrated-card illustrated-violet">
            <small>PERSONAGENS E GRUPOS</small>
            <h3>Quem participa?</h3>
            {characters.length ? characters.slice(0, 6).map((item: any, i: number) => <p key={i}><b>{firstText(item.name, item.character, item.title, `Personagem ${i + 1}`)}</b> — {firstText(item.description, item.role, item.significance)}</p>) : <p>{firstText(context.speaker_and_audience, "Os participantes e seus papéis são apresentados ao longo da leitura contextual.")}</p>}
          </section>
        </div>

        <section className="illustrated-summary">
          <h3>RESUMO DO CAPÍTULO</h3>
          <p>{firstText(study?.summary, study?.central_message)}</p>
        </section>

        <section className="illustrated-sequence">
          <header><span>LEITURA PASSO A PASSO</span><h3>Como o texto se desenvolve</h3></header>
          <div className="illustrated-sequence-grid">
            {structure.map((item: any, i: number) => {
              const image = images[i + 1]?.[1];
              return <article className="illustrated-step" key={i}>
                {image && <img src={image.url} alt={image.title || text(item.title)} />}
                <small>ETAPA {i + 1}{item.reference ? ` · ${text(item.reference)}` : ""}</small>
                <h4>{firstText(item.title, `Parte ${i + 1}`)}</h4>
                <p>{firstText(item.explanation, item.description, item.summary)}</p>
              </article>;
            })}
            {!structure.length && <p>As divisões literárias desta passagem serão apresentadas conforme o desenvolvimento do texto.</p>}
          </div>
        </section>

        {topics.length > 0 && <section className="illustrated-bottom-grid">
          <div className="illustrated-card illustrated-yellow">
            <small>TEMAS PRINCIPAIS</small><h3>Conceitos que merecem atenção</h3>
            {topics.slice(0, 8).map((item: any, i: number) => <p key={i}><b>{firstText(item.topic, item.title, `Tema ${i + 1}`)}</b>{firstText(item.description, item.explanation) ? ` — ${firstText(item.description, item.explanation)}` : ""}</p>)}
          </div>
          <div className="illustrated-card illustrated-green">
            <small>APROFUNDAMENTO</small><h3>Contexto e interpretação</h3>
            {context.biblical_canonical_context && <p><b>Relações bíblicas:</b> {text(context.biblical_canonical_context)}</p>}
            {context.theological_context && <p><b>Contexto teológico:</b> {text(context.theological_context)}</p>}
            {context.interpretive_limits && <p><b>Limites e questões em aberto:</b> {text(context.interpretive_limits)}</p>}
          </div>
        </section>}

        {(verses.length > 0 || reflections.length > 0) && <section className="illustrated-bottom-grid">
          {verses.length > 0 && <div className="illustrated-card illustrated-blue"><small>VERSÍCULOS-CHAVE</small><h3>Textos para guardar</h3>{verses.slice(0, 6).map((item: any, i: number) => <p key={i}><b>{firstText(item.reference, item.ref, item.verse)}</b> {firstText(item.text, item.content, item.explanation)}</p>)}</div>}
          {reflections.length > 0 && <div className="illustrated-card illustrated-pink"><small>PARA REFLETIR</small><h3>Perguntas para estudo</h3><ol>{reflections.slice(0, 8).map((item: any, i: number) => <li key={i}>{firstText(item.question, item.text, item.prompt, item)}</li>)}</ol></div>}
        </section>}

        <footer className="illustrated-footer">
          <span>{text(study?.passage_label)} · Estudo contextualizado</span>
          <span>BÍBLIA EM PROFUNDIDADE</span>
        </footer>
      </article>
    </section>
  );
}
