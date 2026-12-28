"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { apiFetch, getAccessToken } from "@/lib/api";
import { saveLastStudy } from "@/lib/last-study";
import { AppHeader } from "@/components/layout/app-header";
import { StudyView, type StudyResult, type StudyTab } from "@/components/study/study-view";
import { readUrlParam, writeUrlParams } from "@/lib/url-state";

// Aba do estudo na URL (?aba=mapa): voltar do navegador ou recarregar
// mantém a aba aberta, e o link compartilhado pode apontar para ela.
const TAB_BY_URL: Record<string, StudyTab> = {
  infografico: "infographic", infographic: "infographic",
  mapa: "geography", geography: "geography",
  "linha-do-tempo": "timeline", timeline: "timeline",
  teologia: "commentary", commentary: "commentary",
};
const URL_BY_TAB: Record<StudyTab, string> = {
  infographic: "infografico", geography: "mapa",
  timeline: "linha-do-tempo", commentary: "teologia",
};
function tabFromUrl(): StudyTab {
  return TAB_BY_URL[readUrlParam("aba") ?? ""] ?? "infographic";
}

export function StudyPageClient() {
  const params = useParams<{ id: string }>();
  const id = Number(params?.id);
  const [result, setResult] = useState<StudyResult | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  // Voltar à biblioteca preservando busca/filtros/ordenação/modo: a
  // biblioteca guarda a própria URL (com o estado) ao navegar.
  const [libraryHref, setLibraryHref] = useState("/biblioteca");
  const [activeTab, setActiveTab] = useState<StudyTab>("infographic");
  useEffect(() => {
    setActiveTab(tabFromUrl());
    const onPopState = () => setActiveTab(tabFromUrl());
    window.addEventListener("popstate", onPopState);
    return () => window.removeEventListener("popstate", onPopState);
  }, []);
  useEffect(() => {
    try {
      const saved = window.sessionStorage.getItem("bep_library_url");
      if (saved && saved.startsWith("/biblioteca")) setLibraryHref(saved);
    } catch { /* sem armazenamento: biblioteca limpa */ }
  }, []);

  useEffect(() => {
    if (!Number.isInteger(id) || id < 1) { setError("Estudo inválido."); setLoading(false); return; }
    let cancelled = false;
    (async () => {
      setLoading(true); setError("");
      try {
        // Primeiro a biblioteca pública; se não for publicado, tenta como estudo do próprio usuário.
        let response = await apiFetch(`/api/v1/library/studies/${id}`);
        if (response.status === 404 && getAccessToken()) response = await apiFetch(`/api/v1/library/my-studies/${id}`);
        const data = await response.json();
        if (!response.ok) throw new Error(response.status === 404 ? "Estudo não encontrado, ou ainda não publicado." : data.detail || "Não foi possível abrir o estudo.");
        if (cancelled) return;
        const content = data.content ?? {};
        setResult({ study_id: String(data.id), status: data.status ?? "published", access_level: data.access_level, full_study_locked: data.full_study_locked, study: { passage_label: data.passage_label, ...content, audience_age_group: content.audience_age_group ?? data.audience_age_group }, visualizations: content.visualizations, origin: "library" });
        saveLastStudy({ id: data.id, title: content.title ?? data.title, passage: data.passage_label });
      } catch (e) {
        if (!cancelled) setError(e instanceof Error ? e.message : "Erro ao abrir o estudo.");
      } finally { if (!cancelled) setLoading(false); }
    })();
    return () => { cancelled = true; };
  }, [id]);

  return (
    <main className="app-shell">
      <AppHeader />
      <div className="study-back"><Link href={libraryHref}>← Biblioteca</Link>{result?.study?.passage_label && <span>{result.study.passage_label}{result.study.translation ? ` · ${result.study.translation}` : ""}</span>}</div>
      {loading && <p className="loading">Abrindo estudo…</p>}
      {error && <div className="error-banner">{error}</div>}
      {result && <StudyView key={result.study_id} result={result} initialTab={activeTab}
        onTabChange={(tab) => { setActiveTab(tab); writeUrlParams({ aba: tab === "infographic" ? null : URL_BY_TAB[tab] }, "push"); }}
        onStatusChange={(status) => setResult((c) => c ? { ...c, status } : c)} />}
      <footer><span>✦ Bereia · Bíblia em Profundidade</span><span>Uma ferramenta de estudo — não substitui a leitura do texto bíblico.</span></footer>
    </main>
  );
}
