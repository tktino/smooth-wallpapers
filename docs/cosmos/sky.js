/* Where things are in the sky, from the device's clock and a place. Nothing is sent anywhere.
   Methods: JPL's approximate planet elements (1800-2050), J. Meeus "Astronomical Algorithms" (Moon, Jupiter's moons, Saturn's rings). */
const RAD = Math.PI / 180, sin = d => Math.sin(d * RAD), cos = d => Math.cos(d * RAD), tan = d => Math.tan(d * RAD);
const asin = x => Math.asin(Math.max(-1, Math.min(1, x))) / RAD, atan2 = (y, x) => Math.atan2(y, x) / RAD, norm = d => ((d % 360) + 360) % 360;
const jd = date => date.getTime() / 86400000 + 2440587.5, cent = date => (jd(date) + 69 / 86400 - 2451545) / 36525;

const ELEMENTS = { // a, e, i, L, long. of perihelion, node — each with its change per century
  mercury: [.38709927,.00000037,.20563593,.00001906,7.00497902,-.00594749,252.2503235,149472.67411175,77.45779628,.16047689,48.33076593,-.12534081],
  venus:   [.72333566,.0000039,.00677672,-.00004107,3.39467605,-.0007889,181.9790995,58517.81538729,131.60246718,.00268329,76.67984255,-.27769418],
  earth:   [1.00000261,.00000562,.01671123,-.00004392,-.00001531,-.01294668,100.46457166,35999.37244981,102.93768193,.32327364,0,0],
  mars:    [1.52371034,.00001847,.0933941,.00007882,1.84969142,-.00813131,-4.55343205,19140.30268499,-23.94362959,.44441088,49.55953891,-.29257343],
  jupiter: [5.202887,-.00011607,.04838624,-.00013253,1.30439695,-.00183714,34.39644051,3034.74612775,14.72847983,.21252668,100.47390909,.20469106],
  saturn:  [9.53667594,-.0012506,.05386179,-.00050991,2.48599187,.00193609,49.95424423,1222.49362201,92.59887831,-.41897216,113.66242448,-.28867794],
  uranus:  [19.18916464,-.00196176,.04725744,-.00004397,.77263783,-.00242939,313.23810451,428.48202785,170.9542763,.40805281,74.01692503,.04240589],
  neptune: [30.06992276,.00026291,.00859048,.00005105,1.77004347,.00035372,-55.12002969,218.45945325,44.96476227,-.32241464,131.78422574,-.00508664] };

function helio(name, T) { const k = ELEMENTS[name], v = i => k[2 * i] + k[2 * i + 1] * T;
  const a = v(0), e = v(1), I = v(2), L = v(3), w = v(4), O = v(5), M = norm(L - w);
  let E = M; for (let n = 0; n < 8; n++) E += (M - (E - e / RAD * sin(E))) / (1 - e * cos(E));
  const x = a * (cos(E) - e), y = a * Math.sqrt(1 - e * e) * sin(E), p = w - O;
  return [(cos(p) * cos(O) - sin(p) * sin(O) * cos(I)) * x + (-sin(p) * cos(O) - cos(p) * sin(O) * cos(I)) * y,
          (cos(p) * sin(O) + sin(p) * cos(O) * cos(I)) * x + (-sin(p) * sin(O) + cos(p) * cos(O) * cos(I)) * y,
          sin(p) * sin(I) * x + cos(p) * sin(I) * y]; }

const obliquity = T => 23.439291 - .013004 * T;
function equatorial(lon, lat, T) { const e = obliquity(T);
  return { ra: norm(atan2(sin(lon) * cos(e) - tan(lat) * sin(e), cos(lon))), dec: asin(sin(lat) * cos(e) + cos(lat) * sin(e) * sin(lon)) }; }

function planet(name, date) { const T = cent(date), earth = helio('earth', T); let p, d, v;
  if (name === 'sun') { v = earth.map(x => -x); d = Math.hypot(...v); }
  else { let lt = 0; for (let n = 0; n < 2; n++) { p = helio(name, T - lt / 36525); v = p.map((x, i) => x - earth[i]); d = Math.hypot(...v); lt = d * .0057755; } }
  const lon = norm(atan2(v[1], v[0]) + 1.396971 * T - (name === 'sun' ? .00569 : 0)), lat = asin(v[2] / d);
  return { name, lon, lat, dist: d, sunDist: p ? Math.hypot(...p) : 0, earthSun: Math.hypot(...earth), ...equatorial(lon, lat, T) }; }

function moon(date) { const T = cent(date);
  const L = 218.3164477 + 481267.88123421 * T, D = 297.8501921 + 445267.1114034 * T, M = 357.5291092 + 35999.0502909 * T, m = 134.9633964 + 477198.8675055 * T, F = 93.272095 + 483202.0175233 * T;
  const lon = norm(L + 6.288774 * sin(m) + 1.274027 * sin(2*D - m) + .658314 * sin(2*D) + .213618 * sin(2*m) - .185116 * sin(M) - .114332 * sin(2*F) + .058793 * sin(2*D - 2*m) + .057066 * sin(2*D - M - m) + .053322 * sin(2*D + m) + .045758 * sin(2*D - M) - .040923 * sin(M - m) - .03472 * sin(D) - .030383 * sin(M + m) + .015327 * sin(2*D - 2*F) + .0048 * sin(119.75 + 131.849 * T));
  const lat = 5.128122 * sin(F) + .280602 * sin(m + F) + .277693 * sin(m - F) + .173237 * sin(2*D - F) + .055413 * sin(2*D - m + F) + .046271 * sin(2*D - m - F) + .032573 * sin(2*D + F);
  const dist = 385000.56 - 20905.355 * cos(m) - 3699.111 * cos(2*D - m) - 2955.968 * cos(2*D) - 569.925 * cos(2*m) + 246.158 * cos(2*D - 2*m) - 204.586 * cos(2*D - M) - 170.733 * cos(2*D + m);
  const sun = planet('sun', date), q = equatorial(lon, lat, T);
  const elong = Math.acos(cos(lat) * cos(lon - sun.lon)) / RAD, i = atan2(sun.dist * 149597870.7 * sin(elong), dist - sun.dist * 149597870.7 * cos(elong));
  const chi = atan2(cos(sun.dec) * sin(sun.ra - q.ra), sin(sun.dec) * cos(q.dec) - cos(sun.dec) * sin(q.dec) * cos(sun.ra - q.ra));
  return { name: 'moon', lon, lat, dist, ...q, lit: (1 + cos(i)) / 2, waxing: norm(lon - sun.lon) < 180, age: norm(lon - sun.lon) / 360 * 29.530589, limb: chi }; }

const sidereal = (date, lonE) => norm(280.46061837 + 360.98564736629 * (jd(date) - 2451545) + lonE);
/** Height above the horizon and compass direction (north 0, east 90). */
function horizon(body, date, place) { const H = sidereal(date, place.lon) - body.ra, f = place.lat, d = body.dec;
  let alt = asin(sin(f) * sin(d) + cos(f) * cos(d) * cos(H));
  const az = norm(atan2(-cos(d) * sin(H), sin(d) * cos(f) - cos(d) * cos(H) * sin(f)));
  if (body.name === 'moon') alt -= asin(6378.14 / body.dist) * cos(alt);          // seen from the ground, not Earth's middle
  return { alt, az, parallactic: atan2(sin(H), tan(f) * cos(d) - sin(d) * cos(H)) }; }

/** A star's place of today from its J2000 place. */
function precess(ra, dec, date) { const y = cent(date) * 100;
  return { ra: ra + (3.075 + 1.336 * sin(ra) * tan(dec)) * 15 / 3600 * y, dec: dec + 20.04 * cos(ra) / 3600 * y }; }

function jupiterMoons(date) { const d = jd(date) + 69 / 86400 - 2451545;
  const V = 172.74 + .00111588 * d, M = 357.529 + .9856003 * d, N = 20.02 + .0830853 * d + .329 * sin(V), J = 66.115 + .9025179 * d - .329 * sin(V);
  const A = 1.915 * sin(M) + .02 * sin(2*M), B = 5.555 * sin(N) + .168 * sin(2*N), K = J + A - B;
  const R = 1.00014 - .01671 * cos(M) - .00014 * cos(2*M), r = 5.20872 - .25208 * cos(N) - .00611 * cos(2*N);
  const D = Math.sqrt(r*r + R*R - 2*r*R*cos(K)), psi = asin(R / D * sin(K)), t = d - D / 173;
  const lambda = 34.35 + .083091 * d + .329 * sin(V) + B, DS = 3.12 * sin(lambda + 42.8), DE = DS - 2.22 * sin(psi) * cos(lambda + 22) - 1.3 * (r - D) / D * sin(lambda - 100.5);
  let u = [163.8069 + 203.4058646 * t, 358.414 + 101.2916335 * t, 5.7176 + 50.234518 * t, 224.8092 + 21.48798 * t].map(x => x + psi - B);
  const G = 331.18 + 50.310482 * t, H = 87.45 + 21.569231 * t, u12 = 2 * (u[0] - u[1]), u23 = 2 * (u[1] - u[2]);
  const dist = [5.9057 - .0244 * cos(u12), 9.3966 - .0882 * cos(u23), 14.9883 - .0216 * cos(G), 26.3627 - .1939 * cos(H)];
  u = [u[0] + .473 * sin(u12), u[1] + 1.065 * sin(u23), u[2] + .165 * sin(G), u[3] + .843 * sin(H)];
  return ['Io', 'Europa', 'Ganymede', 'Callisto'].map((name, i) => ({ name, x: dist[i] * sin(u[i]), y: -dist[i] * cos(u[i]) * sin(DE), near: cos(u[i]) > 0 })); }   // in Jupiter radii, x to the west

/** How far Saturn's rings are tipped towards us, in degrees. */
function ringTilt(date) { const T = cent(date), s = planet('saturn', date), i = 28.075216 - .012998 * T, O = 169.50847 + 1.394681 * T;
  return asin(sin(i) * cos(s.lat) * sin(s.lon - O) - cos(i) * sin(s.lat)); }

if (typeof module !== 'undefined') module.exports = { jd, planet, moon, horizon, precess, jupiterMoons, ringTilt, sidereal, helio, cent };
