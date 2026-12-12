// The redesigned room, shared by the site (src/main.js) and the free-orbit viewer (viewer/viewer.js).
// Positions are Blender coordinates (+Z up, metres); models are real size with the origin at bottom-centre.
import * as THREE from 'three';

const B = (x, y, z) => new THREE.Vector3(x, z, -y);

export const DAY = true;                  // false brings back the 2 AM lamp-lit look
export const WIDEN = 0.7;                 // metres added to the room on the right so the furniture can breathe
export const RIGHT_WALL = 1.8 + WIDEN;

// downloaded models (see CREDITS.md)
export const NEW_FILES = {
  chair: 'walnut_chair.glb', bed: 'platform_bed.glb', wardrobe: 'wardrobe.glb', bike: 'road_bike.glb',
  shelf: 'wall_shelf.glb', booksA: 'shelf_books_a.glb', booksB: 'shelf_books_b.glb',
  bag: 'school_bag.glb', calendar: 'wall_calendar.glb', notebook: 'research_notebook.glb',
};

// parts of room.glb that the new models replace
export const REPLACED = /^obj_room_(shelf_(A|B|books)|backpack|calendar|bed_frame|mattress|duvet|pillow|scuff_bed)/;

/** Place everything that moved or is new. `place(key, gltf, pos, rotDegrees)` is supplied by the page. */
export function placeNewModels(place, gltfs) {
  const shelfD = 0.227 / 2; // half the shelf depth, so its flanges touch the wall
  place('bookshelf', gltfs.bookshelf, [1.45, 1.6, 0]);                  // back wall, fully visible beside the window
  place('wardrobe', gltfs.wardrobe, [RIGHT_WALL - 0.275, 0.64, 0], -90); // right wall, its own space
  place('bike', gltfs.bike, [RIGHT_WALL - 0.30, -0.74, 0], 90);          // leaning on the right wall
  place('shelfA', gltfs.shelf, [-1.0, 1.6 - shelfD, 1.328]);
  if (gltfs.shelf) place('shelfB', { scene: gltfs.shelf.scene.clone() }, [RIGHT_WALL - shelfD, -0.66, 1.328], -90);
  place('booksA', gltfs.booksA, [-1.07, 1.515, 1.55]);
  place('booksB', gltfs.booksB, [RIGHT_WALL - 0.085, -0.66, 1.55], -90);
  place('bag', gltfs.bag, [0.30, -1.02, 0], 90);                         // by the foot of the bed
  place('calendar', gltfs.calendar, [-1.79, 1.27, 1.12], 90);            // left wall, above the socket
  place('bed', gltfs.bed, [-0.815, -1.055, 0]);                          // headboard against the left wall
  place('notebook', gltfs.notebook, [-0.50, 1.465, 0.75], -6);           // open research notebook, back right of the desk
}

/** Widen the shell, deepen the plaster and light the right half of the room. */
export function restyleRoom(gltf, scene) {
  if (!gltf) return;
  const room = gltf.scene;
  scene.updateMatrixWorld(true);
  // push every part of the shell right of x = 1.05 (right wall, floor edge, fixtures) outward;
  // the stairs and the window sit left of that line, so they do not move
  const v = new THREE.Vector3(), inv = new THREE.Matrix4();
  room.traverse((o) => {
    if (REPLACED.test(o.name)) o.visible = false;
    if (!o.isMesh || /stair_sidewall/.test(o.name)) return; // the wall under the stairs would stretch into a slab
    const geo = o.geometry.clone(), src = geo.attributes.position, out = new Float32Array(src.count * 3);
    inv.copy(o.matrixWorld).invert();
    for (let i = 0; i < src.count; i++) {
      v.fromBufferAttribute(src, i).applyMatrix4(o.matrixWorld);
      if (v.x > 1.05) v.x += WIDEN;
      v.applyMatrix4(inv).toArray(out, i * 3);
    }
    geo.setAttribute('position', new THREE.BufferAttribute(out, 3));
    geo.computeBoundingBox(); geo.computeBoundingSphere();
    o.geometry = geo;
  });
  // the chess poster hung behind the wardrobe: move it along the wall, next to the small shelf
  const poster = room.getObjectByName('obj_room_poster_chess');
  if (poster) poster.position.z += 0.96;
  if (DAY) return; // daylight.js paints the walls and lights the room
  // deeper, warmer-grey plaster so the walnut and lamp light stand out
  const tinted = new Set();
  room.traverse((o) => {
    const m = o.material;
    if (m && /wall_plaster/.test(m.name) && !tinted.has(m)) { tinted.add(m); m.color.multiply(new THREE.Color().setRGB(0.36, 0.38, 0.43)); }
  });
  const warm = (pos, power, range) => { const l = new THREE.PointLight(0xffb676, power, range, 2); l.position.copy(B(...pos)); scene.add(l); };
  warm([RIGHT_WALL - 0.24, -0.66, 1.40], 0.35, 1.6); // under the right-hand shelf, washing the bike
  warm([1.45, 1.22, 2.02], 0.55, 2.0);               // above the bookshelf
  warm([1.35, -0.15, 2.35], 1.4, 3.6);               // ceiling fill for wardrobe and floor
}

/**
 * Hinge the wardrobe doors and put the training gear from the old drawer unit on its shelves.
 * Returns open(u), u from 0 (closed) to 1 (doors open, inside lit).
 */
export function fitWardrobe(root, gear) {
  if (!root) return () => {};
  root.updateMatrixWorld(true);
  const hinge = (name, x, sign) => {
    const door = root.getObjectByName(name);
    if (!door) return null;
    const pivot = new THREE.Group();
    pivot.position.set(x, 0, 0.25);
    root.add(pivot);
    pivot.updateMatrixWorld(true);
    pivot.attach(door);
    return { pivot, sign };
  };
  const doors = [hinge('door_L', -0.497, -1), hinge('door_R', 0.497, 1)].filter(Boolean);

  // shelf tops in the wardrobe's own frame: right column 0.074 / 0.695 / 1.347, left column floor 0.074
  const put = (names, [x, y, z], scale = 1, tiltX = 0, turnZ = 0) => {
    if (!gear) return;
    gear.scene.updateMatrixWorld(true);
    const group = new THREE.Group(), turned = new THREE.Group();
    turned.rotation.x = tiltX;
    group.add(turned);
    group.rotation.z = turnZ;
    for (const n of names) {
      const o = gear.scene.getObjectByName(n);
      if (!o) continue;
      const copy = o.clone();
      o.matrixWorld.decompose(copy.position, copy.quaternion, copy.scale);
      turned.add(copy);
    }
    if (!turned.children.length) return;
    group.scale.setScalar(scale);
    const box = new THREE.Box3().setFromObject(group), c = box.getCenter(new THREE.Vector3());
    group.position.set(x - c.x, y - box.min.y, z - c.z);
    group.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; } });
    root.add(group);
  };
  const g = (s) => `obj_dresser_${s}`;
  put([g('goggles'), g('goggle_lens_0'), g('goggle_lens_2'), g('goggle_strap'), g('swimcap'), g('towel'), g('towel_fold')], [0.245, 1.35, 0.06], 0.72);
  put([g('glove_L'), g('glove_R'), g('handwrap_1'), g('handwrap_2')], [0.245, 0.70, 0.05], 0.8);
  put([g('shoe_upper_L'), g('shoe_upper_R')], [0.245, 0.08, 0.08]);
  put([g('bib'), g('bib_pin001'), g('bib_pin')], [-0.24, 1.0, -0.215], 1, Math.PI / 2, Math.PI);   // pinned to the back panel
  put([g('medal'), g('medal_relief'), g('ribbon_0'), g('ribbon_1')], [-0.24, 1.35, -0.205], 1, Math.PI / 2); // hung above it

  const lamp = new THREE.PointLight(0xffc38a, 0, 1.6, 2);
  lamp.position.set(0, 1.55, 0.36);
  root.add(lamp);

  return (u) => {
    for (const d of doors) d.pivot.rotation.y = d.sign * u * 1.9;
    lamp.intensity = 0.9 * u;
  };
}
