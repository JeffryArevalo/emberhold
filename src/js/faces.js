/* ============================================================
   PORTRAITS
   Everybody in the settlement gets a picture of their own, taken with
   the painter of the game: same coat, same hat, same face. Eight
   people stand in one row, one row is taken at a time, so nothing
   stops moving.
   ============================================================ */
const Faces = {
  ROW: 8, SIZE: 132, places: new Map(), todo: new Set(), ready: new Set(), rows: [], busy: null, n: 0,
  reset() { this.places.clear(); this.todo.clear(); this.ready.clear(); this.busy = null; if (this.css) this.css.textContent = ''; this.rows = []; },
  /* the picture of somebody, or a general one as long as theirs is not finished */
  of(p, more = '', style = '') { const i = this.places.get(p.id); if (i === undefined || !this.ready.has(i)) return I(crewLine(p), more).replace('class="', `style="${style}" class="`); return `<i class="ic mug fr${i / this.ROW | 0} ${more}" style="background-position:${i % this.ROW / (this.ROW - 1) * 100}% 0;${style}"></i>`; },
  tick() {
    const sim = Scene.sim, P = Stage.painter; if (!sim || !P || P.lost()) return; if (this.busy) { const a = P.developed(); if (a) this.paste(a, this.busy); return; }
    if (++this.n % 12 === 0) for (const p of sim.s.p) if (!this.places.has(p.id)) { const i = this.places.size; this.places.set(p.id, i); this.todo.add(i / this.ROW | 0); } if (this.todo.size && !Show.on) { const r = Math.min(...this.todo); this.todo.delete(r); this.take(r, P); }
  },
  take(r, P) {
    const F = this.F ||= new Float32Array(1400), L = [...this.places].filter(([, i]) => (i / this.ROW | 0) === r).map(([id, i]) => [Scene.sim.s.p.find(p => p.id === id), i % this.ROW]).filter(q => q[0]), N = this.ROW, px = this.SIZE * 2, w = 1.06, d = 40, cx = (N - 1) / 2 * w; F.fill(0);
    const set = (i, ...v) => F.set(v, i); set(0, cx, 1.36 + 2.4, d, 2 * Math.atan(w / 2 / d), cx, 1.36, 0, 3); set(8, -.5, .74, .6, 1, 1.9, 1.72, 1.5, 0, .36, .43, .60, 0, .24, .22, .26, 0, .5, .6, .8, .05, 1, .5, .17, 0, 6, .01, .1, 0, .3, .1, 0, 0, 0, 0, .95, 1.14, .085, .125, .27, 0, .085, .125, .27, 0, 1, 1, 1, .22, cx, 0, 0, 5.4); F[89] = 20; F[90] = 80;
    const T = new Map(), A = []; for (const [p, x] of L) { const f = Crowd.figure(p, 0, 0), row = A.length; f.yaw = (hash(p.id, 21) - .5) * .7; const a = new Float32Array(64); Rig.pose(a, 0, 'man', 'idle', 0, 'idle', 0, 1, 1 + f.s * 3, f.s); A.push(a); for (const m of [f.body, f.head]) { if (!T.has(m)) T.set(m, []); T.get(m).push([x * w, 0, 0, f.yaw, 1, row, 0, 0, ...f.c]); } }
    let b = HEAD, o = HEAD + T.size * 6, n = 0; F[72] = HEAD; F[73] = T.size; F[74] = o; for (const [m, l] of T) { F.set([Land.models[m].id, n, l.length, n, l.length, 1], b); b += 6; for (const v of l) { F.set(v, o); o += 12; } n += l.length; } F[75] = n; F[76] = o; F[77] = A.length; for (const a of A) { F.set(a, o); o += 64; } F[78] = F[80] = F[82] = o; this.busy = { r, L }; P.photo(F, px * N, px);
  },
  paste(a, { r, L }) {
    this.busy = null; const W = this.SIZE * 2 * this.ROW, H = this.SIZE * 2, one = this.one ||= document.createElement('canvas'), two = this.two ||= document.createElement('canvas'), cpu = { willReadFrequently: true }, rows = this.rows, im = new ImageData(W, H); one.width = W; one.height = H; two.width = W / 2; two.height = H / 2; for (let y = 0; y < H; y++) im.data.set(a.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4); for (let i = 3; i < im.data.length; i += 4) im.data[i] = 255; one.getContext('2d', cpu).putImageData(im, 0, 0); const g = two.getContext('2d', cpu); g.imageSmoothingQuality = 'high'; g.drawImage(one, 0, 0, W / 2, H / 2);
    const put = url => { if (rows !== this.rows) return; if (!this.css) { this.css = document.createElement('style'); document.head.append(this.css); } rows[r] = `.fr${r}{background-image:url(${url})}`; this.css.textContent = rows.filter(Boolean).join(''); for (const [, x] of L) this.ready.add(r * this.ROW + x); };
    two.toBlob(b => { const f = new FileReader(); f.onload = () => put(f.result); f.readAsDataURL(b); }, 'image/jpeg', .9);          // packed beside the game, so that no picture comes late
  },
};
