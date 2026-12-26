import assert from "node:assert";
import { packRows, packAlternating, labelWidthPercent, initialTimelineScrollLeft } from "../src/lib/timeline-layout.ts";

// Eventos próximos com rótulos largos não dividem fileira.
const dense = Array.from({length: 12}, (_, i) => ({ left: i * 2, width: 14 }));
const { rows, rowCount } = packRows(dense);
for (let r = 0; r < rowCount; r++) {
  const inRow = dense.filter((_, i) => rows[i] === r).sort((a,b)=>a.left-b.left);
  for (let i = 1; i < inRow.length; i++) assert.ok(inRow[i-1].left + inRow[i-1].width <= inRow[i].left + 0.001, `sobreposição na fileira ${r}`);
}
assert.ok(rowCount >= 5, `esperava várias fileiras, veio ${rowCount}`);

// Eventos espaçados ficam todos na primeira fileira.
const sparse = packRows([{left:0,width:10},{left:30,width:10},{left:60,width:10}]);
assert.deepEqual(sparse.rows, [0,0,0]);

// Resumida: sem colisão alterna acima/abaixo nível 0; denso empilha níveis.
const altSparse = packAlternating([{left:0,width:10},{left:30,width:10},{left:60,width:10},{left:90,width:10}]);
assert.deepEqual(altSparse.placements.map(p=>p.side), ["above","below","above","below"]);
assert.ok(altSparse.placements.every(p=>p.level===0));
const altDense = packAlternating(dense.map(d=>({left:d.left, width:13})));
const bySlot = new Map();
dense.forEach((d,i)=>{ const p=altDense.placements[i]; const k=`${p.side}-${p.level}`; const arr=bySlot.get(k)||[]; arr.push(d); bySlot.set(k,arr); });
for (const [k, arr] of bySlot) { const s=[...arr].sort((a,b)=>a.left-b.left); for(let i=1;i<s.length;i++) assert.ok(s[i-1].left+13<=s[i].left+0.001, `sobreposição em ${k}`); }
assert.ok(altDense.aboveLevels + altDense.belowLevels > 2);

assert.ok(labelWidthPercent("x".repeat(40), 860, 4.6, 14, 145) <= 145/860*100 + 0.001);
console.log("timeline-layout: ok", {rowCount, above: altDense.aboveLevels, below: altDense.belowLevels});

// Calibragem inicial: centro ao lado do rótulo fixo, sem cortar "Registros".
// iPhone: contêiner 356px, rótulo 137px, cursor em ~706px do conteúdo.
const iphone = initialTimelineScrollLeft({ markerCenterPx: 706, containerWidthPx: 356, labelWidthPx: 137, maxScrollLeftPx: 694 });
assert.equal(iphone, 706 - (137 + (356 - 137) / 2));
assert.ok(iphone < 694, "não pode rolar até o fim à toa");
// Marco no começo: não rola (rótulos inteiros à vista).
assert.equal(initialTimelineScrollLeft({ markerCenterPx: 200, containerWidthPx: 356, labelWidthPx: 137, maxScrollLeftPx: 694 }), 0);
// Desktop largo, gráfico cabe: nunca rola.
assert.equal(initialTimelineScrollLeft({ markerCenterPx: 944, containerWidthPx: 1406, labelWidthPx: 180, maxScrollLeftPx: 0 }), 0);
// Marco no fim: para no máximo, sem passar do conteúdo.
assert.equal(initialTimelineScrollLeft({ markerCenterPx: 1040, containerWidthPx: 356, labelWidthPx: 137, maxScrollLeftPx: 694 }), 694);
console.log("timeline-calibragem-inicial: ok", { iphone: Math.round(iphone) });
