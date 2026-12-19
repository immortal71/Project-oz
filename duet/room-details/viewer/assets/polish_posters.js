// v24 polish: posters. Loaded after tweaks.js.
// Rebuilds the three wall prints made by prints.js (prints.js itself is untouched):
//  - quote print: frameless paper print taped flat to the wall (slight paper waviness, tight contact shadow)
//  - Pillars of Creation + Cosmic Cliffs: black satin-aluminium gallery frame with a bevelled profile,
//    deep museum mat with a visible bevel cut, and a glass front that picks up faint room reflections.
// URL param ?posters_off=1 skips this file (for before/after checks).
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { scene, params } = R;
const T = R.T;
const log = (...a) => console.warn('polish', ...a);
const findAll = (root, fn) => { const out = []; root.traverse(o => { if (fn(o)) out.push(o); }); return out; };
const mats = o => (Array.isArray(o.material) ? o.material : [o.material]).filter(Boolean);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };

const THREE = window.__v && window.__v.THREE;
if (THREE && !params.get('posters_off') && !params.get('prints')) {
  const near = (o, p) => Math.abs(o.position.x - p[0]) < 0.02 && Math.abs(o.position.y - p[1]) < 0.02 && Math.abs(o.position.z - p[2]) < 0.02;
  const findPrint = p => scene.children.find(o => o.isGroup && !o.name && near(o, p) && o.children.length >= 6);
  const picOf = g => g.children.find(c => c.isMesh && c.material && c.material.isMeshStandardMaterial && c.material.map && c.geometry.parameters);

  // distance from a print group's origin back to the wall surface (local -z), so everything sits on the real wall
  const wallGap = g => {
    scene.updateMatrixWorld(true);
    const n = new THREE.Vector3(0, 0, 1).applyQuaternion(g.getWorldQuaternion(new THREE.Quaternion()));
    const o = g.getWorldPosition(new THREE.Vector3()).addScaledVector(n, 0.05);
    const rc = new THREE.Raycaster(o, n.clone().negate(), 0, 0.3);
    const hits = rc.intersectObjects(scene.children, true).filter(h => { let p = h.object; while (p) { if (p === g) return false; p = p.parent; } return h.object.isMesh && h.object.visible && !h.object.material.transparent; });
    return hits.length ? Math.max(0, Math.min(0.02, hits[0].distance - 0.05)) : 0;
  };

  // ---- canvas helpers ----
  const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
  // blurred rectangle (soft drop / contact shadow). W,H = shadow-caster size, pad = extra margin, blur in metres
  const softShadow = (W, H, pad, blur, opacity, ppm = 420) => {
    const PW = W + 2 * pad, PH = H + 2 * pad;
    const [c, g] = canvas(Math.round(PW * ppm), Math.round(PH * ppm));
    g.filter = `blur(${Math.max(1, blur * ppm)}px)`; g.fillStyle = '#000';
    g.fillRect(pad * ppm, pad * ppm, W * ppm, H * ppm);
    const t = new THREE.CanvasTexture(c);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(PW, PH), new THREE.MeshBasicMaterial({ color: 0x000000, alphaMap: t, transparent: true, opacity, depthWrite: false }));
    // alphaMap reads green: draw black-on-transparent -> convert to white-alpha mask
    const d = g.getImageData(0, 0, c.width, c.height); for (let i = 0; i < d.data.length; i += 4) { const a = d.data[i + 3]; d.data[i] = d.data[i + 1] = d.data[i + 2] = a; d.data[i + 3] = 255; } g.filter = 'none'; g.putImageData(d, 0, 0); t.needsUpdate = true;
    return m;
  };
  // inner-edge ambient occlusion overlay: dark at the rectangle's edges fading inward over `fall` metres
  const edgeAO = (W, H, fall, s /* [top,right,bottom,left] strengths */, ppm = 1200) => {
    const cw = Math.min(1024, Math.round(W * ppm)), ch = Math.min(1024, Math.round(H * ppm));
    const [c, g] = canvas(cw, ch); const fx = fall / W * cw, fy = fall / H * ch;
    const side = (x0, y0, x1, y1, rx, ry, rw, rh, a) => { const gr = g.createLinearGradient(x0, y0, x1, y1); gr.addColorStop(0, `rgba(255,255,255,${a})`); gr.addColorStop(0.35, `rgba(255,255,255,${a * 0.45})`); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(rx, ry, rw, rh); };
    g.globalCompositeOperation = 'lighter';
    side(0, 0, 0, fy, 0, 0, cw, fy, s[0]);
    side(cw, 0, cw - fx, 0, cw - fx, 0, fx, ch, s[1]);
    side(0, ch, 0, ch - fy, 0, ch - fy, cw, fy, s[2]);
    side(0, 0, fx, 0, 0, 0, fx, ch, s[3]);
    const img = g.getImageData(0, 0, cw, ch); for (let i = 0; i < img.data.length; i += 4) { const a = img.data[i + 3] / 255 * Math.min(255, img.data[i]); img.data[i] = img.data[i + 1] = img.data[i + 2] = Math.min(255, a); img.data[i + 3] = 255; } g.globalCompositeOperation = 'source-over'; g.putImageData(img, 0, 0);
    const t = new THREE.CanvasTexture(c);
    return new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ color: 0x000000, alphaMap: t, transparent: true, depthWrite: false }));
  };

  // ---- environment for glass / metal: one small cube capture of the real room ----
  const envUsers = [];
  let envTex = null;
  const captureEnv = hide => {
    try {
      const r = R.renderer;
      const rt = new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType, generateMipmaps: false });
      const cam = new THREE.CubeCamera(0.05, 20, rt); cam.position.set(0.35, 1.45, 0.25); scene.add(cam);
      hide.forEach(o => o.visible = false);
      const tm = r.toneMapping; cam.update(r, scene); r.toneMapping = tm;
      hide.forEach(o => o.visible = true); scene.remove(cam);
      const pm = new THREE.PMREMGenerator(r); const e = pm.fromCubemap(rt.texture).texture; pm.dispose(); rt.dispose();
      if (envTex) envTex.dispose(); envTex = e;
      envUsers.forEach(m => { m.envMap = envTex; m.needsUpdate = true; });
      return true;
    } catch (e) { log('FAIL', 'posters env', e && e.message); return false; }
  };

  // old prints.js parts are parked in a hidden group (window.__postersShow(false) brings them back for comparisons)
  const swaps = [];
  const clear = g => { const pic = picOf(g); const keep = pic ? pic.material.map : null; const old = new THREE.Group(), nu = new THREE.Group(); [...g.children].forEach(c => old.add(c)); old.visible = false; g.add(old, nu); swaps.push([old, nu]); return [keep, nu]; };
  window.__postersShow = on => swaps.forEach(([o, n]) => { o.visible = !on; n.visible = on; });

  // ================= 1) quote print: frameless paper, taped =================
  fix('posters quote frameless', () => {
    const g = findPrint([-1.795, 1.55, 1.10]); if (!g) throw new Error('quote print not found');
    const pic = picOf(g); const { width: w, height: h } = pic.geometry.parameters; const pcol = pic.material.color.getHex();
    const [tex, nu] = clear(g);
    const z0 = -wallGap(g) + 0.0004; // wall surface in local z (+0.4 mm)
    // paper surface offset from the wall: flat sheet, sharp corners, sub-millimetre waviness
    const paperZ = (x, y) => {
      const u = x / (w / 2), v = y / (h / 2), au = Math.abs(u), av = Math.abs(v);
      const pin = Math.exp(-((1 - au) ** 2 + (1 - av) ** 2) / 0.035);
      const edge = Math.max(au, av) ** 5;
      const curl = v < -0.6 ? ((-v - 0.6) / 0.4) ** 2 : 0;
      const wave = Math.sin(2.1 * u + 0.7) * Math.sin(1.6 * v + 0.3);
      // a printed sheet lies flat: square corners, only a faint paper waviness between the tapes
      return 0.0006 + 0.00025 * (wave + 1) * (1 - pin) + 0 * (edge + curl);
    };
    const geo = new THREE.PlaneGeometry(w, h, 48, 48); const P = geo.attributes.position;
    for (let i = 0; i < P.count; i++) P.setZ(i, paperZ(P.getX(i), P.getY(i)));
    geo.computeVertexNormals();
    const paper = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, color: pcol, roughness: 0.62, metalness: 0, envMapIntensity: 0.5 }));
    paper.position.z = z0; nu.add(paper); envUsers.push(paper.material);
    // shadows: tight contact shadow + faint wider one, both just below the paper
    const c1 = softShadow(w, h, 0.03, 0.002, 0.30); c1.position.set(0, -0.0025, z0 + 0.0002); nu.add(c1);
    const c2 = softShadow(w, h, 0.06, 0.018, 0.16); c2.position.set(0.0, -0.008, z0 + 0.0001); nu.add(c2);
    // four pieces of off-white masking tape across the corners, torn ends, half on paper, half on wall
    const [tc, tg] = canvas(256, 96);
    tg.fillStyle = '#fff'; tg.beginPath(); tg.moveTo(10, 4);
    for (let y = 4; y <= 92; y += 8) tg.lineTo(6 + ((y * 37) % 11), y);
    for (let y = 92; y >= 4; y -= 8) tg.lineTo(246 - ((y * 53) % 11), y);
    tg.closePath(); tg.fill();
    const img = tg.getImageData(0, 0, 256, 96); for (let i = 0; i < img.data.length; i += 4) { const a = img.data[i + 3]; const n = 0.82 + 0.1 * Math.random(); img.data[i] = img.data[i + 1] = img.data[i + 2] = a * n; img.data[i + 3] = 255; } tg.putImageData(img, 0, 0);
    const tAlpha = new THREE.CanvasTexture(tc);
    const tapeMat = new THREE.MeshStandardMaterial({ color: 0xebe3cf, roughness: 0.8, metalness: 0, alphaMap: tAlpha, transparent: true, opacity: 0.78, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    const TL = 0.05, TW = 0.018;
    [[1, 1], [-1, 1], [1, -1], [-1, -1]].forEach(([sx, sy], k) => {
      const tgeo = new THREE.PlaneGeometry(TL, TW, 16, 3);
      // short strips straight across the top and bottom edges, a little in from each corner, so the square corners stay visible
      const ang = Math.PI / 2; const jit = [0.04, -0.06, -0.03, 0.05][k];
      const ca = Math.cos(ang + jit), sa = Math.sin(ang + jit);
      const cx = sx * (w / 2 - 0.035), cy = sy * (h / 2 - 0.002);
      const TP = tgeo.attributes.position;
      for (let i = 0; i < TP.count; i++) {
        const lx = TP.getX(i), ly = TP.getY(i); const x = cx + lx * ca - ly * sa, y = cy + lx * sa + ly * ca;
        const inside = Math.abs(x) <= w / 2 && Math.abs(y) <= h / 2;
        // drape: on the paper follow it, off the paper step down to the wall over ~2 mm
        const dx = Math.max(0, Math.abs(x) - w / 2), dy = Math.max(0, Math.abs(y) - h / 2), dOut = Math.hypot(dx, dy);
        const zp = paperZ(Math.max(-w / 2, Math.min(w / 2, x)), Math.max(-h / 2, Math.min(h / 2, y)));
        const z = inside ? zp + 0.00025 : 0.00025 + zp * Math.max(0, 1 - dOut / 0.002);
        TP.setXYZ(i, x, y, z);
      }
      tgeo.computeVertexNormals();
      const tape = new THREE.Mesh(tgeo, tapeMat); tape.position.z = z0; tape.renderOrder = 2; nu.add(tape);
    });
  });

  // ================= 2) space prints: gallery frame + bevel-cut mat + glass =================
  const frameMetal = new THREE.MeshStandardMaterial({ color: 0x1b1c1f, metalness: 0.55, roughness: 0.34, envMapIntensity: 0.9 });
  const innerMetal = new THREE.MeshStandardMaterial({ color: 0x141416, metalness: 0.3, roughness: 0.6, envMapIntensity: 0.5 });
  const matBoard = new THREE.MeshStandardMaterial({ color: 0xf0ece3, roughness: 0.95, metalness: 0, envMapIntensity: 0.25 });
  const matCore = new THREE.MeshStandardMaterial({ color: 0xfbf9f3, roughness: 0.9, metalness: 0, envMapIntensity: 0.25, side: THREE.DoubleSide });
  const glassMat = new THREE.MeshStandardMaterial({ color: 0x000000, roughness: 0.05, metalness: 0, envMapIntensity: 0.7, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
  envUsers.push(frameMetal, innerMetal, glassMat);
  const glasses = [];
  let _sheen = null;
  const sheenTex = () => { if (_sheen) return _sheen; const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
    const gr = g.createLinearGradient(0, 256, 256, 0);
    gr.addColorStop(0.00, 'rgba(255,255,255,0)'); gr.addColorStop(0.30, 'rgba(255,255,255,0.05)'); gr.addColorStop(0.42, 'rgba(255,255,255,0.75)');
    gr.addColorStop(0.50, 'rgba(255,255,255,0.35)'); gr.addColorStop(0.56, 'rgba(255,255,255,0.85)'); gr.addColorStop(0.66, 'rgba(255,255,255,0.06)'); gr.addColorStop(1.00, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256); _sheen = new THREE.CanvasTexture(c); _sheen.colorSpace = THREE.SRGBColorSpace; return _sheen; };

  const rectPath = (P, x0, y0, x1, y1, hole) => { if (!hole) { P.moveTo(x0, y0); P.lineTo(x1, y0); P.lineTo(x1, y1); P.lineTo(x0, y1); P.lineTo(x0, y0); } else { P.moveTo(x0, y0); P.lineTo(x0, y1); P.lineTo(x1, y1); P.lineTo(x1, y0); P.lineTo(x0, y0); } return P; };
  const ring = (o, i) => { const s = rectPath(new THREE.Shape(), ...o, false); s.holes.push(rectPath(new THREE.Path(), ...i, true)); return s; };
  // 45-degree bevel strip of the mat window: front opening (larger) at zf down to back opening at zb
  const bevelGeo = (f, b, zf, zb) => {
    const [fx0, fy0, fx1, fy1] = f, [bx0, by0, bx1, by1] = b; const v = [];
    const quad = (a, b2, c, d) => v.push(...a, ...b2, ...c, ...a, ...c, ...d);
    quad([fx0, fy1, zf], [bx0, by1, zb], [bx1, by1, zb], [fx1, fy1, zf]); // top
    quad([fx1, fy0, zf], [fx1, fy1, zf], [bx1, by1, zb], [bx1, by0, zb]); // right
    quad([fx0, fy0, zf], [fx1, fy0, zf], [bx1, by0, zb], [bx0, by0, zb]); // bottom
    quad([fx0, fy0, zf], [bx0, by0, zb], [bx0, by1, zb], [fx0, fy1, zf]); // left
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); geo.computeVertexNormals(); return geo;
  };

  const galleryFrame = (pos, matW, matBottomExtra) => {
    const g = findPrint(pos); if (!g) throw new Error('print not found at ' + pos);
    const pic = picOf(g); const { width: w, height: h } = pic.geometry.parameters; const pcol = pic.material.color.getHex();
    const [tex, nu] = clear(g);
    const z0 = -wallGap(g) + 0.0003;
    const D = 0.030;          // frame depth off the wall
    const FACE = 0.015;       // visible face width of the aluminium moulding
    const LIP = 0.004;        // how far the lip overlaps the mat/glass edge
    const MT = 0.004;         // mat board thickness (8-ply museum board) = bevel width at 45 deg
    const OV = 0.002;         // mat window overlaps the art by 2 mm
    const zGlass = z0 + D - 0.0035, zMatF = z0 + D - 0.0065, zMatB = zMatF - MT, zPic = zMatB - 0.0004;
    // mat outer rectangle (bottom-weighted, image stays exactly where it was)
    const mo = [-w / 2 - matW, -h / 2 - matW - matBottomExtra, w / 2 + matW, h / 2 + matW];
    const back = [-w / 2 + OV, -h / 2 + OV, w / 2 - OV, h / 2 - OV];
    const front = [back[0] - MT, back[1] - MT, back[2] + MT, back[3] + MT];
    // frame moulding: bevelled extrusion of the ring between sight edge and outer edge
    const bt = 0.0016, bs = 0.0014;
    const fi = [mo[0] + LIP, mo[1] + LIP, mo[2] - LIP, mo[3] - LIP];
    const fo = [fi[0] - FACE, fi[1] - FACE, fi[2] + FACE, fi[3] + FACE];
    const shp = ring([fo[0] + bs, fo[1] + bs, fo[2] - bs, fo[3] - bs], [fi[0] - bs, fi[1] - bs, fi[2] + bs, fi[3] + bs]);
    const fgeo = new THREE.ExtrudeGeometry(shp, { depth: D - 2 * bt, bevelEnabled: true, bevelThickness: bt, bevelSize: bs, bevelSegments: 3, curveSegments: 1 });
    const frame = new THREE.Mesh(fgeo, frameMetal); frame.position.z = z0 + bt; frame.castShadow = true; nu.add(frame);
    // mat board face + bevel cut showing the white core
    const matFace = new THREE.Mesh(new THREE.ShapeGeometry(ring(mo, front)), matBoard); matFace.position.z = zMatF; nu.add(matFace);
    const bev = new THREE.Mesh(bevelGeo(front, back, zMatF, zMatB), matCore); nu.add(bev);
    // the art
    const art = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, color: pcol, roughness: 0.85, metalness: 0, envMapIntensity: 0.25 }));
    art.position.z = zPic; nu.add(art);
    // contact occlusion: mat window edge onto the art (stronger at top), frame lip onto the mat
    const aoArt = edgeAO(back[2] - back[0], back[3] - back[1], 0.006, [0.5, 0.28, 0.18, 0.28]); aoArt.position.z = zPic + 0.0002; nu.add(aoArt);
    const aoMat = edgeAO(fi[2] - fi[0], fi[3] - fi[1], 0.012, [0.32, 0.2, 0.12, 0.2], 700); aoMat.position.set((fi[0] + fi[2]) / 2, (fi[1] + fi[3]) / 2, zMatF + 0.0002); nu.add(aoMat);
    // glass: reflection-only layer (additive) just under the lip
    const glass = new THREE.Mesh(new THREE.PlaneGeometry(mo[2] - mo[0], mo[3] - mo[1]), glassMat); glass.position.set((mo[0] + mo[2]) / 2, (mo[1] + mo[3]) / 2, zGlass); glass.renderOrder = 3; nu.add(glass); glasses.push(glass);
    // a faint diagonal sheen on the glass, the way a window's light lies across framed glass
    { const gw = mo[2] - mo[0], gh = mo[3] - mo[1];
      const sheen = new THREE.Mesh(new THREE.PlaneGeometry(gw, gh), new THREE.MeshBasicMaterial({ map: sheenTex(), transparent: true, opacity: 0.03, blending: THREE.AdditiveBlending, depthWrite: false }));
      sheen.position.set((mo[0] + mo[2]) / 2, (mo[1] + mo[3]) / 2, zGlass + 0.0002); sheen.renderOrder = 4; nu.add(sheen); glasses.push(sheen); }
    // soft drop shadow on the wall + tight contact shadow around the moulding
    const OW = fo[2] - fo[0] + 2 * bs, OH = fo[3] - fo[1] + 2 * bs, cx = (fo[0] + fo[2]) / 2, cy = (fo[1] + fo[3]) / 2;
    const s1 = softShadow(OW, OH, 0.08, 0.03, 0.34); s1.position.set(cx, cy - 0.014, z0 + 0.0001); nu.add(s1);
    const s2 = softShadow(OW, OH, 0.03, 0.005, 0.38); s2.position.set(cx, cy - 0.003, z0 + 0.0002); nu.add(s2);
  };

  fix('posters pillars gallery frame', () => galleryFrame([-0.85, 1.56, 1.575], 0.062, 0.010));
  fix('posters cliffs gallery frame', () => galleryFrame([1.795, 1.62, 0.72], 0.062, 0.010));

  // room reflection for glass and metal: capture once things have settled, then refresh once
  const doEnv = () => captureEnv(glasses) && log('ok', 'posters env');
  setTimeout(doEnv, 4000);
  setTimeout(doEnv, 15000);
}
