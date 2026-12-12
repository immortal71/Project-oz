import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RGBELoader } from 'three/examples/jsm/loaders/RGBELoader.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/examples/jsm/postprocessing/GTAOPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { RectAreaLightUniformsLib } from 'three/examples/jsm/lights/RectAreaLightUniformsLib.js';

const B = (x, y, z) => new THREE.Vector3(x, z, -y);
const WIDEN = 0.7;                 // metres added to the room on the right so the furniture can breathe
const RIGHT_WALL = 1.8 + WIDEN;
const DEG = Math.PI / 180;
const isMobile = matchMedia('(max-width: 720px), (pointer: coarse)').matches;
const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, isMobile ? 1.5 : 1.75));
renderer.setSize(innerWidth, innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = isMobile ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x070a12);
const pmrem = new THREE.PMREMGenerator(renderer); pmrem.compileEquirectangularShader();
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.09;
// swapped for a real captured night sky below once it loads (CC0, moonless_golf_1k)
(async () => {
  try {
    const t = await fetch('./env/night.hdr.txt').then((r) => r.text());
    const bin = atob(t), u = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
    const tex = await new RGBELoader().loadAsync(URL.createObjectURL(new Blob([u])));
    tex.mapping = THREE.EquirectangularReflectionMapping;
    scene.environment = pmrem.fromEquirectangular(tex).texture;
    scene.environmentIntensity = 0.55;   // image-based ambient now does the work the fake fill was faking
    scene.environmentRotation = new THREE.Euler(0, Math.PI * 0.15, 0);
    tex.dispose();
  } catch (e) { console.warn('hdri', e); }
})();
const camera = new THREE.PerspectiveCamera(38, innerWidth / innerHeight, 0.02, 80);

// lights (same as the site)
const lampSpot = new THREE.SpotLight(0xffb070, 6, 0, 60 * DEG, 0.8, 2);
lampSpot.position.copy(B(-1.25, 1.38, 1.18)); lampSpot.target.position.copy(B(-0.9, 1.2, 0.75));
lampSpot.castShadow = true; lampSpot.shadow.mapSize.set(1024, 1024); lampSpot.shadow.bias = -0.0004; lampSpot.shadow.normalBias = 0.01; lampSpot.shadow.radius = 4; lampSpot.shadow.camera.near = 0.05;
scene.add(lampSpot, lampSpot.target);
const lampBounce = new THREE.PointLight(0xffb070, 0.45, 0, 2); lampBounce.position.copy(B(-1.0, 1.1, 1.3)); scene.add(lampBounce);
const win = new THREE.DirectionalLight(0x7f9cff, 0.35); win.position.copy(B(0.9, 4.5, 3.2)); win.target.position.copy(B(0.1, 0.4, 0.3));
win.castShadow = !isMobile; win.shadow.mapSize.set(1024, 1024); Object.assign(win.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 12 }); win.shadow.bias = -0.0005; win.shadow.radius = 3;
scene.add(win, win.target);
const moon = new THREE.DirectionalLight(0x8ea4ff, 0.06); moon.position.copy(B(2.5, -4, 4)); scene.add(moon);
const glow = new THREE.PointLight(0x9fc0ff, 0.25, 1.4, 2); glow.position.copy(B(-0.8, 1.12, 0.95)); scene.add(glow);
const stair = new THREE.SpotLight(0xffc690, 2.6, 0, 50 * DEG, 0.9, 2); stair.position.copy(B(1.6, -2.4, 1.2)); stair.target.position.copy(B(0.55, -2.4, -0.6)); scene.add(stair, stair.target);
scene.add(new THREE.HemisphereLight(0x33406a, 0x1a1410, 0.04));
RectAreaLightUniformsLib.init();
const shade = new THREE.RectAreaLight(0xffc89a, 14, 0.13, 0.13);   // the lamp's lit opening
shade.position.copy(B(-1.23, 1.36, 1.14)); shade.lookAt(B(-0.95, 1.22, 0.75)); scene.add(shade);
const winArea = new THREE.RectAreaLight(0x90b0ff, 2.6, 1.0, 1.2);  // the window pane itself
winArea.position.copy(B(0.30, 1.56, 1.50)); winArea.lookAt(B(0.30, 0.40, 1.20)); 

// window backdrop
{
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d');
  const sky = g.createLinearGradient(0, 0, 0, 512); sky.addColorStop(0, '#0a1230'); sky.addColorStop(.65, '#1b2d5c'); sky.addColorStop(1, '#2a3a66');
  g.fillStyle = sky; g.fillRect(0, 0, 1024, 512);
  let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 220; i++) { g.fillStyle = `rgba(230,235,255,${r() * .7})`; g.fillRect(r() * 1024, r() * 300, 1.4, 1.4); }
  let x = 0; while (x < 1024) { const w = 18 + r() * 28, h = 30 + r() * 80, y = 512 - h - r() * 40; g.fillStyle = '#0c1226'; g.fillRect(x, y, w, 512 - y);
    for (let k = 0; k < 6; k++) if (r() < .45) { g.fillStyle = 'rgba(255,196,120,.85)'; g.fillRect(x + 3 + r() * (w - 8), y + 4 + r() * (h - 8), 3, 4); } x += w + r() * 6; }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(7, 3.5), new THREE.MeshBasicMaterial({ map: t, toneMapped: false, color: 0x9aa6c8 }));
  m.position.copy(B(0.3, 3.4, 1.3)); scene.add(m);
}

// load
const FILES = { room: 'room.glb', desk: 'desk.glb', chair: 'walnut_chair.glb', bed: 'platform_bed.glb', laptop: 'laptop.glb', lamp: 'lamp.glb', cube: 'rubiks_cube.glb', jar: 'specimen_jar.glb', mug: 'coffee_mug.glb', chess: 'chess.glb', whiteboard: 'whiteboard.glb', telescope: 'telescope.glb', bookshelf: 'bookshelf.glb', wardrobe: 'wardrobe.glb', bike: 'road_bike.glb', shelf: 'wall_shelf.glb', booksA: 'shelf_books_a.glb', booksB: 'shelf_books_b.glb', bag: 'school_bag.glb', calendar: 'wall_calendar.glb', pencup: 'pen_cup.glb', notes: 'sticky_notes.glb', envelope: 'envelope.glb', avatar: 'avatar.glb' };
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
const jget = (u, fb) => fetch(u).then((r) => r.json()).catch(() => fb);
const bar = document.getElementById('ld'); let done = 0; const total = Object.keys(FILES).length;
const [layout] = await Promise.all([jget('./data/room__layout.json', {})]);
const gl = Object.fromEntries(await Promise.all(Object.entries(FILES).map(([k, f]) =>
  fetch(`./models/${f}.txt`).then((r) => r.text()).then((t) => { const bin = atob(t), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return loader.parseAsync(u.buffer, './'); }).then((g) => { bar.style.width = `${++done / total * 100}%`; return [k, g]; }).catch(() => { done++; return [k, null]; }))));
bar.style.opacity = 0;

const L = layout.objects || {}; const roots = {};
const place = (key, g, pos, rot = 0) => { if (!g) return; const r = new THREE.Group(); r.add(g.scene); r.position.copy(B(...pos)); r.rotation.y = rot * DEG; scene.add(r); roots[key] = r; };
place('room', gl.room, [0, 0, 0]);
for (const [key, lk, fb, rot] of [['desk', 'desk', [-.95, 1.29, 0]], ['chair', 'chair', [-.86, .66, 0], 180], ['laptop', 'laptop', [-.8, 1.24, .75]], ['lamp', 'lamp', [-1.45, 1.5, .75], -30], ['cube', 'cube', [-1.02, 1.42, .75], 17], ['jar', 'jar', [-.5, 1.46, .75]], ['mug', 'mug', [-.48, 1.1, .75], 35], ['chess', 'chess', [-1.3, 1.21, .75], 8], ['whiteboard', 'whiteboard', [-1.8, .3, .9], 90], ['telescope', 'telescope', [.3, 1.1, 0], 90], ['envelope', 'envelope', [-1.2, 1.1, .75]]]) {
  const p = L[lk]?.pos || fb; const r = L[lk]?.rot_z_deg ?? (rot || 0); place(key, gl[key], p, r);
}
place('pencup', gl.pencup, [-1.5, 1.2, .75]); place('notes', gl.notes, [-.62, 1.02, .75], -12);
// downloaded models (see CREDITS.md): real size, origin at bottom-centre
place('bookshelf', gl.bookshelf, [1.45, 1.6, 0]);                  // back wall, fully visible beside the window
place('wardrobe', gl.wardrobe, [RIGHT_WALL - .275, .64, 0], -90);  // right wall, its own space
place('bike', gl.bike, [RIGHT_WALL - .30, -.74, 0], 90);           // leaning on the right wall
const shelfD = 0.227 / 2;                               // half the shelf depth, so its flanges touch the wall
place('shelfA', gl.shelf, [-1.0, 1.6 - shelfD, 1.328]);
if (gl.shelf) place('shelfB', { scene: gl.shelf.scene.clone() }, [RIGHT_WALL - shelfD, -.66, 1.328], -90);
place('booksA', gl.booksA, [-1.07, 1.515, 1.55]);
place('booksB', gl.booksB, [RIGHT_WALL - .085, -.66, 1.55], -90);
place('bag', gl.bag, [.30, -1.02, 0], 90);              // by the foot of the bed
place('calendar', gl.calendar, [-1.79, 1.27, 1.12], 90);  // left wall, above the socket
place('bed', gl.bed, [-.815, -1.055, 0]);                // headboard against the left wall
const seat = L.avatar_seat?.pos || [-.86, .68, .45]; place('avatar', gl.avatar, [seat[0], seat[1], 0], 180);

const dimOuter = (m) => { // one double-sided mesh holds both faces, so split them by which way they face
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWP; varying vec3 vWN;')
      .replace('#include <project_vertex>', '#include <project_vertex>\n vWP = (modelMatrix * vec4(transformed,1.0)).xyz; vWN = normalize(mat3(modelMatrix) * objectNormal);');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWP; varying vec3 vWN;')
      .replace('#include <dithering_fragment>', '#include <dithering_fragment>\n { float f = dot(normalize(vWN.xz + 1e-5), normalize(vWP.xz + 1e-5)); float ext = smoothstep(0.2, 0.6, f) * (1.0 - smoothstep(0.6, 0.85, abs(vWN.y))); gl_FragColor.rgb *= mix(1.0, 0.2, ext); }');
  };
  m.needsUpdate = true;
};
scene.traverse((o) => {
  if (/^ph_/.test(o.name) || o.name === 'step_prop_arcade') o.visible = false; // arcade cabinet on the stairs removed
  if (/^obj_room_(shelf_(A|B|books)|backpack|calendar|bed_frame|mattress|duvet|pillow|scuff_bed)/.test(o.name)) o.visible = false; // replaced by the new models
  if (!o.isMesh) return;
  const mats = Array.isArray(o.material) ? o.material : [o.material];
  const see = mats.some((m) => m.transparent || m.transmission > 0 || /glass|water|lens|wing/i.test(m.name + o.name));
  o.castShadow = !see; o.receiveShadow = true;
  for (const m of mats) { if (/^M_room_(wall_plaster|cutface)$/.test(m.name) && !m.userData.dimmed) { m.userData.dimmed = true; m.envMapIntensity = 0.35; dimOuter(m); }
    if (m.transmission > 0) { m.transmission = 0; m.transparent = true; m.opacity = Math.min(m.opacity ?? 1, .28); m.depthWrite = false; } if (m.map) m.map.anisotropy = 8; }
});
// widen the room: push every part of the shell right of x = 1.05 (right wall, floor edge, fixtures) outward.
// The stairs and the window sit left of that line, so they do not move.
if (gl.room) {
  const room = gl.room.scene; scene.updateMatrixWorld(true);
  const v = new THREE.Vector3(), inv = new THREE.Matrix4();
  room.traverse((o) => {
    if (!o.isMesh) return;
    const geo = o.geometry.clone(), src = geo.attributes.position, out = new Float32Array(src.count * 3);
    inv.copy(o.matrixWorld).invert();
    for (let i = 0; i < src.count; i++) { v.fromBufferAttribute(src, i).applyMatrix4(o.matrixWorld); if (v.x > 1.05) v.x += WIDEN; v.applyMatrix4(inv).toArray(out, i * 3); }
    geo.setAttribute('position', new THREE.BufferAttribute(out, 3)); geo.computeBoundingBox(); geo.computeBoundingSphere(); o.geometry = geo;
  });
}
// the chess poster hung behind the wardrobe: move it along the wall, between the wardrobe and the small shelf
const poster = gl.room?.scene.getObjectByName('obj_room_poster_chess'); if (poster) poster.position.z += 0.96;
// deeper, warmer-grey plaster so the walnut and lamp light stand out
const tinted = new Set();
gl.room?.scene.traverse((o) => { const m = o.material; if (m && /wall_plaster/.test(m.name) && !tinted.has(m)) { tinted.add(m); m.color.multiply(new THREE.Color().setRGB(0.36, 0.38, 0.43)); } });
// soft practical light for the right half of the room, which the desk lamp never reaches
const warm = (pos, power, range) => { const l = new THREE.PointLight(0xffb676, power, range, 2); l.position.copy(B(...pos)); scene.add(l); };
warm([RIGHT_WALL - .24, -.66, 1.40], 0.35, 1.6);   // under the right-hand shelf, washing the bike
warm([1.45, 1.22, 2.02], 0.55, 2.0);               // above the bookshelf
warm([1.35, -.15, 2.35], 1.4, 3.6);                // ceiling fill for wardrobe and floor
let mixer = null;
if (gl.avatar) { const a = gl.avatar.animations?.[0]; if (a) { mixer = new THREE.AnimationMixer(gl.avatar.scene); mixer.clipAction(a).play(); } gl.avatar.scene.traverse((o) => { if (o.isSkinnedMesh) o.frustumCulled = false; }); }
// ---- avatar: generic clean face + fresh curly hair (the baked photo-fit head and ribbon hair are replaced)
if (gl.avatar) {
  const av = gl.avatar.scene; av.updateMatrixWorld(true);
  let bodyMat = null, headMat = null, cap = null, headBone = null, headMesh = null, eyesMesh = null;
  av.traverse((o) => {
    if (o.isBone && o.name === 'head') headBone = o;
    if (!o.isMesh) return;
    const n = o.material?.name || '';
    if (/hood$/.test(n) || o.name === 'hood') o.visible = false;
    if (n === 'M_avatar_body_skin') bodyMat = o.material;
    if (n === 'M_avatar_head_skin') { headMat = o.material; headMesh = o; }
    if (n === 'M_avatar_eye') eyesMesh = o;
    if (n === 'M_avatar_hair') o.visible = false;      // old spiky ribbon cards
    if (n === 'M_avatar_hair_cap') cap = o;            // scalp shell, used as the surface to grow curls from
  });
  // face: drop the photo bake, use the body's own average skin tone so head, neck and hands match
  const SKIN = new THREE.Color().setRGB(0.43, 0.28, 0.20, THREE.SRGBColorSpace); // medium brown
  if (headMat) { headMat.map = null; headMat.color.copy(SKIN); headMat.roughness = 0.82; headMat.metalness = 0; headMat.clearcoat = 0; headMat.sheen = 0; if ('specularIntensity' in headMat) headMat.specularIntensity = 0.35; headMat.needsUpdate = true; }
  av.traverse((o) => { if (o.isMesh && o.material?.name === 'M_avatar_body_skin') { o.material.color.copy(new THREE.Color().setRGB(0.92, 0.80, 0.72)); } });
  // hair: instanced helical curls rooted on the scalp shell, riding the head bone
  if (cap && headBone) {
    const pos = cap.geometry.attributes.position, nor = cap.geometry.attributes.normal, idx = cap.geometry.index;
    const skel = cap.skeleton; const hi = skel.bones.indexOf(headBone);
    const toBone = new THREE.Matrix4().copy(skel.boneInverses[hi]).multiply(cap.bindMatrix);
    const nm = new THREE.Matrix3().getNormalMatrix(toBone);
    const pts = [];
    let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const tri = idx ? idx.count / 3 : pos.count / 3;
    let totA = 0; for (let t = 0; t < tri; t++) { const ia = idx ? idx.getX(t * 3) : t * 3, ib = idx ? idx.getX(t * 3 + 1) : t * 3 + 1, ic = idx ? idx.getX(t * 3 + 2) : t * 3 + 2; const a0 = new THREE.Vector3().fromBufferAttribute(pos, ia); totA += new THREE.Vector3().fromBufferAttribute(pos, ib).sub(a0).cross(new THREE.Vector3().fromBufferAttribute(pos, ic).sub(a0)).length() / 2; }
    const dens = 4600 / totA;
    const A = new THREE.Vector3(), Bv = new THREE.Vector3(), Cv = new THREE.Vector3();
    for (let t = 0; t < tri; t++) {
      const ia = idx ? idx.getX(t * 3) : t * 3, ib = idx ? idx.getX(t * 3 + 1) : t * 3 + 1, ic = idx ? idx.getX(t * 3 + 2) : t * 3 + 2;
      A.fromBufferAttribute(pos, ia); Bv.fromBufferAttribute(pos, ib); Cv.fromBufferAttribute(pos, ic);
      const area = Bv.clone().sub(A).cross(Cv.clone().sub(A)).length() / 2;
      let cnt = area * dens; cnt = Math.floor(cnt) + (rnd() < cnt % 1 ? 1 : 0);
      for (let k = 0; k < cnt; k++) {
        let u = rnd(), v = rnd(); if (u + v > 1) { u = 1 - u; v = 1 - v; }
        const p = A.clone().multiplyScalar(1 - u - v).addScaledVector(Bv, u).addScaledVector(Cv, v);
        const n = new THREE.Vector3().fromBufferAttribute(nor, ia).multiplyScalar(1 - u - v).addScaledVector(new THREE.Vector3().fromBufferAttribute(nor, ib), u).addScaledVector(new THREE.Vector3().fromBufferAttribute(nor, ic), v).normalize();
        pts.push([p.applyMatrix4(toBone), n.applyMatrix3(nm).normalize()]);
      }
    }
    // fringe: grow curls forward over the forehead from the head skin, from ~6.5 cm above the eyes upward
    if (headMesh && eyesMesh) {
      eyesMesh.geometry.computeBoundingBox(); const eyeY = eyesMesh.geometry.boundingBox.getCenter(new THREE.Vector3()).y;
      const hp = headMesh.geometry.attributes.position, hn = headMesh.geometry.attributes.normal, hx = headMesh.geometry.index;
      const toBone2 = new THREE.Matrix4().copy(headMesh.skeleton.boneInverses[headMesh.skeleton.bones.indexOf(headBone)]).multiply(headMesh.bindMatrix);
      const nm2 = new THREE.Matrix3().getNormalMatrix(toBone2);
      const ht = hx ? hx.count / 3 : hp.count / 3; const P0 = new THREE.Vector3(), P1 = new THREE.Vector3(), P2 = new THREE.Vector3();
      for (let t = 0; t < ht; t++) {
        const ia = hx ? hx.getX(t * 3) : t * 3, ib = hx ? hx.getX(t * 3 + 1) : t * 3 + 1, ic = hx ? hx.getX(t * 3 + 2) : t * 3 + 2;
        P0.fromBufferAttribute(hp, ia); P1.fromBufferAttribute(hp, ib); P2.fromBufferAttribute(hp, ic);
        const c = P0.clone().add(P1).add(P2).multiplyScalar(1 / 3), nn = new THREE.Vector3().fromBufferAttribute(hn, ia);
        const edge = 0.074 + 0.018 * Math.min(1, Math.abs(c.x) / 0.07); // hairline curves up toward the temples
        if (c.y < eyeY + edge || Math.abs(nn.x) > 0.8 || nn.y < -0.2) continue;
        const area = P1.clone().sub(P0).cross(P2.clone().sub(P0)).length() / 2; let cnt = area * dens * 1.3; cnt = Math.floor(cnt) + (rnd() < cnt % 1 ? 1 : 0);
        for (let k = 0; k < cnt; k++) { let u = rnd(), v = rnd(); if (u + v > 1) { u = 1 - u; v = 1 - v; }
          const p = P0.clone().multiplyScalar(1 - u - v).addScaledVector(P1, u).addScaledVector(P2, v);
          pts.push([p.applyMatrix4(toBone2), nn.clone().applyMatrix3(nm2).normalize()]); }
      }
    }
    const N = Math.min(pts.length, 5600);
    // one curl: a short helix, 1.8 cm long, radius 4.5 mm, tube 1.6 mm
    const helix = new THREE.CatmullRomCurve3(Array.from({ length: 9 }, (_, i) => { const a = i * 1.15, h = i / 8; return new THREE.Vector3(Math.cos(a) * 0.0045 * (0.6 + h), h * 0.018, Math.sin(a) * 0.0045 * (0.6 + h)); }));
    const geo = new THREE.TubeGeometry(helix, 10, 0.0017, 4, false);
    const mat = new THREE.MeshStandardMaterial({ color: 0x0f0b08, roughness: 0.6, metalness: 0 });
    const hair = new THREE.InstancedMesh(geo, mat, N); hair.castShadow = true; hair.frustumCulled = false;
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), qs = new THREE.Quaternion();
    for (let i = 0; i < N; i++) {
      const [p, n] = pts[Math.floor(rnd() * pts.length)];
      const dir = n.clone().add(new THREE.Vector3(rnd() - .5, rnd() - .5, rnd() - .5).multiplyScalar(0.9)).normalize();
      q.setFromUnitVectors(up, dir); qs.setFromAxisAngle(up, rnd() * 6.283); q.multiply(qs);
      const sc = 0.8 + rnd() * 1.1; m4.compose(p.clone().addScaledVector(n, -0.001), q, new THREE.Vector3(sc, sc * (0.9 + rnd() * 0.8), sc));
      hair.setMatrixAt(i, m4);
    }
    hair.instanceMatrix.needsUpdate = true; headBone.add(hair); window.__hair = { N, pts: pts.length };
  }
}
// camera + controls: dollhouse start, free orbit, double-click an object to fly to it
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true; controls.dampingFactor = 0.07; controls.minDistance = 0.25; controls.maxDistance = 12; controls.maxPolarAngle = Math.PI * 0.62; controls.zoomToCursor = true;
camera.position.copy(B(1.15, -4.9, 2.55)); controls.target.copy(B(0.2, 0.15, 0.75)); controls.update();
let fly = null; const ease = (f) => (f < .5 ? 4 * f * f * f : 1 - Math.pow(-2 * f + 2, 3) / 2);
const flyTo = (target, pos) => { fly = { t: 0, a: controls.target.clone(), b: target, pa: camera.position.clone(), pb: pos }; };
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
canvas.addEventListener('dblclick', (e) => {
  ndc.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1); ray.setFromCamera(ndc, camera);
  const hit = ray.intersectObjects(scene.children, true).find((h) => h.object.isMesh && h.object.visible);
  if (!hit) return;
  let top = hit.object; while (top.parent && top.parent !== scene) top = top.parent;
  const key = Object.keys(roots).find((k) => roots[k] === top);
  const bb = new THREE.Box3().setFromObject(key && key !== 'room' ? top : hit.object);
  const c = bb.getCenter(new THREE.Vector3()), size = bb.getSize(new THREE.Vector3()).length();
  let dir = camera.position.clone().sub(controls.target).normalize();
  if (key === 'avatar') dir = B(0.25, -1, 0.55).normalize(); // always look from behind: the face is not ready to be seen up close
  flyTo(key && key !== 'room' ? c : hit.point.clone(), (key && key !== 'room' ? c : hit.point).clone().add(dir.multiplyScalar(Math.max(0.5, size * 1.3))));
});
addEventListener('keydown', (e) => { if (e.key === 'Home' || e.key === '0') flyTo(B(0.2, 0.15, 0.75), B(1.15, -4.9, 2.55)); });
addEventListener('resize', () => { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); composer.setSize(innerWidth, innerHeight); gtao.setSize(innerWidth, innerHeight); });

const rt = new THREE.WebGLRenderTarget(innerWidth, innerHeight, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, rt);
composer.addPass(new RenderPass(scene, camera));
const gtao = new GTAOPass(scene, camera, innerWidth, innerHeight);
gtao.output = GTAOPass.OUTPUT.Default;
gtao.blendIntensity = 0.75;
gtao.updateGtaoMaterial({ radius: 0.22, distanceExponent: 1.4, thickness: 0.4, scale: 1.1, samples: 16, screenSpaceRadius: false });
composer.addPass(gtao);
const bloom = new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.12, 0.7, 0.92);
composer.addPass(bloom);
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, t: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: `varying vec2 vUv; uniform sampler2D tDiffuse; uniform float t;
    void main(){
      vec3 c = texture2D(tDiffuse, vUv).rgb;
      float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
      c = mix(c, c * vec3(0.86, 0.94, 1.18), (1.0 - smoothstep(0.0, 0.35, l)) * 0.45);  // cool the shadows
      c *= mix(vec3(1.0), vec3(1.06, 1.0, 0.92), smoothstep(0.35, 1.0, l));             // warm the highlights
      c = mix(vec3(l), c, 1.08);                                                         // a little more colour
      vec2 q = vUv - 0.5;
      c *= 1.0 - dot(q, q) * 0.62;                                                       // vignette
      float g = fract(sin(dot(vUv * (1.0 + t), vec2(12.9898, 78.233))) * 43758.5453);
      gl_FragColor = vec4(c + (g - 0.5) * 0.005, 1.0);                                   // grain
    }`,
});
composer.addPass(grade);
composer.addPass(new OutputPass());

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;
  mixer?.update(dt);
  grade.uniforms.t.value = t;
  if (fly) { fly.t = Math.min(1, fly.t + dt / 1.4); const f = ease(fly.t); controls.target.lerpVectors(fly.a, fly.b, f); camera.position.lerpVectors(fly.pa, fly.pb, f); if (fly.t >= 1) fly = null; }
  controls.update(); composer.render();
});
window.__v = { camera, controls, flyTo, scene, B, THREE, renderer, composer, gtao, bloom, grade, shade };
