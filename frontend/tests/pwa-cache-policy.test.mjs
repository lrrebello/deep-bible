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
  "/api/v1/library/studies/23/passage-text",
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
