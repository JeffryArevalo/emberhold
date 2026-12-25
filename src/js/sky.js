/* ============================================================
   LIGHT AND WEATHER
   Colors of the sky, sun, moon and mist for every hour of the day.
   ============================================================ */
const Sky = {
  //        hour  sun or moon color     light from above     light from below    mist               mist   sky above            sky at the horizon   night expo satur
  keys: [
    [0, [.105, .185, .400], [.022, .046, .118], [.016, .024, .055], [.016, .030, .072], .0046, [.004, .010, .034], [.026, .056, .125], 1, 1.42, 1.16],
    [5.2, [.105, .185, .400], [.026, .050, .125], [.018, .026, .060], [.020, .036, .082], .0050, [.006, .014, .044], [.040, .070, .155], 1, 1.40, 1.16],
    [6.4, [.62, .34, .30], [.130, .140, .270], [.090, .080, .130], [.240, .180, .260], .0070, [.045, .070, .200], [.560, .300, .300], .62, 1.20, 1.14],
    [7.6, [1.75, .90, .50], [.165, .215, .400], [.120, .115, .175], [.440, .370, .460], .0058, [.110, .185, .420], [.860, .560, .440], .20, 1.02, 1.12],
    [10, [2.05, 1.66, 1.26], [.250, .380, .660], [.170, .205, .300], [.520, .640, .840], .0040, [.130, .310, .660], [.600, .740, .920], 0, .84, 1.20],
    [14, [2.05, 1.68, 1.28], [.250, .380, .660], [.170, .205, .300], [.520, .640, .840], .0040, [.130, .310, .660], [.600, .740, .920], 0, .84, 1.20],
    [16.4, [1.95, 1.08, .58], [.185, .240, .450], [.140, .130, .200], [.500, .430, .510], .0050, [.120, .200, .470], [.880, .620, .480], .12, 1.0, 1.14],
    [17.8, [1.15, .40, .26], [.092, .104, .250], [.066, .056, .110], [.250, .150, .240], .0058, [.055, .070, .240], [.780, .320, .270], .58, 1.18, 1.16],
    [19, [.105, .185, .400], [.030, .054, .135], [.020, .028, .064], [.030, .044, .100], .0050, [.012, .022, .070], [.095, .110, .230], .96, 1.38, 1.14],
    [24, [.105, .185, .400], [.022, .046, .118], [.016, .024, .055], [.016, .030, .072], .0046, [.004, .010, .034], [.026, .056, .125], 1, 1.42, 1.16]],
  now: { sun: [0, 1, 0], sunCol: [0, 0, 0], sky: [0, 0, 0], gnd: [0, 0, 0], fog: [0, 0, 0], fogD: 0, top: [0, 0, 0], hor: [0, 0, 0], night: 0, expo: 1, sat: 1, moon: 0, stars: 0 },
  at(h, storm = 0, gloom = 0, frost = 0) {
    h = (h % 24 + 24) % 24; const K = this.keys; let i = 0; while (K[i + 1][0] <= h) i++; const a = K[i], b = K[i + 1], t = smooth(0, 1, (h - a[0]) / (b[0] - a[0])), n = this.now, mix3 = (o, p, q) => { for (let k = 0; k < 3; k++) o[k] = lerp(p[k], q[k], t); };
    mix3(n.sunCol, a[1], b[1]); mix3(n.sky, a[2], b[2]); mix3(n.gnd, a[3], b[3]); mix3(n.fog, a[4], b[4]); n.fogD = lerp(a[5], b[5], t); mix3(n.top, a[6], b[6]); mix3(n.hor, a[7], b[7]); n.night = lerp(a[8], b[8], t); n.expo = lerp(a[9], b[9], t); n.sat = lerp(a[10], b[10], t);
    // the sun crosses behind the settlement from right to left; at night the moon stands high on the left
    n.moon = h < 6 || h > 18.4 ? 1 : 0; const u = (h - 6) / 12.4, az = lerp(.62, -3.55, u), el = .20 + .52 * Math.sin(Math.PI * clamp(u, .0, 1)); if (n.moon) { const m = h > 12 ? (h - 18.4) / 11.6 : (h + 5.6) / 11.6, q = lerp(-2.55, -1.75, m); n.sun = [Math.cos(q) * .72, .66, Math.sin(q) * .72]; } else n.sun = [Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el)];
    const l = Math.hypot(...n.sun); n.sun = n.sun.map(v => v / l); const dim = Math.min(smooth(0, .5, Math.abs(h - 6)), smooth(0, .5, Math.abs(h - 18.4))); for (let k = 0; k < 3; k++) n.sunCol[k] *= dim; n.stars = smooth(.55, .95, n.night) * (1 - storm);
    if (storm > 0 || gloom > 0) { const s = Math.max(storm, gloom * .7), g = lerp(1, .22, n.night), blue = [lerp(1, .34, n.night), lerp(1, .66, n.night), lerp(1, 1.42, n.night)]; for (let k = 0; k < 3; k++) { const b = blue[k]; n.sunCol[k] *= 1 - .86 * s; n.sky[k] = lerp(n.sky[k], [.36, .41, .50][k] * g * b, s * .75); n.gnd[k] = lerp(n.gnd[k], [.27, .30, .36][k] * g * b, s * .75); n.fog[k] = lerp(n.fog[k], [.50, .56, .66][k] * g * (1 - .48 * n.night) * b, s); n.top[k] = lerp(n.top[k], [.30, .36, .46][k] * g * b, s); n.hor[k] = lerp(n.hor[k], [.52, .58, .68][k] * g * b, s); } n.fogD = lerp(n.fogD, lerp(.021, .013, n.night), storm) + gloom * .004; n.sat *= 1 - .16 * s * (1 - n.night); }
    if (frost > 0) { const d = 1 - .52 * frost, b = [.62, .86, 1.22]; for (let k = 0; k < 3; k++) { n.sunCol[k] = lerp(n.sunCol[k], n.sunCol[k] * .8 * b[k], frost); n.sky[k] *= lerp(1, d * b[k], frost); n.gnd[k] *= lerp(1, d * b[k], frost); n.fog[k] *= lerp(1, .42 * b[k], frost); n.top[k] *= lerp(1, .4 * b[k], frost); n.hor[k] *= lerp(1, .42 * b[k], frost); } n.fogD *= 1 - .38 * frost; n.night = Math.max(n.night, .72 * frost); n.sat *= 1 + .1 * frost; }
    return n;
  },
};
