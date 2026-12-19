import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
const [,, w, h, mob] = process.argv;
const b = await chromium.launch({ args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] });
const ctx = await b.newContext({ viewport:{width:+w,height:+h}, deviceScaleFactor: mob==='m'?3:1, isMobile: mob==='m', hasTouch: mob==='m' });
const p = await ctx.newPage();
await p.goto('http://127.0.0.1:5197/', { waitUntil:'load' });
await p.waitForFunction(()=>window.__room, null, {timeout:600000});
await p.waitForTimeout(2000);
const measure = () => p.evaluate(()=>new Promise(res=>{ const r=window.__room.renderer; r.info.autoReset=false; r.info.reset(); let n=0; const f=()=>{ if(++n<15){ requestAnimationFrame(f);} else res({calls:Math.round(r.info.render.calls/15), tris:Math.round(r.info.render.triangles/15)}); }; requestAnimationFrame(f); }));
const exps = {
 baseline: `1`,
 night_shadows_off: `window.__room.scene.traverse(o=>{ if(o.isLight && o.intensity===0 && o.castShadow){ o.castShadow=false; } })`,
 plus_bag_hidden: `window.__room.scene.getObjectByName('place_bag').visible=false`,
 plus_bike_hidden: `window.__room.scene.getObjectByName('place_bike').visible=false`,
 plus_contact_shadow_off: `window.__room.scene.traverse(o=>{ if(o.isDirectionalLight && o.intensity===0.8 && o.castShadow){ o.castShadow=false; } })`,
};
const out = {};
for (const [name, code] of Object.entries(exps)) {
  // cumulative: each experiment adds to the previous state
  await p.evaluate(code);
  await p.waitForTimeout(1500);
  out[name] = await measure();
  console.log(name, JSON.stringify(out[name]));
}
// draw-call check for the scene's visible caster count
console.log(await p.evaluate(()=>{ let c=0,t=0; window.__room.scene.traverse(o=>{ if(o.isMesh && o.visible && o.castShadow){c++;} }); return 'visible casters '+c; }));
await b.close();
