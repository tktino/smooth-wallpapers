"""Hills and fields as one quilt, a small house on it, and a button for the sun. At night the button is the moon, the windows are lit, and a lantern hangs by the way.
Sewn with tools/styles/patchwork.py, as the icons are; four dots of the finished picture are one unit. Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
from functools import lru_cache
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
import numpy as np
from two import both, fine
import patchwork as Q
from patchwork import INKS, P, Table, arc, button, cord, curve, cushion, disc, lin, limb, moved, sew, soft, step

F = np.float32; SIZE = {"tall": (1082, 2342), "wide": (2200, 1400)}
INKS.update(far="#8FB0B4", far2="#A9BFAE", hill="#7FA465", hill2="#93B06C", hill3="#A9B765", meadow="#417656", meadow2="#4B805C", deep="#356753", sky_="#416583", low="#7E9FA8", way="#C9AE7C", water="#6FA9BE")


def land(top, down): q = curve(top); return q + [(q[-1][0], down), (q[0][0], down)]
def under(top, ds): return [curve([(x, y + d) for x, y in P(top)]) for d in ds]
def ribbon(path, a, b):
    """A way, a wide at its beginning and b at its end."""
    p = np.array(curve(path)); d = np.gradient(p, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1) / np.hypot(*d.T)[:, None]; v = np.linspace(a, b, len(p))[:, None] / 2; return [tuple(q) for q in np.r_[p + n * v, (p - n * v)[::-1]]]


def _set(S, x, y, z): return moved(S, lambda q: [(x + (a - 54) * z, y + (b - 100) * z) for a, b in q], z)
def pane(x, y, z, q): return [(x + (a - 54) * z, y + (b - 100) * z) for a, b in P(q)]


def house(x, y, z):
    return _set([cushion("brown", "66,2 78,2 78,30 66,30", w=3), cushion("cream dots", "14,46 94,46 94,100 14,100", [("red", curve("44,100 44,72 54,64 64,72 64,100")), ("butter", "23,60 37,60 37,76 23,76"), ("butter", "71,60 85,60 85,76 71,76")], w=3.4), cushion("red check", "26,12 82,12 108,50 0,50", [("coral dots", "0,0 40,0 34,60 0,60"), ("coral flower", "72,0 110,0 110,60 78,60")], w=3.6)], x, y, z)


def barn(x, y, z):
    return _set([cushion("sky pin", soft(104, 26, 28, 76, 5), [("sky check", "100,58 140,58 140,110 100,110")], w=3.2), cushion("blue dots", arc(118, 30, 17, 180, 360, ry=20), w=3.2), cushion("coral check", "10,100 10,52 24,30 54,16 84,30 98,52 98,100", [("red dots", "54,0 110,0 110,110 54,110"), ("cream", "34,100 34,64 74,64 74,100"), ("butter", "46,36 62,36 62,51 46,51")], ["54,66 54,99", "36,82 72,82"], thread="red", w=3.2), cushion("brown dots", "2,56 19,24 54,5 89,24 106,56 97,60 82,33 54,18 26,33 11,60", w=3)], x, y, z)


def tree(x, y, r, c): return [cushion("brown", [(x - r * .13, y - r), (x + r * .13, y - r), (x + r * .18, y), (x - r * .18, y)], pipe="deep", w=1.4), cushion(c, disc(x, y - r * 1.55, r, r * 1.12), pipe="deep", w=2, quilt=[curve([(x, y - r * 2.4), (x + r * .1, y - r * 1.5), (x, y - r * .7)])])]
def fence(xs, y, up=10): return [cord([(x, y(x) - up * v) for x in xs], 1.5, "way") for v in (.42, .82)] + [limb("way", (x, y(x) - up), (x, y(x)), 2.6, "brown", .9) for x in xs]


def lantern(x, y):
    """On a post, by the way."""
    return [limb("brown", (x, y - 25), (x, y), 3, "deep", 1), cord(curve([(x, y - 25), (x + 4, y - 29), (x + 8, y - 26), (x + 8, y - 23)]), 1.4, "navy"), cushion("butter", soft(x + 4, y - 22, 8, 9, 1.6), pipe="navy", w=1.5), limb("red", (x + 4.6, y - 22.6), (x + 11.4, y - 22.6), 2.6, "navy", .8)]


def bridge(x, y):
    top = lambda a, d=0: y - 7 * (1 - (a / 21) ** 2) - d; xs = np.linspace(-21, 21, 13); return [cushion("tan dots", [(x + a, top(a, 3)) for a in xs] + [(x + 21, y + 4)] + arc(x, y + 5, 11, 0, -180, 12, 8) + [(x - 21, y + 4)], pipe="brown", w=1.6), *[limb("way", (x + a, top(a, 12)), (x + a, top(a, 2)), 2.4, "brown", .9) for a in (-19, -6.5, 6.5, 19)], cord([(x + a, top(a, 12)) for a in xs], 2, "red")]


# from far to near: (what is sewn, how near it is)
_near = "-40,226 30,212 90,206 150,212 210,222 310,212"
PLACES = {
    "tall": dict(sun=(218, 163, 15), haze=(.235, .33), layers=[
        ([cushion("far", land("-40,188 10,178 50,186 100,172 150,182 200,168 250,180 310,172", 240), [("far2 pin", "-40,150 60,150 84,300 -40,300"), ("far2 dots", "150,150 206,150 190,300 128,300")], pipe=None)], .12), "sun",
        ([cushion("hill dots", land("-40,206 20,196 70,188 120,192 170,204 230,192 310,186", 262), [("hill2 check", "-40,170 34,170 60,320 -40,320"), ("hill3 flower", "96,170 150,170 168,320 110,320"), ("hill2 leaf", "206,170 320,170 320,320 226,320")], [curve("200,206 236,203 280,200"), curve("204,214 240,212 280,209"), curve("-10,214 16,209 40,206"), curve("-10,222 18,218 44,215")], pipe="deep", w=2.2, puff=1.6)], .30),
        (tree(136, 206, 11, "leaf dots"), .5), (tree(156, 209, 8, "pine flower"), .5), (house(96, 206, .47), .55),
        ([cushion("meadow2", land(_near, 660), [("hill2 leaf", [(-40, 190)] + curve("34,200 48,226 44,252") + curve("44,252 0,262 -40,270")), ("hill dots", [(150, 190)] + curve("150,205 164,232 196,252") + curve("196,252 250,244 320,250") + [(320, 190)]), ("hill3 pin", [(222, 190)] + curve("222,212 236,232 240,246") + curve("240,246 280,242 320,250") + [(320, 190)]), ("meadow", curve("196,252 212,300 205,352 192,400 203,447") + curve("203,447 250,443 320,438") + [(320, 250)] + curve("320,250 250,244 196,252")), ("deep", curve("-40,456 60,440 160,451 203,447 250,443 320,438") + [(320, 700), (-40, 700)]), ("way", ribbon("95,203 102,213 124,221 160,226 202,236 246,238 320,235", 5, 9))],
                 under("-40,268 0,262 44,252 110,250 196,254 250,248 320,252", (34, 70)) + [curve("-40,394 44,378 110,375 196,381 250,373 320,379")] + under("-40,498 60,476 160,492 240,482 320,468", (0, 45, 90)), pipe="deep", w=2.4, thread="meadow2", puff=1.8, deep=.5)], .6),
        (fence((184, 200, 216, 232, 248, 264, 280), lambda x: 231 - .02 * (x - 184)), .64), (lantern(171, 231), .66)],
        panes=[pane(96, 206, .47, "23,60 37,60 37,76 23,76"), pane(96, 206, .47, "71,60 85,60 85,76 71,76"), soft(175, 209, 8, 9, 1.6)], glow=((84, 191, 11, .8), (109, 191, 11, .8), (179, 214, 25, 2.1), (104, 214, 15, .7))),
    "wide": dict(sun=(484, 105, 13.5), haze=(.23, .37), layers=[
        ([cushion("far", land("-40,128 30,118 90,126 170,112 250,124 330,111 420,122 500,113 590,120", 180), [("far2 pin", "-40,90 60,90 84,220 -40,220"), ("far2 dots", "160,90 236,90 220,220 140,220"), ("far2 leaf", "330,90 410,90 396,220 312,220"), ("far2 pin", "500,90 600,90 600,220 516,220")], pipe=None)], .12), "sun",
        ([cushion("hill dots", land("-40,142 50,134 130,140 220,131 300,142 380,133 460,139 590,130", 205), [("hill2 check", "-40,100 34,100 56,260 -40,260"), ("hill3 flower", "170,100 226,100 244,260 186,260"), ("hill2 leaf", "226,100 296,100 290,260 244,260"), ("hill3 pin", "350,100 404,100 392,260 334,260"), ("hill2 check", "500,100 600,100 600,260 512,260")], [curve("-10,147 16,144 40,142"), curve("-10,154 18,151 44,149"), curve("234,139 262,141 290,147"), curve("238,146 262,148 288,154"), curve("512,143 540,140 566,138"), curve("512,151 540,148 566,146")], pipe="deep", w=2.2, puff=1.6)], .30),
        (tree(56, 152, 9, "pine flower"), .5), (tree(146, 154, 11, "leaf dots"), .5), (tree(166, 157, 8, "pine flower"), .5), (house(104, 151, .47), .55), (tree(386, 157, 8, "pine flower"), .5), (tree(502, 156, 10, "pine flower"), .5), (barn(428, 152, .47), .55),
        ([cushion("meadow2", land("-40,158 60,149 104,149 150,152 220,160 290,167 360,159 428,150 500,152 590,162", 420), [("hill2 leaf", [(-40, 130)] + curve("38,140 58,164 50,190") + curve("50,190 0,196 -40,204")), ("hill dots", [(520, 130)] + curve("484,150 490,176 510,196") + curve("510,196 550,190 600,194") + [(600, 130)]), ("hill3 pin", [(196, 130)] + curve("170,153 176,160 178,171") + curve("178,171 210,175 262,176") + curve("262,176 270,170 278,160")), ("meadow", curve("300,190 276,214 275,262 276,307") + curve("276,307 350,308 440,314 600,302") + [(600, 194)] + curve("600,194 550,190 510,196") + curve("510,196 450,187 390,197 300,190")), ("deep", curve("-40,313 90,302 190,311 276,307 350,308 440,314 600,302") + [(600, 460), (-40, 460)]), ("water", ribbon("292,160 284,170 288,182 298,190", 5, 12)), ("water", disc(304, 191, 34, 7.5)), ("way", ribbon("103,147 112,157 150,167 210,174 262,175", 4.5, 8)), ("way", ribbon("304,175 350,176 392,170 420,161 428,148", 8, 4.5))],
                 [curve("-40,226 60,214 160,222 268,215"), curve("286,216 380,223 480,213 600,221"), curve("-40,264 80,252 190,259 275,254 380,261 480,251 600,259"), curve("-40,338 90,327 190,337 300,331 440,340 600,327")], pipe="deep", w=2.4, thread="meadow2", puff=1.8, deep=.5)], .6),
        (fence((184, 199, 214, 229, 244), lambda x: 168 + .035 * (x - 184)), .64), (fence((322, 337, 352, 367), lambda x: 170 - .05 * (x - 322)), .64), (bridge(284, 176), .68), (lantern(253, 176), .66)],
        panes=[pane(104, 151, .47, "23,60 37,60 37,76 23,76"), pane(104, 151, .47, "71,60 85,60 85,76 71,76"), pane(428, 152, .47, "46,36 62,36 62,51 46,51"), soft(257, 154, 8, 9, 1.6)], glow=((92, 136, 11, .8), (117, 136, 11, .8), (112, 158, 15, .7), (428, 125, 11, .7), (261, 159, 27, 2.1)))}


def lay(t, S, near, z, seed):
    """Sews S on a cloth no larger than it has to be, and lays that on the picture."""
    q = np.array([(a + d * s.get("r", 0), b + d * s.get("r", 0)) for s in S for a, b in s["q"] for d in (-1, 1)]); k = t.k; n = lambda v: int(np.ceil(v * k / 48) * 48); w, h = t.w, t.h
    x0, x1 = max(q[:, 0].min() - 9, -14), min(q[:, 0].max() + 9, w + 14); y0, y1 = max(q[:, 1].min() - 9, -14), min(q[:, 1].max() + 9, h + 40); x0, y0 = np.floor(x0), np.floor(y0); W, H = n(x1 - x0), n(y1 - y0)
    s = sew(Table(W / k, H / k, k), moved(S, lambda p: [(x - x0, y - y0) for x, y in p]), seed); X, Y = round(x0 * k), round(y0 * k); a, b = max(X, 0), max(Y, 0); c, d = min(X + W, t.W), min(Y + H, t.H); own, his = np.s_[b:d, a:c], np.s_[b - Y:d - Y, a - X:c - X]
    fall = np.clip(np.roll(s.blur(s.A, 1.7 * k), (round(1.1 * k), round(.7 * k)), (0, 1)) * 1.25, 0, 1); fall[:round(3.5 * k)] = 0; g = s.A[his][..., None]; t.C[own] = t.C[own] * (1 - .42 * fall[his][..., None]) * (1 - g) + s.C[his]; near[own] = near[own] * (1 - s.A[his]) + z * s.A[his]; t.A[own] = np.maximum(t.A[own], s.A[his]); return s.A, own, his


@lru_cache(1)
def scene(name, over):
    """The quilt by day, what stands before the sky, how near it is, and where the button shows."""
    o = PLACES[name]; W, H = SIZE[name]; k = 4 * over; t = Table(W / 4, H / 4, k); y = t.y / t.h; t.C = t.cloth("sky_", 0, 5); t.C *= (1 - .02 * t.n["mid"] + .02 * t.n["soft"])[..., None] * (1 + (lin(INKS["low"]) / lin(INKS["sky_"]) - 1) * step(*o["haze"], y)[..., None]); near, moon = np.zeros_like(t.A), np.zeros_like(t.A)
    for i, l in enumerate(o["layers"]):
        if l == "sun": x, y_, r = o["sun"]; lay(t, [button(x, y_, r, "butter", "coral")], near, .10, 90); moon = step(.3, -.2, np.hypot(t.x - x, t.y - y_) - r); continue
        a, own, his = lay(t, l[0], near, l[1], i); moon[own] *= 1 - a[his]
    down = np.clip((t.y / t.h - near.dtype.type(.40 if name == "tall" else .46)) / .5, 0, 1); near = np.where(near >= .59, np.maximum(near, near + .34 * down), near); return t, near, moon


def night(t, moon, o):
    c = t.C; x, y = t.x, t.y; l = (c @ np.array([.21, .72, .07], F))[..., None]; m = moon[..., None]; n = (c * .72 + l * .28) * np.array([.105, .155, .34], F) * (1.25 - .35 * step(.0, .3, y / t.h))[..., None]; n = n * (1 - m) + l * .9 * np.array([.92, .93, .86], F) * m; far = np.hypot(x - o["sun"][0], y - o["sun"][1]); land = o["sun"][1] + 42
    n = n + np.array([.16, .20, .34], F) * .45 * (np.exp(-(far / 30) ** 2) * step(land + 20, land - 20, y))[..., None] * (1 - m)
    for a, b, r, v in o["glow"]: n = n + (c * 1.15 + .035) * np.array([1., .56, .20], F) * (v * .50 * np.exp(-((x - a) ** 2 + ((y - b) * 1.25) ** 2) / r ** 2))[..., None]
    for q in o["panes"]: p = t.shape(q)[..., None]; n = n * (1 - p) + c * np.array([1.35, 1.0, .5], F) * p
    return n


def paint(name, i, over):
    t, near, moon = scene(name, over); pic = t.C if i == 1 else night(t, moon, PLACES[name]); return fine(np.clip(pic, 0, 1).astype(F), .005), np.clip(t.A, 0, 1), np.clip(near, 0, 1)


if __name__ == "__main__":
    both(__file__, {"name": "Eiderdown Hills", "about": "Hills and fields sewn into one soft quilt, with a small house on it. At night its windows are lit, and a button is the moon.", "added": "2026-12-29", "tags": ["quilt", "patchwork", "cloth", "hills", "fields", "house", "cozy", "moon", "stitched", "countryside", "day and night"]}, paint, {"tall": .2277, "wide": .235}, over=1.5, jobs=1, quality=92)
