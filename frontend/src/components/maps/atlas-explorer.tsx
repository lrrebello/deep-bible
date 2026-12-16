"use client";

import { useEffect, useState } from "react";
import {
  EraAtlasMap,
  fetchEraAtlasSummaries,
  type EraAtlasSummary,
} from "@/components/maps/era-atlas-map";

/** Atlas das épocas em página própria: escolher a época e ver o mapa,
 * sem precisar rolar a linha do tempo inteira. */
export function AtlasExplorer() {
  const [eras, setEras] = useState<EraAtlasSummary[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [selectedId, setSelectedId] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    fetchEraAtlasSummaries()
      .then((list) => {
        if (cancelled) return;
        setEras(list);
        // Abre na época do Novo Testamento quando existe; senão, na primeira.
        const preferred = list.find((era) => era.id === "romano-nt") ?? list[0];
        setSelectedId((current) => current ?? preferred?.id ?? null);
      })
      .catch(() => { if (!cancelled) setFailed(true); });
    return () => { cancelled = true; };
  }, []);

  const selected = eras?.find((era) => era.id === selectedId) ?? null;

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
          <div className="atlas-era-chips" role="tablist" aria-label="Épocas do atlas">
            {eras.map((era) => (
              <button
                key={era.id}
                type="button"
                role="tab"
                aria-selected={era.id === selectedId}
                className={era.id === selectedId ? "atlas-era-chip active" : "atlas-era-chip"}
                onClick={() => setSelectedId(era.id)}
              >
                {era.title}
                <small>{era.period_label}</small>
              </button>
            ))}
          </div>
          {selected && <p className="atlas-era-summary">{selected.summary}</p>}
          <EraAtlasMap eraId={selectedId} />
        </>
      )}
    </section>
  );
}
