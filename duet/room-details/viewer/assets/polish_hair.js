// v24 polish: hair. Loaded after tweaks.js.
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { scene, params } = R;
const T = R.T;
const log = (...a) => console.warn('polish', ...a);
const findAll = (root, fn) => { const out = []; root.traverse(o => { if (fn(o)) out.push(o); }); return out; };
const mats = o => (Array.isArray(o.material) ? o.material : [o.material]).filter(Boolean);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };

// v24: real short hair. The figure's hair was only painted on the scalp, so from behind it read as a flat,
// glossy dark cap. Grow it as stacked hair shells over the painted hair area. The strand map
// (polish_hair/hair_strand.webp, made offline from the head's own UVs) holds thin tapered strands laid along
// the growth flow (from the crown down to the nape and the ears): R = strand height, G = per-strand tone,
// B = how far in from the hairline. Shell colour comes from polish_hair/hair_col.webp, the painted hair with
// its baked gloss calmed and pushed out past the hairline, so wisps at the nape stay hair-coloured. The face,
// ears and forehead get no shells; the head material itself is not touched.
fix('hair', () => {
  const a = R.objs.avatar; if (!a) throw new Error('avatar missing');
  const head = findAll(a, o => o.isMesh && mats(o).some(m => m.name === 'M_avatar_head'))[0];
  if (!head) throw new Error('head missing');
  const base = mats(head)[0]; if (!base.map) throw new Error('head texture missing');
  const TH = window.__v && window.__v.THREE; if (!TH) throw new Error('THREE missing');
  const num = (k, d) => { const v = params.get(k); return v === null ? d : Number(v); };
  const LAYERS = num('hl', 18), LEN = num('hlen', 0.010), BEND = num('hbend', 0.9), LIFT = num('hlift', 1.45);
  const base_ = new URL('./polish_hair/', import.meta.url).href;
  const ld = new TH.TextureLoader();
  const strand = ld.load(base_ + 'hair_strand.webp'), col = ld.load(base_ + 'hair_col.webp');
  for (const t of [strand, col]) { t.flipY = base.map.flipY; t.wrapS = t.wrapT = 1001; }
  strand.colorSpace = TH.NoColorSpace; strand.generateMipmaps = true; strand.minFilter = 1008; strand.magFilter = 1006;
  col.colorSpace = base.map.colorSpace || TH.SRGBColorSpace;
  const CROWN = 'vec3(0.1598, 1.3856, 0.2996)';
  for (let k = 1; k <= LAYERS; k++) {
    const t = k / LAYERS;
    const m = new T.Std({ map: col, roughness: 0.74, metalness: 0, alphaTest: 0.5, side: 0 });
    m.alphaToCoverage = true;
    m.color.setScalar(1);
    m.name = 'M_avatar_hair_shell';
    m.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, { uT: { value: t }, uLen: { value: LEN }, uBend: { value: BEND }, uLift: { value: LIFT }, uStrand: { value: strand }, uHead: { value: base.map } });
      sh.vertexShader = 'uniform float uT; uniform float uLen; uniform float uBend;\n' + sh.vertexShader.replace('#include <begin_vertex>',
        `#include <begin_vertex>
         { vec3 n = normalize(objectNormal);
           // short back and sides, a bit more length on top and at the crown
           float f = 1.15 - 0.70 * clamp((uv.y - 0.17) / 0.28, 0.0, 1.0);
           vec3 dir = normalize(position - ${CROWN}) + vec3(0.0, -0.7, 0.0);
           dir -= n * dot(dir, n); dir = normalize(dir + 1e-5);
           transformed += n * uLen * f * uT + dir * uLen * f * uBend * uT * uT; }`);
      sh.fragmentShader = 'uniform float uT; uniform float uLift; uniform sampler2D uStrand; uniform sampler2D uHead;\n' + sh.fragmentShader
        .replace('#include <map_fragment>',
        `#include <map_fragment>
         vec3 hs = texture2D(uStrand, vMapUv).rgb;
         // roots dark, tips a little lighter and warmer; each strand its own tone
         float tone = 0.55 + 0.50 * uT * uLift;
         tone *= 0.68 + 0.64 * hs.g;
         diffuseColor.rgb *= tone;
         diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.10, 0.97, 0.86), smoothstep(0.55, 1.0, hs.g) * uT);`)
        .replace('#include <alphatest_fragment>',
        `{ float need = 0.06 + uT * 0.88 + (1.0 - smoothstep(0.25, 0.85, hs.b)) * (0.35 + 0.65 * uT);
           // only where the head is painted as hair: a blurred read of the head's own texture (skin is light)
           float hLum = dot( texture2D( uHead, vMapUv, 3.5 ).rgb, vec3( 0.3, 0.59, 0.11 ) );
           need += smoothstep( 0.022, 0.07, hLum ) * ( 0.6 + 0.9 * uT );
           diffuseColor.a = smoothstep(need - 0.035, need + 0.035, hs.r); }
         #include <alphatest_fragment>`);
    };
    m.customProgramCacheKey = () => 'hair2_' + k;
    const sh = new T.Mesh(head.geometry, m);
    sh.name = 'avatar_hair_' + k; sh.castShadow = false; sh.receiveShadow = true; sh.frustumCulled = false;
    sh.renderOrder = 1;
    sh.position.copy(head.position); sh.quaternion.copy(head.quaternion); sh.scale.copy(head.scale);
    head.parent.add(sh);
  }
});

// v24b: strand cards. The shells give the hair its density; on top of them sit about 4,200 thin tapered hair
// cards grown offline from the head's own surface (polish_hair/hair_cards.bin.txt, base64): short at the back and sides,
// longer on top, laid along the growth flow from the crown, standing a few millimetres off the scalp, so the
// silhouette breaks up like real short hair. Each card takes its colour from the painted hair at its root, a
// little lighter at the tips. ?hc=0 turns the cards off.
fix('hair cards', () => {
  if (params.get('hc') === '0') return;
  const TH = window.__v && window.__v.THREE; if (!TH) throw new Error('THREE missing');
  const a = R.objs.avatar; if (!a) throw new Error('avatar missing');
  const head = findAll(a, o => o.isMesh && mats(o).some(m => m.name === 'M_avatar_head'))[0]; if (!head) throw new Error('head missing');
  const dir = new URL('./polish_hair/', import.meta.url).href;
  fetch(dir + 'hair_cards.bin.txt').then(r => r.text()).then(t => {
    const bin = atob(t.trim()), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i); const buf = u8.buffer;
    const h = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 0, 64)).trim());
    let o = 64; const nv = h.v, ni = h.i;
    const pos = new Float32Array(buf, o, nv * 3); o += nv * 12;
    const nor = new Float32Array(buf, o, nv * 3); o += nv * 12;
    const uv = new Float32Array(buf, o, nv * 2); o += nv * 8;
    const col = new Uint8Array(buf, o, nv * 4); o += nv * 4;
    const idx = new Uint32Array(buf, o, ni);
    const g = new TH.BufferGeometry();
    g.setAttribute('position', new TH.BufferAttribute(pos, 3)); g.setAttribute('normal', new TH.BufferAttribute(nor, 3));
    g.setAttribute('uv', new TH.BufferAttribute(uv, 2)); g.setAttribute('color', new TH.BufferAttribute(col, 4, true));
    g.setIndex(new TH.BufferAttribute(idx, 1)); g.computeBoundingSphere();
    const atlas = new TH.TextureLoader().load(dir + 'strand_atlas.png'); atlas.colorSpace = TH.SRGBColorSpace; atlas.anisotropy = 8;
    const m = new TH.MeshStandardMaterial({ map: atlas, vertexColors: true, alphaTest: 0.42, side: TH.DoubleSide, roughness: 0.62, metalness: 0 });
    m.alphaToCoverage = true; m.name = 'M_avatar_hair_cards';
    const mesh = new TH.Mesh(g, m); mesh.name = 'avatar_hair_cards'; mesh.castShadow = false; mesh.receiveShadow = true; mesh.renderOrder = 2;
    mesh.position.copy(head.position); mesh.quaternion.copy(head.quaternion); mesh.scale.copy(head.scale);
    head.parent.add(mesh);
    log('hair cards', nv, ni / 3);
  }).catch(e => log('FAIL', 'hair cards', e && e.message));
});
