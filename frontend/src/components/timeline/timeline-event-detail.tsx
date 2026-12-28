"use client";

import { useEffect, useState } from "react";
import { downloadApiFile, getAccessToken } from "@/lib/api";

/**
 * Conteúdo completo de um evento histórico, no próprio evento.
 *
 * Piloto Niceia (2026-12-25): selecionar o evento na linha do tempo mostra
 * o mapa filtrado e, ali mesmo, primeira camada simples, assuntos debatidos,
 * fontes primárias, decisão, o que ficou aberto e tradições separadas — sem
 * estudo duplicado em outro lugar. A estrutura é reutilizável: qualquer
 * evento com `detail` no backend ganha o mesmo bloco.
 */

export type TimelineEventDetailData = {
  headline?: string;
  first_layer?: {
    title?: string;
    paragraphs?: string[];
    key_point?: string;
    reflection?: string;
  };
  debated_topics?: {
    title: string;
    question?: string;
    positions?: { label: string; stance: string; source_ref?: string }[];
    note?: string;
  }[];
  primary_sources?: {
    author: string;
    work: string;
    locator?: string;
    summary: string;
    what_it_shows?: string;
  }[];
  decision?: { title?: string; paragraphs?: string[]; not_decided?: string };
  open_questions?: { title: string; summary: string }[];
  traditions?: { label: string; reading: string }[];
  sources_note?: string;
  apostles?: {
    name: string;
    nt: string;
    early_source: string;
    later_tradition: string;
    evidence: string;
    places: string;
  }[];
};

export function TimelineEventDetail({
  detail,
  eventId,
  eventTitle,
}: {
  detail: TimelineEventDetailData;
  eventId?: string;
  eventTitle?: string;
}) {
  const first = detail.first_layer;
  const [downloading, setDownloading] = useState(false);
  const [loggedIn, setLoggedIn] = useState(false);
  const [loginHref, setLoginHref] = useState("/login?modo=cadastro");
  useEffect(() => {
    setLoggedIn(Boolean(getAccessToken()));
    setLoginHref(`/login?modo=cadastro&voltar=${encodeURIComponent(window.location.pathname + window.location.search)}`);
  }, []);
  const [downloadError, setDownloadError] = useState("");
  async function downloadContent() {
    if (!eventId) return;
    setDownloading(true);
    setDownloadError("");
    try {
      await downloadApiFile(
        `/api/v1/timeline/events/${eventId}/download.md`,
        `${eventId}-conteudo-completo.md`,
      );
    } catch (error) {
      setDownloadError(error instanceof Error ? error.message : "Não foi possível baixar o conteúdo.");
    } finally {
      setDownloading(false);
    }
  }
  return (
    <div className="timeline-event-detail">
      {detail.headline && <p className="timeline-event-detail-headline">{detail.headline}</p>}
      {eventId && (
        <p className="timeline-event-detail-download">
          {loggedIn ? (
            <button type="button" className="era-atlas-era-action" onClick={downloadContent} disabled={downloading}>
              {downloading ? "Baixando…" : `Baixar conteúdo completo${eventTitle ? ` — ${eventTitle}` : ""} (Markdown)`}
            </button>
          ) : (
            <a className="era-atlas-era-action" href={loginHref}>
              Criar conta gratuita para baixar o conteúdo completo
            </a>
          )}
          {downloadError && <span role="alert"> {downloadError}</span>}
        </p>
      )}

      {first && (
        <section aria-label={first.title ?? "O que aconteceu"}>
          {first.title && <h4>{first.title}</h4>}
          {first.paragraphs?.map((paragraph, index) => <p key={index}>{paragraph}</p>)}
          {first.key_point && (
            <p className="timeline-event-detail-key"><strong>Em uma frase:</strong> {first.key_point}</p>
          )}
          {first.reflection && (
            <p className="timeline-event-detail-reflection"><strong>Para a fé hoje:</strong> {first.reflection}</p>
          )}
        </section>
      )}

      {detail.debated_topics?.length ? (
        <section aria-label="Assuntos debatidos">
          <h4>Assuntos debatidos</h4>
          {detail.debated_topics.map((topic) => (
            <article key={topic.title} className="timeline-event-detail-topic">
              <h5>{topic.title}</h5>
              {topic.question && <p className="timeline-event-detail-question">{topic.question}</p>}
              {topic.positions?.map((position) => (
                <div key={position.label} className="timeline-event-detail-position">
                  <strong>{position.label}</strong>
                  <p>{position.stance}</p>
                  {position.source_ref && <small>Fonte: {position.source_ref}</small>}
                </div>
              ))}
              {topic.note && <p className="timeline-event-detail-note">{topic.note}</p>}
            </article>
          ))}
        </section>
      ) : null}

      {detail.decision && (
        <section aria-label={detail.decision.title ?? "Decisão"}>
          <h4>{detail.decision.title ?? "O que foi decidido"}</h4>
          {detail.decision.paragraphs?.map((paragraph, index) => <p key={index}>{paragraph}</p>)}
          {detail.decision.not_decided && (
            <p className="timeline-event-detail-note"><strong>O que não foi decidido:</strong> {detail.decision.not_decided}</p>
          )}
        </section>
      )}

      {detail.primary_sources?.length ? (
        <section aria-label="Fontes primárias">
          <h4>Fontes primárias</h4>
          <p className="timeline-event-detail-note">
            Obra e trecho verificável de cada afirmação. Síntese é marcada como síntese, nunca disfarçada de citação.
          </p>
          {detail.primary_sources.map((source) => (
            <article key={`${source.author}-${source.work}`} className="timeline-event-detail-source">
              <strong>{source.author}</strong>
              <em>{source.work}</em>
              {source.locator && <small>{source.locator}</small>}
              <p>{source.summary}</p>
              {source.what_it_shows && (
                <p className="timeline-event-detail-note"><strong>O que esta fonte mostra:</strong> {source.what_it_shows}</p>
              )}
            </article>
          ))}
        </section>
      ) : null}

      {detail.open_questions?.length ? (
        <section aria-label="O que continuou aberto">
          <h4>O que continuou aberto</h4>
          {detail.open_questions.map((question) => (
            <article key={question.title} className="timeline-event-detail-topic">
              <h5>{question.title}</h5>
              <p>{question.summary}</p>
            </article>
          ))}
        </section>
      ) : null}

      {detail.traditions?.length ? (
        <section aria-label="Tradições e interpretações">
          <h4>Tradições e interpretações</h4>
          {detail.traditions.map((tradition) => (
            <div key={tradition.label} className="timeline-event-detail-position">
              <strong>{tradition.label}</strong>
              <p>{tradition.reading}</p>
            </div>
          ))}
        </section>
      ) : null}

      {detail.apostles?.length ? (
        <section aria-label="Apóstolo por apóstolo">
          <h4>Apóstolo por apóstolo</h4>
          <p className="timeline-event-detail-note">
            Três camadas separadas: o que o Novo Testamento diz, o que a fonte
            antiga preserva e o que é tradição posterior. O selo de evidência
            diz até onde a certeza alcança.
          </p>
          {detail.apostles.map((apostle) => (
            <article key={apostle.name} className="timeline-event-detail-source">
              <strong>{apostle.name}</strong>
              <em>{apostle.evidence}{apostle.places ? ` · ${apostle.places}` : ""}</em>
              <p><b>No Novo Testamento:</b> {apostle.nt}</p>
              <p><b>Fonte antiga:</b> {apostle.early_source}</p>
              <p><b>Tradição posterior:</b> {apostle.later_tradition}</p>
            </article>
          ))}
        </section>
      ) : null}

      {detail.sources_note && <p className="timeline-event-detail-sources-note">{detail.sources_note}</p>}
    </div>
  );
}
