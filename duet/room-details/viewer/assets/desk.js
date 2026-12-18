// v32 desk props: contact shadows, floor power strip, charger + monitor + phone cables
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const THREE = window.__v && window.__v.THREE;
if (THREE) {
  const { scene } = R;
  const DESK_Y = 0.7504;
  const rad = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const gr = g.createRadialGradient(64, 64, 20, 64, 64, 64); gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
  const blob = (x, y, z, w, d, op, rot = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: rad, transparent: true, opacity: op, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); m.rotation.set(-Math.PI / 2, 0, rot); m.position.set(x, y, z); m.renderOrder = 2; scene.add(m); return m; };
  const V = (a) => new THREE.Vector3(...a);
  const tube = (pts, r, color, rough = 0.55) => { const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(V)), 160, r, 8, false), new THREE.MeshStandardMaterial({ color, roughness: rough })); m.castShadow = true; m.receiveShadow = true; scene.add(m); return m; };
  const box = (w, h, d, color, pos, rough = 0.5) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshStandardMaterial({ color, roughness: rough })); m.position.set(...pos); m.castShadow = true; m.receiveShadow = true; scene.add(m); return m; };
  try {
    // D1: contact shadows (mug, phone, chess already shaded in tweaks.js)
    blob(-0.80, DESK_Y, -1.24, 0.38, 0.29, 0.30, 0.45); // laptop
    blob(-1.50, DESK_Y, -1.20, 0.12, 0.12, 0.40);       // pen cup
    // D3: white power strip on the floor under the desk, brick, cables
    const SX = -1.12, SZ = -1.50;
    box(0.30, 0.032, 0.058, 0xf1f0ec, [SX, 0.016, SZ], 0.45);
    for (const dx of [-0.09, -0.03, 0.03, 0.09]) box(0.036, 0.002, 0.026, 0x2a2a2a, [SX + dx, 0.0325, SZ - 0.004], 0.6);
    box(0.012, 0.004, 0.006, 0xd23a2e, [SX + 0.135, 0.034, SZ + 0.018], 0.5);
    blob(SX, 0.003, SZ, 0.42, 0.16, 0.35);
    // laptop charger (white lead) from the laptop's right side, over the back edge, to the strip; brick on the floor
    const lead = [[-0.64, 0.762, -1.21], [-0.60, 0.756, -1.30], [-0.585, 0.753, -1.45], [-0.585, 0.751, -1.575], [-0.585, 0.70, -1.597], [-0.585, 0.40, -1.597], [-0.60, 0.10, -1.585], [-0.66, 0.021, -1.56], [-0.85, 0.017, -1.53]];
    tube(lead, 0.0024, 0xeceae4, 0.5);
    box(0.07, 0.024, 0.04, 0xf3f1ec, [-0.93, 0.014, -1.52], 0.45).rotation.y = 0.12;
    tube([[-0.97, 0.016, -1.52], [-1.03, 0.017, -1.52], [-1.08, 0.025, -1.51]], 0.0024, 0xeceae4, 0.5);
    blob(-0.93, 0.003, -1.52, 0.14, 0.10, 0.4);
    // monitor power lead: down the arm, off the back edge, to the strip
    tube([[-0.70, 0.84, -1.545], [-0.70, 0.76, -1.575], [-0.705, 0.72, -1.60], [-0.71, 0.40, -1.60], [-0.76, 0.10, -1.59], [-0.95, 0.02, -1.55], [-1.07, 0.019, -1.52]], 0.0028, 0x161617, 0.6);
    // D3: white phone cable coiled beside the phone
    for (let i = 0; i < 3; i++) { const t = new THREE.Mesh(new THREE.TorusGeometry(0.017 + i * 0.002, 0.0018, 6, 28), new THREE.MeshStandardMaterial({ color: 0xeceae4, roughness: 0.5 })); t.rotation.x = Math.PI / 2; t.position.set(-0.40, DESK_Y + 0.002 + i * 0.0021, -1.52); t.castShadow = true; scene.add(t); }
    blob(-0.40, DESK_Y, -1.52, 0.075, 0.075, 0.35);
    // D6: headphones 4 cm to the right so they clear the monitor corner
    const hp = R.objs && R.objs.w2_headphones; if (hp && !hp.userData.shifted) { hp.position.x += 0.04; hp.userData.shifted = true; }
    // L1: white switch+socket plate on the back wall right of the window (8x14 cm, centre 1.15 m)
    const plate = (x, y, w, h, n) => {
      const p = box(w, h, 0.008, 0xf2f1ed, [x, y, -1.596], 0.4); 
      for (let i = 0; i < n; i++) { const yy = y + (n === 1 ? 0 : (i ? -0.032 : 0.032)); box(0.034, 0.034, 0.004, 0xe6e5e0, [x, yy, -1.5905], 0.45); box(0.012, 0.016, 0.003, 0x2b2b2b, [x, yy, -1.5885], 0.5); }
      return p;
    };
    plate(-1.69, 1.15, 0.08, 0.14, 2);
    
    plate(-1.00, 0.30, 0.08, 0.08, 1);
    tube([[-1.00, 0.30, -1.585], [-1.00, 0.20, -1.57], [-1.04, 0.07, -1.55], [-1.06, 0.034, -1.52]], 0.0026, 0xeceae4, 0.5);
    console.warn('v32 desk ok');
  } catch (e) { console.warn('v32 desk FAIL', e.message); }
}
