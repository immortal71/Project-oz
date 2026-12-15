# Bed candidates

Goal: photoreal modern double bed (about 1.4 x 2.0 m), simple oak or upholstered low frame,
rumpled duvet with real folds, visible weave, two pillows, a throw. Sage / oat / white.
Under ~50k triangles. Licence must be CC0, CC BY or royalty-free that allows a public website.

Checked on 15 Dec 2026. Sketchfab, Poly Haven, ambientCG, BlenderKit and Fab could not be
reached from the build machine (the network refuses those hosts), and Sketchfab and CGTrader
downloads need a signed-in account anyway. Nothing was bought or downloaded behind a sign-in.

| # | Option | Author | Licence | Tris | Bedding | Verdict |
|---|--------|--------|---------|------|---------|---------|
| 1 | **Built for this project (picked)**: `src/build.py`, cloth-simulated bedding on a modelled oak platform frame | this repo | CC0 (own work) | 36,756 | Duvet with turned-down fold, 2 pillows, waffle throw, fitted sheet | Real cloth folds from a physics sim, weave in every fabric normal map, exact palette and size, reproducible. Weakest part: the weave textures are procedural, so they are more regular than a photo scan. |
| 2 | [Cosy Bed](https://sketchfab.com/3d-models/cosy-bed-575b97005b8f41e6bbc841a86bd0beee) | The Salty Popeye | CC BY 4.0, marked NoAI | 8.6k | Duvet, pillows | Good shape and low tris, but the author says the textures could not be uploaded (mesh only), the page carries a NoAI restriction, and the download needs a Sketchfab sign-in. Not used. |
| 3 | [Modern Double Bed 3D Model MidLowpoly](https://www.cgtrader.com/free-3d-models/furniture/bed/modern-double-bed-3d-model-midlowpoly) | Jfcl | Royalty Free (no AI), free | 12.6k | Pillows, blanket, 4K PBR | Closest ready-made match and ships as GLB, but it needs a CGTrader account to download and the licence has a no-AI clause. Worth a look by hand if the built bed is not wanted. |
| 4 | [Bed](https://sketchfab.com/3d-models/bed-b8c16d4b69f64335b46379b119b102b4) (current `objects/platform_bed`) | rickmaolly | CC BY 4.0 | n/a | Basic | The one the room uses now; reads as cartoonish (flat bedding, no fabric detail). This is what is being replaced. |
| 5 | [Modern Bedroom Asset Pack 2](https://sketchfab.com/3d-models/modern-bedroom-asset-pack-2-4a71a4445fd6440089dd46a8a4fe398b) | Pickle55100 | Royalty free (Sketchfab Store, paid) | 143.7k | Yes | Paid and about three times the triangle budget. Not used. |

Other paid listings seen (Renderhub "cosy double bed with realistic fabric blankets and pillows",
CGTrader "double bed with pillows and blanket modern fabric and wood") look good but cost money,
so they were left out.

## Why build it
The downloadable free options either had no textures, carried a no-AI clause, needed a
sign-in, or blew the triangle budget. The fabric is what makes a bed look real, and a cloth
sim gives true folds (duvet drape at the corners, the turned-down band, pillow puff) that a
sculpted download would only fake. Everything in the GLB is original, so there is no credit
to carry.
