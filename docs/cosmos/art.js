// ---- painted versions: Moon, Saturn, your sky. Positions come from sky.js; the surfaces are drawn by us.
// The subject stays between the clock and two rows of widgets (27% to 62% of the height). Words are off unless asked for.
const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k), clamp = v => v < 0 ? 0 : v > 1 ? 1 : v, smooth = (a, b, v) => { const k = clamp((v - a) / (b - a)); return k * k * (3 - 2 * k); };
const hash = (x, y, z) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
function noise(x, y, z) { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = v => v * v * (3 - 2 * v), u = f(x - i), v = f(y - j), w = f(z - k); let s = 0;
  for (let n = 0; n < 8; n++) { const a = n & 1, b = n >> 1 & 1, c = n >> 2 & 1; s += hash(i + a, j + b, k + c) * (a ? u : 1 - u) * (b ? v : 1 - v) * (c ? w : 1 - w); } return s; }
const fbm = (x, y, z, n = 5) => { let s = 0, a = .5, f = 1; for (let i = 0; i < n; i++) { s += a * noise(x * f, y * f, z * f); a *= .5; f *= 2.03; } return s / (1 - Math.pow(.5, n)); };
const unit = (lat, lon) => [cos(lat) * sin(lon), sin(lat), cos(lat) * cos(lon)];   // x east, y north, z towards us
const dot3 = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// The Moon's seas: latitude, longitude (east), half width and half height in degrees, how dark
const SEAS = [[33, -16, 19, 16, 1], [28, 17, 12, 11, 1], [8, 31, 15, 12, 1.05], [-8, 51, 12, 14, .9], [17, 59, 8, 9, 1], [-15, 35, 6, 7, .8], [-21, -17, 14, 11, .85], [-24, -39, 8, 7, 1], [18, -57, 26, 30, .8], [-2, -45, 17, 14, .75], [7, -23, 12, 11, .7], [56, -5, 6, 40, .7], [13, 4, 9, 7, .75], [44, -31, 7, 8, .6], [-10, -23, 7, 9, .7], [-47, 93, 6, 10, .6], [38, 30, 6, 7, .6]];
// Craters: latitude, longitude, radius in degrees, how bright its floor and rim, length of its rays
const CRATERS = [[-43.3, -11.4, 1.4, .34, 75], [9.6, -20.1, 1.55, .25, 24], [8.1, -38, .55, .25, 16], [23.7, -47.4, .7, .5, 10], [51.6, -9.4, 1.7, -.20, 0], [-5.2, -68.6, 2.9, -.24, 0], [-58.4, -14.4, 3.8, .04, 0], [-9.3, -1.9, 2.5, .03, 0], [-13.4, -2.8, 1.9, .03, 0], [-18.2, -1.9, 1.7, .03, 0], [31.8, 29.9, 1.6, .05, 0], [-8.9, 61, 2.2, .16, 12], [-25.3, 60.4, 2.9, .06, 0], [-11.4, 26.4, 1.7, .1, 0], [50.2, 17.4, 1.45, .05, 0], [44.3, 16.3, 1.15, .06, 0], [-29.9, -13.5, 3.5, .02, 0], [-49.5, -21.7, 3.2, .02, 0], [16.1, 46.8, .5, .3, 14], [-21, 55, 1, .1, 0], [-33, -40, 1.2, .02, 0], [73, -20, 2, .03, 0], [-70, 25, 2.5, .02, 0]];
let pits = null;
function moonPoint(q) {                                       // q: a unit place on the Moon -> [colour, how high]
  const lat = asin(q[1]), lon = atan2(q[0], q[2]), n = fbm(q[0] * 5, q[1] * 5, q[2] * 5), fine = fbm(q[0] * 24, q[1] * 24, q[2] * 24, 4);
  let sea = 0; for (const [a, b, h, w, d] of SEAS) { const dy = (lat - a) / h, dx = (((lon - b + 540) % 360) - 180) * cos(lat) / w, r = Math.hypot(dx, dy) + (n - .5) * 1.5; sea = Math.max(sea, smooth(1.12, .78, r) * d); }
  let light = .74 + (fine - .5) * .26 + (n - .5) * .16, high = (fine - .5) * .010 + (n - .5) * .012; light = light * (1 - sea) + (.41 + (n - .5) * .13 + (fine - .5) * .08) * sea; high *= 1 - sea * .7;
  for (const [a, b, r, bright, rays, c] of pits.big) { const cosd_ = dot3(q, c); if (cosd_ < pits.cos(Math.max(r * 2.2, rays))) continue; const d = Math.acos(Math.min(1, cosd_)) / RAD, k = d / r;
    if (k < 2.2) { const rim = Math.exp(-((k - 1) * (k - 1)) / .030), floor = smooth(1, .8, k); high += r * .0042 * (rim * .9 - floor * .55); light += floor * bright * .55 + rim * .09 + smooth(2.2, 1, k) * smooth(.85, 1, k) * Math.max(0, bright) * .35; }
    if (rays && d < rays && k > 1.2) { const e = [b * 0, 0]; const bear = atan2(sin(lon - b) * cos(lat), cos(a) * sin(lat) - sin(a) * cos(lat) * cos(lon - b)); const streak = Math.pow(noise(bear * .62, a, d * .012), 7) * (.45 + noise(bear * 1.7, b, d * .22)); light += streak * 1.25 * (1 - d / rays) * (rays > 40 ? 1 : .6) * (1 - sea * .45); } }
  // many small craters: one to a cell, at three sizes
  for (const [f, depth] of [[11, .0042], [23, .0022], [47, .0011]]) { const x = q[0] * f, y = q[1] * f, z = q[2] * f, i = Math.floor(x), j = Math.floor(y), k = Math.floor(z); if (hash(i, j, k) > .42) continue;
    const r = .16 + .26 * hash(j, k, i), d = Math.hypot(x - i - .3 - .4 * hash(k, i, j), y - j - .3 - .4 * hash(i + 7, j, k), z - k - .3 - .4 * hash(i, j + 7, k)) / r; if (d > 1.5) continue;
    const rim = Math.exp(-((d - 1) * (d - 1)) / .07); high += depth * (rim - smooth(1, .5, d) * .8) * (1 - sea * .65); light += rim * .045 * (1 - sea * .6); }
  return [[light * 1.02, light, light * .955], high]; }

/** The Moon as a lit ball: z is the zenith angle of the lit side, axis the tilt of the Moon's north, both from up towards the east. */
function paintMoon(size, lit, z, axis, oled) {
  if (!pits) pits = { big: CRATERS.map(c => [...c, unit(c[0], c[1])]), cos: cos };
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'), img = g.createImageData(size, size), d = img.data;
  const i = Math.acos(Math.max(-1, Math.min(1, 2 * lit - 1))) / RAD, sun = [-sin(z) * sin(i), cos(z) * sin(i), cos(i)];   // screen: x right, y up, z to us; east is left
  const ca = cos(axis), sa = sin(axis), R = size / 2 - 1.5, H = new Float32Array(size * size), C = new Array(size * size);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const u = (x + .5 - size / 2) / R, v = (size / 2 - y - .5) / R, r2 = u * u + v * v; if (r2 > 1.02) continue; const w = Math.sqrt(Math.max(0, 1 - r2));
    const [col, high] = moonPoint([u * ca + v * sa, -u * sa + v * ca, w]); C[y * size + x] = [col, u, v, w, r2]; H[y * size + x] = high; }
  const step = 2 / R;
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const n = y * size + x, p = C[n]; if (!p) continue; const [col, u, v, w, r2] = p;
    const dx = ((C[n + 1] ? H[n + 1] : H[n]) - (C[n - 1] ? H[n - 1] : H[n])) / step, dy = ((C[n - size] ? H[n - size] : H[n]) - (C[n + size] ? H[n + size] : H[n])) / step;
    let N = [u - dx * 1.1, v - dy * 1.1, w]; const l = Math.hypot(...N); N = N.map(k => k / l);
    const m = dot3(N, sun), m0 = u * sun[0] + v * sun[1] + w * sun[2], day = Math.max(0, m) / (Math.max(0, m) + w + .15) * 1.9 * smooth(-.04, .10, m0);
    const shine = (oled ? .075 : .120) + .17 * (1 - lit) * (1 - lit) * (.5 + .5 * w);   // earthshine: brightest when the Moon is thin
    for (let k = 0; k < 3; k++) d[n * 4 + k] = 255 * Math.pow(clamp(col[k] * day * .93 + col[k] * col[k] * shine * [.72, .84, 1.15][k]), .95);
    d[n * 4 + 3] = 255 * clamp((1 - Math.sqrt(r2)) * R + .5); }
  if (globalThis.PIX) hardRim(d); g.putImageData(img, 0, 0); return c; }

/** Saturn: rings at their true radii (in planet radii), tipped by B; the Sun's height over the rings Bs throws both shadows. */
function paintSaturn(w, h, B, Bs, ph, oled) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), img = g.createImageData(w, h), d = img.data;
  const R = w / 4.9, flat = .902, roll = -.20, sb = sin(B), cb = cos(B);
  const eye = [0, sb, cb];                                        // planet frame: y the north pole, x to the right
  const Ls = (() => { const v = [sin(ph), sin(Bs), 0]; v[2] = Math.sqrt(Math.max(0, 1 - v[0] * v[0] - v[1] * v[1])); return v; })();
  const up = [0, cb, -sb], right = [1, 0, 0];
  const RING = [[1.236, 1.524, [128, 112, 96], .30], [1.524, 1.66, [198, 172, 134], .80], [1.66, 1.95, [232, 209, 166], .95], [1.95, 2.025, [60, 52, 46], .10], [2.025, 2.214, [206, 186, 152], .72], [2.214, 2.228, [50, 44, 40], .12], [2.228, 2.27, [192, 174, 144], .60]];
  const ring = r => { for (const [a, b, col, al] of RING) if (r >= a && r < b) { const grain = .82 + .36 * noise(r * 95, 3, 1) + .16 * noise(r * 310, 7, 2) - .08; return [col.map(v => v * grain), clamp(al * (.8 + .4 * noise(r * 60, 1, 5)))]; } return null; };
  const BANDS = [[-90, [110, 118, 130]], [-72, [150, 140, 124]], [-55, [182, 156, 118]], [-40, [214, 188, 142]], [-28, [188, 152, 108]], [-18, [232, 208, 160]], [-7, [246, 228, 186]], [4, [252, 236, 196]], [14, [206, 168, 118]], [22, [236, 212, 164]], [36, [200, 170, 126]], [50, [222, 198, 154]], [66, [160, 146, 122]], [90, [104, 118, 138]]];
  const band = lat => { let i = 1; while (i < BANDS.length - 1 && BANDS[i][0] < lat) i++; const [a, ca] = BANDS[i - 1], [b, cb_] = BANDS[i]; return mix(ca, cb_, smooth(.2, .8, (lat - a) / (b - a))); };
  const hitPlane = (o, dir) => { if (Math.abs(dir[1]) < 1e-5) return null; const t = -o[1] / dir[1]; if (t < 0) return null; return { t, r: Math.hypot(o[0] + dir[0] * t, o[2] + dir[2] * t) }; };
  const ball = (o, dir) => { const oo = [o[0], o[1] / flat, o[2]], dd = [dir[0], dir[1] / flat, dir[2]], a = dot3(dd, dd), b = dot3(oo, dd), q = b * b - a * (dot3(oo, oo) - 1); return q < 0 ? null : (-b - Math.sqrt(q)) / a; };
  const toSun = Ls;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let out = [0, 0, 0], alpha = 0;
    for (const [ox, oy] of [[.25, .25], [.75, .75], [.25, .75], [.75, .25]]) {
      const px = (x + ox - w / 2) / R, py = (h / 2 - y - oy) / R, sx = px * cos(roll) + py * sin(roll), sy = -px * sin(roll) + py * cos(roll);
      const o = [0, 1, 2].map(k => right[k] * sx + up[k] * sy + eye[k] * 10), dir = eye.map(v => -v);
      let col = [0, 0, 0], a = 0; const tb = ball(o, dir), pl = hitPlane(o, dir), rg = pl && ring(pl.r);
      let planet_ = null;
      if (tb !== null && tb > 0) { const p = o.map((v, k) => v + dir[k] * tb), N = [p[0], p[1] / (flat * flat), p[2]], l = Math.hypot(...N), n = N.map(v => v / l);
        const lat = asin(n[1]), wob = (fbm(p[0] * 3, lat * .25, p[2] * 3, 4) - .5) * 6; let base = band(lat + wob).map(v => v * (.93 + .14 * noise(lat * .9, p[0] * 2, 1)));
        const m = Math.max(0, dot3(n, toSun)), view = Math.max(0, dot3(n, eye)); let k = Math.pow(m, .72) * (.45 + .55 * Math.pow(view, .35)) * 1.06 + .015;
        const sh = hitPlane(p, toSun), sr = sh && ring(sh.r); if (sr) k *= 1 - sr[1] * .78;                        // the rings' shadow on the planet
        planet_ = base.map(v => v * k); }
      if (rg) { const p = o.map((v, k) => v + dir[k] * pl.t); let k = (Math.sign(Bs) === Math.sign(B) ? 1 : .35); const s = ball(p, toSun); if (s !== null && s > 0) k *= .10;   // the planet's shadow on the rings
        const rc = rg[0].map(v => v * k), ra = rg[1]; const front = !planet_ || pl.t < tb;
        if (front) { col = planet_ ? mix(planet_, rc, ra) : rc; a = planet_ ? 1 : ra; } else { col = planet_; a = 1; } }
      else if (planet_) { col = planet_; a = 1; }
      for (let k = 0; k < 3; k++) out[k] += col[k] * a; alpha += a; }
    const n = (y * w + x) * 4; if (alpha > 0) { for (let k = 0; k < 3; k++) d[n + k] = out[k] / alpha; d[n + 3] = alpha / 4 * 255; } }
  if (globalThis.PIX) hardRim(d); g.putImageData(img, 0, 0); return c; }

const perUnit = () => Math.min(.5, 180 / (180 + EX));   // degrees of bearing to one unit across
const stars = (g, n, H, oled, t, seed = 0) => { for (let i = 0; i < n * (1 + EX / 180); i++) { const k = rnd(i + seed), a = (oled ? .75 : .65) * (.15 + .85 * k * k * k); dot(g, rnd(i * 3 + seed) * (360 + 2 * EX) - EX, rnd(i * 7 + seed + 1) * H, .25 + 1.0 * k * k * k, k > .97 ? '#ffe4c4' : '#dfe6ff', a); } };
/** The tilt of a pole (right ascension, declination) as seen at a body, from celestial north towards the east. */
const poleAngle = (ra0, dec0, b) => atan2(cos(dec0) * sin(ra0 - b.ra), sin(dec0) * cos(b.dec) - cos(dec0) * sin(b.dec) * cos(ra0 - b.ra));
/** Five ridges going away into the air, haze between them, and firs in front. [air] is the colour at the horizon. */
function land(g, H, gy, air, day, oled, sunX) {
  const rgb = v => `rgb(${v.map(Math.round)})`;
  [[gy - 46, 30, .80, 3], [gy - 30, 26, .58, 11], [gy - 14, 24, .40, 23], [gy + 4, 20, .22, 37], [gy + 26, 14, .07, 51]].forEach(([base, tall, keep, seed], n) => {
    const col = oled ? mix([0, 0, 0], air, keep * .14) : mix([4, 6, 13], air, keep * (.40 + .55 * day)), top = x => base - tall * fbm(x / (88 - n * 9), seed, .5, 5) * 1.7 + tall * .6;
    const sh = g.createLinearGradient(0, base - tall, 0, base + 40); sh.addColorStop(0, rgb(col)); sh.addColorStop(1, rgb(mix(col, [0, 0, 0], .25)));
    const ridge = () => { g.beginPath(); g.moveTo(-EX, H); for (let x = -EX; x <= 360 + EX; x += 2) g.lineTo(x, top(x)); g.lineTo(360 + EX, H); }; g.fillStyle = sh; ridge(); g.fill();
    if (n >= 3) { g.fillStyle = rgb(mix(col, [0, 0, 0], .2)); for (let i = 0; i < 90 * (1 + EX / 180); i++) { const x = rnd(i + seed) * (372 + 2 * EX) - 6 - EX; if (noise(x / 40, seed, 1) < .48) continue; const y = top(x) + 3, t = (n === 4 ? 9 : 5) + rnd(i * 5 + seed) * (n === 4 ? 13 : 6); g.beginPath(); g.moveTo(x, y - t); for (const [dx, dy] of [[.16, .62], [.10, .62], [.26, .28], [.17, .28], [.34, 0], [-.34, 0], [-.17, .28], [-.26, .28], [-.10, .62], [-.16, .62]]) g.lineTo(x + dx * t, y - dy * t); g.fill(); } }
    g.save(); ridge(); g.clip();
    if (!oled && n < 4) { const m = g.createLinearGradient(0, base - 6, 0, base + 24); m.addColorStop(0, `rgba(${air.map(Math.round)},0)`); m.addColorStop(1, `rgba(${air.map(Math.round)},${.05 + .22 * day})`); g.fillStyle = m; g.fillRect(-EX, base - 6, 360 + 2 * EX, H - base + 6); }
    if (!oled && sunX !== null && n < 3) { const gl = g.createRadialGradient(sunX, base - 10, 0, sunX, base - 10, 130); gl.addColorStop(0, `rgba(255,214,160,${.20 - n * .05})`); gl.addColorStop(1, 'rgba(255,214,160,0)'); g.fillStyle = gl; g.fillRect(-EX, 0, 360 + 2 * EX, H); }
    g.restore(); });
}

/** Jupiter's cloud bands by latitude. No Great Red Spot: where it has drifted to is not something we can work out. */
function paintJupiter(r, k) {
  const size = Math.round(2 * r * k) + 2, c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'), img = g.createImageData(size, size), d = img.data, R = r * k, flat = .935;
  const B = [[-90, [112, 100, 96]], [-55, [150, 132, 118]], [-40, [206, 188, 166]], [-32, [168, 138, 116]], [-24, [226, 212, 190]], [-18, [170, 118, 86]], [-9, [184, 132, 96]], [-6, [240, 228, 208]], [0, [222, 202, 176]], [6, [242, 232, 214]], [10, [176, 124, 90]], [18, [190, 146, 112]], [23, [232, 220, 200]], [31, [178, 150, 128]], [40, [210, 194, 174]], [55, [146, 130, 118]], [90, [108, 98, 96]]];
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const u = (x + .5 - size / 2) / R, v = (size / 2 - y - .5) / (R * flat), q = u * u + v * v; if (q > 1.03) continue; const w = Math.sqrt(Math.max(0, 1 - q));
    const lat = asin(clamp(Math.abs(v)) * Math.sign(v)), swirl = (fbm(u * 3 + fbm(u * 6, v * 14, w * 6, 4) * 1.6, v * 16, w * 3, 5) - .5), at = lat + swirl * 9; let i = 1; while (i < B.length - 1 && B[i][0] < at) i++;
    const col = mix(B[i - 1][1], B[i][1], smooth(.25, .75, (at - B[i - 1][0]) / (B[i][0] - B[i - 1][0]))), shade = Math.pow(w, .42) * (1.05 + .12 * (fbm(u * 14, v * 40, w * 14, 3) - .5)), n = (y * size + x) * 4;
    for (let m = 0; m < 3; m++) d[n + m] = col[m] * shade; d[n + 3] = 255 * clamp((1 - Math.sqrt(q)) * R + .5); }
  if (globalThis.PIX) hardRim(d); g.putImageData(img, 0, 0); return c; }

/** The Milky Way behind the panorama: each dot of the picture is turned into a place among the stars, then into a place in the galaxy. */
function paintMilky(w, h, H, gy, c, date, place, strength) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g = cv.getContext('2d'), img = g.createImageData(w, h), d = img.data, lst = sidereal(date, place.lon), f = place.lat;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const px = (x + .5) / w * (360 + 2 * EX) - EX, py = (y + .5) / h * H, alt = (gy - py) / (H * .62) * 90, az = c + (px - 180) * perUnit();
    const dec = asin(sin(f) * sin(alt) + cos(f) * cos(alt) * cos(az)), ha = atan2(-sin(az) * cos(alt), sin(alt) * cos(f) - cos(alt) * sin(f) * cos(az)), ra = lst - ha;
    const b = asin(sin(dec) * sin(27.128) + cos(dec) * cos(27.128) * cos(ra - 192.859)), l = norm(122.932 - atan2(cos(dec) * sin(ra - 192.859), sin(dec) * cos(27.128) - cos(dec) * sin(27.128) * cos(ra - 192.859)));
    if (Math.abs(b) > 40 || Math.abs(px - 180) * perUnit() > 180) continue; const u = unit(b, l), fromC = l > 180 ? l - 360 : l;
    const core = Math.exp(-(fromC * fromC / 900 + b * b / 90)), band = Math.exp(-b * b / (2 * Math.pow(6 + 5 * Math.exp(-fromC * fromC / 3000), 2))) * (.34 + .66 * Math.exp(-fromC * fromC / 9000));
    const clump = fbm(u[0] * 14, u[1] * 14, u[2] * 14, 5), grain = fbm(u[0] * 60, u[1] * 60, u[2] * 60, 3);
    let light = (band * (.25 + 1.5 * clump * clump) + core * .8) * (.8 + .4 * grain);
    const lane = Math.exp(-Math.pow((b - 1 - (fbm(u[0] * 6, u[1] * 6, u[2] * 6, 4) - .5) * 9) / 3.2, 2)) * smooth(110, 40, Math.abs(fromC)), dust = clamp(lane * (fbm(u[0] * 22, u[1] * 22, u[2] * 22, 5) - .30) * 3.4);
    light *= 1 - dust * .82; const warm = clamp(core * 1.3 + dust * .5), col = mix([150, 168, 220], [255, 214, 168], warm), n = (y * w + x) * 4;
    d[n] = col[0]; d[n + 1] = col[1]; d[n + 2] = col[2]; d[n + 3] = 255 * clamp(light * .78 * strength * smooth(H * .17, H * .34, py)); }   // calm behind the clock
  g.putImageData(img, 0, 0); return cv; }

const night = (g, H, oled, a) => { if (oled) { g.fillStyle = '#000'; g.fillRect(-EX, 0, 360 + 2 * EX, H); return [10, 16, 34]; } const k = smooth(-14, 6, a), top = mix([3, 5, 14], [34, 70, 134], k), mid = mix([8, 13, 32], [70, 112, 172], k), low = mix([24, 34, 68], [150, 176, 206], k), s = g.createLinearGradient(0, 0, 0, H * .92); s.addColorStop(0, `rgb(${top})`); s.addColorStop(.6, `rgb(${mid})`); s.addColorStop(1, `rgb(${low})`); g.fillStyle = s; g.fillRect(-EX, 0, 360 + 2 * EX, H); return low; };
const toward = az => ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'][Math.round(az / 45) % 8];
const clockOf = d => d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
/** The first dark enough moment from [date] on; where summer nights never get dark, the darkest of the next day. */
function comingNight(date, place) { let low = null; for (let m = 0; m <= 1440; m += 10) { const d = new Date(+date + m * 6e4), a = horizon(planet('sun', d), d, place).alt; if (a <= -14) return d; if (!low || a < low.a) low = { a, d }; } return low.d; }
const note = (g, o, H, s) => { o.said = s; if (o.words && !globalThis.PIX) text(g, s, 180, H * .235, 12, 'rgba(230,233,245,.72)'); };

const ART = [
['Moon tonight', (g, o, t, H) => { g.fillStyle = '#000'; if (!o.oled) { const s = g.createRadialGradient(180, H * .44, 40, 180, H * .44, H * .62); s.addColorStop(0, '#101528'); s.addColorStop(.5, '#090d1c'); s.addColorStop(1, '#04060e'); g.fillStyle = s; } g.fillRect(-EX, 0, 360 + 2 * EX, H);
  stars(g, o.oled ? 70 : 150, H, o.oled, t);
  const m = moon(o.date), h = horizon(m, o.date, o.place), z = m.limb - h.parallactic, axis = poleAngle(270, 66.56, m) - h.parallactic, r = 122 * Math.sqrt(384400 / m.dist), cy = H * .445, px = Math.round(2 * r * o.k);
  const key = [px, m.lit.toFixed(2), Math.round(z / 3), Math.round(axis / 3), o.oled].join(); if (o.key !== key) { o.key = key; o.img = paintMoon(px, m.lit, z, axis, o.oled); }
  if (globalThis.PIX) { if (!o.oled) { pixDisc(g, 180, cy, r * 1.30, '#0d1122'); pixDisc(g, 180, cy, r * 1.14, m.lit > .3 ? '#171e36' : '#11162a'); } }
  else if (!o.oled) { const a = g.createRadialGradient(180, cy, r * .96, 180, cy, r * 1.55); a.addColorStop(0, `rgba(190,205,255,${.04 + .12 * m.lit})`); a.addColorStop(1, 'rgba(190,205,255,0)'); g.fillStyle = a; g.fillRect(-EX, 0, 360 + 2 * EX, H); }
  g.drawImage(o.img, 180 - r * px / (px - 3), cy - r * px / (px - 3), 2 * r * px / (px - 3), 2 * r * px / (px - 3));
  note(g, o, H, `${Math.round(m.lit * 100)}% · ${m.waxing ? 'growing' : 'shrinking'}${h.alt < 0 ? ' · below the horizon' : ''}`); }],
['Saturn today', (g, o, t, H) => { g.fillStyle = '#000'; if (!o.oled) { const s = g.createLinearGradient(0, 0, 360, H); s.addColorStop(0, '#05060f'); s.addColorStop(.55, '#0d0b1d'); s.addColorStop(1, '#171024'); g.fillStyle = s; } g.fillRect(-EX, 0, 360 + 2 * EX, H);
  stars(g, o.oled ? 90 : 170, H, o.oled, t, 40);
  const T = cent(o.date), B = ringTilt(o.date), p = planet('saturn', o.date), v = helio('saturn', T), hl = norm(atan2(v[1], v[0]) + 1.396971 * T), hb = asin(v[2] / Math.hypot(...v)), inc = 28.075216 - .012998 * T, node = 169.50847 + 1.394681 * T;
  const Bs = asin(sin(inc) * cos(hb) * sin(hl - node) - cos(inc) * sin(hb)), ph = ((p.lon - hl + 540) % 360) - 180;   // the Sun seen from Saturn
  const W = 356, Ht = 220, px = Math.round(W * o.k); const key = [px, B.toFixed(2), ph.toFixed(1), o.oled].join(); if (o.key !== key) { o.key = key; o.img = paintSaturn(px, Math.round(Ht * o.k), B, Bs, ph, o.oled); }
  g.drawImage(o.img, 2, H * .445 - Ht / 2, W, Ht); note(g, o, H, `rings tipped ${Math.abs(B).toFixed(1)}°`); }],
['Your sky now', (g, o, t, H) => { const sun = horizon(planet('sun', o.date), o.date, o.place), a = sun.alt, c = o.place.lat >= 0 ? 180 : 0, gy = H * .90, p = (alt, az) => { const d = ((az - c + 540) % 360) - 180; return alt < 0 || Math.abs(d) > Math.min(100 + EX / 2, 168) ? null : [180 + d / perUnit(), gy - alt / 90 * H * .62]; };
  // the sky's colour follows how high the Sun is: night, twilight, golden hour, day
  const SKY = [[-18, [3, 5, 14], [8, 12, 30], [18, 24, 50]], [-10, [8, 13, 38], [24, 34, 78], [62, 58, 104]], [-4, [22, 40, 92], [88, 84, 140], [224, 128, 104]], [3, [52, 108, 186], [146, 168, 208], [255, 184, 112]], [14, [44, 114, 208], [110, 172, 234], [196, 224, 244]], [60, [28, 96, 204], [86, 156, 232], [180, 216, 245]]];
  let i = 1; while (i < SKY.length - 1 && SKY[i][0] < a) i++; const k = clamp((a - SKY[i - 1][0]) / (SKY[i][0] - SKY[i - 1][0])), cols = [1, 2, 3].map(j => mix(SKY[i - 1][j], SKY[i][j], k));
  const rgb = v => `rgb(${v.map(Math.round)})`; if (o.oled) { g.fillStyle = '#000'; g.fillRect(-EX, 0, 360 + 2 * EX, H); const s = g.createLinearGradient(0, H * .66, 0, gy); s.addColorStop(0, '#000'); s.addColorStop(1, rgb(cols[2].map(v => v * .38))); g.fillStyle = s; g.fillRect(-EX, H * .66, 360 + 2 * EX, gy - H * .66); }
  else { const s = g.createLinearGradient(0, 0, 0, gy); s.addColorStop(0, rgb(cols[0])); s.addColorStop(.62, rgb(cols[1])); s.addColorStop(1, rgb(cols[2])); g.fillStyle = s; g.fillRect(-EX, 0, 360 + 2 * EX, H); }
  const night = smooth(-4, -13, a);
  if (night > 0) { g.globalAlpha = night; stars(g, o.oled ? 130 : 300, gy, o.oled, t, 90);
    const at = {}; STARS.forEach((s, n) => { const h = skyPlace(s, o), q = p(h.alt, h.az); if (!q) return; at[s.id] = q; const r = Math.max(.6, 2.4 - .55 * s.mag); if (s.mag < 1.6 && !globalThis.PIX) { const gl = g.createRadialGradient(q[0], q[1], 0, q[0], q[1], r * 5); gl.addColorStop(0, TINT[s.c] + '55'); gl.addColorStop(1, TINT[s.c] + '00'); g.fillStyle = gl; g.fillRect(q[0] - r * 5, q[1] - r * 5, r * 10, r * 10); } dot(g, q[0], q[1], r, TINT[s.c], (.85 + .15 * Math.sin(n)) * night); g.globalAlpha = night; });
    for (const ls of Object.values(CONS)) for (const l of ls) line(g, l.map(x => at[x]), 'rgba(160,185,255,.13)', .6); g.globalAlpha = 1; }
  // on the nights of a shower: a few streaks running away from where it comes from (they show where, never how many)
  if (night > 0) { const md = (o.date.getMonth() + 1) * 100 + o.date.getDate(), sh = SHOWERS.find(([, a, b]) => a <= b ? md >= a && md <= b : md >= a || md <= b);
    if (sh) { const r = horizon({ ra: sh[4], dec: sh[5] }, o.date, o.place), from = r.alt > 0 && p(r.alt, r.az); if (from) for (let i = 0, made = 0; i < 60 && made < 5; i++) { const turn = rnd(i + 800) * 360, far = 46 + rnd(i + 810) * 120, long = 16 + rnd(i + 820) * 26, a = [from[0] + far * cos(turn), from[1] + far * sin(turn)], b = [from[0] + (far + long) * cos(turn), from[1] + (far + long) * sin(turn)];
        if (a[0] < 8 || a[0] > 352 || b[0] < 8 || b[0] > 352 || Math.min(a[1], b[1]) < H * .26 || Math.max(a[1], b[1]) > gy - 70) continue; made++;
        if (globalThis.PIX) { g.globalAlpha = .45 * night; pixLine(g, a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], '#9cc6f2'); g.globalAlpha = night; pixLine(g, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], b, '#e9e6da'); }
        else { const gr = g.createLinearGradient(...a, ...b); gr.addColorStop(0, 'rgba(180,205,255,0)'); gr.addColorStop(1, `rgba(245,248,255,${.85 * night})`); g.strokeStyle = gr; g.lineWidth = 1.3; g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.stroke(); } g.globalAlpha = 1; } } }
  // the Sun, by day and as it rises or sets
  const sq = p(Math.max(a, 0), sun.az); if (sq && a > -3) { const low = smooth(20, 0, a), warm = [255, Math.round(250 - 70 * low), Math.round(232 - 140 * low)], k = o.oled ? .5 : 1;
    if (globalThis.PIX) { g.globalCompositeOperation = 'screen'; for (const [r, al] of [[52, .12], [34, .16], [22, .3]]) { g.globalAlpha = al * k; pixDisc(g, sq[0], sq[1], r, `rgb(${warm})`); } g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; pixDisc(g, sq[0], sq[1], 14, low > .6 ? '#ffd090' : '#ffffff'); }
    else { g.globalCompositeOperation = 'screen'; const glow = g.createRadialGradient(sq[0], sq[1], 0, sq[0], sq[1], 120 + 70 * low); for (const [at, v] of [[0, 1], [.09, .85], [.14, .42], [.3, .17], [.6, .05], [1, 0]]) glow.addColorStop(at, `rgba(${warm},${v * k})`);
    g.fillStyle = glow; g.fillRect(-EX, H * .2, 360 + 2 * EX, gy - H * .2); g.globalCompositeOperation = 'source-over'; dot(g, sq[0], sq[1], 14, low > .6 ? '#ffd090' : '#ffffff'); } }
  for (const [n, col] of PLANETS.slice(0, 5)) { const h = horizon(planet(n, o.date), o.date, o.place), q = p(h.alt, h.az), seen = n === 'venus' ? smooth(8, -2, a) : smooth(-3, -9, a); if (q && seen > 0) { dot(g, q[0], q[1], 7, col, .12 * seen); dot(g, q[0], q[1], n === 'venus' || n === 'jupiter' ? 2.8 : 2.2, col, seen); if (o.words) text(g, n[0].toUpperCase() + n.slice(1), q[0], q[1] - 9, 9, col); } }
  const m = moon(o.date), mh = horizon(m, o.date, o.place), mq = p(mh.alt, mh.az); if (mq) { const px = Math.round(26 * o.k), z = m.limb - mh.parallactic, ax = poleAngle(270, 66.56, m) - mh.parallactic, key = [px, m.lit.toFixed(2), z.toFixed(0)].join(); if (o.key !== key) { o.key = key; o.img = paintMoon(px, m.lit, z, ax, o.oled); }
    g.globalCompositeOperation = a > -4 ? 'screen' : 'source-over'; g.drawImage(o.img, mq[0] - 13, mq[1] - 13, 26, 26); g.globalCompositeOperation = 'source-over'; }
  land(g, H, gy, cols[2], smooth(-12, 10, a), o.oled, sq && a > -3 ? sq[0] : null);
  note(g, o, H, `looking ${c ? 'south' : 'north'}`); }],
['Jupiter tonight', (g, o, t, H) => { g.fillStyle = '#000'; if (!o.oled) { const s = g.createLinearGradient(0, 0, 360, H); s.addColorStop(0, '#05060f'); s.addColorStop(.6, '#0c0c1e'); s.addColorStop(1, '#141024'); g.fillStyle = s; } g.fillRect(-EX, 0, 360 + 2 * EX, H); stars(g, o.oled ? 90 : 170, H, o.oled, t, 70);
  const j = planet('jupiter', o.date), jh = horizon(j, o.date, o.place), turn = poleAngle(268.057, 64.495, j) - jh.parallactic, R = 52, cy = H * .445;
  // the moons: side and order are true, their distances drawn closer in so the planet can be seen
  const ms = jupiterMoons(o.date).map((m, i) => { const d = Math.hypot(m.x, m.y), far = R * (d <= 1 ? d : 1 + .43 * Math.sqrt(d - 1)), ux = m.x / d, uy = m.y / d, a = turn * RAD;   // x west, y north
    const west = ux * far, north = uy * far; return { ...m, sx: west * Math.cos(a) - north * Math.sin(a), sy: -(north * Math.cos(a) + west * Math.sin(a)), col: ['#f4e3a1', '#e8eef6', '#cbbca6', '#9a8e82'][i], size: [3.6, 3.2, 5.0, 4.5][i] }; });
  const moon_ = m => { const x = 180 + m.sx, y = cy + m.sy, s = g.createRadialGradient(x - m.size * .35, y - m.size * .35, 0, x, y, m.size); s.addColorStop(0, '#fff'); s.addColorStop(.45, m.col); s.addColorStop(1, '#3a3430'); if (!o.oled) dot(g, x, y, m.size * 2.4, m.col, .07); g.fillStyle = s; g.beginPath(); g.arc(x, y, m.size, 0, 7); g.fill(); };
  const names = () => { if (!o.words || globalThis.PIX) return; const taken = []; for (const m of [...ms].sort((p, q) => p.sx - q.sx)) { const x = 180 + m.sx, w = m.name.length * 5.2; for (const y of [cy + m.sy + m.size + 12, cy + m.sy - m.size - 6]) { const box = [x - w / 2, y - 9, x + w / 2, y + 2]; if (taken.every(t => box[2] < t[0] || box[0] > t[2] || box[3] < t[1] || box[1] > t[3]) && Math.hypot(x - 180, y - 4 - cy) > R + 7) { taken.push(box); text(g, m.name, x, y, 9, 'rgba(220,224,240,.7)'); break; } } } };
  ms.filter(m => !m.near).forEach(moon_); const key = [o.k].join(); if (o.key !== key) { o.key = key; o.img = paintJupiter(R, o.k); }
  g.save(); g.translate(180, cy); g.rotate(-turn * RAD); const size = o.img.width / o.k; g.drawImage(o.img, -size / 2, -size / 2, size, size); g.restore(); ms.filter(m => m.near).forEach(moon_); names();
  note(g, o, H, jh.alt > 0 ? `${Math.round(jh.alt)}° up in the ${toward(jh.az)}` : 'below your horizon now'); }],
['Star trails', (g, o, t, H) => { const a = horizon(planet('sun', o.date), o.date, o.place).alt, air = night(g, H, o.oled, Math.min(a, -9)), north = o.place.lat >= 0, c = north ? 0 : 180, f0 = Math.max(25, Math.abs(o.place.lat)), gy = H * .90, cy = gy - 14 - 330 * Math.tan(f0 * RAD / 2);   // the horizon meets the hills
  const p = (alt, az) => { const d = az - c, z = sin(f0) * sin(alt) + cos(f0) * cos(alt) * cos(d); if (alt < -3 || z < -.25) return null; const k = 330 / (1 + z); return [180 + k * cos(alt) * sin(d), cy - k * (cos(f0) * sin(alt) - sin(f0) * cos(alt) * cos(d))]; };
  if (!o.faint) o.faint = [...Array(520)].map((_, i) => ({ ra: rnd(i) * 360, dec: asin(rnd(i + 900) * 2 - 1), mag: 3.2 + rnd(i + 40) * 2, c: 'bwwyo'[Math.floor(rnd(i + 77) * 5)] }));
  const hush = y => .28 + .72 * smooth(H * .23, H * .36, y); const hours = 3 * 3600000, steps = 14;
  [...o.faint.filter((s, i) => !globalThis.PIX || i % 6 === 0), ...STARS.filter(s => !globalThis.PIX || s.mag < 3).map(s => ({ ...s, ...precess(s.ra, s.dec, o.date) }))].forEach(s => { let last = null; const w = Math.max(.35, 1.9 - .38 * s.mag);
    for (let k = steps; k >= 0; k--) { const d = new Date(o.date - k / steps * hours), h = horizon(s, d, o.place), q = p(h.alt, h.az); if (q && last) { g.globalAlpha = (1 - k / steps) * (s.mag > 3 ? .45 : .9) * hush(q[1]); if (globalThis.PIX) { g.globalAlpha = Math.min(1, (.35 + .65 * (1 - k / steps)) * (s.mag > 3 ? .6 : 1) * hush(q[1])); pixLine(g, last, q, PIXTINT[s.c] || TINT[s.c]); } else line(g, [last, q], TINT[s.c], w); } last = q; }
    g.globalAlpha = 1; if (last) dot(g, last[0], last[1], globalThis.PIX ? .9 : w * .9, (globalThis.PIX && PIXTINT[s.c]) || TINT[s.c], .95 * hush(last[1])); });
  land(g, H, gy, air, 0, o.oled, null); note(g, o, H, `looking ${north ? 'north' : 'south'} · three hours of sky`); }],
['The Milky Way', (g, shown, t, H) => { const later = horizon(planet('sun', shown.date), shown.date, shown.place).alt > -12, o = Object.create(shown); if (later) o.date = comingNight(shown.date, shown.place);
  const air = night(g, H, o.oled, -18), gy = H * .90, strength = 1;
  let best = null; for (let l = -180; l < 180; l += 5) { const d = asin(cos(27.128) * cos(122.932 - l)), ra = 192.859 + atan2(cos(122.932 - l - 0) * 0 + sin(122.932 - l), -sin(27.128) * cos(122.932 - l)), h = horizon({ ra: norm(ra), dec: d }, o.date, o.place);
    const v = h.alt < 4 ? 0 : (.3 + Math.exp(-l * l / 4000)) * smooth(4, 30, h.alt) * smooth(88, 55, h.alt); if (!best || v > best.v) best = { v, az: h.az }; }
  const c = Math.round(best.az / 5) * 5, p = (alt, az) => { const d = ((az - c + 540) % 360) - 180; return alt < 0 || Math.abs(d) > Math.min(100 + EX / 2, 168) ? null : [180 + d / perUnit(), gy - alt / 90 * H * .62]; };
  const wide = 360 + 2 * EX, w = Math.round(Math.min(wide * o.k, globalThis.PIX ? 1e4 : 540)), h = Math.round(w * gy / wide), key = [Math.round(o.date / 3e5), o.place.lat, o.place.lon, w, o.oled, c].join(); if (o.key !== key) { o.key = key; o.img = paintMilky(w, h, gy, gy, c, o.date, o.place, strength * (o.oled ? .85 : 1)); }
  g.drawImage(o.img, -EX, 0, wide, gy); stars(g, Math.round((o.oled ? 180 : 420) * strength), gy, o.oled, t, 130);
  STARS.forEach((s, n) => { const hz = skyPlace(s, o), q = p(hz.alt, hz.az); if (!q || s.mag > 3.2) return; const r = Math.max(.5, 2.1 - .5 * s.mag); if (s.mag < 1.2) dot(g, q[0], q[1], r * 3, TINT[s.c], .10); dot(g, q[0], q[1], r, TINT[s.c], strength); });
  land(g, H, gy, air, 0, o.oled, null); shown.key = o.key; shown.img = o.img; note(g, o, H, `${later ? 'tonight at ' + clockOf(o.date) + ' · ' : ''}looking ${toward(c)}`); }] ];

if (typeof document !== 'undefined') {
  const $ = i => document.getElementById(i), q = new URLSearchParams(location.search);
  const place = { lat: +(q.get('lat') ?? 51.48), lon: +(q.get('lon') ?? 0) }; $('lat').value = place.lat; $('lon').value = place.lon; $('oled').checked = q.has('oled'); $('pixel').checked = q.has('pixel') || $('pixel').defaultChecked; $('words').checked = q.has('words');
  $('here').onclick = () => navigator.geolocation.getCurrentPosition(p => { $('lat').value = place.lat = +p.coords.latitude.toFixed(2); $('lon').value = place.lon = +p.coords.longitude.toFixed(2); frame(); });
  const times = (q.get('at') || '').split(',').filter(Boolean);
  const list = times.length ? times.flatMap(at => ART.map(a => [a, at])) : ART.map(a => [a, null]).concat([[ART[2], 'noon']]);
  const tiles = list.map(([[name, draw], at]) => { const f = document.createElement('figure'), c = document.createElement('canvas'), cap = document.createElement('figcaption'); cap.textContent = name + (at === 'noon' ? ' (at noon)' : ''); f.append(c, cap); $('grid').append(f); c.onclick = () => { open = tiles.find(x => x.c === c); $('full').style.display = 'flex'; frame(); }; return { c, draw, at, keep: {} }; });
  if (q.has('measure')) EARTHREADY.then(() => { const out = []; for (const [name, draw] of ART) { const c = document.createElement('canvas'); c.width = 1080; c.height = 2340; const g = c.getContext('2d'); g.setTransform(3, 0, 0, 3, 0, 0); const o = { k: 3, date: new Date(q.get('at')), place, oled: false, words: false };
      const x = { draw }, run = () => { const a = performance.now(); if (q.has('pixel')) pixels(c, g, x, o, 1080, 2340); else draw(g, o, 0, 780); g.getImageData(0, 0, 1, 1); return Math.round(performance.now() - a); }; const first = run(), again = run(); const kept = q.has('pixel') ? x.pkeep.img : o.img; out.push([name, first, again, kept ? kept.width + ' x ' + kept.height : 'none']); }
    document.title = 'MEASURE ' + JSON.stringify(out); });
  let open = null; $('full').onclick = () => { $('full').style.display = 'none'; open = null; frame(); };
  const noon = () => { const d = new Date(); d.setHours(12, 0, 0, 0); return d; };
  function paint(c, x, H) { const px = $('pixel').checked, full = c.parentNode.id === 'full', ratio = devicePixelRatio; c.style.width = c.style.height = '';
    if (full) { c.style.width = '100vw'; c.style.height = '100vh'; }
    const r = c.getBoundingClientRect(); if (!r.width) return; let w = Math.round(r.width * ratio), hh = Math.round(full ? r.height * ratio : w * H / 360);
    if (px && !full) { const d = Math.max(1, Math.floor(w / 180)); w = 180 * d; hh = 390 * d; c.style.width = w / ratio + 'px'; }   // a preview is a small phone with whole dots
    c.width = w; c.height = hh; if (full && !px) H = hh * 360 / w;
    const g = c.getContext('2d'); g.setTransform(w / 360, 0, 0, w / 360, 0, 0); const o = x.keep; o.k = w / 360; EX = 0; o.date = x.at === 'noon' ? noon() : x.at ? new Date(x.at) : new Date(); o.place = place; o.oled = $('oled').checked; o.words = $('words').checked;
    if ($('pixel').checked) { pixels(c, g, x, o, c.width, c.height); }
    else { EX = 0; x.draw(g, o, 0, H); }
    if (px) H = x.seenH;
    text(g, o.date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }), 180, H * .14, 68, '#fff'); text(g, o.date.toLocaleDateString([], { weekday: 'long', day: 'numeric', month: 'long' }), 180, H * .185, 15, '#e4e6f0');
    if (q.has('widgets')) { g.strokeStyle = 'rgba(255,255,255,.25)'; g.setLineDash([4, 4]); for (const y of [.63, .73]) g.strokeRect(16, H * y, 328, H * .085); g.setLineDash([]); for (let i = 0; i < 4; i++) { g.fillStyle = 'rgba(255,255,255,.16)'; g.beginPath(); g.roundRect(30 + i * 82, H * .875, 54, 54, 16); g.fill(); } } }
  function frame() { if (open) paint($('full').firstChild, { ...open, keep: {} }, 780); else tiles.forEach(x => paint(x.c, x, 780)); }
  ['lat', 'lon', 'oled', 'words', 'pixel'].forEach(i => $(i).onchange = () => { place.lat = +$('lat').value || 0; place.lon = +$('lon').value || 0; frame(); });
  if (q.has('full')) { open = tiles[+q.get('full')]; $('full').style.display = 'flex'; }
  addEventListener('resize', () => frame());
  if (!q.has('measure')) { frame(); setInterval(frame, 60000); }                              // once a minute is enough
}
