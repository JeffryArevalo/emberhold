/* ============================================================
   THE LAND
   Shape of the valley, the map of trodden snow, earth and lamp light
   under the settlement, and the long shadows the Furnace throws.
   x = east, z = south, y = up; the Furnace stands at 0, 0.
   ============================================================ */
const GN = 512, PW = 512, PH = 64;
const Land = {
  models: {}, map: new Uint8Array(GN * GN * 4), polar: new Float32Array(PW * PH), lake: [27, 33, 9], beacon: [0, -47], dirty: true,
  async unpack() {                      // models.js -> corners for the graphics chip
    const MODELS = await Parts.need('MODELS'), n = MODELS.n, ni = MODELS.i, raw = await inflate(bytesOf(MODELS.d), n * 20 + ni * 2), v = new Uint8Array(n * 20); let o = 0; const wide = [0, 2, 4, 16, 18];
    for (const c of wide) { let s = 0; for (let k = 0; k < n; k++) { s = s + (raw[o + k] | raw[o + n + k] << 8) & 65535; v[k * 20 + c] = s & 255; v[k * 20 + c + 1] = s >> 8; } o += 2 * n; }
    for (const c of [6, 7, 8, 9, 10, 11, 12, 13, 14, 15]) { let s = 0; for (let k = 0; k < n; k++) v[k * 20 + c] = s = s + raw[o + k] & 255; o += n; }
    const i = new Uint32Array(ni), t = new Float32Array(MODELS.t.length * 3); let s = 0; for (let k = 0; k < ni; k++) i[k] = s = s + (raw[o + k] | raw[o + ni + k] << 8) & 65535;
    MODELS.t.forEach((m, id) => { for (let k = m.f; k < m.f + m.i; k++) i[k] += m.b; t.set([m.f, m.i, m.k], id * 3); this.models[m.name] = Object.assign(m, { id }); }); MODELS.d = ''; return { v: v.buffer, i, t };
  },
  async detail() {                      // height pictures -> slopes and heights for the light
    const im = new Image(); im.src = await Parts.need('DETAIL'); await im.decode(); const n = im.width, d = im.height / n, c = document.createElement('canvas'); c.width = n; c.height = n * d; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); const s = g.getImageData(0, 0, n, n * d).data, a = new Uint8Array(n * n * d * 4);
    for (let l = 0; l < d; l++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const at = (X, Y) => s[((l * n + (Y & n - 1)) * n + (X & n - 1)) * 4], i = ((l * n + y) * n + x) * 4; a[i] = clamp(128 + (at(x - 1, y) - at(x + 1, y)) * 1.5, 0, 255); a[i + 1] = clamp(128 + (at(x, y - 1) - at(x, y + 1)) * 1.5, 0, 255); a[i + 2] = at(x, y); a[i + 3] = 255; }
    c.width = 0; return { n, d, a };
  },
  async peaks() {                       // the relief of the mountains: slope to the right, slope to the front, soft shade
    const im = new Image(); im.src = await Parts.need('PEAKS'); await im.decode(); const w = im.width, h = im.height / 3, c = document.createElement('canvas'); c.width = w; c.height = h * 3; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); const s = g.getImageData(0, 0, w, h * 3).data, a = new Uint8Array(w * h * 4), n = w * h; c.width = 0; for (let i = 0; i < n; i++) { a[i * 4] = s[i * 4]; a[i * 4 + 1] = s[(i + n) * 4]; a[i * 4 + 2] = s[(i + n * 2) * 4]; a[i * 4 + 3] = 255; } return { w, h, a };
  },
  base(x, z) {                          // the valley: flat in the middle, cliffs in the north, soft hills in the south
    const r = Math.hypot(x, z), n = smooth(-.25, .65, -z / (r + .01)), b = fbm2(x * .05 + 3, z * .05, 3) * 1.1 * smooth(14, 40, r), wob = fbm2(x * .06, z * .06 + 40, 3) * 6;
    const gentle = Math.max(0, r - 41 - wob * .7) * .17 + smooth(60, 120, r) * 10 * (1 + fbm2(x * .02, z * .02, 3)), cliff = smooth(37.5, 43, r + wob * .6) * 6.5 + Math.max(0, r - 43) * .22 + smooth(48, 56, r + wob) * 5; let y = b + lerp(gentle, cliff, n);
    const road = smooth(6, 2.5, Math.abs(x + Math.sin(z * .07) * 2)) * smooth(28, 36, z); y = lerp(y, .1 + Math.max(0, z - 50) * .04, road);
    const [lx, lz, lr] = this.lake, q = Math.hypot(x - lx, (z - lz) * 1.25); y = lerp(-.55, y, smooth(lr * .9, lr + 4.5, q)); const [bx, bz] = this.beacon, w = Math.hypot(x - bx, z - bz); y = lerp(7.4, y, smooth(6.5, 12, w)); return y;
  },
  mesh(n = 168) {
    const v = new Float32Array((n + 1) * (n + 1) * 7), idx = new Uint32Array(n * n * 6), f = s => { const a = Math.abs(s); return Math.sign(s) * (a * 62 + a ** 3 * 96 + a ** 9 * 60); }; let o = 0;
    for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const x = f(i / n * 2 - 1), z = f(j / n * 2 - 1), y = this.base(x, z), e = .45, dx = (this.base(x + e, z) - this.base(x - e, z)) / (2 * e), dz = (this.base(x, z + e) - this.base(x, z - e)) / (2 * e), l = Math.hypot(dx, 1, dz); const cav = (this.base(x + 3, z) + this.base(x - 3, z) + this.base(x, z + 3) + this.base(x, z - 3)) / 4 - y; v.set([x, y, z, -dx / l, 1 / l, -dz / l, clamp(1 - cav * .34, .4, 1)], o); o += 7; }
    o = 0; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + 1, c = a + n + 1, d = c + 1; idx.set((i + j) % 2 ? [a, c, b, b, c, d] : [a, c, d, a, d, b], o); o += 6; } return { v, i: idx };
  },
  /* ---------- the ground map: r trodden, g soft shadow at walls, b bare ground, a lamp light ---------- */
  spot(ch, x, z, r, soft, val, add) {
    const k = GN / WORLD, cx = (x + WORLD / 2) * k, cz = (z + WORLD / 2) * k, R = (r + soft) * k, m = this.map; for (let j = Math.max(0, cz - R | 0); j <= Math.min(GN - 1, cz + R + 1); j++) for (let i = Math.max(0, cx - R | 0); i <= Math.min(GN - 1, cx + R + 1); i++) { const d = Math.hypot(i + .5 - cx, j + .5 - cz) / k, w = 1 - smooth(r - soft * .2, r + soft, d); if (w <= 0) continue; const o = (j * GN + i) * 4 + ch, q = w * val * 255; m[o] = add ? Math.min(255, m[o] + q) : Math.max(m[o], q); }
  },
  box(ch, x, z, w, d, yaw, soft, val) {
    const k = GN / WORLD, cx = (x + WORLD / 2) * k, cz = (z + WORLD / 2) * k, R = (Math.hypot(w, d) + soft) * k, m = this.map, c = Math.cos(yaw), s = Math.sin(yaw); for (let j = Math.max(0, cz - R | 0); j <= Math.min(GN - 1, cz + R + 1); j++) for (let i = Math.max(0, cx - R | 0); i <= Math.min(GN - 1, cx + R + 1); i++) { const px = (i + .5 - cx) / k, pz = (j + .5 - cz) / k, u = Math.abs(px * c - pz * s) - w, v = Math.abs(px * s + pz * c) - d, e = Math.hypot(Math.max(u, 0), Math.max(v, 0)) + Math.min(0, Math.max(u, v)), t = 1 - smooth(-.1, soft, e); if (t <= 0) continue; const o = (j * GN + i) * 4 + ch; m[o] = Math.max(m[o], t * val * 255); }
  },
  path(x0, z0, x1, z1, w = .7, val = .85, bend = 0) { const l = Math.hypot(x1 - x0, z1 - z0), n = Math.max(2, l / .5 | 0), nx = -(z1 - z0) / l, nz = (x1 - x0) / l; for (let i = 0; i <= n; i++) { const t = i / n, q = Math.sin(t * Math.PI) * bend + noise2(x0 + t * l * .35, z0) * .5 * Math.sin(t * Math.PI); this.spot(0, lerp(x0, x1, t) + nx * q, lerp(z0, z1, t) + nz * q, w * (.8 + .3 * noise2(i * .4, z1)), .8, val); } },
  snowAt(x, z) { const u = ((x / WORLD + .5) * GN | 0), v = ((z / WORLD + .5) * GN | 0); if (u < 0 || v < 0 || u >= GN || v >= GN) return 1; const o = (v * GN + u) * 4; return (1 - this.map[o] / 255 * .85) * (1 - this.map[o + 2] / 255); },
  ring: 14, soft: 4, dust: 1,
  /* heights around the settlement, once calculated and then only looked up */
  grid() { const n = 132, g = this.hgt = new Float32Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) g[j * n + i] = this.base(i - 66, j - 66); },
  h(x, z) { const u = x + 66, v = z + 66; if (u < 0 || v < 0 || u >= 131 || v >= 131) return this.base(x, z); const i = u | 0, j = v | 0, a = u - i, b = v - j, g = this.hgt, o = j * 132 + i; return (g[o] * (1 - a) + g[o + 1] * a) * (1 - b) + (g[o + 132] * (1 - a) + g[o + 133] * a) * b; },
  y(x, z) { const r = Math.hypot(x, z); return this.h(x, z) + smooth(this.ring - this.soft * .6, this.ring + this.soft * 1.2, r) * this.snowAt(x, z) * .34 * this.dust; },
  /* ---------- how high the shadow of the Furnace light reaches, for every direction and distance ---------- */
  shadows(list, hl) {                   // list of [x, z, half width, wall height, ridge height]
    const P = this.polar.fill(-60); for (const [x, z, w, wall, top] of list) {
      const d = Math.hypot(x, z), a0 = Math.atan2(z, x), span = Math.asin(clamp(w / d, 0, .9)), n = Math.ceil(span / TAU * PW) + 1, c = a0 / TAU * PW;
      for (let k = -n; k <= n; k++) { const i = Math.round(c) + k, off = Math.abs(Math.sin((i / PW) * TAU - a0) * d) / w; if (off > 1) continue; const ht = lerp(top, wall, off), edge = d + w * .55, sl = (ht - hl) / (ht < hl ? edge : Math.max(1, d - w)); for (let j = Math.ceil(edge * .86 / 56 * PH); j < PH; j++) { const r = (j + .5) / PH * 56, h = hl + sl * r, o = j * PW + (i % PW + PW) % PW; if (h > P[o]) P[o] = h; } }
    }
    const q = new Float32Array(PW); for (let i = 0; i < P.length; i++) if (P[i] < -6) P[i] = -6;
    for (let j = 0; j < PH; j++) { const k = 2 + Math.round(j / PH * 9), n = 2 * k + 1, o = j * PW; for (let t = 0; t < 3; t++) { let s = 0; for (let e = -k; e <= k; e++) s += P[o + (e + PW) % PW]; for (let i = 0; i < PW; i++) { q[i] = s / n; s += P[o + (i + k + 1) % PW] - P[o + (i - k + PW) % PW]; } P.set(q, o); } }          // soft edges: three times the average of the neighbours, kept as a running sum
    return { w: PW, h: PH, a: P.slice() };
  },
};
