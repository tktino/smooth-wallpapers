"""Small figures for pictures: robes, heads, hands. Everyday clothes and festival clothes, nobody in particular. Used beside paint.py."""
import math
import numpy as np
import kit
from kit import *
from paint import *

ROBE, SASH, HAIR, SKIN, HAT = 80, 81, 82, 83, 84


class Person:
    """Stands at (x, y, z), looks to the front, turned by `turn` degrees. hands: seen from the figure, in heads (1.7 high all in all).
    kind: "robe" to the ground or "trousers"; sit: on a bench at the height of the knees. hat: None, "cone", "band"."""

    def __init__(self, at, turn=0, size=1.0, robe="#C8405A", sash="#F0C050", hair="#2A1E24", skin="#C88A62", hands=((-0.30, 0.72, 0.10), (0.30, 0.72, 0.10)), hat=None, sit=False, lean=0.0, long_hair=False, wide=1.0):
        self.at, self.turn, self.size, self.hands, self.hat, self.sit, self.lean, self.long, self.wide = at, turn, size, hands, hat, sit, lean, long_hair, wide
        self.c = {ROBE: robe, SASH: sash, HAIR: hair, SKIN: skin, HAT: "#E8D09A"}

    def local(self, x, y, z):
        s = self.size
        a, c = spin(x - self.at[0], z - self.at[2], self.turn)
        b, c = (y - self.at[1]) / s, c / s
        k = math.radians(self.lean)
        return a / s, b * math.cos(k) + c * math.sin(k) * (b > 0.4) * 0 + 0 * b, c - np.clip(b - 0.4, 0, 9) * math.tan(k)

    def parts(self, x, y, z):
        u, v, w = self.local(x, y, z)
        s = self.size * 0.82
        far = np.sqrt(u * u + (v - 0.8) ** 2 + w * w) - 1.15
        near = far < 0.35
        out = {k: np.where(near, 9.0, far + 0.1).astype(F) for k in self.c}
        if near.any():
            u, v, w = u[near], v[near], w[near]
            r = np.hypot(u, w * 1.25)
            if self.sit:
                body = np.maximum(r - np.interp(v, [0.30, 0.62, 1.12, 1.24], [0.24, 0.19, 0.185, 0.08]) * self.wide, np.abs(v - 0.77) - 0.47)
                legs = np.minimum(stick(np.abs(u), v, w, (0.10, 0.40, 0.04), (0.11, 0.40, 0.42), 0.105), stick(np.abs(u), v, w, (0.11, 0.40, 0.42), (0.11, 0.06, 0.44), 0.085))
                body = melt(body, legs, 0.05)
            else:
                body = np.maximum(r - np.interp(v, [0.02, 0.35, 0.72, 1.10, 1.24], [0.30, 0.235, 0.165, 0.19, 0.08]) * self.wide - 0.012 * np.sin(np.arctan2(w, u) * 9) * np.clip(0.8 - v, 0, 1), np.abs(v - 0.63) - 0.61)
            arms = None
            skin = ball(u, v - 1.42, w, 0.145, 0.175, 0.155)
            skin = np.minimum(skin, stick(u, v, w, (0, 1.18, 0), (0, 1.32, 0), 0.055))
            for k, h in zip((-1, 1), self.hands):
                sh = (k * 0.175, 1.12, 0.0)
                mid = ((sh[0] + h[0]) / 2 + k * 0.07, (sh[1] + h[1]) / 2 - 0.05, (sh[2] + h[2]) / 2 - 0.02)
                d = np.minimum(stick(u, v, w, sh, mid, 0.075, 0.080), stick(u, v, w, mid, h, 0.080, 0.075))
                arms = d if arms is None else np.minimum(arms, d)
                skin = np.minimum(skin, ball(u - h[0] - (h[0] - mid[0]) * 0.25, v - h[1] - (h[1] - mid[1]) * 0.25, w - h[2] - (h[2] - mid[2]) * 0.25, 0.055))
            hair = np.maximum(ball(u, v - 1.455, w + 0.025, 0.165, 0.185, 0.170), 0.055 - (v - 1.40) - np.clip(-w * 3.0, 0, 0.35) - (0.0 if not self.long else np.clip(-w * 9, 0, 0.6)))
            if self.long:
                hair = np.minimum(hair, ball(u, v - 1.18, w + 0.13, 0.12, 0.26, 0.06))
            sash = np.maximum(np.abs(np.hypot(u, w * 1.25) - 0.175 * self.wide) - 0.03, np.abs(v - 0.80) - 0.055)
            hat = np.full(u.shape, 9.0, F)
            if self.hat == "cone":
                hat = np.maximum(np.hypot(u, w) - 0.36 + (v - 1.50) * 1.45, 1.50 - v) * 0.7
            elif self.hat == "band":
                hat = np.maximum(np.abs(np.hypot(u, w) - 0.165) - 0.018, np.abs(v - 1.50) - 0.030)
            for k, q in ((ROBE, np.minimum(body, arms)), (SASH, sash), (HAIR, hair), (SKIN, skin), (HAT, hat)):
                out[k][near] = q
        for k in self.c:
            yield out[k] * s, k


def crowd(l, x, y, z):
    """All figures of a list in one: the same materials, the nearest wins."""
    best = {}
    for p in l:
        for v, k in p.parts(x, y, z):
            best[k] = v if k not in best else np.minimum(best[k], v)
    for k, v in best.items():
        yield v, k


def dress(l, p, m, base, pattern=0.0):
    """The colors of the figures; pattern: how many points have a small flower on the robe."""
    x, y, z = p.T
    for k in (ROBE, SASH, HAIR, SKIN, HAT):
        on = m == k
        if not on.any():
            continue
        d = np.stack([np.hypot(x[on] - q.at[0], z[on] - q.at[2]) + 0.15 * np.abs(y[on] - q.at[1] - q.size) for q in l], 0).argmin(0)
        c = np.stack([rgb(q.c[k]) for q in l])[d]
        if k == ROBE:
            c = c * (0.86 + 0.24 * rough(x[on] * 8, y[on] * 3, z[on] * 8, 2))[:, None]
            if pattern:
                c = np.where((chance(np.floor(x[on] * 16), np.floor(y[on] * 16), np.floor(z[on] * 16)) < pattern)[:, None], rgb("#FFF4E4"), c)
        if k == SKIN:                                            # two eyes
            i = np.array([q.at for q in l], F)[d]
            s = np.array([q.size for q in l], F)[d]
            g = np.radians(np.array([q.turn for q in l], F)[d])
            u, w = x[on] - i[:, 0], z[on] - i[:, 2]
            tilt = np.array([math.tan(math.radians(q.lean)) for q in l], F)[d]
            v = (y[on] - i[:, 1]) / s
            a, b = (u * np.cos(g) - w * np.sin(g)) / s, (u * np.sin(g) + w * np.cos(g)) / s - np.clip(v - 0.4, 0, 9) * tilt
            for sg in (-1, 1):
                e = (np.abs(a - sg * 0.055) < 0.026) & (np.abs(v - 1.415) < 0.034) & (b > 0.02)
                c = np.where(e[:, None], rgb("#201418"), c)
        base[on] = c


def lone(rows, ink, cell, depth, at, off=(0, 0), hold=(0.5, 0.5), **more):
    """One sprite without its empty edges; the point `hold` of the whole picture stays where it was."""
    full = [i for i, r in enumerate(rows) if set(r) - {"."}]
    a, b, w, h = full[0], full[-1] + 1, max(map(len, rows)), len(rows)
    part = [r.ljust(w, ".") for r in rows[a:b]]
    left = min(len(r) - len(r.lstrip(".")) for r in part if set(r) - {"."})
    part = [r[left:].rstrip(".") or "." for r in part]
    wide = max(map(len, part))
    used = set("".join(part)) - {"."}
    return pixels([r.ljust(wide, ".") for r in part], {k: v for k, v in ink.items() if k in used}, cell, depth, at, off, (round((w * hold[0] - left) / wide, 4), round((h * hold[1] - a) / (b - a), 4)), **more)


def tint(pic, wet, dark, light, share=0.5, fine=1.0):
    """Colors the water of a picture: long, calm stripes from dark to light, stronger where it is near."""
    h, w = wet.shape
    y, x = np.mgrid[0:h, 0:w].astype(F)
    on = wet > 0.5
    if not on.any():
        return pic
    top = np.where(on.any(1))[0][0]
    t = np.clip((y - top) / max(1, h - top), 0, 1)
    s = rough(x / (7 + 16 * t) * fine, (y - top) / (0.9 + 2.6 * t) * fine, 3.0, 4)
    k = np.clip((s - 0.32) * 2.6, 0, 1)
    c = mix(rgb(dark), rgb(light), k.ravel()).reshape(h, w, 3)
    a = (share * (0.65 + 0.35 * t) * wet)[..., None]
    if kit.MOOD == "night":
        c = c * V(0.10, 0.14, 0.30)
    return (np.clip(pic, 0, 1) ** 2.2 * (1 - a) + c * a) ** (1 / 2.2)
