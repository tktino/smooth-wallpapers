#!/usr/bin/env python3
"""Themes that are no rooms: what their widgets and their dock are made of, and theme.json, for a wallpaper that is there already.

  python3 tools/cards.py <id>...     writes themes/<id>/; tools/preview.py then draws its previews

Everything is measured in units, 3 pixels each. A border is 104 units wide: corners of 40, and 24 between them that repeat. So what repeats
along an edge fits into 24, and nothing changes there from one end to the other."""
import json, pathlib, sys
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
N, DATE = 312, "2026-12-28"
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
soft = lambda v, k=1.2: np.clip(v / k + .5, 0, 1)                  # an edge that is one pixel wide; v in pixels


class Sheet:
    """A clear picture that things are laid on. e: how far inside the card a place is, in units."""
    def __init__(self, corner, dot=0, size=104):
        m = size * 3; self.size = size; y, x = np.mgrid[0:m, 0:m] + .5
        if dot:
            x, y = (np.floor(x / dot) + .5) * dot, (np.floor(y / dot) + .5) * dot
        self.x, self.y = x / 3, y / 3; self.r = r = corner; q = np.abs(np.stack([self.x, self.y]) - size / 2) - (size / 2 - r)
        self.e = -(np.hypot(*np.maximum(q, 0)) + np.minimum(q.max(0), 0) - r)
        g = np.gradient(self.e); n = np.maximum(np.hypot(*g), 1e-6); self.up, self.left = g[0] / n, g[1] / n      # 1 on the upper edge, on the left edge
        self.c, self.a = np.zeros((m, m, 3)), np.zeros((m, m))

    def lay(self, color, a):
        c = rgb(color) if isinstance(color, str) else color; a = np.clip(a, 0, 1); o = a + self.a * (1 - a)
        self.c = (c * a[..., None] + self.c * (self.a * (1 - a))[..., None]) / np.maximum(o, 1e-6)[..., None]; self.a = o; return self

    def line(self, color, at, wide, solid=1):
        return self.lay(color, soft((wide / 2 - np.abs(self.e - at - wide / 2)) * 3) * solid)

    def save(self, to):
        Image.fromarray(np.uint8(np.dstack([self.c, self.a]).clip(0, 1) * 255 + .5)).save(to, "WEBP", lossless=True, method=6)


def dusk(s, night, dock):
    """Light that comes in from the edge: peach from above, violet from below."""
    a = np.exp(-(np.maximum(s.e, 0) / 6.5) ** 1.4); s.lay("#FFA877" if not night else "#FF9A6B", a * np.clip(s.up, 0, 1) * (.75 if not night else .6)); s.lay("#9A6BE8", a * np.clip(1 - s.up, 0, 1) * (.42 if not night else .5)); s.line("#FFFFFF", .2, .7, .55 if not night else .25)


def pane(s, night, dock):
    """A thick pane: a bright upper edge, and the green of its side below."""
    a = np.exp(-np.maximum(s.e, 0) / 4.2); s.lay("#7FE3E6" if not night else "#4FC4DE", a * .5); low = np.clip(-s.up, 0, 1); s.lay("#2F9FB5" if not night else "#7CEBFF", soft((3.0 * low - s.e) * 3) * low * .85)
    s.line("#FFFFFF", .5, 1.0, .95 if not night else .6); s.lay("#FFFFFF", np.exp(-((s.e - 4.6) / .5) ** 2) * np.clip(s.up, 0, 1) * (.8 if not night else .35))


def stitched(s, night, dock):
    """The leather rim of a traveling bag, sewn on with pale thread."""
    s.lay("#5A3420" if not night else "#8A5A36", soft((5.4 - s.e) * 3)); s.lay("#FFFFFF", np.exp(-np.maximum(s.e, 0) / 1.2) * np.clip(s.up, 0, 1) * .3); s.lay("#1A0E08", np.exp(-np.maximum(s.e - 5.4, 0) / 1.2) * (s.e > 5.4) * .4)
    v = np.where(np.abs(s.up) > np.abs(s.left), s.x, s.y); s.lay("#F6DFA6", soft((.55 - np.abs(s.e - 2.8)) * 3) * soft((1.9 - np.abs((v - 1) % 6 - 3)) * 3))


def awning(s, night, dock):
    """The striped awning of a shop along the upper edge; every stripe ends in a round flap."""
    k = np.floor((s.x - 4) / 6); far = 9 + 2.6 * np.sqrt(np.clip(1 - (((s.x - 4) % 6 - 3) / 3) ** 2, 0, 1)); red, white = ("#E8697A", "#FFF8EF") if not night else ("#A8455F", "#E9D9D2")
    s.lay("#20183A", soft((far + 1.6 - s.y) * 1.4) * .22); s.lay(white, soft((far - s.y) * 3)); s.lay(red, soft((far - s.y) * 3) * (k % 2 == 0)); s.lay("#000000", soft((far - s.y) * 3) * np.clip((s.y - 7.6) / 1.2, 0, 1) * .10)
    s.line("#3A2F66" if not night else "#C9B8F2", 0, .9, .8)


def satin(s, night, dock):
    """A fold of satin along the lower edge, from violet to orange, with a line of light on it."""
    d = 104 - s.y; h = 6.5; a, b = (rgb("#7B3FC4"), rgb("#FF8A5C")) if not night else (rgb("#4B238F"), rgb("#D9577E")); k = np.clip(d / 6.5, 0, 1)[..., None]
    s.lay("#1A0B33", soft((h + 2.4 - d) * .7) * .25); s.lay(a * (1 - k) + b * k, soft((h - d) * 3)); s.lay("#FFFFFF", np.exp(-((h - d - .9) / .5) ** 2) * .6)


def steel(s, night, dock):
    """A steel edge, and under it the line of blue light that runs along the desk."""
    s.line("#A9B2C0" if not night else "#6B7484", 0, 1.1, .9); d = 104 - s.y; c = "#2F6BFF" if not night else "#3D7DFF"
    s.lay(c, np.exp(-(np.abs(d - 4.4) / 3.4) ** 1.5) * (.5 if not night else .75) * soft((s.e - 1) * 3)); s.lay("#DCE8FF" if night else "#5C90FF", soft((.75 - np.abs(d - 4.4)) * 3) * soft((s.e - 3) * 1.5))


def layers(s, night, dock):
    """Sheets of colored paper behind each other along the lower edge, as in the picture."""
    d = 104 - s.y
    for h, c in ((11.4, "#FFB65C"), (8.4, "#FF6A62"), (5.2, "#C94F9E"), (2.4, "#5146D8")) if not night else ((11.4, "#B44A9A"), (8.4, "#7E35AE"), (5.2, "#5426A0"), (2.4, "#2B1C78")):
        w = h * .82; s.lay("#12093A", soft((w + 1.2 - d) * .9) * .24); s.lay(c, soft((w - d) * 3))


def snow(s, night, dock):
    """Snow that lies on the upper edge and hangs over a little."""
    u = (s.x - 40) / 24 * 2 * np.pi; h = 6.2 + 1.7 * np.sin(u) + 1.0 * np.sin(2 * u + 1.1); s.lay("#2F5E93" if not night else "#050B1E", soft((h + 1.8 - s.y) * .8) * .35); s.lay("#FFFFFF" if not night else "#DCE8FA", soft((h - s.y) * 3)); s.lay("#8FB6DE", soft((h - s.y) * 3) * np.clip((s.y - h + 2.2) / 2.2, 0, 1) * .75); s.line("#8FB6DE" if not night else "#5C7FB0", 0, .7, .8)


def keyline(s, night, dock):
    """The two lines a printer cuts around a picture, one thick and one thin, not quite even."""
    c = "#1F3A4D" if not night else "#C9D6D6"; w = .16 * np.sin((s.x + s.y) / 24 * 2 * np.pi * 2); s.lay(c, soft((1.0 + w - np.abs(s.e - 2.6)) * 3)); s.lay(c, soft((.4 + w * .6 - np.abs(s.e - 5.4)) * 3))


def lead(s, night, dock):
    """Pieces of colored glass between two strips of lead."""
    v = np.where(np.abs(s.up) > np.abs(s.left), s.x, s.y); k = np.floor((v - 4) / 12).astype(int) % 2; g = [rgb(c) for c in (("#F4B63F", "#3F9BD8") if not night else ("#C98A22", "#2B62A8"))]
    n = .92 + .08 * np.sin(s.x * 1.7) * np.sin(s.y * 1.3 + 1); s.lay(np.where((k == 0)[..., None], g[0], g[1]) * n[..., None], soft((7 - s.e) * 3)); s.lay("#FFFFFF", np.exp(-((s.e - 2.6) / .8) ** 2) * .25)
    c = "#1B1E27"; s.line(c, 0, 1.5); s.line(c, 6.1, 1.7); s.lay(c, soft((.7 - np.abs((v - 4) % 12 - np.where((v - 4) % 12 > 6, 12, 0))) * 3) * (s.e < 7)); s.lay("#7E8798", np.exp(-((s.e - 6.6) / .35) ** 2) * .6)


def puffs(s, night, dock):
    """Woolly loops all around, like the cover of the chair."""
    r = np.random.default_rng(4); q = 104; s.lay("#E9DDCD" if not night else "#7C6557", soft((6 - s.e) * 3))
    for a in np.linspace(0, np.pi / 2, 30):                          # the corners
        for cx, cy, w in ((38, 38, np.pi), (66, 38, 1.5 * np.pi), (66, 66, 0), (38, 66, np.pi / 2)):
            e, z = r.uniform(.9, 5.2), r.uniform(1.0, 1.7); x, y = cx + (38 - e) * np.cos(a + w), cy + (38 - e) * np.sin(a + w); f = np.hypot(s.x - x, s.y - y) / z; c = rgb("#F3EADD" if not night else "#8E7466") + r.uniform(-.055, .04); s.lay(np.clip(c * (1.05 - .22 * f + .06 * (y - s.y) / z)[..., None], 0, 1), soft((1 - f) * z * 3) * (f < 1))
    for _ in range(420):                                             # every loop on an edge comes back after 24, so nothing changes where it repeats
        t, e, z = r.uniform(0, 24), r.uniform(.8, 5.4), r.uniform(1.0, 1.7); tone = r.uniform(-.055, .04)
        for x, y in [(t + 24 * k - 4, e) for k in range(5)] + [(t + 24 * k - 4, q - e) for k in range(5)] + [(e, t + 24 * k - 4) for k in range(5)] + [(q - e, t + 24 * k - 4) for k in range(5)]:
            i = s.e[min(N - 1, max(0, int(y * 3))), min(N - 1, max(0, int(x * 3)))]
            if i < .3: continue
            f = np.hypot(s.x - x, s.y - y) / z; b = f < 1; c = rgb("#F3EADD" if not night else "#8E7466") + tone; l = (1.05 - .22 * f + .06 * (y - s.y) / z)[..., None]; s.lay(np.clip(c * l, 0, 1), soft((1 - f) * z * 3) * b)


def along(s): return np.where(np.abs(s.up) > np.abs(s.left), s.x, s.y)


def around(s, period, deep):
    """Like along, but in one direction all the way, also through the corners: there it is stretched a little, so that a whole number of periods fits."""
    r, q = s.r, s.size - s.r; v = np.where(np.abs(s.up) > np.abs(s.left), np.where(s.up > 0, s.x, -s.x), np.where(s.left > 0, -s.y, s.y))
    for cx, cy, a, v0, v1 in ((r, r, np.pi, -r, r), (q, r, 1.5 * np.pi, q, r), (q, q, 0, q, -q), (r, q, np.pi / 2, -r, -q)):
        here = ((s.x < r) if cx == r else (s.x > q)) & ((s.y < r) if cy == r else (s.y > q)); t = ((np.arctan2(s.y - cy, s.x - cx) - a) % (2 * np.pi)) / (np.pi / 2); n = np.round(((r - deep) * np.pi / 2 - (v1 - v0)) / period); v = np.where(here, v0 + t * (v1 - v0 + period * n), v)
    return v


def bricks(s, night, dock):
    """A row of glass blocks in white joints, each with light in it."""
    v = (along(s) - 4) % 8 - 4; w = s.e - 3.6; s.lay("#F6EDEA" if not night else "#C9BFD6", soft((7.4 - s.e) * 3)); q = np.maximum(np.abs(v), np.abs(w)) - 3.2; top, low = (rgb("#F9A48C"), rgb("#9CC6EA")) if not night else (rgb("#F0705A"), rgb("#4A6FD0")); k = np.clip(s.y / 104, 0, 1)[..., None]
    s.lay(top * k + low * (1 - k), soft(-q * 3)); s.lay("#FFFFFF", soft(-q * 3) * np.exp(-((np.maximum(np.abs(v), np.abs(w)) - 1.7) / .45) ** 2) * .55); s.lay("#FFFFFF", soft((.75 - np.hypot(v + 1.1, w + 1.1)) * 3) * .8)


def chips(s, night, dock):
    """Terrazzo: chips of stone, ground flat and set in pale cement."""
    r = np.random.default_rng(9); s.lay("#F4EFE6" if not night else "#3A4A44", soft((7 - s.e) * 3)); c = ("#2F7D62", "#F09A78", "#2C3A36", "#8CC9AE", "#E2C6A0") if not night else ("#4FB08E", "#E08A66", "#101C18", "#2E6A54", "#B8996E")
    for _ in range(46):                                              # each comes back after 24
        t, e, z, a, b, col = r.uniform(0, 24), r.uniform(.4, 6.4), r.uniform(.55, 1.5), r.uniform(0, 3.1), r.uniform(.55, .95), c[r.integers(5)]; n = r.uniform(.75, 1.2, 6)
        for x, y in [(t + 24 * k - 8, e) for k in range(6)] + [(t + 24 * k - 8, 104 - e) for k in range(6)] + [(e, t + 24 * k - 8) for k in range(6)] + [(104 - e, t + 24 * k - 8) for k in range(6)]:
            dx, dy = s.x - x, s.y - y; near = (np.abs(dx) < 3) & (np.abs(dy) < 3)
            if not near.any(): continue
            u, v = dx * np.cos(a) + dy * np.sin(a), (dy * np.cos(a) - dx * np.sin(a)) / b; f = np.max([(u * np.cos(j * 1.047 + n[j]) + v * np.sin(j * 1.047 + n[j])) / n[j] for j in range(6)], 0); s.lay(col, soft((z - f) * 3) * soft((6.7 - s.e) * 3) * soft((s.e - .2) * 3) * near)
    s.line("#C98F4E", 6.8, .8, .95)


def strata(s, night, dock):
    """Layers of red rock along the lower edge, the oldest lowest."""
    d = 104 - s.y; u = (s.x - 40) / 24 * 2 * np.pi; tone = ("#F2B27A", "#DD7A4A", "#F0C79A", "#B8512F", "#8C3A28") if not night else ("#8A5470", "#6A3A5C", "#9A6A80", "#4E2848", "#381C38")
    for k, (h, c) in enumerate(zip((12.2, 9.8, 7.4, 5.8, 3.0), tone)):
        w = h + .55 * np.sin(u + k * 1.7) + .3 * np.sin(3 * u + k); s.lay("#2A0E08", soft((w + .8 - d) * 1.2) * .16); s.lay(c, soft((w - d) * 3)); s.lay("#FFFFFF", np.exp(-((w - d - .5) / .35) ** 2) * .22)


def tide(s, night, dock):
    """The sea comes in along the lower edge, with foam in front."""
    d = 104 - s.y; u = (s.x - 40) / 24 * 2 * np.pi
    for h, c, a, q in (((10.6, "#8FE3DC", .75, 0), (8.0, "#35BFC6", .9, 1.9), (4.6, "#1487B0", 1, 3.6)) if not night else ((10.6, "#3C7F9A", .7, 0), (8.0, "#235F86", .9, 1.9), (4.6, "#143C68", 1, 3.6))):
        w = h + 1.1 * np.sin(u + q) + .4 * np.sin(2 * u + q * 2); s.lay(c, soft((w - d) * 3) * a); s.lay("#FFFFFF" if not night else "#BFE4F2", soft((.55 + .3 * np.sin(2 * u + q) - np.abs(w - d - .4)) * 3) * .92)


def ripples(s, night, dock):
    """Lines the wind has drawn in sand, all around."""
    v = along(s) / 24 * 2 * np.pi; w = s.e + .55 * np.sin(v * 2) + .25 * np.sin(v * 3 + 1); f = w % 2.3 / 2.3; s.lay("#E9C48E" if not night else "#4A4A7C", soft((7.4 - s.e) * 3)); s.lay("#8A5426" if not night else "#15163A", soft((7.4 - s.e) * 3) * np.clip(f, 0, 1) ** 2 * .55); s.lay("#FFF3D6" if not night else "#A9B0E8", soft((7.4 - s.e) * 3) * np.exp(-((f - .12) / .10) ** 2) * .7)


def lacquer(s, night, dock):
    """A rim of black lacquer with a thread of gold, and the lamp mirrored in its upper edge."""
    s.lay("#17171B", soft((6.2 - s.e) * 3)); s.lay("#FFFFFF", np.exp(-((s.e - 1.5) / .8) ** 2) * np.clip(s.up, 0, 1) * (.55 if not night else .4)); s.line("#E3B230", 6.0, 1.0)


def deco(s, night, dock):
    """Gold lines as on the doors of an old cinema: one thick, two thin, and a step in between."""
    g = np.clip(.62 + .38 * np.sin((s.x + s.y) / 104 * 2 * np.pi + .6), 0, 1)[..., None]; a, b = (rgb("#8A5A12"), rgb("#E9C063")) if not night else (rgb("#A8741E"), rgb("#FFE29A")); c = a * (1 - g) + b * g
    for at, w in ((1.0, 1.7), (3.9, .6), (5.5, .6)): s.lay(c, soft((w / 2 - np.abs(s.e - at - w / 2)) * 3))
    v = (along(s) - 4) % 12 - 6; s.lay(c, soft((1.35 - np.abs(v) - np.abs(s.e - 4.9)) * 3))


def stripes(s, night, dock):
    """Four stripes in the colors of a camper van, once around the corner and back."""
    for k, c in enumerate(("#6B2A14", "#C8501E", "#F0982C", "#F8D27A") if not night else ("#3A140A", "#A63C18", "#D8801F", "#E8BC62")): s.lay(c, soft((1.72 * (4 - k) - s.e) * 3)) if k == 0 else s.lay(c, soft((.86 - np.abs(s.e - 7.0 + 1.72 * k - .5)) * 3))


def air(s, night, dock):
    """The thin blue line of air around a planet, brightest where the sun is."""
    k = np.clip(.45 + .55 * s.up + .25 * s.left, .12, 1); s.lay("#2F8BFF", np.exp(-(np.maximum(s.e, 0) / 5.5) ** 1.1) * k * .85); s.lay("#A8E4FF", np.exp(-(np.maximum(s.e - .4, 0) / 1.7) ** 1.4) * k); s.line("#FFFFFF", .1, .8, .9 if not night else .75)


def pleats(s, night, dock):
    """Paper folded back and forth, as on the lamp."""
    v = (along(s) - 4) % 4 / 4; m = soft((6.6 - s.e) * 3); f = np.abs(v * 2 - 1); a, b = (rgb("#FFF8E8"), rgb("#D9BF97")) if not night else (rgb("#FFDFA8"), rgb("#A8703A")); s.lay(a * f[..., None] + b * (1 - f[..., None]), m); s.lay("#FFFFFF", m * np.exp(-((v - .02) / .07) ** 2) * .5); s.line("#B98B52" if not night else "#6A4020", 6.3, .7, .9); s.line("#B98B52" if not night else "#6A4020", 0, .6, .6)


def honey(s, night, dock):
    """A thick rim of blown amber glass: dark where it is deep, with a clear line of light."""
    s.lay("#C8660F" if not night else "#B04E08", soft((6.6 - s.e) * 3) * .92); s.lay("#FFC24A", np.exp(-((s.e - 3.6) / 1.5) ** 2) * (.75 if not night else .9)); s.lay("#5A2204", np.exp(-(np.maximum(s.e, 0) / 1.1) ** 1.5) * .75); s.lay("#FFFFFF", np.exp(-((s.e - 2.3) / .45) ** 2) * np.clip(s.up + .2, 0, 1) * .85); s.lay("#7A3408", np.exp(-((s.e - 6.4) / .5) ** 2) * .6)


def tesserae(s, night, dock):
    """Two rows of small stones in pale mortar, no two cut the same."""
    r = np.random.default_rng(3); v = along(s) - 4; s.lay("#CDBFA6" if not night else "#8E8778", soft((7.6 - s.e) * 3)); c = ("#C8502F", "#E3A53A", "#F3E3C2", "#2F938F", "#D9773F", "#2E6B9E") if not night else ("#A8432C", "#C98A32", "#D8C8A8", "#247874", "#B8602F", "#28578A")
    for row, (at, w) in enumerate(((2.15, 1.45), (5.45, 1.35))):
        cut = np.array([0, 3.3, 7.2, 10.4, 14.3, 17.5, 21.1, 24]) + (0 if row == 0 else 1.7)
        for k in range(7):
            mid, half = (cut[k] + cut[k + 1]) / 2, (cut[k + 1] - cut[k]) / 2 - .38; u = (v - mid + 12) % 24 - 12; tilt = r.uniform(-.09, .09); f = np.maximum(np.abs(u + tilt * (s.e - at) * 3) - half, np.abs(s.e - at) - w); a = soft(-f * 3); tone = np.clip(rgb(c[(k * 2 + row * 3) % 6]) * r.uniform(.92, 1.08), 0, 1)
            s.lay(tone, a); s.lay("#FFFFFF", a * np.exp(-((f + .55) / .3) ** 2) * np.clip(s.up * .6 + .4, 0, 1) * .4)


def denim(s, night, dock):
    """The hem of a pair of jeans: dark twill with two rows of orange thread."""
    s.lay("#2B4478" if not night else "#3A5490", soft((7.8 - s.e) * 3)); s.lay("#FFFFFF", soft((7.8 - s.e) * 3) * np.exp(-(((s.x + s.y) % 1.5 - .75) / .3) ** 2) * .13); s.lay("#0E1838", np.exp(-np.maximum(s.e - 7.8, 0) / 1.1) * (s.e > 7.8) * .35); s.lay("#0E1838", np.exp(-np.maximum(s.e, 0) / .8) * .5); v = along(s)
    for at, q in ((2.7, 0), (5.4, 1.5)):
        t = soft((1.12 - np.abs((v - 1 + q) % 3 - 1.5)) * 3); s.lay("#101A3A", soft((.6 - np.abs(s.e - at - .25)) * 3) * t * .6); s.lay("#F0A03C", soft((.48 - np.abs(s.e - at)) * 3) * t)


def glaze(s, night, dock):
    """A white glazed rim with short strokes of blue, each thick where the brush was set down."""
    v = around(s, 8, 3.9) % 8 - 4; m = soft((7.6 - s.e) * 3); s.lay("#FFFFFF" if not night else "#C9D4F2", m); s.lay("#5C78B8", m * np.exp(-((s.e - 7.6) / .8) ** 2) * .5); s.lay("#5C78B8", np.exp(-np.maximum(s.e, 0) / .7) * .4); t = np.clip((v + 3.3) / 6.6, 0, 1); wide = 1.55 * np.sqrt(t) * np.sqrt(np.clip(1 - np.clip((t - .72) / .28, 0, 1) ** 2, 0, 1)); d = np.abs(s.e - 3.9 - 1.1 * (t - .5)); k = np.clip(t, 0, 1)[..., None]
    s.lay(rgb("#6F9BF0") * (1 - k) + rgb("#1B45B4") * k, soft((wide - d) * 3) * (np.abs(v) < 3.3) * np.clip(t * 6, 0, 1)); s.lay("#FFFFFF", m * np.exp(-((s.e - 1.3) / .4) ** 2) * np.clip(s.up, 0, 1) * .9)


def halftone(s, night, dock):
    """The frame of a comic: thick ink, and printed dots that get smaller toward the middle."""
    g = 24 / 8; u, w = (s.x - 40) % g - g / 2, (s.y - 40) % g - g / 2; u2, w2 = (s.x - 40 + g / 2) % g - g / 2, (s.y - 40 + g / 2) % g - g / 2; r = np.clip(1.5 * (1 - (s.e - 1.5) / 10.5), 0, 1.5); a = np.maximum(soft((r - np.hypot(u, w)) * 3), soft((r - np.hypot(u2, w2)) * 3)) * (r > .15); low = s.up < s.left
    s.lay("#FF4F7B" if not night else "#7A3CF0", a * low * .95); s.lay("#FFC21F" if not night else "#2F8BFF", a * ~low * .95); s.line("#14101C" if not night else "#FFF3D0", 0, 1.9 if not night else 1.3)


def rope(s, night, dock):
    """A ship's rope laid all around, three strands turned into one."""
    v = around(s, 4, 3.7); w = (s.e - 3.7) / 3.0; m = soft((1 - np.abs(w)) * 9); f = ((v - 4 + 2.2 * w) % 4) / 4; light = np.sin(np.pi * f) ** .7 * np.sqrt(np.clip(1 - w ** 2 * .75, 0, 1)); a, b = (rgb("#6E4E2A"), rgb("#EBCF9C")) if not night else (rgb("#3E3226"), rgb("#B9A078")); s.lay("#101A1E", soft((1.35 - np.hypot(np.maximum(np.abs(w) - .2, 0), 0)) * 4) * .22)
    s.lay(a * (1 - light[..., None]) + b * light[..., None], m); s.lay(a * .8, m * np.exp(-(((f * 3) % 1 - .5) / .16) ** 2) * light * .22)


def gilt(s, night, dock):
    """The cover of an old book: wine-red leather, two gold lines, and a small diamond between them."""
    n = np.random.default_rng(5).normal(0, 1, (N, N)); n = sum(np.roll(np.roll(n, i, 0), j, 1) for i in range(-1, 2) for j in range(-1, 2)) / 3; m = soft((8.2 - s.e) * 3); s.lay("#6E2028" if not night else "#7A2A2E", m); s.lay("#FFFFFF", m * np.clip(n, 0, 2) * .035); s.lay("#1E0808", m * np.exp(-np.maximum(s.e, 0) / 1.3) * .55); s.lay("#1E0808", np.exp(-np.maximum(s.e - 8.2, 0) / 1.1) * (s.e > 8.2) * .3)
    g = np.clip(.6 + .4 * np.sin((s.x + s.y) / 104 * 2 * np.pi + .6), 0, 1)[..., None]; c = rgb("#B07F2A") * (1 - g) + rgb("#F6D88A") * g; v = (along(s) - 4) % 12 - 6
    for at in (1.5, 6.4): s.lay(c, soft((.35 - np.abs(s.e - at)) * 3))
    s.lay(c, soft((1.7 - np.abs(v) - np.abs(s.e - 3.95)) * 2.4)); s.lay(c, soft((.42 - np.hypot(np.abs(v) - 3.6, s.e - 3.95)) * 3))


def coils(s, night, dock):
    """Strips of colored paper rolled up and stood on edge, one roll beside the other, between two straight strips."""
    v = around(s, 24, 4.1); m = soft((8.0 - s.e) * 3); s.lay("#3A2438" if not night else "#241628", m); c = ("#D9483B", "#E9A23B", "#2FA39A") if not night else ("#B83A34", "#C8872E", "#26867E"); w = s.e - 4.1
    for k in range(3):
        u = (v - 8 * k) % 24 - 4; r = np.hypot(u, w); a = np.arctan2(w, u); f = (r / 1.05 - a / (2 * np.pi)) % 1; q = soft((3.35 - r) * 3) * (np.abs(u) < 4); edge = np.clip(1 - np.abs(f - .5) / .34, 0, 1) ** .6
        s.lay(np.clip(rgb(c[k])[None, None] * (.42 + .75 * edge[..., None]) + .16 * (edge ** 6)[..., None], 0, 1), q)
        z = np.abs(np.abs((v - 8 * k) % 24 - 8)); s.lay("#F3E3C4" if not night else "#B9A58A", soft((.62 - np.hypot(z, np.abs(w) - 2.55)) * 3))
    for at, k in ((0, 2), (7.4, 0)): s.lay(np.clip(rgb(c[k]) * 1.12, 0, 1), soft((.5 - np.abs(s.e - at - .45)) * 3))


def piped(s, night, dock):
    """The baked rim of a cookie, and along it a row of piped icing drops."""
    n = .5 + .5 * np.sin(s.x * np.pi / 6 + np.sin(s.y * np.pi / 4)) * np.sin(s.y * np.pi / 6 + 1); a, b = (rgb("#C58B4C"), rgb("#8A5426")) if not night else (rgb("#8E6240"), rgb("#573620")); k = np.clip(np.abs(s.e - 2.0) / 3.4, 0, 1)[..., None]; s.lay(np.clip((a * (1 - k) + b * k) * (.95 + .09 * n[..., None]), 0, 1), soft((5.4 - s.e) * 3)); s.lay("#2A1208", np.exp(-np.maximum(s.e - 5.4, 0) / 1.0) * (s.e > 5.4) * .35)
    v = around(s, 4, 5.4) % 4 - 2; r = np.hypot(v, s.e - 5.4); q = soft((1.72 - r) * 3); s.lay("#2A1208", soft((1.9 - np.hypot(v - .25, s.e - 5.8)) * 2) * .25); s.lay("#FFF8EE" if not night else "#D9C8D8", q); s.lay("#C9A2B0" if not night else "#8A6E90", q * np.clip(r / 1.72, 0, 1) ** 3 * .55); s.lay("#FFFFFF", soft((.42 - np.hypot(v + .5, s.e - 4.9)) * 3) * .95)


def atomic(s, night, dock):
    """Long diamonds in the colors of the fifties, sprayed with grain; their thin lines sit a little beside them."""
    r = np.random.default_rng(8).random((N, N)); r[:, 120:192] = r[:, 48:120]; r[120:192] = r[48:120]; v = around(s, 24, 4.2); w = s.e - 4.2; c = ("#E0562F", "#1F8C92", "#E9AE33", "#8DA23A") if not night else ("#C24A28", "#1C7A80", "#C9922A", "#75882F"); line = "#2A1E2C" if not night else "#F1DFB8"
    for k in range(4):
        u = (v - 6 * k) % 24 - 3; u = np.where(u > 12, u - 24, u); f = np.abs(u) / 2.75 + np.abs(w) / 3.3; q = soft((1 - f) * 6); s.lay(c[k], q); s.lay("#FFF3D2", q * (r < np.clip(.42 - .16 * (u + w), 0, .7)) * .55); g = np.abs(np.abs(u - .45) / 2.75 + np.abs(w - .45) / 3.3 - 1); s.lay(line, soft((.055 - g) * 7) * (np.abs(u) < 3.6) * .85)
    s.line(line, .1, .55, .8)


def knitted(s, night, dock):
    """A knitted cuff in red with one row of cream, and snow that has settled on the upper edge."""
    v = around(s, 3, 4); m = soft((8.2 - s.e) * 3); row = np.floor(s.e / 2.05); h = (s.e % 2.05) / 2.05; u = np.abs(v % 3 - 1.5); f = (h + u * .55) % 1; light = np.sin(np.pi * f) ** .8 * np.clip(1.25 - np.abs(u - .75) * .75, 0, 1); red, cream = ("#B3262E", "#F4E8D2") if not night else ("#94222C", "#C9BFB0"); base = np.where((row == 1)[..., None], rgb(cream), rgb(red)); s.lay(np.clip(base * (.50 + .62 * light[..., None]), 0, 1), m); s.lay("#1A0A10", np.exp(-np.maximum(s.e - 8.2, 0) / 1.1) * (s.e > 8.2) * .3)
    t = (s.x - 40) / 24 * 2 * np.pi; deep = 3.1 + .7 * np.sin(t) + .45 * np.sin(2 * t + 1) + .2 * np.sin(3 * t); up = np.clip((s.up - .45) / .4, 0, 1); deep = deep * up; q = soft((deep - s.e) * 3) * (up > 0); s.lay("#20304A", soft((deep + .9 - s.e) * 1.6) * up * .28); s.lay("#F7FBFF" if not night else "#C4D3EA", q); s.lay("#9DB6D6" if not night else "#7F97C0", q * np.exp(-np.maximum(deep - s.e, 0) / .7) * .65)


def chart(s, night, dock):
    """The frame of a sea chart, divided into degrees, dark and light in turn, between fine engraved lines."""
    ink, paper, red = ("#1E2A44", "#F5EBD3", "#C8382F") if not night else ("#E9DDC0", "#22343F", "#D8584A"); v = along(s) - 4; m = soft((7.4 - s.e) * 3); s.lay(paper, m); k = np.floor(v / 6) % 2 == 0; band = soft((1.15 - np.abs(s.e - 3.3)) * 3); hatch = soft((.30 - np.abs((v + s.e) % 1.2 - .6)) * 3); s.lay(ink, band * k * np.maximum(hatch, soft((.35 - np.abs(np.abs(s.e - 3.3) - .8)) * 3)))
    for at, w, a in ((.3, .9, 1), (2.0, .3, 1), (4.45, .3, 1), (6.7, .55, 1)): s.lay(ink, soft((w / 2 - np.abs(s.e - at - w / 2)) * 3) * a)
    s.lay(ink, soft((.16 - np.abs((v + 3) % 6 - 3)) * 3) * soft((.9 - np.abs(s.e - 5.6)) * 3)); s.lay(red, soft((.62 - np.abs((v + 6) % 12 - 6) - np.abs(s.e - 5.6)) * 3))


def slate(s, night, dock):
    """A school slate: a frame of worn wood, and inside it one line drawn with white chalk by hand."""
    v = along(s); g = .5 + .5 * np.sin(s.e * 5.2 + .8 * np.sin(v * np.pi / 6) + .4 * np.sin(v * np.pi / 3 + 1)); a, b = (rgb("#C6935A"), rgb("#93602F")) if not night else (rgb("#7C5836"), rgb("#523619")); k = np.clip(np.abs(s.e - 2.4) / 3.0, 0, 1)[..., None]
    s.lay(np.clip((a * (1 - k) + b * k) * (.88 + .2 * g[..., None]), 0, 1), soft((5 - s.e) * 3)); s.lay("#FFE9C4", soft((.3 - np.abs(s.e - .75)) * 3) * .45 * s.up); s.lay("#07130E", np.exp(-np.maximum(s.e - 5, 0) / 1.1) * (s.e > 5) * .6)
    w = 8.3 + .32 * np.sin(v * np.pi / 6) + .2 * np.sin(v * np.pi / 3 + 2); r = np.random.default_rng(5).random((N, N)); r[:, 120:192] = r[:, 48:120]; r[120:192] = r[48:120]; s.lay("#F4F1E6" if not night else "#C9CFC4", soft((.62 - np.abs(s.e - w)) * 3) * np.where(r < .24, .25, .92)); s.lay("#F4F1E6", soft((1.5 - np.abs(s.e - w)) * 1.2) * (r > .8) * .3)


def blown(s, night, dock):
    """A tube of shiny foil, blown up: a flat welded seam outside and inside, creases that run in from both, and a mirror band on the belly."""
    v = around(s, 24, 4.3); w = (s.e - 4.3) / 3.0; wave = np.sin(v * np.pi / 4) + .6 * np.sin(v * np.pi * 5 / 12 + 1) + .5 * np.sin(v * np.pi * 7 / 12 + 2); crease = np.clip(np.abs(w), 0, 1) ** 2.2; h = np.clip(w * (.62 + .38 * s.up) + .30 * crease * wave + .05 * np.sin(v * np.pi / 12), -1.2, 1.2)
    at = [-1.2, -.75, -.42, -.2, -.02, .06, .3, .7, 1.2]; tone = ["#7E1530", "#D83A58", "#FFC4CC", "#FFF1F2", "#F0899A", "#6E1028", "#A81F40", "#E2506C", "#8E1A36"]; c = np.stack([np.interp(h, at, [rgb(t)[k] for t in tone]) for k in range(3)], -1)
    if night: c = c * np.array([.74, .72, .84])
    s.lay("#0E0A22", np.exp(-np.maximum(s.e - 8.1, 0) / 1.2) * (s.e > 8.1) * .34); s.lay("#C22C4A" if not night else "#8C2440", soft((8.1 - s.e) * 3)); s.lay("#FFD2D8", soft((.22 - np.abs(v % 1 - .5)) * 3) * np.maximum(soft((1.15 - s.e) * 3), soft((.5 - np.abs(s.e - 7.7)) * 3)) * .45); s.lay(np.clip(c, 0, 1), soft((3.05 - np.abs(s.e - 4.3)) * 3)); s.lay("#4A0A1E", soft((.16 - np.abs(np.abs(s.e - 4.3) - 3.05)) * 3) * .6)


def vine(s, night, dock):
    """A pressed vine on the page of a plant book: a thin stem, leaves with their veins on both sides by turns, and a small red berry now and then."""
    v = around(s, 24, 4.4); w = s.e - 4.4 - .45 * np.sin(v * np.pi / 6); dim = 1 if not night else .72; paper = "#E4D6B4" if not night else "#2C4034"; s.lay(paper, np.exp(-np.maximum(s.e, 0) / 3.2) * .55)
    s.lay("#3A2A14" if not night else "#050B08", soft((.7 - np.abs(w - .3)) * 1.6) * .25); s.lay(np.clip(rgb("#7A5B2E") * dim, 0, 1), soft((.42 - np.abs(w)) * 3))
    for k, (tone, tip) in enumerate((("#5E8A3C", "#A98A3A"), ("#3F7A4A", "#8A6A34"), ("#B9572C", "#8A3A20"), ("#5E8A3C", "#A98A3A"), ("#C79A34", "#9A6A28"), ("#3F7A4A", "#8A6A34"))):
        side = 1 if k % 2 else -1; u = (v - 4 * k + 6) % 24 - 6; a, b = u, side * w; t = (a * .80 + b * .60) / 4.7; q = -a * .60 + b * .80; wide = 1.62 * np.sin(np.pi * np.clip(t, 0, 1) ** .82) * (1 + .07 * np.sin(t * 38)); d = np.where((t > 0) & (t < 1), wide - np.abs(q), -1.0)
        s.lay("#1E1608", soft((np.where((t > -.02) & (t < 1.03), wide + .5 - np.abs(q - .3), -1)) * 1.6) * .22); f = np.clip((t - .55) / .45, 0, 1)[..., None] * .6; c = rgb(tone) * (1 - f) + rgb(tip) * f; side_light = np.where(q > 0, 1.12, .90)[..., None]; s.lay(np.clip(c * side_light * dim, 0, 1), soft(d * 3)); vein = np.maximum(soft((.13 - np.abs(q)) * 4), soft((.10 - np.abs((t * 6 - np.abs(q) * .9) % 1 - .5) * .8) * 4) * .5); s.lay("#F1E3B0", vein * soft(d * 3) * .62 * dim)
    z = (v + 8.2) % 24; z = np.where(z > 12, z - 24, z); r = np.hypot(z, w + 1.9); s.lay(np.clip(rgb("#C22A22") * dim, 0, 1), soft((.95 - r) * 3)); s.lay("#FFE2D2", soft((.26 - np.hypot(z + .3, w + 2.2)) * 3) * .85); s.line("#8A6E3E" if not night else "#7F8F6A", .1, .4, .55)


def ring(s, night, dock):
    """The ring wheel of a clock, seen from inside: brushed brass with teeth that point inward, an engraved line and blue screws."""
    v = around(s, 24, 6.0); z = np.abs(v % 4 - 2); far = 5.0 + 2.9 * np.clip((1.42 - z) / .62, 0, 1); r = np.random.default_rng(11).random((N, N)); r[:, 120:192] = r[:, 48:120]; r[120:192] = r[48:120]; brush = np.where(np.abs(s.up) > np.abs(s.left), r.mean(1, keepdims=True) * 0 + r[:, :1], r[:1, :]); a, b = (rgb("#E3B95C"), rgb("#9A6A20")) if not night else (rgb("#A8823A"), rgb("#5E4014"))
    s.lay("#120C04", soft((far + 1.2 - s.e) * 1.3) * .38); m = soft((far - s.e) * 3); k = np.clip(.5 - .42 * (s.up + s.left) / 1.4 * np.clip(1.4 - s.e, 0, 1) + .10 * (s.e / 5) + .16 * (brush - .5), 0, 1)[..., None]; s.lay(np.clip(a * (1 - k) + b * k, 0, 1), m); s.lay("#FFF0C0", soft((.24 - np.abs(s.e - .35)) * 3) * np.clip(s.up + .4, 0, 1) * .8); s.lay("#5A3A0C", soft((.32 - np.abs(far - s.e - .1)) * 3) * .75); s.lay("#5A3A0C", soft((.16 - np.abs(s.e - 4.55)) * 3) * .7); s.lay("#FFE9B0", soft((.14 - np.abs(s.e - 4.85)) * 3) * .5)
    u = v % 24 - 12; q = np.hypot(u, s.e - 2.55); s.lay("#4A300A", soft((1.72 - q) * 3) * .8); s.lay("#2E52B0" if not night else "#24408C", soft((1.42 - q) * 3)); s.lay("#A9C2FF", soft((1.35 - q) * 3) * np.clip(-(u + s.e - 2.55) / 2.6, 0, 1) * .85); s.lay("#0C1638", soft((.24 - np.abs(u * .8 - (s.e - 2.55) * .6)) * 4) * soft((1.25 - q) * 3))


def banding(s, night, dock):
    """The inlaid band of a wooden box: a dark rim, a fine light line, slanting pieces of light, red and dark wood, and a light line again."""
    v = around(s, 24, 6.0); r = np.random.default_rng(23).random((N, N)); grain = np.where(np.abs(s.up) > np.abs(s.left), r[:, :1], r[:1, :]); grain = .5 * grain + .5 * r; u = (v + (s.e - 3.6) * .9) % 12; k = (u // 4).astype(int)
    wood = np.array([rgb(c) for c in (("#EBD5A4", "#9C4A2A", "#5A3822") if not night else ("#B99C68", "#74351F", "#3E2617"))])[k % 3]; cut = np.minimum(u % 4, 4 - u % 4)
    s.lay("#1A0E06", soft((7.2 - s.e) * 1.2) * .35); m = soft((6.4 - s.e) * 3); s.lay(rgb("#4A2C1A") if not night else rgb("#2C1A10"), m); s.lay(np.clip(wood * (.86 + .24 * grain[..., None]), 0, 1), soft((1.9 - np.abs(s.e - 3.6)) * 3)); s.lay("#2A160A", soft((.16 - cut) * 4) * soft((1.9 - np.abs(s.e - 3.6)) * 3) * .8)
    for at in (1.45, 5.75): s.lay("#F3E2B8" if not night else "#C6AC78", soft((.26 - np.abs(s.e - at)) * 4))
    s.lay("#FFF3D6", soft((.3 - np.abs(s.e - .35)) * 3) * np.clip(s.up + .4, 0, 1) * .55)


def cane(s, night, dock):
    """A stick of candy cane laid round the card: white sugar with wide and thin red stripes that wind round it, and a wet light along its back."""
    v = around(s, 24, 6.0); q = (s.e - 3.4) / 3.0; bend = np.arcsin(np.clip(q, -1, 1)) * 2.6; u = (v + bend) % 12; m = soft((3.0 - np.abs(s.e - 3.4)) * 3)
    s.lay("#0A1420", soft((7.6 - s.e) * 1.1) * .32); s.lay("#FFF9F2" if not night else "#D9CEC8", m)
    for at, wide in ((3.2, 2.1), (8.0, .5), (9.8, .5)): s.lay("#D81E34" if not night else "#A81A2C", soft((wide - np.abs(u - at)) * 2.6) * m)
    s.lay("#4A0A18", m * np.clip(np.abs(q), 0, 1) ** 3 * .42); s.lay("#4A0A18", m * np.clip(-(s.up + s.left) / 1.4 * -q, 0, 1) * .18)
    s.lay("#FFFFFF", soft((.42 - np.abs(s.e - 2.5)) * 2.6) * (.45 + .45 * np.clip((s.up + s.left) / 1.4, 0, 1)) * (.9 if not night else .6))


def lamps(s, night, dock):
    """The lamp rail of a fairground: a band of red tin with a yellow line at each side, a bright bend along the outside, and round bulbs that burn at night."""
    v = around(s, 24, 6.0); u = v % 8 - 4; q = np.hypot(u, s.e - 3.5); m = soft((6.6 - s.e) * 3); red = "#CC2B25" if not night else "#7E1A1C"
    s.lay("#0A1420", soft((7.6 - s.e) * 1.1) * .34); s.lay(red, m); s.lay("#3A070A", m * np.clip((s.e - 3.2) / 3.4, 0, 1) * .35 + m * np.clip(-(s.up + s.left) / 1.4, 0, 1) * .16)
    for at in (1.0, 6.0): s.lay("#F5BE3C" if not night else "#A87C28", soft((.42 - np.abs(s.e - at)) * 4))
    s.lay("#FFFFFF", soft((.26 - np.abs(s.e - .35)) * 4) * np.clip((s.up + s.left) / 1.4 + .3, 0, 1) * (.8 if not night else .4))
    if night: s.lay("#FF9A2E", np.exp(-(q / 2.3) ** 2) * .85 * m)
    s.lay("#3A070A", soft((1.85 - q) * 3) * .7); s.lay("#FFF6DC" if not night else "#FFE7A6", soft((1.5 - q) * 3)); s.lay("#D8A860" if not night else "#FFC24E", soft((1.5 - q) * 3) * np.clip((u + s.e - 3.5) / 2.2, 0, 1) * .8); s.lay("#FFFFFF", soft((.5 - np.hypot(u + .5, s.e - 3.0)) * 4))


def blanket(s, night, dock):
    """The edge of a piece of thick wool felt, closed with blanket stitch: a strand of yarn runs along the rim and turns inward at every stitch."""
    v = around(s, 24, 6.0); n = np.random.default_rng(5).normal(0, 1, s.e.shape); n = sum(np.roll(n, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 3
    s.lay("#0A1420", soft((9.0 - s.e) * .8) * .20); wool = "#C8352E" if not night else "#8A2A2E"; m = soft((7.4 + n * .12 - s.e) * 3)
    s.lay(wool, m); s.lay("#2A0508", m * np.clip(.5 + n * .3, 0, 1) * .28); s.lay("#FFFFFF", m * np.clip(n * .3, 0, 1) * .14); s.lay("#1C0A08", soft((.7 - np.abs(s.e - 7.9)) * 2) * .28)
    u = v % 8 - 4; leg = np.where(s.e > 1.2, np.abs(u - (s.e - 1.2) * .07), 9); d = np.minimum(np.where(s.e < 5.6, leg, 9), np.abs(s.e - 1.2)); y = "#F7EBCF" if not night else "#E3C77C"
    s.lay("#1C0A08", soft((1.25 - np.where(s.e < 6.0, np.minimum(np.abs(u - .35 - (s.e - 1.2) * .07), np.abs(s.e - 1.6)), 9)) * 2) * .34)
    q = soft((.78 - d) * 3.2); s.lay(y, q); s.lay("#6A4A20", q * np.clip(.5 + .5 * np.sin((v + s.e) * 3.6), 0, 1) * .32); s.lay("#FFFFFF", soft((.26 - d) * 3) * .35)


def balls(s, night, dock):
    """Little balls of clay, pressed on side by side along the rim, each with the dent of a finger."""
    v = around(s, 24, 4.2); m = soft((8.2 - s.e) * 3); s.lay("#0A1420", soft((9.3 - s.e) * .8) * .22); s.lay("#6E3FA6" if not night else "#4A2C78", m); s.lay("#FFFFFF", m * np.clip((1.6 - s.e) / 1.6, 0, 1) * np.clip(s.up + s.left, 0, 1) * .22)
    c = ("#DB3A30", "#F3C436", "#2C78CC") if not night else ("#B52F2C", "#D8A62C", "#2660A8"); w = s.e - 4.2
    for k in range(3):
        u = (v - 8 * k) % 24 - 4; r = np.hypot(u * (1, .94, 1.05)[k], w * (1.04, 1, .97)[k]) / 3.35; q = soft((1 - r) * 9) * (np.abs(u) < 4); dome = np.sqrt(np.clip(1 - r * r, 0, 1))
        s.lay("#120818", soft((1.16 - r) * 6) * (np.abs(u) < 4.1) * .38); s.lay(np.clip(rgb(c[k])[None, None] * (.55 + .52 * dome[..., None]), 0, 1), q)
        ring = np.hypot(u + .5, w - .3); s.lay("#120818", q * soft((1.7 - ring) * 1.6) * (.10 + .12 * (np.sin(ring * 9) > 0))); s.lay("#FFFFFF", q * soft((.55 - np.hypot(u + 1.35, w + 1.45)) * 2.2) * (.55 if not night else .32))


def shingles(s, night, dock):
    """Two rows of round wooden shingles, laid over each other as on a roof, from the rim inward."""
    v = around(s, 24, 4.0); c = ("#B4472E", "#C9603A", "#9A3A2A", "#BE7044") if not night else ("#6E2E2C", "#80402F", "#5C2628", "#7A4C38")
    s.lay("#0A1420", soft((10.2 - s.e) * .8) * .22)
    for at, long, half in ((4.0, 5.0, 3), (-1.0, 6.0, 0)):
        u = (v + half) % 6 - 3; k = (np.floor((v + half) / 6) % 4).astype(int); low = at + long - (u / 3) ** 2 * 1.7; q = soft((low - s.e) * 3) * (s.e > at - .5)
        s.lay("#1A0A08", soft((low + 1.0 - s.e) * 1.6) * (s.e > at) * .34); tone = np.stack([rgb(x) for x in c])[(k + half) % 4]; deep = np.clip((s.e - at) / long, 0, 1)
        s.lay(np.clip(tone * (.74 + .40 * deep[..., None]), 0, 1), q); s.lay("#1A0A08", q * (.10 + .10 * np.sin(u * 5.2 + k * 1.7)) * .8); s.lay("#1A0A08", q * soft((.30 - (3 - np.abs(u))) * 4) * .6); s.lay("#FFE3C0", q * soft((.45 - np.abs(low - .5 - s.e)) * 3) * (.42 if not night else .22))


def pennants(s, night, dock):
    """Little triangles of colored paper along the rim, points inward, each creased down the middle: one half in the light, one in the shade."""
    v = around(s, 24, 4.2); c = ("#E0343A", "#F4C330", "#14988F", "#2C66D6") if not night else ("#B22A34", "#D2A22C", "#107A76", "#2450A8"); band = soft((3.0 - s.e) * 3)
    u = v % 6 - 3; k = (np.floor(v / 6) % 4).astype(int); tip = 9.4 - np.abs(u) * 2.15; s.lay("#0A1420", soft((tip + 1.8 - s.e) * .6) * .30); q = soft((tip - s.e) * 1.25); tone = np.stack([rgb(x) for x in c])[k]
    lit = np.where(u < 0, 1.10, .80) + .10 * np.clip(s.e / 9, 0, 1); s.lay(np.clip(tone * lit[..., None], 0, 1), q); s.lay("#FFFFFF", q * soft((.28 - np.abs(u + .1)) * 4) * .38)
    n = np.random.default_rng(3).normal(0, 1, s.e.shape); n = sum(np.roll(n, (i, j), (0, 1)) for i in (0, 1) for j in (0, 1)) / 2; s.lay("#1A1020", q * np.clip(n * .3, 0, 1) * .10)
    s.lay("#0A1420", soft((4.0 - s.e) * 1.2) * .26); s.lay("#F6EAD0" if not night else "#B7A98C", band); s.lay("#FFFFFF", soft((.5 - np.abs(s.e - .6)) * 3) * .5); s.lay("#6A5030", soft((.35 - np.abs(s.e - 2.6)) * 3) * .28)


def wash(s, night, dock):
    """One stroke of a wet brush around the card: a little uneven, darker where it dried at its two edges, with deeper pools of color in it."""
    v = around(s, 24, 4.0); w = lambda k, p: np.sin(v * 2 * np.pi * k / 24 + p); a = 1.5 + .16 * w(1, .4) + .13 * w(3, 1.1) + .10 * w(5, 2.0); b = 7.2 + .22 * w(1, 2.2) + .18 * w(2, .3) + .14 * w(4, 1.7) + .10 * w(7, .8)
    n = np.random.default_rng(11).normal(0, 1, s.e.shape); g = n
    for _ in range(16): n = sum(np.roll(n, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
    for _ in range(2): g = sum(np.roll(g, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 3
    n, g = n / n.std(), g / g.std(); d = np.minimum(s.e - a, b - s.e); m = soft(d * 2.4); c, r = (rgb("#2C8289"), rgb("#2F5F9A")) if not night else (rgb("#4C86B8"), rgb("#6E7CC0")); k = np.clip(.42 + .30 * n, 0, 1)[..., None]; c = c * (1 - k) + r * k
    s.lay(np.clip(c, 0, 1), m * np.clip(.60 + .13 * n + .06 * g, 0, 1)); s.lay(np.clip(c * (.62 if not night else 1.2), 0, 1), m * np.exp(-((d - .42) / .42) ** 2) * .60)


def shells(s, night, dock):
    """A crocheted border of shell stitch: a chain runs along the rim, and from every eighth of it five plump stitches fan out inward."""
    v = around(s, 24, 5.0); u = (v % 8) - 4; e = s.e; k = (np.floor(v / 8) % 3).astype(int); c = ("#CF4436", "#E8A534", "#2C8A86") if not night else ("#A63A34", "#C48A30", "#267672"); tone = np.stack([rgb(x) for x in c])[k]
    best = np.full(e.shape, 9.0); along = np.zeros(e.shape)
    for t in (-64, -33, 0, 33, 64):
        t = np.radians(t); dx, dy = np.sin(t), np.cos(t); a = np.clip(u * dx + (e - 2.6) * dy, .5, 4.7); d = np.hypot(u - a * dx, e - 2.6 - a * dy) - (.52 + .62 * np.sin(np.clip(a / 4.9, 0, 1) * np.pi * .78)); m = d < best; best = np.where(m, d, best); along = np.where(m, a, along)
    s.lay("#0A1420", soft((1.2 - best) * .9) * .34); q = soft(-best * 4); twist = .5 + .5 * np.sin(along * 4.6 + u * 1.3); s.lay(np.clip(tone * (.80 + .16 * twist + .26 * np.clip(-best * 1.3, 0, 1))[..., None], 0, 1), q); s.lay("#14060A", q * soft((.28 + best) * 5) * .38)
    w = (v % 4) - 2; d = np.hypot(w * .56, (e - 1.6) * 1.0 + w * .16) - .98; y = rgb("#F4E7CD" if not night else "#CDBE9E"); q = soft(-d * 4); s.lay("#14060A", soft((.5 - d) * 2) * .30)
    s.lay(np.clip(y * (.84 + .14 * np.sin((w + e) * 4.2) + .12 * np.clip(-d, 0, 1))[..., None], 0, 1), q)


def raised(s, night, dock):
    """A raised piece of plain plastic: light at the top and left, black at the right and foot, and a pressed line within."""
    k = np.floor(s.e / 2); lit = s.x + s.y < 104; a = ("#FFFFFF", "#C0C0C0", "#808080", "#000000") if not night else ("#C0C0C0", "#0000FF", "#000000", "#000000"); face = "#C0C0C0" if not night else "#000080"
    s.lay(a[0], (k == 0) & lit); s.lay(a[3], (k == 0) & ~lit); s.lay(a[1], (k == 1) & lit); s.lay(a[2], (k == 1) & ~lit); s.lay(face, (k == 2) | (k == 3)); s.lay(a[2], (k == 4) & lit); s.lay(a[0] if not night else a[1], (k == 4) & ~lit)


def hedge(s, night, dock):
    """A clipped hedge around the card: small leaves of box in three layers, and a daisy now and then. Along the edges it repeats after 24 units."""
    g = np.random.default_rng(29); r = s.r; far = np.pi / 2 * r; spots = []
    def at(k, u, e):                                    # the place u along side k and its corner, e inside; and the direction of the edge there
        if u < 104 - 2 * r:
            x, y, t = r + u, e, 0.0
        else:
            t = (u - (104 - 2 * r)) / r; x, y = 104 - r + (r - e) * np.sin(t), r - (r - e) * np.cos(t)
        for _ in range(k):
            x, y = 104 - y, x
        return x, y, t + k * np.pi / 2
    for k in range(4):
        for layer, (many, lo, hi) in enumerate(((46, .4, 5.9), (44, .5, 5.2), (34, .7, 4.6))):
            part = [(b, e, *g.random(3)) for b, e in zip((np.arange(many) + g.random(many) * .8) * 24 / many, g.uniform(lo, hi, many))]; n = round(many * far / 24)
            all_ = [(layer, i / many, b - r % 24 + 24 * j, *q) for i, (b, *q) in enumerate(part) for j in range(-1, 6)]; all_ = [q for q in all_ if 0 <= q[2] < 104 - 2 * r]
            all_ += [(layer, i / n, 104 - 2 * r + (i + g.random() * .8) * far / n, g.uniform(lo, hi), *g.random(3)) for i in range(n)]; spots += [(o[:2], at(k, *o[2:4]), o[4:], layer, o[3]) for o in all_]
    s.lay("#0B1A10" if not night else "#050E16", soft((6.4 - s.e) * 1.1) * soft(s.e * 3) * .30); s.lay("#17351C" if not night else "#0E2430", soft((5.2 - s.e) * 2.2) * soft(s.e * 3))
    low, high = [rgb(c) for c in (("#2E6530", "#8DBB4E") if not night else ("#1F4550", "#5E8E92"))]
    def patch(x, y, w):
        a, b = max(0, int((y - w) * 3)), max(0, int((x - w) * 3)); z = np.s_[a:int((y + w) * 3) + 2, b:int((x + w) * 3) + 2]; q = Sheet.__new__(Sheet); q.x, q.y, q.c, q.a = s.x[z] - x, s.y[z] - y, s.c[z], s.a[z]; return z, q
    for _, (x, y, t), (turn, tone, size), layer, e in sorted(spots, key=lambda o: o[0]):
        z, q = patch(x, y, 3.2); t = t + (turn - .5) * 2.4 * np.clip(.3 + e * .3, 0, 1); ca, sa = np.cos(t), np.sin(t); p, w = q.x * ca + q.y * sa, q.y * ca - q.x * sa; long = 1.45 + .55 * size
        d = np.abs(w) - (.40 + .28 * long) * np.clip(1 - (p / long) ** 2, 0, 1); a = soft(-d * 3) * (np.abs(p) < long)
        q.lay("#06120A", soft((.35 - d) * 2) * (np.abs(p) < long + .3) * .30); light = np.clip(.10 + .22 * layer + .30 * tone - .16 * (q.x + q.y) + (.16 if w.size else 0) * np.sign(w * (ca + sa)) - .035 * e, 0, 1)[..., None]
        q.lay(low * (1 - light) + high * light, a); q.lay(high, soft((.13 - np.abs(w)) * 3) * a * .45); s.c[z], s.a[z] = q.c, q.a
    for k in range(4):
        for u, e in ((104 - 2 * r + far * .30, 3.0), (104 - 2 * r + far * .78, 3.6)):
            x, y, t = at(k, u, e); z, q = patch(x, y, 3.4); d = np.hypot(q.x, q.y); v = np.arctan2(q.y, q.x) + k; petal = 2.15 * (.62 + .38 * np.abs(np.cos(v * 5.5)) ** .6) - d
            q.lay("#06120A", soft((petal + .5) * 1.6) * .4); white = rgb("#FFFDF4" if not night else "#C9D6DC"); q.lay(white * np.clip(1.02 - .05 * (q.x + q.y) - .20 * (d < 1.0), 0, 1)[..., None], soft(petal * 3)); q.lay("#F2B632" if not night else "#C79A3E", soft((.82 - d) * 3)); q.lay("#FFE48A" if not night else "#E8C66C", soft((.36 - np.hypot(q.x + .2, q.y + .2)) * 3) * .8); s.c[z], s.a[z] = q.c, q.a


def cane(s, night, dock):
    """The frame of a lantern: a rod of split cane with a joint every twelve units, tied with thread, and the glow of the flame on the paper beside it."""
    v = around(s, 12, 2.4); u = (v % 12) - 6; e = s.e; inside = soft(e * 3)
    s.lay("#FFB02E" if not night else "#FF9A3C", np.exp(-(np.maximum(e - 3.4, 0) / 3.6) ** 1.3) * (e > 2) * (.50 if not night else .55)); s.lay("#E8452C", np.exp(-(np.maximum(e - 3.4, 0) / 1.5) ** 1.4) * (e > 2) * .34)
    thick = 1.72 + .26 * np.exp(-(np.abs(u) / .55) ** 2); d = np.abs(e - 2.1) - thick; a = soft(-d * 3) * inside; s.lay("#1A0E08", soft((.7 - d) * 1.6) * inside * .32)
    k = np.clip((e - 2.1) / thick, -1, 1); side = np.sqrt(1 - k * k * .92); lit = np.clip(.16 + .74 * side - .30 * k * (s.up + s.left) * -1 * .7, 0, 1.15); c = rgb("#C98F4C" if not night else "#8A6040")
    grain = .05 * np.sin(e * 9.0 + np.sin(v * np.pi / 6) * .8) + .03 * np.sin(e * 17.0); s.lay(np.clip(c * (lit * 1.32 + grain)[..., None], 0, 1), a)
    s.lay("#5A3318", a * np.exp(-((np.abs(u) - .42) / .22) ** 2) * .7); s.lay("#FFE2A8" if not night else "#D9A870", a * np.exp(-(u / .26) ** 2) * .5 * side)
    w = np.abs(np.abs(u) - 6); tie = soft((.95 - w) * 3) * soft((2.15 - np.abs(e - 2.1)) * 3) * inside; red = rgb("#C8402E" if not night else "#A8382E")
    s.lay("#1A0E08", soft((1.3 - w) * 2) * soft((2.4 - np.abs(e - 2.1)) * 2) * inside * .35); s.lay(np.clip(red * (.70 + .45 * side * (.72 + .28 * np.cos(w * 9.2)))[..., None], 0, 1), tie)


def strand(s, night, dock):
    """Glass beads on silver wire: a long one and a small golden one in turns, each with its own light and the color that glows on its far side."""
    v = around(s, 12, 3.4) % 12; o = 3.4 - s.e; inside = soft(s.e * 3)
    s.lay("#4A5668", soft((.62 - np.abs(o)) * 3) * inside); s.lay("#F2F6FA" if not night else "#A9B6CC", soft((.28 - np.abs(o - .15)) * 4) * inside)
    for at, a, b, power, c, glow in ((4, 3.55, 2.75, 3.2, "#0E8F92", "#7FE6DC"), (10, 1.95, 2.0, 2.2, "#D9941E", "#FFE08A")):
        u = (v - at + 6) % 12 - 6; p = (np.abs(u / a) ** power + np.abs(o / b) ** 2.2) ** (1 / 2.2); d = (1 - p) * b; on = soft(d * 3) * inside
        dx, dy = u * s.up - o * s.left, -u * s.left - o * s.up                     # on the screen, away from the middle of the bead
        s.lay("#0C1420", np.exp(-(np.maximum(-d - .1, 0) / .8) ** 1.5) * inside * .30)
        lit = np.clip(.92 - .20 * (dx + dy) / b - .42 * np.clip(p, 0, 1) ** 5, 0, 1.2) * (1 if not night else .74); s.lay(np.clip(rgb(c) * lit[..., None], 0, 1), on)
        s.lay(glow, on * np.exp(-(((dx - .30 * b) ** 2 + (dy - .42 * b) ** 2) / (.50 * b) ** 2)) * (.80 if not night else .55))
        s.lay("#FFFFFF", on * soft((.21 * b - np.hypot(dx + .34 * b, dy + .42 * b)) * 4) * (.95 if not night else .70))


def binding(s, night, dock):
    """The bound edge of a quilt: scraps of printed cotton sewn end to end, plump, with a dark piping inside and a line of stitches along the middle."""
    v = around(s, 24, 3.2) % 24; w = 6.2; inside = soft(s.e * 3) * soft((w - s.e) * 3); k = 1 if not night else .70; o = s.e - w / 2; n = (v // 6).astype(int) % 4; u = v % 6 - 3
    s.lay("#0C1420", np.exp(-(np.maximum(s.e - w, 0) / 1.0) ** 1.4) * soft(s.e * 3) * .34)
    for i, (c, two) in enumerate((("#CC3F38", "#F2B8A4"), ("#F0D9A0", "#D9A94A"), ("#2A8C90", "#9AD6D2"), ("#E6A72E", "#FBE3A0"))):
        here = inside * (n == i); bump = 1.06 - .34 * np.clip(np.abs(o) / (w / 2), 0, 1) ** 3 - .34 * np.clip(np.abs(u) / 3, 0, 1) ** 8 - .07 * (s.up + s.left)
        if i % 2 == 0: p = soft((.52 - np.hypot((u + 3) % 2 - 1, (o + 3) % 2 - 1)) * 4)
        else: p = .55 * soft((.42 - np.abs((u + 3) % 2 - 1)) * 4) + .45 * soft((.42 - np.abs((o + 3) % 2 - 1)) * 4)
        c = rgb(c) * (1 - p[..., None] * .75) + rgb(two) * p[..., None] * .75; s.lay(np.clip(c * bump[..., None] * k, 0, 1), here)
    s.lay("#FFF6E2", inside * soft((.26 - np.abs(o)) * 5) * soft((.62 - np.abs(v % 2 - 1)) * 5) * (.95 if not night else .72))
    s.lay("#26375F" if not night else "#8FA4D6", soft(s.e * 3) * soft((.62 - np.abs(s.e - w)) * 4))


def snips(s, night, dock):
    """Strips of warm paper cut by hand and laid over each other, with a dry stroke of ink on every second one."""
    v = around(s, 24, 3.2) % 24; k = 1 if not night else .74; t = 2 * np.pi * v / 24; far = 5.9 + .34 * np.sin(t) + .22 * np.sin(2 * t + 1.1) + .16 * np.sin(4 * t + .5)
    s.lay("#0C1018", np.exp(-(np.maximum(s.e - far, 0) / 1.1) ** 1.4) * soft(s.e * 3) * .36)
    for a, b, c, ink in ((12, 24, "#E2D0AA", 1), (-.6, 12.6, "#CC6547", 0)):
        lean = .10 * (s.e - 3); u = (v + 12 - (a + b) / 2) % 24 - 12 - lean; half = (b - a) / 2; on = soft((half - np.abs(u)) * 3.5); body = on * soft(s.e * 3) * soft((far - s.e) * 3)
        if not ink: s.lay("#1A0E08", np.exp(-(np.maximum(np.abs(u) - half, 0) / .7) ** 1.4) * soft(s.e * 3) * soft((far - s.e) * 3) * .42)
        s.lay(np.clip(rgb(c) * k * (1.02 - .05 * (s.up + s.left))[..., None], 0, 1), body); s.lay("#FFF6E0", body * soft((.30 - np.abs(np.abs(u) - half + .30)) * 4) * .30 * k)
        q = u / (half * .72); thick = .56 * np.clip(1 - np.abs(q) ** 3, 0, 1) * (1 - .35 * np.clip(q, 0, 1)); s.lay("#2E231D" if ink or not night else "#EBD9B4", body * soft((thick - np.abs(s.e - 3.1 + .28 * np.sin(2.4 * q))) * 4) * soft((1 - np.abs(q)) * 8) * (.95 if ink else .80))


def plait(s, night, dock):
    """A braided rim of willow: two rows of rods that lean into each other, every fourth one dyed blue."""
    v = around(s, 24, 3.2); k = 1 if not night else .72; w = 6.3; o = s.e - w / 2
    s.lay("#0C1018", np.exp(-(np.maximum(s.e - w, 0) / 1.1) ** 1.4) * soft(s.e * 3) * .40); s.lay("#3A2010", soft(s.e * 3) * soft((w - .5 - s.e) * 3))
    for side in (1, -1):
        for i in range(4):
            u = (v - 6 * i - (3 if side < 0 else 0) + 12) % 24 - 12; y = o - side * w * .235; a = side * .52; p, q = u * np.cos(a) + y * np.sin(a), -u * np.sin(a) + y * np.cos(a)
            d = 1 - (np.abs(p / 3.7) ** 2.6 + np.abs(q / 1.42) ** 2.2) ** (1 / 2.2); on = soft(d * 5) * soft(s.e * 4) * soft((w - s.e) * 4); s.lay("#241208", soft((d + .22) * 4) * soft(s.e * 4) * soft((w - s.e) * 4) * .55)
            c = rgb("#2C66B0" if i == 1 else ("#D9A04A" if (i + side) % 2 else "#C98A35")); lit = np.clip(.70 + .42 * np.clip(d, 0, 1) - .16 * (q / 1.42) * np.sign(s.up + s.left + .01) - .05 * (s.up + s.left), 0, 1.3) * k
            s.lay(np.clip(c * lit[..., None], 0, 1), on); s.lay("#FFF1CF", on * soft((.24 - np.abs(q + .42)) * 4) * soft((2.2 - np.abs(p)) * 2) * .42 * k)


def board(s, night, dock):
    """The cut edge of a cardboard box: brown paper, the wavy core, brown paper, and a rim of poster paint inside that did not quite reach the edge."""
    v = around(s, 6, 3.0); k = 1 if not night else .74; inside = soft(s.e * 3); w = 5.0; t = 2 * np.pi * v / 24
    s.lay("#0C1018", np.exp(-(np.maximum(s.e - 6.7, 0) / 1.1) ** 1.4) * inside * .36)
    reach = 6.6 + .24 * np.sin(4 * t) + .20 * np.sin(7 * t + 1) + .16 * np.sin(11 * t + 2.2); s.lay(np.clip(rgb("#D93A2B") * k * (1.0 + .07 * np.sin(9 * t + s.e * 2.2))[..., None], 0, 1), inside * soft((reach - s.e) * 3))
    s.lay("#C99A5E" if not night else "#8F6C40", inside * soft((w + .5 - s.e) * 3)); s.lay("#4A2A12", inside * soft((s.e - .75) * 4) * soft((w - .75 - s.e) * 4))
    wave = w / 2 + (w / 2 - 1.05) * np.sin(2 * np.pi * v / 6); slope = np.hypot(1, (w / 2 - 1.05) * 2 * np.pi / 6 * np.cos(2 * np.pi * v / 6)); on = inside * soft((.50 - np.abs(s.e - wave) / slope) * 4) * soft((w - .3 - s.e) * 4)
    s.lay(np.clip(rgb("#E3BC84") * k * (1 - .10 * (s.up + s.left))[..., None], 0, 1), on); s.lay("#FFEBC6", inside * (soft((.22 - np.abs(s.e - .42)) * 5) + soft((.18 - np.abs(s.e - w + .1)) * 5)) * .55 * k)


def stepped(s, night, dock):
    """Blue in steps, mixed by fine dots, between a line that is gray at the top and left and black at the right and foot, and a pressed line within."""
    k = np.floor(s.e / 2); lit = s.x + s.y < 104; X, Y = np.floor(s.x / 2).astype(int), np.floor(s.y / 2).astype(int); ramp = ("#CCECFF", "#99CCFF", "#6699FF", "#3366FF") if not night else ("#3366FF", "#0033CC", "#003399", "#000066")
    v = np.clip((s.x + s.y) / 208, 0, 1) * 3 + BAYER[Y % 4, X % 4]; n = np.clip(np.floor(v), 0, 3)
    for i, c in enumerate(ramp): s.lay(c, (k >= 1) & (k <= 4) & (n == i))
    s.lay("#868686" if not night else "#6699FF", (k == 0) & lit); s.lay("#000000", (k == 0) & ~lit); s.lay("#FFFFFF" if not night else "#99CCFF", (k == 1) & lit); s.lay("#003399" if not night else "#000033", (k == 5) & lit); s.lay("#FFFFFF" if not night else "#6699FF", (k == 5) & ~lit)


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def twist(s, night, dock):
    """Two fuzzy wires, pink and violet, twisted into one cord."""
    v = around(s, 12, 3.2); k = 1 if not night else .74; inside = soft(s.e * 3); w = 6.0; m = w / 2 + .35; t = 2 * np.pi * v / 24; u = (s.e - m) / (w / 2)
    hair = .5 * np.sin(17 * t + 3 * s.e) + .4 * np.sin(23 * t - 4 * s.e + 1) + .4 * np.sin(29 * t + 5 * s.e + 2.2)
    s.lay("#0C0A18", np.exp(-(np.maximum(s.e - w - .3, 0) / 1.1) ** 1.4) * inside * .34)
    a = 2 * np.pi * v / 12 + 1.25 * u; p = np.sin(a); high = np.sqrt(np.clip(np.abs(p), 0, 1)); body = inside * soft((w / 2 - .30 * (1 - high) + .28 * hair - np.abs(s.e - m)) * 2.4)
    light = (.52 + .50 * high) * (1 + .10 * hair) * (1 - .22 * np.clip(u, 0, 1) ** 2 + .10 * (s.up + s.left) * np.clip(-u, 0, 1))
    for c, on in (("#FF6BA6", p > 0), ("#8A4AD6", p <= 0)): s.lay(np.clip(rgb(c) * k * light[..., None], 0, 1), body * on)
    s.lay("#FFFFFF", body * np.clip(high - .82, 0, 1) * 1.1 * k * (.6 + .4 * hair))


def scratch(s, night, dock):
    """Black wax over a rainbow, scratched open in short slanted strokes that end round."""
    v = around(s, 6, 3.2); inside = soft(s.e * 3); w = 6.4; t = 2 * np.pi * v / 24; k = 1 if not night else .86
    s.lay("#0C0A10", np.exp(-(np.maximum(s.e - w, 0) / 1.1) ** 1.4) * inside * .34)
    body = inside * soft((w + .16 * np.sin(5 * t) + .14 * np.sin(11 * t + 1.3) - s.e) * 3); s.lay("#19151C", body)
    mx, my = (np.minimum(q - 40, 0) + np.maximum(q - 64, 0) for q in (s.x, s.y)); h = np.arctan2(my, mx) / (2 * np.pi) * 6 % 6; ramp = np.stack([rgb(c) for c in ("#FF3D8B", "#FF7A2F", "#FFC91F", "#7ED32F", "#1FC9B4", "#8A5BFF")]); i = np.floor(h).astype(int) % 6; f = (h - np.floor(h))[..., None]; hue = np.clip((ramp[i] * (1 - f) + ramp[(i + 1) % 6] * f) * k, 0, 1)
    q = (v + .55 * s.e) % 3 - 1.5; long = 2.15 + .30 * np.sin(4 * t + 1) + .22 * np.sin(8 * t); u = np.abs(s.e - w / 2) - long + .8
    s.lay(hue, body * soft((.80 + .10 * np.sin(7 * t + 2 * s.e) - np.hypot(q, np.maximum(u, 0))) * 3.2))


def glaze(s, night, dock):
    """The rim of a dish: thick cobalt glaze that came to rest in a wavy edge, and a strip of bare, speckled clay inside it."""
    v = around(s, 24, 3.2); k = 1 if not night else .74; inside = soft(s.e * 3); w = 6.6; t = 2 * np.pi * v / 24
    s.lay("#0C0A10", np.exp(-(np.maximum(s.e - w, 0) / 1.1) ** 1.4) * inside * .32)
    speck = np.clip(np.sin(9 * t + 5 * s.e) * np.sin(14 * t - 7 * s.e + 1) * np.sin(5 * t + 11 * s.e + 2) - .52, 0, 1) * 4
    s.lay(np.clip(rgb("#C8906A") * k * (1.04 - .10 * (s.e - 4) / 3 - .45 * np.clip(speck, 0, 1))[..., None], 0, 1), inside * soft((w - s.e) * 3))
    rest = 4.6 + .50 * np.sin(2 * t) + .34 * np.sin(3 * t + 1) + .22 * np.sin(5 * t + 2.3); u = np.clip(s.e / rest, 0, 1); high = np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1))
    s.lay("#3A2014", inside * soft((w - s.e) * 3) * np.exp(-(np.maximum(s.e - rest, 0) / .5) ** 1.5) * .45)
    s.lay(np.clip(rgb("#1F4FA8") * k * (.62 + .62 * high + .16 * (s.up + s.left) * (.5 - u))[..., None], 0, 1), inside * soft((rest - s.e) * 3))
    s.lay("#DCE9FF", inside * np.clip(1 - np.abs(s.e - 1.55) / .55, 0, 1) * np.clip(.35 + .5 * (s.up + s.left) + .25 * np.sin(2 * t + .6), 0, 1) * k)


def chips(s, night, dock):
    """A curb of polished cement with chips of stone in it, and a thin brass strip along its inner side."""
    v = around(s, 24, 3.2) % 24; k = 1 if not night else .72; inside = soft(s.e * 3); w = 6.8; brass = 5.5
    s.lay("#0C0A10", np.exp(-(np.maximum(s.e - w, 0) / 1.1) ** 1.4) * inside * .32); body = inside * soft((w - s.e) * 3)
    s.lay(np.clip(rgb("#E9DDCB") * k * (1 + .12 * (s.up + s.left) - .10 * np.exp(-s.e / .8))[..., None], 0, 1), body)
    for a, e, r, turn, c in ((2.0, 1.9, 1.15, .4, "#A8371F"), (5.6, 3.9, .90, 1.3, "#2A5DB0"), (8.4, 1.5, .75, 2.2, "#E8A92E"), (11.3, 3.3, 1.25, .9, "#1F7A5C"), (14.9, 1.7, .95, 2.8, "#C9A98F"), (17.2, 4.1, .70, .2, "#E8644A"), (19.6, 2.2, 1.20, 1.7, "#24305E"), (22.5, 4.0, .80, 2.5, "#7C3A66")):
        x = (v - a + 12) % 24 - 12; y = s.e - e; p = x * np.cos(turn) + y * np.sin(turn); q = -x * np.sin(turn) + y * np.cos(turn); far = np.maximum.reduce([np.abs(p) * .92, np.abs(q) * 1.25, np.abs(p + q) * .80])
        s.lay(np.clip(rgb(c) * k * .96, 0, 1), body * soft((r - far) * 4))
    u = (s.e - (brass + .55)) / .75; s.lay("#3B2410", body * soft((1.15 - np.abs(u)) * 3) * .55)
    s.lay(np.clip(rgb("#D9A441") * k * (1.05 - .30 * u + .22 * (s.up + s.left))[..., None], 0, 1), body * soft((1 - np.abs(u)) * 3))


def ribs(s, night, dock):
    """The edge of a wing: two strips of balsa, red tissue between them with light in it, and a rib every now and then."""
    v = around(s, 12, 3.2) % 12; x = (v + 6) % 12 - 6; k = 1 if not night else .74; inside = soft(s.e * 3); w = 7.0
    s.lay("#120A08", np.exp(-(np.maximum(s.e - w, 0) / 1.1) ** 1.4) * inside * .30); body = inside * soft((w - s.e) * 3)
    glow = np.exp(-((s.e - 3.6) / 1.7) ** 2) * (1 - .55 * np.exp(-(np.abs(x) / 1.6) ** 2))
    s.lay(np.clip(rgb("#D8351F") * k * (.86 + .34 * glow)[..., None] + np.array([.10, .07, .02]) * (glow * k)[..., None], 0, 1), body)
    s.lay("#3A1008", body * np.exp(-(np.maximum(np.abs(x - .35) - .5, 0) / .55) ** 2) * .40)
    u = x / .62; s.lay(np.clip(rgb("#E3C288") * k * (1.02 - .16 * u)[..., None], 0, 1), body * soft((1 - np.abs(u)) * 2.2))
    for mid, half in ((.85, .85), (6.25, .75)):
        u = (s.e - mid) / half; s.lay("#3A1808", body * soft((1.35 - np.abs(u)) * 2) * .38)
        s.lay(np.clip(rgb("#EBCF98") * k * (1.0 - .13 * u + .10 * (s.up + s.left))[..., None], 0, 1), body * soft((1 - np.abs(u)) * 3))


def plain(s, night, dock):
    """Nothing but the card: one thin bright line along the upper edge, as on a sheet of glass, and a breath of shade at the foot."""
    s.line("#FFFFFF", .15, .8, .05 if night else .30); s.lay("#FFFFFF", soft((.9 - np.abs(s.e - .75)) * 1.6) * np.clip(s.up, 0, 1) ** 1.5 * (.42 if night else .95)); s.lay("#06141A", np.exp(-np.maximum(s.e, 0) / 1.6) * soft(s.e * 3) * np.clip(-s.up, 0, 1) * (.34 if night else .16))


def whittled(s, night, dock):
    """A strip of honey-colored wood shaped with a knife, one flat cut beside the other, and a painted line along the inside."""
    v = around(s, 24, 3.2) % 24; k = 1 if not night else .74; inside = soft(s.e * 3); w = 7.0; lit = s.up + s.left
    s.lay("#0E0806", np.exp(-(np.maximum(s.e - w, 0) / 1.1) ** 1.4) * inside * .32); body = inside * soft((w - s.e) * 3)
    shade = np.zeros_like(s.e); ridge = np.zeros_like(s.e)
    for a, b, tone, lean in ((0, 5.2, .06, .5), (5.2, 9.4, -.07, -.4), (9.4, 15.4, .02, .7), (15.4, 19.2, -.03, -.6), (19.2, 24, .08, .3)):
        at = v + lean * (s.e - 2.5); near = np.minimum(np.abs((at - a + 12) % 24 - 12), np.abs((at - b + 12) % 24 - 12)); mine = ((at - a) % 24) < (b - a)
        shade = np.where(mine, tone + .10 * (((at - a) % 24) / (b - a) - .5), shade); ridge = np.where(mine, np.exp(-(near / .28) ** 2), ridge)
    grain = .025 * np.sin(s.e * 5.2 + 1.1 * np.sin(v * np.pi / 12)); u = (s.e - 2.6) / 2.6
    s.lay(np.clip(rgb("#D9A55A") * k * (1.0 + shade + grain - .10 * u + .10 * lit)[..., None], 0, 1), body)
    s.lay("#F6DDA6", body * ridge * .55 * soft((5.0 - s.e) * 2) * k); s.lay("#4A2A12", body * soft((1 - np.abs((s.e - 5.15) / .35)) * 2) * .5)
    s.lay(np.clip(rgb("#C2301F") * k * (1 + .10 * lit)[..., None], 0, 1), body * soft((1 - np.abs((s.e - 6.1) / .85)) * 3))


def riveted(s, night, dock):
    """A frame of beaten copper: a round band with a bright and a dark reflection, a green line in its groove, small brass rivets."""
    v = around(s, 24, 3.2) % 24; x = (v + 12) % 24 - 12; k = 1 if not night else .74; inside = soft(s.e * 3); w = 7.0; lit = s.up + s.left
    s.lay("#0C0708", np.exp(-(np.maximum(s.e - w, 0) / 1.1) ** 1.4) * inside * .34); body = inside * soft((w - s.e) * 3)
    u = (s.e - 2.5) / 2.5; r = np.clip(.52 - .42 * u + .16 * lit, 0, 1)[..., None]
    low, mid, high = rgb("#4E1C0E"), rgb("#CB6A34"), rgb("#FBD3B0")
    metal = np.where(r < .5, low + (mid - low) * (r / .5), mid + (high - mid) * ((r - .5) / .5) ** 1.4)
    dents = np.exp(-((((v + 1.5) % 3 - 1.5) / 1.1) ** 2 + ((s.e - 2.4) / 1.6) ** 2)) * .10
    s.lay(np.clip(metal * k * (1 - dents)[..., None], 0, 1), body)
    s.lay(np.clip(rgb("#3E9A8B") * k * (1 + .12 * lit)[..., None], 0, 1), body * soft((1 - np.abs((s.e - 5.6) / .75)) * 3))
    s.lay("#2A0F08", body * soft((1 - np.abs((s.e - 4.75) / .35)) * 2) * .55); s.lay("#2A0F08", body * soft((1 - np.abs((s.e - 6.65) / .35)) * 2) * .45)
    y = s.e - 2.5; far = np.hypot(x, y); s.lay("#2A0F08", body * soft((1.75 - far) * 2) * .5)
    s.lay(np.clip(rgb("#DDAA44") * k * (1.02 - .22 * y / 1.3 + .10 * lit)[..., None], 0, 1), body * soft((1.3 - far) * 3))


def glassrod(s, night, dock):
    """A frame drawn from one rod of bottle green glass: dark walls, light gathered along the inner side, one thin white reflection, a rare bubble."""
    v = around(s, 24, 3.2); w = 7.0; inside = soft(s.e * 3); body = inside * soft((w - s.e) * 3); lit = s.up + s.left; k = 1 if not night else .84
    s.lay("#0B4A40", np.exp(-(np.maximum(s.e - w, 0) / 1.6) ** 1.3) * inside * (.26 if not night else .4))
    u = np.clip(s.e / w, 0, 1); wall = np.clip(np.maximum(1 - s.e / 1.3, 1 - (w - s.e) / 1.0), 0, 1) ** .8
    dark, mid, glow = rgb("#06382F"), rgb("#1B8069"), rgb("#8FE6B8")
    g = np.exp(-((u - .70) / .17) ** 2) * (.92 - .20 * lit)
    c = mid + (rgb("#0D5A4B") - mid) * np.exp(-((u - .42) / .14) ** 2)[..., None] * .75
    c = c + (glow - c) * np.clip(g, 0, 1)[..., None]; c = c + (dark - c) * wall[..., None] * .92
    s.lay(np.clip(c * k, 0, 1), body)
    s.lay("#FFFFFF", body * np.exp(-((s.e - 1.95) / .34) ** 2) * np.clip(.50 + .48 * lit, .10, .97) * k)
    x = (v - 7 + 12) % 24 - 12; far = np.hypot(x, s.e - 4.1)
    s.lay("#C9FFE4", body * soft((.22 - np.abs(far - .5)) * 4) * .5)


def quilted(s, night, dock):
    """The hem of a down jacket: a broad roll of orange nylon and a narrow blue one beside it, a seam between them, the cloth gathered finely along it."""
    v = around(s, 24, 3.2); lit = s.up + s.left; k = 1 if not night else .80; inside = soft(s.e * 3); w, cut = 8.6, 5.3
    gather = .5 * np.sin(v * 2 * np.pi / 3) + .3 * np.sin(v * 2 * np.pi / 4.8 + 1.1) + .35 * np.sin(v * 2 * np.pi / 8 + 2.0)
    s.lay("#0A0C18", np.exp(-(np.maximum(s.e - w, 0) / 1.4) ** 1.4) * inside * .32)
    for a, b, low, mid, high in ((0, cut, "#8E2C06", "#F0621B", "#FFBE8C"), (cut, w, "#0E2468", "#2C5FE0", "#9CBBFF")):
        half = (b - a) / 2; u = (s.e - a - half) / half; body = inside * soft((s.e - a) * 3) * soft((b - s.e) * 3); seam = np.exp(-np.abs(s.e - cut) / 1.5)
        r = np.clip(.62 - .22 * u - .42 * u ** 2 + .17 * lit + gather * seam * .30 + gather * .035, 0, 1)[..., None]; low, mid, high = rgb(low), rgb(mid), rgb(high)
        c = np.where(r < .5, low + (mid - low) * (r / .5), mid + (high - mid) * ((r - .5) / .5) ** 1.4); s.lay(np.clip(c * k, 0, 1), body)
    s.lay("#140A20", inside * np.exp(-((s.e - cut) / .34) ** 2) * (.55 + .35 * soft(np.sin(v * 2 * np.pi / 1.5) * 2)))


def impasto(s, night, dock):
    """One long stroke of ocher laid over a red one: fine lines the knife drew along the edge, white half mixed in, a soft raised ridge where it ran out."""
    v = around(s, 24, 3.2) * 2 * np.pi / 24; lit = s.up + s.left; k = 1 if not night else .78; inside = soft(s.e * 3)
    red = 8.2 + .22 * np.sin(v + .6) + .08 * np.sin(2 * v + 2.1); top = 5.7 + .24 * np.sin(v + 2.4) + .07 * np.sin(3 * v + .4)
    s.lay("#1A0C10", np.exp(-(np.maximum(s.e - red, 0) / 1.3) ** 1.4) * inside * .32)
    for edge, low, mid, high in ((red, "#7E1E14", "#D2412A", "#F39A6A"), (top, "#B26A12", "#EDAF34", "#FFF0C4")):
        body = inside * soft((edge - s.e) * 2.5); drift = s.e + .10 * np.sin(v + .9)
        hair = .5 + .22 * np.sin(drift * 4.1) + .16 * np.sin(drift * 7.3 + 1.2) + .16 * np.sin(drift * 2.2 + .5 * np.sin(v)); ridge = np.exp(-((edge - s.e - .85) / .55) ** 2)
        r = np.clip(.18 + .55 * hair + .13 * lit + ridge * (.42 - .16 * lit) - .30 * np.exp(-((edge - s.e - .05) / .4) ** 2), 0, 1)[..., None]
        low, mid, high = rgb(low), rgb(mid), rgb(high); c = np.where(r < .5, low + (mid - low) * (r / .5), mid + (high - mid) * ((r - .5) / .5) ** 1.3)
        s.lay("#3A0E0A", inside * np.exp(-(np.maximum(s.e - edge, 0) / .8) ** 1.4) * soft((red - s.e) * 3) * .45); s.lay(np.clip(c * k, 0, 1), body)


def birchen(s, night, dock):
    """A thin birch branch bent all the way round: white bark with short dark marks across it, a narrow rim of moss on its inner side."""
    v = around(s, 24, 3.2) % 24; lit = s.up + s.left; k = 1 if not night else .74; inside = soft(s.e * 3); turn = 2 * np.pi / 24
    moss = 8.3 + .35 * np.sin(v * turn * 3 + .5) + .25 * np.sin(v * turn * 5 + 1.9); w = 6.2
    s.lay("#0A0D08", np.exp(-(np.maximum(s.e - moss, 0) / 1.4) ** 1.4) * inside * .32)
    tuft = .5 + .26 * np.sin(v * turn * 9 + s.e * 2.3) + .24 * np.sin(v * turn * 14 - s.e * 3.1 + 1); green = np.clip(.25 + .5 * tuft + .14 * lit, 0, 1)[..., None]
    s.lay(np.clip((rgb("#36561A") + (rgb("#A5CC4A") - rgb("#36561A")) * green) * k, 0, 1), inside * soft((moss - s.e) * 2.5))
    u = (s.e - w / 2) / (w / 2); r = np.clip(.70 - .24 * u - .46 * u ** 2 + .15 * lit + .05 * np.sin(v * turn * 4 + .6), 0, 1)[..., None]
    low, mid, high = rgb("#6E5A44"), rgb("#D9C9AA"), rgb("#FFFAEC"); c = np.where(r < .5, low + (mid - low) * (r / .5), mid + (high - mid) * ((r - .5) / .5)); body = inside * soft((w - s.e) * 3)
    s.lay("#141C0A", inside * np.exp(-(np.maximum(s.e - w, 0) / .7) ** 1.4) * soft((moss - s.e) * 3) * .5); s.lay(np.clip(c * k, 0, 1), body)
    for at, y, long, wide in ((3.0, 2.2, 2.3, .46), (4.9, 4.6, 1.0, .26), (13.4, 4.1, 1.7, .36), (19.6, 1.4, 1.2, .28)):
        x = (v - at + 12) % 24 - 12; s.lay("#2E2018", body * soft((1 - np.hypot(x / wide, (s.e - y) / long)) * 1.6) * .85)


def waxen(s, night, dock):
    """A soft roll of wax, a little uneven on its inner side: ivory by day like the candle on the sill; by night the light comes through it, bright inside and deep amber at the outer edge."""
    v = around(s, 24, 3.2) % 24; lit = s.up + s.left; inside = soft(s.e * 3); turn = 2 * np.pi / 24; w = 6.6 + .30 * np.sin(v * turn + .7) + .14 * np.sin(v * turn * 2 + 2.1)
    s.lay("#FFB347" if night else "#5A3210", np.exp(-(np.maximum(s.e - w, 0) / (3.2 if night else 1.3)) ** 1.2) * inside * (.34 if night else .30))
    u = np.clip(s.e / w, 0, 1); low, mid, high = (rgb("#8E3F08"), rgb("#EE9A2C"), rgb("#FFE3A0")) if night else (rgb("#B99A6A"), rgb("#EAD6AC"), rgb("#FFF8E6"))
    r = np.clip(.16 + .72 * u ** 1.15 + .10 * lit, 0, 1)[..., None]; c = np.where(r < .5, low + (mid - low) * (r / .5), mid + (high - mid) * ((r - .5) / .5)); body = inside * soft((w - s.e) * 2.6)
    s.lay(np.clip(c, 0, 1), body); s.lay("#8A4208" if night else "#8C6E42", body * np.exp(-((s.e - w) / .55) ** 2) * .42); s.lay("#FFFFFF", body * np.exp(-((s.e - 1.9) / .75) ** 2) * np.clip(.20 + .45 * lit, 0, .6))


def goldseam(s, night, dock):
    """A rounded rim of cream glaze, bare clay at its outer edge. It broke once at the lower right corner, and one thin seam of gold holds it."""
    w = 5.4; lit = s.up + s.left; inside = soft(s.e * 3); body = inside * soft((w - s.e) * 2.6); u = np.clip(s.e / w, 0, 1)
    s.lay("#000000" if night else "#5A3A1E", np.exp(-(np.maximum(s.e - w, 0) / 1.5) ** 1.2) * inside * (.45 if night else .24))
    low, high = (rgb("#8F7B5C"), rgb("#DCCBA8")) if night else (rgb("#CDB88F"), rgb("#FFFBF0")); round_ = np.sin(np.pi * u ** .8)
    s.lay(low + (high - low) * np.clip(.34 + .52 * round_ + .20 * lit, 0, 1)[..., None], body); s.lay("#FFFFFF", body * np.exp(-((s.e - 2.0) / .5) ** 2) * np.clip(lit, 0, 1) * (.35 if night else .8))
    s.lay("#7C5636" if night else "#B98A5C", inside * soft((.95 - s.e) * 3))
    k = .92 if dock else 1; way = [(104 - a * k, 104 - b * k) for a, b in ((-1, 36), (3, 34.2), (6.5, 31), (8.2, 26.5), (10.8, 22.8), (15.2, 20.4), (18.2, 17.6), (19.6, 12.6), (21.4, 8.8), (24.6, 6.4), (26.2, 3.2), (26.8, -1))]
    d, side = np.full((N, N), 99.), np.zeros((N, N))
    for (x0, y0), (x1, y1) in zip(way, way[1:]):
        dx, dy = x1 - x0, y1 - y0; g = np.hypot(dx, dy); t = np.clip(((s.x - x0) * dx + (s.y - y0) * dy) / g ** 2, 0, 1); ox, oy = s.x - x0 - t * dx, s.y - y0 - t * dy; h = np.hypot(ox, oy); near = h < d; d = np.where(near, h, d); side = np.where(near, -(ox + oy) / 1.41, side)
    thick = .78 + .16 * np.sin(s.x * .9 + 1) + .10 * np.sin(s.y * 1.7); s.lay("#2A1608", np.exp(-(np.maximum(d - thick, 0) / .55) ** 1.3) * inside * (.5 if night else .30))
    tone = np.clip(.52 + side / thick * .42, 0, 1)[..., None]; dark, gold, pale = rgb("#A66A14"), rgb("#E6A936"), rgb("#FFE59A")
    s.lay(np.where(tone < .5, dark + (gold - dark) * tone * 2, gold + (pale - gold) * (tone * 2 - 1)), inside * soft((thick - d) * 3))


def facet(s, night, dock):
    """The rim of one large cut stone in a fine gold setting. Each side is one plane and each corner is three, so the light from the upper left meets every one of them differently."""
    inside = soft(s.e * 3); turn = np.arctan2(s.up, s.left); step = np.pi / 6; plane = np.round(turn / step) * step; lit = np.cos(plane - np.pi / 4)
    low, mid, high = (rgb("#24114C"), rgb("#54299A"), rgb("#A98AE0")) if night else (rgb("#7A48C4"), rgb("#B794EA"), rgb("#F7F0FF"))
    def shade(v): v = np.clip(v, 0, 1)[..., None]; return np.where(v < .5, low + (mid - low) * v * 2, mid + (high - mid) * (v * 2 - 1))
    s.lay("#000000" if night else "#3A2260", np.exp(-(np.maximum(s.e - 6.2, 0) / 1.2) ** 1.2) * inside * (.45 if night else .20))
    s.lay(shade(.50 + .40 * lit), inside * soft((6.2 - s.e) * 3)); s.lay(shade(.52 - .34 * lit), soft((s.e - 3.9) * 3) * soft((6.2 - s.e) * 3))
    s.lay("#FFFFFF", np.exp(-((s.e - 3.9) / .32) ** 2) * inside * np.clip(.30 + .45 * lit, .08, .8)); s.lay("#FFFFFF", np.exp(-((s.e - 6.1) / .28) ** 2) * (.16 if night else .55))
    gold = np.clip(.5 + .42 * lit, 0, 1)[..., None]; s.lay(rgb("#8A5410") + (rgb("#FFD978") - rgb("#8A5410")) * gold, inside * soft((1.15 - s.e) * 3))


def inlay(s, night, dock):
    """A rim of polished lacquer, green by day and black by night, with one thin line of shell let into it: rose where the light comes from, green on the far side."""
    w = 6.4; inside = soft(s.e * 3); body = inside * soft((w - s.e) * 3); lit = (s.up + s.left) / 1.41
    s.lay("#000000" if night else "#1B2C26", np.exp(-(np.maximum(s.e - w, 0) / 1.3) ** 1.2) * inside * (.5 if night else .22))
    s.lay("#0B0C12" if night else "#0B4433", body); s.lay("#5A6A9A" if night else "#4FA88A", inside * np.exp(-((s.e - .5) / .5) ** 2) * np.clip(.35 + .65 * lit, .10, 1))
    s.lay("#FFFFFF", body * np.exp(-((s.e - 1.7) / .42) ** 2) * np.clip(lit - .35, 0, 1) * (.75 if night else .85))
    t = np.clip(.5 + .5 * lit, 0, 1)[..., None]; far, mid, near = rgb("#3FB9B4"), rgb("#CFC4F2"), rgb("#FFE3D2")
    shell = np.where(t < .5, far + (mid - far) * t * 2, mid + (near - mid) * (t * 2 - 1)); line = soft((.85 - np.abs(s.e - 4.2)) * 3)
    s.lay("#000000", soft((1.15 - np.abs(s.e - 4.2)) * 3) * .45); s.lay(shell, line); s.lay("#FFFFFF", np.exp(-((s.e - 3.8) / .22) ** 2) * .30)


def sandrim(s, night, dock):
    """A low wall of packed sand with a groove drawn along it and loose grains at its foot; one small shell is pressed into the lower right corner."""
    rng = np.random.default_rng(12); tile = lambda n: np.tile(rng.random((n, n)), (N // n + 1, N // n + 1))[:N, :N]; g = tile(72); box = lambda q: sum(np.roll(q, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9; near = box(box(g)); near = .5 + (near - .5) * 1.6; some = lambda q, at: np.clip((q - at) / .05 + .5, 0, 1)
    v = np.where(np.abs(s.up) > np.abs(s.left), s.x, s.y); wave = .34 * np.sin(v * np.pi / 6) + .22 * np.sin(v * np.pi / 4 + 1.3); w = 7.0 + wave + (near - .5) * 1.6; inside = soft(s.e * 3); body = inside * soft((w - s.e) * 3)
    dry, wet = (rgb("#B79F78"), rgb("#6B563F")) if night else (rgb("#E4CB9B"), rgb("#A2845E")); lit = (s.up + s.left) / 1.41
    s.lay("#000000" if night else "#4A351C", np.exp(-(np.maximum(s.e - w, 0) / 1.5) ** 1.2) * inside * (.5 if night else .30))
    round_ = np.clip((s.e - 3.6) / 3.6, -1, 1); tone = 1 + .17 * lit * -round_ + (near - .5) * .55 + (g - .5) * .10; s.lay(np.clip(dry * tone[..., None], 0, 1), body)
    s.lay(wet * .8, np.exp(-((s.e - 3.7) / .55) ** 2) * body * .85); s.lay("#FFF3D6", np.exp(-((s.e - 4.7) / .4) ** 2) * body * np.clip(.35 - .4 * lit, 0, .6))
    s.lay(wet * .55, body * some(near, .67) * .8); s.lay("#FFFFFF", body * some(1 - near, .67) * .6); s.lay(dry, soft((w + 2.6 - s.e) * 3) * (1 - body) * inside * some(near, .65) * .9)
    m = 104 - s.r + (s.r - 4.6) * .7071; dx, dy = s.x - m, s.y - (m + 3.6); a = np.arctan2(dx, -dy); d = np.hypot(dx, dy); far = 7.4 * (1 - .10 * (a / 1.1) ** 2) + .22 * np.cos(a * 11); fan = soft((far - d) * 3) * soft((1.12 - np.abs(a)) * d * 3); foot = soft((1.3 - np.hypot(dx, dy + .5)) * 3); shell = np.maximum(fan, foot)
    blur = lambda q: sum(np.roll(q, (i, j), (0, 1)) for i in range(0, 6) for j in range(0, 6)) / 36
    s.lay("#2A1C0E", blur(shell) * .55 * inside); s.lay(np.clip(rgb("#D9CFC6" if night else "#FFF7EC") * (1 - .20 * (.5 - .5 * np.cos(a * 11)) - .13 * np.clip(a, -1, 1) - .10 * (1 - np.clip(d / 7.4, 0, 1)))[..., None], 0, 1), shell)


def hatched(s, night, dock):
    """The edge of a sheet of paper, shaded all round with slanted strokes of blue and teal pencil; the tooth of the paper shows through."""
    rng = np.random.default_rng(5); g = rng.random((72, 72)); g = sum(np.roll(g, (i, j), (0, 1)) for i in (0, 1) for j in (0, 1)) / 4; tooth = np.tile(g, (N // 72 + 1, N // 72 + 1))[:N, :N]
    v = around(s, 6, 3.2); inside = soft(s.e * 3); s.lay("#0A1224" if night else "#5A4A30", np.exp(-(np.maximum(s.e, 0) / 1.0) ** 1.2) * inside * .25)
    def strokes(color, every, lean, first, wide, long, uneven, dark, seed):
        n = round(24 / every); r = np.random.default_rng(seed).random((3, n)); q = (v + lean * s.e + first) % 24; k = np.floor(q / every).astype(int) % n; off = q % every - every / 2 + (r[0][k] - .5) * every * .35
        end = long + (r[1][k] - .5) * uneven; press = np.clip((end - s.e) / 2.2, 0, 1) ** .7; hold = np.clip((tooth - (.60 - .30 * press * (.7 + .5 * r[2][k]))) / .16, 0, 1)
        s.lay(color, inside * soft((wide * (.55 + .45 * press) - np.abs(off)) * 3) * hold * press * dark)
    a, b, c = ("#5E92CC", "#3A6BB4", "#3C958F") if night else ("#5D9AD8", "#1F57A8", "#1C7D78")
    strokes(a, 2, .60, 0, .62, 8.2, 3.6, .85, 1); strokes(c, 3, .85, .7, .60, 7.0, 3.4, .85, 2); strokes(b, 2, .60, .9, .52, 5.4, 3.0, .95, 3)
    s.lay(b, inside * np.exp(-((s.e - .75) / .55) ** 2) * np.clip((tooth - .30) / .2, 0, 1) * .9)


def scarf(s, night, dock):
    """A thin cord of twisted wool, dark red: the scarf of the one who pushes the sun."""
    v = around(s, 24, 1.0); inside = soft(s.e * 3); o = (s.e - .95) / .95; k = 1 if not night else .92
    s.lay("#0A0F1C", np.exp(-(np.maximum(s.e - 1.7, 0) / .7) ** 1.4) * inside * .22); wide = 1.80 + .06 * np.sin(2 * np.pi * 5 * v / 24 + .3) + .05 * np.sin(2 * np.pi * 11 * v / 24 + 1.7); body = soft((wide - s.e) * 2.6) * inside
    ply = np.sqrt(np.clip(1 - (((v + 1.0 * s.e) % 2 - 1) / 1.12) ** 2, 0, 1)); lit = (.62 + .22 * np.sqrt(np.clip(1 - o ** 2, 0, 1)) + .22 * ply) * k
    s.lay(np.clip(rgb("#B03527" if not night else "#742430") * lit[..., None], 0, 1), body)


def windmill(s, night, dock):
    """Strips of the pinwheel's thin paper along the rim: orange above, pink at the sides, violet below. In the corners two of them overlap, and their colors mix."""
    g = np.degrees(np.arctan2(s.up, np.abs(s.left) + 1e-6)); inside = soft(s.e * 3); k = 1 if not night else .86
    cut = lambda a: soft((a) * .9, 1.6); top, low = cut(g - 28), cut(-g - 28); side = cut(62 - np.abs(g)); film = soft((2.7 - s.e) * 3) * inside
    s.lay("#2A2038" if not night else "#02040C", np.exp(-(np.maximum(s.e - 2.4, 0) / 1.5) ** 1.2) * inside * (.20 if not night else .5))
    c = np.ones(s.e.shape + (3,))
    for h, m in (("#FF9A2E", top), ("#F2477F", side), ("#935FE6", low)): c = c * (1 - m[..., None] * (1 - rgb(h)))
    s.lay(c * k, film); fold = np.exp(-((np.abs(g) - 62) / 2.2) ** 2) + np.exp(-((np.abs(g) - 28) / 2.2) ** 2)
    s.lay("#FFFFFF", film * np.clip(fold * .28 + np.exp(-((s.e - 2.35) / .3) ** 2) * .38, 0, .6) * (1 if not night else .6))


#    icons, edge, dot, corner, inset, font, shape, name, about, day (ink, panel, accent), night
def window(s, night, dock):
    """A plain gray window: light above and left, black below and right, a navy bar at the top, and a sunken white list. The dock is the same gray plate without the bar and the list."""
    k = np.floor(s.e / 2); lit = s.x + s.y < 104; hi, face, low = ("#FFFFFF", "#C0C0C0", "#808080") if not night else ("#9A9AA6", "#4A4A54", "#26262E"); X, Y = np.floor(s.x / 2), np.floor(s.y / 2)
    if dock: s.lay(face, k >= 0)
    else:
        list_ = (X >= 5) & (X <= 46) & (Y >= 7) & (Y <= 46); s.lay(face, (k >= 0) & ~list_); s.lay("#000080" if not night else "#1C1C9C", (X >= 2) & (X <= 49) & (Y >= 2) & (Y <= 4))
        s.lay(low, (X >= 3) & (X <= 48) & (Y >= 5) & (Y <= 48) & ~((X >= 4) & (Y >= 6))); s.lay("#000000", (X >= 4) & (X <= 47) & (Y >= 6) & (Y <= 47) & ~list_ & ((X == 4) | (Y == 6))); s.lay(hi, ((X == 48) & (Y >= 5) & (Y <= 48)) | ((Y == 48) & (X >= 3) & (X <= 48)))
    s.lay(hi, (k == 0) & lit); s.lay("#000000", (k == 0) & ~lit); s.lay(low, (k == 1) & ~lit)


def clear(s, night, dock):
    """Clear plastic with light from above. The card is calm: a thin dark rim and one bright line inside. The dock is thick: a bright field in the upper part, and light that gathers at the foot."""
    up, low = np.clip(s.up, 0, 1), np.clip(-s.up, 0, 1); s.lay("#FFFFFF", soft((1.7 - np.abs(s.e - 1.7)) * 1.8) * (.20 + .8 * up) * (.30 if night else .95))
    if dock:
        s.lay("#33424F" if not night else "#000000", np.exp(-np.maximum(s.e, 0) / 2.4) * soft(s.e * 3) * (.30 if not night else .45) * (.45 + .55 * up)); s.lay("#FFFFFF" if not night else "#9FB4D0", np.exp(-(np.maximum(s.e, 0) / 6.5) ** 1.5) * low * (.85 if not night else .22))
        s.lay("#FFFFFF", soft((s.e - 2.4) * 3) * soft((25 - s.y) * 1.2) * np.clip(1 - (s.y - 3) / 34, 0, 1) * (.17 if night else .90))
    s.line("#3B4752" if not night else "#C6D3E4", 0, .55, .55 if not night else .38)


def molded(s, night, dock):
    """A plate of matte plastic from a mold: a round shoulder, light above and gray below, and one fine groove inside it. Nothing else, so that the card stays calm."""
    k = 1 if not night else .0; lit = np.clip(.5 + .55 * s.up + .30 * s.left, 0, 1); inside = soft(s.e * 3); round_ = np.clip(1 - s.e / 3.4, 0, 1) ** 1.6
    s.lay("#8D949D" if not night else "#0C0F14", inside * round_ * (1 - lit) * (.62 if not night else .75)); s.lay("#FFFFFF" if not night else "#8593A6", inside * round_ * lit * (.95 if not night else .60))
    s.line("#9AA1AA" if not night else "#07090C", 0, .5, .55); s.line("#A9AFB7" if not night else "#0E1217", 4.6, .75, .60); s.line("#FFFFFF" if not night else "#566274", 5.35, .55, .85 if not night else .45)


OF = {
    "hilltop-watch": ("adventure-bag", stitched, 0, 22, 20, "Nunito", "Soft", "Hilltop Watch", "From up here you can see tomorrow coming.", ("#3A2314", "#F7E9C8", "#A23A1C"), ("#FBEBCB", "#2A2336", "#FFC05A")),
    "pastel-street": ("pastel-corner", awning, 0, 20, 22, "Nunito", "Smooth", "Pastel Street", "Four shops, one bench, and time for a cake.", ("#2E2456", "#F4F0FF", "#B8324F"), ("#F5ECFF", "#2A2150", "#FFB0A0")),
    "satin-dusk": ("colored-shadow", satin, 0, 34, 20, "Space Grotesk", "Smooth", "Satin Dusk", "The hills put on something nice for the evening.", ("#3A1555", "#FFF0EC", "#B3305A"), ("#FFEAF3", "#2A1146", "#FF9E7A")),
    "front-desk": ("front-desk", steel, 0, 16, 18, "Space Grotesk", "Soft", "Front Desk", "Somebody is always awake here.", ("#EEF2FA", "#23262E", "#8FB2FF"), ("#EAF0FF", "#0E1118", "#7FA6FF"), "room"),
    "wave": ("color-cards", layers, 0, 28, 21, "Space Grotesk", "Smooth", "Wave", "The whole evening, cut out of paper.", ("#2A1A5E", "#FFF3E6", "#B82E3C"), ("#FFEFFA", "#1A0F42", "#FF9C7E")),
    "ridge": ("line-and-one-blue", snow, 0, 24, 20, "Nunito", "Smooth", "Ridge", "Cold air, clear head, nobody else up here.", ("#12304F", "#EEF6FD", "#1660B8"), ("#EAF3FF", "#142444", "#8CC4FF")),
    "reed-lake": ("woodblock", keyline, 0, 8, 20, "Lora", "Square", "Reed Lake", "One boat, and the evening has no hurry.", ("#1D3646", "#F5ECD9", "#A83A24"), ("#F2E9D6", "#1F3040", "#F0A070")),
    "leaded-hills": ("stained-glass", lead, 0, 14, 21, "Lora", "Arch", "Leaded Hills", "A window that has its own weather.", ("#1A2440", "#F6F1E2", "#9A4A0E"), ("#F6EBD0", "#182040", "#F7BE5A")),
    "cloud-chair": ("chubby", puffs, 0, 38, 21, "Nunito", "Circle", "Cloud Chair", "Sit down. The rest can wait.", ("#43291C", "#FAF1E6", "#B0431C"), ("#FBEDE0", "#3A2820", "#FFA477"), "room"),
    "moon-over-dunes": ("gradient", dusk, 0, 36, 18, "Nunito", "Pebble", "Moon over Dunes", "The desert keeps the light on for you.", ("#3B1E55", "#FBEDF3", "#A33A5E"), ("#FBEAF6", "#2E1B4F", "#FFB48A")),
    "glass-street": ("frosted-glass", pane, 0, 30, 18, "Inter", "Smooth", "Glass Street", "Everybody can look in, and nobody minds.", ("#0F3A4A", "#E8F7F9", "#0B6A7D"), ("#E9FBFF", "#12303F", "#7CEBFF")),
    "glass-block": ("lit-tiles", bricks, 0, 18, 22, "Inter", "Soft", "Glass Block", "The evening sun, in many small windows.", ("#2C2440", "#FFF4F0", "#B4412C"), ("#FFEFEA", "#26203C", "#FF9A7E"), "room"),
    "mint-terrazzo": ("fruit-stand", chips, 0, 24, 22, "Nunito", "Smooth", "Mint Terrazzo", "One orange juice, please, with everything.", ("#17392E", "#F3FAF4", "#B2481F"), ("#E6F7EE", "#17302A", "#FFAB82"), "room"),
    "canyon": ("two-inks", strata, 0, 14, 23, "Lora", "Square", "Canyon", "The river took its time. So can you.", ("#3E1A12", "#FFF2E2", "#1F4FA8"), ("#FBE9E2", "#2C1A34", "#FFA07C")),
    "islands": ("filled-outline", tide, 0, 28, 22, "Nunito", "Smooth", "Islands", "No ferry before Monday. What a pity.", ("#0E3A48", "#EFFBFA", "#0B6E86"), ("#E4F8FA", "#10293E", "#7FDCE8")),
    "dunes": ("linocut", ripples, 0, 20, 21, "Lora", "Pebble", "Dunes", "The wind draws it new every night.", ("#48260F", "#FFF5E2", "#A8361C"), ("#F6E9D4", "#23234A", "#FFB48A")),
    "one-sun": ("night-tiles", lacquer, 0, 22, 21, "Space Grotesk", "Smooth", "One Sun", "One yellow thing, and nothing else.", ("#F6F1E4", "#24221F", "#F5C63C"), ("#F6F1E4", "#151412", "#F5C63C"), "room"),
    "golden-fan": ("big-and-clear", deco, 0, 8, 21, "Lora", "Hexagon", "Golden Fan", "Doors open at eight. Wear something green.", ("#123528", "#F8F3E2", "#7E5510"), ("#F8EBC8", "#131A20", "#F0C560"), "room"),
    "seventies-swirl": ("flat", stripes, 0, 30, 23, "Nunito", "Smooth", "Seventies Swirl", "The record is still warm.", ("#42190A", "#FFF3DC", "#B0420F"), ("#FFEBCB", "#34170C", "#FFAE4E"), "room"),
    "orbit": ("neon", air, 0, 32, 19, "Space Grotesk", "Circle", "Orbit", "Sixteen sunrises a day, and all of them yours.", ("#EAF5FF", "#0E1A38", "#7CC8FF"), ("#EAF5FF", "#0A1024", "#7CC8FF")),
    "paper-moon": ("sticker", pleats, 0, 34, 21, "Nunito", "Circle", "Paper Moon", "Folded paper, oak, and a light you can sleep beside.", ("#43301C", "#FAF1E0", "#96561C"), ("#FBEFD9", "#382616", "#FFC477"), "room"),
    "amber-glass": ("one-ribbon", honey, 0, 32, 21, "Lora", "Circle", "Amber Glass", "Blown glass with a small fire inside.", ("#4A2209", "#FAEBD6", "#9C4A0C"), ("#FDEBD0", "#38190A", "#FFB04E"), "room"),
    "pebble-fish": ("little-stones", tesserae, 0, 20, 23, "Lora", "Soft", "Pebble Fish", "He has been swimming here for years.", ("#16343A", "#F4EEDF", "#A63C1B"), ("#F3E9D4", "#122A33", "#FFA25E")),
    "jean-jacket": ("sewn-on", denim, 0, 18, 23, "Nunito", "Soft", "Jean Jacket", "Every patch has a story. Ask.", ("#1B2A54", "#F6EEDC", "#B0302A"), ("#F8EFD9", "#141C3A", "#FFC24A")),
    "blue-cup": ("blue-brushwork", glaze, 0, 32, 23, "Lora", "Circle", "Blue Cup", "The tea is ready, and the morning is blue.", ("#14306F", "#F5F8FF", "#1F4FC4"), ("#EAF0FF", "#0D1738", "#8FB4FF")),
    "rooftop-leap": ("loud-dots", halftone, 0, 14, 22, "Nunito", "Soft", "Rooftop Leap", "Nobody saw it. It was a perfect jump.", ("#1A1026", "#FFF6DC", "#BC1C38"), ("#FFF3D0", "#1E1242", "#FFC62E")),
    "low-tide": ("washed-ashore", rope, 0, 28, 23, "Nunito", "Smooth", "Low Tide", "The sea has gone out and left you something.", ("#22333A", "#F1EADB", "#A5432A"), ("#EAF1EF", "#16272E", "#7FD0CC")),
    "old-spines": ("leather-and-brass", gilt, 0, 16, 25, "Lora", "Soft", "Old Spines", "One more chapter, then sleep.", ("#3A1A14", "#F5EAD0", "#8C2B2B"), ("#F6E6C4", "#2A1512", "#E8B450")),
    "curled-garden": ("rolled-paper", coils, 0, 26, 24, "Nunito", "Soft", "Curled Garden", "It grows without water.", ("#3A2036", "#FBF1E2", "#B0352C"), ("#F8E9D6", "#2A1A30", "#F2B04E")),
    "icing": ("iced-cookies", piped, 0, 24, 24, "Nunito", "Smooth", "Icing", "Look, but do not nibble.", ("#43210F", "#FFF4E6", "#C22350"), ("#FFEFE0", "#2A150D", "#F9A3BC")),
    "kidney-table": ("mid-century", atomic, 0, 22, 23, "Space Grotesk", "Soft", "Kidney Table", "The record is still playing in the next room.", ("#2E1E2C", "#F8EED6", "#B93F1C"), ("#F8EACB", "#122B38", "#F0B840")),
    "quiet-firs": ("snowed-in", knitted, 0, 24, 24, "Nunito", "Soft", "Quiet Firs", "Somebody left the light on for you.", ("#1D2C40", "#F6F2E9", "#A8222B"), ("#EDF3FC", "#152238", "#F5B85A")),
    "uncharted-island": ("burin-and-ink", chart, 0, 12, 23, "Lora", "Square", "Uncharted Island", "X marks something. Nobody knows what.", ("#1E2A44", "#F5EBD3", "#B42B24"), ("#F1E5C8", "#18272F", "#F08A78")),
    "first-lesson": ("five-chalks", slate, 0, 16, 24, "Nunito", "Soft", "First Lesson", "The bell rang, and nobody wanted to go.", ("#FBF8EC", "#2A5545", "#FFD75A"), ("#EEF1E6", "#15251F", "#F5C94E")),
    "let-go": ("foil-balloons", blown, 0, 26, 24, "Nunito", "Circle", "Let Go", "The best part of the party was after it.", ("#2A1E4A", "#FBF2F6", "#B3213F"), ("#F6EDF8", "#1A1838", "#FF9DB0")),
    "plant-press": ("pressed-flowers", vine, 0, 25, 24, "Lora", "Leaf", "Plant Press", "Last summer, kept between two pages.", ("#2B3A26", "#F7F0DC", "#A83222"), ("#F0E9D3", "#1A2A21", "#EDB95A")),
    "behind-the-dial": ("cogs-and-springs", ring, 0, 25, 24, "Lora", "Circle", "Behind the Dial", "It has never been late. You have.", ("#33261A", "#F6EFE0", "#9E2A22"), ("#F1E6CF", "#211C17", "#E9B95A")),
    "inlaid-sky": ("inlaid-wood", banding, 0, 25, 24, "Nunito", "Soft", "Inlaid Sky", "Somebody cut out the sun with a very small saw.", ("#2E1C10", "#F7ECD6", "#8E3A1C"), ("#F4E6CA", "#291B13", "#F2B865")),
    "spilled-sweets": ("poured-sweets", cane, 0, 25, 24, "Nunito", "Pebble", "Spilled Sweets", "Nobody saw anything. Least of all the bear.", ("#1D3345", "#FFF7F0", "#BE2238"), ("#FFEFE6", "#182938", "#FF9CA6")),
    "tin-fairground": ("tin-toys", lamps, 0, 25, 24, "Lora", "Soft", "Tin Fairground", "One more ride. The tent can wait.", ("#1B2C4A", "#FBF3E0", "#B9271F"), ("#FBEFD6", "#14243A", "#FFC45A")),
    "felt-garden": ("felt", blanket, 0, 25, 24, "Nunito", "Soft", "Felt Garden", "The hedgehog looks after the pins.", ("#23303F", "#F8EFDC", "#B92C26"), ("#F6EBD2", "#17304A", "#F2C04E")),
    "slow-parade": ("modeling-clay", balls, 0, 25, 24, "Nunito", "Pebble", "Slow Parade", "They will be there by spring.", ("#1E2C48", "#FBF4E2", "#C22F28"), ("#F8EED8", "#14264A", "#F3C650")),
    "shingle-bay": ("little-town", shingles, 0, 25, 24, "Lora", "Soft", "Shingle Bay", "Everybody here knows when the bakery opens.", ("#2A1E18", "#FBF1DC", "#A83A22"), ("#F8EACB", "#1A2238", "#F6BE5A")),
    "paper-fleet": ("folded-paper", pennants, 0, 25, 24, "Nunito", "Soft", "Paper Fleet", "The captain says it will not rain.", ("#14304A", "#FBF4E2", "#C42A30"), ("#F6EDD8", "#0F2A48", "#F5C750")),
    "red-rowboat": ("watercolor", wash, 0, 25, 24, "Lora", "Soft", "Red Rowboat", "The paint is still wet. So is the river.", ("#17343A", "#FBF6EA", "#B23A2C"), ("#F3EBD9", "#142440", "#F2B25E")),
    "ripple-pond": ("crochet", shells, 0, 25, 24, "Nunito", "Soft", "Ripple Pond", "Somebody made this pond on a rainy weekend.", ("#17363C", "#FBF4E4", "#B53A2A"), ("#F4EAD4", "#122A44", "#F0B24C")),
    "one-leg-up": ("fuzzy-wire", twist, 0, 24, 24, "Nunito", "Pebble", "One Leg Up", "Bend it, twist it, roll it up. The flamingo took all afternoon.", ("#331332", "#FCEDDD", "#B81F5C"), ("#F9E9DF", "#291731", "#FF8DB5")),
    "whale-town": ("rainbow-scratch", scratch, 0, 24, 24, "Nunito", "Soft", "Whale Town", "Scratch the dark away. The color was there all along.", ("#241A16", "#FBF1E2", "#B4235E"), ("#F6EEE4", "#1C1A20", "#FFC94A")),
    "the-garden-kiln": ("stoneware", glaze, 0, 24, 24, "Nunito", "Pebble", "The Garden Kiln", "Clay, glaze and a warm kiln in the garden.", ("#33221A", "#FAEFD8", "#1F4FA8"), ("#F6EAD2", "#1A2436", "#F0B050")),
    "long-shadow": ("terrazzo", chips, 0, 24, 24, "Lora", "Soft", "Long Shadow", "From above you see a hat. The shadow tells the rest.", ("#2C1A18", "#FAF1E4", "#A8371F"), ("#F6ECDD", "#18203F", "#F2B84B")),
    "one-more-flight": ("balsa-glider", ribs, 0, 24, 24, "Nunito", "Soft", "One More Flight", "Dinner is ready, and you say: just one more.", ("#22304A", "#FBF1DD", "#B8321C"), ("#F6ECDD", "#13213C", "#FF8F6B")),
    "one-quiet-lily": ("pocket-gloss", plain, 0, 22, 20, "Inter", "Soft", "One Quiet Lily", "Clear water, one flower, and nothing in the way.", ("#12323A", "#F3F8F7", "#B02E66"), ("#EAF2F3", "#13232F", "#F7A3C4")),
    "stay-a-little-longer": ("whittled-wood", whittled, 0, 24, 24, "Nunito", "Soft", "Stay a Little Longer", "A pocket knife, a piece of wood, and nowhere else to be.", ("#33241A", "#FAEFD9", "#A8321F"), ("#F6ECDD", "#1A2830", "#F2B84B")),
    "into-the-wind": ("hammered-copper", riveted, 0, 24, 24, "Lora", "Soft", "Into the Wind", "Beaten copper, green with weather, above the evening clouds.", ("#2A1A18", "#FAEFE2", "#A5421B"), ("#F6ECDD", "#17223F", "#F0A070")),
    "clear-desk": ("paper-and-steel", clear, 0, 20, 20, "Inter", "Soft", "Clear Desk", "Everything is put away, and the sun is still out.", ("#1E2A36", "#E9ECEE", "#941C12"), ("#EEF2F7", "#1B2129", "#FFB86B")),
    "long-way-round": ("blown-glass", glassrod, 0, 24, 24, "Lora", "Soft", "Long Way Round", "Clear glass, deep color and the last light on wet sand.", ("#1C2A2C", "#F6F1E8", "#0E6F62"), ("#EAF3F0", "#10243A", "#7FD9C2")),
    "past-bedtime": ("dial-up-tunes", window, 6, 4, 24, "Inter", "Square", "Past Bedtime", "The house is asleep, and one song is still on its way.", ("#000000", "#FFFFFF", "#000080"), ("#F4F4F0", "#14141C", "#FFD800")),
    "warm-inside": ("puffer", quilted, 0, 24, 24, "Nunito", "Soft", "Warm Inside", "Plump quilted nylon, and a lit tent in the snow.", ("#1D2740", "#F8F0E3", "#C2470C"), ("#F6ECDD", "#16213F", "#FFA25C")),
    "light-left-on": ("palette-knife", impasto, 0, 24, 24, "Lora", "Soft", "Light Left On", "Thick paint, long furrows and one window that waits for you.", ("#2A1D22", "#FBF1DD", "#B23A1C"), ("#F6ECDD", "#1A1D42", "#F5B84A")),
    "boots-by-the-door": ("forest-finds", birchen, 0, 24, 24, "Nunito", "Soft", "Boots by the Door", "Full pockets, muddy boots, a good day.", ("#26301A", "#F5EEDC", "#A82C1E"), ("#F0EAD8", "#142420", "#F0B94A")),
    "down-to-the-bay": ("soft-plastic", molded, 0, 26, 21, "Nunito", "Smooth", "Down to the Bay", "Shoes in one hand, and nobody here yet.", ("#2A313B", "#F6F6F3", "#B04A08"), ("#F1F3F6", "#262C35", "#FFA65C")),
    "an-evening-in": ("candlelight", waxen, 0, 24, 24, "Lora", "Soft", "An Evening In", "Glowing wax, and a candle by a rainy window.", ("#1B2A4A", "#FBF1DD", "#B4470E"), ("#F8EBD2", "#131C3A", "#FFB04A")),
    "one-gold-seam": ("mended-in-gold", goldseam, 0, 24, 24, "Lora", "Soft", "One Gold Seam", "What broke is whole again, and the gold shows where.", ("#2A1C16", "#FAF3E4", "#A8401A"), ("#F6EBD6", "#1A2140", "#F0B54A")),
    "what-the-stone-kept": ("cut-gems", facet, 0, 24, 24, "Nunito", "Soft", "What the Stone Kept", "Plain on the outside, full of light within.", ("#1E1830", "#F3EEFA", "#6A2FC0"), ("#F1ECFB", "#16172B", "#B78CF6")),
    "pearl-rising": ("shell-and-lacquer", inlay, 0, 24, 24, "Lora", "Soft", "Pearl Rising", "Shimmering shell in dark lacquer, and a pearl over a calm sea.", ("#14241F", "#F4F1E8", "#0D6B52"), ("#F3EEE2", "#0A1026", "#7FE0D0")),
    "before-the-tide": ("built-of-sand", sandrim, 0, 24, 24, "Lora", "Soft", "Before the Tide", "An afternoon at the beach that stays, even when the tide comes in.", ("#2C2419", "#FBF4E3", "#B5291D"), ("#F6ECD8", "#121B36", "#FFC45E")),
    "kingfisher": ("colored-pencil", hatched, 0, 24, 24, "Lora", "Soft", "Kingfisher", "Drawn one stroke at a time.", ("#1F2A3A", "#FAF5E8", "#B8431A"), ("#F3EDE0", "#14203A", "#FFA766")),
    "somebody-has-to": ("little-movers", scarf, 0, 24, 18, "Nunito", "Soft", "Somebody Has To", "Up you go, sun.", ("#14202B", "#FAF1DC", "#B0451A"), ("#EEF1FA", "#131D3C", "#FFC65C")),
    "still-turning": ("street-party", windmill, 0, 24, 18, "Nunito", "Soft", "Still Turning", "The party goes on, quietly.", ("#2A3038", "#F3EDDF", "#B31E60"), ("#F2EEE6", "#182338", "#F58A3C")),
    "sixteen-colors": ("sixteen-colors", raised, 6, 8, 20, "Space Grotesk", "Square", "Sixteen Colors", "Every dot had to earn its place.", ("#000000", "#C0C0C0", "#000080"), ("#FFFFFF", "#000080", "#FFFF00")),
    "after-the-shears": ("topiary", hedge, 0, 25, 22, "Lora", "Leaf", "After the Shears", "The gardener went in for tea, and the hare kept still.", ("#1E3420", "#FAF6E6", "#9E3F26"), ("#F1EBD4", "#152238", "#F2C25E")),
    "lamplit-landing": ("paper-lanterns", cane, 0, 24, 24, "Nunito", "Circle", "Lamplit Landing", "An evening by the lake, lit by paper lanterns.", ("#3A2214", "#FFF2D2", "#B23A1E"), ("#FFEBC8", "#1B1D3C", "#FFB84D")),
    "wire-wings": ("strung-beads", strand, 0, 24, 24, "Lora", "Circle", "Wire Wings", "Somebody had patience, wire and a jar of glass beads.", ("#12323A", "#FBF3E0", "#0B6A6E"), ("#EAF1FA", "#152040", "#F2C14E")),
    "eiderdown-hills": ("patchwork", binding, 0, 24, 24, "Nunito", "Soft", "Eiderdown Hills", "A countryside sewn from scraps, soft as a quilt.", ("#26304E", "#FDF4DF", "#B5302B"), ("#F6EDD8", "#18233F", "#F2BE55")),
    "the-way-over": ("clay-and-paper", snips, 0, 24, 24, "Lora", "Pebble", "The Way Over", "A few sheets of warm paper, one brush, no hurry.", ("#33251D", "#F6EBD3", "#A6401F"), ("#F3E8D2", "#2A2023", "#E9A05F")),
    "hive-hour": ("woven-willow", plait, 0, 24, 24, "Nunito", "Circle", "Hive Hour", "An orchard, a basket of apples, and the bees on their way home.", ("#33221A", "#FBF1D9", "#1F569E"), ("#F6ECD4", "#17251F", "#EDB24A")),
    "drawbridge-down": ("cardboard", board, 0, 24, 24, "Nunito", "Soft", "Drawbridge Down", "The best toy of the year came in the box around it.", ("#2E2018", "#FBF0DA", "#B52A1E"), ("#F8EDD6", "#1A2138", "#F2C04A")),
    "office-blue": ("office-blue", stepped, 6, 8, 23, "Inter", "Soft", "Office Blue", "The meeting is over. The sea is still there.", ("#16294F", "#F1F5FA", "#1F4F9C"), ("#EAF1FC", "#13224A", "#FFD98A")),
}

TILE = {"past-bedtime": (("#FFFFFF", "#C0C0C0"), ("#14141C", "#4A4A54"))}          # card, and dock with plates, by day and at night, where the two differ
WALL = {"sixteen-colors": "quiet-weave", "office-blue": "far-light"}          # where the wallpaper has a name of its own


def plate(color, k):
    y, x = np.mgrid[0:432, 0:432] / 431; c = rgb(color) * (.90 + .05 * k); return Image.fromarray(np.uint8(np.clip(c * (1.05 - .12 * (x * .3 + y * .7))[..., None], 0, 1) * 255 + .5))


def pressed(color, k, night):
    """A flat plate of dots with the edge of `raised`."""
    a = np.zeros((36, 36, 3), np.uint8); a[:] = rgb8(color); light, dark = ((255, 255, 255), (128, 128, 128)) if not night else ((192, 192, 192), (0, 0, 0))
    a[-1], a[:, -1], a[-2, 1:-1], a[1:-1, -2] = (0, 0, 0), (0, 0, 0), dark, dark; a[0, :-1] = a[:-1, 0] = light; return Image.fromarray(a).resize((432, 432), 0)


def mixed(color, k, night):
    """A plate of dots whose shade runs to the foot in fine dots, with the edge of `stepped`."""
    y, x = np.mgrid[0:36, 0:36]; to = (204, 226, 255) if not night else (0, 0, 51); on = (x + y) / 70 * (.55 + .2 * k) > BAYER[y % 4, x % 4]; a = np.zeros((36, 36, 3), np.uint8); a[:] = rgb8(color); a[on] = to
    a[1, 1:-1] = a[1:-1, 1] = (255, 255, 255) if not night else (102, 153, 255); a[0] = a[:, 0] = (134, 134, 134); a[-1] = a[:, -1] = 0; return Image.fromarray(a).resize((432, 432), 0)


def button(color, k, night):
    """A plate as a clear button: the upper half bright, its lower end a soft bow, light at the foot."""
    y, x = np.mgrid[0:432, 0:432] / 431; c = np.zeros((432, 432, 3)) + rgb(color) * (.93 + .035 * k); lay = lambda a, to: c * (1 - a[..., None]) + rgb(to) * a[..., None]
    c = c * (.90 + .10 * np.clip((y - .5) / .3, 0, 1))[..., None]; c = lay(np.clip((y - .55) / .45, 0, 1) ** 2 * (.75 if not night else .10), "#FFFFFF"); top = .50 - .07 * (2 * x - 1) ** 2; c = lay(np.clip((top - y) * 60 + .5, 0, 1) * (1 - .62 * y / .5) * (.92 if not night else .15), "#FFFFFF")
    return Image.fromarray(np.uint8(np.clip(c, 0, 1) * 255 + .5))


def rgb8(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


CLOSED = {"let-go", "wire-wings", "hive-hour", "lamplit-landing"}                    # a round dock is only two corners high. Its picture has nothing but the corner beside the 24 units that repeat, so a pattern closes where the two meet


def make(ident):
    icons, edge, dot, corner, inset, font, shape, name, about, day, night, *kind = OF[ident]; sides = day, night; to = ROOT / "themes" / ident
    o = {"id": ident, "name": name, "kind": kind[0] if kind else "scene", "about": about, "by": "Smooth Launcher", "license": "LicenseRef-Smooth-Wallpapers", "added": DATE, "wallpaper": WALL.get(ident, ident), "icons": icons, "shape": shape, "font": font, "corner": corner}
    for part, (ink, panel, accent) in zip(("day", "night"), sides):
        d = to / part; d.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (48, 48), tuple(int(panel[i:i + 2], 16) for i in (1, 3, 5))).save(d / "tile.webp", "WEBP", lossless=True)
        if ident in TILE: Image.new("RGB", (48, 48), rgb8(TILE[ident][part == "night"][0])).save(d / "tile.webp", "WEBP", lossless=True); Image.new("RGB", (48, 48), rgb8(TILE[ident][part == "night"][1])).save(d / "dock-tile.webp", "WEBP", lossless=True)
        for f, r in (("border", corner), ("dock", 32)):               # the dock is always as round as 32, so it has an edge of its own
            s = Sheet(r, dot, 88 if f == "dock" and ident in CLOSED else 104); edge(s, part == "night", f == "dock"); s.save(d / f"{f}.webp")
        for k in range(3):
            if edge in (raised, window):
                pressed(TILE[ident][part == "night"][1] if ident in TILE else panel, k, part == "night").save(d / f"plate-{k}.webp", "WEBP", lossless=True)
            elif edge is stepped:
                mixed(panel, k, part == "night").save(d / f"plate-{k}.webp", "WEBP", lossless=True)
            elif edge is clear:
                button(panel, k, part == "night").save(d / f"plate-{k}.webp", "WEBP", quality=94, method=6)
            else:
                plate(panel, k).save(d / f"plate-{k}.webp", "WEBP", quality=90, method=6)
        w = lambda f, r: {"tile": f"{part}/{'dock-' if f == 'dock' and ident in TILE else ''}tile.webp", "border": f"{part}/{f}.webp", "slice": 96 if f == "dock" and ident in CLOSED else 120, "corner": r * 3, "inset": inset}
        o[part] = {"ink": ink, "panel": panel, "accent": accent, "plates": [f"{part}/plate-{k}.webp" for k in range(3)], "sign": {"color": ink, "edge": .12}, "card": w("border", corner), "dock": w("dock", 32)}
    (to / "theme.json").write_text(json.dumps(o, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    for i in sys.argv[1:] or OF:
        make(i); print("made", i)
