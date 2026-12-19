# Character Artist verdict (2026-12-16)

**Score: 5/10** for the character. The room around him reads AAA; he reads as a mid-2010s game NPC. From the back (v19_story, back.png) he passes at a glance. From the side (side.png) he looks about 28, gym-built, in a velvet polo, perched on the seat edge.

**Joe:** `committee/inbox/character/` is **empty**, so Joe cannot be judged. **Ship the live figure (v19) for now.** Swap to Joe only after he passes gates 1-5 below on the same three camera angles (story, back, side). I will not approve a figure I have not seen in the room.

## Ranked fixes

1. **Hair is a helmet.** *back.png and v19_story head:* one dark shell with a single specular sheen and no strands. The nape ends in a hard horizontal cut and the hair sits on the skull like a cap.
   *Fix:* use strand cards or a hair-card groom: at least 3 alpha-card layers, anisotropic spec, root-to-tip value shift. The nape should fade over 1-1.5 cm into skin, not cut off. Joe already has real hair, so the gate is that the nape and the temples on the side view show broken edges.
   **CHARACTER** · M · **BLOCKER**

2. **Apparent age is about 28, not 20.** *side.png face:* moustache and stubble shadow, a deep nasolabial line, a heavy mature jaw, and a thick neck (neck width about 0.9x head depth).
   *Fix:* no facial hair, or very faint stubble at most. Soften the jaw angle and reduce the masseter. Neck width about 0.75x head depth. Fuller cheek fat pad. Test: 3 of 3 committee members guess 18-22 from the side.
   **CHARACTER** · M (Joe) / L (live) · **BLOCKER**

3. **Gym-model proportions.** *side.png:* the deltoid and biceps fill the sleeve, the trapezius slopes like a bodybuilder's, and the upper arm is about 1.15x forearm girth. In back.png the shoulders are about 2.4x head width.
   *Fix:* slim student build. Shoulders 2.0-2.2x head width, and reduce arm girth about 15%. Joe's tee should hang off the shoulder seam, not shrink-wrap it.
   **CHARACTER** · S-M · **BLOCKER**

4. **Plastic skin.** *v19_story neck and forearm, side.png ear:* a uniform orange-tan albedo with no subsurface scattering (SSS), no redness at the ears, knuckles or nose, and a waxy ear rim. The neck is a flat cylinder with no sternocleidomastoid.
   *Fix:* skin material with transmission/SSS (or wrap lighting) and a red-tinted SSS colour. Add a detail normal map for pores and a roughness map with oilier T-zone and nose. Add an ear backlight translucency check.
   **CHARACTER** · M · **BLOCKER**

5. **Seated pose is perched and stiff.** *side.png:* the pelvis sits on the front third of the seat with about 12 cm of gap to the backrest. The spine is ramrod vertical and both arms are near-locked straight out. *v19_story:* the left-hand fingers hover above the keys.
   *Fix:* pelvis back to the rear half of the seat and the lumbar touching or nearly touching the backrest. Spine 8-12° forward slouch with a slight thoracic curve. Elbows bent 90-110° and close to the ribs. Forearms rest on the desk edge, wrists 0-15° extended. Fingertips touch the keycaps (0 mm gap). Right palm on the mouse. Head 10-15° down toward the laptop.
   **CHARACTER** (rig) + **ROOM** (chair Z position, keeping the draped hoodie) · M · **BLOCKER**

6. **Fabric reads as velour, and the cut reads older.** *All renders:* the polo has a fuzzy noise texture and no folds at the lower back, armpit or elbow. The hem doesn't bunch when seated. A polo also reads office-worker, not student. Joe's oat tee is the right call.
   *Fix:* cotton jersey normal map with a visible knit at about 1 mm. Add compression folds at the lower back and waist where he sits, plus sleeve folds, and slack at the hem. Jeans need knee and hip bunching (side.png thighs are currently smooth tubes).
   **CHARACTER** · M · not a blocker alone

7. **Ears and hairline.** *backhead crop:* the ears are flat, low-detail discs set slightly too far back. There is no hairline transition at the temples.
   *Fix:* the helix/antihelix should show in silhouette. Put the ear top at brow level. Add a peach-fuzz alpha band at the hairline.
   **CHARACTER** · S · not a blocker

8. **Footwear and contact.** *side.png:* the tan shoes look like work boots, and the feet are hidden behind the backpack and tripod.
   *Fix:* swap to low trainers, which should match the sneakers by the bed (side.png, bottom-left). Plant the feet flat with the soles on the rug, no floating or intersection.
   **CHARACTER** · S · not a blocker

## Gate for swapping in Joe

Joe ships when all of these hold in story, back and side renders inside the room:
- fixes 1-5 pass;
- no clipping at the chair, desk or hoodie;
- the hands visibly touch the keys and mouse;
- he holds 60 fps on the live viewer.

Joe must fix **pose and contact (5)** first. A CG face with real hair is wasted if he floats above the seat or hovers his fingers. After that, check age (2) on the side view.
