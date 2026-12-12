// npm run assets : copy objects/*/*.glb -> public/models, compress (webp textures, meshopt geometry).
// Node names are kept intact (no join/flatten/instance) because the site animates named parts.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OBJ = path.resolve(WEB, '../objects');
const OUT = path.join(WEB, 'public/models');
const DATA = path.join(WEB, 'public/data');
fs.mkdirSync(OUT, { recursive: true });
fs.mkdirSync(DATA, { recursive: true });

const SKIP = new Set(['avatar_rest.glb']);
const BIG = new Set(['avatar.glb', 'laptop.glb']); // 2048 textures (face, lid stickers + screen)
// run the CLI's JS entry with node: the node_modules/.bin shim cannot be spawned directly on Windows
const cli = path.join(WEB, 'node_modules/@gltf-transform/cli/bin/cli.js');

let total = 0;
const rows = [];
const sizes = {};
for (const dir of fs.readdirSync(OBJ).sort()) {
  const d = path.join(OBJ, dir);
  if (!fs.statSync(d).isDirectory()) continue;
  for (const f of fs.readdirSync(d)) {
    if (f.endsWith('.json') && !f.startsWith('atlas') && !f.startsWith('tri')) {
      fs.copyFileSync(path.join(d, f), path.join(DATA, `${dir}__${f}`));
    }
    if (!f.endsWith('.glb') || SKIP.has(f)) continue;
    const src = path.join(d, f);
    const dst = path.join(OUT, f);
    const args = ['optimize', src, dst,
      '--compress', 'meshopt',
      '--texture-compress', 'webp',
      '--texture-size', BIG.has(f) ? '2048' : '1024',
      '--join', 'false', '--flatten', 'false', '--instance', 'false',
      '--palette', 'false', '--simplify', 'false', '--prune', 'true'];
    try {
      execFileSync(process.execPath, [cli, ...args], { stdio: 'pipe' });
    } catch (e) {
      console.warn(`optimize failed for ${f}, copying raw:`, String(e.stderr || e).slice(0, 300));
      fs.copyFileSync(src, dst);
    }
    fs.writeFileSync(`${dst}.txt`, fs.readFileSync(dst).toString('base64')); // viewer/viewer.js loads this form
    const a = fs.statSync(src).size, b = fs.statSync(dst).size;
    total += b;
    sizes[f] = b;
    rows.push(`${f.padEnd(22)} ${(a / 1e6).toFixed(2).padStart(6)} MB -> ${(b / 1e6).toFixed(2).padStart(6)} MB`);
  }
}
console.log(rows.join('\n'));
console.log(`TOTAL models: ${(total / 1e6).toFixed(2)} MB (budget 25 MB)`);
fs.writeFileSync(path.join(DATA, 'manifest.json'), JSON.stringify({ built: new Date().toISOString(), bytes: total, sizes }, null, 1));
if (total > 25e6) { console.error('OVER BUDGET'); process.exitCode = 1; }
