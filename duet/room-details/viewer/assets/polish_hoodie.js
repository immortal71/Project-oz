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
          hdBf: { value: num('hdbf', 1.0) }, hdBfE: { value: num('hdbfe', 1.5) }, hdDbg: { value: 0 }, hdFace: { value: num('hdf', 1.0) }, hdBfS: { value: num('hdbs', 1.0) }, hdBfD: { value: num('hdbd', 0.55) }, hdCull: { value: num('hdcu', 0.14) } };
        window.__hoodPolish = { U, set(o) { for (const k in o) if (U[k]) U[k].value = o[k]; } };
        const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey;
        m.onBeforeCompile = function (sh, r) {
          if (prev && prev !== TH.Material.prototype.onBeforeCompile) prev.call(this, sh, r);
          sh.vertexShader = 'attribute float lowW;\nvarying float vLowW;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vLowW = lowW;');
          Object.assign(sh.uniforms, U);
          sh.fragmentShader = 'varying float vLowW;\nuniform float hdSh, hdShR, hdNs, hdEm, hdRough, hdCapT, hdCapL, hdBf, hdBfE, hdDbg, hdFace, hdBfS, hdBfD, hdCull;\nfloat hdBfK = 1.0, hdBfO = 0.0;\n' + sh.fragmentShader
            .replace('#include <normal_fragment_maps>', TH.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;',
              'mapN.xy *= normalScale * mix( 1.0, hdNs, vLowW );\n' +
              '\t{ float hdL = length( mapN.xy ); mapN.xy *= min( 1.0, mix( hdCapT, hdCapL, vLowW ) / max( hdL, 1e-4 ) ); }\n' +
              '\tif ( ! gl_FrontFacing ) mapN.xy *= 1.0 - 0.6 * hdBf * vLowW;'))
            .replace('#include <map_fragment>', '#include <map_fragment>\n if ( ! gl_FrontFacing && vLowW > 0.05 && abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ) < hdCull ) discard;\n if ( ! gl_FrontFacing ) { hdBfO = smoothstep( 0.12, 0.4, abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ) ); hdBfK = mix( hdBfD, 1.0, hdBfO ); }\n diffuseColor.rgb *= hdBfK;')
            .replace('#include <lights_fragment_begin>', '{ vec3 hdV = normalize( vViewPosition ); float hdDn = dot( normal, hdV );\n' +
              ' normal = normalize( normal + max( 0.0, 0.25 - hdDn ) * hdV * hdFace * vLowW * ( gl_FrontFacing ? 1.0 : 0.0 ) ); }\n#include <lights_fragment_begin>')
            .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = mix( roughnessFactor, max( roughnessFactor, hdRough ), vLowW );')
            .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_SHEEN\n material.sheenColor *= mix( 1.0, hdSh, vLowW ) * ( gl_FrontFacing ? 1.0 : 1.0 - hdBfS );\n material.sheenRoughness = mix( material.sheenRoughness, hdShR, vLowW );\n#endif')
            .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance *= mix( 1.0, hdEm * mix( 1.0, hdBfE, hdBf * hdBfO ), vLowW ) * hdBfK;\n if ( hdDbg > 0.5 && ! gl_FrontFacing ) totalEmissiveRadiance = vec3( 1.0, 0.0, 1.0 );\n if ( hdDbg > 1.5 && gl_FrontFacing ) totalEmissiveRadiance = vec3( 0.0, 0.6, 0.0 );');
          if (!/hdCapT/.test(sh.fragmentShader) || !/max\( roughnessFactor, hdRough/.test(sh.fragmentShader) || !/hdBfE/.test(sh.fragmentShader)) log('FAIL', 'hoodie drape shader hooks');
        };
        m.customProgramCacheKey = function () { return (prevKey ? prevKey.call(this) : '') + '_hd7'; };
        m.needsUpdate = true;
      });
      // Round 7: between the right sleeve and the body panel the dark chair backrest showed through a gap as a hard
      // dark wedge (default view). The hoodie's own inner back layer would lie on the backrest there, so a small piece
      // of the same fleece is laid on the backrest under the gap: the backrest's own triangles near the gap, lifted 8 mm
      // off it, parented to the hoodie. It only shows through the gap. ?hdp=0 turns it off.
      // Round 8: it read as a flat, faceted grey polygon with a hard pale edge. Now the triangles are subdivided and
      // get smooth normals and a neutral grey a little below the shaded fabric beside it; toward its border the colour falls off into deep shadow (vertex colour, opaque: the backrest behind
      // is patterned, so a see-through fade would show it), so it reads as an inner fold going into shadow, not an edge.
      const buildPatch = (o = {}) => {
        const P = (k, d) => (o[k] !== undefined ? o[k] : num(k, d));
        const old = window.__hoodPolish.patch; if (old) { old.parent && old.parent.remove(old); old.geometry.dispose(); old.material.dispose(); window.__hoodPolish.patch = null; }
        if (!P('hdp', 1)) return 0;
        let chair = null; R.scene.traverse(q => { if (!chair && q.isMesh && q.name === 'obj_task_chair_1') chair = q; });
        if (!chair) throw new Error('chair backrest missing');
        R.scene.updateMatrixWorld(true);
        const C = new TH.Vector3(P('hdpx', -0.795), P('hdpy', 0.635), P('hdpz', -0.531)), rad = P('hdpr', 0.075);
        const flip = P('hdpflip', 1), fIn = P('hdpfi', 0.45), lvl = P('hdpsub', 3), core = P('hdpcore', 0.72), edgeT = P('hdpedge', 0.9), dark = P('hdpdark', 0.45);
        const cam = new TH.Vector3(0.75, 1.62, 0.75);   // the default view looks at the backrest's rear face
        const cg = chair.geometry, cp = cg.attributes.position, ci = cg.index, cw = chair.matrixWorld;
        const nt = ci ? ci.count / 3 : cp.count / 3, A = new TH.Vector3(), B = new TH.Vector3(), Cc = new TH.Vector3(), n = new TH.Vector3(), c = new TH.Vector3();
        const tris = [];
        for (let t = 0; t < nt; t++) {
          const ia = ci ? ci.getX(3 * t) : 3 * t, ib = ci ? ci.getX(3 * t + 1) : 3 * t + 1, ic = ci ? ci.getX(3 * t + 2) : 3 * t + 2;
          A.fromBufferAttribute(cp, ia).applyMatrix4(cw); B.fromBufferAttribute(cp, ib).applyMatrix4(cw); Cc.fromBufferAttribute(cp, ic).applyMatrix4(cw);
          c.copy(A).add(B).add(Cc).multiplyScalar(1 / 3); if (c.distanceTo(C) > rad) continue;
          n.subVectors(B, A).cross(new TH.Vector3().subVectors(Cc, A)).normalize();
          const toCam = new TH.Vector3().subVectors(cam, c).normalize(); if (n.dot(toCam) < 0) { if (!flip) continue; n.negate(); }
          if (n.dot(toCam) < 0.15) continue;
          tris.push([A.clone(), B.clone(), Cc.clone(), n.clone()]);
        }
        if (!tris.length) throw new Error('no backrest triangles near the gap');
        // average plane of the patch: smooth normals and a planar knit UV
        const nAvg = new TH.Vector3(); for (const T of tris) nAvg.add(T[3]); nAvg.normalize();
        const ax1 = new TH.Vector3(0, 1, 0).addScaledVector(nAvg, -nAvg.y).normalize(), ax2 = new TH.Vector3().crossVectors(nAvg, ax1);
        const pos = [], col = [], nor = [], uv = [], base = new TH.Color(P('hdpc', 0x58585a)), uvS = P('hdpuv', 0.035);
        const emit = (Q, N) => {
          const d = Q.distanceTo(C) / rad;
          const fade = THREE_smooth(fIn, 1.0, d);                             // 0 inside, 1 at the border
          const k = (core + (edgeT - core) * THREE_smooth(0.0, 0.85, d)) * (1.0 - (1.0 - dark) * fade);   // fold tone, falling into shadow at the border
          const q = Q.clone().addScaledVector(N, 0.008).applyMatrix4(toL);
          const nl = N.clone().transformDirection(toL);
          pos.push(q.x, q.y, q.z); nor.push(nl.x, nl.y, nl.z); col.push(base.r * k, base.g * k, base.b * k);
          uv.push(Q.dot(ax1) / uvS, Q.dot(ax2) / uvS);
        };
        const sub = (a, b, cc, N, l) => {
          // wind every triangle toward the camera so the double-sided material never flips its normal (half the
          // backrest's triangles are wound the other way; flipped, they shaded black as speckle)
          if (l <= 0) { const wn = new TH.Vector3().subVectors(b, a).cross(new TH.Vector3().subVectors(cc, a)); for (const Q of (wn.dot(N) < 0 ? [a, cc, b] : [a, b, cc])) emit(Q, N); return; }
          const ab = a.clone().add(b).multiplyScalar(0.5), bc = b.clone().add(cc).multiplyScalar(0.5), ca = cc.clone().add(a).multiplyScalar(0.5);
          sub(a, ab, ca, N, l - 1); sub(ab, b, bc, N, l - 1); sub(ca, bc, cc, N, l - 1); sub(ab, bc, ca, N, l - 1);
        };
        const toL = new TH.Matrix4().copy(h.matrixWorld).invert();
        const nSm = P('hdpsm', 0.85);   // how far each facet normal leans to the patch's average normal (no facets)
        for (const T of tris) { const N = T[3].clone().lerp(nAvg, nSm).normalize(); sub(T[0], T[1], T[2], N, lvl); }
        const g = new TH.BufferGeometry();
        g.setAttribute('position', new TH.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new TH.Float32BufferAttribute(nor, 3));
        g.setAttribute('color', new TH.Float32BufferAttribute(col, 3)); g.setAttribute('uv', new TH.Float32BufferAttribute(uv, 2));
        const ns = P('hdpn', 0);   // the knit detail texture is not a full tangent-space normal map (its blue channel is not 'up'); used as one it shades black blotches, so it is off
        const pm = new TH.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0, side: TH.DoubleSide, envMapIntensity: P('hdpenv', 0.6) });
        if (ns > 0) {
          const kn = new TH.TextureLoader().load(new URL('./polish_hoodie/hoodie_detail.png', import.meta.url).href);
          kn.wrapS = kn.wrapT = TH.RepeatWrapping; kn.colorSpace = TH.NoColorSpace; kn.anisotropy = 8;
          pm.normalMap = kn; pm.normalScale.set(ns, ns);
        }
        const patch = new TH.Mesh(g, pm); patch.name = 'hoodie_gap_fill'; patch.castShadow = false; patch.receiveShadow = !!P('hdprs', 1);
        h.add(patch); window.__hoodPolish.patch = patch;
        return tris.length;
      };
      const THREE_smooth = (e0, e1, x) => { const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
      window.__hoodPolish.buildPatch = buildPatch;
      fix('hoodie gap fill', () => { const nT = buildPatch(); if (nT) log('hoodie gap fill tris', nT); });
    } catch (e) { log('FAIL', 'hoodie drape', e && e.message); }
  }
}
