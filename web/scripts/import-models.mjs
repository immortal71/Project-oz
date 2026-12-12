// node scripts/import-models.mjs : assets_in/<name>/model.glb -> objects/<out>/<out>.glb
// Scales to real size, puts the origin at bottom-centre, faces the model the way the room expects and retints it.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';
import { NodeIO, getBounds } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, weld, simplify, textureCompress } from '@gltf-transform/functions';
import { MeshoptSimplifier } from 'meshoptimizer';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const load = (name) => io.read(path.join(ROOT, 'assets_in', name, 'model.glb'));
const quatY = (deg) => [0, Math.sin((deg * Math.PI) / 360), 0, Math.cos((deg * Math.PI) / 360)];
const quatX = (deg) => [Math.sin((deg * Math.PI) / 360), 0, 0, Math.cos((deg * Math.PI) / 360)];

// wrap the scene as  root(tilt) > offset(centre on the floor) > turn(rotate + scale) > original nodes
async function place(doc, out, { turn = [0, 0, 0, 1], size, tilt = [0, 0, 0, 1] }) {
  const scene = doc.getRoot().getDefaultScene() || doc.getRoot().listScenes()[0];
  const inner = doc.createNode(`obj_${out}_turn`).setRotation(turn);
  for (const c of scene.listChildren()) { scene.removeChild(c); inner.addChild(c); }
  const offset = doc.createNode(`obj_${out}_offset`).addChild(inner);
  const root = doc.createNode(`obj_${out}`).addChild(offset);
  scene.addChild(root);
  let b = getBounds(scene);
  const scale = size(b.max.map((v, i) => v - b.min[i]));
  // scale sits above the rotation so it applies to room axes (x = width, y = height, z = depth)
  offset.setScale(scale);
  b = getBounds(scene);
  offset.setTranslation([-(b.min[0] + b.max[0]) / 2, -b.min[1], -(b.min[2] + b.max[2]) / 2]);
  root.setRotation(tilt);
  b = getBounds(scene);
  return b.max.map((v, i) => +(v - b.min[i]).toFixed(3));
}

async function editPixels(texture, fn) {
  const { data, info } = await sharp(Buffer.from(texture.getImage())).removeAlpha().raw().toBuffer({ resolveWithObject: true });
  for (let i = 0; i < data.length; i += 3) fn(data, i);
  texture.setImage(await sharp(data, { raw: info }).png().toBuffer()).setMimeType('image/png');
}

async function save(doc, out, dims) {
  await doc.transform(dedup(), prune(), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024], quality: 88 }));
  const dir = path.join(ROOT, 'objects', out);
  fs.mkdirSync(dir, { recursive: true });
  await io.write(path.join(dir, `${out}.glb`), doc);
  console.log(out.padEnd(14), 'w/h/d (m)', dims.join(' x '), ` ${(fs.statSync(path.join(dir, `${out}.glb`)).size / 1e6).toFixed(2)} MB`);
}

// ---- wardrobe: 1.0 w x 2.0 h x 0.55 d, warm walnut, bronze trim instead of bright grey
{
  const doc = await load('wardrobe');
  const m = doc.getRoot().listMaterials()[0];
  await editPixels(m.getBaseColorTexture(), (d, i) => {
    const r = d[i], g = d[i + 1], b = d[i + 2], max = Math.max(r, g, b), min = Math.min(r, g, b);
    if (max > 100 && max - min < 30) { d[i] = max * 0.40; d[i + 1] = max * 0.30; d[i + 2] = max * 0.19; }
    else { d[i] = Math.min(255, r * 1.75); d[i + 1] = Math.min(255, g * 1.65); d[i + 2] = Math.min(255, b * 1.55); }
  });
  // glTF packs roughness in G: lift the glossy wood to a satin finish
  await editPixels(m.getMetallicRoughnessTexture(), (d, i) => { d[i + 1] = Math.min(255, d[i + 1] + 45); });
  await save(doc, 'wardrobe', await place(doc, 'wardrobe', { size: ([w, h, z]) => [1.0 / w, 2.0 / h, 0.55 / z] }));
}

// ---- road bike: 1.7 m long, charcoal frame, leaning 5 degrees toward the wall behind it
{
  const doc = await load('bike');
  for (const m of doc.getRoot().listMaterials()) if (m.getName() === 'Material.002') m.setBaseColorFactor([0.075, 0.08, 0.092, 1]);
  await MeshoptSimplifier.ready;
  await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: 0.3, error: 0.0008 }));
  await save(doc, 'road_bike', await place(doc, 'road_bike', { tilt: quatX(5), size: ([w]) => Array(3).fill(1.7 / w) }));
}

// ---- wall shelf: 0.56 m wide, wall flange at the back
{
  const doc = await load('wall_shelf');
  await save(doc, 'wall_shelf', await place(doc, 'wall_shelf', { turn: quatY(-90), size: ([w]) => Array(3).fill(0.56 / w) }));
}

// ---- books: two short runs cut from the long row (tallest book 0.21 m)
for (const [out, from, to] of [['shelf_books_a', 0.0, 0.50], ['shelf_books_b', 0.64, 0.98]]) {
  const doc = await load('books');
  const scene = doc.getRoot().listScenes()[0];
  const full = getBounds(scene), width = full.max[0] - full.min[0], height = full.max[1] - full.min[1];
  for (const node of doc.getRoot().listNodes().filter((n) => n.getMesh())) {
    const W = node.getWorldMatrix();
    for (const prim of node.getMesh().listPrimitives()) {
      const pos = prim.getAttribute('POSITION'), idx = prim.getIndices(), p = [0, 0, 0];
      const at = (k) => { pos.getElement(k, p); return p.slice(); };
      const ids = Array.from({ length: idx ? idx.getCount() : pos.getCount() }, (_, k) => (idx ? idx.getScalar(k) : k));
      // group triangles into separate books (vertices sharing a position belong together)
      const parent = new Map(), key = (k) => at(k).map((v) => v.toFixed(4)).join();
      const find = (a) => { while (parent.get(a) !== a) { parent.set(a, parent.get(parent.get(a))); a = parent.get(a); } return a; };
      const keys = ids.map(key); keys.forEach((k) => parent.has(k) || parent.set(k, k));
      for (let t = 0; t < ids.length; t += 3) for (const j of [1, 2]) parent.set(find(keys[t + j]), find(keys[t]));
      const span = new Map();
      ids.forEach((v, n) => { const c = at(v), x = W[0] * c[0] + W[4] * c[1] + W[8] * c[2] + W[12], r = find(keys[n]), s = span.get(r) || [x, x]; span.set(r, [Math.min(s[0], x), Math.max(s[1], x)]); });
      const keep = ids.filter((_, n) => { const s = span.get(find(keys[n])), mid = ((s[0] + s[1]) / 2 - full.min[0]) / width; return mid >= from && mid < to; });
      if (keep.length) prim.setIndices(doc.createAccessor().setType('SCALAR').setArray(new Uint32Array(keep)).setBuffer(doc.getRoot().listBuffers()[0]));
      else prim.dispose();
    }
    if (!node.getMesh().listPrimitives().length) node.setMesh(null);
  }
  // compact so the dropped books neither ship nor count towards the bounds
  const { compactPrimitive } = await import('@gltf-transform/functions');
  for (const mesh of doc.getRoot().listMeshes()) for (const prim of mesh.listPrimitives()) compactPrimitive(prim);
  await save(doc, out, await place(doc, out, { size: () => Array(3).fill(0.21 / height) }));
}

// ---- backpack: 0.44 m tall, charcoal instead of pale grey
{
  const doc = await load('backpack');
  for (const m of doc.getRoot().listMaterials()) if (m.getName() === 'material') m.setBaseColorFactor([0.03, 0.033, 0.04, 1]).setRoughnessFactor(0.75);
  await save(doc, 'school_bag', await place(doc, 'school_bag', { size: ([, h]) => Array(3).fill(0.44 / h) }));
}

// ---- wall calendar: 0.32 m wide, its 2024 year sheet replaced by December 2026
{
  const doc = await load('calendar');
  const texture = doc.getRoot().listMaterials()[0].getBaseColorTexture();
  const W = 1653, H = 1948;                       // the page as it reads on the wall
  const ink = '#2b2a28', red = '#a4472f', cell = 205, x0 = 110, y0 = 1010;
  const days = Array.from({ length: 31 }, (_, i) => {
    const d = i + 1, at = i + 2, col = at % 7, x = x0 + col * cell + cell / 2, y = y0 + Math.floor(at / 7) * 165;   // 1 Dec 2026 is a Tuesday
    const ring = d === 12 ? `<circle cx="${x}" cy="${y - 24}" r="66" fill="none" stroke="${red}" stroke-width="10"/>` : '';
    return `${ring}<text x="${x}" y="${y}" font-size="72" text-anchor="middle" fill="${col === 0 || col === 6 ? red : ink}">${d}</text>`;
  }).join('');
  const heads = ['S', 'M', 'T', 'W', 'T', 'F', 'S'].map((c, i) => `<text x="${x0 + i * cell + cell / 2}" y="${y0 - 130}" font-size="54" text-anchor="middle" fill="#8a847a">${c}</text>`).join('');
  const stars = Array.from({ length: 90 }, (_, i) => `<circle cx="${(i * 733) % 1540 + 56}" cy="${(i * 379) % 430 + 80}" r="${1.5 + (i % 3)}" fill="#e9e4d6" opacity="${0.35 + (i % 5) / 8}"/>`).join('');
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" font-family="Georgia, serif">
    <rect width="${W}" height="${H}" fill="#e8e1d2"/>
    <rect x="50" y="50" width="${W - 100}" height="650" fill="#17202f"/>${stars}
    <path d="M50 700 L50 560 L330 350 L470 470 L700 220 L930 440 L1050 360 L1270 530 L1400 450 L1603 600 L1603 700 Z" fill="#3a4761"/>
    <path d="M620 310 L700 220 L785 301 L735 290 L700 330 L665 292 Z M280 388 L330 350 L375 389 L330 378 Z" fill="#e9e4d6"/>
    <text x="${W / 2}" y="830" font-size="112" letter-spacing="10" text-anchor="middle" fill="${ink}">DECEMBER 2026</text>
    ${heads}${days}</svg>`;
  const turned = await sharp(Buffer.from(svg)).rotate(90).png().toBuffer();
  const page = await sharp(turned).flip().resize(1948, 1653, { fit: 'fill' }).toBuffer();
  texture.setImage(await sharp(Buffer.from(texture.getImage())).resize(2048, 2048).composite([{ input: page, left: 18, top: 2 }]).png().toBuffer()).setMimeType('image/png');
  await save(doc, 'wall_calendar', await place(doc, 'wall_calendar', { size: ([w]) => Array(3).fill(0.32 / w) }));
}

// ---- bed: 1.95 long x 1.05 wide, headboard toward the left wall; source mesh is far denser than needed
{
  const doc = await load('bed');
  for (const m of doc.getRoot().listMaterials()) m.setBaseColorFactor([0.82, 0.85, 0.95, 1]);   // cool the olive duvet slightly
  await MeshoptSimplifier.ready;
  await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: 0.2, error: 0.002 }));
  await save(doc, 'platform_bed', await place(doc, 'platform_bed', { turn: quatY(-90), size: ([w, , z]) => [1.95 / w, 1.95 / w, 1.05 / z] }));
}

// ---- desk chair: 0.98 m tall (seat at about 0.46), walnut with a black seat
{
  const doc = await load('chair');
  await save(doc, 'walnut_chair', await place(doc, 'walnut_chair', { size: ([, h]) => Array(3).fill(0.98 / h) }));
}

// ---- brain specimen jar: 0.17 m tall. One blended mesh in the source, so split it into solid and glass
// parts by the texture's alpha, otherwise the brain and cap sort wrongly behind the glass.
{
  const doc = await load('brain_jar');
  const prim = doc.getRoot().listMeshes()[0].listPrimitives()[0];
  const glass = prim.getMaterial();
  const { data, info } = await sharp(Buffer.from(glass.getBaseColorTexture().getImage())).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  const uv = prim.getAttribute('TEXCOORD_0'), idx = prim.getIndices();
  const alphaAt = (u, v) => data[(Math.min(info.height - 1, Math.floor((((v % 1) + 1) % 1) * info.height)) * info.width + Math.min(info.width - 1, Math.floor((((u % 1) + 1) % 1) * info.width))) * 4 + 3];
  const solid = [], clear = [], t = [[], [], []];
  for (let i = 0; i < idx.getCount(); i += 3) {
    const ids = [0, 1, 2].map((k) => idx.getScalar(i + k));
    ids.forEach((id, k) => uv.getElement(id, t[k]));
    const mid = [0, 1].map((c) => (t[0][c] + t[1][c] + t[2][c]) / 3);
    const samples = [mid, ...t.map((p) => [(p[0] + mid[0] * 2) / 3, (p[1] + mid[1] * 2) / 3])].map((p) => alphaAt(...p));
    (samples.reduce((a, b) => a + b, 0) / samples.length > 225 ? solid : clear).push(...ids);
  }
  const buffer = doc.getRoot().listBuffers()[0];
  const accessor = (ids) => doc.createAccessor().setType('SCALAR').setArray(new Uint32Array(ids)).setBuffer(buffer);
  const opaque = glass.clone().setName('M_brain_solid').setAlphaMode('OPAQUE');
  glass.setName('M_brain_glass').setDoubleSided(false);
  doc.getRoot().listMeshes()[0].addPrimitive(prim.clone().setMaterial(opaque).setIndices(accessor(solid)));
  prim.setIndices(accessor(clear));
  console.log('brain jar triangles: solid', solid.length / 3, 'glass', clear.length / 3);
  await save(doc, 'brain_jar', await place(doc, 'brain_jar', { size: ([, h]) => Array(3).fill(0.17 / h) }));
}
