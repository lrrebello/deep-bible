"use client";

import { useEffect, useState } from "react";
import { PassageSelector } from "@/components/bible/passage-selector";
import { PassageSummaryBar } from "@/components/bible/passage-summary-bar";
import { AppHeader } from "@/components/layout/app-header";
import Link from "next/link";
import { saveLastStudy } from "@/lib/last-study";
import { apiFetch, getAccessToken } from "@/lib/api";
import { LastStudyCard } from "@/components/library/last-study-card";
import { StudyView, type StudyResult } from "@/components/study/study-view";

export default function Home() {
  const [result, setResult] = useState<StudyResult | null>(null);
  const [studySet, setStudySet] = useState<StudyResult[]>([]);
  const [batchErrors, setBatchErrors] = useState<any[]>([]);
  const [selectorOpen, setSelectorOpen] = useState(false);
  const [accessState, setAccessState] = useState<"checking" | "authenticated" | "guest">("checking");

  useEffect(() => {
    if (!getAccessToken()) { setAccessState("guest"); return; }
    apiFetch("/api/v1/auth/me").then((response) => {
      setAccessState(response.ok ? "authenticated" : "guest");
    }).catch(() => setAccessState("guest"));
  }, []);
  const study = result?.study;
  function acceptStudy(data: any | null) {
    if (data?.studies?.length) {
      const variants = data.studies as StudyResult[];
      setStudySet(variants);
      setBatchErrors(data.errors ?? []);
      setResult(variants.find((item) => item.study?.audience_age_group === "adult") ?? variants[0]);
    } else {
      setResult(data);
      setStudySet(data ? [data] : []);
      setBatchErrors([]);
    }
    if (!data) { setStudySet([]); setBatchErrors([]); setSelectorOpen(false); return; }
    setSelectorOpen(false);
    const initial = data.studies?.find((item: StudyResult) => item.study?.audience_age_group === "adult") ?? data.studies?.[0] ?? data;
    saveLastStudy({ id: initial.study_id, title: initial.study?.title ?? "Estudo", passage: initial.study?.passage_label });
    window.setTimeout(() => window.scrollTo({ top: 0, behavior: "smooth" }), 100);
  }

  const selectorCollapsed = Boolean(result) && !selectorOpen;

  return (
    <main className="app-shell">
      <div className="ambient ambient-one" /><div className="ambient ambient-two" />
      <AppHeader />
      {!result && <div className="home-shortcuts">{accessState === "authenticated" && <LastStudyCard />}<Link className="home-library-link" href="/biblioteca"><span>BIBLIOTECA</span><strong>Ver estudos publicados</strong><small>Abra um estudo pronto, sem precisar escolher o texto.</small></Link><Link className="home-library-link" href="/linha-do-tempo"><span>CRONOLOGIA</span><strong>Linha do tempo completa</strong><small>Explore os períodos bíblicos e a história da Igreja.</small></Link></div>}
      {result && <PassageSummaryBar reference={study?.passage_label ?? "Passagem selecionada"} translation={study?.translation} expanded={selectorOpen} onToggle={() => setSelectorOpen((open) => !open)} />}
      {accessState === "authenticated" && <div className={selectorCollapsed ? "selector-wrap collapsed" : "selector-wrap"} hidden={selectorCollapsed}>
        <PassageSelector onStudyGenerated={acceptStudy} />
      </div>}
      {accessState === "guest" && !result && <section className="panel public-home-panel"><div className="panel-heading"><div><h3>Explore a Bíblia em profundidade</h3><p>Você pode consultar os estudos já publicados e percorrer a cronologia bíblica completa sem criar uma conta.</p></div></div><div className="public-home-actions"><Link className="primary-action" href="/biblioteca">Ver estudos publicados</Link><Link className="secondary-action" href="/linha-do-tempo">Explorar a linha do tempo</Link><Link className="secondary-action" href="/login">Entrar ou criar conta para gerar estudos</Link></div></section>}
      {accessState === "checking" && !result && <p className="loading">Verificando acesso…</p>}

      {batchErrors.length > 0 && <div className="notice" role="status">Algumas modalidades não foram geradas: {batchErrors.map((item) => item.audience_age_group).join(", ")}. As versões concluídas continuam disponíveis para revisão.</div>}
      {studySet.length > 1 && <nav className="study-set-switch" aria-label="Modalidades do estudo" style={{display:"flex",gap:8,flexWrap:"wrap",margin:"18px 0"}}>
        {studySet.map((item) => <button key={item.study_id} type="button" className={result?.study_id===item.study_id ? "primary-action" : "secondary-action"} onClick={() => setResult(item)}>{item.study?.audience_label || item.study?.audience_age_group}</button>)}
      </nav>}
      {!result && accessState === "authenticated" ? <section className="panel" style={{ marginTop: "2rem" }}><div className="panel-heading"><div><h3>Seu estudo aparecerá aqui</h3><p>Selecione uma passagem, carregue o texto bíblico e solicite a geração. As visualizações serão construídas a partir do estudo real.</p></div></div></section> : result ? <StudyView key={result.study_id} result={result} onStatusChange={(status) => setResult((current) => current ? { ...current, status } : current)} /> : null}
      <footer><span>✦ Bíblia em Profundidade</span><span>Uma ferramenta de estudo — não substitui a leitura do texto bíblico.</span></footer>
    </main>
  );
}
