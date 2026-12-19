// Real photographic view through the bedroom window (replaces the procedural cartoon backdrop of w2_window_outside_view.glb).
// Photo: "Panoramic view of Kathmandu Valley from the Chandragiri Cable Car (1)" by Saddam Hussain Ansari, CC BY 4.0,
// https://commons.wikimedia.org/wiki/File:Panoramic_view_of_Kathmandu_Valley_from_the_Chandragiri_Cable_Car_(1).jpg
// (Display P3 -> sRGB, cropped, 2400x1600 webp: public/art/kathmandu_valley_view.webp).
//
// Call after finishWave2 (it re-uses the stencil portal the light pane writes: stencil 1 = the window opening).
// Coordinates: the w2_winView root sits at the window origin (opening bottom-centre on the interior wall face, web Y up,
// local y = 0 is the floor, the outside is -Z). ?wv=0 keeps the old backdrop; ?wvb=<n> sets the brightness.
import * as THREE from 'three';

const PHOTO = 'art/kathmandu_valley_view.webp';
const R = 9; // backdrop radius (m): far enough that the view shifts only gently as the orbit camera moves
const ARC = THREE.MathUtils.degToRad(66); // horizontal angle the photo covers (roughly the phone camera's own field of view)
const HORIZON_V = 0.41; // photo row of the distant valley floor / ridge line, from the top
const EYE = 1.5; // local height the photo horizon is put at (seated/standing eye height)
const Y0 = -12, Y1 = 16; // cylinder extent: beyond the photo the edge rows are stretched (foliage below, cloud above) so steep views never see void

export function applyWindowView(scene, roots) {
  const q = new URLSearchParams(location.search);
  const view = roots.w2_winView;
  if (!view || q.get('wv') === '0') return;
  const gain = Number(q.get('wvb') || 1.3); // pre-compensates the AgX grade (exposure 0.9) so the sky reads as daylight, not grey

  // old procedural backdrop + ground disc off
  view.traverse((o) => { if (o.isMesh) o.visible = false; });

  // photo height on the cylinder follows from its aspect (1.5) and the arc length; horizon placed at eye height
  const H = (R * ARC) / 1.5, top = EYE + HORIZON_V * H, bot = top - H;
  const geo = new THREE.CylinderGeometry(R, R, Y1 - Y0, 96, 48, true, Math.PI - ARC / 2, ARC);
  geo.translate(0, (Y0 + Y1) / 2, 0);
  const p = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < p.count; i++) {
    // u: CylinderGeometry runs +X -> -X across the -Z side, i.e. right to left seen from the room, so mirror it
    uv.setX(i, 1 - uv.getX(i));
    uv.setY(i, THREE.MathUtils.clamp((p.getY(i) - bot) / H, 0.0015, 0.9985));
  }

  const mat = new THREE.MeshBasicMaterial({ color: new THREE.Color(gain, gain, gain), side: THREE.BackSide, fog: false,
    stencilWrite: true, stencilRef: 1, stencilFunc: THREE.EqualStencilFunc, stencilFail: THREE.KeepStencilOp,
    stencilZFail: THREE.KeepStencilOp, stencilZPass: THREE.KeepStencilOp, depthTest: false, depthWrite: false });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = 'window_view_photo'; mesh.renderOrder = 2; mesh.frustumCulled = false; mesh.castShadow = mesh.receiveShadow = false;
  view.add(mesh);

  // atmospheric haze + a slight softening, baked into a canvas once the photo is in: distance reads as distance,
  // the city is not sharper than the room around it, and the contrast sits under the room's grade
  new THREE.ImageLoader().load(PHOTO, (im) => {
    const c = document.createElement('canvas'); c.width = im.width; c.height = im.height;
    const g = c.getContext('2d');
    g.filter = 'blur(1.1px) saturate(0.92) contrast(0.94)'; g.drawImage(im, 0, 0); g.filter = 'none';
    const hz = g.createLinearGradient(0, 0, 0, c.height); // haze: strongest at the far valley/ridge line, thin in the sky and foreground
    hz.addColorStop(0, 'rgba(214,224,236,0.06)');
    hz.addColorStop(HORIZON_V - 0.08, 'rgba(214,224,236,0.16)');
    hz.addColorStop(HORIZON_V + 0.02, 'rgba(206,218,232,0.30)');
    hz.addColorStop(HORIZON_V + 0.2, 'rgba(206,218,232,0.12)');
    hz.addColorStop(1, 'rgba(206,218,232,0.0)');
    g.fillStyle = hz; g.fillRect(0, 0, c.width, c.height);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter;
    mat.map = t; mat.needsUpdate = true;
  });

  // clear glass: the old 4 stacked sheets at opacity 0.12 read as a milky/green veil; near-invisible body, env reflections only
  roots.w2_winFrame?.traverse((o) => {
    if (!o.isMesh || !/glass/i.test(o.name) || /spacer/i.test(o.name)) return;
    o.material = new THREE.MeshPhysicalMaterial({ color: 0xf6f9fa, transparent: true, opacity: 0.035, roughness: 0.04, metalness: 0,
      ior: 1.52, specularIntensity: 1, envMapIntensity: 2.2, clearcoat: 1, clearcoatRoughness: 0.03, depthWrite: false, side: THREE.FrontSide });
    o.castShadow = false; o.renderOrder = 3;
  });
}
