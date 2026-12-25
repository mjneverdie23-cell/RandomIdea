/** The ONLY way to load files from public/ (models, textures, audio): the publish step repackages them, so never build URLs by hand. */
import * as THREE from 'three';
import { GLTFLoader, type GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { BASE } from './data.ts';
const cache = new Map<string, Promise<any>>(), once = <T>(k: string, f: () => Promise<T>): Promise<T> => { let p = cache.get(k); if (!p) cache.set(k, p = f()); return p; };
/** path is relative to public/, e.g. 'models/people/a.glb' */
export const fetchAsset = async (path: string): Promise<ArrayBuffer> => { const r = await fetch(BASE + path); if (!r.ok) throw new Error(`${path}: HTTP ${r.status}`); return r.arrayBuffer(); };
const gltf = new GLTFLoader(); gltf.setMeshoptDecoder(MeshoptDecoder);
export const loadGLB = (path: string): Promise<GLTF> => once('g:' + path, async () => gltf.parseAsync(await fetchAsset(path), ''));
export function loadTexture(path: string, o: { srgb?: boolean; repeat?: boolean; aniso?: number } = {}): Promise<THREE.Texture> {
  return once('t:' + path + JSON.stringify(o), async () => {
    const type = path.endsWith('.png') ? 'image/png' : path.endsWith('.webp') ? 'image/webp' : 'image/jpeg', bmp = await createImageBitmap(new Blob([await fetchAsset(path)], { type }), { imageOrientation: 'flipY', colorSpaceConversion: 'none' });
    const t = new THREE.Texture(bmp as any); t.flipY = false; t.colorSpace = o.srgb === false ? THREE.NoColorSpace : THREE.SRGBColorSpace; if (o.repeat !== false) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = o.aniso ?? 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true; return t;
  });
}
