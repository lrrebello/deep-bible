"use client";

import { useRef, useState, type ReactNode } from "react";
import { ImageLightbox, type LightboxImage } from "./image-lightbox";
import { fitPosterText } from "@/lib/poster-text";
import { derivePreviousStoryContext } from "@/lib/previous-context";

// Infográfico ilustrado em prancha única (layout pôster aprovado):
// a IA ilustra SEM texto (centro de imagens, aprovação separada);
// todo o texto é texto de verdade sobreposto pelo sistema, derivado
// dos campos já verificados do estudo e resumido para caber nos quadros.
// Quadro sem conteúdo é omitido — nada de caixa vazia nem "não informado".
type Props = { study: any; sceneImages: Record<number, { url: string; title: string }>; hideExportButton?: boolean; canDownload?: boolean; loginHref?: string };

function str(value: unknown): string {
  if (typeof value === "string") return value.trim();
  if (typeof value === "number") return String(value);
  return "";
}
function arr(value: unknown): any[] { return Array.isArray(value) ? value : []; }
// Valores que só declaram ausência não são conteúdo: viram vazio e o quadro some.
function known(value: unknown): string {
  const text = str(value);
  return /^(não informado|nao informado|não incluído|sem informação|não identificado|desconhecido)/i.test(text) ? "" : text;
}
function first(...values: unknown[]): string {
  for (const value of values) { const found = known(value); if (found) return found; }
  return "";
}
// Legenda do leitor diz o sentido da etapa no texto. Descrição de
// composição ("ao fundo", "lado a lado", "sem mostrar...") é briefing
// de imagem: bastidor, nunca legenda.
const BRIEFING_LANGUAGE = /(ao fundo|em primeiro plano|lado a lado|sem mostrar|sem violência|sem texto|sem letras|composição|enquadramento|ilustraç|aquarela|anime|estilo de arte|no rosto|expressão de|olhar (tenso|sereno)|luz (dourada|suave) (sobre|vindo|repousando))/i;
function readerCaption(value: unknown): string {
  const text = plain(value);
  return text && !BRIEFING_LANGUAGE.test(text) ? text : "";
}
function verseSet(reference: unknown): Set<string> {
  const verses = new Set<string>();
  for (const match of str(reference).matchAll(/(\d+)\s*[:,.]\s*(\d+)(?:\s*[-–]\s*(\d+))?/g)) {
    const chapter = Number(match[1]); const start = Number(match[2]);
    const end = Math.min(Number(match[3] ?? match[2]), start + 80);
    for (let verse = start; verse <= end; verse += 1) verses.add(`${chapter}:${verse}`);
  }
  return verses;
}
// A explicação de structure é o sentido da etapa; casa com a cena pela
// referência (maior sobreposição de versículos), não pela posição, porque
// cenas e etapas nem sempre têm a mesma contagem.
function structureMeaning(scene: any, structure: any[]): string {
  const sceneVerses = verseSet(first(scene?.reference, scene?.references?.[0]));
  let best = ""; let bestScore = 0;
  for (const item of structure) {
    const itemVerses = verseSet(first(item?.reference, item?.references?.[0]));
    let score = 0;
    for (const verse of sceneVerses) if (itemVerses.has(verse)) score += 1;
    if (score > bestScore && known(item?.explanation)) { bestScore = score; best = known(item.explanation); }
  }
  return best;
}
function plain(value: unknown): string {
  if (typeof value === "string" || typeof value === "number") return known(value);
  if (value && typeof value === "object") {
    const item = value as Record<string, unknown>;
    return first(item.explanation, item.description, item.content, item.notes, item.role, item.position, item.text, item.summary);
  }
  return "";
}
// Resume para o espaço do quadro só com frases inteiras, sem reticências
// de continuação: campo longo demais entra pela primeira frase completa
// e o quadro cresce (o prompt já pede os campos curtos na origem).
function fit(value: unknown, limit: number): string {
  return fitPosterText(plain(value), limit);
}

// Só a primeira frase (autor/destinatários no pôster não vira parágrafo).
function firstSentence(value: unknown, limit: number): string {
  const text = plain(value).replace(/\s+/g, " ").trim();
  const match = text.match(/^[^.!?…]+[.!?…]+["”)]?/);
  return fit(match ? match[0].trim() : text, limit);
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

// Vinheta decorativa quando não há imagem aprovada para a etapa: cada etapa
// ganha uma cena SVG própria (amanhecer, cidade, mar, deserto, noite, rio,
// mata, montanha, jardim), nunca o mesmo desenho genérico repetido.
function StepFallback({ index }: { index: number }) {
  const scenes = [
    // Amanhecer sobre colinas
    <g key="dawn"><rect width="200" height="110" fill="#f6c177" opacity=".45" /><circle cx="100" cy="62" r="24" fill="#fdd835" /><path d="M0 82 Q55 52 110 74 T200 68 V110 H0 Z" fill="#8fbf7f" /><path d="M0 98 Q70 74 140 90 T200 88 V110 H0 Z" fill="#5d8a52" /></g>,
    // Cidade murada
    <g key="city"><rect width="200" height="110" fill="#cfd8dc" opacity=".6" /><circle cx="168" cy="24" r="13" fill="#fdd835" /><path d="M18 110 V58 h18 V44 h16 v14 h20 V38 h18 v20 h22 V48 h16 v10 h20 v52 Z" fill="#b08968" /><path d="M44 110 V84 a8 10 0 0 1 16 0 v26 ZM118 110 V84 a8 10 0 0 1 16 0 v26 Z" fill="#6d4c41" /><rect y="104" width="200" height="6" fill="#8d6e63" /></g>,
    // Mar com barco
    <g key="sea"><rect width="200" height="110" fill="#b3e5fc" opacity=".7" /><circle cx="34" cy="24" r="13" fill="#fdd835" /><path d="M92 66 L92 26 L122 66 Z" fill="#fff" /><path d="M88 66 L88 36 L66 66 Z" fill="#eceff1" /><path d="M58 70 h76 l-12 16 H72 Z" fill="#6d4c41" /><path d="M0 92 q16-10 33 0 t33 0 t33 0 t33 0 t33 0 t35 0 V110 H0 Z" fill="#29b6f6" /><path d="M0 102 q16-10 33 0 t33 0 t33 0 t33 0 t33 0 t35 0 V110 H0 Z" fill="#0288d1" /></g>,
    // Deserto com tenda
    <g key="desert"><rect width="200" height="110" fill="#ffe0b2" opacity=".65" /><circle cx="160" cy="26" r="15" fill="#fb8c00" /><path d="M0 84 Q60 58 120 78 T200 72 V110 H0 Z" fill="#e8c07d" /><path d="M0 100 Q70 80 140 94 T200 92 V110 H0 Z" fill="#d9a75f" /><path d="M78 92 L104 58 L130 92 Z" fill="#8d6e63" /><path d="M96 92 L104 74 L112 92 Z" fill="#4e342e" /></g>,
    // Noite estrelada
    <g key="night"><rect width="200" height="110" fill="#283593" opacity=".85" /><path d="M158 18 a17 17 0 1 0 12 28 a13 13 0 1 1-12-28z" fill="#fff9c4" /><g fill="#fff">{[[26,20],[58,36],[88,16],[120,30],[44,54],[140,52]].map(([x,y],i)=><circle key={i} cx={x} cy={y} r="2.4" />)}</g><path d="M0 88 Q60 62 120 80 T200 76 V110 H0 Z" fill="#1b2a4a" /></g>,
    // Rio com ponte
    <g key="river"><rect width="200" height="110" fill="#c8e6c9" opacity=".55" /><circle cx="36" cy="24" r="13" fill="#fdd835" /><path d="M0 62 Q50 44 100 58 T200 54 V110 H0 Z" fill="#7fb3c8" /><path d="M14 74 Q100 40 186 74" stroke="#8d6e63" strokeWidth="9" fill="none" /><path d="M44 64 v16M100 56 v18M156 64 v16" stroke="#6d4c41" strokeWidth="6" /><path d="M0 104 q20-8 40 0 t40 0 t40 0 t40 0 t40 0 V110 H0 Z" fill="#4f93ad" /></g>,
    // Mata com árvores
    <g key="forest"><rect width="200" height="110" fill="#dcedc8" opacity=".7" /><circle cx="170" cy="22" r="12" fill="#fdd835" /><path d="M0 96 Q70 78 140 90 T200 88 V110 H0 Z" fill="#689f5a" />{[[34,86,30],[78,92,40],[124,86,34],[166,94,26]].map(([x,y,h],i)=><g key={i}><rect x={x-3} y={y-14} width="6" height="16" fill="#6d4c41" /><path d={`M${x} ${y-h-22} L${x+18} ${y-12} H${x-18} Z`} fill="#2e7d32" /></g>)}</g>,
    // Montanha com caminho
    <g key="mountain"><rect width="200" height="110" fill="#e1f5fe" opacity=".7" /><circle cx="34" cy="24" r="13" fill="#fdd835" /><path d="M-10 110 L78 22 L128 74 L156 40 L212 110 Z" fill="#78909c" /><path d="M78 22 L94 40 L84 46 L74 38 L64 44 Z" fill="#fff" /><path d="M96 110 Q104 88 92 76 Q112 88 122 110 Z" fill="#d7ccc8" /></g>,
    // Jardim com árvore e flores
    <g key="garden"><rect width="200" height="110" fill="#f1f8e9" opacity=".8" /><circle cx="168" cy="24" r="13" fill="#fdd835" /><path d="M0 92 Q70 74 140 86 T200 84 V110 H0 Z" fill="#8fbf7f" /><rect x="56" y="58" width="8" height="36" fill="#6d4c41" /><circle cx="60" cy="44" r="26" fill="#43a047" /><circle cx="40" cy="56" r="16" fill="#66bb6a" /><circle cx="82" cy="56" r="16" fill="#66bb6a" />{[[118,96,"#ec407a"],[142,102,"#ab47bc"],[164,94,"#ef5350"],[104,104,"#ffa726"]].map(([x,y,c],i)=><circle key={i} cx={x as number} cy={y as number} r="5" fill={c as string} />)}</g>,
  ];
  return (
    <svg className="poster-step-art" viewBox="0 0 200 110" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      {scenes[index % scenes.length]}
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

// Arte do pôster com carregamento honesto: enquanto a ilustração real
// não chega, aparece só um skeleton neutro — nunca a vinheta genérica
// (paisagem, cidade, barco) por baixo, que quem abre pela primeira vez
// lê como imagem trocada (2026-12-28). A vinheta volta apenas quando
// não há imagem aprovada ou ela falha de verdade.
function PosterArtwork({ image, fallback, buttonClassName, imgClassName, ariaLabel, alt, onOpen, fetchPriority, zoomHint }: {
  image?: { url: string; title: string };
  fallback: ReactNode;
  buttonClassName: string;
  imgClassName: string;
  ariaLabel: string;
  alt: string;
  onOpen: () => void;
  fetchPriority?: "high";
  zoomHint?: boolean;
}) {
  const [state, setState] = useState<"loading" | "loaded" | "error">("loading");
  if (!image || state === "error") return <>{fallback}</>;
  return (
    <button type="button" className={buttonClassName} aria-label={ariaLabel} onClick={onOpen}>
      {state === "loading" && <span className="poster-image-skeleton" aria-hidden="true" />}
      <img
        key={image.url}
        className={`${imgClassName}${state === "loaded" ? " is-loaded" : ""}`}
        src={image.url}
        alt={image.title || alt}
        decoding="async"
        fetchPriority={fetchPriority}
        ref={(node) => {
          // Imagem já em cache pode terminar antes do onLoad ligar.
          if (node?.complete && node.naturalWidth > 0 && state === "loading") setState("loaded");
        }}
        onLoad={() => setState("loaded")}
        onError={() => setState("error")}
      />
      {zoomHint && <span className="poster-zoom-hint" aria-hidden="true">⛶ Ampliar</span>}
    </button>
  );
}

export function IllustratedInfographic({ study, sceneImages, hideExportButton, canDownload = true, loginHref }: Props) {
  const context = study?.interpretive_context ?? {};
  const infographic = study?.editorial_infographics?.illustrated ?? {};
  const structure = arr(study?.structure);
  const scenes = arr(study?.visual_scenes);
  const steps = (arr(infographic.steps).length ? arr(infographic.steps) : (scenes.length ? scenes : structure)).slice(0, 9)
    .filter((item: any) => first(item.title, item.topic, item.description, item.explanation, item.content));
  const topics = arr(study?.theological_topics);
  const characters = arr(study?.characters);
    const history = arr(study?.historical_context);
  const crossRefs = arr(study?.cross_references);
  const reflections = arr(study?.pastoral_reflections);
  // sceneImages só traz imagens APROVADAS (biblioteca publicada / Central Editorial).
  // Cena central própria do infográfico (índice -1) primeiro; imagem principal só como reserva.
  const hero = sceneImages[-1] ?? sceneImages[0] ?? Object.entries(sceneImages).filter(([a]) => Number(a) >= 0).sort(([a], [b]) => Number(a) - Number(b))[0]?.[1];

  const passageLabel = str(study?.passage_label);
  const ribbon = fit(first(study?.title, study?.subtitle, "Leitura bíblica contextualizada"), 90);
  const authorText = firstSentence(first(infographic.author, study?.author, study?.author_name, context.author, context.speaker_and_audience), 105);
  const periodText = fit(first(infographic.period, study?.period, study?.historical_period, history.map((item: any) => first(item.period, item.date_label)).filter(Boolean).slice(0, 2).join(" · ")), 88);
  const contextText = fit(first(infographic.context, context.historical_cultural_context, context.book_context, context.literary_context, study?.summary), 115);
  const mainTopic = topics[0];
  const topicText = fit(first(infographic.main_topic, mainTopic?.topic), 88);
  const keyVerse = study?.key_verse ?? arr(study?.key_verses)[0];
  const keyVerseReference = first(infographic.key_verse_reference, typeof keyVerse === "string" ? keyVerse : "", keyVerse?.reference, keyVerse?.verse, study?.key_verse_reference, structure[0]?.reference, passageLabel);
  const keyVerseText = fit(first(infographic.key_verse_text, keyVerse?.text, keyVerse?.content, keyVerse?.excerpt, study?.key_verse_text, study?.verse_key_text), 240);
  // "Onde estamos" é contexto anterior (o que aconteceu antes), derivado
  // do campo já revisado "O que veio antes" — nunca o lugar geográfico,
  // que continua no mapa. Sem fonte adequada, a caixa some do pôster e a
  // pendência fica na manutenção; geografia não é reetiquetada.
  const whereText = fit(derivePreviousStoryContext(study).text, 320);
  // visual_purpose é bastidor de produção: nunca vai para a tela do leitor.
  // A caixa verde diz o que o TEXTO quer dizer (sentido para os primeiros
  // ouvintes), uma vez só — não se repete na caixa de resumo.
  const meaningText = fit(first(infographic.original_meaning, context.original_meaning), 460);
  const summaryText = fit(first(infographic.summary, study?.summary), 340);
  const peopleItems = (arr(infographic.people).length ? arr(infographic.people) : characters)
    .filter((item: any) => first(item.name))
    .slice(0, 5)
    .map((item: any) => ({ name: fit(item.name, 40), role: fit(first(item.role, item.notes), 95) }));
  const speakerText = !peopleItems.length ? fit(context.speaker_and_audience, 145) : "";

  const topicItems = (arr(infographic.topics).length ? arr(infographic.topics) : topics.slice(0, 5)).slice(0, 5)
    .map((item: any) => ({
      title: fit(first(item.title, item.topic), 72),
    }))
    .filter((item) => item.title);
  // Só a primeira reflexão no pôster (conclusão devocional); a lista
  // completa fica abaixo, começando da segunda, sem repetir esta.
  const lessonItems = (arr(infographic.lessons).length ? arr(infographic.lessons) : reflections)
    .slice(0, 1).map((item: any) => fit(item, 320)).filter(Boolean);
  if (!lessonItems.length && known(context.contemporary_application)) {
    lessonItems.push(fit(context.contemporary_application, 180));
  }
  // Versículos só com texto citado: referência sozinha não vira caixa.
  // O versículo-chave já está sobre a imagem central: a lista só traz
  // versículos diferentes dele, e não há faixa final repetindo o primeiro.
  const verseItems = (arr(infographic.verses).length ? arr(infographic.verses) :
    crossRefs.slice(0, 4).map((item: any) => ({ reference: item.reference, body: first(item.text, item.excerpt, item.content) })))
    .filter((item: any) => first(item.reference) !== keyVerseReference && fit(first(item.body, item.text, item.excerpt), 170) !== keyVerseText)
    .slice(0, 4)
    .map((item: any) => ({ reference: fit(item.reference, 42), body: fit(first(item.body, item.text, item.excerpt), 170) }))
    .filter((item) => item.body);
  const dataRows = [
    authorText && { label: "Autor e destinatários", value: authorText },
    periodText && { label: "Período", value: periodText },
    contextText && { label: "Contexto", value: contextText },
    topicText && { label: "Tema principal", value: topicText },
  ].filter(Boolean) as { label: string; value: string }[];

  const pageRef = useRef<HTMLElement | null>(null);
  const [lightbox, setLightbox] = useState<LightboxImage | null>(null);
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
        <div><strong>Infográfico ilustrado</strong><span>Prancha única para leitura e impressão</span></div>
        {!hideExportButton && <button type="button" onClick={exportPdf}>Pôster do infográfico (PDF)</button>}
      </div>
      <article ref={pageRef} className="poster-infographic">
        <div className="poster-top">
          <div className="poster-col">
            {whereText && (
              <section className="poster-box poster-blue">
                <h3>📖 Onde estamos na história?</h3>
                <ul><li>{whereText}</li></ul>
              </section>
            )}
            {dataRows.length > 0 && (
              <section className="poster-box poster-yellow">
                <h3>📌 Dados importantes</h3>
                <ul>
                  {dataRows.map((row) => <li key={row.label}><b>{row.label}:</b>{" "}{row.value}</li>)}
                </ul>
              </section>
            )}
          </div>

          <header className="poster-center">
            <PosterArtwork
              key={hero?.url ?? "sem-hero"}
              image={hero}
              fallback={<HeroFallback />}
              buttonClassName="poster-hero-button"
              imgClassName="poster-hero-image"
              ariaLabel="Ampliar ilustração principal"
              alt="Ilustração principal do estudo, sem texto"
              onOpen={() => hero && setLightbox({ url: hero.url, title: hero.title || ribbon, caption: ribbon })}
              fetchPriority="high"
              zoomHint
            />
            <div className="poster-veil" aria-hidden="true" />
            <div className="poster-title">
              <div className="poster-crown" aria-hidden="true">♛</div>
              <h2>{fit(first(passageLabel, study?.title, "Estudo bíblico"), 42)}</h2>
              <div className="poster-ribbon">{ribbon}</div>
              {keyVerseText && <p className={`poster-verse${keyVerseText.length > 110 ? " is-long" : ""}`}>“{keyVerseText}”{keyVerseReference && <><br />({keyVerseReference})</>}</p>}
            </div>
          </header>

          <div className="poster-col">
            {meaningText && (
              <section className="poster-box poster-green">
                <h3>O que o texto quer dizer</h3>
                <ul className="poster-check"><li>{meaningText}</li></ul>
              </section>
            )}
            {(peopleItems.length > 0 || speakerText) && (
              <section className="poster-box poster-purple">
                <h3>👥 Personagens</h3>
                <ul>
                  {peopleItems.map((item, i) => (
                    <li key={i}><b>{item.name}</b>{item.role && <>{" — "}{item.role}</>}</li>
                  ))}
                  {speakerText && <li>{speakerText}</li>}
                </ul>
              </section>
            )}
          </div>
        </div>

        {summaryText && (
          <section className="poster-box poster-pink poster-summary">
            <h3>Resumo da passagem</h3>
            <p>{summaryText}</p>
          </section>
        )}

        {steps.length > 0 && <>
          <div className="poster-band">✦ A jornada em{" "}{steps.length}{" "}etapa{steps.length === 1 ? "" : "s"} ✦</div>
          <div className="poster-steps" style={{ gridTemplateColumns: `repeat(${Math.max(1, steps.length)}, minmax(0, 1fr))` }}>
            {steps.map((item: any, i: number) => {
              const image = sceneImages[i];
              const stepTitle = fit(first(item.title, item.topic, `Momento ${i + 1}`), 52);
              const stepBody = fit(first(readerCaption(item.caption), structureMeaning(item, structure), readerCaption(item.explanation), readerCaption(item.content), readerCaption(item.description)), 240);
              return (
                <article key={i} className={`poster-step ${STEP_COLORS[i % STEP_COLORS.length]}`}>
                  <div className="poster-step-head">
                    {fit(first(item.period, item.day, `${i + 1}ª ETAPA`), 24)}
                    {first(item.reference, item.references?.[0], passageLabel) && <span>{fit(first(item.reference, item.references?.[0], passageLabel), 44)}</span>}
                  </div>
                  <div className="poster-step-art-wrap">
                    <PosterArtwork
                      key={image?.url ?? `sem-etapa-${i}`}
                      image={image}
                      fallback={<StepFallback index={i} />}
                      buttonClassName="poster-step-button"
                      imgClassName="poster-step-art"
                      ariaLabel={`Ampliar ilustração da etapa ${i + 1}: ${stepTitle}`}
                      alt={`Ilustração da etapa ${i + 1}, sem texto`}
                      onOpen={() => image && setLightbox({ url: image.url, title: image.title || stepTitle, caption: stepBody ? `${stepTitle}. ${stepBody}` : stepTitle })}
                    />
                  </div>
                  <div className="poster-step-body">
                    <b>{stepTitle}.</b>{stepBody && <>{" "}{stepBody}</>}
                  </div>
                  {(() => { const foot = fit(first(item.footer, item.motto), 34); return foot && foot.toLowerCase() !== stepTitle.toLowerCase() ? <div className="poster-step-foot">{foot}</div> : null; })()}
                </article>
              );
            })}
          </div>
        </>}

        {(topicItems.length > 0 || lessonItems.length > 0 || verseItems.length > 0) && (
          <div className="poster-foot">
            {topicItems.length > 0 && (
              <section className="poster-box poster-pink">
                <h3>Temas principais</h3>
                <div className="poster-themes">
                  {topicItems.map((item, i) => (
                    <div key={i} className="poster-theme">
                      <svg viewBox="0 0 48 48" aria-hidden="true">{THEME_ICONS[i % THEME_ICONS.length]}</svg>
                      <b>{item.title}</b>
                    </div>
                  ))}
                </div>
              </section>
            )}
            {lessonItems.length > 0 && (
              <section className="poster-box poster-green">
                <h3>✓ Para guardar</h3>
                <ul className="poster-check">
                  {lessonItems.map((item, i) => <li key={i}>{item}</li>)}
                </ul>
              </section>
            )}
            {verseItems.length > 0 && (
              <section className="poster-box poster-blue">
                <h3>📖 Versículos-chave</h3>
                <ul>
                  {verseItems.map((item, i) => <li key={i}>“{item.body}”{item.reference && <>{" "}<b>({item.reference})</b></>}</li>)}
                </ul>
              </section>
            )}
          </div>
        )}

        <p className="poster-note">
          {passageLabel}{passageLabel && " · "}Bereia · Bíblia em Profundidade.
          Ilustrações são representações artísticas, não evidência histórica.
        </p>
      </article>
      {lightbox && <ImageLightbox image={lightbox} onClose={() => setLightbox(null)} canDownload={canDownload} loginHref={loginHref} />}
    </section>
  );
}
