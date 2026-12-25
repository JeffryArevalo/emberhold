/* ============================================================
   FINDING THE WAY
   One square per meter. Roads are cheap, deep snow costs more, houses
   are walls. Used by people, dogs, wolves and raiders.
   ============================================================ */
const ROADS = (() => {                  // [x0, z0, x1, z1, width, needs ring]; circles as [radius, width, needs ring]
  const L = [], at = (a, r) => [Math.cos(a * Math.PI / 180) * r, Math.sin(a * Math.PI / 180) * r]; for (const a of [30, 90, 150, 210, 270, 330]) L.push([...at(a, 7.4), ...at(a, 17.2), .8, 2]); for (const a of [0, 36, 90, 144, 180, 216, 270, 324]) L.push([...at(a, 17.2), ...at(a, 26.4), .75, 3]);
  L.push([0, 7, 0, 58, 1.35, 1], [0, -26, 0, -43, .8, 4], [...at(222, 26.4), ...at(222, 33), .9, 3], [...at(318, 26.4), ...at(318, 33), .9, 3], [...at(45, 26.4), 23.2, 23.8, .8, 3], [...at(112, 26.4), ...at(112, 29.5), .7, 3], [...at(69, 26.4), ...at(69, 29.5), .7, 3]); return { lines: L, rings: [[8.2, 1, 1], [17.2, .75, 2], [26.4, .7, 3]] };
})();
const FOOT = { _: [2.9, 1.9, 2.4], coalmine: [3.4, 2, 3], ironmine: [3.4, 2, 3], watchtower: [1.5, 1.5, 1.5], beacon: [3, 2.2, 3], sawmill: [3.4, 1.3, 2.4], hall: [3.1, 2.6, 2.6] };            // half width, front, back
const Nav = {
  N: 128, O: 64, WALL: 90, base: null, cost: null, g: null, from: null, seen: null, run: 0, heap: null, key: '',
  init() {
    const N = this.N, c = this.base = new Uint8Array(N * N); this.cost = new Uint8Array(N * N); this.g = new Float32Array(N * N); this.from = new Int32Array(N * N); this.seen = new Uint32Array(N * N); this.heap = [];
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = i - this.O + .5, z = j - this.O + .5, r = Math.hypot(x, z), north = -z / (r + .01); let v = r < 9.4 ? 2 : r < 34 ? 5 : 8; for (const [R, w] of ROADS.rings) if (Math.abs(r - R) < w + .35) v = 2; if (r > 36 && north > .28 && !(Math.abs(x) < 3.5 && z > -50) && Math.hypot(x, z + 47) > 5.5) v = this.WALL; if (Math.hypot(x - 27, (z - 33) * 1.25) < 9.5) v = 12; if (r < 4.6) v = this.WALL; c[j * N + i] = v; }
    for (const [x0, z0, x1, z1, w] of ROADS.lines) { const l = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(l * 2); for (let k = 0; k <= n; k++) for (let q = -1; q <= 1; q++) { const t = k / n, x = lerp(x0, x1, t) - (z1 - z0) / l * q * w * .7, z = lerp(z0, z1, t) + (x1 - x0) / l * q * w * .7, o = this.cell(x, z); if (o >= 0 && c[o] < this.WALL) c[o] = 2; } }
  },
  cell(x, z) { const i = Math.floor(x + this.O), j = Math.floor(z + this.O); return i < 0 || j < 0 || i >= this.N || j >= this.N ? -1 : j * this.N + i; },
  /* houses: [{pad, k}] */
  update(list) {
    if (!this.base) this.init(); const key = list.map(b => b.pad + b.k).join(); if (key === this.key) return; this.key = key; this.cost.set(this.base); const N = this.N; for (const b of list) { const p = PAD[b.pad], [w, f, k] = FOOT[b.k] || FOOT._, c = Math.cos(p.yaw), s = Math.sin(p.yaw); for (let v = -k; v <= f; v += .5) for (let u = -w; u <= w; u += .5) { const o = this.cell(p.x + u * c + v * s, p.z + v * c - u * s); if (o >= 0) this.cost[o] = this.WALL; } }
  },
  path(x0, z0, x1, z1) {
    if (!this.base) this.update([]); const N = this.N, C = this.cost, lim = v => clamp(v, -this.O + 1, this.O - 2), a = this.cell(lim(x0), lim(z0)), b = this.cell(lim(x1), lim(z1)); if (a === b) return [[x1, z1]]; const g = this.g, from = this.from, seen = this.seen, H = this.heap; H.length = 0; const run = this.run += 2, bi = b % N, bj = b / N | 0, h = o => { const dx = Math.abs(o % N - bi), dz = Math.abs((o / N | 0) - bj); return (Math.max(dx, dz) + .414 * Math.min(dx, dz)) * 2; };
    const push = (o, f) => { let i = H.length; H.push([f, o]); while (i) { const p = i - 1 >> 1; if (H[p][0] <= f) break; H[i] = H[p]; H[p] = [f, o]; i = p; } if (H[i][1] !== o) H[i] = [f, o]; }, pop = () => { const top = H[0], e = H.pop(); if (H.length) { let i = 0; const n = H.length; for (;;) { let c = i * 2 + 1; if (c >= n) break; if (c + 1 < n && H[c + 1][0] < H[c][0]) c++; if (H[c][0] >= e[0]) break; H[i] = H[c]; i = c; } H[i] = e; } return top; };
    g[a] = 0; seen[a] = run; from[a] = -1; push(a, h(a)); while (H.length) { const [, o] = pop(); if (o === b) break; if (seen[o] === run + 1) continue; seen[o] = run + 1; const i = o % N, j = o / N | 0; for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { if (!di && !dj) continue; const u = i + di, v = j + dj; if (u < 0 || v < 0 || u >= N || v >= N) continue; const q = v * N + u; if (seen[q] === run + 1) continue; let w = C[q]; if (di && dj) w = Math.max(w, C[o + di], C[o + dj * N]) * 1.414; const ng = g[o] + w; if (seen[q] !== run || ng < g[q]) { g[q] = ng; seen[q] = run; from[q] = o; push(q, ng + h(q)); } } }
    // from squares to a natural line: leave out every point that is not needed, then round the corners
    const L = []; for (let o = b; o >= 0; o = from[o]) L.push(o); L.reverse(); const P = L.map(o => [o % N - this.O + .5, (o / N | 0) - this.O + .5]); P[0] = [x0, z0]; P[P.length - 1] = [x1, z1]; const Q = [P[0]]; let i = 0; while (i < P.length - 1) { let k = i + 1, worst = 0, best = i + 1; for (k = i + 1; k < P.length && k < i + 26; k++) { worst = Math.max(worst, C[L[k]]); if (k > i + 1 && this.free(P[i], P[k], worst)) best = k; } i = best; Q.push(P[i]); }
    if (Q.length < 3) return Q.slice(1); const R = []; for (let k = 1; k < Q.length - 1; k++) { const [px, pz] = Q[k - 1], [x, z] = Q[k], [nx, nz] = Q[k + 1], c1 = Math.min(.45, 1.1 / Math.hypot(px - x, pz - z)), c2 = Math.min(.45, 1.1 / Math.hypot(nx - x, nz - z)); R.push([lerp(x, px, c1), lerp(z, pz, c1)], [lerp(x, nx, c2), lerp(z, nz, c2)]); } R.push(Q[Q.length - 1]); return R;
  },
  free(a, b, worst) { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.ceil(l * 2), C = this.cost; for (let k = 1; k < n; k++) { const t = k / n, o = this.cell(lerp(a[0], b[0], t), lerp(a[1], b[1], t)); if (o >= 0 && C[o] > worst) return false; } return true; },
  /* moves u = {x, z, yaw, path} along its path; true when it has arrived */
  follow(u, step) { while (u.path && u.path.length) { const [tx, tz] = u.path[0], dx = tx - u.x, dz = tz - u.z, l = Math.hypot(dx, dz); if (l > .01) u.yaw = Math.atan2(dx, dz); if (l > step) { u.x += dx / l * step; u.z += dz / l * step; return false; } u.x = tx; u.z = tz; step -= l; u.path.shift(); } u.path = null; return true; },
};
