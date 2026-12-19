// Wall prints (v28): real public-domain images in oak frames with white mats
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const THREE = (window.__v && window.__v.THREE) || null;
if (THREE && !R.params.get('prints')) {
  const { scene } = R;
  const tl = new THREE.TextureLoader();
  const defs = [
    ['art/poster_keepcalm.webp', 0.34, 0.508, [-1.795, 1.50, 1.10], Math.PI / 2],
    ['art/print_cosmiccliffs.webp', 0.56, 0.40, [1.795, 1.62, 0.72], -Math.PI / 2],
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
  console.warn('v28 prints ok');
}
