"use client";

import { useRef, useState } from "react";

// Infográfico ilustrado em prancha única (layout pôster aprovado):
// a IA ilustra SEM texto (centro de imagens, aprovação separada);
// todo o texto é texto de verdade sobreposto pelo sistema, derivado
// dos campos já verificados do estudo e cortado para caber nos quadros.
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
function FitText({ value, limit }: { value: unknown; limit: number }) {
  const [open, setOpen] = useState(false);
  const full = plain(value).replace(/\s+/g, " ").trim();
  if (!full) return null;
  const cut = fit(full, limit);
  const truncated = cut.length < full.length;
  return <>{open ? full : cut}{truncated && <> <button type="button" className="illustrated-expand" aria-expanded={open} onClick={() => setOpen(!open)}>{open ? "ver menos" : "ver mais"}</button></>}</>;
}

// Ícones decorativos simples por tema (SVG desenhado, sem texto).
const THEME_ICONS = [
  <path key="cross" d="M20 6h8v12h12v8H28v16h-8V26H8v-8h12z" fill="#b71c1c" />,
  <g key="crown"><path d="M8 34 L24 10 L40 34 L33 34 L24 19 L15 34z" fill="#f9a825" /><circle cx="24" cy="38" r="4" fill="#f9a825" /></g>,
  <path key="drop" d="M24 5c8 10 14 17 14 25a14 14 0 1 1-28 0c0-8 6-15 14-25z" fill="#29b6f6" />,
  <path key="heart" d="M24 42S6 30 6 17a10 10 0 0 1 18-6 10 10 0 0 1 18 6c0 13-18 25-18 25z" fill="#ec407a" />,
  <g key="book"><path d="M6 12c7-3 13-3 18 1 5-4 11-4 18-1v26c-7-3-13-3-18 1-5-4-11-4-18-1z" fill="#5d4037" /><path d="M24 13v26" stroke="#fff" strokeWidth="3" /></g>,
  <path key="leaf" d="M40 8C24 8 10 18 9 34c0 3 1 5 1 5s2 1 5 1C31 40 40 26 40 8z" fill="#43a047" />,
  <path key="sun" d="M24 14a10 10 0 1 1 0 20 10 10 0 0 1 0-20zM24 2v6M24 40v6M2 24h6M40 24h6M8 8l4 4M36 36l4 4M40 8l-4 4M12 36l-4 4" stroke="#fb8c00" strokeWidth="4" fill="#fdd835" />,
  <path key="star" d="M24 4l5.5 13.5L44 19l-10.5 9.5L36.5 43 24 35.5 11.5 43 14.5 28.5 4 19l14.5-1.5z" fill="#7e57c2" />,
];
const STEP_COLORS = ["c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9"];

// Vinheta decorativa quando não há imagem aprovada para a etapa:
// paisagem SVG sem texto, nunca quadro quebrado.
function StepFallback({ index }: { index: number }) {
  const skies = ["#283593", "#ef6c00", "#6a1b9a", "#b71c1c", "#4e342e", "#f9a825", "#00838f", "#1565c0", "#2e7d32"];
  const sky = skies[index % skies.length];
  return (
    <svg className="poster-step-art" viewBox="0 0 200 110" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <rect width="200" height="110" fill={sky} opacity=".28" />
      <circle cx={150 - (index % 3) * 40} cy="30" r="15" fill="#fdd835" opacity=".9" />
      <path d="M0 78 Q55 42 110 68 T200 62 V110 H0 Z" fill="#8fbf7f" opacity=".9" />
      <path d="M0 94 Q70 66 140 86 T200 84 V110 H0 Z" fill="#5d8a52" opacity=".95" />
      <path d="M86 110 Q100 84 94 70 Q112 86 124 110 Z" fill="#7fb3c8" opacity=".9" />
    </svg>
  );
}
function HeroFallback() {
  return (
    <svg className="poster-hero-art" viewBox="0 0 600 340" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <rect width="600" height="340" fill="#cfe4ea" />
      <circle cx="480" cy="70" r="38" fill="#f4cf7a" opacity=".95" />
      <path d="M0 235 Q150 135 320 210 T600 190 V340 H0 Z" fill="#9db98f" opacity=".9" />
      <path d="M0 285 Q190 205 380 265 T600 255 V340 H0 Z" fill="#6f9464" opacity=".95" />
      <path d="M255 340 Q305 270 290 228 Q350 275 400 340 Z" fill="#7fb3c8" opacity=".9" />
      <path d="M60 250 q10-42 26-42 q16 0 24 42zM490 240 q10-42 26-42 q16 0 24 42z" fill="#4e7a45" opacity=".9" />
    </svg>
  );
}

export function IllustratedInfographic({ study, sceneImages }: Props) {
  const context = study?.interpretive_context ?? {};
  const infographic = study?.editorial_infographics?.illustrated ?? {};
  const structure = arr(study?.structure);
  const scenes = arr(study?.visual_scenes);
  const steps = (arr(infographic.steps).length ? arr(infographic.steps) : (scenes.length ? scenes : structure)).slice(0, 9);
  const topics = arr(study?.theological_topics);
  const characters = arr(study?.characters);
  const observations = arr(study?.text_observations);
  const history = arr(study?.historical_context);
  const crossRefs = arr(study?.cross_references);
  const reflections = arr(study?.pastoral_reflections);
  // sceneImages só traz imagens APROVADAS (biblioteca publicada / Central Editorial).
  // Cena central própria do infográfico (índice -1) primeiro; imagem principal só como reserva.
  const hero = sceneImages[-1] ?? sceneImages[0] ?? Object.entries(sceneImages).filter(([a]) => Number(a) >= 0).sort(([a], [b]) => Number(a) - Number(b))[0]?.[1];

  const passageLabel = str(study?.passage_label);
  const ribbon = fit(first(study?.subtitle, study?.title, "Leitura bíblica contextualizada"), 64);
  const authorText = fit(first(infographic.author, study?.author, study?.author_name, context.author, context.speaker_and_audience, "Não informado neste estudo."), 105);
  const periodText = fit(first(infographic.period, study?.period, study?.historical_period, history.map((item: any) => first(item.period, item.date_label)).filter(Boolean).slice(0, 2).join(" · "), "Não informado neste estudo."), 88);
  const contextText = fit(first(infographic.context, context.historical_cultural_context, context.geographical_context, context.book_context, context.literary_context, study?.summary), 115);
  const mainTopic = topics[0];
  const topicText = fit(first(infographic.main_topic, mainTopic?.topic, study?.visual_purpose, context.original_meaning, "Não informado neste estudo."), 88);
  const keyVerse = study?.key_verse ?? arr(study?.key_verses)[0];
  const keyVerseReference = first(infographic.key_verse_reference, typeof keyVerse === "string" ? keyVerse : "", keyVerse?.reference, keyVerse?.verse, study?.key_verse_reference, structure[0]?.reference, passageLabel);
  const keyVerseText = fit(first(infographic.key_verse_text, keyVerse?.text, keyVerse?.content, keyVerse?.excerpt, study?.key_verse_text, study?.verse_key_text), 110);
  const whereText = first(infographic.where, context.literary_context, context.book_context, passageLabel);
  const purposeText = first(infographic.purpose, study?.visual_purpose, context.original_meaning, mainTopic?.description, study?.summary);
  const originalMeaning = fit(first(infographic.original_meaning, context.original_meaning), 260);
  const peopleItems = (arr(infographic.people).length ? arr(infographic.people) : characters).slice(0, 5);

  const topicItems = (arr(infographic.topics).length ? arr(infographic.topics) : topics.slice(0, 5)).slice(0, 5).map((item: any) => ({
    title: fit(first(item.title, item.topic, "Tema"), 34),
    body: fit(first(item.reference, item.body, arr(item.interpretations).map(plain).find(Boolean), item.description), 60),
  }));
  const lessonItems = (arr(infographic.lessons).length ? arr(infographic.lessons) : reflections).slice(0, 4).map((item: any) => fit(item, 145)).filter(Boolean);
  const verseItems = (arr(infographic.verses).length ? arr(infographic.verses) : [
    ...(keyVerseReference ? [{ reference: keyVerseReference, body: keyVerseText }] : []),
    ...crossRefs.slice(0, 3).map((item: any) => ({ reference: item.reference, body: item.relationship })),
  ]).slice(0, 4).map((item: any) => ({ reference: fit(item.reference, 42), body: fit(item.body ?? item.relationship, 105) }));
  const reflectionSource = arr(infographic.reflections).length ? arr(infographic.reflections)
    : [...reflections, ...observations].map((item: any) => first(item?.question, item?.reflection, item?.application)).filter(Boolean);
  const reflectionItems = reflectionSource.slice(0, 3).map((item: any) => fit(item, 130)).filter(Boolean);
  const bannerVerse = verseItems[0];

  const pageRef = useRef<HTMLElement | null>(null);
  function exportPdf() {
    const page = pageRef.current;
    if (!page) return;
    const oldTitle = document.title;
    const passage = passageLabel || "Estudo";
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
        <div><strong>Infográfico ilustrado</strong><span>Prancha única · ilustrações sem texto, texto sobreposto do estudo</span></div>
        <button type="button" onClick={exportPdf}>Exportar / salvar em PDF</button>
      </div>
      <article ref={pageRef} className="poster-infographic">
        <div className="poster-top">
          <div className="poster-col">
            <section className="poster-box poster-blue">
              <h3>📖 Onde estamos?</h3>
              <ul><li><FitText value={whereText} limit={300} /></li></ul>
            </section>
            <section className="poster-box poster-yellow">
              <h3>📌 Dados importantes</h3>
              <ul>
                <li><b>Autor e destinatários:</b> {authorText}</li>
                <li><b>Período:</b> {periodText}</li>
                <li><b>Contexto:</b> {contextText}</li>
                <li><b>Tema principal:</b> {topicText}</li>
                <li><b>Versículo-chave{keyVerseReference ? ` (${keyVerseReference})` : ""}:</b> {keyVerseText || "Texto do versículo não incluído neste estudo."}</li>
              </ul>
            </section>
          </div>

          <header className="poster-center">
            {hero ? <img src={hero.url} alt={hero.title || "Ilustração principal do estudo, sem texto"} /> : <HeroFallback />}
            <div className="poster-veil" aria-hidden="true" />
            <div className="poster-title">
              <div className="poster-crown" aria-hidden="true">♛</div>
              <h2>{fit(first(passageLabel, study?.title, "Estudo bíblico"), 42)}</h2>
              <div className="poster-ribbon">{ribbon}</div>
              {keyVerseText && <p className="poster-verse">“{keyVerseText}”{keyVerseReference && <><br />({keyVerseReference})</>}</p>}
            </div>
          </header>

          <div className="poster-col">
            <section className="poster-box poster-green">
              <h3>🎯 Propósito</h3>
              <ul className="poster-check"><li><FitText value={purposeText} limit={340} /></li></ul>
            </section>
            <section className="poster-box poster-purple">
              <h3>👥 Personagens</h3>
              <ul>
                {peopleItems.map((item: any, i: number) => (
                  <li key={i}><b>{fit(first(item.name, `Participante ${i + 1}`), 40)}</b> — {fit(first(item.role, item.notes), 95)}</li>
                ))}
                {!peopleItems.length && <li>{fit(first(context.speaker_and_audience, "Personagens não listados neste estudo."), 145)}</li>}
              </ul>
            </section>
          </div>
        </div>

        <section className="poster-box poster-pink poster-summary">
          <h3>Resumo da passagem</h3>
          <p><FitText value={first(infographic.summary, study?.summary, context.original_meaning, study?.visual_purpose)} limit={560} /></p>
          {originalMeaning && <p><b>Sentido original:</b> {originalMeaning}</p>}
        </section>

        <div className="poster-band">✦ A jornada em {steps.length || "—"} etapa{steps.length === 1 ? "" : "s"} ✦</div>
        <div className="poster-steps" style={{ gridTemplateColumns: `repeat(${Math.max(1, steps.length)}, minmax(0, 1fr))` }}>
          {steps.map((item: any, i: number) => {
            const image = sceneImages[i];
            return (
              <article key={i} className={`poster-step ${STEP_COLORS[i % STEP_COLORS.length]}`}>
                <div className="poster-step-head">
                  {fit(first(item.period, item.day, `${i + 1}ª ETAPA`), 24)}
                  <span>{fit(first(item.reference, item.references?.[0], passageLabel), 30)}</span>
                </div>
                {image ? <img className="poster-step-art" src={image.url} alt={image.title || `Ilustração da etapa ${i + 1}, sem texto`} /> : <StepFallback index={i} />}
                <div className="poster-step-body">
                  <b>{fit(first(item.title, item.topic, `Momento ${i + 1}`), 52)}.</b>{" "}
                  <FitText value={first(item.description, item.explanation, item.content)} limit={145} />
                </div>
                <div className="poster-step-foot">{fit(first(item.footer, item.motto, item.title, item.topic, `Etapa ${i + 1}`), 34)}</div>
              </article>
            );
          })}
          {!steps.length && <p className="poster-empty">O estudo não apresenta uma sequência dividida em etapas.</p>}
        </div>

        <div className="poster-foot">
          <section className="poster-box poster-pink">
            <h3>Temas principais</h3>
            {topicItems.length ? (
              <div className="poster-themes">
                {topicItems.map((item, i) => (
                  <div key={i} className="poster-theme">
                    <svg viewBox="0 0 48 48" aria-hidden="true">{THEME_ICONS[i % THEME_ICONS.length]}</svg>
                    <b>{item.title}</b>{item.body && <span>{item.body}</span>}
                  </div>
                ))}
              </div>
            ) : <ul><li><i>Não informado neste estudo.</i></li></ul>}
          </section>
          <section className="poster-box poster-green">
            <h3>✓ Lições que aprendemos</h3>
            <ul className="poster-check">
              {lessonItems.map((item, i) => <li key={i}>{item}</li>)}
              {!lessonItems.length && <li>{fit(context.contemporary_application, 180) || <i>Não informado neste estudo — o quadro espera o conteúdo, sem texto inventado.</i>}</li>}
            </ul>
          </section>
          <section className="poster-box poster-blue">
            <h3>📖 Versículos-chave</h3>
            <ul>
              {verseItems.map((item, i) => <li key={i}>{item.body ? `“${item.body}” ` : ""}<b>({item.reference})</b></li>)}
              {!verseItems.length && <li>{passageLabel}</li>}
            </ul>
          </section>
          <section className="poster-box poster-purple">
            <h3>💡 Para refletir</h3>
            <ul className="poster-check">
              {reflectionItems.map((item, i) => <li key={i}>{item}</li>)}
              {!reflectionItems.length && <li><i>Não informado neste estudo.</i></li>}
            </ul>
          </section>
        </div>

        {bannerVerse?.body && (
          <div className="poster-banner">🌿 “{bannerVerse.body}”{bannerVerse.reference && <> — {bannerVerse.reference}</>} 🌿</div>
        )}
        <p className="poster-note">
          {passageLabel} · Bíblia em Profundidade — ilustrações em aquarela sem nenhum texto; todo o texto é sobreposto pelo sistema a partir do estudo.
          Ilustrações são representações artísticas, não evidência histórica.
          {fit(first(infographic.limits, context.interpretive_limits), 150) && <> {fit(first(infographic.limits, context.interpretive_limits), 150)}</>}
        </p>
      </article>
    </section>
  );
}
