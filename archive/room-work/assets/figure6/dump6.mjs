import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'fs';
const b = await chromium.launch({ args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport:{width:320,height:200} });
await p.goto(process.argv[2]);
await p.waitForFunction(()=>window.__v, null, {timeout:120000});
await p.waitForTimeout(8000);
const obj = await p.evaluate(()=>{ const {scene,THREE}=window.__v; let s='', vo=1; const v=new THREE.Vector3();
 scene.traverse(o=>{ if(!o.isMesh||!o.visible||o.isSkinnedMesh) return; let r=o; const names=[]; while(r){names.push(r.name); r=r.parent;}
  const n=names.join('/'); const m=n.match(/(laptop|mug|mouse|task_chair|desk_modern|monitor|notepad|notes|phone)/i); if(!m) return;
  const g=o.geometry; const pos=g.attributes.position; if(!pos) return; o.updateWorldMatrix(true,false);
  s+=`o ${m[1]}_${o.name.replace(/\W/g,'_')}\n`;
  for(let i=0;i<pos.count;i++){ v.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld); s+=`v ${v.x.toFixed(4)} ${(-v.z).toFixed(4)} ${v.y.toFixed(4)}\n`; }
  const idx=g.index; const nt=idx?idx.count:pos.count;
  for(let i=0;i<nt;i+=3){ const a=idx?idx.getX(i):i, b2=idx?idx.getX(i+1):i+1, c=idx?idx.getX(i+2):i+2; s+=`f ${a+vo} ${b2+vo} ${c+vo}\n`; }
  vo+=pos.count; });
 return s; });
fs.writeFileSync(process.argv[3], obj); console.log(obj.length);
await b.close();
