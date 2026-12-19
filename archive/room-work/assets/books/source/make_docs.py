"""Write books_manifest.md, placement.json and LICENSE.txt into the delivery folder."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from books_data import BY_ID
DST = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/room-work/assets/books'
man = json.load(open(os.path.join(HERE, 'out', 'manifest.json')))
KIND = {'pb': 'trade paperback', 'mm': 'mass-market paperback', 'hc': 'hardcover', 'dj': 'hardcover, dust jacket', 'tb': 'textbook hardcover', 'own': 'proof copy'}

lines = ['# Books manifest', '',
         f'{len(man)} books: {len(man) - 2} real published books plus the owner\'s two proof copies. Spines and covers are original type-only designs '
         '(no publisher artwork or logos are reproduced; the publisher name is set in plain type). Listed left to right as seen from the room.', '',
         'Edition column: the edition the spine/cover refers to. Sizes are approximate trim sizes of that kind of edition (mm, height x width x spine).', '']
cur = None; n = 0
for where, pose, bid in man:
    if where != cur:
        cur = where; n = 0
        lines += ['', f'## {where[0].upper() + where[1:]}', '', '| # | Title | Author(s) | Publisher | Edition | Format | Size (mm) | Pose |', '|---|---|---|---|---|---|---|---|']
    b = BY_ID[bid]; n += 1
    ed = b['ed'] if not b['ed'].isdigit() else f"{b['ed']}th ed." .replace('1th', '1st').replace('2th', '2nd').replace('3th', '3rd').replace('11st', '11th').replace('12nd', '12th')
    if b['vol']: ed = (ed + ' ' if ed else '') + f"Vol. {b['vol']}"
    title = {'devita': "DeVita, Hellman, and Rosenberg's Cancer: Principles & Practice of Oncology"}.get(bid, b['title'])
    lines.append(f"| {n} | {title}{(': ' + b['sub']) if b['sub'] and b['kind'] != 'own' else ''} | {b['authors']} | {b['publisher'] or '-'} | {ed or '-'} | {KIND[b['kind']]} | {b['H']} x {b['D']} x {b['T']} | {pose} |")
lines += ['', '## Notes', '',
          '- `Manuscript I` / `Manuscript II` are the owner\'s two unpublished books, shown as plain print-on-demand proof copies '
          '(objects `obj_bookshelf_ownbook_1` and `_2`, origin at each book\'s bottom-centre, so main.js can still slide one out). Replace the placeholder titles in books_data.py if the owner wants the real ones.',
          '- Cover/spine colours are my own choices, not the real editions\' trade dress.']
open(os.path.join(DST, 'books_manifest.md'), 'w').write('\n'.join(lines) + '\n')

B = lambda x, y, z: [round(x, 4), round(z, 4), round(-y, 4)]  # Blender (x, y, z) -> web (x, y, z)
RIGHT_WALL = 2.5
place = {
    'units': 'metres, web/three.js coordinates (Y up, +Z toward the front of the room), same frame as web/src/room.js after B(x, y, z) = (x, z, -y)',
    'assets': [
        {'file': 'bookshelf_modern.glb', 'key': 'bookshelf', 'position': B(1.45, 1.6 - 0.15, 0.0), 'rotation_y_deg': 0, 'scale': 1,
         'blender_position': [1.45, 1.45, 0.0],
         'origin': 'bottom-centre of the footprint (0.80 x 0.30 x 1.80 m); back face at local -Z 0.15 touches the back wall (wall face y = 1.6 in Blender)',
         'replaces': 'bookshelf.glb (place("bookshelf", ..., [1.45, 1.6, 0]) in room.js). Note: the old shelf origin was also footprint-centre, so it sat 15 cm inside the back wall; this one is pulled forward to touch it.',
         'nodes': 'obj_bookshelf_frame (oak + white back), obj_bookshelf_books (all books, realtime-lit by the existing ^obj_bookshelf_books rule), obj_bookshelf_ownbook_1 / _2 (kept for main.js slide-out).',
         'materials': 'M_bkshelf_oak, M_bkshelf_back, M_books_shelf_spines|covers|paper. M_bookshelf_wood no longer exists, so daylight.js does not tint this shelf orange (intended).'},
        {'file': 'wall_shelf_a_books.glb', 'key': 'shelfA + booksA', 'position': B(-1.0, 1.6, 1.522), 'rotation_y_deg': 0, 'scale': 1,
         'blender_position': [-1.0, 1.6, 1.522],
         'origin': 'bottom-centre of the back face of the 600 x 220 x 28 mm floating oak board (board top at 1.55 m, same as the old books)',
         'replaces': 'shelfA (wall_shelf.glb, pipe shelf) and booksA (shelf_books_a.glb). Remove both place() calls.',
         'nodes': 'obj_wallshelf_a_board, obj_wallshelf_a_books, spot_plant_wallshelf_a (empty: free spot for a small plant, left end)'},
        {'file': 'wall_shelf_b_books.glb', 'key': 'shelfB + booksB', 'position': B(RIGHT_WALL, -0.66, 1.522), 'rotation_y_deg': -90, 'scale': 1,
         'blender_position': [RIGHT_WALL, -0.66, 1.522],
         'origin': 'bottom-centre of the back face; with rotation_y_deg -90 the front faces -X (into the room) like the old shelfB',
         'replaces': 'shelfB (wall_shelf.glb clone) and booksB (shelf_books_b.glb). Remove both place() calls.',
         'nodes': 'obj_wallshelf_b_board, obj_wallshelf_b_books (running/boxing books, rolled hand wraps), obj_wallshelf_b_medal_ribbon + obj_wallshelf_b_medal (10K finisher medal hanging over the front edge, bottom at ~1.37 m)'},
        {'file': 'desk_book_stack.glb', 'key': 'deskBooks (new)', 'position': B(-0.49, 1.272, 0.75), 'rotation_y_deg': 0, 'scale': 1,
         'blender_position': [-0.49, 1.272, 0.75],
         'origin': 'bottom-centre of the stack footprint (0.28 x 0.20 x 0.12 m); spines face +Z (toward the chair and the camera)',
         'replaces': 'nothing (new). Fills the free strip at the right end of the desk: between the laptop (right edge x -0.645), the mug (back edge y 1.15), the research notebook (front edge y 1.367) and the desk edge (x -0.35). Clearance is only a few mm on each side, so check after placing.',
         'nodes': 'obj_desk_books'},
    ],
    'room_js_snippet': [
        "place('bookshelf', gltfs.bookshelf, [1.45, 1.45, 0]);           // bookshelf_modern.glb",
        "place('shelfA', gltfs.wallA, [-1.0, 1.6, 1.522]);                // wall_shelf_a_books.glb (drop booksA)",
        "place('shelfB', gltfs.wallB, [RIGHT_WALL, -0.66, 1.522], -90);   // wall_shelf_b_books.glb (drop booksB)",
        "place('deskBooks', gltfs.deskBooks, [-0.49, 1.272, 0.75]);       // desk_book_stack.glb",
    ],
}
json.dump(place, open(os.path.join(DST, 'placement.json'), 'w'), indent=2)

open(os.path.join(DST, 'LICENSE.txt'), 'w').write('''Books, shelves, props: all geometry and textures made from scratch for this project (Python/PIL + Blender scripts in source/).
No downloaded models or images. No publisher cover art or logos are reproduced; spine and cover designs are original type-only layouts.
Book titles and author names are factual references to real published books.

Fonts used to render the type into the textures (the fonts themselves are not shipped):
- Crimson Pro, Libre Baskerville, Lora, IBM Plex Serif, IBM Plex Mono, Young Serif, Gloock, Instrument Serif, Instrument Sans,
  Work Sans, Outfit, Bricolage Grotesque, Big Shoulders: SIL Open Font License 1.1 (OFL texts in source/fonts/)
- Inter / Inter Display (Rasmus Andersson): SIL Open Font License 1.1
- Caladea, Carlito (Google / tyPoland): SIL Open Font License 1.1
Text rendered into images with OFL fonts may be used commercially; OK for a commercial portfolio.
''')
print('docs written to', DST)
