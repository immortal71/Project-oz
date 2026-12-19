# Duet branch review and room merge (v23)

Review of every `duet/*` branch against the room rules (modern student room, about 20-year-old young man in casual clothes, real titled books, premium game-real look; kept as they are: old chair with the hoodie, navy backpack, telescope, whiteboard).

Live viewer version with these changes: `1797579702-4432` (previous: `1797423732-5cd6`).

## Already in portfolio-3d (nothing new on the branch)
bed, chess, figure, laptop-bag, laptop-screen, lighting-refs, notes, room-details.

## Used in the room
| Branch | What | Why |
|---|---|---|
| `duet/laptop-bag-2` | `laptop_bag.glb` replaces the live viewer's `w2_duffel.glb` | It is the same navy backpack the room already shows (from `duet/laptop-bag`), now 549 KB instead of 2.7 MB. Same size, same spot, same look in the renders. |
| `duet/hero-props` (laptop only) | `laptop_body.glb` replaces the live viewer's `laptop.glb` | Rounded, bevelled base and lid, smudges in the aluminium. Node names are the same, so the 4K screen texture still works. The change is subtle at room distance and the file is 400 KB larger. |

## Rejected for the room
| Branch / file | Why |
|---|---|
| `duet/bed-lite` | Tested in the room: it comes in turned 90 degrees, is a 1.7 m double that runs past the room edge, and breaks the bed's baked lightmap (a black, noisy patch on the wall). It is also hotel-neat; the live "Messy bed" reads more like a student's room. |
| `duet/hero-props` desk lamp | Brass swing-arm lamp, an older style than the room's modern LED task lamp. |
| `duet/hero-props` mug, phone, mouse | The live room already has better modern versions (`w2_mug`, `w2_phone`, `w2_mouse`); the new mouse is a plain deformed sphere. |

## Held for the website stage (not room work)
`duet/fonts`, `duet/progress`, `duet/sections`, `duet/ui-spec`, `duet/site-integration`. These are the site layer (fonts, explored counter, click map, info box, hero loading). The owner asked to finish the room first. Note: `site-integration` builds the older room from `web/src/room.js`, not the live viewer, so it needs reworking before it can show this room.

## Renders
Same cameras, software WebGL, live viewer build. `renders/before/` is `1797423732-5cd6`, `renders/after/` is `1797579702-4432`. `renders/compare.jpg` puts them side by side (backpack, laptop).
