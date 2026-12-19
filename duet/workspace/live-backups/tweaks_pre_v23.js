// v20 detail pass: runs once the room has loaded.
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { scene, params } = R;
const q = params.get('dump');
if (q !== null) {
  const v = new R.T.Vec3(), out = [];
  scene.updateMatrixWorld(true);
  for (const [k, g] of Object.entries(R.objs)) {
    g.traverse(o => {
      if (!o.isMesh) return;
      const path = []; let p = o; while (p && p !== g) { if (p.name) path.unshift(p.name); p = p.parent; }
      const line = `${k} | ${path.join('/')} | mat=${o.material?.name} | ${o.getWorldPosition(v).toArray().map(x => x.toFixed(3)).join(',')}`;
      if (!q || line.toLowerCase().includes(q.toLowerCase())) out.push(line);
    });
  }
  const pre = document.createElement('pre');
  pre.style.cssText = 'position:fixed;inset:0;margin:0;overflow:auto;background:#fff;color:#000;font:11px monospace;z-index:9;white-space:pre-wrap';
  pre.textContent = `${out.length} meshes\n` + out.join('\n');
  document.body.appendChild(pre);
}

// ---- detail fixes (v20) ----
const T = R.T, renderer = R.renderer, camera = R.camera;
scene.updateMatrixWorld(true);
const log = (...a) => console.warn('v20fix', ...a);
const findAll = (root, fn) => { const out = []; root.traverse(o => { if (fn(o)) out.push(o); }); return out; };
const byName = (root, n) => findAll(root, o => o.name === n)[0];
const mats = o => (Array.isArray(o.material) ? o.material : [o.material]).filter(Boolean);
const wp = o => o.getWorldPosition(new T.Vec3());
const near = (o, x, y, z, e = 2e-3) => { const p = o.position; return Math.abs(p.x - x) < e && Math.abs(p.y - y) < e && Math.abs(p.z - z) < e; };
const curve = pts => new T.Curve(pts.map(p => new T.Vec3(...p)));
const radial = (soft = 0.5) => {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 64 * (1 - soft), 64, 64, 64);
  gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); const t = new T.CanvasTex(c); return t;
};
const shadowMat = (op, soft) => new T.Basic({ color: 0x000000, alphaMap: radial(soft), transparent: true, opacity: op, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };

// R10b: baked marks on the back wall near the brass hook (a thin diagonal streak and a ring)
const wallFix = () => {
  const w = byName(R.objs.room, 'w_back'); const lm = w && w.material.lightMap;
  if (!lm || !lm.image || !lm.image.getContext) return false;
  const rc = new T.Ray(); rc.set(new T.Vec3(-1.6, 1.55, -1.3), new T.Vec3(0, 0, -1));
  const h = rc.intersectObject(w, false)[0];
  if (!h || !h.uv1 || Math.abs(h.uv1.x - 0.8268) > 0.003 || Math.abs(h.uv1.y - 0.0677) > 0.003) { log('wall atlas moved, skip'); return true; }
  const c = lm.image, g = c.getContext('2d');
  const seg = (px, py, ax, ay, bx, by) => { const vx = bx - ax, vy = by - ay, t = Math.max(0, Math.min(1, ((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy))); return Math.hypot(px - ax - t * vx, py - ay - t * vy); };
  const heal = (X0, Y0, W, H, inMask) => {
    const img = g.getImageData(X0, Y0, W, H), d = img.data, mask = new Uint8Array(W * H);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (inMask(x + X0, y + Y0)) mask[y * W + x] = 1;
    for (let it = 0; it < 60; it++) {
      for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
        const i = y * W + x; if (mask[i] !== 1) continue; const sum = [0, 0, 0]; let n = 0;
        for (const j of [i - 1, i + 1, i - W, i + W]) if (mask[j] !== 1) { for (let k = 0; k < 3; k++) sum[k] += d[j * 4 + k]; n++; }
        if (n) { for (let k = 0; k < 3; k++) d[i * 4 + k] = sum[k] / n; mask[i] = 2; }
      }
      for (let i = 0; i < mask.length; i++) if (mask[i] === 2) mask[i] = 3;
    }
    for (let it = 0; it < 20; it++) for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
      const i = y * W + x; if (mask[i] !== 3) continue;
      for (let k = 0; k < 3; k++) d[i * 4 + k] = (d[(i - 1) * 4 + k] + d[(i + 1) * 4 + k] + d[(i - W) * 4 + k] + d[(i + W) * 4 + k]) / 4;
    }
    g.putImageData(img, X0, Y0);
  };
  // diagonal streak and ring by the brass hook
  heal(1610, 1860, 80, 95, (px, py) => seg(px, py, 1621, 1866, 1665, 1935) <= 2.6 || Math.hypot(px - 1672.5, py - 1939.5) <= 5.5);
  // two dark dots on the wall between the shelf and the window
  heal(1532, 1886, 66, 22, (px, py) => Math.hypot(px - 1543, py - 1896.5) <= 3.5 || Math.hypot(px - 1586.5, py - 1897) <= 3);
  lm.needsUpdate = true; return true;
};
{ let tries = 0; const tick = () => { let done = false; try { done = wallFix(); } catch (e) { log('FAIL wall', e.message); done = true; } if (done) log('ok wall marks'); else if (++tries < 80) setTimeout(tick, 250); }; tick(); }

// R3 (v22): one sticky-note sheet becomes three separate notes on the wall left of the window.
// Found by its texture, not its position, so a resized sheet still gets split. Notes get a corner curl, a soft shadow and paper grain.
fix('sticky notes', () => {
  const old = findAll(scene, o => o.isMesh && o.geometry && o.geometry.type === 'PlaneGeometry' && /notes_c_sticky_notes/.test(o.material?.map?.image?.src || ''))[0];
  if (!old) throw new Error('notes_c not found');
  old.visible = false;
  const src = old.material.map;
  const S = 0.19 * 1.18; // sheet size: a little larger than real 3-inch notes so the writing reads from the room view
  const grain = new Image(); grain.src = 'art/paper_grain_normal.webp';
  const gTex = new T.CanvasTex(grain); grain.onload = () => { gTex.needsUpdate = true; };
  gTex.wrapS = gTex.wrapT = 1000; gTex.repeat.set(3, 3);
  const notes = [ // px rect in the 1024 sheet, centre on wall, rotation, bottom curl, corner lift, tint
    [[30, 35, 455, 460], -0.418, 1.402, 0.035, 0.010, 0.006, [1.00, 0.99, 0.96]],
    [[530, 45, 950, 465], -0.303, 1.394, -0.028, 0.008, 0.007, [0.98, 1.00, 0.98]],
    [[280, 540, 690, 950], -0.362, 1.288, 0.014, 0.011, 0.005, [1.00, 0.98, 0.99]],
  ];
  notes.forEach(([[x0, y0, x1, y1], cx, cy, rz, curl, lift, tint], k) => {
    const w = (x1 - x0) / 1024 * S, h = (y1 - y0) / 1024 * S;
    const geo = new T.Plane(w, h, 8, 12); const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const t = (h / 2 - pos.getY(i)) / h, u = pos.getX(i) / (w / 2); // t: 0 top (glue strip) .. 1 bottom; u: -1 .. 1
      const bottom = curl * Math.max(0, t - 0.35) ** 2 / 0.4225;
      const corner = lift * Math.max(0, t - 0.6) ** 2 / 0.16 * Math.max(0, k === 1 ? -u : u) ** 2; // one lower corner peels a little
      pos.setZ(i, bottom + corner);
    }
    geo.computeVertexNormals();
    const map = src.clone(); map.repeat.set((x1 - x0) / 1024, (y1 - y0) / 1024); map.offset.set(x0 / 1024, 1 - y1 / 1024); map.anisotropy = 16; map.needsUpdate = true;
    const m = new T.Std({ map, roughness: 0.86, alphaTest: 0.5, normalMap: gTex, side: 2 });
    m.normalScale = new T.V2(0.35, 0.35); m.color.setRGB(...tint);
    const p = new T.Mesh(geo, m); p.position.set(cx, cy, -1.5966 + k * 0.0004); p.rotation.z = rz; p.castShadow = true; p.receiveShadow = true; scene.add(p);
    // soft shadow under the free edge: darker toward the curled bottom
    const sh = new T.Mesh(new T.Plane(w * 1.06, h * 0.9), shadowMat(0.26, 0.45));
    sh.position.set(cx + 0.002, cy - 0.008, -1.5969 + k * 0.0004); sh.rotation.z = rz; sh.renderOrder = 2; scene.add(sh);
  });
});

// R4: the loose cheat-sheet hung off the desk edge; tuck it under the notepad
fix('loose paper', () => {
  const p = findAll(scene, o => o.isMesh && o.geometry && o.geometry.type === 'PlaneGeometry' && near(o, -0.37, 0.7515, -1.31))[0];
  if (!p) throw new Error('notes_a not found');
  p.position.set(-0.462, 0.7512, -1.285);
});

// R8: mug glaze and coffee, contact shadows, pen, USB-C cable
fix('mug', () => {
  findAll(R.objs.w2_mug, o => o.isMesh).forEach(o => mats(o).forEach(m => {
    if (m.name === 'mug_glaze') { m.roughness = 0.15; m.needsUpdate = true; }
    if (m.name === 'mug_coffee') { m.roughness = 0.05; m.metalness = 0; if (m.color) m.color.multiplyScalar(0.85); m.needsUpdate = true; }
  }));
});
const blob = (x, y, z, w, d, op, soft = 0.6, rot = 0) => { const p = new T.Mesh(new T.Plane(w, d), shadowMat(op, soft)); p.rotation.set(-Math.PI / 2, 0, rot); p.position.set(x, y, z); p.renderOrder = 2; scene.add(p); return p; };
fix('desk contact shadows', () => {
  blob(-0.415, 0.7504, -1.075, 0.13, 0.13, 0.55, 0.55);             // mug
  blob(-0.470, 0.7504, -1.460, 0.095, 0.17, 0.45, 0.45);            // phone (phone sits on the notepad edge)
  blob(-1.300, 0.7503, -1.210, 0.45, 0.45, 0.35, 0.25);             // chessboard
});
fix('wall contact shadows', () => {
  // clock: soft disc on the wall, a little below the rim
  const c = new T.Mesh(new T.Circle(0.172, 48), shadowMat(0.32, 0.35)); c.position.set(-1.0, 2.158, -1.5992); c.renderOrder = 2; scene.add(c);
  // calendar: soft rectangle just behind the page, on the side wall
  const cal = R.objs.calendar; let mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  findAll(cal, o => o.isMesh && o.visible).forEach(o => { o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox;
    for (const xx of [b.min.x, b.max.x]) for (const yy of [b.min.y, b.max.y]) for (const zz of [b.min.z, b.max.z]) { const v = new T.Vec3(xx, yy, zz).applyMatrix4(o.matrixWorld); ['x', 'y', 'z'].forEach((a, i) => { mn[i] = Math.min(mn[i], v[a]); mx[i] = Math.max(mx[i], v[a]); }); } });
  log('calendar box', mn.map(v => v.toFixed(3)), mx.map(v => v.toFixed(3)));
  const wallX = mn[0] - 0.0005, hgt = mx[1] - mn[1], wid = mx[2] - mn[2];
  const s = new T.Mesh(new T.Plane(wid * 1.12, hgt * 0.9), shadowMat(0.28, 0.3)); s.rotation.y = Math.PI / 2;
  s.position.set(wallX, (mn[1] + mx[1]) / 2 - 0.012, (mn[2] + mx[2]) / 2 + 0.004); s.renderOrder = 2; scene.add(s);
});
fix('pen', () => {
  const pen = byName(R.objs.w2_sticky, 'pen'); if (!pen) throw new Error('pen not found');
  const w = wp(pen); w.x -= 0.06; pen.parent.updateMatrixWorld(true); pen.position.copy(pen.parent.worldToLocal(w));
});
fix('usb-c cable', () => {
  // v23: the laptop sits further left than when this was first drawn, so the old run hid under it; plug into the right side and lay the lead over the notepad to the monitor stand
  const pts = [[-0.596, 0.7575, -1.214], [-0.578, 0.7650, -1.232], [-0.566, 0.7692, -1.300], [-0.580, 0.7692, -1.395], [-0.622, 0.7692, -1.455], [-0.648, 0.7660, -1.488], [-0.664, 0.7545, -1.503], [-0.688, 0.7545, -1.518], [-0.702, 0.762, -1.518], [-0.704, 0.80, -1.517], [-0.703, 0.95, -1.516]];
  const geo = new T.Tube(curve(pts), 140, 0.0021, 8, false);
  const m = new T.Std({ color: 0x1b1b1d, roughness: 0.55 });
  const t = new T.Mesh(geo, m); t.castShadow = true; t.receiveShadow = true; scene.add(t);
  const plug = new T.Mesh(new T.Cyl(0.0034, 0.0034, 0.020, 12), new T.Std({ color: 0x2a2a2c, roughness: 0.4, metalness: 0.2 }));
  plug.rotation.set(0, 0, Math.PI / 2); plug.position.set(-0.604, 0.7575, -1.213); scene.add(plug);
});

// R9: sharper textures; screens keep their own brightness (already 1.4 / 1.55)
fix('anisotropy + screens', () => {
  const max = Math.min(matchMedia('(pointer: coarse)').matches ? 4 : 8, renderer.capabilities.getMaxAnisotropy()); let n = 0;
  scene.traverse(o => { if (!o.isMesh) return; mats(o).forEach(m => {
    for (const k of ['map', 'normalMap', 'roughnessMap', 'emissiveMap', 'metalnessMap', 'alphaMap']) { const t = m[k]; if (t && t.anisotropy < max) { t.anisotropy = max; if (t.image) t.needsUpdate = true; n++; } }
    if (m.name === 'M_laptop_screen' || m.name === 'mon_screen') { if (m.emissiveIntensity < 1.2) m.emissiveIntensity = 1.2; }
  }); });
  log('anisotropy set on', n, 'textures');
});

// R10c: a student lanyard on the empty brass hook
fix('lanyard', () => {
  const tag = byName(R.objs.room, 'obj_room_pennant_tag'); if (tag) tag.visible = false;
  const c = document.createElement('canvas'); c.width = 324; c.height = 516; const g = c.getContext('2d');
  g.fillStyle = '#f4f2ec'; g.fillRect(0, 0, 324, 516);
  g.fillStyle = '#1f3a5f'; g.fillRect(0, 0, 324, 128);
  g.fillStyle = '#e9edf3'; g.font = '600 44px BarlowSB, sans-serif'; g.textAlign = 'center'; g.fillText('STUDENT', 162, 82);
  g.fillStyle = '#c9ccd2'; g.fillRect(92, 158, 140, 170);
  g.fillStyle = '#9aa0a8'; g.beginPath(); g.arc(162, 225, 38, 0, Math.PI * 2); g.fill(); g.beginPath(); g.ellipse(162, 330, 66, 56, 0, Math.PI, 0); g.fill();
  g.fillStyle = '#2b2b2b'; g.fillRect(56, 356, 212, 18); g.fillStyle = '#8a8a8a'; g.fillRect(84, 388, 156, 12);
  g.fillStyle = '#111'; let x = 52; for (let i = 0; i < 46; i++) { const w = [2, 3, 5][(i * 7) % 3]; if (i % 4 !== 3) g.fillRect(x, 428, w, 52); x += w + 2; if (x > 270) break; }
  g.fillStyle = '#e9edf3'; g.fillRect(132, 16, 60, 12);
  const tex = new T.CanvasTex(c); tex.colorSpace = 'srgb'; tex.anisotropy = 16;
  // the card goes up at once; its title is redrawn when the font arrives
  new FontFace('BarlowSB', 'url(./fonts/Barlow-SemiBold.ttf)').load().then(f => { document.fonts.add(f); g.fillStyle = '#1f3a5f'; g.fillRect(0, 30, 324, 98); g.fillStyle = '#e9edf3'; g.font = '600 44px BarlowSB, sans-serif'; g.fillText('STUDENT', 162, 82); tex.needsUpdate = true; }).catch(() => {});
  const card = new T.Mesh(new T.Plane(0.054, 0.086), new T.Phys({ map: tex, roughness: 0.35, clearcoat: 0.6, clearcoatRoughness: 0.15 }));
  card.position.set(-1.426, 1.612, -1.5885); card.rotation.z = 0.04; card.castShadow = true; card.receiveShadow = true; scene.add(card);
  const strap = new T.Std({ color: 0x1f3a5f, roughness: 0.8 });
  for (const s of [-1, 1]) {
    const pts = [[-1.420 + s * 0.004, 1.822, -1.552], [-1.420 + s * 0.006, 1.80, -1.561], [-1.423 + s * 0.006, 1.74, -1.574], [-1.425 + s * 0.003, 1.68, -1.584], [-1.426, 1.662, -1.587]];
    const tb = new T.Mesh(new T.Tube(curve(pts), 40, 0.0022, 6, false), strap); tb.castShadow = true; scene.add(tb);
  }
  const top = new T.Mesh(new T.Tube(curve([[-1.416, 1.822, -1.552], [-1.420, 1.827, -1.550], [-1.424, 1.822, -1.552]]), 12, 0.0022, 6, false), strap); scene.add(top);
  const clip = new T.Mesh(new T.Cyl(0.004, 0.004, 0.012, 10), new T.Std({ color: 0xb8b8bc, metalness: 0.9, roughness: 0.3 })); clip.position.set(-1.426, 1.657, -1.5875); scene.add(clip);
  // soft wall shadow behind the card
  const sh = new T.Mesh(new T.Plane(0.07, 0.10), shadowMat(0.3, 0.45)); sh.position.set(-1.424, 1.606, -1.5992); sh.renderOrder = 2; scene.add(sh);
});

// R10d: trim the telescope sliver at the right edge of the default view
if (!params.get('cam')) fix('fov', () => { const f = camera.fov; camera.fov = f * 0.98; camera.updateProjectionMatrix(); log('fov', f, '->', camera.fov); });

// ---- committee fixes (v21) ----
// R11a: pinned papers (training plan left of the whiteboard, room sketch above the monitor) read washed out: darken the ink, add a soft wall shadow
fix('papers', () => {
  const ps = findAll(scene, o => o.isMesh && !o.name && o.parent === scene && (near(o, -1.3, 1.22, -1.597) || near(o, -1.797, 1.5, 0.55)));
  for (const o of ps) {
    const m = o.material, img = m.map && m.map.image; if (!img) continue;
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d'); g.drawImage(img, 0, 0);
    const d = g.getImageData(0, 0, c.width, c.height), a = d.data;
    for (let i = 0; i < a.length; i += 4) { const l = (a[i] + a[i + 1] + a[i + 2]) / 765, ink = Math.min(1, Math.max(0, (0.86 - l) / 0.42)); for (let k = 0; k < 3; k++) a[i + k] = 243 - ink * (243 - a[i + k] * 0.45); }
    g.putImageData(d, 0, 0);
    const t = new T.CanvasTex(c); t.colorSpace = 'srgb'; t.flipY = m.map.flipY; t.anisotropy = 8; t.wrapS = m.map.wrapS; t.wrapT = m.map.wrapT; m.map = t; m.roughness = 0.85; m.needsUpdate = true;
    o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox, w = (b.max.x - b.min.x) * 1.08, h = (b.max.y - b.min.y) * 1.06;
    const sh = new T.Mesh(new T.Plane(w, h), shadowMat(0.22, 0.35)); sh.quaternion.copy(o.quaternion); sh.position.copy(o.position);
    const nrm = new T.Vec3(0, 0, 1).applyQuaternion(o.quaternion); sh.position.addScaledVector(nrm, -0.0015); sh.position.y -= 0.006; sh.renderOrder = 2; scene.add(sh);
  }
  log('papers', ps.length);
});
// R11b: the black bookend plate sat in front of the face-out ISLP cover and read as a missing texture: drop the plate, keep its base
fix('bookend', () => {
  const o = byName(scene, 'obj_wallshelf_a_books_1'); o.updateMatrixWorld(true);
  const g = o.geometry, P = g.attributes.position, U = g.attributes.uv, I = g.index, v = new T.Vec3(); let n = 0;
  for (let t = 0; t < I.count / 3; t++) {
    const ids = [0, 1, 2].map(k => I.getX(t * 3 + k));
    if (!ids.every(i => Math.abs(U.getX(i) - 0.104) < 0.003 && Math.abs(U.getY(i) - 0.896) < 0.003)) continue;
    let cx = 0, cz = 0, ymax = -9; for (const i of ids) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); cx += v.x / 3; cz += v.z / 3; ymax = Math.max(ymax, v.y); }
    if (cx > -0.9855 && cx < -0.978 && cz > -1.535 && cz < -1.405 && ymax > 1.56 && ymax < 1.70) { I.setX(t * 3 + 1, ids[0]); I.setX(t * 3 + 2, ids[0]); n++; }
  }
  I.needsUpdate = true; log('bookend tris removed', n);
});
// R11c: chess felt read as glowing green rings; coffee reads as a flat black disc
fix('felt + coffee', () => { scene.traverse(o => { if (!o.isMesh) return; mats(o).forEach(m => {
  if (m.name === 'M_chess_felt_baize' && !m.userData.v21) { m.color.setHex(0x1b2b20); m.userData.v21 = 1; m.needsUpdate = true; }
  if (m.name === 'mug_coffee' && !m.userData.v21) { m.color.setHex(0x2a1608); m.roughness = 0.06; m.envMapIntensity = 1.2; m.userData.v21 = 1; m.needsUpdate = true; }
}); }); });
// R11e: small screens skip the ambient-occlusion pass
fix('mobile', () => { if (matchMedia('(max-width: 720px)').matches && window.__v && window.__v.gtao) { window.__v.gtao.enabled = false; log('gtao off on small screen'); } });

// ---- v22 polish ----
// R12a: whiteboard read flat and grey; give it a soft baked light falloff from the window side and a cleaner gloss, ink keeps its contrast
fix('whiteboard light', () => {
  let n = 0;
  scene.traverse(o => { if (!o.isMesh) return; mats(o).forEach(m => {
    if (m.name !== 'M_whiteboard_surface' || m.userData.v22) return;
    m.envMapIntensity = 1.4; if ('clearcoat' in m) { m.clearcoat = 0.55; m.clearcoatRoughness = 0.05; }
    const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
    const gr = g.createRadialGradient(150, 40, 10, 140, 90, 230);
    gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.55, '#b8b8b8'); gr.addColorStop(1, '#6a6a6a');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    const t = new T.CanvasTex(c); t.channel = 0; t.colorSpace = ''; m.lightMap = t; m.lightMapIntensity = 0.85;
    m.userData.v22 = 1; m.needsUpdate = true; n++;
  }); });
  if (!n) throw new Error('whiteboard surface not found');
});
// R12b: headphones hung straight down over the training chart; move them to the monitor's left corner, angled, so the screen shows, and give the plastic, pads and sliders a cleaner finish
fix('headphones', () => {
  const h = R.objs.w2_headphones; if (!h) throw new Error('headphones not found');
  h.position.x = -1.118; h.userData.shifted = true; h.rotation.y = -0.44;
  findAll(h, o => o.isMesh).forEach(o => { o.castShadow = true; mats(o).forEach(m => {
    if (m.userData.v22) return; m.userData.v22 = 1;
    if (m.name === 'hp2_plastico' || m.name === 'hp2_negro') { m.roughness = 0.38; m.metalness = 0; }
    if (m.name === 'hp2_suave') { m.roughness = 0.62; m.metalness = 0; if ('sheen' in m) { m.sheen = 0.4; m.sheenRoughness = 0.6; } }
    if (m.name === 'hp2_dorado' || m.name === 'hp2_masdorado') { m.metalness = 1; m.roughness = 0.28; }
    m.needsUpdate = true;
  }); });
});
