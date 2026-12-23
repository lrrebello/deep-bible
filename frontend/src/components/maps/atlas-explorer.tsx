"use client";

import { useEffect, useRef, useState } from "react";
import {
  EraAtlasMap,
  fetchEraAtlasSummaries,
  type EraAtlasSummary,
} from "@/components/maps/era-atlas-map";
import { readUrlParam, writeUrlParams } from "@/lib/url-state";

/** Atlas das épocas em página própria: escolher a época e ver o mapa,
 * sem precisar rolar a linha do tempo inteira. A época fica na URL
 * (?epoca=romano-nt): voltar/recarregar/compartilhar preserva a escolha. */
export function AtlasExplorer() {
  const [eras, setEras] = useState<EraAtlasSummary[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const erasRef = useRef<EraAtlasSummary[] | null>(null);

  useEffect(() => {
    let cancelled = false;
    fetchEraAtlasSummaries()
      .then((list) => {
        if (cancelled) return;
        erasRef.current = list;
        setEras(list);
        // Época da URL manda; sem ela, abre no Novo Testamento (ou na primeira).
        const fromUrl = list.find((era) => era.id === readUrlParam("epoca"));
        const preferred = fromUrl ?? list.find((era) => era.id === "romano-nt") ?? list[0];
        setSelectedId((current) => current ?? preferred?.id ?? null);
      })
      .catch(() => { if (!cancelled) setFailed(true); });
    const onPopState = () => {
      const list = erasRef.current;
      if (!list?.length) return;
      const fromUrl = list.find((era) => era.id === readUrlParam("epoca"));
      const preferred = fromUrl ?? list.find((era) => era.id === "romano-nt") ?? list[0];
      setSelectedId(preferred?.id ?? null);
    };
    window.addEventListener("popstate", onPopState);
    return () => { cancelled = true; window.removeEventListener("popstate", onPopState); };
  }, []);

  function selectEra(id: string) {
    setSelectedId(id);
    writeUrlParams({ epoca: id }, "push");
  }

  return (
    <section className="atlas-page">
      <div className="panel-heading">
        <div>
          <h2>Atlas das épocas</h2>
          <p>
            Territórios, cidades e rotas de cada período, desenhados sobre o
            relevo real. Fronteiras tracejadas e áreas prováveis marcam o que
            é reconstrução — o atlas declara a incerteza em vez de escondê-la.
          </p>
        </div>
        <span className="panel-hint">ATLAS</span>
      </div>
      {failed && <p className="notice">Não foi possível carregar o atlas agora. Tente recarregar a página.</p>}
      {!failed && eras === null && <p className="notice">Carregando o atlas…</p>}
      {eras !== null && eras.length === 0 && !failed && (
        <p className="notice">Nenhuma época de atlas disponível no momento.</p>
      )}
      {eras !== null && eras.length > 0 && (
        <>
          <div
            className="atlas-era-chips"
            role="tablist"
            aria-label="Épocas do atlas"
            onKeyDown={(event) => {
              const keys = ["ArrowRight", "ArrowLeft", "Home", "End"];
              if (!keys.includes(event.key)) return;
              event.preventDefault();
              const index = Math.max(0, eras.findIndex((era) => era.id === selectedId));
              const next = event.key === "Home" ? 0
                : event.key === "End" ? eras.length - 1
                : (index + (event.key === "ArrowRight" ? 1 : -1) + eras.length) % eras.length;
              selectEra(eras[next].id);
              document.getElementById(`atlas-era-tab-${eras[next].id}`)?.focus();
            }}
          >
            {eras.map((era) => (
              <button
                key={era.id}
                id={`atlas-era-tab-${era.id}`}
                type="button"
                role="tab"
                aria-selected={era.id === selectedId}
                tabIndex={era.id === selectedId ? 0 : -1}
                className={era.id === selectedId ? "atlas-era-chip active" : "atlas-era-chip"}
                onClick={() => selectEra(era.id)}
              >
                {era.title}
                <small>{era.period_label}</small>
              </button>
            ))}
          </div>
          {/* O resumo da época aparece uma vez só, no cabeçalho do mapa. */}
          <div role="tabpanel" aria-labelledby={selectedId ? `atlas-era-tab-${selectedId}` : undefined}>
            <EraAtlasMap
              eraId={selectedId}
              hint="Toque num território, cidade ou rota para ver os detalhes da época."
            />
          </div>
        </>
      )}
    </section>
  );
}
