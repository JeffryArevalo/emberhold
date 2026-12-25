/* ============================================================
   STORIES AND QUESTIONS
   Cards that stop the clock: things that happen, oaths, chapters, the
   title, the way into the valley, the end. They wait in a line, so
   two of them never fight for the screen.
   ============================================================ */
const nap = ms => new Promise(r => setTimeout(r, ms));
/* the light of the Beacon goes on: seen from above the roofs, so that no house can stand in the way, with the Furnace and all the people in front */
const lamp = time => Cam.w > Cam.h ? [{ x: 0, y: 8, z: -14, dist: 64, yaw: .17, tilt: 9 }, { z: -20, dist: 80, yaw: .13, tilt: 5 }, time, 11] : [{ x: 1, y: 9, z: -16, dist: 54, yaw: .17, tilt: 9 }, { z: -26, dist: 64, yaw: .12, tilt: 2 }, time, 15];
const GAIN = { spirit: ['heart', n => n], people: ['people2', n => n], hurt: ['ill', n => `${n} ill`], heal: ['good', () => 'The sick feel better'], study: ['idea', () => 'The invention moves on'], calm: ['w_moon', () => 'Quiet nights'], shard: ['shard', () => 'Lens shard'] };
const gains = (L, note = '') => L.length ? `<div class="gains">${L.map(([k, n], i) => { const G = GAIN[k], text = G ? G[1](n) : n; return `<div class="${n < 0 || k === 'hurt' ? 'minus' : ''}" style="animation-delay:${.12 + i * .09}s">${I(G ? G[0] : k)}${typeof text === 'number' ? plus(text) : text}</div>`; }).join('')}</div>${note ? `<p class="dim" style="text-align:center;font-size:14px;margin-top:-6px">${note}</p>` : ''}` : '';

const Talk = {
  on: false, busy: false, line: [], done: null,
  add(fn, first) { first ? this.line.unshift(fn) : this.line.push(fn); this.next(); },
  async next() { if (this.busy || !this.line.length) return; this.busy = true; if (Game.placing) Game.stopPlacing(); const f = this.line.shift(); try { await f(); } catch (e) { console.error(e); } this.hide(); this.busy = false; if (this.line.length) setTimeout(() => this.next(), 240); },
  card(html, cls = '') { if (Game.away && cls !== 'away') return Promise.resolve('gone'); return new Promise(done => { const o = $('#over'); o.innerHTML = html; o.className = 'on ' + cls; document.body.classList.add('talk'); this.on = true; this.done = done; if (Guide.now) Guide.hide(); setTimeout(() => { if (this.done === done && matchMedia('(hover: hover)').matches) $('#over .btn, #over .pick, #over .oathc')?.focus({ preventScroll: true }); }, 60); }); },
  pick(v) { const d = this.done; this.done = null; d?.(v); }, hide() { $('#over').className = ''; document.body.classList.remove('talk'); this.on = false; this.done = null; }, clear() { this.line.length = 0; this.pick('gone'); },

  /* ---------- something happens, or the scouts have found a place ---------- */
  shown(k, v, team) { const sim = Game.sim, dbl = team && sim.has('f5') ? 2 : 1; return Math.round(v * (v > 0 && k !== 'sun' ? sim.diff.gift * dbl : k === 'sun' && dbl > 1 ? 1.5 : 1)); },
  tags(o, team) { const sim = Game.sim, L = []; if (o.need) L.push(costs(o.need, sim.s.res)); if (o.chance !== undefined) L.push(`<span class="tag gold">${I('ask')}Risky</span>`); const g = []; for (const k in o.gain || {}) if (o.gain[k] > 0) g.push(o.chance === undefined ? `<span class="tag good">${I(k)}+${this.shown(k, o.gain[k], team)}</span>` : `<span class="tag">${I(k)}</span>`); if (o.people) g.push(`<span class="tag good">${I('people2')}${o.chance === undefined ? '+' + o.people : ''}</span>`); if (o.spirit > 0) g.push(`<span class="tag good">${I('heart')}${o.chance === undefined ? '+' + o.spirit : ''}</span>`); if (o.study && sim.s.study) g.push(`<span class="tag good">${I('idea')}</span>`); if (o.heal) g.push(`<span class="tag good">${I('good')}</span>`); if (o.calm) g.push(`<span class="tag good">${I('w_moon')}</span>`); return L.length + g.length ? `<span class="tags">${L.join('')}${o.need && g.length ? '<span class="dim">for</span>' : ''}${g.join('')}</span>` : ''; },
  ask(q) {
    const sim = Game.sim; if (!q || !sim.s.ask.includes(q) || this.busy) return; Panel.close(1); Atlas.close(1); this.add(async () => {
      if (!sim.s.ask.includes(q)) return Show.close(); const D = sim.options(q); if (q.k === 'oath') return this.oath(q, D); const team = q.k === 'place'; Sound.play('card'); await Show.open(D.id, team ? sim.s.p.filter(p => p.out === q.team) : []); await nap(team ? 900 : 550); let r, way = 0;
      for (;;) { const a = await this.cine(`<div class="card"><button class="x later" data-do="talk:later" aria-label="Later">${SVG.x}</button><div class="in scroll"><h2>${team ? D.name : D.title}</h2><p>${D.say}</p>${D.pick.map((o, i) => `<button class="pick${o.need && !sim.can(o.need) ? ' no' : ''}" data-do="talk:${i}"><b>${o.name}</b>${this.tags(o, team)}</button>`).join('')}</div></div>`); if (!(a >= 0)) return Show.close(Panel.name || sim.s.raid); Game.mute = 1; way = +a; r = sim.answer(q, way); Game.mute = 0; if (r) break; Sound.play('no'); const o = D.pick[+a]; Say.toast(Game.short(o.need), `Not enough ${RES_NAME[Game.short(o.need)].toLowerCase()}`, 'bad'); }
      this.hide(); Show.done(r, way); Game.tell(); Sound.play(r.luck ? r.list.some(([k, n]) => k === 'hurt' || n < 0 && k !== 'spirit') ? 'soft' : 'gain' : 'bad'); const send = team && r.list.some(([k, n]) => n > 0 && RES.includes(k) || k === 'people'); const say = r.say || D.pick[0].say || ''; await nap(700); await this.cine(`<div class="card"><div class="in scroll"><h2>${team ? D.name : D.title}</h2><p>${say}</p>${gains(r.list, send ? 'The scouts bring everything home on their sled.' : '')}<button class="btn wide" data-do="talk:ok">Go on</button></div></div>`);
      if (!send) Say.fly(Object.fromEntries(r.list.filter(([k, n]) => n > 0 && (RES.includes(k) || k === 'spirit' || k === 'people'))), innerWidth / 2, innerHeight * .55); Save.keep(sim); this.hide(); await Show.close();
    });
  },
  /* a card at the edge, the living picture stays free */
  cine(html) { const c = this.card(html, 'cine'), el = $('#over .card'); Show.free(el); setTimeout(() => { if (el?.isConnected) Show.free(el); }, 520); return c; },
  async oath(q, D) {
    const sim = Game.sim; Crowd.call('idle'); Sound.play('bell'); await Show.open('oath'); Crowd.settle(); await nap(1300); const a = await this.cine(`<div class="card"><div class="in scroll"><h2>${D.title}</h2><p>${D.say}</p><div class="oaths">${D.pick.map((o, i) => `<button class="oathc" data-do="talk:${i}">${I(OATH_ICON[o.id])}<b>${o.name}</b><em>“${o.text}”</em><span class="good">${minus(o.good)}</span><span class="bad">${minus(o.bad)}</span></button>`).join('')}</div><p class="dim" style="text-align:center;font-size:13.5px;margin:11px 0 0">A promise is forever.</p></div></div>`);
    if (!(a >= 0)) { Crowd.dismiss(); return Show.close(sim.s.raid); } sim.answer(q, +a); Game.tell(); this.hide(); Show.free(); if (Crowd.meet) Crowd.call('cheer'); Say.banner(OATH_ICON[D.pick[+a].id], D.pick[+a].name, 'This is our promise.'); Sound.play('oath'); await nap(3200); await Show.close(); Crowd.dismiss(); Save.keep(sim);
  },
  /* ---------- chapters ---------- */
  chapter(n) {
    const C = CHAPTERS[n], was = CHAPTERS[n - 1]; if (!C) return; this.add(async () => { Panel.close(1); if (Atlas.on) Atlas.close(); Sound.play('chapter'); Sound.say('ch' + n); const L = Object.entries(was?.gain || {}); await this.card(`<div class="chapter"><small>Chapter ${n + 1}</small><h1>${C.name}</h1><hr><p>${C.say}</p>${L.length ? `<div style="height:16px"></div>${gains(L)}` : ''}<button class="btn" data-do="talk:ok">Go on</button></div>`); Sound.shut(); Say.fly(Object.fromEntries(L), innerWidth / 2, innerHeight * .6); });
  },
  sure(title, text, yes, no = 'No') { return new Promise(done => this.add(async () => { Sound.play('card'); const a = await this.card(`<div class="card" style="max-width:350px"><div class="in" style="padding-top:18px"><h2>${title}</h2><p>${text}</p><div class="two2"><button class="btn blue" data-do="talk:no">${no}</button><button class="btn" data-do="talk:yes">${yes}</button></div></div></div>`); done(a === 'yes'); }, 1)); },
  /* the words of the storyteller, one after the other, over the living picture */
  async words(L, run = () => true) { for (const [id, text, ms] of L) { if (!run()) return; const d = document.createElement('div'); d.className = 'intro'; d.textContent = text; const n = Math.max(ms || 0, (Sound.say(id) || 0) * 1000 + 900, 2300 + text.length * 42); d.style.animationDuration = n + 'ms'; $('#title').append(d); await nap(n); d.remove(); } },

  /* ---------- the title ---------- */
  title() {
    const t = $('#title'); t.classList.add('on'); t.style.background = ''; t.innerHTML = `<div class="logo p-logo" role="img" aria-label="Emberhold, Survive the Frost"></div><nav>${this.nav()}</nav>`;
  },
  nav() {
    const info = Save.d.game ? Save.peek() : null; return `${info ? `<button class="btn big" data-do="resume"><span>Continue<br><small style="font-size:14px;font-weight:600">Day ${info.day}, ${many(info.n, 'person', 'people')}</small></span></button><button class="btn blue" data-do="begin">New settlement</button>` : '<button class="btn big" data-do="begin">Light the fire</button>'}<div class="trio"><button class="btn blue small" data-do="open:medals">Medals</button><button class="btn blue small" data-do="open:gifts">Gifts</button><button class="btn blue small" data-do="open:settings">Menu</button></div>`;
  },
  async begin() {
    if (Save.old) Save.load(); const g = Save.d.game, left = g ? Save.leaves(JSON.parse(g)) : 0; this.add(async () => {
      const a = await this.card(`<div class="card"><div class="in scroll" style="padding-top:18px"><h2>How cold should it be?</h2>${g ? `<p>Your old settlement ends here${left > 0 ? ` and leaves you ${left} embers for lasting gifts` : ''}.</p>` : '<div style="height:8px"></div>'}<div class="diffs">${DIFF.map(d => `<button class="pick diff" data-do="talk:${d.id}">${I(['w_sun', 'w_cloud', 'w_frost'][d.id])}<span><b>${d.name}</b><span class="dim" style="font-weight:600;font-size:14px">${d.text}</span></span></button>`).join('')}</div><div style="text-align:center;margin-top:14px"><button class="btn blue small" data-do="talk:no">Back</button></div></div></div>`); if (!(a >= 0)) return; this.hide(); Save.cash(); Game.found(+a);
    });
  },
  /* a film cut: the camera stands at a and glides to b */
  shot(a, b, time, y = 1) { Object.assign(Cam, { yaw: 0, y: 1, fly_: null, cover: 0, side: 0, cover_: 0, side_: 0, ...a }); Cam.derive(); Cam.fly(b.x || 0, b.z, b.dist, time, b.yaw, b.tilt); Cam.fly_.y = y; },
  /* ---------- the way into the valley ---------- */
  async intro(run) {
    const t = $('#title'); t.classList.add('on'); t.style.background = 'linear-gradient(transparent 45%, rgba(5,8,22,.75))'; t.innerHTML = '<button class="btn blue small" id="skip" data-do="skip">Skip</button>'; const cut = (...q) => run() && this.shot(...q); Scene.storm = 1; Scene.calm = .55; Scene.clock = 6.72;
    // the storm clears: the valley, and something small and dark in the middle of it
    cut({ x: 0, z: -10, y: 18, dist: 130, yaw: 1.2, tilt: 6 }, { z: -8, dist: 108, yaw: 1.02, tilt: 5.6 }, 8, 16); await this.words([['in0', 'The winter came a hundred years ago, and it never left.']], run);
    if (run()) { Scene.calm = 1.2; Scene.clock = 7.35; Crowd.walkIn(26.5); } cut({ x: 0, z: 25, y: 1.8, dist: 13, yaw: Math.PI + .16, tilt: 3 }, { z: 21, dist: 12, yaw: Math.PI - .12, tilt: 3 }, 6.5, 1.7); await this.words([['in1', 'Six of you made it over the pass.']], run);
    if (run()) { Scene.clock = START_HOUR; Crowd.walkIn(12, .7); } cut({ x: 0, z: 5, y: 3, dist: 24, yaw: -.5, tilt: 10 }, { z: 1, dist: 27, yaw: -.2, tilt: 11 }, 8, 4.4); await this.words([['in2', 'In the middle of the valley stands the Great Furnace, cold for a hundred years.']], run);
    const nx = Cam.w < Cam.h ? .62 : 0; cut({ x: nx - 3.2, z: 2.6, y: 1.5, dist: 5.8, yaw: .56, tilt: 13 }, { x: nx - 3.7, z: 2.3, dist: 4.7, yaw: .36, tilt: 14 }, 7, 1.1); await this.words([['in3', 'Firewood still lies on its steps, as if someone had been waiting.']], run); if (run()) Game.play(1);
  },

  /* ---------- the end ---------- */
  stats(sim) { const s = sim.s, st = s.st, L = [['Days', sim.day], ['People', s.p.length], ['Taken in', s.arrived], ['Lost', st.dead.length + st.left], ['Buildings', st.built], ['Attacks', st.raids], ['Inventions', `${s.tech.length}/20`], ['Places', `${Object.keys(s.places).length}/${PLACES.length}`]]; return `<div class="stats">${L.map(([a, b]) => `<span>${a}</span><b>${b}</b>`).join('')}</div>`; },
  over(why) {
    const sim = Game.sim; this.line.length = 0; this.pick('gone'); this.add(async () => {
      Panel.close(1); Atlas.close(1); Sound.music('sad'); await nap(900); await Show.open('over'); await nap(1700); Sound.say('over'); const D = Save.d.dawns, a = await this.cine(`<div class="card"><div class="in scroll"><h2>${why === 'empty' ? 'The valley is silent' : 'Nobody believes anymore'}</h2><p>${why === 'empty' ? 'The snow covers the paths, one after the other. Somewhere Ash is howling. But a fire that has burned once can burn again.' : 'One morning the gate stands open and the tracks lead south. Hope can freeze too. But nobody says it has to end like this.'}</p>${this.stats(sim)}${D.map((d, i) => `<button class="btn ${i ? 'blue' : ''} wide" style="margin-bottom:12px" data-do="talk:d${i}">Back to the dawn of day ${d[0]}</button>`).join('')}<button class="btn blue wide" data-do="talk:new">Leave it to the snow</button></div></div>`);
      this.hide(); if (a === 'gone') return; if (a[0] === 'd') Game.back(+a.slice(1)); else { Save.keep(sim); Save.cash(); Save.d.game = null; Save.d.dawns = []; Save.write(); Game.toTitle(); }
    });
  },
  /* the Beacon is ready before the Great Frost is over: its light goes on, but nobody can see it yet */
  early() {
    this.add(async () => {
      const sim = Game.sim, t = $('#title'), veil = $('#veil'); Panel.close(1); Atlas.close(1); Show.close(1); Game.mode = 'film'; $('#toasts').innerHTML = $('#banner').innerHTML = ''; document.body.classList.add('quiet'); veil.classList.add('on'); await nap(800); Scene.clock = 20.6; Scene.quiet = 1; Crowd.call('cheer'); Crowd.settle(); Cam.locked = true; t.classList.add('on'); t.style.background = 'linear-gradient(transparent 55%, rgba(5,8,22,.62))'; t.innerHTML = '';
      this.shot(...lamp(12)); veil.classList.remove('on'); await nap(1500); Scene.ignite(); Sound.play('beam'); sim.s.lamp = 1; await nap(1800); await this.words([['wait', 'Its light climbs over the cliffs. But nobody answers. Not yet.']]); veil.classList.add('on'); await nap(720); Crowd.dismiss(); Cam.tilt = null; Object.assign(Cam, { x: 0, y: 1, z: 3, dist: 54, yaw: 0, fly_: null }); Game.play(); Save.keep(sim); veil.classList.remove('on');
    });
  },
  ending() {
    this.add(async () => {
      const sim = Game.sim, s = sim.s, t = $('#title'), veil = $('#veil'); Panel.close(1); Atlas.close(1); Show.close(1); Game.mode = 'end'; $('#toasts').innerHTML = $('#banner').innerHTML = ''; document.body.classList.add('quiet'); veil.classList.add('on'); Sound.music('finale'); await nap(800); Scene.clock = 22.4; Scene.quiet = 1; Crowd.call('cheer'); Crowd.settle(); Cam.locked = true; Scene.shift = 118 - Scene.T; Scene.flare = Scene.flare_ = 0; Scene.auroraTo = Scene.aurora = .12; t.classList.add('on'); t.style.background = 'linear-gradient(transparent 55%, rgba(5,8,22,.62))'; t.innerHTML = '';
      // the light goes on
      veil.classList.remove('on'); if (s.lamp) Scene.flare = Scene.flare_ = 1; else { this.shot(...lamp(9)); await nap(1500); Scene.ignite(); Sound.play('beam'); await this.words([['end0', 'And then there is light.']]); }
      // up along the beam, which now reaches into the sky
      Scene.tall = 1; this.shot({ x: 0, z: -36, y: 21, dist: 44, yaw: .3, tilt: -1 }, { x: 0, z: -40, dist: 62, yaw: .12, tilt: -23 }, 6.2, 66); await this.words([['end1', 'It climbs over the cliffs, higher than any storm.']]);
      // far behind the mountains
      Scene.flare = Scene.flare_ = 0; Scene.auroraTo = .5; Scene.aurora = Math.min(Scene.aurora, .7); this.shot({ x: 0, z: -66, y: 46, dist: 60, yaw: -.04, tilt: -5 }, { x: 4, z: -84, dist: 60, yaw: 0, tilt: -7 }, 15, 50); setTimeout(() => Scene.answers = 1, 900); await this.words([['end2', 'Far away, behind the mountains, another light answers.']]); Scene.answers = 4; await this.words([['end3', 'And another. And another.']]);
      // and back to the people
      Scene.tall = 0; Scene.flare = Scene.flare_ = .5; Scene.auroraTo = 1; this.shot({ x: 0, z: -24, y: 15, dist: 60, yaw: Math.PI + .16, tilt: 15 }, { x: 0, z: -16, dist: 68, yaw: Math.PI - .05, tilt: 17 }, 24, 13); await this.words([['end4', 'You are not the only ones.']]);
      const got = Save.cash(), end = this.cine(`<div class="card final"><div class="in scroll"><h2>Emberhold lives</h2><p>${many(s.p.length, 'person', 'people')} can say: I was there.</p><div class="names"><div style="animation-duration:${Math.round(9 + s.p.length * .55)}s">${s.p.map(p => p.n).join(' · ')}</div></div>${this.stats(sim)}${got ? gains([['ember', got]], 'Embers buy lasting gifts for your next settlement.') : ''}<button class="btn wide" data-do="talk:ok">Stay with them</button></div></div>`), el = $('#over .card'); if (innerWidth > innerHeight * 1.1) Cam.side = el.offsetWidth / innerWidth; else { Cam.cover = el.offsetHeight / innerHeight; Cam.fly(0, 0, 74, 7, Math.PI + .1, 25); Cam.fly_.y = 3; } await end;
      t.classList.remove('on'); Cam.cover = Cam.side = 0; Scene.clock = null; Scene.quiet = 0; Scene.answers = 0; Scene.flare = 1; Crowd.dismiss(); Game.play(); Save.keep(sim);
    });
  },
};
