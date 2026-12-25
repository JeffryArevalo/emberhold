/* ============================================================
   THE STAGE
   Keeps the canvas and the beat. Normally the page itself draws; when
   a phone saves power and gives a page only 30 pictures per second, a
   helper (worker) takes over the drawing and keeps 60.
   If the graphics chip cannot keep up, the picture gets a little
   coarser instead of slower, and sharper again when there is room.
   ============================================================ */
const Stage = {
  mode: 'page', period: 1000 / 60, gaps: [], last: 0, pool: [], keep: {}, scale: 1, dead: 0, late: 0, calm: 0, size_: [1, 1, 1], ok: false, hold: 0,
  LEN: 56000,
  init() {
    this.touch = matchMedia('(pointer: coarse)').matches; this.apple = /^Apple/.test(navigator.vendor || ''); this.a = $('#stage'); const gl = this.apple ? null : this.ask(), soft = !!gl; this.opt = { pre: !this.apple, soft, q: soft ? 1 : 2, n: soft ? 1536 : 2048 }; if (!this.take(gl)) return false; const off = !!this.a.transferControlToOffscreen && typeof Worker === 'function'; this.force = /[?&]worker/.test(location.search); this.can = off && (this.force || this.apple);
    document.addEventListener('visibilitychange', () => { this.gaps.length = 0; this.last = 0; if (this.mode === 'worker') document.hidden ? this.w.postMessage({ stop: 1 }) : this.enter(); }); addEventListener('resize', () => this.fit()); try { new ResizeObserver(L => { const q = L[L.length - 1].devicePixelContentBoxSize?.[0]; if (!q) return; this.dots = { w: q.inlineSize, h: q.blockSize, of: innerWidth + '/' + innerHeight + '/' + devicePixelRatio }; this.fit(); }).observe($('#world'), { box: 'device-pixel-content-box' }); } catch (e) { } const tick = t => { requestAnimationFrame(tick); this.beat(t); }; requestAnimationFrame(tick); return this.ok = true;
  },
  /* asks the canvas as a small chip needs it (built into office computers and old phones). On a strong chip that canvas is thrown away and a new one takes its place */
  ask() {
    const g = this.a.getContext('webgl2', { alpha: false, antialias: false, depth: true, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: false }); if (!g) return null; this.chip = String(g.getParameter(g.RENDERER)); const x = /^WebKit|^Mozilla/.test(this.chip) && g.getExtension('WEBGL_debug_renderer_info'); if (x) this.chip = String(g.getParameter(x.UNMASKED_RENDERER_WEBGL));
    if (/Intel(?!.*Arc)|SwiftShader|Basic Render|llvmpipe|Mali-[4T]|Adreno \(TM\) [345]/i.test(this.chip)) return g; g.getExtension('WEBGL_lose_context')?.loseContext(); this.fresh(); return null;
  },
  fresh() { const c = this.a.cloneNode(); this.a.replaceWith(c); this.a = c; },
  take(gl) { if (this.painter) this.fresh(); this.dead = 0; this.painter = Painter(this.a, { ...this.opt, gl }); if (!this.painter) return false; this.a.addEventListener('webglcontextlost', e => e.preventDefault()); this.a.addEventListener('webglcontextrestored', () => { this.painter.make(); }); for (const k in this.keep) this.painter.load(k, this.keep[k]); this.fit(); return true; },
  /* waits for the drawing programs without stopping the page */
  async ready() { let r; while (!(r = this.painter.ready())) await nap(12); return r > 0; },
  load(k, m) { this.keep[k] = m; this.painter.load(k, m); if (this.w) this.w.postMessage({ k, m }); },
  strip(y, h) { const g = this.keep.ground; if (!g) return; if (this.mode === 'page') this.painter.strip(y, h, g.a); if (this.w) this.w.postMessage({ y, h, a: g.a.slice(y * g.n * 4, (y + h) * g.n * 4) }); },
  /* the screen in dots: never more than 3 per point, and never more than the chip can fill. The browser knows exactly how many there are (dots), also where a point is 2.6 dots wide: one dot too few and the whole picture gets soft */
  fit() {
    const w = innerWidth, h = innerHeight, top = Math.min(3, window.devicePixelRatio || 1), cap = Math.min(1, Math.sqrt(4.4e6 / (w * h * top * top))), d = top * cap * this.scale, D = this.dots, q = D && cap === 1 && D.of === w + '/' + h + '/' + devicePixelRatio && Math.abs(D.w - w * top) < 2 && Math.abs(D.h - h * top) < 2 ? D : null, W = q ? q.w : Math.round(w * top * cap), H = q ? q.h : Math.round(h * top * cap); this.size_ = [Math.round(W * this.scale), Math.round(H * this.scale), d, W, H]; Cam.w = w; Cam.h = h; Cam.derive(); if (this.mode === 'page') this.painter?.size(...this.size_); else this.w.postMessage({ size: this.size_ });
  },
  /* while the game is still loading: how sharp may the picture be so that everything still moves smoothly? */
  low() { const w = innerWidth, h = innerHeight, top = Math.min(3, window.devicePixelRatio || 1) * Math.min(1, Math.sqrt(4.4e6 / (w * h * Math.min(9, (window.devicePixelRatio || 1) ** 2)))); return Math.min(1, (top > 1.9 ? 1.4 : .78) / top); },
  probe() {
    const know = this.gaps.length > 9 ? clamp(this.period, 11, 16.7) : 13.4, want = this.touch ? 10.5 : know * .92, P = this.painter,          // phones keep some rest, so that they stay cool
       one = () => { const t = performance.now(); Scene.frame(0, 0, 0); P.finish(); return performance.now() - t; }, mid = n => { const L = []; for (let i = 0; i < n; i++) L.push(one()); return L.sort((a, b) => a - b)[n >> 1]; }, t0 = performance.now(); let t; do t = mid(3); while (performance.now() - t0 < 240 && !(t < want * .7 && performance.now() - t0 > 80));
    for (let i = 0; i < 4 && (t > want * 1.06 || (t < want * .86 && this.scale < 1)); i++) { const s = clamp(this.scale * (want / t) ** .72, this.low(), 1); if (Math.abs(s - this.scale) < .015) break; this.scale = s; this.fit(); mid(1); t = mid(3); } this.hold = 90; this.gaps.length = 0; this.took = [Math.round(performance.now() - t0), +t.toFixed(1), +want.toFixed(1)];
  },
  frame() { const g = this.pool.pop(); return g || new Float32Array(this.LEN); },
  show(f) {
    if (this.mode === 'page') { if (!this.painter.lost()) { this.dead = 0; this.painter.draw(f); } else if (++this.dead > 45) this.take(); this.pool.push(f); return; }          // phones may drop the graphics of a page in the background and never bring them back: start again
    this.w.postMessage({ f }, [f.buffer]); this.owed = false;
  },
  /* ---------- the beat ---------- */
  beat(t) {
    const d = t - this.last; this.last = t; if (d <= 0 || d > 400) { this.gaps.length = 0; if (this.mode === 'page') Game.frame(16.7); return; }
    const g = this.gaps; g.push(d); if (g.length > 40) g.shift(); if (g.length > 9) { const m = [...g].sort((a, b) => a - b)[g.length >> 1], near = [120, 90, 60, 30].map(h => 1000 / h).find(p => Math.abs(p - m) < p * .09); this.period = near || m; }
    if (this.mode === 'worker') { if (g.length === 40 && this.period < 20 && !this.force) { if ((this.turns = (this.turns || 0) + 1) > 3) this.can = false; this.toPage(); } else if (g.length === 40 && !(++this.beats % 30)) this.w.postMessage({ sync: performance.timeOrigin + t + 2 }); return; }
    // Browsers round the time stamps. Whole steps of the refresh rate make every movement even.
    const k = Math.max(1, Math.round(d / this.period)), even = Math.abs(d - k * this.period) < this.period * .4 ? k * this.period : d; this.judge(this.painter.behind(), d); Game.frame(even);
  },
  /* too much work for the graphics chip? */
  judge(n, d) {
    if (this.mode === 'page' && this.can && !this.asking && Game.mode !== 'load' && (this.force || (this.gaps.length === 40 && this.period > 21 && this.late < 3))) return this.choose();          // only 30 pictures per second, although the chip is not busy: the phone saves power
    const c = this.mode === 'page' ? this.painter.cost() : 0; if (c) {          // the browser tells how long the chip works: aim straight at the best sharpness
      if (this.rest > 0) { this.rest--; return; } const T = clamp(this.period, 11, 16.8), want = T * (this.touch ? .7 : .86), s = clamp(this.scale * (want / c) ** .62, this.low(), 1); if (c > T * .96 ? s < this.scale - .008 : c < want * .9 && s > this.scale + .02 && (this.ups = (this.ups || 0) + 1) < 40) { this.scale = s; this.fit(); this.rest = c > T * .96 ? 45 : 150; } return;
    }
    if (this.hold > 0) { this.hold--; return; } if (n > 1 || (d > 24 && n > 0)) { this.late += 1; this.calm = 0; } else { this.late = Math.max(0, this.late - .34); this.calm++; }
    if (this.late > 14) { this.late = 0; this.hold = 90; this.coarser(); } else if (this.calm > 1500 && this.scale < 1 && !this.settled) { this.calm = 0; this.hold = 120; this.settled = this.fell > 2; this.finer(); }
  },
  coarser() { this.fell = (this.fell || 0) + 1; const s = Math.max(this.low(), this.scale * .86); if (s < this.scale - .01) { this.scale = s; this.fit(); } Scene.lean = Math.min(3, (Scene.lean || 0) + 1); },          // only the sharpness: other shaders would stop the picture for a moment
  finer() { this.scale = Math.min(1, this.scale / .9); this.fit(); },
  /* ---------- the helper ---------- */
  code() {
    return `const Painter=${Painter};let P,on=0,T=1000/60,phase=0,n=0,wait=0,sent=0,next=0,lost=0;
const beat=()=>{if(!on)return;const now=performance.now();n=Math.max(n+1,Math.round((now-phase)/T));const b=P&&!P.lost()?P.behind():0;if((!wait||now-sent>250)&&b<3){wait=1;sent=now;postMessage({n,b})}next=setTimeout(beat,Math.max(1,phase+(n+1)*T-performance.now()))};
onmessage=e=>{const m=e.data;if(m.f){if(P){if(!P.lost()){lost=0;P.draw(m.f)}else if(++lost>90)postMessage({ready:0})}wait=0;postMessage({back:m.f},[m.f.buffer])}else if(m.idle)wait=0;
else if(m.canvas){P=Painter(m.canvas,m.opt);if(!P)return postMessage({ready:0});m.canvas.addEventListener('webglcontextlost',e=>e.preventDefault());m.canvas.addEventListener('webglcontextrestored',()=>P.make());const see=()=>{const r=P.ready();r?postMessage({ready:r>0?1:0}):setTimeout(see,12)};see()}
else if(m.k)P.load(m.k,m.m);else if(m.a)P.strip(m.y,m.h,m.a);else if(m.size)P.size(...m.size);
else if(m.sync){let d=(m.sync-performance.timeOrigin-phase)%T;if(d<0)d+=T;if(d>T/2)d-=T;phase+=d*.5}
else if(m.go){phase=m.go-performance.timeOrigin;n=0;wait=0;if(!on){on=1;beat()}}else if(m.stop){on=0;clearTimeout(next)}};`;
  },
  choose() {
    if (this.w) { this.enter(); return; } this.asking = true; const b = this.b = this.a.cloneNode(); b.id = 'stage2'; b.style.opacity = 0; this.a.after(b); let w, done = ok => { done = () => { }; this.asking = false; if (ok) { this.w = w; this.enter(); } else drop(); };
    const drop = () => { const was = this.mode; this.can = false; this.w = null; w?.terminate(); b.remove(); this.b = null; if (was === 'worker') this.toPage(); };
    try {
      const off = b.transferControlToOffscreen(), url = URL.createObjectURL(new Blob([this.code()], { type: 'text/javascript' })); w = new Worker(url); URL.revokeObjectURL(url); w.onerror = () => { done(false); if (this.w) drop(); };
      w.onmessage = ({ data: m }) => {
        if (m.n !== undefined) { const d = clamp(m.n - this.n0, 1, 6); this.n0 = m.n; this.owed = true; if (this.mode === 'worker') { this.judge(m.b, d * 16.7); Game.frame(d * 1000 / 60); } if (this.owed) { this.owed = false; w.postMessage({ idle: 1 }); } }
        else if (m.back) { if (this.pool.length < 3) this.pool.push(m.back); if (this.mode === 'worker' && b.style.opacity !== '1') { b.style.opacity = 1; this.a.style.opacity = 0; } }
        else if (m.ready) { for (const k in this.keep) w.postMessage({ k, m: this.keep[k] }); w.postMessage({ size: this.size_ }); done(true); } else if (m.ready === 0) { done(false); if (this.w) drop(); }
      };
      w.postMessage({ canvas: off, opt: this.opt }, [off]); setTimeout(() => done(false), 8000);
    } catch (e) { done(false); }
  },
  enter() { this.mode = 'worker'; this.gaps.length = 0; this.n0 = 0; this.beats = 0; this.hold = 60; this.late = 0; this.painter.size(1, 1); this.w.postMessage({ size: this.size_ }); this.w.postMessage({ go: performance.timeOrigin + performance.now() + 2 }); },
  toPage() { this.mode = 'page'; this.gaps.length = 0; this.hold = 60; this.w?.postMessage({ stop: 1 }); this.a.style.opacity = 1; if (this.b) this.b.style.opacity = 0; this.fit(); },
};
