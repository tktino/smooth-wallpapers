"""A street corner on a stone quay: small houses with doors, windows, awnings and plants, dark lines, plaster and tiles, and still water that holds them once more. Needs numpy and Pillow. Then run tools/build.py. The street is invented."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from board import *

DAY = dict(sky=["#36429A", "#4C55AC", "#F4B4C6"], quay=["#77709E", "#4A4980"], water=["#1F6E78", "#0F3E50"], wet=.60, far=["#5E5CB0", "#5467B4", "#6E5BA8"], front=["#FBE3B4", "#A9EBD8", "#F9BEC6", "#D9BDF6", "#BFE3FA"], top=["#FFF6E2", "#CFF6EA", "#FDDCE0", "#ECDDFC", "#E2F3FD"], side="#B4C1F2", roof=["#F58A93", "#8E9BEA", "#F7A56E"], white="#FFFAF0", glass="#8FDDF0", door=["#F0707F", "#7E6BD6", "#3FBFA6", "#F2A23C"], leaf=["#8EDB8E", "#3E9C7C"], bloom=["#FF8FA3", "#FFD15C", "#FFFFFF", "#C08CF5"], ink="#33245C", shade="#7A66B4", pot=["#F29A6B", "#B8607A"], lamp="#FFE08A", glow=0)
NIGHT = dict(sky=["#110E30", "#1B1642", "#2A2159"], quay=["#4C4674", "#2B2955"], water=["#143F52", "#0A2236"], wet=.70, far=["#251E52", "#221E50", "#1E2350"], front=["#6A5A86", "#35677E", "#7A4470", "#56408C", "#385A8E"], top=["#574F84", "#325B7C", "#66406E", "#4C3D82", "#34507E"], side="#2C2A62", roof=["#8E3F68", "#3C3F8E", "#8A5058"], white="#B9B2DC", glass="#FFD67A", door=["#8E3A5C", "#4A3C94", "#2A6E78", "#8E6438"], leaf=["#3F8078", "#1E4658"], bloom=["#C0668E", "#C9A45C", "#A9A4D8", "#7E5CC0"], ink="#0B0822", shade="#080620", pot=["#8A5264", "#4C2C50"], lamp="#FFE6A0", glow=1)


def paint(name, i, over):
    c = DAY if i == 1 else NIGHT; b = Board(name, over); x, y, k = b.x, b.y, b.k; tall = name == "tall"; H, W = (390, 180) if tall else (180, 288); Z, ox, oy = (1.0, 70, 22) if tall else (.60, 92, 59); r = np.random.RandomState(3); night = c["glow"]; fall = .26 if tall else .17; low = -34.0; still = [False]; lamps = []
    P = lambda p: (Z * (.80 * p[0] + .52 * p[1]) + ox, Z * (fall * p[0] - .30 * p[1] - (2 * low - p[2] if still[0] else p[2])) + oy)             # still: how the water shows it
    plaster = 1 + .035 * fbm(x * .05, y * .05, 3, 1) + .030 * noise(x * .8, y * .8, 2) + .020 * noise(x * 1.9, y * 1.9, 3)
    X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)

    def on(o, du, dv, pts, col, tex=None, line=.8, hard=True):
        """A flat shape on a plane through o; pts and tex are in steps of du and dv."""
        o, du, dv = (np.array(v, float) for v in (o, du, dv)); q = [P(o + du * u + dv * v) for u, v in pts]; m = b.shape(q); a = np.asarray(lin(col), F)
        if tex is None: b.lay(m, a * plaster[..., None])
        else:
            p0, eu, ev = (np.array(P(v)) for v in (o, o + du, o + dv)); eu, ev = eu - p0, ev - p0; n = eu[0] * ev[1] - eu[1] * ev[0]; vv, uu = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0))
            if len(vv): w = np.s_[vv[0]:vv[-1] + 1, uu[0]:uu[-1] + 1]; xx, yy = x[w] - p0[0], y[w] - p0[1]; t = tex((xx * ev[1] - yy * ev[0]) / n, (eu[0] * yy - eu[1] * xx) / n); kk = m[w][..., None]; b.a[w] = b.a[w] * (1 - kk) + a * (plaster[w] * t)[..., None] * kk
        if line: b.ink(c["ink"], [q + q[:1]], line * (.55 + .45 * Z), .95 if hard else .55)
        return m
    rect = lambda u, v, w, h: [(u, v), (u + w, v), (u + w, v + h), (u, v + h)]
    dome = lambda u, v, w, h: [(u, v), (u + w, v)] + [(u + w / 2 + w / 2 * math.cos(e), v + h - w / 2 + w / 2 * math.sin(e)) for e in np.linspace(0, math.pi, 13)]

    def soft(q, r_, much, over_=None):
        m = blur(b.shape(q), r_ * k); b.lay(m * much * (1 if over_ is None else over_), lin(c["shade"]))

    def leaves_(cx, cy, rr, seed, flat=1.0, bloom=0, low=None):
        """A bush: round, made of leaves, some in the light."""
        e = np.random.RandomState(seed); rr *= Z; ring_ = curve([(cx + rr * e.uniform(.86, 1.12) * math.cos(a), cy + flat * rr * e.uniform(.86, 1.12) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12)[:-1]], True, 4); m = b.shape(ring_); t = .52 - (x - cx) / rr * .30 - (y - cy) / (rr * flat) * .42; b.lay(m, two(c["leaf"], t)); n = int(16 + 9 * rr)
        for _ in range(n):
            a, q = e.uniform(0, 6.283), rr * math.sqrt(e.uniform(0, .72)); u, v = cx + q * math.cos(a), cy + flat * q * math.sin(a); l = e.uniform(1.6, 2.9) * Z * (1 if rr < 9 else 1.35); w = a + e.normal(0, .7); p, o = math.cos(w), math.sin(w); s = [(u + p * l * f - o * l * g, v + o * l * f + p * l * g) for f, g in ((-1, 0), (-.2, .42), (1, 0), (-.2, -.42))]; lit = np.clip(.62 - (u - cx) / rr * .4 - (v - cy) / (rr * flat) * .5 + e.normal(0, .16), 0, 1); b.lay(b.shape(s), lin(c["leaf"][1]) * (1 - lit) + lin(c["leaf"][0]) * lit * 1.05)
        b.ink(c["ink"], [ring_ + ring_[:1]], .7 * (.55 + .45 * Z))
        for _ in range(bloom):
            a, q = e.uniform(0, 6.283), rr * .8 * math.sqrt(e.rand()); u, v = cx + q * math.cos(a), cy + flat * q * math.sin(a); s = [(u + 1.5 * Z * math.cos(f), v + 1.5 * Z * math.sin(f)) for f in np.linspace(0, 6.283, 9)]; b.ink(c["ink"], [s], .35); b.lay(b.shape(s), lin(c["bloom"][e.randint(4)]))

    def shine(px, py, wide, much): b.a += (much * np.exp(-((x - px) ** 2 + (y - py) ** 2) / (wide * Z) ** 2))[..., None] * lin("#FFB45A")

    def window(o, d, u, v, w, h, box=0, arch=False, seed=0):
        f = dome if arch else rect; on(o, d, Z_, f(u - 1.6, v - 1.6, w + 3.2, h + 3.2), c["white"], None, .7); lamp = not night or (seed * 7) % 5 != 0
        on(o, d, Z_, f(u, v, w, h), c["glass"] if lamp else "#2C2F66", lambda U, V: (.92 + .16 * np.clip((V - v) / h, 0, 1) + .22 * ((np.mod((U - u) * .8 + (V - v) * .55, w * 1.6) > w * .62) & (np.mod((U - u) * .8 + (V - v) * .55, w * 1.6) < w * .95))) if not night else 1.05 - .45 * np.abs(V - v - h * .4) / h, .6)
        q = [P(np.array(o, float) + np.array(d) * a + np.array(Z_) * e) for a, e in ((u + w / 2, v), (u + w / 2, v + h), (u, v + h * .55), (u + w, v + h * .55))]; b.ink(c["ink"], [q[:2], q[2:]], .5 * (.55 + .45 * Z))
        if still[0] and night and lamp: lamps.append((P(np.array(o, float) + np.array(d) * (u + w / 2))[0], w * .34 * Z, min(1.0, w / 26 + .35)))
        if night and lamp: shine(*P(np.array(o, float) + np.array(d) * (u + w / 2) + np.array(Z_) * (v + h / 2)), w * 1.0, .42)
        if box:
            for e in range(4): p = P(np.array(o, float) + np.array(d) * (u + w * (e + .5) / 4) + np.array(Z_) * (v + 1.0)); leaves_(*p, 3.1, seed * 9 + e, .9, 2)
            on(o, d, Z_, rect(u - 1, v - 5, w + 2, 4.6), c["pot"][0], None, .7)

    def tiles(rows, long, seed):
        def t(U, V): n = np.floor(V / rows); u = U / long + .5 * (n % 2); f = u - np.floor(u) - .5; t = V / rows - .30 * (1 - np.sqrt(np.clip(1 - (f * 1.9) ** 2, 0, 1))); n = np.floor(t); g = t - n; return .98 + .14 * noise(np.floor(u) * 3.1, n * 4.3, seed) - .30 * np.clip(1 - g / .20, 0, 1) + .10 * g
        return t
    wall = lambda h: (lambda U, V: 1.03 - .13 * np.clip(1 - V / 14, 0, 1) - .20 * np.clip((V - h + 7) / 7, 0, 1))

    def pot(px, py, z, s, seed, bloom=3):
        """A round pot with a plant."""
        u, v = P((px, py, z)); q = s * Z; soft([(u - 5 * q, v - 1 * q), (u + 12 * q, v + 1.5 * q), (u + 12 * q, v + 4 * q), (u - 3 * q, v + 3 * q)], 1.4, .5); body = [(u - 5 * q, v - 9 * q), (u + 5 * q, v - 9 * q), (u + 3.7 * q, v + 1 * q)] + [(u + 3.7 * q * math.cos(e), v + 1 * q + 1.6 * q * math.sin(e)) for e in np.linspace(0, math.pi, 8)]; b.lay(b.shape(body), two(c["pot"], .8 - (x - u) / (8 * q))); b.ink(c["ink"], [body + body[:1]], .75); leaves_(u, v - 15.5 * q, 8.6 * s, seed, .95, bloom); rim = [(u - 6 * q, v - 11 * q), (u + 6 * q, v - 11 * q), (u + 5.6 * q, v - 7.8 * q), (u - 5.6 * q, v - 7.8 * q)]; b.lay(b.shape(rim), two(c["pot"], 1.0 - (x - u) / (10 * q))); b.ink(c["ink"], [rim + rim[:1]], .75)

    def house(x0, y0, w, d, h, col, roof, seed, shop=False, high=26):
        f, g = (x0, y0, 0), (x0 + w, y0, 0); soft([P((x0 + w, y0 - 1, 0)), P((x0 + w + 26, y0 + 5, 0)), P((x0 + w + 26, y0 + d, 0)), P((x0 + w, y0 + d, 0))], 1.6, .62)
        on(f, X_, Z_, rect(0, 0, w, h), c["front"][col], wall(h), 1.1); on(g, Y_, Z_, rect(0, 0, d, h), c["side"], wall(h), 1.1); on(f, X_, Z_, rect(0, 0, w, 5), c["white"], None, .6); on(g, Y_, Z_, rect(0, 0, d, 5), c["side"], lambda U, V: .88 + 0 * U, .6)
        if roof is None:                                                   # a flat roof with a rim and a garden
            on((x0, y0, h), X_, Y_, rect(0, 0, w, d), c["top"][col], lambda U, V: .80 + 0 * U, .9)
            for e in range(5): p = P((x0 + w * (e + .6) / 5.2, y0 + d * .55, h + 4)); leaves_(*p, (7, 9, 6, 8, 7)[e], seed * 5 + e, 1.0, 2)
            on((x0 - 2, y0 - 2, h - 3), X_, Z_, rect(0, 0, w + 4, 8), c["white"], None, .95); on((x0 + w + 2, y0 - 2, h - 3), Y_, Z_, rect(0, 0, d + 4, 8), c["side"], lambda U, V: 1.10 + 0 * U, .95)
        else:
            m = d / 2; on((x0 + w, y0, h), Y_, Z_, [(0, 0), (d, 0), (m, high)], c["side"], None, 1.0); chim = (x0 + w * .22, y0 + d * .55); s = math.hypot(m + 4, high * (m + 4) / m); up = (0, (m + 4) / s, high * (m + 4) / m / s); zz = h - high * 4 / m
            on((chim[0], chim[1], h + high * .5), X_, Z_, rect(0, 0, 9, high * .85), c["pot"][0], None, .9); on((chim[0] + 9, chim[1], h + high * .5), Y_, Z_, rect(0, 0, 8, high * .85), c["pot"][1], None, .9); on((chim[0] - 1, chim[1] - 1, h + high * 1.35), X_, Y_, rect(0, 0, 11, 10), c["white"], None, .9)
            on((x0 - 4, y0 - 4, zz), X_, up, rect(0, 0, w + 8, s), c["roof"][roof], tiles(5.4, 6.2, seed), 1.15); on((x0 - 4, y0 - 4, zz - 3), X_, Z_, rect(0, 0, w + 8, 3), c["white"], None, .8); on((x0 + w + 4, y0 - 4, zz - 3), up, Z_, rect(0, 0, s, 3.4), c["white"], lambda U, V: .86 + 0 * U, .8)
        door = (x0 + (w * .62 if not shop else w * .70), 13)
        on((door[0] - 3, y0 - 7, 0), X_, Z_, rect(0, 0, door[1] + 6, 3), c["white"], lambda U, V: .92 + 0 * U, .7); on((door[0] - 3, y0 - 7, 3), X_, Y_, rect(0, 0, door[1] + 6, 7), c["white"], None, .7); on((door[0] + door[1] + 3, y0 - 7, 0), Y_, Z_, rect(0, 0, 7, 3), c["side"], None, .7)
        o = (door[0], y0, 3); on(o, X_, Z_, dome(-2, 0, door[1] + 4, 31), c["white"], None, .75); on(o, X_, Z_, dome(0, 0, door[1], 28.6), c["door"][seed % 4], lambda U, V: 1.02 - .16 * (np.abs(np.mod(U, 4.4) - 2.2) > 1.95), .75); on(o, X_, Z_, dome(3, 15, door[1] - 6, 10), c["glass"], None, .55); p = P((door[0] + 2.6, y0, 14)); still[0] or b.ink(c["lamp"], [[p, (p[0] + .1, p[1])]], .9)
        if shop:
            window(f, X_, w * .08, 9, w * .52, 23, 0, seed=1)
            for e in range(5): p = P((x0 + w * (.14 + .1 * e), y0, 11.5)); leaves_(*p, (3.6, 4.4, 3.4, 4.6, 3.8)[e], 200 + e, 1.0, 2)
            u0, u1, z0, z1, out = x0 + w * .04, x0 + w * .64, 42, 32, 13; n = 8; q = (u1 - u0) / n; soft([P((u0, y0, z1)), P((u1, y0, z1)), P((u1, y0, z1 - 6)), P((u0, y0, z1 - 6))], 1.2, .45)
            for e in range(n): on((u0 + e * q, y0 - out, z1), X_, (0, out, z0 - z1), rect(0, 0, q, 1), c["door"][0] if e % 2 == 0 else c["white"], lambda U, V: .92 + .12 * V, .65); on((u0 + e * q, y0 - out, z1), X_, Z_, [(0, 0), (q, 0)] + [(q / 2 + q / 2 * math.cos(a), -4.2 * math.sin(a)) for a in np.linspace(0, math.pi, 8)], c["door"][0] if e % 2 == 0 else c["white"], lambda U, V: .86 + 0 * U, .65)
            for e in range(3): window(f, X_, w * (.10 + .30 * e), h - 27, 13, 15, 1, seed=20 + e)
        else:
            window(f, X_, w * .14, 13, w * .28, 19, 1, seed=seed * 3 + 1)
            if h > 56: [window(f, X_, w * u, h - 23, 12.5, 15, e == 0, seed=seed * 3 + 2 + e) for e, u in enumerate((.17, .66))]
        for e in range(2 if d > 60 else 1): window(g, Y_, d * (.18 + .46 * e if d > 60 else .32), h * .45, 13, 17, 0, e == 0, seed=seed + 5 + e)

    # ---- Sky, and far blocks in the haze
    t = np.clip((y + H) / (H + 40), 0, 1); b.a = np.stack([np.interp(t, (0, .5, 1), [float(lin(v)[j]) for v in c["sky"]]) for j in range(3)], -1).astype(F) * plaster[..., None]
    b.sky = b.a.copy()
    for e, (fx, fy, fw, fh, up) in enumerate(((-800, 400, 96, 26, 30), (-690, 420, 80, 40, 26), (-590, 400, 104, 18, 34), (-470, 420, 84, 44, 28), (-372, 400, 100, 22, 34), (-262, 430, 78, 48, 28), (-170, 400, 92, 24, 34), (-66, 440, 84, 40, 30), (30, 420, 90, 26, 32))):
        fy, q, d = fy - 130 - (0 if tall else 20), c["far"][e % 3], 60; same = lambda k_: (lambda U, V: k_ + 0 * U); h = fh + 14
        on((fx + fw, fy, -300), Y_, Z_, [(0, 0), (d, 0), (d, 300 + h), (d / 2, 300 + h + up), (0, 300 + h)], q, same(.84), 0); on((fx, fy, -300), X_, Z_, rect(0, 0, fw, 300 + h), q, same(1.0), 0); on((fx - 3, fy - 3, h - 3), X_, (0, d / 2 + 3, up + 3), rect(0, 0, fw + 6, 1), q, same(.70), 0); on((fx + fw * .2, fy + d * .5, h + up * .6), X_, Z_, rect(0, 0, 9, up * .8), q, same(.76), 0)
        for m in range(3):
            for n in range(2):
                v = h - 17 - 24 * n; lit = night and (e + m * 2 + n) % 3 == 0 and P((fx, fy, v + 14))[1] > (-172 if tall else -80)                         # none where the clock stands
                on((fx + fw * (.14 + .28 * m), fy, v), X_, Z_, rect(0, 0, 9, 12), "#E8B566" if lit else q, same(.62 if lit else 1.22), 0)
    b.a = mix(blur(b.a, 1.0 * k), b.sky, .26 + .30 * np.clip((y + (120 if tall else 70)) / 120, 0, 1))                 # haze: soft, and paler towards the foot
    # ---- The street: a wide pastel step with paving near the houses
    L = -960
    def paving(U, V): n = np.floor(V / 9); u = U / 14 + .5 * (n % 2); m = np.floor(u); g = np.minimum(np.minimum(u - m, m + 1 - u) * 14, np.minimum(V / 9 - n, n + 1 - V / 9) * 9); return 1.0 + .045 * noise(m * 3.3, n * 5.1, 30) - .13 * np.clip(1 - g / .6, 0, 1) * np.clip((V - 16) / 30, .15, 1)
    def quay():
        """A low wall of large, quiet stones, wet at its foot."""
        def stones(seed):
            def t(U, V): V = -low - V; n = np.floor((V - 5) / 14.5); u = U / 41 + .5 * (n % 2) + .13 * noise(n * 3.1, 0 * U, seed); m = np.floor(u); g = np.minimum(np.minimum(u - m, m + 1 - u) * 41, np.minimum((V - 5) / 14.5 - n, n + 1 - (V - 5) / 14.5) * 14.5); cap = V < 5; return np.where(cap, 1.24, 1 + .11 * noise(m * 5.3, n * 4.1, seed + 1) + .07 * noise(U * .22, V * .3, seed + 2) - .30 * np.clip(1 - g / .9, 0, 1)) * (1 - .50 * np.clip((V + low + 13) / 13, 0, 1)) * (1 - .22 * np.exp(-((V - 5.6) / 1.2) ** 2))
            return t
        on((L, 0, low), X_, Z_, rect(0, 0, -L, -low), c["quay"][0], stones(60), 0); on((0, 0, low), Y_, Z_, rect(0, 0, 900, -low), c["quay"][1], stones(70), 0)

    def houses():
        if not tall: house(-62, 360, 60, 90, 54, 4, 1, 7, high=24)
        house(-62, 196, 60, 62, 66, 3, 0, 4, high=24)
        if not tall: house(-640, 74, 92, 60, 50, 1, 2, 5); house(-520, 74, 100, 66, 68, 2, None, 6, True)
        house(-398, 74, 104, 60, 46, 4, 1, 1, high=22); house(-276, 74, 100, 62, 62, 2, 2, 2); house(-152, 74, 110, 72, 72, 1, None, 3, True)

    # ---- The water first: everything once more, upside down, blurred by its own small movement
    shore = np.where(x < P((0, 0, low))[0], P((0, 0, low))[1] - (P((0, 0, low))[0] - x) * fall / .80, P((0, 0, low))[1] - (x - P((0, 0, low))[0]) * .30 / .52); down = y - shore; air = b.a; b.a = np.ones_like(air) * lin(c["water"][0]) * 1.0; still[0] = True; houses(); quay(); still[0] = False; glass = b.a; b.a = air
    sway = (.5 + .035 * np.clip(down, 0, 120)) * (1.6 * noise(x * .010, y * .16, 81) + .8 * noise(x * .03, y * .42, 82)); col = np.clip(np.arange(b.w)[None, :] + np.round(sway * k).astype(int), 0, b.w - 1); glass = np.take_along_axis(glass, col[..., None], 1); glass = mix(blur(glass, 1.1 * k), blur(glass, 4.2 * k), np.clip(down / 70, 0, 1))
    n = int(5 * k); run = np.cumsum(np.pad(glass, ((n + 1, n), (0, 0), (0, 0)), "edge"), 0, dtype=np.float64); glass = ((run[2 * n + 1:] - run[:-2 * n - 1]) / (2 * n + 1)).astype(F)
    deep = two(c["water"], 1.0 - np.clip((y - (20 if tall else 30)) / (330 if tall else 150), 0, 1)) * (1 + .05 * noise(x * .012, y * .22, 83) + .03 * fbm(x * .01, y * .04, 3, 84))[..., None]; wet = mix(deep, glass * (.55 + .45 * lin(c["water"][0]) / lin(c["water"][0]).max()), c["wet"] * np.clip(1 - down / ((190 if tall else 120) if not night else 60 if tall else 54), 0, 1) ** (.8 if not night else 1.2))
    if night:                                                              # the lights of the houses lie on the water, broken by small ripples, and are gone before the names begin
        reach = 33 if tall else 30; gold = np.zeros_like(x); lean = x + (1.2 + .10 * np.clip(down, 0, 60)) * noise(x * .02, y * .30, 85)
        for px, wide, much in lamps + [(P((lx, ly, 0))[0], 3.2 * Z, 1.0) for lx, ly in ((-204, 30), (-20, 140), (-470, 30))]: gold += much * np.exp(-((lean - px) / (wide * (1 + .035 * np.clip(down, 0, 60)))) ** 2)
        broken = np.clip(.42 + 1.25 * noise(x * .045, y * .62, 86) + .35 * noise(x * .015, y * .22, 87), 0, 1.2); gold = blur((np.clip(gold, 0, 1.2) * broken * np.clip(down / 3, 0, 1) * np.clip(1 - down / reach, 0, 1) ** 1.25).astype(F), .35 * k); wet = wet + gold[..., None] * lin("#FFB04E") * .62
    lum = wet @ np.array([.2126, .7152, .0722], F); top = .150 if not night else .185; wet = wet * (np.where(lum > top * .5, top * .5 + top * .5 * (1 - np.exp(-(lum - top * .5) / (top * .5))), lum) / np.maximum(lum, 1e-5))[..., None]; wet = wet * (1 - .45 * np.exp(-np.clip(down, 0, 99) / 5))[..., None]
    b.a = mix(b.a, wet, cover(-down, 1.4 / k)); quay()
    back = [(0, 0), (-L, 0), (-L, 620), (-L - 78, 620), (-L - 78, 160), (0, 160)]; on((L, 0, 0), X_, Y_, back, c["top"][0], paving, .7, False)
    houses()
    if not tall: pot(-9, 340, 0, 1.0, 52, 3); pot(-9, 462, 0, .9, 53, 3)
    for px, py, s, e, n in ((-9, 176, .95, 41, 3), (-288, 62, .8, 42, 4), (-166, 60, .95, 43, 4), (-146, 58, .7, 44, 3), (-34, 58, 1.0, 45, 4), (-20, 82, .75, 46, 3), (-404, 60, .9, 47, 3), (-20, 318, 1.0, 48, 3)) + (() if tall else ((-664, 62, 1.0, 51, 4), (-760, 90, 1.2, 54, 3), (-530, 60, .9, 49, 3), (-410, 60, .8, 50, 3))): pot(px, py, 0, s, e, n)
    # a street lamp, and a bench
    for lx, ly in ((-204, 30), (-20, 140)) + (() if tall else ((-470, 30),)):
        p, q = P((lx, ly, 0)), P((lx, ly, 62)); soft([p, (p[0] + 30 * Z, p[1] + 6 * Z), (p[0] + 30 * Z, p[1] + 9 * Z), (p[0], p[1] + 2 * Z)], .8, .5); b.ink(c["ink"], [[p, q]], 1.7); b.ink(c["door"][1], [[p, q]], .75, .9); b.ink(c["ink"], [[(p[0] - 3.4 * Z, p[1]), (p[0] + 3.4 * Z, p[1])]], 2.0); g = [(q[0] + u * Z, q[1] + v * Z) for u, v in ((-3.4, 0), (3.4, 0), (5, -10), (-5, -10))]; b.lay(b.shape(g), lin(c["lamp"])); b.ink(c["ink"], [g + g[:1]], .85); g = [(q[0] + u * Z, q[1] + v * Z) for u, v in ((-6.4, -10), (6.4, -10), (0, -15.5))]; b.lay(b.shape(g), lin(c["door"][1])); b.ink(c["ink"], [g + g[:1]], .85)
        if night: shine(q[0], q[1] - 5 * Z, 16, .75); shine(q[0], q[1] - 5 * Z, 40, .16)
    B = (-118, 26); soft([P((B[0] + 34, B[1], 0)), P((B[0] + 50, B[1] + 3, 0)), P((B[0] + 50, B[1] + 13, 0)), P((B[0] + 34, B[1] + 12, 0))], 1, .5)
    for e in (3, 29): on((B[0] + e, B[1] + 9, 0), X_, Z_, rect(0, 0, 2.4, 17), c["door"][1], None, .7); on((B[0] + e, B[1], 0), X_, Z_, rect(0, 0, 2.4, 7), c["door"][1], None, .7)
    for z in (10.5, 15.5): on((B[0], B[1] + 9, z), X_, Z_, rect(0, 0, 35, 3.6), c["pot"][0], None, .75)
    on((B[0], B[1] - 1, 7), X_, Y_, rect(0, 0, 35, 10), c["pot"][0], lambda U, V: 1.12 + 0 * U, .75); on((B[0], B[1] - 1, 5), X_, Z_, rect(0, 0, 35, 2), c["pot"][0], None, .7)

    # ---- The edge of the quay, and plants that hang over it
    b.a = mix(b.a, mix(b.a, wet, .55), np.exp(-((y - shore) / 1.3) ** 2)); p, q, g = P((L, 0, 0)), P((0, 0, 0)), P((0, 900, 0)); b.ink(c["ink"], [[p, q, g]], 1.0, .85); b.ink(c["ink"], [[q, P((0, 0, low + 6))]], .7, .45)
    for u, l, e in ((-226, 10, 61), (-208, 13, 63), (-217, 22, 62), (-62, 9, 64), (-53, 18, 65)) + (() if tall else ((-470, 16, 66), (-460, 9, 67))):
        for q in range(3): p = P((u + (q % 2) * 2, 0, 2.5 - l * q / 2)); leaves_(*p, 6.6 - 1.3 * q, e * 7 + q, 1.0, 1)
    if night: b.a *= (1 - .10 * np.clip((y - 60) / (H - 60), 0, 1))[..., None]
    return np.clip(grain(b.a, .006), 0, 1), np.zeros(x.shape, F), np.clip(.15 + .75 * (y + 60) / (H + 60), 0, 1)


if __name__ == "__main__":
    scene(__file__, {"name": "Pastel Street", "added": "2026-12-28", "about": "A street corner on a stone quay, with small houses, awnings and plants, and still water.", "tags": ["pastel", "street", "houses", "plants", "water", "quay", "drawn", "day and night"]}, paint, {"tall": (390 - 142) / 780, "wide": (180 - 84) / 360}, over=1.5, jobs=2, lights=(1, 3))
