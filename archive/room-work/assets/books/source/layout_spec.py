# What goes where. Each compartment is a left-to-right list of elements:
#   ('up', [ids])            books standing, spines out, small random gaps
#   ('lean', id)              one book leaning left onto the previous book
#   ('stack', [ids])          books lying flat, bottom first, spines out
#   ('ontop', off_mm, [ids])  books lying flat across the tops of the previous upright run, starting off_mm from its left end
#   ('face', id)              face-out book standing on the shelf, leaning back on the back panel
#   ('gap', mm)               empty space
#   ('bookend', 'L'|'R')      black steel bookend (L = holds books on its right)
#   ('obj', name, width_mm)   small object (vase, medal, wraps, plant spot)

BOOKSHELF = {
    # bottom (tallest) to top
    1: [('up', ['devita', 'goodman', 'robbins', 'mboc', 'kandel', 'weinberg']), ('gap', 34),
        ('stack', ['katzung', 'rang', 'grays', 'durbin'])],
    2: [('up', ['spivak', 'dummit', 'munkres', 'riley', 'hardywright', 'gauss', 'concrete', 'rudin', 'proofs', 'wasserman']),
        ('ontop', 40, ['fermat']), ('lean', 'polya'), ('gap', 22), ('stack', ['geb', 'apology'])],
    3: [('up', ['sicp', 'clrs', 'pragprog', 'ddia', 'bishop']), ('gap', 5), ('up', ['own1', 'own2']), ('gap', 5),
        ('up', ['emperor', 'henrietta', 'gene', 'vital', 'doublehelix', 'selfish', 'cathedral', 'workingpublic', 'hackers', 'lean', 'hardthing', 'innovator', 'hom', 'momtest']),
        ('ontop', 150, ['codebook']), ('bookend', 'R'), ('gap', 14), ('obj', 'vase', 95)],
    4: [('up', ['feyn1', 'feyn2', 'feyn3', 'universe', 'carroll']), ('gap', 12),
        ('up', ['makingbomb', 'elegant', 'paleblue', 'briefhist', 'tyson', 'surely', 'algolive', 'artlearning']),
        ('ontop', 60, ['fischer']), ('bookend', 'R'), ('gap', 10), ('stack', ['nightwatch', 'orion'])],
    5: [('up', ['dune', 'hailmary', 'threebody', 'martian', 'klara', 'neuromancer', 'hyperion', 'contact', 'foundation', 'hitchhiker', 'crime', '1984', 'algernon']),
        ('ontop', 110, ['sisyphus']), ('gap', 18), ('bookend', 'L'),
        ('up', ['meditations', 'stoic', 'zarathustra', 'bgae', 'kant', 'kuhn']), ('bookend', 'R'),
        ('gap', 26), ('face', 'cosmos')],
    'top': [('gap', 40), ('stack', ['kahneman', 'sapiens', 'mortal'])],
}
WALL_A = [('obj', 'plant_spot', 110), ('gap', 6), ('bookend', 'L'),
          ('up', ['bertsekas', 'ramsey', 'plonsey', 'pydata', 'erdos', 'bodyelectric', 'weareelectric']), ('bookend', 'R'), ('gap', 12), ('stack', ['deepwork', 'atomic'])]
WALL_B = [('gap', 30), ('up', ['daniels', 'friel', 'borntorun', 'murakami', 'sweetsci', 'dempsey', 'endure', 'goggins', 'shoedog']),
          ('lean', 'sleep'), ('gap', 40), ('obj', 'wraps', 80), ('obj', 'medal', 60)]
DESK = ['goodfellow', 'songcell', 'axler', 'zero']

# front covers that the camera can see well get more texels
COVER_HI = {'cosmos': 3.0, 'zero': 2.2, 'axler': 1.6, 'songcell': 1.6, 'goodfellow': 1.6, 'orion': 1.8, 'mortal': 1.8,
            'apology': 1.6, 'durbin': 1.6, 'sleep': 1.3, 'fermat': 1.3, 'codebook': 1.3, 'fischer': 1.3, 'sisyphus': 1.3}
