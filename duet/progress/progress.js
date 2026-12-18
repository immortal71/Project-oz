// progress.js: "explored 3/8" state for the room, with an unlock chime and a finale.
// Plain ES module, no dependencies. Saves to localStorage, emits events.
//
//   import { createProgress, mountCounter, createMarkers } from './progress.js';
//   const progress = createProgress({ ids: ['laptop', 'jar', ...] });
//   progress.on('visit', (e) => console.log(e.detail));   // { id, count, total, first }
//   progress.on('complete', () => openContactCard());
//   progress.visit('laptop');                             // call when an object's info box opens
//
// Events (all CustomEvent, read e.detail):
//   visit     first time an id is visited: { id, count, total, first: true }
//   revisit   an id that was already visited: { id, count, total, first: false }
//   change    any change to the visited set: { visited, count, total, complete }
//   complete  the last id was found: { visited, total, restored } (restored: true when loaded from storage)
//   reset     progress cleared
//   mute      { muted }

const SAVE_VERSION = 1;

export const DEFAULT_IDS = ['laptop', 'jar', 'whiteboard', 'telescope', 'chess', 'cube', 'bookshelf', 'window'];

const here = (p) => { try { return new URL(p, import.meta.url).href; } catch { return p; } };

export const DEFAULT_SOUNDS = {
  unlock: here('./sounds/unlock-chime.mp3'),
  finale: here('./sounds/finale-chime.mp3'),
};

const safeStorage = (s) => {
  try { const k = '__oz_probe__'; s.setItem(k, '1'); s.removeItem(k); return s; } catch { return null; }
};

export const prefersReducedMotion = () =>
  typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;

export function createProgress({
  ids = DEFAULT_IDS,
  storageKey = 'oz.progress',
  storage = typeof localStorage !== 'undefined' ? localStorage : null,
  sounds = DEFAULT_SOUNDS,
  volume = 0.35,
  sync = true, // follow other tabs of the same site
} = {}) {
  const all = [...new Set(ids)];
  const known = new Set(all);
  const store = storage ? safeStorage(storage) : null;
  const target = new EventTarget();
  const emit = (type, detail) => target.dispatchEvent(new CustomEvent(type, { detail }));

  let visited = []; // ids in the order they were found
  let muted = false;
  let completedAt = null;

  const load = () => {
    if (!store) return;
    try {
      const raw = JSON.parse(store.getItem(storageKey) || 'null');
      if (!raw || raw.v !== SAVE_VERSION) return;
      visited = (Array.isArray(raw.visited) ? raw.visited : []).filter((id, i, a) => known.has(id) && a.indexOf(id) === i);
      muted = !!raw.muted;
      completedAt = visited.length === all.length ? raw.completedAt || Date.now() : null;
    } catch { /* bad data: start fresh */ }
  };
  const save = () => {
    if (!store) return;
    try { store.setItem(storageKey, JSON.stringify({ v: SAVE_VERSION, visited, muted, completedAt })); } catch { /* full or blocked */ }
  };
  load();

  // Sound: nothing is created or played until the visitor has clicked or pressed a key.
  let gesture = typeof navigator !== 'undefined' && !!navigator.userActivation?.hasBeenActive;
  const onGesture = () => { gesture = true; removeGesture(); };
  const gestureEvents = ['pointerdown', 'keydown', 'touchend'];
  const removeGesture = () => { if (typeof window !== 'undefined') for (const t of gestureEvents) window.removeEventListener(t, onGesture, true); };
  if (!gesture && typeof window !== 'undefined') for (const t of gestureEvents) window.addEventListener(t, onGesture, { capture: true, passive: true });

  const audio = {};
  const play = (name) => {
    if (muted || !gesture || !sounds?.[name] || typeof Audio === 'undefined') return;
    try {
      const a = audio[name] || (audio[name] = Object.assign(new Audio(sounds[name]), { preload: 'auto' }));
      a.volume = volume; a.currentTime = 0;
      a.play()?.catch?.(() => {});
    } catch { /* no audio: fine */ }
  };

  const snapshot = () => ({ visited: [...visited], count: visited.length, total: all.length, complete: visited.length === all.length });

  const api = {
    get ids() { return [...all]; },
    get visited() { return [...visited]; },
    get count() { return visited.length; },
    get total() { return all.length; },
    get complete() { return all.length > 0 && visited.length === all.length; },
    get muted() { return muted; },
    set muted(v) { muted = !!v; save(); emit('mute', { muted }); },
    get reducedMotion() { return prefersReducedMotion(); },
    has: (id) => visited.includes(id),
    label: () => `Explored ${visited.length}/${all.length}`,

    visit(id) {
      if (!known.has(id)) return false;
      if (visited.includes(id)) { emit('revisit', { id, count: visited.length, total: all.length, first: false }); return false; }
      visited.push(id);
      const done = visited.length === all.length;
      if (done) completedAt = Date.now();
      save();
      emit('visit', { id, count: visited.length, total: all.length, first: true });
      emit('change', snapshot());
      if (done) { play('finale'); emit('complete', { visited: [...visited], total: all.length, restored: false }); }
      else play('unlock');
      return true;
    },

    reset() { visited = []; completedAt = null; save(); emit('reset', {}); emit('change', snapshot()); },

    // Call once the page has added its listeners, so a returning visitor sees their saved state
    // (and the contact card, if they already found everything) without any sound.
    restore() {
      emit('change', snapshot());
      if (api.complete) emit('complete', { visited: [...visited], total: all.length, restored: true });
    },

    on(type, fn) { const h = (e) => fn(e.detail, e); target.addEventListener(type, h); return () => target.removeEventListener(type, h); },
    addEventListener: (...a) => target.addEventListener(...a),
    removeEventListener: (...a) => target.removeEventListener(...a),

    destroy() { removeGesture(); if (typeof window !== 'undefined') window.removeEventListener('storage', onStorage); for (const a of Object.values(audio)) a.pause(); },
  };

  const onStorage = (e) => {
    if (e.key !== storageKey) return;
    const before = visited.length; load();
    if (visited.length !== before) emit('change', snapshot());
  };
  if (sync && store && typeof window !== 'undefined') window.addEventListener('storage', onStorage);

  return api;
}

// ---------- Optional UI helpers (DOM only, still no dependencies) ----------

const CSS = `
.ozp-counter{position:fixed;top:18px;right:18px;z-index:30;display:flex;align-items:center;gap:10px;
  padding:7px 12px 7px 10px;border-radius:999px;background:rgba(22,30,44,.62);color:#ece6da;
  border:1px solid rgba(236,230,218,.16);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
  font:500 12px/1 var(--ozp-font, ui-monospace, "JetBrains Mono", Menlo, monospace);letter-spacing:.08em;text-transform:uppercase;
  user-select:none}
.ozp-counter b{font-weight:600;color:#fff;font-variant-numeric:tabular-nums}
.ozp-dots{display:flex;gap:4px}
.ozp-dots i{width:6px;height:6px;border-radius:50%;background:rgba(236,230,218,.22);transition:background .3s,transform .3s}
.ozp-dots i.on{background:#a9bfa3}
.ozp-counter button{all:unset;cursor:pointer;opacity:.6;font-size:10px;line-height:1;padding:2px 0 2px 8px;border-left:1px solid rgba(236,230,218,.2)}
.ozp-counter button[aria-pressed=false]{text-decoration:line-through;opacity:.4}
.ozp-counter button:hover,.ozp-counter button:focus-visible{opacity:1;outline:1px solid rgba(236,230,218,.4);outline-offset:2px;border-radius:4px}
.ozp-counter.ozp-bump .ozp-dots i.last{transform:scale(1.6)}
.ozp-mark{position:absolute;left:0;top:0;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;pointer-events:none;
  background:rgba(22,30,44,.7);border:1px solid rgba(169,191,163,.8);color:#a9bfa3;display:grid;place-items:center;
  font:600 11px/1 system-ui,sans-serif;opacity:0;transition:opacity .4s}
.ozp-mark.on{opacity:.85}
@media (prefers-reduced-motion: reduce){.ozp-dots i,.ozp-mark{transition:none}.ozp-counter.ozp-bump .ozp-dots i.last{transform:none}}
@media (max-width:600px){.ozp-counter{top:auto;bottom:14px;right:50%;transform:translateX(50%)}}
`;
let cssAdded = false;
const addCss = () => {
  if (cssAdded || typeof document === 'undefined') return; cssAdded = true;
  const s = document.createElement('style'); s.dataset.ozProgress = ''; s.textContent = CSS; document.head.appendChild(s);
};

// "EXPLORED 3/8" pill with one dot per object and a mute button. Returns { el, destroy }.
export function mountCounter(progress, parent = document.body, { showMute = true } = {}) {
  addCss();
  const el = document.createElement('div');
  el.className = 'ozp-counter'; el.setAttribute('role', 'status'); el.setAttribute('aria-live', 'polite');
  el.innerHTML = `<span class="ozp-dots" aria-hidden="true"></span><span class="ozp-text">Explored <b>0/0</b></span>${showMute ? '<button type="button" class="ozp-mute"></button>' : ''}`;
  const dots = el.querySelector('.ozp-dots'), num = el.querySelector('b'), mute = el.querySelector('.ozp-mute');
  dots.innerHTML = progress.ids.map(() => '<i></i>').join('');
  const render = () => {
    num.textContent = `${progress.count}/${progress.total}`;
    [...dots.children].forEach((d, i) => { d.classList.toggle('on', i < progress.count); d.classList.toggle('last', i === progress.count - 1); });
    if (mute) { mute.textContent = 'Sound'; mute.setAttribute('aria-pressed', String(!progress.muted)); mute.setAttribute('aria-label', progress.muted ? 'Turn sound on' : 'Turn sound off'); }
  };
  let t;
  const offs = [
    progress.on('change', render), progress.on('mute', render),
    progress.on('visit', () => { if (prefersReducedMotion()) return; el.classList.add('ozp-bump'); clearTimeout(t); t = setTimeout(() => el.classList.remove('ozp-bump'), 350); }),
  ];
  if (mute) mute.addEventListener('click', () => { progress.muted = !progress.muted; });
  render(); parent.appendChild(el);
  return { el, destroy() { offs.forEach((f) => f()); el.remove(); } };
}

// Small check badges over visited objects. The page projects each object to the screen
// (three.js: v.copy(worldPos).project(camera)) and passes pixel positions to update() every frame.
export function createMarkers(progress, container) {
  addCss();
  const els = {};
  for (const id of progress.ids) {
    const m = document.createElement('div'); m.className = 'ozp-mark'; m.textContent = '✓'; m.setAttribute('aria-hidden', 'true');
    container.appendChild(m); els[id] = m;
  }
  return {
    // positions: { id: { x, y, visible } } in CSS pixels relative to container
    update(positions) {
      for (const id of progress.ids) {
        const p = positions[id], m = els[id], on = !!(p && p.visible && progress.has(id));
        m.classList.toggle('on', on);
        if (p) m.style.transform = `translate(${p.x.toFixed(1)}px, ${p.y.toFixed(1)}px)`;
      }
    },
    destroy() { Object.values(els).forEach((m) => m.remove()); },
  };
}
