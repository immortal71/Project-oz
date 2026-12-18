// Wall prints (v28): real public-domain images in oak frames with white mats
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const THREE = (window.__v && window.__v.THREE) || null;
if (THREE && !R.params.get('prints')) {
  const { scene } = R;
  const tl = new THREE.TextureLoader();
  const defs = [
    ['art/print_quote_everyday.webp', 0.44, 0.44, [-1.795, 1.55, 1.10], Math.PI / 2],
    ['art/print_cosmiccliffs.webp', 0.56, 0.40, [1.795, 1.62, 0.72], -Math.PI / 2],
    // v24: Hubble's Pillars of Creation (2014 WFC3/UVIS view, NASA/ESA/Hubble Heritage Team) above the bed, facing the desk.
    // The 1995 WFPC2 image had a black stepped corner from the camera's chip layout; this full-frame version has none.
    ['art/print_pillars_2014.webp', 0.50, 0.522, [-0.85, 1.56, 1.575], Math.PI],
  ];
  const oak = new THREE.MeshStandardMaterial({ color: 0xc9a46c, roughness: 0.6 });
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 20, 64, 64, 64); gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const shadowTex = new THREE.CanvasTexture(c);
  for (const [file, w, h, pos, ry] of defs) {
    const grp = new THREE.Group();
    const mt = 0.05, fw = 0.02, d = 0.025, ow = w + 2 * mt, oh = h + 2 * mt;
    for (const [bw, bh, bx, by] of [[ow + 2 * fw, fw, 0, oh / 2 + fw / 2], [ow + 2 * fw, fw, 0, -oh / 2 - fw / 2], [fw, oh, ow / 2 + fw / 2, 0], [fw, oh, -ow / 2 - fw / 2, 0]]) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(bw, bh, d), oak); m.position.set(bx, by, d / 2); m.castShadow = true; grp.add(m);
    }
    const mat = new THREE.Mesh(new THREE.PlaneGeometry(ow, oh), new THREE.MeshStandardMaterial({ color: 0xe9e5dc, roughness: 0.9, envMapIntensity: 0.25 })); mat.position.z = 0.006; grp.add(mat);
    const tex = tl.load(file); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 16;
    const pic = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, color: 0xe6e3dc, roughness: 0.85, metalness: 0, envMapIntensity: 0.25 })); pic.position.z = 0.0075; grp.add(pic);
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(ow + 0.2, oh + 0.2), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, opacity: 0.3, depthWrite: false })); sh.position.set(0, -0.008, 0.001); grp.add(sh);
    grp.position.set(...pos); grp.rotation.y = ry; scene.add(grp);
  }
  // hairline wall seams at the window edges above the curtain rod: 14 mm strips shaded to match the wall
  const SEAM = [[[93, 97, 86], [147, 163, 133], [143, 159, 129], [142, 158, 128], [142, 157, 128], [142, 158, 128], [139, 155, 127], [115, 130, 104], [98, 108, 88], [119, 129, 107], [114, 125, 103], [137, 151, 122], [136, 149, 120], [136, 149, 119], [134, 148, 117], [135, 149, 118], [135, 148, 118], [134, 147, 117], [134, 146, 117], [134, 146, 117], [133, 145, 116], [132, 143, 115], [132, 142, 115], [131, 142, 114], [131, 142, 114], [131, 140, 112], [128, 138, 110], [127, 136, 110], [125, 135, 109], [125, 134, 108], [123, 133, 107], [121, 131, 105], [122, 131, 104], [121, 130, 104], [119, 128, 103], [117, 127, 101], [117, 125, 100], [116, 123, 99], [115, 121, 97], [114, 121, 97], [114, 121, 96], [115, 122, 97], [113, 119, 97], [111, 116, 94], [110, 116, 93], [108, 114, 92], [108, 113, 92], [102, 110, 89], [201, 194, 181], [200, 193, 180], [199, 193, 179], [199, 192, 179], [198, 192, 178], [197, 192, 178], [199, 192, 178], [198, 192, 177], [198, 191, 177], [197, 192, 178], [197, 191, 177], [197, 190, 177], [197, 190, 177], [197, 189, 176], [195, 190, 176], [196, 189, 175]], [[79, 86, 74], [117, 126, 108], [138, 147, 129], [148, 157, 137], [154, 163, 142], [160, 167, 147], [156, 164, 143], [45, 49, 39], [104, 113, 85], [117, 127, 105], [116, 126, 102], [255, 255, 255], [125, 139, 105], [135, 149, 118], [136, 149, 119], [135, 148, 118], [134, 147, 117], [133, 145, 116], [134, 145, 116], [134, 145, 116], [132, 143, 115], [131, 142, 114], [131, 142, 113], [129, 140, 112], [129, 141, 111], [129, 140, 111], [130, 141, 111], [127, 139, 110], [126, 136, 108], [126, 136, 107], [127, 135, 108], [126, 134, 107], [123, 131, 104], [122, 130, 104], [122, 130, 103], [121, 129, 102], [119, 127, 100], [118, 125, 99], [118, 126, 99], [118, 124, 98], [116, 122, 96], [114, 121, 95], [113, 120, 94], [112, 118, 93], [110, 115, 91], [107, 112, 88], [105, 110, 86], [101, 106, 85], [202, 195, 182], [200, 193, 180], [199, 193, 179], [198, 193, 179], [198, 192, 179], [198, 191, 178], [197, 191, 178], [198, 192, 177], [197, 191, 177], [197, 192, 177], [197, 189, 177], [197, 190, 177], [197, 190, 176], [197, 190, 177], [195, 190, 176], [196, 190, 176]]];
  [-0.2, 0.8].forEach((x, k) => {
    const cv = document.createElement('canvas'); cv.width = 1; cv.height = 64; const g2 = cv.getContext('2d');
    SEAM[k].forEach((v, i) => { g2.fillStyle = `rgb(${v[0]},${v[1]},${v[2]})`; g2.fillRect(0, 63 - i, 1, 1); });
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.014, 0.76), new THREE.MeshBasicMaterial({ map: t })); m.position.set(x, 2.49, -1.575); scene.add(m);
  });
  // stepped baked blob on the back wall above the right bookcase
  try { console.warn('v28 notch', JSON.stringify(healNotch(scene, THREE, [1.2, 1.76, 1.8, 1.96]))); } catch (e) { console.warn('v28 notch fail', e.message); }
  console.warn('v28 prints ok');
}

function healNotch(scene, THREE, rect) {
  const w = scene.getObjectByName('w_back'); const lm = w && w.material.lightMap;
  if (!lm || !lm.image || !lm.image.getContext) return 'no lightmap canvas';
  scene.updateMatrixWorld(true);
  const rc = new THREE.Raycaster(); const W = lm.image.width, H = lm.image.height;
  const px = (x, y) => { rc.set(new THREE.Vector3(x, y, -1.3), new THREE.Vector3(0, 0, -1)); const h = rc.intersectObject(w, false)[0]; return h && h.uv1 ? [h.uv1.x * W, (1 - h.uv1.y) * H] : null; };
  const pts = [px(rect[0], rect[1]), px(rect[2], rect[1]), px(rect[0], rect[3]), px(rect[2], rect[3])];
  if (pts.some(p => !p)) return 'uv miss';
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  const X0 = Math.floor(Math.min(...xs)) - 6, X1 = Math.ceil(Math.max(...xs)) + 6, Y0 = Math.floor(Math.min(...ys)) - 6, Y1 = Math.ceil(Math.max(...ys)) + 6;
  const g = lm.image.getContext('2d'), Wd = X1 - X0, Hd = Y1 - Y0;
  const img = g.getImageData(X0, Y0, Wd, Hd), d = img.data, mask = new Uint8Array(Wd * Hd);
  const m = 6;
  for (let y = 0; y < Hd; y++) for (let x = 0; x < Wd; x++) if (x >= m && x < Wd - m && y >= m && y < Hd - m) mask[y * Wd + x] = 1;
  for (let it = 0; it < 400; it++) {
    for (let y = 1; y < Hd - 1; y++) for (let x = 1; x < Wd - 1; x++) {
      const i = y * Wd + x; if (mask[i] !== 1) continue; const sum = [0, 0, 0]; let n = 0;
      for (const j of [i - 1, i + 1, i - Wd, i + Wd]) if (mask[j] !== 1) { for (let k = 0; k < 3; k++) sum[k] += d[j * 4 + k]; n++; }
      if (n) { for (let k = 0; k < 3; k++) d[i * 4 + k] = sum[k] / n; mask[i] = 2; }
    }
    let left = 0; for (let i = 0; i < mask.length; i++) { if (mask[i] === 2) mask[i] = 3; else if (mask[i] === 1) left++; }
    if (!left) break;
  }
  for (let it = 0; it < 30; it++) for (let y = 1; y < Hd - 1; y++) for (let x = 1; x < Wd - 1; x++) { const i = y * Wd + x; if (mask[i] !== 3) continue; for (let k = 0; k < 3; k++) d[i * 4 + k] = (d[(i - 1) * 4 + k] + d[(i + 1) * 4 + k] + d[(i - Wd) * 4 + k] + d[(i + Wd) * 4 + k]) / 4; }
  g.putImageData(img, X0, Y0); lm.needsUpdate = true; return [X0, Y0, Wd, Hd];
}
