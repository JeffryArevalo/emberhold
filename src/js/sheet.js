/* ============================================================
   THE SHEET OF SIGNS
   Small pictures, digits and bars that the painter puts above houses
   and people. Drawn once when the game starts.
   ============================================================ */
const Sheet = {
  at: {}, wide(n) { return this.w[n] || .6; }, w: {}, N: 1024,
  async build() {
    const ICONS = await Parts.need('ICONS'), N = this.N, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'), F = 'Kreon, Georgia, serif'; let x = 4, y = 4, row = 0; const place = (name, w, h, draw) => { if (x + w + 6 > N) { x = 4; y += row + 6; row = 0; } g.save(); g.translate(x, y); draw(w, h); g.restore(); this.at[name] = [x / N, y / N, (x + w) / N, (y + h) / N]; this.w[name] = w / h; x += w + 6; row = Math.max(row, h); };
    for (const [k, fill] of [['w', '#fff6e2'], ['r', '#ff9d86']]) for (const ch of '0123456789+-ful') { g.font = `800 62px ${F}`; const w = Math.ceil(g.measureText(ch).width) + 14; place(k + ch, w, 72, (w, h) => { g.font = `800 62px ${F}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = 13; g.strokeStyle = 'rgba(20,24,42,.92)'; g.strokeText(ch, w / 2, h / 2 + 3); g.fillStyle = fill; g.fillText(ch, w / 2, h / 2 + 3); }); }
    const pill = (w, h, r, col) => { g.beginPath(); g.roundRect(0, 0, w, h, r); g.fillStyle = col; g.fill(); }; place('bar0', 176, 30, (w, h) => { pill(w, h, 15, 'rgba(18,22,40,.88)'); g.lineWidth = 3; g.strokeStyle = 'rgba(255,236,200,.35)'; g.stroke(); }); const fill = (name, a, b) => place(name, 176, 30, (w, h) => { g.beginPath(); g.roundRect(5, 5, w - 10, h - 10, 10); const q = g.createLinearGradient(0, 5, 0, h - 5); q.addColorStop(0, a); q.addColorStop(1, b); g.fillStyle = q; g.fill(); }); fill('bar1', '#ff9a78', '#d8432e'); fill('bar2', '#ffe49a', '#f0962c');
    place('bub', 104, 118, (w, h) => { g.beginPath(); g.moveTo(w / 2 - 13, h - 26); g.lineTo(w / 2, h - 4); g.lineTo(w / 2 + 13, h - 26); g.closePath(); g.fillStyle = '#fff3d8'; g.shadowColor = 'rgba(8,12,30,.55)'; g.shadowBlur = 10; g.shadowOffsetY = 3; g.fill(); g.beginPath(); g.arc(w / 2, 50, 43, 0, 7); const q = g.createLinearGradient(0, 8, 0, 92); q.addColorStop(0, '#fffaf0'); q.addColorStop(1, '#f1dcb4'); g.fillStyle = q; g.fill(); g.shadowColor = 'transparent'; g.lineWidth = 4; g.strokeStyle = '#d99a3e'; g.stroke(); });
    for (const n of Object.keys(ICONS)) { const im = new Image(); im.src = ICONS[n]; try { await im.decode(); } catch (e) { continue; } place(n, 92, 92, (w, h) => g.drawImage(im, 0, 0, w, h)); }
    const bits = await createImageBitmap(c, { premultiplyAlpha: 'premultiply' }).catch(() => null); Stage.load('sheet', { img: bits || c, w: N, h: N });
  },
};
