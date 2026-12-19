import { NodeIO } from '@gltf-transform/core';
import fs from 'fs';
const [src, dir, out] = process.argv.slice(2);
const io = new NodeIO();
const doc = await io.read(src);
const root = doc.getRoot();
const mat = root.listMaterials()[0];
mat.setEmissiveTexture(null).setEmissiveFactor([0,0,0]).setName('M_steel_bottle');
const tex = (f, mime) => doc.createTexture(f).setImage(fs.readFileSync(dir + '/' + f)).setMimeType(mime).setURI(f);
mat.setBaseColorTexture(tex('bottle_base.jpg','image/jpeg'));
const orm = tex('bottle_orm.png','image/png');
mat.setMetallicRoughnessTexture(orm).setOcclusionTexture(orm);
mat.setNormalTexture(tex('bottle_normal.png','image/png'));
for (const t of root.listTextures()) if (!['bottle_base.jpg','bottle_orm.png','bottle_normal.png'].includes(t.getURI())) t.dispose();
// slimmer 1 L proportions: 7.8 cm across, 27 cm tall, base at y=0, metres, Y up
const sx = 0.716, sy = 1.037;
for (const mesh of root.listMeshes()) for (const p of mesh.listPrimitives()) {
  const pos = p.getAttribute('POSITION'); const a = pos.getArray();
  let minY = Infinity; for (let i = 1; i < a.length; i += 3) minY = Math.min(minY, a[i] * sy);
  for (let i = 0; i < a.length; i += 3) { a[i] *= sx; a[i+1] = a[i+1]*sy - minY; a[i+2] *= sx; }
  pos.setArray(a);
  const n = p.getAttribute('NORMAL'); const na = n.getArray();
  for (let i = 0; i < na.length; i += 3) { let x = na[i]/sx, y = na[i+1]/sy, z = na[i+2]/sx; const l = Math.hypot(x,y,z); na[i]=x/l; na[i+1]=y/l; na[i+2]=z/l; }
  n.setArray(na);
}
for (const node of root.listNodes()) node.setName('steel_bottle');
await io.write(out, doc);
const d2 = await io.read(out); const b = d2.getRoot().listMeshes()[0].listPrimitives()[0].getAttribute('POSITION');
console.log('min', b.getMin([]), 'max', b.getMax([]), 'bytes', fs.statSync(out).size);
