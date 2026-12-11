// STUB. Interface: createStarView({ renderer, container }) -> { open(): Promise, close(): Promise, update(dt), dispose() }
// Owns its own scene + camera and renders itself in update() while open. Will be replaced by the real star view.
import { makeStubView } from './_stub.js';
import { STARS } from '../content.js';

export function createStarView({ renderer, container }) {
  return makeStubView({ renderer, container, title: STARS.title, body: STARS.body, bg: 0x070912, accent: 0xe0c27a });
}
