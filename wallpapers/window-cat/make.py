"""Writes live.json: An orange tabby on the window sill in the afternoon sun, between a curtain and a pot of herbs. Run it after changing anything here, then tools/build.py."""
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

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.80), (0, 3.0, 13), 0, 42, 224, 92)
SILL, WALL, FRAME, PANE, CURT, POT, LEAF, CUSH, WALL2 = range(9)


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


def cast(s):
    return [Orange(GRAY, (0.15, 0.22, 0.25, 0.98), turn=s.get("turn", (-8, -2, 5)), gaze=s.get("see", (0, 0)), closed=bool(s.get("shut")), lid=s.get("lid", 0.06), swing=0, way=[(-0.35, 0.12, -0.20), (-0.82, 0.10, 0.30), (-0.92, 0.10, 0.84), (-0.94, -0.16, 1.00), (-0.92 + 0.10 * s.get("wag", 0), -0.44, 1.02), (-0.84 + 0.26 * s.get("wag", 0), -0.72 + 0.05 * abs(s.get("wag", 0)), 1.04)])]


def scenery(x, y):
    """What is seen through the window: a garden, painted by hand and always in its own light."""
    t = np.clip((y - 0.5) / 4.6, 0, 1)
    c = mix(rgb("#FFE2B0"), rgb("#6AB0E8"), t ** 0.8) if DAY else mix(rgb("#5A4A98"), rgb("#141646"), t ** 0.8)
    puff_ = np.clip((rough(x * 0.7 + 4, y * 1.5, 0.0, 4) - 0.52) * 7, 0, 1) * (y > 2.4)
    c = mix(c, np.broadcast_to(rgb("#FFF6E8" if DAY else "#4A4A90"), c.shape), puff_ * (0.9 if DAY else 0.6))
    if not DAY:
        c = np.where((chance(np.floor(x * 14), np.floor(y * 14)) < 0.012)[:, None], rgb("#F0F0FF"), c)
        q = np.hypot(x - 1.25, y - 3.9)
        c = np.where((q < 0.40)[:, None], rgb("#FFF2D0") * (0.86 + 0.2 * rough(x * 5, y * 5))[:, None], c)
    for far_, h, a, b in ((0.35, 1.9, "#9AB88A", "#C8D49A"), (0.7, 1.45, "#5E9A4E", "#A8C85A"), (1.0, 1.0, "#3E7A3A", "#86B048")):
        e = h + 0.55 * far_ * np.sin(x * 1.3 * far_ + far_ * 9) + 0.75 * far_ * (rough(x * 2.2 + far_ * 7, far_, 0.0, 4) - 0.5)
        k = np.clip((rough(x * 3.4, y * 3.4, far_ * 5, 3) - 0.32) * 2.4, 0, 1)
        g = mix(rgb(a), rgb(b), k) if DAY else mix(rgb(a), rgb(b), k) * V(0.16, 0.20, 0.42)
        c = np.where((y < e)[:, None], g, c)
    return c * (1.0 if DAY else 0.85)


def build(s):
    who = cast(s)

    def parts(x, y, z):
        yield who[0].dist(x, y, z), 80
        if s.get("alone"):
            return
        yield np.minimum(box(x, y - 0.05, z + 0.35, 9, 0.10, 1.30, 0.03), box(x, y + 0.02, z - 0.90, 3.4, 0.17, 0.10, 0.04)), SILL
        yield np.minimum(np.maximum(np.maximum(z + 0.30, -z - 1.55), -box(x, y - 2.4, z + 0.6, 2.55, 2.40, 2.0)), z + 9), WALL
        yield np.maximum(y + 0.15, np.abs(z - 0.32) - 0.03) * 0.9, WALL2
        f = np.maximum(np.maximum(np.abs(np.max([np.abs(x) / 2.55, np.abs(y - 2.40) / 2.40], 0) - 0.955) - 0.05, -9), np.abs(z + 1.45) - 0.10)
        f = np.minimum(f, np.minimum(box(x, y - 2.4, z + 1.45, 0.055, 2.40, 0.07), box(x, y - 3.15, z + 1.45, 2.5, 0.050, 0.07)))
        yield f * 0.8, FRAME
        yield z + 1.52, PANE
        q = np.abs(x)
        yield np.maximum(np.abs(z + 0.20 + 0.10 * np.sin(q * 15 + 0.5 * np.sin(y))) - 0.03, np.maximum(np.maximum(q - 3.3, (2.05 + 0.40 * np.clip(np.abs(y - 1.6) * 0.55, 0, 1) ** 1.5) - q), np.maximum(y - 4.95, 0.20 - y))) * 0.5, CURT
        yield np.maximum(np.hypot(x - 1.75, z - 0.25) - np.interp(y, [0.15, 0.80], [0.30, 0.44]), np.abs(y - 0.48) - 0.33) * 0.8, POT
        d = None
        for i in range(16):
            a, e = i * 2.4, 0.18 + 0.42 * ((i * 0.618) % 1)
            q1 = (1.75 + e * math.cos(a), 1.15 + 0.65 * ((i * 0.382) % 1), 0.25 + e * math.sin(a))
            v = np.minimum(stick(x, y, z, (1.75, 0.75, 0.25), q1, 0.022, 0.015), ball(x - q1[0], y - q1[1], z - q1[2], 0.17, 0.12, 0.15))
            d = v if d is None else np.minimum(d, v)
        yield d, LEAF
        yield box(x - 0.1, y - 0.19, z - 0.25, 1.15, 0.09, 0.72, 0.08), CUSH

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#F0E4D0", "#C88A6A", "#F4EADA", "#000000", "#F8E8D0", "#C86A48", "#4E9A48", "#4A7AA0", "#C88A6A") + ("#808080",) * 80])[m].copy()
        emit = np.zeros_like(base)
        g = m == PANE
        if g.any():
            emit[g] = scenery(x[g], y[g]) * 0.92
        q = m == SILL
        base = np.where(q[:, None], base * (0.86 + 0.16 * rough(x * 1.2, z * 9))[:, None], base)
        w = (m == WALL) & (z > -0.35) | (m == WALL2)
        pat = np.hypot(np.modf(np.abs(x * 1.3 + 40 + 0.5 * (np.floor(y * 1.3 + 20) % 2)))[0] - 0.5, np.modf(np.abs(y * 1.3 + 20))[0] - 0.5)
        base = np.where((w & (pat < 0.10))[:, None], rgb("#E0AC86"), base)
        if not DAY:
            base = np.where(((m == WALL) | (m == WALL2))[:, None], base * V(0.36, 0.32, 0.48), base)
        c = m == CURT
        base = np.where((c & (np.modf(np.abs(y * 2.2 + 20))[0] < 0.10))[:, None], rgb("#E89A6A"), base)
        l = m == LEAF
        base = np.where(l[:, None], base * (0.70 + 0.55 * rough(x * 8, y * 8, z * 8))[:, None], base)
        k = m == CUSH
        a = (np.modf(np.abs(x * 3.2 + 40))[0] < 0.5).astype(int) + (np.modf(np.abs(z * 3.2 + 40))[0] < 0.5)
        base = np.where(k[:, None], np.stack([rgb("#F0E8D8"), rgb("#8AB0C8"), rgb("#4A7AA0")])[a], base)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, gloss=np.where(m == POT, 0.2, 0.05), thin=(c * 0.35 + (m >= 80) * 0.15))
    return Scene(parts, surface, [((-4.6, -1.8, -1.6), (4.6, 5.6, 1.6))], fade([(0, "#F8D8A8"), (1, "#D8A890")]) if DAY else fade([(0, "#3A3068"), (1, "#1A1840")]), sun=(-0.55, 0.52, 0.55), warm="#FFDFA8" if DAY else "#8A90E0", bright=1.05 if DAY else 0.42, cool="#A8A8D8" if DAY else "#4A4A98", dim=0.60, lamps=[] if DAY else [((2.6, 3.4, 2.8), "#FFB868", 3.4)])


stage, sheet, layers, wall_ = home(shot, build, cast, up=196, down=78, wide=230, wall=(2, 46))
kit.OWN.update(sheet.ink.values())
layers += stage.act(sheet, 8, dict(shut=1), (0, 0), (0.30, 1), (0.325, 0), (0.62, 1), (0.70, 0), (1, 0))
layers += stage.act(sheet, 4, dict(wag=1.0), (0, 0), (0.25, 1), (0.5, 0), (1, 0))
layers += stage.act(sheet, 4, dict(wag=-1.0), (0, 0), (0.75, 1), (1, 1))
layers += rise(shot.at, (-30, -60), shot.cell, 14, 200, 170, ("#FFF0C8", "#FFE0A0") if DAY else ("#8A90E0", "#FFD8A0"), every=12, seed=5)
low = lowest(layers)
write(__file__, [*layers, shot.under(low)], [wall_, wall_], [0, 1], L, still=1)
