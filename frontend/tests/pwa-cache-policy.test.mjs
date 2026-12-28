// Política de cache do service worker (public/sw.js): offline só do
// público já visitado; admin/auth/meus estudos nunca entram.
import { createRequire } from "node:module";
import assert from "node:assert/strict";

const require = createRequire(import.meta.url);
const policy = require("../public/sw.js");

for (const path of ["/", "/biblioteca", "/atlas", "/linha-do-tempo", "/estudo/23"]) {
  assert.equal(policy.isCacheablePage(path), true, path);
}
for (const path of ["/admin/editorial", "/login", "/novo-estudo"]) {
  assert.equal(policy.isCacheablePage(path), false, path);
  assert.equal(policy.isPrivatePath(path), true, path);
}
assert.equal(policy.isCacheablePage("/estudo/abc"), false);
for (const path of [
  "/api/v1/library/studies",
  "/api/v1/library/studies/23",
  "/api/v1/library/studies/23/images",
  "/api/v1/library/studies/23/maps",
  "/api/v1/library/images/cena.png",
  "/api/v1/library/maps/mapa.png",
  "/api/v1/timeline",
  "/api/v1/geography/atlas/eras",
  "/api/v1/geography/atlas/eras/romano-nt",
]) {
  assert.equal(policy.isCacheableApi(path), true, path);
}
for (const path of [
  "/api/v1/library/my-studies",
  "/api/v1/library/my-studies/23",
  "/api/v1/library/my-notes",
  "/api/v1/library/studies/23/kids-story.pdf",
  "/api/v1/library/studies/23/share-image.png",
  "/api/v1/library/studies/23/passage-text",
  "/api/v1/admin/images/studies/23",
  "/api/v1/auth/me",
  "/api/v1/editorial/queue",
  "/api/v1/bible/catalog",
]) {
  assert.equal(policy.isCacheableApi(path), false, path);
  assert.equal(policy.isPrivatePath(path), true, path);
}
assert.equal(policy.isStaticAsset("/_next/static/chunks/app.js"), true);
assert.equal(policy.isStaticAsset("/icons/icon-192.png"), true);
console.log("pwa-cache-policy: ok");

// Regressão iPad sem CSS após update (2026-12-27): HTML velho em cache
// apontando para chunk com hash apagado pelo build novo.
import { readFileSync } from "node:fs";
const swSource = readFileSync(new URL("../public/sw.js", import.meta.url), "utf8");
const registerSource = readFileSync(new URL("../src/components/pwa-register.tsx", import.meta.url), "utf8");
const configSource = readFileSync(new URL("../next.config.ts", import.meta.url), "utf8");
const updaterSource = readFileSync(new URL("../../atualizar-producao.sh", import.meta.url), "utf8");

assert.ok(swSource.includes('request.headers.has("authorization")'));
assert.notEqual(policy.CACHE_VERSION, "bereia-v1", "versão do cache precisa subir para purgar HTML velho");
assert.ok(registerSource.includes(`"${policy.CACHE_VERSION}"`), "pwa-register e sw.js na mesma versão de cache");
assert.ok(swSource.includes('cache: "no-cache"'), "network-first revalida, sem HTML velho do cache HTTP");
assert.ok(swSource.includes("bereia-asset-404"), "SW avisa a página quando um chunk some");
assert.ok(registerSource.includes("bereia-asset-404"), "página recupera de chunk 404");
assert.ok(registerSource.includes("controllerchange"), "SW novo assumindo recarrega para casar página e arquivos");
assert.ok(registerSource.includes("registration.update()"), "procura SW novo ao abrir/voltar ao app");
assert.ok(configSource.includes("private, no-cache, must-revalidate"), "HTML sempre revalidado");
assert.ok(configSource.includes("max-age=31536000, immutable"), "chunk com hash imutável");
assert.ok(configSource.includes('source: "/sw.js"'), "sw.js nunca vem de cache velho");
assert.ok(updaterSource.includes("STATIC_STASH"), "atualizador preserva chunks do build anterior");
assert.ok(updaterSource.includes("CSS do build atual"), "saúde confere o CSS referenciado pelo HTML");
console.log("pwa-cache-policy regressão iPad sem CSS: ok");
