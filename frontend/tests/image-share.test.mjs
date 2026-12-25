// Compartilhar/baixar imagem no iOS: nunca WebP cru (tela de arquivo
// sem volta); sempre JPEG convertido, Web Share de arquivo ou download.
import assert from "node:assert";
import { downloadImageAsJpeg, jpegFileName, shareOrDownloadImage } from "../src/lib/image-share.ts";

assert.equal(jpegFileName("Gênesis 8 — A pomba volta!"), "genesis-8-a-pomba-volta.jpg");
assert.equal(jpegFileName(""), "bereia-imagem.jpg");
assert.equal(jpegFileName(undefined), "bereia-imagem.jpg");
assert.ok(!jpegFileName("cena.webp").endsWith(".webp"));

const webp = new Blob(["webp-cru"], { type: "image/webp" });
globalThis.fetch = async (url) => {
  assert.ok(String(url).endsWith(".webp"), "busca o original servido");
  return { ok: true, status: 200, blob: async () => webp };
};
let convertedFrom = null;
const convert = async (blob) => {
  convertedFrom = blob.type;
  return new Blob(["jpeg"], { type: "image/jpeg" });
};

// Com Web Share de arquivo: compartilha JPEG, sem URL do WebP.
let shared = null;
let downloaded = null;
const result = await shareOrDownloadImage(
  { url: "/api/v1/library/images/study-37-scene-0.webp", title: "Gênesis 8" },
  {
    convert,
    nav: {
      canShare: (data) => data.files?.[0]?.type === "image/jpeg",
      share: async (data) => { shared = data; },
    },
    download: (file) => { downloaded = file; },
  },
);
assert.equal(result, "shared");
assert.equal(convertedFrom, "image/webp");
assert.equal(shared.files[0].type, "image/jpeg");
assert.equal(shared.files[0].name, "genesis-8.jpg");
assert.equal(shared.url, undefined, "nunca compartilha a URL do WebP");
assert.equal(downloaded, null);

// Sem Web Share de arquivo: baixa o JPEG convertido.
shared = null; downloaded = null;
assert.equal(
  await shareOrDownloadImage(
    { url: "/img/cena.webp", title: "Cena" },
    { convert, nav: {}, download: (file) => { downloaded = file; } },
  ),
  "downloaded",
);
assert.equal(downloaded.type, "image/jpeg");
assert.equal(downloaded.name, "cena.jpg");

// iOS recusando o share (gesto perdido na conversão): cai no download.
downloaded = null;
assert.equal(
  await shareOrDownloadImage(
    { url: "/img/cena.webp", title: "Cena" },
    {
      convert,
      nav: {
        canShare: () => true,
        share: async () => { const e = new Error("gesture"); e.name = "NotAllowedError"; throw e; },
      },
      download: (file) => { downloaded = file; },
    },
  ),
  "downloaded",
);
assert.equal(downloaded.type, "image/jpeg");

// Cancelamento do leitor não baixa nada.
downloaded = null;
assert.equal(
  await shareOrDownloadImage(
    { url: "/img/cena.webp", title: "Cena" },
    {
      convert,
      nav: {
        canShare: () => true,
        share: async () => { const e = new Error("cancel"); e.name = "AbortError"; throw e; },
      },
      download: (file) => { downloaded = file; },
    },
  ),
  "cancelled",
);
assert.equal(downloaded, null);

// Baixar direto também é JPEG convertido, nunca navegação no WebP.
downloaded = null;
await downloadImageAsJpeg(
  { url: "/img/cena.webp", title: "Arca nas águas" },
  { convert, download: (file) => { downloaded = file; } },
);
assert.equal(downloaded.type, "image/jpeg");
assert.equal(downloaded.name, "arca-nas-aguas.jpg");

console.log("image-share: ok");
