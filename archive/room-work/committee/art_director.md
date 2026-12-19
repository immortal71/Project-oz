# Art Director verdict (v19, 2026-12-16)

**Score: 7/10 for the whole frame.** The environment is at 8.5: the light, the palette, the clutter and the Kathmandu window all hold up at AAA-interior standard. The character is at 5, and he is the hero, so he caps the score. Value hierarchy works: the navy shirt and dark jeans are the darkest mass at frame centre, and the desk and screens frame him. But once the eye lands on him, he is the only thing in v19_story.png that reads as a game NPC instead of a person. The new Joe renders (committee/inbox/character/) were empty when I reviewed, so the character notes below are about the live figure and set the bar Joe has to clear.

Not touched (approved): the chair and draped hoodie, the backpack, the telescope, the lighting rig and the room layout. I am also not asking for a grade change, even though the frame has slightly lifted blacks.

## Ranked fixes

1. **Hair and head read as a helmet.** In v19_story.png (head at about x780-860, y270-400) and back.png, the hair is one black shell with a hard specular band, a razor-cut nape edge and no strands at the silhouette. The neck disappears into the collar. **Fix:** use card or strand hair with a soft alpha silhouette (2-4 mm flyaways at the crown and nape), hair roughness ≥0.55 with an anisotropic highlight, a visible neck of about 6-8 cm between the hairline and the collar from behind, and readable ear geometry. Owner: CHARACTER. L. **BLOCKER**

2. **Skin looks like plastic and doesn't match the room's grade.** In v19_story.png, the forearms (x800-970, y560-650) are a uniform, saturated orange-tan with no variation, so the figure looks composited in. **Fix:** use a SSS skin shader with a roughness map (0.45-0.6), drop albedo saturation about 15% so it matches the room's desaturated palette, and add subtle knuckle and elbow redness. Owner: CHARACTER. M. **BLOCKER**

3. **The arms are locked straight like a mannequin's.** In side.png (x690-1080, y90-360), both arms are fully extended, the elbows are straight and the torso is bolt-upright. Nobody types like that. **Fix:** IK the hands to the keys and mouse with elbows at 95-110°, upper arms near vertical, about 10° forward lean and the shoulders dropped. Move the arms only and leave the chair where it is. Owner: CHARACTER. M. **BLOCKER**

4. **The clothing value could kill the hero read.** The navy polo reads as an office or older-man look, so swapping to Joe's oat tee is the right call. But oat (roughly the desk's #D8C8AA) against the light-wood desk and sage wall will lose the figure-ground separation the navy gives today. **Fix:** keep the tee at least 25% darker in luminance than the desktop (a heathered oat or stone, not cream), or add a visible print or seam detail. Verify in the story shot before shipping. Owner: CHARACTER. S. **BLOCKER if the tee merges with the desk.**

5. **A sliver of the telescope tube sits at the right edge of the frame.** In v19_story.png (x1415-1440, y185-245), a white blob is cut by the frame edge and reads as an artifact. **Fix:** yaw the story camera about 1.5° left, or crop 2% off the right. The telescope itself stays as it is. Owner: ROOM. S. Nice-to-have.

6. **There's an empty brass hook above the shelf.** In v19_story.png (x750-770, y40-60) and v19_clock.png (bottom left), the hook has nothing on it and looks like a placement mistake. **Fix:** hang a lanyard with a student ID card or a pair of earphones on it (about 8 cm drop). Owner: ROOM. S. Nice-to-have.

7. **The clock face is washed out.** In v19_clock.png, the numerals are mid-grey on off-white and there's no glass, so it reads as a flat decal. "KATHMANDU quartz" is an invented brand. **Fix:** make the numerals #1A1A1A, add a glass layer (clearcoat 1.0, roughness about 0.05), and use a plain or generic maker mark. Owner: ROOM. S. Nice-to-have.

8. **The whiteboard competes with the hero, and there are two small authenticity details.** It is the brightest and most saturated block in v19_story.png, and its title is cut at the frame edge ("ularisation"). **Fix:** lower ink saturation about 10% and add faint wipe streaks so it sits behind the character in the hierarchy. Change the headline to β̂, and bump the calendar's faint "2026" to about 60% ink. Separately, in v18_room.png, thin vertical lines run from the ceiling to the curtain rod (x≈760 and x≈935, y110-200), and the ceiling has no fixture. Remove the lines and add a simple flush ceiling light mesh with no new light source. Owner: ROOM. S. Nice-to-have.

## Bottom line
The room is done. "Finished" depends on fixes 1-4: if Joe arrives with real hair, a visible neck, matched skin, bent elbows and a tee that stays darker than the desk, the frame reads AAA at a glance. Fixes 5-8 are polish that can ship in the same pass.
