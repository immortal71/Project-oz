// v24 polish: monitor. Loaded after tweaks.js and desk.js.
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { scene, params } = R;
const log = (...a) => console.warn('polish', ...a);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };

// v24: the second monitor stood right behind the laptop, so the turn to the front of the desk saw the monitor's
// back instead of the stickers on the laptop lid with him behind it. The monitor goes, with its arm, its sticky
// notes and its power lead. The headphones hang over the desk lamp's head (see 'headphones on lamp' below).
// ?mon=1 keeps the monitor (for comparison).
if (params.get('mon') !== '1') fix('monitor out', () => {
  const TH = window.__v && window.__v.THREE; if (!TH) throw new Error('THREE missing');
  const mon = R.objs.w2_monitor; if (!mon) throw new Error('monitor missing');
  mon.visible = false;
  // its power lead from desk.js: the dark tube that starts at the monitor arm
  let lead = 0;
  scene.traverse(o => {
    if (!o.isMesh || !o.geometry || o.geometry.type !== 'TubeGeometry') return;
    const c = o.material && o.material.color; if (!c || c.getHex() !== 0x161617) return;
    const p = o.geometry.parameters && o.geometry.parameters.path; if (!p) return;
    const s = p.getPoint(0); if (Math.abs(s.x + 0.70) < 0.02 && Math.abs(s.z + 1.545) < 0.02) { o.visible = false; lead++; }
  });
  // the laptop's USB-C lead ran up to the monitor stand: with no monitor it goes, with its plug
  scene.traverse(o => {
    if (!o.isMesh || !o.geometry) return;
    const c = o.material && o.material.color;
    if (o.geometry.type === 'TubeGeometry' && c && c.getHex() === 0x1b1b1d) { const p = o.geometry.parameters && o.geometry.parameters.path; const e = p && p.getPoint(1); if (e && Math.abs(e.x + 0.703) < 0.02 && e.y > 0.9) { o.visible = false; lead++; } }
    if (o.geometry.type === 'CylinderGeometry' && Math.abs(o.position.x + 0.604) < 0.002 && Math.abs(o.position.z + 1.213) < 0.002) { o.visible = false; lead++; }
  });
  log('monitor lead hidden', lead);
});

// Headphones hung over the desk lamp's LED head, a third of the way out from the joint (off-centre), headband
// resting on the top of the head, cups hanging plumb on either side of it. The lamp head is found from the lamp's
// own meshes and the resting height comes from rays cast down onto it, so the band touches without sinking in.
// Runs after tweaks.js (R12b) and desk.js (D6) and overrides their placement. ?hp=desk keeps the old desk spot.
const hangHeadphones = () => {
  const TH = window.__v && window.__v.THREE; if (!TH) throw new Error('THREE missing');
  const hp = R.objs.w2_headphones, lamp = R.objs.w2_lamp; if (!hp || !lamp) throw new Error('headphones or lamp missing');
  scene.updateMatrixWorld(true);
  // the lamp head: the LED diffuser strip (M_led_diffuser) runs along the underside of the head
  let dif = null; lamp.traverse(o => { if (o.isMesh && o.material && o.material.name === 'M_led_diffuser') dif = o; });
  if (!dif) throw new Error('lamp head not found');
  const pa = dif.geometry.attributes.position, v = new TH.Vector3();
  const pts = []; for (let i = 0; i < pa.count; i++) pts.push(v.fromBufferAttribute(pa, i).applyMatrix4(dif.matrixWorld).clone());
  // long axis of the strip: the farthest pair of points, projected on the floor plane
  let A = pts[0], B = pts[0], dm = 0;
  for (const p of pts) for (const q of pts) { const d = (p.x - q.x) ** 2 + (p.z - q.z) ** 2; if (d > dm) { dm = d; A = p; B = q; } }
  // A = joint end (nearer the lamp base)
  const base = new TH.Box3().setFromObject(lamp).getCenter(new TH.Vector3()); const lb = lamp.getWorldPosition(new TH.Vector3());
  if (Math.hypot(A.x - lb.x, A.z - lb.z) > Math.hypot(B.x - lb.x, B.z - lb.z)) { const t = A; A = B; B = t; }
  const ax = new TH.Vector3(B.x - A.x, 0, B.z - A.z); const len = ax.length(); ax.normalize();
  const T = parseFloat(params.get('hpt') || '0.30');          // fraction along the head from the joint
  const yaw = parseFloat(params.get('hpyaw') || '0.12');      // a slight turn so it is not machine-square
  const P = new TH.Vector3(A.x + ax.x * len * T, 0, A.z + ax.z * len * T);
  // orient: local x along the head, local z across it; the band arc lies in the local y-z plane
  const ang = Math.atan2(-ax.z, ax.x) + yaw;
  hp.rotation.set(0, ang, 0);
  const ray = new TH.Raycaster(); const down = new TH.Vector3(0, -1, 0);
  const lampMeshes = []; lamp.traverse(o => { if (o.isMesh && o.visible) lampMeshes.push(o); });
  const top = (x, z) => { ray.set(new TH.Vector3(x, 2.5, z), down); const h = ray.intersectObjects(lampMeshes, false); return h.length ? h[0].point.y : -1; };
  // inner surface of the band (local y of the underside at local z), measured from the band's own vertices
  hp.position.set(0, 0, 0); hp.updateMatrixWorld(true);
  const inner = new Map(); const step = 0.004;
  hp.traverse(o => { if (!o.isMesh) return; const a = o.geometry.attributes.position; const w = new TH.Vector3();
    const m = new TH.Matrix4().copy(hp.matrixWorld).invert().multiply(o.matrixWorld);
    for (let i = 0; i < a.count; i++) { w.fromBufferAttribute(a, i).applyMatrix4(m); if (w.y < -0.085 || Math.abs(w.x) > 0.03) continue;
      const k = Math.round(w.z / step); const c = inner.get(k); if (c === undefined || w.y < c) inner.set(k, w.y); } });
  const s = Math.sin(ang), c = Math.cos(ang);
  // local (x,z) -> world offset: x' = c*x + s*z, z' = -s*x + c*z
  let need = -1e9, hits = 0;
  for (let lx = -0.018; lx <= 0.0181; lx += 0.006) for (let lz = -0.05; lz <= 0.0501; lz += step) {
    const iy = inner.get(Math.round(lz / step)); if (iy === undefined) continue;
    const wx = P.x + c * lx + s * lz, wz = P.z - s * lx + c * lz; const ty = top(wx, wz); if (ty < 0.9) continue;
    hits++; need = Math.max(need, ty - iy);
  }
  if (!hits) throw new Error('no lamp head under the band');
  hp.position.set(P.x, need + 0.0008, P.z); hp.updateMatrixWorld(true);
  hp.userData.shifted = true;
  hp.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  const b = new TH.Box3().setFromObject(hp);
  log('headphones on lamp', 't', T, 'rays', hits, 'band y', hp.position.y.toFixed(4), 'box', b.min.toArray().map(x => x.toFixed(3)).join(','), b.max.toArray().map(x => x.toFixed(3)).join(','));
};
if (params.get('hp') !== 'desk') {
  fix('headphones on lamp', hangHeadphones);
  // once more after the other modules have run, in case anything moved them again
  requestAnimationFrame(() => setTimeout(() => fix('headphones on lamp (late)', hangHeadphones), 0));
}
