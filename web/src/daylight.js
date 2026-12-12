// Daytime look for the room: sun through the window, painted walls with one sage accent wall,
// an oak chevron floor, a plain wool rug and a morning valley outside.
import * as THREE from 'three';

const B = (x, y, z) => new THREE.Vector3(x, z, -y);

function seeded(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

// seamless chevron: 4 columns of 0.3 m, 10 planks tall
function oakFloor() {
  const W = 1024, col = W / 4, pitch = 96, H = pitch * 10;
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d');
  const rnd = seeded(5), tone = Array.from({ length: 40 }, () => ({ l: 45 + rnd() * 7, h: 31 + rnd() * 3, s: 25 + rnd() * 6, seed: 1 + Math.floor(rnd() * 1e6) }));
  for (let i = 0; i < 4; i++) {
    const x0 = i * col, rise = i % 2 ? -col : col;
    g.save(); g.beginPath(); g.rect(x0, 0, col, H); g.clip();
    for (let k = -5; k < 15; k++) {
      const t = tone[i * 10 + ((k % 10) + 10) % 10], y = k * pitch;
      const path = () => { g.beginPath(); g.moveTo(x0, y); g.lineTo(x0 + col, y + rise); g.lineTo(x0 + col, y + rise + pitch); g.lineTo(x0, y + pitch); g.closePath(); };
      path(); g.fillStyle = `hsl(${t.h} ${t.s}% ${t.l}%)`; g.fill();
      g.save(); path(); g.clip();
      const r = seeded(t.seed);
      for (let n = 0; n < 16; n++) { // grain runs along the plank
        const off = r() * pitch;
        g.strokeStyle = `hsla(${t.h - 4}, 40%, ${r() < 0.6 ? 26 : 66}%, ${0.08 + r() * 0.16})`; g.lineWidth = 0.6 + r() * 2.2;
        g.beginPath(); g.moveTo(x0, y + off); g.quadraticCurveTo(x0 + col / 2, y + off + rise / 2 + (r() - 0.5) * 14, x0 + col, y + off + rise); g.stroke();
      }
      g.restore();
      path(); g.strokeStyle = 'rgba(62,38,18,.55)'; g.lineWidth = 1.6; g.stroke();
    }
    g.restore();
    g.fillStyle = 'rgba(62,38,18,.6)'; g.fillRect(x0, 0, 1.6, H);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
  return t;
}

// clear morning over the valley, snow peaks behind
function morning() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 640;
  const g = c.getContext('2d'), r = seeded(11);
  const sky = g.createLinearGradient(0, 0, 0, 640);
  sky.addColorStop(0, '#6fa8e0'); sky.addColorStop(0.6, '#cfe4f5'); sky.addColorStop(1, '#f6ead6');
  g.fillStyle = sky; g.fillRect(0, 0, 1024, 640);
  const ridge = (base, amp, step, color, snow) => {
    const pts = [];
    for (let x = 0; x <= 1024; x += step) pts.push([x, base - r() * amp]);
    g.beginPath(); g.moveTo(0, 640); pts.forEach(([x, y]) => g.lineTo(x, y)); g.lineTo(1024, pts.at(-1)[1]); g.lineTo(1024, 640); g.closePath(); g.fillStyle = color; g.fill();
    if (snow) for (let i = 1; i < pts.length - 1; i++) {
      const [x, y] = pts[i];
      if (y > pts[i - 1][1] || y > pts[i + 1][1]) continue;
      const toward = (p) => [x + (p[0] - x) * 0.42, y + (p[1] - y) * 0.42];
      const a = toward(pts[i - 1]), b = toward(pts[i + 1]);
      g.beginPath(); g.moveTo(x, y); g.lineTo(...a); g.lineTo(x, (a[1] + b[1]) / 2 - 10); g.lineTo(...b); g.closePath(); g.fillStyle = '#fbfdff'; g.fill();
    }
  };
  ridge(380, 190, 90, '#93a9c6', true);
  ridge(440, 80, 70, '#7e9a8c');
  ridge(500, 60, 50, '#62805f');
  for (let x = 0; x < 1024; x += 16 + r() * 18) {
    const w = 16 + r() * 26, h = 22 + r() * 60, y = 600 - h - r() * 30;
    g.fillStyle = ['#d8c3a5', '#c9785a', '#e7ddcd', '#b9a58c'][Math.floor(r() * 4)]; g.fillRect(x, y, w, 640 - y);
    g.fillStyle = 'rgba(60,70,90,.55)'; for (let k = 0; k < 3; k++) g.fillRect(x + 3 + r() * (w - 8), y + 6 + r() * (h - 10), 3, 5);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** Call once, after the room has been restyled and every other light has been added. */
export function daylight({ scene, renderer, room, mobile = false }) {
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.92;
  scene.background = new THREE.Color(0xc9c1b4);
  scene.environmentIntensity = 0.32;

  scene.traverse((o) => { if (o.isLight) o.intensity = 0; }); // the night rig
  scene.add(new THREE.HemisphereLight(0xe8f0ff, 0x8a6c4c, 0.95));
  const sun = new THREE.DirectionalLight(0xffedd0, 3.0);
  sun.position.copy(B(1.7, 5.2, 4.0)); sun.target.position.copy(B(-0.1, 0.1, 0));
  sun.castShadow = true; sun.shadow.mapSize.setScalar(mobile ? 1024 : 2048);
  Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 0.5, far: 14 });
  sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 4;
  const fill = new THREE.DirectionalLight(0xfff4e6, 0.85);
  fill.position.copy(B(-1.6, -5, 3.6));
  const bounce = new THREE.PointLight(0xfff1dc, 2.2, 8, 2);
  bounce.position.copy(B(0.4, -0.3, 2.5));
  scene.add(sun, sun.target, fill, bounce);

  scene.traverse((o) => {
    if (o.isMesh && o.geometry.type === 'PlaneGeometry' && o.geometry.parameters.width === 7) {
      o.material.map = morning(); o.material.color.set(0xffffff); o.material.needsUpdate = true;
      o.scale.set(0.52, 0.62, 1);
    }
  });
  scene.traverse((o) => { // matte the laptop screen and its glass surround so daylight does not wash out the code
    const m = o.isMesh && o.material;
    if (!m || !/^M_laptop_(screen|bezel_glass)$/.test(m.name)) return;
    m.roughnessMap = null; m.metalnessMap = null; m.roughness = 1; m.metalness = 0; m.envMapIntensity = 0; m.needsUpdate = true;
  });
  if (!room) return;

  scene.updateMatrixWorld(true);
  const painted = new Set();
  const oak = new THREE.MeshStandardMaterial({ map: oakFloor(), roughness: 0.48, metalness: 0 });
  room.scene.traverse((o) => {
    if (!o.isMesh) return;
    const m = o.material, name = `${o.name} ${o.parent?.name || ''}`;
    if (/obj_room_floor/.test(name)) { // planar UVs so the pattern keeps its real size on the widened floor
      const pos = o.geometry.attributes.position, uv = new Float32Array(pos.count * 2), v = new THREE.Vector3();
      for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld); uv.set([v.x / 1.2, v.z / 1.125], i * 2); }
      o.geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
      o.material = oak; o.receiveShadow = true;
    } else if (/obj_room_rug/.test(name)) {
      m.map = null; m.color.setRGB(0.80, 0.76, 0.68, THREE.SRGBColorSpace); m.roughness = 1; m.needsUpdate = true;
    } else if (/wall_plaster/.test(m.name) && !painted.has(m)) {
      painted.add(m);
      m.map = null; m.color.setRGB(0.91, 0.89, 0.85, THREE.SRGBColorSpace); m.envMapIntensity = 0.5;
      const before = m.onBeforeCompile;
      m.onBeforeCompile = (sh, r) => { // the back wall (behind desk and window) is painted sage
        before.call(m, sh, r);
        sh.vertexShader = sh.vertexShader
          .replace('#include <common>', '#include <common>\nvarying vec3 vAccentP; varying vec3 vAccentN;')
          .replace('#include <project_vertex>', '#include <project_vertex>\n vAccentP = (modelMatrix * vec4(transformed,1.0)).xyz; vAccentN = normalize(mat3(modelMatrix) * objectNormal);');
        sh.fragmentShader = sh.fragmentShader
          .replace('#include <common>', '#include <common>\nvarying vec3 vAccentP; varying vec3 vAccentN;')
          .replace('#include <color_fragment>', '#include <color_fragment>\n if (vAccentP.z < -1.45 && abs(vAccentN.z) > 0.7) diffuseColor.rgb *= vec3(0.34, 0.45, 0.36);');
      };
      m.customProgramCacheKey = () => 'sage-accent';
      m.needsUpdate = true;
    }
  });
}
