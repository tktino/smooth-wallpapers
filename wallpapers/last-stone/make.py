"""Writes live.json: Curling: a granite stone glides over the ice into the rings and gently nudges another one away. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
SKY_ = fade([(0, "#8A5A98"), (1, "#141C50")]) if not DAY else fade([(0, "#D8ECF8"), (1, "#5AA0E0")])
LIGHT = dict(sun=(-0.42, 0.66, 0.60), warm="#EEF0FF" if not DAY else "#FFF4DC", bright=1.0 if not DAY else 1.12, cool="#6A6AB8" if not DAY else "#90B0E0", dim=0.60)
L = 24

shot = Shot((0.5, 0.80), (0, 4.6, 12), 0, 44, 236, 92)
ICE, BOARD, WALLM, WINM, BEAM, BENCH, FLAGM, BROOM, PADM = range(9)
HZ = -2.6                                                        # the middle of the rings


def parts(x, y, z):
    ax = np.abs(x)
    yield y, ICE
    yield np.maximum(np.abs(z + 9.5) - 0.12, np.abs(y - 0.35) - 0.35), BOARD
    yield z + 13.0, WALLM
    yield box(np.abs(np.abs(x) - 2.6) - 1.30, y - 4.7, z + 12.95, 1.05, 1.0, 0.06), WINM
    yield np.maximum(np.abs(np.abs(np.abs(x) - 2.6) - 2.6) - 0.15, np.abs(z + 12.85) - 0.15), BEAM
    yield np.minimum(box(x, y - 0.95, z + 11.4, 7, 0.07, 0.35, 0.02), box(x, y - 1.45, z + 11.9, 7, 0.32, 0.06, 0.02)), BENCH
    a, b = spin(x - 1.55, z - 2.3, 62)
    yield np.minimum(stick(a, y, b, (-1.3, 0.10, 0), (1.5, 0.10, 0), 0.035), 9), BROOM
    yield box(a + 1.42, y - 0.09, b, 0.11, 0.07, 0.36, 0.04), PADM
    f = None
    for i in range(-6, 7):
        q = np.maximum(np.maximum(np.abs(x - i * 0.62) * 1.0 + (3.45 + 0.05 * i % 2 - y) * 0.0 + np.clip(3.45 - y, 0, 9) * 0.62 - 0.24, np.maximum(y - 3.45, 3.02 - y)), np.abs(z + 12.6) - 0.015)
        f = q if f is None else np.minimum(f, q)
    yield f, FLAGM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#EAF4FC", "#2A5AA0", "#D8C4A8", "#A8D8F0", "#A8683E", "#C89050", "#F05A5A", "#F8C840", "#E8484E")])[m].copy()
    emit = np.zeros_like(base)
    i = m == ICE
    if i.any():
        X, Z = x[i], z[i]
        T = np.abs
        c = rgb("#E8F2FC") * (0.94 + 0.05 * rough(X * 1.2, Z * 1.2, 0.0, 3) + 0.05 * (chance(np.floor(X * 26), np.floor(Z * 18)) > 0.8))[:, None]
        r = np.hypot(X, Z - HZ)
        t = 0.93 + 0.10 * rough(X * 7, Z * 7, 0.0, 2)
        c = np.where((r < 2.30)[:, None], rgb("#3A78C8") * t[:, None], c)
        c = np.where((r < 1.53)[:, None], rgb("#F0F6FC") * t[:, None], c)
        c = np.where((r < 0.78)[:, None], rgb("#E04850") * t[:, None], c)
        c = np.where((r < 0.24)[:, None], rgb("#F4F8FC"), c)
        ln = (T(X) < 0.022) | (T(Z - HZ) < 0.030) | (T(Z - HZ + 2.33) < 0.030)
        c = np.where(ln[:, None], rgb("#3A4A6A"), c)
        c = np.where((T(Z - 3.9) < 0.09)[:, None], rgb("#E04850"), c)
        c = np.where((T(T(X) - 3.4) < 0.07)[:, None], rgb("#3A4A6A"), c)
        base[i] = c
    b = m == BOARD
    pan = np.floor(x / 1.8 + 40).astype(int) % 4
    base = np.where((b & (y < 0.60) & (y > 0.10))[:, None], np.stack([rgb("#2A5AA0"), rgb("#F4F8FC"), rgb("#E8484E"), rgb("#F4F8FC")])[pan], np.where(b[:, None], rgb("#F8C840"), base))
    w = m == WALLM
    base = np.where((w & (not DAY))[:, None], base * V(0.36, 0.34, 0.48), base)
    base = np.where(w[:, None], base * planks(y, x, 0.42, 5.0)[:, None], base)
    g = m == WINM
    X = np.abs(np.abs(x) - 2.6) - 1.30
    fr = (np.abs(X) < 0.045) | (np.abs(np.abs(X) - 1.0) < 0.06) | (np.abs(y - 4.7) < 0.045) | (np.abs(np.abs(y - 4.7) - 0.95) < 0.06)
    hill = y < 4.15 + 0.55 * np.sin(x * 0.9 + 1) + 0.5 * (rough(x * 2, 1.0, 0.0, 3) - 0.5)
    see = np.where(hill[:, None], rgb("#F0F6FF") if DAY else rgb("#6A7AC0"), mix(rgb("#D8ECF8"), rgb("#7AB8E8"), np.clip((y - 3.8) / 1.7, 0, 1)) if DAY else mix(rgb("#4A4488"), rgb("#1A2060"), np.clip((y - 3.8) / 1.7, 0, 1)))
    fir = (np.abs(np.modf(np.abs(x * 1.7 + 40))[0] - 0.5) < 0.42 * np.clip((4.55 + 0.3 * np.sin(x * 3) - y) / 0.7, 0, 1)) & (y < 4.6)
    see = np.where(fir[:, None], rgb("#3E7A5E") if DAY else rgb("#22305E"), see)
    emit = np.where((g & ~fr)[:, None], see * 0.85, emit)
    base = np.where(g[:, None], np.where(fr[:, None], rgb("#F8F4EC"), 0), base)
    for k in (BEAM, BENCH):
        base = np.where((m == k)[:, None], base * grain(p[:, [1, 0, 2]] if k == BEAM else p, 0.5)[:, None], base)
    f = m == FLAGM
    base = np.where(f[:, None], np.stack([rgb(c) for c in ("#F05A5A", "#F8C840", "#3A8AD8", "#FFFFFF", "#3AB078")])[np.round(x / 0.62).astype(int) % 5], base)
    return dict(base=base, emit=emit, gloss=np.where(i, 0.42, 0.04))


li = dict(LIGHT)
if not DAY:
    li.update(bright=0.46, lamps=[((-2.4, 4.6, -4.0), "#FFE4B8", 4.4), ((2.4, 4.6, -4.0), "#FFE4B8", 4.4), ((0, 4.6, 3.0), "#FFE4B8", 3.4)])
pic, cover, _ = shot.take(Scene(parts, surface, [((-8, -0.02, -13.1), (8, 7.4, 5.0))], SKY_, **li))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 4, 44)
# ---- the stones: granite with a colored handle, in eight turns
def stone(col, turn_):
    def q(x, y, z):
        r = np.hypot(x, z)
        body = np.maximum(np.hypot(np.maximum(r - 0.30, 0), np.maximum(np.abs(y - 0.20) - 0.04, 0)) - 0.145, -9)
        yield body, 0
        a, b = spin(x, z, turn_)
        cap = np.maximum(r - 0.225, np.abs(y - 0.37) - 0.025)
        h = np.min([stick(a, y, b, (-0.13, 0.38, 0), (-0.13, 0.52, 0), 0.042), stick(a, y, b, (-0.13, 0.53, 0), (0.20, 0.555, 0), 0.046, 0.040)], 0)
        yield np.minimum(cap, h), 1
    def f(p, n, m):
        x, y, z = p.T
        g = rgb("#8A909C") * (0.72 + 0.55 * chance(np.floor(x * 42), np.floor(y * 42), np.floor(z * 42)))[:, None]
        band = (m == 0) & (np.abs(y - 0.20) < 0.055)
        base = np.where((m == 1)[:, None], rgb(col), np.where(band[:, None], rgb("#C8CCD4") * (0.85 + 0.2 * chance(np.floor(x * 30), np.floor(z * 30)))[:, None], g))
        return dict(base=base, gloss=np.where(m == 1, 0.35, 0.45))
    return Scene(q, f, [((-0.46, 0, -0.46), (0.46, 0.62, 0.46))], SKY_, **{**LIGHT, "bright": 1.05 if DAY else 0.95, "warm": "#FFF4E0"})
ss = Shot(shot.at, (0, 5.6, 14), 0.25, 50, 23, 18, wide=52)
def takes(col, n, off=0):
    out = []
    for k in range(n):
        a, b, _ = ss.take(stone(col, off + 360 * k / n), None, 3)
        out.append((a, b > 0.5))
    return out
RED, YEL = takes("#E8404A", 8), takes("#F8C830", 1, 40) + takes("#F8C830", 1, 100)
RST = takes("#E8404A", 1, 200)
sheet = Sheet([(pic, mask)], 88, (wall_,))
toys = Sheet([*RED, *YEL, *RST], 48)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
E = 12
K0 = 44 / 50
SH = "#8AA0C4" if DAY else "#4A5490"
kit.OWN.add(SH)
def put(rows_, x, z, moves, front=0.4, still_=False):
    a, b = shot.spot(x, 0, z)
    k = 12 / (12 - z)
    out = []
    off = (round(a, 1), round(b, 1)) if still_ else (0, 0)
    c = round(C * K0 * (k if still_ else 1), 3)
    w = ["...xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx....", "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx", "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx", "...xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx..."]
    out.append(pixels(w, {"x": SH}, c, front - 0.01, shot.at, (off[0] + 5, off[1] + 5), alpha=0.7, moves=[m for m in moves if m["what"] != "turn"]))
    for r, extra in rows_:
        out.append(lone(r, toys.ink, c, front, shot.at, off, ss.hold, moves=[*moves, *extra]))
    return out
T0, T1, T2 = 0.06, 0.60, 0.72
A, B = (-0.95, 3.6), (0.30, HZ + 0.62)
def way(t):                                                      # it goes slower and slower and curls to the side
    s = T0 + (T2 - T0) * t
    if s < T1:
        k = (s - T0) / (T1 - T0)
        e = 1 - (1 - k) ** 1.6 * 1.0
        e = e * 0.985 + 0.015 * k
        x = A[0] + (B[0] - A[0]) * (0.55 * e + 0.45 * e ** 3)
        return x, 0, A[1] + (B[1] - A[1]) * e
    k = (s - T1) / (T2 - T1)
    e = 1 - (1 - k) ** 2
    return B[0] - 0.06 * e, 0, B[1] - 0.42 * e
def nudged(t):
    e = 1 - (1 - t) ** 2.2
    return B[0] + 0.22 + 1.05 * e, 0, B[1] - 0.80 - 1.05 * e
fade_ = move("alpha", E, (0, 0), (0.005, 0), (0.05, 1), (0.93, 1), (0.99, 0), (1, 0))
fade2 = move("alpha", E, (0, 0), (0.005, 0), (0.05, 1), (0.93, 1), (0.99, 0), (1, 0))
rs = [toys.rows(*q) for q in YEL + RST]
layers += put([(rs[1], [])], -1.05, HZ - 0.9, [], still_=True)
layers += put([(rs[2], [])], 1.55, HZ + 0.7, [], still_=True)
layers += put([(rs[0], [])], 0, 0, [*fly(shot, E, nudged, 24, T1, 0.86), fade2], 0.41)
go = fly(shot, E, way, 50, T0, T2)
n = len(RED)
spinK = []
STEPS = 20                                                       # pictures of the turn while it glides
for i in range(n):
    ks = [(0, 1 if i == 0 else 0)]
    for k in range(1, STEPS + 1):
        t = round(T0 + (T1 + 0.04 - T0) * (k / STEPS) ** 1.25, 4)
        ks.append((t, 1 if k % n == i else 0))
    ks.append((1, 1 if i == 0 else 0))
    spinK.append(move("alpha", E, *ks, ease="step"))
r8 = [toys.rows(*q) for q in RED]
layers += put([(r, [k]) for r, k in zip(r8, spinK)], 0, 0, [*go, fade_], 0.42)
# it comes and goes softly: a veil of the same ice is not possible, so the stone itself fades
for l in layers[-n:]:
    pass
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=7.6)
