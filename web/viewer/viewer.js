import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const B = (x, y, z) => new THREE.Vector3(x, z, -y);
const DEG = Math.PI / 180;
const isMobile = matchMedia('(max-width: 720px), (pointer: coarse)').matches;
const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, isMobile ? 1.5 : 1.75));
renderer.setSize(innerWidth, innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = isMobile ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b0f1a);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.09;
const camera = new THREE.PerspectiveCamera(38, innerWidth / innerHeight, 0.02, 80);

// lights (same as the site)
const lampSpot = new THREE.SpotLight(0xffb070, 6, 0, 60 * DEG, 0.8, 2);
lampSpot.position.copy(B(-1.25, 1.38, 1.18)); lampSpot.target.position.copy(B(-0.9, 1.2, 0.75));
lampSpot.castShadow = true; lampSpot.shadow.mapSize.set(1024, 1024); lampSpot.shadow.bias = -0.0004; lampSpot.shadow.normalBias = 0.01; lampSpot.shadow.radius = 4; lampSpot.shadow.camera.near = 0.05;
scene.add(lampSpot, lampSpot.target);
const lampBounce = new THREE.PointLight(0xffb070, 0.45, 0, 2); lampBounce.position.copy(B(-1.0, 1.1, 1.3)); scene.add(lampBounce);
const win = new THREE.DirectionalLight(0x7f9cff, 0.6); win.position.copy(B(0.9, 4.5, 3.2)); win.target.position.copy(B(0.1, 0.4, 0.3));
win.castShadow = !isMobile; win.shadow.mapSize.set(1024, 1024); Object.assign(win.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 12 }); win.shadow.bias = -0.0005; win.shadow.radius = 3;
scene.add(win, win.target);
const moon = new THREE.DirectionalLight(0x8ea4ff, 0.18); moon.position.copy(B(2.5, -4, 4)); scene.add(moon);
const glow = new THREE.PointLight(0x9fc0ff, 0.25, 1.4, 2); glow.position.copy(B(-0.8, 1.12, 0.95)); scene.add(glow);
const stair = new THREE.SpotLight(0xffc690, 2.6, 0, 50 * DEG, 0.9, 2); stair.position.copy(B(1.6, -2.4, 1.2)); stair.target.position.copy(B(0.55, -2.4, -0.6)); scene.add(stair, stair.target);
scene.add(new THREE.HemisphereLight(0x33406a, 0x1a1410, 0.16));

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
const FILES = { room: 'room.glb', desk: 'desk.glb', chair: 'chair.glb', laptop: 'laptop.glb', lamp: 'lamp.glb', cube: 'rubiks_cube.glb', jar: 'specimen_jar.glb', mug: 'coffee_mug.glb', chess: 'chess.glb', whiteboard: 'whiteboard.glb', telescope: 'telescope.glb', bookshelf: 'bookshelf.glb', dresser: 'dresser.glb', bike: 'bike.glb', pencup: 'pen_cup.glb', notes: 'sticky_notes.glb', envelope: 'envelope.glb', avatar: 'avatar.glb' };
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
for (const [key, lk, fb, rot] of [['desk', 'desk', [-.95, 1.29, 0]], ['chair', 'chair', [-.86, .66, 0], 180], ['laptop', 'laptop', [-.8, 1.24, .75]], ['lamp', 'lamp', [-1.45, 1.5, .75], -30], ['cube', 'cube', [-1.02, 1.42, .75], 17], ['jar', 'jar', [-.5, 1.46, .75]], ['mug', 'mug', [-.48, 1.1, .75], 35], ['chess', 'chess', [-1.3, 1.21, .75], 8], ['whiteboard', 'whiteboard', [-1.8, .3, .9], 90], ['telescope', 'telescope', [.3, 1.1, 0], 90], ['bookshelf', 'bookshelf', [1.38, 1.6, 0]], ['dresser', 'dresser', [1.8, .86, 0], 90], ['bike', 'bike', [1.58, -.72, 0], 90], ['envelope', 'envelope', [-1.2, 1.1, .75]]]) {
  const p = L[lk]?.pos || fb; let r = L[lk]?.rot_z_deg ?? (rot || 0); if (key === 'dresser') r = 90; place(key, gl[key], p, r);
}
place('pencup', gl.pencup, [-1.5, 1.2, .75]); place('notes', gl.notes, [-.62, 1.02, .75], -12);
const seat = L.avatar_seat?.pos || [-.86, .68, .45]; place('avatar', gl.avatar, [seat[0], seat[1], 0], 180);

scene.traverse((o) => {
  if (/^ph_/.test(o.name)) o.visible = false;
  if (!o.isMesh) return;
  const mats = Array.isArray(o.material) ? o.material : [o.material];
  const see = mats.some((m) => m.transparent || m.transmission > 0 || /glass|water|lens|wing/i.test(m.name + o.name));
  o.castShadow = !see; o.receiveShadow = true;
  for (const m of mats) { if (m.transmission > 0) { m.transmission = 0; m.transparent = true; m.opacity = Math.min(m.opacity ?? 1, .28); m.depthWrite = false; } if (m.map) m.map.anisotropy = 8; }
});
let mixer = null;
if (gl.avatar) { const a = gl.avatar.animations?.[0]; if (a) { mixer = new THREE.AnimationMixer(gl.avatar.scene); mixer.clipAction(a).play(); } gl.avatar.scene.traverse((o) => { if (o.isSkinnedMesh) o.frustumCulled = false; }); }
if (gl.avatar) gl.avatar.scene.traverse((o) => {
  if (!o.isMesh) return;
  const m = o.material; const n = m?.name || '';
  if (/hood$/.test(n) || o.name === 'hood') o.visible = false; // reads as a stray flap at the neck
  if (/skin/.test(n)) { m.color.multiply(new THREE.Color(1.08, 0.97, 0.86)); m.roughness = Math.max(m.roughness, 0.62); } // warm out the grey-violet cast
});
const drawers = [1, 2, 3].map((i) => gl.dresser?.scene.getObjectByName(`obj_dresser_drawer_${i}`)).filter(Boolean).map((o) => ({ o, z0: o.position.z }));
const wheels = ['obj_bike_wheel_front', 'obj_bike_wheel_rear', 'obj_bike_crank'].map((n) => gl.bike?.scene.getObjectByName(n)).filter(Boolean);

// camera + controls: dollhouse start, free orbit, double-click an object to fly to it
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true; controls.dampingFactor = 0.07; controls.minDistance = 0.25; controls.maxDistance = 12; controls.maxPolarAngle = Math.PI * 0.62; controls.zoomToCursor = true;
camera.position.copy(B(3.4, -4.6, 2.6)); controls.target.copy(B(-0.2, 0.1, 0.8)); controls.update();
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
addEventListener('keydown', (e) => { if (e.key === 'Home' || e.key === '0') flyTo(B(-0.2, 0.1, 0.8), B(3.4, -4.6, 2.6)); });
addEventListener('resize', () => { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); });

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;
  mixer?.update(dt);
  drawers.forEach((d, i) => { d.o.position.z = d.z0 + Math.max(0, Math.sin(t * 0.5 + i * 2.1)) * 0.12; });
  wheels.forEach((w) => { w.rotation.z -= dt * 2.2; });
  if (fly) { fly.t = Math.min(1, fly.t + dt / 1.4); const f = ease(fly.t); controls.target.lerpVectors(fly.a, fly.b, f); camera.position.lerpVectors(fly.pa, fly.pb, f); if (fly.t >= 1) fly = null; }
  controls.update(); renderer.render(scene, camera);
});
window.__v = { camera, controls, flyTo, scene, B, THREE, renderer };
