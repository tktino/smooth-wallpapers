"""Writes live.json: an old street on a night of Ramadan: brass and glass lanterns on strings, carved balconies, a minaret. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.765), (0, 2.3, 13), 0, 40, 210, 128)
STREET, WALL, SCREEN, BRASS, GLASS, WIRE, DOOR, TRAY, TOWER, BEAM = range(10)
LAMPS = [(-1.55, 3.30, 0.6, 0.62, 0), (0.05, 3.02, 0.9, 0.78, 1), (1.60, 3.36, 0.5, 0.60, 2), (-0.80, 3.75, -3.0, 0.62, 3), (0.95, 3.70, -3.0, 0.62, 4), (-0.15, 4.05, -6.5, 0.66, 0)]
TINT = ["#FF5A4A", "#FFC23A", "#3AD0A0", "#4A9CFF", "#C870F0"]
STAND = [(-1.72, 0.0, 2.6, 0.66, 3), (1.78, 0.0, 2.9, 0.60, 0)]


def fanous(X, Y, Z, s):
    """A Ramadan lantern hanging from its ring: brass foot, colored panes in eight ribs, a dome and a crown. About 1.3 high, middle at 0."""
    X, Y, Z = X / s, Y / s, Z / s
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    w = np.pi / 4
    f = a - np.round(a / w) * w
    q = r * np.cos(f)
    wide = 0.27 + 0.10 * np.clip((Y + 0.28) / 0.50, 0, 1) - 0.05 * np.clip((Y - 0.10) / 0.2, 0, 1)
    pane = np.maximum(q - wide, np.abs(Y) - 0.28)
    rib = np.maximum(np.maximum(np.abs(q - wide) - 0.022, np.abs(r * np.sin(np.abs(f) - w / 2)) - 0.022), np.abs(Y) - 0.29)
    band = np.minimum(np.maximum(np.abs(q - 0.27) - 0.05, np.abs(Y + 0.29) - 0.03), np.maximum(q - 0.38, np.abs(Y - 0.29) - 0.03))
    mid = np.maximum(np.abs(q - wide) - 0.016, np.abs(np.abs(Y - 0.02) - 0.10 - 0.05 * np.cos(f * 8)) - 0.012)
    foot = turned(r, Y, [(-0.44, 0.17), (-0.40, 0.18), (-0.36, 0.12), (-0.31, 0.24)])
    top = turned(r, Y, [(0.30, 0.36), (0.34, 0.33), (0.42, 0.28), (0.50, 0.17), (0.55, 0.09), (0.60, 0.11), (0.65, 0.05), (0.70, 0.02)])
    loop_ = np.hypot(np.hypot(X, Y - 0.77) - 0.065, Z) - 0.016
    return pane * s * 0.85, np.minimum(np.minimum(np.minimum(rib, band), mid), np.minimum(np.minimum(foot, top), loop_)) * s * 0.85


def parts(x, y, z):
    s = np.abs(x)
    yield y - 0.018 * rough(x * 5, z * 5), STREET
    # houses on both sides, each a little different, with doors and balconies of turned wood
    k = np.floor((z + 20) / 4.2)
    f = (z + 20) - k * 4.2 - 2.1
    side = np.where(x > 0, 1.0, 0.0)
    line = 2.75 + 0.28 * chance(k, side) - 0.02 * z
    wall = line - s
    arch = np.maximum(np.where(y > 1.35, np.hypot(f + 0.55, (y - 1.35) * 0.85), np.abs(f + 0.55)) - 0.52, -y)
    niche = np.maximum(arch, line - 0.05 - s)
    # each house has its own height, with a cornice and a stepped edge; near ones are kept below the clock
    roof = 2.3 + np.minimum(3.5, 2.72 * (13 - (k * 4.2 - 17.9)) / 13) + 0.45 * chance(k, side, 4.0) - 0.45
    tooth = 0.17 * (np.abs(np.modf(np.abs(z + 40) / 0.5)[0] - 0.5) < 0.27)
    lip = np.maximum(np.maximum(line - 0.12 - s, np.abs(y - roof + 0.32) - 0.06), np.abs(f) - 2.09)
    yield np.maximum(np.minimum(np.maximum(wall, -np.maximum(arch, s - line - 0.16)), lip), y - roof - tooth) * 0.7, WALL
    yield np.maximum(arch, np.abs(s - line - 0.16) - 0.03), DOOR
    out_ = line - s
    bal = np.maximum(np.maximum(np.abs(out_ - 0.30) - 0.36, np.abs(f - 0.55) - 0.82), np.abs(y - 3.05) - 0.72)
    yield np.maximum(bal, y - roof + 0.1) * 0.8, SCREEN
    base = np.minimum(np.maximum(np.maximum(np.abs(out_ - 0.32) - 0.42, np.abs(f - 0.55) - 0.88), np.minimum(np.abs(y - 3.80) - 0.06, np.abs(y - 2.30) - 0.07)), np.maximum(np.maximum(out_ - 0.62 + (2.25 - y) * 0.9, np.abs(np.abs(f - 0.55) - 0.6) - 0.06), np.maximum(y - 2.28, 1.7 - y)))
    yield np.maximum(base, y - roof + 0.1) * 0.8, BEAM
    # the minaret at the end of the street
    q = np.hypot(x - 0.75, z + 15)
    a = np.arctan2(z + 15, x - 0.75)
    yield turned(q, y, [(0, 0.80), (3.9, 0.70), (4.05, 0.98), (4.30, 1.02), (4.35, 0.56), (6.2, 0.50), (6.32, 0.76), (6.52, 0.78), (6.57, 0.34), (7.2, 0.32), (7.3, 0.44), (7.55, 0.42), (7.9, 0.16), (8.1, 0.05)], False) * 0.8, TOWER
    # lanterns on their strings
    b, g = None, None
    for a_, h, c, size, _ in LAMPS:
        p, q = fanous(x - a_, y - h, z - c, size)
        b, g = (q, p) if b is None else (np.minimum(b, q), np.minimum(g, p))
    for a_, h, c, size, _ in STAND:
        p, q = fanous(x - a_, y - 0.44 * size - h, z - c, size)
        b, g = np.minimum(b, q), np.minimum(g, p)
    yield b, BRASS
    yield g, GLASS
    d = None
    for c, h, sag in ((0.6, 4.35, 0.50), (0.9, 4.20, 0.52), (0.5, 4.40, 0.5), (-3.0, 4.72, 0.45), (-6.5, 5.1, 0.45)):
        t = np.clip(s / 2.9, 0, 1)
        e = np.hypot(y - h + sag * (1 - t * t), z - c) - 0.013
        d = e if d is None else np.minimum(d, e)
    yield np.maximum(d, s - 3.0) * 0.8, WIRE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#8A7468", "#C89A72", "#7A4A30", "#E8B050", "#FFFFFF", "#3A2A34", "#5A3426", "#D8B060", "#C8A080", "#8A5634")])[m].copy()
    f = m == STREET
    i = np.floor(z / 0.42)
    a = x / 0.55 + 0.5 * (i % 2)
    u, v = np.modf(np.abs(a + 40))[0], np.modf(np.abs(z / 0.42 + 80))[0]
    base = np.where(f[:, None], base * (0.72 + 0.45 * chance(np.floor(a), i))[:, None] * np.where((np.minimum(u, 1 - u) < 0.06) | (np.minimum(v, 1 - v) < 0.08), 0.5, 1)[:, None], base)
    w = (m == WALL) | (m == TOWER)
    s = np.where(m == TOWER, np.arctan2(z + 15, x - 0.75), z)
    i = np.floor(y / 0.36)
    a = s / 0.75 + 0.5 * (i % 2)
    joint = (np.abs(np.modf(np.abs(a + 50))[0] - 0.5) > 0.47) | (np.abs(np.modf(np.abs(y / 0.36 + 9))[0] - 0.5) > 0.45)
    band = np.where((i % 2 == 0)[:, None], rgb("#D8AE84"), rgb("#B47C66"))
    base = np.where(w[:, None], band * (0.72 + 0.35 * chance(np.floor(a), i) + 0.2 * rough(s * 3, y * 3))[:, None] * np.where(joint, 0.7, 1)[:, None], base)
    d = m == DOOR
    k = np.floor((z + 20) / 4.2)
    g = (z + 20) - k * 4.2 - 1.55
    carve = np.abs(np.abs(np.modf(np.abs(g + 9) / 0.26)[0] - 0.5) + np.abs(np.modf(np.abs(y) / 0.26)[0] - 0.5) - 0.32) < 0.07
    base = np.where((d & carve)[:, None], rgb("#A8703E"), base)
    base = np.where((m == BEAM)[:, None], base * (0.8 + 0.5 * rough(z * 3, y * 12, x))[:, None], base)
    emit = np.zeros((len(x), 3), F)
    q = m == GLASS
    if q.any():
        for a_, h, c, size, col in LAMPS + [(a_, h + 0.44 * z_, c, z_, col) for a_, h, c, z_, col in STAND]:
            on = q & (np.abs(x - a_) < 0.5 * size) & (np.abs(y - h) < 0.45 * size) & (np.abs(z - c) < 0.5 * size)
            t = np.arctan2(z - c, x - a_)
            which = (np.floor(t / (np.pi / 4) + 0.5).astype(int) + 8) % 2
            warm = np.exp(-(((x - a_) / size) ** 2 + ((y - h + 0.05 * size) / size) ** 2) * 14)
            first, second = rgb(TINT[col]), rgb(TINT[(col + 1) % 5])
            emit = np.where(on[:, None], mix(np.where((which == 0)[:, None], first, second) * 0.85, rgb("#FFE8A0") * 1.1, warm * 0.42), emit)
    # warm light behind the screens
    back_ = (m == SCREEN) & (np.abs(n[:, 0]) > 0.5) & (np.abs(y - 3.05) < 0.70) & (chance(k, x > 0) < 0.75)
    q = m == SCREEN
    side_ = np.where(np.abs(n[:, 0]) > 0.5, z, x)
    a, b = np.modf(np.abs(side_ + 40) / 0.17)[0] - 0.5, np.modf(np.abs(y) / 0.17)[0] - 0.5
    hole = np.abs(a) + np.abs(b) < 0.34
    frame = (np.abs(np.modf(np.abs((z + 20) - k * 4.2 - 2.65 + 0.82) / 0.547)[0] - 0.5) > 0.44) & (np.abs(n[:, 0]) > 0.5) | (np.abs(np.abs(y - 3.05) - 0.24) < 0.035)
    base = np.where(q[:, None], np.where(frame[:, None], rgb("#A86A40"), np.where(hole[:, None], rgb("#2A1820"), rgb("#7A4A30"))), base)
    glow_ = back_ & hole & ~frame
    emit = np.where(glow_[:, None], rgb("#FFA848") * (0.95 - 0.35 * np.clip(np.abs(y - 2.9), 0, 1))[:, None], emit)
    return dict(base=base, metal=(m == BRASS) * 0.95, gloss=f * 0.35, emit=emit)


night = fade([(0, "#4A4488"), (0.25, "#2A2C70"), (1, "#0E1240")])
lamps = [((a, h, c), TINT[k] if k != 1 else "#FFC060", 1.5) for a, h, c, _, k in LAMPS[:6]] + [((a, 0.35, c + 0.3), "#FFB868", 1.1) for a, _, c, _, _ in STAND] + [((0, 2.2, 3.5), "#FFC890", 1.6)]
scene = Scene(parts, surface, [((-7, -0.02, -19), (7, 0.06, 9)), ((-7, 0, -19), (-1.6, 9, 9)), ((1.6, 0, -19), (7, 9, 9)), ((-1.2, 0, -17), (2.3, 8.3, -13)), ((-3, 2.2, -7.2), (3, 5.2, 1.6))], night, sun=(-0.3, 0.7, 0.5), warm="#8A9AE8", bright=0.40, cool="#5A5CB0", dim=0.62, lamps=lamps, steps=130)


def back(o, d):
    x, y, ok = far_away(d)
    r = np.hypot(x - 9.0, y - 26)
    i = np.floor(x / 4)
    f = (np.modf(np.abs(x / 4 + 40))[0] - 0.5) * 4
    top = 3 + 6 * chance(i, 2.0) ** 1.5
    win = (np.abs(np.abs(f) - 0.9) < 0.24) & (np.abs(np.modf(np.abs(y + 30 + 1.3 * chance(i, 8.0)) / 3.6)[0] - 0.5) < 0.17) & (chance(i, np.floor((y + 30 + 1.3 * chance(i, 8.0)) / 3.6), np.sign(f)) < 0.34)
    return layer([(rgb("#34306C"), ok & (y < top + 3 * chance(i, 9.0) - 1)), (rgb("#4C4076") * (0.75 + 0.5 * chance(i, 6.0))[:, None], ok & (y < top - 1.5) & (np.abs(f) < 1.9)), (rgb("#FFC060"), ok & win & (y < top - 2.6))])


pic, cover, _ = shot.take(scene, back)
H, W = pic.shape[:2]
DARK = "#0E1236"
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90, keep=("#FFF0C0",))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
# ---- the lanterns breathe, each in its own time; the moon stands over the street; light dust
shine = []
for i, (a, h, c, size, k) in enumerate(LAMPS[:5] + [(a, 0.3, c, s_, k) for a, _, c, s_, k in STAND]):
    x, y = shot.spot(a, h, c)
    shine += halo(shot.at, [(x, y, 78 * size)], TINT[k] if k != 1 else "#FFC860", 0.40, every=(4, 6, 3, 8, 6, 4, 8)[i], depth=0.6, levels=3)
air = [pixels(["x"], {"x": ("#FFE0A0", "#FFC8E0", "#C8F0FF")[i % 3]}, shot.cell, 0.7, shot.at, (round(-110 + 220 * float(chance(i, 3.0)), 1), 60), moves=[move("y", 24, 0, -240, phase=i / 14, ease="line"), move("alpha", 24, 0, 0.9, 0.3, 0.9, 0, phase=i / 14), move("x", 8, -6, 6, -6, phase=i * 0.3 % 1)]) for i in range(14)]
n_ = 26                                                          # the young moon over the roofs
x, y = np.meshgrid((np.arange(n_ * 4) + 0.5) / n_ / 2 - 1, 1 - (np.arange(n_ * 4) + 0.5) / n_ / 2)
part = lambda v: v.reshape(n_, 4, n_, 4).mean((1, 3))
bow = part(((np.hypot(x, y) < 0.97) & (np.hypot(x + 0.30, y - 0.22) > 0.84)) * 1.0)
rim = part((np.hypot(x, y) < 0.97) * 1.0)
moon = pixels(["".join("#" if b > 0.6 else "o" if b > 0.25 else "x" if q > 0.5 and MOOD != "day" else "." for b, q in zip(r, s)) for r, s in zip(bow, rim)], {"#": "#FFF4D0", "o": "#C8B8C0", "x": "#24265E"}, shot.cell, 0.2, shot.at, (-44, -306))
write(__file__, [*stars(120, 8, 0.6), *halo(shot.at, [(-44, -306, 62)], "#FFE8C0", 0.22, every=12, depth=0.12), moon, *layers, *shine, *air, shot.under("#3A2E3C")], [DARK, "#161A4C", "#2A2C70", "#4A4488"], [0, 0.32, 0.55, 0.72], L, still=2)
