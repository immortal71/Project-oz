// v24 polish: monitor. Loaded after tweaks.js and desk.js.
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { scene, params } = R;
const log = (...a) => console.warn('polish', ...a);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };

// v24: the second monitor stood right behind the laptop, so the turn to the front of the desk saw the monitor's
// back instead of the stickers on the laptop lid with him behind it. The monitor goes, with its arm, its sticky
// notes and its power lead; the headphones that hung on its corner now stand on the desk at the back left.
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
  // headphones: from the monitor corner down onto the desk, standing on their cups at the back left
  const hp = R.objs.w2_headphones;
  if (hp) {
    hp.rotation.y = 0.35; hp.position.x = -1.22; hp.position.z = -1.43;
    hp.updateMatrixWorld(true);
    const b = new TH.Box3().setFromObject(hp);
    hp.position.y += 0.7504 + 0.001 - b.min.y;
    // soft contact shadow under them
    const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
    const gr = g.createRadialGradient(32, 32, 6, 32, 32, 32); gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
    hp.updateMatrixWorld(true); const b2 = new TH.Box3().setFromObject(hp), ctr = b2.getCenter(new TH.Vector3()), sz = b2.getSize(new TH.Vector3());
    const sh = new TH.Mesh(new TH.PlaneGeometry(sz.x + 0.06, sz.z + 0.06), new TH.MeshBasicMaterial({ map: new TH.CanvasTexture(c), transparent: true, opacity: 0.35, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
    sh.rotation.x = -Math.PI / 2; sh.position.set(ctr.x, 0.7506, ctr.z); sh.renderOrder = 2; scene.add(sh);
    log('headphones box', b2.min.toArray().map(v => v.toFixed(3)).join(','), b2.max.toArray().map(v => v.toFixed(3)).join(','));
  }
  log('monitor lead hidden', lead);
});
