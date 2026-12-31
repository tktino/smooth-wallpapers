// ---- the Earth as it is lit right now, seen from straight above the person
// Day and night come from where the Sun stands; the two surfaces are NASA Earth Observatory pictures (earth-tex.js).
let earthTex = null;
const EARTHREADY = typeof Image === 'undefined' || typeof EARTH_DAY === 'undefined' ? null : Promise.all([EARTH_DAY, EARTH_NIGHT].map(src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; }))).then(imgs => {
  earthTex = imgs.map(i => { const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0); return g.getImageData(0, 0, c.width, c.height); });
  dispatchEvent(new Event('resize')); });   // the page repaints on this

/** The point under the Sun. */
const subsolar = date => { const s = planet('sun', date); return { lat: s.dec, lon: norm(s.ra - sidereal(date, 0) + 180) - 180 }; };
const texAt = (t, lat, lon, out) => { const w = t.width, h = t.height, x = (lon + 180) / 360 * w - .5, y = Math.max(0, Math.min(h - 1.001, (90 - lat) / 180 * h - .5)), i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = (i + w) % w, b = (i + 1 + w) % w, d = t.data;
  for (let m = 0; m < 3; m++) out[m] = (d[(j * w + a) * 4 + m] * (1 - u) + d[(j * w + b) * 4 + m] * u) * (1 - v) + (d[((j + 1) * w + a) * 4 + m] * (1 - u) + d[((j + 1) * w + b) * 4 + m] * u) * v; return out; };

/** The globe as a square picture, [size] dots across. */
function paintEarth(size, date, place, oled) { const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'), img = g.createImageData(size, size), d = img.data, R = size / 2 - 1, f = place.lat, l0 = place.lon, sun = subsolar(date);
  const su = [cos(sun.lat) * cos(sun.lon), cos(sun.lat) * sin(sun.lon), sin(sun.lat)], day = [0, 0, 0], night = [0, 0, 0];
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const u = (x + .5 - size / 2) / R, v = (size / 2 - y - .5) / R, q = u * u + v * v; if (q > 1.02) continue; const w = Math.sqrt(Math.max(0, 1 - q));
    const up = v * cos(f) + w * sin(f), out = w * cos(f) - v * sin(f), lat = asin(up), lon = norm(l0 + atan2(u, out) + 180) - 180;
    const mu = cos(lat) * cos(lon) * su[0] + cos(lat) * sin(lon) * su[1] + sin(lat) * su[2];   // the sine of the Sun's height there
    const lit = smooth(-.10, .14, mu), shine = .42 + .76 * Math.pow(Math.max(0, mu), .55), dusk = Math.exp(-Math.pow((mu - .02) / .09, 2)), haze = Math.pow(1 - w, 2.2) * .85 * smooth(-.15, .35, mu), n = (y * size + x) * 4;
    texAt(earthTex[0], lat, lon, day); texAt(earthTex[1], lat, lon, night);
    const lum = (night[0] + night[1] + night[2]) / 3, city = smooth(34, 120, night[0] * .6 + night[1] * .4);
    for (let m = 0; m < 3; m++) { const dark = (oled ? 0 : night[m] * .55 + [3, 5, 12][m]) + city * [255, 206, 132][m] * .9 * Math.min(1, lum / 90);
      let col = day[m] * shine * lit + dark * (1 - lit) + dusk * [24, 9, 2][m] * lit; col = col * (1 - haze) + [110, 170, 255][m] * haze; d[n + m] = col; }
    d[n + 3] = 255 * clamp((1 - Math.sqrt(q)) * R + .5); }
  if (globalThis.PIX) hardRim(d); g.putImageData(img, 0, 0); return c; }

ART.push(['Earth now', (g, o, t, H) => { g.fillStyle = '#000'; if (!o.oled) { const s = g.createLinearGradient(0, 0, 360, H); s.addColorStop(0, '#03040b'); s.addColorStop(.6, '#080b1a'); s.addColorStop(1, '#0a0d1f'); g.fillStyle = s; } g.fillRect(-EX, 0, 360 + 2 * EX, H);
  stars(g, o.oled ? 80 : 160, H, o.oled, t, 410); if (globalThis.PIX) o.marks = [];
  if (!earthTex) return;
  const R = 134, cx = 180, cy = H * .458, px = Math.round(2 * R * Math.min(o.k, 2.5)), key = [px, Math.round(o.date / 12e4), o.place.lat, o.place.lon, o.oled].join(); if (o.key !== key) { o.key = key; o.img = paintEarth(px, o.date, o.place, o.oled); }
  // the air: a thin blue edge, brightest on the side the Sun is on
  const sun = subsolar(o.date), dl = sun.lon - o.place.lon, sx = cos(sun.lat) * sin(dl), sy = cos(o.place.lat) * sin(sun.lat) - sin(o.place.lat) * cos(sun.lat) * cos(dl), len = Math.hypot(sx, sy) || 1, ax = cx + sx / len * R * .25, ay = cy - sy / len * R * .25;
  if (globalThis.PIX) { if (!o.oled) pixDisc(g, ax - (ax - cx) * .9, ay - (ay - cy) * .9, R + 2, '#18204a'); }
  else { const h = g.createRadialGradient(ax, ay, R * .72, cx, cy, R * 1.2); h.addColorStop(0, `rgba(96,156,255,${o.oled ? .34 : .55})`); h.addColorStop(.6, 'rgba(70,120,230,.16)'); h.addColorStop(1, 'rgba(70,120,230,0)'); g.fillStyle = h; g.beginPath(); g.arc(cx, cy, R * 1.2, 0, 7); g.fill(); }
  g.drawImage(o.img, cx - R, cy - R, 2 * R, 2 * R);
  // you: straight under the eye
  if (globalThis.PIX) { g.fillStyle = '#ffffff'; for (const [a, b] of [[0, -6], [0, 4], [-6, 0], [4, 0]]) g.fillRect(cx + a, cy + b, 2, 2); }
  else { g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = 1; g.beginPath(); g.arc(cx, cy, 4.5, 0, 7); g.stroke(); dot(g, cx, cy, 1.4, '#ffffff'); }
  const h = horizon(planet('sun', o.date), o.date, o.place).alt; note(g, o, H, `${h > -.833 ? 'day' : h > -6 ? 'twilight' : 'night'} where you are · clouds not shown`); }]);
