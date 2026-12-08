"use client";

import { useMemo, useState } from "react";
import { apiFetch } from "@/lib/api";
import dynamic from "next/dynamic";
import { Background, Controls, MiniMap, ReactFlow, type Edge, type Node } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { PassageSelector } from "@/components/bible/passage-selector";
import type { BiblicalRoute } from "@/types/geography";

const BibleMap = dynamic(() => import("@/components/maps/bible-map").then((m) => m.BibleMap), {
  ssr: false, loading: () => <div className="loading">Carregando mapa geográfico…</div>
});

type StudyResult = { study_id: string; status: string; reused?: boolean; study: any; visualizations?: any };
type Tab = "map" | "infographic" | "timeline" | "geography" | "commentary";
const TAB_LABELS: [Tab, string, string][] = [["map", "Mapa mental", "01"], ["infographic", "Infográfico", "02"], ["timeline", "Linha do tempo", "03"], ["geography", "Mapa geográfico", "04"], ["commentary", "Teologia", "05"]];

function buildMindMap(study: any) {
  const visual = study?.visualizations?.mind_map;
  if (visual?.nodes?.length) return visual;
  const nodes: Node[] = [{ id: "root", position: { x: 360, y: 20 }, data: { label: study?.title ?? "Estudo bíblico", description: study?.summary ?? "" } }];
  const edges: Edge[] = [];
  const items = [...(study?.structure ?? []).map((x: any) => ({ label: x.title, description: x.explanation })), ...(study?.theological_topics ?? []).map((x: any) => ({ label: x.topic, description: (x.interpretations ?? []).map((p: any) => p.explanation).join(" ") }))].slice(0, 15);
  items.forEach((item: any, i: number) => {
    const id = `node-${i}`;
    nodes.push({ id, position: { x: 30 + (i % 3) * 280, y: 180 + Math.floor(i / 3) * 180 }, data: { label: item.label, description: item.description } });
    edges.push({ id: `edge-${i}`, source: "root", target: id });
  });
  return { nodes, edges };
}

export default function Home() {
  const [result, setResult] = useState<StudyResult | null>(null);
  const [activeTab, setActiveTab] = useState<Tab>("map");
  const [workflowBusy, setWorkflowBusy] = useState(false);
  const [workflowMessage, setWorkflowMessage] = useState("");
  const study = result?.study;
  const visualizations = result?.visualizations ?? study?.visualizations ?? {};
  const mindMap = useMemo(() => buildMindMap(study), [study]);
  const timeline = visualizations.timeline ?? (study?.structure ?? []).map((item: any, i: number) => ({ period: item.reference || `Etapa ${i + 1}`, title: item.title, description: item.explanation, sequence_only: true }));
  const geography = visualizations.geography;
  const routeData: BiblicalRoute | null = geography?.points?.length ? {
    id: result?.study_id ?? "study-geography", title: geography.title ?? "Lugares do estudo", description: geography.description ?? "Pontos com localização editorialmente verificada.",
    period: geography.period ?? "Localizações aproximadas", passage_references: [], route_is_schematic: true, points: geography.points
  } : null;

  async function submitStudyForReview() {
    if (!result?.study_id) return;
    setWorkflowBusy(true);
    setWorkflowMessage("");
    try {
      const response = await apiFetch(`/api/v1/editorial/studies/${result.study_id}/submit`, { method: "POST" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Não foi possível enviar para revisão.");
      setResult((current) => current ? { ...current, status: "in_review" } : current);
      setWorkflowMessage("Estudo enviado para a fila de revisão editorial.");
    } catch (error) {
      setWorkflowMessage(error instanceof Error ? error.message : "Falha ao enviar para revisão.");
    } finally {
      setWorkflowBusy(false);
    }
  }

  function acceptStudy(data: StudyResult | null) {
    setResult(data);
    if (!data) return;
    setActiveTab("map");
    window.setTimeout(() => document.getElementById("estudo-gerado")?.scrollIntoView({ behavior: "smooth", block: "start" }), 100);
  }

  return (
    <main className="app-shell">
      <div className="ambient ambient-one" /><div className="ambient ambient-two" />
      <header className="topbar">
        <a className="brand" href="#"><span className="brand-mark">✦</span><span><strong>Bíblia em Profundidade</strong><small>ESTUDO · HISTÓRIA · TEOLOGIA</small></span></a>
        <div className="topbar-actions"><a className="topbar-link" href="/login">Entrar / Criar conta</a><a className="top-pill" href="/admin/editorial">CENTRAL EDITORIAL</a><a className="top-pill" href="/admin">ADMINISTRAÇÃO</a></div>
      </header>
      <section className="hero">
        <div className="hero-copy"><div className="eyebrow"><span /> EXPLORANDO AS ESCRITURAS</div><h1>Vá além da leitura.<br /><em>Enxergue a história.</em></h1><p>Conecte passagens, personagens, lugares e perspectivas teológicas em uma experiência visual de estudo bíblico.</p><div className="hero-meta"><span>✧ {study?.passage_label ?? "Escolha uma passagem"}</span><span>◷ {result ? (result.reused ? "Estudo recuperado da biblioteca" : "Estudo gerado agora") : "Aguardando seleção"}</span></div></div>
        <div className="hero-art" role="img" aria-label="Paisagem de montanhas ao amanhecer"><div className="art-label"><small>ESTUDO EM DESTAQUE</small><strong>{study?.title ?? "Sua próxima descoberta"}</strong><span>{study?.subtitle ?? "Texto · contexto · teologia"}</span></div></div>
      </section>

      <PassageSelector onStudyGenerated={acceptStudy} />

      {!result ? <section className="panel" style={{ marginTop: "2rem" }}><div className="panel-heading"><div><h3>Seu estudo aparecerá aqui</h3><p>Selecione uma passagem, carregue o texto bíblico e solicite a geração. As visualizações serão construídas a partir do estudo real.</p></div></div></section> : (
        <section id="estudo-gerado" className="study-workspace">
          <section className="study-heading"><div><div className="eyebrow">ESTUDO GERADO · {result.status === "draft" ? "RASCUNHO PRIVADO" : result.status?.toUpperCase()}</div><h2>{study.title}</h2><p>{study.summary}</p>{(result.status === "draft" || result.status === "changes_requested") && <button type="button" className="primary-action" disabled={workflowBusy} onClick={submitStudyForReview}>{workflowBusy ? "Enviando…" : "Enviar para revisão editorial"}</button>}{workflowMessage && <p role="status" className="notice">{workflowMessage}</p>}</div><span className="study-tag">{result.reused ? "RECUPERADO" : "NOVO ESTUDO"}</span></section>
          {study.subtitle && <p className="study-subtitle">{study.subtitle}</p>}
          <nav className="tabbar" aria-label="Seções do estudo">{TAB_LABELS.map(([id, label, number]) => <button key={id} type="button" aria-current={activeTab === id ? "page" : undefined} className={activeTab === id ? "tab active" : "tab"} onClick={() => setActiveTab(id)}><span className="tab-number">{number}</span>{label}</button>)}</nav>
          <p className="mobile-nav-hint">No celular, deslize a navegação para acessar as cinco áreas do estudo.</p>

          {activeTab === "map" && <section className="panel"><div className="panel-heading"><div><h3>Mapa mental interativo</h3><p>Os tópicos foram organizados a partir da estrutura, dos temas e dos personagens do estudo.</p></div><span className="panel-hint">INTERATIVO</span></div>{mindMap.nodes.length > 1 ? <div className="flow-wrap"><ReactFlow nodes={mindMap.nodes} edges={mindMap.edges} fitView fitViewOptions={{ padding: 0.22, minZoom: 0.25, maxZoom: 1.25 }} minZoom={0.2} maxZoom={1.8} nodesDraggable panOnDrag zoomOnPinch zoomOnDoubleClick><Background color="#a8a29e" gap={22} /><MiniMap /><Controls /></ReactFlow></div> : <p className="notice">O estudo não trouxe divisões suficientes para montar um mapa mental. Consulte as observações e a estrutura textual abaixo.</p>}</section>}

          {activeTab === "infographic" && <section className="editorial-board">
            <header className="editorial-cover"><div className="cover-kicker">CADERNO VISUAL · {study.passage_label ?? "ESTUDO BÍBLICO"}</div><div className="cover-layout"><div className="cover-copy"><span className="cover-overline">EM PROFUNDIDADE</span><h3>{study.title}</h3><p>{study.subtitle ?? "Texto bíblico, contexto e reflexão"}</p><blockquote>{study.summary}</blockquote></div><div className="cover-art" aria-hidden="true"><span className="art-orbit orbit-one"/><span className="art-orbit orbit-two"/><span className="art-symbol">✦</span><span className="art-horizon"/></div></div><div className="cover-footer"><span>LEITURA · CONTEXTO · TEOLOGIA</span><span>{study.passage_label}</span></div></header>
            <div className="editorial-intro-grid"><article className="editorial-intro"><span className="section-kicker">01 · VISÃO GERAL</span><h4>O que precisamos compreender</h4><p>{study.summary}</p></article><article className="editorial-intro purpose-card"><span className="section-kicker">02 · FOCO DO ESTUDO</span><h4>Propósito e direção</h4><p>{study.visual_purpose ?? study.subtitle ?? "Observe como o texto desenvolve seu tema central e suas conexões."}</p></article></div>
            {(visualizations.visual_scenes ?? []).length > 0 && <section className="scene-gallery"><div className="editorial-section-heading"><span>03 · CENAS E ELEMENTOS VISUAIS</span><h4>O que merece ser ilustrado</h4><p>Briefings visuais derivados da passagem. As imagens finais poderão ser produzidas por um serviço de ilustração quando houver um provedor de imagens configurado.</p></div><div className="scene-gallery-grid">{visualizations.visual_scenes.map((scene: any, i: number) => <article className={`scene-card scene-${i % 4}`} key={`${scene.title}-${i}`}><div className="scene-art" aria-hidden="true"><span>{["✧", "◈", "❧", "⌁"][i % 4]}</span></div><div><span className="editorial-card-index">{scene.kind?.toUpperCase() ?? "CENA"}{scene.reference ? ` · ${scene.reference}` : ""}</span><h5>{scene.title}</h5><p>{scene.description}</p></div></article>)}</div></section>}
            <div className="editorial-section-heading"><span>04 · ESTRUTURA DO TEXTO</span><h4>Partes que formam a passagem</h4><p>Uma leitura organizada a partir das divisões identificadas no estudo — sem acrescentar acontecimentos que o texto não apresenta.</p></div>
            <div className="editorial-cards">{(visualizations.infographic ?? mindMap.nodes.slice(1).map((n: any) => ({ title: n.data.label, description: n.data.description }))).map((item: any, index: number) => <article className={`editorial-card editorial-tone-${index % 5}`} key={`${item.title}-${index}`}><div className="editorial-card-art" aria-hidden="true"><span>{["✧", "◈", "❧", "⌁", "✦"][index % 5]}</span><i/><b/></div><div className="editorial-card-body"><span className="editorial-card-index">ETAPA {String(index + 1).padStart(2, "0")}{item.kind ? ` · ${String(item.kind).toUpperCase()}` : ""}</span><h5>{item.title}</h5><p>{item.description}</p>{item.reference && <small>{item.reference}</small>}</div></article>)}</div>
            {(study.text_observations ?? []).length > 0 && <section className="editorial-notes"><div className="editorial-section-heading"><span>05 · OBSERVAÇÕES</span><h4>Detalhes para observar no texto</h4></div><div className="editorial-note-grid">{study.text_observations.slice(0, 6).map((item: any, i: number) => <article key={i}><span>✦</span><div><h5>{item.title}</h5><p>{item.content}</p>{item.references?.length > 0 && <small>{item.references.join(" · ")}</small>}</div></article>)}</div></section>}
            {(study.pastoral_reflections ?? []).length > 0 && <section className="reflection-ribbon"><span>PARA REFLETIR</span><div>{study.pastoral_reflections.slice(0, 3).map((item: string, i: number) => <p key={i}>{item}</p>)}</div></section>}
            <p className="editorial-disclaimer">Composição visual baseada no estudo gerado. Elementos decorativos não representam evidência histórica ou arqueológica. Consulte as referências e as limitações indicadas nas demais seções.</p>
          </section>}

          {activeTab === "timeline" && <section className="panel"><div className="panel-heading"><div><h3>Sequência narrativa</h3><p>Ordem de leitura das partes identificadas no texto, não uma cronologia histórica absoluta.</p></div><span className="panel-hint">SEQUÊNCIA TEXTUAL</span></div>{timeline.length ? <div className="timeline">{timeline.map((item: any, index: number) => <article className="timeline-item" key={`${item.period}-${index}`}><div className="timeline-marker">{index + 1}</div><div><small>{item.period}</small><h4>{item.title}</h4><p>{item.description}</p></div></article>)}</div> : <p className="notice">Não foram identificadas etapas suficientes para criar uma sequência narrativa.</p>}</section>}

          {activeTab === "geography" && <section className="panel"><div className="panel-heading"><div><h3>Geografia bíblica</h3><p>Lugares relacionados à passagem selecionada, sem presumir coordenadas que não foram verificadas.</p></div><span className="panel-hint">LOCALIZAÇÃO E INCERTEZA</span></div>{routeData ? <BibleMap routeData={routeData} /> : <div className="notice"><strong>Não há mapa geográfico preciso disponível para este estudo.</strong><p>{geography?.notice ?? "Não identificamos lugares com coordenadas verificadas na base geográfica do aplicativo. Preferimos informar essa limitação a apresentar pinos ou rotas inventados."}</p>{geography?.unresolved_places?.length > 0 && <><h4>Lugares mencionados, sem localização validada</h4><ul>{geography.unresolved_places.map((place: any, i: number) => <li key={`${place.name}-${i}`}><strong>{place.name}</strong>{place.reference ? ` — ${place.reference}` : ""}: {place.note || place.message}</li>)}</ul></>}</div>}</section>}

          {activeTab === "commentary" && <section className="panel"><div className="panel-heading"><div><h3>Temas e perspectivas teológicas</h3><p>As posições abaixo são sínteses geradas a partir do estudo, não citações literais de autores.</p></div><span className="panel-hint">ANÁLISE TEOLÓGICA</span></div><div className="commentary-grid">{(study.theological_topics ?? []).map((item: any, index: number) => <article className="commentary-card" key={`${item.topic}-${index}`}><span className="commentary-tradition">TEMA TEOLÓGICO</span><h4>{item.topic}</h4>{(item.interpretations ?? []).map((position: any, i: number) => <p key={i}><strong>{position.position}:</strong> {position.explanation}</p>)}</article>)}</div>{!study.theological_topics?.length && <p className="notice">O estudo não retornou tópicos teológicos específicos.</p>}<div className="source-note">As interpretações devem ser conferidas com as fontes indicadas. Não atribuímos opiniões a autores sem referência verificável.</div></section>}

          <section className="context-grid">{(study.historical_context ?? []).map((item: any, index: number) => <article className="context-card" key={`${item.title}-${index}`}><span>CONTEXTO · {item.confidence ?? "A VERIFICAR"}</span><h4>{item.title}</h4><p>{item.content}</p></article>)}</section>
          {(study.text_observations ?? []).length > 0 && <section className="panel"><div className="panel-heading"><div><h3>Observações do texto</h3><p>Leitura orientada pelas referências bíblicas fornecidas.</p></div></div>{study.text_observations.map((item: any, i: number) => <article className="context-card" key={i}><h4>{item.title}</h4><p>{item.content}</p>{item.references?.length > 0 && <small>{item.references.join(" · ")}</small>}</article>)}</section>}
          {(study.cross_references ?? []).length > 0 && <section className="panel"><div className="panel-heading"><div><h3>Referências cruzadas</h3></div></div><ul>{study.cross_references.map((item: any, i: number) => <li key={i}><strong>{item.reference}:</strong> {item.relationship}</li>)}</ul></section>}
          {(study.pastoral_reflections ?? []).length > 0 && <section className="panel"><div className="panel-heading"><div><h3>Reflexões pastorais</h3></div></div><ul>{study.pastoral_reflections.map((item: string, i: number) => <li key={i}>{item}</li>)}</ul></section>}
          {(study.limitations ?? []).length > 0 && <p className="notice"><strong>Limitações e pontos de atenção</strong><ul>{study.limitations.map((item: string, i: number) => <li key={i}>{item}</li>)}</ul></p>}
          <p className="disclaimer">{result.status === "draft" ? "Este estudo está salvo como rascunho privado e ainda precisa passar pela revisão editorial antes de ser publicado na biblioteca compartilhada." : "Conteúdo de apoio ao estudo bíblico. Confira as referências e fontes indicadas."}</p>
        </section>
      )}
      <footer><span>✦ Bíblia em Profundidade</span><span>Uma ferramenta de estudo — não substitui a leitura do texto bíblico.</span></footer>
    </main>
  );
}
