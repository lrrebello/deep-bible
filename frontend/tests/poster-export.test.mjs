import assert from "node:assert";
import { readFileSync } from "node:fs";
import { fitPosterText } from "../src/lib/poster-text.ts";
import { canExportStudy } from "../src/lib/export-access.ts";

// Gênesis 12 adulto (2026-12-27): campo longo não vira fragmento com "…".
const long = "Deus chama Abrão para sair da sua terra e promete fazer dele uma grande nação, abençoá-lo e engrandecer o seu nome para que ele seja uma bênção para todas as famílias da terra. Depois a família parte de Harã e atravessa Canaã até Siquém.";
const fitted = fitPosterText(long, 120);
assert.ok(!fitted.includes("…") && !fitted.endsWith("..."), fitted);
assert.ok(fitted.endsWith("terra."), fitted);
// Primeira frase sozinha já passa do alvo: entra inteira, sem corte.
const one = fitPosterText(long.split(". ")[0] + ".", 60);
assert.ok(one.endsWith("terra.") && !one.includes("…"), one);
// Reticências vindas do gerador não vão para a tela.
assert.equal(fitPosterText("Deus chama e promete cuidar…", 340), "Deus chama e promete cuidar");
assert.equal(fitPosterText("Texto curto.", 340), "Texto curto.");

// Exportação é administrativa: só editor_admin/superadmin aprovados.
assert.equal(canExportStudy({ approval_status: "approved", roles: ["superadmin"] }), true);
assert.equal(canExportStudy({ approval_status: "approved", roles: ["editor_admin"] }), true);
for (const roles of [["reader"], ["contributor"], ["reviewer"], ["user"], []]) {
  assert.equal(canExportStudy({ approval_status: "approved", roles }), false, roles.join());
}
assert.equal(canExportStudy({ approval_status: "pending", roles: ["superadmin"] }), false);
assert.equal(canExportStudy(null), false);

// Tela: seção só com canExport, botão "Baixar em PDF" sem citar Kids,
// link e botão na mesma fileira/padrão.
const view = readFileSync(new URL("../src/components/study/study-view.tsx", import.meta.url), "utf8");
assert.ok(view.includes("{canExport && result.status === \"published\""), "seção de exportação sem trava administrativa");
assert.ok(view.includes('"Baixar em PDF"'), "botão de baixar sem o rótulo pedido");
assert.ok(!view.includes("História Kids (PDF)"), "rótulo antigo com Kids ainda na tela");
assert.ok(view.includes("study-actions-kids-actions"), "botões fora da fileira padrão");
const css = readFileSync(new URL("../src/app/globals.css", import.meta.url), "utf8");
assert.ok(css.includes(".study-actions-kids-actions .study-export-button"), "sem padrão comum para link e botão");
console.log("poster-export: ok");
