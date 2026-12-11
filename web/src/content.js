// All copy comes from ../CONTENT.md. Do not add facts here that are not in that file.

export const OPENING = {
  title: 'Aashish Kharel. 20. Kathmandu.',
  line: 'Building open-source precision oncology at 2 AM.',
  links: [
    { label: 'github.com/immortal71', href: 'https://github.com/immortal71' },
    { label: 'oncopurpose.com', href: 'https://oncopurpose.com' },
  ],
};

export const STICKERS = {
  openoncology: { name: 'OpenOncology', text: 'The platform I built. Sequencing data in, ranked targeted therapies out.' },
  cornucopia: { name: 'OWASP Cornucopia', text: 'Open-source contributions: i18n routing and layout fixes.' },
  pymc: { name: 'PyMC', text: 'Open-source contribution.' },
  multiqc: { name: 'MultiQC', text: 'Open-source contribution.' },
  cbioportal: { name: 'cBioPortal', text: 'Open-source contribution.' },
  python: { name: 'Python', text: 'What most of this is written in.' },
  himalaya: { name: 'Himalaya', text: 'Home. Kathmandu.' },
  gitforce: { name: 'git push --force', text: 'A joke sticker. Not a workflow.' },
};
export const STICKER_ORDER = ['openoncology', 'cornucopia', 'pymc', 'multiqc', 'cbioportal', 'python', 'himalaya', 'gitforce'];

export const STOPS_TEXT = {
  lid: {
    title: 'The lid',
    body: ['Open source, in stickers. Hover one to read it.'],
  },
  screen: {
    title: 'OpenOncology',
    body: [
      'An open-source precision oncology platform I built: sequencing data in, ranked targeted therapies out.',
      'FastQC, BWA-MEM2, GATK variant calling. AlphaMissense, AlphaFold, DiffDock. Drug ranking from OncoKB, OpenTargets, COSMIC and clinical-trial phase.',
      'No matched drug? A drug-discovery escalation path: ChEMBL, Lipinski filters, mutation-specific structures.',
      'Hit@3 0.975, MRR 0.946 on a 215-case curated holdout (NSCLC, AML, melanoma, colorectal). The value is confidence-calibrated, tumour-type-gated ranking.',
    ],
    links: [
      { label: 'Preprint on Research Square', href: 'https://doi.org/10.21203/rs.3.rs-9707913/v1' },
      { label: 'oncopurpose.com', href: 'https://oncopurpose.com' },
    ],
  },
  jar: {
    title: 'Two heads, one question',
    body: [
      'Can gene expression reveal the bioelectric state of cancer tissue?',
      'I built and validated a membrane-potential proxy from ion-channel transcripts (kidney positive control z = +8.3), then tested it against measured voltage in 1,328 Patch-seq neurons.',
      'Finding: ion-channel transcriptomes classify cell types. They are not biophysical predictors; once cell type is known they say almost nothing about resting potential.',
      'The two-headed planarian is a nod to the bioelectricity work of Michael Levin that inspired the project.',
    ],
  },
  cube: {
    title: '3x3',
    body: ['I cube. Scroll on and it scrambles; scroll back and it solves.'],
  },
  chess: {
    title: 'Chess',
    body: ['chess.com peak around 2200. I founded my school’s chess club.'],
    hint: 'Click the board to play the next move.',
  },
  whiteboard: {
    title: 'The whiteboard',
    body: [
      'MIT MicroMasters in Statistics and Data Science, in progress.',
      'Open problems I have attacked: the Erdős–Straus conjecture (4/n = 1/x + 1/y + 1/z) and the Ramsey number R(3,10), which is 40 or 41.',
    ],
  },
  bookshelf: {
    title: 'Two thousand books',
    body: [
      'Philosophy, medicine, pharmacology. I read a lot: 2,000+ books.',
      'The two blank spines are mine. Two books I have written, unpublished.',
    ],
  },
  dresser: {
    title: 'Endurance',
    body: ['Boxing. Running: 5K under 25 minutes, 10K around 48 to 50.'],
  },
  bike: {
    title: 'Swim, bike, run',
    body: ['Training for a triathlon. Scroll faster, the wheels spin faster.'],
  },
  telescope: {
    title: 'Looking up, looking out',
    body: ['National finalist, NASO national astronomy competition, 2025.'],
    hint: 'Click the telescope for the sky. Click the window for what comes next.',
  },
  cutaway: {
    title: 'The room, from outside',
    body: ['Every object in here is something I did. The stairs go down into what came before.'],
  },
  stairs: {
    title: 'The way down',
    body: ['Earlier attempts, one step each.'],
  },
  soon: {
    title: 'More soon',
    body: ['The lower steps are empty for now.'],
    links: [{ label: 'github.com/immortal71', href: 'https://github.com/immortal71' }],
  },
};

export const STEPS = [
  { step: 1, title: 'Startup #1, grade 11', text: 'Stalled waiting on central bank approval. The paperwork still says PENDING.' },
  { step: 2, title: 'Startup #2', text: 'AI for B2B stores. Funded by an Indian company, shut down because it was too early for the market.' },
  { step: 3, title: 'Stanford Code in Place 2026', text: 'Built Meteor Dodge in Pygame.' },
  { step: 5, title: 'More soon.', text: '' },
];

export const STARS = {
  title: 'NASO national finalist, 2025',
  body: 'The constellation is a drug molecule, sotorasib, docking into the KRAS G12C protein. The case OpenOncology’s demo uses.',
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
  title: 'You caught the fly',
  text: 'FlyBrain: an open-world game where a fly is driven by its real connectome (in progress).',
};
