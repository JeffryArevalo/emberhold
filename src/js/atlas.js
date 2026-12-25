/* ============================================================
   THE MAP
   Names, signs and the card over the living land from realm.js.
   Everything here only follows the 3D picture below it.
   ============================================================ */
const HOME = [50, 91];
const Atlas = {
  on: false, sel: null, key: '', fkey: '', at: [],
  open() {
    if (this.on) return; Panel.close(1); if (Game.placing) Game.stopPlacing(); this.on = true; const el = $('#atlas'), sim = Game.sim, s = sim.s, run = this.run = (this.run || 0) + 1; el.innerHTML = `<div class="pins"></div><header><h2>The Frozen Lands<small></small></h2><button class="x" data-do="close" aria-label="Close">${SVG.x}</button></header><div class="hold"></div>`; el.setAttribute('aria-hidden', 'false'); this.key = this.fkey = ''; Sound.play('map');
    const team = s.teams.find(t => t.asked) || null, open = PLACES.filter(p => sim.placeOpen(p) && !s.teams.some(t => t.to === p.id)); this.sel = (team && team.to) || open.sort((a, b) => a.h - b.h)[0]?.id || s.teams[0]?.to || null;
    const mist = $('#veil'); mist.classList.add('mist'); mist.style.setProperty('--mist', Scene.light?.night > .5 ? '#22305e' : '#b3c5e4'); Show.blink(() => { if (!this.on || this.run !== run) return; Show.start('map', Realm); this.draw(); el.classList.add('on'); this.cover(); Cam.cover_ = Cam.cover; Cam.side_ = Cam.side; Cam.derive(); this.look(this.sel, 1.9); });
  },
  /* quiet: something else takes over the screen at once */
  close(quiet) { if (!this.on) return; this.on = false; const el = $('#atlas'); el.classList.remove('on'); el.setAttribute('aria-hidden', 'true'); if (quiet) return; Sound.play('close'); Show.close(); },
  /* the camera goes to a place; wide enough to see where the way leads */
  look(id, time = .9) { if (Show.land !== Realm) return; const q = Realm.by[id]; if (!q) { Cam.fly(0, 18, this.far(33), time); return; } const a = q.from, wide = Math.max(17, Math.abs(q.x - a.x) * .5 + 11, Math.hypot(q.x - a.x, q.z - a.z) * .62), c = Object.assign(Object.create(Cam), { x: lerp(q.x, a.x, .30), y: 1, z: lerp(q.z, a.z, .30), dist: this.far(wide), tilt: null, shake: 0, cover_: Cam.cover, side_: Cam.side, e: [0, 0, 0], f: [0, 0, 0], s: [1, 0, 0], u: [0, 1, 0], look: [0, 1, 0] }), top = q.fog > .5 ? 5 : Land.models[q.m].h * Realm.K + 1.6;
    for (let i = 0; i < 16; i++) { c.derive(); if (c.spot(q.x, q.y + top, q.z)[1] > 98) break; c.z -= 1.8; c.dist = Math.min(Cam.far, c.dist * 1.02); } Cam.fly(c.x, c.z, c.dist, time);                          // the sign above a tall place stays below the title
  },
  far(w) { return clamp(w / (Cam.tx * (1 - Cam.side)), Cam.near, Cam.far); },
  pick(id) { this.sel = id; Sound.play('tap'); this.draw(); this.look(id); },
  cover() { const f = $('#atlas .foot'); if (!f) { Cam.cover = Cam.side = 0; return; } const r = f.getBoundingClientRect(), wide = innerWidth > innerHeight * 1.1; Cam.cover = wide ? 0 : clamp((innerHeight - r.top) / innerHeight, 0, .6); Cam.side = wide ? clamp((innerWidth - r.left) / innerWidth, 0, .5) : 0; },
  draw() {
    const sim = Game.sim, s = sim.s, key = Object.keys(s.places).join() + s.teams.map(t => t.id + ':' + t.asked + t.back).join() + this.sel; if (key !== this.key) {
      this.key = key; Realm.prepare(); this.at = []; const box = $('#atlas .pins'), seen = P => !P.after || s.places[P.after]; box.innerHTML = `<div class="pin home" data-at="home"><b>Emberhold</b></div>` + PLACES.map(P => { const st = s.places[P.id] ? 'done' : seen(P) ? 'open' : 'fog', gone = s.teams.some(t => t.to === P.id && !t.back); return `<button class="pin ${st}${this.sel === P.id ? ' sel' : ''}" data-at="${P.id}" data-do="pin:${P.id}" aria-label="${st === 'fog' ? 'Unknown' : P.name}">${gone && st === 'open' ? '' : `<i>${st === 'fog' ? '?' : I(st === 'done' ? 'good' : P.shard ? 'shard' : 'ask')}</i>`}${st === 'fog' ? '' : `<b>${st === 'done' ? I('good') : ''}${P.name}</b>`}</button>`; }).join('') + s.teams.map(t => `<button class="pin trip" data-at="t${t.id}" data-do="${t.asked ? 'ask' : 'pin:' + t.to}" aria-label="Scouts"><i>${I(t.asked ? 'ask' : 'sled')}</i><b></b></button>`).join('');
      for (const e of $$('.pin', box)) this.at.push({ e, id: e.dataset.at, i: $('i', e), b: $('b', e), x: 0, y: 0, h: 0, l: 0 }); $('#atlas header small').textContent = `${Object.keys(s.places).length} of ${PLACES.length} places explored, ${s.shards} of 4 lens shards`; this.pins();
    }
    this.foot(); this.live();
  },
  /* keeps the names on their places, called after every picture */
  pins() {
    if (!this.on || Show.land !== Realm) return; const s = Game.sim.s, K = Realm.K, w = innerWidth, h = innerHeight, small = Cam.dist > this.far(36), el = $('#atlas'); if (small !== this.small) { this.small = small; el.classList.toggle('small', small); }
    for (const a of this.at) {
      let x, y, z, top, r; if (a.id === 'home') { ({ x, y, z } = Realm.home); top = 6; r = 8.6; } else if (a.id[0] === 't' && a.e.classList.contains('trip')) { const t = s.teams.find(t => t.id === +a.id.slice(1)); if (!t || t.px === undefined) continue; x = t.px; z = t.pz; y = Land.h(x, z); top = 4.6; r = .4; } else { const q = Realm.by[a.id], m = Land.models[q.m]; x = q.x; y = q.y; z = q.z; top = q.fog > .5 ? 5 : m.h * K + 1.6; r = Math.min(6, m.r * K * .78); }
      const p = Cam.spot(x, y, z), u = Cam.spot(x, y + top, z), l = Cam.spot(x, y, z + r), off = p[0] < -90 || p[0] > w + 90 || p[1] < -90 || p[1] > h + 60, X = off ? -999 : p[0], Y = p[1], H = u[1] - Y, L = l[1] - Y; if (Math.abs(X - a.x) + Math.abs(Y - a.y) > .15) { a.x = X; a.y = Y; a.e.style.transform = `translate3d(${X.toFixed(1)}px,${Y.toFixed(1)}px,0)`; } if (a.i && Math.abs(H - a.h) > .3) { a.h = H; a.i.style.transform = `translate3d(0,${H.toFixed(1)}px,0)`; } if (a.b && Math.abs(L - a.l) > .3) { a.l = L; a.b.style.transform = `translate3d(-50%,${L.toFixed(1)}px,0)`; }
    }
  },
  /* the card of the chosen place */
  foot() {
    const sim = Game.sim, s = sim.s, P = PLACES.find(p => p.id === this.sel), free = sim.idle.length + s.p.filter(p => p.job && sim.able(p)).length; if (!P) { if (!this.fkey) { this.fkey = '-'; $('#atlas .hold').innerHTML = `<div class="foot"><h3>Every place has been explored</h3><p>You have seen everything these lands were hiding.</p></div>`; } return; } const seen = !P.after || s.places[P.after], team = s.teams.find(t => t.to === P.id), h = hrs(sim.tripHours(P)); let t = '', b = ''; if (s.places[P.id] && !team) t = `Explored. ${P.pick[s.places[P.id] - 1]?.say || ''}`; else if (!seen) t = 'Clouds hide it. The way leads through another place.'; else if (team) t = team.asked ? 'The scouts have arrived and are waiting for your decision.' : team.back ? `The scouts are on their way home, about ${hrs(team.at * sim.tripHours(P))} more.` : `The scouts are on their way, about ${hrs((1 - team.at) * sim.tripHours(P))} more.`; else t = `${h} each way${P.danger ? ', dangerous' : ''}${P.shard ? '. The old maps show a piece of glass here' : ''}. Three scouts go and take 6 food along.`;
    if (team?.asked) b = `<button class="btn wide" data-do="ask">Decide</button>`; else if (seen && !team && !s.places[P.id]) { const why = !sim.of('scout').length ? 'Build a scout camp first' : s.teams.length >= sim.teamsMax ? 'All scouts are out' : sim.wx.frost > .1 ? 'Not in the Great Frost' : s.res.food < 6 ? 'Not enough food' : free < 3 || s.p.length < 7 ? 'Not enough people' : ''; b = `<button class="btn wide${why ? ' no' : ''}" data-do="send:${P.id}">${why ? I('lock') + why : 'Send scouts'}</button>`; }
    const k = P.id + t + b; if (k === this.fkey) return; const fresh = !this.fkey?.startsWith(P.id); this.fkey = k; $('#atlas .hold').innerHTML = `<div class="foot"${fresh ? '' : ' style="animation:none"'}><h3>${seen ? P.name : 'Behind the clouds'}</h3><p>${t}</p>${b}</div>`; this.cover(); if (fresh) setTimeout(() => this.on && this.cover(), 380);
  },
  live() { if (!this.on) return; const sim = Game.sim; for (const a of this.at) if (a.e.classList.contains('trip')) { const t = sim.s.teams.find(t => t.id === +a.id.slice(1)), P = t && PLACES.find(p => p.id === t.to); if (P) a.b.textContent = t.asked ? 'Arrived' : hrs((t.back ? t.at : 1 - t.at) * sim.tripHours(P)); } },
  frame(dt) { if (!this.on || Show.land !== Realm || (this.t = (this.t || 0) + dt) < .25) return; this.t = 0; this.draw(); },
};
