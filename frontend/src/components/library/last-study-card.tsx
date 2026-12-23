"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { readLastStudy, type LastStudy } from "@/lib/last-study";

/** Cartão "Continuar de onde parei". Some quando não há estudo aberto anteriormente. */
export function LastStudyCard() {
  const [last, setLast] = useState<LastStudy | null>(null);
  useEffect(() => { setLast(readLastStudy()); }, []);
  if (!last) return null;
  return (
    <Link className="last-study-card" href={`/estudo/${last.id}`}>
      <span className="last-study-kicker">CONTINUAR DE ONDE PAROU</span>
      <strong>{last.title}</strong>
      {last.passage && <span className="last-study-passage">{last.passage}</span>}
      <span className="last-study-go">Abrir estudo →</span>
    </Link>
  );
}

type RecentStudy = {
  id: number; title: string; passage_label: string;
  subtitle?: string | null; published_at?: string | null;
  audience_age_group?: string | null;
};
const RECENT_AUDIENCE_LABELS: Record<string, string> = {
  adult: "Adultos", youth: "Jovens", child: "Crianças",
};

/**
 * Home (principalmente desktop, onde a home é a porta de entrada):
 * "continue lendo" do último estudo aberto neste navegador e os
 * estudos publicados mais recentes. Sem último estudo e sem recentes
 * (ou sem rede), a seção some e a home fica como antes.
 */
export function HomeRecentStudies() {
  const [last, setLast] = useState<LastStudy | null>(null);
  const [recent, setRecent] = useState<RecentStudy[]>([]);
  useEffect(() => {
    setLast(readLastStudy());
    let cancelled = false;
    apiFetch("/api/v1/library/studies?sort=recent&limit=6&offset=0")
      .then((r) => (r.ok ? r.json() : []))
      .then((rows: RecentStudy[]) => { if (!cancelled && Array.isArray(rows)) setRecent(rows); })
      .catch(() => undefined);
    return () => { cancelled = true; };
  }, []);
  // O estudo do "Continue lendo" não se repete na grade de recentes.
  const recentWithoutLast = last ? recent.filter((study) => study.id !== last.id) : recent;
  if (!last && recentWithoutLast.length === 0) return null;
  return (
    <section className="library-home-recent" aria-label="Continue lendo e estudos recentes">
      {last && (
        <Link className="library-continue-main library-home-continue" href={`/estudo/${last.id}`}>
          <span className="last-study-kicker">CONTINUE LENDO</span>
          <strong>{last.title}</strong>
          {last.passage && <span className="last-study-passage">{last.passage}</span>}
          <span className="last-study-go">Abrir estudo →</span>
        </Link>
      )}
      {recentWithoutLast.length > 0 && (
        <>
          <div className="library-home-recent-heading">
            <h2>Estudos recentes</h2>
            <Link className="header-link" href="/biblioteca">Ver a biblioteca inteira →</Link>
          </div>
          <div className="library-grid">
            {recentWithoutLast.map((study) => (
              <article key={study.id} className="library-card">
                <Link href={`/estudo/${study.id}`} className="library-card-link" aria-label={`Abrir estudo: ${study.title}`}>
                  <div className="library-card-top">
                    <span className="library-card-passage">{study.passage_label}</span>
                    <span className="audience-badge">
                      {RECENT_AUDIENCE_LABELS[study.audience_age_group ?? "adult"] ?? "Adultos"}
                    </span>
                  </div>
                  <h3>{study.title}</h3>
                  {study.subtitle && <p className="library-card-sub">{study.subtitle}</p>}
                  <span className="library-card-open">Abrir estudo →</span>
                </Link>
              </article>
            ))}
          </div>
        </>
      )}
    </section>
  );
}
