// v24 polish: light. Loaded after tweaks.js.
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { scene, params } = R;
const T = R.T;
const log = (...a) => console.warn('polish', ...a);
const findAll = (root, fn) => { const out = []; root.traverse(o => { if (fn(o)) out.push(o); }); return out; };
const mats = o => (Array.isArray(o.material) ? o.material : [o.material]).filter(Boolean);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };

// v24: character light. The room is baked, but the figure is lit only by the real-time key from the desk side,
// so from the room (behind him) he reads dark and flat against the lit walls. This adds light to the figure's
// own materials only (body, head and any hair shells), in the shader, so the room, its exposure and grade are
// untouched and no light or shadow map is added:
//  - a soft warm fill from the room side, where the ceiling light is (wrapped diffuse, scaled by the albedo,
//    so colours keep their value relationships: dark hair stays dark, the hoodie stays its colour);
//  - a faint cool rim on the edges that face the window and screens, so the silhouette separates from the
//    desk and wall behind him.
// ?lp=0 turns it off; ?lpf= fill strength, ?lpr= rim strength (for tuning).
fix('character light', () => {
  const a = R.objs.avatar; if (!a) throw new Error('avatar missing');
  const num = (k, d) => { const v = params.get(k); return v === null ? d : Number(v); };
  if (num('lp', 1) === 0) return;
  const TH = window.__v && window.__v.THREE; if (!TH) throw new Error('THREE missing');
  const FILL = 0xffe2c0, RIM = 0xc8d8ff;
  const U = {
    lpFillDir: { value: new TH.Vector3(0.55, 0.55, 0.65).normalize() },
    lpFillCol: { value: new TH.Color(FILL).multiplyScalar(num('lpf', 0.30)) },
    lpRimDir: { value: new TH.Vector3(0.75, 0.25, -0.6).normalize() },
    lpRimCol: { value: new TH.Color(RIM).multiplyScalar(num('lpr', 0.22)) },
  };
  window.__lightPolish = {
    U, set(o) {
      if (o.fill !== undefined) U.lpFillCol.value.set(FILL).multiplyScalar(o.fill);
      if (o.rim !== undefined) U.lpRimCol.value.set(RIM).multiplyScalar(o.rim);
    },
  };
  const patch = m => {
    if (!m || m.userData.lightPolish || !m.isMeshStandardMaterial) return false;
    m.userData.lightPolish = true;
    const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey;
    m.onBeforeCompile = function (sh, r) {
      if (prev) prev.call(this, sh, r);
      Object.assign(sh.uniforms, U);
      sh.fragmentShader = 'uniform vec3 lpFillDir; uniform vec3 lpFillCol; uniform vec3 lpRimDir; uniform vec3 lpRimCol;\n' +
        sh.fragmentShader
          .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
          {
            vec3 lpN = inverseTransformDirection( normal, viewMatrix );
            // wrapped fill: soft, never a hard terminator
            float lpW = clamp( ( dot( lpN, lpFillDir ) + 0.6 ) / 1.6, 0.0, 1.0 );
            irradiance += lpFillCol * lpW * lpW;
          }`)
          .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
          {
            vec3 lpN = inverseTransformDirection( normal, viewMatrix );
            float lpF = 1.0 - clamp( dot( normal, normalize( vViewPosition ) ), 0.0, 1.0 );
            float lpR = pow( lpF, 3.0 ) * smoothstep( -0.1, 0.6, dot( lpN, lpRimDir ) );
            reflectedLight.indirectSpecular += lpRimCol * lpR * mix( vec3( 0.35 ), diffuseColor.rgb, 0.5 );
          }`);
    };
    m.customProgramCacheKey = function () { return (prevKey ? prevKey.call(this) : '') + '_lp1'; };
    m.needsUpdate = true;
    return true;
  };
  const sweep = () => { let n = 0; a.traverse(o => { if (o.isMesh) for (const m of mats(o)) if (/^M_avatar/.test(m.name || '')) n += patch(m) ? 1 : 0; }); return n; };
  const n = sweep();
  if (!n) throw new Error('no avatar materials');
  // other fixes may add hair shells or swap avatar materials a little later: pick those up too
  let tries = 0; const iv = setInterval(() => { sweep(); if (++tries > 20) clearInterval(iv); }, 1500);
});
