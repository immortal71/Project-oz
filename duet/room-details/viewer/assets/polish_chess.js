// v24h: chess set look-dev. Loaded last. Touches only the chess set's own materials.
// Why: the board top is lit only by its baked lightmap (the bake patch zeroes real-time diffuse), and that
// patch came out far darker than the desk around it, so the maple squares read grey-brown and the walnut
// near black: "old wood". The boxwood pieces read as flat cream with no varnish highlight.
// Fix: the woods become physical materials with a light clear coat (lacquer), the board is lit by the room's
// real-time light like the pieces (so it shows the maple/walnut it was authored with), boxwood is warmer
// honey, a soft warm wrap fill from the room side is added in these shaders only (no new light, no shadow
// map), and a small soft contact shadow sits under each piece. ?pc=0 turns it all off. Tuning: pcc / pbc
// (piece / board clear coat), pce / pbe (piece / board env), pbl (board lightmap scale), pcf (fill),
// pcs=0 (no contact shadows), pcso (their opacity).
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { params } = R;
const log = (...a) => console.warn('polish', ...a);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };
const num = (k, d) => { const v = params.get(k); return v === null ? d : Number(v); };

if (num('pc', 1) !== 0) fix('chess look', () => {
  const TH = window.__v && window.__v.THREE; if (!TH) throw new Error('THREE missing');
  const c = R.objs.chess; if (!c) throw new Error('chess missing');
  const FILL = new TH.Color(0xffd6a8).multiplyScalar(num('pcf', 0.26));
  const U = { pcFillDir: { value: new TH.Vector3(0.45, 0.75, 0.5).normalize() }, pcFillCol: { value: FILL } };
  const addFill = m => {
    const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey;
    m.onBeforeCompile = function (sh, r) {
      if (prev) prev.call(this, sh, r);
      Object.assign(sh.uniforms, U);
      sh.fragmentShader = 'uniform vec3 pcFillDir; uniform vec3 pcFillCol;\n' + sh.fragmentShader.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
        {
          vec3 pcN = inverseTransformDirection( normal, viewMatrix );
          float pcW = clamp( ( dot( pcN, pcFillDir ) + 0.5 ) / 1.5, 0.0, 1.0 );
          irradiance += pcFillCol * pcW * pcW;
        }`);
    };
    m.customProgramCacheKey = function () { return (prevKey ? prevKey.call(this) : '') + '_pc1'; };
  };
  // varnish: swap each wood material for a physical one with a clear coat (a crisp second highlight over a
  // satin base, like lacquered boxwood and a lacquered board). Shared materials stay shared.
  const swap = new Map(); let n = 0;
  const toPhys = (m, cc, ccr) => {
    const p = new TH.MeshPhysicalMaterial();
    TH.MeshStandardMaterial.prototype.copy.call(p, m);
    p.defines = { STANDARD: '', PHYSICAL: '' };
    p.clearcoat = cc; p.clearcoatRoughness = ccr; p.name = m.name;
    return p;
  };
  const look = m => {
    const nm = m.name || '';
    let p = null;
    if (/_boxwood$/.test(nm)) { p = toPhys(m, num('pcc', 0.3), 0.3); p.color.setRGB(1.08, 0.94, 0.70); p.envMapIntensity = num('pce', 1.0); }
    else if (/_ebony$/.test(nm)) { p = toPhys(m, num('pcc', 0.3), 0.3); p.color.setRGB(1.0, 0.92, 0.86); p.envMapIntensity = num('pce', 1.0); }
    else if (nm === 'M_chess_board_top') { p = toPhys(m, num('pbc', 0.35), 0.22); p.color.setRGB(1.02, 0.95, 0.84); p.envMapIntensity = num('pbe', 0.6); if (p.normalMap) p.normalScale.multiplyScalar(0.45); if (p.lightMap) p.lightMapIntensity *= num('pbl', 1.35); }
    else if (nm === 'M_chess_board_edge') { p = toPhys(m, num('pbc', 0.35), 0.22); p.color.setRGB(1.0, 0.92, 0.82); p.envMapIntensity = 0.8; }
    if (!p) return m;
    addFill(p); n++; return p;
  };
  c.traverse(o => {
    if (!o.isMesh) return;
    const arr = Array.isArray(o.material), list = arr ? o.material : [o.material];
    const out = list.map(m => { if (!m) return m; if (!swap.has(m)) swap.set(m, look(m)); return swap.get(m); });
    o.material = arr ? out : out[0];
  });
  if (!n) throw new Error('no chess materials');
  window.__chessPolish = U;
});

// Contact shadows: with the board lit by the room's real-time light (not the dim baked patch), the pieces
// need a soft dark footprint to sit on the wood. One small radial blob under each visible piece.
if (num('pc', 1) !== 0 && num('pcs', 1) !== 0) setTimeout(() => fix('chess contact', () => {
  const TH = window.__v.THREE, c = R.objs.chess; c.updateMatrixWorld(true);
  const cv = document.createElement('canvas'); cv.width = cv.height = 64; const g = cv.getContext('2d');
  const gr = g.createRadialGradient(32, 32, 4, 32, 32, 32); gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(0.5, 'rgba(0,0,0,0.55)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64); const tex = new TH.CanvasTexture(cv);
  const mat = new TH.MeshBasicMaterial({ map: tex, transparent: true, opacity: num('pcso', 0.5), depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, toneMapped: false });
  const geo = new TH.PlaneGeometry(1, 1); geo.rotateX(-Math.PI / 2);
  const roots = []; c.traverse(o => { if (/^(k_)?(piece|captured)_/.test(o.name) && !/^(k_)?(piece|captured)_/.test(o.parent && o.parent.name || '')) roots.push(o); });
  let n = 0;
  for (const o of roots) {
    let vis = o.visible; for (let q = o.parent; q && vis; q = q.parent) vis = q.visible; if (!vis) continue;
    const b = new TH.Box3().setFromObject(o); const sz = b.getSize(new TH.Vector3()), ctr = b.getCenter(new TH.Vector3());
    if (sz.y < sz.x * 0.9 && sz.y < sz.z * 0.9) continue; // a piece lying on its side: skip
    const d = Math.max(sz.x, sz.z) * 1.6;
    const m = new TH.Mesh(geo, mat); m.scale.set(d, 1, d); m.position.set(ctr.x, b.min.y + 0.0006, ctr.z); m.renderOrder = 2;
    R.scene.add(m); n++;
  }
  if (!n) throw new Error('no pieces');
  log('chess contact', n);
}), 2500);
