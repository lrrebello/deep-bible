"use client";

import { useEffect } from "react";

/**
 * Registra o service worker do offline conservador (public/sw.js):
 * network-first para páginas/API pública já visitadas, sem cache de
 * admin/auth. Só em produção — em desenvolvimento o SW atrapalharia o
 * recarregamento a cada mudança.
 *
 * Na primeira visita o SW ainda não controla a página, então os arquivos
 * dela não passam pelo cache dele. Depois do registro, guardamos a
 * página pública atual e os estáticos já carregados: "já lido" vale
 * desde a primeira leitura, não só da segunda.
 */
const CACHEABLE_PAGE = /^\/(biblioteca|atlas|linha-do-tempo)?$|^\/estudo\/\d+$/;

export function PwaRegister() {
  useEffect(() => {
    if (process.env.NODE_ENV !== "production") return;
    if (!("serviceWorker" in navigator)) return;
    navigator.serviceWorker
      .register("/sw.js", { scope: "/", updateViaCache: "none" })
      .then(async () => {
        if (!("caches" in window)) return;
        const staticCache = await caches.open("bereia-v1-estatico");
        const resources = performance.getEntriesByType("resource")
          .map((entry) => entry.name)
          .filter((name) => {
            try {
              const url = new URL(name);
              return url.origin === window.location.origin
                && (url.pathname.startsWith("/_next/static/")
                  || url.pathname.startsWith("/icons/")
                  || url.pathname.startsWith("/illustrations/")
                  || url.pathname.startsWith("/maps/"));
            } catch { return false; }
          });
        await Promise.all(resources.map((name) => staticCache.add(name).catch(() => {})));
        if (CACHEABLE_PAGE.test(window.location.pathname)) {
          const pageCache = await caches.open("bereia-v1-paginas");
          await pageCache.add(window.location.href).catch(() => {});
        }
      })
      .catch(() => { /* offline é bônus: falhar aqui não quebra a leitura */ });
  }, []);
  return null;
}
