# Bike on wheel-on trainer: notes

- Triangles: 35,840 total (budget 40k). Rear wheel 10.9k (incl. 11-28 cassette), front wheel 7.6k, trainer 3.7k,
  frame 2.7k, towel 2.5k, crank 2.2k, rest < 1.5k each.
- Textures: all <= 1024 px (tyre 1024x512, chain 1024x128, bar tape 512), packed into bike.glb.
- Geometry: 56 cm road frame, 73.5 deg seat / 73 deg head angle, wheelbase 0.987 m, 700x25c (0.672 m dia),
  overall length ~1.66 m. Trainer lifts the rear tyre 35 mm; the riser block top is 35 mm, so the bike is level.
  The rear QR skewer nuts sit in the trainer cups; the resistance roller is exactly tangent to the rear tyre;
  the front tyre touches the riser rib tops at z = 0.035. Origin: footprint centre on the floor (z = 0).
- Spinning parts: obj_bike_wheel_front / obj_bike_wheel_rear (origins at hub centres). The axle is Blender's Y axis,
  which the Y-up glTF export turns into the Z axis, so in three.js spin them with rotation.z, obj_bike_crank (origin at BB axle; chainrings, arms and pedals).
  The chain (obj_bike_chain) is a static strip with an alpha link texture; scroll its UV u-offset to fake motion.
  Pedals rotate with the crank (they don't stay level).

## Self-critique
Pass 1 (first render):
1. Everything washed out grey/white: the shared renderer scales lights by bbox size squared, so a 1.7 m prop
   is about 5x over-exposed. Fixed with exposure -2.2 in my copy of the scene setup (renderer file unchanged).
2. Side preview floor used the default material: gave it the same brown floor material.
3. Bike raised by a riser offset meant the trainer feet floated 0.9 mm: moved the riser ribs instead.
Pass 2 (second render, the final previews):
1. Towel reads too light/pale and too stiff (analytic drape, not a cloth sim). Not fixed (deadline).
2. Trainer A-frame legs are thin and look a little spindly/abstract next to the real Kinetic/Tacx shape.
3. Derailleurs and brake calipers are boxy stand-ins; fine at room distance, weak in close-up.

## Still weak (honest)
- Rear derailleur, front derailleur and rim brake calipers are simplified blocks.
- Towel drape is procedural, so it doesn't fold like real cloth.
- Cog/chainring teeth are a ridge, not real teeth; the chain is a textured strip, not real links.
- Saddle shape is a deformed sphere: decent silhouette, generic up close.
