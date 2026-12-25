"""Writes live.json: windows of a computer float in the air, each with a small world in it; a robot sits on one and fishes in another. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from bits import *

NIGHT = kit.MOOD != "day"
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away

L = 24
C = 5 / 3
AT = (0.5, 0.60)
r = np.random.RandomState(2)


def grid_(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(F)
    return x + 0.5, y + 0.5


def g8(c):
    return np.clip(c, 0, 1) ** (1 / 2.2)


def meadow_(w, h):
    x, y = grid_(w, h)
    c = mix(rgb("#4AA0F0"), rgb("#D0F0FF"), np.clip(y / (h * 0.62), 0, 1).ravel()).reshape(h, w, 3)
    for cx, cy, s in ((w * 0.24, h * 0.22, 1.0), (w * 0.70, h * 0.15, 0.8), (w * 0.52, h * 0.34, 0.5)):
        d = np.min([np.hypot((x - cx - a * s) / 1.25, y - cy - b * s) - q * s for a, b, q in ((0, 0, 7), (-9, 3, 5), (9, 2.5, 5.5), (17, 4.5, 3), (-16, 4.5, 3))], 0)
        on = (d < 0) & (y < cy + 6.5 * s)
        c[on] = mix(rgb("#FFFFFF"), rgb("#B8D4F0"), np.clip((y[on] - cy + 5 * s) / (12 * s), 0, 1))
    for k, (a, b, ph, u, v) in enumerate((("#8AC0C8", "#6AA0B0", 0.6, 0.50, 0.10), ("#7ACC6A", "#4A9A4A", 2.2, 0.62, 0.09), ("#A0DC5A", "#3E8E3A", 4.4, 0.76, 0.07))):
        top = h * (u + v * np.sin(x / w * 6.0 + ph) + 0.02 * np.sin(x / w * 17 + ph * 3))
        on = y > top
        t = np.clip((y - top) / (h * 0.42), 0, 1)
        g = mix(rgb(a), rgb(b), t[on]) * (0.86 + 0.30 * chance(np.floor(x[on]), np.floor(y[on] / 2), k))[:, None]
        c[on] = g
    fl = (y > h * 0.80) & (chance(x // 1, y // 1, 6.0) < 0.05)
    c[fl] = np.stack([rgb(q) for q in ("#FFFFFF", "#FFE060", "#FF8CB0")])[(chance(x[fl] // 1, y[fl] // 1, 7.0) * 3).astype(int) % 3]
    tx, ty = w * 0.80, h * 0.62                                   # one tree on the hill
    on = (np.abs(x - tx) < 1.6) & (y > ty - 6) & (y < ty + 9)
    c[on] = rgb("#7A5236")
    d = np.min([np.hypot(x - tx - a, y - ty - b) - q for a, b, q in ((0, -14, 9), (-7, -9, 6.5), (7, -9, 6.5))], 0) + 2.4 * (rough(x / 2.2, y / 2.2) - 0.5)
    on = d < 0
    c[on] = mix(rgb("#2E7A3A"), rgb("#9CDC5A"), np.clip(0.55 - (x[on] - tx + y[on] - ty + 10) / 26 + 0.5 * (rough(x[on] / 1.6, y[on] / 1.6) - 0.5), 0, 1))
    return g8(c)


def reef(w, h):
    x, y = grid_(w, h)
    c = mix(rgb("#58D8E8"), rgb("#12408E"), np.clip(y / h, 0, 1).ravel() ** 0.8).reshape(h, w, 3)
    ray = np.clip(np.sin((x + y * 0.45) / w * 19) * np.sin((x + y * 0.45) / w * 7 + 1), 0, 1) * np.clip(1 - y / (h * 0.8), 0, 1)
    c = c + ray[..., None] * 0.22
    sand = h * (0.86 + 0.03 * np.sin(x / w * 9))
    on = y > sand
    c[on] = rgb("#E8C890") * (0.55 + 0.35 * rough(x[on] / 3, y[on] / 1.5))[:, None]
    for k, (cx, hi, col) in enumerate(((0.10, 0.34, "#FF6A7A"), (0.22, 0.20, "#FFB04A"), (0.80, 0.30, "#C06AF0"), (0.92, 0.42, "#FF7AB0"), (0.66, 0.14, "#5AE0A0"))):
        X, Y = x - cx * w, h * 0.90 - y
        t = np.clip(Y / (hi * h), 0, 1)
        if k % 2 == 0:                                           # a branching coral
            d = np.min([np.abs(X - a * t * w * 0.10 - 1.5 * np.sin(Y / 4 + a * 5)) - 2.1 * (1.15 - t) for a in (-1.1, -0.4, 0.4, 1.1)], 0)
        else:                                                    # a round one with folds
            d = np.hypot(X / 1.25, Y) - hi * h * 0.75
        on = (d < 0) & (Y > -2) & (Y < hi * h)
        c[on] = rgb(col) * (0.55 + 0.40 * (np.sin(X[on] * 1.5 + 2 * np.sin(Y[on] * 0.7)) > 0) + 0.25 * t[on])[:, None]
    return g8(c)


def desert(w, h):
    x, y = grid_(w, h)
    c = np.stack([np.interp(y / h, [0, 0.35, 0.62], [rgb(a)[k] for a in ("#5A3A9E", "#F07A6A", "#FFD08A")]) for k in range(3)], -1).astype(F)
    on = np.hypot(x - w * 0.62, y - h * 0.46) < h * 0.17
    c[on] = mix(rgb("#FFF4C0"), rgb("#FFB060"), np.clip((y[on] - h * 0.3) / (h * 0.3), 0, 1))
    for k, (u, v, ph, a, b) in enumerate(((0.58, 0.05, 1.0, "#E08A5A", "#8A3A5A"), (0.70, 0.07, 3.2, "#F0A05A", "#A04A4E"), (0.86, 0.06, 5.1, "#F8B868", "#B85A4A"))):
        top = h * (u + v * np.abs(np.sin(x / w * 4.4 + ph)) * -1 + v)
        side = np.cos(x / w * 4.4 + ph) * np.sin(x / w * 4.4 + ph) > 0
        on = y > top
        c[on] = np.where(side[..., None], rgb(a), rgb(b))[on] * (0.9 + 0.14 * (np.sin((y - top) * 1.2 + np.sin(x / 5)) > 0.3))[on][:, None]
    X, Y = x - w * 0.18, h * 0.90 - y
    d = np.minimum(np.maximum(np.abs(X) - 2.6, np.abs(Y - 11) - 13), np.minimum(np.maximum(np.abs(X - 5) - 5, np.abs(Y - 10) - 1.8), np.maximum(np.abs(X - 9) - 1.8, np.abs(Y - 14) - 5)))
    d = np.minimum(d, np.minimum(np.maximum(np.abs(X + 5) - 5, np.abs(Y - 14) - 1.8), np.maximum(np.abs(X + 8.5) - 1.8, np.abs(Y - 17.5) - 5)))
    on = d < 0
    c[on] = np.where((np.floor(X) % 3 == 0)[..., None], rgb("#2A6A4E"), rgb("#4A9A5E"))[on]
    return g8(c)


def winter(w, h):
    x, y = grid_(w, h)
    c = mix(rgb("#101A5A"), rgb("#5A7AD8"), np.clip(y / (h * 0.7), 0, 1).ravel()).reshape(h, w, 3)
    aur = np.clip(1 - np.abs(y - h * (0.24 + 0.08 * np.sin(x / w * 7))) / (h * 0.16), 0, 1) * (0.5 + 0.5 * np.sin(x * 1.1 + 3 * np.sin(x / 7)))
    c = c + aur[..., None] * rgb("#5AF0B0") * 0.75
    st = chance(x // 1, y // 1, 2.0) < 0.012
    c[st & (y < h * 0.5)] = 1
    for k in range(13):
        cx, base_, hi = w * (k + 0.3 + 0.5 * float(chance(k, 1.0))) / 12.6, h * (0.80 + 0.05 * float(chance(k, 2.0))), h * (0.24 + 0.20 * float(chance(k, 3.0)))
        t = (base_ - y) / hi
        q = np.modf(np.clip(t, 0, 0.999) * 4)[0]
        on = (t > 0) & (t < 1) & (np.abs(x - cx) < hi * 0.30 * (1.08 - t) * (1.05 - 0.45 * q))
        c[on] = np.where((q > 0.60)[..., None] | ((x - cx < -hi * 0.05) & (q > 0.35))[..., None], rgb("#F0F6FF"), rgb("#1E4A5E"))[on]
    on = y > h * (0.80 + 0.03 * np.sin(x / w * 8))
    c[on] = mix(rgb("#F4F8FF"), rgb("#8AA4E0"), np.clip((y[on] - h * 0.8) / (h * 0.2), 0, 1))
    return g8(c)


def window(inside, w, h, bar="#4A6AE8", soft="#F4F0FA"):
    """A frame with a bar on top and three round knobs; its size with the frame is w + 6, h + 16."""
    W, H = w + 6, h + 16
    x, y = grid_(W, H)
    c = np.zeros((H, W, 3), F)
    c[:] = rgb(soft)
    top = y < 12
    c[top] = mix(rgb(bar), rgb(bar) * 1.7 + 0.08, np.clip(1 - y[top] / 12, 0, 1))
    for k, q in enumerate(("#FF6A6A", "#FFC84A", "#5AD88A")):
        d = np.hypot(x - 7.5 - k * 7, y - 6) - 2.4
        c[d < 0] = rgb(q)
        c[(d < -0.9) & (y < 5.5) & (x < 7.5 + k * 7)] = rgb("#FFFFFF")
    lines = top & (np.abs(y - 6) < 3.2) & (np.floor(y) % 2 == 0) & (x > 32) & (x < W - 8)
    c[lines] = rgb(bar) * 0.55
    edge = (x < 1) | (y < 1) | (x > W - 1) | (y > H - 1)
    c[edge] = rgb("#2A2A5E")
    c[(np.abs(y - 12.5) < 0.6)] = rgb("#2A2A5E")
    c = g8(c)
    c[13:13 + h, 3:3 + w] = inside(w, h)
    c[13:14, 3:3 + w] *= 0.6
    c[13:13 + h, 3:4] *= 0.7
    on = np.ones((H, W), bool)
    for a, b in ((0, 0), (0, W - 1), (H - 1, 0), (H - 1, W - 1)):
        on[a, b] = False
    on[0, 1] = on[1, 0] = on[0, W - 2] = on[1, W - 1] = False
    return c, on


big = window(meadow_, 112, 66, "#4A6AE8")
sea = window(reef, 104, 62, "#E8609A")
sand = window(desert, 62, 40, "#E8883A")
snow = window(winter, 62, 44, "#7A5AE0")
# the robot: a small scene of its own; sits on the edge with a rod
shot = Shot(AT, (0, 0.9, 12), 0, 32, 80, 30, wide=180)
bot = Robot(0, 0, 0, 24, hands=((-0.30, 0.42, 0.28), (0.36, 0.46, 0.26)), sit=True, size=1.25)
ROD = 1


def parts(x, y, z):
    yield from bot.parts(x, y, z)
    yield stick(x, y, z, (0.35, 0.50, 0.30), (1.85, 1.30, 0.55), 0.034, 0.014), ROD


def surface(p, n, m):
    base = np.stack([rgb("#C88A4A") if k == ROD else V(1, 1, 1) for k in range(95)])[m].copy()
    emit, gloss = np.zeros_like(base), np.zeros(len(p), F)
    robot_paint(p, m, base, emit, gloss)
    return dict(base=base, emit=emit, gloss=gloss)


scene = Scene(parts, surface, [((-1.0, -0.2, -0.6), (2.2, 2.2, 1.0))], fade([(0, "#FFD0E8"), (1, "#5A6AE0")]), sun=(-0.45, 0.6, 0.66), warm="#FFF0E0", bright=1.05, cool="#8A90E8", dim=0.75)
if NIGHT and kit.MOOD:
    pass
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
s1, s2 = Sheet([big, sea, (pic, mask)], 88, keep=("#8CF4FF",)), Sheet([sand, snow], 88)
kit.OWN.update([*s1.ink.values(), *s2.ink.values()])

# ---- the sea of lines below: rows that run towards us
SEA_Y = 128
layers = [*stars(70, 12, 0.34)] if NIGHT else []
INKS = ("#5AD0FF", "#A08CFF", "#FF8CD0") if NIGHT else ("#FFFFFF", "#F0F8FF", "#D8ECFF")
kit.OWN.update(INKS)
FLOOR = "#1C2070" if NIGHT else "#6AB0EC"
kit.OWN.add(FLOOR)
layers.append(path(rect(-2000, SEA_Y, 4000, 2500), FLOOR, 0.05, AT))
# lines to the horizon, as one picture of dots, and rows that come nearer
w, h = 250, 150
x, y = grid_(w, h)
X, Q = (x - w / 2) * C, (y * C + 1.0)
u = X / Q * 2.0
near = np.abs(u - np.round(u)) * Q / 2.0
rows = ["".join("x" if near[j, i] < 0.9 and (Q[j, i] > 9 or (i + j) % 2) else "." for i in range(w)) for j in range(h)]
layers.append(pixels(rows, {"x": INKS[1]}, C, 0.05, AT, (0, SEA_Y), (0.5, 0), alpha=0.75))
for k in range(8):
    ts = [i / 16 for i in range(17)]
    ys = [3.0 * (90.0 ** t) for t in ts]
    layers.append(path(rect(-2000, -0.8, 4000, 1.7), INKS[0], 0.05, AT, (0, SEA_Y), moves=[move("y", 12, *[(t, round(v, 2)) for t, v in zip(ts, ys)], phase=k / 8, ease="line"), move("alpha", 12, (0, 0), (0.10, 0.7), (0.95, 0.85), (1, 0), phase=k / 8)]))
# the windows, from the back to the front, each floats in its own time
def put(sheet, art_, cell, x, y, depth, bob):
    return sheet.cut(sheet.rows(*art_), cell, depth, AT, (x, y), (0.5, 0.5), moves=bob)
shade = lambda art_, cell, x, y, depth, bob: [path(poly(rounded(-art_[1].shape[1] * cell / 2, -art_[1].shape[0] * cell / 2, art_[1].shape[1] * cell, art_[1].shape[0] * cell, 4)), "#080A38", depth, AT, (x + 5, y + 6), alpha=0.28, moves=bob)]
b1, b2, b3, b4 = [move("y", 12, 4, -4, 4)], [move("y", 8, -4, 4, -4)], [move("y", 8, 3, -3, 3, phase=0.3)], [move("y", 12, -3, 3, -3, phase=0.4)]
for art_, sh, x, y, d, b in ((snow, s2, -112, -142, 0.15, b3), (sand, s2, -122, 54, 0.18, b2)):
    layers += shade(art_, C * 0.92, x, y, d, b) + put(sh, art_, C * 0.92, x, y, d, b)
SX, SY = 46, 82
layers += shade(sea, C, SX, SY, 0.3, b4) + put(s1, sea, C, SX, SY, 0.3, b4)
# fish in the sea window: they turn before the edge
FISH = [["...oo....", ".ooowo..o", "okooowooo", "oooowoooo", ".ooowo..o", "...oo...."], ["...oo....", ".ooowo.o.", "okooowoo.", "oooowooo.", ".ooowo.o.", "...oo...."]]
for i, (y, col, t, a, ph) in enumerate(((-6, "#FFB03A", 12, 58, 0.0), (14, "#FF6A8A", 8, 50, 0.4), (-20, "#FFF0A0", 24, 62, 0.7))):
    kit.OWN.update([col, "#FFFFFF"])
    for way in (0, 1):
        F_ = [[q[::-1] for q in f] for f in FISH] if way else FISH
        run = [(0, a), (0.48, -a), (0.5, -a), (0.98, a), (1, a)]
        seen = [(0, 1), (0.49, 0), (0.99, 1), (1, 1)] if way == 0 else [(0, 0), (0.49, 1), (0.99, 0), (1, 0)]
        layers += frames(F_, {"o": col, "w": "#FFFFFF", "k": "#1A1A3A"}, C * 0.9, 0.5, 0.31, AT, (SX, SY + 8 + y), moves=b4 + [move("x", t, *run, phase=ph), move("alpha", t, *seen, phase=ph, ease="step")])
for i in range(5):
    layers.append(pixels([".xx.", "x..x", "x..x", ".xx."], {"x": "#D8F8FF"}, C * 0.85, 0.31, AT, (SX - 60 + 28 * i, SY + 50), moves=b4 + [move("y", 6, 0, -70, phase=i * 0.38 % 1, ease="line"), move("alpha", 6, (0, 0), (0.1, 0.8), (0.9, 0.7), (1, 0), phase=i * 0.38 % 1)]))
kit.OWN.add("#D8F8FF")
BX, BY = -42, -62
layers += shade(big, C, BX, BY, 0.45, b1) + put(s1, big, C, BX, BY, 0.45, b1)
RX, RY = BX + 30, BY - 68 + 17
layers += s1.cut(s1.rows(pic, mask), C, 0.46, AT, (RX, RY), shot.hold, moves=b1)
for l in blink(bot, shot, C, 0.47, 6, 0.2):
    l["off"] = [round(l["off"][0] + RX, 1), round(l["off"][1] + RY, 1)]
    l["moves"] = l["moves"] + b1
    layers.append(l)
# the line goes down in front into the sea window, with a hook of light
tx, ty = shot.spot(1.85, 1.30, 0.55)
tx, ty = tx + RX, ty + RY
LONG = 186
line = ["x"] * LONG
kit.OWN.update(["#F4F0FA", "#FF5A5A", "#FFFFFF"])
layers.append(pixels(line, {"x": "#F4F0FA"}, C * 0.8, 0.5, AT, (round(tx, 1), round(ty, 1)), (0.5, 0), moves=b1 + [move("turn", 6, -0.5, 0.5, -0.5)]))
layers.append(pixels([".rrr.", "rrrrr", "rrrrr", "wwwww", ".www."], {"r": "#FF5A5A", "w": "#FFFFFF"}, C * 0.9, 0.51, AT, (round(tx, 1), round(ty + LONG * C * 0.8, 1)), moves=b1 + [move("y", 6, (0, 0), (0.60, 0), (0.66, 7), (0.72, 0), (0.78, 5), (0.84, 0), (1, 0)), move("x", 6, 2.0, -2.0, 2.0)]))
# the hand of the computer flies past like a bird
HAND = ["k.........", "kk........", "kwk.......", "kwwk......", "kwwwk.....", "kwwwwk....", "kwwwwwk...", "kwwwwwwk..", "kwwwwkkkk.", "kwkwwk....", "kk.kwwk...", "k..kwwk...", "....kk...."]
kit.OWN.update(["#1A1A3A", "#FFFFFF"])
layers.append(pixels(HAND, {"k": "#1A1A3A", "w": "#FFFFFF"}, C * 1.15, 0.6, AT, (0, 0), moves=along(24, lambda t: (90 * math.cos(6.28319 * t) + 40 * math.sin(6.28319 * 2 * t), -86 + 44 * math.sin(6.28319 * t)), 48, turn=False)))
ground = ["#141650", "#33349A", "#8A5AC8", "#FF9CC8"] if NIGHT else ["#3E90E4", "#7ABCF4", "#BEE0FA", "#E8F6FF"]
kit.OWN.update(ground)
write(__file__, layers, ground, [0, 0.35, 0.60, 0.76], L, still=2)
