import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

export async function createRoom(canvas: HTMLCanvasElement) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.toneMapping = THREE.AgXToneMapping;
  renderer.shadowMap.enabled = true;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x14161c);

  // Seated eye height, looking down at the desk
  const camera = new THREE.PerspectiveCamera(40, canvas.clientWidth / canvas.clientHeight, 0.05, 50);
  camera.position.set(2.4, 1.35, 3.1);
  camera.lookAt(0, 0.9, 0);

  // Warm desk lamp + cool window fill
  const lamp = new THREE.SpotLight(0xffb070, 6, 0, Math.PI / 3, 0.8, 2);
  lamp.position.set(-1.25, 1.18, -1.38);
  lamp.castShadow = true;
  const fill = new THREE.DirectionalLight(0x9fb8ff, 0.8);
  fill.position.set(3, 4, 2);
  scene.add(lamp, fill, new THREE.HemisphereLight(0xfff1e0, 0x2a2622, 0.35));

  const loader = new GLTFLoader();
  const { scene: room } = await loader.loadAsync('/assets/models/room.glb');
  room.traverse((obj) => {
    if ((obj as THREE.Mesh).isMesh) obj.castShadow = obj.receiveShadow = true;
  });
  scene.add(room);

  renderer.setAnimationLoop(() => renderer.render(scene, camera));
  return { scene, camera, renderer };
}
