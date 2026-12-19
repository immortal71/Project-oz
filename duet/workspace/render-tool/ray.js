(() => { const R = window.__room; const out = []; const rc = new R.T.Ray(); const v = new R.T.V2();
 const W = innerWidth, H = innerHeight; const f=a=>a?a.toArray().map(x=>x.toFixed(3)).join(','):'';
 for (const [x, y] of window.__pts) { v.set(x / W * 2 - 1, -(y / H) * 2 + 1); rc.setFromCamera(v, R.camera);
  const hits = rc.intersectObjects(R.scene.children, true).filter(h => h.object.visible).slice(0, 3);
  out.push(`(${x},${y}): ` + hits.map(h => { const o = h.object; const path = []; let p = o; while (p && p !== R.scene) { if (p.name) path.unshift(p.name); p = p.parent; } const m=Array.isArray(o.material)?o.material[0]:o.material;
   return `${path.slice(-3).join('/')}[${m.name}] p=${f(h.point)} uv=${f(h.uv)} uv1=${f(h.uv1)} map=${m.map?m.map.image&&m.map.image.width:''} lm=${m.lightMap?(m.lightMap.image&&m.lightMap.image.width)+'ch'+m.lightMap.channel:''} ao=${m.aoMap?'y':''} type=${m.type}`; }).join(' || ')); }
 return out.join('\n'); })()
