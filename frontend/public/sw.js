/**
 * Bereia offline (conservador): reler o que já foi visitado, sem prender
 * build velho e sem tocar em área privada.
 *
 * Regras:
 * - Navegação e API pública: network-first (online sempre vê o atual);
 *   o cache só entra quando a rede falha.
 * - Só cacheia páginas públicas já visitadas e GETs públicos da biblioteca,
 *   linha do tempo e atlas (lista abaixo). Admin, login, novo estudo,
 *   meus estudos, notas e qualquer outra API nunca entram no cache.
 * - Arquivos com hash (/_next/static) e ícones: cache-first.
 * - Resposta com no-store/private ou Set-Cookie nunca é guardada.
 * - Trocar CACHE_VERSION apaga os caches antigos na ativação.
 */
"use strict";

// Subir a versão a cada mudança de política: a ativação apaga os caches
// antigos (HTML velho apontando para CSS/JS com hash já apagado do build
// deixava o iPad sem estilo mesmo fechando e abrindo o app).
const CACHE_VERSION = "bereia-v3";
const PAGE_CACHE = `${CACHE_VERSION}-paginas`;
const DATA_CACHE = `${CACHE_VERSION}-dados`;
const STATIC_CACHE = `${CACHE_VERSION}-estatico`;
const KNOWN_CACHES = [PAGE_CACHE, DATA_CACHE, STATIC_CACHE];

// Páginas que podem ficar para leitura offline (já visitadas).
const CACHEABLE_PAGE = /^\/(biblioteca|atlas|linha-do-tempo)?$|^\/estudo\/\d+$/;
// API pública: estudos publicados, imagens/mapas públicos, cronologia, atlas.
// Fora daqui (my-studies, my-notes, admin, auth, editorial...) nunca cacheia.
const CACHEABLE_API = [
  /^\/api\/v1\/library\/studies$/,
  /^\/api\/v1\/library\/studies\/\d+$/,
  /^\/api\/v1\/library\/studies\/\d+\/(images|maps)$/,
  /^\/api\/v1\/library\/(images|maps)\/[^/]+$/,
  /^\/api\/v1\/timeline$/,
  /^\/api\/v1\/geography\/atlas\/eras(\/[^/]+)?$/,
];

const BereiaCachePolicy = {
  CACHE_VERSION,
  isCacheablePage(pathname) {
    return CACHEABLE_PAGE.test(pathname);
  },
  isCacheableApi(pathname) {
    return CACHEABLE_API.some((pattern) => pattern.test(pathname));
  },
  isStaticAsset(pathname) {
    return pathname.startsWith("/_next/static/")
      || pathname.startsWith("/icons/")
      || pathname.startsWith("/illustrations/")
      || pathname.startsWith("/maps/")
      || pathname === "/icon.svg"
      || pathname === "/manifest.webmanifest";
  },
  isPrivatePath(pathname) {
    return pathname.startsWith("/admin")
      || pathname.startsWith("/login")
      || pathname.startsWith("/novo-estudo")
      || (pathname.startsWith("/api/") && !this.isCacheableApi(pathname));
  },
};

if (typeof module !== "undefined" && module.exports) {
  module.exports = BereiaCachePolicy;
}

function responseIsStorable(response) {
  if (!response || response.status !== 200) return false;
  if (response.headers.has("set-cookie")) return false;
  const control = (response.headers.get("cache-control") || "").toLowerCase();
  return !control.includes("no-store") && !control.includes("private");
}

async function networkFirst(request, cacheName, ignoreSearchFallback = false) {
  const cache = await caches.open(cacheName);
  try {
    // no-cache: revalidar sempre, nunca aceitar HTML velho do cache HTTP
    // do Safari (ele referencia chunks com hash que o build novo apaga).
    const response = await fetch(request.url, {
      cache: "no-cache",
      credentials: "same-origin",
    });
    if (responseIsStorable(response)) {
      cache.put(request, response.clone()).catch(() => {});
    }
    return response;
  } catch (error) {
    const cached = await cache.match(request, { ignoreSearch: false })
      || (ignoreSearchFallback ? await cache.match(request, { ignoreSearch: true }) : null);
    if (cached) return cached;
    throw error;
  }
}

async function cacheFirst(request) {
  const cache = await caches.open(STATIC_CACHE);
  const cached = await cache.match(request);
  if (cached) return cached;
  const response = await fetch(request);
  if (responseIsStorable(response)) {
    cache.put(request, response.clone()).catch(() => {});
  }
  if (response.status === 404 && new URL(request.url).pathname.startsWith("/_next/static/")) {
    // Chunk sumiu: a página veio de um build anterior. Avisar a página
    // para limpar caches e recarregar uma vez, em vez de ficar sem CSS.
    const clients = await self.clients.matchAll({ type: "window" }).catch(() => []);
    clients.forEach((client) => client.postMessage({ type: "bereia-asset-404", url: request.url }));
  }
  return response;
}

if (typeof self !== "undefined" && self.addEventListener) {
  self.addEventListener("install", (event) => {
    event.waitUntil(
      caches.open(STATIC_CACHE)
        .then((cache) => cache.addAll(["/manifest.webmanifest", "/icon.svg"]))
        .catch(() => {})
        .then(() => self.skipWaiting()),
    );
  });

  self.addEventListener("activate", (event) => {
    event.waitUntil(
      caches.keys()
        .then((keys) => Promise.all(
          keys.filter((key) => !KNOWN_CACHES.includes(key)).map((key) => caches.delete(key)),
        ))
        .then(() => self.clients.claim()),
    );
  });

  self.addEventListener("fetch", (event) => {
    const { request } = event;
    if (request.method !== "GET") return;
    const url = new URL(request.url);
    if (url.origin !== self.location.origin) return;
    const { pathname } = url;

    if (request.mode === "navigate") {
      if (!BereiaCachePolicy.isCacheablePage(pathname)) return; // rede pura
      event.respondWith(
        networkFirst(request, PAGE_CACHE, true).catch(async () => {
          const cache = await caches.open(PAGE_CACHE);
          const library = await cache.match("/biblioteca");
          if (library) return library;
          return new Response(
            "<!doctype html><html lang=\"pt-BR\"><meta charset=\"utf-8\">"
            + "<title>Bereia — sem conexão</title>"
            + "<body style=\"font-family:system-ui;padding:2rem;line-height:1.6\">"
            + "<h1>Sem conexão</h1><p>Você está offline e esta página ainda não foi "
            + "visitada neste aparelho. Estudos já abertos continuam disponíveis "
            + "pela biblioteca quando houver conexão para abri-la uma primeira vez.</p>",
            { status: 200, headers: { "Content-Type": "text/html; charset=utf-8" } },
          );
        }),
      );
      return;
    }

    if (request.headers.has("authorization")) return;
    if (BereiaCachePolicy.isCacheableApi(pathname)) {
      event.respondWith(networkFirst(request, DATA_CACHE));
      return;
    }
    if (BereiaCachePolicy.isStaticAsset(pathname)) {
      event.respondWith(cacheFirst(request));
    }
    // Todo o resto (admin, auth, APIs privadas): rede pura, sem cache.
  });
}
