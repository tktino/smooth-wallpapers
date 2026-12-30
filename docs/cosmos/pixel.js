// ---- pixel art: the same pictures, worked out on a grid of 180 x 390 (one dot = 2 units, 6 screen pixels on a 1080 phone), in a set of colours of our own
const INKS = `000000 05060f 0a0d1f 101531 18204a 22305f 2e4480 3c60a8 4f82d0 72a6e8 9cc6f2 c8e2fa ffffff e9e6da c4c2bc 9a9a9c 74767e 52555f 363944 20222b
  141420 2a1c3c 46305c 6c4a78 9a6680 c8807a eea066 ffc47c ffe4ac fff4d6 e6d3a4 c6aa78 a07f56 b97050 8a4a38 5c3028 3a2420 1a1d2a 272b3b 39415c 4a5677 616f94 8290b2 a9b4cc 33406b 45568c 5f72a8 b8ccff 7f95d8 ffb090`.split(/\s+/).map(h => [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)));
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5], known = new Map();
let EX = 0;   // units of picture beyond the phone's 360 on each side, on a wide window
const PIXTINT = { b: '#9cc6f2', w: '#e9e6da', y: '#ffe4ac', o: '#ffc47c', r: '#c8807a' };
/** Discs and lines made of whole dots: no half-covered rims. */
function pixDisc(g, x, y, r, c) { g.fillStyle = c; for (let j = Math.floor((y - r) / 2) * 2; j <= y + r; j += 2) { const h = r * r - (j + 1 - y) * (j + 1 - y); if (h <= 0) continue; const a = Math.round((x - Math.sqrt(h)) / 2) * 2, b = Math.round((x + Math.sqrt(h)) / 2) * 2; g.fillRect(a, j, b - a, 2); } }
function pixLine(g, a, b, c) { const n = Math.max(1, Math.ceil(Math.max(Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1])) / 2)); g.fillStyle = c; let was = ''; for (let i = 0; i < n; i++) { const x = Math.round((a[0] + (b[0] - a[0]) * i / n) / 2) * 2, y = Math.round((a[1] + (b[1] - a[1]) * i / n) / 2) * 2; if (x + ',' + y !== was) g.fillRect(x, y, 2, 2); was = x + ',' + y; } }
const hardRim = d => { for (let n = 3; n < d.length; n += 4) d[n] = d[n] > 127 ? 255 : 0; };
/** A screen of w x h pixels: one dot is a whole number of them, as many as fit a phone's 180 x 390; a wider screen shows more sky. */
function pixels(c, g, x, o, w, h) { const d = Math.max(1, Math.floor(Math.min(w / 180, h / 390) + .001)), cols = Math.ceil(w / d / 2) * 2, rows = Math.ceil(h / d), H = rows * 2;
  const small = x.small || (x.small = document.createElement('canvas')), k = x.pkeep || (x.pkeep = {}); small.width = cols; small.height = rows;
  const sg = small.getContext('2d'); EX = cols - 180; sg.setTransform(.5, 0, 0, .5, EX / 2, 0); sg.imageSmoothingEnabled = false;
  Object.assign(k, { k: .5, date: o.date, place: o.place, oled: o.oled, words: o.words }); globalThis.PIX = true; x.draw(sg, k, 0, H); globalThis.PIX = false; inked(small);
  g.setTransform(1, 0, 0, 1, 0, 0); g.imageSmoothingEnabled = false; g.drawImage(small, 0, 0, cols * d, rows * d); g.imageSmoothingEnabled = true;
  g.setTransform(d / 2, 0, 0, d / 2, EX * d / 2, 0); x.seenH = H; if (o.words) { text(g, k.said, 180, H * .235, 12, 'rgba(230,233,245,.8)'); for (const m of k.marks || []) text(g, ...m); } }
/** Every dot takes the nearest colour of the set; a fixed pattern mixes two where the picture turns slowly. */
function inked(c) { const g = c.getContext('2d'), img = g.getImageData(0, 0, c.width, c.height), d = img.data;
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) { const n = (y * c.width + x) * 4; if (d[n] + d[n + 1] + d[n + 2] < 7) { d[n] = d[n + 1] = d[n + 2] = 0; continue; }   // black stays off
    const push = (BAYER[(y & 3) * 4 + (x & 3)] / 16 - .47) * 15 * Math.min(1, Math.max(.15, (d[n] + d[n + 1] + d[n + 2] - 45) / 150)),   // the dark sky stays calm
       v = [0, 1, 2].map(k => Math.max(0, Math.min(255, d[n + k] + push)) >> 2), key = v[0] << 12 | v[1] << 6 | v[2];
    let ink = known.get(key); if (!ink) { let best = 1e9; for (const p of INKS) { const r = p[0] - v[0] * 4, gg = p[1] - v[1] * 4, b = p[2] - v[2] * 4, e = 3 * r * r + 4 * gg * gg + 2 * b * b; if (e < best) { best = e; ink = p; } } known.set(key, ink); }
    d[n] = ink[0]; d[n + 1] = ink[1]; d[n + 2] = ink[2]; d[n + 3] = 255; }
  g.putImageData(img, 0, 0); }
