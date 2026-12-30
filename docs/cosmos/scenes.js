// ---- stars: designation, right ascension (hours), declination, magnitude, colour (b blue, w white, y yellow, o orange, r red)
const STARS = `zet Lyr 18.746 37.605 4.36 w|del Lyr 18.908 36.899 4.30 r|alf CMa 6.752 -16.716 -1.46 w|alf Car 6.399 -52.696 -.74 w|alf Boo 14.261 19.182 -.05 o|alf Cen 14.660 -60.834 -.27 y|alf Lyr 18.616 38.784 .03 w|alf Aur 5.278 45.998 .08 y|bet Ori 5.242 -8.202 .13 b|alf CMi 7.655 5.225 .34 w|alf Eri 1.629 -57.237 .46 b|alf Ori 5.919 7.407 .5 r|bet Cen 14.064 -60.373 .61 b|alf Aql 19.846 8.868 .77 w|alf01 Cru 12.443 -63.099 .76 b|alf Tau 4.599 16.509 .85 o|alf Vir 13.420 -11.161 .97 b|alf Sco 16.490 -26.432 1.06 r|bet Gem 7.755 28.026 1.14 o|alf PsA 22.961 -29.622 1.16 w|alf Cyg 20.690 45.280 1.25 w|bet Cru 12.795 -59.689 1.25 b|alf Leo 10.140 11.967 1.35 b|eps CMa 6.977 -28.972 1.5 b|alf Gem 7.577 31.888 1.58 w|gam Cru 12.519 -57.113 1.63 r|lam Sco 17.560 -37.104 1.63 b|gam Ori 5.419 6.350 1.64 b|bet Tau 5.438 28.608 1.65 b|eps Ori 5.604 -1.202 1.69 b|zet Ori 5.679 -1.943 1.77 b|eps UMa 12.900 55.960 1.77 w|alf UMa 11.062 61.751 1.79 o|alf Per 3.405 49.861 1.8 y|del CMa 7.140 -26.393 1.84 y|eps Sgr 18.403 -34.385 1.85 b|eta UMa 13.792 49.313 1.86 b|bet Aur 5.992 44.947 1.9 w|gam Gem 6.629 16.399 1.92 w|alf UMi 2.530 89.264 1.98 y|bet CMa 6.378 -17.956 1.98 b|alf Hya 9.460 -8.659 1.98 o|alf Ari 2.120 23.462 2.0 o|bet Cet .727 -17.987 2.04 o|sig Sgr 18.921 -26.297 2.05 b|alf And .140 29.091 2.06 b|bet And 1.162 35.621 2.07 r|kap Ori 5.796 -9.670 2.07 b|bet UMi 14.845 74.156 2.08 o|alf Oph 17.582 12.560 2.08 w|bet Per 3.136 40.956 2.12 b|bet Leo 11.818 14.572 2.14 w|gam Cyg 20.370 40.257 2.23 y|alf Cas .675 56.537 2.24 o|del Ori 5.533 -.299 2.23 b|gam01 And 2.065 42.330 2.1 o|bet Cas .153 59.150 2.27 w|zet UMa 13.399 54.925 2.23 w|del Sco 16.005 -22.622 2.3 b|eps Sco 16.836 -34.293 2.29 o|bet UMa 11.031 56.382 2.37 w|gam Cas .945 60.717 2.39 b|eps Peg 21.736 9.875 2.39 o|bet Peg 23.063 28.083 2.42 r|gam UMa 11.897 53.695 2.44 w|alf Peg 23.079 15.205 2.48 b|eps Cyg 20.770 33.970 2.48 o|zet Sgr 19.043 -29.880 2.6 w|del Leo 11.235 20.524 2.56 w|gam01 Leo 10.333 19.842 2.3 o|del Sgr 18.350 -29.828 2.7 o|lam Sgr 18.466 -25.422 2.8 o|gam Aql 19.771 10.613 2.72 o|del Cas 1.430 60.235 2.68 w|gam Peg .220 15.184 2.84 b|del Cyg 19.750 45.131 2.87 b|bet Cyg 19.512 27.960 3.08 y|del UMa 12.257 57.033 3.31 w|eps Cas 1.907 63.670 3.37 b|gam Sgr 18.097 -30.424 2.98 o|phi Sgr 18.761 -26.991 3.17 b|tau Sgr 19.116 -27.670 3.3 o|gam Boo 14.535 38.308 3.03 w|eps Boo 14.750 27.074 2.37 o|del Boo 15.258 33.315 3.47 y|bet Boo 15.032 40.390 3.5 y|del Cru 12.253 -58.749 2.8 b|zet Per 3.902 31.884 2.85 b|eps Per 3.964 40.010 2.89 b|del Per 3.715 47.788 3.01 b|del And .655 30.861 3.27 o|the Aur 5.995 37.213 2.65 w|iot Aur 4.950 33.166 2.69 o|zet Tau 5.627 21.143 3.0 b|eps Leo 9.764 23.774 2.98 y|zet Leo 10.278 23.417 3.43 y|mu. Gem 6.383 22.514 2.87 r|eps Gem 6.732 25.131 3.0 y|bet CMi 7.453 8.289 2.89 b|bet Lyr 18.835 33.363 3.5 b|gam Lyr 18.982 32.690 3.25 b|bet Sco 16.091 -19.805 2.56 b|tau Sco 16.598 -28.216 2.82 b|mu.01 Sco 16.864 -38.047 3.0 b|zet02 Sco 16.911 -42.361 3.6 o|the Sco 17.622 -42.998 1.86 y|kap Sco 17.708 -39.030 2.39 b|gam UMi 15.345 71.834 3.0 w|eps UMi 16.766 82.037 4.2 y|del UMi 17.537 86.586 4.35 w|zet UMi 15.734 77.795 4.3 w|eta UMi 16.292 75.755 4.95 w`
  .split('|').map(s => { const [a, b, ra, dec, mag, c] = s.split(' '); return { id: a + ' ' + b, ra: ra * 15, dec: +dec, mag: +mag, c }; });
const BY = Object.fromEntries(STARS.map(s => [s.id, s]));
const NAMED = { 'alf CMa': 'Sirius', 'alf Boo': 'Arcturus', 'alf Lyr': 'Vega', 'alf Aur': 'Capella', 'bet Ori': 'Rigel', 'alf CMi': 'Procyon', 'alf Ori': 'Betelgeuse', 'alf Aql': 'Altair', 'alf Tau': 'Aldebaran', 'alf Vir': 'Spica', 'alf Sco': 'Antares', 'bet Gem': 'Pollux', 'alf PsA': 'Fomalhaut', 'alf Cyg': 'Deneb', 'alf Leo': 'Regulus', 'alf Gem': 'Castor', 'alf UMi': 'Polaris', 'alf Car': 'Canopus' };
const L = s => s.split('/').map(x => x.split(','));
const CONS = {
  Orion: L('alf Ori,zet Ori,kap Ori,bet Ori,del Ori,gam Ori,alf Ori/zet Ori,eps Ori,del Ori'), 'Ursa Major': L('eta UMa,zet UMa,eps UMa,del UMa,gam UMa,bet UMa,alf UMa,del UMa'),
  'Ursa Minor': L('alf UMi,del UMi,eps UMi,zet UMi,bet UMi,gam UMi,eta UMi,zet UMi'), Cassiopeia: L('bet Cas,alf Cas,gam Cas,del Cas,eps Cas'), Cygnus: L('alf Cyg,gam Cyg,bet Cyg/del Cyg,gam Cyg,eps Cyg'),
  Lyra: L('alf Lyr,zet Lyr,bet Lyr,gam Lyr,del Lyr,zet Lyr'), Aquila: L('gam Aql,alf Aql'), Leo: L('alf Leo,gam01 Leo,zet Leo,eps Leo/gam01 Leo,del Leo,bet Leo,alf Leo'), Gemini: L('alf Gem,eps Gem,mu. Gem/bet Gem,gam Gem'),
  Taurus: L('zet Tau,alf Tau/bet Tau,alf Tau'), Auriga: L('alf Aur,bet Aur,the Aur,bet Tau,iot Aur,alf Aur'), 'Canis Major': L('bet CMa,alf CMa,del CMa,eps CMa'), 'Canis Minor': L('alf CMi,bet CMi'),
  Scorpius: L('bet Sco,del Sco,alf Sco,tau Sco,eps Sco,mu.01 Sco,zet02 Sco,the Sco,kap Sco,lam Sco'), Sagittarius: L('gam Sgr,del Sgr,eps Sgr,zet Sgr,tau Sgr,sig Sgr,phi Sgr,lam Sgr,del Sgr/zet Sgr,phi Sgr,del Sgr'),
  Pegasus: L('alf And,bet Peg,alf Peg,gam Peg,alf And/alf Peg,eps Peg'), Andromeda: L('alf And,del And,bet And,gam01 And'), Perseus: L('del Per,alf Per,bet Per/alf Per,del Per,eps Per,zet Per'),
  'Boötes': L('alf Boo,eps Boo,del Boo,bet Boo,gam Boo,alf Boo'), 'Southern Cross': L('alf01 Cru,gam Cru/bet Cru,del Cru') };
const TINT = { b: '#b8ccff', w: '#f4f6ff', y: '#fff0c8', o: '#ffd2a0', r: '#ffb090' };
const PLANETS = [['mercury', '#c9bfb2'], ['venus', '#fff4d6'], ['mars', '#ff9a72'], ['jupiter', '#f2dcbc'], ['saturn', '#ecd9a0'], ['uranus', '#a8e4e8'], ['neptune', '#8fb0ff']];
const SHOWERS = [['Quadrantids', 1228, 112, 103, 230, 49, 110], ['Lyrids', 414, 430, 422, 271, 34, 18], ['Eta Aquariids', 419, 528, 506, 338, -1, 50], ['Delta Aquariids', 712, 823, 730, 340, -16, 25], ['Perseids', 717, 824, 812, 48, 58, 100], ['Orionids', 1002, 1107, 1021, 95, 16, 20], ['Leonids', 1106, 1130, 1117, 152, 22, 15], ['Geminids', 1204, 1220, 1214, 112, 33, 150], ['Ursids', 1217, 1226, 1222, 217, 76, 10]];

const rnd = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const dot = (g, x, y, r, c, a = 1) => { g.globalAlpha = a; g.fillStyle = c;
  if (globalThis.PIX && r >= 3.6) pixDisc(g, x, y, r, c);
  else if (globalThis.PIX) { const px = Math.round(x / 2) * 2, py = Math.round(y / 2) * 2; if (r > 1 && a < .2) { g.globalAlpha = 1; return; } g.globalAlpha = Math.min(1, a * 1.7); g.fillRect(px, py, 2, 2); if (r > 1.7) { g.fillRect(px - 2, py, 6, 2); g.fillRect(px, py - 2, 2, 6); } }
  else { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } g.globalAlpha = 1; };
const text = (g, s, x, y, size = 10, c = '#8d93a8', align = 'center') => { g.fillStyle = c; g.font = `${size}px system-ui,sans-serif`; g.textAlign = align; g.fillText(s, x, y); };
const line = (g, pts, c, w = .7) => { g.strokeStyle = c; g.lineWidth = globalThis.PIX ? Math.max(1.8, w) : w; g.beginPath(); pts.forEach((p, i) => p ? (i && pts[i - 1] ? g.lineTo(...p) : g.moveTo(...p)) : 0); g.stroke(); };
const points = d => ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'][Math.round(d / 45) % 8];
function ground(g, o, H, top, a, b) { if (o.oled) { g.fillStyle = '#000'; g.fillRect(0, 0, 360, H); return; } const s = g.createLinearGradient(0, 0, 0, H); s.addColorStop(0, top || '#050718'); s.addColorStop(.65, a || '#101a3c'); s.addColorStop(1, b || '#1c2750'); g.fillStyle = s; g.fillRect(0, 0, 360, H); }
function star(g, x, y, s, t, i) { const r = Math.max(.45, 2.5 - .55 * s.mag), a = .82 + .18 * Math.sin(t * (1 + rnd(i) * 2) + i); dot(g, x, y, r, TINT[s.c], a); if (s.mag < .6) dot(g, x, y, r * 3, TINT[s.c], .1 * a); }
const skyPlace = (s, o) => horizon(precess(s.ra, s.dec, o.date), o.date, o.place);

/** Stars, lines, Sun-lit bodies, through any projection p(alt, az) that gives [x, y] or null. */
function sky(g, o, t, p, names = true) {
  const at = {}; STARS.forEach((s, i) => { const h = skyPlace(s, o); at[s.id] = p(h.alt, h.az); if (at[s.id]) { star(g, ...at[s.id], s, t, i); if (names && s.mag < 1.3 && NAMED[s.id]) text(g, NAMED[s.id], at[s.id][0], at[s.id][1] + 11, 8); } });
  for (const [n, ls] of Object.entries(CONS)) { let seen = []; for (const l of ls) { const q = l.map(i => at[i]); line(g, q, 'rgba(140,160,220,.28)'); seen.push(...q.filter(Boolean)); }
    if (names && seen.length > 3) text(g, n.toUpperCase(), seen.reduce((a, q) => a + q[0], 0) / seen.length, seen.reduce((a, q) => a + q[1], 0) / seen.length, 7, 'rgba(150,165,210,.55)'); }
  for (const [n, c] of PLANETS.slice(0, 5)) { const h = horizon(planet(n, o.date), o.date, o.place), q = p(h.alt, h.az); if (q) { dot(g, q[0], q[1], 3.2, c); text(g, n[0].toUpperCase() + n.slice(1), q[0], q[1] - 7, 9, c); } }
  const m = moon(o.date), h = horizon(m, o.date, o.place), q = p(h.alt, h.az); if (q) disc(g, q[0], q[1], 8, m, h);
}
/** The moon's lit part, turned as it stands over this place. */
function disc(g, x, y, r, m, h, maria) {
  const z = (m.limb - h.parallactic) * RAD; g.save(); g.translate(x, y);
  dot(g, 0, 0, r, '#1b1d26'); g.save(); g.rotate(Math.atan2(-Math.cos(z), -Math.sin(z)));
  g.beginPath(); g.arc(0, 0, r, -Math.PI / 2, Math.PI / 2); const w = 2 * m.lit - 1; g.ellipse(0, 0, Math.abs(w) * r, r, 0, Math.PI / 2, -Math.PI / 2, w < 0); g.fillStyle = '#e9e6da'; g.fill(); g.clip();
  if (maria) { g.rotate(-Math.atan2(-Math.cos(z), -Math.sin(z))); g.rotate(-h.parallactic * RAD); g.scale(r, r);
    for (const [px, py, rx, ry] of [[-.34, -.42, .27, .22], [.18, -.40, .17, .16], [.38, -.14, .19, .16], [.55, .10, .13, .2], [.70, -.28, .08, .11], [-.60, -.02, .22, .34], [-.28, .34, .16, .15], [.0, -.14, .14, .11], [-.10, .50, .11, .09]]) { g.fillStyle = 'rgba(110,112,120,.42)'; g.beginPath(); g.ellipse(px, py, rx, ry, 0, 0, 7); g.fill(); }
    dot(g, -.14, .70, .04, '#fff', .8); }
  g.restore(); g.restore();
}
const panorama = (centre, H, span = 180) => (alt, az) => { const d = ((az - centre + 540) % 360) - 180; return alt < 0 || Math.abs(d) > span / 2 ? null : [180 + d / (span / 2) * 180, H * .93 - alt / 90 * H * .63]; };
function skyline(g, o, H, centre, span = 180) { g.fillStyle = o.oled ? '#000' : '#05060d'; g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= 360; x += 12) g.lineTo(x, H * .93 - 4 * rnd(x) - 3); g.lineTo(360, H); g.fill();
  line(g, [[0, H * .93], [360, H * .93]], 'rgba(120,140,190,.25)'); for (let a = 0; a < 360; a += 45) { const d = ((a - centre + 540) % 360) - 180; if (Math.abs(d) < span / 2 - 8) text(g, points(a), 180 + d / (span / 2) * 180, H * .957, 10); } }
const whole = (cx, cy, R) => (alt, az) => { if (alt < 0) return null; const r = R * Math.tan((90 - alt) / 2 * RAD); return [cx - r * sin(az), cy - r * cos(az)]; };
function caption(g, H, a, b) { text(g, a, 180, H * .978, 12, '#c8cde0'); if (b) text(g, b, 180, H * .994, 9); }

const SCENES = [
['Your sky now', (g, o, t, H) => { ground(g, o, H); const c = o.place.lat >= 0 ? 180 : 0; sky(g, o, t, panorama(c, H)); skyline(g, o, H, c); caption(g, H, 'Looking ' + (c ? 'south' : 'north')); }],
['Overhead', (g, o, t, H) => { ground(g, o, H); const R = 170, cy = H * .62; g.strokeStyle = 'rgba(140,160,220,.35)'; g.beginPath(); g.arc(180, cy, R, 0, 7); g.stroke(); sky(g, o, t, whole(180, cy, R));
  text(g, 'N', 180, cy - R - 6); text(g, 'S', 180, cy + R + 14); text(g, 'E', 7, cy + 3); text(g, 'W', 353, cy + 3); caption(g, H, 'The whole sky over you', 'Hold it over your head, N towards north'); }],
['Moon tonight', (g, o, t, H) => { ground(g, o, H, '#04050c', '#0a0e22', '#121833'); for (let i = 0; i < 90; i++) dot(g, rnd(i) * 360, rnd(i + 500) * H, .5 + rnd(i + 9) * .6, '#cfd6ee', .25 + .2 * Math.sin(t + i));
  const m = moon(o.date), h = horizon(m, o.date, o.place), r = 128 * 384400 / m.dist, cy = H * .57; if (!o.oled) dot(g, 180, cy, r * 1.16, '#cfd4ff', .04 + .05 * m.lit); disc(g, 180, cy, r, m, h, true);
  text(g, `${Math.round(m.lit * 100)}% lit, ${m.waxing ? 'growing' : 'shrinking'}`, 180, cy + 172, 16, '#e8e6dc'); text(g, `${Math.round(m.dist).toLocaleString()} km away`, 180, cy + 192, 11);
  text(g, h.alt > 0 ? `${Math.round(h.alt)}° up in the ${points(h.az)}` : 'below your horizon now', 180, cy + 210, 11); }],
['Sun today', (g, o, t, H) => { const s = horizon(planet('sun', o.date), o.date, o.place), a = s.alt;
  ground(g, o, H, a > 6 ? '#2c62b8' : a > -6 ? '#1b2458' : '#04050f', a > 6 ? '#5f9be0' : a > -6 ? '#8a4a78' : '#0c1230', a > 6 ? '#a9d0f4' : a > -6 ? '#f09a58' : '#161e44');
  const start = new Date(o.date); start.setHours(0, 0, 0, 0); if (!o.path || o.path.key !== +start + '' + o.place.lat + o.place.lon) { const l = []; for (let m = 0; m <= 1440; m += 4) { const d = new Date(+start + m * 6e4); l.push(horizon(planet('sun', d), d, o.place).alt); } o.path = { key: +start + '' + o.place.lat + o.place.lon, l }; }
  const y = v => H * .66 - v * H * .0038, pts = o.path.l.map((v, i) => [12 + i * 4 / 1440 * 336, y(v)]); line(g, [[0, y(0)], [360, y(0)]], 'rgba(255,255,255,.4)'); line(g, pts, 'rgba(255,255,255,.55)', 1.2);
  const x = 12 + (o.date - start) / 864e5 * 336; if (!o.oled) dot(g, x, y(a), 22 + Math.sin(t) * 1.5, '#ffd27a', .22); dot(g, x, y(a), 9, a > -.83 ? '#ffd45e' : '#6a5a3a');
  const cross = up => { for (let i = 1; i < o.path.l.length; i++) if ((o.path.l[i - 1] < -.833) === up && (o.path.l[i] < -.833) !== up) return new Date(+start + i * 24e4).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }); return 'none'; };
  text(g, `sunrise ${cross(true)}   ·   sunset ${cross(false)}`, 180, H * .93, 12, '#fff'); caption(g, H, `${a.toFixed(0)}° ${a >= 0 ? 'above' : 'below'} the horizon`, "times as your device's clock tells them"); }],
['Day and night on Earth', (g, o, t, H) => { ground(g, o, H, '#03040a', '#070a18', '#0c1024'); for (let i = 0; i < 80; i++) dot(g, rnd(i) * 360, rnd(i + 500) * H, .5, '#cfd6ee', .4);
  const s = planet('sun', o.date), sLat = s.dec, sLon = ((s.ra - sidereal(o.date, 0) + 540) % 360) - 180, R = 150, cy = H * .60, f = o.place.lat, l0 = o.place.lon;
  const n = 200, img = o.img || (o.img = document.createElement('canvas')); img.width = img.height = n; const c = img.getContext('2d'), d = c.createImageData(n, n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = i / n * 2 - 1, y = 1 - j / n * 2, q = x * x + y * y; if (q > 1) continue; const z = Math.sqrt(1 - q);
    const lat = asin(y * cos(f) + z * sin(f)), lon = l0 + atan2(x, z * cos(f) - y * sin(f)), sun = sin(lat) * sin(sLat) + cos(lat) * cos(sLat) * cos(lon - sLon), k = Math.max(0, Math.min(1, (sun + .1) / .2)), p = (j * n + i) * 4;
    const day = o.oled ? [40, 120, 190] : [56, 132, 200], night = o.oled ? [0, 4, 14] : [10, 16, 40], shade = .45 + .55 * Math.max(0, sun);
    for (let m = 0; m < 3; m++) d.data[p + m] = night[m] * (1 - k) + day[m] * shade * k; d.data[p + 3] = 255; }
  c.putImageData(d, 0, 0); g.drawImage(img, 180 - R, cy - R, 2 * R, 2 * R);
  const ortho = (lat, lon) => { const z = sin(f) * sin(lat) + cos(f) * cos(lat) * cos(lon - l0); return z < 0 ? null : [180 + R * cos(lat) * sin(lon - l0), cy - R * (cos(f) * sin(lat) - sin(f) * cos(lat) * cos(lon - l0))]; };
  for (let lat = -60; lat <= 60; lat += 30) line(g, [...Array(121)].map((_, i) => ortho(lat, i * 3 - 180)), 'rgba(255,255,255,.14)');
  for (let lon = -180; lon < 180; lon += 30) line(g, [...Array(61)].map((_, i) => ortho(i * 3 - 90, lon)), 'rgba(255,255,255,.14)');
  const me = ortho(f, l0); dot(g, ...me, 4 + Math.sin(t * 2), '#ffcf5a'); dot(g, ...me, 10, '#ffcf5a', .2); text(g, 'you', me[0], me[1] - 12, 10, '#ffe2a0');
  caption(g, H, 'Where it is day right now', 'a grid of latitude and longitude, not a map'); }],
['The planets today', (g, o, t, H) => { ground(g, o, H, '#05040e', '#0c0a20', '#141030'); const cy = H * .62, S = d => 174 * Math.pow(d / 30.1, .38);
  const xy = v => { const d = Math.hypot(v[0], v[1]), k = S(d) / d; return [180 + v[0] * k, cy - v[1] * k]; }; const T = cent(o.date), years = [.241, .615, 1, 1.881, 11.86, 29.46, 84.01, 164.8];
  dot(g, 180, cy, 9, '#ffd45e'); dot(g, 180, cy, 16 + Math.sin(t), '#ffd45e', o.oled ? .08 : .18);
  ['mercury', 'venus', 'earth', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune'].forEach((n, i) => { line(g, [...Array(97)].map((_, k) => xy(helio(n, T + years[i] / 100 * k / 96))), 'rgba(150,160,210,.22)');
    const q = xy(helio(n, T)), c = n === 'earth' ? '#6ab4ff' : PLANETS.find(p => p[0] === n)[1]; dot(g, ...q, n === 'jupiter' ? 5 : n === 'saturn' ? 4.4 : 3, c); if (n === 'saturn') line(g, [[q[0] - 8, q[1] + 2], [q[0] + 8, q[1] - 2]], c); text(g, n[0].toUpperCase() + n.slice(1), q[0], q[1] - 8, 8, c); });
  caption(g, H, 'Seen from above, today', 'directions true, distances squeezed to fit'); }],
['Jupiter and its moons', (g, o, t, H) => { ground(g, o, H, '#04040c', '#0b0a1c', '#141028'); for (let i = 0; i < 60; i++) dot(g, rnd(i) * 360, rnd(i + 500) * H, .5, '#cfd6ee', .35);
  const cy = H * .56, u = 174 / 27, ms = jupiterMoons(o.date), put = m => { const x = 180 + m.x * u, y = cy - m.y * u; dot(g, x, y, m.name === 'Ganymede' ? 2.8 : 2.2, '#efe6d2'); };
  ms.filter(m => !m.near).forEach(put); g.save(); g.beginPath(); g.ellipse(180, cy, u * 2.6, u * 2.6 * .935, 0, 0, 7); g.clip();
  ['#d9c3a0', '#b98a64', '#eadbc0', '#a87450', '#efe2c8', '#b48660', '#d3bb98'].forEach((c, i) => { g.fillStyle = c; g.fillRect(150, cy - 2.6 * u + i * 5.2 * u / 7, 60, 5.2 * u / 7 + .5); }); g.restore();
  // the planet is drawn larger than the moons' distances would have it, so they are hidden by its true size
  ms.filter(m => m.near).forEach(put);
  ms.forEach((m, i) => { const x = 180 + m.x * u, up = i % 2 ? 1 : -1; line(g, [[x, cy + up * 24], [x, cy + up * (34 + i * 9)]], 'rgba(150,160,210,.35)'); text(g, m.name, x, cy + up * (44 + i * 9) + 3, 9, '#c8cde0'); });
  const h = horizon(planet('jupiter', o.date), o.date, o.place); caption(g, H, h.alt > 0 ? `Jupiter is ${Math.round(h.alt)}° up in the ${points(h.az)}` : 'Jupiter is below your horizon now', 'moons as binoculars show them, west on the right'); }],
['Saturn today', (g, o, t, H) => { ground(g, o, H, '#05040c', '#0e0b1a', '#1a1326'); for (let i = 0; i < 60; i++) dot(g, rnd(i) * 360, rnd(i + 500) * H, .5, '#cfd6ee', .25 + .2 * Math.sin(t * .7 + i));
  const B = ringTilt(o.date), cy = H * .58, R = 62, k = Math.abs(sin(B)); g.save(); g.translate(180, cy); g.rotate(-.11);
  const ring = (from, to) => { for (const [a, b, c] of [[1.24, 1.52, '#8d7d62'], [1.53, 1.94, '#e6d3a4'], [2.03, 2.27, '#c9b488']]) { g.strokeStyle = c; g.lineWidth = (b - a) * R * Math.max(k, .12); g.beginPath(); for (let i = 0; i <= 64; i++) { const v = from + (to - from) * i / 64, m = (a + b) / 2 * R; g[i ? 'lineTo' : 'moveTo'](m * Math.cos(v), m * Math.sin(v) * k); } g.stroke(); } };
  const front = B >= 0 ? [0, Math.PI] : [Math.PI, 2 * Math.PI], back = B >= 0 ? [Math.PI, 2 * Math.PI] : [0, Math.PI];
  ring(...back); const s = g.createLinearGradient(-R, -R, R, R); s.addColorStop(0, '#f6e2b0'); s.addColorStop(1, '#8a6a40'); g.fillStyle = s; g.beginPath(); g.ellipse(0, 0, R, R * .902, 0, 0, 7); g.fill(); ring(...front); g.restore();
  const p = planet('saturn', o.date), h = horizon(p, o.date, o.place); caption(g, H, `Rings tipped ${Math.abs(B).toFixed(1)}°`, `${(p.dist * 149.6).toFixed(0)} million km · ${h.alt > 0 ? Math.round(h.alt) + '° up in the ' + points(h.az) : 'below your horizon'}`); }],
['Highest constellation', (g, o, t, H) => { ground(g, o, H); let best = null; for (const [n, ls] of Object.entries(CONS)) { const ids = [...new Set(ls.flat())], hs = ids.map(i => skyPlace(BY[i], o)); const v = hs.reduce((a, h) => [a[0] + cos(h.alt) * cos(h.az), a[1] + cos(h.alt) * sin(h.az), a[2] + sin(h.alt)], [0, 0, 0]); const up = asin(v[2] / Math.hypot(...v)); if (!best || up > best.up) best = { n, ls, ids, hs, up, az: atan2(v[1], v[0]) }; }
  const f = best.up, a0 = best.az, xy = h => { const d = h.az - a0, c = sin(f) * sin(h.alt) + cos(f) * cos(h.alt) * cos(d); return [cos(h.alt) * sin(d) / c, (cos(f) * sin(h.alt) - sin(f) * cos(h.alt) * cos(d)) / c]; };
  const q = best.hs.map(xy), k = 140 / Math.max(...q.map(p => Math.max(Math.abs(p[0]), Math.abs(p[1]) * .7))), cy = H * .60, at = Object.fromEntries(best.ids.map((i, n) => [i, [180 + q[n][0] * k, cy - q[n][1] * k]]));
  for (const l of best.ls) line(g, l.map(i => at[i]), 'rgba(160,180,235,.45)', 1); best.ids.forEach((i, n) => { const s = BY[i], r = Math.max(2, 6.5 - 1.3 * s.mag); if (!o.oled) dot(g, ...at[i], r * 3, TINT[s.c], .09); dot(g, ...at[i], r, TINT[s.c], .9 + .1 * Math.sin(t * 1.7 + n)); if (NAMED[i]) text(g, NAMED[i], at[i][0], at[i][1] + r + 12, 10, '#c8cde0'); });
  caption(g, H, best.n, `highest of ${Object.keys(CONS).length} figures, ${Math.round(best.up)}° up, turned as you see it`); }],
['Star trails', (g, o, t, H) => { ground(g, o, H, '#03040c', '#0a1028', '#182046'); const north = o.place.lat >= 0, c = north ? 0 : 180, f0 = Math.max(25, Math.abs(o.place.lat));
  const p = (alt, az) => { const d = az - c, z = sin(f0) * sin(alt) + cos(f0) * cos(alt) * cos(d); if (alt < -2 || z < -.2) return null; const k = 330 / (1 + z); return [180 + k * cos(alt) * sin(d), H * .60 - k * (cos(f0) * sin(alt) - sin(f0) * cos(alt) * cos(d))]; };
  g.save(); g.beginPath(); g.rect(0, H * .27, 360, H * .73); g.clip();   // nothing crosses the clock
  STARS.forEach((s, i) => { const q = precess(s.ra, s.dec, o.date); let last = null; for (let k = 16; k >= 0; k--) { const h = horizon(q, new Date(o.date - k * 7.5e6 / 16 * 2), o.place), at = p(h.alt, h.az); if (at && last) { g.globalAlpha = (16 - k) / 22; line(g, [last, at], TINT[s.c], Math.max(.5, 1.8 - .4 * s.mag)); g.globalAlpha = 1; } last = at; } if (last) star(g, ...last, s, t, i); });
  g.restore(); const pole = p(Math.abs(o.place.lat), c); if (pole) { dot(g, ...pole, 2, '#ffcf5a'); text(g, 'the pole', pole[0], pole[1] - 8, 9, '#ffe2a0'); } g.fillStyle = o.oled ? '#000' : '#05060d'; g.fillRect(0, H * .93, 360, H * .07);
  caption(g, H, `Looking ${north ? 'north' : 'south'}, the last four hours`, `the pole stands ${Math.abs(o.place.lat).toFixed(0)}° up, as your latitude says`); }],
['The Milky Way', (g, o, t, H) => { ground(g, o, H, '#030309', '#0a0a1a', '#141228'); if (!o.band) { o.band = []; for (let i = 0; i < 2600; i++) { const core = i % 3 === 0, l = core ? (rnd(i) - .5) * 80 : rnd(i) * 360, b = (rnd(i + 1) + rnd(i + 2) + rnd(i + 3) - 1.5) * (core ? 12 : 9) - (l > 10 && l < 75 && rnd(i + 4) > .4 ? 0 : 0);
      const gp = 27.128, d = asin(sin(b) * sin(gp) + cos(b) * cos(gp) * cos(122.932 - l)), ra = 192.859 + atan2(cos(b) * sin(122.932 - l), sin(b) * cos(gp) - cos(b) * sin(gp) * cos(122.932 - l));
      const rift = Math.abs(l > 180 ? l - 360 : l) < 70 && Math.abs(b - 1.5) < 2.2; if (!rift || rnd(i + 7) > .7) o.band.push({ ra: norm(ra), dec: d, w: core ? 1 : .6, n: i }); } }
  const R = 172, cy = H * .62, p = whole(180, cy, R); g.strokeStyle = 'rgba(140,160,220,.25)'; g.beginPath(); g.arc(180, cy, R, 0, 7); g.stroke();
  for (const s of o.band) { const h = horizon(s, o.date, o.place), q = p(h.alt, h.az); if (!q) continue; if (s.n % 9 === 0 && !o.oled) dot(g, ...q, 9, '#8a7ac0', .035); dot(g, ...q, .5 + rnd(s.n + 5) * .7, rnd(s.n + 6) > .7 ? '#ffe8c8' : '#cdd4f4', (.25 + .45 * rnd(s.n)) * s.w + .05 * Math.sin(t + s.n)); }
  STARS.forEach((s, i) => { if (s.mag > 2.2) return; const h = skyPlace(s, o), q = p(h.alt, h.az); if (q) { star(g, ...q, s, t, i); if (NAMED[s.id]) text(g, NAMED[s.id], q[0], q[1] + 11, 8); } });
  text(g, 'N', 180, cy - R - 6); text(g, 'S', 180, cy + R + 14); text(g, 'E', 4, cy + 3); text(g, 'W', 356, cy + 3); caption(g, H, 'Where the Milky Way lies now', 'its place is true; how bright it looks is painted'); }],
['Meteor watch', (g, o, t, H) => { ground(g, o, H); const c = o.date, md = (c.getMonth() + 1) * 100 + c.getDate();
  const on = SHOWERS.filter(([, a, b]) => a <= b ? md >= a && md <= b : md >= a || md <= b)[0], next = SHOWERS.map(s => ({ s, d: ((s[1] - md + 1231) % 1231) })).sort((a, b) => a.d - b.d)[0].s;
  const s = on || next, h = horizon(precess(s[4], s[5], o.date), o.date, o.place), centre = h.az, p = panorama(centre, H, 200); sky(g, o, t, p, false);
  const rx = 180, ry = H * .93 - Math.max(h.alt, -10) / 90 * H * .63;
  if (on && h.alt > 0) for (let i = 0; i < Math.ceil(s[6] / 16); i++) { const every = 3 + rnd(i) * 5, u = ((t + rnd(i + 3) * every) % every) / .9; if (u > 1) continue; const a = rnd(i + Math.floor((t + rnd(i + 3) * every) / every) * 31) * 6.283, d0 = 24 + 110 * rnd(i + 8), x = d => [rx + Math.cos(a) * d, ry + Math.sin(a) * d]; const q = x(d0 + 80 * u); if (q[1] > H * .29 && q[1] < H * .92) { g.globalAlpha = 1 - u; line(g, [x(d0 + 80 * Math.max(0, u - .35)), q], '#fff6e0', 1.5); g.globalAlpha = 1; } }
  if (h.alt > 0) { g.strokeStyle = '#ffcf5a'; g.beginPath(); g.arc(rx, ry, 7, 0, 7); g.stroke(); } skyline(g, o, H, centre, 200);
  const day = v => new Date(2001, Math.floor(v / 100) - 1, v % 100).toLocaleDateString([], { day: 'numeric', month: 'short' });
  caption(g, H, on ? `${s[0]} are active, best about ${day(s[3])}` : `Next: ${s[0]} from ${day(s[1])}`, h.alt > 0 ? `they fly out of the ring, ${points(h.az)} · streaks show where, not how many` : 'their starting point is below your horizon now'); }] ];

// ---- the page
if (typeof document !== 'undefined') {
  const $ = i => document.getElementById(i), q = new URLSearchParams(location.search), kept = JSON.parse(localStorage.getItem('cosmos') || '{}');
  const place = { lat: +(q.get('lat') ?? kept.lat ?? 51.48), lon: +(q.get('lon') ?? kept.lon ?? 0) }; $('lat').value = place.lat; $('lon').value = place.lon; $('oled').checked = q.has('oled') || !!kept.oled;
  const save = () => { place.lat = Math.max(-89.9, Math.min(89.9, +$('lat').value || 0)); place.lon = +$('lon').value || 0; localStorage.setItem('cosmos', JSON.stringify({ ...place, oled: $('oled').checked })); };
  ['lat', 'lon', 'oled'].forEach(i => $(i).onchange = save);
  $('here').onclick = () => navigator.geolocation.getCurrentPosition(p => { $('lat').value = p.coords.latitude.toFixed(2); $('lon').value = p.coords.longitude.toFixed(2); save(); $('note').textContent = 'Using your place. It stays on this device.'; }, () => $('note').textContent = 'The browser did not give a place. Type it in instead.');
  let began = Date.now(), from = q.has('at') ? Date.parse(q.get('at')) : Date.now(); $('speed').onchange = () => { from = Date.now(); began = Date.now(); };
  const now = () => new Date(q.has('at') ? from : $('speed').value === '1' ? Date.now() : from + (Date.now() - began) * $('speed').value);
  const tiles = SCENES.map(([name, draw], i) => { const f = document.createElement('figure'), c = document.createElement('canvas'), cap = document.createElement('figcaption'); cap.textContent = `${i + 1}. ${name}`; f.append(c, cap); $('grid').append(f); c.onclick = () => { open = tiles[i]; $('full').style.display = 'flex'; }; return { c, draw, keep: {} }; });
  let open = null; $('full').onclick = () => { $('full').style.display = 'none'; open = null; };
  function paint(c, tile, H, t) { const r = c.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight || !r.width) return; const w = Math.round(r.width * devicePixelRatio); if (c.width !== w) { c.width = w; c.height = Math.round(w * H / 360); }
    const g = c.getContext('2d'); g.setTransform(w / 360, 0, 0, w / 360, 0, 0); const o = tile.keep; o.date = now(); o.place = place; o.oled = $('oled').checked; tile.draw(g, o, t, H);
    text(g, o.date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }), 180, H * .14, 68, '#fff'); text(g, o.date.toLocaleDateString([], { weekday: 'long', day: 'numeric', month: 'long' }), 180, H * .185, 15, '#e4e6f0'); }
  const frame = () => { const t = performance.now() / 1000, H = 780; if (open) paint($('full').firstChild, open, H, t); else tiles.forEach(x => paint(x.c, x, H, t)); };
  frame(); if (!q.has('at')) setInterval(frame, 100); else setTimeout(frame, 300);
}
