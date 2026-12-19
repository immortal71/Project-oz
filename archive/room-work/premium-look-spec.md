# Premium look spec: bright daytime student bedroom (three.js r170)

## Lighting
- Pick one clear time of day; dark or evenly lit interiors feel flat and unwelcoming. Aim the sun at the focal point, since viewers look at the brightest area first. https://www.blog.poliigon.com/blog/7-mistakes-in-lighting-archviz
- Let windows and plain walls clip slightly; fear of overexposure is a mistake. Skip artificial lamps in daytime. Same source.
- For interiors a single sky colour or physical sky is easier to control than a full HDRI. Same source. Suggest the exterior with dappled light (tree cards) in front of windows. Same source.
- Bake lighting in Blender (4K, EXR, denoise off) and use flat lighting with soft shadows. Larger light radius gives softer shadows. https://tympanus.net/codrops/2025/04/08/3d-world-in-the-browser-with-blender-and-three-js/
- Bruno Simon shipped with no real lights: baked static shadows as tiny PNGs, plus fake shadow planes for moving objects. https://medium.com/@bruno_simon/bruno-simon-portfolio-case-study-960402cc259b
- If realtime shadows are used: `shadow.radius` >1 blurs edges (not with BasicShadowMap; banding at high values, raise mapSize), `bias` ~0.0001, and `normalBias` cures acne. https://threejs.org/docs/pages/LightShadow.html
- Realtime AO options are SAO or GTAO from the three.js examples; baked AO is preferred. https://discourse.threejs.org/t/achieving-realistic-ambience-in-architectural-three-js-scenes/89753

## Exposure and tone mapping
- Never use "None". ACES is a safe default but adds contrast and shifts hues. AgX is neutral and flatter, and a good grading base. Khronos PBR Neutral suits accurate colour in embedded 3D. Start light intensity near 1, then raise it and watch for clipping. https://discourse.threejs.org/t/tone-mapping-overview/75204

## Palette and materials
- Keep a restrained, warm palette. Bruno Simon fakes light bounce on saturated surfaces so colour feels lit, not flat. https://medium.com/@bruno_simon/bruno-simon-portfolio-case-study-960402cc259b
- Reduce transparency and reflective surfaces; scale textures up so tiling is less visible, and hide repeats by flipping or tiling. https://discourse.threejs.org/t/achieving-realistic-ambience-in-architectural-three-js-scenes/89753 and the Codrops article above.

## Camera and scroll
- Match Blender focal length to three.js FOV, plan the path in Blender, then smooth with lerp/slerp so the camera eases. Adjust the start for narrow mobile screens. https://tympanus.net/codrops/2025/04/08/3d-world-in-the-browser-with-blender-and-three-js/
- Scroll-driven Blender camera path with GSAP: https://tympanus.net/codrops/2026/07/07/building-a-scroll-driven-3d-gallery-using-a-blender-camera-path-with-three-js-and-gsap/

## Small details that signal quality
- Slight randomness in repeated elements, animated reactive details, varied sounds, a proper loader, Draco compression, capped pixel ratio on mobile. https://medium.com/@bruno_simon/bruno-simon-portfolio-case-study-960402cc259b
- Believable prop scale; remove unseen faces and fix flipped normals to avoid light leaks. Codrops article above.

## Cheap-looking mistakes
- Flat even light, no focal point, lamps on in daytime, oversized props, visible tiling and UV seams (denoise left on), unsoftened shadow edges, acne, no tone mapping. Sources above.

## Human figures in ads
- Apple's Mac mini spot used stylised clay figures with deliberately kept imperfections and tactile materials, not photoreal humans. https://fastcompany.com/91597464/how-apple-made-its-charming-claymation-mac-mini-ad
- Implication: a simple, matte, stylised seated figure that matches the room's baked light beats an uncanny realistic one. (Inference; no source covers lighting of figures.)

## Sketchfab search terms (free, modern seated young adult)
1. "seated student low poly"
2. "sitting young man casual rigged"
3. "stylized teenager sitting desk"
(Check CC licence and poly count before use; terms not verified against live results.)
