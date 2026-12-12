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

export function IllustratedInfographic({ study, sceneImages }: Props) {
  const context = study?.interpretive_context ?? {};
  const structure = arr(study?.structure);
  const scenes = arr(study?.visual_scenes);
  const topics = arr(study?.theological_topics);
  const characters = arr(study?.characters);
  const observations = arr(study?.text_observations);
  const history = arr(study?.historical_context);
  const crossRefs = arr(study?.cross_references);
  const reflections = arr(study?.pastoral_reflections);
  const traditions = arr(study?.traditions_and_evidence);
  const images = Object.entries(sceneImages).sort(([a], [b]) => Number(a) - Number(b));
  const hero = images[0]?.[1];
  const pageRef = useRef<HTMLElement | null>(null);

  function exportPdf() {
    const page = pageRef.current;
    if (!page) return;
    const oldTitle = document.title;
    const passage = str(study?.passage_label) || "Estudo";
    const title = first(study?.title, "Infografico");
    const id = first(study?.id, study?.study_id);
    const fileName = ("Biblia em Profundidade - " + passage + " - " + title + (id ? " - ID-" + id : "")).replaceAll("/", "-");
    const scale = Math.min(1540 / page.offsetWidth, 1070 / page.scrollHeight, 1);
    page.style.setProperty("--pdf-scale", String(Math.max(scale, 0.05)));
    document.title = fileName;
    const restore = () => {
      document.title = oldTitle;
      page.style.removeProperty("--pdf-scale");
      window.removeEventListener("afterprint", restore);
    };
    window.addEventListener("afterprint", restore);
    window.print();
  }

  return (
    <section className="infographic-illustrated-wrap" aria-label="Infográfico ilustrado para PDF">
      <div className="infographic-illustrated-toolbar">
        <div><strong>Infográfico ilustrado</strong><span>Modelo editorial · uma folha horizontal</span></div>
        <button type="button" onClick={exportPdf}>Exportar / salvar em PDF</button>
      </div>
      <article ref={pageRef} className="infographic-illustrated">
        <div className="illustrated-masthead">
          <section className="illustrated-card illustrated-blue">
            <small>ONDE ESTAMOS?</small>
            <h3>Contexto da passagem</h3>
            <p>{first(context.literary_context, context.book_context, study?.summary)}</p>
            {context.speaker_and_audience && <p><b>Autor e público:</b> {str(context.speaker_and_audience)}</p>}
            {context.historical_cultural_context && <p><b>Cenário:</b> {str(context.historical_cultural_context)}</p>}
          </section>
          <header className="illustrated-hero">
            {hero && <img src={hero.url} alt={hero.title || "Ilustração principal"} />}
            <div className="illustrated-hero-shade" />
            <div className="illustrated-hero-title">
              <span>BÍBLIA EM PROFUNDIDADE · {str(study?.passage_label)}</span>
              <h2>{first(study?.title, "Estudo bíblico")}</h2>
              <p>{first(study?.subtitle, "Leitura bíblica contextualizada")}</p>
              <b>{str(study?.passage_label)}</b>
            </div>
          </header>
          <section className="illustrated-card illustrated-green">
            <small>PROPÓSITO DO CAPÍTULO</small>
            <h3>Ideia central</h3>
            <p>{first(study?.visual_purpose, context.original_meaning, study?.summary)}</p>
            {context.original_meaning && <p><b>Sentido original:</b> {str(context.original_meaning)}</p>}
            {context.theological_context && <p><b>Ênfase teológica:</b> {str(context.theological_context)}</p>}
          </section>
        </div>

        <div className="illustrated-summary-row">
          <section className="illustrated-summary">
            <h3>RESUMO DO CAPÍTULO</h3>
            <p>{first(study?.summary, study?.visual_purpose)}</p>
          </section>
          <section className="illustrated-card illustrated-violet illustrated-characters">
            <small>PERSONAGENS E GRUPOS</small>
            <h3>Quem participa?</h3>
            {characters.slice(0, 5).map((item: any, i: number) => (
              <p key={i}><b>{first(item.name, `Participante ${i + 1}`)}</b> — {first(item.role, item.notes)}</p>
            ))}
            {!characters.length && <p>{first(context.speaker_and_audience, "Os participantes são identificados na leitura do texto.")}</p>}
          </section>
        </div>

        <section className="illustrated-sequence">
          <header><span>ACOMPANHE O TEXTO</span><h3>OS MOMENTOS PRINCIPAIS</h3></header>
          <div className="illustrated-scene-grid">
            {scenes.slice(0, 7).map((item: any, i: number) => {
              const image = images[i]?.[1];
              return <article className="illustrated-scene" key={i}>
                <div className="illustrated-scene-art">
                  {image ? <img src={image.url} alt={image.title || str(item.title)} /> : <div className="illustrated-scene-placeholder"><span>{i + 1}</span><small>Ilustração aguardando aprovação</small></div>}
                </div>
                <small className="illustrated-reference">{first(item.reference, str(study?.passage_label))}</small>
                <h4>{first(item.title, `Momento ${i + 1}`)}</h4>
                <p>{first(item.description)}</p>
              </article>;
            })}
            {!scenes.length && structure.slice(0, 7).map((item: any, i: number) => (
              <article className="illustrated-scene illustrated-text-scene" key={i}>
                <div className="illustrated-scene-art"><div className="illustrated-scene-placeholder"><span>{i + 1}</span></div></div>
                <small className="illustrated-reference">{str(item.reference)}</small>
                <h4>{str(item.title)}</h4><p>{str(item.explanation)}</p>
              </article>
            ))}
          </div>
        </section>

        <div className="illustrated-lower-grid">
          <section className="illustrated-card illustrated-yellow">
            <small>TEMAS PRINCIPAIS</small><h3>O que merece atenção</h3>
            {topics.slice(0, 5).map((item: any, i: number) => (
              <div className="illustrated-topic" key={i}><b>{str(item.topic)}</b>
                {arr(item.interpretations).slice(0, 2).map((interpretation: any, j: number) => <p key={j}>{first(interpretation.position)}{interpretation.explanation ? ` — ${str(interpretation.explanation)}` : ""}</p>)}
              </div>
            ))}
          </section>
          <section className="illustrated-card illustrated-green">
            <small>OBSERVAÇÕES DO TEXTO</small><h3>Detalhes importantes</h3>
            {observations.slice(0, 5).map((item: any, i: number) => <p key={i}><b>{str(item.title)}</b> — {str(item.content)} {arr(item.references).length ? <i>({arr(item.references).join(", ")})</i> : null}</p>)}
            {!observations.length && structure.slice(0, 4).map((item: any, i: number) => <p key={i}><b>{str(item.title)}</b> — {str(item.explanation)}</p>)}
          </section>
          <section className="illustrated-card illustrated-blue">
            <small>VERSÍCULOS E CONEXÕES</small><h3>A Bíblia interpreta a Bíblia</h3>
            {crossRefs.slice(0, 6).map((item: any, i: number) => <p key={i}><b>{str(item.reference)}</b> — {str(item.relationship)}</p>)}
            {history.slice(0, 2).map((item: any, i: number) => <p key={`h${i}`}><b>{str(item.title)}</b> — {str(item.content)}</p>)}
          </section>
          <section className="illustrated-card illustrated-pink">
            <small>LIÇÕES E REFLEXÃO</small><h3>O que levamos do texto?</h3>
            {reflections.slice(0, 6).map((item: any, i: number) => <p key={i}>✓ {str(item)}</p>)}
            {traditions.slice(0, 2).map((item: any, i: number) => <p key={`t${i}`}><b>Tradição:</b> {str(item.tradition_or_claim)} — {str(item.assessment)}</p>)}
          </section>
        </div>

        {structure.length > 0 && <section className="illustrated-structure-strip">
          <b>ESTRUTURA LITERÁRIA:</b>
          {structure.slice(0, 5).map((item: any, i: number) => <span key={i}>{str(item.title)} <small>{str(item.reference)}</small></span>)}
        </section>}
        <footer className="illustrated-footer">
          <span>{str(study?.passage_label)} · Estudo contextualizado</span>
          <span>{first(context.interpretive_limits, "As interpretações devem respeitar o contexto literário e histórico.")}</span>
          <b>BÍBLIA EM PROFUNDIDADE</b>
        </footer>
      </article>
    </section>
  );
}
