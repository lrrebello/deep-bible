import test from "node:test"; import assert from "node:assert/strict"; import fs from "node:fs";
const css=fs.readFileSync(new URL("../src/app/globals.css",import.meta.url),"utf8");
const read=p=>fs.readFileSync(new URL(p,import.meta.url),"utf8");
test("épocas compactas em linha rolável",()=>{for(const c of [".atlas-era-chips",".genealogy-era-tabs",".calendar-chips",".timeline-period-index"])assert.ok(css.includes(c),c);assert.match(css,/flex-wrap:nowrap;overflow-x:auto/)});
test("menu mobile sobreposto e abas do estudo visíveis",()=>{assert.match(css,/\.header-nav\.open\{[^}]*position:absolute/);assert.match(css,/grid-template-columns:repeat\(4,minmax\(0,1fr\)\)/);assert.ok(!read("../src/components/study/study-view.tsx").includes("deslize a navegação"))});
test("biblioteca busca antes de continue e criar compacto",()=>{const s=read("../src/app/biblioteca/page.tsx");assert.ok(s.indexOf("library-toolbar")<s.indexOf("library-continue"));assert.ok(s.includes("library-new-compact"));assert.ok(read("../src/components/study/share-study.tsx").includes("⤴"))});
test("inicial CTA único",()=>{const s=read("../src/app/page.tsx");assert.equal((s.match(/home-cta"/g)||[]).length,1);assert.ok(s.includes("home-cta-link"))});
