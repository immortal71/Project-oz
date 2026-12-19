(() => { const R = window.__room, v = new R.T.Vec3(), out = []; R.scene.updateMatrixWorld(true);
const key = new Map(); for (const [k, g] of Object.entries(R.objs)) g.traverse(o => key.set(o, k));
R.scene.traverse(o => { if (!o.isMesh) return; const path = []; let p = o; while (p && p !== R.scene) { if (p.name) path.unshift(p.name); p = p.parent; }
 const m = Array.isArray(o.material) ? o.material.map(x => x.name).join('+') : o.material?.name;
 const bb = new (o.geometry.boundingBox ? Object : Object)(); o.geometry.computeBoundingBox(); const s = o.geometry.boundingBox.getSize(new R.T.Vec3()).multiply(o.getWorldScale(new R.T.Vec3()));
 out.push(`${key.get(o) || '-'} | ${path.join('/')} | ${o.geometry.type} | mat=${m} | map=${(Array.isArray(o.material)?o.material[0]:o.material)?.map?.image?.src?.split('/').pop()?.slice(0,40) || ''} | pos=${o.getWorldPosition(v).toArray().map(x => x.toFixed(3)).join(',')} | size=${s.toArray().map(x => x.toFixed(3)).join(',')} | vis=${o.visible}`); });
return out.join('\n'); })()
