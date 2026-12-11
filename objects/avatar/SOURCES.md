# Avatar sources
- MakeHuman base mesh hm08 (`makehuman/data/3dobjs/base.obj`), macro and face/body shape targets (`targets/*`), high-poly eyes (`eyes/high-poly/*`, `eyes/materials/brown_eye.png`):
  https://github.com/makehumancommunity/makehuman (commit a8bc2d5). Licence: CC0 1.0. No credit required (courtesy credit: "MakeHuman").
- Rig `rig.game_engine.json`, skin weights `weights.game_engine.json`, fingernail/toenail masks `textures/mpfb_fingernails.jpg`, `mpfb_toenails.jpg`:
  https://github.com/makehumancommunity/mpfb2 (src/mpfb/data). Licence: CC0 1.0 (LICENSE.ASSETS.md). No credit required.
- Owner's own photos (refs/face/front_curly_hair.jpg, three_quarter_curly_hair.jpg) projected into the face albedo, used with his permission as the subject.
- Tools (not shipped): mediapipe 0.10.21 face mesh (Apache-2.0, PyPI) for landmark detection; OpenCV (Apache-2.0) for PnP.
- Everything else (hair, clothes, hood, cords, slides, brows, lashes, all generated textures) made in build.py / textures.py.
- Local caches: /home/oz/dl/mh, /home/oz/dl/mpfb2.
