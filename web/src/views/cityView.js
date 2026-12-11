// STUB. Interface: createCityView({ renderer, container }) -> { open(): Promise, close(): Promise, update(dt), dispose() }
// Owns its own scene + camera and renders itself in update() while open. Will be replaced by the real science district.
import { makeStubView } from './_stub.js';

export function createCityView({ renderer, container }) {
  return makeStubView({
    renderer, container,
    title: 'The science district',
    body: 'A morning city of biolabs, biocomputing, nanotech and living materials. Two towers stay wrapped: not revealing these yet. Come back later.',
    bg: 0x9fb6c8, accent: 0x0f6e56,
  });
}
