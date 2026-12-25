"""The sanctum of Harmandir Sahib as a 3D model, lit and mirrored in the water, turned into a bitmap of few colors.
Metres. x to the right along the south wall, y up, z to the viewer. The model follows photographs of the building."""
import sys, numpy as np
from PIL import Image
F = np.float32
SS = int(sys.argv[1]) if len(sys.argv) > 1 else 2
DAY = "day" in sys.argv                         # the sun instead of the floodlights, and no lamp is lit
W, UP, DOWN, PX = 540, 172, 172, 10.6          # bitmap columns, rows above and below the waterline, pixels a metre
D, YAW, EYE = 56.0, np.radians(24), 5.0
V = lambda *a: np.array(a, F)
mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
hsh = lambda a, b=0, c=0: np.modf(np.abs(np.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453))[0]
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F) ** 2.2

# ---- distances
def box(x, y, z, X, Y, Z):
    a, b, c = np.abs(x) - X, np.abs(y) - Y, np.abs(z) - Z
    return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2 + np.maximum(c, 0) ** 2) + np.minimum(np.maximum(a, np.maximum(b, c)), 0)
def cyl(r, y, R, H):
    a, b = r - R, np.abs(y) - H
    return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0)
ball = lambda x, y, z, r: np.sqrt(x * x + y * y + z * z) - r
def dome(x, y, z, R, H, ribs=16, deep=0.05):
    """An onion that is low and wide, with ribs, its foot at y 0."""
    r = np.sqrt(x * x + z * z); a = np.arctan2(z, x); t = np.clip(y / H, 0, 1)
    prof = R * np.sqrt(np.clip(1 - t ** 2.1, 0, 1)) * (1 + 0.10 * np.sin(np.pi * np.clip(t * 1.5, 0, 1))) + R * 0.10 * (1 - t)
    prof = prof * (1 - deep * (1 - np.abs(np.cos(a * ribs / 2))) * (1 - t ** 3))
    return np.maximum(np.maximum(r - prof, y - H), -y) * 0.62
def finial(r, y, s):
    """Stacked balls and a spike, its foot at y 0."""
    d = np.minimum(np.hypot(r, y - 0.18 * s) - 0.24 * s, np.hypot(r, y - 0.60 * s) - 0.17 * s)
    d = np.minimum(d, np.hypot(r, y - 0.93 * s) - 0.11 * s)
    return np.minimum(d, cyl(r, y - 0.8 * s, 0.045 * s, 0.8 * s))

H = 6.15
GOLD, MARBLE, ROOF, RAIL, BLUE, FLOOR, LAMP, FOLK, FLAG = range(9)
def house(x, y, z):
    """Main block and the half hexagon on its right side, as one outline: negative inside."""
    a = np.maximum(np.abs(x) - H, np.abs(z) - H)
    b = np.maximum(np.maximum(np.abs(z) - 3.9, x - 9.1), np.maximum(-(x - 3), (x - 9.1 + np.abs(z) - 2.2) * 0.7071))
    return np.minimum(a, b)
def deck(x, z):
    a = np.maximum(np.abs(x) - 9.4, np.abs(z) - 9.4)
    b = np.maximum(np.maximum(np.abs(z) - 6.6, x - 12.3), np.maximum(-(x - 3), (x - 12.3 + np.abs(z) - 4.2) * 0.7071))
    return np.minimum(a, b)
slab = lambda d, y, lo, hi: np.maximum(d, np.maximum(lo - y, y - hi))
def parts(x, y, z):
    h = house(x, y, z); k = deck(x, z); ax, az = np.abs(x), np.abs(z)
    wall = slab(h, y, 0.5, 6.75)
    # ground floor doors: an arch in the middle of the south wall and wide arches on the half hexagon
    south = np.maximum(np.maximum(ax - 0.62, y - 2.05 - 0.35 * np.sqrt(np.clip(1 - (ax / 0.62) ** 2, 0, 1))), -(z - H + 0.7))
    east = np.maximum(np.maximum(az - 1.35, y - 1.75 - 0.75 * np.sqrt(np.clip(1 - (az / 1.35) ** 2, 0, 1))), -(x - 7.2))
    u = (x - 7.6) * 0.7071 - (z - 3.7 + 0.0) * 0.7071
    wall = np.maximum(wall, -np.maximum(np.minimum(south, east), 0.5 - y))
    yield wall, GOLD
    # bays that stand out of the south wall, with small eaves
    for c in (-4.35, 4.35):
        yield box(x - c, y - 3.75, z - H, 0.80, 0.95, 0.28), GOLD
        yield box(x - c, y - 4.78, z - H - 0.05, 1.05, 0.06, 0.5), GOLD
        yield box(x - c, y - 2.76, z - H, 0.62, 0.12, 0.2), GOLD
    yield box(x, y - 4.62, z - H, 2.35, 0.05, 0.34), GOLD
    # the wide eave, falling outwards; cornice above it
    yield np.maximum(h - 0.78, np.abs(y - 5.32 + 0.32 * np.clip(h, 0, 1)) - 0.06) * 0.85, GOLD
    yield slab(h - 0.14, y, 5.36, 5.62), GOLD
    yield slab(h - 0.10, y, 6.62, 6.80), GOLD
    # piers at the corners carry the kiosks
    px, pz = ax - 5.35, az - 5.35
    yield box(px, y - 6.3, pz, 0.95, 0.75, 0.95), GOLD
    # a row of little domes on the parapet
    q = 0.62; near = np.abs(h + 0.12) * 1.0
    rx = (x / q - np.round(x / q)) * q; rz = (z / q - np.round(z / q)) * q
    for u, w in ((rx, az - H + 0.14), (rz, x + H - 0.14)):
        hide = np.maximum(ax, az) - 5.9 if u is rx else az - 4.3
        b = np.minimum(np.sqrt(u * u + (y - 6.98) ** 2 + w * w) - 0.17, cyl(np.hypot(u, w), y - 7.15, 0.035, 0.2))
        yield np.maximum(b, np.maximum(hide, ax - 4.2)) * 0.8, GOLD
    ex = x - 8.98; b = np.minimum(np.sqrt(rz * rz + (y - 6.98) ** 2 + ex * ex) - 0.17, cyl(np.hypot(rz, ex), y - 7.15, 0.035, 0.2))
    yield np.maximum(b, az - 2.3) * 0.8, GOLD
    dg = (x - 9.0 + az - 2.2) * 0.7071; al = (x - az) * 0.7071; ra = (al / q - np.round(al / q)) * q
    b = np.minimum(np.sqrt(ra * ra + (y - 6.98) ** 2 + dg * dg) - 0.17, cyl(np.hypot(ra, dg), y - 7.15, 0.035, 0.2))
    yield np.maximum(b, np.maximum(az - 3.9, 2.2 - az)) * 0.8, GOLD
    # four corner kiosks: base, eight posts, eave, ribbed dome, four small domes, finial
    r = np.hypot(px, pz); m = np.maximum(np.abs(px), np.abs(pz)); y7 = y - 7.05
    yield slab(m - 0.86, y7, 0, 0.12), GOLD
    fx, fz = np.abs(np.abs(px) - 0.42) - 0.27, np.abs(np.abs(pz) - 0.42) - 0.27
    yield np.maximum(np.maximum(np.hypot(fx, fz) - 0.075, 0.55 - m), np.abs(y7 - 0.55) - 0.5), GOLD
    yield np.maximum(m - 0.98, np.abs(y7 - 1.10 + 0.14 * np.clip(m - 0.6, 0, 1)) - 0.05), GOLD
    yield slab(m - 0.72, y7, 1.05, 1.28), GOLD
    yield dome(px, y7 - 1.28, pz, 0.62, 0.72, 12), GOLD
    yield finial(r, y7 - 1.95, 0.78), GOLD
    cx, cz = np.abs(px) - 0.68, np.abs(pz) - 0.68; cr = np.hypot(cx, cz)
    yield np.minimum(np.sqrt(cr * cr + (y7 - 1.38) ** 2) - 0.15, cyl(cr, y7 - 1.6, 0.03, 0.16)), GOLD
    # the pavilion in the middle, its curved eave, the great low dome
    m = np.maximum(ax, az); y6 = y - 6.4; bow = 0.42 * np.clip(1 - (np.minimum(ax, az) / 2.7) ** 2, 0, 1)
    yield slab(m - 2.55, y6, 0, 1.25 + 0), GOLD
    yield np.maximum(m - 2.95, np.abs(y6 - 1.18 - bow + 0.15) - 0.07) * 0.75, GOLD
    yield np.maximum(m - 2.6, np.maximum(y6 - 1.32 - bow, 1.0 - y6)) * 0.75, GOLD
    yield dome(x, y6 - 1.45, z, 2.45, 1.95, 24, 0.045), GOLD
    r = np.hypot(x, z)
    yield np.maximum(np.maximum(r - 0.75 * (1 - np.clip((y6 - 3.25) / 0.55, 0, 1)) * (1 + 0.12 * np.cos(np.arctan2(z, x) * 12)) - 0.1, 3.2 - y6), y6 - 3.8) * 0.6, GOLD
    yield finial(r, y6 - 3.65, 1.45), GOLD
    cx, cz = ax - 2.62, az - 2.62; cr = np.hypot(cx, cz)
    yield np.minimum(np.minimum(np.sqrt(cr * cr + (y6 - 1.78) ** 2) - 0.3, cyl(cr, y6 - 1.2, 0.2, 0.42)), cyl(cr, y6 - 2.2, 0.04, 0.35)), GOLD
    # platform: blue foot, marble top, balustrade and gold rail
    yield slab(k, y, -0.5, 0.5), BLUE
    yield slab(k + 0.0, y, 0.34, 0.56), MARBLE
    yield np.maximum(np.abs(k + 0.12) - 0.06, np.maximum(0.5 - y, y - 1.22)), RAIL
    # posts with lanterns along the edge
    q = 3.1; e = 9.3
    lx = (x / q - np.clip(np.round(x / q), -3, 3)) * q; lz = (z / q - np.clip(np.round(z / q), -3, 3)) * q
    for r in (np.hypot(lx, az - e), np.maximum(np.hypot(x + e, lz), 0), np.hypot(x - 12.2, np.abs(np.abs(z) - 2.1) - 2.0), np.hypot(x - 10.35, az - 6.45)):
        yield cyl(r, y - 1.0, 0.13, 0.75), MARBLE
        yield np.minimum(cyl(r, y - 1.80, 0.27, 0.05), cyl(r, y - 2.42, 0.29, 0.05)), GOLD
        yield cyl(r, y - 2.1, 0.17, 0.28), LAMP
        yield np.minimum(np.sqrt(r * r + (y - 2.52) ** 2) - 0.2, cyl(r, y - 2.85, 0.035, 0.22)), GOLD
    # causeway to the left
    c = np.maximum(az - 2.5, x + 9)
    yield slab(c, y, -0.5, 0.5), BLUE
    yield slab(c, y, 0.34, 0.56), MARBLE
    yield np.maximum(np.maximum(np.abs(az - 2.4) - 0.06, x + 9), np.maximum(0.5 - y, y - 1.22)), RAIL
    lx = x - np.minimum(np.round(x / q), -4) * q; r = np.hypot(lx, az - 2.4)
    yield cyl(r, y - 1.0, 0.13, 0.75), MARBLE
    yield np.minimum(cyl(r, y - 1.80, 0.27, 0.05), cyl(r, y - 2.42, 0.29, 0.05)), GOLD
    yield cyl(r, y - 2.1, 0.17, 0.28), LAMP
    yield np.minimum(np.sqrt(r * r + (y - 2.52) ** 2) - 0.2, cyl(r, y - 2.85, 0.035, 0.22)), GOLD
    # people behind the rail: a body, a head with a turban or scarf
    for w, a, lim in ((x, z - 8.55, 9.0), (x, z - 7.7, 9.0), (x, z - 1.4, -9.5)):
        g = 0.62; i = np.round(w / g); s = hsh(i, lim, 3.0 if a is not None else 0)
        u = w - i * g - (s - 0.5) * 0.2; tall = 0.95 + 0.25 * hsh(i, 5.0)
        some = np.where(hsh(i, 9.0) < 0.72, 0, 0.35)
        lim_d = (np.abs(x) - lim) if lim > 0 else (x - lim)
        d = np.minimum(np.sqrt((u / 0.21) ** 2 + ((y - 0.5 - tall * 0.45) / (tall * 0.55)) ** 2 + (a / 0.18) ** 2) * 0.18 - 0.18, np.sqrt(u * u + (y - 0.62 - tall) ** 2 + a * a) - 0.15)
        yield np.maximum(d + some, lim_d) * 0.7, FOLK
def dist(p):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]; d = None
    for v, _ in parts(x, y, z): d = v if d is None else np.minimum(d, v)
    return d
def what(p):
    best = None
    for v, m in parts(p[:, 0], p[:, 1], p[:, 2]):
        if best is None: best, mat = v.copy(), np.full(len(p), m)
        else: c = v < best; best = np.where(c, v, best); mat = np.where(c, m, mat)
    return mat

def enter(o, d, lo, hi):
    with np.errstate(divide="ignore", invalid="ignore"):
        a, b = (lo - o) / d, (hi - o) / d
    return np.nanmax(np.minimum(a, b), 1), np.nanmin(np.maximum(a, b), 1)
def march(o, d):
    """Distance along each ray, or inf."""
    out = np.full(len(o), np.inf, F)
    for lo, hi in ((V(-10, -.4, -10), V(13, 12.6, 10)), (V(-60, -.4, -3), V(-9.4, 3.2, 3))):
        a, b = enter(o, d, lo, hi); a = np.maximum(a, 0.02); i = np.where((b > a) & (a < out))[0]; t = a[i].astype(F); end = b[i]
        for _ in range(110):
            if not len(i): break
            s = dist(o[i] + d[i] * t[:, None]); hit = s < 0.0022 * (1 + t * 0.03)
            out[i[hit]] = np.minimum(out[i[hit]], t[hit]); t = t + np.maximum(s, 0.002) * 0.93; go = ~hit & (t < end); i, t, end = i[go], t[go], end[go]
    return out

# ---- light and surfaces
SKY = [(0.0, "#F0A06A"), (0.05, "#C9788A"), (0.14, "#7A5A9C"), (0.32, "#363A80"), (1.0, "#12153F")]
if DAY:
    SKY = [(0.0, "#E4EEF0"), (0.05, "#CCE4F0"), (0.14, "#A0CEEC"), (0.32, "#62A8DC"), (1.0, "#2C74BC")]
def sky(e):
    e = np.clip(e, 0, 1); c = np.zeros(e.shape + (3,), F)
    for k in range(3): c[..., k] = np.interp(e, [a for a, _ in SKY], [rgb(b)[k] for _, b in SKY])
    return c
def shore(x, y):
    """The white buildings around the pool, 85 m behind: color and whether there is one. y in metres."""
    g = np.floor(x / 26); t = 7.6 + 2.2 * (hsh(g, 1.0) > 0.45) + 1.6 * (hsh(g, 2.0) > 0.7); u = x / 26 - g
    on = y < t; c = np.broadcast_to(rgb("#A79FC4"), x.shape + (3,)).copy()
    c = mix(c, rgb("#5A4F86"), (y / t) * 0.55)
    q = 2.6; a = np.abs(x / q - np.round(x / q)) * q; low = (y > 0.4) & (y < 2.0 + 0.85 * np.sqrt(np.clip(1 - (a / 0.85) ** 2, 0, 1))) & (a < 0.85)
    lit = hsh(np.round(x / q), 7.0); c = np.where(low[..., None], (rgb("#5A5468") * 0.6 + 0 * c) if DAY else mix(rgb("#F2A24A"), rgb("#FFE0A0"), lit) * (0.45 + 0.75 * lit)[..., None], c)
    for f, h0 in ((0, 4.3), (1, 7.0), (2, 9.4)):
        q2 = 1.7; j = np.round(x / q2); a = np.abs(x / q2 - j) * q2; win = (np.abs(y - h0 - 0.45) < 0.62 + 0.0) & (a < 0.42) & (h0 + 1.4 < t)
        s = hsh(j, h0); c = np.where(win[..., None], rgb("#5A5878") * 0.55 + 0 * c if DAY else np.where((s > 0.58)[..., None], rgb("#FFC56E") * 1.05, rgb("#3B3468")), c)
        c = np.where((np.abs(y - h0 + 0.75) < 0.13)[..., None], rgb("#D8CDE6"), c)
    c = np.where(((y > t - 0.35) & on)[..., None], rgb("#E6DAEC"), c)
    # small white domes on the roofs
    s = 5.2; j = np.round(x / s); a = (x - j * s) / 0.95; v = (y - t) / 1.5; far = hsh(j, 4.0) > 0.45
    dm = far & (v >= 0) & (np.abs(a) < np.sqrt(np.clip(1 - np.clip(v, 0, 1) ** 2, 0, 1)) * (1 + 0.15 * np.sin(np.clip(v, 0, 1) * 4))) & (v < 1) | far & (np.abs(a) < 0.08) & (v >= 0) & (v < 1.5)
    c = np.where((dm & ~on)[..., None], mix(rgb("#E4D8EE"), rgb("#7D6FA8"), a * 0.5 + 0.5), c); on = on | dm
    if DAY: c = np.minimum(c * V(2.0, 2.1, 1.25), 1.05)
    # the two brick towers of the Ramgarhia Bunga
    for X in (-60.5, -10.0):
        a = x - X; r = np.abs(a); w = 2.5 - y * 0.012
        sh = mix(rgb("#D09078"), rgb("#8A5450"), a / w * 0.5 + 0.55) if DAY else mix(rgb("#B87A86"), rgb("#4B3462"), a / w * 0.5 + 0.55)
        sh = np.where((np.abs(np.modf(np.abs(a / 1.25) + 0.5)[0] - 0.5) < 0.07)[..., None], sh * 0.7, sh)
        tw = (r < w) & (y < 25)
        band = np.zeros_like(tw)
        for b in (9.0, 17.5, 21.5): band |= (np.abs(y - b) < 0.55) & (r < w + 1.0)
        op = (y > 22.2) & (y < 24.3) & (np.abs(np.abs(a) - 1.0) < 0.42); sh = np.where(op[..., None], rgb("#4A3430") if DAY else rgb("#FFC56E"), sh)
        v = (y - 25) / 4.2; o = (v > 0) & (v < 1) & (r < 2.6 * np.sqrt(np.clip(1 - v ** 2, 0, 1)) * (1 + 0.12 * np.sin(np.clip(v, 0, 1) * 4))); sp = (r < 0.22) & (y > 29) & (y < 32.5) | (np.hypot(r, y - 30.2) < 0.55)
        dc = mix(rgb("#FFFAF0") if DAY else rgb("#E9DDF0"), rgb("#A8A4B8") if DAY else rgb("#6C5E9A"), a / 2.6 * 0.5 + 0.5) * (0.86 + 0.14 * np.cos(np.arcsin(np.clip(a / 2.7, -1, 1)) * 14))[..., None]
        c = np.where(tw[..., None], sh, c); c = np.where((band | o | sp)[..., None], np.where(band[..., None], rgb("#CFC2DE"), dc), c); on = on | tw | band | o | sp
    return c, on

SUN = V(-0.45, 0.42, 0.79); SUN /= np.linalg.norm(SUN)          # floodlights from the front left
def carve(u, v, s):
    """Embossed flowers and vines, as in the gilded copper: a height, about -1 to 1."""
    a, b = u / s, v / s; i, j = np.round(a), np.round(b); x, y = a - i, b - j; r = np.hypot(x, y); t = np.arctan2(y, x)
    return np.where(r < 0.40 + 0.06 * np.cos(t * 6), np.cos(r * 15) * 0.6 + 0.35 * np.cos(t * 6), -0.55 + 0.45 * np.cos((a + b) * 6.283) * np.cos((a - b) * 6.283))
def shade(p, n, d, mat):
    x, y, z = p.T; R = d - 2 * (d * n).sum(1, keepdims=True) * n
    side = np.abs(n[:, 1]) < 0.35; south = np.abs(n[:, 2]) > np.abs(n[:, 0])
    u = np.where(south, x, z); body = side & (house(x, y, z) > -0.35) & (house(x, y, z) < 0.45) & (y < 7.1)
    bump = np.zeros(len(p), F); tint = np.ones(len(p), F); base = np.full((len(p), 3), 0, F); base[:] = rgb("#F6BC3C"); emit = np.zeros((len(p), 3), F); marble = (mat == MARBLE) | (mat == RAIL)
    # upper wall: friezes, panels, pilasters
    up = body & (y > 2.45) & (y < 5.3)
    bump = np.where(up, carve(u, y, 0.36) * 0.35, bump)
    pil = np.abs(np.modf(np.abs(u) / 1.02 + 0.5)[0] - 0.5) * 1.02
    tint = np.where(up & (pil < 0.09), 1.28, np.where(up & (pil < 0.15), 0.62, tint))
    for h0 in (2.52, 2.86, 4.42, 5.05): tint = np.where(up & (np.abs(y - h0) < 0.055), 1.35, np.where(up & (np.abs(y - h0 + 0.10) < 0.045), 0.6, tint))
    # parapet: a row of arched panels
    pp = body & (y > 5.62) & (y < 6.62); a = np.modf(np.abs(u) / 0.62 + 0.5)[0] - 0.5; top = 6.18 + 0.26 * np.sqrt(np.clip(1 - (a / 0.4) ** 2, 0, 1)); ins = (np.abs(a) < 0.4) & (y > 5.76) & (y < top)
    tint = np.where(pp, np.where(ins, 0.86, 1.16), tint); bump = np.where(pp & ins, carve(u, y - 5.98, 0.62) * 0.4, bump)
    tint = np.where(pp & (np.abs(y - 5.70) < 0.04), 0.6, tint)
    # windows
    sou = up & south & (z > 5.8); glass = np.zeros(len(p), bool); frame = np.zeros(len(p), bool)
    def win(sel, c, w, lo, hi):
        nonlocal glass, frame
        q = np.abs(u - c); arch = hi - w * 0.55 + w * 0.55 * np.sqrt(np.clip(1 - (q / w) ** 2, 0, 1)); f = (q < w + 0.12) & (y > lo - 0.12) & (y < arch + 0.12); g = (q < w) & (y > lo) & (y < arch); glass |= sel & g; frame |= sel & f & ~g
    for c in (-1.42, 0, 1.42): win(sou, c, 0.44, 3.02, 4.30)
    for c in (-4.35, 4.35): win(sou, c, 0.36, 3.10, 4.22)
    for c in (-2.78, 2.78): win(sou, c, 0.26, 3.12, 4.12)
    eas = up & ~south & (x > 5.5)
    for c in (-1.42, 0, 1.42, -5.0, 5.0): win(eas, c, 0.42, 3.02, 4.30)
    dia = up & (x > 6.4) & (np.abs(np.abs(n[:, 0]) - np.abs(n[:, 2])) < 0.4)
    q = np.abs((x - 8.25) * 0.7071 - (np.abs(z) - 3.05) * 0.7071); g = (q < 0.44) & (y > 3.02) & (y < 4.05 + 0.25 * np.sqrt(np.clip(1 - (q / 0.44) ** 2, 0, 1))); glass = np.where(dia, g, glass); frame = np.where(dia, (q < 0.56) & (y > 2.9) & (y < 4.42) & ~g, frame)
    tint = np.where(frame, 1.45, tint); bump = np.where(frame | glass, 0, bump)
    lat = (np.abs(np.modf(np.abs(u) * 5.2)[0] - 0.5) > 0.36) | (np.abs(np.modf(y * 5.2)[0] - 0.5) > 0.38)
    emit = np.where(glass[:, None], np.where(lat[:, None], rgb("#A8541C") * 0.5, rgb("#FFC04C") * (0.55 + 0.7 * step(4.4, 3.0, y))[:, None]), emit)
    if DAY: emit = np.where(glass[:, None], np.where(lat[:, None], rgb("#A8642C") * 0.6, rgb("#4A4048") * 0.6), 0 * emit)
    # ground floor: white marble with framed panels and small inlaid flowers
    lo = body & (y < 2.45); marble |= lo
    a = np.modf(np.abs(u) / 1.02 + 0.5)[0] - 0.5; b = (y - 1.55) / 0.72; fr = np.maximum(np.abs(a) / 0.42, np.abs(b)); inl = np.zeros((len(p), 3), F) + rgb("#EFE6E4")
    inl = np.where(((fr > 0.90) & (fr < 1.02))[:, None], rgb("#8E7C92"), inl); fl = np.hypot(a * 1.02, y - 1.55); th = np.arctan2(y - 1.55, a)
    inl = np.where((fl < 0.21 + 0.06 * np.cos(th * 6))[:, None], rgb("#C0504A"), inl); inl = np.where((fl < 0.09)[:, None], rgb("#F0B840"), inl)
    inl = np.where(((np.abs(a) < 0.05) & (np.abs(b) > 0.42) & (np.abs(b) < 0.8))[:, None], rgb("#4E8A62"), inl)
    base = np.where(marble[:, None], rgb("#EFE6E4"), base); base = np.where(lo[:, None], inl, base)
    # balustrade panels, brass rail on top
    ra = mat == RAIL; w = np.where(np.abs(n[:, 2]) > 0.5, x, z); a = np.abs(np.modf(np.abs(w) / 0.95)[0] - 0.5); base = np.where((ra & (a < 0.40) & (y > 0.68) & (y < 1.02))[:, None], rgb("#A493AE"), base); base = np.where((ra & (y > 1.13))[:, None], rgb("#E0A030"), base)
    base = np.where((mat == BLUE)[:, None], rgb("#2F6FA4"), base)
    i = np.round(x / 0.62); s = hsh(i, np.round(z)); cl = np.stack([rgb(c) for c in ("#F28C28", "#E8E0D8", "#2F5FA8", "#C8344A", "#F2C038", "#6A4A9A", "#3F8F7A", "#F0EAE4")]); head = y > 1.5
    base = np.where((mat == FOLK)[:, None], cl[(s * 7.99 * 1).astype(int)] * np.where(head, 1.0, 0.75)[:, None], base); base = np.where(((mat == FOLK) & ~head & (hsh(i, 2.0) > 0.4))[:, None], cl[(hsh(i, 6.0) * 7.99).astype(int)], base)
    # inside the doors
    deep = house(x, y, z) < -0.3; door = deep & (y < 2.7) & (y > 0.4) & ((z > 5) | (x > 7)); emit = np.where(door[:, None], rgb("#8A5A34") * 0.6 if DAY else rgb("#F0A040") * 0.55, emit)
    gold = (mat == GOLD) & ~marble
    # bumps lean the normal a little; that is what makes gold glitter
    e = np.where(gold, 0.10, 0.03); nn = n + np.stack([np.sin(bump * 2.4) * e * 2.2, bump * e * 1.6, np.cos(bump * 2.4) * e], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); R = d - 2 * (d * nn).sum(1, keepdims=True) * nn
    occ = np.ones(len(p), F)
    for h in (0.12, 0.35, 0.8): occ -= np.clip(h - dist(p + n * h), 0, h) / h * 0.30
    occ = np.clip(occ, 0.12, 1)
    sh = np.ones(len(p), F); t = np.full(len(p), 0.06, F)
    for _ in range(18): s = dist(p + n * 0.03 + SUN * t[:, None]); sh = np.minimum(sh, np.clip(7 * s / t, 0, 1)); t = t + np.clip(s, 0.05, 0.7)
    lam = np.clip(nn .dot(SUN), 0, 1) * (0.25 + 0.75 * sh); foot = np.exp(-np.clip(y - 0.6, 0, 9) / 4.2); fill = np.clip(0.55 + 0.45 * nn[:, 1], 0, 1)
    warm, cool = rgb("#FFD39A") * 1.12, rgb("#7078C8") * 0.62
    if DAY: warm, cool, foot = rgb("#FFF0D4") * 1.30, rgb("#A8C4EC") * 0.62, foot * 0.12
    c = base * (warm * lam[:, None] + cool * (fill * occ)[:, None] + rgb("#FFB45A") * (foot * occ * 0.42)[:, None])
    env = np.where((R[:, 1] > 0)[:, None], sky(np.abs(R[:, 1])) * 0.9 + rgb("#FFE2B0") * (np.exp(-((R[:, 1] - 0.10) / 0.16) ** 2) * 0.55)[:, None], rgb("#8A4A1E") * 0.75)
    spec = np.clip(R .dot(SUN), 0, 1); g = base * (warm * (lam * 0.82)[:, None] + rgb("#FFC070") * (foot * occ * 0.26)[:, None] + cool * (fill * occ * 0.35)[:, None] + env * (0.95 * occ)[:, None]) + rgb("#FFF0C0") * (spec ** 24 * sh * 0.9 + spec ** 5 * 0.12 * sh)[:, None]
    c = np.where(gold[:, None], g * (tint * (1 + bump * 0.42))[:, None], c)
    c = np.where((mat == LAMP)[:, None], rgb("#FFE9A8") * 1.5, c)
    return np.where((emit.sum(1) > 0)[:, None], emit * 1.25, c)

def look(o, d):
    """Color and coverage of each ray; the sky has none, and what is under water neither."""
    t = march(o, d); t = np.where((d[:, 1] < 0) & (o[:, 1] + d[:, 1] * np.where(np.isfinite(t), t, 0) < 0), np.inf, t); c = np.zeros((len(o), 3), F); a = np.zeros(len(o), F)
    with np.errstate(divide="ignore", invalid="ignore"): b = (-85 - o[:, 2]) / d[:, 2]
    q = o + d * b[:, None]; ok = (d[:, 2] < 0) & (q[:, 1] > 0) & (q[:, 1] < 34)
    i = np.where(ok)[0]; sc, on = shore(q[i, 0], q[i, 1]); c[i[on]] = sc[on]; a[i[on]] = 1
    i = np.where(np.isfinite(t))[0]
    for part in np.array_split(i, max(1, len(i) // 120000)):
        if not len(part): continue
        p = o[part] + d[part] * t[part, None]; h = 0.012; n = np.stack([dist(p + V(*v) * h) - dist(p - V(*v) * h) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        c[part] = shade(p, n, d[part], what(p)); a[part] = 1
    return c, a

WET = [None]                                    # which part of each pixel is water
def picture():
    s = SS; X = (np.arange(W * s) + 0.5) / s - W / 2; Y = UP - (np.arange((UP + DOWN) * s) + 0.5) / s; X, Y = [v.astype(F).ravel() for v in np.meshgrid(X, Y)]
    fw = V(-np.sin(YAW), 0, -np.cos(YAW)); rt = V(np.cos(YAW), 0, -np.sin(YAW)); eye = -fw * D + rt * 0.5 + V(0, EYE, 0)
    # The waterline in front of the platform is row UP: shift the picture instead of tilting the camera
    drop = EYE * D / (D - 9.5)
    d = fw * D + rt * (X / PX)[:, None] + V(0, 1, 0) * (Y / PX - drop)[:, None]; d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.broadcast_to(eye, d.shape).astype(F)
    c, a = look(o, d); wet = (a == 0) & (d[:, 1] < 0)
    WET[0] = wet.reshape((UP + DOWN), s, W, s).mean((1, 3))
    i = np.where(wet)[0]; t = -o[i, 1] / d[i, 1]; p = o[i] + d[i] * t[:, None]; r = d[i] * V(1, -1, 1)
    w = np.sin(p[:, 2] * 2.6 + np.sin(p[:, 0] * 0.55) * 1.6) * 0.5 + np.sin(p[:, 2] * 5.3 + p[:, 0] * 0.8) * 0.3
    r[:, 0] += w * 0.006; r[:, 1] = np.abs(r[:, 1] + w * 0.012); r /= np.linalg.norm(r, axis=1, keepdims=True); p[:, 1] = 0.004
    rc, ra = look(p.astype(F), r.astype(F)); rc = np.where(ra[:, None] > 0, rc, sky(r[:, 1])); fr = 0.42 + 0.5 * np.exp(-np.abs(d[i, 1]) * 5)
    c[i] = rc * (fr * V(0.86, 0.92, 1.0)[:, None]).T + rgb("#2A7A98" if DAY else "#0E2348") * 0.5; a[i] = 1
    c = np.clip(c, 0, None); c = c * (1 + c / 6) / (1 + c * 0.62); c = np.clip(c, 0, 1) ** (1 / 2.2)
    sh = lambda v: v.reshape((UP + DOWN), s, W, s, -1)
    ca = sh(c * a[:, None]).sum((1, 3)); aa = sh(a).sum((1, 3)); return ca / np.maximum(aa, 1e-6), aa[..., 0] / s / s
if __name__ == "__main__":
    (__import__("pathlib").Path("day").mkdir(exist_ok=True) if DAY else None); c, a = picture(); np.savez_compressed("day/pic.npz" if DAY else "pic.npz", c=c, a=a, w=WET[0])
    e = np.clip((UP - np.arange(UP + DOWN)) / PX / D, 0, 1); bg = sky(e)[:, None, :] ** (1 / 2.2); im = c * a[..., None] + bg * (1 - a[..., None])
    Image.fromarray((np.clip(im, 0, 1) * 255).astype("uint8")).resize((W * 3, (UP + DOWN) * 3), 0).save("day/pic.png" if DAY else "pic.png")
