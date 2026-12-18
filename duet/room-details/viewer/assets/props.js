// v23 lived-in props: free models loaded from models/*.glb.txt with a small GLB reader (one mesh per file)
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const THREE = window.__v.THREE, scene = R.scene;
const log = (...a) => console.warn('v23', ...a);

async function readGlb(url) {
  const txt = await (await fetch(url)).text();
  const bin = atob(txt), buf = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
  const dv = new DataView(buf.buffer);
  const jsonLen = dv.getUint32(12, true);
  const gltf = JSON.parse(new TextDecoder().decode(buf.subarray(20, 20 + jsonLen)));
  const binStart = 20 + jsonLen + 8;
  const view = i => { const bv = gltf.bufferViews[i]; return buf.buffer.slice(binStart + (bv.byteOffset || 0), binStart + (bv.byteOffset || 0) + bv.byteLength); };
  const N = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
  const SZ = { 5126: 4, 5125: 4, 5123: 2, 5121: 1 };
  const acc = i => {
    const a = gltf.accessors[i], n = N[a.type], cs = SZ[a.componentType];
    const C = a.componentType === 5126 ? Float32Array : a.componentType === 5125 ? Uint32Array : a.componentType === 5121 ? Uint8Array : Uint16Array;
    const bv = gltf.bufferViews[a.bufferView], stride = bv.byteStride || n * cs;
    const base = binStart + (bv.byteOffset || 0) + (a.byteOffset || 0);
    if (stride === n * cs) return new C(buf.buffer.slice(base, base + a.count * n * cs));
    const out = new C(a.count * n), src = new DataView(buf.buffer);
    const rd = a.componentType === 5126 ? (o => src.getFloat32(o, true)) : a.componentType === 5125 ? (o => src.getUint32(o, true)) : a.componentType === 5121 ? (o => src.getUint8(o)) : (o => src.getUint16(o, true));
    for (let k = 0; k < a.count; k++) for (let c = 0; c < n; c++) out[k * n + c] = rd(base + k * stride + c * cs);
    return out;
  };
  const texCache = {};
  const tex = async (info, srgb) => {
    if (!info) return null;
    const k = info.index + (srgb ? 's' : 'l'); if (texCache[k]) return texCache[k];
    const img = gltf.images[gltf.textures[info.index].source];
    const bmp = await createImageBitmap(new Blob([view(img.bufferView)], { type: img.mimeType }), { imageOrientation: 'none' });
    const t = new THREE.Texture(bmp); t.flipY = false; t.needsUpdate = true;
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
    return (texCache[k] = t);
  };
  const group = new THREE.Group();
  for (const mesh of gltf.meshes) for (const p of mesh.primitives) {
    const g = new THREE.BufferGeometry();
    const at = p.attributes;
    g.setAttribute('position', new THREE.BufferAttribute(acc(at.POSITION), 3));
    if (at.NORMAL !== undefined) g.setAttribute('normal', new THREE.BufferAttribute(acc(at.NORMAL), 3));
    if (at.TEXCOORD_0 !== undefined) g.setAttribute('uv', new THREE.BufferAttribute(acc(at.TEXCOORD_0), 2));
    if (at.TANGENT !== undefined) g.setAttribute('tangent', new THREE.BufferAttribute(acc(at.TANGENT), 4));
    if (p.indices !== undefined) g.setIndex(new THREE.BufferAttribute(acc(p.indices), 1));
    if (at.NORMAL === undefined) g.computeVertexNormals();
    const m = gltf.materials[p.material] || {}, pbr = m.pbrMetallicRoughness || {};
    const mat = new THREE.MeshStandardMaterial({ name: m.name || 'prop' });
    if (pbr.baseColorFactor) mat.color.setRGB(...pbr.baseColorFactor.slice(0, 3));
    mat.metalness = pbr.metallicFactor ?? 1; mat.roughness = pbr.roughnessFactor ?? 1;
    mat.map = await tex(pbr.baseColorTexture, true);
    const mr = await tex(pbr.metallicRoughnessTexture, false); mat.metalnessMap = mr; mat.roughnessMap = mr;
    mat.aoMap = await tex(m.occlusionTexture, false);
    mat.normalMap = await tex(m.normalTexture, false);
    if (m.alphaMode === 'MASK') { mat.alphaTest = m.alphaCutoff ?? 0.5; mat.side = THREE.DoubleSide; }
    if (m.doubleSided) mat.side = THREE.DoubleSide;
    const o = new THREE.Mesh(g, mat); o.name = mesh.name || 'prop'; o.castShadow = o.receiveShadow = true;
    group.add(o);
  }
  return group;
}

// soft round contact shadow under a prop
const blob = (r, x, y, z, a = 0.45) => {
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  const gr = g.createRadialGradient(32, 32, 4, 32, 32, 32); gr.addColorStop(0, `rgba(0,0,0,${a})`); gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.renderOrder = 2; scene.add(m); return m;
};

const props = [];
const add = async (name, file, fn) => {
  try { const o = await readGlb(`./models/${file}.glb.txt`); o.name = name; fn(o); scene.add(o); R.objs[name] = o; props.push(name); log('ok', name); }
  catch (e) { log('FAIL', name, e.message); }
};

// L2b: 1 L matte steel bottle behind the mug (Water Bottle, Microsoft, CC0, recoloured)
await add('v23_bottle', 'v23_steel_bottle', o => {
  o.position.set(-0.395, 0.7504, -1.192); o.rotation.y = 0.6;
  blob(0.055, -0.395, 0.7512, -1.192, 0.5);
});

log('props', props.join(','));
