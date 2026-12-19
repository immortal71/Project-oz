// v24 polish: hoodie. Loaded after tweaks.js.
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { params } = R;
const log = (...a) => console.warn('polish', ...a);
const findAll = (root, fn) => { const out = []; root.traverse(o => { if (fn(o)) out.push(o); }); return out; };
const mats = o => (Array.isArray(o.material) ? o.material : [o.material]).filter(Boolean);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };

// v24: fabric on his hoodie. The grey hoodie on the chair shows its knit; his own hoodie was smooth paint from
// across the room. A fine tiling fleece-knit detail normal (polish_hoodie/hoodie_detail.png) is laid over the
// hoodie's own folds, only where the hoodie is (polish_hoodie/hoodie_mask.png, in the body's UV layout), with
// a little matte roughness and a faint tonal grain. The colour, the folds, the jeans, the hands and the pose are
// unchanged. ?hk=0 turns it off; ?hk= strength, ?hrp= knit repeat.
fix('hoodie knit', () => {
  const num = (k, d) => { const v = params.get(k); return v === null ? d : Number(v); };
  const K = num('hk', 3.5); if (!K) return;
  const TH = window.__v && window.__v.THREE; if (!TH) throw new Error('THREE missing');
  const a = R.objs.avatar; if (!a) throw new Error('avatar missing');
  const body = findAll(a, o => o.isMesh && mats(o).some(m => m.name === 'M_avatar_body'))[0]; if (!body) throw new Error('body missing');
  const m = mats(body).find(x => x.name === 'M_avatar_body'); if (!m.normalMap) throw new Error('body normal missing');
  const dir = new URL('./polish_hoodie/', import.meta.url).href, ld = new TH.TextureLoader();
  const det = ld.load(dir + 'hoodie_detail.png'), mask = ld.load(dir + 'hoodie_mask.png');
  det.wrapS = det.wrapT = 1000; det.colorSpace = TH.NoColorSpace; det.anisotropy = 8;
  mask.flipY = m.map ? m.map.flipY : false; mask.colorSpace = TH.NoColorSpace;
  const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey;
  m.onBeforeCompile = function (sh, r) {
    if (prev && prev !== TH.Material.prototype.onBeforeCompile) prev.call(this, sh, r);
    Object.assign(sh.uniforms, { hkDet: { value: det }, hkMask: { value: mask }, hkK: { value: K }, hkRep: { value: num('hrp', 28) } });
    sh.fragmentShader = 'uniform sampler2D hkDet; uniform sampler2D hkMask; uniform float hkK; uniform float hkRep;\n' + sh.fragmentShader
      .replace('#include <map_fragment>', `#include <map_fragment>
        float hkM = texture2D( hkMask, vMapUv ).r;
        vec3 hkD = texture2D( hkDet, vMapUv * hkRep ).xyz * 2.0 - 1.0;
        diffuseColor.rgb *= 1.0 + hkM * clamp( ( hkD.x + hkD.y ) * 3.0, -0.4, 0.4 ) * 0.25;`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        roughnessFactor = mix( roughnessFactor, max( roughnessFactor, 0.86 ), hkM );`)
      .replace('#include <normal_fragment_maps>', TH.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;', `mapN.xy *= normalScale;
        mapN.xy += hkD.xy * hkK * hkM;`));
    if (!/hkD\.xy \* hkK/.test(sh.fragmentShader)) log('FAIL', 'hoodie knit normal hook');
  };
  m.customProgramCacheKey = function () { return (prevKey ? prevKey.call(this) : '') + '_hk1'; };
  m.needsUpdate = true;
});
