"""Writes live.json: A cat floats in front of the round window of a space station; the Earth turns below. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
from cats import *
from cats import dress
L = 24
SKY_ = fade([(0, "#4A5A98"), (1, "#C8D4F0")])
LIGHT = dict(sun=(-0.35, 0.62, 0.70), warm="#FFF4E8" if DAY else "#B8C8FF", bright=0.95 if DAY else 0.55, cool="#8AA8E0" if DAY else "#5A6AB8", dim=0.70)
class Orange(Cat):
    def coat(self, p, n):
        c, e = super().coat(p, n)
        x, Y, z = self.body(*p.T)
        u, v, w = self.skull(x, Y, z)
        eye = (np.abs(v - 0.02) < 0.17) & (np.abs(np.abs(u) - 0.20) < 0.15) & (w > 0.25)
        lum = c @ V(0.2126, 0.7152, 0.0722)
        fur = (lum < 0.52) & ~eye
        k = np.clip(lum / 0.30, 0, 1) ** 0.7
        o = np.stack([np.interp(k, [0, 0.4, 1], [t[i] for t in (rgb("#A8481A"), rgb("#D87A2C"), rgb("#F8B868"))]) for i in range(3)], 1)
        return np.where(fur[:, None], o, c), e



AT = (0.5, 0.60)
shot = Shot(AT, (0, 0, 13), 0, 44, 206, 196, wide=400)
WALL, RING, BOLT, PAD, HAND, BOXM, LIGHTM, SHELFM, POT, LEAF = range(10)
R = 2.05


def cast(s):
    a = s.get("wag", 0)
    return [Orange(GRAY, (0.62, -1.72, 1.4, 0.74), turn=s.get("turn", (-20, 6, 8)), gaze=s.get("see", (-0.03, -0.01)), closed=bool(s.get("shut")), swing=0, paw=(0.35, 0.75, 0.85), way=[(0.35, 0.16, -0.20), (0.95, 0.30, 0.05), (1.25, 0.65 + 0.10 * a, 0.15), (1.18, 1.05 + 0.10 * a, 0.20), (0.95 - 0.20 * a, 1.25, 0.25)])]


def build(s):
    who = cast(s)

    def parts(x, y, z):
        yield who[0].dist(x, y, z), 80
        if s.get("alone"):
            return
        q = np.hypot(x, y - 0.35)
        a = np.arctan2(y - 0.35, x)
        k = np.minimum(np.abs(np.modf(np.abs(x / 1.6 + 20.5))[0] - 0.5) * 1.6, np.abs(np.modf(np.abs(y / 1.6 + 20.1))[0] - 0.5) * 1.6)
        yield np.maximum(z + 0.02 * (k < 0.03), R - q), WALL
        yield np.hypot(np.maximum(np.abs(q - R - 0.16) - 0.12, 0), np.maximum(np.abs(z - 0.05) - 0.10, 0)) - 0.05, RING
        b = np.abs((a / 6.28319 * 16) - np.round(a / 6.28319 * 16)) / 16 * 6.28319 * q
        yield np.sqrt(b ** 2 + (q - R - 0.16) ** 2 + (z - 0.20) ** 2) - 0.055, BOLT
        # two cross bars, thin, so that the view stays open
        yield np.maximum(np.minimum(np.abs(np.abs(x) - 0.95) - 0.030, 9), np.maximum(np.abs(z + 0.10) - 0.05, q - R)), RING
        for u, v, w, h in ((-3.3, -0.6, 0.55, 0.85), (3.3, 0.6, 0.55, 0.85), (-3.3, 1.6, 0.55, 0.70), (3.3, -1.5, 0.55, 0.70)):
            yield box(x - u, y - v, z - 0.06, w, h, 0.10, 0.06), PAD
        yield np.min([stick(x, y, z, (s_ * 2.62, -0.7, 0.30), (s_ * 2.62, 1.3, 0.30), 0.055) for s_ in (-1, 1)] + [stick(x, y, z, (s_ * 2.62, v, 0.30), (s_ * 2.62, v, 0.0), 0.045) for s_ in (-1, 1) for v in (-0.7, 1.3)], 0), HAND
        yield box(x + 1.55, y + 2.55, z - 0.25, 0.95, 0.42, 0.28, 0.05), BOXM
        yield np.min([np.maximum(np.hypot(x + 2.15 - 0.30 * i, y + 2.42) - 0.065, np.abs(z - 0.55) - 0.03) for i in range(5)], 0), LIGHTM
        yield box(x - 1.75, y + 2.75, z - 0.25, 0.62, 0.22, 0.26, 0.05), SHELFM
        d = None
        for i in range(12):
            t, e = i * 2.4, 0.14 + 0.34 * ((i * 0.618) % 1)
            tip = (1.75 + e * math.cos(t), -2.05 + 0.45 * ((i * 0.382) % 1), 0.32 + e * math.sin(t) * 0.7)
            v = np.minimum(stick(x, y, z, (1.75, -2.5, 0.3), tip, 0.02, 0.014), ball(x - tip[0], y - tip[1], z - tip[2], 0.13, 0.10, 0.10))
            d = v if d is None else np.minimum(d, v)
        yield d, LEAF

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#8A96B8", "#D8DEEC", "#8A92A8", "#C87A4A", "#F0C040", "#5A6484", "#6AF0C8", "#E8ECF4", "#C86A48", "#5AAE5A") + ("#808080",) * 72])[m].copy()
        emit = np.zeros_like(base)
        w = m == WALL
        k = np.minimum(np.abs(np.modf(np.abs(x / 1.6 + 20.5))[0] - 0.5) * 1.6, np.abs(np.modf(np.abs(y / 1.6 + 20.1))[0] - 0.5) * 1.6)
        c = np.where((k < 0.035)[:, None], base * 0.55, base * (0.93 + 0.10 * rough(x * 2, y * 2, 0.0, 3))[:, None])
        riv = np.hypot(np.abs(np.modf(np.abs(x / 1.6 + 20.5))[0] - 0.5) * 1.6 - 0.12, np.abs(np.modf(np.abs(y / 1.6 + 20.1))[0] - 0.5) * 1.6 - 0.12) < 0.035
        c = np.where(riv[:, None], base * 1.25, c)
        base = np.where(w[:, None], c * (V(0.85, 0.86, 0.9) if DAY else V(0.40, 0.42, 0.62)), base)
        q = m == PAD
        l = np.abs(np.modf(np.abs((x + y) * 3 + 40))[0] - 0.5) < 0.05
        l |= np.abs(np.modf(np.abs((x - y) * 3 + 40))[0] - 0.5) < 0.05
        base = np.where((q & l)[:, None], base * 0.68, base)
        b = m == BOXM
        scr = b & (np.abs(x + 1.35) < 0.60) & (np.abs(y + 2.72) < 0.13)
        g = np.abs(y + 2.72 - 0.08 * np.sin(x * 9)) < 0.022
        emit = np.where(scr[:, None], np.where(g[:, None], rgb("#8AFFD0"), rgb("#123A4A")), emit)
        i = np.round((x + 2.15) / 0.30).astype(int) % 5
        emit = np.where((m == LIGHTM)[:, None], np.stack([rgb(c) for c in ("#FF6A5A", "#FFD04A", "#6AF08A", "#5AC8FF", "#FF8AC8")])[i], emit)
        l = m == LEAF
        base = np.where(l[:, None], base * (0.7 + 0.55 * rough(x * 8, y * 8, z * 8))[:, None], base)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, gloss=np.where((m == RING) | (m == HAND), 0.4, 0.08), thin=(m >= 80) * 0.15)
    return Scene(parts, surface, [((-5.2, -4.9, -0.3), (5.2, 5.2, 2.9))], SKY_, **LIGHT, lamps=[((-0.2, 0.2, 1.0), "#6AB0FF", 1.6)])


pic, cover, _ = shot.take(build({"alone": 0}))
C = shot.cell
stage, sheet, layers, wall_ = home(shot, build, cast, up=62, down=94, wide=190, wall=(2, 96))
kit.OWN.update(sheet.ink.values())
# ---- the Earth: a strip that closes to a ring, bent at its upper edge by the dark of space
W, H = 252, 150
yy, xx = (np.mgrid[0:H * 2, 0:W * 2].astype(F) + 0.5) / 2
t = xx / W * 6.28319
def ring_n(f, v, s, k=5, seed=0.0):
    return rough(np.cos(t) * f + 11 + seed, np.sin(t) * f + 11, v / s + seed, k)
land = ring_n(2.3, yy, 38.0, 5)
sea = mix(rgb("#1A5AB0"), rgb("#2E8AD0"), ring_n(4, yy, 20.0, 3, 3.0))
dry = ring_n(4.5, yy, 16.0, 4, 6.0)
ground_ = np.where((dry > 0.52)[..., None], mix(rgb("#C8A860"), rgb("#A87A48"), ring_n(9, yy, 9.0, 3)), mix(rgb("#3E8A48"), rgb("#7AB050"), ring_n(9, yy, 9.0, 3, 2.0)))
c = np.where((land > 0.535)[..., None], ground_, np.where((land > 0.515)[..., None], rgb("#5AC0D0"), sea))
cl = ring_n(4.2, yy * 1.6 + 6 * np.sin(t * 3), 17.0, 5, 9.0)
c = mix(c, np.broadcast_to(rgb("#FFFFFF"), c.shape), np.clip((cl - 0.52) * 7, 0, 0.95))
if not DAY:                                                      # below it is night: towns shine
    n_ = c * V(0.16, 0.20, 0.42)
    lt = (land > 0.54) & (chance(np.floor(xx * 1.0), np.floor(yy * 1.0)) < 0.035 + 0.16 * (ring_n(9, yy, 9.0, 3, 4.0) > 0.60)) & (cl < 0.54)
    c = np.where(lt[..., None], rgb("#FFD070"), n_)
m_ = np.ones((H, W), bool)
ea = np.clip(c.reshape(H, 2, W, 2, 3).mean((1, 3)), 0, 1) ** (1 / 2.2)
earth = Sheet([(ea, m_)], 40)
kit.OWN.update(earth.ink.values())
TW = round(W * C, 3)
behind = [dict(earth.tile(earth.rows(ea, m_), C, 0.02, AT, (0, -70), (0.5, 0))[0], moves=[move("x", 24, 0, -TW, ease="line")])]
# space above it, with a curved edge and a thin shine of air
sw, sh_ = 230, 120
yy, xx = np.mgrid[0:sh_, 0:sw].astype(F)
edge_ = 78 + 0.0021 * (xx - sw / 2) ** 2
d = edge_ - yy
sp_ = np.where((d > 0)[..., None], mix(rgb("#5AC8FF"), rgb("#0A1030"), np.clip(d / 13, 0, 1) ** 0.6), 0)
stars_ = (chance(xx, yy) < 0.008) & (d > 16)
sp_ = np.where(stars_[..., None], rgb("#FFFFFF"), sp_)
so = np.clip(sp_, 0, 1) ** (1 / 2.2)
space = Sheet([(so, d > 0)], 20)
kit.OWN.update(space.ink.values())
behind += space.cut(space.rows(so, d > 0), C, 0.04, AT, (0, -190), (0.5, 0))
kit.OWN.add("#0A1030")
layers = [*behind, *layers]
layers += stage.act(sheet, 6, dict(shut=1), (0, 0), (0.55, 1), (0.585, 0), (1, 0))
layers += stage.act(sheet, 6, dict(wag=1.0), (0, 0), (0.25, 1), (0.5, 0), (1, 0))
layers += stage.act(sheet, 6, dict(wag=-1.0), (0, 0), (0.75, 1), (1, 1))
# things that float by: a fish cracker, a ball of water, a pencil
kit.OWN.update(["#F0A848", "#C87A30", "#A8E0FF", "#FFFFFF", "#F0C040", "#E8705A", "#4A3A30"])
FL = [(["..aaaa...a", ".aaaaaa.aa", "aakaaaaaab", "aaaaaaabbb", ".aaabbb.bb", "..bbbb...b"], {"a": "#F0A848", "b": "#C87A30", "k": "#4A3A30"}, -70, 40, 24, 1.0), (["..aaa..", ".awwaa.", "awwaaaa", "awaaaaa", "aaaaaaa", ".aaaaa.", "..aaa.."], {"a": "#A8E0FF", "w": "#FFFFFF"}, -96, -52, 12, 1.0), (["kaaaaaaaaaaaaab", "kaaaaaaaaaaaaab"], {"a": "#F0C040", "b": "#E8705A", "k": "#4A3A30"}, 70, -96, 24, 1.0)]
for i, (r, ink, x, y, e, s) in enumerate(FL):
    layers.append(pixels(r, ink, C * s, 0.7, AT, (x, y), moves=[move("x", e, -14, 16, -14, phase=i * 0.3), move("y", 12, 9, -12, 9, phase=i * 0.4), move("turn", 24, 0, 360, phase=i * 0.2, ease="line")]))
low = lowest(layers)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=1)
