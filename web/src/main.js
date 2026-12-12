import '@fontsource/literata/300.css';
import '@fontsource/literata/300-italic.css';
import '@fontsource/literata/400.css';
import '@fontsource/barlow-semi-condensed/400.css';
import '@fontsource/barlow-semi-condensed/600.css';
import './style.css';

import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { ScrollToPlugin } from 'gsap/ScrollToPlugin';

import { OPENING, STICKERS, STICKER_ORDER, STOPS_TEXT, STEPS, FLY } from './content.js';
import { createStarView } from './views/starView.js';
import { createCityView } from './views/cityView.js';

gsap.registerPlugin(ScrollTrigger, ScrollToPlugin);
gsap.ticker.lagSmoothing(0); // keep scroll tweens on wall-clock time even when a frame is slow

// ---------------------------------------------------------------- helpers
// Blender layout (+Z up) -> three.js / glTF (+Y up): (x, y, z) -> (x, z, -y)
const B = (x, y, z) => new THREE.Vector3(x, z, -y);
const DEG = Math.PI / 180;
const clamp01 = (v) => Math.min(1, Math.max(0, v));
const ease = (f) => (f < 0.5 ? 4 * f * f * f : 1 - Math.pow(-2 * f + 2, 3) / 2);
const BASE = import.meta.env.BASE_URL;
const isMobile = matchMedia('(max-width: 720px), (pointer: coarse)').matches;
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = (s) => document.querySelector(s);

// ---------------------------------------------------------------- renderer
const canvas = $('#gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, isMobile ? 1.5 : 1.75));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 0.95;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = isMobile ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b0f1a);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.06;

const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.02, 60);

// ---------------------------------------------------------------- lights
// Mirrors tools/assemble.py: warm lamp spot, lamp bounce, cool window light, moon fill, laptop screen glow.
const lampSpot = new THREE.SpotLight(0xffb070, 6, 0, 60 * DEG, 0.8, 2);
lampSpot.position.copy(B(-1.25, 1.38, 1.18));
lampSpot.target.position.copy(B(-0.9, 1.2, 0.75));
lampSpot.castShadow = true;
lampSpot.shadow.mapSize.set(isMobile ? 512 : 1024, isMobile ? 512 : 1024);
lampSpot.shadow.bias = -0.0004;
lampSpot.shadow.normalBias = 0.01;
lampSpot.shadow.radius = 4;
lampSpot.shadow.camera.near = 0.05;
scene.add(lampSpot, lampSpot.target);

const lampBounce = new THREE.PointLight(0xffb070, 0.45, 0, 2);
lampBounce.position.copy(B(-1.0, 1.1, 1.3));
scene.add(lampBounce);

const windowLight = new THREE.DirectionalLight(0x7f9cff, 0.55);
windowLight.position.copy(B(0.9, 4.5, 3.2));
windowLight.target.position.copy(B(0.1, 0.4, 0.3));
windowLight.castShadow = !isMobile;
windowLight.shadow.mapSize.set(1024, 1024);
Object.assign(windowLight.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 12 });
windowLight.shadow.bias = -0.0005;
windowLight.shadow.radius = 3;
scene.add(windowLight, windowLight.target);

const moonFill = new THREE.DirectionalLight(0x8ea4ff, 0.12);
moonFill.position.copy(B(2.5, -4.0, 4.0));
scene.add(moonFill);

const screenGlow = new THREE.PointLight(0x9fc0ff, 0.25, 1.4, 2);
screenGlow.position.copy(B(-0.80, 1.12, 0.95));
scene.add(screenGlow);

const stairLight = new THREE.SpotLight(0xffc690, 2.2, 0, 50 * DEG, 0.9, 2);
stairLight.position.copy(B(1.6, -2.4, 1.2));
stairLight.target.position.copy(B(0.55, -2.4, -0.6));
scene.add(stairLight, stairLight.target);

scene.add(new THREE.HemisphereLight(0x33406a, 0x1a1410, 0.12));

// Night sky with a faraway city behind the window (canvas texture, generated).
function nightBackdrop() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512;
  const g = c.getContext('2d');
  const sky = g.createLinearGradient(0, 0, 0, 512);
  sky.addColorStop(0, '#0a1230'); sky.addColorStop(0.65, '#1b2d5c'); sky.addColorStop(1, '#2a3a66');
  g.fillStyle = sky; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 220; i++) { g.fillStyle = `rgba(230,235,255,${Math.random() * 0.7})`; g.fillRect(Math.random() * 1024, Math.random() * 300, 1.4, 1.4); }
  let x = 0; const rnd = (a, b) => a + Math.random() * (b - a);
  while (x < 1024) { // hillside houses, Kathmandu valley at night
    const w = rnd(18, 46), h = rnd(30, 110), y = 512 - h - rnd(0, 60) * (Math.sin(x / 160) * 0.5 + 0.5);
    g.fillStyle = '#0c1226'; g.fillRect(x, y, w, 512 - y);
    for (let k = 0; k < 6; k++) if (Math.random() < 0.45) { g.fillStyle = Math.random() < 0.8 ? 'rgba(255,196,120,.85)' : 'rgba(170,200,255,.8)'; g.fillRect(x + rnd(3, w - 6), y + rnd(4, h - 6), 3, 4); }
    x += w + rnd(0, 6);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(7, 3.5), new THREE.MeshBasicMaterial({ map: t, toneMapped: false, color: 0x9aa6c8 }));
  m.position.copy(B(0.3, 3.4, 1.3));
  m.name = 'window_backdrop';
  return m;
}
const backdrop = nightBackdrop();
scene.add(backdrop);

// ---------------------------------------------------------------- loading
const loadingManager = new THREE.LoadingManager();
const loader = new GLTFLoader(loadingManager);
loader.setMeshoptDecoder(MeshoptDecoder);

const FILES = {
  room: 'room.glb', desk: 'desk.glb', chair: 'chair.glb', laptop: 'laptop.glb', lamp: 'lamp.glb',
  cube: 'rubiks_cube.glb', jar: 'specimen_jar.glb', mug: 'coffee_mug.glb', chess: 'chess.glb',
  whiteboard: 'whiteboard.glb', telescope: 'telescope.glb', bookshelf: 'bookshelf.glb',
  dresser: 'dresser.glb', bike: 'bike.glb', pencup: 'pen_cup.glb', notes: 'sticky_notes.glb', avatar: 'avatar.glb',
};

async function getJSON(url, fallback = null) {
  try { const r = await fetch(url); if (!r.ok) throw 0; return await r.json(); } catch { return fallback; }
}

async function loadAll() {
  const [layout, manifest, scramble, chessPos, avatarPlace] = await Promise.all([
    getJSON(`${BASE}data/room__layout.json`),
    getJSON(`${BASE}data/manifest.json`, { sizes: {} }),
    getJSON(`${BASE}data/desk_props__scramble.json`),
    getJSON(`${BASE}data/chess__position.json`),
    getJSON(`${BASE}data/avatar__placement.json`, {}),
  ]);
  // model_urls.json points at the hosted copy; the dev server loads public/models instead
  const modelUrls = import.meta.env.DEV ? {} : await getJSON(`${BASE}data/model_urls.json`, {});
  const sizes = manifest.sizes || {};
  const weight = (f) => sizes[f] || 5e5;
  const totalW = Object.values(FILES).reduce((a, f) => a + weight(f), 0);
  const prog = {};
  const pctEl = $('#loader-pct'), bar = $('.loader-bar span');
  const report = () => {
    const done = Object.entries(prog).reduce((a, [f, v]) => a + v * weight(f), 0);
    const p = Math.round((done / totalW) * 100);
    pctEl.textContent = p; bar.style.width = `${p}%`;
  };
  const entries = await Promise.all(Object.entries(FILES).map(([key, f]) =>
    loader.loadAsync(modelUrls[f] || `${BASE}models/${f}`, (e) => { if (e.total) { prog[f] = e.loaded / e.total; report(); } })
      .then((g) => { prog[f] = 1; report(); return [key, g]; })
      .catch((err) => { console.warn('missing model', f, err); prog[f] = 1; report(); return [key, null]; })));
  return { gltfs: Object.fromEntries(entries), layout, scramble, chessPos, avatarPlace };
}

// ---------------------------------------------------------------- scene assembly
const roots = {};
const R = {}; // named parts used by interactions

function place(key, gltf, pos, rotDeg = 0) {
  if (!gltf) return null;
  const root = new THREE.Group();
  root.name = `place_${key}`;
  root.add(gltf.scene);
  root.position.copy(B(...pos));
  root.rotation.y = rotDeg * DEG;
  scene.add(root);
  roots[key] = root;
  return root;
}

function prepMaterials(root) {
  root.traverse((o) => {
    if (!o.isMesh) return;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    const see = mats.some((m) => m.transparent || m.transmission > 0 || /glass|water|lens|wing/i.test(m.name + o.name));
    o.castShadow = !see && !isMobile ? true : !see && /desk|chair|lamp|laptop|avatar|walls|bed/.test(o.name);
    o.receiveShadow = true;
    for (const m of mats) {
      if (m.transmission > 0) { // transmission is costly in three; fake glass
        m.transmission = 0; m.transparent = true; m.opacity = Math.min(m.opacity ?? 1, 0.28); m.depthWrite = false;
      }
      if (/water/i.test(o.name + m.name)) { m.transparent = true; m.opacity = Math.min(m.opacity ?? 1, 0.12); m.depthWrite = false; }
      if (m.map) m.map.anisotropy = 4;
    }
  });
}

let mixer = null, headBone = null, neckBone = null;
const sticker = { meshes: [], byKey: {} };
const cube = { cubies: [], moves: [] };
const chess = {};
const drawers = [];
const wheels = [];
let ownBook = null, ownBookBase = 0, sashL = null, sashR = null, sashLBase = 0, sashRBase = 0;
const clickTargets = { telescope: null, window: [] };

function assemble({ gltfs, layout, scramble, chessPos, avatarPlace }) {
  const L = layout?.objects || {};
  const at = (k, fb, rot = 0) => [L[k]?.pos || fb, L[k]?.rot_z_deg ?? rot];

  place('room', gltfs.room, [0, 0, 0]);
  const map = [
    ['desk', 'desk', [-0.95, 1.29, 0]], ['chair', 'chair', [-0.86, 0.66, 0], 180], ['laptop', 'laptop', [-0.8, 1.24, 0.75]],
    ['lamp', 'lamp', [-1.45, 1.5, 0.75], -30], ['cube', 'cube', [-1.02, 1.42, 0.75], 17], ['jar', 'jar', [-0.5, 1.46, 0.75]],
    ['mug', 'mug', [-0.48, 1.1, 0.75], 35], ['chess', 'chess', [-1.3, 1.21, 0.75], 8], ['whiteboard', 'whiteboard', [-1.8, 0.3, 0.9], 90],
    ['telescope', 'telescope', [0.3, 1.1, 0], 90], ['bookshelf', 'bookshelf', [1.38, 1.6, 0]], ['dresser', 'dresser', [1.8, 0.86, 0], 90],
    ['bike', 'bike', [1.58, -0.72, 0], 90],
  ];
  for (const [key, lk, fb, rot] of map) {
    let [p, r] = at(lk, fb, rot || 0);
    if (key === 'dresser') r = 90; // dresser.glb front faces +Y (NOTES.md), not -Y like the layout convention
    place(key, gltfs[key], p, r);
  }
  place('pencup', gltfs.pencup, [-1.5, 1.2, 0.75]);
  place('notes', gltfs.notes, [-0.62, 1.02, 0.75], -12);
  const seat = L.avatar_seat?.pos || [-0.86, 0.68, 0.45];
  place('avatar', gltfs.avatar, avatarPlace.pos || [seat[0], seat[1], 0], avatarPlace.rot_z_deg ?? 180);

  for (const r of Object.values(roots)) prepMaterials(r);
  // the placeholder empties in room.glb are not geometry
  roots.room?.traverse((o) => { if (/^ph_/.test(o.name)) o.visible = false; });

  // avatar: play the typing loop, then offset head/neck toward the cursor
  if (gltfs.avatar) {
    const anim = gltfs.avatar.animations?.[0];
    if (anim) { mixer = new THREE.AnimationMixer(gltfs.avatar.scene); mixer.clipAction(anim).play(); }
    headBone = gltfs.avatar.scene.getObjectByName('head');
    neckBone = gltfs.avatar.scene.getObjectByName('neck_01');
    gltfs.avatar.scene.traverse((o) => { if (o.isSkinnedMesh) o.frustumCulled = false; });
  }

  // laptop stickers
  if (gltfs.laptop) {
    for (const key of STICKER_ORDER) {
      const o = gltfs.laptop.scene.getObjectByName(`obj_laptop_sticker_${key}`);
      if (!o) continue;
      o.traverse((m) => {
        if (!m.isMesh) return;
        m.material = m.material.clone();
        m.material.emissive = new THREE.Color(0x000000);
        m.userData.sticker = key;
        sticker.meshes.push(m);
      });
      sticker.byKey[key] = o;
      o.userData.baseScale = o.scale.clone();
    }
    const screen = gltfs.laptop.scene.getObjectByName('obj_laptop_screen');
    screen?.traverse((m) => { if (m.isMesh) { m.material.emissiveIntensity = 1.0; m.material.roughness = Math.max(0.55, m.material.roughness ?? 0); } });
  }

  // rubik's cube
  if (gltfs.cube && scramble) {
    gltfs.cube.scene.traverse((o) => {
      const m = /^cubie_(-?\d)_(-?\d)_(-?\d)$/.exec(o.name);
      if (m) cube.cubies.push({ o, home: new THREE.Vector3(+m[1], +m[2], +m[3]), q0: o.quaternion.clone() });
    });
    cube.moves = scramble.moves || [];
  }

  // chess
  if (gltfs.chess && chessPos?.next_move) {
    const nm = chessPos.next_move;
    chess.piece = gltfs.chess.scene.getObjectByName(nm.piece);
    chess.captured = nm.captures ? gltfs.chess.scene.getObjectByName(nm.captures) : null;
    chess.info = chessPos;
    if (chess.piece) {
      chess.from = chess.piece.position.clone();
      if (chess.captured) {
        chess.capFrom = chess.captured.position.clone();
        chess.capRot = chess.captured.rotation.clone();
        const w = chess.captured.getWorldPosition(new THREE.Vector3());
        chess.to = chess.piece.parent.worldToLocal(w);
      } else if (nm.to_position_blender) {
        const [x, y, z] = nm.to_position_blender; chess.to = new THREE.Vector3(x, z, -y);
      }
    }
  }

  // bookshelf, dresser, bike, window
  ownBook = gltfs.bookshelf?.scene.getObjectByName('obj_bookshelf_ownbook_1');
  if (ownBook) ownBookBase = ownBook.position.z;
  for (const i of [1, 2, 3]) {
    const d = gltfs.dresser?.scene.getObjectByName(`obj_dresser_drawer_${i}`);
    if (d) drawers.push({ o: d, z0: d.position.z });
  }
  for (const n of ['obj_bike_wheel_front', 'obj_bike_wheel_rear', 'obj_bike_crank']) {
    const o = gltfs.bike?.scene.getObjectByName(n); if (o) wheels.push({ o, k: n.includes('crank') ? 0.38 : 1 });
  }
  const chain = gltfs.bike?.scene.getObjectByName('obj_bike_chain');
  if (chain?.material?.map) R.chainMap = chain.material.map;

  sashL = gltfs.room?.scene.getObjectByName('obj_room_sash_L');
  sashR = gltfs.room?.scene.getObjectByName('obj_room_sash_R');
  if (sashL) sashLBase = sashL.rotation.y;
  if (sashR) sashRBase = sashR.rotation.y;
  clickTargets.window = [sashL, sashR, gltfs.room?.scene.getObjectByName('obj_room_window_frame'), backdrop].filter(Boolean);
  clickTargets.telescope = roots.telescope || null;
  clickTargets.chess = roots.chess || null;
}

// ---------------------------------------------------------------- the fly (easter egg)
const fly = new THREE.Group();
{
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.004, 12, 8), new THREE.MeshStandardMaterial({ color: 0x5b3a1e, roughness: 0.5 }));
  body.scale.set(1, 0.85, 1.7);
  const eyeM = new THREE.MeshStandardMaterial({ color: 0x9a1a12, roughness: 0.3 });
  const e1 = new THREE.Mesh(new THREE.SphereGeometry(0.0018, 8, 6), eyeM); e1.position.set(0.0022, 0.001, -0.006);
  const e2 = e1.clone(); e2.position.x *= -1;
  const wingM = new THREE.MeshBasicMaterial({ color: 0xd8e4ff, transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false });
  const wg = new THREE.PlaneGeometry(0.008, 0.004); wg.translate(0.004, 0, 0); wg.rotateX(-Math.PI / 2);
  const w1 = new THREE.Mesh(wg, wingM), w2 = new THREE.Mesh(wg, wingM); w1.position.y = w2.position.y = 0.002; w2.scale.x = -1;
  const hit = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), new THREE.MeshBasicMaterial({ visible: false }));
  fly.add(body, e1, e2, w1, w2, hit);
  fly.userData = { w1, w2, hit };
  fly.scale.setScalar(1.6);
  scene.add(fly);
}
function flyPos(t, out) {
  // wandering Lissajous-ish path inside the room, kept away from walls
  return out.copy(B(
    -0.2 + 0.95 * Math.sin(t * 0.21) + 0.25 * Math.sin(t * 0.83),
    0.4 + 0.75 * Math.sin(t * 0.17 + 1.3) + 0.2 * Math.cos(t * 0.71),
    1.35 + 0.3 * Math.sin(t * 0.37) + 0.08 * Math.sin(t * 2.3),
  ));
}

// ---------------------------------------------------------------- camera path
// cam / target in Blender coordinates; via = extra path points on the way IN to this stop.
const STOPS = [
  { key: 'opening', label: 'Opening', cam: [-0.86, -0.38, 1.7], tgt: [-0.72, 1.55, 1.02], fov: 44 },
  { key: 'lid', label: 'Stickers', cam: [-0.66, 1.58, 0.84], tgt: [-0.82, 1.22, 0.86], fov: 46, via: [[-0.05, 0.85, 1.3], [-0.2, 1.5, 1.15]] },
  { key: 'screen', side: 'right', label: 'OpenOncology', cam: [-0.8, 0.98, 0.99], tgt: [-0.8, 1.36, 0.9], fov: 42, via: [[-0.45, 1.25, 1.35]] },
  { key: 'jar', side: 'right', label: 'Bioelectricity', cam: [-0.66, 1.2, 0.9], tgt: [-0.5, 1.46, 0.83], fov: 30 },
  { key: 'cube', label: 'Cube', cam: [-0.86, 1.14, 0.93], tgt: [-1.02, 1.42, 0.79], fov: 36 },
  { key: 'chess', label: 'Chess', cam: [-1.0, 0.82, 1.2], tgt: [-1.3, 1.21, 0.77], fov: 42 },
  { key: 'whiteboard', label: 'Whiteboard', cam: [0.4, 0.28, 1.42], tgt: [-1.8, 0.3, 1.35], fov: 44, via: [[-0.4, 0.45, 1.55]] },
  { key: 'bookshelf', label: 'Books', cam: [1.2, 0.3, 1.2], tgt: [1.38, 1.5, 0.92], fov: 55 },
  { key: 'dresser', label: 'Drawers', cam: [0.35, 0.7, 1.35], tgt: [1.6, 0.86, 0.55], fov: 46 },
  { key: 'bike', label: 'Bike', cam: [0.2, -0.45, 1.1], tgt: [1.58, -0.72, 0.45], fov: 50 },
  { key: 'telescope', label: 'Telescope and window', cam: [0.3, -0.35, 1.35], tgt: [0.3, 1.6, 1.3], fov: 50 },
  { key: 'cutaway', label: 'The room', cam: [-1.2, -6.4, 3.9], tgt: [0.15, 0.2, 0.2], fov: 40, via: [[0.3, -1.4, 1.8]] },
  { key: 'stairs', label: 'Stairs', cam: [2.7, -2.5, 0.35], tgt: [0.55, -2.1, -0.35], fov: 50, via: [[2.6, -4.6, 2.0]] },
  { key: 'soon', label: 'More soon', cam: [2.3, -3.7, -0.25], tgt: [0.55, -3.4, -1.0], fov: 45 },
];
const N = STOPS.length;
for (const s of STOPS) {
  s.c = B(...s.cam); s.t = B(...s.tgt);
}
const segCurves = [];
for (let i = 0; i < N - 1; i++) {
  const a = STOPS[i], b = STOPS[i + 1];
  const pts = [a.c, ...(b.via || []).map((v) => B(...v)), b.c];
  segCurves.push(pts.length > 2 ? new THREE.CatmullRomCurve3(pts, false, 'centripetal') : new THREE.LineCurve3(pts[0], pts[1]));
}
const camPos = new THREE.Vector3(), camTgt = new THREE.Vector3(), tmp = new THREE.Vector3();
function cameraAt(t) {
  const i = Math.min(N - 2, Math.max(0, Math.floor(t)));
  const f = ease(clamp01(t - i));
  segCurves[i].getPoint(f, camPos);
  camTgt.lerpVectors(STOPS[i].t, STOPS[i + 1].t, f);
  camera.fov = THREE.MathUtils.lerp(STOPS[i].fov, STOPS[i + 1].fov, f);
}

// ---------------------------------------------------------------- scroll
const state = { t: 0, tPrev: 0, vel: 0, view: null, push: 0, sash: 0, chessU: 0, chessPlayed: false, mx: 0, my: 0, hx: 0, hy: 0 };
const scrollEl = $('#scroll');
scrollEl.style.height = `${N * 100}vh`;
const proxy = { t: 0 };
let st;
function setupScroll() {
  gsap.to(proxy, {
    t: N - 1, ease: 'none',
    scrollTrigger: {
      trigger: scrollEl, start: 'top top', end: 'bottom bottom', scrub: reduced ? true : 1.1,
      onRefresh: (self) => { st = self; },
    },
  });
  st = ScrollTrigger.getAll()[0];
  // our own snapping: when the user stops scrolling between stops, glide to the nearest one
  ScrollTrigger.addEventListener('scrollEnd', () => {
    if (autoScrolling || state.view || !st) return;
    const raw = st.progress * (N - 1);
    if (Math.abs(raw - Math.round(raw)) > 0.01) scrollToStop(Math.round(raw), 0.7);
  });
}
let autoScrolling = false, scrollTween = null;
function scrollToStop(i, dur = 1.2) {
  i = Math.max(0, Math.min(N - 1, i));
  const y = st ? st.start + (st.end - st.start) * (i / (N - 1)) : 0;
  autoScrolling = true;
  scrollTween?.kill();
  scrollTween = gsap.to(window, {
    scrollTo: { y, autoKill: false }, duration: reduced ? 0 : dur, ease: 'power2.inOut',
    onComplete: () => { autoScrolling = false; }, onInterrupt: () => { autoScrolling = false; },
  });
}

// ---------------------------------------------------------------- UI
const opening = $('#opening');
$('#op-title').textContent = OPENING.title;
$('#op-line').textContent = OPENING.line;
$('#op-links').append(...OPENING.links.map((l) => Object.assign(document.createElement('a'), { href: l.href, textContent: l.label, target: '_blank', rel: 'noopener' })));

const panel = $('#panel');
let panelKey = null;
function showPanel(key) {
  if (key === panelKey) return;
  panelKey = key;
  const c = STOPS_TEXT[key];
  if (!c) { panel.classList.remove('show'); return; }
  panel.classList.remove('show');
  setTimeout(() => {
    if (panelKey !== key) return;
    $('#panel-title').textContent = c.title;
    const body = $('#panel-body'); body.replaceChildren();
    for (const p of c.body) body.append(Object.assign(document.createElement('p'), { textContent: p }));
    if (key === 'chess' && chess.info) {
      body.append(Object.assign(document.createElement('p'), {
        textContent: `On the board: ${chess.info.game.split(',')[0].replace(' vs ', ' v ')}. Next move ${chess.info.next_move.san}`,
      }));
    }
    $('#panel-hint').textContent = c.hint || '';
    const links = $('#panel-links'); links.replaceChildren();
    for (const l of c.links || []) links.append(Object.assign(document.createElement('a'), { href: l.href, textContent: l.label, target: '_blank', rel: 'noopener' }));
    panel.classList.toggle('right', STOPS.find((s) => s.key === key)?.side === 'right');
    panel.classList.add('show');
  }, 220);
}

const progressNav = $('#progress');
const progBtns = STOPS.map((s, i) => {
  const b = document.createElement('button');
  b.type = 'button';
  b.setAttribute('aria-label', `${i + 1}. ${s.label}`);
  b.innerHTML = `<span></span><i></i>`;
  b.querySelector('span').textContent = s.label;
  b.addEventListener('click', () => scrollToStop(i));
  progressNav.append(b);
  return b;
});

const tag = $('#tag');
function showTag(title, text, x, y) {
  tag.hidden = false;
  tag.querySelector('strong').textContent = title;
  tag.querySelector('span').textContent = text;
  tag.style.left = `${Math.min(x, window.innerWidth - 300)}px`;
  tag.style.top = `${y}px`;
}
const hideTag = () => { tag.hidden = true; };

const toast = $('#toast');
function showToast(title, text) {
  toast.querySelector('strong').textContent = title;
  toast.querySelector('span').textContent = text;
  toast.hidden = false;
  toast.querySelector('button').focus({ preventScroll: true });
}
toast.querySelector('button').addEventListener('click', () => { toast.hidden = true; });

const stepEls = STEPS.map((s) => {
  const d = document.createElement('div');
  d.className = `step${s.text ? '' : ' soon'}`;
  d.innerHTML = '<strong></strong><span></span>';
  d.querySelector('strong').textContent = s.title;
  d.querySelector('span').textContent = s.text;
  $('#steps').append(d);
  // label anchor: above the tread centre of that step (layout.json stairs rule)
  return { el: d, p: B(0.55, -1.6 - 0.28 * (s.step - 0.5), -0.18 * s.step + (s.step === 2 ? 0.62 : 0.3)), step: s.step };
});

// ---------------------------------------------------------------- views (stubs; dropped in separately)
const viewsEl = $('#views');
const starView = createStarView({ renderer, container: viewsEl });
const cityView = createCityView({ renderer, container: viewsEl });
const fadeEl = $('#fade');
const closeBtn = $('#view-close');

function lockScroll(lock) {
  document.documentElement.style.overflow = lock ? 'hidden' : '';
  progressNav.style.visibility = lock ? 'hidden' : '';
}
async function openView(which) {
  if (state.view || state.opening) return;
  state.opening = true;
  hideTag(); lockScroll(true); panel.classList.remove('show'); panelKey = null;
  const v = which === 'city' ? cityView : starView;
  fadeEl.style.background = which === 'city' ? '#dfe7ee' : '#05070d';
  if (which === 'city') await gsap.to(state, { sash: 1, duration: reduced ? 0 : 1.1, ease: 'power2.inOut' });
  await gsap.to(state, { push: 1, duration: reduced ? 0 : 0.9, ease: 'power2.in' });
  await gsap.to(fadeEl, { opacity: 1, duration: 0.35 });
  await v.open();
  state.view = v; state.viewName = which;
  closeBtn.hidden = false;
  await gsap.to(fadeEl, { opacity: 0, duration: 0.6 });
  state.opening = false;
}
async function closeView() {
  if (!state.view || state.opening) return;
  state.opening = true;
  await gsap.to(fadeEl, { opacity: 1, duration: 0.3 });
  await state.view.close();
  const wasCity = state.viewName === 'city';
  state.view = null; state.viewName = null; closeBtn.hidden = true;
  state.push = 0;
  await gsap.to(fadeEl, { opacity: 0, duration: 0.5 });
  if (wasCity) gsap.to(state, { sash: 0, duration: 0.9, ease: 'power2.inOut' });
  lockScroll(false);
  state.opening = false;
}
closeBtn.addEventListener('click', closeView);

// ---------------------------------------------------------------- input
const pointer = new THREE.Vector2(-9, -9);
const raycaster = new THREE.Raycaster();
let pointerDirty = false;
window.addEventListener('pointermove', (e) => {
  pointer.set((e.clientX / window.innerWidth) * 2 - 1, -(e.clientY / window.innerHeight) * 2 + 1);
  state.mx = pointer.x; state.my = pointer.y; state.px = e.clientX; state.py = e.clientY;
  pointerDirty = true;
});

function stopNear(key, r = 0.35) {
  const i = STOPS.findIndex((s) => s.key === key);
  return Math.abs(state.t - i) < r;
}
function pick() {
  raycaster.setFromCamera(pointer, camera);
  const cands = [fly.userData.hit];
  if (stopNear('lid', 0.4)) cands.push(...sticker.meshes);
  if (stopNear('chess', 0.4) && clickTargets.chess) cands.push(clickTargets.chess);
  if (stopNear('telescope', 0.45)) { if (clickTargets.telescope) cands.push(clickTargets.telescope); cands.push(...clickTargets.window); }
  const hits = raycaster.intersectObjects(cands, true);
  if (!hits.length) return null;
  const o = hits[0].object;
  if (o === fly.userData.hit) return { kind: 'fly' };
  if (o.userData.sticker) return { kind: 'sticker', key: o.userData.sticker };
  let p = o; while (p) { if (p === clickTargets.telescope) return { kind: 'telescope' }; if (p === clickTargets.chess) return { kind: 'chess' }; if (clickTargets.window.includes(p)) return { kind: 'window' }; p = p.parent; }
  return null;
}
let hover = null;
window.addEventListener('click', (e) => {
  if (state.view || e.target.closest('a,button,#toast')) return;
  const h = pick();
  if (!h) return;
  if (h.kind === 'fly') showToast(FLY.title, FLY.text);
  else if (h.kind === 'telescope') openView('stars');
  else if (h.kind === 'window') openView('city');
  else if (h.kind === 'chess') playChess();
  else if (h.kind === 'sticker') state.stickerPinned = h.key;
});
window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') { if (state.view) closeView(); else toast.hidden = true; return; }
  if (state.view) return;
  const cur = st ? Math.round(st.progress * (N - 1)) : Math.round(state.t);
  if (['ArrowDown', 'ArrowRight', 'PageDown', ' '].includes(e.key)) { e.preventDefault(); scrollToStop(cur + 1); }
  else if (['ArrowUp', 'ArrowLeft', 'PageUp'].includes(e.key)) { e.preventDefault(); scrollToStop(cur - 1); }
  else if (/^[0-9]$/.test(e.key)) scrollToStop(e.key === '0' ? 9 : +e.key - 1);
  else if (e.key === 'Home') scrollToStop(0);
  else if (e.key === 'End') scrollToStop(N - 1);
});

// ---------------------------------------------------------------- chess move
function playChess() {
  if (!chess.piece || !chess.to) return;
  const target = state.chessPlayed ? 0 : 1;
  state.chessPlayed = !state.chessPlayed;
  gsap.to(state, { chessU: target, duration: reduced ? 0 : 1.1, ease: 'power2.inOut' });
}
function updateChess() {
  if (!chess.piece || !chess.to) return;
  const u = state.chessU;
  // rook arcs from d1 to d4
  chess.piece.position.lerpVectors(chess.from, chess.to, u);
  chess.piece.position.y = THREE.MathUtils.lerp(chess.from.y, chess.to.y, u) + Math.sin(Math.PI * u) * 0.07;
  if (chess.captured) {
    // the pawn hops off the board to the side, ahead of the rook
    const c = clamp01(u * 1.6);
    const off = chess.capFrom.clone().add(new THREE.Vector3(0.0, 0, 0)); off.x = 0.26;
    chess.captured.position.lerpVectors(chess.capFrom, off, c);
    chess.captured.position.y = chess.capFrom.y + Math.sin(Math.PI * c) * 0.05 - 0.018 * c;
    chess.captured.rotation.z = chess.capRot.z + c * (Math.PI / 2);
    chess.captured.position.y += 0.012 * c; // lying on its side, radius above the desk
  }
}

// ---------------------------------------------------------------- cube scramble
const AX = { R: [0, 1, -1], L: [0, -1, 1], U: [1, 1, -1], D: [1, -1, 1], F: [2, 1, -1], B: [2, -1, 1] };
const axisVec = [new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1)];
let lastCubeP = -1;
const qMove = new THREE.Quaternion();
function updateCube(p) {
  if (!cube.cubies.length || Math.abs(p - lastCubeP) < 1e-4) return;
  lastCubeP = p;
  const total = p * cube.moves.length;
  const full = Math.floor(total), frac = total - full;
  const state2 = cube.cubies.map((c) => ({ c, pos: c.home.clone(), q: new THREE.Quaternion() }));
  const apply = (mv, amount) => {
    const [ax, layer, sign] = AX[mv[0]];
    const turns = mv.includes('2') ? 2 : 1;
    const dir = mv.includes("'") ? -1 : 1;
    const ang = sign * dir * turns * (Math.PI / 2) * amount;
    qMove.setFromAxisAngle(axisVec[ax], ang);
    for (const s of state2) {
      if (Math.round(s.pos.getComponent(ax)) !== layer) continue;
      s.q.premultiply(qMove);
      if (amount === 1) { s.pos.applyQuaternion(qMove); s.pos.set(Math.round(s.pos.x), Math.round(s.pos.y), Math.round(s.pos.z)); }
    }
  };
  for (let i = 0; i < full && i < cube.moves.length; i++) apply(cube.moves[i], 1);
  if (full < cube.moves.length && frac > 0) apply(cube.moves[full], ease(frac));
  for (const s of state2) s.c.o.quaternion.copy(s.q).multiply(s.c.q0);
}

// ---------------------------------------------------------------- head follow
const qA = new THREE.Quaternion(), qB = new THREE.Quaternion(), qP = new THREE.Quaternion(), qPi = new THREE.Quaternion();
const eul = new THREE.Euler();
function addWorldRotation(bone, yaw, pitch) {
  if (!bone) return;
  // L' = P^-1 * R * P * L : rotate the bone by a world-space yaw/pitch
  bone.parent.getWorldQuaternion(qP); qPi.copy(qP).invert();
  eul.set(pitch, yaw, 0, 'YXZ'); qA.setFromEuler(eul);
  qB.copy(qPi).multiply(qA).multiply(qP);
  bone.quaternion.premultiply(qB);
}

// ---------------------------------------------------------------- resize
function onResize() {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}
window.addEventListener('resize', onResize);

// ---------------------------------------------------------------- loop
const clock = new THREE.Clock();
const proj = new THREE.Vector3();
let stickerIdx = 0, stickerTimer = 0, activeSticker = null;
function toScreen(v) { proj.copy(v).project(camera); return { x: (proj.x * 0.5 + 0.5) * window.innerWidth, y: (-proj.y * 0.5 + 0.5) * window.innerHeight, z: proj.z }; }

function frame() {
  const dt = Math.min(clock.getDelta(), 0.05);
  const time = clock.elapsedTime;

  if (state.view) { state.view.update(dt); requestAnimationFrame(frame); return; }

  // scroll state
  state.tPrev = state.t;
  state.t = proxy.t;
  const v = Math.abs(state.t - state.tPrev) / Math.max(dt, 1e-3);
  state.vel += (v - state.vel) * Math.min(1, dt * 4);

  // camera
  cameraAt(state.t);
  if (state.push > 0) { // dolly toward the window or telescope before a view opens
    const goal = state.viewTarget || camTgt;
    camPos.lerp(tmp.copy(camTgt).lerp(camPos, 0.25), state.push * 0.7);
  }
  // a little parallax from the cursor
  const pw = reduced ? 0 : 0.03;
  state.hx += (state.mx - state.hx) * Math.min(1, dt * 3);
  state.hy += (state.my - state.hy) * Math.min(1, dt * 3);
  camera.position.copy(camPos);
  camera.lookAt(camTgt);
  camera.translateX(state.hx * pw); camera.translateY(state.hy * pw * 0.6);
  camera.lookAt(camTgt);
  camera.updateProjectionMatrix();

  // avatar
  if (mixer) mixer.update(dt);
  const hw = clamp01(1 - state.t * 1.4);
  if (hw > 0 && !reduced) {
    const yaw = -THREE.MathUtils.clamp(state.hx, -1, 1) * 0.42 * hw;
    const pitch = THREE.MathUtils.clamp(state.hy, -1, 1) * 0.22 * hw;
    addWorldRotation(neckBone, yaw * 0.4, pitch * 0.4);
    addWorldRotation(headBone, yaw * 0.6, pitch * 0.6);
  }

  // stickers: auto-cycle, hover or click overrides
  let wantSticker = null;
  if (stopNear('lid', 0.3)) {
    stickerTimer += dt;
    if (stickerTimer > 2.4) { stickerTimer = 0; stickerIdx = (stickerIdx + 1) % STICKER_ORDER.length; }
    wantSticker = hover?.kind === 'sticker' ? hover.key : state.stickerPinned || STICKER_ORDER[stickerIdx];
  } else { state.stickerPinned = null; stickerTimer = 0; }
  if (wantSticker !== activeSticker) {
    for (const [k, o] of Object.entries(sticker.byKey)) {
      const on = k === wantSticker;
      o.traverse((m) => { if (m.isMesh) m.material.emissive.setHex(on ? 0x3a2408 : 0x000000); });
      gsap.to(o.scale, { x: o.userData.baseScale.x * (on ? 1.06 : 1), y: o.userData.baseScale.y * (on ? 1.06 : 1), z: o.userData.baseScale.z * (on ? 1.06 : 1), duration: 0.3 });
    }
    activeSticker = wantSticker;
  }

  // per-stop props
  updateCube(clamp01((state.t - 3.7) / 1.0));
  updateChess();
  if (ownBook) ownBook.position.z = ownBookBase + 0.13 * ease(clamp01((state.t - 6.35) / 0.6));
  drawers.forEach((d, i) => { d.o.position.z = d.z0 - 0.3 * ease(clamp01((state.t - 7.3 - i * 0.22) / 0.3)); });
  const spin = dt * (0.4 + state.vel * 14);
  for (const w of wheels) w.o.rotation.z -= spin * w.k;
  if (R.chainMap) R.chainMap.offset.x += spin * 0.05;
  if (sashL) sashL.rotation.y = sashLBase - 80 * DEG * ease(state.sash);
  if (sashR) sashR.rotation.y = sashRBase + 80 * DEG * ease(state.sash);

  // fly
  flyPos(time, fly.position);
  flyPos(time + 0.05, tmp); fly.lookAt(tmp); fly.rotateY(Math.PI);
  const flap = Math.sin(time * 90) * 0.6;
  fly.userData.w1.rotation.z = flap; fly.userData.w2.rotation.z = -flap;

  // hover
  if (pointerDirty) { hover = pick(); pointerDirty = false; document.body.classList.toggle('pointer', !!hover); }
  if (hover?.kind === 'sticker') {
    const key = hover.key;
    const o = sticker.byKey[key];
    if (o) { const s = toScreen(o.getWorldPosition(tmp)); showTag(STICKERS[key].name, STICKERS[key].text, s.x, s.y); }
  } else if (hover?.kind === 'telescope') showTag('Telescope', 'Click to look up.', state.px, state.py);
  else if (hover?.kind === 'window') showTag('Window', 'Click to open it.', state.px, state.py);
  else if (hover?.kind === 'chess') showTag('Chess', state.chessPlayed ? 'Click to take it back.' : `Click to play ${chess.info?.next_move?.san || 'the next move'}.`, state.px, state.py);
  else if (hover?.kind === 'fly') showTag('A fruit fly', 'Catch it.', state.px, state.py);
  else hideTag();

  // UI
  const ri = Math.round(state.t);
  const near = Math.abs(state.t - ri) < 0.28 && !state.opening;
  opening.classList.toggle('hide', state.t > 0.25 || !!state.opening);
  showPanel(near && ri > 0 ? STOPS[ri].key : null);
  progBtns.forEach((b, i) => b.classList.toggle('on', i === ri));
  const stairsVis = state.t > 11.5 && !state.opening;
  // project anchors, then push labels apart vertically so they never overlap
  const placed = stepEls.map((s) => {
    const p = toScreen(s.p);
    const vis = stairsVis && p.z < 1 && p.x > 0 && p.x < window.innerWidth && (s.step < 4 ? state.t > 11.6 : state.t > 12.4);
    return { s, p, vis };
  }).sort((a, b) => a.p.y - b.p.y);
  let lastY = -1e9;
  for (const it of placed) { if (!it.vis) continue; it.p.y = Math.max(it.p.y, lastY); lastY = it.p.y + (it.s.h ||= it.s.el.offsetHeight + 14); }
  for (const { s, p, vis } of placed) {
    s.el.style.opacity = vis ? 1 : 0;
    s.el.style.transform = `translate(${p.x | 0}px, ${(p.y | 0) - 40}px)`;
    s.el.style.left = '0px'; s.el.style.top = '0px';
  }

  renderer.render(scene, camera);
  requestAnimationFrame(frame);
}

// ---------------------------------------------------------------- boot
(async () => {
  const data = await loadAll();
  assemble(data);
  setupScroll();
  cameraAt(0); camera.position.copy(camPos); camera.lookAt(camTgt);
  renderer.compile(scene, camera);
  $('#loader').classList.add('done');
  window.__room = { playChess, jump: (t) => { proxy.t = t; }, scene, camera, state, STOPS, scrollToStop, openView, closeView, renderer }; // for tests
  requestAnimationFrame(frame);
})();
