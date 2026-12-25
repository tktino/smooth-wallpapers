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


# A sprite turns and grows around its own middle. These two keep the right point in place.
def hang(rows, ink, cell, depth, at, off, every, *angles, phase=0.0, top=0.0, **more):
    """Hangs from `off` (top: that share of its height above) and swings there."""
    l = len(rows) * cell * (0.5 - top)
    s = [math.sin(math.radians(a)) for a in angles]
    c = [math.cos(math.radians(a)) for a in angles]
    return pixels(rows, ink, cell, depth, at, (off[0], round(off[1] + l, 2)), (0.5, 0.5), moves=[move("turn", every, *angles, phase=phase), move("x", every, *[-l * a for a in s], phase=phase), move("y", every, *[l * (a - 1) for a in c], phase=phase)], **more)


def stroll(sprite, every, times, places, sizes, phase=0.0, more=()):
    """A sprite made with lone() walks through `places`; its point `hold` stays on the ground whatever its size."""
    w, h = max(map(len, sprite["rows"])) * sprite["cell"], len(sprite["rows"]) * sprite["cell"]
    dx, dy = (0.5 - sprite["hold"][0]) * w, (0.5 - sprite["hold"][1]) * h
    x = [(k, round(p[0] + dx * (s - 1), 1)) for k, p, s in zip(times, places, sizes)]
    y = [(k, round(p[1] + dy * (s - 1), 1)) for k, p, s in zip(times, places, sizes)]
    return dict(sprite, moves=[move("x", every, *x, phase=phase, ease="line"), move("y", every, *y, phase=phase, ease="line"), move("scale", every, *[(k, round(s, 3)) for k, s in zip(times, sizes)], phase=phase, ease="line"), *more])


def disc(r):
    """A round, filled picture; r in dots."""
    n = 2 * r + 1
    return ["".join("x" if math.hypot(i - r, j - r) < r + 0.3 else "." for i in range(n)) for j in range(n)]


def burst(n=22, r=21, seed=1, rings=(1.0, 0.72, 0.42)):
    """A firework as dots: long sparks from the middle to a round edge. Letters a (edge), b, c (middle)."""
    w = 2 * r + 1
    g = [["."] * w for _ in range(w)]
    for k, q in enumerate(rings):
        m = round(n * (0.55 + 0.45 * q))
        for i in range(m):
            a = 6.28319 * (i + 0.5 * (k % 2)) / m + 0.10 * float(chance(i, seed, k))
            l = r * q * (0.90 + 0.10 * float(chance(i, seed, k + 9)))
            for t in np.linspace(0.62, 1.0, 9):
                if t > 0.9 or float(chance(i, t * 50, k + seed)) < 0.62:
                    g[round(r + l * t * math.sin(a))][round(r + l * t * math.cos(a))] = "abc"[k]
    return ["".join(v) for v in g]


def fireworks(at, places, loop, cell, depth=0.12, seed=1):
    """places: (x, y, second, size, colors a b c). Each opens, falls a little and goes out; once in the loop."""
    out = []
    for i, (x, y, t, s, c) in enumerate(places):
        a, b, z = t / loop, (t + 0.7) / loop, (t + 2.6) / loop
        ink = dict(zip("abc", c))
        kit.OWN.update(c)
        out.append(dict(pixels(burst(20 + 3 * (i % 3), 19 + 2 * (i % 3), seed + i), ink, cell, depth, at, (x, y), moves=[
            move("scale", loop, (0, 0.05), (a, 0.05), (b, 0.92 * s), (z, 1.12 * s), (min(z + 0.004, 0.999), 0.05), (1, 0.05)),
            move("y", loop, (0, 0), (b, 0), (z, 20), (min(z + 0.004, 0.999), 0), (1, 0)),
            move("alpha", loop, (0, 0), (a, 0), (a + 0.004, 1), (b, 1), (z, 0), (1, 0))]), _glow="fire"))
        out.append(dict(pixels(["x"] * 7, {"x": c[2]}, cell * 0.8, depth, at, (x, y), moves=[
            move("y", loop, (0, 150), (max(a - 0.045, 0.001), 150), (a, 0), (1, 0)), move("alpha", loop, (0, 0), (max(a - 0.046, 0.0005), 0), (max(a - 0.04, 0.002), 0.9), (a - 0.002, 0.7), (a, 0), (1, 0))]), _glow="fire"))
    return out


def lowest(layers):
    """The color that is most common along the lower edge of a picture: for the ground under it."""
    from collections import Counter
    l = max((q for q in layers if q["kind"] == "pixels"), key=lambda q: q["off"][1] + len(q["rows"]) * q["cell"] * (1 - q["hold"][1]))
    k = Counter(c for r in l["rows"][-3:] for c in r if c != ".").most_common(1)[0][0]
    kit.OWN.add(l["colors"][k])
    return l["colors"][k]


def fit(layers, most=64):
    """At most `most` layers: small lights that stay in their place and burn in the same way become one sprite, then the
    smallest specks that drift go, spread over the picture."""
    out, groups = [], {}
    for l in layers:
        m = l.get("moves", [])
        if l["kind"] == "pixels" and m and all(q["what"] == "alpha" for q in m) and max(len(l["rows"]), len(l["rows"][0])) <= 26:
            w, h, (a, b) = len(l["rows"][0]), len(l["rows"]), l["hold"]     # the same place, said from its middle
            l = {**l, "hold": [0.5, 0.5], "off": [l["off"][0] + (0.5 - a) * w * l["cell"], l["off"][1] + (0.5 - b) * h * l["cell"]]}
            quiet = [{**q, "phase": round(round(q["phase"] * 4) / 4 % 1, 4)} for q in m]
            key = repr([l["cell"], l["depth"], l["at"], l["colors"], l.get("_glow"), l.get("alpha"), quiet])
            groups.setdefault(key, []).append(l)
            l = {**l, "moves": quiet, "_key": key}
        out.append(l)
    def grows(key):
        """How much emptier a sprite gets for each layer that is saved."""
        q = [(l["off"][i] / l["cell"], len(l["rows"][0]) if i == 0 else len(l["rows"])) for l in groups[key] for i in (0, 1)]
        side = lambda r: max(a + b / 2 for a, b in r) - min(a - b / 2 for a, b in r)
        return side(q[::2]) * side(q[1::2]) / max(1, len(groups[key]) - 1)
    done, spare = set(), len(out) - most
    for key in sorted((k for k in groups if len(groups[k]) > 1), key=grows):
        if spare <= 0:
            for l in out:
                if l.get("_key") == key:
                    del l["_key"]
        spare -= len(groups[key]) - 1
    if len(out) > most:
        merged = []
        for l in out[::-1]:                                      # from the front, so that they lie where the last one lay
            key = l.pop("_key", None)
            if key is None:
                merged.append(l)
            elif key not in done:
                done.add(key)
                c = l["cell"]
                todo = sorted(groups[key], key=lambda q: q["off"][0])
                while todo:
                    side = lambda q, i: q["off"][i] / c - (len(q["rows"][0]) if i == 0 else len(q["rows"])) / 2
                    x0 = side(todo[0], 0)
                    now = [q for q in todo if side(q, 0) + len(q["rows"][0]) - x0 <= 250]
                    todo = [q for q in todo if not any(q is e for e in now)]
                    y0 = min(side(q, 1) for q in now)
                    w = max(round(side(q, 0) - x0) + len(q["rows"][0]) for q in now)
                    h = max(round(side(q, 1) - y0) + len(q["rows"]) for q in now)
                    g = [["."] * w for _ in range(h)]
                    for q in now:
                        i, j = round(side(q, 0) - x0), round(side(q, 1) - y0)
                        for b, r in enumerate(q["rows"]):
                            for a, s in enumerate(r):
                                if s != ".":
                                    g[j + b][i + a] = s
                    merged.append({**l, "rows": ["".join(r) for r in g], "off": [round((x0 + w / 2) * c, 2), round((y0 + h / 2) * c, 2)]})
        out = merged[::-1]
    for l in out:
        l.pop("_key", None)
    size = lambda l: len(l["rows"]) * len(l["rows"][0]) if l["kind"] == "pixels" and any(q["what"] in "xy" for q in l.get("moves", [])) else 999
    order = []
    for few, many in ((0, 24), (24, 60), (60, 240)):             # the smallest first; larger ones only when it must be
        order += sorted((k for k in range(len(out)) if few < size(out[k]) <= many), key=lambda k: (size(out[k]) > 8, k * 0.618 % 1))
    drop = set(order[:max(0, len(out) - most)])
    return [l for k, l in enumerate(out) if k not in drop]
