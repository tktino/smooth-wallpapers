"""Burin and Ink: cut into copper and printed in two inks. There is no gray anywhere: all shade is made of lines that swell where it is dark, taper off in the light and cross in the deepest places."""
import zlib
from four import *

PAPER, INK, RED = hx("#F6ECD6"), hx("#1C2C40"), hx("#B02A24")
LIGHT = np.array((-.46, -.62, .64), np.float32); LIGHT /= np.linalg.norm(LIGHT)
heart = "M54 100C24 78 6 60 6 37C6 19 19 8 34 8C43 8 50 13 54 21C58 13 65 8 74 8C89 8 102 19 102 37C102 60 84 78 54 100Z"
at = lambda x, y, r, a: (x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a)))
lay = lambda q: [F(x) if isinstance(x, str) else x for x in q]
step = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
# the way of the lines: straight, bent around a body, or in rings
flat = lambda ang=0: ("flat", ang, 0, 54, 54)
bent = lambda ang=0, by=.006, x=54, y=54: ("flat", ang, by, x, y)
rings = lambda x=54, y=54: ("rings", 0, 0, x, y)


def E(*shapes, way=flat(), dark=.34, ink="blue", r=10, up=1, gap=4.3, line=2.6, cross=True, drop=1, clip=None, solid=False):
    """One part. dark: its own tone from 0 to 1; r and up: how round it is; gap: from line to line, in units; line: its outline; solid: full ink."""
    return dict(kind="part", shapes=lay(shapes), way=way, dark=dark, ink=ink, r=r, up=up, gap=gap, line=line, cross=cross, drop=drop, clip=lay(clip) if clip else None, solid=solid)


def K(w, *paths, ink="blue", clip=None):
    """A cut that swells in its middle; ink may be paper, too."""
    return dict(kind="cut", shapes=[L(q, "a", w) if isinstance(q, str) else q for q in paths], ink=ink, clip=lay(clip) if clip else None)


def put(parts, x, y, size=1, turn=0):
    k = dict(turn=turn, size=size, move=(x - 54, y - 54)); out = []
    for p in parts:
        q = dict(p, shapes=[G(p["shapes"], **k)]); q["clip"] = [G(p["clip"], **k)] if p["clip"] else None
        if "way" in p:
            kind, ang, by, u, v = p["way"]; a = math.radians(turn); u, v = u - 54, v - 54; q["way"] = (kind, ang + turn, by / size, x + (u * math.cos(a) - v * math.sin(a)) * size, y + (u * math.sin(a) + v * math.cos(a)) * size); q["r"] = p["r"] * size
        out.append(q)
    return out


def along(way, x, y):
    kind, ang, by, u, v = way; x, y = x - u, y - v
    if kind == "rings": return np.hypot(x, y)
    a = math.radians(ang); s, t = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a); return t + by * s * s


def make(parts, name, px, fine=3):
    n = round(px * fine); k = n / 108; seed = zlib.crc32(name.encode()) % 90000; y, x = np.mgrid[0:n, 0:n].astype(np.float32) / k; z = noise(n, seed, n / 22, n / 22) - .5; x, y = (x - 54) / .96 + 54 + .5 * z, (y - 54) / .96 + 54 + .5 * noise(n, seed + 1, n / 22, n / 22) - .25
    a = np.zeros((n, n), np.float32); tone = a.copy(); one = a.copy(); two = a.copy(); gap = np.ones_like(a) * 4; red = np.zeros((n, n), bool); full = np.zeros((n, n), np.float32); wipe = full.copy(); can = red.copy()
    for p in parts:
        m = mask([G(p["shapes"], size=.96)], n)
        if p["clip"]: m = m * mask([G(p["clip"], size=.96)], n)
        on = m > .5
        if p["kind"] == "cut":
            on &= a > .5
            if p["ink"] == "paper": wipe[on], full[on] = 1, 0
            else: full[on], wipe[on], red[on] = 1, 0, p["ink"] == "red"
            continue
        if p["drop"]:
            s = blur(np.roll(m, (round(2.4 * k * p["drop"]), round(1.6 * k * p["drop"])), (0, 1)), 1.5 * k); tone = tone + .55 * p["drop"] * s * (1 - m)
        t = np.clip((blur(m, p["r"] * k * .7) - .5) * 2, 0, 1); h = p["up"] * p["r"] * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)); h = blur(h, .8 * k); gy, gx = np.gradient(h * k); q = 1 / np.sqrt(gx * gx + gy * gy + 1); lum = -gx * q * LIGHT[0] - gy * q * LIGHT[1] + q * LIGHT[2]
        q = np.argwhere(on)
        if not len(q): continue
        (y0, x0), (y1, x1) = q.min(0) / k, q.max(0) / k; far = .35 * (x - x0) / max(x1 - x0, 1) + .65 * (y - y0) / max(y1 - y0, 1) - .5
        d = p["dark"] + (LIGHT[2] - lum) * .95 + .34 * far; v = along(p["way"], x, y) / p["gap"]; w = along(("flat", p["way"][1] + 58, 0, 54, 54), x, y) / p["gap"]
        for f, val in ((tone, d), (one, v), (two, w)): f[on] = val[on]
        gap[on] = p["gap"]; red[on] = p["ink"] == "red"; full[on] = p["solid"]; wipe[on] = 0; can[on] = p["cross"]; a = np.maximum(a, m)
        if p["line"]:
            u = p["line"] * k; e = np.zeros_like(m); thick = lambda s, dx=0, dy=0: blur(np.roll(m, (round(dy * k), round(dx * k)), (0, 1)), s)
            e = (thick(u * .62) < .80) | (thick(u * .62, -.55, -.75) < .80); full[on & e] = 1       # the outline swells on the side away from the light
    share = lambda v: np.abs((v % 1) - .5) * 2                                                     # 0 in the middle of a line, 1 between two
    wide = np.clip(tone * 1.02 - .06, 0, .80); wide = np.where(wide < .20, np.clip((wide - .07) * 1.54, 0, .20), wide); cut = share(one) < wide
    deep = np.clip((tone - .60) * 1.5, 0, .55); deep[(deep < .10) | ~can] = 0; cut |= share(two) < deep
    on = ((cut & (wipe < .5)) | (full > .5)).astype(np.float32)[..., None]; col = PAPER * (1 - on) + np.where(red[..., None], RED, INK) * on
    return done(col, a, px)


def cut_rays(x, y, a, b, n, w=2.4, **k):
    return K(w, *["M%.1f %.1fL%.1f %.1f" % (*at(x, y, a, q), *at(x, y, b if i % 2 == 0 else (a + b) / 2, q)) for i, q in enumerate(np.arange(0, 360, 360 / n))], **k)


BUBBLE = "M20 34H70C78 34 84 40 84 48V72C84 80 78 86 70 86H46L24 104V86H20C12 86 6 80 6 72V48C6 40 12 34 20 34Z"
BURIN = dict(
    # the dial tells it
    phone=[E("M26 46C28 38 34 36 42 36H66C74 36 80 38 82 46L98 88C100 96 96 101 88 101H20C12 101 8 96 10 88Z", way=bent(0, -.004), r=9, dark=.40), E("M4 34C2 14 28 7 54 7S106 14 104 34L102 42C101 45 98 46 95 45L80 41C77 40 76 38 76 35V31C62 26 46 26 32 31V35C32 38 31 40 28 41L13 45C10 46 7 45 6 42Z", way=bent(0, .005, 54, 10), r=8, dark=.36, ink="red"), E(C(54, 70, 26), way=rings(54, 70), r=4, dark=.16), *[E(C(*at(54, 70, 18, q), 4), solid=True, line=0, drop=0) for q in range(20, 331, 34)], E(C(54, 70, 9.5), way=flat(35), ink="red", r=6, dark=.3)],
    messages=[E("M42 8H88C96 8 102 14 102 22V46C102 54 96 60 88 60H42C34 60 28 54 28 46V22C28 14 34 8 42 8Z", way=flat(-32), ink="red", dark=.42, r=6), E(BUBBLE, way=flat(0), dark=.06, r=5, cross=False), K(4.4, "M20 50H70M20 61H70M20 72H52")],
    # sealed with wax
    mail=[E(rr(3, 18, 102, 76, 4), way=flat(0), dark=.20, r=5), K(3, "M5 92L42 58M103 92L66 58"), E("M5 20C3 18 5 17 8 17H100C103 17 105 18 103 20L62 63C57 68 51 68 46 63Z", way=flat(0), dark=.10, r=6, drop=1.2), E(petals(54, 62, 18, 1.4, 7, 10), way=rings(54, 62), ink="red", dark=.5, r=7), E(C(54, 62, 10.5), way=flat(30), ink="red", dark=.12, r=3, up=-.6, drop=0, line=2.2)],
    camera=[E("M34 30L42 14H66L74 30Z", way=flat(90), dark=.35, r=5), E(rr(12, 20, 16, 14, 3), way=flat(90), dark=.4, r=4, ink="red"), E(rr(4, 28, 100, 70, 9), way=flat(0), dark=.44, r=7), E(R(4, 28, 100, 13), way=flat(0), dark=.0, r=3, drop=0, cross=False), E(C(54, 65, 29), way=rings(54, 65), dark=.12, r=5), E(C(54, 65, 20), way=rings(54, 65), dark=.70, r=3, up=-.6, drop=0), E(C(54, 65, 11), way=rings(50, 61), dark=.30, r=9, ink="red", drop=0), K(4.4, arc(54, 65, 15.5, -75, -20), ink="paper"), E(rr(80, 31, 15, 9, 2), dark=.75, r=3, drop=0)],
    photos=[E(rr(4, 10, 100, 90, 4), way=flat(45), dark=.42, r=7, ink="red"), E(R(16, 22, 76, 66), way=flat(0), dark=.20, r=1, up=0, drop=0, cross=False, gap=4.8), E(C(70, 42, 10), dark=.1, ink="red", way=flat(0), drop=0, up=.4, r=5), E("M16 74L42 38L62 66L70 57L92 80V88H16Z", way=flat(58), dark=.34, r=5, drop=0), E("M16 88V80C32 74 44 84 60 79S84 76 92 79V88Z", way=flat(0), dark=.62, r=2, drop=0)],
    # an island that nobody has found
    maps=[E("M4 40L37 30V92L4 102Z", way=flat(0), dark=.16, r=3, cross=False, gap=5), E("M37 30L71 40V102L37 92Z", way=flat(0), dark=.38, r=3, cross=False, gap=5), E("M71 40L104 30V92L71 102Z", way=flat(0), dark=.16, r=3, cross=False, gap=5), *[E(d, dark=.02, up=.2, r=3, drop=0, line=2.4, clip=[c]) for d, c in (("M4 46L22 41C20 50 28 52 25 60C22 68 30 72 24 80C18 86 12 84 4 90Z", "M4 40L37 30V92L4 102Z"), ("M104 52C94 54 97 62 88 64C80 66 84 76 80 82C78 90 90 90 104 86Z", "M71 40L104 30V92L71 102Z"))], K(2.8, "M8 72L12 65L16 72M91 78L95 71L99 78"), E("M56 90C52 72 32 58 32 34A24 24 0 0 1 80 34C80 58 60 72 56 90Z", way=bent(0, .006, 56, 34), ink="red", dark=.46, r=10), E(C(56, 34, 9.5), dark=0, up=.1, drop=0)],
    calendar=[E(rr(7, 15, 94, 87, 6), way=flat(0), dark=.04, r=5, cross=False), E("M7 21C7 17 9 15 13 15H95C99 15 101 17 101 21V42H7Z", way=flat(0), dark=.55, r=6, ink="red", drop=.6), *[E(rr(q, 5, 9, 22, 4.5), way=flat(0), dark=.2, r=4) for q in (27, 72)], K(9, "M31 60L42 53V91M57 62C58 51 77 51 77 63C77 73 59 80 57 90H79")],
    # two bells and a hammer
    clock=[E(L("M28 88L18 102M80 88L90 102", "a", 8), dark=.6, r=3), *[E(G([F("M8 30C8 14 20 6 32 6C40 6 46 10 48 15L16 40C10 38 8 34 8 30Z")], **({"turn": 0} if m > 0 else {})) if m > 0 else "M100 30C100 14 88 6 76 6C68 6 62 10 60 15L92 40C98 38 100 34 100 30Z", way=bent(-38 * m, .012 * 1, 28 if m > 0 else 80, 18), ink="red", dark=.38, r=8) for m in (1, -1)], E(rr(50, 2, 8, 18, 3), dark=.5, r=3), E(C(54, 60, 41), way=rings(54, 60), dark=.42, r=7), E(C(54, 60, 31), way=rings(54, 60), dark=.02, up=-.4, r=3, drop=0, cross=False, line=2.2), K(3.6, *["M%.1f %.1fL%.1f %.1f" % (*at(54, 60, 23, q), *at(54, 60, 26.5, q)) for q in range(0, 360, 30)]), K(5.4, "M54 60V41"), K(5.4, "M54 60L67 68", ink="red"), E(C(54, 60, 4.4), solid=True, line=0, drop=0)],
    # four strings and a bow
    music=put([E(L("M40 14H68M42 22H66", "a", 5), dark=.6, r=2.4, line=2), E("M49 12H59L60 40H48Z", dark=.5, r=3), E(C(54, 8, 7.5), way=rings(54, 8), dark=.4, r=4), E("M54 33C67 32 76 37 75 46C75 50 76 52 79 54C70 54 66 58 66 63C66 68 70 72 82 71C78 74 82 80 82 88C82 101 70 106 54 106C38 106 26 101 26 88C26 80 30 74 26 71C38 72 42 68 42 63C42 58 38 54 29 54C32 52 33 50 33 46C32 37 41 32 54 33Z", way=bent(0, .007, 54, 70), ink="red", dark=.38, r=11), E("M49 24H59L60.5 68H47.5Z", solid=True, line=0), E("M43 77H65V83H43Z", dark=.0, r=2, line=2), E("M49 88H59L57 101H51Z", solid=True, line=0), K(3.4, "M40 70C36 74 42 80 38 86M68 70C72 74 66 80 70 86")], 44, 54, .98, 20) + [E(L("M99 5L79 103", "a", 5.4), way=flat(0), dark=.5, r=2.5, line=2)],
    weather=[E("M" + "L".join("%.1f %.1f" % at(70, 38, 34 if i % 2 == 0 else 23, i * 11.25) for i in range(32)) + "Z", way=rings(70, 38), ink="red", dark=.30, r=3, up=.4, gap=4), E(C(70, 38, 18), way=rings(70, 38), dark=.0, ink="red", r=9, up=.6, drop=.4), E("M26 80C13 80 5 73 5 62S13 46 24 46C27 34 36 28 47 28C60 28 68 36 70 48C81 47 90 54 90 64C90 74 84 80 74 80Z", way=bent(0, .006, 46, 50), dark=.18, r=12), E(L("M23 90L17 101M45 90L39 101M67 90L61 101M89 90L83 101", "a", 9), way=flat(0), dark=.1, r=3, line=2.4, drop=0, cross=False)],
    settings=[E(cog(42, 43, 40, 29, 9, .46, .64) + ring(42, 43, 10), way=rings(42, 43), dark=.38, r=5), E(ring(42, 43, 20, False) + ring(42, 43, 10), way=rings(42, 43), dark=.12, r=4), E(cog(81, 80, 26, 18, 8, .46, .66, 10) + ring(81, 80, 7), way=rings(81, 80), dark=.44, r=4, ink="red")],
    # a shop with an awning
    store=[E(R(12, 34, 84, 68), way=flat(0), dark=.14, r=3, gap=6), E(R(20, 54, 40, 30), way=flat(45), dark=.42, r=2, up=0, drop=0), K(4, "M30 78L48 58M44 80L54 69", ink="paper"), E(R(68, 54, 20, 48), way=flat(90), dark=.62, r=2, drop=0), E(C(73, 79, 2.4), dark=0, line=0, drop=0), E(R(16, 88, 48, 6), dark=.5, r=2, drop=.4), *[E(f"M{16+i*76/6:.1f} 7H{16+(i+1)*76/6:.1f}L{4+(i+1)*100/6:.1f} 38C{4+(i+1)*100/6:.1f} 51 {4+i*100/6:.1f} 51 {4+i*100/6:.1f} 38Z", way=flat(0), ink="red", dark=(.72, .0)[i % 2], r=4, up=.5, cross=False) for i in range(6)]],
    health=[E(heart, way=bent(-24, .007, 48, 40), ink="red", dark=.40, r=17), K(10, "M4 56H34L43 38L56 76L65 50L70 56H104", ink="paper", clip=[heart]), K(4, "M4 56H34L43 38L56 76L65 50L70 56H104", clip=[heart])],
    # dinner is served
    food=[E(C(54, 17, 8), way=rings(51, 14), dark=.34, r=7, ink="red"), E("M8 78C8 46 28 24 54 24S100 46 100 78Z", way=bent(0, .008, 54, 30), dark=.30, r=17), K(6, "M23 66C24 52 31 42 41 36", ink="paper"), E(rr(2, 78, 104, 9, 4), way=flat(0), dark=.1, r=4), E("M16 87H92C88 97 80 100 70 100H38C28 100 20 97 16 87Z", way=flat(0), dark=.55, r=5)],
    home=[E(R(76, 14, 14, 34), way=flat(0), dark=.5, r=3), E(R(15, 46, 78, 56), way=flat(0), dark=.14, r=4, gap=6.4), E("M54 5L106 51L99 59H9L2 51Z", way=flat(0), ink="red", dark=.52, r=5), E(R(58, 68, 21, 34), way=flat(90), dark=.62, r=2, drop=0), E(C(74, 86, 2.2), dark=0, line=0, drop=0), E(R(25, 68, 23, 20), dark=0, up=0, drop=0, r=1), K(2.8, "M36.5 68V88M25 78H48"), E(C(54, 37, 7), dark=0, up=.2, drop=0, r=3)],
    # ears that hear everything
    pets=[E("M30 14C42 6 66 6 78 14C90 24 92 42 88 58C84 82 72 102 54 102S24 82 20 58C16 42 18 24 30 14Z", way=bent(90, .010, 54, 54), dark=.16, r=13), E("M34 12C20 8 8 16 5 32C2 50 6 68 16 74C26 74 28 58 28 46C28 32 38 24 34 12Z", way=bent(70, .006, 18, 44), ink="red", dark=.52, r=7), E("M74 12C88 8 100 16 103 32C106 50 102 68 92 74C82 74 80 58 80 46C80 32 70 24 74 12Z", way=bent(110, .006, 90, 44), ink="red", dark=.52, r=7), E("M54 56C68 56 76 66 75 78C74 92 65 99 54 99S34 92 33 78C32 66 40 56 54 56Z", dark=.02, r=9, drop=0, line=1.8, cross=False), E(C(40, 46, 6), C(68, 46, 6), solid=True, line=0, drop=0), E(C(38, 44, 2.1), C(66, 44, 2.1), dark=0, line=0, drop=0, up=0), E("M43 63H65C66 71 60 76 54 77C48 76 42 71 43 63Z", dark=.95, r=4, drop=0), K(3, "M54 77V84C50 91 42 90 40 85M54 84C58 91 66 90 68 85")])

draw = lambda job, px, dark: make(BURIN[job], "burin" + job, px)
STYLE = dict(name="Burin and Ink", halo=.95, has=tuple(BURIN), draw=draw)
