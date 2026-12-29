import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";

const read = (p) => fs.readFileSync(new URL(p, import.meta.url), "utf8");

test("visitante vê convite no lugar do estudo completo e dos downloads", () => {
  const view = read("../src/components/study/study-view.tsx");
  assert.ok(view.includes("full_study_locked"));
  assert.ok(view.includes("Criar conta gratuita"));
  assert.ok(view.includes("Já tenho conta · Entrar"));
  assert.ok(view.includes("canDownload={!fullStudyLocked}"));
  assert.ok(view.includes("{!fullStudyLocked && <PassageText"));
  // Compartilhar o link continua público; baixar a imagem, não.
  const share = read("../src/components/study/share-study.tsx");
  assert.ok(share.includes("canDownload"));
  assert.ok(share.includes("WhatsApp"));
  const lightbox = read("../src/components/study/image-lightbox.tsx");
  assert.ok(lightbox.includes("Entrar para baixar"));
});

test("convite volta ao estudo e cadastro abre direto", () => {
  const view = read("../src/components/study/study-view.tsx");
  assert.ok(view.includes("/login?modo=cadastro&voltar="));
  const login = read("../src/app/login/page.tsx");
  assert.ok(login.includes('params.get("modo") === "cadastro"'));
  // Conta pendente já lê tudo: sem tela morta depois de cadastrar.
  assert.ok(!login.includes('approval_status === "pending"'));
});

test("inicial promete vitrine sem conta e completo com conta", () => {
  const home = read("../src/app/page.tsx");
  assert.ok(home.includes("infográfico ilustrado e as abas"));
  assert.ok(home.includes("conta gratuita"));
});

test("ler a passagem publicado leva o login na chamada", () => {
  // Regressão Gênesis 14: endpoint exige leitor logado, mas a tela
  // buscava com fetch cru e recebia 401 mesmo logado.
  const passage = read("../src/components/study/passage-text.tsx");
  assert.ok(passage.includes("await apiFetch(path)"));
  assert.ok(!passage.includes("fetch(resolveApiUrl"));
});
