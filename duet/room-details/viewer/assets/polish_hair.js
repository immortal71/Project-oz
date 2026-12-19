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
  const LAYERS = num('hl', 18), LEN = num('hlen', 0.0075), BEND = num('hbend', 0.9), LIFT = num('hlift', 1.45);
  const base_ = new URL('./polish_hair/', import.meta.url).href;
  const ld = new TH.TextureLoader();
  const strand = ld.load(base_ + 'hair_strand.webp'), col = ld.load(base_ + 'hair_col.webp'), clump = ld.load(base_ + 'hair_clump.webp');
  for (const t of [strand, col, clump]) { t.flipY = base.map.flipY; t.wrapS = t.wrapT = 1001; }
  clump.colorSpace = TH.NoColorSpace; clump.anisotropy = 8;
  const HB = num('hb', 1.0), HSPEC = num('hspec', 1.0);
  const BASE = new TH.Color(0x5e4230).convertSRGBToLinear().multiplyScalar(HB);
  const HL = new TH.Vector3(0.3, 1.0, 0.45).normalize();
  window.__hairCommon = { BASE, HL, HSPEC };
  strand.colorSpace = TH.NoColorSpace; strand.generateMipmaps = true; strand.minFilter = 1008; strand.magFilter = 1006;
  col.colorSpace = base.map.colorSpace || TH.SRGBColorSpace;
  const CROWN = 'vec3(0.1598, 1.3856, 0.2996)';
  for (let k = 1; k <= LAYERS; k++) {
    const t = k / LAYERS;
    const m = new T.Std({ map: col, roughness: 0.95, metalness: 0, alphaTest: 0.5, side: 0, envMapIntensity: 0.15 });
    m.alphaToCoverage = true;
    m.color.setScalar(1);
    m.name = 'M_avatar_hair_shell';
    m.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, { uT: { value: t }, uLen: { value: LEN }, uBend: { value: BEND }, uLift: { value: LIFT }, uStrand: { value: strand }, uHead: { value: base.map }, uClump: { value: clump }, uBase: { value: BASE }, uHL: { value: HL }, uSpec: { value: HSPEC } });
      sh.vertexShader = 'uniform float uT; uniform float uLen; uniform float uBend; varying vec3 vHairT;\n' + sh.vertexShader.replace('#include <begin_vertex>',
        `#include <begin_vertex>
         { vec3 n = normalize(objectNormal);
           // short back and sides, a bit more length on top and at the crown
           float f = 1.15 - 0.70 * clamp((uv.y - 0.17) / 0.28, 0.0, 1.0);
           vec3 dir = normalize(position - ${CROWN}) + vec3(0.0, -0.7, 0.0) + 0.35 * vec3(sin(position.x * 61.0 + position.y * 23.0), 0.0, cos(position.z * 57.0 + position.y * 31.0));
           dir -= n * dot(dir, n); dir = normalize(dir + 1e-5);
           transformed += n * uLen * f * uT + dir * uLen * f * uBend * uT * uT;
           vHairT = normalize((modelViewMatrix * vec4(dir, 0.0)).xyz); }`);
      sh.fragmentShader = 'uniform float uT; uniform float uLift; uniform sampler2D uStrand; uniform sampler2D uHead; uniform sampler2D uClump; uniform vec3 uBase; uniform vec3 uHL; uniform float uSpec; varying vec3 vHairT; float hairFine = 0.5; float hairGap = 0.0;\n' + sh.fragmentShader
        .replace('#include <map_fragment>',
        `#include <map_fragment>
         vec3 hs = texture2D(uStrand, vMapUv).rgb;
         // v24c: colour from combed strand and clump maps (polish_hair/hair_clump.webp: r clump tone, g fine strands,
         // b dark gaps between clumps), not from the painted hair, so the head reads as many strands, not a smooth cap
         vec3 hc = texture2D(uClump, vMapUv).rgb;
         hairFine = hc.g; hairGap = hc.b;
         float ao = mix(0.55, 1.0, pow(uT, 0.8));                       // inner layers in their own shadow
         float tone = (0.32 + 1.05 * hc.r) * (0.50 + 0.85 * hc.g) * (1.0 - 0.70 * hc.b * (1.0 - 0.3 * uT));
         vec3 hcol = uBase * mix(vec3(1.0), vec3(1.16, 1.0, 0.84), uT * (0.4 + 0.6 * hs.g));  // tips a touch lighter and warmer
         diffuseColor.rgb = hcol * tone * ao * (0.85 + 0.30 * hs.g) * 2.8;`)
        .replace('#include <opaque_fragment>',
        `{ // strand sheen (Kajiya-Kay): two thin highlights along the hair direction, broken up by the strands
           vec3 T = normalize(vHairT); vec3 N = normal; vec3 V = normalize(vViewPosition);
           vec3 L = normalize((viewMatrix * vec4(uHL, 0.0)).xyz); vec3 H = normalize(L + V);
           float sft = (hairFine - 0.5) * 0.35;
           vec3 T1 = normalize(T + N * (0.10 + sft)), T2 = normalize(T + N * (-0.15 + sft));
           float d1 = dot(T1, H), d2 = dot(T2, H);
           float s1 = pow(sqrt(max(0.0, 1.0 - d1 * d1)), 90.0), s2 = pow(sqrt(max(0.0, 1.0 - d2 * d2)), 24.0);
           float lit = smoothstep(-0.2, 0.6, dot(N, L));
           float brk = smoothstep(0.30, 0.80, hairFine) * (1.0 - hairGap);
           outgoingLight += (vec3(0.85, 0.80, 0.74) * s1 * 0.06 + uBase * 2.4 * s2 * 0.17) * lit * (0.35 + 0.65 * brk) * uSpec * mix(0.35, 1.0, uT); }
         #include <opaque_fragment>`)
        .replace('#include <alphatest_fragment>',
        `{ float need = 0.06 + uT * 0.88 + (1.0 - smoothstep(0.25, 0.85, hs.b)) * (0.35 + 0.65 * uT);
           // only where the head is painted as hair: a blurred read of the head's own texture (skin is light)
           float hLum = dot( texture2D( uHead, vMapUv, 3.5 ).rgb, vec3( 0.3, 0.59, 0.11 ) );
           need += smoothstep( 0.022, 0.07, hLum ) * ( 0.6 + 0.9 * uT );
           need += texture2D( uClump, vMapUv ).b * 0.30 * uT;   // gaps between clumps reach deeper
           diffuseColor.a = smoothstep(need - 0.035, need + 0.035, hs.r); }
         #include <alphatest_fragment>`);
    };
    m.customProgramCacheKey = () => 'hair3_' + k;
    const sh = new T.Mesh(head.geometry, m);
    sh.name = 'avatar_hair_' + k; sh.castShadow = false; sh.receiveShadow = true; sh.frustumCulled = false;
    sh.renderOrder = 1;
    sh.position.copy(head.position); sh.quaternion.copy(head.quaternion); sh.scale.copy(head.scale);
    head.parent.add(sh);
  }
});

// v24c: the scalp layer under the shells. The head's own texture had the hair painted on as a smooth dark cap,
// which showed between the strands and read as a polished ball. Inside the painted hair area it now takes the same
// combed strand-and-clump colour as the deepest shell, so every layer of the hair carries real strand texture.
fix('hair scalp layer', () => {
  const a = R.objs.avatar; if (!a) throw new Error('avatar missing');
  const head = findAll(a, o => o.isMesh && mats(o).some(m => m.name === 'M_avatar_head'))[0]; if (!head) throw new Error('head missing');
  const TH = window.__v && window.__v.THREE; const HC = window.__hairCommon; if (!TH || !HC) throw new Error('hair common missing');
  const hm = mats(head).find(x => x.name === 'M_avatar_head');
  const dir = new URL('./polish_hair/', import.meta.url).href, ld = new TH.TextureLoader();
  const clump = ld.load(dir + 'hair_clump.webp'), strand = ld.load(dir + 'hair_strand.webp');
  for (const t of [clump, strand]) { t.flipY = hm.map.flipY; t.colorSpace = TH.NoColorSpace; }
  const prev = hm.onBeforeCompile, prevKey = hm.customProgramCacheKey;
  hm.onBeforeCompile = function (sh, r) {
    if (prev && prev !== TH.Material.prototype.onBeforeCompile) prev.call(this, sh, r);
    Object.assign(sh.uniforms, { uScClump: { value: clump }, uScStrand: { value: strand }, uScBase: { value: HC.BASE } });
    sh.fragmentShader = 'uniform sampler2D uScClump; uniform sampler2D uScStrand; uniform vec3 uScBase;\n' + sh.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      { float pl = dot(texture2D(map, vMapUv, 3.5).rgb, vec3(0.3, 0.59, 0.11));
        float hmask = (1.0 - smoothstep(0.022, 0.07, pl)) * smoothstep(0.25, 0.85, texture2D(uScStrand, vMapUv).b);
        vec3 hc = texture2D(uScClump, vMapUv).rgb;
        vec3 hcol = uScBase * (0.32 + 1.05 * hc.r) * (0.50 + 0.85 * hc.g) * (1.0 - 0.70 * hc.b) * 0.8;
        diffuseColor.rgb = mix(diffuseColor.rgb, hcol, hmask); }`);
  };
  hm.customProgramCacheKey = function () { return (prevKey ? prevKey.call(this) : '') + '|scalp3'; };
  hm.needsUpdate = true;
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
    // v24c: per-vertex strand direction for the sheen (cards are rows of 2 vertices from root to tip)
    const ROWS = 6, tan = new Float32Array(nv * 3);
    for (let c = 0; c < nv / (ROWS * 2); c++) for (let r = 0; r < ROWS; r++) for (let sd = 0; sd < 2; sd++) {
      const i = c * ROWS * 2 + r * 2 + sd, a0 = c * ROWS * 2 + Math.max(0, r - 1) * 2 + sd, a1 = c * ROWS * 2 + Math.min(ROWS - 1, r + 1) * 2 + sd;
      let dx = pos[3 * a1] - pos[3 * a0], dy = pos[3 * a1 + 1] - pos[3 * a0 + 1], dz = pos[3 * a1 + 2] - pos[3 * a0 + 2]; const l = Math.hypot(dx, dy, dz) || 1;
      tan[3 * i] = dx / l; tan[3 * i + 1] = dy / l; tan[3 * i + 2] = dz / l;
    }
    g.setAttribute('hairT', new TH.BufferAttribute(tan, 3));
    const atlas = new TH.TextureLoader().load(dir + 'strand_atlas.png'); atlas.colorSpace = TH.NoColorSpace; atlas.anisotropy = 8;
    const m = new TH.MeshStandardMaterial({ map: atlas, vertexColors: true, alphaTest: 0.42, side: TH.DoubleSide, roughness: 0.62, metalness: 0 });
    m.alphaToCoverage = true; m.name = 'M_avatar_hair_cards'; m.roughness = 0.95; m.envMapIntensity = 0.15;
    const HC = window.__hairCommon || {};
    m.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, { uBase: { value: HC.BASE || new TH.Color(0x5e4230).convertSRGBToLinear() }, uHL: { value: HC.HL || new TH.Vector3(0.3, 1, 0.45).normalize() }, uSpec: { value: HC.HSPEC ?? 1 } });
      sh.vertexShader = 'attribute vec3 hairT; varying vec3 vHairT; varying float vHairV;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vHairT = normalize((modelViewMatrix * vec4(hairT, 0.0)).xyz); vHairV = uv.y;');
      sh.fragmentShader = 'uniform vec3 uBase; uniform vec3 uHL; uniform float uSpec; varying vec3 vHairT; varying float vHairV;\n' + sh.fragmentShader
        .replace('#include <color_fragment>', `#include <color_fragment>
          diffuseColor.rgb *= mix(0.30, 0.40, smoothstep(0.0, 0.8, vHairV));
          diffuseColor.a *= smoothstep(0.0, 0.18, vHairV);   // fade in from the root, no hard sliver   // roots in shadow, tips catch light
          float cardTone = texture2D(map, vMapUv).r;`)
        .replace('#include <opaque_fragment>', `{ vec3 T = normalize(vHairT); vec3 N = normal; vec3 V = normalize(vViewPosition);
            vec3 L = normalize((viewMatrix * vec4(uHL, 0.0)).xyz); vec3 H = normalize(L + V);
            vec3 T1 = normalize(T + N * 0.10), T2 = normalize(T - N * 0.15);
            float d1 = dot(T1, H), d2 = dot(T2, H);
            float s1 = pow(sqrt(max(0.0, 1.0 - d1 * d1)), 90.0), s2 = pow(sqrt(max(0.0, 1.0 - d2 * d2)), 24.0);
            float lit = smoothstep(-0.2, 0.6, dot(N, L));
            outgoingLight += (vec3(0.85, 0.80, 0.74) * s1 * 0.03 + uBase * 2.4 * s2 * 0.06) * lit * uSpec * smoothstep(0.2, 0.9, vHairV) * cardTone; }
          #include <opaque_fragment>`);
    };
    m.customProgramCacheKey = () => 'hairCards3';
    const mesh = new TH.Mesh(g, m); mesh.name = 'avatar_hair_cards'; mesh.castShadow = false; mesh.receiveShadow = true; mesh.renderOrder = 2;
    mesh.position.copy(head.position); mesh.quaternion.copy(head.quaternion); mesh.scale.copy(head.scale);
    head.parent.add(mesh);
    log('hair cards', nv, ni / 3);
  }).catch(e => log('FAIL', 'hair cards', e && e.message));
});
