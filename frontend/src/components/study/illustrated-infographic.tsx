"use client";

import { useRef } from "react";
import type { CSSProperties } from "react";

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
function panelArt(position: string): CSSProperties {
  return {
    backgroundImage: 'linear-gradient(rgba(255,253,247,.78),rgba(255,253,247,.88)), url("/illustrations/infographic-backgrounds.webp")',
    backgroundSize: "100% 100%, 300% 200%",
    backgroundPosition: `center, ${position}`,
    backgroundRepeat: "no-repeat",
  };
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
  const mainTopicText = first(
    arr(mainTopic?.interpretations).map((item: any) => first(item.explanation, item.position)).filter(Boolean).join(" "),
    mainTopic?.description,
    study?.visual_purpose,
    context.original_meaning
  );
  const authorText = first(study?.author, study?.author_name, context.author, context.speaker_and_audience, "A autoria ou os destinatários não estão identificados com segurança nesta passagem.");
  const periodText = first(
    study?.period,
    study?.historical_period,
    history.map((item: any) => first(item.period, item.date_label)).filter(Boolean).slice(0, 2).join(" · "),
    context.historical_cultural_context,
    "O período histórico deve ser entendido conforme as evidências e os limites apresentados no estudo."
  );
  const contextText = first(context.historical_cultural_context, context.geographical_context, context.book_context, context.literary_context);
  const keyVerse = Array.isArray(study?.key_verses) ? study.key_verses[0] : study?.key_verse;
  const keyVerseReference = first(
    typeof keyVerse === "string" ? keyVerse : "",
    keyVerse?.reference,
    keyVerse?.verse,
    study?.key_verse_reference,
    structure[0]?.reference,
    study?.passage_label
  );
  const keyVerseText = first(
    keyVerse?.text,
    keyVerse?.content,
    keyVerse?.excerpt,
    study?.key_verse_text,
    study?.verse_key_text
  );
  const pageRef = useRef<HTMLElement | null>(null);

  function exportPdf() {
    const page = pageRef.current;
    if (!page) return;
    const oldTitle = document.title;
    const passage = str(study?.passage_label) || "Estudo";
    const title = first(study?.title, "Infografico");
    const id = first(study?.id, study?.study_id);
    const safe = (value: string) => value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-zA-Z0-9._ -]/g, "").replace(/\s+/g, " ").trim().replaceAll(" ", "-");
    const fileName = `Biblia-em-Profundidade-${safe(passage)}-${safe(title)}${id ? `-ID-${safe(id)}` : ""}`;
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
        <div><strong>Infográfico ilustrado</strong><span>Modelo editorial · uma folha horizontal · ilustrações fixas</span></div>
        <button type="button" onClick={exportPdf}>Exportar / salvar em PDF</button>
      </div>
      <article ref={pageRef} className="infographic-illustrated">
        <div className="illustrated-masthead">
          <section className="illustrated-card illustrated-field illustrated-where" style={panelArt("0% 0%")}>
            <small>ONDE ESTAMOS?</small>
            <h3>Contexto da passagem</h3>
            <p>{first(context.literary_context, context.book_context, study?.summary)}</p>
          </section>
          <header className="illustrated-hero">
            {hero && <img src={hero.url} alt={hero.title || "Ilustração principal do estudo"} />}
            <div className="illustrated-hero-shade" />
            <div className="illustrated-hero-title">
              <span>BÍBLIA EM PROFUNDIDADE · {str(study?.passage_label)}</span>
              <h2>{first(study?.title, "Estudo bíblico")}</h2>
              <p>{first(study?.subtitle, "Leitura bíblica contextualizada")}</p>
              <b>{str(study?.passage_label)}</b>
            </div>
          </header>
          <section className="illustrated-card illustrated-field illustrated-theme" style={panelArt("50% 100%")}>
            <small>TEMA PRINCIPAL</small>
            <h3>{first(mainTopic?.topic, "Ideia central")}</h3>
            <p>{mainTopicText}</p>
            {context.original_meaning && <p><b>Sentido original:</b> {str(context.original_meaning)}</p>}
          </section>
        </div>

        <div className="illustrated-fields-row">
          <section className="illustrated-card illustrated-field" style={panelArt("50% 0%")}>
            <small>AUTOR E DESTINATÁRIOS</small><h3>Quem escreveu e para quem?</h3><p>{authorText}</p>
          </section>
          <section className="illustrated-card illustrated-field" style={panelArt("100% 0%")}>
            <small>PERÍODO</small><h3>Quando?</h3><p>{periodText}</p>
          </section>
          <section className="illustrated-card illustrated-field" style={panelArt("0% 100%")}>
            <small>CONTEXTO</small><h3>Cenário histórico e cultural</h3><p>{contextText}</p>
          </section>
          <section className="illustrated-card illustrated-field" style={panelArt("100% 100%")}>
            <small>VERSÍCULO-CHAVE</small><h3>{keyVerseReference}</h3><p>{keyVerseText || "Referência em destaque para orientar a leitura desta passagem."}</p>
          </section>
        </div>

        <div className="illustrated-summary-row">
          <section className="illustrated-summary">
            <h3>RESUMO DO CAPÍTULO</h3>
            <p>{first(study?.summary, study?.visual_purpose)}</p>
          </section>
          <section className="illustrated-card illustrated-violet illustrated-characters">
            <small>PERSONAGENS E GRUPOS</small><h3>Quem participa?</h3>
            {characters.slice(0, 5).map((item: any, i: number) => (
              <p key={i}><b>{first(item.name, `Participante ${i + 1}`)}</b> — {first(item.role, item.notes)}</p>
            ))}
            {!characters.length && <p>{first(context.speaker_and_audience, "Os participantes são identificados na leitura do texto.")}</p>}
          </section>
        </div>

        <section className="illustrated-sequence">
          <header><span>ACOMPANHE O TEXTO</span><h3>PASSO A PASSO · SEQUÊNCIA DA PASSAGEM</h3></header>
          <div className="illustrated-scene-grid" style={{ gridTemplateColumns: `repeat(${Math.max(1, steps.length)}, minmax(0, 1fr))` }}>
            {steps.map((item: any, i: number) => (
              <article className="illustrated-scene illustrated-step" key={i}>
                <div className="illustrated-step-number">{i + 1}</div>
                <small className="illustrated-reference">{first(item.reference, item.references?.[0], str(study?.passage_label))}</small>
                <h4>{first(item.title, item.topic, `Etapa ${i + 1}`)}</h4>
                <p>{first(item.description, item.explanation, item.content)}</p>
              </article>
            ))}
            {!steps.length && <p className="illustrated-empty-step">A sequência detalhada não foi dividida em etapas específicas neste estudo.</p>}
          </div>
        </section>

        <div className="illustrated-lower-grid">
          <section className="illustrated-card illustrated-yellow">
            <small>TEMAS E INTERPRETAÇÕES</small><h3>O que merece atenção</h3>
            {topics.slice(0, 4).map((item: any, i: number) => (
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
            {crossRefs.slice(0, 5).map((item: any, i: number) => <p key={i}><b>{str(item.reference)}</b> — {str(item.relationship)}</p>)}
            {history.slice(0, 2).map((item: any, i: number) => <p key={`h${i}`}><b>{str(item.title)}</b> — {str(item.content)}</p>)}
          </section>
          <section className="illustrated-card illustrated-pink">
            <small>LIÇÕES E REFLEXÃO</small><h3>O que levamos do texto?</h3>
            {reflections.slice(0, 5).map((item: any, i: number) => <p key={i}>✓ {str(item)}</p>)}
            {traditions.slice(0, 2).map((item: any, i: number) => <p key={`t${i}`}><b>Tradição:</b> {str(item.tradition_or_claim)} — {str(item.assessment)}</p>)}
          </section>
        </div>

        <footer className="illustrated-footer">
          <span>{str(study?.passage_label)} · Estudo contextualizado</span>
          <span>{first(context.interpretive_limits, "As interpretações devem respeitar o contexto literário e histórico.")}</span>
          <b>BÍBLIA EM PROFUNDIDADE</b>
        </footer>
      </article>
    </section>
  );
}
