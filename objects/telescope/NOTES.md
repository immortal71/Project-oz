# Telescope notes
- Triangles: 12,672 (tube 7,632 + mount/tripod 5,040), budget 15k.
- Textures: none (procedural noise for roughness and paint scuffs; GLB gets flat PBR values, Cycles gets the noise).
- Objects: obj_telescope_mount (origin floor centre) and obj_telescope_tube (child of the mount, origin = altitude pivot at z=1.20 m, tube axis = local +Y). Default aim is stored as the tube's rotation (X=24 deg, Z=-8 deg) so the web can re-aim it; everything else is applied.
- Materials: M_telescope_paint (gloss white 0.80 albedo, noise roughness 0.09-0.23, sparse grey scuffs), _anodised (metal, rough 0.38), _alu (tripod legs), _chrome (eyepiece barrel, screws), _rubber, _plastic, _flock, _lens (transmission, IOR 1.52, faint green tint, thin film 380 nm / IOR 1.38 for coated reflection in Cycles).
## Self-critique
Pass 1 (pass1/): finder eyepiece floating 4 cm behind the finder tube; tray and leg collars read light grey instead of black plastic; tray faces smoothed oddly on the 3-sided shape.
Pass 2: eyepiece reattached, plastic darkened (0.03) and roughened (0.62), tray flat shaded. Tray still reads greyish under the bright preview floor bounce.
## Still weak
- Accessory tray is a plain triangle; real ones have moulded eyepiece wells and ribs.
- Paint scuffs barely visible; no fingerprints/dust; lens coating only shows in Cycles (glTF has no thin film).
- Dew shield hollow is faked with a dark inner cylinder; legs are single round tubes, no twin-leg or bracing struts.
