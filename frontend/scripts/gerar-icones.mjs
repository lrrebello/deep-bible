// Gera os PNGs do ícone do Bereia (apple-touch-icon e manifest PWA) a partir
// do desenho de public/icon.svg, só com módulos do Node — sem dependências.
// Roda via prebuild/predev; os PNGs são artefatos locais (gitignored), porque
// o canal de publicação do repositório só transporta arquivos de texto.
import { deflateSync } from "node:zlib";
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const outDir = join(dirname(fileURLToPath(import.meta.url)), "..", "public", "icons");
mkdirSync(outDir, { recursive: true });

const CRC_TABLE = Array.from({ length: 256 }, (_, n) => {
  let c = n;
  for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  return c >>> 0;
});
function crc32(buf) {
  let c = 0xffffffff;
  for (const byte of buf) c = CRC_TABLE[(c ^ byte) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}
function chunk(type, data) {
  const len = Buffer.alloc(4); len.writeUInt32BE(data.length);
  const body = Buffer.concat([Buffer.from(type, "ascii"), data]);
  const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(body));
  return Buffer.concat([len, body, crc]);
}
function encodePng(size, rgba) {
  const raw = Buffer.alloc(size * (size * 4 + 1));
  for (let y = 0; y < size; y++) {
    raw[y * (size * 4 + 1)] = 0;
    rgba.copy(raw, y * (size * 4 + 1) + 1, y * size * 4, (y + 1) * size * 4);
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(size, 0); ihdr.writeUInt32BE(size, 4);
  ihdr[8] = 8; ihdr[9] = 6; // 8 bits, RGBA
  return Buffer.concat([
    Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
    chunk("IHDR", ihdr), chunk("IDAT", deflateSync(raw)), chunk("IEND", Buffer.alloc(0)),
  ]);
}

// Desenho em coordenadas 512x512 (mesmo do icon.svg), amostrado com
// supersampling 2x para bordas suaves.
const GREEN = [30, 51, 40], GOLD = [201, 151, 63], CREAM = [243, 234, 214],
  BROWN = [138, 106, 47], SAGE = [125, 145, 126], STAR = [227, 180, 92];
function inPolygon(x, y, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [xi, yi] = pts[i], [xj, yj] = pts[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}
const BOOK = [[256,168],[222,142],[178,134],[132,138],[132,334],[178,330],[222,338],[256,364],[290,338],[334,330],[380,334],[380,138],[334,134],[290,142]];
const STAR_PTS = [[256,84],[266,110],[292,120],[266,130],[256,156],[246,130],[220,120],[246,110]];
const LINES = [
  [160,188,228,200],[160,228,228,240],[160,268,228,280],
  [284,200,352,188],[284,240,352,228],[284,280,352,268],
];
function distToSegment(x, y, [x1, y1, x2, y2]) {
  const dx = x2 - x1, dy = y2 - y1;
  const t = Math.max(0, Math.min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)));
  return Math.hypot(x - (x1 + t * dx), y - (y1 + t * dy));
}
function sample(x, y, maskable) {
  // Fundo: quadrado arredondado (ou sangria total no maskable).
  const r = 112, cx = Math.max(r, Math.min(512 - r, x)), cy = Math.max(r, Math.min(512 - r, y));
  if (!maskable && Math.hypot(x - cx, y - cy) > r) return null;
  let color = GREEN;
  const dCenter = Math.hypot(x - 256, y - 256);
  if (Math.abs(dCenter - 196) <= 5) color = GOLD;
  if (inPolygon(x, y, BOOK)) color = CREAM;
  if (Math.abs(x - 256) <= 5 && y >= 168 && y <= 364) color = BROWN;
  for (const line of LINES) if (distToSegment(x, y, line) <= 5.5) color = SAGE;
  if (inPolygon(x, y, STAR_PTS)) color = STAR;
  return color;
}
function render(size, maskable = false) {
  const rgba = Buffer.alloc(size * size * 4);
  const scale = 512 / size, SS = 2;
  for (let py = 0; py < size; py++) for (let px = 0; px < size; px++) {
    let r = 0, g = 0, b = 0, a = 0;
    for (let sy = 0; sy < SS; sy++) for (let sx = 0; sx < SS; sx++) {
      const c = sample((px + (sx + 0.5) / SS) * scale, (py + (sy + 0.5) / SS) * scale, maskable);
      if (c) { r += c[0]; g += c[1]; b += c[2]; a++; }
    }
    const i = (py * size + px) * 4, n = SS * SS;
    rgba[i] = a ? Math.round(r / a) : 0;
    rgba[i + 1] = a ? Math.round(g / a) : 0;
    rgba[i + 2] = a ? Math.round(b / a) : 0;
    rgba[i + 3] = Math.round((a / n) * 255);
  }
  return encodePng(size, rgba);
}

for (const [name, size, maskable] of [
  ["apple-touch-icon.png", 180, false],
  ["icon-192.png", 192, false],
  ["icon-512.png", 512, false],
  ["icon-maskable-512.png", 512, true],
]) {
  writeFileSync(join(outDir, name), render(size, maskable));
  console.log(`ícone gerado: public/icons/${name}`);
}
