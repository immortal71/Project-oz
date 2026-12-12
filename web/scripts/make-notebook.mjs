// node scripts/make-notebook.mjs : the open research notebook on the desk -> objects/research_notebook/
// Own work. Every fact written on the pages comes from CONTENT.md.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';
import { Document, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { EXTTextureWebP } from '@gltf-transform/extensions';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const PAGE_W = 0.13, PAGE_D = 0.185;              // one page in metres
const W = 1440, H = 1024;                          // the two-page spread in pixels

const ink = '#23324f', red = '#a8442e';
const hand = 'font-family="Ink Free, Segoe Print, cursive"';
const text = (x, y, s, size = 40, fill = ink, extra = '') => `<text x="${x}" y="${y}" font-size="${size}" fill="${fill}" ${hand} ${extra}>${s}</text>`;
const rules = Array.from({ length: 17 }, (_, i) => `<path d="M40 ${170 + i * 48} H680 M760 ${170 + i * 48} H1400" stroke="#b9c6d8" stroke-width="2"/>`).join('');

// a neuron: soma, dendrites, axon
const neuron = `<g stroke="${ink}" stroke-width="5" fill="none" stroke-linecap="round">
  <circle cx="230" cy="400" r="52"/><circle cx="222" cy="394" r="14" fill="${ink}"/>
  <path d="M192 366 C160 330 140 320 100 300 M140 322 C128 290 135 270 130 245 M188 428 C150 455 130 480 90 490 M135 468 C125 500 135 520 125 545 M235 348 C235 310 260 290 255 250 M253 290 C275 270 295 272 310 250"/>
  <path d="M282 408 C360 420 420 390 500 415 S590 430 610 405 M610 405 L650 375 M610 405 L655 418 M610 405 L635 450"/></g>`;
// a voltage trace with two spikes
const trace = `<path d="M790 640 H880 L905 628 L920 420 L940 690 L965 645 H1080 L1105 632 L1120 430 L1140 688 L1165 642 H1360" stroke="${red}" stroke-width="5" fill="none" stroke-linejoin="round"/>
  <path d="M780 390 V720 H1380" stroke="${ink}" stroke-width="3" fill="none"/>`;

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">
  <rect width="${W}" height="${H}" fill="#f3eee1"/>${rules}
  <path d="M110 0 V${H} M830 0 V${H}" stroke="#d99a8c" stroke-width="2"/>
  ${text(130, 110, 'Bioelectric state of cancer tissue?', 40)}
  ${neuron}
  ${text(130, 650, 'ion-channel transcripts', 40)}
  ${text(130, 700, '→ membrane potential proxy', 40)}
  ${text(130, 790, 'kidney positive control', 40)}
  ${text(130, 850, 'z = +8.3', 56, red)}
  ${text(860, 110, 'test vs measured voltage', 46)}
  ${text(860, 200, 'Patch-seq neurons: n = 1,328', 42)}
  ${text(790, 372, 'V (mV)', 34)}
  ${trace}
  ${text(860, 810, 'transcriptome → cell type', 40)}
  ${text(860, 870, 'NOT resting potential', 48, red)}
  <path d="M860 888 C960 902 1100 880 1270 896" stroke="${red}" stroke-width="4" fill="none"/>
  <rect x="716" width="8" height="${H}" fill="#8b8270" opacity=".35"/>
</svg>`;

const png = await sharp(Buffer.from(svg)).png().toBuffer();
const webp = await sharp(png).webp({ quality: 90 }).toBuffer();

const doc = new Document();
doc.createExtension(EXTTextureWebP).setRequired(true);
const buffer = doc.createBuffer();
const material = (name, color, rough = 0.85) => doc.createMaterial(name).setBaseColorFactor([...color, 1]).setRoughnessFactor(rough).setMetallicFactor(0);
const paper = material('M_notebook_page', [0.72, 0.71, 0.69], 0.9).setBaseColorTexture(doc.createTexture('spread').setImage(webp).setMimeType('image/webp')).setDoubleSided(true);
const edge = material('M_notebook_edge', [0.78, 0.74, 0.64]);
const cover = material('M_notebook_cover', [0.018, 0.022, 0.035], 0.55);
const pen = material('M_notebook_pen', [0.012, 0.012, 0.014], 0.3);
const acc = (type, array) => doc.createAccessor().setType(type).setArray(array).setBuffer(buffer);
const mesh = (name, mat, pos, nrm, uv, idx) => {
  const prim = doc.createPrimitive().setMaterial(mat).setAttribute('POSITION', acc('VEC3', new Float32Array(pos))).setAttribute('NORMAL', acc('VEC3', new Float32Array(nrm)))
    .setIndices(acc('SCALAR', new Uint16Array(idx)));
  if (uv) prim.setAttribute('TEXCOORD_0', acc('VEC2', new Float32Array(uv)));
  return doc.createNode(name).setMesh(doc.createMesh(name).addPrimitive(prim));
};
const scene = doc.createScene();

// the two pages rise from the gutter and fall towards the outer edges
const lift = (t) => 0.006 + 0.0085 * Math.sin(Math.min(1, t * 1.6) * Math.PI / 2) * (1 - 0.45 * t);
for (const side of [-1, 1]) {
  const N = 24, pos = [], nrm = [], uv = [], idx = [], e = [], en = [], ei = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N, x = side * t * PAGE_W, y = lift(t), slope = (lift(Math.min(1, t + 0.01)) - lift(Math.max(0, t - 0.01))) / (0.02 * PAGE_W) * side;
    const len = Math.hypot(slope, 1);
    for (const z of [-PAGE_D / 2, PAGE_D / 2]) {
      pos.push(x, y, z); nrm.push(-slope / len, 1 / len, 0);
      uv.push(0.5 + side * t * 0.5, z / PAGE_D + 0.5);
    }
    e.push(x, y, PAGE_D / 2, x, 0.004, PAGE_D / 2); en.push(0, 0, 1, 0, 0, 1);       // near edge of the page block
  }
  for (let i = 0; i < N; i++) {
    const a = i * 2;
    if (side > 0) { idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); ei.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); }
    else { idx.push(a, a + 2, a + 1, a + 2, a + 3, a + 1); ei.push(a, a + 2, a + 1, a + 2, a + 3, a + 1); }
  }
  scene.addChild(mesh(`obj_notebook_page_${side < 0 ? 'left' : 'right'}`, paper, pos, nrm, uv, idx));
  scene.addChild(mesh(`obj_notebook_edge_${side < 0 ? 'left' : 'right'}`, edge, e, en, null, ei));
}

function box(name, mat, [w, h, d], [cx, cy, cz]) {
  const pos = [], nrm = [], idx = [];
  const faces = [[[1, 0, 0], [0, 0, -1], [0, 1, 0]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [[0, 1, 0], [1, 0, 0], [0, 0, -1]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [-1, 0, 0], [0, 1, 0]]];
  faces.forEach(([n, u, v], f) => {
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      pos.push(...[0, 1, 2].map((k) => [cx, cy, cz][k] + (n[k] + a * u[k] + b * v[k]) * [w, h, d][k] / 2));
      nrm.push(...n);
    }
    idx.push(f * 4, f * 4 + 1, f * 4 + 2, f * 4, f * 4 + 2, f * 4 + 3);
  });
  return mesh(name, mat, pos, nrm, null, idx);
}
scene.addChild(box('obj_notebook_cover', cover, [PAGE_W * 2 + 0.012, 0.004, PAGE_D + 0.012], [0, 0.002, 0]));
scene.addChild(box('obj_notebook_pen', pen, [0.008, 0.008, 0.14], [PAGE_W + 0.022, 0.004, 0.005]));

const dir = path.join(ROOT, 'objects', 'research_notebook');
fs.mkdirSync(dir, { recursive: true });
await new NodeIO().registerExtensions(ALL_EXTENSIONS).write(path.join(dir, 'research_notebook.glb'), doc);
fs.writeFileSync(path.join(dir, 'SOURCES.md'), '# Sources: research notebook\n\nOwn work, built by `web/scripts/make-notebook.mjs`. Facts on the pages are from CONTENT.md.\n');
await sharp(png).toFile(path.join(process.env.PREVIEW || dir, 'preview_pages.png'));
console.log('research_notebook ok');
