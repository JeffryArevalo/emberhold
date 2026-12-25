/* ============================================================
   SOUND
   Instruments and noises are calculated beforehand (src/audio), the
   band plays the score (score.js) live: quieter while somebody speaks,
   fuller when the settlement grows, and never the same twice.
   ============================================================ */
const SEMI = { c: 0, d: 2, e: 4, f: 5, g: 7, a: 9, b: 11 }, TONES = { '': [0, 4, 7], m: [0, 3, 7], 7: [0, 4, 7, 10], m7: [0, 3, 7, 10], maj7: [0, 4, 7, 11], sus: [0, 5, 7] };
const midi = s => SEMI[s[0]] + (s[1] === '#' ? 1 : s[1] === 'b' ? -1 : 0) + 12 * (+s.slice(-1) + 1);
/* who sits where: [loudness, left to right, share of the hall, how slowly a held note ends] */
const BAND = {
  cello: [.17, .34, .30, .10], violin: [.115, -.34, .38, .09], strings: [.10, 0, .42, .24], shiver: [.10, 0, .35, .2], choir: [.12, 0, .55, .28], flute: [.13, .14, .46, .06], horn: [.18, -.22, .55, .10],
  harp: [.28, -.48, .34], cither: [.19, .48, .26], pizz: [.32, -.2, .24], bass: [.34, .04, .08, .06], piano: [.32, -.12, .34], celesta: [.20, .36, .48], ice: [.15, -.42, .7], bell: [.26, 0, .5], stab: [.22, .1, .28],
  drum: [.37, 0, .22, .13], tom: [.30, .22, .2, .08], rim: [.2, .2, .2], shaker: [.15, .5, .12], sleigh: [.14, -.5, .28], anvil: [.06, .55, .4], swell: [.22, 0, .3], deep: [.46, 0, .3],
};
const CALM = new Set(['day', 'night']), span = (a, b) => a + (b - a) * Math.random();

const BUZZ = { ignite: 45, built: 20, level: [25, 60, 30], place: 12, raid: [50, 70, 50], stolen: 50, blast: 110, storm: [30, 60, 60], medal: [15, 50, 20], goal: 15, dial: 7, no: 9, tech: 20 };
const Sound = {
  ac: null, ready: false, inst: {}, live: 0, last: {}, q: [], deck: null, want: null, grow: 0, days: 0, roads: new Map(), chord: null, loops: {}, clips: {}, words: {}, chats: {}, amb: {},

  /* ---------- switching on: phones only allow sound after a touch ---------- */
  unlock() {
    if (!this.wanted()) return; this.start(); const ac = this.ac; if (!ac) return;
    // iPhones mute web games when the ring switch is on silent, unless the page plays media. It takes both of these: Safari ignores the first one in a window inside another website, and only there does the silent looping clip make the difference.
    try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch (e) { }
    if (/^Apple/.test(navigator.vendor || '')) { if (!this.el) { const el = this.el = document.createElement('audio'); el.setAttribute('playsinline', ''); el.loop = true; el.src = this.silence(); } if (this.el.paused) this.el.play().catch(() => { }); }
    if (ac.state !== 'running') ac.resume().catch(() => { }); else this.nudge(ac);
  },
  nudge(ac) { const now = performance.now(), c = this.clock; if (c && c.ac === ac && now - c.at < 700) return; if (c && c.ac === ac && c.t === ac.currentTime) ac.suspend().then(() => ac.resume()).catch(() => { }); this.clock = { ac, at: now, t: ac.currentTime }; },          // after a call an iPhone can claim to play while its clock stands still
  silence() { const n = 4000, b = new ArrayBuffer(44 + n * 2), v = new DataView(b), w = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); }; w(0, 'RIFF'); v.setUint32(4, 36 + n * 2, true); w(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, 8000, true); v.setUint32(28, 16000, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); w(36, 'data'); v.setUint32(40, n * 2, true); return URL.createObjectURL(new Blob([b], { type: 'audio/wav' })); },
  wanted() { const s = Save.d.set; return s.music || s.sfx || s.voice; },
  changed() { this.apply(); if (this.wanted()) this.unlock(); else this.sleep(); if (!Save.d.set.voice) this.shut(); },
  sleep() { if (this.ac?.state === 'running') this.ac.suspend().catch(() => { }); this.el?.pause(); },
  wake() { if (!this.wanted() || !this.ac) return; if (this.ac.state !== 'running') this.ac.resume().catch(() => { }); if (this.el?.paused) this.el.play().catch(() => { }); },
  start() {
    if (this.ac) return; const A = window.AudioContext || window.webkitAudioContext; if (!A) return; try { this.ac = new A({ latencyHint: 'interactive' }); } catch (e) { try { this.ac = new A(); } catch (e2) { return; } }
    this.wire(this.ac); this.load(); setInterval(() => this.tick(), 55);
  },
  /* the ways from an instrument to the ear */
  wire(ac) {
    const gain = (v, to) => { const g = ac.createGain(); g.gain.value = v; if (to) g.connect(to); return g; }, lid = ac.createWaveShaper(), curve = new Float32Array(2049); for (let i = 0; i < 2049; i++) { const x = (i - 1024) / 512, a = Math.abs(x); curve[i] = Math.sign(x) * (a < .6 ? a : .6 + .39 * Math.tanh((a - .6) / .39)); }
    lid.curve = curve; lid.connect(ac.destination); const half = gain(.5, lid), out = this.out = ac.createDynamicsCompressor(); out.threshold.value = -14; out.knee.value = 12; out.ratio.value = 4; out.attack.value = .004; out.release.value = .2; out.connect(half);          // a soft ceiling, so nothing ever crackles
    this.muffle = ac.createBiquadFilter(); this.muffle.type = 'lowpass'; this.muffle.frequency.value = 16000; this.muffle.connect(out); this.duck = gain(1, this.muffle); const tone = (type, f, g, q = .7) => { const b = ac.createBiquadFilter(); b.type = type; b.frequency.value = f; b.gain.value = g; b.Q.value = q; return b; }, bright = tone('highshelf', 2300, 6.5), mud = tone('peaking', 300, -2.5), deep = tone('lowshelf', 110, -3); this.mus = gain(0, deep); deep.connect(mud); mud.connect(bright); bright.connect(this.duck); this.air = gain(0, this.duck); this.sfx = gain(1, out); this.lips = gain(1, out);
    this.hall = ac.createConvolver(); this.hall.buffer = this.echo(ac, 2.5, .016, 3600, 1); this.hall.connect(gain(.85, this.mus)); this.cliffs = ac.createConvolver(); this.cliffs.buffer = this.echo(ac, 1.9, .035, 2100, 0); this.cliffs.connect(gain(.8, this.sfx)); this.roads.clear(); this.apply();
  },
  /* a hall for the music; for the noises the valley, whose cliffs answer a moment later */
  echo(ac, sec, gap, dark, hall) {
    const r = ac.sampleRate, n = Math.round(sec * r), b = ac.createBuffer(2, n, r); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let y = 0, e = 0; for (let i = 0; i < n; i++) { const t = i / r, k = 1 - Math.exp(-TAU * dark * (1 - .7 * t / sec) / r); y += k * (Math.random() * 2 - 1 - y); d[i] = t < gap ? 0 : y * Math.exp(-t * 6.4 / sec) * (hall ? 1 : .55); } if (!hall) for (const [t, v] of [[.13, .5], [.21, .36], [.34, .3], [.52, .18]]) { const s = Math.round((t + c * .017) * r), m = Math.round(.02 * r); let z = 0; for (let i = 0; i < m; i++) { z += .25 * (Math.random() * 2 - 1 - z); d[s + i] += z * v * 2 * Math.sin(Math.PI * i / m); } } for (let i = 0; i < n; i++) e += d[i] * d[i]; e = 1 / Math.sqrt(e) * .8; for (let i = 0; i < n; i++) d[i] *= e; } return b;
  },
  apply() { const ac = this.ac; if (!ac) return; const t = ac.currentTime, s = Save.d.set, go = (p, v, k = .1) => { p.cancelScheduledValues(t); p.setTargetAtTime(v, t, k); }; go(this.sfx.gain, s.sfx ? .52 : 0); go(this.air.gain, s.sfx ? 1 : 0, .4); go(this.lips.gain, s.voice ? 1 : 0); go(this.mus.gain, s.music ? .8 : 0, .3); go(this.muffle.frequency, this.hushed ? 520 : 16000, .12); },
  hush(on) { if (this.hushed !== !!on) { this.hushed = !!on; this.apply(); } },
  softer(v, t0, t1) { const g = this.duck.gain; g.cancelScheduledValues(t0); g.setTargetAtTime(v, t0, .12); g.setTargetAtTime(1, t1, .5); },

  /* ---------- unpacking ---------- */
  async open(text) {
    const b = bytesOf(text).buffer; if (this.dec === undefined) { const O = window.OfflineAudioContext || window.webkitOfflineAudioContext; try { this.dec = new O(1, 1, 32000); } catch (e) { this.dec = this.ac; } }
    const run = c => new Promise((ok, no) => { const p = c.decodeAudioData(b.slice(0), ok, no); p?.catch?.(no); }); try { return await Promise.race([run(this.dec), nap(5000).then(() => { throw 0; })]); } catch (e) { this.dec = this.ac; try { return await run(this.ac); } catch (e2) { return null; } }
  },
  /* the mp3 format adds a short silence at the front, on every device a different one: find where the sound begins. on = when it gets loud in the original */
  begin(b, on) { const d = b.getChannelData(0), k = on === undefined ? .012 : .12, n = Math.min(d.length, b.sampleRate * .35 | 0); let m = 0, i = 0; for (let j = 0; j < n; j++) m = Math.max(m, Math.abs(d[j])); while (i < n && Math.abs(d[i]) < m * k) i++; return Math.max(0, i / b.sampleRate - (on ?? .0015)); },
  /* held sounds repeat a part of themselves: blend both ends of it, so the seam cannot be heard */
  seam(z) { if (!z.L) return z; const d = z.b.getChannelData(0), r = z.b.sampleRate, s = Math.round((z.off + z.a) * r), e = s + Math.round(z.L * r), n = Math.min(400, s, d.length - e); for (let i = 0; i < n; i++) { const w = i / n; d[s + i] = d[e + i] * (1 - w) + d[s + i] * w; d[s - n + i] = d[s - n + i] * (1 - w) + d[e - n + i] * w; } z.off = s / r - z.a; return z; },
  async load() {
    const first = ['tap', 'sheet', 'close', 'card', 'lever', 'knock', 'fire', 'wind', 'harp', 'strings', 'ice', 'cello', 'bass', 'ignite', 'valve', 'thud', 'hammer'], SAMPLES = await Parts.need('SAMPLES'), jobs = []; for (const k in SAMPLES) SAMPLES[k].forEach((z, i) => jobs.push([k, z, (first.indexOf(k) + 1 || 99) + i * .1])); jobs.sort((a, b) => a[2] - b[2]); let n = 0, half = jobs.filter(j => j[2] < 99).length;
    const work = async () => { while (n < jobs.length) { const [k, z] = jobs[n++], b = await this.open(z[4]); if (b) (this.inst[k] ||= []).push(this.seam({ m: z[0], a: z[1], L: z[2], b, off: this.begin(b, z[3]) })); if (!--half) { this.ready = true; this.turn(); } } }; await Promise.all([work(), work(), work()]); this.ready = true; this.turn(); Parts.drop('SAMPLES'); this.chats = await Parts.need('CHATS'); this.full = true; this.fetch('in0', 'in1', 'in2', 'in3', 'lit');
  },
  /* spoken words are unpacked shortly before they are needed */
  async fetch(...L) { if (!this.ac) return; for (const id of L) if (!this.clips[id] && this.words[id]) this.clips[id] = this.open(this.words[id]); await Promise.all(L.map(id => this.clips[id])); },

  /* ---------- one sound ---------- */
  road(to, wet) { const k = (to === this.sfx ? 's' : to.no) + wet.toFixed(2); let g = this.roads.get(k); if (!g) { g = this.ac.createGain(); g.gain.value = wet; g.connect(to === this.sfx ? this.cliffs : to.wet); this.roads.set(k, g); } return g; },
  shot(z, { v = 1, rate = 1, when = 0, wet = 0, pan = 0, to, len = 0, rel = .08 } = {}) {
    const ac = this.ac; if (!z || !ac || v < .002 || this.live > 72) return; const t = Math.max(ac.currentTime, when), n = ac.createBufferSource(), g = ac.createGain(); let o = g; n.buffer = z.b; n.playbackRate.value = rate; n.connect(g);
    if (z.L) { n.loop = true; n.loopStart = z.off + z.a; n.loopEnd = z.off + z.a + z.L; }
    if (len) { const e = t + len; g.gain.setValueAtTime(len > .9 ? v * .8 : v, t); if (len > .9) { g.gain.linearRampToValueAtTime(v * 1.06, t + len * .45); g.gain.linearRampToValueAtTime(v * .84, e); } else g.gain.setValueAtTime(v, e); g.gain.setTargetAtTime(0, e, rel); } else g.gain.value = v;
    if (pan && ac.createStereoPanner) { o = ac.createStereoPanner(); o.pan.value = clamp(pan, -.9, .9); g.connect(o); } o.connect(to?.dry || to || this.sfx); if (wet) o.connect(this.road(to || this.sfx, wet)); this.live++; n.onended = () => { this.live--; n.disconnect(); g.disconnect(); if (o !== g) o.disconnect(); }; n.start(t, z.off || 0); if (len) n.stop(t + len + rel * 7); return n;
  },
  near(k, m) { const Z = this.inst[k]; if (!Z) return; let z = Z[0]; for (const q of Z) if (Math.abs(q.m - m) < Math.abs(z.m - m)) z = q; return z; },
  note(k, m, o = {}) { const z = this.near(k, m), M = BAND[k]; if (z) return this.shot(z, { ...o, v: (o.v ?? 1) * M[0], rate: Math.pow(2, (m - z.m) / 12), pan: o.pan ?? M[1], wet: o.wet ?? M[2], rel: M[3] || .08, len: z.L ? o.len || 2 : M[3] ? o.len || 0 : 0 }); },
  hit(k, v = 1, o = {}) { const Z = this.inst[k]; if (Z) return this.shot(Z[Math.random() * Z.length | 0], { ...o, v, rate: (o.rate || 1) * (o.exact ? 1 : .96 + Math.random() * .08), when: o.dt ? this.now() + o.dt : 0 }); },
  now() { return this.ac ? this.ac.currentTime : 0; },
  often(k, ms) { const t = performance.now(); if (t - (this.last[k] || -1e4) < ms) return true; this.last[k] = t; return false; },

  /* ---------- the band ---------- */
  parse(name) {
    const S = SONGS[name]; if (S.ok) return S; S.ok = 1; const tr = S.tr || 0, pc = s => (SEMI[s[0].toLowerCase()] + (s[1] === '#' ? 1 : s[1] === 'b' ? -1 : 0) + tr + 12) % 12, P = {};
    for (const k in S.parts) { const p = S.parts[k], q = P[k] = { ch: p.ch.split(' ').map(c => { const m = c.match(/^([A-G][#b]?)(maj7|m7|m|7|sus)?(?:\/([A-G][#b]?))?$/), r = pc(m[1]); return { b: pc(m[3] || m[1]), t: TONES[m[2] || ''].map(x => (x + r) % 12) }; }) }; for (const n in p) if (n !== 'ch') q[n] = p[n].split('|').map(b => { let at = 0; return b.trim().split(' ').map(x => { const [a, l] = x.split(':'), o = { at, len: +l, m: a === 'r' ? 0 : midi(a) + tr }; at += +l; return o; }).filter(o => o.m); }); }
    S.play = S.form.map(([k, ...L]) => k === 'r' ? { rest: L[0] } : { P: P[k], L: L.map(l => { const [inst, what, a, b, ...o] = l.split(' '), O = {}; for (const x of [a, b, ...o]) if (/^\w+=/.test(x || '')) { const [n, v] = x.split('='); O[n] = +v; } return { inst, what, a, n: +b, v: O.v ?? 1, t: O.t || 0, g: O.g || 0, e: O.e || 1, lo: (O.lo || 50) + tr }; }) }); return S;
  },
  /* a wish for a tune. Quiet tunes play to their end before the next one begins; danger does not wait */
  music(name) { if (this.want === name) return; this.want = name; if (CALM.has(name) && this.deck?.calm) return; this.turn(); },
  turn() {
    const ac = this.ac; if (!ac || !this.ready || !this.want || this.deck?.name === this.want) return; const was = this.deck, w = this.want, fast = w === 'danger' || was?.name === 'danger' || w === 'finale' || w === 'intro', t = ac.currentTime; if (was) this.leave(was, fast ? .3 : 1.1);
    const name = w === 'day' ? 'day' + (this.days++ % 3 + 1) : w, dry = ac.createGain(), wet = ac.createGain(); dry.connect(this.mus); wet.connect(this.hall); dry.gain.value = wet.gain.value = SONGS[name].vol || 1; this.deck = { name: w, calm: CALM.has(w), S: this.parse(name), f: 0, b: 0, no: 'd' + (this.no = (this.no || 0) + 1), dry, wet, next: t + (fast ? .15 : was ? 2.2 : .5) };
  },
  leave(d, k) { const t = this.now(); this.q = this.q.filter(e => e.to !== d); for (const g of [d.dry, d.wet]) g.gain.setTargetAtTime(0, t, k); setTimeout(() => { d.dry.disconnect(); d.wet.disconnect(); for (const key of this.roads.keys()) if (key.startsWith(d.no + '0') || key.startsWith(d.no + '1')) this.roads.delete(key); }, k * 7000 + 500); },
  tick() {
    const ac = this.ac; if (!ac || ac.state !== 'running') return; const t = ac.currentTime, d = this.deck; if (d && Save.d.set.music) { if (d.next < t - .3) d.next = t + .1; while (this.deck === d && d.next < t + .4) this.bar(d); }
    for (let i = 0; i < this.q.length;) { const e = this.q[i]; if (e.when < t + .16) { this.q.splice(i, 1); this.note(e.k, e.m, e); } else i++; }
  },
  ladder(c, lo) { const L = []; for (let m = lo; L.length < 12; m++) if (c.t.includes(m % 12)) L.push(m); return L; },
  bar(d) {
    const S = d.S, F = S.play[d.f], b = d.b % 8, u = 30 / S.bpm * (b === 7 && !/danger|storm/.test(d.name) ? 1.025 : 1), t0 = d.next, len = S.bar * u; d.next += len;
    if (++d.b >= (F.rest || F.P.ch.length)) { d.b = 0; d.f = (d.f + 1) % S.play.length; if (!d.f && d.calm) { this.want ||= 'day'; d.name = null; d.last = 1; const n = d.next; this.turn(); if (this.deck !== d) this.deck.next = n; } }
    if (F.rest) return; const i = (d.b || F.P.ch.length) - 1, c = this.chord = F.P.ch[i], arc = 1 + .09 * Math.sin(Math.PI * (b + .5) / 8), R = Math.random, put = (k, m, at, v, l, pan) => this.q.push({ k, m, when: t0 + at + (R() - .5) * .014, v: v * arc * (.93 + R() * .14), len: l, pan, to: d });
    let lead = 1.3; for (const L of F.L) {
      if (L.g > this.grow || i % L.e) continue; const k = L.inst, v = L.v * (L.what === 'mel' ? lead : 1); if (L.what === 'mel') lead = 1; switch (L.what) {
        case 'mel': for (const n of F.P[L.a]?.[i] || []) put(k, n.m + L.t, n.at * u, v * (n.at ? .95 : 1.05), n.len * u * .97); break;
        case 'arp': { const T = this.ladder(c, L.lo), w = len / L.a.length; for (let j = 0; j < L.a.length; j++) if (L.a[j] !== '.') put(k, T[+L.a[j]], j * w, v * (j ? j % 2 ? .78 : .88 : 1), w * .8); break; }
        case 'pad': { const mid = L.n + (S.tr || 0) - 6; c.t.slice(0, L.a).forEach((x, j) => { let m = x; while (m < mid) m += 12; put(k, m, R() * .03, v * (L.a < 3 ? 1.25 : 1), len + .1, (j - (Math.min(L.a, c.t.length) - 1) / 2) * .8); }); if (+L.a > c.t.length) { let m = c.t[0]; while (m < mid) m += 12; put(k, m + 12, .02, v * .7, len + .1, .6); } break; }
        case 'bass': { let r = c.b; while (r < (k === 'bass' ? 35 : 38)) r += 12; const f = c.t.includes((c.b + 7) % 12) ? 7 : c.t.map(x => (x - c.b + 12) % 12).filter(x => x > 2)[0] || 12, w = len / L.a.length; for (let j = 0; j < L.a.length; j++) { const x = L.a[j]; if (x === '.') continue; let e = j + 1; while (e < L.a.length && L.a[e] === '.') e++; put(k, r + (x === '5' ? f > 7 && r > 42 ? f - 12 : f : x === '8' ? 12 : 0), j * w, v * (j ? .85 : 1), (e - j) * w * .95); } break; }
        default: { const w = len / L.a.length; for (let j = 0; j < L.a.length; j++) if (L.a[j] !== '.') put(k, k === 'bell' ? (c.t[0] < 5 ? 60 : 48) + c.t[0] : 60 + (R() - .5) * .4, j * w, v * (L.a[j] === 'x' ? 1 : .55), S.tight || 0); }
      }
    }
  },

  /* ---------- the storyteller ---------- */
  say(id) { const s = this.words[id]; if (!s || !Save.d.set.voice || !this.ac || this.ac.state !== 'running') return 0; const sec = s.length * .75 / 5120, no = this.word = (this.word || 0) + 1; this.fetch(id).then(async () => { const b = await this.clips[id]; if (!b || no !== this.word) return; this.shut(1); const t = this.now(); this.speech = this.shot({ b, off: this.begin(b) }, { to: this.lips, v: .44 }); this.softer(.42, t, t + b.duration - .3); }); const n = { in3: 'lit', lit: 'ch1', warn: 'ch3', ch6: 'frost', frost: 'thaw', thaw: 'ch7', ch7: 'end0', end0: 'end1', end1: 'end2', end2: 'end3', end3: 'end4' }[id] || (id[0] === 'c' ? 'ch' + (+id[2] + 1) : 0); if (n) setTimeout(() => this.fetch(n), 2500); if (id === 'ch1') this.fetch('warn'); return sec; },
  shut(keep) { if (!keep) this.word = (this.word || 0) + 1; if (this.speech) { try { this.speech.stop(this.now() + .02); } catch (e) { } this.speech = null; const t = this.now(); this.duck.gain.cancelScheduledValues(t); this.duck.gain.setTargetAtTime(1, t, .3); } },
  /* a short word from somebody who was tapped */
  async hello(p) { if (!this.full || !Save.d.set.sfx) return; const g = p.a === 1 ? 'k' : SOFT.has(p.n.split(' ')[0]) ? 'f' : 'm', V = this.chats[g], i = p.id % V.length, bad = p.ill || p.sick || Scene.storm > .4 || Game.sim.wx.deg < -45, j = bad && Math.random() < .5 ? 4 : Math.random() * 4 | 0, k = g + i + j, b = await (this.clips[k] ||= this.open(V[i][j])); if (b) this.shot({ b, off: this.begin(b) }, { v: .6, rate: 1 + ((p.id * 37 % 100) / 100 - .5) * (g === 'k' ? .1 : .16), wet: .08 }); },
  async folks(id, v, dt = 0) { await this.fetch(id); const b = await this.clips[id]; if (b) this.shot({ b, off: 0 }, { v, when: this.now() + dt, rate: .97 + Math.random() * .06, wet: .12 }); },

  /* ---------- the interface and big moments; chimes use the chord that is playing right now ---------- */
  tones(lo, ...L) { const T = this.ladder(this.chord || { t: [5, 9, 0] }, lo); return L.map(i => T[i]); },
  run(k, lo, L, gap, v = 1, dt = 0, o = {}) { const t = this.now() + dt; this.tones(lo, ...L).forEach((m, i) => this.note(k, m, { v, when: t + i * gap, ...o })); },
  /* phones that can vibrate: shortly for small things, longer for big ones */
  buzz(n) { if (n && Save.d.set.buzz && Stage.touch && navigator.vibrate) try { navigator.vibrate(n); } catch (e) { } },
  play(name, o = {}) { this.buzz(BUZZ[name]); if (!this.ready || !Save.d.set.sfx || this.ac?.state !== 'running') return; const f = this.fx[name]; if (f) f.call(this, o); else this.hit(name, .5, o); },
  fx: {
    tap() { this.hit('tap', .8); }, sheet() { this.hit('sheet', .42); }, close() { this.hit('close', .5); }, card() { this.hit('card', .42); }, map() { this.hit('paper', .36); }, on() { this.hit('lever', .62, { rate: 1.1 }); }, off() { this.hit('lever', .58, { rate: .88 }); }, no() { if (!this.often('no', 120)) this.hit('knock', .55); },
    dial({ n = 1 }) { if (!this.often('dial', 60)) this.hit('valve', .28, { rate: .8 + .09 * n, exact: 1 }); }, steam() { this.hit('steam', .28); this.hit('lever', .5); }, snow() { this.hit('snow', .95); if (Math.random() < .5) this.hit('slide', .4, { dt: .1 }); },
    gain() { this.hit('snow', .2, { rate: 1.3 }); this.run('harp', 65, [0, 1, 2, 4], .065, .6); this.run('celesta', 77, [0, 2], .13, .5, .1); }, soft() { this.run('piano', 57, [3, 1], .22, 1); }, bad() { this.run('piano', 45, [1, 0], .26, .8); if (!this.often('oh', 5000)) this.folks('oh', .22); },
    go() { this.run('harp', 53, [0, 1, 2, 3, 4, 5, 6], .045, .8); this.note('tom', 60, { v: .8 }); this.hit('ignite', .3, { dt: .1, rate: 1.2 }); }, goal() { this.run('celesta', 72, [1, 2, 4], .11, 1); this.run('harp', 60, [1, 2, 4], .11, .8); this.note('sleigh', 60, { v: .6, when: this.now() + .22 }); },
    medal() { this.run('harp', 53, [0, 1, 2, 3, 4, 5, 6, 7], .04, .8); this.run('horn', 53, [0, 2, 4], 0, .7, .3, { len: .9 }); this.run('celesta', 77, [0, 1, 2, 3], .09, .8, .34); }, tech() { this.run('celesta', 72, [0, 2, 1, 3, 2, 4, 5], .075, .9); this.run('ice', 77, [2], 0, .8, .5); this.hit('card', .3); },
    place() { this.hit('thud', 1.1); this.hit('hammer', .6, { dt: .09 }); }, built() { for (let i = 0; i < 3; i++) this.hit('hammer', .85 - i * .1, { dt: i * .17, rate: 1 + i * .04 }); this.run('cither', 60, [0, 1, 2, 4], .08, 1.4, .52); this.note('tom', 60, { v: 1, when: this.now() + .52 }); }, gone() { this.hit('crumble', .6); },
    beam() { const t = this.now(); this.hit('ignite', .8); this.note('deep', 48, { v: .5 }); this.note('swell', 60, { v: .7 }); this.run('harp', 53, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9], .1, .8, .5); this.note('bell', this.tones(55, 0)[0], { v: .8, when: t + .1 }); this.folks('cheer', .55, .5); },
    level() { const t = this.now(); this.hit('ignite', .7); this.note('drum', 60, { v: 1.1 }); this.note('swell', 60, { v: .9 }); this.run('horn', 48, [0, 1, 2, 3], .02, .9, .35, { len: 1.9 }); this.run('strings', 57, [0, 1, 2, 3], 0, .9, .35, { len: 2.3 }); this.run('harp', 53, [0, 1, 2, 3, 4, 5, 6, 7, 8], .05, .9, .4); this.note('bell', this.tones(55, 0)[0], { v: .7, when: t + .4 }); this.folks('cheer', .34, .55); },
    oath() { this.note('drum', 60, { v: 1.1 }); this.run('choir', 50, [0, 1, 2, 3], 0, 1.2, .05, { len: 3 }); this.run('horn', 48, [0, 2], 0, .9, .05, { len: 2.6 }); this.note('bell', this.tones(50, 0)[0], { v: .8 }); this.hit('ignite', .4); }, bell() { for (const i of [0, 1]) this.note('bell', 55, { v: 2 - i * .5, when: this.now() + i * 1.15 }); },
    chapter() { this.note('deep', 60, { v: .7 }); this.note('bell', this.tones(50, 0)[0], { v: .9 }); this.run('choir', 53, [0, 1, 2], 0, .9, .1, { len: 3.4 }); this.run('strings', 45, [0, 1, 2, 3], 0, .9, .1, { len: 3.6 }); this.run('harp', 53, [0, 2, 3, 4, 5, 6], .12, .6, .35); }, dead() { this.note('bell', 45, { v: 1.1 }); this.run('cello', 50, [1], 0, 1, .5, { len: 2.4 }); this.folks('oh', .2, .15); },
    ignite() { this.hit('ignite', 1, { exact: 1, wet: .15 }); this.note('deep', 60, { v: .6, when: this.now() + .35 }); this.folks('cheer', .32, 1.5); }, out() { this.hit('out', .75, { exact: 1, wet: .1 }); this.run('piano', 38, [1, 0], .5, .9, .5); }, blast() { this.hit('blast', .9, { wet: .25 }); this.folks('oh', .3, .25); },
    howl() { this.hit('howl', .45, { exact: 1, wet: .3 }); this.hit('howl', .16, { dt: 3.1, rate: .86, pan: -.7, wet: .5 }); }, bark() { this.hit('bark', .55, { wet: .15 }); this.hit('bark', .5, { dt: .3, wet: .15 }); }, pant() { this.hit('pant', .4); if (Math.random() < .5) this.hit('bark', .4, { dt: 1, rate: 1.1 }); }, found() { this.fx.bark.call(this); this.fx.gain.call(this); },
    storm() { this.hit('gust', .8, { wet: .1 }); this.hit('gust', .7, { dt: 1.6, rate: .8, pan: .5 }); this.note('deep', 60, { v: .8, when: this.now() + .7 }); }, calm() { this.run('harp', 53, [0, 1, 2, 3, 4, 5, 6, 7], .14, .8); this.run('strings', 53, [0, 1, 2], 0, .7, .2, { len: 3 }); this.folks('cheer', .3, .5); }, dawn() { this.run('celesta', 77, [1, 0, 2], .16, .55); if (Math.random() < .4) this.hit('raven', .14, { pan: span(-.7, .7), wet: .5, dt: .8 }); },
    frost() { this.hit('icecrack', 1, { exact: 1, wet: .3 }); this.note('deep', 60, { v: 1 }); this.hit('gust', .6, { dt: .4, rate: .7 }); }, thaw() { this.hit('drip', .6, { wet: .3 }); this.run('harp', 53, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9], .11, .9, .2); this.run('choir', 57, [0, 1, 2], 0, 1, .2, { len: 4 }); this.note('bell', 60, { v: .8, when: this.now() + .3 }); this.folks('cheer', .5, .7); },
    arrive() { const t = this.now(); for (let i = 0; i < 5; i++) this.note('sleigh', 60, { v: 1.2 - i * .14, when: t + i * .21 }); this.run('harp', 57, [0, 2, 3], .12, .7, .3); this.folks('cheer', .13, .5); }, ask() { const [a, b] = this.tones(72, 2, 1); this.note('bell', a, { v: 1.7 }); this.note('bell', b, { v: 1.5, when: this.now() + .24 }); this.note('celesta', a, { v: 1 }); this.note('celesta', b, { v: .9, when: this.now() + .24 }); }, team() { this.fx.bark.call(this); const t = this.now(); for (let i = 0; i < 7; i++) this.note('sleigh', 60, { v: 1.1 - i * .13, when: t + .35 + i * .16, pan: -.4 + i * .13 }); this.hit('slide', .3, { dt: .4 }); },
    raid({ kind } = {}) { const t = this.now(); this.note('drum', 60, { v: 2 }); for (let i = 0; i < 6; i++) this.note('bell', 67, { v: 1, when: t + i * .2, wet: .2 }); if (kind === 'raider') this.folks('oh', .3, .2); else this.hit('growl', .7, { dt: .25, wet: .2 }); }, stolen() { this.run('stab', 40, [0, 1], .12, 1.7); this.hit('knock', .7); },
  },

  /* ---------- the living valley: what is heard depends on where the camera looks ---------- */
  ears(x, z) { const dx = x - Cam.x, dz = z - Cam.z, c = Math.cos(Cam.yaw), s = Math.sin(Cam.yaw), r = Math.hypot(dx, dz) / 17, h = clamp(46 / Cam.dist, .3, 1.25); return [h * h / (1 + r * r), clamp((dx * c + dz * s) / (Cam.dist * .42), -.85, .85)]; },
  at(kind, x, z, v = 1) {
    if (!this.full || !Save.d.set.sfx || this.ac.state !== 'running') return; const [n, pan] = this.ears(x, z), quiet = Scene.quiet ? .55 : 1; if (kind === 'horn') { const t = this.now(); [[50, 0, .7], [57, .62, 1.5]].forEach(([m, s, l]) => this.note('horn', m, { v: 2.3, when: t + s, len: l, wet: .8 })); return; }
    const K = { chop: ['chop', 1.0, 90], pick: ['pick', .72, 90], hammer: ['hammer', .95, 90], timber: ['timber', .85, 300], bow: ['twang', .6, 60], whoosh: ['whoosh', .8, 60], blast: ['blast', .9, 80], yelp: ['yelp', .6, 120], door: ['door', .72, 80] }[kind]; if (!K || (v *= K[1] * n * quiet) < .012 || this.often('w' + kind, K[2])) return; this.hit(K[0], v, { pan, wet: .10 + .16 * (1 - Math.min(1, n)), rate: .94 + Math.random() * .12 });
  },
  drone(k, v, rate = 1) { const Z = this.inst[k]; if (!Z) return; let l = this.loops[k]; if (!l) { if (v < .003) return; const ac = this.ac, n = ac.createBufferSource(), g = ac.createGain(), z = Z[0]; n.buffer = z.b; n.loop = true; n.loopStart = z.off + z.a; n.loopEnd = z.off + z.a + z.L; g.gain.value = 0; n.connect(g); g.connect(this.air); n.start(0, z.off + z.a + Math.random() * z.L); l = this.loops[k] = { n, g }; } const t = this.now(); l.g.gain.setTargetAtTime(v, t, .45); l.n.playbackRate.setTargetAtTime(rate, t, .8); },
  /* called about three times a second */
  place(storm, fire, frost) {
    if (!this.full || this.ac?.state !== 'running') return; const sim = Game.sim, s = sim.s, h = Scene.now, map = Show.land || Atlas.on, near = clamp(46 / Cam.dist, .35, 1.2), [f] = this.ears(0, 0), awake = clamp((h - 5.5) / 1.5, 0, 1) * clamp((21.5 - h) / 1.5, 0, 1), n = s.p.length; this.hush(Game.stop && Game.mode === 'play');
    if (!this.inst.murmur && !this.mur) { this.mur = 1; this.fetch('murmur').then(async () => { const b = await this.clips.murmur; if (b) this.inst.murmur = [this.seam({ b, off: .046, a: .05, L: 8 })]; }); }
    this.drone('wind', .055 + .12 * storm + (map ? .05 : 0) + .03 * (1.2 - near), .9 + .25 * storm); this.drone('gale', clamp(storm * 1.15 - .15, 0, 1) ** 1.4 * .24 + frost * .05, .86 + .2 * storm); this.drone('fire', map ? 0 : clamp(fire, 0, 1) * Math.min(1, f) * .20, .92 + .06 * s.fur.dial); this.drone('murmur', map || storm > .5 ? 0 : Math.min(1, n / 34) * awake * Math.min(1, f) * .10);
    this.grow = n < 11 ? 0 : n < 19 ? 1 : n < 29 ? 2 : n < 41 ? 3 : 4; if (map || Scene.quiet) return; const t = this.now(), R = Math.random; if (s.lit && s.fur.lv > 2 && fire > .1 && t > (this.puffT || 0)) { this.puffT = t + 1.5 - .16 * s.fur.dial; this.hit('chug', .10 * Math.min(1, f), { rate: .9 }); }
    if (t < (this.lifeT ||= t + 6)) return; this.lifeT = t + 3 + R() * 7; const pan = span(-.8, .8), far = (k, v, rate = 1) => this.hit(k, v, { pan, wet: .55, rate });
    if (frost > .3 && R() < .5) return far('icecrack', .16 + R() * .16, .8 + R() * .4); if (storm > .35) return far('gust', .22 + .3 * storm, .75 + R() * .5); if (awake < .3) return R() < .4 ? far('owl', .10) : R() < .25 ? far('howl', .06, .84) : 0; if (R() < .13) return far('raven', .09);
    const W = s.b.filter(b => sim.crewOf(b).length && /sawmill|workshop|mine|cook/.test(b.k)), b = W[R() * W.length | 0], p = b && PAD[b.pad]; if (!p || h < 6 || h > 19) return; const [v, q] = this.ears(p.x, p.z); if (/saw/.test(b.k)) this.hit('saw', .26 * v, { pan: q, wet: .12 }); else if (/mine/.test(b.k)) for (let i = 0; i < 3; i++) this.hit('pick', .16 * v, { pan: q, wet: .3, dt: i * .55 }); else if (/cook/.test(b.k)) this.note('anvil', 67 + R() * 4, { v: 1.2 * v, pan: q, wet: .1 }); else for (let i = 0; i < 3; i++) this.note('anvil', 60 + R() * .4, { v: (2.4 - i * .5) * v, pan: q, wet: .2, when: t + i * .43 });
  },
};
if (typeof document !== 'undefined' && document.addEventListener) { document.addEventListener('visibilitychange', () => (document.hidden ? Sound.sleep() : Sound.wake())); for (const e of ['pageshow', 'focus']) addEventListener(e, () => Sound.wake()); }
