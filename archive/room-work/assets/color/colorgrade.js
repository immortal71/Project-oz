// Colour / art-direction pass for the "back" of the room: backdrop, wall paint, cut caps, ground shadow and grade.
// Self-contained. Call once after the bake + inpaint have run:  applyColor(scene, renderer, roots, { grade, camera, controls })
// URL overrides for tuning: ?wall=r,g,b (back-wall multiplier, linear)  ?side=r,g,b  ?cg=0 disables the whole pass.
import * as THREE from 'three';
import { inpaintWall } from './wave2.js';

const qs = new URLSearchParams(location.search);
const vec = (k, d) => { const s = qs.get(k); return s ? s.split(',').map(Number) : d; };

export const PALETTE = {
  back: vec('wall', [0.30, 0.345, 0.245]),   // deep muted sage-olive (multiplies the warm off-white plaster albedo)
  side: vec('side', [0.86, 0.80, 0.70]),     // warm greige for the other inner walls
  outer: [0.52, 0.49, 0.46],                 // outside faces of the shell: quiet mid taupe, never paper-white
  cap: 0x2b2724,                             // cut caps + slab: one warm charcoal
  bgIn: '#a39a8e', bgMid: '#6f675e', bgOut: '#2a2623', // backdrop radial: warm taupe behind the room -> deep warm charcoal
};

export function applyColor(scene, renderer, roots = {}, opts = {}) {
  if (qs.get('cg') === '0') return null;
  const P = PALETTE, out = { walls: 0, caps: 0 };
  scene.updateMatrixWorld(true);

  // 1. walls: replace the pale mint accent with a deeper sage-olive, warm greige elsewhere, plaster breakup,
  //    a soft vertical falloff (brighter low/mid where the window light lands, darker toward the ceiling) and a contact shadow at the base.
  const v3 = (a) => `vec3(${a.map((x) => x.toFixed(4)).join(',')})`;
  const WALL = `
 {
  vec3 cgP = vAccentP, cgN = vAccentN;
  bool cgOuter = dot(normalize(cgN.xz + 1e-5), cgP.xz - vec2(0.35, 0.0)) > 0.0 && abs(cgN.y) < 0.5;
  bool cgBack = cgP.z < -1.45 && abs(cgN.z) > 0.7;
  vec3 cgTint = cgOuter ? ${v3(P.outer)} : (cgBack ? ${v3(P.back)} : ${v3(P.side)});
  // large-scale plaster variation (two octaves of cheap value noise in wall space), +-4 %
  vec2 cgUV = (abs(cgN.z) > 0.7 ? cgP.xy : cgP.zy) * vec2(1.1, 1.1);
  vec2 cgI = floor(cgUV), cgF = fract(cgUV); cgF = cgF * cgF * (3.0 - 2.0 * cgF);
  #define CGH(p) fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453)
  float cgN1 = mix(mix(CGH(cgI), CGH(cgI + vec2(1,0)), cgF.x), mix(CGH(cgI + vec2(0,1)), CGH(cgI + vec2(1,1)), cgF.x), cgF.y);
  vec2 cgUV2 = cgUV * 3.7 + 11.0; vec2 cgI2 = floor(cgUV2), cgF2 = fract(cgUV2); cgF2 = cgF2 * cgF2 * (3.0 - 2.0 * cgF2);
  float cgN2 = mix(mix(CGH(cgI2), CGH(cgI2 + vec2(1,0)), cgF2.x), mix(CGH(cgI2 + vec2(0,1)), CGH(cgI2 + vec2(1,1)), cgF2.x), cgF2.y);
  float cgVar = 1.0 + (cgN1 - 0.5) * 0.07 + (cgN2 - 0.5) * 0.035;
  float cgGrad = cgOuter ? 1.0 : mix(1.0, 0.86, smoothstep(1.2, 2.7, cgP.y));          // ceiling falloff
  float cgFoot = cgOuter ? 1.0 : mix(0.62, 1.0, smoothstep(0.0, 0.16, cgP.y));          // base contact shadow above the skirting
  diffuseColor.rgb *= cgTint * cgVar * cgGrad * cgFoot;
 }`;
  const ACCENT = 'if (vAccentP.z < -1.45 && abs(vAccentN.z) > 0.7) diffuseColor.rgb *= vec3(0.50, 0.66, 0.50);';
  const seen = new Set();
  scene.traverse((o) => {
    if (!o.isMesh) return;
    for (const m of [].concat(o.material)) {
      if (!m || seen.has(m)) continue; seen.add(m);
      if (/wall_plaster/.test(m.name)) {
        const prev = m.onBeforeCompile;
        m.onBeforeCompile = (sh, r) => {
          prev?.call(m, sh, r);
          if (!sh.fragmentShader.includes('vAccentP')) { // daylight.js did not inject the varyings (night mode): add them
            sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAccentP; varying vec3 vAccentN;')
              .replace('#include <project_vertex>', '#include <project_vertex>\n vAccentP = (modelMatrix * vec4(transformed,1.0)).xyz; vAccentN = normalize(mat3(modelMatrix) * objectNormal);');
            sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vAccentP; varying vec3 vAccentN;')
              .replace('#include <color_fragment>', '#include <color_fragment>\n' + ACCENT);
          }
          sh.fragmentShader = sh.fragmentShader.replace(ACCENT, WALL);
        };
        const key = m.customProgramCacheKey?.() || '';
        m.customProgramCacheKey = () => key + '|cg1';
        m.needsUpdate = true; out.walls++;
      } else if (/cutface/.test(m.name)) { // cut caps and the floor slab: one crisp warm charcoal (reads as a section cut)
        m.color.set(P.cap); m.map = null; m.roughness = 0.85; m.envMapIntensity = 0.15;
        if (m.lightMap) m.lightMapIntensity = Math.min(m.lightMapIntensity, 0.6);
        m.needsUpdate = true; out.caps++;
      }
    }
  });

  // 1b. back-wall fixes: the 1-px light seams above/below the window (x=-0.2 / 0.8: lightmap gutter texels at the quad T-junctions)
  //     are in-painted from the wall either side, and the stair-step baked notch above the bookshelf (x 1.25..2.2, y 1.8..2.2) is in-painted in the lightmap.
  {
    out.seams = [];
    for (const x of [-0.2, 0.8]) for (const [y0, y1] of [[0.02, 0.92], [2.08, 2.76]])
      try { out.seams.push(inpaintWall(scene, { x0: x - 0.06, x1: x + 0.06, y0, y1 }).painted); } catch (e) { out.seams.push(String(e)); }
    try { out.notch = inpaintWall(scene, { x0: 1.25, x1: 2.2, y0: 1.8, y1: 2.2 }); } catch (e) { out.notch = String(e); }
  }

  // 2. backdrop: a radial vignette that frames the room (light warm taupe behind it, deep charcoal at the corners)
  {
    const c = document.createElement('canvas'); c.width = 1024; c.height = 640; const g = c.getContext('2d');
    const gr = g.createRadialGradient(512, 290, 20, 512, 330, 720);
    gr.addColorStop(0, P.bgIn); gr.addColorStop(0.45, P.bgMid); gr.addColorStop(1, P.bgOut);
    g.fillStyle = gr; g.fillRect(0, 0, 1024, 640);
    const im = g.getImageData(0, 0, 1024, 640), d = im.data; // fine noise kills 8-bit banding in the big gradient
    for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - 0.5) * 3; d[i] += n; d[i + 1] += n; d[i + 2] += n; }
    g.putImageData(im, 0, 0);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; scene.background = t;
  }

  // 3. soft ground contact shadow under the room (the room sits on something instead of floating)
  {
    const box = new THREE.Box3();
    const slab = scene.getObjectByName('obj_room_slab'), floor = scene.getObjectByName('obj_room_floor');
    if (slab) box.setFromObject(slab); else if (floor) box.setFromObject(floor);
    if (!box.isEmpty()) {
      const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
      const gr = g.createRadialGradient(128, 128, 30, 128, 128, 128);
      gr.addColorStop(0, 'rgba(12,10,8,0.75)'); gr.addColorStop(0.45, 'rgba(12,10,8,0.45)'); gr.addColorStop(1, 'rgba(12,10,8,0)');
      g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
      const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
      const s = box.getSize(new THREE.Vector3()), ctr = box.getCenter(new THREE.Vector3());
      const sh = new THREE.Mesh(new THREE.PlaneGeometry(s.x * 1.7, s.z * 1.7).rotateX(-Math.PI / 2),
        new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: true, fog: false }));
      sh.position.set(ctr.x + 0.15, box.min.y - 0.01, ctr.z + 0.1); sh.renderOrder = -1; sh.castShadow = sh.receiveShadow = false;
      sh.name = 'cg_ground_shadow'; scene.add(sh);
    }
  }

  // 4. bottom fade (viewer.js) recoloured to the backdrop edge, and only shown when the camera is pulled back
  const fade = window.__fade;
  if (fade) {
    fade.style.background = `linear-gradient(to top, ${P.bgOut} 0%, rgba(42,38,35,0) 100%)`;
    fade.style.transition = 'opacity .4s';
    if (opts.camera && opts.controls) {
      const tick = () => { fade.style.opacity = opts.camera.position.distanceTo(opts.controls.target) > 5 ? '0.85' : '0'; requestAnimationFrame(tick); };
      tick();
    }
  }

  // 5. grade: controlled contrast, warm key vs cool shadows, no crushed blacks
  const G = opts.grade?.uniforms;
  if (G) {
    if (!qs.get('cool')) G.cool.value = 0.42;
    if (!qs.get('con')) G.con.value = 1.14;
    if (!qs.get('sat')) G.sat.value = 0.9;
    if (!qs.get('vig')) G.vig.value = 0.42;
  }
  if (!qs.get('ex')) renderer.toneMappingExposure = 0.82;
  console.warn('colorgrade', JSON.stringify(out));
  return out;
}
