// ---- pixel art: the same pictures, worked out on a grid of 180 x 390 (one dot = 2 units, 6 screen pixels on a 1080 phone), in a set of colours of our own
const INKS = `000000 05060f 0a0d1f 101531 18204a 22305f 2e4480 3c60a8 4f82d0 72a6e8 9cc6f2 c8e2fa ffffff e9e6da c4c2bc 9a9a9c 74767e 52555f 363944 20222b
  171024 2a1c3c 46305c 6c4a78 9a6680 c8807a eea066 ffc47c ffe4ac fff4d6 e6d3a4 c6aa78 a07f56 b97050 8a4a38 5c3028 3a2420 101a14 1c2c24 b8ccff 7f95d8 ffb090`.split(/\s+/).map(h => [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)));
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5], known = new Map();
/** Every dot takes the nearest colour of the set; a fixed pattern mixes two where the picture turns slowly. */
function inked(c) { const g = c.getContext('2d'), img = g.getImageData(0, 0, c.width, c.height), d = img.data;
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) { const n = (y * c.width + x) * 4; if (d[n] + d[n + 1] + d[n + 2] < 7) { d[n] = d[n + 1] = d[n + 2] = 0; continue; }   // black stays off
    const push = (BAYER[(y & 3) * 4 + (x & 3)] / 16 - .47) * 15 * Math.min(1, Math.max(.15, (d[n] + d[n + 1] + d[n + 2] - 45) / 150)),   // the dark sky stays calm
       v = [0, 1, 2].map(k => Math.max(0, Math.min(255, d[n + k] + push)) >> 2), key = v[0] << 12 | v[1] << 6 | v[2];
    let ink = known.get(key); if (!ink) { let best = 1e9; for (const p of INKS) { const r = p[0] - v[0] * 4, gg = p[1] - v[1] * 4, b = p[2] - v[2] * 4, e = 3 * r * r + 4 * gg * gg + 2 * b * b; if (e < best) { best = e; ink = p; } } known.set(key, ink); }
    d[n] = ink[0]; d[n + 1] = ink[1]; d[n + 2] = ink[2]; d[n + 3] = 255; }
  g.putImageData(img, 0, 0); }
