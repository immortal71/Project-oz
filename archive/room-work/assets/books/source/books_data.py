# Every book on the shelves: real titles and authors, modern editions.
# Sizes in mm: H (head-to-tail), D (spine-to-fore-edge), T (spine thickness).
# kind: pb = trade paperback, mm = mass-market paperback, hc = hardcover printed case, dj = hardcover with dust jacket,
#       tb = large textbook hardcover (glossy printed case), own = the owner's own manuscript proof.
# tpl: spine template, see make_textures.py. cat: cover motif family.
# pal: (background, title colour, accent colour) as hex. paper: w = white, c = cream.

B = []
def bk(id, title, author, authors, publisher, kind, H, D, T, pal, tpl, cat, paper='c', ed='', sub='', spine_title=None, spine_author=None, vol=None):
    B.append(dict(id=id, title=title, author=author, authors=authors, publisher=publisher, kind=kind, H=H, D=D, T=T,
                  bg=pal[0], fg=pal[1], acc=pal[2], tpl=tpl, cat=cat, paper=paper, ed=ed, sub=sub,
                  spine_title=spine_title or title, spine_author=spine_author or author, vol=vol))

# ---------------- novels, philosophy, ideas
bk('dune', 'Dune', 'Frank Herbert', 'Frank Herbert', 'Ace', 'pb', 216, 140, 44, ('#c9772f', '#1d1a17', '#f3e2c2'), 'trade', 'novel')
bk('hailmary', 'Project Hail Mary', 'Andy Weir', 'Andy Weir', 'Ballantine Books', 'dj', 241, 162, 36, ('#14233f', '#f2b134', '#e9e4d8'), 'block', 'space', sub='A Novel')
bk('threebody', 'The Three-Body Problem', 'Cixin Liu', 'Cixin Liu (trans. Ken Liu)', 'Tor Books', 'pb', 210, 140, 28, ('#b8261f', '#f4efe6', '#1a1a1a'), 'trade', 'space')
bk('foundation', 'Foundation', 'Isaac Asimov', 'Isaac Asimov', 'Bantam Spectra', 'mm', 175, 106, 18, ('#2b4a6f', '#f1e9d6', '#d9a441'), 'minimal', 'space')
bk('crime', 'Crime and Punishment', 'Fyodor Dostoevsky', 'Fyodor Dostoevsky (trans. Richard Pevear and Larissa Volokhonsky)', 'Vintage Classics', 'pb', 203, 132, 34, ('#e9e2d3', '#7a1d1d', '#222222'), 'classic', 'novel')
bk('1984', 'Nineteen Eighty-Four', 'George Orwell', 'George Orwell', 'Penguin Books', 'pb', 198, 129, 22, ('#1c1c1c', '#e8e3d9', '#c23a2b'), 'minimal', 'novel', spine_title='Nineteen Eighty-Four')
bk('algernon', 'Flowers for Algernon', 'Daniel Keyes', 'Daniel Keyes', 'Mariner Books', 'pb', 203, 135, 20, ('#f0e6cf', '#2f5d50', '#c2563c'), 'trade', 'novel')
bk('klara', 'Klara and the Sun', 'Kazuo Ishiguro', 'Kazuo Ishiguro', 'Alfred A. Knopf', 'dj', 240, 162, 30, ('#f3c94b', '#232323', '#ffffff'), 'block', 'novel')
bk('martian', 'The Martian', 'Andy Weir', 'Andy Weir', 'Broadway Books', 'pb', 203, 135, 24, ('#b4471f', '#fbeee0', '#2b2b2b'), 'trade', 'space')
bk('meditations', 'Meditations', 'Marcus Aurelius', 'Marcus Aurelius (trans. Gregory Hays)', 'Modern Library', 'pb', 203, 133, 18, ('#ece6da', '#1f2a44', '#8b2c22'), 'classic', 'philo')
bk('stoic', 'Letters from a Stoic', 'Seneca', 'Seneca (trans. Robin Campbell)', 'Penguin Classics', 'pb', 198, 129, 16, ('#202020', '#f1ece2', '#b89a5e'), 'classic', 'philo')
bk('zarathustra', 'Thus Spoke Zarathustra', 'Friedrich Nietzsche', 'Friedrich Nietzsche (trans. R. J. Hollingdale)', 'Penguin Classics', 'pb', 198, 129, 22, ('#202020', '#f1ece2', '#b89a5e'), 'classic', 'philo')
bk('bgae', 'Beyond Good and Evil', 'Friedrich Nietzsche', 'Friedrich Nietzsche (trans. R. J. Hollingdale)', 'Penguin Classics', 'pb', 198, 129, 16, ('#202020', '#f1ece2', '#b89a5e'), 'classic', 'philo')
bk('sisyphus', 'The Myth of Sisyphus', 'Albert Camus', 'Albert Camus (trans. Justin O\'Brien)', 'Vintage International', 'pb', 203, 132, 14, ('#d8d2c4', '#1e1e1e', '#9c3b25'), 'minimal', 'philo')
bk('kant', 'Critique of Pure Reason', 'Immanuel Kant', 'Immanuel Kant (trans. Marcus Weigelt)', 'Penguin Classics', 'pb', 198, 129, 40, ('#202020', '#f1ece2', '#b89a5e'), 'classic', 'philo')
bk('kuhn', 'The Structure of Scientific Revolutions', 'Thomas S. Kuhn', 'Thomas S. Kuhn', 'University of Chicago Press', 'pb', 229, 152, 18, ('#f2efe8', '#1c1c1c', '#c33a2a'), 'band', 'philo', ed='50th Anniversary Edition')
bk('sapiens', 'Sapiens', 'Yuval Noah Harari', 'Yuval Noah Harari', 'Harper Perennial', 'pb', 203, 135, 30, ('#f4f1ea', '#1b1b1b', '#b5332a'), 'trade', 'idea', sub='A Brief History of Humankind')
bk('kahneman', 'Thinking, Fast and Slow', 'Daniel Kahneman', 'Daniel Kahneman', 'Farrar, Straus and Giroux', 'pb', 210, 140, 32, ('#f6f4ee', '#1b1b1b', '#3a6fb0'), 'trade', 'idea')

# ---------------- astronomy and physics
bk('cosmos', 'Cosmos', 'Carl Sagan', 'Carl Sagan', 'Ballantine Books', 'pb', 210, 140, 26, ('#0d1424', '#f3e6c4', '#d98a3a'), 'block', 'space')
bk('paleblue', 'Pale Blue Dot', 'Carl Sagan', 'Carl Sagan', 'Ballantine Books', 'pb', 210, 140, 24, ('#0f1a2e', '#cfe1f2', '#5b8fc7'), 'block', 'space', sub='A Vision of the Human Future in Space')
bk('briefhist', 'A Brief History of Time', 'Stephen Hawking', 'Stephen Hawking', 'Bantam', 'pb', 203, 135, 14, ('#15161a', '#f0e7d2', '#c9a24a'), 'minimal', 'space')
bk('elegant', 'The Elegant Universe', 'Brian Greene', 'Brian Greene', 'W. W. Norton', 'pb', 235, 155, 28, ('#1d2f5a', '#f2f0ea', '#e0b03a'), 'trade', 'space')
bk('tyson', 'Astrophysics for People in a Hurry', 'Neil deGrasse Tyson', 'Neil deGrasse Tyson', 'W. W. Norton', 'dj', 190, 127, 18, ('#0b0b0f', '#f5f1e6', '#e3c35a'), 'minimal', 'space')
bk('carroll', 'An Introduction to Modern Astrophysics', 'Carroll · Ostlie', 'Bradley W. Carroll and Dale A. Ostlie', 'Cambridge University Press', 'tb', 254, 203, 58, ('#10162b', '#f4f1e8', '#d8662e'), 'textbook', 'space', paper='w', ed='2')
bk('orion', 'Turn Left at Orion', 'Consolmagno · Davis', 'Guy Consolmagno and Dan M. Davis', 'Cambridge University Press', 'pb', 279, 216, 15, ('#0e1b33', '#f6d36b', '#ffffff'), 'trade', 'space', paper='w', ed='5')
bk('nightwatch', 'NightWatch', 'Terence Dickinson', 'Terence Dickinson', 'Firefly Books', 'pb', 279, 226, 20, ('#05070d', '#e7eef8', '#c8463a'), 'trade', 'space', paper='w', sub='A Practical Guide to Viewing the Universe')
bk('feyn1', 'The Feynman Lectures on Physics', 'Feynman · Leighton · Sands', 'Richard P. Feynman, Robert B. Leighton and Matthew Sands', 'Basic Books', 'hc', 279, 216, 44, ('#a2231d', '#dcc07a', '#dcc07a'), 'stack', 'physics', paper='w', vol='I', sub='Mainly Mechanics, Radiation, and Heat')
bk('feyn2', 'The Feynman Lectures on Physics', 'Feynman · Leighton · Sands', 'Richard P. Feynman, Robert B. Leighton and Matthew Sands', 'Basic Books', 'hc', 279, 216, 40, ('#a2231d', '#dcc07a', '#dcc07a'), 'stack', 'physics', paper='w', vol='II', sub='Mainly Electromagnetism and Matter')
bk('feyn3', 'The Feynman Lectures on Physics', 'Feynman · Leighton · Sands', 'Richard P. Feynman, Robert B. Leighton and Matthew Sands', 'Basic Books', 'hc', 279, 216, 30, ('#a2231d', '#dcc07a', '#dcc07a'), 'stack', 'physics', paper='w', vol='III', sub='Quantum Mechanics')
bk('surely', "Surely You're Joking, Mr. Feynman!", 'Richard P. Feynman', 'Richard P. Feynman', 'W. W. Norton', 'pb', 210, 140, 22, ('#e7c43c', '#1a1a1a', '#b0302a'), 'trade', 'physics')
bk('universe', 'Universe', 'Freedman · Geller · Kaufmann', 'Roger A. Freedman, Robert M. Geller and William J. Kaufmann III', 'W. H. Freeman', 'tb', 279, 216, 40, ('#050a18', '#ffffff', '#3fa0d8'), 'textbook', 'space', paper='w', ed='11')

# ---------------- software, machine learning, open source
bk('sicp', 'Structure and Interpretation of Computer Programs', 'Abelson · Sussman', 'Harold Abelson and Gerald Jay Sussman with Julie Sussman', 'The MIT Press', 'hc', 235, 190, 36, ('#5b2a6e', '#f3eee4', '#d1b06b'), 'band', 'code', paper='w', ed='2')
bk('clrs', 'Introduction to Algorithms', 'Cormen · Leiserson · Rivest · Stein', 'Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein', 'The MIT Press', 'hc', 235, 203, 58, ('#1f4e79', '#ffffff', '#e2b23a'), 'textbook', 'code', paper='w', ed='4')
bk('pragprog', 'The Pragmatic Programmer', 'Thomas · Hunt', 'David Thomas and Andrew Hunt', 'Addison-Wesley', 'hc', 235, 190, 25, ('#2c2c2c', '#f2f2f2', '#e0a12d'), 'band', 'code', paper='w', ed='20th Anniversary Edition')
bk('ddia', 'Designing Data-Intensive Applications', 'Martin Kleppmann', 'Martin Kleppmann', "O'Reilly", 'pb', 233, 178, 33, ('#f4f3ef', '#a4161a', '#1d1d1d'), 'band', 'code', paper='w')
bk('pydata', 'Python for Data Analysis', 'Wes McKinney', 'Wes McKinney', "O'Reilly", 'pb', 233, 178, 30, ('#f4f3ef', '#1c5d8c', '#1d1d1d'), 'band', 'code', paper='w', ed='3')
bk('goodfellow', 'Deep Learning', 'Goodfellow · Bengio · Courville', 'Ian Goodfellow, Yoshua Bengio and Aaron Courville', 'The MIT Press', 'hc', 235, 187, 40, ('#e9e4da', '#c0392b', '#1e1e1e'), 'textbook', 'code', paper='w')
bk('bishop', 'Pattern Recognition and Machine Learning', 'Christopher M. Bishop', 'Christopher M. Bishop', 'Springer', 'hc', 235, 190, 40, ('#f2f0ea', '#0f2f57', '#f0c41b'), 'textbook', 'code', paper='w')
bk('cathedral', 'The Cathedral & the Bazaar', 'Eric S. Raymond', 'Eric S. Raymond', "O'Reilly", 'pb', 216, 140, 16, ('#8a3a24', '#f3e9d8', '#e8c27a'), 'classic', 'code')
bk('workingpublic', 'Working in Public', 'Nadia Eghbal', 'Nadia Eghbal', 'Stripe Press', 'hc', 216, 140, 25, ('#3c6e57', '#f1eee6', '#d9c58a'), 'minimal', 'code', sub='The Making and Maintenance of Open Source Software')
bk('geb', 'Gödel, Escher, Bach', 'Douglas R. Hofstadter', 'Douglas R. Hofstadter', 'Basic Books', 'pb', 235, 155, 45, ('#f1ece0', '#1b1b1b', '#b83a2e'), 'trade', 'maths', sub='An Eternal Golden Braid')

# ---------------- startups
bk('zero', 'Zero to One', 'Peter Thiel', 'Peter Thiel with Blake Masters', 'Crown Business', 'dj', 210, 140, 20, ('#f4f2ec', '#111111', '#2a6fdb'), 'minimal', 'startup', sub='Notes on Startups, or How to Build the Future')
bk('lean', 'The Lean Startup', 'Eric Ries', 'Eric Ries', 'Crown Business', 'dj', 241, 162, 28, ('#f5f5f2', '#121212', '#2c8ed6'), 'trade', 'startup')
bk('hardthing', 'The Hard Thing About Hard Things', 'Ben Horowitz', 'Ben Horowitz', 'Harper Business', 'dj', 241, 162, 28, ('#111111', '#f4f1ea', '#e2a321'), 'block', 'startup')
bk('hackers', 'Hackers & Painters', 'Paul Graham', 'Paul Graham', "O'Reilly", 'hc', 235, 155, 24, ('#2b3a4a', '#efe9dc', '#d9a441'), 'classic', 'code')
bk('momtest', 'The Mom Test', 'Rob Fitzpatrick', 'Rob Fitzpatrick', 'Rob Fitzpatrick', 'pb', 203, 127, 9, ('#f0d544', '#1a1a1a', '#ffffff'), 'minimal', 'startup')
bk('hom', 'High Output Management', 'Andrew S. Grove', 'Andrew S. Grove', 'Vintage', 'pb', 203, 132, 16, ('#e8e2d4', '#1b1b1b', '#c2492a'), 'trade', 'startup')
bk('innovator', "The Innovator's Dilemma", 'Clayton M. Christensen', 'Clayton M. Christensen', 'Harper Business', 'pb', 203, 135, 22, ('#1a3d7c', '#ffffff', '#f2c84b'), 'band', 'startup')

# ---------------- mathematics and statistics
bk('spivak', 'Calculus', 'Michael Spivak', 'Michael Spivak', 'Publish or Perish', 'hc', 254, 178, 40, ('#2d5a3d', '#d8b75e', '#d8b75e'), 'stack', 'maths', paper='w', ed='4')
bk('axler', 'Linear Algebra Done Right', 'Sheldon Axler', 'Sheldon Axler', 'Springer', 'hc', 235, 155, 22, ('#f2c318', '#1b2a5a', '#1b2a5a'), 'springer', 'maths', paper='w', ed='4')
bk('rudin', 'Principles of Mathematical Analysis', 'Walter Rudin', 'Walter Rudin', 'McGraw-Hill', 'hc', 235, 160, 20, ('#e8e4d8', '#1b1b1b', '#2b5aa0'), 'band', 'maths', paper='w', ed='3')
bk('dummit', 'Abstract Algebra', 'Dummit · Foote', 'David S. Dummit and Richard M. Foote', 'Wiley', 'hc', 254, 203, 48, ('#1a3e6e', '#ffffff', '#f0a22e'), 'textbook', 'maths', paper='w', ed='3')
bk('munkres', 'Topology', 'James R. Munkres', 'James R. Munkres', 'Pearson', 'hc', 241, 184, 32, ('#1d6a8a', '#ffffff', '#f2d16b'), 'textbook', 'maths', paper='w', ed='2')
bk('proofs', 'Proofs from THE BOOK', 'Aigner · Ziegler', 'Martin Aigner and Günter M. Ziegler', 'Springer', 'hc', 241, 165, 22, ('#f2c318', '#1b2a5a', '#1b2a5a'), 'springer', 'maths', paper='w', ed='6')
bk('concrete', 'Concrete Mathematics', 'Graham · Knuth · Patashnik', 'Ronald L. Graham, Donald E. Knuth and Oren Patashnik', 'Addison-Wesley', 'hc', 241, 165, 38, ('#6b6f74', '#ffffff', '#e1c04c'), 'band', 'maths', paper='w', ed='2')
bk('polya', 'How to Solve It', 'G. Pólya', 'G. Pólya', 'Princeton University Press', 'pb', 203, 127, 16, ('#f1ece0', '#1b1b1b', '#bb3b2a'), 'classic', 'maths')
bk('wasserman', 'All of Statistics', 'Larry Wasserman', 'Larry Wasserman', 'Springer', 'hc', 235, 155, 28, ('#f2c318', '#1b2a5a', '#1b2a5a'), 'springer', 'maths', paper='w')
bk('bertsekas', 'Introduction to Probability', 'Bertsekas · Tsitsiklis', 'Dimitri P. Bertsekas and John N. Tsitsiklis', 'Athena Scientific', 'hc', 241, 165, 32, ('#8a1f2b', '#e1c27a', '#e1c27a'), 'band', 'maths', paper='w', ed='2')
bk('ramsey', 'Ramsey Theory', 'Graham · Rothschild · Spencer', 'Ronald L. Graham, Bruce L. Rothschild and Joel H. Spencer', 'Wiley', 'hc', 241, 160, 22, ('#24508a', '#ffffff', '#f2c84b'), 'band', 'maths', paper='w', ed='2')
bk('erdos', 'The Man Who Loved Only Numbers', 'Paul Hoffman', 'Paul Hoffman', 'Hyperion', 'pb', 203, 135, 20, ('#f1e8d2', '#1b1b1b', '#c8452f'), 'trade', 'maths', sub='The Story of Paul Erdős and the Search for Mathematical Truth')
bk('riley', 'Mathematical Methods for Physics and Engineering', 'Riley · Hobson · Bence', 'K. F. Riley, M. P. Hobson and S. J. Bence', 'Cambridge University Press', 'pb', 246, 189, 60, ('#28323f', '#ffffff', '#e2683a'), 'textbook', 'maths', paper='w', ed='3')
bk('hardywright', 'An Introduction to the Theory of Numbers', 'Hardy · Wright', 'G. H. Hardy and E. M. Wright', 'Oxford University Press', 'pb', 234, 156, 36, ('#f0ebe0', '#14284b', '#b8322a'), 'band', 'maths', paper='w', ed='6')
bk('apology', "A Mathematician's Apology", 'G. H. Hardy', 'G. H. Hardy', 'Cambridge University Press', 'pb', 216, 138, 10, ('#e9e4d6', '#1b1b1b', '#7b2a26'), 'classic', 'maths')

# ---------------- medicine, oncology, pharmacology, bioelectricity
bk('mboc', 'Molecular Biology of the Cell', 'Alberts et al.', 'Bruce Alberts, Rebecca Heald, Alexander Johnson, David Morgan, Martin Raff, Keith Roberts and Peter Walter', 'W. W. Norton', 'tb', 276, 219, 62, ('#0d3b4f', '#ffffff', '#f08a24'), 'textbook', 'bio', paper='w', ed='7')
bk('robbins', 'Robbins & Cotran Pathologic Basis of Disease', 'Kumar · Abbas · Aster', 'Vinay Kumar, Abul K. Abbas and Jon C. Aster', 'Elsevier', 'tb', 279, 222, 62, ('#5a1222', '#ffffff', '#d9b25a'), 'textbook', 'med', paper='w', ed='10', spine_title='Robbins & Cotran Pathologic Basis of Disease')
bk('goodman', "Goodman & Gilman's The Pharmacological Basis of Therapeutics", 'Brunton · Knollmann', 'Laurence L. Brunton and Björn C. Knollmann (eds.)', 'McGraw Hill', 'tb', 279, 222, 70, ('#0f2a4a', '#ffffff', '#d4382c'), 'textbook', 'med', paper='w', ed='14', spine_title="Goodman & Gilman's Pharmacological Basis of Therapeutics")
bk('katzung', 'Basic & Clinical Pharmacology', 'Katzung · Vanderah', 'Bertram G. Katzung and Todd W. Vanderah', 'McGraw Hill', 'tb', 279, 216, 50, ('#f2f2ee', '#123c73', '#e2402f'), 'textbook', 'med', paper='w', ed='15')
bk('rang', "Rang & Dale's Pharmacology", 'Ritter et al.', 'James M. Ritter, Rod J. Flower, Graeme Henderson, Yoon Kong Loke, David MacEwan and Humphrey P. Rang', 'Elsevier', 'pb', 279, 216, 42, ('#2a7a6f', '#ffffff', '#f3c443'), 'textbook', 'med', paper='w', ed='9')
bk('devita', 'Cancer: Principles & Practice of Oncology', 'DeVita · Lawrence · Rosenberg', 'Vincent T. DeVita Jr., Theodore S. Lawrence and Steven A. Rosenberg', 'Wolters Kluwer', 'tb', 285, 222, 78, ('#2b1f4d', '#ffffff', '#e5b53a'), 'textbook', 'onc', paper='w', ed='11', spine_title="DeVita, Hellman, and Rosenberg's Cancer")
bk('kandel', 'Principles of Neural Science', 'Kandel · Koester · Mack · Siegelbaum', 'Eric R. Kandel, John D. Koester, Sarah H. Mack and Steven A. Siegelbaum', 'McGraw Hill', 'tb', 279, 222, 64, ('#151515', '#ffffff', '#3aa0c8'), 'textbook', 'bio', paper='w', ed='6')
bk('grays', "Gray's Anatomy for Students", 'Drake · Vogl · Mitchell', 'Richard L. Drake, A. Wayne Vogl and Adam W. M. Mitchell', 'Elsevier', 'pb', 276, 216, 44, ('#7a1420', '#ffffff', '#e4c07a'), 'textbook', 'med', paper='w', ed='5')
bk('weinberg', 'The Biology of Cancer', 'Robert A. Weinberg', 'Robert A. Weinberg', 'W. W. Norton', 'pb', 276, 219, 50, ('#0a2233', '#ffffff', '#e04a3a'), 'textbook', 'onc', paper='w', ed='3')
bk('plonsey', 'Bioelectricity: A Quantitative Approach', 'Plonsey · Barr', 'Robert Plonsey and Roger C. Barr', 'Springer', 'hc', 235, 155, 28, ('#123b5e', '#ffffff', '#f2c318'), 'band', 'bio', paper='w', ed='3', spine_title='Bioelectricity')
bk('durbin', 'Biological Sequence Analysis', 'Durbin · Eddy · Krogh · Mitchison', 'Richard Durbin, Sean R. Eddy, Anders Krogh and Graeme Mitchison', 'Cambridge University Press', 'pb', 246, 189, 22, ('#2d4b2f', '#f3efe4', '#d6a947'), 'band', 'bio', paper='w')
bk('emperor', 'The Emperor of All Maladies', 'Siddhartha Mukherjee', 'Siddhartha Mukherjee', 'Scribner', 'pb', 235, 155, 36, ('#f1ece3', '#111111', '#b62a24'), 'trade', 'onc', sub='A Biography of Cancer')
bk('gene', 'The Gene', 'Siddhartha Mukherjee', 'Siddhartha Mukherjee', 'Scribner', 'pb', 235, 155, 36, ('#1f3f6e', '#f4f1ea', '#e7b74a'), 'trade', 'bio', sub='An Intimate History')
bk('songcell', 'The Song of the Cell', 'Siddhartha Mukherjee', 'Siddhartha Mukherjee', 'Scribner', 'dj', 241, 162, 36, ('#e94e2f', '#fdf3e6', '#1e1e1e'), 'trade', 'bio', sub='An Exploration of Medicine and the New Human')
bk('bodyelectric', 'The Body Electric', 'Robert O. Becker · Gary Selden', 'Robert O. Becker and Gary Selden', 'William Morrow', 'pb', 229, 152, 22, ('#0f3d3a', '#f2e8c9', '#e0b84a'), 'trade', 'bio', sub='Electromagnetism and the Foundation of Life')
bk('weareelectric', 'We Are Electric', 'Sally Adee', 'Sally Adee', 'Hachette Books', 'dj', 241, 162, 30, ('#13161c', '#f6e35a', '#59c3e8'), 'block', 'bio')
bk('vital', 'The Vital Question', 'Nick Lane', 'Nick Lane', 'W. W. Norton', 'pb', 210, 140, 24, ('#c3532d', '#fbf1e2', '#1b1b1b'), 'trade', 'bio')
bk('selfish', 'The Selfish Gene', 'Richard Dawkins', 'Richard Dawkins', 'Oxford University Press', 'pb', 196, 129, 32, ('#e7e0d0', '#1b1b1b', '#b23a2a'), 'classic', 'bio', ed='40th Anniversary Edition')
bk('mortal', 'Being Mortal', 'Atul Gawande', 'Atul Gawande', 'Metropolitan Books', 'dj', 210, 140, 26, ('#f2efe8', '#2a2a2a', '#6f8f6a'), 'minimal', 'med')

# ---------------- running, triathlon, boxing, recovery
bk('borntorun', 'Born to Run', 'Christopher McDougall', 'Christopher McDougall', 'Vintage', 'pb', 203, 132, 20, ('#e8c33a', '#1a1a1a', '#b73425'), 'trade', 'sport')
bk('murakami', 'What I Talk About When I Talk About Running', 'Haruki Murakami', 'Haruki Murakami (trans. Philip Gabriel)', 'Vintage International', 'pb', 203, 132, 12, ('#e9e6df', '#1b1b1b', '#2f6fb0'), 'minimal', 'sport')
bk('daniels', "Daniels' Running Formula", 'Jack Daniels', 'Jack Daniels', 'Human Kinetics', 'pb', 254, 178, 18, ('#b3241f', '#ffffff', '#151515'), 'band', 'sport', paper='w', ed='4')
bk('friel', "The Triathlete's Training Bible", 'Joe Friel', 'Joe Friel', 'VeloPress', 'pb', 254, 203, 26, ('#0d4a8c', '#ffffff', '#f2c230'), 'band', 'sport', paper='w', ed='4')
bk('endure', 'Endure', 'Alex Hutchinson', 'Alex Hutchinson', 'William Morrow', 'dj', 241, 162, 30, ('#f1efe9', '#141414', '#e0452c'), 'minimal', 'sport', sub='Mind, Body, and the Curiously Elastic Limits of Human Performance')
bk('sweetsci', 'The Sweet Science', 'A. J. Liebling', 'A. J. Liebling', 'North Point Press', 'pb', 210, 140, 20, ('#1c1c1c', '#f1e9d6', '#c43a2b'), 'classic', 'sport')
bk('dempsey', 'Championship Fighting', 'Jack Dempsey', 'Jack Dempsey', 'Centerline Press', 'pb', 229, 152, 12, ('#9b1d1d', '#f6efe0', '#141414'), 'band', 'sport', sub='Explosive Punching and Aggressive Defense')
bk('goggins', "Can't Hurt Me", 'David Goggins', 'David Goggins', 'Lioncrest Publishing', 'dj', 229, 152, 30, ('#111111', '#f4f4f4', '#9a9a9a'), 'minimal', 'sport')
bk('shoedog', 'Shoe Dog', 'Phil Knight', 'Phil Knight', 'Scribner', 'dj', 241, 162, 34, ('#e9e6de', '#d8432b', '#1a1a1a'), 'trade', 'sport', sub='A Memoir by the Creator of Nike')
bk('sleep', 'Why We Sleep', 'Matthew Walker', 'Matthew Walker', 'Scribner', 'dj', 241, 162, 32, ('#0d1b3a', '#f2f2f2', '#7fb0e6'), 'block', 'idea')

# ---------------- the owner's own two manuscripts (print-on-demand proofs; titles are placeholders the owner can change)
bk('own1', 'Manuscript I', 'Proof copy', 'The owner (unpublished)', '', 'own', 229, 152, 22, ('#f3f0e8', '#2a2a2a', '#9a9384'), 'own', 'own', spine_title='MANUSCRIPT I — PROOF', spine_author='')
bk('own2', 'Manuscript II', 'Proof copy', 'The owner (unpublished)', '', 'own', 229, 152, 18, ('#eef0f1', '#2a2a2a', '#9a9384'), 'own', 'own', spine_title='MANUSCRIPT II — PROOF', spine_author='')

BY_ID = {b['id']: b for b in B}
assert len(BY_ID) == len(B)

FOIL = {'feyn1', 'feyn2', 'feyn3', 'spivak', 'bertsekas', 'robbins'}

# ---------------- second pass: fuller shelves (chess, science history, habits, more SF)
bk('henrietta', 'The Immortal Life of Henrietta Lacks', 'Rebecca Skloot', 'Rebecca Skloot', 'Broadway Books', 'pb', 203, 135, 26, ('#f3efe6', '#1b1b1b', '#b8322a'), 'trade', 'onc')
bk('doublehelix', 'The Double Helix', 'James D. Watson', 'James D. Watson', 'Touchstone', 'pb', 210, 140, 16, ('#e7d9b8', '#1b1b1b', '#2f6db3'), 'classic', 'bio')
bk('fermat', "Fermat's Enigma", 'Simon Singh', 'Simon Singh', 'Anchor Books', 'pb', 203, 132, 22, ('#16324f', '#f1e6c8', '#e0a63a'), 'trade', 'maths')
bk('codebook', 'The Code Book', 'Simon Singh', 'Simon Singh', 'Anchor Books', 'pb', 203, 132, 28, ('#f2efe6', '#1b1b1b', '#9b2a22'), 'minimal', 'code')
bk('atomic', 'Atomic Habits', 'James Clear', 'James Clear', 'Avery', 'dj', 235, 157, 26, ('#f6f3ea', '#111111', '#e0a12d'), 'minimal', 'idea')
bk('deepwork', 'Deep Work', 'Cal Newport', 'Cal Newport', 'Grand Central Publishing', 'dj', 241, 162, 28, ('#13161c', '#f2f2f2', '#d6a446'), 'block', 'idea')
bk('algolive', 'Algorithms to Live By', 'Brian Christian · Tom Griffiths', 'Brian Christian and Tom Griffiths', 'Henry Holt', 'dj', 241, 162, 28, ('#f0e9da', '#1a3d7c', '#d23a2a'), 'trade', 'code')
bk('artlearning', 'The Art of Learning', 'Josh Waitzkin', 'Josh Waitzkin', 'Free Press', 'pb', 216, 140, 18, ('#1c1c1c', '#f1e9d6', '#b89a5e'), 'trade', 'idea')
bk('fischer', 'Bobby Fischer Teaches Chess', 'Bobby Fischer', 'Bobby Fischer, Stuart Margulies and Donn Mosenfelder', 'Bantam', 'mm', 175, 106, 22, ('#c23a2b', '#f6efe0', '#1a1a1a'), 'block', 'idea')
bk('neuromancer', 'Neuromancer', 'William Gibson', 'William Gibson', 'Ace', 'pb', 203, 135, 20, ('#0c2b2a', '#7fe0c8', '#e8e3d9'), 'minimal', 'novel')
bk('hyperion', 'Hyperion', 'Dan Simmons', 'Dan Simmons', 'Bantam Spectra', 'mm', 175, 106, 30, ('#3b1f4a', '#f1d9a6', '#e07b39'), 'trade', 'space')
bk('contact', 'Contact', 'Carl Sagan', 'Carl Sagan', 'Pocket Books', 'mm', 175, 106, 26, ('#0f1a2e', '#f3e6c4', '#5b8fc7'), 'minimal', 'space')
bk('hitchhiker', "The Hitchhiker's Guide to the Galaxy", 'Douglas Adams', 'Douglas Adams', 'Del Rey', 'mm', 175, 106, 14, ('#2a7a3a', '#f6f0d8', '#f2c230'), 'trade', 'space')
bk('makingbomb', 'The Making of the Atomic Bomb', 'Richard Rhodes', 'Richard Rhodes', 'Simon & Schuster', 'pb', 235, 155, 48, ('#1b1b1b', '#e9e2d0', '#c0392b'), 'trade', 'physics')
bk('gauss', 'Visual Complex Analysis', 'Tristan Needham', 'Tristan Needham', 'Oxford University Press', 'pb', 234, 156, 34, ('#f0ebe0', '#14284b', '#3a8a6a'), 'band', 'maths')

BY_ID = {b['id']: b for b in B}
assert len(BY_ID) == len(B)
