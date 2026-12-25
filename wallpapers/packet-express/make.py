"""Writes live.json: a small round train with parcels of light runs over a long bridge through a valley of screens at dusk. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from bits import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.76), (0, 2.4, 14), 0, 40, 190, 110)
STONE, RAIL, MOSS, LAMP, POST = range(5)
DECK = 1.62


def parts(x, y, z):
    # a bridge with arches, from edge to edge
    s = 2.6
    u = x - (np.floor(x / s) + 0.5) * s
    b = np.maximum(np.maximum(y - DECK, -3.2 - y), np.abs(z) - 0.52)
    arch = np.where(y > 0.35, np.hypot(u, (y - 0.35) * 1.05) - 0.98, np.abs(u) - 0.98)
    b = np.maximum(b, -arch)
    ledge = np.minimum(np.maximum(np.maximum(np.abs(y - DECK + 0.02) - 0.07, np.abs(z) - 0.62), np.abs(x) - 9), np.maximum(np.maximum(np.abs(y - 0.30) - 0.05, np.abs(z) - 0.60), 0.90 - np.abs(u)))
    yield np.minimum(b, ledge) * 0.8, STONE
    r = np.minimum(np.maximum(np.abs(y - DECK - 0.09) - 0.025, np.abs(np.abs(z) - 0.27) - 0.025), np.maximum(np.maximum(np.abs(y - DECK - 0.055) - 0.02, np.abs(z) - 0.42), 0.05 - np.abs(np.modf(np.abs(x / 0.22 + 60))[0] - 0.5) * 0.22))
    yield r, RAIL
    v = x - (np.floor(x / s + 0.5)) * s
    yield np.minimum(np.maximum(np.hypot(v, z + 0.56) - 0.03, np.abs(y - DECK - 0.55) - 0.6), np.maximum(np.abs(y - DECK - 1.12) - 0.02, np.maximum(np.abs(v) - 0.13, np.abs(z + 0.56) - 0.02))), POST
    yield ball(np.abs(v) - 0.12, y - DECK - 1.02, z + 0.56, 0.075, 0.09, 0.075), LAMP


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#6A60B8", "#C0A8E0", "#5AC8A0", "#FFD890", "#3A3670"] if NIGHT else ["#C8C0D8", "#8A7A90", "#5AC87A", "#FFF0C0", "#5A5A78"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    emit = np.zeros_like(base)
    s = m == STONE
    i = np.floor(y / 0.20)
    j = np.floor(x / 0.36 + 0.5 * (i % 2))
    a, b = np.abs(x / 0.36 + 0.5 * (i % 2) - j - 0.5) * 0.36, np.abs(y / 0.20 - i - 0.5) * 0.20
    gap = np.minimum(0.18 - a, 0.10 - b)
    c = base * (0.74 + 0.42 * chance(i, j))[:, None] * np.clip(gap / 0.02 * 0.4 + 0.55, 0.55, 1)[:, None]
    moss = s & (rough(x * 1.6, y * 1.6, z * 1.6) + 0.10 * np.clip(-y, 0, 2) > 0.60)
    c = np.where(moss[:, None], mix(rgb("#2A7A78" if NIGHT else "#4A9A58"), rgb("#5AD0A8" if NIGHT else "#A0D86A"), rough(x * 9, y * 9, z * 9)), c)
    lit = s & (np.abs(n[:, 2]) > 0.6) & (chance(i, j, 7.0) < 0.035)
    if NIGHT:
        emit = np.where(lit[:, None], np.stack([rgb(q) for q in ("#8CF4FF", "#FF9CD0", "#FFE08A")])[(chance(i, j, 2.0) * 3).astype(int) % 3] * 0.8, emit)
    base = np.where(s[:, None], c, base)
    emit = np.where((m == LAMP)[:, None], rgb("#FFD890") * (1.25 if NIGHT else 0.8), emit)
    return dict(base=base, emit=emit, metal=np.where(m == RAIL, 0.4, 0.0))


lamps = [((s * 2.6, DECK + 1.0, 0.1), "#FFC070", 0.9) for s in (-1, 0, 1)] if NIGHT else []
SKY_ = fade([(0, "#FF9CC0"), (0.30, "#7A6AD8"), (1, "#1C2068")])
scene = Scene(parts, surface, [((-7.6, -3.3, -0.75), (7.6, 2.95, 0.75))], SKY_, sun=(-0.50, 0.50, 0.66), warm="#D0C8FF" if NIGHT else "#FFF2DA", bright=0.75 if NIGHT else 1.2, cool="#5A58D0", dim=0.62, lamps=lamps)


def back(o, d):
    """A valley: hills made of steps with lit screens on them, and a river of light at the bottom."""
    x, y, ok = far_away(d)
    out = []
    TINT = ("#6AE4FF", "#FF8CC8", "#FFD07A", "#8AF0B0") if NIGHT else ("#FFFFFF", "#D8F0FF", "#FFF4DC", "#E0FFE8")
    for k, (t, amp, a, b, g) in enumerate(((7.0, 6.0, "#7A62C8", "#5A4AAE", 1.7), (0.0, 7.0, "#5C50B4", "#403A96", 2.3), (-8.5, 8.0, "#4440A0", "#2C2C80", 3.0)) if NIGHT else ((7.0, 6.0, "#B8CCEC", "#A0B8E0", 1.7), (0.0, 7.0, "#9CCAD0", "#7EB4C4", 2.3), (-8.5, 8.0, "#84C49A", "#62A884", 3.0))):
        i = np.floor(x / g + k * 0.31)
        X = (i + 0.5) * g
        wave = np.abs(np.sin(X * (0.048, 0.060, 0.050)[k] + (0.4, 2.2, 1.35)[k])) if k == 2 else 0.5 + 0.5 * np.sin(X * (0.09, 0.07, 0)[k] + (1.0, 3.9, 0)[k])
        line = np.floor((t + amp * wave * (2.0 if k == 2 else 1.4) - (7 if k == 2 else 0) + 1.6 * chance(i, k, 1.0)) / g * 1.6) * g / 1.6
        j = np.floor((line - y) / g)
        f, h = x / g + k * 0.31 - i - 0.5, (line - y) / g - j - 0.5
        c = mix(rgb(a), rgb(b), np.clip((line - y) / 22, 0, 1)) * (0.88 + 0.24 * chance(i, j, k))[:, None]
        c = np.where(((line - y) < 0.35)[:, None], c * 1.35, c)
        scr = (np.abs(f) < 0.34) & (np.abs(h) < 0.27) & (chance(i, j, k + 4) < (0.10, 0.14, 0.20)[k])
        tint = np.stack([rgb(q) for q in TINT])[(chance(i, j, 9.0) * 4).astype(int) % 4]
        c = np.where(scr[:, None], tint * (0.50 + 0.4 * chance(np.floor(f * 8), np.floor(h * 6), i))[:, None], c)
        out.append((c, ok & (y < line)))
    river = np.abs(x - 7 * np.sin(y * 0.16) - 2) < np.clip((-9 - y) * 0.55, 0, 40)
    s = rough(x * 0.5, y * 1.8, 0.0, 3)
    out.append((mix(rgb("#2A6AD0" if NIGHT else "#6AB8F0"), rgb("#8CF0FF" if NIGHT else "#E0F8FF"), np.clip((s - 0.38) * 3.4, 0, 1)), ok & river))
    a, b = layer(out)
    return (a if NIGHT else np.maximum(a - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)), b


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5

# ---- the train: an engine with a robot at the window, and three wagons
BODY, TRIM_, GLASS, WHEEL, ROOF, BOX, BAND, GLOW, INSIDE = range(9)
bot = Robot(2.62, 0.42, 0.10, 34, hands=((-0.30, 0.56, 0.24), (0.36, 0.90, 0.14)), size=0.62)
tr = Shot(shot.at, (0, 1.3, 14), 0, 40, 62, 16, wide=252)
GIFTS = [(-2.72, 0.24, 0.23, 0), (-2.22, 0.20, 0.19, 1), (-2.46, 0.62, 0.17, 2), (-1.02, 0.25, 0.24, 3), (-0.50, 0.21, 0.20, 0), (-0.76, 0.66, 0.18, 1), (0.60, 0.23, 0.22, 2), (1.05, 0.26, 0.21, 3), (0.84, 0.66, 0.16, 0)]


def train(x, y, z):
    yield from bot.parts(x, y, z)
    e = x - 2.45
    long = np.maximum(np.abs(e + 0.15) - 0.62, 0)
    b = box(e, y - 0.62, z, 0.86, 0.46, 0.36, 0.20)
    nose = ball(e - 0.62, y - 0.50, z, 0.50, 0.34, 0.33)
    b = melt(b, nose, 0.12)
    cab = box(e - 0.12, y - 0.82, z - 0.28, 0.40, 0.20, 0.34, 0.06)
    b = np.maximum(b, -cab)
    yield b, BODY
    yield box(e - 0.12, y - 0.80, z + 0.10, 0.44, 0.26, 0.02, 0.02), INSIDE
    yield np.minimum(box(e, y - 1.10, z, 0.72, 0.035, 0.38, 0.03), np.maximum(np.hypot(e + 0.45, z) - 0.10, np.abs(y - 1.20) - 0.12)), ROOF
    yield np.minimum(np.maximum(np.abs(b) - 0.02, np.abs(y - 0.42) - 0.035), box(e, y - 0.17, z, 0.94, 0.05, 0.33, 0.03)), TRIM_
    yield ball(e - 1.10, y - 0.52, z, 0.06, 0.10, 0.10), GLOW
    w = None
    for k, c in enumerate((0.82, -0.76, -2.46)):
        q = box(x - c, y - 0.30, z, 0.74, 0.17, 0.35, 0.05)
        q = np.maximum(q, -box(x - c, y - 0.44, z, 0.68, 0.20, 0.29, 0.03))
        w = q if w is None else np.minimum(w, q)
    yield w, BODY
    yield np.min([box(x - c, y - 0.46, z, 0.76, 0.022, 0.37, 0.01) for c in (0.82, -0.76, -2.46)] + [box(x - c, y - 0.24, z, 0.12, 0.03, 0.05, 0.01) for c in (1.60, 0.03, -1.61)], 0), TRIM_
    g = np.min([box(x - a, y - 0.42 - h, z, s, s, s, 0.02) for a, h, s, _ in GIFTS], 0)
    yield g, BOX
    t = np.min([np.maximum(box(x - a, y - 0.42 - h, z, s + 0.012, s + 0.012, s + 0.012, 0.0), np.minimum(np.abs(x - a), np.abs(z)) - 0.034) for a, h, s, _ in GIFTS], 0)
    yield t, BAND
    u = np.min([np.hypot(x - c, y - 0.13) for c in (3.0, 2.5, 2.0, 1.25, 0.40, -0.34, -1.18, -2.04, -2.88)], 0)
    yield np.maximum(u - 0.145, np.abs(np.abs(z) - 0.29) - 0.04), WHEEL


def look(p, n, m):
    x, y, z = p.T
    tab = ["#E8485E", "#FFD07A", "#8CF4FF", "#3A3670", "#FFF0D8", "#FFFFFF", "#FFFFFF", "#FFF4C8", "#FFC878"]
    base = np.stack([rgb(tab[k]) if k < 9 else V(1, 1, 1) for k in range(95)])[m].copy()
    emit, gloss = np.zeros_like(base), np.where(m == BODY, 0.6, 0.15).astype(F)
    robot_paint(p, m, base, emit, gloss)
    b = m == BODY
    wag = np.stack([rgb(c) for c in ("#5A6AE8", "#3AB8A8", "#E88A3E")])[np.clip(((0.82 + 0.8 - x) / 1.6).astype(int), 0, 2)]
    base = np.where((b & (x < 1.6))[:, None], wag, base)
    g = m == BOX
    d = np.stack([np.maximum(np.abs(x - a), np.abs(y - 0.42 - h)) - s for a, h, s, _ in GIFTS], 0).argmin(0)
    col = np.stack([rgb(c) for c in ("#FF8CC8", "#6AD8FF", "#FFE08A", "#A08CFF")])[np.array([q[3] for q in GIFTS])[d]]
    base = np.where(g[:, None], col, base)
    emit = np.where(g[:, None], col * (0.55 + 0.35 * np.clip(n[:, 2], 0, 1) + 0.25 * np.clip(n[:, 1], 0, 1))[:, None] * (0.95 if NIGHT else 0.0), emit)
    emit = np.where((m == GLOW)[:, None], rgb("#FFF4C8") * 1.4, emit)
    emit = np.where((m == INSIDE)[:, None], rgb("#FFC878") * (0.85 if NIGHT else 0.45), emit)
    hub = (m == WHEEL)
    return dict(base=base, emit=emit, gloss=gloss)


ts = Scene(train, look, [((-3.4, -0.05, -0.55), (3.75, 1.75, 0.75))], SKY_, sun=(0.35, 0.55, 0.75), warm="#E0D4FF" if NIGHT else "#FFF2DA", bright=0.95 if NIGHT else 1.2, cool="#6A62D8", dim=0.70)
tpic, tcov, _ = tr.take(ts)
tmask = tcov > 0.5
sheet, s2 = Sheet([(pic, mask)], 88), Sheet([(tpic, tmask)], 80, keep=("#8CF4FF",))
kit.OWN.update([*sheet.ink.values(), *s2.ink.values()])
C = shot.cell
layers = [*stars(60, 12, 0.32)] if NIGHT else []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.2)
if NIGHT:
    layers += halo(shot.at, [(*[round(v, 1) for v in shot.spot(s * 2.6, DECK + 1.0, -0.4)], 46) for s in (-1, 0, 1)], "#FFC878", 0.30, every=6, levels=3)
# it comes from the left, stops for nobody, and is gone; then the bridge is quiet for a while
tx, ty = shot.spot(0, DECK + 0.10, 0)
FAR = 400
run = [move("x", 24, (0, -FAR), (0.06, -FAR), (0.56, FAR), (1, FAR), ease="line"), move("y", 0.5, 0, -0.9, 0)]
seen = [move("alpha", 24, (0, 0), (0.055, 1), (0.57, 0), (1, 0), ease="step")]
layers += s2.cut(s2.rows(tpic, tmask), C, 0.5, shot.at, (0, round(ty, 1)), tr.hold, moves=run + seen)
ex, ey = tr.spot(3.60, 0.52, 0.1)
BEAM = ["." * k + "x" * (34 - k) if False else "".join("x" if abs(k - 6) < 0.8 + i * 0.17 and (i + k) % 2 == 0 else "." for i in range(34)) for k in range(13)]
if NIGHT:
    layers.append(pixels(BEAM, {"x": "#FFF4C8"}, C, 0.51, shot.at, (round(ex, 1), round(ey + ty, 1)), (0, 0.5), alpha=0.42, moves=run + seen))
kit.OWN.update(["#FFF4C8", "#FFFFFF", "#8CF4FF", "#FF9CD0", "#FFE08A"])
# rings of light puff out of the chimney, sparks dance behind the last wagon
px, py = tr.spot(2.0, 1.36, 0)
for i in range(8):
    t0 = 0.10 + 0.052 * i
    x = -FAR + 2 * FAR * (t0 - 0.06) / 0.5 + px
    ring_ = [".xxxx.", "x....x", "x....x", ".xxxx."]
    layers.append(pixels(ring_, {"x": ("#FFFFFF", "#FF9CD0", "#8CF4FF", "#FFE08A")[i % 4]}, C, 0.45, shot.at, (round(x, 1), round(py + ty, 1)), moves=[move("y", 24, (0, 0), (t0, 0), (t0 + 0.13, -52), (1, -52)), move("scale", 24, (0, 0.7), (t0, 0.7), (t0 + 0.13, 2.4), (1, 2.4)), move("alpha", 24, (0, 0), (t0, 0), (t0 + 0.005, 0.9), (t0 + 0.13, 0), (1, 0), ease="line")]))
# small lights on the river far below, birds in the evening
for i in range(8):
    x, y = shot.spot(0.6 + 0.9 * math.sin(i * 2.2), -1.0 - 0.28 * i, 0.6)
    layers.append(pixels(["xx"], {"x": "#FFFFFF"}, C, 0.19, shot.at, (round(x, 1), round(y, 1)), moves=[move("alpha", (4, 6)[i % 2], 0.1, 1, 0.1, phase=i * 0.38 % 1)]))
BIRD = [["b.....b", ".bb.bb.", "...b..."], [".......", "bbb.bbb", "...b..."], ["...b...", ".bb.bb.", "b.....b"], [".......", "bbb.bbb", "...b..."]]
kit.OWN.add("#F4ECFF")
for i, (y, t, p) in enumerate(((-168, 24, 0.0), (-158, 24, 0.03), (-176, 24, 0.045))):
    layers += frames(BIRD, {"b": "#F4ECFF"}, C * 0.8, 0.8, 0.3, shot.at, (0, y), moves=[move("x", t, 215, -215, phase=0.35 + p, ease="line"), move("y", 8, 5, -5, 5, phase=i * 0.3)])
ground = ["#141650", "#33349A", "#7A5AC0", "#FF9CC0"] if NIGHT else ["#4A98E4", "#84C0F2", "#B4DAF8", "#DCEEFA"]
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-5:][mask[-5:]], 0))
kit.OWN.add(low)
kit.OWN.update(ground)
write(__file__, [*layers, shot.under(low)], ground, [0, 0.35, 0.58, 0.74], L, still=7.2)
