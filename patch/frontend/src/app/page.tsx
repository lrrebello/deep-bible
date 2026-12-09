"use client";

import { useState } from "react";
import { PassageSelector } from "@/components/bible/passage-selector";
import { PassageSummaryBar } from "@/components/bible/passage-summary-bar";
import { AppHeader } from "@/components/layout/app-header";
import Link from "next/link";
import { saveLastStudy } from "@/lib/last-study";
import { LastStudyCard } from "@/components/library/last-study-card";
import { StudyView, type StudyResult } from "@/components/study/study-view";

export default function Home() {
  const [result, setResult] = useState<StudyResult | null>(null);
  const [selectorOpen, setSelectorOpen] = useState(false);
  const study = result?.study;
  function acceptStudy(data: StudyResult | null) {
    setResult(data);
    if (!data) { setSelectorOpen(false); return; }
    setSelectorOpen(false);
    saveLastStudy({ id: data.study_id, title: data.study?.title ?? "Estudo", passage: data.study?.passage_label });
    window.setTimeout(() => window.scrollTo({ top: 0, behavior: "smooth" }), 100);
  }

  const selectorCollapsed = Boolean(result) && !selectorOpen;

  return (
    <main className="app-shell">
      <div className="ambient ambient-one" /><div className="ambient ambient-two" />
      <AppHeader />
      {!result && <div className="home-shortcuts"><LastStudyCard /><Link className="home-library-link" href="/biblioteca"><span>BIBLIOTECA</span><strong>Ver estudos publicados</strong><small>Abra um estudo pronto, sem precisar escolher o texto.</small></Link></div>}
      {result && <PassageSummaryBar reference={study?.passage_label ?? "Passagem selecionada"} translation={study?.translation} expanded={selectorOpen} onToggle={() => setSelectorOpen((open) => !open)} />}
      <div className={selectorCollapsed ? "selector-wrap collapsed" : "selector-wrap"} hidden={selectorCollapsed}>
        <PassageSelector onStudyGenerated={acceptStudy} />
      </div>

      {!result ? <section className="panel" style={{ marginTop: "2rem" }}><div className="panel-heading"><div><h3>Seu estudo aparecerá aqui</h3><p>Selecione uma passagem, carregue o texto bíblico e solicite a geração. As visualizações serão construídas a partir do estudo real.</p></div></div></section> : <StudyView key={result.study_id} result={result} onStatusChange={(status) => setResult((current) => current ? { ...current, status } : current)} />}
      <footer><span>✦ Bíblia em Profundidade</span><span>Uma ferramenta de estudo — não substitui a leitura do texto bíblico.</span></footer>
    </main>
  );
}
