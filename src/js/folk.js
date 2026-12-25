/* ============================================================
   MOVEMENT
   People and animals are not films: every pose is calculated for the
   exact moment of the picture, and two movements can blend.
   A pose is a short list of joint angles; from it come 8 bones
   (turn as quaternion, place, size) for the painter.
   ============================================================ */
const J_ = { up: 0, lean: 1, side: 2, twist: 3, nod: 4, look: 5, tilt: 6, aL: 7, oL: 8, aR: 9, oR: 10, lL: 11, lR: 12, wide: 13, tool: 14, toolZ: 15, tail: 16, tailUp: 17, jaw: 18, inL: 19, inR: 20, squash: 21, z: 22 }, JN = 23;
const Rig = {
  piv: {
    man: [[0, .62, 0], [0, 1.2, 0], [.27, 1.1, 0], [-.27, 1.1, 0], [.12, .56, 0], [-.12, .56, 0], [-.36, .68, .06], [0, .86, .42]],
    dog: [[0, .52, 0], [0, .74, .36], [0, .66, -.42], [.12, .5, .27], [-.12, .5, .27], [.12, .5, -.3], [-.12, .5, -.3], [0, .74, .6]],
    bear: [[0, .95, 0], [0, 1.15, .85], [0, 1.1, -.85], [.26, .85, .55], [-.26, .85, .55], [.27, .85, -.55], [-.27, .85, -.55], [0, 1.1, 1.25]],
    deer: [[0, 1, 0], [0, 1.12, .42], [0, 1.1, -.5], [.11, .9, .33], [-.11, .9, .33], [.12, .92, -.36], [-.12, .92, -.36], [0, 1.5, .8]],
    owl: [[0, .2, 0], [0, .42, .02], [.13, .36, 0], [-.13, .36, 0]], hare: [[0, .16, 0], [0, .22, .13], [0, .18, -.17], [.05, .13, .1], [-.05, .13, .1], [.06, .14, -.1], [-.06, .14, -.1], [0, .25, .2]],
  },
  a: new Float32Array(JN), b: new Float32Array(JN),
  /* ---------- people; t = seconds, p = step angle, s = personal number 0..1 ---------- */
  man: {
    idle(o, t, p, s) { const q = t * 1.6 + s * 9, w = Math.sin(t * .37 + s * 20); o[0] = Math.sin(q) * .008; o[1] = .02; o[2] = w * .035; o[3] = w * .08; o[4] = Math.sin(t * .5 + s * 7) * .08; o[5] = Math.sin(t * .43 + s * 31) * .5; o[7] = .06 + Math.sin(q) * .03; o[9] = .04 - Math.sin(q) * .03; o[8] = o[10] = .10; o[13] = .05; },
    walk(o, t, p) { const s = Math.sin(p), c = Math.cos(p); o[0] = Math.abs(c) * .045 - .015; o[1] = .07; o[2] = s * .045; o[3] = s * .13; o[5] = -s * .10; o[4] = -.02; o[11] = s * .66; o[12] = -s * .66; o[7] = -s * .55; o[9] = s * .55; o[8] = o[10] = .10; o[14] = 1.35; },
    run(o, t, p) { const s = Math.sin(p), c = Math.cos(p); o[0] = Math.abs(c) * .10 - .02; o[1] = .26; o[2] = s * .04; o[3] = s * .22; o[4] = -.16; o[5] = -s * .18; o[11] = s * .98; o[12] = -s * .98; o[7] = -s * 1.0 + .35; o[9] = s * 1.0 + .35; o[8] = o[10] = .16; },
    carry(o, t, p) { Rig.man.walk(o, t, p); o[7] = o[9] = 1.05; o[8] = o[10] = -.06; o[19] = o[20] = .25; o[1] = .02; o[3] *= .5; },
    hold(o, t, p, s) { Rig.man.idle(o, t, p, s); o[7] = o[9] = 1.05; o[8] = o[10] = -.06; o[19] = o[20] = .25; },
    chop(o, t) { const k = (t * .85) % 1, u = k < .55 ? smooth(0, .55, k) : 1 - smooth(.55, .68, k), hit = k > .68 ? Math.exp(-(k - .68) * 16) : 0; o[1] = .12 - u * .24 + (1 - u) * .14; o[3] = u * .30; o[4] = .10; o[7] = lerp(.95, 2.75, u) - hit * .10; o[9] = lerp(.90, 2.85, u) - hit * .10; o[8] = -.12; o[10] = -.05; o[19] = o[20] = .30; o[14] = lerp(-.10, .85, u); o[11] = .30; o[12] = -.28; o[0] = -.02 - (1 - u) * .03; o[13] = .1; },
    mine(o, t) { const k = (t * .95) % 1, u = k < .5 ? smooth(0, .5, k) : 1 - smooth(.5, .62, k), hit = k > .62 ? Math.exp(-(k - .62) * 18) : 0; o[1] = .02 + (1 - u) * .20; o[3] = u * .4 - .1; o[4] = .06; o[7] = lerp(.85, 2.2, u) - hit * .12; o[9] = lerp(.8, 2.35, u) - hit * .12; o[8] = -.1; o[19] = o[20] = .3; o[14] = lerp(.1, .75, u); o[11] = .34; o[12] = -.30; o[0] = -.03; o[13] = .1; },
    hammer(o, t, p, s) { const k = (t * 1.7 + s) % 1, u = k < .55 ? smooth(0, .55, k) : 1 - smooth(.55, .72, k); o[1] = .16; o[4] = .22; o[7] = .95; o[8] = -.02; o[19] = .3; o[9] = lerp(.75, 1.95, u); o[10] = .05; o[14] = lerp(0, .5, u); o[3] = u * .15; o[11] = .15; o[12] = -.12; },
    saw(o, t) { const u = Math.sin(t * 5.2); o[1] = .28 + u * .06; o[7] = .95 + u * .28; o[9] = .95 + u * .28; o[19] = o[20] = .2; o[11] = .35; o[12] = -.38; o[4] = .12; o[0] = -.03; },
    shovel(o, t, p, s) { const k = (t * .6 + s) % 1, u = smooth(.1, .45, k) * (1 - smooth(.6, .85, k)); o[1] = .34 - u * .24; o[3] = -u * .7; o[7] = lerp(.7, 1.25, u); o[9] = lerp(.45, 1.0, u); o[19] = .3; o[14] = lerp(-.35, .2, u); o[11] = .3; o[12] = -.25; o[4] = .1; },
    stir(o, t) { const a = t * 2.4; o[1] = .12; o[4] = .28; o[9] = 1.05 + Math.sin(a) * .16; o[10] = .10 + Math.cos(a) * .18; o[7] = .3; o[8] = .3; o[19] = .6; o[14] = -.55; o[2] = Math.cos(a) * .03; },
    fish(o, t, p, s) { const j = Math.max(0, Math.sin(t * .7 + s * 9) - .93) * 12; o[1] = .06; o[7] = .95 + j * .25; o[9] = 1.0 + j * .25; o[19] = o[20] = .35; o[4] = .18; o[5] = Math.sin(t * .3) * .12; o[0] = Math.sin(t * 1.4) * .006; },
    warm(o, t, p, s) { const r = Math.sin(t * 7 + s * 8) * (Math.sin(t * .6 + s * 5) > .1 ? 1 : 0); o[0] = Math.sin(t * 1.5) * .008; o[1] = .05; o[7] = 1.15 + r * .06; o[9] = 1.15 - r * .06; o[8] = o[10] = -.05; o[19] = o[20] = .32; o[4] = .04; o[5] = Math.sin(t * .4 + s * 12) * .35; o[2] = Math.sin(t * .5 + s) * .03; },
    sit(o, t, p, s) { o[0] = -.27; o[22] = -.02; o[1] = .02 + Math.sin(t * 1.4 + s) * .01; o[11] = o[12] = 1.38; o[13] = .07; o[7] = o[9] = .72 + Math.sin(t * .6 + s * 3) * .05; o[19] = o[20] = .3; o[5] = Math.sin(t * .4 + s * 17) * .5; o[4] = Math.sin(t * .31 + s * 9) * .08; },
    eat(o, t, p, s) { Rig.man.sit(o, t, p, s); const u = smooth(0, .3, (t * .5 + s) % 1) * (1 - smooth(.5, .7, (t * .5 + s) % 1)); o[9] = .9 + u * 1.0; o[20] = .3 + u * .25; o[4] = .1 - u * .05; o[7] = 1.0; },
    cheer(o, t, p, s) { const q = t * 7.5 + s * 6; o[0] = Math.max(0, Math.sin(q)) * .16; o[7] = 2.75 + Math.sin(q * .5) * .2; o[9] = 2.75 - Math.sin(q * .5) * .2; o[8] = o[10] = .22; o[4] = -.22; o[1] = -.05; o[11] = Math.sin(q) * .2; o[12] = -Math.sin(q) * .2; o[21] = -Math.max(0, -Math.sin(q)) * .06; },
    clap(o, t, p, s) { const q = Math.sin(t * 9 + s * 6); o[7] = o[9] = 1.35; o[19] = o[20] = .22 + q * .18; o[4] = -.06; o[2] = Math.sin(t * 2.2 + s) * .05; },
    shiver(o, t, p, s) { const j = Math.sin(t * 38 + s * 9) * .018; o[1] = .16; o[2] = j; o[3] = j * 1.4; o[7] = 1.02; o[9] = 1.1; o[8] = o[10] = -.08; o[19] = o[20] = .75; o[4] = .20; o[0] = -.02 + j * .3; o[5] = j * 2; },
    ill(o, t, p, s) { const u = smooth(.75, .8, (t * .22 + s) % 1) * (1 - smooth(.9, .97, (t * .22 + s) % 1)), c = Math.sin(t * 16) * u; o[1] = .22 + u * .15 + c * .05; o[4] = .30; o[7] = .25; o[9] = .25 + u * 1.55; o[20] = .3 + u * .3; o[8] = .05; },
    illwalk(o, t, p) { Rig.man.walk(o, t, p); for (let i = 7; i < 13; i++) o[i] *= .55; o[1] = .26; o[4] = .25; o[0] -= .02; },
    talk(o, t, p, s) { Rig.man.idle(o, t, p, s); const u = Math.max(0, Math.sin(t * .9 + s * 14)); o[9] = .2 + u * (1.0 + Math.sin(t * 6) * .25); o[20] = u * .1; o[10] = .1 + u * .2; o[4] = Math.sin(t * 5.2) * .06 * u; o[5] *= .3; },
    wave(o, t, p, s) { Rig.man.idle(o, t, p, s); o[9] = 2.7; o[10] = .35 + Math.sin(t * 9) * .28; o[4] = -.1; o[5] = 0; },
    aim(o, t) { o[9] = 2.2; o[7] = 1.4; o[1] = -.1; o[3] = -.45; o[5] = .45; o[14] = -1.2; o[11] = .35; o[12] = -.35; },
    pet(o, t, p, s) { o[0] = -.20; o[1] = .50; o[4] = .15; o[11] = .9; o[12] = -.5; o[9] = 1.35 + Math.sin(t * 6) * .16; o[7] = .6; o[10] = .1; },
    bow(o, t) { o[1] = .30; o[4] = .42; o[7] = o[9] = .55; o[19] = o[20] = .55; o[0] = Math.sin(t * 1.2) * .006; },
    fall(o, t, p) { const u = clamp(p); o[1] = 1.52 * ease(u); o[0] = -.36 * u; o[7] = 1.6 * u; o[9] = 1.9 * u; o[4] = -.3 * u; },
  },
  /* ---------- animals ---------- */
  dog: {
    idle(o, t, p, s) { o[0] = Math.sin(t * 2.4 + s) * .006; o[4] = Math.sin(t * .6 + s) * .08; o[5] = Math.sin(t * .5 + s * 9) * .5; o[16] = Math.sin(t * 9) * .22; o[18] = .12 + Math.sin(t * 9) * .05; },
    walk(o, t, p) { const s = Math.sin(p); o[0] = Math.abs(Math.cos(p)) * .025; o[11] = s * .55; o[12] = -s * .55; o[7] = -s * .5; o[9] = s * .5; o[2] = s * .03; o[16] = Math.sin(p * .5) * .3; o[4] = -.02 + Math.sin(p * 2) * .03; o[18] = .1; },
    run(o, t, p) { const s = Math.sin(p), c = Math.sin(p + 1.1); o[0] = .06 + s * .06; o[1] = Math.cos(p) * .12; o[11] = s * 1.0; o[12] = c * 1.0; o[7] = -Math.sin(p + .3) * .95; o[9] = -Math.sin(p + 1.3) * .95; o[4] = -.1 - Math.cos(p) * .12; o[16] = 0; o[17] = .3; o[18] = .16; },
    sit(o, t, p, s) { o[1] = -.62; o[0] = -.115; o[22] = -.02; o[7] = o[9] = -.58; o[11] = o[12] = .62; o[4] = .56 + Math.sin(t * .7) * .06; o[5] = Math.sin(t * .45 + s * 7) * .55; o[16] = Math.sin(t * 8) * .4; o[17] = -.5; o[18] = .12 + Math.sin(t * 8.5) * .05; },
    lie(o, t) { o[0] = -.33 + Math.sin(t * 1.3) * .008; o[7] = o[9] = 1.4; o[11] = o[12] = 1.45; o[4] = .1; o[16] = .5; o[17] = -.7; },
    sniff(o, t) { o[1] = .16; o[0] = -.03; o[4] = .95 + Math.sin(t * 11) * .05; o[5] = Math.sin(t * 2) * .3; o[16] = Math.sin(t * 7) * .3; o[7] = .15; o[9] = -.1; },
    howl(o, t) { Rig.dog.sit(o, t, 0, 0); o[4] = -.55 + Math.sin(t * 2) * .05; o[5] = 0; o[18] = .42; o[16] = 0; },
    bark(o, t) { const u = Math.max(0, Math.sin(t * 9)); o[0] = u * .03; o[4] = -.15 - u * .15; o[18] = .1 + u * .45; o[16] = Math.sin(t * 12) * .4; },
    happy(o, t) { const u = Math.abs(Math.sin(t * 6)); o[0] = u * .10; o[1] = -.08 + Math.sin(t * 6) * .06; o[2] = Math.sin(t * 12) * .06; o[16] = Math.sin(t * 20) * .6; o[4] = -.2; o[18] = .25; o[7] = o[9] = -.1 + u * .4; },
    leap(o, t, p) { const u = clamp(p); o[0] = Math.sin(u * Math.PI) * .5; o[1] = lerp(-.4, .35, u); o[7] = o[9] = lerp(1.1, .2, u); o[11] = o[12] = lerp(-.9, .3, u); o[18] = .4; },
    eat(o, t) { o[4] = .98 + Math.max(0, Math.sin(t * 3)) * .08; o[1] = .06; o[18] = Math.max(0, Math.sin(t * 8)) * .15; },
    fall(o, t, p) { const u = ease(clamp(p)); o[2] = 1.5 * u; o[0] = -.32 * u; o[7] = o[11] = .3 * u; o[4] = -.3 * u; },
  },
  owl: { idle(o, t, p, s) { o[5] = Math.round(Math.sin(t * .5 + s) * 2) * .5; o[8] = o[10] = -1.28; }, fly(o, t) { const s = Math.sin(t * 9); o[0] = -s * .05; o[1] = .35; o[4] = -.3; o[8] = o[10] = s * .75; } },
  /* ---------- angles -> bones ---------- */
  q: new Float32Array(4), qa: new Float32Array(4), qb: new Float32Array(4),
  eul(o, x, y, z) { const a = Math.sin(x / 2), b = Math.cos(x / 2), c = Math.sin(y / 2), d = Math.cos(y / 2), e = Math.sin(z / 2), f = Math.cos(z / 2); o[0] = a * d * f + b * c * e; o[1] = b * c * f - a * d * e; o[2] = b * d * e - a * c * f; o[3] = b * d * f + a * c * e; return o; },      // first to the side, then forward, then around
  mul(o, a, b) { const x = a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], y = a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], z = a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], w = a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]; o[0] = x; o[1] = y; o[2] = z; o[3] = w; return o; },
  rot(q, x, y, z, o, i) { const a = q[1] * z - q[2] * y + q[3] * x, b = q[2] * x - q[0] * z + q[3] * y, c = q[0] * y - q[1] * x + q[3] * z; o[i] = x + 2 * (q[1] * c - q[2] * b); o[i + 1] = y + 2 * (q[2] * a - q[0] * c); o[i + 2] = z + 2 * (q[0] * b - q[1] * a); },
  /* writes 8 bones into F at i. kind: man, dog, ... ; two movements with a blend */
  pose(F, i, kind, an, ph, prev, pph, mix, t, s, look = 0) {
    const set = this[kind === 'man' ? 'man' : kind === 'owl' ? 'owl' : 'dog'], a = this.a.fill(0), P = this.piv[kind]; (set[an] || set.idle)(a, t, ph, s); if (mix < 1 && prev) { const b = this.b.fill(0); (set[prev] || set.idle)(b, t, pph, s); const m = mix * mix * (3 - 2 * mix); for (let k = 0; k < JN; k++) a[k] = b[k] + (a[k] - b[k]) * m; }
    a[5] += look; const B = this.qa, L = this.qb, Q = this.q, sq = 1; this.eul(B, a[1], a[3], a[2]); const px = P[0][0], py = P[0][1] + a[0], pz = P[0][2] + a[22]; const put = (b, q, x, y, z, k = 1) => { const o = i + b * 8; F[o] = q[0]; F[o + 1] = q[1]; F[o + 2] = q[2]; F[o + 3] = q[3]; F[o + 4] = x; F[o + 5] = y; F[o + 6] = z; F[o + 7] = k; };
    put(0, B, px, py, pz, sq); const child = (b, x, y, z, par = B, ppx = px, ppy = py, ppz = pz, pi = P[0]) => { this.eul(L, x, y, z); this.mul(Q, par, L); const o = i + b * 8, c = P[b]; this.rot(par, c[0] - pi[0], c[1] - pi[1], c[2] - pi[2], F, o + 4); F[o + 4] += ppx; F[o + 5] += ppy; F[o + 6] += ppz; F[o] = Q[0]; F[o + 1] = Q[1]; F[o + 2] = Q[2]; F[o + 3] = Q[3]; F[o + 7] = 1; };
    if (kind === 'man') {
      child(1, a[4], a[5], a[6]); child(2, -a[7], -a[19] , a[8]); child(3, -a[9], a[20], -a[10]); const lb = this.b; lb[0] = 0; lb[1] = Math.sin(a[3] / 2) * .3; lb[2] = 0; lb[3] = Math.sqrt(1 - lb[1] * lb[1]);         // legs stay under the body, they do not lean with it
      child(4, -a[11], 0, a[13], lb); child(5, -a[12], 0, -a[13], lb); const o = i + 24, ar = this.b; ar[4] = F[o]; ar[5] = F[o + 1]; ar[6] = F[o + 2]; ar[7] = F[o + 3]; const arm = ar.subarray(4, 8); if (a[14] > 8) child(6, a[14] - 9, a[15], 0, lb, F[o + 4], F[o + 5], F[o + 6], P[3]); else child(6, Math.PI * .5 - a[14], a[15], 0, arm, F[o + 4], F[o + 5], F[o + 6], P[3]); if (a[14] > 8) this.rot(arm, P[6][0] - P[3][0], P[6][1] - P[3][1], P[6][2] - P[3][2], F, i + 52), F[i + 52] += F[o + 4], F[i + 53] += F[o + 5], F[i + 54] += F[o + 6]; child(7, 0, 0, 0);
    } else if (kind === 'owl') { child(1, a[4], a[5], 0); child(2, 0, 0, a[8]); child(3, 0, 0, -a[10]); for (let b = 4; b < 8; b++) put(b, B, 0, -99, 0, 0); }
    else { child(1, a[4], a[5], a[6]); child(2, -a[17], a[16], 0); child(3, -a[7], 0, 0); child(4, -a[9], 0, 0); child(5, -a[11], 0, 0); child(6, -a[12], 0, 0); const o = i + 8, ar = this.b; for (let k = 0; k < 4; k++) ar[4 + k] = F[o + k]; child(7, a[18], 0, 0, ar.subarray(4, 8), F[o + 4], F[o + 5], F[o + 6], P[1]); }
  },
};
const rgb = h => { const n = parseInt(h.slice(1), 16); return n; };
const LOOKS = {
  coat: ['#b8402f', '#d09a35', '#2f7f82', '#4f7a4e', '#7a4566', '#3d5a8a', '#b5652f', '#c9b48a', '#5f6f86', '#8c4a3a', '#6b8f9c', '#a03d5a'].map(rgb), dark: ['#5a4636', '#4a4f5e', '#6b5a44', '#3f4a44', '#574452', '#45505f', '#7a5a3a'].map(rgb), hat: ['#c9553c', '#e0b04a', '#3b8a8c', '#6a9a5a', '#8a5a78', '#4a6a9a', '#e8dcc0', '#7a4a34', '#a8b4c4'].map(rgb),
  skin: ['#f6d3b8', '#efc3a0', '#e2ae86', '#cf9468', '#b57a50', '#96603c', '#774a30', '#5c3826'].map(rgb), hair: ['#2b211d', '#4a3024', '#7a4a2a', '#a8642e', '#d0a050', '#8d8d90', '#1d1a1f', '#5e3526'].map(rgb), old: ['#c9ccd2', '#e8e8ea', '#a9adb5'].map(rgb),
};
