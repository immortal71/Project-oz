"""Single source of truth for where the new pieces go. Blender space = the space room.js / layout.json use
(x right, y toward the back wall, z up; rot about +Z). Web/three space: pos = (x, z, -y), rotation.y = rot_z_deg."""
RIGHT_WALL = 2.5
ITEMS = {
    'desk': dict(glb='desk/desk_modern.glb', pos=(-0.95, 1.29, 0.0), rot=0,
                 replaces=['desk (desk.glb, key "desk" in main.js/viewer.js map)'],
                 hide_blend=['P_desk']),
    'chair': dict(glb='chair/task_chair.glb', pos=(-0.86, 0.66, 0.0), rot=180,
                  replaces=['chair (walnut_chair.glb, NEW_FILES.chair in room.js)'],
                  hide_blend=['P_chair']),
    'lamp': dict(glb='lamp/led_task_lamp.glb', pos=(-1.45, 1.50, 0.75), rot=-30,
                 replaces=['lamp (lamp.glb, key "lamp")'], hide_blend=['P_lamp']),
    'shelfA': dict(glb='floating_shelf/floating_shelf_oak.glb', pos=(-1.0, 1.60, 1.512), rot=0,
                   replaces=['shelfA (wall_shelf.glb pipe shelf on the back wall)'], hide_blend=['P_shelfA']),
    'shelfB': dict(glb='floating_shelf/floating_shelf_oak.glb', pos=(RIGHT_WALL, -0.66, 1.512), rot=-90,
                   replaces=['shelfB (second wall_shelf.glb clone on the right wall)'], hide_blend=['P_shelfB']),
    'frame_lorenz': dict(glb='frames/frame_lorenz.glb', pos=(-1.80, -1.096, 1.372), rot=90,
                         replaces=['obj_room_poster_neuron inside room.glb (wooden frame, left wall)'],
                         hide_blend=['obj_room_poster_neuron']),
    'frame_moon': dict(glb='frames/frame_moon.glb', pos=(RIGHT_WALL, -0.10, 1.42), rot=-90,
                       replaces=['obj_room_poster_chess inside room.glb (right wall; room.js moves it by +0.96 in three z, the new frame is placed at its final spot directly)'],
                       hide_blend=['obj_room_poster_chess']),
}
# lamp light (in the lamp's local Blender frame): LED strip centre, facing down the head normal
LAMP_LIGHT = dict(local_pos=(0.253, 0.0, 0.389), size=(0.34, 0.026), tilt_deg=-7, kelvin=4000, watts_cycles=4.0)
