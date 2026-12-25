"""Writes live.json: A black cat on the ridge of a tiled roof before a large moon; its eyes follow a moth. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs
from cats import *
from cats import dress

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.80), (0, 3.2, 13), 0, 42, 216, 92)
TILE, RIDGE, BRICK, POTM, METAL = range(5)
AT = (0.0, 0.86, 0.0, 0.92)


class Night(Cat):
    """All black, with the light of the moon in its fur."""
    def coat(self, p, n):
        c, e = super().coat(p, n)
        x, Y, z = self.body(*p.T)
        u, v, w = self.skull(x, Y, z)
        eye = (np.abs(v - 0.02) < 0.19) & (np.abs(np.abs(u) - 0.20) < 0.17) & (w > 0.2)
        top, low = c.max(1), c.min(1)
        plain = (top - low < 0.34 * top) & ~(eye & (top > 0.25))
        hair = rough(x * 15, Y * 6, z * 15, 3)
        c = np.where(plain[:, None], mix(rgb("#14121C"), rgb("#3A3448"), np.clip(hair * 1.7 - 0.6, 0, 1)), c)
        return c, e


def cast(s):
    return [Night(BLACK, AT, turn=s.get("turn", (0, -2, 0)), gaze=s.get("see", (0, 0)), closed=bool(s.get("shut")), swing=s.get("wag", 0), wide=0.045, way=[(0.35, 0.10, -0.10), (0.72, -0.14, 0.18), (0.86 + 0.08 * s.get("wag", 0), -0.52, 0.36), (0.72 + 0.26 * s.get("wag", 0), -0.86, 0.50)], paw=s.get("paw"))]


def build(s):
    who = cast(s)

    def tiles(x, y, z):
        """Rows of round tiles that go down to the viewer."""
        d = (y - 0.80 + 0.62 * np.clip(z, 0, 99)) * 0.85
        back_ = (y - 0.80 - 0.62 * np.minimum(z, 0)) * 0.85
        k = np.abs(np.modf(np.abs(x * 2.1 + 40))[0] - 0.5) * 2
        t = z * 1.55
        lip = np.modf(np.abs(t + 20))[0]
        return np.where(z > 0, d - 0.075 * np.sqrt(np.clip(1 - k * k, 0, 1)) - 0.045 * lip, back_ - 0.075 * np.sqrt(np.clip(1 - k * k, 0, 1)))

    def parts(x, y, z):
        yield who[0].dist(x, y, z), 80
        if s.get("alone"):
            return
        yield tiles(x, y, z) * 0.7, TILE
        seg = np.modf(np.abs(x * 1.25 + 40))[0]
        yield np.maximum(np.hypot((y - 0.76), z) - 0.135 - 0.03 * (seg < 0.18), -9) * 0.9, RIDGE
        c = np.minimum(box(x + 3.0, y - 1.3, z + 0.7, 0.42, 1.1, 0.36, 0.01), box(x + 3.0, y - 2.38, z + 0.7, 0.50, 0.09, 0.44, 0.02))
        yield c, BRICK
        yield np.minimum(np.maximum(np.hypot(x + 3.18, z + 0.7) - 0.15, np.abs(y - 2.66) - 0.22), np.maximum(np.hypot(x + 2.80, z + 0.7) - 0.13, np.abs(y - 2.60) - 0.16)), POTM
        m = np.min([stick(x, y, z, (3.3, 0.6, -0.4), (3.3, 3.0, -0.4), 0.035), stick(x, y, z, (2.62, 2.85, -0.4), (3.98, 2.85, -0.4), 0.025)] + [stick(x, y, z, (u, 2.85, -0.75), (u, 2.85, -0.05), 0.020) for u in (2.7, 3.0, 3.6, 3.9)] + [stick(x, y, z, (2.9, 2.45, -0.4), (3.7, 2.45, -0.4), 0.022)], 0)
        yield m, METAL

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#A8503C", "#B85C44", "#9A5A4A", "#B86A48", "#7A7A90") + ("#808080",) * 80])[m].copy()
        emit = np.zeros_like(base)
        t = m == TILE
        i, j = np.floor(x * 2.1 + 40.5), np.floor(z * 1.55 + 20)
        base = np.where(t[:, None], base * (0.66 + 0.55 * chance(i, j))[:, None] * (0.85 + 0.25 * rough(x * 6, z * 6))[:, None], base)
        base = np.where((t & (np.modf(np.abs(z * 1.55 + 20))[0] < 0.09))[:, None], base * 0.45, base)
        moss = t & (rough(x * 1.4 + 3, z * 1.4, 2.0, 4) > 0.60)
        base = np.where(moss[:, None], mix(base, np.broadcast_to(rgb("#6A8A4A"), base.shape), np.full(len(x), 0.6)), base)
        r = m == RIDGE
        base = np.where(r[:, None], base * (0.75 + 0.4 * chance(np.floor(x * 1.25 + 40)))[:, None], base)
        b = m == BRICK
        base = np.where(b[:, None], base * blocks(p, n, 0.30, 0.13)[:, None], base)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, gloss=np.where(t | r, 0.22, 0.05), thin=(m >= 80) * 0.15)
    return Scene(parts, surface, [((-6.5, -4.2, -1.6), (6.5, 3.5, 7.6))], fade([(0, "#7A6AB8"), (1, "#141440")]), sun=(0.35, 0.66, -0.35) if not DAY else (-0.45, 0.62, 0.62), warm="#C8D0FF" if not DAY else "#FFF0D8", bright=1.0 if not DAY else 1.15, cool="#5A5AB0" if not DAY else "#90A8D8", dim=0.72, lamps=[((-2.6, 3.6, 5.2), "#8A9AF0", 3.4)] if not DAY else [])


view = lambda o, d: town(far=60, tall=(2, 8), wide=5.4, wall="#23265A" if not DAY else "#8A90B8", lit="#FFC870" if not DAY else "#C8D8E8", share=0.26, dome=0.12, mist="#3E3E82" if not DAY else "#B8C4DC")(o + V(0, 12, 0), d)
C = shot.cell
MOON = (8, -262)
w = 118
yy, xx = (np.mgrid[0:w * 3, 0:w * 3].astype(F) + 0.5) / 3 - w / 2
q = np.hypot(xx, yy)
sea = np.clip((rough(xx / 15 + 2, yy / 15 + 5, 0.0, 4) - 0.50) * 5, 0, 1)
c = mix(rgb("#FFF6DC"), rgb("#D8C09A"), (sea * 0.65 + 0.22 * np.clip(q / 56, 0, 1) ** 4).ravel()).reshape(*xx.shape, 3) * (0.93 + 0.14 * rough(xx / 3, yy / 3, 0.0, 2))[..., None]
on = q < 55
mm = on.reshape(w, 3, w, 3).mean((1, 3))
moon = (np.clip((c * on[..., None]).reshape(w, 3, w, 3, 3).mean((1, 3)) / np.maximum(mm, 1e-3)[..., None], 0, 1) ** (1 / 2.2), mm > 0.5)
ms = Sheet([moon], 24)
if DAY:
    ms.ink = {k: "#%02X%02X%02X" % tuple(int(0.40 * int(v[i:i + 2], 16) + 0.60 * t) for i, t in ((1, 200), (3, 224), (5, 250))) for k, v in ms.ink.items()}
kit.OWN.update(ms.ink.values())
sky = ([*stars(80, 12, 0.5), *halo(shot.at, [(*MOON, 170)], "#C8D0FF", 0.34, every=12, depth=0.06, levels=5, alpha=(0.8, 1, 0.8))] if not DAY else []) + ms.cut(ms.rows(*moon), C, 0.08, shot.at, MOON)

pic, cover, _ = shot.take(build({}), view)
mask = cover > 0.5
stage = Stage(shot, build, cast, 190, 40, 200, 0.95, room=None, back=view)
sheet = Sheet([(pic, mask)] + stage.pics(), 90)
kit.OWN.update(sheet.ink.values())
layers = sky + shot.cut(sheet, sheet.rows(pic, mask), 0.35) + stage.layers(sheet)
layers += stage.act(sheet, 8, dict(shut=1), (0, 0), (0.42, 1), (0.442, 0), (0.80, 1), (0.822, 0), (1, 0))
layers += stage.act(sheet, 6, dict(wag=1.0), (0, 0), (0.25, 1), (0.5, 0), (1, 0))
layers += stage.act(sheet, 6, dict(wag=-1.0), (0, 0), (0.75, 1), (1, 1))
# the moth: it goes around the head; the eyes go with it
path_ = lambda t: ((66 + 10 * math.sin(12.56637 * t)) * math.sin(6.28319 * t), -186 - 26 * math.cos(6.28319 * t) + 9 * math.sin(6.28319 * 3 * t))
layers += stage.act(sheet, 12, dict(see=(0.040, 0.010)), (0, 0), (0.09, 1), (0.42, 0), (1, 0))
layers += stage.act(sheet, 12, dict(see=(-0.040, 0.010)), (0, 0), (0.59, 1), (0.92, 0), (1, 0))
MO = [["w.....w", "ww.b.ww", "wwwbwww", ".wwbww.", "..wbw.."], [".......", "..wbw..", ".wwbww.", ".wwbww.", "..wbw.."]]
kit.OWN.update(["#F4EED8", "#8A7A6A"])
layers += frames(MO, {"w": "#F4EED8", "b": "#8A7A6A"}, C, 0.25, 0.6, shot.at, moves=along(12, path_, 48, turn=False))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
GROUND = ["#0E1038", "#22265E", "#3E3E82", "#5A4E96"] if not DAY else ["#4A8AD0", "#7AB0E4", "#B8D4EC", "#D8E0E8"]
write(__file__, [*layers, shot.under(low)], GROUND, [0, 0.35, 0.56, 0.74], L, still=1)
