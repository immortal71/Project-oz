// v24 polish: bed. Loaded after tweaks.js.
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { params } = R;
const log = (...a) => console.warn('polish', ...a);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };

// v24: a little tidier at the head of the bed. The cream comforter was bunched into a tall crumpled heap just
// below the pillows. Only that end of the comforter is relaxed: its folds are smoothed and the heap settles
// lower, fading out toward the middle of the bed, so the rest of the bed, the pillows, the green cover and
// every texture stay exactly as they were. ?btidy=0 turns it off; ?btidy= strength (0..1), ?bend= where it fades.
fix('bed tidy top', () => {
  const S = params.get('btidy') === null ? 0.5 : Number(params.get('btidy')); if (!S) return;
  const bed = R.objs.bed; if (!bed) throw new Error('bed missing');
  let m = null; bed.traverse(o => { if (o.isMesh && o.material && o.material.name === 'bed_comforter') m = o; });
  if (!m) throw new Error('comforter missing');
  const g = m.geometry = m.geometry.clone(), P = g.attributes.position, N = P.count;
  const END = params.get('bend') === null ? 0.25 : Number(params.get('bend'));
  // weld seams so smoothing never opens cracks
  const key = i => `${Math.round(P.getX(i) * 1e4)},${Math.round(P.getY(i) * 1e4)},${Math.round(P.getZ(i) * 1e4)}`;
  const id = new Int32Array(N), map = new Map(); let U = 0;
  for (let i = 0; i < N; i++) { const k = key(i); if (!map.has(k)) map.set(k, U++); id[i] = map.get(k); }
  const pos = new Float64Array(U * 3); for (let i = 0; i < N; i++) { pos[3 * id[i]] = P.getX(i); pos[3 * id[i] + 1] = P.getY(i); pos[3 * id[i] + 2] = P.getZ(i); }
  const nb = Array.from({ length: U }, () => new Set()); const I = g.index;
  for (let t = 0; t < I.count; t += 3) { const a = id[I.getX(t)], b = id[I.getX(t + 1)], c = id[I.getX(t + 2)]; nb[a].add(b).add(c); nb[b].add(a).add(c); nb[c].add(a).add(b); }
  // weight: 1 at the pillow end of the comforter, fading to 0 by x = END (local x runs from the head of the bed)
  let x0 = Infinity, y0 = Infinity; for (let u = 0; u < U; u++) { x0 = Math.min(x0, pos[3 * u]); y0 = Math.min(y0, pos[3 * u + 1]); }
  const w = new Float64Array(U); for (let u = 0; u < U; u++) { const t = Math.min(1, Math.max(0, (END - pos[3 * u]) / (END - x0 - 0.12))); w[u] = t * t * (3 - 2 * t) * S; }
  const cur = pos.slice(), tmp = new Float64Array(U * 3);
  for (let it = 0; it < 12; it++) {
    for (let u = 0; u < U; u++) { let sx = 0, sy = 0, sz = 0, n = 0; for (const v of nb[u]) { sx += cur[3 * v]; sy += cur[3 * v + 1]; sz += cur[3 * v + 2]; n++; }
      const k = 0.5 * w[u]; tmp[3 * u] = cur[3 * u] + k * (sx / n - cur[3 * u]); tmp[3 * u + 1] = cur[3 * u + 1] + k * (sy / n - cur[3 * u + 1]); tmp[3 * u + 2] = cur[3 * u + 2] + k * (sz / n - cur[3 * u + 2]); }
    cur.set(tmp);
  }
  // settle the heap: lower what sits high, more where it is highest
  for (let u = 0; u < U; u++) { const h = cur[3 * u + 1] - y0; cur[3 * u + 1] = y0 + h * (1 - 0.35 * w[u] * Math.min(1, h / 0.2)); }
  for (let i = 0; i < N; i++) P.setXYZ(i, cur[3 * id[i]], cur[3 * id[i] + 1], cur[3 * id[i] + 2]);
  P.needsUpdate = true; g.computeVertexNormals(); g.computeBoundingSphere();
  log('comforter verts', N, 'welded', U, 'x0', x0.toFixed(3));
});
