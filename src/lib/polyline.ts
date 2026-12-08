/**
 * Decoder for DT-017's `route-polylines.json`.
 *
 * The payload is one base64 string per route: varint(zigzag(delta)) pairs of
 * microdegree latitude/longitude, interleaved. It exists so 8,092 drawn lines fit
 * in a few megabytes instead of twenty; the registered table is the CSV, and the
 * manifest carries the hash of both.
 */

function readVarint(bytes: Uint8Array, state: { i: number }): number {
  let shift = 0;
  let result = 0;
  for (;;) {
    const byte = bytes[state.i++];
    result |= (byte & 0x7f) << shift;
    if ((byte & 0x80) === 0) break;
    shift += 7;
    if (shift > 49) throw new Error('polyline varint too long');
  }
  return result;
}

const zigzag = (n: number): number => (n >>> 1) ^ -(n & 1);

export function decodePolyline(encoded: string): [number, number][] {
  if (!encoded) return [];
  const binary = atob(encoded);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);

  const state = { i: 0 };
  let lat = 0;
  let lon = 0;
  const out: [number, number][] = [];
  while (state.i < bytes.length) {
    lat += zigzag(readVarint(bytes, state));
    lon += zigzag(readVarint(bytes, state));
    out.push([lon / 1e6, lat / 1e6]);
  }
  return out;
}
