"""Writes live.json: a paper boat with a small robot goes down a river of light between tall racks full of small lamps. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from bits import *

NIGHT = kit.MOOD != "day"
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away

L = 24
shot = Shot((0.5, 0.80), (0, 2.6, 13), 0, 42, 240, 95)
BOAT, LAMP, POLE = range(3)
bot = Robot(0.05, 0.16, 0.0, -18, hands=((-0.44, 0.30, 0.10), (0.34, 0.80, 0.16)), sit=True, size=1.15)


def parts(x, y, z):
    yield from bot.parts(x, y, z)
    # a folded paper boat, seen from the front and a little from the side
    a, c = spin(x, z, -32)
    k = np.clip((y + 0.42) / 0.90, 0, 1)
    long, wide = 1.05 + 0.62 * k, 0.26 + 0.42 * k
    hull = np.maximum(np.maximum(np.abs(a) / np.maximum(long, 0.1) + np.abs(c) / np.maximum(wide, 0.1) * 0.62 - 1.0, 0 * a - 9) * 0.42, np.maximum(-0.42 - y, y - 0.46 - 0.20 * np.abs(a)))
    inner = np.maximum(np.abs(a) / np.maximum(long - 0.07, 0.1) + np.abs(c) / np.maximum(wide - 0.05, 0.1) * 0.62 - 1.0, 0 * a - 9) * 0.42
    yield np.maximum(hull, -np.maximum(inner, 0.12 - y)) * 0.8, BOAT
    q = (0.34 * math.cos(math.radians(18)) - 0.16 * math.sin(math.radians(18))) * 1.15 + 0.05
    w = (0.16 * math.cos(math.radians(18)) + 0.34 * math.sin(math.radians(18))) * 1.15
    yield np.minimum(stick(x, y, z, (q, 0.62, w), (q + 0.10, 2.05, w), 0.022), stick(x, y, z, (q + 0.10, 2.05, w), (q + 0.48, 1.98, w), 0.018)), POLE
    yield np.minimum(box(x - q - 0.46, y - 1.76, z - w, 0.085, 0.12, 0.085, 0.02), stick(x, y, z, (q + 0.46, 1.98, w), (q + 0.46, 1.86, w), 0.012)), LAMP


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(("#FFF6EA", "#FFC860", "#8A5E46")[k]) if k < 3 else V(1, 1, 1) for k in range(95)])[m].copy()
    emit, gloss = np.zeros_like(base), np.zeros(len(p), F)
    robot_paint(p, m, base, emit, gloss)
    b = m == BOAT
    a, c = spin(x, z, -32)
    fold = (np.abs(np.abs(a) * 0.5 + y - 0.20) < 0.012) | (np.abs(a) < 0.010)
    lines = (np.abs(np.modf(np.abs(y * 7 + 0.35 * a + 50))[0] - 0.5) > 0.45)
    base = np.where(b[:, None], base * np.where(fold, 0.78, np.where(lines, 0.90, 1))[:, None], base)
    emit = np.where((m == LAMP)[:, None], rgb("#FFC860") * (1.35 if NIGHT else 0.7), emit)
    return dict(base=base, emit=emit, gloss=gloss, thin=b * 0.5)


scene = Scene(parts, surface, [((-2.2, -0.6, -1.6), (2.2, 2.3, 1.6))], fade([(0, "#6AC8FF"), (0.3, "#5A5AD0"), (1, "#1A1C5A")]), sun=(-0.35, 0.55, 0.75), warm="#FFE8D8" if NIGHT else "#FFF2DA", bright=1.15 if NIGHT else 1.2, cool="#5AA8F0", dim=0.75, lamps=[((0.95, 1.7, 0.9), "#FFC060", 1.1), ((0, -0.6, 1.8), "#4AD0FF", 1.1)] if NIGHT else [])
pic, cover, _ = shot.take(scene)
mask = cover > 0.5

# ---- the canyon: racks to both sides in perspective, painted point by point
W_, H_ = shot.wide, shot.up + shot.down
yy, xx = np.mgrid[0:H_, 0:W_].astype(F)
X, Y = (xx + 0.5 - W_ / 2) / shot.scale, (shot.up - yy - 0.5) / shot.scale
HOR, EYE_ = 2.55, 13.0                                            # the horizon and the distance of the eye, as in the shot
sharp = 3
def world(x, y):
    """What is at a place of the picture: the river, or a rack on the left or right."""
    dx, dy = x, y - HOR
    depth = np.full(x.shape, 1e9, F)
    kind = np.zeros(x.shape, int)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(dy < 0, -(HOR + 0.45) / dy, 1e9)             # the floor
    kind[t < 200], depth[t < 200] = 1, t[t < 200]
    U, Vv = np.zeros(x.shape, F), np.zeros(x.shape, F)
    side = np.sign(x)
    # racks: walls at both sides that step in and out
    for r, wall in enumerate((3.9, 4.7)):
        with np.errstate(divide="ignore", invalid="ignore"):
            q = np.where(np.abs(dx) > 1e-4, wall / np.abs(dx), 1e9)
        z = q * EYE_
        i = np.floor(z / 5.2)
        inn = (chance(i, side, 1.0) < 0.55) == (r == 0)
        yw = HOR + dy * q
        top = 5.6 + 3.4 * chance(i, side, 2.0) - 0.025 * z
        on = inn & (q < depth) & (yw < top) & (z > 9) & (z < 150)
        kind[on], depth[on], U[on], Vv[on] = 2 + r, q[on], z[on], yw[on]
    return kind, depth, U, Vv, side
col, cov, floor_, light_ = np.zeros((H_, W_, 3), F), np.zeros((H_, W_), F), np.zeros((H_, W_), F), np.zeros((H_, W_), F)
for sy in range(sharp):
    for sx in range(sharp):
        x = (xx + (sx + 0.5) / sharp - W_ / 2) / shot.scale
        y = (shot.up - yy - (sy + 0.5) / sharp) / shot.scale
        kind, q, U, Vv, side = world(x, y)
        z = q * EYE_
        mist = np.clip(z / 105, 0, 1)[..., None] ** 0.8
        c = np.zeros((H_, W_, 3), F)
        # racks
        rack = kind >= 2
        cab = np.floor(U / 1.3)
        fu, slot = U / 1.3 - cab, np.floor(Vv / 0.22)
        fv = Vv / 0.22 - slot
        body = mix(rgb("#1E2260" if NIGHT else "#D8E2F4"), rgb("#2E3488" if NIGHT else "#F4F8FF"), chance(cab.ravel(), side.ravel(), 3.0)).reshape(H_, W_, 3) * (0.8 + 0.3 * chance(slot, cab, 4.0))[..., None]
        body = np.where(((fu < 0.06) | (fu > 0.94) | (fv < 0.14))[..., None], body * 0.55, body)
        led = np.floor((fu - 0.1) / 0.8 * 9)
        on = (np.abs((fu - 0.1) / 0.8 * 9 - led - 0.5) < 0.30) & (np.abs(fv - 0.55) < 0.26) & (led >= 0) & (led < 9) & (chance(led + cab * 11, slot, side + 5) < 0.44) & (slot > 0)
        tint = np.stack([rgb(k) for k in (("#5AE0FF", "#FF7AC0", "#FFC860", "#8AF0B0") if NIGHT else ("#3AA0E0", "#F078A8", "#F0A840", "#50C890"))])[(chance(cab, slot, 8.0) * 4).astype(int) % 4]
        body = np.where(on[..., None], tint * (0.55 + 0.6 * chance(led, slot, cab))[..., None], body)
        glow_ = np.clip(1 - (Vv + 0.45) / 2.6, 0, 1)[..., None] ** 2
        body = body + rgb("#4AC8FF") * glow_ * (0.42 if NIGHT else 0.15)
        c = np.where(rack[..., None], body * np.where(side > 0, 0.86, 1.0)[..., None], c)
        # the river: streaks that run to the horizon
        fl = kind == 1
        wx = x * q
        lane = np.floor(wx * 4.6 + 0.4 * np.sin(z * 0.22) + 200)
        s = rough(lane * 7.3, z * 0.30 + chance(lane, 1.0) * 40, 0.0, 3)
        river = mix(rgb("#1A52C8" if NIGHT else "#5AB4F0"), rgb("#58E4FF" if NIGHT else "#C8F0FF"), np.clip((s - 0.38) * 3.6, 0, 1).ravel()).reshape(H_, W_, 3)
        river = river * (0.80 + 0.25 * chance(lane, 3.0))[..., None]
        c = np.where(fl[..., None], river, c)
        c = c * (1 - mist) + rgb("#7A6AE0" if NIGHT else "#CFE6FA") * mist
        a = kind > 0
        col += c * a[..., None]
        cov += a
        floor_ += fl
col = np.clip(col / np.maximum(cov, 1)[..., None], 0, 4)
col = np.clip(col, 0, 1) ** (1 / 2.2)
on_ = cov / sharp ** 2 > 0.5
sheet = Sheet([(pic, mask), (col, on_)], 88, keep=("#8CF4FF",))
C = shot.cell
layers = [*stars(60, 12, 0.30)] if NIGHT else []
layers += shot.cut(sheet, sheet.rows(col, on_), 0.25)
# cubes of light that come down the river to us
INK = ("#FFFFFF", "#FFE08A", "#FF9CD0", "#9CF8FF")
kit.OWN.update([*INK, *sheet.ink.values()])
def down(lane, near=3.2, far_=70):
    def f(t):
        z = far_ * (near / far_) ** t
        q = z / 13.0
        return lane / q * shot.scale * C, -((-0.40 - HOR) / q + HOR) * shot.scale * C, 1 / q
    return f
r = np.random.RandomState(3)
TILE = [["xxxxx", "xxxxx"], ["xxx", "xxx"], ["xxxxxxx", "xxxxxxx"]]
for i in range(34):
    lane = (-3.6 + 7.2 * ((i * 0.618) % 1))
    if abs(lane) < 0.9:
        lane += 1.6 * (1 if lane >= 0 else -1)
    f, t = down(lane), (12, 12, 8)[i % 3]
    ks = [k / 16 for k in range(17)]
    ph = i * 0.382 % 1
    P = [f(k) for k in ks]
    layers.append(pixels(TILE[i % 3], {"x": INK[(i * 7) % 11 % 4]}, C * 0.9, 0.5, shot.at, (0, 0), moves=[move("x", t, *[(k, round(p[0], 1)) for k, p in zip(ks, P)], phase=ph, ease="line"), move("y", t, *[(k, round(p[1], 1)) for k, p in zip(ks, P)], phase=ph, ease="line"), move("scale", t, *[(k, round(0.25 + 0.95 * min(3.4, p[2]), 3)) for k, p in zip(ks, P)], phase=ph, ease="line"), move("alpha", t, (0, 0), (0.12, 0.9), (0.90, 0.95), (1, 0), phase=ph)]))
bob = [move("y", 6, -2.5, 2.5, -2.5), move("turn", 8, -2.2, 2.2, -2.2)]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.55, moves=bob)
layers += [dict(l, moves=l["moves"] + bob[:1]) for l in blink(bot, shot, C, 0.56, 6, 0.3)]
# the shine of the river on the boat's foot, and small waves around it
WAVE = ["..xxxx....xxxxx..", "xxx..xxxxxx...xxx"]
for i, (x, y) in enumerate(((-34, 34), (30, 40), (2, 48))):
    layers.append(pixels(WAVE, {"x": "#E8FCFF"}, C, 0.57, shot.at, (x, y), alpha=0.85, moves=[move("x", 4, -5, 5, -5, phase=i / 3), move("alpha", 4, 0.9, 0.35, 0.9, phase=i / 3)]))
kit.OWN.add("#E8FCFF")
if NIGHT:
    lx, ly = shot.spot(0.98, 1.76, 0.3)
    layers += [dict(l, moves=l.get("moves", []) + bob[:1]) for l in halo(shot.at, [(round(lx, 1), round(ly, 1), 58)], "#FFC060", 0.34, every=6, levels=4)]
write(__file__, [*layers, shot.under("#2A84E0" if NIGHT else "#8CD4F8")], ["#121448", "#2C2C8C", "#5A50C8", "#8A7AE8"], [0, 0.35, 0.55, 0.72], L, still=3)
