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
 *
 * Recuperação de build velho: se um CSS/JS com hash sumir (404 depois de
 * atualizar a produção) ou um SW novo assumir o controle, limpamos os
 * caches e recarregamos uma única vez — nunca deixar o aparelho preso
 * numa página sem estilo ao fechar e abrir o app.
 */
// Manter em sincronia com CACHE_VERSION em public/sw.js.
const CACHE_VERSION = "bereia-v2";
const CACHEABLE_PAGE = /^\/(biblioteca|atlas|linha-do-tempo)?$|^\/estudo\/\d+$/;
const RECOVERY_KEY = "bereia-cache-recovery";

async function recoverFromStaleBuild() {
  try {
    const last = Number(sessionStorage.getItem(RECOVERY_KEY) || 0);
    if (Date.now() - last < 60_000) return; // uma vez por minuto, sem loop
    sessionStorage.setItem(RECOVERY_KEY, String(Date.now()));
  } catch { /* sem sessionStorage, segue mesmo assim */ }
  try {
    if ("caches" in window) {
      const keys = await caches.keys();
      await Promise.all(keys.map((key) => caches.delete(key)));
    }
    const registrations = await navigator.serviceWorker.getRegistrations();
    await Promise.all(registrations.map((registration) => registration.unregister()));
  } catch { /* recarregar já ajuda mesmo se a limpeza falhar */ }
  window.location.reload();
}

export function PwaRegister() {
  useEffect(() => {
    if (process.env.NODE_ENV !== "production") return;
    if (!("serviceWorker" in navigator)) return;

    const hadController = Boolean(navigator.serviceWorker.controller);
    const onControllerChange = () => {
      // SW novo assumiu: página e arquivos precisam ser do mesmo build.
      if (hadController) void recoverFromStaleBuild();
    };
    const onMessage = (event: MessageEvent) => {
      if (event.data?.type === "bereia-asset-404") void recoverFromStaleBuild();
    };
    const onAssetError = (event: Event) => {
      const target = event.target as (HTMLElement & { href?: string; src?: string }) | null;
      const url = target?.href || target?.src || "";
      if (url.includes("/_next/static/")) void recoverFromStaleBuild();
    };
    navigator.serviceWorker.addEventListener("controllerchange", onControllerChange);
    navigator.serviceWorker.addEventListener("message", onMessage);
    window.addEventListener("error", onAssetError, true);

    navigator.serviceWorker
      .register("/sw.js", { scope: "/", updateViaCache: "none" })
      .then(async (registration) => {
        // Procurar SW novo ao abrir e ao voltar para o app (iPad/iPhone
        // retomam o PWA sem navegar, e o navegador nem sempre confere).
        registration.update().catch(() => {});
        const onVisible = () => {
          if (document.visibilityState === "visible") registration.update().catch(() => {});
        };
        document.addEventListener("visibilitychange", onVisible);
        if (!("caches" in window)) return;
        const staticCache = await caches.open(`${CACHE_VERSION}-estatico`);
        const resources = performance.getEntriesByType("resource")
          .filter((entry) => {
            const status = (entry as PerformanceResourceTiming).responseStatus;
            return !status || status === 200;
          })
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
          const pageCache = await caches.open(`${CACHE_VERSION}-paginas`);
          await pageCache.add(window.location.href).catch(() => {});
        }
      })
      .catch(() => { /* offline é bônus: falhar aqui não quebra a leitura */ });

    return () => {
      navigator.serviceWorker.removeEventListener("controllerchange", onControllerChange);
      navigator.serviceWorker.removeEventListener("message", onMessage);
      window.removeEventListener("error", onAssetError, true);
    };
  }, []);
  return null;
}
