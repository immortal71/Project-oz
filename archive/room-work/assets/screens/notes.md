# Screens pass (crisp monitor + laptop)

Build: /home/agent/work/w_screens (viewer, dist-viewer). Not published.

## Assets (672 KB total)
- monitor_screen_4k.webp: 3840x2160, 297 KB. VS Code-style dark editor (Inter + JetBrains Mono, OFL), file tree, valid three.js TypeScript (`src/code.ts`), training panel with loss/val curves, metrics, LR schedule, terminal (vite dev + training log), status bar. No logos, names or emails. Source: src/tpl.html + src/build.py -> screen.html, rendered with Playwright at deviceScaleFactor 2.
- laptop_screen_4k.webp: 4096x2560, 375 KB. Duet's laptop-screen (origin/duet/laptop-screen screen.html) re-rendered at 2x (was 2048x1280).
- Copy both into web/public/art/.

## Why it was blurry
1. Monitor texture was a 1280x720 JPEG embedded in w2_monitor_arm.glb (material `mon_screen`), sampler with default anisotropy 1.
2. viewer.js: the composer render target `rt` was created at CSS size (innerWidth x innerHeight, 1x) and only resized on a window resize. On any HiDPI screen (DPR 1.5-2) the whole frame rendered at 1x and was upscaled to the canvas. Fixed with one `composer.setSize(...)` call right after creating the composer (now renders at the capped DPR of 1.75, as intended). This costs fill-rate on HiDPI only, which is the existing DPR cap's design.
- Bloom (threshold 0.92, strength 0.12) and the grade pass do not blur; there is no FXAA; MSAA x4 stays.

## screens.js: applyScreens(scene, renderer, { base = 'art/' })
Replaces `mon_screen` and `M_laptop_screen` with a MeshPhysicalMaterial: emissiveMap = 4K texture (sRGB, flipY=false, max anisotropy, trilinear mipmaps), emissiveIntensity 1.55 / 1.4, specularIntensity 0 plus clearcoat 0.7 / 0.35 (roughness 0.04) for a sharp, faint glass reflection with no grey haze, a 10% edge vignette, and an RGB sub-pixel grid that fades in only when one texel covers 2.5 or more screen pixels (no moire at normal distances). Returns the material names it replaced.

## Hook (viewer/viewer.js, see viewer_hook.patch)
```js
import { applyScreens } from '../src/screens.js';
const composer = new EffectComposer(renderer, rt);
composer.setSize(innerWidth, innerHeight);            // new line: rt at the real DPR
if (qs.get('scr') !== '0') applyScreens(scene, renderer); // new line: just before `const clock = new THREE.Clock();` (after the bake)
```
wave2.js `setLaptopScreen(scene)` can stay. applyScreens runs later and overrides it, or you can delete it. `?scr=0` gives the old screens for comparison.

## Renders (renders/, 1440x900 swiftshader at DPR 1, so the HiDPI fix does not show here)
- before/after_story.png (default story cam)
- before/after_monitor.png: `?fy=0&ly=0&cam=-0.35,0.75,1.2,-0.86,1.5,1.12,30` (before = `&scr=0`)
- before/after_laptop.png: `?cam=0.0,0.0,1.55,-0.6,0.9,1.15,24`
