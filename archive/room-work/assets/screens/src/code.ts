import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

export interface ScreenOptions {
  url: string;
  intensity?: number;
  glass?: number;
}

const loader = new GLTFLoader();
const textures = new THREE.TextureLoader();

/** Load a glTF model and return its scene root. */
export async function loadModel(url: string): Promise<THREE.Group> {
  const gltf = await loader.loadAsync(url);
  gltf.scene.traverse((o) => {
    if ((o as THREE.Mesh).isMesh) {
      o.castShadow = true;
      o.receiveShadow = true;
    }
  });
  return gltf.scene;
}

/** Sharp emissive screen: full mip chain + max anisotropy. */
export function makeScreen(
  renderer: THREE.WebGLRenderer,
  { url, intensity = 1.4, glass = 0.35 }: ScreenOptions,
): THREE.MeshPhysicalMaterial {
  const map = textures.load(url);
  map.colorSpace = THREE.SRGBColorSpace;
  map.flipY = false; // glTF UV convention
  map.anisotropy = renderer.capabilities.getMaxAnisotropy();
  map.generateMipmaps = true;
  map.minFilter = THREE.LinearMipmapLinearFilter;

  return new THREE.MeshPhysicalMaterial({
    color: 0x050607,
    emissive: 0xffffff,
    emissiveMap: map,
    emissiveIntensity: intensity,
    roughness: 0.18,
    clearcoat: glass,
    clearcoatRoughness: 0.06,
  });
}

export function animate(renderer: THREE.WebGLRenderer, scene: THREE.Scene,
  camera: THREE.PerspectiveCamera, controls: OrbitControls): void {
  const clock = new THREE.Clock();
  renderer.setAnimationLoop(() => {
    const dt = Math.min(clock.getDelta(), 1 / 30);
    controls.update(dt);
    renderer.render(scene, camera);
  });
}
