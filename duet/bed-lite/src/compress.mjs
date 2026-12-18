// Compress duet/bed/bed.glb into duet/bed-lite/bed.glb for the web.
// Run from a folder with @gltf-transform/{core,extensions,functions}@4, meshoptimizer and sharp installed:
//   node compress.mjs <in.glb> <out.glb>
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, weld, reorder, quantize, meshopt, textureCompress } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import sharp from 'sharp';

const [inPath, outPath] = process.argv.slice(2);
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(inPath);
const root = doc.getRoot();

// 1. Drop faces nobody can see: downward-facing faces on the frame and mattress
//    (rail and leg bottoms sit at or near the floor, the mattress base sits on the slats).
const HIDDEN_MESHES = new Set(['obj_bed_frame', 'obj_bed_mattress']);
let dropped = 0;
for (const mesh of root.listMeshes()) {
  if (!HIDDEN_MESHES.has(mesh.getName())) continue;
  for (const prim of mesh.listPrimitives()) {
    const pos = prim.getAttribute('POSITION');
    const idx = prim.getIndices();
    const a = idx.getArray(); const keep = [];
    const p = (i) => pos.getElement(i, []);
    for (let t = 0; t < a.length; t += 3) {
      const [A, B, C] = [p(a[t]), p(a[t + 1]), p(a[t + 2])];
      const u = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], v = [C[0] - A[0], C[1] - A[1], C[2] - A[2]];
      const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
      const len = Math.hypot(...n) || 1;
      const maxY = Math.max(A[1], B[1], C[1]);
      // facing straight down and below 0.3 m (under the rails / mattress base): never in view from a standing or seated camera
      if (n[1] / len < -0.95 && maxY < 0.3) { dropped++; continue; }
      keep.push(a[t], a[t + 1], a[t + 2]);
    }
    idx.setArray(new (a.constructor)(keep));
  }
}
console.log('hidden faces dropped:', dropped);

// 2. Merge duplicate materials/textures, remove unused data.
await doc.transform(dedup(), prune(), weld());

// 3. Textures to WebP at 1024 (linen normal 2048). Normal maps keep higher quality so the weave survives.
await doc.transform(
  textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024], quality: 82, pattern: /basecolor|rough/i }),
  textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024], quality: 90, pattern: /^(oak|cotton|waffle).*normal/i }),
  // The duvet is the hero fabric and its weave lives in this normal map: keep it at 2048.
  textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [2048, 2048], quality: 74, pattern: /^linen.*normal/i }),
);

// 4. Geometry: reorder for the vertex cache, quantize (UVs at 16 bit because the weave tiles many times), meshopt.
await doc.transform(
  reorder({ encoder: MeshoptEncoder }),
  quantize({ quantizePosition: 14, quantizeNormal: 10, quantizeTexcoord: 16 }),
  meshopt({ encoder: MeshoptEncoder, level: 'high' }),
);

await io.write(outPath, doc);
let tris = 0;
for (const m of root.listMeshes()) for (const pr of m.listPrimitives()) { tris += pr.getIndices().getCount() / 3; console.log(m.getName(), pr.getIndices().getCount() / 3); }
console.log('TOTAL tris', tris);
