// r7 polish: face. Loaded after tweaks.js.
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { scene, params } = R;
const log = (...a) => console.warn('polish', ...a);
const findAll = (root, fn) => { const out = []; root.traverse(o => { if (fn(o)) out.push(o); }); return out; };
const mats = o => (Array.isArray(o.material) ? o.material : [o.material]).filter(Boolean);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };

// r7 face: a plain, physically based skin pass on the head material M_avatar_head (merged round: the head now carries
// the transplanted Business_Male_01 face; its colour, normal and roughness maps are made for that face).
// The look comes mostly from the assets: the head colour map is retouched offline (even tone, softer stubble, lighter
// under-eyes and nasolabial folds, warmer skin, calmer eye whites), the normal map is the full 2048 source, and a
// roughness map made from the source specular map (oily T-zone and lips, drier cheeks) loads here
// (polish_face/head_rough.jpg). The shader only adds what a texture cannot:
//  - skin diffuse: a soft red-weighted wrap (light bleeding past the terminator, as subsurface scattering does) on a
//    slightly blurred normal (diffuse light scatters under the surface, so pores read in the highlight, not the shade)
//  - skin specular: dielectric F0 of skin (0.028, not 0.04), a second sharper lobe at low weight (the oily film),
//    specular occlusion in creases and less sheen at grazing angles (no waxy rim)
//  - eyes: a wet cornea with a soft catchlight, a rougher sclera, the upper lid's contact shadow and a limbal ring
// Chained onBeforeCompile: every hook keeps the '#include <...>' line it anchors on, so polish_hair.js (scalp
// recolour on the same material) works in either load order. A missing anchor is reported, never silently dropped.
fix('face skin', () => {
  if (params.get('face') === '0') return;
  const THREE = window.__v && window.__v.THREE; if (!THREE) throw new Error('THREE missing');
  const a = R.objs.avatar; if (!a) throw new Error('avatar missing');
  const head = findAll(a, o => o.isMesh && mats(o).some(m => m.name === 'M_avatar_head'))[0];
  if (!head) throw new Error('head missing');
  const m = mats(head).find(x => x.name === 'M_avatar_head');
  const num = (k, d) => { const v = params.get(k); return v === null ? d : Number(v); };
  const dir = new URL('./polish_face/', import.meta.url).href;
  const U = {
    uRough: { value: null }, uRoughOn: { value: 0 },
    uWrap: { value: num('fwrap', 0.7) },        // red-weighted diffuse wrap (subsurface look)
    uDN: { value: num('fdn', 0.25) },         // diffuse normal: share of the vertex normal (blurred skin normal)
    uF0: { value: num('ff0', 0.028) },        // skin specular F0
    uLobe2: { value: num('flobe', 0.18) },    // weight of the second, sharper specular lobe
    uGraze: { value: num('fgraze', 1) },      // less specular sheen at grazing angles
    uSpecOcc: { value: num('focc', 1) },      // specular occlusion in creases (from the albedo)
    uRoughK: { value: num('frough', 1) },     // 0 = material roughness only, 1 = roughness map
    uLid: { value: num('flid', 1) },          // upper-lid contact shadow and limbal ring on the eyeball
    uEyeSpec: { value: num('feyesp', 1.0) },  // eyeball specular
    uCull: { value: num('fcull', 1) },        // drop grazing back faces of the skin (silhouette seam on the double-sided head)
    uDbg: { value: num('fdbg', 0) },
  };
  const rt = new THREE.TextureLoader().load(dir + 'head_rough.jpg', () => { U.uRoughOn.value = 1; log('ok', 'face roughness loaded'); },
    undefined, () => log('FAIL', 'face roughness texture'));
  rt.flipY = false; rt.colorSpace = THREE.NoColorSpace; U.uRough.value = rt;
  window.__facePolish = { U, set(o) { for (const k in o) if (U[k]) U[k].value = o[k]; } };

  const HEAD = /* glsl */`
uniform sampler2D uRough; uniform float uRoughOn; uniform float uWrap; uniform float uDN; uniform float uF0; uniform float uLobe2;
uniform float uGraze; uniform float uSpecOcc; uniform float uRoughK; uniform float uLid; uniform float uEyeSpec; uniform float uCull; uniform float uDbg;
float fSkin = 0.0; float fEye = 0.0; float fCornea = 0.0; float fScl = 0.0; float fOcc = 1.0; float fTZ = 0.0; vec3 fDN = vec3( 0.0, 0.0, 1.0 );
float fcEll( vec2 uv, vec2 c, vec2 r, float s ) { return 1.0 - smoothstep( s, 1.0, length( ( uv - c ) / r ) ); }
float fcLum( vec3 c ) { return dot( c, vec3( 0.3, 0.59, 0.11 ) ); }
`;
  const MAP = /* glsl */`
{
  vec2 uv = vMapUv;
  float isFace = uv.y < 0.64 ? 1.0 : 0.0;                              // head skin island (eyes and mouth sit below)
  fSkin = isFace * smoothstep( 0.05, 0.12, fcLum( diffuseColor.rgb ) );
  if ( uCull > 0.5 && ! gl_FrontFacing && fSkin > 0.5 && abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ) < 0.45 ) discard;
  // specular occlusion: creases and pores are darker in the albedo than their surroundings
  float lA = fcLum( diffuseColor.rgb ), lB = fcLum( textureLod( map, uv, 4.0 ).rgb );
  fOcc = mix( 1.0, clamp( pow( lA / max( lB, 0.01 ), 1.5 ), 0.35, 1.0 ), fSkin * uSpecOcc );
  // eyeball: island centred on (0.264, 0.932); iris/cornea radius ~0.36 of the ellipse
  vec2 ec = vec2( 0.264, 0.932 );
  float eR = length( ( uv - ec ) / vec2( 0.049, 0.048 ) );
  fEye = ( 1.0 - isFace ) * ( 1.0 - smoothstep( 0.95, 1.1, eR ) );
  fCornea = fEye * ( 1.0 - smoothstep( 0.33, 0.40, eR ) );
  fScl = fEye - fCornea;
  // limbal ring and the upper lid's contact shadow (the lid sits on the upper sclera; toward smaller v on these UVs)
  float limb = smoothstep( 0.27, 0.34, eR ) * ( 1.0 - smoothstep( 0.36, 0.44, eR ) );
  diffuseColor.rgb *= 1.0 - 0.35 * limb * fEye * uLid;
  float lidUp = smoothstep( 0.0, 0.03, ec.y - uv.y );
  diffuseColor.rgb *= 1.0 - 0.36 * lidUp * fEye * uLid * vec3( 1.0, 1.04, 1.08 );
  fTZ = fSkin * clamp( fcEll( uv, vec2( 0.5, 0.215 ), vec2( 0.11, 0.07 ), 0.2 ) + fcEll( uv, vec2( 0.5, 0.31 ), vec2( 0.025, 0.06 ), 0.2 ), 0.0, 1.0 );
  if ( uDbg > 0.5 ) diffuseColor.rgb = mix( diffuseColor.rgb, vec3( fSkin, fCornea + fTZ, fScl ), 0.7 );
}
`;
  const ROUGH = /* glsl */`
{
  float rMap = texture2D( uRough, vMapUv ).g;
  float r = mix( roughnessFactor, rMap, uRoughOn * uRoughK * fSkin );
  r = mix( r, 0.06, fCornea );                                         // wet cornea: one crisp, small catchlight
  r = mix( r, 0.28, fScl );                                            // sclera: moist, not glassy
  roughnessFactor = clamp( r, 0.04, 1.0 );
}
`;
  const NORM = /* glsl */`
#if defined( USE_NORMALMAP_TANGENTSPACE )
  normal = normalize( mix( normal, nonPerturbedNormal, fEye ) );       // eyeball: smooth
#endif
  fDN = normalize( mix( normal, nonPerturbedNormal, uDN * fSkin ) );
`;
  const SPEC = /* glsl */`
  material.specularColor = mix( material.specularColor, vec3( uF0 ), fSkin );
`;
  const warned = new Set();
  const warn = k => { if (!warned.has(k)) { warned.add(k); log('FAIL', 'face hook ' + k); } };
  function hook(fs, key, anchors, code) {
    for (const an of anchors) {
      const i = fs.indexOf(an);
      if (i >= 0) return fs.slice(0, i + an.length) + '\n' + code + '\n' + fs.slice(i + an.length);
    }
    warn(key); return fs;
  }
  // direct light: red-weighted wrap on the blurred skin normal for diffuse; two GGX lobes for the specular
  const lightRep = s => s
    .replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );',
      '\tvec3 fW = uWrap * vec3( 0.26, 0.11, 0.07 ) * fSkin;\n' +
      '\tvec3 fIrr = saturate( ( vec3( dot( fDN, directLight.direction ) ) + fW ) / ( 1.0 + fW ) ) * directLight.color;\n' +
      '\tfIrr = mix( irradiance, fIrr, fSkin );\n' +
      '\treflectedLight.directDiffuse += fIrr * BRDF_Lambert( material.diffuseColor );')
    .replace('reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );',
      'reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material ) * ( 1.0 - uLobe2 * fSkin );\n' +
      '\tif ( fSkin > 0.001 ) { PhysicalMaterial fM2 = material; fM2.roughness = clamp( material.roughness * 0.55, 0.14, 1.0 );\n' +
      '\t  reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, fM2 ) * uLobe2 * fSkin * ( 0.5 + 0.5 * fTZ ); }');

  const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey;
  m.onBeforeCompile = function (sh, rr) {
    if (prev && prev !== THREE.Material.prototype.onBeforeCompile) prev.call(this, sh, rr);
    Object.assign(sh.uniforms, U);
    let fs = sh.fragmentShader;
    if (fs.indexOf('#include <lights_physical_pars_fragment>') >= 0) {
      const lp = lightRep(THREE.ShaderChunk.lights_physical_pars_fragment);
      if (lp.indexOf('fIrr') < 0 || lp.indexOf('fM2') < 0) warn('light terms');
      fs = fs.replace('#include <lights_physical_pars_fragment>', lp);
    } else {
      const f2 = lightRep(fs); if (f2.indexOf('fIrr') < 0) warn('light terms (inlined)'); fs = f2;
    }
    fs = HEAD + fs;
    fs = hook(fs, 'map', ['#include <map_fragment>', '#include <color_fragment>'], MAP);
    fs = hook(fs, 'normal', ['#include <normal_fragment_maps>'], NORM);
    fs = hook(fs, 'roughness', ['#include <roughnessmap_fragment>', '#include <metalnessmap_fragment>'], ROUGH);
    fs = hook(fs, 'specular', ['#include <lights_physical_fragment>'], SPEC);
    fs = hook(fs, 'occlusion', ['#include <aomap_fragment>', '#include <lights_fragment_end>'],
      '{ float fNV = saturate( dot( geometryNormal, geometryViewDir ) );\n' +
      '  float fG = mix( 1.0, mix( 0.45, 1.0, smoothstep( 0.0, 0.45, fNV ) ), uGraze * fSkin );\n' +
      '  float fE = mix( 1.0, uEyeSpec, fEye );\n' +
      '  reflectedLight.indirectSpecular *= fOcc * fG * fE * ( 1.0 - 0.3 * fScl );\n' +
      '  reflectedLight.directSpecular *= mix( 1.0, fOcc, 0.6 ) * mix( 1.0, fG, 0.6 ) * fE; }');
    sh.fragmentShader = fs;
  };
  m.customProgramCacheKey = function () { return (prevKey ? prevKey.call(this) : '') + '|faceR7'; };
  m.needsUpdate = true;
});
