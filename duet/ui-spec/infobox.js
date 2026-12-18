// Info box for clicked room objects (duet/ui-spec).
// Plain ES module, no dependencies. Pair it with infobox.css.
//
//   import { createInfoBox } from './infobox.js';
//   const box = createInfoBox({ onCta: (item) => {}, onClose: (item) => {} });
//   box.open({ id, kicker, title, tagline, stats: [{ label, value }], cta: { label, href } }, { side: 'right' });
//   box.close();

const SVG_NS = 'http://www.w3.org/2000/svg';
let uid = 0;

function el(tag, cls, text) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text != null) n.textContent = text;
  return n;
}

function closeIcon() {
  const svg = document.createElementNS(SVG_NS, 'svg');
  svg.setAttribute('viewBox', '0 0 14 14');
  svg.setAttribute('aria-hidden', 'true');
  const path = document.createElementNS(SVG_NS, 'path');
  path.setAttribute('d', 'M1 1l12 12M13 1L1 13');
  path.setAttribute('stroke', 'currentColor');
  path.setAttribute('stroke-width', '1.6');
  path.setAttribute('stroke-linecap', 'round');
  svg.append(path);
  return svg;
}

/** Longest CSS transition on the box, in ms, so close() can wait for it. */
function outDuration(node) {
  const raw = getComputedStyle(node).getPropertyValue('--ib-out').trim();
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) return 120;
  const ms = raw.endsWith('ms') ? parseFloat(raw) : parseFloat(raw) * 1000;
  return Number.isFinite(ms) ? ms : 160;
}

/**
 * Make one info box and add it to the page. Reuse it for every object.
 * @param {object} [opts]
 * @param {HTMLElement} [opts.root=document.body]  where the box is appended
 * @param {(item: object, event: Event) => void} [opts.onCta]  called on CTA press (after href, if any)
 * @param {(item: object|null, reason: string) => void} [opts.onClose]  reason: 'esc' | 'button' | 'api'
 * @param {boolean} [opts.closeOnEsc=true]
 */
export function createInfoBox(opts = {}) {
  const root = opts.root || document.body;
  const id = `ib-${++uid}`;

  const box = el('section', 'ib');
  box.id = id;
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-modal', 'false');
  box.setAttribute('aria-labelledby', `${id}-title`);
  box.setAttribute('aria-describedby', `${id}-tagline`);
  box.tabIndex = -1;
  box.dataset.state = 'closed';
  box.dataset.side = 'right';
  box.hidden = true;

  for (const c of ['tl', 'tr', 'bl', 'br']) box.append(el('span', `ib__corner ib__corner--${c}`));

  const closeBtn = el('button', 'ib__close');
  closeBtn.type = 'button';
  closeBtn.setAttribute('aria-label', 'Close');
  closeBtn.append(closeIcon());

  const body = el('div', 'ib__body');
  const kicker = el('p', 'ib__kicker');
  const title = el('h2', 'ib__title');
  title.id = `${id}-title`;
  const tagline = el('p', 'ib__tagline');
  tagline.id = `${id}-tagline`;
  const stats = el('ul', 'ib__stats');
  const actions = el('div', 'ib__actions');
  body.append(kicker, title, tagline, stats, actions);
  box.append(closeBtn, body);
  root.append(box);

  let current = null;
  let returnFocus = null;
  let hideTimer = 0;

  function fill(item) {
    kicker.textContent = item.kicker || '';
    kicker.hidden = !item.kicker;
    title.textContent = item.title || '';
    tagline.textContent = item.tagline || '';
    tagline.hidden = !item.tagline;

    stats.replaceChildren();
    for (const s of (item.stats || []).slice(0, 3)) {
      const li = el('li', 'ib__stat');
      li.append(el('span', 'ib__stat-label', s.label), el('span', 'ib__stat-value', s.value));
      stats.append(li);
    }
    stats.hidden = !stats.children.length;

    actions.replaceChildren();
    if (item.cta) {
      const cta = el(item.cta.href ? 'a' : 'button', 'ib__cta', item.cta.label);
      if (item.cta.href) {
        cta.href = item.cta.href;
        if (/^https?:/.test(item.cta.href)) { cta.target = '_blank'; cta.rel = 'noopener'; }
      } else {
        cta.type = 'button';
      }
      cta.addEventListener('click', (e) => {
        opts.onCta?.(item, e);
        box.dispatchEvent(new CustomEvent('infobox:cta', { detail: item }));
      });
      actions.append(cta);
    }
    const hint = el('span', 'ib__hint');
    hint.append('Close ', el('kbd', null, 'Esc'));
    actions.append(hint);
  }

  function show(item, side, focus) {
    clearTimeout(hideTimer);
    current = item;
    fill(item);
    box.dataset.side = side === 'left' ? 'left' : 'right';
    box.hidden = false;
    // Two frames so the closed styles are applied before the open ones.
    requestAnimationFrame(() => requestAnimationFrame(() => {
      if (current !== item) return;
      box.dataset.state = 'open';
      if (focus) box.focus({ preventScroll: true });
    }));
    box.dispatchEvent(new CustomEvent('infobox:open', { detail: item }));
  }

  /**
   * Open the box with an item. If it is already open on another item, it
   * closes and reopens so the swap reads as a new card.
   * @param {object} item  { id, kicker, title, tagline, stats, cta }
   * @param {object} [o]   { side: 'left'|'right' (desktop only), focus: true }
   */
  function open(item, o = {}) {
    const focus = o.focus !== false;
    const active = document.activeElement;
    if (active && active !== document.body && !box.contains(active)) returnFocus = active;
    if (box.dataset.state === 'open' && current && current.id !== item.id) {
      hide('swap', false);
      hideTimer = setTimeout(() => show(item, o.side, focus), outDuration(box));
      return;
    }
    if (box.dataset.state === 'open' && current?.id === item.id) return;
    show(item, o.side, focus);
  }

  function hide(reason, restore) {
    if (box.dataset.state !== 'open' && box.hidden) return;
    const item = current;
    box.dataset.state = 'closed';
    clearTimeout(hideTimer);
    hideTimer = setTimeout(() => { box.hidden = true; }, outDuration(box));
    if (reason !== 'swap') {
      current = null;
      if (restore && returnFocus && document.contains(returnFocus)) returnFocus.focus({ preventScroll: true });
      returnFocus = null;
      opts.onClose?.(item, reason);
      box.dispatchEvent(new CustomEvent('infobox:close', { detail: { item, reason } }));
    }
  }

  function close() { hide('api', true); }

  function onKey(e) {
    if (e.key === 'Escape' && box.dataset.state === 'open') {
      e.preventDefault();
      hide('esc', true);
    }
  }
  if (opts.closeOnEsc !== false) document.addEventListener('keydown', onKey);
  closeBtn.addEventListener('click', () => hide('button', true));

  return {
    el: box,
    open,
    close,
    get isOpen() { return box.dataset.state === 'open'; },
    get current() { return current; },
    destroy() {
      clearTimeout(hideTimer);
      document.removeEventListener('keydown', onKey);
      box.remove();
    },
  };
}
