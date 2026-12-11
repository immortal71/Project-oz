// Shared helper for the placeholder views. The real views will replace starView.js / cityView.js.
import * as THREE from 'three';

export function makeStubView({ renderer, container, title, body, bg = 0x0b0e16, accent = 0xe0a458 }) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bg);
  const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);
  camera.position.set(0, 0, 6);

  // A quiet field of points so the stub is not a flat colour.
  const n = 1200, pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const r = 40 + Math.random() * 40, t = Math.random() * Math.PI * 2, p = Math.acos(2 * Math.random() - 1);
    pos.set([r * Math.sin(p) * Math.cos(t), r * Math.sin(p) * Math.sin(t), r * Math.cos(p)], i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const points = new THREE.Points(g, new THREE.PointsMaterial({ color: accent, size: 0.12, sizeAttenuation: true, transparent: true, opacity: 0.7 }));
  scene.add(points);

  const el = document.createElement('div');
  el.className = 'view-stub';
  el.innerHTML = `<h2></h2><p></p>`;
  el.querySelector('h2').textContent = title;
  el.querySelector('p').textContent = body;
  el.hidden = true;
  container.appendChild(el);

  const onResize = () => { camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix(); };
  let isOpen = false;

  return {
    scene, camera,
    get isOpen() { return isOpen; },
    async open() { isOpen = true; el.hidden = false; onResize(); window.addEventListener('resize', onResize); },
    async close() { isOpen = false; el.hidden = true; window.removeEventListener('resize', onResize); },
    update(dt) {
      if (!isOpen) return;
      points.rotation.y += dt * 0.02;
      renderer.render(scene, camera);
    },
    dispose() { g.dispose(); points.material.dispose(); el.remove(); window.removeEventListener('resize', onResize); },
  };
}
