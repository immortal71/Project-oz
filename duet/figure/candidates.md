# Figure candidates (young man, seated at a desk typing)

What I needed: a free download (CC0, CC BY, MIT or similar royalty-free licence that allows serving the GLB on a public website), a man who reads as about 20, casual clothes, rigged or riggable, under about 60k triangles, and hair and skin that hold up in a close-up.

Ranked best first. Tri counts are triangles as downloaded; "after" is what ships in `figure.glb`.

| # | Model | Author | Licence | Tris | Rig | Textures | Verdict |
|---|-------|--------|---------|------|-----|----------|---------|
| 1 (picked) | [Rocketbox Male_Adult_17](https://github.com/microsoft/Microsoft-Rocketbox/tree/master/Assets/Avatars/Adults/Male_Adult_17) | Microsoft (Rocketbox library) | MIT | 7,084 (31,116 after one smoothing pass) | yes, Biped, 80 bones incl. 28 face bones | head 2048 + body 2048: colour, normal, specular | Best of what can be downloaded freely. See notes below. |
| 2 | [Rocketbox Male_Adult_06](https://github.com/microsoft/Microsoft-Rocketbox/tree/master/Assets/Avatars/Adults/Male_Adult_06) | Microsoft | MIT | 7,456 | yes, same rig | 2048 head, body, hair cards | Youngest-looking face of the set (early 20s), red henley, jeans, sneakers. Skin is a good photo texture. Hair is stacked alpha shells: in a close-up you see dark bands where the shells overlap, i.e. the same "helmet" problem as now. |
| 3 | [Rocketbox Male_Adult_04](https://github.com/microsoft/Microsoft-Rocketbox/tree/master/Assets/Avatars/Adults/Male_Adult_04) | Microsoft | MIT | 8,684 | yes, same rig | 2048 head, body, hair cards | Dark curly hair and brown skin, hoodie under a jacket, jeans, sneakers. Hair is one big shell afro that reads as a helmet up close, and the full beard makes him look late 20s. |
| 4 | [Rocketbox Male_Adult_20](https://github.com/microsoft/Microsoft-Rocketbox/tree/master/Assets/Avatars/Adults/Male_Adult_20) | Microsoft | MIT | 7,120 | yes, same rig | 2048 head, body | Brown hoodie and jeans, short hair painted on the scalp (so no helmet), believable skin. Looks 30 to 35, too old. |
| 5 | [Renderpeople free models](https://renderpeople.com/free-3d-model) | Renderpeople | Renderpeople's own licence | rigged: 10 to 15k quads | rigged versions exist | up to 8K | Real photoscans with the best skin of anything here. Not used: the free people are adults in office or business clothes, not a student, and I could not confirm that their licence allows shipping the raw model file to every visitor of a public three.js site. Worth checking their terms if you want to buy one later. |

Also looked at, not usable here:
- Sketchfab, Fab.com and CGTrader free models: every download needs a signed-in account, and my build machine cannot reach Sketchfab at all, so I could not download or check them. Two that came up and might be worth a look from your own account: Sketchfab "CDDE posed reference male scan" (a posed scan, would need retopology to rig) and CGTrader "Young man in bright hoodie ready for rigging 52" by deep3dstudio (I did not check whether it is free).
- MetaHuman: excluded, its licence only allows rendering in Unreal Engine, not three.js.
- MakeHuman / MPFB: CC0 and riggable, but it is the base of the current figure and not a scan.
- Mixamo characters: need an Adobe sign-in, and they are stylised.

## Why number 1

- The face is built from a real photo, so skin has real pores, stubble, and tone variation at desk-camera distance. Under strong close light it gets slightly plasticky (no subsurface scattering in the GLB).
- He wears a cap. The cap covers the one thing every free model gets wrong (hair cards), and the hair at the sides and back is painted on the scalp, so there is no helmet look. A cap at a desk at 2 AM is believable for a student.
- Hooded zip top, jeans and white sneakers. I recoloured the royal blue to navy and the grey panel to oat to fit the room palette, and painted out a made-up brand name on the chest.
- He reads as South Asian, which fits the room's story.

## Honest weak points of number 1

- He looks about 25 to 28, not 20, mostly because of the goatee.
- His mouth rests slightly open (the library's neutral face). The 28 face bones are kept, so the jaw can be closed or animated in three.js.
- The low-poly source (7k tris) was smoothed once to 31k tris. The silhouette is fine at desk distance, but the fingers are a little thick and the ears simple.
- Hands share the body texture, so they are softer than the face in an extreme close-up.
