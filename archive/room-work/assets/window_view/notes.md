# window_view: real photo through the window (role: window-view)
Replaces the procedural cartoon village (w2_window_outside_view.glb texture) with a real CC BY photo of the Kathmandu valley
(green hills, dense residential rooftops, monsoon-morning cloud sky). Integrated and verified in /home/agent/work/w_view.

## Files
- kathmandu_valley_view.webp (2400x1600, 583 KB, sRGB) -> copy to web/public/art/kathmandu_valley_view.webp
- windowview.js -> copy to web/src/windowview.js. Exports applyWindowView(scene, roots). Self-contained (three only).
- LICENSE.txt (author/licence/URL; add the attribution line to CREDITS.md)
- render_window.png (window close-up), render_story.png (default story view), both from w_view.

## Hook (wave2.js, 2 lines)
  import { applyWindowView } from './windowview.js';          // top of file, after the THREE import
  applyWindowView(scene, roots);                               // last line inside finishWave2(), after the ambient-lift loop
It must run after finishWave2 has set up the light-pane stencil mask (stencil 1) and after its glass override (it replaces that).

## What it does
- Hides the old backdrop cylinder + ground disc meshes of w2_winView and adds one open cylinder segment (R 9 m, 66 deg arc,
  BackSide, MeshBasicMaterial, stencil Equal 1, depthTest off, renderOrder 2) as a child of roots.w2_winView, so it only shows
  through the opening. R 9 m gives gentle real parallax as the orbit camera moves. Photo horizon placed at 1.5 m (eye height).
  The cylinder runs y -12..16 with clamped UVs (bottom foliage / top cloud rows stretched) so steep hero views never hit void.
- Haze/softening baked at load into a CanvasTexture: blur 1.1 px, saturate 0.92, contrast 0.94, pale blue-grey haze gradient
  peaking at the far valley line (0.30) and fading in sky (0.06) and foreground (0). sRGB colour space set on the texture.
- Brightness gain 1.3 (colour multiplier) pre-compensates the AgX grade (exposure 0.9) so the sky reads as daylight, not grey;
  ?wvb=<n> overrides, ?wv=0 keeps the old backdrop (A/B).
- Glass: the old 4 stacked sheets at opacity 0.12 gave a milky/green veil. Now MeshPhysicalMaterial near-clear
  (opacity 0.035, roughness 0.04, clearcoat 1, envMapIntensity 2.2, ior 1.52): clear with faint environment reflections.
  Spacer, frame, curtain untouched.

## Weak / honest
- Vantage is elevated (taken from a hillside cable car), so the city sits a bit below eye level: reads as a hillside room on
  the valley edge (e.g. Kirtipur/Chandragiri side). No snow peaks: the CC BY/CC0 Himalaya-from-Kathmandu photos on Commons
  were either CC BY-SA or too hazy/small.
- Sky is monsoon-cloudy (bright, soft) rather than clear morning blue; it matches the soft daylight rig.
- Faint glass reflections depend on scene.environment; with a very dark env they become invisible (glass then just clear).
- Single photo layer (no separate near/far layers), so parallax is that of one 9 m distant shell.
