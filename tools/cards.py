#!/usr/bin/env python3
"""Themes that are no rooms: what their widgets and their dock are made of, and theme.json, for a wallpaper that is there already.

  python3 tools/cards.py <id>...     writes themes/<id>/, "ready": false until its previews are taken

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


def tubes(s, night, dock):
    """Two tubes of light: pink above, blue round the rest. They change in the upper corners, where nothing repeats."""
    k = np.clip((s.y - 12) / 26, 0, 1)[..., None]; c = rgb("#FF4FA3") * (1 - k) + rgb("#38E1FF") * k
    s.lay(c, np.exp(-((s.e - 3.4) / 2.6) ** 2) * (.55 if night else .45)); s.lay(c, soft((.95 - np.abs(s.e - 3.4)) * 3)); s.line("#FFFFFF", 3.05, .7, .85)


def checks(s, night, dock):
    """The band of a cab along the lower edge, two rows of squares, and one thick line round all."""
    ink, paper = ("#FFCF33", "#26252D") if night else ("#17161C", "#FFF8E0"); d = 104 - s.y; b = (d < 11) & (d > 2)
    s.lay(paper, b * 1.0); s.lay(ink, (b & ((np.floor(s.x / 4) + np.floor((d - 3) / 4)) % 2 == 0)) * 1.0); s.line(ink, 0, 2.6); s.lay(ink, soft((.8 - np.abs(d - 11.4)) * 3))


def cut_out(s, night, dock):
    """A sticker: a white rim, a fine shadow where the print begins, and light on its upper edge."""
    s.lay("#0B2A3C", np.exp(-np.maximum(s.e - 5, 0) / 1.1) * (s.e > 5) * .26); s.line("#DCE6EE" if night else "#FFFFFF", 0, 5); s.line("#8FA3B5", 0, .5, .8)


def lighthouse(s, night, dock):
    """The stripes of the lighthouse down the left side; in the dock along the lower edge."""
    v, d = (s.x, 104 - s.y) if dock else (s.y, s.x); b = soft((8 - d) * 3); red, white = ("#B93A3E", "#D9DEE8") if night else ("#E0463F", "#FFFFFF")
    s.lay(white, b); s.lay(red, b * (np.floor((v - 4) / 6) % 2 == 0)); s.lay("#0E2A47" if not night else "#081426", soft((.6 - np.abs(d - 8.4)) * 3) * .9)


def menu(s, night, dock):
    """The box of a menu in an old game: dark, light, dark, each line one dot."""
    u = 8 / 3
    for i, c in enumerate(("#120C33", "#FFE9A8" if not night else "#F6B73C", "#120C33")):
        s.lay(c, ((s.e >= i * u - (9 if i == 0 else 0)) & (s.e < (i + 1) * u)) * 1.0)


def dusk(s, night, dock):
    """Light that comes in from the edge: peach from above, violet from below."""
    a = np.exp(-(np.maximum(s.e, 0) / 6.5) ** 1.4); s.lay("#FFA877" if not night else "#FF9A6B", a * np.clip(s.up, 0, 1) * (.75 if not night else .6)); s.lay("#9A6BE8", a * np.clip(1 - s.up, 0, 1) * (.42 if not night else .5)); s.line("#FFFFFF", .2, .7, .55 if not night else .25)


def pane(s, night, dock):
    """A thick pane: a bright upper edge, and the green of its side below."""
    a = np.exp(-np.maximum(s.e, 0) / 4.2); s.lay("#7FE3E6" if not night else "#4FC4DE", a * .5); low = np.clip(-s.up, 0, 1); s.lay("#2F9FB5" if not night else "#7CEBFF", soft((3.0 * low - s.e) * 3) * low * .85)
    s.line("#FFFFFF", .5, 1.0, .95 if not night else .6); s.lay("#FFFFFF", np.exp(-((s.e - 4.6) / .5) ** 2) * np.clip(s.up, 0, 1) * (.8 if not night else .35))


#    icons, edge, dot, corner, inset, font, shape, name, about, day (ink, panel, accent), night
OF = {
    "night-drive": ("neon", tubes, 0, 26, 19, "Space Grotesk", "Circle", "Night Drive", "Full tank, no plan, and a sun that will not set.", ("#FFF0FA", "#3A1C66", "#FF9ACB"), ("#EAF9FF", "#160B36", "#5FE3FF")),
    "yellow-cabs": ("filled-outline", checks, 0, 18, 21, "Inter", "Smooth", "Yellow Cabs", "Every one of them is taken. Walk, it is a nice evening.", ("#17161C", "#FFD23F", "#8E1F12"), ("#FFF3CF", "#26252D", "#FFCF33")),
    "beach-volley": ("sticker", cut_out, 0, 36, 19, "Nunito", "Circle", "Beach Volley", "Sand in the shoes, and one more set.", ("#0C3B52", "#BFECEF", "#A8321C"), ("#EAF8FF", "#17395A", "#FFB07A")),
    "cape": ("flat", lighthouse, 0, 12, 19, "Lora", "Soft", "Cape", "One lighthouse, one boat, and a good wind.", ("#0E2A47", "#F2F8FC", "#B4281F"), ("#EAF2FB", "#14294A", "#FFC46B")),
    "snack-time": ("pixel", menu, 8, 16, 20, "Space Grotesk", "Square", "Snack Time", "Press any button. Prefer the donut.", ("#1E1450", "#E9E4FF", "#A3195B"), ("#FFF3CF", "#2A1C66", "#FFC63D")),
    "moon-over-dunes": ("gradient", dusk, 0, 36, 18, "Nunito", "Pebble", "Moon over Dunes", "The desert keeps the light on for you.", ("#3B1E55", "#FBEDF3", "#A33A5E"), ("#FBEAF6", "#2E1B4F", "#FFB48A")),
    "glass-street": ("frosted-glass", pane, 0, 30, 18, "Inter", "Smooth", "Glass Street", "Everybody can look in, and nobody minds.", ("#0F3A4A", "#E8F7F9", "#0B6A7D"), ("#E9FBFF", "#12303F", "#7CEBFF"))}


def plate(color, k):
    y, x = np.mgrid[0:432, 0:432] / 431; c = rgb(color) * (.90 + .05 * k); return Image.fromarray(np.uint8(np.clip(c * (1.05 - .12 * (x * .3 + y * .7))[..., None], 0, 1) * 255 + .5))


def make(ident):
    icons, edge, dot, corner, inset, font, shape, name, about, *sides = OF[ident]; to = ROOT / "themes" / ident
    o = {"id": ident, "name": name, "kind": "scene", "about": about, "by": "Smooth Launcher", "license": "LicenseRef-Smooth-Wallpapers", "added": DATE, "wallpaper": ident, "icons": icons, "shape": shape, "font": font, "corner": corner, "ready": False}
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
