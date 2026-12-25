"""The Prism stone: a rounded triangle of glass that opens white light into its colors. For pictures made with paint.py.
Its own space is u to the right and v up, with corners about 0.64 from the middle; w points out of its face."""
import numpy as np
from kit import move, pixels
from paint import Sheet, F, V, chance, mix, rgb, spin, step

_k = np.linspace(0, 1.6, 400)
UNTONE = lambda c: np.interp(c, _k * (1 + _k / 6) / (1 + _k * 0.62), _k)    # what picture() must be given to show exactly this color
COLORS = np.array([UNTONE(rgb(c)) for c in ("#FF3A4C", "#FF8420", "#FFE02A", "#2FDB62", "#1FC6FF", "#2C66FF", "#9C3CFF")])
SWING = [0.0]                                                    # degrees the colors are turned by, see living()
APEX = (-0.43, -0.05)


def tone(c):
    c = np.clip(c, 0, None)
    return np.clip(c * (1 + c / 6) / (1 + c * 0.62), 0, 1) ** (1 / 2.2)


def rainbow(k):
    """0 is red, 1 is violet."""
    k = np.clip(np.nan_to_num(k), 0, 1) * 6
    i = np.minimum(k.astype(int), 5)
    f = (k - i)[..., None]
    return (COLORS[i] * (1 - f) + COLORS[i + 1] * f).astype(F)


def tri(u, v, soft=0.05):
    """The distance to its outline: three wide arcs with round corners."""
    u, v = spin(u, v, -8)
    e = [np.hypot(u + 0.80 * np.cos(a), v + 0.80 * np.sin(a)) - 1.25 for a in np.radians((30, 150, 270))]
    top = np.maximum(np.maximum(e[0], e[1]), e[2])
    return top + soft * np.log(sum(np.exp(np.clip((x - top) / soft, -30, 0)) for x in e))


def share(u, v, swing=0.0):
    """Which color goes that way from the corner where the light comes in."""
    return (52 + swing - np.degrees(np.arctan2(v - APEX[1], u - APEX[0]))) / 112


def glass(u, v, swing=None, dark="#39415F", pale=0.0):
    """What one sees in the stone, in linear colors. dark: the plain glass near its corner. pale: how milky it is."""
    swing = SWING[0] if swing is None else swing
    d, e = tri(u, v), 0.004
    a, b = tri(u + e, v) - tri(u - e, v), tri(u, v + e) - tri(u, v - e)
    l = np.hypot(a, b) + 1e-9
    a, b = a / l, b / l
    q = np.clip(-d / 0.20, 0, 1)
    bend = 0.20 * (1 - q) ** 2                                   # the edge shows what lies further in
    x, y = u - a * bend, v - b * bend
    c = rainbow(share(x, y, swing))
    r = np.hypot(x - APEX[0] - 0.02, (y - APEX[1] + 0.06) * 1.0)
    c = mix(np.broadcast_to(rgb(dark), c.shape), c, step(0.05, 0.24, r))
    c = c * (1 - 0.35 * (np.clip(1 - q, 0, 1) * (1 - step(0.75, 1, 1 - q))))[..., None]
    light = a * -0.47 + b * 0.88
    sheet = step(0, 0.10, -d) * step(-0.02, 0.55, u * -0.47 + v * 0.88 + 0.06 * np.sin(u * 4)) * 0.17 + pale
    c = mix(c, np.array([1.5, 1.5, 1.55], F), sheet)
    rim = np.exp(-((-d - 0.016) / 0.016) ** 2) * (0.35 + 0.75 * np.clip(light, 0, 1) + 0.6 * np.clip(-light, 0, 1) ** 2)
    rim = rim + np.exp(-((-d - 0.07) / 0.03) ** 2) * (0.40 * np.clip(light, 0, 1) ** 2 + 0.25 * np.clip(-light, 0, 1) ** 3)
    return mix(c, np.array([1.9, 1.9, 1.95], F), rim)


def spill(u, v, reach=0.6, swing=None):
    """The colored light beside the stone: (color, strength)."""
    swing = SWING[0] if swing is None else swing
    d = np.clip(tri(u, v), 0, 9)
    ang = np.degrees(np.arctan2(v + 0.02, u + 0.05)) + 12
    return rainbow((56 + swing * 0.6 - np.degrees(np.arctan2(v - APEX[1], u - APEX[0] + 0.25))) / 112), np.exp(-d / reach) * np.cos(np.radians(np.clip(ang * 0.95, -90, 90))) ** 1.5


def shard(x, y, z, a, b, c, lean, tip, long, wide):
    """A crystal with six sides and a point, from (a, b, c) upward."""
    X, Y = spin(x - a, y - b, lean)
    Y, Z = spin(Y, z - c, tip)
    q = np.maximum(np.abs(X), np.abs(X) * 0.5 + np.abs(Z) * 0.866)
    return np.maximum(q - wide * np.clip((long - Y) / (wide * 2.4), 0, 1), np.maximum(-Y - 0.3, Y - long)) * 0.8


class Stone:
    """One in space. size: about its height; yaw turns it on its foot, roll leans it to the side; thick: half, in its own space."""

    def __init__(self, at, size, yaw=0.0, roll=0.0, thick=0.16, pitch=0.0):
        self.at, self.s, self.yaw, self.roll, self.t, self.pitch = at, size / 1.2, yaw, roll, thick, pitch

    def turn(self, x, y, z):
        x, z = spin(x, z, self.yaw)
        y, z = spin(y, z, self.pitch)
        x, y = spin(x, y, self.roll)
        return x, y, z

    def local(self, x, y, z):
        return tuple(k / self.s for k in self.turn(x - self.at[0], y - self.at[1], z - self.at[2]))

    def dist(self, x, y, z):
        u, v, w = self.local(x, y, z)
        r = self.t * 0.9
        a, b = tri(u, v) + r, np.abs(w) - self.t + r
        return (np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r) * self.s * 0.92

    def look(self, p, n, gain=1.0, **more):
        u, v, w = self.local(*p.T)
        c = glass(u, v, **more)
        m = np.stack(self.turn(*n.T), 1)
        side = np.clip(1 - np.abs(m[:, 2]), 0, 1)
        return c * ((0.86 + 0.14 * np.abs(m[:, 2])) * gain)[:, None] + (np.clip(m[:, 1] * 0.7 - m[:, 0] * 0.4, 0, 1) ** 3 * side * 0.6)[:, None]

    def cast(self, p, sun, soft=0.05, swing=None):
        """The light that comes through it to a point: (color, strength)."""
        u, v, w = self.local(*p.T)
        s = np.array(sun) / np.linalg.norm(sun)
        a, b, c = self.turn(*(np.array([k], float) for k in s))
        t = -w / (c + 1e-9)
        u, v = u + a * t, v + b * t
        soft = soft + 0.03 * np.clip(t, 0, 9)
        d = tri(u, v)
        return rainbow(share(u, v, SWING[0] if swing is None else swing)), np.where(t > 0, step(soft, -soft, d), 0.0) * (0.8 + 0.9 * np.exp(-((d + 0.05) / 0.05) ** 2))


def palette(pic, mask, area, count=90, keep=("#FFFFFF",)):
    """The colors of a picture, with more of them for the part `area`, where the stone is."""
    x0, y0, w, h = area
    part = (pic[y0:y0 + h, x0:x0 + w], mask[y0:y0 + h, x0:x0 + w])
    return Sheet([(pic, mask)] + [part] * max(1, round(mask.sum() / part[1].sum() * 0.8)), count, keep)


def living(shot, scene, back, sheet, pic, mask, area, depth, by=15.0, every=12, least=0.03, change=None):
    """Lets the colors of a picture swing: two more pictures of the part `area` (left, top, wide, high in pixels) come and go."""
    x0, y0, w, h = area
    change = change or (lambda v: SWING.__setitem__(0, v))
    out, base = [], pic[y0:y0 + h, x0:x0 + w]
    H, W = mask.shape
    for k, v in enumerate((by, -by)):
        change(v)
        p, _, _ = scene.picture(w, h, shot.eye, (0, shot.floor, 0), shot.scale, ((W / 2 - x0) / w, (shot.up - y0) / h), 3, back)
        out.append((p, (np.abs(p - base).max(-1) > least) & mask[y0:y0 + h, x0:x0 + w]))
    change(0.0)
    layers = []
    for k, (p, on) in enumerate(out):
        rows = ["." * W] * y0 + ["." * x0 + r + "." * (W - x0 - w) for r in sheet.rows(p, on, 0.035)] + ["." * W] * (H - y0 - h)
        layers += shot.cut(sheet, rows, depth, moves=[move("alpha", every, *((0, 1, 0, 0, 0) if k == 0 else (0, 0, 0, 1, 0)))])
    return layers


def glints(at, places, cell, depth=0.8, every=8, color="#FFFFFF"):
    """Small stars that come and go: (x, y, arm) in units."""
    out = []
    for i, (x, y, arm) in enumerate(places):
        k = 2 * arm + 1
        rows = ["".join("x" if (a == arm or b == arm) and abs(a - arm) + abs(b - arm) <= arm or abs(a - arm) + abs(b - arm) <= arm // 2 else "." for a in range(k)) for b in range(k)]
        out.append(pixels(rows, {"x": color}, cell, depth, at, (round(x, 1), round(y, 1)), moves=[move("alpha", every, (0, 0), (0.08, 0.95), (0.2, 0), (1, 0), phase=(i * 0.381) % 1)]))
    return out


def motes(at, cell, count, wide, top, low, colors, depth=0.6, every=24, seed=1, alpha=0.8):
    """Dust that floats up and shows for a while."""
    out = []
    for i in range(count):
        x, k = (chance(i, seed) - 0.5) * wide, every / (1 + i % 2)
        out.append(pixels(["x"], {"x": colors[i % len(colors)]}, cell, depth, at, (round(float(x), 1), low), moves=[move("y", k, 0, top - low, phase=i / count, ease="line"), move("alpha", k, 0, alpha, alpha * 0.4, alpha, 0, phase=i / count), move("x", every / 3, -5, 5, -5, phase=i * 0.37 % 1)]))
    return out
