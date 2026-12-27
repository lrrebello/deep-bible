import test from "node:test"; import assert from "node:assert/strict"; import fs from "node:fs";
const css=fs.readFileSync(new URL("../src/app/globals.css",import.meta.url),"utf8");
const read=p=>fs.readFileSync(new URL(p,import.meta.url),"utf8");
test("épocas compactas em linha rolável",()=>{for(const c of [".atlas-era-chips",".genealogy-era-tabs",".calendar-chips",".timeline-period-index"])assert.ok(css.includes(c),c);assert.match(css,/flex-wrap:nowrap;overflow-x:auto/)});
test("menu mobile sobreposto e abas do estudo visíveis",()=>{assert.match(css,/\.header-nav\.open\{[^}]*position:absolute/);assert.match(css,/grid-template-columns:repeat\(4,minmax\(0,1fr\)\)/);assert.ok(!read("../src/components/study/study-view.tsx").includes("deslize a navegação"))});
test("biblioteca busca antes de continue e criar compacto",()=>{const s=read("../src/app/biblioteca/page.tsx");assert.ok(s.indexOf("library-toolbar")<s.indexOf("library-continue"));assert.ok(s.includes("library-new-compact"));assert.ok(read("../src/components/study/share-study.tsx").includes("share-icon"))});
test("inicial CTA único",()=>{const s=read("../src/app/page.tsx");assert.equal((s.match(/home-cta"/g)||[]).length,1);assert.ok(s.includes("home-cta-link"))});

test("ícone de tema visível no mobile (sem font-size:0/first-letter)",()=>{assert.ok(!css.includes(".theme-toggle::first-letter"));assert.ok(!/\.theme-toggle\{font-size:0/.test(css));assert.match(css,/\.theme-toggle-label\{display:none\}/);const t=read("../src/components/layout/theme-toggle.tsx");assert.ok(t.includes("theme-toggle-icon"));assert.ok(t.includes("<svg"));assert.ok(!t.includes("☀")&&!t.includes("☾"))});
test("ícones só-ícone sem glifo unicode frágil",()=>{for(const f of ["../src/components/study/share-study.tsx","../src/components/study/study-view.tsx"]){const s=read(f);assert.ok(!s.includes("⤴"),f);assert.ok(s.includes("share-icon"),f)}});
