// One drawing for each app, made of layers. A layer says its role, not its color: a body, b second body, c accent, w light, d deep, s soft tone of the body.
// A look gives the roles their colors, so one drawing serves every look.
const gear = (n, R, r, cx, cy) => { let p = ''; for (let i = 0; i < n; i++) { const t = i * 2 * Math.PI / n, w = Math.PI / n; [[r, -.98], [R, -.56], [R, .56], [r, .98]].forEach(([q, k], j) => { p += (i + j ? 'L' : 'M') + (cx + q * Math.sin(t + k * w)).toFixed(1) + ' ' + (cy - q * Math.cos(t + k * w)).toFixed(1) }) } return p + 'Z' };
const star = (cx, cy, R, r = R * .5) => { let p = ''; for (let i = 0; i < 10; i++) { const q = i % 2 ? r : R, t = i * Math.PI / 5; p += (i ? 'L' : 'M') + (cx + q * Math.sin(t)).toFixed(1) + ' ' + (cy - q * Math.cos(t)).toFixed(1) } return p + 'Z' };
const P = (r, d, x = '') => `<path fill="@${r}" d="${d}" ${x}/>`, R = (r, x, y, w, h, q, m = '') => `<rect fill="@${r}" x="${x}" y="${y}" width="${w}" height="${h}" rx="${q}" ${m}/>`, C = (r, x, y, q, m = '') => `<circle fill="@${r}" cx="${x}" cy="${y}" r="${q}" ${m}/>`, U = s => `<g class="up">${s}</g>`;
const L = (r, d, w, m = '') => `<path d="${d}" fill="none" stroke="@${r}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${m}/>`;
const K = d => `<defs><clipPath id="pl"><path d="${d}"/></clipPath></defs>`, IN = s => `<g clip-path="url(#pl)">${s}</g>`;
const ICONS = {
  Phone: [['#3BE58B', '#0FA968'], ['#0E8F62', '#0A6B52'], ['#FFD84D', '#FFB21E'],
    L('c', 'M62 26a22 22 0 0 1 21 21M63 10a37 37 0 0 1 36 36', 8) + `<g transform="rotate(-135 50 58)">${U(P('a', 'M4 62C4 34 26 24 50 24s46 10 46 38v6c0 5-4 8-8 8H72c-5 0-8-3-8-8v-9c-9-4-19-4-28 0v9c0 5-3 8-8 8H12c-4 0-8-3-8-8z')) + P('b', 'M4 60h32v8c0 5-3 8-8 8H12c-4 0-8-3-8-8zM64 60h32v8c0 5-4 8-8 8H72c-5 0-8-3-8-8z')}</g>`],
  Messages: [['#5B8CFF', '#2F55F5'], ['#8FE3FF', '#38B6F2'], ['#FFD84D', '#FFA62B'],
    P('b', 'M46 10h38c11 0 18 7 18 18v24c0 11-7 18-18 18H46c-11 0-18-7-18-18V28c0-11 7-18 18-18z') + U(P('a', 'M24 32h42c11 0 18 7 18 18v24c0 11-7 18-18 18H42L24 104V92C13 92 6 85 6 74V50c0-11 7-18 18-18z')) + C('w', 28, 62, 6) + C('w', 45, 62, 6) + C('c', 62, 62, 6)],
  Mail: [['#FF7A59', '#F0433A'], ['#C92A3A', '#A51D3B'], ['#FFD15C', '#FFAE2B'],
    P('b', 'M6 44L54 10l48 34v46c0 6-4 10-10 10H16c-6 0-10-4-10-10z') + U(R('w', 18, 18, 72, 62, 7)) + L('s', 'M32 34h32M32 46h44', 6) + U(P('a', 'M6 46l48 32 48-32v44c0 6-4 10-10 10H16c-6 0-10-4-10-10z')) + P('b', 'M9 97l38-31c4-3 10-3 14 0l38 31c-2 2-4 3-7 3H16c-3 0-5-1-7-3z', 'opacity=".55"') + U(C('c', 88, 22, 13))],
  Camera: [['#FFB340', '#F47B20'], ['#8A3B1E', '#5E2418'], ['#7CF0FF', '#22B7E8'],
    P('b', 'M36 16h32c4 0 6 2 8 5l5 9H23l5-9c2-3 4-5 8-5z') + R('b', 12, 22, 14, 12, 4) + U(R('a', 4, 27, 100, 66, 16)) + R('b', 4, 70, 100, 9, 0, 'opacity=".28"') + U(C('w', 54, 60, 28)) + C('d', 54, 60, 21) + C('c', 54, 60, 12) + C('w', 48, 54, 4.5) + C('w', 90, 40, 5)],
  Photos: [['#6FD0FF', '#3B7DFF'], ['#FF8FB8', '#EE4C8B'], ['#FFD84D', '#FF9E2C'],
    R('b', 22, 8, 74, 78, 12, 'transform="rotate(10 59 47)"') + U(R('w', 8, 20, 82, 82, 12)) + K('M23 28h52a7 7 0 0 1 7 7v42a7 7 0 0 1-7 7H23a7 7 0 0 1-7-7V35a7 7 0 0 1 7-7z') + R('a', 16, 28, 66, 56, 7) + C('c', 64, 45, 9) + IN(P('d', 'M16 77l20-25c2-3 6-3 8 0l22 32H23c-4 0-7-3-7-7z', 'opacity=".85"') + P('g', 'M44 84l15-18c2-3 6-3 8 0l20 22v4H44z'))],
  Maps: [['#58E08C', '#1FB573'], ['#2A9FE8', '#1C6FD6'], ['#FF5A5F', '#E0263F'],
    U(P('a', 'M6 34l32-12v66L6 100z') + P('b', 'M38 22l32 12v66L38 88z') + P('a', 'M70 34l32-12v66l-32 12z')) + L('w', 'M10 78c20-14 24 8 42-4s16-22 46-26', 6, 'opacity=".9"') + U(P('c', 'M70 4c14 0 25 11 25 24 0 16-19 31-25 40-6-9-25-24-25-40C45 15 56 4 70 4z')) + C('w', 70, 28, 9)],
  Calendar: [['#FF5C6C', '#E32B4F'], ['#A5183F', '#7D1138'], ['#FF5C6C', '#E32B4F'],
    U(R('w', 8, 16, 92, 84, 16)) + P('a', 'M24 16h60c9 0 16 7 16 16v14H8V32c0-9 7-16 16-16z') + U(R('d', 28, 6, 10, 22, 5) + R('d', 70, 6, 10, 22, 5)) + [[26, 60], [45, 60], [64, 60], [82, 60], [26, 76], [45, 76], [82, 76], [26, 90], [45, 90]].map(q => C('s', ...q, 4.5)).join('') + U(C('c', 64, 77, 11))],
  Clock: [['#7B6CFF', '#4B36E0'], ['#FFC24B', '#FF8A1F'], ['#FF5A6E', '#E8284E'],
    P('b', 'M12 30a19 19 0 0 1 28-21zM96 30A19 19 0 0 0 68 9z') + L('d', 'M26 90l-8 11M82 90l8 11', 9) + U(C('a', 54, 56, 44)) + C('w', 54, 56, 33) + P('b', 'M54 56V23a33 33 0 0 1 29 17z', 'opacity=".9"') + L('d', 'M54 56V32M54 56l18-10', 7) + C('c', 54, 56, 6)],
  Music: [['#FF6BD6', '#A12BF0'], ['#5B1BB8', '#3C1090'], ['#FFD84D', '#FF9E2C'],
    C('d', 68, 54, 36) + `<g fill="none" stroke="#fff" opacity=".16" stroke-width="2"><circle cx="68" cy="54" r="30"/><circle cx="68" cy="54" r="24"/></g>` + C('c', 68, 54, 12) + U(R('a', 4, 14, 72, 80, 12)) + P('b', 'M4 74c22-20 44 14 72-10v18c0 7-5 12-12 12H16c-7 0-12-5-12-12z', 'opacity=".45"') + U(P('w', 'M32 36l30-7v37a10 9 0 1 1-7-9V42l-16 4v26a10 9 0 1 1-7-9z'))],
  Video: [['#FF4F7B', '#D81F5F'], ['#2B2350', '#17122F'], ['#FFD84D', '#FFA62B'],
    U(R('a', 6, 42, 96, 58, 12)) + `<g transform="rotate(-13 10 40)">${U(R('w', 7, 21, 95, 19, 5)) + P('b', 'M16 21h15L20 40H7v-3zM48 21h16L53 40H37zM81 21h16L86 40H70z')}</g>` + C('b', 13, 41, 4) + U(P('w', 'M44 57c0-4 4-6 7-4l22 14c3 2 3 6 0 8L51 89c-3 2-7 0-7-4z'))],
  Browser: [['#45D6FF', '#2166F3'], ['#7DF0C0', '#25C08A'], ['#FFC94A', '#FF7F2A'],
    `<defs><clipPath id="pl"><circle cx="54" cy="54" r="35"/></clipPath></defs>` + `<g transform="rotate(-22 54 54)">` + L('c', 'M4 54a50 15 0 0 1 100 0', 9) + `</g>` + U(C('a', 54, 54, 35)) + `<g clip-path="url(#pl)">` + P('b', 'M20 34c14-6 18 6 30 2s6-16 20-18l-6-4H30zM50 88c-2-14 14-10 18-20s14-8 24-6v26z') + `</g>` + `<g transform="rotate(-22 54 54)">` + U(L('c', 'M4 54a50 15 0 0 0 100 0', 9)) + `</g>` + C('w', 41, 38, 6, 'opacity=".75"')],
  Files: [['#FFCB45', '#FF9A1F'], ['#E57A12', '#C65A0C'], ['#4F8DFF', '#2F5FEF'],
    P('b', 'M16 16h24c4 0 7 2 9 5l5 7h38c6 0 10 4 10 10v30H6V26c0-6 4-10 10-10z') + U(R('w', 16, 26, 72, 54, 6, 'transform="rotate(-4 52 53)"')) + L('c', 'M28 42l30-2', 6) + U(P('a', 'M12 48h84c6 0 10 5 9 11l-6 32c-1 5-5 9-10 9H19c-5 0-9-4-10-9L3 59c-1-6 3-11 9-11z')) + R('w', 38, 66, 32, 8, 4, 'opacity=".85"')],
  Weather: [['#4FA8FF', '#2B6BEF'], ['#9CD6FF', '#5AA9FF'], ['#FFD84D', '#FF9A1F'],
    [0, 45, 90, 135, 180, 225, 270, 315].map(t => R('c', 60.5, 2, 7, 12, 3.5, `transform="rotate(${t} 64 40)"`)).join('') + C('c', 64, 40, 21) + K('M30 86a21 21 0 0 1-3-42 28 28 0 0 1 53 5 19 19 0 0 1 2 37z') + U(P('w', 'M30 86a21 21 0 0 1-3-42 28 28 0 0 1 53 5 19 19 0 0 1 2 37z')) + IN(P('b', 'M0 74c22 8 66 6 108-10v30H0z', 'opacity=".45"')) + L('a', 'M32 94l-3 8M54 94l-3 8M76 94l-3 8', 7)],
  Settings: [['#8C9BB8', '#566382'], ['#36425F', '#232C46'], ['#5CE1FF', '#1FA4F0'],
    U(P('a', gear(8, 50, 37, 54, 54), 'stroke="@a" stroke-width="6" stroke-linejoin="round"')) + C('b', 54, 54, 28) + U(C('c', 54, 54, 17)) + C('w', 54, 54, 7)],
  Store: [['#2EE0B5', '#0EA58C'], ['#0B7A72', '#075A5C'], ['#FFD84D', '#FFA62B'],
    L('b', 'M34 40V28a20 20 0 0 1 40 0v12', 8) + U(P('a', 'M16 34h76c4 0 7 3 8 7l5 50c1 5-3 9-8 9H11c-5 0-9-4-8-9l5-50c1-4 4-7 8-7z')) + P('b', 'M5 78h98l2 13c1 5-3 9-8 9H11c-5 0-9-4-8-9z', 'opacity=".5"') + U(P('c', star(54, 66, 21, 10.5), 'stroke="@c" stroke-width="5" stroke-linejoin="round"'))],
  Notes: [['#FFE066', '#FFC021'], ['#E8930C', '#C97408'], ['#FF6A5A', '#E63B4A'],
    R('b', 14, 14, 78, 88, 12) + U(P('a', 'M20 8h68c7 0 12 5 12 12v48L74 94H20c-7 0-12-5-12-12V20C8 13 13 8 20 8z')) + P('w', 'M100 68H84c-6 0-10 4-10 10v16z') + L('b', 'M24 30h52M24 46h38M24 62h26', 6) + `<g transform="rotate(38 78 52)">${U(R('c', 71, 6, 15, 64, 3) + P('w', 'M71 70h15l-7.500 17z') + R('d', 71, 10, 15, 7, 0)) + P('d', 'M76 81h5l-2.500 6z')}</g>`],
  Calculator: [['#4A5578', '#2C3452'], ['#9BF2C4', '#4FD69A'], ['#FF9A3D', '#F4661B'],
    U(R('a', 10, 3, 88, 102, 18)) + R('b', 20, 13, 68, 22, 7) + R('d', 60, 19, 20, 10, 3) + [[20, 42], [44, 42], [20, 63], [44, 63], [20, 84], [44, 84]].map(([x, y]) => U(R('w', x, y, 20, 16, 5))).join('') + U(R('c', 68, 42, 20, 16, 5) + R('c', 68, 63, 20, 37, 5))],
  Games: [['#9A6BFF', '#5A2BE0'], ['#3B1A9E', '#28107A'], ['#FFD84D', '#FF9E2C'],
    R('b', 22, 20, 18, 14, 6) + R('b', 68, 20, 18, 14, 6) + U(P('a', 'M30 27h48c13 0 20 9 22 22l5 30c2 16-15 21-24 9l-8-11H35l-8 11C18 100 1 95 3 79l5-30c2-13 9-22 22-22z')) + U(P('w', 'M27 40h9v9h9v9h-9v9h-9v-9h-9v-9h9z')) + U(C('c', 78, 43, 7) + C('e', 90, 55, 7) + C('g', 66, 55, 7) + C('w', 78, 67, 7))],
  Health: [['#FF6B81', '#E5214E'], ['#A80F45', '#84083B'], ['#FFD0D8', '#FF9FB2'],
    U(P('a', 'M54 100C22 78 5 60 5 38 5 20 18 9 32 9c10 0 18 5 22 13 4-8 12-13 22-13 14 0 27 11 27 29 0 22-17 40-49 62z')) + K('M54 100C22 78 5 60 5 38 5 20 18 9 32 9c10 0 18 5 22 13 4-8 12-13 22-13 14 0 27 11 27 29 0 22-17 40-49 62z') + IN(P('b', 'M0 44c22 22 70 30 108-4v64H0z', 'opacity=".45"')) + U(L('w', 'M10 54h22l9-17 14 32 10-22 5 7h28', 7))],
  Contacts: [['#38C6F4', '#1C7FE0'], ['#134E9E', '#0D3676'], ['#FFC79A', '#F7A26B'],
    R('e', 86, 22, 16, 18, 5) + R('c', 86, 45, 16, 18, 5) + R('g', 86, 68, 16, 18, 5) + U(R('a', 8, 6, 86, 96, 16)) + P('b', 'M24 6h4v96h-4C15 102 8 95 8 86V22C8 13 15 6 24 6z') + U(C('w', 61, 42, 15)) + U(P('w', 'M35 84c0-15 11-23 26-23s26 8 26 23c0 3-2 5-5 5H40c-3 0-5-2-5-5z'))]
};
const PLATE = { Travel: ['#FF7F5C', '#E2433A'], Notes: ['#FFB52B', '#EE7F0B'], Files: ['#FFA928', '#EC7410'], Calculator: ['#55628A', '#252C48'], Flights: ['#3E8BFF', '#1E54DE'], Drawing: ['#FF8A4C', '#E2502A'], Coffee: ['#2EBF91', '#128A6B'], Passwords: ['#FFA928', '#E8730C'], Flashlight: ['#FFA928', '#E8730C'], Radio: ['#D98A45', '#A9571F'], Sleep: ['#5B6BE0', '#2B2F92'] };   // tiles that need more depth than the drawing
// Where white is the main thing and not a detail, the glossy look needs other parts: p the tile, W white, h half of it
const LIGHTBLUE = ['#D4EBFF', '#9CCBFF'], GLOSS = {
  Travel: (p, W, h) => ({ b: p, d: W, w: W, f: p }),
  Weather: (p, W, h) => ({ w: W, a: LIGHTBLUE, b: h }), Photos: (p, W, h) => ({ w: W, a: LIGHTBLUE, b: h, d: p, g: p }),
Mail: (p, W, h) => ({ w: h, s: p }), Calendar: (p, W, h) => ({ w: W, a: h, s: p, d: W, e: p, c: p }), Fitness: (p, W, h) => ({ s: h, w: p, d: h }), Shopping: (p, W, h) => ({ d: W }), Car: (p, W, h) => ({ d: h }), Security: (p, W, h) => ({ b: W, a: p, w: W }), Plants: (p, W, h) => ({ a: W, b: h }), Coffee: (p, W, h) => ({ c: p, b: h, s: h }), Recipes: (p, W, h) => ({ w: h, b: W, a: W }), Drawing: (p, W, h) => ({ e: p, g: p, b2: p, c: p, b: ['#FFE9A8', '#FFD25A'] }), Scanner: (p, W, h) => ({ w: h, s: p }), Calm: (p, W, h) => ({ c: W, b: h, a: W, w: p }),
  Sleep: (p, W, h) => ({ b: ['#FFFFFF24', '#FFFFFF14'], a: ['#FFE48A', '#FFC94A'], w: W }), Sports: (p, W, h) => ({ b: p, w: p }), Tasks: (p, W, h) => ({ a: W, w: W, s: p, c: p, b: W }), Compass: (p, W, h) => ({ b: W, w: h, a: p, d: p }),
  Bank: (p, W, h) => ({ w: h, c: p }), News: (p, W, h) => ({ w: W, a: p, s: p, b: h }), Flights: (p, W, h) => ({ b: ['#FFFFFF30', '#FFFFFF20'] }) };
// ---- Contrast by measure
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), hex = v => '#' + v.map(x => Math.round(Math.max(0, Math.min(255, x))).toString(16).padStart(2, '0')).join('');
const lum = h => rgb(h).map(x => (x /= 255) <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4).reduce((s, x, i) => s + x * [.2126, .7152, .0722][i], 0), ratio = (a, b) => { a = lum(a); b = lum(b); return (Math.max(a, b) + .05) / (Math.min(a, b) + .05) };
const mix = (h, to, k) => hex(rgb(h).map((x, i) => x + (rgb(to)[i] - x) * k)), until = (h, to, ok) => { let k = 0; while (k < .9 && !ok(mix(h, to, k))) k += .02; return mix(h, to, k) };
// Brighter, but it keeps its color: with white mixed in, navy turns to gray
const brighter = h => { let [r, g, b] = rgb(h).map(x => x / 255), M = Math.max(r, g, b), m = Math.min(r, g, b), l = (M + m) / 2, d = M - m, s = d ? d / (1 - Math.abs(2 * l - 1)) : 0, H = !d ? 0 : M == r ? ((g - b) / d + 6) % 6 : M == g ? (b - r) / d + 2 : (r - g) / d + 4, out = h;
  while (ratio(out, '#22263A') < 3 && l < .95) { l += .01; const c = (1 - Math.abs(2 * l - 1)) * s, x = c * (1 - Math.abs(H % 2 - 1)), q = l - c / 2; out = hex([[c, x, 0], [x, c, 0], [0, c, x], [0, x, c], [x, 0, c], [c, 0, x]][Math.floor(H) % 6].map(v => (v + q) * 255)) } return out };
const NIGHT = ['#2C3047', '#171A2A'], onNight = h => h.length > 7 ? h : brighter(h), forWhite = (h, least = 3.5) => until(h, '#1A0820', x => ratio(x, '#FFFFFF') >= least);
let nr = 0;
const SQ = 'M54 2C94 2 106 14 106 54S94 106 54 106 2 94 2 54 14 2 54 2Z';
const DEEP = ['Flashlight', 'Plants', 'Phone', 'Notes', 'Passwords', 'Files'];   // much half white or yellow on them
const tile = n => (PLATE[n] || ICONS[n]?.[0]).map(h => forWhite(h, DEEP.includes(n) ? 4.5 : 3.5));
// In one color, an accent on white has to be the deep one
const DEEPER = ['Calendar', 'Tasks', 'Podcasts', 'Compass', 'Meetings', 'Coffee'];
const RIM = { light: { width: .9, color: '#14182E', opacity: .7 }, middle: { width: 1.1, color: '#0B0E1E', opacity: 1 }, dark: { width: .75, color: '#DDE4F5', opacity: .85 } }, RIM_TONE = { ...RIM, light: { ...RIM.light, opacity: .85 } }, ground = d => d === true || d === 1 ? 'dark' : d || 'light';
// The rim of a drawing without a tile: thin and dark on a light wallpaper, stronger on a middle one, light on a dark one. So it is seen everywhere.
const rim = (k, dark, RIM) => `<filter id="${k}r" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="${RIM[ground(dark)].width * 1.2}"/><feComponentTransfer result="s"><feFuncA type="linear" slope="4" intercept="-.31"/></feComponentTransfer><feFlood flood-color="${RIM[ground(dark)].color}" flood-opacity="${RIM[ground(dark)].opacity}"/><feComposite in2="s" operator="in"/><feComposite in="SourceGraphic"/></filter>`;
function colors(name, look, tone) {
  const [a, b, c] = ICONS[name];
  let col = { a, b, c, w: ['#FFFFFF', '#E6ECF7'], d: ['#2A2F4A', '#151930'], s: ['#C9D2E4', '#B4BFD6'], e: ['#FF6B7A', '#EA3557'], g: ['#5FE39A', '#1FB573'], f: ['#BDE6FF', '#6FAEE8'], b2: ['#FFD15C', '#FFA52B'], c2: ['#FFE1A8', '#FFC76B'] };
  if (look == 'night') { }
  if (look == 'gloss') {  col = { a: ['#FFFFFF', '#F2F5FF'], c: ['#FFFFFF', '#FFFFFF'], w: tile(name), d: [b[1], b[1]], s: tile(name), e: ['#fff', '#fff'], g: ['#fff', '#fff'], f: tile(name), b2: ['#FFE9A8', '#FFD25A'], c2: tile(name) }; col.b = ['#FFFFFFDC', '#FFFFFFC4']; col.c = ['#FFE9A8', '#FFD25A']; Object.assign(col, (GLOSS[name] || (() => ({})))(tile(name), ['#FFFFFF', '#F2F5FF'], ['#FFFFFFE4', '#FFFFFFD0'])); }
  if (look == 'tone') { const t = tone; col = { a: [t[1], t[2]], b: [t[3], t[3]], c: [t[0], t[0]], w: [t[0], t[0]], d: [t[4], t[4]], s: [t[2], t[2]], e: [t[1], t[1]], g: [t[2], t[2]], f: [t[0], t[0]], b2: [t[3], t[3]], c2: [t[1], t[1]] }; col.d = [t[5] || t[4], t[5] || t[4]]; if (DEEPER.includes(name)) col.c = [t[5] || t[3], t[5] || t[3]] }
  if (look == 'night') { col.d = ['#8E9ABF', '#66729A']; for (const r in col) col[r] = col[r].map(onNight) }
  return col
}
function icon(name, look, tone, bare, dark) {
  const [a, b, c, art] = ICONS[name], k = 'i' + nr++;
  const col = colors(name, look, tone), tiled = look == 'night' || look == 'gloss', scale = tiled ? 'translate(54 54) scale(.66) translate(-54 -54)' : '';
  const plate = !tiled ? '' : `<path d="${SQ}" fill="url(#${k}p)"/>` + (look == 'night' ? `<path d="${SQ}" fill="none" stroke="#fff" stroke-opacity=".10" stroke-width="1.5"/>` : `<path d="${SQ}" fill="url(#shine)"/>`);
  const p = look == 'night' ? NIGHT : tile(name);
  const g = (id, [x, y]) => `<linearGradient id="${k}${id}" x1=".2" y1="0" x2=".7" y2="1"><stop stop-color="${x}"/><stop offset="1" stop-color="${y}"/></linearGradient>`;
  const body = art.replace(/@(\w\d?)/g, (_, r) => `url(#${k}${r})`).replace(/pl(?=["')])/g, k + 'pl');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 116 118" class="${look}" style="--glow:${a[1]}"><defs>${Object.entries(col).map(([r, v]) => g(r, v)).join('')}${g('p', p)}${rim(k, dark, look == 'tone' ? RIM_TONE : RIM)}<clipPath id="${k}q"><path d="${SQ}"/></clipPath><linearGradient id="shine" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".07"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".10"/></linearGradient></defs>${bare ? '' : plate}<g transform="${scale}"><g ${look == 'loose' || look == 'tone' ? `filter="url(#${k}r)"` : ''}>${body}</g></g></svg>`
}
