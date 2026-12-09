"use client";
type Props = { study: any; visualizations: any; sceneImages: Record<number, { url: string; title: string }> };
function txt(value: unknown, fallback = "") { return typeof value === "string" ? value.trim() : fallback; }
export function InfographicSummary({ study, visualizations, sceneImages }: Props) {
 const structures=(visualizations?.infographic ?? study?.structure ?? []).slice(0,4);
 const topics=(study?.theological_topics ?? []).slice(0,3);
 const characters=(study?.characters ?? []).slice(0,4);
 const observations=(study?.text_observations ?? []).slice(0,3);
 const reflections=(study?.pastoral_reflections ?? []).slice(0,2);
 const heroImage=sceneImages[0], passage=txt(study?.passage_label,"Estudo bíblico");
 return <section className="infographic-summary" aria-label="Infográfico-resumo do estudo">
  <header className="infographic-summary-heading"><span className="section-kicker">SÍNTESE VISUAL · {passage}</span><h3>{txt(study?.title,"Estudo bíblico")}</h3><p>Um panorama visual para orientar a leitura. O estudo completo continua nas demais seções.</p></header>
  <div className="infographic-composition">
   <div className="infographic-column infographic-column-left">
    <article className="infographic-note-card"><span className="infographic-note-kicker">01 · VISÃO GERAL</span><h4>Resumo do estudo</h4><p>{txt(study?.summary,"Resumo não disponível.")}</p></article>
    {structures.length>0 && <article className="infographic-note-card"><span className="infographic-note-kicker">02 · ESTRUTURA DO TEXTO</span><h4>Como a passagem se desenvolve</h4><ol>{structures.map((item:any,i:number)=><li key={i}><strong>{txt(item.title,`Parte ${i+1}`)}</strong><span>{txt(item.explanation ?? item.description)}</span>{item.reference&&<small>{item.reference}</small>}</li>)}</ol></article>}
    {observations.length>0 && <article className="infographic-note-card"><span className="infographic-note-kicker">03 · OBSERVAÇÕES</span><h4>Detalhes importantes</h4>{observations.map((item:any,i:number)=><p key={i}><strong>{txt(item.title)}:</strong> {txt(item.content)}</p>)}</article>}
   </div>
   <div className="infographic-center"><div className="infographic-artwork">
    {heroImage?<img src={heroImage.url} alt={`Ilustração aprovada: ${heroImage.title}`}/>:<div className="infographic-artwork-placeholder"><span>✦</span><p>Ilustração principal</p><small>Uma imagem aprovada aparecerá aqui.</small></div>}
    <div className="infographic-artwork-shade"/><div className="infographic-artwork-caption"><span>{passage}</span><h4>{txt(study?.title)}</h4><p>{txt(study?.subtitle,"Leitura, contexto e teologia")}</p></div>
   </div>{study?.visual_purpose&&<blockquote className="infographic-purpose">{study.visual_purpose}</blockquote>}</div>
   <div className="infographic-column infographic-column-right">
    {topics.length>0&&<article className="infographic-note-card"><span className="infographic-note-kicker">04 · TEMAS CENTRAIS</span><h4>Questões teológicas</h4>{topics.map((item:any,i:number)=><div className="infographic-topic" key={i}><strong>{txt(item.topic)}</strong>{(item.interpretations??[]).slice(0,2).map((position:any,j:number)=><p key={j}><b>{txt(position.position)}:</b> {txt(position.explanation)}</p>)}</div>)}</article>}
    {characters.length>0&&<article className="infographic-note-card"><span className="infographic-note-kicker">05 · PERSONAGENS</span><h4>Quem aparece no texto</h4>{characters.map((item:any,i:number)=><p key={i}><strong>{txt(item.name)}</strong> — {txt(item.role)} {txt(item.notes)}</p>)}</article>}
    {reflections.length>0&&<article className="infographic-note-card infographic-reflection"><span className="infographic-note-kicker">PARA REFLETIR</span>{reflections.map((item:string,i:number)=><p key={i}>{item}</p>)}</article>}
   </div>
  </div>
  {(study?.historical_interpretations??[]).length>0&&<section className="infographic-history"><div><span className="infographic-note-kicker">HISTÓRIA DA INTERPRETAÇÃO</span><h4>Teólogos ao longo da história</h4><p>Referências bibliográficas sugeridas pela IA. Ainda precisam ser conferidas na obra original antes de serem tratadas como fontes verificadas.</p></div><div className="infographic-history-grid">{study.historical_interpretations.slice(0,4).map((item:any,i:number)=><article key={i}><span>{txt(item.period)} · {txt(item.tradition)}</span><h5>{txt(item.author)}</h5><p>{txt(item.summary)}</p><small>{txt(item.work)}{item.locator?` · ${item.locator}`:""}</small><em>Referência pendente de verificação editorial</em></article>)}</div></section>}
  <footer className="infographic-summary-footer"><span>BÍBLIA EM PROFUNDIDADE</span><span>Infográfico-resumo · Não substitui o estudo completo</span></footer>
 </section>;
}
