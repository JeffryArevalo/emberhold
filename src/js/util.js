/* small helpers used everywhere */
const $ = (q, el = document) => el.querySelector(q), $$ = (q, el = document) => [...el.querySelectorAll(q)], TAU = Math.PI * 2;
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, smooth = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); }, ease = t => 1 - (1 - t) ** 3;
const near = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));                                   // glides towards b, the same at any frame rate
const angDiff = (a, b) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
const hash = (x, y = 0) => { let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
const noise2 = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return lerp(lerp(hash(i, j), hash(i + 1, j), u), lerp(hash(i, j + 1), hash(i + 1, j + 1), u), v) * 2 - 1; };
const fbm2 = (x, y, n = 4) => { let s = 0, a = .5; for (let i = 0; i < n; i++) { s += a * noise2(x, y); x = x * 2.03 + 17.1; y = y * 2.03 - 9.7; a *= .5; } return s; };
function Dice(seed) { let s = seed >>> 0 || 1; const f = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; f.int = n => f() * n | 0; f.pick = a => a[f() * a.length | 0]; f.range = (a, b) => a + (b - a) * f(); f.state = v => v === undefined ? s : (s = v); return f; }

/* The page brings the game itself first, and behind it, piece by piece, the large things: models, pictures, sounds (see build.mjs). So the loading bar
   can grow with the download, and the first work begins before everything is here. need() waits until a part has arrived */
const Parts = {
  bits: [], n: 0, seen: null, L: {},
  of(name) { return this.L[name] ||= (() => { const o = {}; o.p = new Promise(r => { o.ok = v => { o.here = true; r(v); }; }); return o; })(); },
  need(name) { return this.of(name).p; }, here(name) { return !!this.of(name).here; }, drop(...L) { for (const n of L) this.L[n].p = Promise.resolve(null); },
  bit(t) { this.bits.push(t); this.n++; this.seen?.(this.n); }, part(name, a, z) { const t = this.bits.slice(a, z).join(''); this.bits.fill('', a, z); this.of(name).ok(JSON.parse(t)); },
};

/* unpacks "deflate" data; the browser's own unpacker where there is one, else this small one */
const bytesOf = b64 => { const s = atob(b64), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return a; };
async function inflate(src, size) {
  if (typeof DecompressionStream === 'function') { try { return new Uint8Array(await new Response(new Blob([src]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer()); } catch (e) { } }
  const out = new Uint8Array(size); let p = 0, o = 0, bit = 0, n = 0; const bits = k => { while (n < k) { bit |= src[p++] << n; n += 8; } const v = bit & (1 << k) - 1; bit >>>= k; n -= k; return v; };
  const tree = L => { const c = new Uint16Array(16), off = new Uint16Array(16), sym = new Uint16Array(L.length); for (const l of L) c[l]++; c[0] = 0; for (let i = 1; i < 16; i++) off[i] = off[i - 1] + c[i - 1]; L.forEach((l, i) => { if (l) sym[off[l]++] = i; }); return { c, sym }; };
  const read = t => { let code = 0, first = 0, idx = 0; for (let l = 1; l < 16; l++) { code |= bits(1); const c = t.c[l]; if (code - c < first) return t.sym[idx + (code - first)]; idx += c; first = first + c << 1; code <<= 1; } return -1; };
  const LB = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], LX = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0], DB = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577], DX = DB.map((v, i) => i < 4 ? 0 : (i >> 1) - 1);
  for (let last = 0; !last;) {
    last = bits(1); const type = bits(2); if (type === 0) { bit = n = 0; const len = src[p] | src[p + 1] << 8; p += 4; out.set(src.subarray(p, p + len), o); p += len; o += len; continue; } let lt, dt;
    if (type === 1) { lt = tree([...Array(288)].map((_, i) => i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8)); dt = tree(Array(30).fill(5)); }
    else { const hl = bits(5) + 257, hd = bits(5) + 1, hc = bits(4) + 4, cl = Array(19).fill(0); for (let i = 0; i < hc; i++) cl[[16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15][i]] = bits(3); const ct = tree(cl), L = []; while (L.length < hl + hd) { const s = read(ct); if (s < 16) L.push(s); else { const v = s === 16 ? L[L.length - 1] : 0; for (let k = s === 16 ? 3 + bits(2) : s === 17 ? 3 + bits(3) : 11 + bits(7); k--;) L.push(v); } } lt = tree(L.slice(0, hl)); dt = tree(L.slice(hl)); }
    for (;;) { let s = read(lt); if (s < 256) out[o++] = s; else if (s === 256) break; else { s -= 257; let len = LB[s] + bits(LX[s]); const d = read(dt), dist = DB[d] + bits(DX[d]); while (len--) { out[o] = out[o - dist]; o++; } } }
  }
  return out;
}
