// ---- painted versions: Overhead, Sun today, the planets from above, the highest constellation
/** Sky colours from the horizon up by the Sun's height: [top, middle, low]. */
const SKYC = a => { const S = [[-18, [3, 5, 14], [8, 12, 30], [18, 24, 50]], [-10, [8, 13, 38], [24, 34, 78], [62, 58, 104]], [-4, [22, 40, 92], [88, 84, 140], [224, 128, 104]], [3, [52, 108, 186], [146, 168, 208], [255, 184, 112]], [14, [44, 114, 208], [110, 172, 234], [196, 224, 244]], [60, [28, 96, 204], [86, 156, 232], [180, 216, 245]]];
  let i = 1; while (i < S.length - 1 && S[i][0] < a) i++; const k = clamp((a - S[i - 1][0]) / (S[i][0] - S[i - 1][0])); return [1, 2, 3].map(j => mix(S[i - 1][j], S[i][j], k)); };
function mark(g, o, s, x, y, size, col, align) { if (globalThis.PIX) o.marks.push([s, x, y, size, col, align]); else text(g, s, x, y, size, col, align); }
const css = v => `rgb(${v.map(Math.round)})`;
/** A round glow: soft in the painted set, solid rings in dots. */
function halo(g, x, y, r, col, a) { if (globalThis.PIX) { g.globalAlpha = a * .5; pixDisc(g, x, y, r * .7, col); pixDisc(g, x, y, r * .4, col); g.globalAlpha = 1; return; }
  const s = g.createRadialGradient(x, y, 0, x, y, r); s.addColorStop(0, col); s.addColorStop(1, col + '00'); g.globalAlpha = a; g.fillStyle = s; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.globalAlpha = 1; }
function sunGlow(g, x, y, low, oled, r, glow, a) { if (!globalThis.PIX) return halo(g, x, y, glow, low > .6 ? '#ffd090' : '#fff3c8', oled ? a * .5 : a);
  const [out, mid] = oled ? ['#3a2420', '#5c3028'] : low > .6 ? ['#eea066', '#ffc47c'] : ['#9cc6f2', '#c8e2fa']; pixDisc(g, x, y, r * 2, out); pixDisc(g, x, y, r * 1.45, mid); }
const disc_ = (g, x, y, r, col) => { if (globalThis.PIX) pixDisc(g, x, y, r, col); else { g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } };
function bright(g, x, y, s, a = 1) { const r = Math.max(.6, 2.5 - .55 * s.mag), col = (globalThis.PIX && PIXTINT[s.c]) || TINT[s.c]; if (s.mag < 1.6 && !globalThis.PIX) halo(g, x, y, r * 5, TINT[s.c], .35 * a); dot(g, x, y, r, col, a); }

/** The Milky Way on the whole dome: each dot is a height and bearing, then a place in the galaxy. */
function paintDome(size, date, place) { const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'), img = g.createImageData(size, size), d = img.data, lst = sidereal(date, place.lon), f = place.lat, R = size / 2;
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const px = (x + .5 - R) / R, py = (y + .5 - R) / R, r = Math.hypot(px, py); if (r > 1) continue;
    const alt = 90 - 2 * atan2(r, 1), az = atan2(-px, -py), dec = asin(sin(f) * sin(alt) + cos(f) * cos(alt) * cos(az)), ha = atan2(-sin(az) * cos(alt), sin(alt) * cos(f) - cos(alt) * sin(f) * cos(az)), ra = lst - ha;
    const b = asin(sin(dec) * sin(27.128) + cos(dec) * cos(27.128) * cos(ra - 192.859)); if (Math.abs(b) > 35) continue;
    const l = norm(122.932 - atan2(cos(dec) * sin(ra - 192.859), sin(dec) * cos(27.128) - cos(dec) * sin(27.128) * cos(ra - 192.859))), u = unit(b, l), fc = l > 180 ? l - 360 : l;
    const core = Math.exp(-(fc * fc / 900 + b * b / 90)), band = Math.exp(-b * b / (2 * Math.pow(6 + 5 * Math.exp(-fc * fc / 3000), 2))) * (.34 + .66 * Math.exp(-fc * fc / 9000));
    const clump = fbm(u[0] * 14, u[1] * 14, u[2] * 14, 5), lane = Math.exp(-Math.pow((b - 1 - (fbm(u[0] * 6, u[1] * 6, u[2] * 6, 4) - .5) * 9) / 3.2, 2)) * smooth(110, 40, Math.abs(fc)), dust = clamp(lane * (fbm(u[0] * 22, u[1] * 22, u[2] * 22, 4) - .30) * 3.4);
    const light = (band * (.25 + 1.5 * clump * clump) + core * .8) * (1 - dust * .82), col = mix([150, 168, 220], [255, 214, 168], clamp(core * 1.3 + dust * .5)), n = (y * size + x) * 4;
    d[n] = col[0]; d[n + 1] = col[1]; d[n + 2] = col[2]; d[n + 3] = 255 * clamp(light * .62); }
  g.putImageData(img, 0, 0); return c; }

/** A ring of firs round the edge of the view, tips towards the middle: lying in a clearing and looking up. */
function treeRing(g, cx, cy, R, oled) { g.fillStyle = oled ? '#04070a' : '#03050a';
  for (let i = 0; i < 96; i++) { const a = i / 96 * 360 + rnd(i + 3) * 3, tall = 5 + 30 * Math.pow(noise(i / 6, 3, 9), 2.4) + 8 * rnd(i * 7), wide = 5 + 4 * rnd(i * 11), at = (r, t) => [cx + r * cos(a) - t * sin(a), cy + r * sin(a) + t * cos(a)];
    g.beginPath(); g.moveTo(...at(R - tall, 0)); for (const [f, w] of [[.62, .42], [.58, .2], [.28, .75], [.24, .45], [-.3, 1]]) g.lineTo(...at(R - tall * f, w * wide)); g.lineTo(...at(R + 8, wide)); g.lineTo(...at(R + 8, -wide)); for (const [f, w] of [[-.3, 1], [.24, .45], [.28, .75], [.58, .2], [.62, .42]]) g.lineTo(...at(R - tall * f, -w * wide)); g.fill(); } }

/** The same ring in dots: each fir is three or four rows, its tip towards the middle, turned to the nearest of the four ways. */
function pixRing(g, cx, cy, R) { const snap = v => Math.round(v / 2) * 2; g.fillStyle = '#05060f';
  for (let y = snap(cy - R - 8); y <= cy + R + 8; y += 2) for (let x = snap(cx - R - 8); x <= cx + R + 8; x += 2) { const d = Math.hypot(x + 1 - cx, y + 1 - cy); if (d > R - 5 && d < R + 8) g.fillRect(x, y, 2, 2); }
  for (let i = 0, n = 46; i < n; i++) { const a = i / n * 360, rows = rnd(i * 7 + 5) > .5 ? 4 : 3, x = snap(cx + (R - 9) * cos(a)), y = snap(cy + (R - 9) * sin(a)), side = Math.abs(cos(a)) > Math.abs(sin(a)), dir = -Math.sign(side ? cos(a) : sin(a));
    for (let k = 0; k < rows; k++) { const half = (rows === 4 ? [4, 2, 2, 0] : [4, 2, 0])[k]; if (k === 0) { const ox = side ? -dir * 2 : 0, oy = side ? 0 : -dir * 2; g.fillRect(x + ox, y + oy, 2, 2); g.fillRect(x + ox * 2, y + oy * 2, 2, 2); } if (side) g.fillRect(x + dir * k * 2, y - half, 2, 2 * half + 2); else g.fillRect(x - half, y + dir * k * 2, 2 * half + 2, 2); } } }

ART.push(['Overhead', (g, o, t, H) => { const sa = horizon(planet('sun', o.date), o.date, o.place).alt, [top, mid, low] = SKYC(sa), R = 156, cx = 180, cy = H * .485, dark = smooth(-3, -14, sa);
  g.fillStyle = o.oled ? '#000' : '#05070d'; g.fillRect(-EX, 0, 360 + 2 * EX, H);
  if (!o.oled) stars(g, 70, H, o.oled, t, 210);
  g.save(); g.beginPath(); g.arc(cx, cy, R, 0, 7); g.clip();
  const s = g.createRadialGradient(cx, cy, 0, cx, cy, R); s.addColorStop(0, css(o.oled ? top.map(v => v * .25) : mix(top, mid, .6))); s.addColorStop(.65, css(o.oled ? mid.map(v => v * .3) : mid)); s.addColorStop(1, css(o.oled ? low.map(v => v * .4) : low)); g.fillStyle = s; g.fillRect(cx - R, cy - R, 2 * R, 2 * R);
  const p = whole(cx, cy, R); if (globalThis.PIX) o.marks = [];
  if (dark > 0) { const px = Math.round(2 * R * Math.min(o.k, 1.5)), key = [px, Math.round(o.date / 3e5), o.place.lat, o.place.lon].join(); if (o.key !== key) { o.key = key; o.img = paintDome(px, o.date, o.place); }
    g.globalAlpha = dark; g.drawImage(o.img, cx - R, cy - R, 2 * R, 2 * R);
    for (let i = 0; i < (globalThis.PIX ? 110 : 420); i++) { const r = R * Math.sqrt(rnd(i + 61)), a = rnd(i * 3 + 62) * 360, k = rnd(i + 63); dot(g, cx + r * cos(a), cy + r * sin(a), .25 + .7 * k * k * k, '#dfe6ff', (.2 + .6 * k * k) * dark); }
    const at = {}; STARS.forEach(s => { const h = skyPlace(s, o), q = p(h.alt, h.az); if (q) { at[s.id] = q; bright(g, q[0], q[1], s, dark); } });
    g.globalAlpha = dark; for (const ls of Object.values(CONS)) for (const l of ls) line(g, l.map(i => at[i]), 'rgba(160,185,255,.20)', .6); g.globalAlpha = 1; }
  for (const [n, col] of PLANETS.slice(0, 5)) { const h = horizon(planet(n, o.date), o.date, o.place), q = p(h.alt, h.az), seen = n === 'venus' ? smooth(8, -2, sa) : smooth(-3, -9, sa); if (q && seen > 0) { halo(g, q[0], q[1], 10, col, .4 * seen); dot(g, q[0], q[1], n === 'venus' || n === 'jupiter' ? 2.8 : 2.2, col, seen); if (o.words) { const in_ = Math.min(1, (R - 46) / Math.hypot(q[0] - cx, q[1] - cy)); mark(g, o, n[0].toUpperCase() + n.slice(1), cx + (q[0] - cx) * in_, cy + (q[1] - cy) * in_ - 8, 9, col); } } }
  const sh = horizon(planet('sun', o.date), o.date, o.place), sq = p(sh.alt, sh.az); if (sq) { sunGlow(g, sq[0], sq[1], smooth(20, 0, sa), o.oled, 11, 70, .75); disc_(g, sq[0], sq[1], 11, '#ffffff'); }
  const m = moon(o.date), mh = horizon(m, o.date, o.place), mq = p(mh.alt, mh.az); if (mq) { const size = Math.round(28 * o.k), key = [size, m.lit.toFixed(2), Math.round(mh.parallactic / 3)].join(); if (o.mkey !== key) { o.mkey = key; o.moonImg = paintMoon(size, m.lit, m.limb - mh.parallactic, poleAngle(270, 66.56, m) - mh.parallactic, o.oled); }
    g.globalCompositeOperation = sa > -4 ? 'screen' : 'source-over'; g.drawImage(o.moonImg, mq[0] - 14, mq[1] - 14, 28, 28); g.globalCompositeOperation = 'source-over'; }
  g.restore(); if (globalThis.PIX && sa > -6) pixRing(g, cx, cy, R); else treeRing(g, cx, cy, R, o.oled);
  if (o.words) for (const [n, az] of [['N', 0], ['E', 90], ['S', 180], ['W', 270]]) mark(g, o, n, cx - (R + 6) * sin(az) * (n === 'E' || n === 'W' ? .99 : 1), cy - (R + 14) * cos(az) + 3, 10, 'rgba(220,226,245,.7)');
  note(g, o, H, 'the whole sky over you · hold it up, N to the north'); }]);

ART.push(['Sun today', (g, o, t, H) => { const now = horizon(planet('sun', o.date), o.date, o.place), a = now.alt, [top, mid, low] = SKYC(a), c = o.place.lat >= 0 ? 180 : 0, gy = H * .90;
  const off = o.place.lon / 15 * 36e5, day0 = new Date(Math.floor((+o.date + off) / 864e5) * 864e5 - off); /* the day of the place, midnight to midnight by its Sun */ const path = []; for (let m = 0; m <= 1440; m += 10) { const d = new Date(+day0 + m * 6e4), h = horizon(planet('sun', d), d, o.place); path.push({ d, m, alt: h.alt, az: h.az, off: ((h.az - c + 540) % 360) - 180 }); }
  if (globalThis.PIX) o.marks = []; // the almanac's sunrise: the Sun's top edge at the horizon, its light bent by the air (centre at -0.833 degrees), found to the second
  const EDGE = -.833, over = d => horizon(planet('sun', d), d, o.place).alt - EDGE, cross = (p, q) => { let a = +p.d, b = +q.d; const rising = p.alt < q.alt; for (let i = 0; i < 12; i++) { const m = (a + b) / 2; if ((over(new Date(m)) > 0) === rising) b = m; else a = m; } return new Date(Math.round(b / 6e4) * 6e4); };
  let rise = null, set = null, lit = 0; for (let i = 1; i < path.length; i++) { const p = path[i - 1], q = path[i], pu = p.alt > EDGE, qu = q.alt > EDGE; let from = +p.d, to = +q.d;
    if (!pu && qu) { rise = cross(p, q); from = +rise; } if (pu && !qu) { set = cross(p, q); to = +set; } if (pu || qu) lit += to - from; }
  const up = path.filter(q => q.alt > EDGE), span = Math.min(180, Math.max(90, ...up.map(q => Math.abs(q.off) + 6))), high = Math.max(20, ...path.map(q => q.alt));
  const at = q => [180 + q.off / span * 164, gy - 8 - q.alt / Math.max(62, high) * H * .50];
  if (o.oled) { g.fillStyle = '#000'; g.fillRect(-EX, 0, 360 + 2 * EX, H); const s = g.createLinearGradient(0, H * .6, 0, gy); s.addColorStop(0, '#000'); s.addColorStop(1, css(low.map(v => v * .38))); g.fillStyle = s; g.fillRect(-EX, H * .6, 360 + 2 * EX, gy - H * .6); }
  else { const s = g.createLinearGradient(0, 0, 0, gy); s.addColorStop(0, css(top)); s.addColorStop(.62, css(mid)); s.addColorStop(1, css(low)); g.fillStyle = s; g.fillRect(-EX, 0, 360 + 2 * EX, H); }
  if (a < -6) stars(g, o.oled ? 110 : 220, gy * .9, o.oled, t, 310);
  for (let i = 1; i < path.length; i++) { const p = path[i - 1], q = path[i]; if (p.alt <= 0 || q.alt <= 0 || Math.abs(p.off - q.off) > 90) continue; const gone = q.d <= o.date, night = a < EDGE; g.globalAlpha = night ? .14 : gone ? .85 : .32; if (globalThis.PIX) pixLine(g, at(p), at(q), '#ffe4ac'); else line(g, [at(p), at(q)], '#ffe2a6', night ? .7 : gone ? 2 : 1.2); }
  g.globalAlpha = a < EDGE ? .45 : 1; for (const q of path) if (q.m % 60 === 0 && q.alt > 1) disc_(g, ...at(q), q.m % 180 === 0 ? 3 : 1.8, q.d <= o.date || a < EDGE ? '#fff0c8' : css(mix(mid, [255, 240, 200], .55)));
  g.globalAlpha = 1;
  if (a < EDGE) { const x = 180 + Math.max(-1, Math.min(1, (((now.az - c + 540) % 360) - 180) / span)) * 164, y = gy - 34, near = smooth(-30, -2, a), k = (o.oled ? .55 : 1) * (.45 + .55 * near);
    if (globalThis.PIX) { g.globalAlpha = k * .5; pixDisc(g, x, y, 92, '#46305c'); pixDisc(g, x, y, 62, '#6c4a78'); pixDisc(g, x, y, 34, near > .5 ? '#c8807a' : '#9a6680'); g.globalAlpha = 1; }
    else { const w = g.createRadialGradient(x, y, 0, x, y, 190); w.addColorStop(0, `rgba(255,168,110,${.75 * k})`); w.addColorStop(.35, `rgba(190,100,130,${.32 * k})`); w.addColorStop(1, 'rgba(120,80,150,0)'); g.fillStyle = w; g.fillRect(-EX, y - 190, 360 + 2 * EX, 190 + H - y); } }
  if (a > -3) { const q = at({ off: ((now.az - c + 540) % 360) - 180, alt: Math.max(a, 0) }), lw = smooth(20, 0, a); sunGlow(g, q[0], q[1], lw, o.oled, 15, 90 + 50 * lw, .8); disc_(g, q[0], q[1], 15, lw > .6 ? '#ffd090' : '#ffffff'); }
  land(g, H, gy, low, smooth(-12, 10, a), o.oled, a > -3 ? 180 + (((now.az - c + 540) % 360) - 180) / span * 164 : null);
  const mins = Math.round(lit / 6e4); note(g, o, H, !up.length ? 'the Sun does not rise today' : up.length === path.length ? 'the Sun does not set today' : `${Math.floor(mins / 60)} h ${String(mins % 60).padStart(2, '0')} of sun${rise ? ' · rises ' + clockOf(rise) : ''}${set ? ' · sets ' + clockOf(set) : ''}`); }]);

/** A planet as a lit ball, the light from the direction [sx, sy] on screen. */
function ball_(g, x, y, r, cols, sx, sy, oled) { if (globalThis.PIX) { pixDisc(g, x, y, r, cols[2]); pixDisc(g, x + sx * r * .2, y + sy * r * .2, r * .8, cols[1]); pixDisc(g, x + sx * r * .55, y + sy * r * .55, r * .3, cols[0]); return; }
  const s = g.createRadialGradient(x + sx * r * .55, y + sy * r * .55, r * .05, x, y, r * 1.08); s.addColorStop(0, cols[0]); s.addColorStop(.5, cols[1]); s.addColorStop(1, oled ? '#000' : cols[2]); g.fillStyle = s; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
const BALLS = [['mercury', 3.4, ['#e8ded0', '#a89c8e', '#3c3630']], ['venus', 5.4, ['#fff6da', '#e6c890', '#5a4628']], ['earth', 5.8, ['#cfe8ff', '#4f8fd8', '#122850']], ['mars', 4.4, ['#ffc09a', '#d0663c', '#48200f']], ['jupiter', 11.5, ['#ffe4ac', '#c6aa78', '#5c3028']], ['saturn', 9.5, ['#fff4d6', '#e6d3a4', '#8a4a38']], ['uranus', 7, ['#e0fbff', '#8fd0d8', '#1c4c58']], ['neptune', 7, ['#c0d4ff', '#5c7ee8', '#14205c']]];
ART.push(['Planets from above', (g, o, t, H) => { g.fillStyle = '#000'; g.fillRect(-EX, 0, 360 + 2 * EX, H); const cx = 180, cy = H * .47, T = cent(o.date);
  if (!o.oled) { const s = g.createRadialGradient(cx, cy, 10, cx, cy, H * .55); s.addColorStop(0, '#1a1630'); s.addColorStop(.4, '#0b0c1e'); s.addColorStop(1, '#04050c'); g.fillStyle = s; g.fillRect(-EX, 0, 360 + 2 * EX, H); }
  stars(g, o.oled ? 90 : 180, H, o.oled, t, 400);
  const where = (name, i, date) => { const v = helio(name, cent(date)), l = atan2(v[1], v[0]) + 1.396971 * cent(date), r = 26 + i * 18.4; return [cx + r * cos(l), cy - r * sin(l), l, r]; };
  BALLS.forEach(([name], i) => { const r = 26 + i * 18.4; g.strokeStyle = 'rgba(150,170,230,.14)'; g.lineWidth = globalThis.PIX ? 2 : .8; g.beginPath(); g.arc(cx, cy, r, 0, 7); g.stroke(); });
  if (globalThis.PIX) { o.marks = []; pixDisc(g, cx, cy, 16, '#8a4a38'); pixDisc(g, cx, cy, 14, '#eea066'); } else halo(g, cx, cy, 34, '#ffc860', .9); disc_(g, cx, cy, 11, '#ffd878'); disc_(g, cx, cy, 7, '#fff4d0');
  BALLS.forEach(([name, size, cols], i) => { const days = [22, 45, 60, 100, 420, 800, 1500, 2400][i];   // each tail: the way it has come, long enough to see
    let last = null; for (let k = 14; k >= 0; k--) { const q = where(name, i, new Date(o.date - k / 14 * days * 864e5)); if (last) { g.globalAlpha = .55 * (1 - k / 14); if (globalThis.PIX) pixLine(g, last, q, cols[1]); else line(g, [last, q], cols[1], 1.6); } last = q; } g.globalAlpha = 1;
    const [x, y] = where(name, i, o.date), d = Math.hypot(cx - x, cy - y), sx = (cx - x) / d, sy = (cy - y) / d;
    if (name === 'saturn') { g.strokeStyle = '#c8ac74'; g.lineWidth = globalThis.PIX ? 2 : 2.4; g.beginPath(); g.ellipse(x, y, size * 1.85, size * .62, -.35, Math.PI, 2 * Math.PI); g.stroke(); }
    ball_(g, x, y, size, cols, sx, sy, o.oled);
    if (name === 'jupiter') for (const dy of [-.36, .28]) { const w = size * Math.sqrt(1 - dy * dy) * .9; if (globalThis.PIX) { g.fillStyle = '#8a4a38'; g.fillRect(x - w, Math.round((y + dy * size) / 2) * 2, 2 * w, 2); } else line(g, [[x - w, y + dy * size], [x + w, y + dy * size]], 'rgba(130,70,45,.55)', 1.8); }
    if (name === 'saturn') { g.strokeStyle = '#e8d29a'; g.beginPath(); g.ellipse(x, y, size * 1.85, size * .62, -.35, 0, Math.PI); g.stroke(); }
    if (name === 'earth') { g.strokeStyle = 'rgba(190,220,255,.6)'; g.lineWidth = globalThis.PIX ? 2 : 1; g.beginPath(); g.arc(x, y, size + 4, 0, 7); g.stroke(); const m = moon(o.date), ml = m.lon; disc_(g, x + 12 * cos(ml), y - 12 * sin(ml), 2.2, '#d8d6cc'); }
    if (o.words) mark(g, o, name === 'earth' ? 'you' : name[0].toUpperCase() + name.slice(1), x, y + size + 11, 9, 'rgba(222,228,246,.75)'); });
  note(g, o, H, 'the planets today, seen from above · not to scale'); }]);

const FULLNAME = { Scorpius: 'Scorpius, the scorpion', Leo: 'Leo, the lion', Cygnus: 'Cygnus, the swan', Lyra: 'Lyra, the lyre', Aquila: 'Aquila, the eagle', Gemini: 'Gemini, the twins', 'Ursa Major': 'Ursa Major, the great bear', 'Ursa Minor': 'Ursa Minor, the little bear' };
ART.push(['Highest constellation', (g, shown, t, H) => { const later = horizon(planet('sun', shown.date), shown.date, shown.place).alt > -6, o = Object.create(shown); if (later) o.date = comingNight(shown.date, shown.place);
  let best = null; for (const [name, ls] of Object.entries(CONS)) { const ids = [...new Set(ls.flat())].filter(i => BY[i]), hs = ids.map(i => skyPlace(BY[i], o)); if (ids.length < 5 || hs.some(h => h.alt < 3)) continue; const alt = hs.reduce((a, h) => a + h.alt, 0) / hs.length; if (!best || alt > best.alt) best = { name, ls, ids, hs, alt }; }
  const gy = H * .90; g.fillStyle = '#000'; g.fillRect(-EX, 0, 360 + 2 * EX, H);
  if (globalThis.PIX) shown.marks = o.marks = [];
  if (!o.oled) { const s = g.createLinearGradient(0, 0, 0, gy); s.addColorStop(0, '#04050f'); s.addColorStop(.5, '#0c1030'); s.addColorStop(1, '#1d2450'); g.fillStyle = s; g.fillRect(-EX, 0, 360 + 2 * EX, H);
    if (!globalThis.PIX) for (const [x, y, r, col, al] of [[110, .36, 170, '#3a2c70', .34], [260, .52, 160, '#1c4a78', .30], [180, .45, 120, '#5a3c78', .20]]) halo(g, x, H * y, r, col, al); }
  stars(g, o.oled ? 170 : 380, gy, o.oled, t, 500);
  if (best) { const vec = h => [cos(h.alt) * sin(h.az), cos(h.alt) * cos(h.az), sin(h.alt)], vs = best.hs.map(vec); let f = vs.reduce((a, v) => [a[0] + v[0], a[1] + v[1], a[2] + v[2]]); const n = Math.hypot(...f); f = f.map(v => v / n);
    const a0 = atan2(f[0], f[1]), z0 = asin(f[2]), right = [cos(a0), -sin(a0), 0], upw = [-sin(a0) * sin(z0), -cos(a0) * sin(z0), cos(z0)], flat = v => { const k = dot3(v, f); return [dot3(v, right) / k, dot3(v, upw) / k]; };
    const xy = vs.map(flat), mx = (Math.max(...xy.map(p => p[0])) + Math.min(...xy.map(p => p[0]))) / 2, my = (Math.max(...xy.map(p => p[1])) + Math.min(...xy.map(p => p[1]))) / 2, wide = Math.max(...xy.map(p => Math.abs(p[0] - mx))), tall = Math.max(...xy.map(p => Math.abs(p[1] - my))), k = Math.min(120 / wide, 165 / tall), cy = H * .50;   // two thirds of the width, unless it is too tall for that
    const put = p => [180 + (p[0] - mx) * k, cy - (p[1] - my) * k], at = Object.fromEntries(best.ids.map((i, j) => [i, put(xy[j])]));
    for (const s of STARS) { if (at[s.id]) continue; const v = vec(skyPlace(s, o)); if (dot3(v, f) < .5) continue; const q = put(flat(v)); if (q[1] < gy - 20) bright(g, q[0], q[1], { ...s, mag: s.mag + 1.2 }, .8); }
    for (const [name, ls] of Object.entries(CONS)) if (name !== best.name) for (const l of ls) { const q = l.map(i => { if (!BY[i]) return null; const v = vec(skyPlace(BY[i], o)); if (dot3(v, f) < .6) return null; const p = put(flat(v)); return p[1] < gy - 20 ? p : null; }); line(g, q, 'rgba(160,180,240,.16)', .7); }
    for (const l of best.ls) { const q = l.map(i => at[i]); if (!globalThis.PIX) line(g, q, 'rgba(120,150,255,.16)', 6); line(g, q, 'rgba(180,200,255,.55)', 1.1); }
    for (const id of best.ids) { const s = BY[id], q = at[id], r = Math.max(2.2, 6 - 1.2 * s.mag), col = (globalThis.PIX && PIXTINT[s.c]) || TINT[s.c]; halo(g, q[0], q[1], r * 6, TINT[s.c], .5); disc_(g, q[0], q[1], r, col); if (!globalThis.PIX && s.mag < 2) { g.globalAlpha = .5; line(g, [[q[0] - r * 5, q[1]], [q[0] + r * 5, q[1]]], col, .7); line(g, [[q[0], q[1] - r * 5], [q[0], q[1] + r * 5]], col, .7); g.globalAlpha = 1; }
      const out = q[0] < 150 || q[0] > 290 ? (q[0] < 150 ? 1 : -1) : (q[0] < 180 ? -1 : 1);
      if (o.words && NAMED[id]) mark(g, o, NAMED[id], q[0] + out * (r + 9), q[1] + 3, 10, 'rgba(228,234,250,.85)', out > 0 ? 'left' : 'right'); } }
  land(g, H, gy, [40, 48, 92], 0, o.oled, null); shown.key = o.key; shown.img = o.img;
  note(g, shown, H, best ? `${later ? 'tonight at ' + clockOf(o.date) + ' · ' : ''}${FULLNAME[best.name] || best.name} · ${Math.round(best.alt)}° up` : 'no whole figure is up just now'); }]);

