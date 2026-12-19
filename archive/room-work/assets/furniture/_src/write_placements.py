import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from placements import ITEMS, LAMP_LIGHT
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
tri = json.load(open(os.path.join(OUT, '_src', 'tricounts.json')))
names = {'desk': 'obj_desk_modern', 'chair': 'obj_task_chair', 'lamp': 'obj_led_task_lamp', 'shelfA': 'obj_floating_shelf_oak', 'shelfB': 'obj_floating_shelf_oak', 'frame_lorenz': 'obj_frame_lorenz', 'frame_moon': 'obj_frame_moon'}
folders = {}
for k, it in ITEMS.items():
    x, y, z = it['pos']
    e = {'key': k, 'glb': os.path.basename(it['glb']), 'node': names[k], 'triangles': tri[names[k]],
         'web': {'position': [x, z, -y], 'rotation_y_deg': it['rot'], 'scale': 1.0},
         'room_js': {'place_call': f"place('{k}', gltfs.{k}, [{x}, {y}, {z}], {it['rot']})", 'blender_pos': [x, y, z], 'rot_z_deg': it['rot']},
         'replaces_hides': it['replaces']}
    if k == 'lamp':
        e['light'] = {'note': 'LED strip under the head; the glb carries an emissive diffuser only (lights are not exported). Add a RectAreaLight (or SpotLight, 120 deg, aimed straight down) as a child of the lamp root.',
                      'local_blender_pos': list(LAMP_LIGHT['local_pos']), 'local_web_pos': [LAMP_LIGHT['local_pos'][0], LAMP_LIGHT['local_pos'][2], -LAMP_LIGHT['local_pos'][1]],
                      'size_m': list(LAMP_LIGHT['size']), 'facing': 'down, head dips 7 deg toward +X (local)', 'kelvin': LAMP_LIGHT['kelvin'],
                      'replaces_existing_lights': 'main.js lampSpot B(-1.25,1.38,1.18) aimed at B(-0.9,1.2,0.75) can stay as is: it sits ~4 cm from the new head; move it to B(-1.21,1.36,1.14) to match exactly.'}
    if k in ('shelfA', 'shelfB'):
        e['note'] = 'Origin = bottom centre of the back face (touching the wall). Top surface at z = 1.55, the same height the old booksA/booksB were placed at, so the curator\'s books drop straight on. Usable top 0.58 x 0.20 m.'
    if k == 'chair':
        e['note'] = 'Seat top 0.465 m, seat depth 0.47 m; backrest front face ~0.21 m behind the chair origin (local +Y before the 180 deg turn). Hip point of avatar_seat (-0.86,0.68,0.45) sits on the cushion; check the current figure for back/backrest overlap.'
    if k == 'desk':
        e['note'] = 'Top surface at z = 0.75 exactly, footprint 1.2 x 0.6 like the old desk, so all desk props keep their positions. Cable tray, power strip and cables under the back edge are part of the glb.'
    folders.setdefault(os.path.dirname(it['glb']), []).append(e)
for f, entries in folders.items():
    json.dump({'coordinates': 'web = three.js (Y up, +Z toward the viewer); room_js = Blender space used by room.js place() and layout.json (B(x,y,z) -> (x,z,-y)).',
               'items': entries}, open(os.path.join(OUT, f, 'placement.json'), 'w'), indent=1)
    print('wrote', f)
