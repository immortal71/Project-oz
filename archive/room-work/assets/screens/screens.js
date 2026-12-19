// screens.js: crisp, believable monitor + laptop panels.
// applyScreens(scene, renderer, { base: 'art/' }) swaps the emissive maps of the monitor ('mon_screen') and laptop
// ('M_laptop_screen') for 4K textures sampled at full quality, and gives both a glass top layer, a panel vignette
// and a sub-pixel grid that only appears when the camera is close enough to resolve it (no moire at distance).
import * as THREE from 'three';

const SCREENS = {
  mon_screen: { file: 'monitor_screen_4k.webp', px: [3840, 2160], intensity: 1.55, glass: 0.7 },
  M_laptop_screen: { file: 'laptop_screen_4k.webp', px: [4096, 2560], intensity: 1.4, glass: 0.35 },
};

export function applyScreens(scene, renderer, { base = 'art/' } = {}) {
  const aniso = renderer.capabilities.getMaxAnisotropy();
  const loader = new THREE.TextureLoader();
  const cache = {};
  const tex = (file) => cache[file] ??= (() => {
    const t = loader.load(base + file);
    t.colorSpace = THREE.SRGBColorSpace;
    t.flipY = false;                                  // glTF UV convention (v = 0 at the top)
    t.anisotropy = aniso;                             // screens are seen at grazing angles: max anisotropic filtering
    t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter;     // trilinear: no shimmer, no mip popping
    t.magFilter = THREE.LinearFilter;
    return t;
  })();
  const made = {};
  scene.traverse((o) => {
    if (!o.isMesh) return;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    mats.forEach((m, i) => {
      const cfg = m && SCREENS[m.name];
      if (!cfg) return;
      const nm = made[m.name] ??= screenMaterial(m.name, tex(cfg.file), cfg);
      if (Array.isArray(o.material)) o.material[i] = nm; else o.material = nm;
      o.userData.noBake = true;
    });
  });
  return Object.keys(made);
}

function screenMaterial(name, map, { px, intensity, glass }) {
  const m = new THREE.MeshPhysicalMaterial({
    name,
    color: 0x020203,            // panel black under the glass
    metalness: 0,
    roughness: 0.5,
    specularIntensity: 0,       // no hazy base-layer sheen; only the sharp clearcoat reflects
    emissive: 0xffffff,
    emissiveMap: map,
    emissiveIntensity: intensity,  // text pops; white UI stays below the bloom threshold after the grade
    clearcoat: glass,             // the glass: a faint, sharp reflection of the room / lamp
    clearcoatRoughness: 0.04,
    envMapIntensity: 0.25,
    side: THREE.FrontSide,
  });
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uPx = { value: new THREE.Vector2(...px) };
    sh.fragmentShader = 'uniform vec2 uPx;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>', `
      #include <emissivemap_fragment>
      {
        vec2 suv = vEmissiveMapUv;
        // panel vignette: LCDs lose ~10% at the edges and a little more in the corners
        vec2 e = abs(suv - 0.5) * 2.0;
        totalEmissiveRadiance *= 1.0 - 0.10 * pow(max(e.x, e.y), 4.0) - 0.05 * e.x * e.y;
        // sub-pixel grid, faded in only when one texel covers more than ~2.5 screen pixels
        vec2 p = suv * uPx;
        float fw = max(fwidth(p.x), fwidth(p.y));
        float k = 1.0 - smoothstep(0.15, 0.4, fw);
        if (k > 0.0) {
          vec2 f = fract(p);
          float gap = smoothstep(0.0, 0.12, f.y) * smoothstep(1.0, 0.88, f.y);
          float sx = fract(p.x * 3.0);
          vec3 sub = vec3(step(sx, 0.333), step(0.333, sx) * step(sx, 0.666), step(0.666, sx));
          vec3 grid = mix(vec3(1.0), (0.55 + 1.35 * sub) * gap, 0.6);
          totalEmissiveRadiance *= mix(vec3(1.0), grid, k);
        }
      }`);
  };
  m.customProgramCacheKey = () => 'screen-v1';
  return m;
}
