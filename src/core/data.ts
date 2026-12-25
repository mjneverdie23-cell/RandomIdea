/** Loads files from public/data. Every .bin there is raw-deflate compressed (see tools/pipeline). */
export const BASE = (import.meta as any).env?.BASE_URL ?? './';

export async function inflate(buf: ArrayBuffer): Promise<ArrayBuffer> {
  const s = new Blob([buf]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
  return new Response(s).arrayBuffer();
}
/** Bytes of a file under public/. In the packaged build (tools/pack.mjs) binaries are wrapped as base64 JSON, because the host only serves text and images to everyone. */
export async function getBytes(path: string): Promise<ArrayBuffer> {
  const packed = (globalThis as any).__PACKED && /\.(bin|glb|woff2)$/.test(path), r = await fetch(BASE + path + (packed ? '.json' : ''));
  if (!r.ok) throw new Error(`${path}: HTTP ${r.status}`);
  if (!packed) return r.arrayBuffer();
  const s: string = (await r.json())[0], U = Uint8Array as any; if (U.fromBase64) return U.fromBase64(s).buffer;
  const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a.buffer;
}
export type Progress = (file: string, bytes: number) => void;
let onProgress: Progress = () => {};
export function setProgress(p: Progress) { onProgress = p; }

export async function loadBin(name: string): Promise<ArrayBuffer> {
  const b = await getBytes(`data/${name}.bin`); onProgress(name, b.byteLength);
  return inflate(b);
}
export async function loadJson<T = any>(name: string): Promise<T> {
  return JSON.parse(new TextDecoder().decode(await loadBin(name)));
}
