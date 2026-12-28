"""Three foil balloons that somebody has let go, drifting up into a calm evening sky; the lights of a small town are far below. The foil is the one of the icons, tools/styles/foil.py. Needs numpy. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "styles")]
import foil
from board import *

DAY = dict(sky=("#151F42", "#1F2C58", "#33386B", "#53426F", "#744D6C"), cloud="#B06E7E", much=.34, hill=("#2B2547", "#1B1935"), tint=(1, 1, 1), warm=.12, stars=0, lamps=.55)
NIGHT = dict(sky=("#080D20", "#0C1430", "#131B3C", "#1C2145", "#28264A"), cloud="#4A4A78", much=.30, hill=("#11122A", "#0A0B1C"), tint=(.34, .38, .56), warm=0, stars=1, lamps=1)
HEART = [(foil.RED, "M54 100C36 85 1 64 1 34C1 2 42 -2 54 24C66 -2 107 2 107 34C107 64 72 85 54 100L60 108H48Z")]
STAR = [(foil.GOLD, foil.star(54, 54, 56, 29) + "M50 78H58L62 100H46Z")]
ROUND = [(foil.VIOLET, "M50 98A48 48 0 1 1 58 98L62 107H46Z"), *[(foil.SILVER, foil.star(x, y, r, r * .46), "print") for x, y, r in ((54, 46, 17), (27, 30, 8), (80, 26, 7), (25, 64, 7), (82, 66, 9), (54, 82, 7))]]
# what, middle, size, turned by, where its thread runs to
PLACES = {"tall": ((HEART, 4, -109, 132, -5, ((8, -42), (-4, -10), (5, 34), (-3, 76), (4, 112), (-3, 134))), (STAR, -113, -62, 92, 9, ((-117, -22), (-98, -6), (-88, 24), (-93, 56), (-88, 80))), (ROUND, 113, -66, 86, 8, ((108, -23), (92, -6), (87, 30), (93, 64), (88, 96)))),
          "wide": ((HEART, 0, -33, 96, -5, ((4, 15), (-4, 38), (4, 66), (-3, 96), (2, 118))), (STAR, -128, -20, 70, 9, ((-131, 11), (-124, 34), (-131, 60), (-125, 84))), (ROUND, 126, -14, 66, 8, ((122, 19), (128, 42), (121, 66), (127, 92))))}


def balloon(rows, turn):
    """One balloon as the icons have it, turned; its light still comes from above. Colors in linear light, and where it is."""
    if turn: rows = [(r[0], foil.turned(r[1], turn), *r[2:]) for r in rows]
    foil.THINGS["one"] = rows; foil.made.cache_clear(); a = np.asarray(foil.made("one"), F) / 255; return a


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; w, h = SCENE[name]; x, y = grid(w, h, over=over); k = min(w, h) * over / 360; tall = name == "tall"; H = 390 if tall else 180; night = i == 3; hh, ww = x.shape
    # ---- the sky, and thin clouds low down that keep the last light
    t = (y + H) / (2 * H); a = np.stack([np.interp(t, (0, .28, .56, .80, 1), [float(lin(v)[j]) for v in c["sky"]]) for j in range(3)], -1).astype(F); a = a * (1 + .05 * fbm(x * .006, y * .012, 3, 3))[..., None]
    s = 1 if tall else .62; n = fbm(x * .0075 / s ** .5 + 3, y * .030 / s, 5, 11) + .35 * fbm(x * .02, y * .07 / s, 4, 12); band = step(.50, .74, t) * (1 - .35 * step(.88, 1, t)); veil = np.clip(n * .75 + .10, 0, 1) * band; lit = np.clip(n - np.roll(n, -round(5 * k * s), 0), -1, 1); a = mix(a, a * .55 + lin(c["cloud"]) * (.42 + .30 * np.clip(lit * 2, -.6, 1))[..., None], np.clip(veil * c["much"] * 1.5, 0, .8))
    g = np.random.default_rng(8)
    if c["stars"]:
        for _ in range(70 if tall else 60):                 # small ones, none of them behind the clock or the names
            u, v, m = g.uniform(-x.max(), x.max()), g.uniform(-H, H * .5), g.uniform(.15, .8)
            if v < (-184 if tall else -86) or v > (-8 if tall else 20): continue
            a = a + (np.exp(-((x - u) ** 2 + (y - v) ** 2) / .30) * m * .75)[..., None] * lin("#DDE4FF")
    # ---- far below: two rows of hills, and the lamps of a small town
    e = H - (30 if tall else 20); q = e + 9 * noise(x * .012, x * 0 + 1, 21) + 3 * noise(x * .045, x * 0 + 2, 22); a = mix(a, mix(a, lin(c["hill"][0]) * np.ones(3, F), .86), step(-1.4, 1.4, y - q)); q2 = e + 15 + 7 * noise(x * .016, x * 0 + 5, 23) + 2 * noise(x * .07, x * 0 + 6, 24); a = mix(a, lin(c["hill"][1]) * np.ones(3, F), step(-1, 1, y - q2))
    for _ in range(90 if tall else 130):
        u = g.normal(0, .42) * x.max(); v = e + g.uniform(9, 25)
        if abs(u) > x.max() - 4 or v > H - 2: continue
        r = g.uniform(.28, .55); d = (x - u) ** 2 + (y - v) ** 2; a = a + ((np.exp(-d / r ** 2) * .8 + np.exp(-d / (r * 5) ** 2) * .07) * g.uniform(.4, 1) * c["lamps"])[..., None] * lin(g.choice(("#FFC46B", "#FFD9A0", "#FF9F5A")))
    front = np.zeros((hh, ww), F); depth = np.full((hh, ww), .2, F)
    for rows, cx, cy, size, turn, thread in PLACES[name][::-1]:
        # its thread, hanging loose; fainter where the icons are
        im = Image.new("L", (ww * 2, hh * 2)); ink = ImageDraw.Draw(im); p = curve(list(thread)); p = [((u - x[0, 0]) * k * 2, (v - y[0, 0]) * k * 2) for u, v in p]; ink.line(p, 255, max(2, round(.95 * k * 2)), "curve"); m = np.asarray(im.resize((ww, hh), Image.BOX), F) / 255; m = m * (1 - .72 * step(-14 if tall else 18, 14 if tall else 40, y)); a = mix(a, lin("#D9DCEE") * np.array(c["tint"], F) * (.62 + .2 * noise(y * .1, x * .1, 5))[..., None], m); front = np.maximum(front, m * (y < (-10 if tall else 20)))
        b = balloon(rows, turn); z = round(size * k * 1.08); al = Image.fromarray((b[..., 3] * 255).astype(np.uint8)); col = np.stack([np.asarray(Image.fromarray(b[..., j]).resize((z, z), Image.LANCZOS)) for j in range(3)], -1).clip(0, 1); mk = np.asarray(al.resize((z, z), Image.LANCZOS), F) / 255; x0, y0 = round((cx - x[0, 0]) * k - z / 2), round((cy - y[0, 0]) * k - z / 2)
        col = col ** 2.2 * np.array(c["tint"], F); v = np.linspace(0, 1, z)[:, None]; col = col * (1 - c["warm"] * v[..., None] * np.array([-1.0, .5, .3], F)); col = col * (1.04 - .16 * v[..., None])
        if night: col = col * (1 + .9 * np.clip(col.max(-1) - .22, 0, 1))[..., None]      # the moon in the foil
        xa, xb = max(0, x0), min(ww, x0 + z); q = (slice(y0, y0 + z), slice(xa, xb)); u = slice(xa - x0, xb - x0); a[q] = a[q] * (1 - mk[:, u, None]) + col[:, u] * mk[:, u, None]; front[q] = np.maximum(front[q], mk[:, u]); depth[q] = np.maximum(depth[q], mk[:, u] * (.55 + size / 330))
    return grain(film(a), .004), front, blur(depth, 5 * k)


if __name__ == "__main__":
    scene(__file__, {"name": "Let Go", "about": "Three foil balloons drift up into a calm evening sky, over the lights of a small town.", "added": "2026-12-28", "tags": ["balloons", "foil", "sky", "evening", "day and night"]}, paint, {"tall": (390 - 177) / 780, "wide": (180 - 84) / 360}, over=1.5, jobs=2, lights=(1, 3))
