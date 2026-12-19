// v24 polish: chair. Loaded after tweaks.js.
const ready = () => new Promise(r => window.__room ? r(window.__room) : addEventListener('room-ready', () => r(window.__room), { once: true }));
const R = await ready();
const { params } = R;
const log = (...a) => console.warn('polish', ...a);
const fix = (name, f) => { try { f(); log('ok', name); } catch (e) { log('FAIL', name, e && e.message); } };

// v24: seat tilt (now off by default: v24b lowered his hips onto a level seat instead). He leans forward with his thighs sloping down to the knees, but the seat cushion was flat,
// so his thighs sank into its front edge while the back of the cushion sat open behind him, which read as
// perching on the tip. Like a task chair's forward-tilt lock, the seat (cushion and its pan) now tips forward
// a few degrees about a hinge under his seat bones; the base, gas lift, backrest and the grey hoodie stay put
// and his body is not moved. ?ctilt= degrees, ?cpz= hinge z, ?cdy= seat lift (m), ?ctilt=0 turns it off.
fix('chair seat tilt', () => {
  const TH = window.__v && window.__v.THREE; if (!TH) throw new Error('THREE missing');
  const chair = R.objs.w2_chair; if (!chair) throw new Error('chair missing');
  const num = (k, d) => { const v = params.get(k); return v === null ? d : Number(v); };
  chair.updateMatrixWorld(true);
  const parts = [];
  chair.traverse(o => { if (o.isMesh && /M_fabric_charcoal|M_nylon_black/.test(o.material && o.material.name)) parts.push(o); });
  if (!parts.length) throw new Error('seat meshes missing');
  for (const m of parts) {
    m.geometry = m.geometry.clone();
    // read through the attribute (it may be interleaved or quantized), never its raw array
    const P = m.geometry.attributes.position, O = new Float32Array(P.count * 3);
    for (let i = 0; i < P.count; i++) { O[3 * i] = P.getX(i); O[3 * i + 1] = P.getY(i); O[3 * i + 2] = P.getZ(i); }
    m.userData.seatOrig = O;
  }
  const set = (deg, pz, dy) => {
    const a = deg * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), Y0 = 0.47, v = new TH.Vector3();
    for (const m of parts) {
      const P = m.geometry.attributes.position, O = m.userData.seatOrig, W = m.matrixWorld, Wi = W.clone().invert();
      for (let i = 0; i < P.count; i++) {
        v.set(O[3 * i], O[3 * i + 1], O[3 * i + 2]).applyMatrix4(W);
        // seat band only: above the gas lift, below the backrest, in front of the backrest
        const wy = 1 - Math.min(1, Math.max(0, (v.y - 0.53) / 0.05)) ;
        const wl = Math.min(1, Math.max(0, (v.y - 0.33) / 0.04));
        const wz = Math.min(1, Math.max(0, (-0.53 - v.z) / 0.04));
        const w = wy * wl * wz;
        if (w > 0) {
          const ry = v.y - Y0, rz = v.z - pz;
          // positive deg drops the front (toward the desk, -z)
          const ny = Y0 + ry * c + rz * s, nz = pz - ry * s + rz * c;
          v.y += (ny + dy - v.y) * w; v.z += (nz - v.z) * w;
        }
        v.applyMatrix4(Wi); P.setXYZ(i, v.x, v.y, v.z);
      }
      P.needsUpdate = true; m.geometry.computeVertexNormals(); m.geometry.computeBoundingSphere(); m.geometry.computeBoundingBox();
    }
  };
  window.__seatTilt = set;
  // v24b: he now sits lower and back on a level seat; the chair (with the hoodie on it) slides 1 cm toward the desk
  // so the backrest is a little closer behind him. ?cz= metres.
  const cz = num('cz', -0.01);
  if (cz) for (const k of ['w2_chair', 'w2_hoodie']) { const o = R.objs[k]; if (o) o.position.z += cz; }
  chair.updateMatrixWorld(true);
  const deg = num('ctilt', 0);
  if (deg !== 0) set(deg, num('cpz', -0.74), num('cdy', 0));
});
