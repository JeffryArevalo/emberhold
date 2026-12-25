/* ============================================================
   THE RULES
   Only what happens in the settlement: no pictures, no sound.
   The same file runs in the game and in the test bots.
   s = everything that is saved. out = what happened since the last look.
   ============================================================ */
const TICK = .1, SEC_PER_HOUR = DAY_SEC / 24, BUNDLE = { wood: 5, coal: 4, iron: 3, food: 4 }, FOUNDERS = [['Runa', 'brave'], ['Tovi', 'strong'], ['Mira', 'healer'], ['Otto', 'tinkerer'], ['Ilse', 'tracker'], ['Bao', 'cook']];
const FITS = { hunter: 'tracker', fishery: 'tracker', sawmill: 'strong', coalmine: 'strong', ironmine: 'strong', infirmary: 'healer', cookhouse: 'cook', workshop: 'tinkerer', watchtower: 'brave' };
const BANDS = [{ from: -5, name: 'Cozy', to: 100, work: 1 }, { from: -15, name: 'Chilly', to: 64, work: .92 }, { from: -28, name: 'Cold', to: 33, work: .75 }, { from: -999, name: 'Freezing', to: 4, work: .45 }], bandOf = deg => BANDS.findIndex(b => deg >= b.from);
const RAIDER = { wolf: { hp: 3, v: 4.6, take: 4, hold: 2.4 }, palewolf: { hp: 9, v: 4.2, take: 8, hold: 2.8 }, bear: { hp: 18, v: 2.6, take: 16, hold: 5 }, raider: { hp: 5.5, v: 3, take: 12, hold: 3.6 } };

class Sim {
  constructor(o = {}) { this.s = o.v ? o : Sim.fresh(o); this.dice = Dice(this.s.roll); this.out = []; this.bank = 0; this.shots = []; if (!this.s.p.length) this.settle(); this.house(); this.wx = this.weather(this.s.t); }
  static fresh({ seed = Math.random() * 1e9 | 0, diff = 1, perks = {} } = {}) {
    return { v: 2, seed, roll: seed + 77, diff, perks, t: START_HOUR, lit: false, res: { wood: 80 + 40 * (perks.pack || 0), coal: 0, iron: 0, food: 30 + 15 * (perks.pack || 0), sun: perks.sun || 0 }, fur: { lv: 1, to: 0, left: 0, all: 0, dial: 1, over: false, press: 0, wood: false, broken: 0 },
      b: [], p: [], nid: 1, spirit: 58 + 6 * (perks.heart || 0), feel: [], tech: [], study: null, prog: 0, oath: {}, chap: 0, goals: [], places: {}, teams: [], shards: 0, ask: [], seen: {}, evNext: 33, arrive: 33, arrived: 0, raid: null, raidNext: 24 * 4 + 21, raids: 0, calm: 0, find: 20, storms: 0, inStorm: false, stormIll: 0, frost: 0, won: false, over: '', low: 0,
      st: { dead: [], left: 0, ate: 0, burnt: 0, wood: 0, coal: 0, iron: 0, food: 0, built: 0, pets: 0, raids: 0, clean: 0, peak: 6, stormok: 0 }, medals: [] };
  }
  settle() { const s = this.s; for (const [n, f] of FOUNDERS) this.born({ n, f, a: 0 }); for (let i = 0; i < (s.perks.hands || 0); i++) this.born({ a: 0 }); s.goals = CHAPTERS[0].goals.map(() => 0); }
  pack() { this.s.roll = this.dice.state(); return JSON.stringify(this.s); }
  /* A saved settlement, or one that comes from outside: taken only when every word in it is a plain word, the same kinds of values stand in the same
     places as in one made by the rules, and an hour in it goes well. What a newer version of the game adds is filled in. Gives the text back, or null */
  static read(text) {
    const kind = v => v === null ? 'null' : Array.isArray(v) ? 'list' : typeof v, has = (o, k) => Object.prototype.hasOwnProperty.call(o, k), whole = (n, lo, hi) => Number.isInteger(n) && n >= lo && n <= hi, once = L => new Set(L).size === L.length, copy = v => JSON.parse(JSON.stringify(v));
    const plain = v => kind(v) === 'string' ? /^[\w .,'+?!-]{0,60}$/.test(v) : kind(v) === 'list' ? v.length < 900 && v.every(plain) : kind(v) === 'object' ? Object.keys(v).length < 200 && Object.entries(v).every(([k, x]) => /^[\w-]{1,24}$/.test(k) && plain(x)) : kind(v) !== 'number' || isFinite(v);
    const like = (v, T, all) => kind(v) === 'object' && Object.keys(T).every(k => { if (!has(v, k)) { if (all) return false; v[k] = copy(T[k]); } return T[k] === null || kind(v[k]) === kind(T[k]) && (kind(T[k]) !== 'object' || like(v[k], T[k], all)); }), nums = o => Object.values(o).every(n => kind(n) === 'number');
    const PERSON = { id: 1, n: '', k: 1, a: 0, f: '', w: 1, e: 1, h: 1, ill: 0, job: 0, home: 0, out: 0, day: 1 }, HOUSE = { id: 1, k: '', pad: '', lv: 1, to: 0, left: 0, all: 0, want: 0, acc: 0 }, TEAM = { id: 1, to: '', at: 0, back: false, bag: {}, brave: false, who: [], asked: false }, MOOD = { v: 1, name: '', h: 1, all: 1 };
    const shape = s => like(s, Sim.fresh({ seed: 1 })) && s.v === 2 && s.t >= 0 && s.t < 1e5 && whole(s.diff, 0, DIFF.length - 1) && whole(s.chap, 0, CHAPTERS.length) && whole(s.fur.lv, 1, FURNACE.length - 1) && whole(s.fur.to, 0, FURNACE.length - 1) && whole(s.fur.dial, 1, FURNACE[s.fur.lv].heat) && [s.res, s.perks, s.places, s.seen, s.oath, s.goals].every(nums)
      && s.p.length && s.p.every(p => like(p, PERSON, 1) && has(TRAITS, p.f)) && s.b.every(b => like(b, HOUSE, 1) && has(BUILD, b.k) && has(PAD, b.pad) && whole(b.lv, 0, BUILD[b.k].cost.length) && whole(b.to, 0, BUILD[b.k].cost.length) && b.lv + b.to > 0) && once(s.b.map(b => b.pad)) && s.teams.every(t => like(t, TEAM, 1) && nums(t.bag) && PLACES.some(P => P.id === t.to)) && once([...s.p, ...s.b, ...s.teams].map(q => q.id))
      && s.feel.every(f => like(f, MOOD, 1)) && s.tech.every(t => has(TECH, t)) && (s.study === null || has(TECH, s.study)) && s.st.dead.every(d => kind(d) === 'list' && kind(d[0]) === 'string') && s.medals.every(m => kind(m) === 'string');
    try {
      const s = JSON.parse(text); if (!plain(s) || !shape(s)) return null; s.raid = null; const B = new Set(s.b.map(b => b.id)), T = new Set(s.teams.map(t => t.id)), n = CHAPTERS[s.chap]?.goals.length || 0; for (const p of s.p) { if (!B.has(p.job)) p.job = 0; if (!T.has(p.out)) p.out = 0; } if (s.goals.length !== n) s.goals = Array(n).fill(0);
      s.ask = s.ask.filter(q => q && (q.k === 'event' ? EVENTS.some(e => e.id === q.id) : q.k === 'oath' ? !!OATHS[q.i] : q.k === 'place' && PLACES.some(P => P.id === q.id) && T.has(q.team))); const good = JSON.stringify(s), trial = new Sim(JSON.parse(good)); trial.step(5); return shape(copy(trial.s)) ? good : null;
    } catch (e) { return null; }
  }
  say(...a) { this.out.push(a); }

  /* ---------- time and weather ---------- */
  get day() { return Math.floor(this.s.t / 24) + 1; }
  get hour() { return this.s.t % 24; }
  get diff() { return DIFF[this.s.diff]; }
  has(t) { return this.s.tech.includes(t); }
  dayTemp(i) {
    i = Math.max(0, i); const j = (hash(this.s.seed, i * 7 + 3) - .5) * 4; let v; if (i < 26) v = WINTER.temp[i] + (i > 19 ? 0 : j); else { const c = (i - 26) % 22, n = Math.floor((i - 26) / 22); v = c < 16 ? -20 - n * 4 - 7 * Math.sin(c * .85) - c * .6 + j : [-34, -50, -64, -72, -58, -30][c - 16] - n * 5; }
    return v - this.diff.cold;
  }
  stormsOf() { if (this._st) return this._st; const L = WINTER.storms.map(([d, h, l], i) => { const t = (d - 1) * 24 + h + (hash(this.s.seed, 90 + i) - .5) * 7; return [t, t + l]; }); for (let i = 27; i < 400; i++) if (hash(this.s.seed, i * 13) < .2) { const t = i * 24 + 6 + hash(i, this.s.seed) * 12; L.push([t, t + 8 + hash(this.s.seed, i + 900) * 10]); i += 2; } return this._st = L; }
  frostAt(t) { const d = t / 24, [a, b] = WINTER.frost; if (d < 26) return smooth(a, a + .35, d) * (1 - smooth(b - .2, b, d)); const c = (d - 26) % 22; return smooth(16.6, 17, c) * (1 - smooth(20.6, 21, c)); }
  weather(t) {
    const d = (t - 12) / 24, i = Math.floor(d), f = d - i, frost = this.frostAt(t); let storm = 0; for (const [a, b] of this.stormsOf()) if (a > t + 1) break; else if (t < b + 1) storm = Math.max(storm, smooth(a - .6, a + 1.2, t) * (1 - smooth(b - 1.2, b + .6, t)));
    const deg = lerp(this.dayTemp(i), this.dayTemp(i + 1), f * f * (3 - 2 * f)) + Math.cos((t % 24 - 14) / 24 * TAU) * 3.4 - storm * 8; return { deg, storm: Math.max(storm, frost * (.62 + .3 * Math.sin(t * .8) * Math.sin(t * .31))), frost };
  }
  forecast() { const n = this.has('f1') ? 6 : 3, L = [], d0 = this.day - 1; for (let k = 0; k < n; k++) { const i = d0 + k; let lo = 99, storm = 0, frost = 0; for (let h = 0; h < 24; h += 2) { const t = i * 24 + h; if (t < this.s.t - 1) continue; const w = this.weather(t); lo = Math.min(lo, w.deg); storm = Math.max(storm, w.storm); frost = Math.max(frost, w.frost); } if (lo === 99) lo = this.wx.deg; const e = this.has('f1') || !k ? 0 : (hash(this.s.seed + 5, i) - .5) * 5 * k; L.push({ day: i + 1, deg: Math.round(lo + e), storm: storm > .4, frost: frost > .4, sure: !e }); } return L; }

  /* ---------- the Furnace ---------- */
  get step_() { const f = this.s.fur; return !this.s.lit ? 0 : f.broken > 0 ? 1 : f.dial + (f.over ? 2 : 0); }
  get ring() { return this.s.lit ? FURNACE[this.s.fur.lv].ring + (this.has('h4') ? 4 : 0) : 0; }
  get heat() { return this.step_ * HEAT_DEG + (this.s.lit && this.has('h2') ? 3 : 0); }
  burnRate(step = this.step_) { const f = this.s.fur; return step * BURN * (1 + .15 * (f.lv - 1)) * this.diff.burn * (this.has('h1') ? .85 : 1) * (this.has('h5') ? .75 : 1) * (this.s.oath.furnacefirst ? .8 : 1) * (1 - .05 * (this.s.perks.stoker || 0)); }
  fuelHours() { const r = this.burnRate(); return r ? (this.s.res.coal * COAL_HEAT + this.s.res.wood) / r : 999; }
  dial(n) { this._w = null; const f = this.s.fur; f.dial = clamp(Math.round(n), 1, FURNACE[f.lv].heat); }
  light() { const s = this.s; if (s.lit || s.res.wood + s.res.coal * COAL_HEAT < 3) return false; s.lit = true; this.say('lit'); return true; }
  overdrive(on) { this._w = null; this.s.fur.over = on && this.s.lit && this.s.fur.broken <= 0 && this.s.fur.lv > 1; }
  inRing(p) { return p.r - 3 <= this.ring; }

  /* ---------- buildings ---------- */
  at(pad) { return this.s.b.find(b => b.pad === pad); }
  by(id) { return this.s.b.find(b => b.id === id); }
  of(kind, lv = 1) { return this.s.b.filter(b => b.k === kind && b.lv >= lv); }
  slots(b) { return b.lv ? BUILD[b.k].slots?.[b.lv - 1] || 0 : 0; }
  crewOf(b) { return this.s.p.filter(p => p.job === b.id); }
  beds(b) { return b.k === 'shelter' && b.lv ? BUILD.shelter.beds[b.lv - 1] + (this.has('c2') ? 1 : 0) : 0; }
  get bedsAll() { return this.s.b.reduce((n, b) => n + this.beds(b), 0); }
  get cap() { return 200 + this.of('storehouse').reduce((n, b) => n + BUILD.storehouse.cap[b.lv - 1], 0); }
  warmIn(b, wx = this.wx) { if (this._w && wx === this.wx) { const v = this._w.get(b.id); if (v !== undefined) return v; } const D = BUILD[b.k], lv = Math.max(1, b.lv), sh = b.k === 'shelter'; return wx.deg + (this.inRing(PAD[b.pad]) ? this.heat : 0) + (D.warm[lv - 1] || 0) + (sh ? (this.has('c1') ? 4 : 0) + (this.has('c5') ? 7 : 0) + (this.s.oath.together && wx.frost > .2 ? 7 : 0) : 0); }
  feelAll() { this._w = null; const m = new Map(); for (const b of this.s.b) m.set(b.id, this.warmIn(b)); this._w = m; }
  cost(kind, lv = 1) { return BUILD[kind].cost[lv - 1]; }
  can(cost) { return !cost || Object.keys(cost).every(k => this.s.res[k] >= cost[k]); }
  pay(cost) { for (const k in cost) this.s.res[k] -= cost[k]; }
  open(pad) { return !!PAD[pad].only || this.s.fur.lv >= RING_NEEDS[PAD[pad].ring]; }
  /* why something cannot be built, or '' */
  why(kind, lv = 1) { const D = BUILD[kind], f = this.s.fur.lv; if (f < D.need[lv - 1]) return `Furnace level ${D.need[lv - 1]}`; if (D.shards && this.s.shards < D.shards[lv - 1]) return `${D.shards[lv - 1]} lens shards`; if (lv === 1 && this.s.b.filter(b => b.k === kind).length >= D.max) return 'Already built'; return lv > 1 || this.room(kind) ? '' : 'No free place'; }
  room(kind) { const own = PADS.some(p => p.only === kind); return PADS.some(p => (own ? p.only === kind : !p.only) && !this.at(p.id) && this.open(p.id)); }
  build(kind, pad) { const D = BUILD[kind]; if (!D || this.at(pad) || !this.open(pad) || (PAD[pad].only || kind) !== kind || (!PAD[pad].only && PADS.some(p => p.only === kind)) || this.why(kind) || !this.can(this.cost(kind))) return null; this.pay(this.cost(kind)); const b = { id: this.s.nid++, k: kind, pad, lv: 0, to: 1, left: D.hours[0], all: D.hours[0], want: -1, acc: 0 }; this.s.b.push(b); this.say('start', b); return b; }
  upgrade(b) { const D = BUILD[b.k], lv = b.lv + 1; if (b.to || lv > D.cost.length || this.why(b.k, lv) || !this.can(D.cost[lv - 1])) return false; this.pay(D.cost[lv - 1]); b.to = lv; b.left = b.all = D.hours[lv - 1]; this.say('start', b); return true; }
  /* whoever gives the first wood to the Furnace could not build anything any more, and the fire would go out */
  furWhy() { return this.s.fur.lv === 1 && !this.s.b.some(b => b.k === 'sawmill') ? 'First a sawmill' : ''; }
  /* no sawmill, and not enough wood for one: now every tree helps */
  get poor() { return this.s.st.burnt > 0 && !this.s.b.some(b => b.k === 'sawmill') && !this.can(this.cost('sawmill')); }
  upFurnace() { const f = this.s.fur, n = FURNACE[f.lv + 1]; if (f.to || !n || this.furWhy() || !this.can(n.cost)) return false; this.pay(n.cost); f.to = f.lv + 1; f.left = f.all = n.hours; this.say('start', null); return true; }
  move(b, pad) { if (b.to || this.at(pad) || PAD[pad].only || PAD[b.pad].only || !this.open(pad)) return false; b.pad = pad; b.to = b.lv; b.left = b.all = 2.5; this.house(); this.say('moved', b); return true; }
  remove(b) { const D = BUILD[b.k]; for (let i = 0; i < Math.max(1, b.lv); i++) for (const k in D.cost[i]) this.gain(k, Math.floor(D.cost[i][k] * (b.lv ? .5 : 1)), 1); for (const p of this.s.p) { if (p.job === b.id) p.job = 0; if (p.home === b.id) p.home = 0; } this.s.b.splice(this.s.b.indexOf(b), 1); this.house(); this.say('gone', b); }
  buildRate() { const idle = this.s.p.filter(p => !p.job && this.able(p)).length; return clamp(.55 + .24 * idle, .55, 2) * (this.has('w4') ? 1.4 : 1) * (this.s.oath.makers ? 1.15 : 1) * (this.hour > 6 && this.hour < 21 ? 1 : .4); }

  /* ---------- people ---------- */
  born({ n, f, a, ill } = {}) {
    const d = this.dice, s = this.s, used = new Set([...s.p.map(p => p.n), ...s.st.dead.map(x => x[0])]); for (let i = 0; !n && i < 60; i++) { const q = d.pick(NAMES); if (!used.has(q)) n = q; } a ??= d() < .15 ? 1 : d() < .14 ? 2 : 0; f ??= a === 1 ? d.pick(['cheerful', 'dogfriend', 'dreamer', 'quiet', 'singer']) : a === 2 && d() < .5 ? d.pick(['frail', 'singer', 'healer', 'cook']) : d.pick(Object.keys(TRAITS));
    const p = { id: s.nid++, n: n || 'Nobody', k: Math.round(d() * 1e6) / 1e6, a, f, w: 72, e: 66, h: 100, ill: ill ? 60 + d() * 40 : 0, job: 0, home: 0, out: 0, day: this.day }; s.p.push(p); s.st.peak = Math.max(s.st.peak, s.p.length); return p;
  }
  able(p) { return p.a !== 1 && !p.ill && !p.out && p.h > 25; }
  get idle() { return this.s.p.filter(p => !p.job && this.able(p)); }
  get sick() { return this.s.p.filter(p => p.ill > 0 && !p.out); }
  get homeless() { return this.s.p.filter(p => !p.home && !p.out); }
  house() { const s = this.s, L = s.b.filter(b => this.beds(b)).sort((a, b) => this.warmIn(b, { deg: 0, frost: 0 }) - this.warmIn(a, { deg: 0, frost: 0 })), free = new Map(L.map(b => [b.id, this.beds(b)])); for (const p of s.p) { const n = free.get(p.home); if (n) free.set(p.home, n - 1); else p.home = 0; } for (const p of [...s.p].sort((a, b) => (b.ill > 0) - (a.ill > 0) || (b.a === 1) - (a.a === 1))) if (!p.home) for (const b of L) if (free.get(b.id) > 0) { p.home = b.id; free.set(b.id, free.get(b.id) - 1); break; } }
  /* free hands go where they are needed most, unless the player asked for fewer */
  need(b) { const s = this.s, r = s.res, n = s.p.length, D = BUILD[b.k], fd = r.food / Math.max(1, n), fh = this.fuelHours(); if (b.k === 'infirmary') return this.sick.length ? 9 : 1; if (b.k === 'cookhouse') return 6; if (D.res === 'food') return fd < 1.5 ? 10 : fd < 3 ? 6.5 : fd > 7 || r.food > this.cap * .9 ? -4.6 : fd > 4.5 ? 1.5 : 4; if (b.k === 'coalmine') return fh < 30 ? 9.5 : r.coal > this.cap * .95 ? -4.6 : 5.5; if (b.k === 'sawmill') return fh < 20 || r.wood < 40 ? 8.5 : r.wood > this.cap * .9 ? -4.6 : 5; if (b.k === 'ironmine') return r.iron > this.cap * .8 ? -4.6 : 5.2; if (b.k === 'watchtower') return 5.4; if (b.k === 'workshop') return s.study ? 5.1 : 0; return 3; }
  crew() {
    const s = this.s; for (const b of s.b) { if (!this.slots(b)) continue; if (b.want < 0 || b.want > this.slots(b)) b.want = this.slots(b); const c = this.crewOf(b); while (c.length > b.want) c.pop().job = 0; }
    let free = this.idle; const L = s.b.filter(b => this.slots(b) && this.crewOf(b).length < b.want).map(b => [b, this.need(b) - this.crewOf(b).length * .55]); while (free.length && L.length) { L.sort((a, b) => b[1] - a[1]); const e = L[0], b = e[0]; if (e[1] <= -5 || (b.k === 'workshop' && !s.study)) { L.shift(); continue; } const fit = FITS[b.k], p = free.find(q => q.f === fit) || free.find(q => !Object.values(FITS).includes(q.f)) || free[0]; p.job = b.id; free = free.filter(q => q !== p); e[1] -= .55; if (this.crewOf(b).length >= b.want) L.shift(); }
    // when food or fuel runs out, people leave less important work by themselves
    if (!free.length) { const top = s.b.filter(b => this.slots(b) && this.crewOf(b).length < b.want && this.need(b) >= 9 && !(BUILD[b.k].outside && this.wx.storm > .5)).sort((a, b) => this.need(b) - this.need(a))[0], low = s.b.filter(b => this.slots(b) && this.crewOf(b).length > 1 && this.need(b) < 6).sort((a, b) => this.need(a) - this.need(b))[0]; if (top && low && s.auto !== 0) { const p = this.crewOf(low).pop(); p.job = top.id; } }
  }
  /* the player's own wish: + always sends somebody who is free, - always takes one of those who work there */
  want(b, d) {
    const n = this.crewOf(b).length, w = b.want < 0 ? this.slots(b) : b.want; b.want = clamp((d < 0 ? Math.min(w, n) : w) + d, 0, this.slots(b)); this.crew(); if (d < 0 || this.crewOf(b).length > n || n >= b.want) return;
    const L = this.idle, p = L.find(q => q.f === FITS[b.k]) || L.find(q => !Object.values(FITS).includes(q.f)) || L[0]; if (p) p.job = b.id;
  }
  /* free hands stay away because there is plenty in store */
  plenty(b) { const n = this.crewOf(b).length; return n < b.want && this.idle.length > 0 && this.need(b) - n * .55 <= -5; }
  guard(p) { const b = p.job && this.by(p.job); return b && b.k === 'watchtower'; }
  get workFrom() { return 7; }
  get workTo() { return 18 + (this.s.oath.long ? 2 : 0) - (this.s.oath.evenings ? 1 : 0); }
  /* what somebody is doing now: sleep, meal, work, build, free, sick, away */
  doing(p) { const h = this.hour; if (p.out) return 'away'; if (p.ill) return 'sick'; if (this.guard(p)) return h >= 18.6 || h < 6 ? 'work' : h < 15 ? 'sleep' : 'free'; if (h < 5.8 || h >= 21.6) return 'sleep'; if ((h >= 6.3 && h < 7) || (h >= this.workTo + .2 && h < this.workTo + 1)) return 'meal'; if (p.a === 1) return h > 19.6 ? 'sleep' : 'free'; if (h >= this.workFrom && h < this.workTo) return p.job ? 'work' : this.s.b.some(b => b.to) || this.s.fur.to ? 'build' : 'free'; return 'free'; }
  power(p, b) { const D = BUILD[b.k], s = this.s; let k = (p.w < 30 ? .62 : p.w < 55 ? .86 : 1) * (p.e < 22 ? .75 : 1) * (p.h < 50 ? .8 : 1) * BANDS[bandOf(this.warmIn(b))].work; if (FITS[b.k] === p.f) k *= p.f === 'tracker' ? 1.3 : 1.2; if (p.f === 'early') k *= 1.1; if (p.f === 'dreamer') k *= .92; if (s.oath.proven) k *= 1.1; if (this.has('w5')) k *= 1.15; k *= s.spirit > 78 ? 1.15 : s.spirit > 55 ? 1.05 : s.spirit < 15 ? .7 : s.spirit < 32 ? .86 : 1; if (b.k === 'sawmill' && this.has('w1')) k *= 1.25; if (D.res === 'food' && b.k !== 'greenhouse' && this.has('w2')) k *= 1.2; if ((b.k === 'coalmine' || b.k === 'ironmine') && this.has('w3')) k *= 1.25; if (D.outside) k *= 1 - this.wx.storm * (this.has('f2') ? .5 : 1); if (D.needsHeat && !this.inRing(PAD[b.pad])) k = 0; return k; }
  gain(k, n, quiet) { const s = this.s, c = k === 'sun' ? 99 : this.cap; if (n < 0) { s.res[k] = Math.max(0, s.res[k] + n); return n; } const got = Math.min(n, Math.max(0, c - s.res[k])); s.res[k] += got; if (!quiet && k !== 'sun') s.st[k] += got; if (n - got > 1 && !quiet) this.say('full', k); return got; }
  mood(v, name, hours = 60) { if (v) { this.s.feel.push({ v, name, h: hours, all: hours }); this.say('mood', v, name); } }
  hurt(p, much = 45, why = 'ill') { if (!p) return; if (!p.ill) this.say(why, p); p.ill = clamp(p.ill + much + this.dice() * 20, 10, 100); p.job = 0; this.s.stormIll++; }
  die(p, why) { const s = this.s; s.p.splice(s.p.indexOf(p), 1); s.st.dead.push([p.n, this.day, why, p.a]); this.mood(-9 - (p.a === 1 ? 5 : 0), `We lost ${p.n}`, 84); this.house(); this.say('dead', p, why); if (!s.p.length) this.end('empty'); }
  leave(n) { const s = this.s; for (let i = 0; i < n && s.p.length > 1; i++) { const p = s.p.filter(q => !q.out).pop(); if (!p) break; s.p.splice(s.p.indexOf(p), 1); s.st.left++; this.say('left', p); } this.house(); }
  end(why) { const s = this.s; if (!s.over) { s.over = why; this.say('over', why); } }

  /* ---------- how people feel ---------- */
  spiritParts() {
    const s = this.s, n = Math.max(1, s.p.length), L = [], add = (v, name) => { v = Math.round(v); if (v) L.push([v, name]); }, homes = s.p.map(p => p.home ? bandOf(this.warmIn(this.by(p.home))) : 3), hall = this.of('hall')[0], cook = this.of('cookhouse')[0];
    if (hall) add(BUILD.hall.spirit[hall.lv - 1], 'Hearth Hall'); if (cook && this.crewOf(cook).length) add([4, 6, 9][cook.lv - 1], 'Hot soup'); add(homes.reduce((a, b) => a + [11, 1, -11, -22][b], 0) / n, homes.reduce((a, b) => a + [11, 1, -11, -22][b], 0) >= 0 ? 'Warm homes' : 'Cold homes'); add(-18 * this.homeless.length / n, 'People without a bed'); add(-30 * s.p.filter(p => p.e < 22).length / n, 'Hunger'); add(-20 * this.sick.length / n, 'Illness');
    add(Math.min(6, s.p.filter(p => p.f === 'cheerful' || p.f === 'singer').length * 1.2), 'Singing and laughing'); add(Math.min(6, s.p.filter(p => p.a === 1).length * 1.2), 'Children playing'); if (!s.lit) add(-20, 'The Furnace is out'); if (this.wx.frost > .3) add(-10, 'The Great Frost'); else if (this.wx.storm > .4) add(-4, 'Blizzard');
    for (const [k, v, t] of [['long', -7, 'Long Days'], ['evenings', 9, 'Fireside Evenings'], ['thin', -5, 'Thin soup'], ['hearty', 6, 'Hearty Meals'], ['open', 4, 'Open Gates'], ['proven', -3, 'Proven Hands'], ['stories', 12, 'Keepers of Stories'], ['makers', -4, 'Circle of Makers'], ['furnacefirst', -8, 'The Furnace First']]) if (s.oath[k]) add(v, t); const M = {}; for (const f of s.feel) M[f.name] = (M[f.name] || 0) + f.v * Math.min(1, f.h / f.all * 1.5); for (const k in M) add(M[k], k); return L;
  }
  spiritGoal() { return clamp(50 + this.spiritParts().reduce((a, b) => a + b[0], 0), 0, 100); }

  /* ---------- one small piece of time ---------- */
  tick(dt) {
    const s = this.s, d = this.dice, h0 = s.t % 24, day0 = this.day; s.t += dt; const h1 = s.t % 24, hr = Math.floor(s.t) !== Math.floor(s.t - dt), pass = h => h0 < h && (h1 >= h || h1 < h0); const wx = this.wx = this.weather(s.t), f = s.fur; this.feelAll();
    if (this.day !== day0) this.say('day', this.day);
    // fire
    if (s.lit) { let need = this.burnRate() * dt; s.st.burnt += need; const eat = (k, w) => { const n = Math.min(s.res[k], need / w); s.res[k] -= n; need -= n * w; }; if (f.wood) { eat('wood', 1); if (need > 1e-6) eat('coal', COAL_HEAT); } else { eat('coal', COAL_HEAT); if (need > 1e-6) eat('wood', 1); } if (need > 1e-6) { s.lit = false; f.over = false; this.say('out'); } }
    if (f.over) { if (!s.oath.furnacefirst) f.press += dt * 4.6 * (this.has('h3') ? .5 : 1); if (f.press >= 100) { f.over = false; f.press = 55; f.broken = 7; for (let i = 0; i < 3; i++) this.hurt(d.pick(s.p.filter(p => !p.out)), 40, 'burnt'); this.mood(-6, 'The boiler burst', 48); this.say('burst'); } } else f.press = Math.max(0, f.press - dt * 3); if (f.broken > 0) { f.broken -= dt; if (f.broken <= 0) this.say('mended'); }
    // building
    const rate = this.buildRate() * dt, jobs = s.b.filter(b => b.to), all = jobs.length + (f.to ? 1 : 0); if (all) { const share = rate / Math.max(1, all * .75); for (const b of jobs) if ((b.left -= share) <= 0) { const first = !b.lv, moved = b.lv === b.to; b.lv = b.to; b.to = 0; b.left = 0; if (!moved) { s.st.built++; if (b.want >= 0) b.want = this.slots(b); } this.house(); this.crew(); this.say(moved ? 'placed' : 'built', b, first); if (b.k === 'beacon' && b.lv === 4) this.say('beacon'); } if (f.to && (f.left -= share) <= 0) { const max = f.dial === FURNACE[f.lv].heat; f.lv = f.to; f.to = 0; if (max) f.dial = FURNACE[f.lv].heat; this.say('level', f.lv); } }
    // work
    const work = h1 >= this.workFrom && h1 < this.workTo; if (work) for (const b of s.b) { const D = BUILD[b.k]; if (!b.lv || !D.res) continue; let k = 0; for (const p of s.p) if (p.job === b.id && this.able(p)) k += this.power(p, b); if (!k) continue; b.acc += D.out * YIELD[b.lv - 1] * k * dt; if (b.acc >= BUNDLE[D.res]) { b.acc -= BUNDLE[D.res]; this.gain(D.res, BUNDLE[D.res]); this.say('deliver', b, D.res, BUNDLE[D.res]); } }
    if (s.study && work) { let k = 0; for (const b of this.of('workshop')) for (const p of this.crewOf(b)) if (this.able(p)) k += this.power(p, b) * [1, 1.35, 1.8][b.lv - 1]; s.prog += k / 2 * dt * (s.oath.stories ? .83 : s.oath.makers ? 1.4 : 1); if (s.prog >= TECH[s.study].hours * .5) { const t = s.study; s.tech.push(t); s.study = null; s.prog = 0; this.house(); this.say('tech', t); } }
    // meals
    if (pass(6.8) || pass(this.workTo + .5)) this.meal();
    // people
    const inf = this.of('infirmary'), bedsI = inf.reduce((n, b) => n + BUILD.infirmary.beds2[b.lv - 1], 0), nurses = inf.reduce((n, b) => n + this.crewOf(b).filter(p => this.able(p)).reduce((a, p) => a + (p.f === 'healer' ? 1.6 : 1), 0), 0); let bed = 0; const coat = (this.has('c4') ? .7 : 1) * (s.oath.hearty ? .88 : 1) * (1 - .08 * (s.perks.coat || 0));
    for (const p of [...s.p]) {
      if (p.out) { p.e = Math.max(40, p.e); continue; } const act = this.doing(p), home = p.home && this.by(p.home), jb = p.job && this.by(p.job); let deg, care = 0; if (act === 'sick' && nurses > 0 && bed < bedsI) { bed++; p.bed = inf[0].id; deg = this.warmIn(inf[0]); care = 1; } else { p.bed = 0; if (act === 'work' && jb) deg = BUILD[jb.k].outside ? wx.deg + 7 : this.warmIn(jb); else if (act === 'sleep' || act === 'sick' || act === 'meal') deg = home ? this.warmIn(home) : wx.deg + this.heat * .8 + 3; else deg = Math.max(home ? this.warmIn(home) - 4 : -99, wx.deg + this.heat + 4); }
      if (p.f === 'hardy') deg += 6; if (p.f === 'frail') deg -= 5; const to = BANDS[bandOf(deg)].to; p.w += (to - p.w) * (1 - Math.exp(-(to < p.w ? .085 * coat : .11) * dt)); p.e = Math.max(0, p.e - 4.1 * dt);
      if (p.ill > 0) { const warm = p.w > 45, heal = (care ? 3.4 * (.7 + .3 * Math.min(2, nurses)) : warm ? 1.25 : .15) * (this.has('c3') ? 1.5 : 1) * (s.oath.thin ? .85 : 1); p.ill -= heal * dt; if (!warm) p.h -= (p.w < 20 ? 1.5 : .8) * dt * this.diff.ill; if (p.ill <= 0) { p.ill = 0; p.bed = 0; this.say('well', p); this.crew(); } }
      else if (p.w < 46 && d() < (46 - p.w) / 46 * .0125 * dt * this.diff.ill * (wx.frost > .3 && s.oath.together ? 1.5 : 1) * (p.f === 'frail' ? 1.6 : p.f === 'hardy' ? .5 : 1)) this.hurt(p, 60);
      if (p.e <= 0) p.h -= 1.1 * dt; else if (!p.ill && p.w > 45) p.h = Math.min(100, p.h + 1.6 * dt); if (p.h <= 0) this.die(p, p.e <= 0 ? 'hunger' : 'cold'); if (s.over) return;
    }
    // spirit
    for (const q of s.feel) q.h -= dt; s.feel = s.feel.filter(q => q.h > 0); if (hr) this._goal = this.spiritGoal(); const g = this._goal ??= this.spiritGoal(); s.spirit += (g - s.spirit) * (1 - Math.exp(-(g < s.spirit ? .05 : .065) * dt)); if (s.spirit < 6) { s.low += dt; if (s.low > 30) this.end('spirit'); } else s.low = Math.max(0, s.low - dt * 2);
    if (hr) this.hourly(wx); this.teamsGo(dt, wx);
  }
  meal() {
    const s = this.s, cook = this.of('cookhouse')[0], c = cook ? this.crewOf(cook).filter(p => this.able(p)) : [], save = c.length ? [.8, .7, .6][cook.lv - 1] - (c.some(p => p.f === 'cook') ? .05 : 0) : 1, one = .55 * save * this.diff.eat * (s.oath.thin ? .75 : s.oath.hearty ? 1.2 : 1); let ate = 0; const L = s.p.filter(p => !p.out).sort((a, b) => a.e - b.e);
    for (const p of L) { const n = one * (p.a === 1 ? .6 : 1); if (s.res.food >= n) { s.res.food -= n; ate += n; p.e = Math.min(100, p.e + 52); } else s.hungry = this.day; } s.st.ate += ate; this.say('meal', ate, L.length);
  }

  /* ---------- once an hour ---------- */
  hourly(wx) {
    const s = this.s, d = this.dice, h = Math.floor(this.hour), day = this.day; this.crew(); if (s.oath.watch && h === 21) s.res.coal = Math.max(0, s.res.coal - 6);
    // storms
    const st = wx.storm > .45; if (st && !s.inStorm) { s.inStorm = true; s.stormIll = 0; this.say('storm', wx.frost > .3); } if (!st && s.inStorm && wx.storm < .2 && wx.frost < .2) { s.inStorm = false; s.storms++; if (!s.stormIll) { s.st.stormok++; this.medal('storm'); } this.mood(5, 'We made it through the storm', 40); this.say('calm', s.frost === 1); }
    if (s.frost === 0 && wx.frost > .3 && s.t < 26 * 24) { s.frost = 1; this.say('frost'); } if (s.frost === 1 && wx.frost < .05) { s.frost = 2; this.mood(20, 'The Great Frost is over', 120); this.medal('frost'); this.say('thaw'); }
    if (wx.frost < .1 && s.t < 26 * 24) for (const [a] of [...this.stormsOf(), [WINTER.frost[0] * 24]]) if (Math.abs(s.t - (a - 9)) < .5) this.say('warn', a > 480 ? 'frost' : 'storm', 9);
    // people at the gate
    if (s.t >= s.arrive && h >= 9 && h <= 19 && wx.storm < .4 && wx.frost < .2 && !s.raid) { const lack = this.homeless.length, k = s.oath.open ? 1.55 : s.oath.proven ? .7 : 1, n = Math.round(clamp((2 + d() * 2 + day / 9) * k * (s.spirit < 30 ? .3 : 1) * (lack > 2 ? .3 : 1) * clamp(1.75 - s.p.length / 40), 0, 7)); s.arrive = s.t + (26 + d() * 22) * (day > 26 ? 1.6 : 1) + (s.p.length > 55 ? 40 : 0); if (n > 0 && s.spirit > 12) this.newcomers(n, s.oath.open ? Math.round(n * .35 * d()) : d() < .25 ? 1 : 0); }
    // things that happen
    if (s.t >= s.evNext && h >= 9 && h <= 16 && !s.ask.length && wx.storm < .4 && wx.frost < .1) { const L = EVENTS.filter(e => day >= e.from && (!s.seen[e.id] || (e.again && day - s.seen[e.id] >= e.again)) && (e.when !== 'low' || s.spirit < 38)); if (L.length) { const e = L.find(x => x.when === 'low') || L[d() * Math.min(5, L.length) | 0]; s.seen[e.id] = day; s.evNext = s.t + 26 + d() * 20; this.ask({ k: 'event', id: e.id }); } }
    const oi = OATHS.findIndex(o => o.day === day); if (oi >= 0 && h === 18 && s.seen['oath' + oi] === undefined) { s.seen['oath' + oi] = day; this.ask({ k: 'oath', i: oi }); }
    if (s.t >= s.find && h > 7 && h < 18 && wx.storm < .3) { s.find = s.t + (20 + d() * 18) * (1 - .16 * (s.perks.nose || 0)); this.say('find'); s.dig = 1; }
    // night attacks
    if (!s.raid && s.t >= s.raidNext && (h >= 21 || h < 3) && wx.storm < .3 && wx.frost < .1) this.attack();
    if (s.calm > 0) s.calm -= 1 / 24; s.raidWarn = !s.raid && s.t > s.raidNext - 4 && s.t < s.raidNext;
    // medals
    if (s.p.length >= 20 && !this.homeless.length) this.medal('roof'); if (s.p.length >= 50) this.medal('full'); if (s.spirit >= 95) this.medal('spirit'); if (s.res.sun >= 7) this.medal('stone'); if (RES.some(k => s.res[k] >= 800)) this.medal('rich'); if (day >= 40) this.medal('endless'); if (day >= 100) this.medal('endless2');
    if (s.spirit < 16 && h === 8 && d() < .5 && s.p.length > 6) this.leave(1 + (d() * 2 | 0));
  }
  medal(id) { if (!this.s.medals.includes(id)) { this.s.medals.push(id); this.say('medal', id); } }
  newcomers(n, sick = 0, quiet) { const L = []; for (let i = 0; i < n; i++) L.push(this.born({ ill: i < sick })); this.s.arrived += n; this.house(); this.crew(); this.say(quiet ? 'joined' : 'arrive', L); return L; }
  ask(q) { this.s.ask.push(q); this.say('ask', q); }

  /* ---------- questions and answers ---------- */
  options(q) { return q.k === 'event' ? EVENTS.find(e => e.id === q.id) : q.k === 'oath' ? OATHS[q.i] : PLACES.find(p => p.id === q.id); }
  answer(q, i) {
    const s = this.s, D = this.options(q), o = D.pick[i]; if (o.need && !this.can(o.need)) return null; s.ask = s.ask.filter(x => x !== q); if (q.k === 'oath') { s.oath[o.id] = this.day; this._goal = undefined; this.say('oath', o); return { say: '', list: [['oath', o.good], ['oathbad', o.bad]] }; } if (o.need) this.pay(o.need);
    const team = q.k === 'place' ? s.teams.find(t => t.id === q.team) : null, r = this.effect(o, team, D.title || D.name), P = q.k === 'place' ? D : null; if (P) { if (P.shard) { s.shards++; r.list.push(['shard', 1]); } s.places[P.id] = i + 1; if (team) { team.back = true; team.asked = false; } this.say('explored', P.id); if (PLACES.every(p => s.places[p.id])) this.medal('map'); } return r;
  }
  effect(o, team, name) {
    const s = this.s, d = this.dice, r = { say: '', list: [], luck: true }; if (o.need) for (const k in o.need) r.list.push([k, -o.need[k]]); const lucky = o.chance === undefined || d() < o.chance + (team && team.brave ? .1 : 0); r.luck = lucky; const e = lucky ? o : o.or; r.say = e.say || o.say || ''; const bag = team ? team.bag : null, dbl = team && this.has('f5') ? 2 : 1;
    for (const k in e.gain || {}) { const n = Math.round(e.gain[k] * (e.gain[k] > 0 && k !== 'sun' ? this.diff.gift * dbl : k === 'sun' && dbl > 1 ? 1.5 : 1)); if (bag && n > 0) bag[k] = (bag[k] || 0) + n; else this.gain(k, n, 1); r.list.push([k, n]); } if (e.spirit) { this.mood(e.spirit, name || 'What happened lately', 70); r.list.push(['spirit', e.spirit]); }
    if (e.people) { if (bag) { team.found = (team.found || 0) + e.people; team.foundSick = (team.foundSick || 0) + (e.sick || 0); } else this.newcomers(e.people, e.sick || 0, 1); r.list.push(['people', e.people]); } if (e.hurt) { const L = s.p.filter(p => (team ? p.out === team.id : !p.out) && !p.ill); for (let i = 0; i < e.hurt && L.length; i++) this.hurt(L.splice(d() * L.length | 0, 1)[0], 40, team ? 'hurt' : 'ill'); r.list.push(['hurt', e.hurt]); } if (e.leave) { this.leave(e.leave); r.list.push(['people', -e.leave]); }
    if (e.heal) { for (const p of s.p) if (p.ill) p.ill = Math.max(1, p.ill - 45 * e.heal); r.list.push(['heal', 1]); } if (e.study && s.study) { s.prog += e.study * .5; r.list.push(['study', 1]); } if (e.calm) { s.calm += e.calm; s.raidNext += e.calm * 24; r.list.push(['calm', e.calm]); } return r;
  }

  /* ---------- inventions ---------- */
  techWhy(id) { const T = TECH[id], w = this.of('workshop')[0]; if (this.has(id)) return 'done'; if (!w) return 'Build a workshop first'; if (T.after && !this.has(T.after)) return `Needs ${TECH[T.after].name}`; if (w.lv < T.row) return `Workshop level ${T.row}`; return ''; }
  research(id) { const s = this.s, T = TECH[id]; if (s.study || this.techWhy(id) || !this.can(T.cost)) return false; this.pay(T.cost); s.study = id; s.prog = 0; this.crew(); this.say('study', id); return true; }
  studyPart() { return this.s.study ? clamp(this.s.prog / (TECH[this.s.study].hours * .5)) : 0; }

  /* ---------- the frozen lands ---------- */
  get teamsMax() { const c = this.of('scout')[0]; return c ? BUILD.scout.teams[c.lv - 1] : 0; }
  placeOpen(P) { return !this.s.places[P.id] && (!P.after || !!this.s.places[P.after]); }
  tripHours(P) { const c = this.of('scout')[0]; return P.h / ((this.has('f2') ? 1.35 : 1) * [1, 1.3, 1.7][(c ? c.lv : 1) - 1] * (1 + .1 * (this.s.perks.map || 0))); }
  send(id) {
    const s = this.s, P = PLACES.find(p => p.id === id); if (!this.placeOpen(P) || s.teams.length >= this.teamsMax || s.teams.some(t => t.to === id) || s.res.food < 6 || this.wx.frost > .1) return null; const L = s.p.filter(p => this.able(p) && p.a === 0).sort((a, b) => (b.f === 'brave') - (a.f === 'brave') || !!a.job - !!b.job || b.w - a.w).slice(0, 3); if (L.length < 2 || s.p.length < 7) return null;
    s.res.food -= 6; const t = { id: s.nid++, to: id, at: 0, back: false, bag: {}, brave: L.some(p => p.f === 'brave'), who: L.map(p => p.id), asked: false }; for (const p of L) { p.out = t.id; p.job = 0; } s.teams.push(t); this.crew(); this.say('team', t, L); return t;
  }
  teamsGo(dt, wx) {
    const s = this.s; for (const t of [...s.teams]) { const P = PLACES.find(p => p.id === t.to), v = dt / this.tripHours(P) * (1 - wx.storm * .8); if (t.asked) continue; if (!t.back) { t.at += v; if (t.at >= 1) { t.at = 1; t.asked = true; this.ask({ k: 'place', id: t.to, team: t.id }); } } else if ((t.at -= v) <= 0) { s.teams.splice(s.teams.indexOf(t), 1); for (const p of s.p) if (p.out === t.id) { p.out = 0; p.w = Math.min(p.w, 60); } for (const k in t.bag) this.gain(k, t.bag[k]); const L = t.found ? this.newcomers(t.found, t.foundSick || 0, 1) : []; this.crew(); this.house(); this.say('home', t, L); } }
  }

  /* ---------- goals ---------- */
  goalState(g) { const s = this.s, [k, a, b, c] = g.k; switch (k) { case 'lit': return [s.lit || s.st.burnt > 0 ? 1 : 0, 1]; case 'build': return [this.of(a).length, b]; case 'housed': return [Math.min(this.bedsAll, s.p.length), Math.max(a, Math.min(a + 2, s.p.length))]; case 'fur': return [s.fur.lv, a]; case 'people': return [s.p.length, a]; case 'res': return [Math.floor(s.res[a]), b]; case 'storms': return [s.storms, a]; case 'tech': return [s.tech.length, a]; case 'places': return [Object.keys(s.places).length, a]; case 'lvl': return a === 'beacon' ? [this.of(a)[0]?.lv || 0, b] : [this.of(a, b).length, c]; case 'shards': return [s.shards, a]; case 'frost': return [s.frost === 2 ? 1 : 0, 1]; } return [0, 1]; }
  goals() { const s = this.s, C = CHAPTERS[s.chap]; return C ? C.goals.map((g, i) => { const [n, of] = this.goalState(g); return { i, t: g.t, n: Math.min(n, of), of, done: !!s.goals[i], ready: !s.goals[i] && n >= of, gain: g.gain }; }) : []; }
  claim(i) { const s = this.s, C = CHAPTERS[s.chap], g = C.goals[i], [n, of] = this.goalState(g); if (s.goals[i] || n < of) return null; s.goals[i] = 1; for (const k in g.gain || {}) this.gain(k, g.gain[k], 1); this.say('goal', g); if (s.goals.every(Boolean)) { for (const k in C.gain || {}) this.gain(k, C.gain[k], 1); s.chap++; this.say('chapter', s.chap); const N = CHAPTERS[s.chap]; if (N) s.goals = N.goals.map(() => 0); else { s.goals = []; s.won = true; this.medal('beacon'); if (!s.st.dead.length) this.medal('nobody'); if (s.diff === 2) this.medal('iron'); this.say('won'); } } return g; }

  /* ---------- wolves, bears and raiders. Runs in seconds, while the clock almost stands still ---------- */
  attack(kind) {
    const s = this.s, d = this.dice, day = this.day, k = this.diff.raid, U = []; s.raids++; kind ||= day >= 11 && s.raids % 3 === 0 ? 'raider' : day >= 8 && s.raids % 4 === 2 ? 'bear' : 'wolf'; const n = kind === 'bear' ? 1 + (day > 18 ? 1 : 0) : Math.round((kind === 'wolf' ? 2 + day / 3.4 : 2 + day / 5) * k), a0 = (.14 + d() * .72) * Math.PI;
    for (let i = 0; i < Math.min(12, Math.max(1, n)); i++) { const boss = kind === 'wolf' && i === 0 && day > 9, q = boss ? 'palewolf' : kind, T = RAIDER[q], a = a0 + (d() - .5) * .5, r = 57 + d() * 8; U.push({ id: s.nid++, k: q, x: Math.cos(a) * r, z: Math.sin(a) * r, yaw: 0, hp: T.hp * (s.oath.watch ? .5 : 1) * (1 + Math.max(0, day - 14) * .035), st: 'come', wait: i * .7 + d() * .5, hit: 0, load: null, path: null, off: 0 }); }
    Nav.update(s.b); s.raid = { kind, u: U, t: 0, lost: {}, bit: 0, cool: 0, n: U.length, a: a0 }; for (const u of U) this.target(u); s.raidNext = s.t + 24 * (2.4 + d() * 1.6) * (day > 26 ? .85 : 1) + s.calm * 12; this.shots = []; this.say('raid', kind, U.length, a0);
  }
  target(u) { const L = this.s.b.filter(b => b.lv), pick = u.k === 'raider' ? ['storehouse', 'coalmine', 'ironmine', 'sawmill'] : ['storehouse', 'cookhouse', 'hunter', 'fishery', 'greenhouse'], good = L.filter(b => pick.includes(b.k)), b = good.length && this.dice() < .72 ? this.dice.pick(good) : L.length ? this.dice.pick(L) : null, p = b ? PAD[b.pad] : { x: 0, z: 12, r: 12 }; const f = (b && FOOT[b.k] || FOOT._)[1] + 1.7, j = (this.dice() - .5) * 2.4; u.tx = p.x + (p.yaw === undefined ? 0 : Math.sin(p.yaw) * f + Math.cos(p.yaw) * j); u.tz = p.z + (p.yaw === undefined ? 0 : Math.cos(p.yaw) * f - Math.sin(p.yaw) * j); u.b = b ? b.id : 0; }
  strike(x, z) { const r = this.s.raid; if (!r || r.cool > 0) return false; r.cool = 1.9; const t = .55 + Math.hypot(x, z) / 60; this.shots.push({ fire: 1, x, z, t, dmg: 3.2 }); this.say('throw', x, z, t); return true; }
  harm(u, dmg) { if (u.hp <= 0) return; u.hp -= dmg; u.hit = .25; this.say('hit', u); if (u.hp <= 0) { if (u.load) { this.gain(u.load[0], u.load[1], 1); const L = this.s.raid.lost; L[u.load[0]] -= u.load[1]; if (L[u.load[0]] < .5) delete L[u.load[0]]; u.load = null; } u.st = 'flee'; this.say('beaten', u); } }
  raidStep(sec) {
    const s = this.s, r = s.raid, d = this.dice; if (!r) return; r.t += sec; r.cool = Math.max(0, r.cool - sec);
    for (const q of [...this.shots]) if ((q.t -= sec) <= 0) { this.shots.splice(this.shots.indexOf(q), 1); if (q.fire) { this.say('blast', q.x, q.z); for (const u of r.u) { const e = Math.hypot(u.x - q.x, u.z - q.z); if (e < 4.6) this.harm(u, q.dmg * (1 - e / 9)); } } else { const u = r.u.find(v => v.id === q.u); if (u) this.harm(u, q.dmg); } }
    // towers, and brave people with torches near the fire
    const T = this.of('watchtower').map(b => [b, this.crewOf(b).filter(p => this.able(p)).length]).filter(e => e[1]); for (const [b, n] of T) { b.cd = (b.cd || 0) - sec; if (b.cd > 0) continue; const P = PAD[b.pad], range = 27 + b.lv * 3; let best = null, bd = range; for (const u of r.u) { const e = Math.hypot(u.x - P.x, u.z - P.z); if (u.hp > 0 && u.wait <= 0 && e < bd) { bd = e; best = u; } } if (best) { b.cd = 1.5 / n; const t = bd / 30; this.shots.push({ u: best.id, t, dmg: BUILD.watchtower.guard[b.lv - 1] * .5 * (this.has('f3') ? 2 : 1) }); this.say('shot', b, best, t); } }
    r.torch = (r.torch || 0) - sec; if (r.torch <= 0) { r.torch = 2.4; const n = 1 + Math.floor(s.p.filter(p => this.able(p)).length / 9) + s.p.filter(p => p.f === 'brave' && this.able(p)).length * .5, u = r.u.filter(v => v.hp > 0 && Math.hypot(v.x, v.z) < 27).sort((a, b) => Math.hypot(a.x, a.z) - Math.hypot(b.x, b.z))[0]; if (u) { this.shots.push({ u: u.id, t: .6, dmg: .45 * n }); this.say('torch', u); } }
    const half = this.has('f4') ? .5 : 1; for (const u of r.u) {
      u.hit = Math.max(0, u.hit - sec); if (u.wait > 0) { u.wait -= sec; continue; } const K = RAIDER[u.k]; if (u.st === 'come') { u.path ??= Nav.path(u.x, u.z, u.tx, u.tz); if (Nav.follow(u, K.v * sec * (u.hit > 0 ? .4 : 1))) { u.st = 'take'; u.hold = K.hold; const b = u.b && this.by(u.b); if (b) u.yaw = PAD[b.pad].yaw + Math.PI; } }
      else if (u.st === 'take') { if ((u.hold -= sec) <= 0) { const bite = u.k !== 'raider' && d() < .34; if (bite && !s.oath.lock) { const p = d.pick(s.p.filter(q => !q.out && !q.ill)); if (p) { this.hurt(p, 35 * half + 10, 'bitten'); r.bit++; } } else { const k = u.k === 'raider' ? ['wood', 'coal', 'iron', 'food'].sort((a, b) => s.res[b] - s.res[a])[d() * 2 | 0] : 'food', n = Math.min(s.res[k], Math.round(K.take * half * (s.oath.lock ? 1.4 : 1) * (.8 + d() * .5))); if (n > 0) { s.res[k] -= n; u.load = [k, n]; r.lost[k] = (r.lost[k] || 0) + n; this.say('stolen', u, k, n); } } u.st = 'flee'; } }
      else if (u.st === 'flee') { if (!u.off) { u.off = 1; const q = clamp(Math.atan2(u.z, u.x), .15, Math.PI - .15) + (d() - .5) * .5, a = q < -1.57 ? 3 : q; u.path = Nav.path(u.x, u.z, Math.cos(a) * 61, Math.max(4, Math.sin(a) * 61)); } if (Nav.follow(u, K.v * 1.25 * sec)) u.st = 'gone'; }
    }
    if (r.u.every(u => u.hp <= 0 || u.st === 'gone')) r.end = (r.end || 0) + sec; if (r.end > 2 || r.u.every(u => u.st === 'gone')) { const clean = !Object.keys(r.lost).length && !r.bit; s.raid = null; s.st.raids++; if (clean) { s.st.clean++; this.medal('pack'); this.mood(5, 'Nobody gets past us', 48); } this.say('raidEnd', r, clean); }
  }

  /* ---------- the clock ---------- */
  step(sec) { const s = this.s; if (s.over) return; const n = Math.max(1, Math.ceil(sec / .06)); if (s.raid) for (let i = 0; i < n && s.raid; i++) this.raidStep(sec / n); this.bank += sec / SEC_PER_HOUR * (s.raid ? .14 : 1); while (this.bank >= TICK && !s.over) { this.bank -= TICK; this.tick(TICK); } }
  pet() { const s = this.s; s.st.pets++; if (s.st.pets >= 25) this.medal('gooddog'); if (s.petDay !== this.day) { s.petDay = this.day; this.mood(3, 'Ash got a hug', 24); return true; } return false; }
  dig() { const s = this.s, d = this.dice; if (!s.dig) return null; s.dig = 0; const g = this.diff.gift, L = [['wood', 10 + this.day], ['food', 7 + this.day * .7]]; if (this.day > 4) L.push(['coal', 8 + this.day * .8]); if (this.day > 9) L.push(['iron', 5 + this.day * .4]); const [k, n] = this.day > 7 && d() < .07 ? ['sun', 1] : d.pick(L), m = k === 'sun' ? 1 : Math.round(n * g); this.gain(k, m, 1); this.say('found', k, m); return [k, m]; }
  /* expected change per day, for the supplies page */
  rates() { const s = this.s, r = { wood: [], coal: [], iron: [], food: [], sun: [] }, hrs = this.workTo - this.workFrom; for (const b of s.b) { const D = BUILD[b.k]; if (!D.res || !b.lv) continue; let k = 0; for (const p of this.crewOf(b)) if (this.able(p)) k += this.power(p, b); r[D.res].push([D.name, D.out * YIELD[b.lv - 1] * k * hrs]); } const cook = this.of('cookhouse')[0], sv = cook && this.crewOf(cook).length ? [.8, .7, .6][cook.lv - 1] : 1, eat = s.p.reduce((n, p) => n + (p.out ? 0 : p.a === 1 ? .66 : 1.1), 0) * sv * this.diff.eat * (s.oath.thin ? .75 : s.oath.hearty ? 1.2 : 1); r.food.push(['Meals', -eat]); const b = this.burnRate() * 24; if (b) { const c = s.fur.wood ? 0 : Math.min(1, s.res.coal * COAL_HEAT / b); if (c > .02) r.coal.push(['Furnace', -b * c / COAL_HEAT]); if (c < .98) r.wood.push(['Furnace', -b * (1 - c)]); } return r; }
}
if (typeof module !== 'undefined') module.exports = { Sim };
