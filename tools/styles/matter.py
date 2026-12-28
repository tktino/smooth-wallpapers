"""Things made of something: every part has an outline, a material and a height, and light falls on it. Coast paints with grain, the old desk shines."""
import zlib
from four import *
from PIL import ImageDraw
from drawing import trace

LIGHT = np.array((-.42, -.62, .66), np.float32); LIGHT /= np.linalg.norm(LIGHT)
mix = lambda a, b, t: a * (1 - t) + b * t
step = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
lay = lambda q: [F(x) if isinstance(x, str) else x for x in q]


def M(stuff, color, *shapes, r=4, up=1, ang=0, clip=None, rough=0, drop=1, gloss=None, lines=1):
    """One part. stuff: plain, wood, stone, paper, leather, brass, glass, cloth, enamel. r: how wide its edge is rounded, in units."""
    return dict(kind="part", stuff=stuff, color=color, shapes=lay(shapes), r=r, up=up, ang=ang, clip=lay(clip) if clip else None, rough=rough, drop=drop, gloss=gloss, lines=lines)


def I(color, w, *paths, solid=1, clip=None, rough=.35):
    """A line of ink or paint on what lies below; paths may be filled shapes too."""
    return dict(kind="ink", color=color, shapes=[L(q, "a", w) if isinstance(q, str) else q for q in paths], solid=solid, clip=lay(clip) if clip else None, rough=rough)


def rope(d, w=6, color="#D9B477", drop=1):
    return dict(kind="rope", d=d, w=w, color=color, drop=drop)


def put(parts, x, y, size=1, turn=0):
    """Parts drawn around 54, 54, laid at x, y."""
    k = dict(turn=turn, size=size, move=(x - 54, y - 54)); out = []
    for p in parts:
        if p["kind"] == "rope":
            a = math.radians(turn); c, w = math.cos(a) * size, math.sin(a) * size; d = "".join("M" + "L".join(f"{x + (u - 54) * c - (v - 54) * w:.2f} {y + (u - 54) * w + (v - 54) * c:.2f}" for u, v in q) + ("Z" if closed else "") for q, closed in trace(p["d"]))
            out.append(dict(p, d=d, w=p["w"] * size)); continue
        q = dict(p, shapes=[G(p["shapes"], **k)]); q["clip"] = [G(p["clip"], **k)] if p["clip"] else None
        if "r" in q: q["r"] = p["r"] * size
        out.append(q)
    return out


# ---- What the materials are like
def cloud(n, seed, u, v, ang=0):
    """Soft noise from 0 to 1 with cells of u by v units, turned."""
    k = n / 108
    if not ang: return np.clip(noise(n, seed, max(u * k, 1), max(v * k, 1)), 0, 1)
    b = int(n * 1.45); im = Image.fromarray(noise(b, seed, max(u * k, 1), max(v * k, 1))).rotate(-ang, Image.BILINEAR); q = (b - n) // 2
    return np.clip(np.asarray(im)[q:q + n, q:q + n], 0, 1)


def shaken(m, amp, n, seed):
    """An edge that is not quite straight."""
    if not amp: return m
    k = n / 108; dx, dy = [(cloud(n, seed + i, 5, 5) + .22 * cloud(n, seed + 7 + i, 1.8, 1.8) - .61) * 2 * amp * k for i in (0, 1)]; y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = np.clip(x + dx, 0, n - 1.01), np.clip(y + dy, 0, n - 1.01); i, j = x.astype(int), y.astype(int); a, b = x - i, y - j
    return m[j, i] * (1 - a) * (1 - b) + m[j, i + 1] * a * (1 - b) + m[j + 1, i] * (1 - a) * b + m[j + 1, i + 1] * a * b


def skin(p, n, seed):
    """What the material adds: a color factor, and small bumps in units."""
    k, s, a = n / 108, p["stuff"], p["ang"]; c, b = 1 + .10 * (cloud(n, seed, 26, 26) - .5) + .08 * (cloud(n, seed + 1, 7, 7) - .5), 0
    if s == "wood":
        g = .6 * cloud(n, seed + 2, 46, 2.6, a) + .4 * cloud(n, seed + 3, 26, 1.1, a); c = c * (.74 + .5 * g) * (1 - .38 * p["lines"] * step(cloud(n, seed + 4, 38, 1.5, a), .26, .12)); b = .5 * g
    elif s == "leather":
        g = np.abs(cloud(n, seed + 2, 1.7, 1.7) - .5) + np.abs(cloud(n, seed + 3, 2.6, 2.6) - .5); c = c * (.86 + .3 * cloud(n, seed + 4, 12, 9)); b = .55 * np.minimum(g, .4)
    elif s == "paper":
        c = c * (.95 + .1 * cloud(n, seed + 2, 3, .7, 12)) * (1 - .1 * step(cloud(n, seed + 3, 4, 4), .84, .95))
    elif s == "stone":
        c = c * (.86 + .28 * cloud(n, seed + 2, 1.1, 1.1)); b = .3 * cloud(n, seed + 3, 2.4, 2.4)
    elif s == "cloth":
        y, x = np.mgrid[0:n, 0:n] / k; w = np.sin(x * 5.2) * np.sin(y * 5.2); c = c * (1 + .05 * w); b = .05 * w
    elif s == "brass":
        c = c * (.95 + .1 * cloud(n, seed + 2, 34, .7, a))
    return c, b


BRASS = [(-1, .22), (-.55, .42), (-.2, .72), (0, 1), (.25, 1.18), (.5, 1.75), (.68, 1.3), (1, .62)]


def shape_of(p, n, seed):
    m = mask([G(p["shapes"], size=.96)], n); m = shaken(m, p["rough"], n, seed + 40)
    return m * mask([G(p["clip"], size=.96)], n) if p["clip"] else m


def part(p, n, seed, how):
    """The color and the outline of one part, in light."""
    k = n / 108; m = shape_of(p, n, seed); r = p["r"]; c, b = skin(p, n, seed); base = hx(p["color"])
    t = blur(m, r * k); e = (m > .25) & (m < .75); e = min(float(np.percentile(t[e], 25)), .5) if e.any() else .5; t = np.clip((t - e) / max(float(t.max()) - e, .05), 0, 1)     # from the edge to the middle, also for a thing smaller than r
    h = p["up"] * r * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)); h = blur(h, .45 * k) + b
    gy, gx = np.gradient(h * k); q = 1 / np.sqrt(gx * gx + gy * gy + 1); nx, ny = -gx * q, -gy * q; lum = nx * LIGHT[0] + ny * LIGHT[1] + q * LIGHT[2]
    on = np.argwhere(m > .5); (y0, x0), (y1, x1) = (on.min(0), on.max(0)) if len(on) else ((0, 0), (n, n)); y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    far = .5 - (.35 * (x - x0) / max(x1 - x0, 1) + .65 * (y - y0) / max(y1 - y0, 1))                # nearer to the light, or further
    rim = 1 - np.clip((blur(m, .9 * k) - .5) * 2, 0, 1); col = base * c[..., None]
    if how == "grain":                                                                             # painted: three tones that pass into each other in grains
        g = .65 * cloud(n, seed + 20, .55, .55) + .35 * cloud(n, seed + 21, 1.5, 1.5) - .5; tone = (lum - LIGHT[2]) * 1.15 + far * .42
        dark, pale = base * np.array((.50, .55, .68), np.float32), mix(base, np.array((1, .97, .86), np.float32), .62)
        if p["stuff"] == "brass": pale = mix(base, np.array((1, .96, .74), np.float32), .8)
        col = mix(col, dark * c[..., None], (.92 * step(-tone + g * .85, .10, .34))[..., None]); col = mix(col, pale, (.85 * step(tone + g * .85, .17, .40))[..., None])
        if p["stuff"] == "glass": col = mix(col, pale, (.9 * step(lum + g * .05, .955, .975))[..., None])
        return col * (1 - .22 * rim)[..., None], m
    if p["stuff"] == "brass":
        v = np.clip(-(ny * .8 + nx * .5), -1, 1) + far * .34; f = np.interp(v, *zip(*BRASS)).astype(np.float32); col = base * c[..., None] * f[..., None] ** np.array((.72, 1, 1.35), np.float32)
        old = step(cloud(n, seed + 9, 6, 6) + .5 * rim, .72, 1.1); col = mix(col, col * np.array((.62, .55, .42), np.float32), (.55 * old)[..., None])
    else:
        gloss = {"leather": .22, "wood": .20, "glass": .8, "enamel": .55, "stone": .1}.get(p["stuff"], 0) if p["gloss"] is None else p["gloss"]
        col = col * (.36 + .97 * lum + .30 * far)[..., None]
        half = LIGHT + np.array((0, 0, 1), np.float32); half /= np.linalg.norm(half); s = np.clip(nx * half[0] + ny * half[1] + q * half[2], 0, 1)
        col = col + (gloss * (s ** 60 + .35 * s ** 14 - .12) * (s > 0)).clip(0)[..., None] * np.array((1, .95, .84), np.float32)
        worn = 1 - np.clip((blur(m, 1.5 * k) - .5) * 2, 0, 1); z = cloud(n, seed + 9, 3, 3)
        if p["stuff"] == "leather": col = mix(col, mix(base, np.array((.86, .66, .42), np.float32), .6), (.75 * step(worn * 1.1 + z * .75, .98, 1.3))[..., None])
        if p["stuff"] == "paper": e = 1 - np.clip((blur(m, 4 * k) - .5) * 2, 0, 1); col = mix(col, col * np.array((.80, .62, .38), np.float32), (.75 * np.clip(e * (.45 + z) - .12, 0, 1))[..., None])
    return np.clip(col, 0, 1) * (1 - .30 * rim)[..., None], m


def strands(p, n):
    """A rope: strand after strand laid across the way."""
    k = n / 108 * .96; z = 2; w = p["w"] * k * z; base = hx(p["color"]) * 255; im = Image.new("RGBA", (n * z, n * z)); d = ImageDraw.Draw(im); off = 54 * n / 108 * z * (1 - .96)
    tone = lambda f: tuple(int(v) for v in np.clip(base * np.array(f), 0, 255)) + (255,)
    for q, closed in trace(p["d"]):
        q = np.array(q + q[:1] if closed else q, float) * k * z + off; l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; s = np.arange(0, l[-1], w * .46)
        x, y = np.interp(s, l, q[:, 0]), np.interp(s, l, q[:, 1]); e = .5 * w; dx = np.interp(np.minimum(s + e, l[-1]), l, q[:, 0]) - np.interp(np.maximum(s - e, 0), l, q[:, 0]); dy = np.interp(np.minimum(s + e, l[-1]), l, q[:, 1]) - np.interp(np.maximum(s - e, 0), l, q[:, 1]); t = np.arctan2(dy, dx)
        for x0, y0, a in zip(x, y, t):
            c, s_ = math.cos(a), math.sin(a)
            for wide, f, reach, sh in ((.60, (.42, .36, .36), .5, 0), (.44, (1, 1, 1), .43, 0), (.16, (1.22, 1.24, 1.3), .26, -.09)):
                pts = [(x0 + (u * c - v * s_) * w, y0 + (u * s_ + v * c) * w - abs(sh) * w * .6) for u, v in ((-.34 * reach / .5 + sh, -reach), (-.12 * reach + sh, -reach * .3), (.12 * reach + sh, reach * .3), (.34 * reach / .5 + sh, reach))]; h = wide * w / 2
                d.line(pts, fill=tone(f), width=max(1, int(2 * h)), joint="curve")
                for u, v in (pts[0], pts[-1]): d.ellipse((u - h, v - h, u + h, v + h), fill=tone(f))
    a = np.asarray(im.resize((n, n), Image.BOX), np.float32) / 255
    return a[..., :3] / np.maximum(a[..., 3:], 1e-3), a[..., 3]


def make(parts, name, px, how, fine=1.5):
    n = round(px * fine); k = n / 108; seed = zlib.crc32(name.encode()) % 90000; col, a = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32)
    for i, p in enumerate(parts):
        s = seed + 61 * i
        if p["kind"] == "ink":
            m = shaken(mask([G(p["shapes"], size=.96)], n), p["rough"], n, s) * p["solid"] * (.80 + .2 * step(cloud(n, s + 5, 1.2, 1.2), .2, .5)) * a
            if p["clip"]: m = m * mask([G(p["clip"], size=.96)], n)
            col = mix(col, hx(p["color"]), m[..., None]); continue
        c, m = strands(p, n) if p["kind"] == "rope" else part(p, n, s, how)
        if p["drop"]:
            z = blur(np.roll(m, (round(1.9 * k * p["drop"]), round(1.1 * k * p["drop"])), (0, 1)), 1.7 * k * p["drop"]); col = col * (1 - (.50 * z * (1 - m))[..., None] * np.array((1, .95, .82), np.float32))
        col = mix(col, c, m[..., None]); a = np.maximum(a, m)
    return done(col, a, px)
