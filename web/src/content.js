// All copy comes from ../CONTENT.md. Do not add facts here that are not in that file.

export const OPENING = {
  title: 'Aashish Kharel',
  line: 'Open-source precision oncology · Kathmandu',
  links: [
    { label: 'GitHub', href: 'https://github.com/immortal71' },
    { label: 'oncopurpose.com', href: 'https://oncopurpose.com' },
  ],
};

export const STICKERS = {
  openoncology: { name: 'OpenOncology', text: 'Precision oncology platform: sequencing data in, ranked targeted therapies out.' },
  cornucopia: { name: 'OWASP Cornucopia', text: 'Contributor: i18n routing and layout fixes.' },
  pymc: { name: 'PyMC', text: 'Open-source contributor.' },
  multiqc: { name: 'MultiQC', text: 'Open-source contributor.' },
  cbioportal: { name: 'cBioPortal', text: 'Open-source contributor.' },
  python: { name: 'Python', text: 'Primary language.' },
  himalaya: { name: 'Himalaya', text: 'Kathmandu, Nepal.' },
  gitforce: { name: 'git push --force', text: 'Sticker.' },
};
export const STICKER_ORDER = ['openoncology', 'cornucopia', 'pymc', 'multiqc', 'cbioportal', 'python', 'himalaya', 'gitforce'];

export const STOPS_TEXT = {
  lid: {
    title: 'Open source',
    body: ['OWASP Cornucopia, PyMC, MultiQC, cBioPortal.'],
  },
  screen: {
    title: 'OpenOncology',
    body: [
      'Open-source precision oncology platform: sequencing data in, ranked targeted therapies out.',
      'FastQC, BWA-MEM2, GATK variant calling. AlphaMissense, AlphaFold, DiffDock. Drug ranking from OncoKB, OpenTargets, COSMIC and clinical-trial phase.',
      'Drug-discovery escalation for unmatched cases: ChEMBL, Lipinski filters, mutation-specific structures.',
      'Hit@3 0.975, MRR 0.946 on a 215-case curated holdout (NSCLC, AML, melanoma, colorectal).',
    ],
    links: [
      { label: 'Preprint on Research Square', href: 'https://doi.org/10.21203/rs.3.rs-9707913/v1' },
      { label: 'oncopurpose.com', href: 'https://oncopurpose.com' },
    ],
  },
  jar: {
    title: 'Bioelectricity research',
    body: [
      'Question: can gene expression reveal the bioelectric state of cancer tissue?',
      'Built and validated a membrane-potential proxy from ion-channel transcripts (kidney positive control z = +8.3), tested against measured voltage in 1,328 Patch-seq neurons.',
      'Finding: ion-channel transcriptomes classify cell types; they are not biophysical predictors of resting potential.',
      'Inspired by the bioelectricity work of Michael Levin.',
    ],
  },
  cube: { title: 'Cubing', body: ['3x3.'] },
  chess: {
    title: 'Chess',
    body: ['chess.com peak around 2200. Founder of the school chess club.'],
    hint: 'Click the board to play the next move.',
  },
  whiteboard: {
    title: 'Mathematics and data science',
    body: [
      'MIT MicroMasters in Statistics and Data Science (in progress).',
      'Open-problem attempts: the Erdős–Straus conjecture and the Ramsey number R(3,10).',
    ],
  },
  bookshelf: {
    title: 'Reading and writing',
    body: ['2,000+ books: philosophy, medicine, pharmacology.', 'Author of two unpublished books.'],
  },
  wardrobe: {
    title: 'Boxing and running',
    body: ['5K under 25 minutes. 10K in 48 to 50 minutes.'],
  },
  bike: { title: 'Triathlon', body: ['In training: swim, bike, run.'] },
  telescope: {
    title: 'Astronomy',
    body: ['National finalist, NASO national astronomy competition, 2025.'],
    hint: 'Click the telescope for the sky, or the window for what comes next.',
  },
  cutaway: { title: 'Overview', body: [] },
  stairs: { title: 'Earlier projects', body: [] },
  soon: {
    title: 'More soon',
    body: [],
    links: [{ label: 'GitHub', href: 'https://github.com/immortal71' }],
  },
};

export const STEPS = [
  { step: 1, title: 'Startup, grade 11', text: 'Stalled pending central bank approval.' },
  { step: 2, title: 'AI for B2B stores', text: 'Funded by an Indian company; closed as too early for the market.' },
  { step: 3, title: 'Stanford Code in Place 2026', text: 'Meteor Dodge, built in Pygame.' },
  { step: 5, title: 'More soon', text: '' },
];

export const STARS = {
  title: 'NASO national finalist, 2025',
  body: 'The constellation is sotorasib docking into the KRAS G12C protein, the OpenOncology demo case.',
};

export const DISTRICT = {
  dome: { name: 'Glass-dome biolab', text: 'Precision medicine for everyone, not just the rich hospitals.' },
  neuron: { name: 'Neuron-to-circuit tower', text: 'Hybrid biocomputing.' },
  hex: { name: 'Hexagon lattice tower', text: 'Nanotech.' },
  coral: { name: 'Coral tower', text: 'Living materials and regeneration.' },
  wrapA: { name: 'Under construction', text: 'Not revealing these yet. Come back later.' },
  wrapB: { name: 'Under construction', text: 'Not revealing these yet. Come back later.' },
  drone: { name: 'Delivery drone', text: 'One glowing capsule: medicine made for one patient, delivered.' },
};

export const FLY = {
  title: 'FlyBrain',
  text: 'Open-world game in which a fly is driven by its real connectome (in progress).',
};
