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

// Grey hoodie on the chair: the lower hanging part (sleeves, hem and front panel below the chair top) drapes like
// soft fleece. Its vertices were relaxed offline with a height-weighted Taubin smooth (nothing above ~0.86 m moves,
// full effect below ~0.79 m), kept on their own side of the backrest, normals rebuilt and blended back into the
// untouched upper part (polish_hoodie/drape_lower.bin.txt, base64: local position, normal, weight per vertex). In the same
// weighted zone the fabric shading is softened: weaker knit normal, a low soft sheen instead of the bright grazing
// edge, a little less self-lift so the folds get real soft shadow. ?hd2=0 turns it off.
// Round 6: the lower part now carries the same fleece knit as the top (full knit normal at the same scale, matte
// roughness >= 0.9, sheen as on the top but a little softer), so the two halves read as one garment. The printed
// seam lines in the hoodie's normal map tilt the normal almost flat, which sparkled as dotted white lines: their
// tilt is capped (strongly on the lower part, only the extreme texels on the top). The inside of the drape, where it
// shows (back faces), gets a soft lift and a flatter normal so it reads as shaded fabric, not hard dark polygons.
if (params.get('hd2') !== '0') {
  const TH = window.__v && window.__v.THREE;
  const num = (k, d) => { const v = params.get(k); return v === null ? d : Number(v); };
  const h = R.objs.w2_hoodie;
  const mesh = h && findAll(h, o => o.isMesh)[0];
  if (!TH || !mesh) log('FAIL', 'hoodie drape', 'missing');
  else {
    try {
      const b64 = (await (await fetch(new URL('./polish_hoodie/drape_lower.bin.txt', import.meta.url))).text()).trim(); const bs = atob(b64), u8 = new Uint8Array(bs.length); for (let i = 0; i < bs.length; i++) u8[i] = bs.charCodeAt(i); const buf = u8.buffer;
      fix('hoodie drape', () => {
        const f = new Float32Array(buf), g = mesh.geometry, pa = g.attributes.position, na = g.attributes.normal;
        if (f.length !== pa.count * 7) throw new Error('vertex count changed ' + pa.count);
        const wArr = new Float32Array(pa.count);
        for (let i = 0; i < pa.count; i++) {
          const o = i * 7; pa.setXYZ(i, f[o], f[o + 1], f[o + 2]); if (na) na.setXYZ(i, f[o + 3], f[o + 4], f[o + 5]); wArr[i] = f[o + 6];
        }
        pa.needsUpdate = true; if (na) na.needsUpdate = true;
        g.setAttribute('lowW', new TH.BufferAttribute(wArr, 1));
        g.computeBoundingBox(); g.computeBoundingSphere();
        const m = mesh.material;
        const U = { hdSh: { value: num('hds', 0.8) }, hdShR: { value: num('hdsr', 0.7) }, hdNs: { value: num('hdn', 1.0) }, hdEm: { value: num('hde', 0.85) },
          hdRough: { value: num('hdr', 0.92) }, hdCapT: { value: num('hdct', 0.5) }, hdCapL: { value: num('hdcl', 0.25) },
          hdBf: { value: num('hdbf', 1.0) }, hdBfE: { value: num('hdbfe', 1.5) }, hdDbg: { value: 0 }, hdFace: { value: num('hdf', 1.0) }, hdBfS: { value: num('hdbs', 1.0) }, hdBfD: { value: num('hdbd', 0.55) } };
        window.__hoodPolish = { U, set(o) { for (const k in o) if (U[k]) U[k].value = o[k]; } };
        const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey;
        m.onBeforeCompile = function (sh, r) {
          if (prev && prev !== TH.Material.prototype.onBeforeCompile) prev.call(this, sh, r);
          sh.vertexShader = 'attribute float lowW;\nvarying float vLowW;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vLowW = lowW;');
          Object.assign(sh.uniforms, U);
          sh.fragmentShader = 'varying float vLowW;\nuniform float hdSh, hdShR, hdNs, hdEm, hdRough, hdCapT, hdCapL, hdBf, hdBfE, hdDbg, hdFace, hdBfS, hdBfD;\nfloat hdBfK = 1.0, hdBfO = 0.0;\n' + sh.fragmentShader
            .replace('#include <normal_fragment_maps>', TH.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;',
              'mapN.xy *= normalScale * mix( 1.0, hdNs, vLowW );\n' +
              '\t{ float hdL = length( mapN.xy ); mapN.xy *= min( 1.0, mix( hdCapT, hdCapL, vLowW ) / max( hdL, 1e-4 ) ); }\n' +
              '\tif ( ! gl_FrontFacing ) mapN.xy *= 1.0 - 0.6 * hdBf * vLowW;'))
            .replace('#include <map_fragment>', '#include <map_fragment>\n if ( ! gl_FrontFacing ) { hdBfO = smoothstep( 0.12, 0.4, abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ) ); hdBfK = mix( hdBfD, 1.0, hdBfO ); }\n diffuseColor.rgb *= hdBfK;')
            .replace('#include <lights_fragment_begin>', '{ vec3 hdV = normalize( vViewPosition ); float hdDn = dot( normal, hdV );\n' +
              ' normal = normalize( normal + max( 0.0, 0.25 - hdDn ) * hdV * hdFace * vLowW * ( gl_FrontFacing ? 1.0 : 0.0 ) ); }\n#include <lights_fragment_begin>')
            .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = mix( roughnessFactor, max( roughnessFactor, hdRough ), vLowW );')
            .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_SHEEN\n material.sheenColor *= mix( 1.0, hdSh, vLowW ) * ( gl_FrontFacing ? 1.0 : 1.0 - hdBfS );\n material.sheenRoughness = mix( material.sheenRoughness, hdShR, vLowW );\n#endif')
            .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance *= mix( 1.0, hdEm * mix( 1.0, hdBfE, hdBf * hdBfO ), vLowW ) * hdBfK;\n if ( hdDbg > 0.5 && ! gl_FrontFacing ) totalEmissiveRadiance = vec3( 1.0, 0.0, 1.0 );\n if ( hdDbg > 1.5 && gl_FrontFacing ) totalEmissiveRadiance = vec3( 0.0, 0.6, 0.0 );');
          if (!/hdCapT/.test(sh.fragmentShader) || !/max\( roughnessFactor, hdRough/.test(sh.fragmentShader) || !/hdBfE/.test(sh.fragmentShader)) log('FAIL', 'hoodie drape shader hooks');
        };
        m.customProgramCacheKey = function () { return (prevKey ? prevKey.call(this) : '') + '_hd6'; };
        m.needsUpdate = true;
      });
    } catch (e) { log('FAIL', 'hoodie drape', e && e.message); }
  }
}
