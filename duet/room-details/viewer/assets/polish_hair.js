// v24 polish: hair. Loaded after tweaks.js.
import SCALP_MASK from './polish_hair/scalp_mask.js';
// start loading the groom at once (it is the only network asset), before anything else waits
const groomText = new URLSearchParams(location.search).get('hc') === '0' ? null : fetch(new URL('./polish_hair/' + (new URLSearchParams(location.search).get('hg') || 'groom') + '.bin.txt', import.meta.url).href)
  .then(r => { if (!r.ok) throw new Error('groom ' + r.status); return r.text(); });
if (groomText) groomText.catch(() => {});
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { scene, params } = R;
const T = R.T;
const log = (...a) => console.warn('polish', ...a);
const findAll = (root, fn) => { const out = []; root.traverse(o => { if (fn(o)) out.push(o); }); return out; };
const mats = o => (Array.isArray(o.material) ? o.material : [o.material]).filter(Boolean);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };
const num = (k, d) => { const v = params.get(k); return v === null ? d : Number(v); };
const headOf = () => { const a = R.objs.avatar; if (!a) throw new Error('avatar missing'); const h = findAll(a, o => o.isMesh && mats(o).some(m => m.name === 'M_avatar_head'))[0]; if (!h) throw new Error('head missing'); return h; };

// v26 hair. The figure's hair existed only as paint on the head texture: a smooth, glossy dark cap with a baked
// highlight. It is now two parts that need nothing slow from the network to look right:
//  1. scalp (instant): inside the painted hair area the head turns into matte hair roots (no gloss, no baked
//     highlight, a soft lift on top), fading into the skin over a wide soft band at the nape; just below the
//     front hairline the painted dark hairline shading is lifted to skin so there is only one hairline;
//  2. a short-hair card groom (polish_hair/groom.bin.txt, ~10k cards grown offline from the head surface:
//     crown whorl, short tapered back and sides, a bit longer on top, broad soft clumps, a top lift baked into
//     the colours, cards getting shorter, thinner and sparser toward the hairline so the nape feathers out).
//     Its strand texture is drawn here in code (no download) with mip levels that keep the hair's coverage at
//     a distance. Plain built-in material, matte, colour from the vertices.
// r6: colour moved from mauve-maroon to a neutral dark brown (real-viewer hair pixels hue ~23 deg, r/b ~1.65, g/b ~1.25);
// once the cards are in, the scalp only shows in the gaps, so it loses its painted detail and gets lighter (no dark grain);
// the cards get an ambient floor where they face down and where they are seen edge-on, so the lower back and the outline
// never crush to black. Every smoothstep keeps its edges in ascending order (reversed edges are undefined in GLSL).
// ?hc=0 cards off, ?hs=0 scalp change off. The scalp patch works in either order with polish_face.js: each hook
// has a fallback anchor and anything that cannot be placed is reported as FAIL.
const TH = window.__v && window.__v.THREE;
const ROOT = [0.178, 0.139, 0.109];   // sRGB root brown (warm, hue ~26 deg in sRGB; r8 a touch less red)
const SCALP = {};
const TIPL = [0.2673 * 1.06, 0.2284, 0.1899 * 0.9].map(c => Math.pow(c, 2.2) * 0.9);   // warm, never grey   // tip colour (linear), for the outline lift
// put code next to the first anchor found in a shader; report if none is there
function hook(src, anchors, code, name) {
  for (const [a, where] of anchors) {
    if (src.indexOf(a) >= 0) return src.replace(a, where === 'before' ? code + '\n' + a : a + '\n' + code);
  }
  log('FAIL', 'hair scalp hook ' + name + ' (no anchor; another module replaced it)');
  return src;
}

fix('hair scalp', () => {
  if (params.get('hs') === '0') return;
  if (!TH) throw new Error('THREE missing');
  const head = headOf(); const hm = mats(head).find(x => x.name === 'M_avatar_head');
  const raw = atob(SCALP_MASK), u8 = new Uint8Array(raw.length); for (let i = 0; i < raw.length; i++) u8[i] = raw.charCodeAt(i);
  if (u8.length !== 128 * 128 * 4) throw new Error('scalp mask size ' + u8.length);
  const mask = new TH.DataTexture(u8, 128, 128, TH.RGBAFormat, TH.UnsignedByteType);
  mask.magFilter = mask.minFilter = TH.LinearFilter; mask.generateMipmaps = false; mask.flipY = false; mask.needsUpdate = true;
  const rc = new TH.Color().setRGB(...ROOT, TH.SRGBColorSpace);
  const U = { uHairMask: { value: mask }, uHairRoot: { value: new TH.Vector3(rc.r, rc.g, rc.b).multiplyScalar(num('hsb', 1.5)) },
    uHairTop: { value: num('hstop', 0.22) }, uSkinL: { value: num('hskin', 1.0) }, uHairDet: { value: num('hsdet', 0.75) }, uHairDbg: { value: params.get('hmask') === '1' ? 1 : params.get('hmask') === '2' ? 2 : params.get('hmask') === '3' ? 3 : 0 }, uHairLow: { value: num('hslow', 1.4) }, uHairGap: { value: new TH.Vector2(1, 1) }, uHairEdge: { value: num('hsedge', 0.8) }, uHairDetLow: { value: num('hsdet', 0.75) }, uHairMid: { value: num('hsmid', 0.1) }, uSkinNape: { value: new TH.Vector3(0.4294, 0.2004, 0.124).multiplyScalar(num('hsnk', 0.9)) } };
  SCALP.U = U;
  const prev = hm.onBeforeCompile, prevKey = hm.customProgramCacheKey;
  hm.onBeforeCompile = function (sh, r) {
    if (prev && prev !== TH.Material.prototype.onBeforeCompile) prev.call(this, sh, r);
    Object.assign(sh.uniforms, U);
    let fs = 'uniform sampler2D uHairMask; uniform vec3 uHairRoot; uniform float uHairTop; uniform float uSkinL; uniform float uHairDbg; uniform float uHairDet; uniform float uHairLow; uniform vec2 uHairGap; uniform float uHairEdge; uniform float uHairDetLow; uniform float uHairMid; uniform vec3 uSkinNape;\nfloat hairM = 0.0; float hairC = 0.0; float hairNp = 0.0;\n' + sh.fragmentShader;
    // colour: after the base map and after any other module's albedo changes (they sit right after map_fragment)
    fs = hook(fs, [['#include <color_fragment>', 'before'], ['#include <map_fragment>', 'after'], ['#include <alphamap_fragment>', 'before']], `
      { vec4 hmk = texture2D( uHairMask, vMapUv ); hairM = smoothstep( 0.1, 0.9, hmk.g ); hairC = hmk.r;
        // below the front hairline and at the nape: lift the painted dark hairline shading and stray painted locks to the
        // skin's value (one hairline only, no dark tail under the nape); done first so the hair edge blends into lifted skin
        diffuseColor.rgb *= 1.0 + 1.5 * hmk.b * uSkinL;
        // r9: inside the side/temple fade the lifted painted hair is taken toward a neutral warm grey-brown (skin seen
        // through fine hair), so the fade does not turn into an orange band
        { float hSf = hmk.b * smoothstep( 0.02, 0.15, hmk.r ) * ${num('hsfd', 0.5).toFixed(2)}; diffuseColor.rgb = mix( diffuseColor.rgb, vec3( dot( diffuseColor.rgb, vec3( 0.3, 0.59, 0.11 ) ) ) * vec3( 1.25, 1.0, 0.85 ), clamp( hSf * 2.0, 0.0, 0.6 ) ); }
        float hTopW = hmk.a * ( 1.0 - step( 0.3, vMapUv.y ) ), hNape = hmk.a * step( 0.3, vMapUv.y ); hairNp = hNape;
        // the painted hair's strand detail, compressed (no baked highlight survives), under a matte root colour
        // high-pass of the painting: the strand detail stays, the baked highlight (low frequency) goes
        float pl = dot( texture2D( map, vMapUv, 0.5 ).rgb, vec3( 0.3, 0.59, 0.11 ) );
        float pb = dot( texture2D( map, vMapUv, 4.5 ).rgb, vec3( 0.3, 0.59, 0.11 ) );
        float hWny = 1.0;
        #ifndef FLAT_SHADED
        hWny = ( vec4( normalize( vNormal ), 0.0 ) * viewMatrix ).y;
        #endif
        // after the cards load the painted detail is toned down on the upper head (it read as dark grain between cards),
        // but kept on the lower back and the feathered nape, where the cards are sparse and it reads as fine short hair
        float hDet = mix( mix( uHairDetLow, uHairDet, smoothstep( -0.35, 0.3, hWny ) ), 0.75, 1.0 - smoothstep( 0.45, 1.0, hairC ) );
        // r8: two bands: the fine strand detail (bias 0.5 over bias 2.5) is kept, the painted curls' mid-size light/dark
        // blotches (bias 2.5 over bias 4.5) are mostly flattened, so the matte cap reads even, not blotchy
        float pm = dot( texture2D( map, vMapUv, 2.5 ).rgb, vec3( 0.3, 0.59, 0.11 ) );
        float pt = clamp( pow( pl / max( pm, 0.004 ), hDet ) * pow( pm / max( pb, 0.004 ), hDet * uHairMid ), 0.5, 1.6 );   // the feathered nape edge keeps the painted fine-hair detail
        // r8: painted dark locks below the nape hairline are lifted to the neck skin colour (keeping a little of the fine detail)
        diffuseColor.rgb = mix( diffuseColor.rgb, max( diffuseColor.rgb, uSkinNape * clamp( pow( pl / max( pm, 0.004 ), 0.5 ), 0.85, 1.15 ) ), hNape );
        vec3 hcol = uHairRoot * pt * ( 1.0 + uHairTop * hTopW );
        // under the nape and the lower back the scalp shows through as mid brown, not root colour (that area gets
        // little light, a dark root tone there read as a black band)
        // r7: none of these lifts reach the last ~10 mm above the nape/ear hairline (hairC ramps 0..1 over ~14 mm there),
        // so the edge does not turn into a flat translucent grey band; the edge tint ramps warm into the skin instead
        float hEdgeK = smoothstep( 0.45, 1.0, hairC );
        #ifndef FLAT_SHADED
        { float wny = ( vec4( normalize( vNormal ), 0.0 ) * viewMatrix ).y; hcol *= 1.0 + hEdgeK * uHairLow * ( 1.0 - smoothstep( -0.45, 0.35, wny ) );
          // at the silhouette the scalp is seen edge-on and gets little light: lift it so no dark rim peeks between cards
          float sndv = abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ); hcol *= 1.0 + hEdgeK * uHairLow * ( 1.0 - smoothstep( 0.1, 0.4, sndv ) );
          // once the cards are in: the gaps between them are lifted on the upper head, kept near root tone on the lower third
          hcol *= mix( 1.0, mix( uHairGap.y, uHairGap.x, smoothstep( -0.35, 0.3, wny ) ), hEdgeK ); }
        #endif
        hcol = mix( hcol, diffuseColor.rgb * vec3( 1.05, 1.0, 0.95 ), uHairEdge * ( 1.0 - hEdgeK ) );   // the painted fine hair itself near the edge
        diffuseColor.rgb = mix( diffuseColor.rgb, hcol, hairC ); } // hairScalpColour`, 'colour');
    // matte: set late so a later roughness change from another module cannot bring the gloss back
    fs = hook(fs, [['#include <lights_physical_fragment>', 'before'], ['#include <roughnessmap_fragment>', 'after']],
      ' roughnessFactor = mix( roughnessFactor, 1.0, hairM ); // hairScalpRough', 'rough');
    fs = hook(fs, [['#include <emissivemap_fragment>', 'before'], ['#include <normal_fragment_maps>', 'after'], ['#include <clearcoat_normal_fragment_begin>', 'before']],
      ' normal = normalize( mix( normal, nonPerturbedNormal, hairM ) ); // hairScalpNormal', 'normal');
    fs = hook(fs, [['#include <aomap_fragment>', 'after'], ['#include <lights_fragment_end>', 'after']],
      ' reflectedLight.indirectSpecular *= 1.0 - 0.85 * hairM; reflectedLight.directSpecular *= 1.0 - 0.9 * hairM; // hairScalpSpec', 'spec');
    fs = hook(fs, [['#include <dithering_fragment>', 'after']], ' if ( uHairDbg > 0.5 && uHairDbg < 1.5 && hairC > 0.5 ) gl_FragColor = vec4( 1.0, 0.0, 1.0, 1.0 ); if ( uHairDbg > 2.5 ) gl_FragColor = vec4( hairNp, hairC, 0.0, 1.0 ); else if ( uHairDbg > 1.5 ) { if ( vMapUv.x < 0.012 || vMapUv.x > 0.988 ) gl_FragColor = vec4( 0.0, 1.0, 0.0, 1.0 ); if ( abs( fract( vMapUv.y * 50.0 ) - 0.5 ) < 0.04 ) gl_FragColor.b = 1.0; }', 'dbg');
    for (const k of ['hairScalpColour', 'hairScalpRough', 'hairScalpNormal', 'hairScalpSpec']) if (fs.indexOf(k) < 0) log('FAIL', 'hair scalp missing ' + k);
    sh.fragmentShader = fs;
  };
  hm.customProgramCacheKey = function () { return (prevKey ? prevKey.call(this) : '') + '|scalp9' + num('hsfd', 0.5); };
  hm.needsUpdate = true;
});

// strand atlas, drawn in code: 8 card variants side by side (32 px each), v from root (0) to tip (1).
// RGB = strand tone (linear), A = coverage. Mip levels are built by hand and their alpha rescaled so the share of
// texels passing the alpha test stays the same, so the hair keeps its density far away instead of thinning out.
function strandAtlas() {
  const VW = 32, NV = 8, W = VW * NV, H = 128; let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const lvl0 = new Float32Array(W * H * 4);
  const put = (v, x, y, tone, cov) => { const o = (y * W + v * VW + x) * 4; if (cov > lvl0[o + 3]) { lvl0[o] = lvl0[o + 1] = lvl0[o + 2] = tone; lvl0[o + 3] = cov; } };
  for (let v = 0; v < NV; v++) {
    const sparse = v >= 6;   // variants 6 and 7: a few thin separate hairs, for the cards at the hairline (feathered edge)
    const k = sparse ? 3 + Math.floor(rnd() * 2) : num('hk', 6) + Math.floor(rnd() * 3);
    // strands come in 2-3 sub-clumps that share a length and a tone and converge a little at the tips, so the card
    // reads as a few soft locks instead of an even comb of fine lines
    const ng = sparse ? k : 2 + Math.floor(rnd() * 2), grp = [];
    for (let gI = 0; gI < ng; gI++) grp.push({ cx: 4 + (gI + 0.5) / ng * (VW - 8) + (rnd() - 0.5) * 2, len: (sparse ? num('hsp0', 0.45) : 0.8) + rnd() * (sparse ? 1 - num('hsp0', 0.45) : 0.2), br: num('hbr0', 1.0) + rnd() * (1 - num('hbr0', 1.0)) });
    for (let s = 0; s < k; s++) {
      const G = grp[Math.floor((s + 0.5) / k * ng)];
      const x0 = 3 + (s + 0.5) / k * (VW - 6) + (rnd() - 0.5) * 2, w0 = (VW - 6) / k * (sparse ? 0.45 : 0.8 + rnd() * 0.25);
      const len = Math.min(1, G.len * (num('hsl0', 0.76) + rnd() * (1.04 - num('hsl0', 0.76)))), conv = (G.cx - x0) * num('hconv', 0.55), bend = (rnd() - 0.5) * 2.5, br = G.br * (0.94 + rnd() * 0.06);
      for (let y = 0; y < H; y++) {
        const t = (y + 0.5) / H; if (t > len) break; const tt = t / len;
        const cx = x0 + conv * tt * tt + bend * Math.sin(tt * 3.1), hw = Math.max(0.35, w0 * 0.5 * (1 - Math.pow(tt, 1.8)));
        for (let x = Math.max(0, Math.floor(cx - hw - 2)); x < Math.min(VW, Math.ceil(cx + hw + 2)); x++) {
          const d = Math.abs(x + 0.5 - cx), cov = Math.min(1, Math.max(0, hw - d + 0.5));
          if (cov > 0) put(v, x, y, br * (0.86 + 0.14 * Math.max(0, 1 - d / (hw + 0.5))), cov);
        }
      }
    }
    // roots: solid, so a card grows out of the scalp without a visible gap (not on the sparse hairline cards)
    if (!sparse) for (let y = 0; y < H * 0.14; y++) for (let x = 2; x < VW - 2; x++) { const o = (y * W + v * VW + x) * 4; if (lvl0[o + 3] < 1) { lvl0[o + 3] = 1; lvl0[o] = lvl0[o + 1] = lvl0[o + 2] = Math.max(lvl0[o], 0.75); } }
  }
  // empty texels take a mid strand tone (not black), so filtering and mip averaging never darken strand edges
  for (let i = 0; i < lvl0.length; i += 4) if (lvl0[i + 3] === 0) lvl0[i] = lvl0[i + 1] = lvl0[i + 2] = 0.85;
  const TEST = 0.5, frac = (a) => { let c = 0; for (let i = 3; i < a.length; i += 4) if (a[i] >= TEST) c++; return c / (a.length / 4); };
  const target = frac(lvl0); const mips = []; let cur = lvl0, cw = W, ch = H;
  const pack = (a, w, h) => { const u = new Uint8Array(w * h * 4); for (let i = 0; i < a.length; i++) u[i] = Math.round(Math.min(1, Math.max(0, a[i])) * 255); return { data: u, width: w, height: h }; };
  mips.push(pack(lvl0, W, H));
  while (cw > 1 || ch > 1) {
    const nw = Math.max(1, cw >> 1), nh = Math.max(1, ch >> 1), nx = new Float32Array(nw * nh * 4);
    // colour averaged by coverage (alpha-weighted), alpha plainly averaged
    for (let y = 0; y < nh; y++) for (let x = 0; x < nw; x++) {
      let sa = 0, n = 0; const sc = [0, 0, 0], sp = [0, 0, 0];
      for (let dy = 0; dy < 2; dy++) for (let dx = 0; dx < 2; dx++) {
        const o = ((Math.min(ch - 1, 2 * y + dy)) * cw + Math.min(cw - 1, 2 * x + dx)) * 4, a = cur[o + 3];
        for (let c = 0; c < 3; c++) { sc[c] += cur[o + c] * a; sp[c] += cur[o + c]; } sa += a; n++;
      }
      const o = (y * nw + x) * 4; for (let c = 0; c < 3; c++) nx[o + c] = sa > 1e-4 ? sc[c] / sa : sp[c] / n; nx[o + 3] = sa / n;
    }
    // rescale alpha so the share of texels passing the alpha test keeps level 0's coverage, rising a little per level:
    // far away the cards fill in to a soft solid mass instead of a salt-and-pepper of sub-pixel strands and gaps
    const lvT = Math.min(0.96, target * (1 + num('hmipc', 0.1) * mips.length));
    let lo = 0.5, hi = 16; for (let it = 0; it < 18; it++) { const m = (lo + hi) / 2; let c = 0; for (let i = 3; i < nx.length; i += 4) if (nx[i] * m >= TEST) c++; if (c / (nw * nh) < lvT) lo = m; else hi = m; }
    const scaled = nx.slice(); for (let i = 3; i < scaled.length; i += 4) scaled[i] = Math.min(1, nx[i] * hi);
    mips.push(pack(scaled, nw, nh)); cur = nx; cw = nw; ch = nh;
  }
  const tex = new TH.DataTexture(mips[0].data, W, H, TH.RGBAFormat, TH.UnsignedByteType);
  tex.mipmaps = mips; tex.generateMipmaps = false; tex.minFilter = TH.LinearMipmapLinearFilter; tex.magFilter = TH.LinearFilter;
  tex.colorSpace = TH.NoColorSpace; tex.flipY = false; tex.anisotropy = 4; tex.needsUpdate = true;
  return tex;
}

fix('hair cards', () => {
  if (params.get('hc') === '0') return;
  if (!TH) throw new Error('THREE missing');
  const head = headOf();
  const atlas = strandAtlas();
  groomText.then(t => {
    const bin = atob(t.trim()), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    const h = JSON.parse(new TextDecoder().decode(u8.subarray(0, 160)).trim()), n = h.n, RW = h.r;
    const rows = new DataView(u8.buffer, 160, n * RW * 12), cards = u8.subarray(160 + n * RW * 12);
    const nv = n * RW * 2, pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), col = new Float32Array(nv * 3); const LIN = new Float32Array(256).map((_, i) => { const c = i / 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); });
    const idx = new Uint32Array(n * (RW - 1) * 6);
    const P = new Float32Array(RW * 3), Nn = new Float32Array(RW * 3), C = new Uint8Array(RW * 3);
    const twA = num('htw', 1);
    for (let c = 0; c < n; c++) {
      for (let r = 0; r < RW; r++) {
        const o = (c * RW + r) * 12;
        for (let k = 0; k < 3; k++) { P[r * 3 + k] = h.lo[k] + rows.getUint16(o + 2 * k, true) * h.sc[k]; Nn[r * 3 + k] = rows.getInt8(o + 6 + k) / 127; C[r * 3 + k] = rows.getUint8(o + 9 + k); }
      }
      const wd = cards[c * 4] * 0.0001, tw = (cards[c * 4 + 1] << 24 >> 24) / 80 * twA, va = cards[c * 4 + 2];
      for (let r = 0; r < RW; r++) {
        const a = Math.max(0, r - 1), b = Math.min(RW - 1, r + 1);
        let tx = P[b * 3] - P[a * 3], ty = P[b * 3 + 1] - P[a * 3 + 1], tz = P[b * 3 + 2] - P[a * 3 + 2]; const tl = Math.hypot(tx, ty, tz) || 1; tx /= tl; ty /= tl; tz /= tl;
        const nx = Nn[r * 3], ny = Nn[r * 3 + 1], nz = Nn[r * 3 + 2];
        let sx = ny * tz - nz * ty, sy = nz * tx - nx * tz, sz = nx * ty - ny * tx; const sl = Math.hypot(sx, sy, sz) || 1; sx /= sl; sy /= sl; sz /= sl;
        const v = r / (RW - 1), ang = tw * (0.35 + 0.65 * v), ca = Math.cos(ang), sa = Math.sin(ang);
        // twist the card about its length: side' = side*cos + normal*sin (the normal stays the scalp's, for soft shading)
        const wx = sx * ca + nx * sa, wy = sy * ca + ny * sa, wz = sz * ca + nz * sa, hw = wd * 0.5 * (1 - num('htap', 0.75) * v);
        for (let sd = 0; sd < 2; sd++) {
          const i = (c * RW + r) * 2 + sd, sg = sd ? 1 : -1;
          pos[i * 3] = P[r * 3] + wx * hw * sg; pos[i * 3 + 1] = P[r * 3 + 1] + wy * hw * sg; pos[i * 3 + 2] = P[r * 3 + 2] + wz * hw * sg;
          nor[i * 3] = nx; nor[i * 3 + 1] = ny; nor[i * 3 + 2] = nz;
          uv[i * 2] = (va + 0.02 + 0.96 * sd) / 8; uv[i * 2 + 1] = v * 0.995;
          col[i * 3] = LIN[C[r * 3]]; col[i * 3 + 1] = LIN[C[r * 3 + 1]]; col[i * 3 + 2] = LIN[C[r * 3 + 2]];
        }
      }
      for (let r = 0; r < RW - 1; r++) { const a0 = (c * RW + r) * 2, o = (c * (RW - 1) + r) * 6; idx.set([a0, a0 + 2, a0 + 1, a0 + 1, a0 + 2, a0 + 3], o); }
    }
    const g = new TH.BufferGeometry();
    g.setAttribute('position', new TH.BufferAttribute(pos, 3)); g.setAttribute('normal', new TH.BufferAttribute(nor, 3));
    g.setAttribute('uv', new TH.BufferAttribute(uv, 2)); g.setAttribute('color', new TH.BufferAttribute(col, 3));
    g.setIndex(new TH.BufferAttribute(idx, 1)); g.computeBoundingSphere();
    const m = new TH.MeshPhysicalMaterial({ map: atlas, vertexColors: true, alphaTest: 0.5, side: TH.DoubleSide, roughness: num('hr', 0.8), metalness: 0,
      specularIntensity: num('hsi', 0.35), specularColor: new TH.Color(0.75, 0.55, 0.4), envMapIntensity: num('hei', 0.8) });
    if (params.get('hmask') === '1') { m.dispose(); }
    m.name = 'M_avatar_hair_cards';
    const bias = num('hlod', 0);
    // the cards carry the scalp's own normals on both faces (no flip on the back face), so the hair shades as one
    // soft mass instead of flickering card by card
    m.onBeforeCompile = sh => {
      sh.fragmentShader = sh.fragmentShader.replace('normal *= faceDirection;', '').replace('nonPerturbedNormal *= faceDirection;', '');
      // hair passes a lot of light through and between its fibres: a small ambient floor from its own colour keeps the
      // shadowed underside (nape, behind the ears) brown instead of crushing to black
      // the floor rises where the hair faces away from the light (underside, lower back) and at the silhouette (cards seen
      // edge-on), so neither turns into a near-black band or rim
      sh.uniforms.uHairAmb = { value: new TH.Vector3(num('hamb', 0.08), num('hambd', 0.16), num('hambg', 0.14)) };
      sh.uniforms.uHairSheen = { value: new TH.Vector3(num('hsh', 0.2), num('hshp', 6), num('hsht', 0.5)) };
      sh.uniforms.uHairTip = { value: new TH.Vector3(TIPL[0], TIPL[1], TIPL[2]) };
      sh.fragmentShader = 'uniform vec3 uHairAmb; uniform vec3 uHairTip; uniform vec3 uHairSheen;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
 { float ndv = dot( normal, normalize( vViewPosition ) ); ndv = ndv < 0.0 ? ${num('hbk', 1) ? '0.0' : '-ndv'} : ndv; /* r8: cards whose scalp normal faces away (far-side cards peeking past the outline) count as edge-on: no dark fragments */ float wny = ( vec4( normal, 0.0 ) * viewMatrix ).y;
   // cards seen edge-on at the outline show their dark roots: take them toward the tip tone there (no black rim)
   diffuseColor.rgb = mix( diffuseColor.rgb, max( diffuseColor.rgb, uHairTip * ${num('hgzl', 1.5).toFixed(2)} ), ${num('hgz', 1.0).toFixed(2)} * ( 1.0 - smoothstep( 0.08, 0.55, ndv ) ) );
   // r9: a soft, broad, low sheen band on the upper head (normal halfway between the view and world up), warm because it
   // takes the hair's own albedo, stronger toward the strand tips; no specular, no grey or white
   { vec3 hUpV = normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz ); vec3 hH = normalize( normalize( vViewPosition ) + hUpV );
     float hSb = pow( max( dot( normal, hH ), 0.0 ), uHairSheen.y ) * smoothstep( 0.0, 0.5, dot( normal, hUpV ) );
     totalEmissiveRadiance += diffuseColor.rgb * uHairSheen.x * hSb * ( 1.0 - uHairSheen.z + uHairSheen.z * vMapUv.y ); }
   totalEmissiveRadiance += diffuseColor.rgb * ( uHairAmb.x + uHairAmb.y * ( 1.0 - smoothstep( -0.6, 0.2, wny ) ) + uHairAmb.z * ( 1.0 - smoothstep( 0.15, 0.45, ndv ) ) ); }`);
      // r8: cards seen exactly edge-on are dropped (by their true face normal): at the outline they made dark stair-step
      // slivers against the background
      if (num('hgd', 0.2) > 0) sh.fragmentShader = sh.fragmentShader.replace('#include <alphatest_fragment>', `#include <alphatest_fragment>
 { vec3 hfN = normalize( cross( dFdx( vViewPosition ), dFdy( vViewPosition ) ) ); if ( abs( dot( hfN, normalize( vViewPosition ) ) ) < ${num('hgd', 0.2).toFixed(3)} ) discard; }`);
      if (bias) sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', TH.ShaderChunk.map_fragment.replace('texture2D( map, vMapUv )', `texture2D( map, vMapUv, ${bias.toFixed(2)} )`));
    };
    m.customProgramCacheKey = () => 'hairCards9' + bias + num('hbk', 1) + '|' + num('hgd', 0.2) + '|' + num('hgzl', 1.5) + '|' + num('hgz', 1);
    const mesh = new TH.Mesh(g, params.get('hmask') === '1' ? new TH.MeshBasicMaterial({ color: 0xff00ff, map: atlas, alphaTest: 0.5, side: TH.DoubleSide, toneMapped: false }) : m); mesh.name = 'avatar_hair_cards'; mesh.castShadow = false; mesh.receiveShadow = num('hrs', 0) === 1; mesh.renderOrder = 2;
    mesh.position.copy(head.position); mesh.quaternion.copy(head.quaternion); mesh.scale.copy(head.scale);
    head.parent.add(mesh);
    // with the cards in place the scalp only shows in the gaps: its painted strand detail (dark swirls) is toned down
    // and it takes a lighter tone, so the gaps between strands read as more hair rather than dark pores
    if (SCALP.U) { SCALP.U.uHairDet.value = num('hsdet2', 0.05); SCALP.U.uHairDetLow.value = num('hsdetl', 0.5); SCALP.U.uHairLow.value = num('hslow2', 0.7); SCALP.U.uHairRoot.value.multiplyScalar(1 / num('hsb', 1.5)); SCALP.U.uHairGap.value.set(num('hsgap', 2.2), num('hsgapl', 1.6)); }
    log('hair cards', n, idx.length / 3);
  }).catch(e => log('FAIL', 'hair cards', e && e.message));
});
