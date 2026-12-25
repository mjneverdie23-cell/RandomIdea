/** Loads files from public/data. Every .bin there is raw-deflate compressed (see tools/pipeline). */
export const BASE = (import.meta as any).env?.BASE_URL ?? './';

export async function inflate(buf: ArrayBuffer): Promise<ArrayBuffer> {
  const s = new Blob([buf]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
  return new Response(s).arrayBuffer();
}
export type Progress = (file: string, bytes: number) => void;
let onProgress: Progress = () => {};
export function setProgress(p: Progress) { onProgress = p; }

export async function loadBin(name: string): Promise<ArrayBuffer> {
  const r = await fetch(`${BASE}data/${name}.bin`);
  if (!r.ok) throw new Error(`data/${name}.bin: HTTP ${r.status}`);
  const b = await r.arrayBuffer(); onProgress(name, b.byteLength);
  return inflate(b);
}
export async function loadJson<T = any>(name: string): Promise<T> {
  return JSON.parse(new TextDecoder().decode(await loadBin(name)));
}
