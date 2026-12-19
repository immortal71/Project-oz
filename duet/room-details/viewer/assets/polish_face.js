// v24 polish: face. Loaded after tweaks.js.
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { scene, params } = R;
const T = R.T;
const log = (...a) => console.warn('polish', ...a);
const findAll = (root, fn) => { const out = []; root.traverse(o => { if (fn(o)) out.push(o); }); return out; };
const mats = o => (Array.isArray(o.material) ? o.material : [o.material]).filter(Boolean);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };

// v24 face: small look-dev pass on the head skin. Nothing is re-sculpted and the base texture is untouched;
// a soft tone map (assets/polish_face/skin_tone.png, laid out on the head UVs) multiplies the skin colour:
// a little warmer on cheeks, nose tip and ears, a soft occlusion under the jaw and on the upper neck so the
// jaw line separates from the neck from the side, and a faint hollow under the cheekbones. Its alpha
// holds a skin roughness (slightly glossier nose ridge, drier stubble zone). A gentle red-weighted
// wrap on direct light gives the terminator the warm falloff of real skin instead of a grey edge.
fix('face skin', () => {
  if (params.get('face') === '0') return;
  const THREE = window.__v && window.__v.THREE; if (!THREE) throw new Error('THREE missing');
  const a = R.objs.avatar; if (!a) throw new Error('avatar missing');
  const head = findAll(a, o => o.isMesh && mats(o).some(m => m.name === 'M_avatar_head'))[0];
  if (!head) throw new Error('head missing');
  const m = mats(head).find(x => x.name === 'M_avatar_head');
  const num = (k, d) => { const v = params.get(k); return v === null ? d : Number(v); };
  const WRAP = num('fwrap', 0.16), TONE = num('ftone', 1.0);
  new THREE.TextureLoader().load(new URL('./polish_face/skin_tone.png', import.meta.url).href, tex => {
    tex.flipY = false; tex.colorSpace = ''; tex.needsUpdate = true;
    const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey;
    m.onBeforeCompile = (sh, rr) => {
      if (prev && prev !== THREE.Material.prototype.onBeforeCompile) prev.call(m, sh, rr);
      sh.uniforms.uSkinTone = { value: tex }; sh.uniforms.uSkinWrap = { value: WRAP }; sh.uniforms.uSkinAmt = { value: TONE }; sh.uniforms.uEyeLift = { value: num('feye', 1) };
      const lp = THREE.ShaderChunk.lights_physical_pars_fragment.replace(
        'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );',
        'vec3 skW = uSkinWrap * vec3( 1.0, 0.42, 0.28 ) * skinSSS;\n' +
        '\tvec3 skIrr = saturate( ( vec3( dot( geometryNormal, directLight.direction ) ) + skW ) / ( 1.0 + skW ) ) * directLight.color;\n' +
        '\treflectedLight.directDiffuse += skIrr * BRDF_Lambert( material.diffuseColor );');
      if (lp === THREE.ShaderChunk.lights_physical_pars_fragment) throw new Error('wrap hook not found');
      sh.fragmentShader = 'uniform sampler2D uSkinTone; uniform float uSkinWrap; uniform float uSkinAmt; uniform float uEyeLift; float skinSSS = 0.0; float eyeFlat = 0.0;\n' + sh.fragmentShader
        .replace('#include <lights_physical_pars_fragment>', lp)
        .replace('#include <map_fragment>', '#include <map_fragment>\n' +
          'vec4 skTone = texture2D( uSkinTone, vMapUv );\n' +
          'skinSSS = vMapUv.y < 0.64 ? 1.0 : 0.0;\n' +
          'diffuseColor.rgb *= pow( mix( vec3( 1.0 ), skTone.rgb * 0.5 + 0.75, uSkinAmt ), vec3( 2.2 ) );\n' +
          // rested eyes: lift and even out the dark, purplish skin under each eye (not the lids or lashes)
          'vec2 ueA = ( vMapUv - vec2( 0.4275, 0.304 ) ) / vec2( 0.048, 0.024 );\n' +
          'vec2 ueB = ( vMapUv - vec2( 0.5700, 0.304 ) ) / vec2( 0.048, 0.024 );\n' +
          'float ueW = ( 1.0 - smoothstep( 0.35, 1.0, length( ueA ) ) ) + ( 1.0 - smoothstep( 0.35, 1.0, length( ueB ) ) );\n' +
          'ueW *= smoothstep( 0.289, 0.296, vMapUv.y ) * uEyeLift;\n' +
          'float ueL = dot( diffuseColor.rgb, vec3( 0.3, 0.59, 0.11 ) );\n' +
          'diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * 1.22 + vec3( 0.006, 0.003, 0.0 ), ueW );\n' +
          'diffuseColor.rgb = mix( diffuseColor.rgb, vec3( ueL * 1.24, ueL * 0.98, ueL * 0.84 ) * 1.1, ueW * 0.35 );\n' +
          // clearer whites of the eyes: the eyeball texture's pink, veined white goes a calm off-white (iris untouched)
          'vec2 scU = ( vMapUv - vec2( 0.262, 0.933 ) ) / vec2( 0.049, 0.048 );\n' +
          'float scR = length( scU );\n' +
          'float scW = smoothstep( 0.36, 0.46, scR ) * ( 1.0 - smoothstep( 0.80, 0.95, scR ) ) * uEyeLift;\n' +
          'float scL = dot( diffuseColor.rgb, vec3( 0.3, 0.59, 0.11 ) );\n' +
          'diffuseColor.rgb = mix( diffuseColor.rgb, vec3( scL * 1.08, scL * 1.04, scL * 1.0 ) * 1.12, scW * 0.75 );\n' +
          'eyeFlat = ueW;')
        .replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;', 'mapN.xy *= normalScale * ( 1.0 - 0.7 * clamp( eyeFlat, 0.0, 1.0 ) );'))
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' +
          'roughnessFactor = mix( roughnessFactor, skTone.a * 0.5 + 0.35, uSkinAmt );');
    };
    m.customProgramCacheKey = () => (prevKey ? prevKey.call(m) : '') + '|faceSkin2';
    m.needsUpdate = true;
    log('ok', 'face skin tone loaded');
  }, undefined, () => log('FAIL', 'face skin tone texture'));
});
