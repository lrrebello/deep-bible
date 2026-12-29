import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";

const read = (p) => fs.readFileSync(new URL(p, import.meta.url), "utf8");

test("página Sobre assina o responsável e traz o contato", () => {
  const page = read("../src/app/sobre/page.tsx");
  assert.ok(page.includes("Lucas Rebello"));
  assert.ok(page.includes("Responsável pelo Bereia"));
  assert.ok(page.includes("bereiaapp@gmail.com"));
  assert.ok(page.includes("mailto:"));
  assert.ok(page.includes("Contato e correções"));
});

test("método e política editorial estão declarados, com IA sem disfarce", () => {
  const page = read("../src/app/sobre/page.tsx");
  assert.ok(page.includes("Como cada estudo é feito"));
  assert.ok(page.includes("gerados com ajuda de inteligência"));
  assert.ok(page.includes("revisão editorial humana antes de qualquer publicação"));
  assert.ok(page.includes("Política editorial"));
  assert.ok(page.includes("Tradição primeiro, academia nomeada"));
  assert.ok(page.includes("Citação só verificável"));
  assert.ok(page.includes("Não substitui a leitura do próprio texto bíblico"));
});

test("assinatura não expõe família, endereço nem rotina", () => {
  const page = read("../src/app/sobre/page.tsx").toLowerCase();
  for (const termo of ["esposa", "filho", "filha", "aveiro", "caminhão", "caminhao", "estrada", "assembleia de deus"]) {
    assert.ok(!page.includes(termo), `página Sobre não deve mencionar: ${termo}`);
  }
});

test("Sobre é alcançável pelo menu e pelo rodapé da inicial", () => {
  const header = read("../src/components/layout/app-header.tsx");
  assert.ok(header.includes('href="/sobre"'));
  assert.ok(header.includes(">Sobre</Link>"));
  const home = read("../src/app/page.tsx");
  assert.ok(home.includes('href="/sobre"'));
  assert.ok(home.includes("Sobre, responsável e contato"));
});
