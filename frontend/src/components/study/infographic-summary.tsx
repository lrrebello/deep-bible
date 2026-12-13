"use client";
type Props = { study: any; visualizations: any; sceneImages: Record<number, { url: string; title: string }> };
function txt(value: unknown, fallback = "") { return typeof value === "string" ? value.trim() : fallback; }
function excerpt(value: unknown, max = 145) {
 const text = txt(value);
 return text.length > max ? text.slice(0, max).replace(/\\s+\\S*$/, "") + "…" : text;
}
export function InfographicSummary({ study, visualizations, sceneImages }: Props) {
 const generated = study?.editorial_infographics?.summary ?? {};
 const structures = (generated.structure ?? visualizations?.infographic ?? study?.structure ?? []).slice(0, 3);
 const topics = Array.isArray(generated.key_ideas) ? generated.key_ideas.slice(0, 3).map((topic: string) => ({ topic })) : (study?.theological_topics ?? []).slice(0, 3);
 const heroImage = sceneImages[0];
 const passage = txt(study?.passage_label, "Estudo bíblico");
 return <section className="infographic-summary" aria-label="Apresentação visual do estudo">
  <header className="infographic-summary-heading"><span className="section-kicker">VISÃO GERAL · {passage}</span><h3>{txt(study?.title, "Estudo bíblico")}</h3><p>Uma apresentação dos principais pontos que vamos explorar no estudo completo.</p></header>
  <div className="infographic-composition">
   <div className="infographic-column infographic-column-left">
    <article className="infographic-note-card infographic-overview-card"><span className="infographic-note-kicker">O QUE VAMOS VER</span><h4>Panorama do estudo</h4><p>{excerpt(generated.summary ?? study?.summary, 210) || "Uma leitura guiada da passagem bíblica."}</p></article>
    {structures.length > 0 && <article className="infographic-note-card"><span className="infographic-note-kicker">PERCURSO DA LEITURA</span><h4>Como o texto se desenvolve</h4><ol>{structures.map((item: any, i: number) => <li key={i}><strong>{txt(item.title, `Parte ${i + 1}`)}</strong><span>{excerpt(item.explanation ?? item.description, 115)}</span>{item.reference && <small>{item.reference}</small>}</li>)}</ol></article>}
   </div>
   <div className="infographic-center"><div className="infographic-artwork">
    {heroImage ? <img src={heroImage.url} alt={`Ilustração aprovada: ${heroImage.title}`} /> : <div className="infographic-artwork-placeholder"><span>✦</span><p>Ilustração principal</p><small>Uma imagem aprovada aparecerá aqui.</small></div>}
    <div className="infographic-artwork-shade" /><div className="infographic-artwork-caption"><span>{passage}</span><h4>{txt(study?.title)}</h4><p>{txt(study?.subtitle, "Leitura, contexto e teologia")}</p></div>
   </div>{(generated.visual_purpose || study?.visual_purpose) && <blockquote className="infographic-purpose">{excerpt(generated.visual_purpose ?? study.visual_purpose, 150)}</blockquote>}</div>
   <div className="infographic-column infographic-column-right">
    <article className="infographic-note-card infographic-key-ideas"><span className="infographic-note-kicker">IDEIAS CENTRAIS</span><h4>Temas que merecem atenção</h4>{topics.length ? <ul>{topics.map((item: any, i: number) => <li key={i}>{txt(item.topic)}</li>)}</ul> : <p>O sentido da passagem, seu contexto e suas implicações.</p>}</article>
    <article className="infographic-note-card infographic-reading-invitation"><span className="infographic-note-kicker">CONVITE À LEITURA</span><h4>Vamos aprofundar?</h4><p>Nas próximas seções, veremos o contexto histórico, a estrutura do texto, as questões teológicas, as referências cruzadas e as aplicações com mais profundidade.</p></article>
   </div>
  </div>
  <footer className="infographic-summary-footer"><span>BÍBLIA EM PROFUNDIDADE</span><span>Apresentação visual · O conteúdo completo vem a seguir</span></footer>
 </section>;
}
