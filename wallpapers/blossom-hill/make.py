"""Writes live.json: One tree in full blossom on a hill; a rabbit swings under it while petals drift down to the grass. Run it after changing anything here, then tools/build.py."""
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
from rooms import *
from rooms import changed, showing
L = 24
SKY_ = fade([(0, "#FFE0CC"), (0.35, "#F4CCE0"), (1, "#B0BCEC")]) if DAY else fade([(0, "#6A5098"), (0.4, "#34347C"), (1, "#141A4C")])
LIGHT = dict(sun=(-0.60, 0.42, 0.68), warm="#FFE8C8" if DAY else "#A0A8F0", bright=1.10 if DAY else 0.50, cool="#B8B8EC" if DAY else "#5058B0", dim=0.74)
def takes_turns(every, n, q, phase=0.0):
    """Picture q of n shows in its part of the time."""
    k = [(0, 1), (1 / n, 0), (1, 0)] if q == 0 else [(0, 0), (1 - 1 / n, 1), (1, 1)] if q == n - 1 else [(0, 0), (q / n, 1), ((q + 1) / n, 0), (1, 0)]
    return move("alpha", every, *k, phase=phase, ease="step")


def played(every, order, q):
    """Picture q shows whenever it comes in the list `order`, which fills the whole time."""
    ks, last = [], None
    for i, w in enumerate(order):
        on = 1 if w == q else 0
        if on != last:
            ks.append((round(i / len(order), 4), on))
            last = on
    return move("alpha", every, *ks, (1, last), ease="step")


def common(rows):
    """What several pictures share, and what is left of each."""
    same = ["".join(c[0] if len(set(c)) == 1 else "." for c in zip(*r)) for r in zip(*rows)]
    return same, [["".join("." if s != "." else c for c, s in zip(a, b)) for a, b in zip(r, same)] for r in rows]

AT = (0.5, 0.80)
shot = Shot(AT, (0, 2.0, 18), 0, 34, 208, 98, wide=486)
C = shot.cell
GRND, BARK, BLOOM, FUR, EARIN, EYEM, NOSEM, SEAT, ROPE, SCARF = range(10)
BR = [((0.0, 0.0, 0.0), (0.10, 1.35, 0.0), 0.36, 0.25), ((0.10, 1.3, 0.0), (-0.75, 2.5, 0.1), 0.22, 0.13), ((0.10, 1.3, 0.0), (0.35, 2.7, -0.2), 0.20, 0.12), ((0.12, 1.4, 0.05), (1.75, 2.62, 0.35), 0.19, 0.10), ((-0.75, 2.5, 0.1), (-1.7, 3.0, 0.2), 0.13, 0.07), ((0.35, 2.7, -0.2), (0.2, 3.9, 0), 0.12, 0.06), ((-0.75, 2.5, 0.1), (-0.7, 3.7, 0.2), 0.12, 0.06), ((1.75, 2.62, 0.35), (2.35, 3.1, 0.3), 0.10, 0.06), ((0.0, 0.25, 0.0), (-0.62, -0.05, 0.25), 0.18, 0.08), ((0.05, 0.25, 0.0), (0.60, -0.05, 0.30), 0.18, 0.08)]
r_ = np.random.RandomState(3)
PUFFS = []
for j in range(110):
    a, o = j * 2.39996, 1 - 2 * (j + 0.5) / 110
    rr = math.sqrt(1 - o * o)
    PUFFS.append((0.18 + 2.25 * rr * math.cos(a) + r_.uniform(-0.2, 0.2), 3.75 + 1.28 * o + r_.uniform(-0.15, 0.15) - 0.10 * abs(2.2 * rr * math.cos(a)) ** 1.4 * 0.5, 1.6 * rr * math.sin(a), r_.uniform(0.34, 0.56)))


def land(x, z):
    return -0.020 * x * x * 0.55 - 0.018 * np.clip(-z, 0, 40) ** 1.4 + 0.05 * rough(x * 0.8, z * 0.8, 0.0, 2)


def parts(x, y, z):
    yield (y - land(x, z)) * 0.8, GRND
    b = np.min([stick(x, y, z, p, q, a, c) for p, q, a, c in BR], 0) + 0.03 * (rough(x * 7, y * 2.0, z * 7, 2) - 0.5)
    yield b * 0.9, BARK
    fr = np.sqrt((x / 1.5) ** 2 + (y - 3.7) ** 2 + (z / 1.2) ** 2) - 2.5
    d = np.where(fr > 0.5, fr * 0.8, 9.0).astype(F)
    nr = fr <= 0.5
    if nr.any():
        X, Y, Z = x[nr], y[nr], z[nr]
        e = np.full(X.shape, 9.0, F)
        for u, v, w, r in PUFFS:
            e = np.minimum(e, ball(X - u, Y - v, Z - w, r, r * 0.80, r))
        d[nr] = (e + 0.26 * (rough(X * 5.5, Y * 5.5, Z * 5.5, 3) - 0.45)) * 0.75
    yield d, BLOOM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#A8D088", "#7A5460", "#F8A8C8", "#FFFFFF", "#F8B0C0", "#141018", "#F08098", "#B87850", "#E8D0A8", "#60B0D8")])[m].copy()
    t = m == GRND
    k = rough(x * 0.8, z * 0.8, 0.0, 4)
    bl = chance(np.floor(x * 16), np.floor(z * 8))
    c = mix(rgb("#8AC078"), rgb("#D0E49A"), np.clip(k * 1.7 - 0.35, 0, 1)) * (0.88 + 0.18 * bl)[:, None]
    i, j = np.floor(x * 6.5), np.floor(z * 4.2)
    q = chance(i, j, 3.0)
    dens = 0.05 + 0.40 * np.exp(-(np.hypot(x - 0.2, z * 1.1) / 2.4) ** 2)
    pe = (q < dens) & (np.hypot(x * 6.5 - i - 0.5, (z * 4.2 - j - 0.5) * 1.2) < 0.36)
    c = np.where(pe[:, None], np.stack([rgb(v) for v in ("#FFC8DC", "#FFFFFF", "#F8A0C0", "#FFE8A0")])[(q * 991 % 4).astype(int)], c)
    base[t] = c[t]
    t = m == BARK
    base[t] = (mix(rgb("#6A4654"), rgb("#A87C80"), np.clip(rough(x * 9, y * 1.6, z * 9, 3) * 1.8 - 0.4, 0, 1)))[t]
    t = m == BLOOM
    f = np.clip(0.32 + 0.42 * n[:, 1] - 0.22 * n[:, 0] + 0.75 * (rough(x * 7, y * 7, z * 7, 2) - 0.42), 0, 1)
    c = np.where((f < 0.5)[:, None], mix(rgb("#F090B4"), rgb("#FFBCD4"), np.clip(f * 2, 0, 1)), mix(rgb("#FFBCD4"), rgb("#FFF6F8"), np.clip(f * 2 - 1, 0, 1)))
    s = chance(np.floor(x * 19), np.floor(y * 19), np.floor(z * 19))
    c = np.where((s > 0.90)[:, None], rgb("#FFFFFF"), np.where((s < 0.05)[:, None], rgb("#F078A0"), c))
    base[t] = c[t]
    return dict(base=base, gloss=np.full(len(x), 0.03, F), thin=np.where(m == BLOOM, 0.45, 0))


def far_back(o, d):
    x, y, ok = far_away(d)
    out = [(far(np.broadcast_to(rgb("#FFF4D4" if DAY else "#F4F0FF") * (1.4 if DAY else V(8.0, 5.6, 2.5)), (len(x), 3))), ok & (np.hypot(x + 15, y - 14) < (5.2 if DAY else 4.0)))]
    cols = [("#A8B0E4", "#D4C8F0"), ("#98BCC8", "#C0D8C8"), ("#90C098", "#C0DCA0")] if DAY else [("#363A84", "#4A4A98"), ("#2A3A6E", "#3A4C80"), ("#26405E", "#36566C")]
    for k, (h, a) in enumerate(((4.0, 14.0), (0.5, 9.0), (-3.5, 6.0))):
        e = h + a * (rough(x / 26 + 5.1 * k + 1, k * 5.0, 0.0, 4) - 0.25)
        t = rough(x * 0.4 + k, y * 0.9, 0.0, 4)
        out.append((far(mix(rgb(cols[k][0]), rgb(cols[k][1]), np.clip(t * 1.6 - 0.3, 0, 1))), ok & (y < e)))
    return layer(out)


# ---- the rabbit on its swing, drawn for itself; its ropes end where the branch is
TOPY = 2.62
def rabbit(lean):
    def q(x, y, z):
        """The middle of the seat is at 0, 0.62, 0."""
        yield box(x, y - 0.58, z, 0.46, 0.035, 0.17, 0.01), SEAT
        yield np.maximum(np.hypot(np.abs(x) - 0.40, z) - 0.016, np.maximum(0.58 - y, y - TOPY)), ROPE
        ax = np.abs(x)
        k = math.radians(lean)
        Z = z + (y - 0.62) * math.tan(k) * 0
        b = ball(x, y - 0.86, Z, 0.215, 0.27, 0.19)
        h = melt(ball(x, y - 1.28, Z - 0.03, 0.205, 0.185, 0.185), ball(ax - 0.06, y - 1.23, Z - 0.17, 0.075, 0.06, 0.06), 0.04)
        e = np.maximum(ball(ax - 0.085 - 0.10 * (y - 1.62), y - 1.62, Z + 0.02, 0.062, 0.25, 0.045), -9)
        leg = np.minimum(stick(ax, y, Z, (0.10, 0.70, 0.08), (0.12, 0.66, 0.36), 0.095, 0.080), stick(ax, y, Z, (0.12, 0.66, 0.36), (0.125, 0.50 + 0.10 * lean, 0.43), 0.072, 0.080))
        arm = stick(ax, y, Z, (0.18, 1.02, 0.03), (0.385, 1.02, 0.03), 0.062, 0.055)
        yield np.min([melt(b, h, 0.06), e, leg, arm], 0), FUR
        yield ball(ax - 0.085 - 0.10 * (y - 1.62), y - 1.62, Z - 0.030, 0.035, 0.19, 0.03), EARIN
        yield ball(ax - 0.088, y - 1.31, Z - 0.185, 0.028, 0.038, 0.025), EYEM
        yield ball(x, y - 1.262, Z - 0.235, 0.026, 0.019, 0.02), NOSEM
        yield np.maximum(np.hypot(x, Z) - 0.15, np.abs(y - 1.09) - 0.03) - 0.025, SCARF
    def f(p, n, m):
        c = np.stack([rgb(c) for c in ("#A8D088", "#7A5460", "#F8A8C8", "#FFF8F0", "#F8B0C0", "#141018", "#F08098", "#C08858", "#F0D8B0", "#58A8D8")])[m] * (0.92 + 0.12 * rough(p[:, 0] * 14, p[:, 1] * 14, p[:, 2] * 14, 2))[:, None]
        ck = (m == FUR) & (np.hypot(np.abs(p[:, 0]) - 0.145, p[:, 1] - 1.235) < 0.035) & (p[:, 2] > 0.1)
        c = np.where(ck[:, None], rgb("#FFC0C8"), c)
        return dict(base=c, gloss=np.where(m == EYEM, 0.9, 0.04))
    s_ = Shot(AT, (0, 1.3, 14), 0, 34, 94, 0, wide=52)
    a, b, _ = s_.take(Scene(q, f, [((-0.55, 0.3, -0.3), (0.55, TOPY + 0.02, 0.6))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * (1 if DAY else 1.3)}), None, 4)
    return a, b > 0.5, s_
RB = [rabbit(k) for k in (0, 1)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-17, -7, -22), (17, 0.2, 16.4)), ((-3.6, -0.2, -2.7), (3.9, 6.0, 2.7))], SKY_, **LIGHT), far_back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
toys = Sheet([q[:2] for q in RB], 26)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
clo, cm = puffs(300, 46, 8, *(("#FFF8F4", "#FCE4EC", "#DCCCEC") if DAY else ("#5A5AA4", "#46468E", "#343474")), many=3)
cs_ = Sheet([(clo, cm)], 12)
kit.OWN.update(cs_.ink.values())
sky_ = [dict(q_, moves=[move("x", 24, -10, 10, -10)]) for q_ in cs_.cut(cs_.rows(clo, cm), 2.2, 0.04, AT, (0, -300))]

layers = ([] if DAY else [*stars(60, 8, 0.36)]) + sky_
# the swing hangs from the big branch: it turns around its upper end
bx, by = shot.spot(1.62, TOPY, 0.9)
kit.OWN.add("#5A8A58" if DAY else "#121C40")
gx, gy = shot.spot(1.62, land(np.array([1.62]), np.array([0.9]))[0], 0.9)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
layers.append(pixels(["..xxxxxxxxxxxx..", "xxxxxxxxxxxxxxxx", "xxxxxxxxxxxxxxxx", "..xxxxxxxxxxxx.."], {"x": "#5A8A58" if DAY else "#121C40"}, C * 1.5, 0.35, AT, (round(gx, 1), round(gy, 1)), alpha=0.45, moves=[move("x", 4, -30, 30, -30)]))
top = 94 - TOPY * 34
G2 = [toys.rows(*q[:2]) for q in RB]
same, rest = common(G2)
sw = [move("turn", 4, 17, -17, 17)]
for q in range(-1, 2):
    layers.append(about(lone(same if q < 0 else rest[q], toys.ink, C, 0.5, AT, (round(bx, 1), round(by, 1)), (0.5, round(top / 94, 4)), moves=sw if q < 0 else [*sw, dict(takes_turns(4, 2, q), phase=0.0)])))
# a few blossoms in front of the ropes' ends
p2, m2 = pic.copy(), np.zeros_like(mask)
cx_, cy_ = int(bx / C + shot.wide / 2), int(by / C + 208)
yy, xx = np.mgrid[0:pic.shape[0], 0:pic.shape[1]]
pinkish = (pic[..., 0] > pic[..., 1] + 0.06) & (pic[..., 0] - pic[..., 1] > (pic[..., 0] - pic[..., 2]) - 0.02)
m2 = (np.abs(xx - cx_) < 24) & (yy < cy_ + 3) & (yy > cy_ - 16) & pinkish
layers += shot.cut(sheet, sheet.rows(pic, m2), 0.55)
# petals come down
PET = [["pp.", "ppq", ".qq"], [".p.", "ppp", "qpq"], ["pppp", ".qq."]]
pc = ("#FFD0E0", "#F090B8") if DAY else ("#C898D0", "#8A5AA0")
kit.OWN.update(pc)
r2 = np.random.RandomState(6)
for i in range(20):
    T_ = (12, 8, 12, 24)[i % 4]
    x0 = float(r2.uniform(-150, 170))
    n_ = 3 if T_ < 24 else 6
    ph = round(r2.rand(), 3)
    layers.append(pixels(PET[i % 3], {"p": pc[0], "q": pc[1]}, C * (0.9 + 0.4 * r2.rand()), 0.6, AT, (round(x0, 1), 0), moves=[move("y", T_, -150, 130, phase=ph, ease="line"), move("x", T_, 0, 70, phase=ph, ease="line"), move("x", T_ / n_, -13, 13, -13, phase=round(r2.rand(), 2)), move("turn", T_ / n_, -60, 60, -60, phase=round(r2.rand(), 2)), move("alpha", T_, (0, 0), (0.10, 1), (0.88, 1), (1, 0), phase=ph)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#A8B4E8", "#D0C0E4", "#F4CCE0", "#FFE0CC"] if DAY else ["#121848", "#26286C", "#423E88", "#6A5098"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.30, 0.46, 0.60], L, still=0.6)
