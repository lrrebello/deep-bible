"use client";

import { useEffect, useState } from "react";
import { downloadApiFile, getAccessToken } from "@/lib/api";

/**
 * Ficha detalhada de uma pessoa da história da Igreja, no próprio registro.
 *
 * Pedido do Lucas (2026-12-25): origens, livros que escreveu, onde
 * pastoreou/ensinou, ministério e morte, onde a pessoa já está na linha
 * do tempo — sem duplicar conteúdo. Morte/martírio separa evidência de
 * tradição posterior; debate nomeado, sem vender consenso.
 */

export type TimelinePersonDetailData = {
  headline?: string;
  origins?: string;
  ministry?: { place: string; role: string; period?: string }[];
  works?: { title: string; note: string; status?: string }[];
  life?: string[];
  death?: { summary: string; evidence?: string };
  traditions?: { label: string; reading: string }[];
  sources?: string[];
};

export function TimelinePersonDetail({
  detail,
  personId,
  personName,
}: {
  detail: TimelinePersonDetailData;
  personId?: string;
  personName?: string;
}) {
  const [downloading, setDownloading] = useState(false);
  const [loggedIn, setLoggedIn] = useState(false);
  const [loginHref, setLoginHref] = useState("/login?modo=cadastro");
  useEffect(() => {
    setLoggedIn(Boolean(getAccessToken()));
    setLoginHref(`/login?modo=cadastro&voltar=${encodeURIComponent(window.location.pathname + window.location.search)}`);
  }, []);
  const [downloadError, setDownloadError] = useState("");
  async function downloadContent() {
    if (!personId) return;
    setDownloading(true);
    setDownloadError("");
    try {
      await downloadApiFile(
        `/api/v1/timeline/people/${personId}/download.md`,
        `${personId}-ficha-completa.md`,
      );
    } catch (error) {
      setDownloadError(error instanceof Error ? error.message : "Não foi possível baixar a ficha.");
    } finally {
      setDownloading(false);
    }
  }
  return (
    <div className="timeline-event-detail timeline-person-detail">
      {detail.headline && <p className="timeline-event-detail-headline">{detail.headline}</p>}
      {personId && (
        <p className="timeline-event-detail-download">
          {loggedIn ? (
            <button type="button" className="era-atlas-era-action" onClick={downloadContent} disabled={downloading}>
              {downloading ? "Baixando…" : `Baixar ficha completa${personName ? ` — ${personName}` : ""} (Markdown)`}
            </button>
          ) : (
            <a className="era-atlas-era-action" href={loginHref}>
              Criar conta gratuita para baixar a ficha completa
            </a>
          )}
          {downloadError && <span role="alert"> {downloadError}</span>}
        </p>
      )}

      {detail.origins && (
        <section aria-label="Origens">
          <h4>Origens</h4>
          <p>{detail.origins}</p>
        </section>
      )}

      {detail.ministry?.length ? (
        <section aria-label="Onde pastoreou, ensinou e atuou">
          <h4>Onde pastoreou, ensinou e atuou</h4>
          {detail.ministry.map((place) => (
            <div key={`${place.place}-${place.period ?? ""}`} className="timeline-event-detail-position">
              <strong>{place.place}{place.period ? ` · ${place.period}` : ""}</strong>
              <p>{place.role}</p>
            </div>
          ))}
        </section>
      ) : null}

      {detail.life?.length ? (
        <section aria-label="Vida e ministério">
          <h4>Vida e ministério</h4>
          {detail.life.map((paragraph, index) => <p key={index}>{paragraph}</p>)}
        </section>
      ) : null}

      {detail.works?.length ? (
        <section aria-label="Livros e escritos">
          <h4>Livros e escritos</h4>
          {detail.works.map((work) => (
            <div key={work.title} className="timeline-event-detail-position">
              <strong>{work.title}{work.status ? ` — ${work.status}` : ""}</strong>
              <p>{work.note}</p>
            </div>
          ))}
        </section>
      ) : null}

      {detail.death && (
        <section aria-label="Morte">
          <h4>Morte</h4>
          <p>{detail.death.summary}</p>
          {detail.death.evidence && (
            <p className="timeline-event-detail-note"><strong>Evidência:</strong> {detail.death.evidence}</p>
          )}
        </section>
      )}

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

      {detail.sources?.length ? (
        <section aria-label="Fontes">
          <h4>Fontes</h4>
          {detail.sources.map((source) => <p key={source} className="timeline-event-detail-note">{source}</p>)}
        </section>
      ) : null}
    </div>
  );
}
