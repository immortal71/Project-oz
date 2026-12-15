# Lighting references for the 3D room

Target: a modern student bedroom at golden hour or early evening. Warm desk lamp
(about 3000K) against cool blue window light, lit like a real photo or a
game-real interior (GTA V / VI, The Last of Us Part II), not stylised.

Every link below was opened and checked to load on 15 December 2026. Images are
linked, not copied into this repo. See `LICENSE.txt` for who owns what.

## The rules to copy (summary)

1. **Two colour temperatures, one dominant.** Warm practical (2700 to 3000K desk
   or bedside lamp) as the key inside, cool sky or window (6500K and up, blue at
   dusk) as fill. Never neutral white everywhere. Refs 2, 7, 11, G5.
2. **Expose for the window, let the room fall off.** Keep the sky blue or orange
   instead of blown white, and let corners and the far wall go dark. Light pools
   around its source with fast inverse-square falloff; do not flood the room with
   ambient fill. Refs 2, 4, 6, 8, G1.
3. **One hard, directional sun shape at golden hour.** A low sun patch, slit or
   blind pattern across the wall, bed and floor sells "late afternoon" more than
   any colour grade. Refs 1, 3, 9, 10.
4. **Warm bounce and soft contact shadows ground everything.** Light off an oak
   floor or oat walls warms the undersides of objects; tight, soft shadows (AO)
   under the bed, desk legs, chair and objects on the desk stop things floating.
   Refs 10, 12, G1.
5. **Let materials carry the light.** Sheer curtains glow and diffuse, dusty air
   shows shafts, rumpled bedding and wood catch soft specular from the window.
   Small detail in the light, not more light. Refs 5, 8, G2, G3.

## Real photos (12)

All photos are on Unsplash and free to use under the Unsplash License, except
ref 11, which is Unsplash+ (paid licence, watermarked preview, reference only).

1. [Bed with yellow comforter by an arched window](https://unsplash.com/photos/a-bed-with-a-yellow-comforter-and-a-window-DoTKoAC5hqg)
   by Matthieu Lemarchal. Low golden sun rakes in from the left, so the hard warm
   patch on the wall and duvet sits right next to wall that falls almost to black:
   strong key direction and contrast.
2. [Desk with lamp under a sash window at dusk](https://unsplash.com/photos/a-window-with-a-lamp-and-a-table-with-objects-on-it-2aeqJ5sLO-0)
   by Annie Spratt. The hero reference: a warm anglepoise pool on the desk, deep
   blue sky in the window, and the room around it left dark; the window is exposed
   so the blue holds.
3. [Dorm room, University of Mary](https://unsplash.com/photos/a-dimly-lit-room-with-a-bed-and-a-window-s1-kUQN1RCU)
   by Josh Applegate. A real dorm: a thin hard stripe of low sun on painted block
   wall while the rest is lit only by soft skylight, so one sharp shape reads as
   time of day.
4. [Unmade bed in a dark, quiet bedroom](https://unsplash.com/photos/an-unmade-bed-in-a-dark-quiet-bedroom-Mb1cVr467w4)
   by Allen Y. The cool side on its own: blue-hour window light only, soft
   falloff across the bed, window the brightest thing in frame. Use it to tune
   the cool fill before the lamp goes on.
5. [Bed near a task lamp](https://unsplash.com/photos/photo-of-bed-near-task-lamp-nb04de6m0rM)
   by Alexander Possingham. An IKEA-type student room lit by an overcast window
   with the lamp off; slightly underexposed, and the bedding folds read through
   soft side light alone.
6. [A lamp on in a dark room](https://unsplash.com/photos/a-lamp-that-is-on-in-a-dark-room-iI4NxWQNWzo)
   by Alexander Voronov. One shaded lamp: the shade glows, a bright scallop forms
   on the wall, and light falls off fast with a soft bounce into the corner. A
   good target for the desk lamp's falloff.
7. [Desk with a lamp and pictures on the wall](https://unsplash.com/photos/a-desk-with-a-lamp-and-pictures-on-the-wall-G7Ta6kIv6qU)
   by Josh Sorenson. Modern desk with pegboards: small warm practicals wash the
   wall from the right and below against cooler ambient from the left.
8. [Lamp on a table with an ocean view at sunset](https://unsplash.com/photos/lamp-on-table-with-ocean-view-at-sunset-QStrN6Pr4wM)
   by Ruben Aster. The window is exposed so the sky keeps its colour (warm
   horizon, cool sea) and the interior sits a stop or more darker, with window
   specular on the wooden desk.
9. [Sunlight inside on a bed](https://unsplash.com/photos/sunlight-inside-bed-l6BenhrIc2w)
   by Becca Schultz. Low sun through blinds throws a hard slatted pattern across
   the wall and duvet while everything else gets soft fill; a cheap, strong
   golden-hour cue.
10. [Bedroom with bed, dresser and window](https://unsplash.com/photos/a-bedroom-with-a-bed-dresser-and-a-window-r8i3RwrVcRk)
    by Clay Banks. Real-estate late afternoon: sun patches on an oak floor bounce
    warm light up onto oat walls, with soft contact shadows under the bench and
    bed. Closest match to our palette.
11. [Bed next to a window at night](https://unsplash.com/photos/a-bed-sitting-in-a-bedroom-next-to-a-window-jFgna8YHJpM)
    by Clay Banks (Unsplash+). Warm bedside lamp inside, deep blue night in the
    window, framed by the dark window edge: the exact warm-in, cool-out contrast
    we want.
12. [Modern desk setup with computer and console](https://unsplash.com/photos/a-modern-desk-setup-with-computer-and-gaming-console-xOrvkr1xWS8)
    by Matúš Gocman. A modern student desk (walnut top, mesh chair) in soft
    daylight through a curtain from the right, with soft contact shadows. Our
    daytime baseline, not an evening shot.

## Game screenshots (5)

From official sources only: Naughty Dog's Photo Mode guide on the PlayStation
Blog, and Rockstar's official GTA VI screenshot gallery.

Article for G1 to G3:
[Naughty Dog's guide to The Last of Us Part II's Photo Mode](https://blog.playstation.com/2020/10/27/naughty-dogs-guide-to-the-last-of-us-part-iis-photo-mode/).
The team says its cinematography "tries to obey the behavior of real world
lensing and light", which is the look we are after.

- **G1.** [TLOU Part II, interior by a curtained window](https://live.staticflickr.com/65535/50533919867_912f9d23f4_k.jpg)
  (Photo Mode shot by John Sweeney, Naughty Dog). Sheer curtains turn a big
  window into a soft key from the right, a bright pool lands on the wooden floor,
  the fireplace side drops into deep shadow, and contact shadows at the feet
  ground the figure.
- **G2.** [TLOU Part II, Ellie behind a translucent curtain](https://live.staticflickr.com/65535/50533038418_b84cf6d025_k.jpg)
  (John Sweeney, Naughty Dog). Soft window light through fabric gives warm skin
  against a dark background; shows how much curtain transmission adds.
- **G3.** [TLOU Part II, Abby backlit by bent blinds](https://live.staticflickr.com/65535/50533038868_fa489efa4a_k.jpg)
  (John Sweeney, Naughty Dog). Light shafts through dusty air, a warm rim on hair
  and shoulder, and the face left in shadow; backlight plus haze at low cost.
- **G4.** [GTA VI, "Jason and Lucia 18" (bar interior at night)](https://www.rockstargames.com/VI/media/screenshots)
  (Rockstar Games, official gallery; open the image of that name). Many small
  warm practicals (string bulbs, lampshades) set against cool and magenta neon;
  every light source is visible and motivated, and faces get warm key with
  coloured rim. Shows how practicals, not one big fill, make a room feel real.
- **G5.** [GTA VI, "Jason and Lucia 15" (shop interior)](https://www.rockstargames.com/VI/media/screenshots)
  (Rockstar Games, official gallery). Cool overhead fluorescent against warm
  daylight spilling in from the street, coloured bounce off the painted walls,
  and solid contact shadows under the figures. Checked at gallery size only.

## How to use this in the scene

- Start from ref 4 (cool only), add the lamp until it looks like ref 2, then
  check the floor and wall bounce against ref 10.
- For a golden-hour variant, add one hard sun shape like refs 1, 3 or 9 and
  dial the lamp down.
- If the render looks flat, remove fill light before adding any new light.
