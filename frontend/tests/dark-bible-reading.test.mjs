import assert from "node:assert";
import { readFileSync } from "node:fs";

const css = readFileSync(new URL("../src/app/globals.css", import.meta.url), "utf8");

// Última cor declarada para o seletor no tema escuro (o bloco de correção
// vem por último e vence as regras claras de mesma especificidade).
function darkColor(selector) {
  const escaped = selector.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const matches = [...css.matchAll(new RegExp(`:root\\[data-theme="dark"\\]\\s+${escaped}\\s*\\{([^}]*)\\}`, "g"))];
  assert.ok(matches.length, `sem regra escura para ${selector}`);
  const color = matches.at(-1)[1].match(/color:\s*(#[0-9a-f]{6})/i);
  assert.ok(color, `sem cor em ${selector}`);
  return color[1];
}

function luminance(hex) {
  const channel = (v) => { const s = v / 255; return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4; };
  const [r, g, b] = [1, 3, 5].map((i) => channel(parseInt(hex.slice(i, i + 2), 16)));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
function contrast(a, b) {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
}

// Fundo escuro do leitor bíblico (.bible-reading no tema escuro).
const readingBg = "#202922";
for (const selector of [".bible-reading-heading h4", ".bible-reading-heading p",
  ".bible-chapter h5", ".bible-verses", ".bible-verses sup", ".bible-copyright"]) {
  const ratio = contrast(darkColor(selector), readingBg);
  assert.ok(ratio >= 4.5, `${selector} contraste ${ratio.toFixed(2)} < 4.5 no escuro`);
}
// Vizinhas do mesmo fluxo, sobre o fundo escuro da página/painel.
for (const selector of [".bible-license", ".selection-footer p", ".selected-passages li button"]) {
  const ratio = contrast(darkColor(selector), "#171d19");
  assert.ok(ratio >= 4.5, `${selector} contraste ${ratio.toFixed(2)} < 4.5 no escuro`);
}
console.log("dark-bible-reading: ok");
