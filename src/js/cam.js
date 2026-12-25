/* ============================================================
   THE CAMERA
   Drag moves the land exactly with the finger, two fingers zoom and
   turn, letting go lets it glide. fly() travels to a place.
   ============================================================ */
const Cam = {
  x: 0, y: 1, z: 5, dist: 58, yaw: 0, tilt: null, w: 390, h: 664, cover: 0, cover_: 0, side: 0, side_: 0, vx: 0, vz: 0, fly_: null, follow: null, shake: 0, near: 17, far: 118, e: [0, 0, 0], f: [0, 0, 0], s: [1, 0, 0], u: [0, 1, 0], tx: .2, ty: .27, locked: false, look: [0, 1, 0], ox: 0, oy: 0, rim: 38, own: 0,          // rim = how far from the Furnace, own = when a finger moved it last
  map: null, pitch() { return (this.map ? this.map.pitch() : this.tilt ?? lerp(34, 53, smooth(20, 84, this.dist))) * Math.PI / 180; },
  derive() {
    this.ox = this.oy = 0;
    const asp = this.w / this.h, fov = asp < .8 ? 34 : asp < 1.2 ? 32 : 28; this.fov = fov * Math.PI / 180; const p = this.pitch(), cy = Math.cos(this.yaw), sy = Math.sin(this.yaw), cp = Math.cos(p), sp = Math.sin(p), d = this.dist, q = this.cover_ * .5 * d * 2 * Math.tan(this.fov / 2) / Math.max(.35, sp), k = this.shake * this.shake, T = performance.now() / 1000;
    const w = this.side_ * d * Math.tan(this.fov / 2) * asp, lx = this.x + sy * q + cy * w + Math.sin(T * 47) * k * .5, lz = this.z + cy * q - sy * w + Math.sin(T * 53 + 1) * k * .5, ly = this.y + Math.sin(T * 61 + 2) * k * .4; this.look[0] = lx; this.look[1] = ly; this.look[2] = lz; this.e[0] = lx + sy * cp * d; this.e[1] = ly + sp * d; this.e[2] = lz + cy * cp * d; this.f[0] = -sy * cp; this.f[1] = -sp; this.f[2] = -cy * cp; this.s[0] = cy; this.s[1] = 0; this.s[2] = -sy; this.u[0] = -sy * sp; this.u[1] = cp; this.u[2] = -cy * sp; this.ty = Math.tan(this.fov / 2); this.tx = this.ty * asp;
  },
  /* point of the screen -> place on the ground */
  ground(px, py, h = 0) { const a = (px / this.w * 2 - 1 - this.ox) * this.tx, b = (1 - py / this.h * 2 - this.oy) * this.ty, dx = this.f[0] + this.s[0] * a + this.u[0] * b, dy = this.f[1] + this.u[1] * b, dz = this.f[2] + this.s[2] * a + this.u[2] * b; const t = dy < -.02 ? (h - this.e[1]) / dy : 260; return [this.e[0] + dx * t, this.e[2] + dz * t]; },
  /* place -> point of the screen, and how far away */
  spot(x, y, z) { const a = x - this.e[0], b = y - this.e[1], c = z - this.e[2], d = a * this.f[0] + b * this.f[1] + c * this.f[2], r = a * this.s[0] + c * this.s[2], t = a * this.u[0] + b * this.u[1] + c * this.u[2]; return [((r / d / this.tx + this.ox) * .5 + .5) * this.w, (.5 - (t / d / this.ty + this.oy) * .5) * this.h, d]; },
  /* 1 = can be seen, 2 = may throw a shadow into the picture */
  sees(x, y, z, r) { const a = x - this.e[0], b = y - this.e[1], c = z - this.e[2], d = a * this.f[0] + b * this.f[1] + c * this.f[2]; if (d < -r) return 0; const h = Math.abs(a * this.s[0] + c * this.s[2] + this.ox * d * this.tx) - d * this.tx, v = Math.abs(a * this.u[0] + b * this.u[1] + c * this.u[2] + this.oy * d * this.ty) - d * this.ty; if (h < r * 1.1 && v < r * 1.15) return 3; return h < r + 11 && v < r + 13 ? 2 : 0; },
  fly(x, z, dist, time = 1.2, yaw, tilt) { this.follow = null; this.vx = this.vz = 0; const c = { x: this.x, z: this.z, d: this.dist, w: this.yaw, p: this.pitch() * 180 / Math.PI, y: this.y }; this.fly_ = { c, x, z, d: dist ?? this.dist, w: yaw === undefined ? this.yaw : this.yaw + angDiff(this.yaw, yaw), p: tilt, t: 0, n: time }; return time; },
  step(dt) {
    this.shake = Math.max(0, this.shake - dt * 1.6); this.cover_ = near(this.cover_, this.cover, 9, dt); this.side_ = near(this.side_, this.side, 9, dt); const F = this.fly_; if (F) { F.t += dt; const u = clamp(F.t / F.n), k = u * u * (3 - 2 * u), hop = Math.sin(Math.PI * k) * Math.min(14, Math.hypot(F.x - F.c.x, F.z - F.c.z) * .22); this.x = lerp(F.c.x, F.x, k); this.z = lerp(F.c.z, F.z, k); this.dist = lerp(F.c.d, F.d, k) + hop; this.yaw = lerp(F.c.w, F.w, k); this.y = lerp(F.c.y, F.p === undefined ? 1 : F.y ?? 1, k); this.tilt = F.p === undefined && this.tilt === null ? null : lerp(F.c.p, F.p ?? lerp(34, 53, smooth(20, 84, F.d)), k); if (u >= 1) { this.fly_ = null; if (F.p === undefined) this.tilt = null; F.then?.(); } }
    else if (this.follow) { const f = this.follow; if (f.gone) this.follow = null; else { this.x = near(this.x, f.x, 4, dt); this.z = near(this.z, f.z, 4, dt); } }
    else if (this.vx || this.vz) { this.x += this.vx * dt; this.z += this.vz * dt; const k = Math.exp(-4.6 * dt); this.vx *= k; this.vz *= k; if (Math.hypot(this.vx, this.vz) < .05) this.vx = this.vz = 0; } this.bound(dt); this.derive();
  },
  /* the closest view in which all the places lie inside the box [left, top, right, bottom] of the screen */
  fit(L, [l, t, r, b], dist) {
    const c = Object.assign(Object.create(Cam), { x: 0, y: 1, z: 3, dist, tilt: null, shake: 0, cover_: 0, side_: 0, e: [0, 0, 0], f: [0, 0, 0], s: [1, 0, 0], u: [0, 1, 0], look: [0, 1, 0] });
    for (let i = 0; i < 16; i++) { c.derive(); const Q = L.map(p => c.spot(p.x, .5, p.z)), x = Q.map(q => q[0]), y = Q.map(q => q[1]), x0 = Math.min(...x), x1 = Math.max(...x), y0 = Math.min(...y), y1 = Math.max(...y), k = Math.max((x1 - x0) / (r - l), (y1 - y0) / (b - t)), a = c.ground((l + r) / 2, (t + b) / 2), g = c.ground((x0 + x1) / 2, (y0 + y1) / 2); c.x += g[0] - a[0]; c.z += g[1] - a[1]; c.dist = clamp(c.dist * k ** .85, dist, 240); } return c;
  },
  bound(dt = 0) { if (this.map) return this.map.bound(); const r = Math.hypot(this.x, this.z - (this.z < 0 ? -6 : 4)), R = this.rim; if (r > R && !this.fly_) { const k = dt ? 1 - Math.exp(-9 * dt) : 1, q = lerp(1, R / r, k), cz = this.z < 0 ? -6 : 4; this.x *= q; this.z = cz + (this.z - cz) * q; } this.dist = clamp(this.dist, this.locked ? 4 : this.near, this.fly_ ? Math.max(this.far, this.fly_.c.d) : this.far); },
  /* ---------- fingers: ids with their last places ---------- */
  hands: new Map(), moved: 0,
  /* t: when the finger really moved, also if the page was busy and hears of it later */
  down(id, x, y, t = performance.now()) { this.hands.set(id, { x, y, x0: x, y0: y, t }); if (this.hands.size === 1) this.moved = 0; this.fly_ = this.locked ? this.fly_ : null; this.vx = this.vz = 0; this.trail = []; },
  drag(id, x, y, now = performance.now()) {
    const h = this.hands.get(id); if (!h) return false; const ox = h.x, oy = h.y; h.x = x; h.y = y; this.moved = Math.max(this.moved, Math.hypot(x - h.x0, y - h.y0)); if (this.locked) return true;
    if (this.hands.size === 1) { if (this.moved < 7) return false; this.follow = null; this.own = performance.now(); this.keep(this.ground(ox, oy), x, y); this.trail.push([now, this.x, this.z]); while (this.trail.length > 2 && now - this.trail[0][0] > 90) this.trail.shift(); return true; }
    const L = [...this.hands.values()], o = L.find(q => q !== h); if (!o) return true; const mx = (x + o.x) / 2, my = (y + o.y) / 2, l0 = Math.hypot(ox - o.x, oy - o.y) || 1, l1 = Math.hypot(x - o.x, y - o.y) || 1, a0 = Math.atan2(oy - o.y, ox - o.x), a1 = Math.atan2(y - o.y, x - o.x), g0 = this.ground((ox + o.x) / 2, (oy + o.y) / 2); this.follow = null; this.own = performance.now(); this.moved = 99; this.dist = clamp(this.dist * l0 / l1, this.near, this.far); this.yaw += angDiff(a0, a1); this.derive(); this.keep(g0, mx, my); return true;
  },
  up(id, now = performance.now()) { const h = this.hands.get(id); this.hands.delete(id); if (!h) return null; if (this.hands.size) { this.trail = []; return null; } const T = this.trail || []; if (this.moved > 7 && T.length > 1 && now - T[T.length - 1][0] < 80 && !this.locked) { const a = T[0], b = T[T.length - 1], s = Math.max(.012, (b[0] - a[0]) / 1000); this.vx = clamp((b[1] - a[1]) / s, -90, 90); this.vz = clamp((b[2] - a[2]) / s, -90, 90); } return this.moved < 9 ? { x: h.x0, y: h.y0, ms: now - h.t } : null; },
  zoom(k, px, py) { if (this.locked) return; this.own = performance.now(); const g0 = this.ground(px, py); this.fly_ = null; this.follow = null; this.dist = clamp(this.dist * k, this.near, this.far); this.derive(); this.keep(g0, px, py); },
  /* moves until the place g of the ground lies under the point (x, y) of the screen. On the map every step also tilts the view a little: so three times */
  keep(g, x, y) { for (let i = this.map ? 3 : 1; i--;) { const b = this.ground(x, y); this.x += g[0] - b[0]; this.z += g[1] - b[1]; this.bound(.016); this.derive(); } },
};
