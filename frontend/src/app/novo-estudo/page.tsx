"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { PassageSelector } from "@/components/bible/passage-selector";
import { PassageSummaryBar } from "@/components/bible/passage-summary-bar";
import { AppHeader } from "@/components/layout/app-header";
import { LastStudyCard } from "@/components/library/last-study-card";
import { StudyView, type StudyResult } from "@/components/study/study-view";
import { saveLastStudy } from "@/lib/last-study";
import { apiFetch, getAccessToken } from "@/lib/api";
import { generationAccessFromUser, type GenerationAccess } from "@/lib/generation-access";

export default function NewStudyPage() {
  const [result, setResult] = useState<StudyResult | null>(null);
  const [studySet, setStudySet] = useState<StudyResult[]>([]);
  const [batchErrors, setBatchErrors] = useState<any[]>([]);
  const [selectorOpen, setSelectorOpen] = useState(true);
  const [accessState, setAccessState] = useState<"checking" | "authenticated" | "guest">("checking");
  // Estado da conta logo no início: pendente/leitor descobre a trava
  // aqui, com explicação — não depois de montar o estudo inteiro.
  const [generationAccess, setGenerationAccess] = useState<GenerationAccess | null>(null);

  useEffect(() => {
    if (!getAccessToken()) {
      setAccessState("guest");
      window.location.replace("/login");
      return;
    }
    apiFetch("/api/v1/auth/me")
      .then(async (response) => {
        if (response.ok) {
          setGenerationAccess(generationAccessFromUser(await response.json().catch(() => null)));
          setAccessState("authenticated");
        } else {
          setAccessState("guest");
          window.location.replace("/login");
        }
      })
      .catch(() => {
        setAccessState("guest");
        window.location.replace("/login");
      });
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

    if (!data) {
      setStudySet([]);
      setBatchErrors([]);
      setSelectorOpen(true);
      return;
    }

    setSelectorOpen(false);
    const initial = data.studies?.find((item: StudyResult) => item.study?.audience_age_group === "adult") ?? data.studies?.[0] ?? data;
    saveLastStudy({
      id: initial.study_id,
      title: initial.study?.title ?? "Estudo",
      passage: initial.study?.passage_label,
    });
    window.setTimeout(() => window.scrollTo({ top: 0, behavior: "smooth" }), 100);
  }

  return (
    <main className="app-shell study-creation-page">
      <AppHeader />
      <section className="study-creation-hero">
        <div>
          <div className="eyebrow">ÁREA DE CRIAÇÃO</div>
          <h1>Novo estudo bíblico</h1>
          <p>Escolha um livro, capítulo ou trecho da Bíblia para criar um estudo completo. Depois da geração, você poderá explorar o conteúdo e enviá-lo para revisão editorial.</p>
        </div>
        <div className="study-creation-actions">
          <LastStudyCard />
          <Link className="secondary-action" href="/biblioteca">← Voltar à biblioteca</Link>
        </div>
      </section>

      {accessState === "checking" && <p className="loading">Verificando acesso…</p>}

      {accessState === "authenticated" && generationAccess && !generationAccess.canGenerate && (
        <section className="panel library-access-gate" role="status">
          <div className="eyebrow">SUA CONTA</div>
          <h2>{generationAccess.title}</h2>
          <p>{generationAccess.explanation}</p>
          <p>
            <Link className="primary-action" href="/biblioteca">Ler os estudos publicados</Link>
          </p>
        </section>
      )}

      {accessState === "authenticated" && generationAccess?.canGenerate && (
        <>
          {result && (
            <PassageSummaryBar
              reference={study?.passage_label ?? "Passagem selecionada"}
              translation={study?.translation}
              expanded={selectorOpen}
              onToggle={() => setSelectorOpen((open) => !open)}
            />
          )}
          {selectorOpen && (
            <section className="study-creation-selector">
              <PassageSelector onStudyGenerated={acceptStudy} />
            </section>
          )}
          {batchErrors.length > 0 && (
            <div className="notice" role="status">
              Algumas modalidades não foram geradas: {batchErrors.map((item) => item.audience_age_group).join(", ")}.
              As versões concluídas continuam disponíveis para revisão.
            </div>
          )}
          {studySet.length > 1 && (
            <nav className="study-set-switch" aria-label="Modalidades do estudo">
              {studySet.map((item) => (
                <button
                  key={item.study_id}
                  type="button"
                  className={result?.study_id === item.study_id ? "primary-action" : "secondary-action"}
                  onClick={() => setResult(item)}
                >
                  {item.study?.audience_label || item.study?.audience_age_group}
                </button>
              ))}
            </nav>
          )}
          {result && (
            <StudyView
              key={result.study_id}
              result={result}
              onStatusChange={(status) => setResult((current) => current ? { ...current, status } : current)}
            />
          )}
          {!result && (
            <section className="study-creation-intro">
              <h2>Comece pelo texto bíblico</h2>
              <p>A pesquisa por passagens e a geração de novos estudos ficam concentradas aqui. A biblioteca continua sendo o lugar para descobrir e consultar estudos já publicados.</p>
            </section>
          )}
        </>
      )}

      <footer>
        <span>✦ Bereia · Bíblia em Profundidade</span>
        <span>Uma ferramenta de estudo — não substitui a leitura do texto bíblico.</span>
      </footer>
    </main>
  );
}
