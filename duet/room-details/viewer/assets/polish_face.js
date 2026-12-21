// v24 polish: face. Loaded after tweaks.js.
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { scene, params } = R;
const T = R.T;
const log = (...a) => console.warn('polish', ...a);
const findAll = (root, fn) => { const out = []; root.traverse(o => { if (fn(o)) out.push(o); }); return out; };
const mats = o => (Array.isArray(o.material) ? o.material : [o.material]).filter(Boolean);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };

// v24 face: look-dev pass on the head skin. Nothing is re-sculpted and the base texture is untouched.
// - A soft tone map (polish_face/skin_tone.png, on the head UVs) multiplies the skin colour; its alpha holds a skin
//   roughness. A tiling pore normal map (polish_face/skin_pores.png) adds micro relief. Both are optional: the
//   shader goes in at once and each texture only takes part once it has loaded (uniform flags).
// - The rest is analytic on the head UVs (no texture needed):
//   * broad colour zones as on a real face: a slightly yellower forehead, rosier cheeks and nose bridge, a cooler,
//     grey-blue beard zone on the upper lip, chin and jaw. These survive at distance where fine detail averages out.
//   * nose tip: takes the cheeks' average colour (hue transfer from the base texture's own mips) and sits a little
//     below them in value; soft occlusion under the tip, in the nostril groove and the alar crease.
//   * eyes: an upper-lid contact shadow on the eyeball, a darker limbal ring, calmer off-white whites that never
//     flash at distance, a less mirror-like wet layer.
//   * lips: a little more colour, darker corners and lip line, a soft low highlight on the lower lip.
//   * mottling, rested under-eyes, warm ears, two-lobe skin specular (oily T-zone, matte cheeks), specular
//     occlusion in creases and a red-weighted wrap on direct light.
// - Chained onBeforeCompile: every hook keeps the '#include <...>' line it anchors on, so another module patching
//   the same material (the hair scalp recolour) works in either load order. A missing anchor is reported, never
//   silently dropped.
fix('face skin', () => {
  if (params.get('face') === '0') return;
  const THREE = window.__v && window.__v.THREE; if (!THREE) throw new Error('THREE missing');
  const a = R.objs.avatar; if (!a) throw new Error('avatar missing');
  const head = findAll(a, o => o.isMesh && mats(o).some(m => m.name === 'M_avatar_head'))[0];
  if (!head) throw new Error('head missing');
  const m = mats(head).find(x => x.name === 'M_avatar_head');
  const num = (k, d) => { const v = params.get(k); return v === null ? d : Number(v); };
  const dir = new URL('./polish_face/', import.meta.url).href, ld = new THREE.TextureLoader();
  const U = {
    uSkinTone: { value: null }, uToneOn: { value: 0 }, uPores: { value: null }, uPoreOn: { value: 0 },
    uSkinWrap: { value: num('fwrap', 0.15) }, uSkinAmt: { value: num('ftone', 1.25) }, uEyeLift: { value: num('feye', 1) },
    uPoreAmt: { value: num('fpore', 0.9) },
    uNose: { value: num('fnose', 1) },      // nose tip: cheek hue, occlusion under it
    uNoseV: { value: num('fnosev', 0.72) }, // nose tip albedo value relative to its own (after the hue transfer)
    uNoseLit: { value: num('fnosel', 0.5) }, // less direct light where the tip faces the light square on (no lit bulb)
    uZones: { value: num('fzone', 1) },     // broad colour zones
    uMottle: { value: num('fmot', 1.25) },
    uLobe2: { value: num('flobe', 1.2) },
    uMatte: { value: num('fmatte', 1) },
    uSpecOcc: { value: num('focc', 1) },
    uEyeWet: { value: num('fwet', 1) },
    uScl: { value: num('fscl', 0.80) },     // eye white brightness
    uLidSh: { value: num('flid', 1) },      // upper-lid contact shadow + limbal ring
    uLip: { value: num('flip', 1) },
    uEar: { value: num('fear', 1) },
    uDbg: { value: num('fdbg', 0) },
    uLidDir: { value: num('flidd', -1) },  // which way the upper lid lies on the eyeball UVs
    uNoseIbl: { value: num('fnoseibl', 0.22) }, // nose tip: less environment light (diffuse) ...
    uNoseSpec: { value: num('fnosesp', 0.55) }, // ... and much less specular, so the tip sits at the cheek's value
    uNoseSat: { value: num('fnosesat', 1) },   // nose tip: a touch less red than the cheek-hue transfer gives
    uFlush: { value: num('fflush', 1) },       // cheekbone flush: broad and low (1 = new soft shape)
    uRim: { value: num('frim', 1) },           // cap specular and red wrap at grazing angles (no light rim on edges)
    uSclG: { value: num('fsclg', 1) },         // sclera gradient: darker toward the corners and the upper lid
    uWetL: { value: num('fwetl', 1) },         // soft wet line along the lower lid
    uWetV: { value: num('fwetv', 0.019) },     // where the lower lid meets the eyeball below the iris (uv offset below the centre)
    uSclR: { value: num('fsclr', 1) },         // sclera: a little rougher and less mirror-like than the cornea (less glassy)
    uNoseFace: { value: num('fnosef', 0.65) },    // nose tip: soft highlight compression on its brightest light only (the lit
    uNoseFaceLo: { value: num('fnosefl', 0.05) }, uNoseFaceHi: { value: num('fnosefh', 0.25) }, // tip, never its shadow side)
    uGrazeI: { value: num('fgri', 0.25) }, uGrazeD: { value: num('fgrd', 0.35) }, // specular left at grazing angles
    uFacet: { value: num('ffacet', 0) },       // grazing test also on the true facet normal (silhouette edges)
    uEyeSpec: { value: num('feyesp', 0.75) },     // eyeball specular
    uBackCull: { value: num('fcull', 1) },     // drop grazing back faces of the skin (they z-fight on silhouette edges as a dotted light line)
    uCullT: { value: num('fcullt', 0.45) },    // grazing limit for that test
    uSocket: { value: num('fsock', 1) },       // eye socket depth: inner upper socket under the brow, contact shade under the lower lid
    uNlf: { value: num('fnlf', 1) },
    uJunc: { value: num('fjunc', 1) },
    uSideB: { value: num('fsideb', 1) },        // sideburns take the beard zone's cooler tone         // shade in the nose-cheek junction (the nose hides it from the light; without it a lit strip reads as a line)           // soft nasolabial fold from the nose wing toward the mouth corner
  };
  const tone = ld.load(dir + 'skin_tone.png', () => { U.uToneOn.value = 1; log('ok', 'face skin tone loaded'); }, undefined, () => log('FAIL', 'face skin tone texture'));
  tone.flipY = false; tone.colorSpace = THREE.NoColorSpace; U.uSkinTone.value = tone;
  const pores = ld.load(dir + 'skin_pores.png', () => { U.uPoreOn.value = 1; }, undefined, () => log('FAIL', 'face pore texture'));
  pores.wrapS = pores.wrapT = THREE.RepeatWrapping; pores.colorSpace = THREE.NoColorSpace; pores.anisotropy = 8; U.uPores.value = pores;
  window.__facePolish = { U, set(o) { for (const k in o) if (U[k]) U[k].value = o[k]; } };

  const HEAD = /* glsl */`
uniform sampler2D uSkinTone; uniform float uToneOn; uniform sampler2D uPores; uniform float uPoreOn;
uniform float uSkinWrap; uniform float uSkinAmt; uniform float uEyeLift; uniform float uPoreAmt;
uniform float uNose; uniform float uNoseV; uniform float uNoseLit; uniform float uZones; uniform float uMottle; uniform float uLobe2; uniform float uMatte;
uniform float uNoseIbl; uniform float uNoseSpec; uniform float uNoseSat; uniform float uFlush; uniform float uRim; uniform float uSclG; uniform float uWetL; uniform float uWetV; uniform float uSclR;
uniform float uNoseFace; uniform float uNoseFaceLo; uniform float uNoseFaceHi; uniform float uGrazeI; uniform float uGrazeD; uniform float uFacet; uniform float uEyeSpec; uniform float uBackCull; uniform float uCullT; uniform float uSocket; uniform float uNlf; uniform float uJunc; uniform float uSideB;
uniform float uSpecOcc; uniform float uEyeWet; uniform float uScl; uniform float uLidSh; uniform float uLip; uniform float uEar; uniform float uDbg; uniform float uLidDir;
float skinSSS = 0.0; float eyeFlat = 0.0; float noseW = 0.0; float skLobe = 0.0; float skTZ = 0.0; float skOcc = 1.0;
float eyeW = 0.0; float skWet = 0.0; float skScl = 0.0; float skNVg = 1.0; float skSkin = 0.0; float skToneA = 0.4; float skLipW = 0.0; float skLowLip = 0.0; float nOccX = 0.0; float fcDbS = 0.0; float skJn = 0.0;
float fcEll( vec2 uv, vec2 c, vec2 r, float s ) { return 1.0 - smoothstep( s, 1.0, length( ( uv - c ) / r ) ); }
float fcHash( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
float fcNoise( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f );
  return mix( mix( fcHash( i ), fcHash( i + vec2( 1.0, 0.0 ) ), f.x ), mix( fcHash( i + vec2( 0.0, 1.0 ) ), fcHash( i + vec2( 1.0, 1.0 ) ), f.x ), f.y ); }
float fcLum( vec3 c ) { return dot( c, vec3( 0.3, 0.59, 0.11 ) ); }
float fcGau( vec2 uv, vec2 c, vec2 r ) { vec2 d = ( uv - c ) / r; return exp( -2.2 * dot( d, d ) ); }
float fcSeg( vec2 p, vec2 a, vec2 b, out float t ) { vec2 ab = b - a; t = clamp( dot( p - a, ab ) / dot( ab, ab ), 0.0, 1.0 ); return length( p - a - ab * t ); }
`;
  const MAP = /* glsl */`
{
  vec2 uv = vMapUv;
  skinSSS = uv.y < 0.64 ? 1.0 : 0.0;
  float lum0 = fcLum( diffuseColor.rgb );
  skSkin = skinSSS * smoothstep( 0.05, 0.12, lum0 );                 // skin, not the painted hair
  // the head is double sided: on a silhouette (cheek over the nose in profile) the back faces that share the
  // contour edge win the depth test on some pixels and, lit with a flipped normal, draw a dotted light seam
  if ( uBackCull > 0.5 && ! gl_FrontFacing && skSkin > 0.5 && abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ) < uCullT ) discard;
  vec4 skTone = mix( vec4( 0.5, 0.5, 0.5, 0.4 ), texture2D( uSkinTone, uv ), uToneOn );
  skToneA = skTone.a;
  diffuseColor.rgb *= pow( mix( vec3( 1.0 ), skTone.rgb * 0.5 + 0.75, uSkinAmt * uToneOn ), vec3( 2.2 ) );
  float fw = length( fwidth( uv ) );
  float skFar = smoothstep( 0.0015, 0.006, fw );                   // 0 close up, 1 once the face is small on screen
  // lip masks first (the zones leave the lips alone)
  skLipW = fcEll( uv, vec2( 0.5, 0.402 ), vec2( 0.052, 0.0165 ), 0.45 );
  skLowLip = fcEll( uv, vec2( 0.5, 0.4115 ), vec2( 0.036, 0.0075 ), 0.2 );
  // broad colour zones: yellower forehead, rosy cheeks and nose bridge, cool grey-blue beard zone
  float zF = fcEll( uv, vec2( 0.5, 0.205 ), vec2( 0.17, 0.065 ), 0.1 );
  float zCo = fcEll( uv, vec2( 0.40, 0.355 ), vec2( 0.095, 0.07 ), 0.0 ) + fcEll( uv, vec2( 0.60, 0.355 ), vec2( 0.095, 0.07 ), 0.0 );
  float zCn = 0.65 * ( fcGau( uv, vec2( 0.395, 0.362 ), vec2( 0.13, 0.105 ) ) + fcGau( uv, vec2( 0.605, 0.362 ), vec2( 0.13, 0.105 ) ) )
            * smoothstep( 0.03, 0.075, abs( uv.x - 0.5 ) );
  float zC = mix( zCo, zCn, clamp( uFlush, 0.0, 1.0 ) ) + 0.6 * fcEll( uv, vec2( 0.5, 0.305 ), vec2( 0.022, 0.035 ), 0.0 );
  float zB = smoothstep( 0.352, 0.386, uv.y ) * ( 1.0 - smoothstep( 0.47, 0.50, uv.y ) ) * ( 1.0 - smoothstep( 0.17, 0.23, abs( uv.x - 0.5 ) ) )
           + smoothstep( 0.36, 0.40, uv.y ) * ( 1.0 - smoothstep( 0.47, 0.5, uv.y ) ) * smoothstep( 0.12, 0.17, abs( uv.x - 0.5 ) ) * ( 1.0 - smoothstep( 0.22, 0.26, abs( uv.x - 0.5 ) ) );
  // sideburns in front of the ears: the painted stubble there is red-brown and reads as a smudge at 3/4; it takes the
  // beard zone's cooler, less saturated tone so it reads as short dark hair
  zB += 0.7 * smoothstep( 0.305, 0.33, uv.y ) * ( 1.0 - smoothstep( 0.37, 0.39, uv.y ) ) * smoothstep( 0.172, 0.19, abs( uv.x - 0.5 ) ) * ( 1.0 - smoothstep( 0.22, 0.234, abs( uv.x - 0.5 ) ) ) * uSideB;
  zB = clamp( zB, 0.0, 1.0 ) * ( 1.0 - skLipW );
  float zk = skSkin * uZones;
  diffuseColor.rgb *= mix( vec3( 1.0 ), vec3( 1.03, 1.0, 0.88 ), zF * zk );
  diffuseColor.rgb *= mix( vec3( 1.0 ), vec3( 1.025, 0.98, 0.975 ), clamp( zC, 0.0, 1.0 ) * zk );
  float zbL = fcLum( diffuseColor.rgb );
  diffuseColor.rgb = mix( diffuseColor.rgb, mix( diffuseColor.rgb, vec3( zbL ), 0.16 ) * vec3( 0.94, 0.96, 1.0 ), zB * zk );
  // rested eyes: lift and even out the dark, purplish skin under each eye (not the lids or lashes)
  vec2 ueA = ( uv - vec2( 0.4275, 0.304 ) ) / vec2( 0.048, 0.024 );
  vec2 ueB = ( uv - vec2( 0.5700, 0.304 ) ) / vec2( 0.048, 0.024 );
  float ueW = ( 1.0 - smoothstep( 0.35, 1.0, length( ueA ) ) ) + ( 1.0 - smoothstep( 0.35, 1.0, length( ueB ) ) );
  ueW *= smoothstep( 0.289, 0.296, uv.y ) * uEyeLift;
  float ueL = fcLum( diffuseColor.rgb );
  diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * 1.22 + vec3( 0.006, 0.003, 0.0 ), ueW );
  diffuseColor.rgb = mix( diffuseColor.rgb, vec3( ueL * 1.24, ueL * 0.98, ueL * 0.84 ) * 1.1, ueW * 0.35 );
  eyeFlat = ueW;
  // eye socket depth: real eyes sit in a socket. A soft shade in the inner upper socket (between brow and lid, deepest
  // beside the nose bridge) and a thin contact shade just under the lower lash line, stronger toward the inner corner.
  // Warm (red-brown), never grey or purple, so it reads as form and not as tired eyes.
  {
    float ax = abs( uv.x - 0.5 );
    float soU = fcGau( vec2( ax, uv.y ), vec2( 0.052, 0.274 ), vec2( 0.024, 0.011 ) );
    float lc = 1.0 - smoothstep( 0.0, 0.0055, abs( uv.y - 0.2985 ) );
    float lx = 1.0 - smoothstep( 0.018, 0.036, abs( ax - 0.072 ) );
    float soL = lc * lx * mix( 0.55, 1.0, 1.0 - smoothstep( 0.05, 0.095, ax ) );
    float so = clamp( 0.13 * soU + 0.09 * soL, 0.0, 0.2 ) * skSkin * uSocket;
    diffuseColor.rgb *= 1.0 - so * vec3( 0.85, 1.0, 1.08 );
    fcDbS = soU + soL;
  }
  // eyeballs: calm off-white whites (darker at distance so they never flash), limbal ring, upper-lid contact shadow
  vec2 ec = vec2( 0.264, 0.932 );
  float scR = length( ( uv - ec ) / vec2( 0.049, 0.048 ) );
  eyeW = fcEll( uv, ec, vec2( 0.072, 0.07 ), 0.85 ) * ( 1.0 - skinSSS );
  float scW = smoothstep( 0.36, 0.46, scR ) * ( 1.0 - smoothstep( 0.80, 0.95, scR ) ) * uEyeLift;
  skScl = smoothstep( 0.40, 0.52, scR ) * eyeW;
  float scL = fcLum( diffuseColor.rgb );
  diffuseColor.rgb = mix( diffuseColor.rgb, vec3( scL * 1.10, scL * 1.03, scL * 0.95 ) * 1.10 * mix( uScl, uScl * 0.9, skFar ), scW * 0.85 );
  float limb = smoothstep( 0.25, 0.33, scR ) * ( 1.0 - smoothstep( 0.35, 0.42, scR ) );
  diffuseColor.rgb *= 1.0 - 0.45 * limb * eyeW * uLidSh;
  float lidUp = smoothstep( 0.0015, 0.012, ( uv.y - ec.y ) * uLidDir );  // toward the upper lid
  diffuseColor.rgb *= 1.0 - 0.7 * lidUp * eyeW * uLidSh;
  diffuseColor.rgb *= mix( vec3( 1.0 ), vec3( 0.86, 0.81, 0.77 ), smoothstep( 0.50, 0.95, scR ) * eyeW * uEyeWet );
  // sclera gradient: a little darker toward the corners and up under the upper lid (warm, never grey)
  float scX = abs( uv.x - ec.x ) / 0.049, scUp = ( uv.y - ec.y ) * uLidDir / 0.049;
  float scG = 0.09 * smoothstep( 0.42, 0.85, scX ) + 0.09 * smoothstep( -0.15, 0.35, scUp );
  diffuseColor.rgb *= 1.0 - clamp( scG, 0.0, 0.16 ) * scW * uSclG * vec3( 1.0, 1.06, 1.12 );
  // soft wet line where the lower lid meets the eyeball
  float wd = ( ec.y - uv.y ) * uLidDir;                       // distance below the centre, toward the lower lid
  float wLid = uWetV - 0.015 * scX * scX - 0.0016;                     // lower lid line on the eyeball UVs, just above it
  skWet = ( 1.0 - smoothstep( 0.0005, 0.0022, abs( wd - wLid ) ) ) * ( 1.0 - smoothstep( 0.3, 0.55, scX ) ) * eyeW * uWetL;
  diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vec3( 1.10, 1.06, 1.04 ) + vec3( 0.015, 0.012, 0.012 ), skWet * 0.6 );
  // nose tip: the cheeks' average hue (from the base texture's own mips), a little lower in value
  noseW = fcEll( uv, vec2( 0.5, 0.348 ), vec2( 0.044, 0.030 ), 0.3 ) * uNose * skinSSS;
  vec3 chC = 0.5 * ( textureLod( map, vec2( 0.425, 0.362 ), 5.0 ).rgb + textureLod( map, vec2( 0.575, 0.362 ), 5.0 ).rgb );
  vec3 nsA = textureLod( map, vec2( 0.5, 0.344 ), 5.0 ).rgb;
  vec3 nsRatio = clamp( chC / max( nsA, vec3( 0.002 ) ), vec3( 0.6 ), vec3( 1.4 ) );
  nsRatio *= fcLum( nsA ) / max( fcLum( nsA * nsRatio ), 0.002 );   // hue only here, value below
  vec3 nsC = diffuseColor.rgb * nsRatio * uNoseV;
  nsC = mix( nsC, vec3( fcLum( nsC ) ), 0.15 + 0.12 * skFar ) * vec3( 1.04, 0.97, 1.03 );   // less orange, a touch rosier
  nsC = mix( vec3( fcLum( nsC ) ), nsC, mix( 1.0, 0.86, clamp( uNoseSat, 0.0, 1.0 ) ) );
  diffuseColor.rgb = mix( diffuseColor.rgb, nsC, noseW );
  // occlusion under the tip (columella / subnasal), in the nostril groove and alar crease
  float nOcc = fcEll( uv, vec2( 0.5, 0.3655 ), vec2( 0.036, 0.007 ), 0.0 ) * 0.38
             + ( fcEll( uv, vec2( 0.467, 0.352 ), vec2( 0.007, 0.015 ), 0.0 ) + fcEll( uv, vec2( 0.533, 0.352 ), vec2( 0.007, 0.015 ), 0.0 ) ) * 0.26
             + fcEll( uv, vec2( 0.5, 0.356 ), vec2( 0.03, 0.005 ), 0.0 ) * 0.18;
  diffuseColor.rgb *= 1.0 - clamp( nOcc, 0.0, 0.45 ) * uNose * skinSSS;
  // nose-cheek junction: the strip where the nose's side wall turns into the cheek lies in the nose's shadow; lit
  // flat it showed in front view as a straight light line beside the nose. Soft cavity shade (applied to the light below).
  {
    float ax = abs( uv.x - 0.5 );
    skJn = ( 1.0 - smoothstep( 0.0, 0.009, abs( ax - 0.026 ) ) ) * smoothstep( 0.266, 0.286, uv.y ) * ( 1.0 - smoothstep( 0.318, 0.336, uv.y ) ) * skSkin * uJunc;
  }
  // nasolabial fold: a soft, narrow shade from the nose wing down and out toward the mouth corner, fading downward
  {
    float t; float d = fcSeg( vec2( abs( uv.x - 0.5 ), uv.y ), vec2( 0.040, 0.353 ), vec2( 0.071, 0.402 ), t );
    float nl = ( 1.0 - smoothstep( 0.0, 0.012, d ) ) * mix( 1.0, 0.2, t ) * skSkin * uNlf * ( 1.0 - skLipW );
    diffuseColor.rgb *= 1.0 - 0.085 * nl * vec3( 0.9, 1.0, 1.05 );
    nOccX = nl;
  }
  // ears: keep the warmth, lose the orange
  float earW = ( fcEll( uv, vec2( 0.243, 0.355 ), vec2( 0.045, 0.068 ), 0.4 ) + fcEll( uv, vec2( 0.757, 0.355 ), vec2( 0.045, 0.068 ), 0.4 ) ) * uEar;
  float erL = fcLum( diffuseColor.rgb );
  diffuseColor.rgb = mix( diffuseColor.rgb, mix( diffuseColor.rgb, vec3( erL ), 0.08 ) * vec3( 0.97, 0.92, 0.90 ), earW );
  // lips: a little more colour (rose, not orange), darker corners and lip line
  float lpL = fcLum( diffuseColor.rgb );
  vec3 lpC = mix( vec3( lpL ), diffuseColor.rgb, 1.12 ) * vec3( 1.0, 0.93, 0.97 );
  float lpCorner = fcEll( uv, vec2( 0.452, 0.4045 ), vec2( 0.012, 0.0075 ), 0.0 ) + fcEll( uv, vec2( 0.548, 0.4045 ), vec2( 0.012, 0.0075 ), 0.0 );
  float lpLine = ( 1.0 - smoothstep( 0.0008, 0.0032, abs( uv.y - 0.4042 ) ) ) * ( 1.0 - smoothstep( 0.035, 0.05, abs( uv.x - 0.5 ) ) );
  lpC *= 1.0 - 0.30 * clamp( lpCorner, 0.0, 1.0 ) - 0.25 * lpLine;
  diffuseColor.rgb = mix( diffuseColor.rgb, lpC, clamp( skLipW + lpCorner * 0.8, 0.0, 1.0 ) * uLip * skinSSS );
  // mottling: broad red-brown blotches and fine value variation, faded out once a cell is smaller than a pixel
  float mA = ( fcNoise( uv * 90.0 ) + fcNoise( uv * 37.0 + 7.1 ) - 1.0 ) * ( 1.0 - smoothstep( 0.35, 1.0, fw * 90.0 ) );
  float mB = ( fcNoise( uv * 260.0 + 3.3 ) - 0.5 ) * ( 1.0 - smoothstep( 0.35, 1.0, fw * 260.0 ) );
  diffuseColor.rgb *= 1.0 + skSkin * uMottle * ( mA * vec3( 0.07, 0.012, 0.0 ) + mB * 0.05 );
  // micro occlusion in the pores
  float pz = uPoreOn * clamp( ( 1.0 - texture2D( uPores, uv * 40.0 ).b ) * 12.0, 0.0, 1.0 );
  diffuseColor.rgb *= 1.0 - 0.08 * pz * skSkin * uPoreAmt * ( 1.0 - smoothstep( 0.35, 1.0, fw * 40.0 * 256.0 / 64.0 ) );
  // oily T-zone: forehead, nose ridge, a little on the tip, chin pad; never the cheeks
  skTZ = skSkin * clamp( fcEll( uv, vec2( 0.5, 0.215 ), vec2( 0.11, 0.07 ), 0.2 ) + fcEll( uv, vec2( 0.5, 0.31 ), vec2( 0.025, 0.06 ), 0.2 )
    + fcEll( uv, vec2( 0.5, 0.35 ), vec2( 0.04, 0.035 ), 0.2 ) * 0.15 + fcEll( uv, vec2( 0.5, 0.44 ), vec2( 0.04, 0.02 ), 0.2 ) * 0.5, 0.0, 1.0 );
  float lumN = fcLum( diffuseColor.rgb );
  skOcc = mix( 1.0, smoothstep( 0.05, 0.22, lumN ), skSkin * uSpecOcc );
  skOcc *= 1.0 - 0.6 * clamp( nOcc * 2.5, 0.0, 1.0 ) * uNose * skinSSS;
  skOcc *= 1.0 - 0.35 * nOccX;
  skLobe = skTZ * skOcc * uLobe2;
  if ( uDbg > 0.5 ) {
    vec3 dc = vec3( noseW + lpCorner + lpLine, lidUp * eyeW + zF * skSkin + skLowLip, zB * skSkin + limb * eyeW + nOcc * 2.0 );
    if ( uDbg > 3.5 ) dc = vec3( skScl, skWet, 0.0 );
    else if ( uDbg > 2.5 ) { float wv = ( ec.y - uv.y ) * uLidDir; dc = vec3( mod( floor( wv / 0.004 ), 2.0 ), step( 0.0, wv ), fract( wv / 0.02 ) ) * eyeW; }
    else if ( uDbg > 1.5 ) dc = vec3( smoothstep( 0.004, 0.02, uv.y - ec.y ), smoothstep( 0.004, 0.02, ec.y - uv.y ), clamp( zC, 0.0, 1.0 ) * skSkin );
    if ( uDbg > 5.5 ) dc = vec3( fcDbS, nOccX, skJn );
    else if ( uDbg > 4.5 ) dc = gl_FrontFacing ? vec3( 0.0, 0.5, 0.0 ) : vec3( 0.9, 0.0, 0.0 );
    diffuseColor.rgb = mix( diffuseColor.rgb, dc, 0.7 );
  }
}
`;
  const ROUGH = /* glsl */`
{
  float base = mix( roughnessFactor, skToneA * 0.5 + 0.35, uSkinAmt * uToneOn );
  base += 0.07 * skSkin * ( 1.0 - skTZ ) * uMatte;                  // drier cheeks and jaw
  base += 0.10 * noseW;                                              // no lit bulb on the nose tip
  base = mix( base, 0.45, skLipW * 0.6 * skinSSS );
  base = mix( base, 0.30, skLowLip * uLip * skinSSS );               // soft, low highlight on the lower lip
  base += uPoreOn * ( texture2D( uPores, vMapUv * 40.0 ).x - 0.5 ) * 0.22 * skinSSS;
  base = mix( base, 0.11, eyeW * uEyeWet );
  base = mix( base, 0.30, skScl * uSclR * ( 1.0 - skWet ) );
  base = mix( base, 0.05, skWet );
  roughnessFactor = clamp( base, 0.05, 1.0 );
}
`;
  const NORM = /* glsl */`
skNVg = saturate( dot( nonPerturbedNormal, normalize( vViewPosition ) ) );
#if defined( USE_NORMALMAP_TANGENTSPACE )
{
  normal = normalize( mix( normal, nonPerturbedNormal, clamp( 0.7 * clamp( eyeFlat, 0.0, 1.0 ) + eyeW * uEyeWet, 0.0, 1.0 ) ) );
  vec2 pN = ( texture2D( uPores, vMapUv * 40.0 ).xy * 2.0 - 1.0 ) * uPoreAmt * skinSSS * uPoreOn * ( 1.0 + 0.4 * noseW ) * normalScale;
  normal = normalize( normal + tbn * vec3( pN, 0.0 ) );
}
#endif
`;
  // anchored edit that keeps the anchor; tries alternatives in case another module already rewrote a chunk
  const warned = new Set();
  const warn = k => { if (!warned.has(k)) { warned.add(k); log('FAIL', 'face hook ' + k); } };
  function hook(fs, key, anchors, code) {
    for (const an of anchors) {
      const i = fs.indexOf(an);
      if (i >= 0) return fs.slice(0, i + an.length) + '\n' + code + '\n' + fs.slice(i + an.length);
    }
    warn(key); return fs;
  }
  const lightRep = s => s
    .replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );',
      '\tvec3 skW = uSkinWrap * vec3( 1.0, 0.42, 0.28 ) * skinSSS * ( 1.0 - noseW ) * mix( 1.0, smoothstep( 0.03, 0.3, skNVg ), uRim );\n' +
      '\tvec3 skIrr = saturate( ( vec3( dot( geometryNormal, directLight.direction ) ) + skW ) / ( 1.0 + skW ) ) * directLight.color;\n' +
      '\treflectedLight.directDiffuse += skIrr * BRDF_Lambert( material.diffuseColor ) * ( 1.0 - uNoseLit * noseW * smoothstep( 0.3, 0.9, dotNL ) ) * mix( 1.0, mix( 0.8, 1.0, smoothstep( 0.0, 0.12, skNVg ) ), uRim * skinSSS );')
    .replace('reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );',
      'reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material ) * ( 1.0 - 0.15 * skLobe );\n' +
      '\tif ( skLobe > 0.001 ) { PhysicalMaterial skM2 = material; skM2.roughness = clamp( material.roughness * 0.55, 0.12, 1.0 );\n' +
      '\t  reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, skM2 ) * 0.28 * skLobe; }');

  const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey;
  m.onBeforeCompile = function (sh, rr) {
    if (prev && prev !== THREE.Material.prototype.onBeforeCompile) prev.call(this, sh, rr);
    Object.assign(sh.uniforms, U);
    let fs = sh.fragmentShader;
    // lights: swap the include for an edited copy; if another module already inlined it, edit the inlined text
    if (fs.indexOf('#include <lights_physical_pars_fragment>') >= 0) {
      const lp = lightRep(THREE.ShaderChunk.lights_physical_pars_fragment);
      if (lp.indexOf('skIrr') < 0 || lp.indexOf('skM2') < 0) warn('light terms');
      fs = fs.replace('#include <lights_physical_pars_fragment>', lp);
    } else {
      const f2 = lightRep(fs); if (f2.indexOf('skIrr') < 0) warn('light terms (inlined)'); fs = f2;
    }
    fs = HEAD + fs;
    fs = hook(fs, 'map', ['#include <map_fragment>', '#include <color_fragment>'], MAP);
    fs = hook(fs, 'normal', ['#include <normal_fragment_maps>'], NORM);
    fs = hook(fs, 'roughness', ['#include <roughnessmap_fragment>', '#include <metalnessmap_fragment>'], ROUGH);
    // after aomap_fragment so the grazing cap also covers a rim term another module adds after lights_fragment_end
    fs = hook(fs, 'occlusion', ['#include <aomap_fragment>', '#include <lights_fragment_end>'],
      '{ vec3 skV = normalize( vViewPosition );\n' +
      '  float skFNV = abs( dot( normalize( cross( dFdx( vViewPosition ), dFdy( vViewPosition ) ) ), skV ) );\n' +
      '  float skNV = min( skNVg, saturate( dot( geometryNormal, geometryViewDir ) ) ); skNV = mix( skNV, min( skNV, skFNV ), uFacet );\n' +
      '  float skG = mix( 1.0, smoothstep( 0.02, 0.25 + 0.1 * uFacet, skNV ), uRim * ( 1.0 - eyeW ) );\n' +
      '  float skES = mix( 1.0, uEyeSpec, eyeW );\n' +
      '  reflectedLight.indirectSpecular *= skOcc * ( 1.0 - 0.35 * eyeW * uEyeWet ) * ( 1.0 - 0.5 * skScl * uSclR * ( 1.0 - skWet ) ) * ( 1.0 - uNoseSpec * noseW ) * mix( uGrazeI, 1.0, skG ) * skES;\n' +
      '  reflectedLight.directSpecular *= mix( 1.0, skOcc, 0.6 ) * ( 1.0 - 0.6 * uNoseSpec * noseW ) * mix( uGrazeD, 1.0, skG ) * skES;\n' +
      '  vec3 skTot = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular;\n' +
      '  float skNF = 1.0 - uNoseFace * noseW * smoothstep( uNoseFaceLo, uNoseFaceHi, fcLum( skTot ) );\n' +
      '  reflectedLight.directDiffuse *= skNF; reflectedLight.indirectDiffuse *= skNF; reflectedLight.directSpecular *= skNF; reflectedLight.indirectSpecular *= skNF;\n' +
      '  reflectedLight.indirectDiffuse *= 1.0 - uNoseIbl * noseW;\n' +
      '  reflectedLight.directDiffuse *= 1.0 - 0.24 * skJn; reflectedLight.indirectDiffuse *= 1.0 - 0.28 * skJn; reflectedLight.directSpecular *= 1.0 - 0.4 * skJn; reflectedLight.indirectSpecular *= 1.0 - 0.4 * skJn;\n' +
      '  reflectedLight.directSpecular += vec3( 1.0, 0.97, 0.95 ) * 0.05 * skWet;\n' +
      '  if ( uDbg > 7.5 ) { reflectedLight.directDiffuse = vec3( ( vMapUv.x - 0.4 ) * 5.0, ( vMapUv.y - 0.25 ) * 5.0, 0.0 ); reflectedLight.indirectDiffuse = vec3( 0.0 ); reflectedLight.directSpecular = vec3( 0.0 ); reflectedLight.indirectSpecular = vec3( 0.0 ); }\n' +
      '  else if ( uDbg > 6.5 ) { reflectedLight.directDiffuse = vec3( skNVg, saturate( dot( geometryNormal, geometryViewDir ) ), gl_FrontFacing ? 0.0 : 1.0 ) * 0.5; reflectedLight.indirectDiffuse = vec3( 0.0 ); reflectedLight.directSpecular = vec3( 0.0 ); reflectedLight.indirectSpecular = vec3( 0.0 ); } }');
    if (fs.indexOf('#include <dithering_fragment>') >= 0) fs = fs.replace('#include <dithering_fragment>', '#include <dithering_fragment>\n  if ( uDbg > 7.5 ) gl_FragColor = vec4( ( vMapUv.x - 0.4 ) * 5.0, ( vMapUv.y - 0.25 ) * 5.0, gl_FrontFacing ? 0.0 : 1.0, 1.0 );');
    sh.fragmentShader = fs;
  };
  m.customProgramCacheKey = function () { return (prevKey ? prevKey.call(this) : '') + '|faceSkin8'; };
  m.needsUpdate = true;
});
