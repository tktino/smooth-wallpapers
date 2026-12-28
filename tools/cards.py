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
    def __init__(self, corner, dot=0):
        y, x = np.mgrid[0:N, 0:N] + .5
        if dot:
            x, y = (np.floor(x / dot) + .5) * dot, (np.floor(y / dot) + .5) * dot
        self.x, self.y = x / 3, y / 3; r = corner; q = np.abs(np.stack([self.x, self.y]) - 52) - (52 - r)
        self.e = -(np.hypot(*np.maximum(q, 0)) + np.minimum(q.max(0), 0) - r)
        g = np.gradient(self.e); n = np.maximum(np.hypot(*g), 1e-6); self.up, self.left = g[0] / n, g[1] / n      # 1 on the upper edge, on the left edge
        self.c, self.a = np.zeros((N, N, 3)), np.zeros((N, N))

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


#    icons, edge, dot, corner, inset, font, shape, name, about, day (ink, panel, accent), night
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
    "glass-street": ("frosted-glass", pane, 0, 30, 18, "Inter", "Smooth", "Glass Street", "Everybody can look in, and nobody minds.", ("#0F3A4A", "#E8F7F9", "#0B6A7D"), ("#E9FBFF", "#12303F", "#7CEBFF"))}


def plate(color, k):
    y, x = np.mgrid[0:432, 0:432] / 431; c = rgb(color) * (.90 + .05 * k); return Image.fromarray(np.uint8(np.clip(c * (1.05 - .12 * (x * .3 + y * .7))[..., None], 0, 1) * 255 + .5))


def make(ident):
    icons, edge, dot, corner, inset, font, shape, name, about, day, night, *kind = OF[ident]; sides = day, night; to = ROOT / "themes" / ident
    o = {"id": ident, "name": name, "kind": kind[0] if kind else "scene", "about": about, "by": "Smooth Launcher", "license": "LicenseRef-Smooth-Wallpapers", "added": DATE, "wallpaper": ident, "icons": icons, "shape": shape, "font": font, "corner": corner}
    for part, (ink, panel, accent) in zip(("day", "night"), sides):
        d = to / part; d.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (48, 48), tuple(int(panel[i:i + 2], 16) for i in (1, 3, 5))).save(d / "tile.webp", "WEBP", lossless=True)
        for f, r in (("border", corner), ("dock", 32)):               # the dock is always as round as 32, so it has an edge of its own
            s = Sheet(r, dot); edge(s, part == "night", f == "dock"); s.save(d / f"{f}.webp")
        for k in range(3):
            plate(panel, k).save(d / f"plate-{k}.webp", "WEBP", quality=90, method=6)
        w = lambda f, r: {"tile": f"{part}/tile.webp", "border": f"{part}/{f}.webp", "slice": 120, "corner": r * 3, "inset": inset}
        o[part] = {"ink": ink, "panel": panel, "accent": accent, "plates": [f"{part}/plate-{k}.webp" for k in range(3)], "sign": {"color": ink, "edge": .12}, "card": w("border", corner), "dock": w("dock", 32)}
    (to / "theme.json").write_text(json.dumps(o, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    for i in sys.argv[1:] or OF:
        make(i); print("made", i)
