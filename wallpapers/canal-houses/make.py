"""Writes live.json: A row of old gabled houses leans over a canal that mirrors them; a late rider hurries along the quay, ducks swim by. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
from rooms import *
from rooms import changed, showing
L = 24
SKY_ = fade([(0, "#FCE8C8"), (0.35, "#C8DCF0"), (1, "#7AB0E4")]) if DAY else fade([(0, "#5A5AA0"), (0.4, "#2A3280"), (1, "#10164A")])
LIGHT = dict(sun=(-0.55, 0.50, 0.66), warm="#FFEAC4" if DAY else "#98A4F0", bright=1.12 if DAY else 0.46, cool="#98B4E8" if DAY else "#4A58B0", dim=0.66)
def takes_turns(every, n, q, phase=0.0):
    """Picture q of n shows in its part of the time."""
    k = [(0, 1), (1 / n, 0), (1, 0)] if q == 0 else [(0, 0), (1 - 1 / n, 1), (1, 1)] if q == n - 1 else [(0, 0), (q / n, 1), ((q + 1) / n, 0), (1, 0)]
    return move("alpha", every, *k, phase=phase, ease="step")


def played(every, order, q):
    """Picture q shows whenever it comes in the list `order`, which fills the whole time."""
    ks, last = [], None
    for i, w in enumerate(order):
        on = 1 if w == q else 0
        if on != last:
            ks.append((round(i / len(order), 4), on))
            last = on
    return move("alpha", every, *ks, (1, last), ease="step")


def common(rows):
    """What several pictures share, and what is left of each."""
    same = ["".join(c[0] if len(set(c)) == 1 else "." for c in zip(*r)) for r in zip(*rows)]
    return same, [["".join("." if s != "." else c for c, s in zip(a, b)) for a, b in zip(r, same)] for r in rows]

AT = (0.5, 0.64)
shot = Shot(AT, (0, 2.4, 26), 0, 20.5, 162, 170, wide=486)
C = shot.cell
r_ = np.random.RandomState(5)
WALLS = ["#8A3E34", "#2E5A78", "#D8A048", "#5A3A44", "#4A8468", "#C8704A", "#34406A", "#A8483E", "#E0C898", "#3E6A5A", "#9A5A3A", "#6A7A98", "#B88A5A"]
HOUSE = []
x = -14.6
for i in range(14):
    w = r_.uniform(1.85, 2.45)
    HOUSE.append((x + w / 2, w / 2, r_.uniform(4.5, 6.0), i % 4, WALLS[i % 13], r_.uniform(-1.5, 1.5), i))
    x += w + 0.02
WALLM, STONE, ROOFM, QUAY, LAMPM, GLOWM, TREEM, TRUNK, BOAT, BOATT, DOORM = range(11)


def gable(X, y, hw, h, kind):
    """The outline of a house front; below 0 inside."""
    d = np.maximum(np.abs(X) - hw, y - h)
    t = y - h
    ax = np.abs(X)
    if kind == 0:                                                # steps
        s = np.floor(np.clip(t, 0, 9) / 0.30) * 0.23
        g = np.maximum(ax - hw + 0.02 + s, t - 0.30 * 4 + 0.02)
    elif kind == 1:                                              # a neck with a round top
        g = np.minimum(np.maximum(ax - hw * 0.46, t - 1.15), np.maximum(np.hypot(X / (hw * 0.46), (t - 1.15) / 0.28) * 0.4 - 0.4, -9))
        g = np.minimum(g, np.maximum(-np.minimum(np.hypot(ax - hw, t - 0.62) - 0.56, 9), np.maximum(ax - hw + 0.02, t - 0.62)))
    elif kind == 2:                                              # a bell
        g = ax - hw * (0.30 + 0.70 / (1 + np.exp((t - 0.50) * 6.5)))
        g = np.maximum(g * 0.6, t - 1.35 + ax * ax * 0.9)
    else:                                                        # a plain cornice with a small front on it
        g = np.minimum(np.maximum(ax - hw - 0.05, t - 0.22), np.maximum(ax * 0.55 + t - 0.78, -9) * 0.85)
    return np.minimum(d, np.maximum(g, -t - 0.1))


def parts(x, y, z):
    a = s = r = None
    for (u, hw, h, kind, c, lean, i) in HOUSE:
        k = math.tan(math.radians(lean))
        X = x - u - k * np.clip(y, 0, 9) * 0.55
        e = gable(X, y, hw - 0.01, h, kind)
        b = np.maximum(e, np.maximum(z + 0.02 * (i % 3), -z - 0.7)) * 0.8
        f = np.maximum(np.maximum(np.abs(e + 0.03) - 0.055, h - y - 0.02), np.abs(z - 0.05) - 0.08) * 0.8      # the white edge of the gable
        st = np.maximum(np.maximum(np.abs(X) - hw + 0.05, np.abs(y - 1.50) - 0.05), np.abs(z - 0.03) - 0.08)
        q = np.maximum(np.maximum(np.abs(X) * 0.80 + (y - h - 1.0) * 0.62, -y + h - 0.1), np.maximum(z + 0.7, -z - 3.4))
        a = b if a is None else np.minimum(a, b)
        f = np.minimum(f, st)
        f = np.minimum(f, box(X, y - 0.10, z - 0.25, 0.34, 0.10, 0.25))                                      # the steps to the door
        s = f if s is None else np.minimum(s, f)
        r = q if r is None else np.minimum(r, q)
        if i % 2:                                                # the beam for the hoist
            s = np.minimum(s, box(X, y - h - 0.80, z - 0.28, 0.04, 0.05, 0.32))
    yield a, WALLM
    yield s, STONE
    yield r, ROOFM
    yield np.minimum(box(x, y + 0.62, z - 0.9, 24, 0.62, 2.2, 0.02), box(x, y - 0.03, z - 3.02, 24, 0.05, 0.12)), QUAY
    p = g = None
    for u in (-9.6, -4.75, 1.15, 7.0, 12.4):
        X, Z = x - u, z - 2.7
        q = np.hypot(X, Z)
        e = np.minimum(np.maximum(q - 0.045 - 0.05 * np.exp(-np.clip(y, 0, 9) * 4), np.abs(y - 1.05) - 1.05), np.maximum(q - 0.17 + (y - 2.52) * 0.9, np.abs(y - 2.58) - 0.10))
        e = np.minimum(e, np.maximum(np.abs(np.maximum(np.abs(X), np.abs(Z)) - 0.095 - (y - 2.1) * 0.12) - 0.012, np.abs(y - 2.30) - 0.20))
        p = e if p is None else np.minimum(p, e)
        e = np.maximum(q - 0.085, np.abs(y - 2.30) - 0.16)
        g = e if g is None else np.minimum(g, e)
    for u in (-11.8, -7.2, -1.9, 3.6, 9.9):                      # posts for boats
        p = np.minimum(p, np.maximum(np.hypot(x - u, z - 2.85) - 0.07, np.abs(y - 0.22) - 0.24))
    yield p, LAMPM
    yield g, GLOWM
    d = t = None
    for u, h, k in ((-6.9, 2.5, 1.0), (4.45, 2.3, 0.9), (10.4, 2.6, 1.0)):
        q = stick(x, y, z, (u, 0, 2.2), (u + 0.1, h, 2.2), 0.09, 0.05)
        t = q if t is None else np.minimum(t, q)
        for j in range(9):
            e_ = 1 - 2 * (j + 0.5) / 9
            rr = math.sqrt(1 - e_ * e_) * 0.62 * k
            e = ball(x - u - 0.1 - rr * math.cos(j * 2.4), y - h - 0.35 - e_ * 0.7 * k, z - 2.2 - rr * math.sin(j * 2.4), 0.42 * k)
            d = e if d is None else np.minimum(d, e)
    yield (d + 0.05 * np.sin(x * 13) * np.sin(y * 13) * np.sin(z * 13)) * 0.8, TREEM
    yield t, TRUNK
    # a boat at the quay
    X, Z = x + 1.2, z - 4.35
    w = 0.62 * np.sqrt(np.clip(1 - (X / 2.35) ** 4, 0.001, 1))
    hull = np.maximum(np.maximum(np.abs(Z) - w * (0.80 + 0.2 * np.clip((y + 1.25) / 0.5, 0, 1)), np.abs(y + 1.02) - 0.26 - 0.05 * (X / 2.35) ** 2), np.abs(X) - 2.35)
    yield np.maximum(hull, -np.maximum(np.maximum(np.abs(Z) - w + 0.09, -0.92 - y), np.abs(X) - 2.0)) * 0.7, BOAT
    yield np.maximum(np.maximum(np.abs(X + 0.7) - 0.75, np.abs(Z) - 0.42), np.abs(y + 0.62) - 0.24 + 0.10 * (Z / 0.42) ** 2) - 0.02, BOATT


def windows_(x, y):
    """For each place on the fronts: which house, its x on it, what is there (0 wall, 1 frame, 2 glass, 3 door), and a number of the window."""
    H = np.full(x.shape, -1)
    X = np.zeros_like(x)
    what = np.zeros(x.shape, int)
    num = np.zeros_like(x)
    for (u, hw, h, kind, c, lean, i) in HOUSE:
        k = math.tan(math.radians(lean))
        q = x - u - k * np.clip(y, 0, 9) * 0.55
        m = np.abs(q) < hw + 0.01
        H[m], X[m] = i, q[m]
        n = 3 if hw > 1.02 else 2
        step_ = 2 * hw * 0.86 / n
        col = np.clip(np.floor((q + hw * 0.86) / step_), 0, n - 1)
        cx = -hw * 0.86 + (col + 0.5) * step_
        fl = np.floor((y - 1.62) / 1.05)
        cy = 1.62 + fl * 1.05 + 0.50
        hh = 0.36 - 0.03 * np.clip(fl, 0, 4)
        a, b = np.abs(q - cx), np.abs(y - cy)
        inside = m & (fl >= 0) & (cy + hh < h - 0.02) & (a < step_ * 0.36) & (b < hh)
        glass = inside & (a < step_ * 0.36 - 0.045) & (b < hh - 0.045) & (a > 0.018) & (np.abs(y - cy - hh * 0.15) > 0.018)
        # the lower floor: a door and a high window on each side
        side = 1 if i % 2 else -1
        dq = q - side * hw * 0.52
        door = m & (np.abs(dq) < 0.25) & (y > 0.2) & (y < 1.18)
        fan = m & (np.abs(dq) < 0.25) & (y >= 1.18) & (y < 1.36)
        wq = q + side * hw * 0.32
        low = m & (np.abs(wq) < hw * 0.46) & (y > 0.42) & (y < 1.32)
        lowg = low & (np.abs(wq) < hw * 0.46 - 0.05) & (y > 0.47) & (y < 1.27) & (np.abs(np.modf(np.abs(wq / (hw * 0.30)) + 0.5)[0] - 0.5) < 0.44) & (np.abs(y - 1.0) > 0.02)
        # the little hatch in the gable
        hat = m & (np.hypot(q, (y - h - 0.38)) < 0.20)
        hatg = m & (np.hypot(q, (y - h - 0.38)) < 0.14)
        fr = inside | low | hat | (m & (np.abs(dq) < 0.31) & (y > 0.2) & (y < 1.42))
        what[fr] = 1
        what[glass | lowg | fan | hatg] = 2
        what[door] = 3
        num[inside] = (i * 31 + fl * 7 + col)[inside] + 1.0
        num[low] = i * 31 + 25
        num[fan] = i * 31 + 25
    return H, X, what, num


def build(s):
    more = s.get("on", 0)
    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#8A3E34", "#F4ECDC", "#6A4038", "#8A6A5C", "#1E2A2E", "#FFE8A8", "#5E9A48", "#5A4030", "#24506A", "#E8D8B8", "#2A4A3A")])[m].copy()
        emit = np.zeros_like(base)
        gloss = np.full(len(p), 0.05, F)
        w = (m == WALLM)
        H, X, what, num = windows_(x, y)
        cs = np.stack([rgb(q[4]) for q in HOUSE])
        row = np.floor(y / 0.085)
        br = (np.modf(np.abs(y / 0.085))[0] < 0.16) | (np.modf(np.abs(x / 0.21 + 0.5 * (row % 2)) + 40)[0] < 0.07)
        c = cs[np.clip(H, 0, 13)] * (0.82 + 0.30 * chance(np.floor(x / 0.21 + 0.5 * (row % 2)), row) * 0.6 + 0.16 * rough(x * 1.5, y * 1.5, 0.0, 3))[:, None]
        c = np.where(br[:, None], c * 0.80, c)
        c = np.where((y < 0.40)[:, None], rgb("#8A8890") * (0.85 + 0.2 * rough(x * 5, y * 5, 0.0, 2))[:, None], c)
        fr = w & (n[:, 2] > 0.5)
        base = np.where(w[:, None], c, base)
        base = np.where((fr & (what == 1))[:, None], rgb("#F8F0E0"), base)
        g = fr & (what == 2)
        k = chance(num, 3.0)
        lit = (k < (0.16 if DAY else 0.50)) | ((k > 0.90) & (more == 1))
        sky_ = mix(rgb("#4A6A88"), rgb("#B8D8F0"), np.clip(rough(x * 1.2 + num, y * 1.6, 0.0, 2) * 1.8 - 0.4, 0, 1)) if DAY else np.broadcast_to(rgb("#1E2A58"), base.shape)
        base = np.where(g[:, None], np.where(lit[:, None], rgb("#F8C870"), sky_), base)
        cur = g & (np.abs(np.modf(np.abs(X * 1.7))[0] - 0.5) > 0.40)
        base = np.where(cur[:, None], rgb("#FFF4DC"), base)
        emit = np.where((g & lit)[:, None], rgb("#FFC868") * (0.30 if DAY else 0.95) * np.where(cur, 0.7, 1.0)[:, None], emit)
        gloss = np.where(g, 0.6, gloss)
        dc = np.stack([rgb(q) for q in ("#1E4A3A", "#8A2A2A", "#1E3058", "#2A2A30")])[np.clip(H, 0, 13) % 4]
        pan = (np.abs(np.modf(np.abs(y * 2.2))[0] - 0.5) > 0.42)
        base = np.where((fr & (what == 3))[:, None], np.where(pan[:, None], dc * 0.6, dc), base)
        t = m == ROOFM
        base = np.where(t[:, None], base * np.where(np.modf(np.abs(y * 5.5))[0] < 0.25, 0.7, 1.05)[:, None], base)
        t = m == QUAY
        q = blocks_(x, y)
        cob = (np.hypot(np.modf(np.abs(x / 0.16 + 0.5 * (np.floor(z / 0.13) % 2)) + 60)[0] - 0.5, np.modf(np.abs(z / 0.13) + 60)[0] - 0.5) > 0.47)
        base = np.where(t[:, None], np.where((n[:, 1] > 0.5)[:, None], np.where((z > 2.88)[:, None], rgb("#C8BCAC"), np.where(cob[:, None], rgb("#6A5A58"), rgb("#A08A80") * (0.85 + 0.3 * chance(np.floor(x / 0.16), np.floor(z / 0.13)))[:, None])), q), base)
        wetl = t & (y < -0.85)
        base = np.where(wetl[:, None], base * 0.55 + rgb("#2A5A3A") * 0.18, base)
        t = m == GLOWM
        emit = np.where(t[:, None], rgb("#FFE8A8") * (0.25 if DAY else 1.2), emit)
        t = (m == TREEM) | (m == TRUNK)
        base = np.where(t[:, None], base * (0.6 + 0.8 * rough(x * 6, y * 6, z * 6, 3))[:, None], base)
        t = (m == BOAT) & (y > -0.84)
        base = np.where(t[:, None], rgb("#F0E4CC"), np.where(((m == BOAT) & (np.abs(y + 1.0) < 0.05))[:, None], rgb("#D86A3A"), base))
        t = (m == BOATT) & (np.abs(y + 0.62) < 0.11) & (np.abs(np.modf(np.abs((x + 1.9) / 0.5) + 0.0)[0] - 0.5) < 0.32) & (n[:, 1] < 0.5)
        base = np.where(t[:, None], rgb("#3A5A78"), base)
        return dict(base=base, emit=emit, gloss=gloss, thin=np.where(m == TREEM, 0.3, 0))
    lamps = [] if DAY else [((u, 2.3, 3.0), "#FFC878", 1.0) for u in (-4.75, 1.15, 7.0)]
    return Scene(parts, surface, [((-15, -1.4, -3.5), (15, 7.9, 5.3))], SKY_, water=-1.05, ripple=0.8, deep="#1E4A58" if DAY else "#0E1A48", lamps=lamps, **LIGHT)


def blocks_(x, y):
    r = np.floor(y / 0.19)
    u = x / 0.42 + 0.5 * (r % 2)
    e = (np.modf(np.abs(y / 0.19) + 20)[0] < 0.12) | (np.modf(np.abs(u) + 50)[0] < 0.05)
    c = mix(rgb("#7A4A40"), rgb("#A87060"), chance(np.floor(u), r))
    return np.where(e[:, None], c * 0.6, c)


pic, cover, wet = shot.take(build({}), None)
yy, xx = np.mgrid[0:pic.shape[0], 0:pic.shape[1]].astype(F)
mask = cover > 0.5
MORE = changed(shot, build(dict(on=1)), pic, mask & (wet < 0.5))
MORE = (MORE[0], MORE[1])


# ---- the one who is late: upright on an old bicycle, scarf in the wind
SKINM, COAT, PANTS, SHOEM, BIKE, SCARF, HAIRM, BAG = range(8)
WH, WX = 0.34, 0.56
def rider(k):
    t = -math.pi * k / 2
    hip, sh, hand = (-0.22, 1.00), (-0.08, 1.52), (0.38, 1.10)
    def sticks(x, y, z):
        d = {}
        def add(m, a, b, r1, r2):
            e = stick(x, y, z, a, b, r1, r2)
            d[m] = e if m not in d else np.minimum(d[m], e)
        for ph, s in ((t, 0.09), (t + math.pi, -0.09)):
            f = (0.02 + 0.17 * math.cos(ph), 0.36 + 0.17 * math.sin(ph))
            v = np.subtract(f, hip)
            l = np.linalg.norm(v)
            h = math.sqrt(max(0.004, 0.40 ** 2 - (l / 2) ** 2))
            q = np.add(hip, v / 2) + np.array((-v[1], v[0])) / l * h
            add(PANTS, (*hip, s), (*q, s), 0.095, 0.075); add(PANTS, (*q, s), (*f, s), 0.070, 0.050)
            add(SHOEM, (f[0] - 0.06, f[1] - 0.04, s), (f[0] + 0.13, f[1] - 0.05, s), 0.055, 0.045)
            e = (0.10, 1.18)
            add(COAT, (sh[0], sh[1] - 0.06, s * 1.9), (*e, s * 2.0), 0.070, 0.060); add(COAT, (*e, s * 2.0), (*hand, s * 2.2), 0.058, 0.045)
            add(SKINM, (*hand, s * 2.2), (hand[0] + 0.05, hand[1], s * 2.2), 0.045, 0.045)
        add(COAT, (*hip, 0), (*sh, 0), 0.170, 0.150); add(COAT, (-0.24, 1.02, 0), (-0.34, 0.86, 0), 0.13, 0.10)
        add(SKINM, (-0.07, 1.58, 0), (-0.05, 1.72, 0), 0.055, 0.055)
        for a, b in (((-WX, WH), (0.02, 0.36)), ((-WX, WH), (-0.24, 0.84)), ((0.02, 0.36), (-0.25, 0.92)), ((0.02, 0.36), (0.40, 0.76)), ((-0.18, 0.62), (0.40, 0.88)), ((0.37, 1.04), (WX, WH)), ((0.37, 1.04), (0.28, 1.10))):
            add(BIKE, (*a, 0), (*b, 0), 0.026, 0.026)
        add(BIKE, (0.28, 1.10, -0.2), (0.28, 1.10, 0.2), 0.025, 0.025); add(BIKE, (-0.36, 0.95, 0), (-0.12, 0.95, 0), 0.05, 0.03)
        add(BIKE, (-0.80, 0.74, 0), (-0.28, 0.74, 0), 0.02, 0.02)
        return d
    def q(x, y, z):
        d = sticks(x, y, z)
        d[SKINM] = np.minimum(d[SKINM], ball(x + 0.03, y - 1.83, z, 0.13, 0.155, 0.12))
        for m, e in d.items():
            yield e, m
        yield np.maximum(ball(x + 0.06, y - 1.87, z, 0.165, 0.170, 0.150), np.minimum(0.06 + x, 9) * 0 + np.maximum(x - 0.05, 0) * 1.0 + (1.84 - y) * (x > 0.02)), HAIRM
        w = 0.05 * math.sin(k * math.pi / 2)
        yield np.min([np.maximum(np.hypot(x + 0.07, z) - 0.11, np.abs(y - 1.62) - 0.05) - 0.03, stick(x, y, z, (-0.16, 1.62, 0), (-0.42, 1.62 + w, 0.03), 0.055), stick(x, y, z, (-0.42, 1.62 + w, 0.03), (-0.72, 1.60 - w, 0.0), 0.055, 0.045)], 0), SCARF
        yield box(x + 0.56, y - 0.90, z, 0.18, 0.14, 0.12, 0.04), BAG
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(v) for v in ("#E0A078", "#2E5AA0", "#4A4A58", "#6A3A24", "#22262E", "#E84A3A", "#5A3220", "#A8683A")])[m].copy()
        base = np.where(((m == SCARF) & (np.modf(np.abs(x * 6))[0] < 0.35))[:, None], rgb("#FFF0D8"), base)
        return dict(base=base, gloss=np.where(m == BIKE, 0.5, 0.05))
    s_ = Shot(AT, (0, 1.0, 20), 0, 25, 52, 2, wide=54)
    a, b, _ = s_.take(Scene(q, f, [((-0.9, 0.1, -0.32), (0.75, 2.08, 0.32))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * (1.0 if DAY else 1.7)}), None, 4)
    return a, b > 0.5, s_.hold


RD = [rider(k) for k in range(4)]
def wheel():
    r = WH * 25
    w = 2 * round(r) + 4
    yy, xx = (np.mgrid[0:w * 4, 0:w * 4].astype(F) + 0.5) / 4 - w / 2
    q, a = np.hypot(xx, yy), np.arctan2(yy, xx)
    tire = np.abs(q - r + 0.9) < 0.95
    sp_ = (np.abs(np.modf(np.abs(a / 6.28319 * 6 + 24))[0] - 0.5) * 6.28319 / 6 * q < 0.42) & (q < r - 1) | (q < 1.4)
    c = np.zeros((*q.shape, 3), F)
    c[sp_], c[tire] = rgb("#C8CCD8"), rgb("#22222A")
    on = sp_ | tire
    m = on.reshape(w, 4, w, 4).mean((1, 3))
    return np.clip((c * on[..., None]).reshape(w, 4, w, 4, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None], 0, 1) ** (1 / 2.2), m > 0.42


def duck(flip):
    def q(x, y, z):
        yield np.minimum(ball(x, y - 0.06, z, 0.30, 0.15, 0.17), stick(x, y, z, (-0.22, 0.10, 0), (-0.36, 0.20, 0), 0.07, 0.02)), 0
        yield np.minimum(ball(x - 0.27, y - 0.34, z, 0.11, 0.10, 0.09), stick(x, y, z, (0.20, 0.10, 0), (0.26, 0.30, 0), 0.075, 0.06)), 1
        yield ball(x - 0.41, y - 0.32, z, 0.075, 0.025, 0.045), 2
        yield ball(x + 0.04, y - 0.12, np.abs(z) - 0.12, 0.20, 0.09, 0.06), 3
    s_ = Shot(AT, (0, 1.2, 16), 0, 30, 16, 2, wide=30)
    a, b, _ = s_.take(Scene(q, lambda p, n, m: dict(base=np.where(((m == 1) & (np.abs(p[:, 1] - 0.20) < 0.025))[:, None], rgb("#FFFFFF"), np.stack([rgb(v) for v in ("#B8A898", "#1E6A48", "#F0B030", "#8A6A54")])[m])), [((-0.4, -0.02, -0.2), (0.5, 0.47, 0.2))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * (1.0 if DAY else 1.5)}), None, 4)
    return (a[:, ::-1], b[:, ::-1] > 0.5) if flip else (a, b > 0.5)


WL, DK = wheel(), [duck(0), duck(1)]
sheet = Sheet([(pic, mask), MORE], 88)
toys = Sheet([*[q[:2] for q in RD], WL, *DK], 40)
if not DAY:
    pass
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
rows = sheet.rows(pic, mask)
first = int(np.where((wet > 0.5).mean(1) > 0.5)[0].min())
layers = [] if DAY else [*stars(50, 6, 0.36)]
if DAY:
    clo, cm = puffs(300, 60, 6, "#FFFFFF", "#F4F0F0", "#D0D8E8", many=3)
    cs_ = Sheet([(clo, cm)], 12)
    kit.OWN.update(cs_.ink.values())
    layers += [dict(q_, moves=[move("x", 24, -9, 9, -9)]) for q_ in cs_.cut(cs_.rows(clo, cm), 2.2, 0.05, AT, (0, -268))]
layers += shot.cut(sheet, [r if i <= first else "." * shot.wide for i, r in enumerate(rows)], 0.3)
layers += shot.water(sheet, rows, first, (9, 20, 34, 52, 76, 106), sway=0.5)
layers += showing(shot, sheet, MORE, 24, (0, 0), (0.30, 1), (0.85, 0), (1, 0), depth=0.32)
# he comes by twice in 24 s, once in each direction of the clock hands: always from the left, always late
x0, yq = shot.spot(0, 0, 1.75)
ride = [move("x", 12, -470, 470, phase=0.40, ease="line")]
cc = C
for s in (-1, 1):
    layers.append(lone(toys.rows(*WL), toys.ink, cc, 0.45, AT, (round(s * WX * 25 * cc, 1), round(yq - WH * 25 * cc, 1)), (0.5, 0.5), moves=[*ride, move("turn", 1, 0, 360, ease="line")]))
G4 = [toys.rows(*q[:2]) for q in RD]
same, rest = common(G4)
layers.append(lone(same, toys.ink, cc, 0.45, AT, (0, round(yq, 1)), RD[0][2], moves=ride))
for q in range(4):
    layers.append(lone(rest[q], toys.ink, cc, 0.45, AT, (0, round(yq, 1)), RD[0][2], moves=[*ride, takes_turns(1, 4, q)]))
# ducks, and light that glides on the water
for i, (z, ph, w) in enumerate(((6.4, 0.0, 1.0), (7.0, 0.05, 0.75), (7.3, 0.085, 0.75))):
    a, b = shot.spot(0, -1.05, z)
    k = C * w * 1.05
    kit.OWN.add("#D8F0F8" if DAY else "#5A6AB8")
    wave = [move("x", 24, 460, -460, phase=(ph * 0.56 + 0.40) % 1, ease="line")]
    layers.append(pixels(["..xxxxxxxxxxxxxxxxxx..", "xx......................xx"[:22]], {"x": "#D8F0F8" if DAY else "#5A6AB8"}, k, 0.42, AT, (8, round(b + 2, 1)), alpha=0.6, moves=[*wave, move("scale", 2, 0.92, 1.08, 0.92)]))
    layers.append(lone(toys.rows(*DK[1]), toys.ink, k, 0.43, AT, (0, round(b, 1)), (0.5, 16 / 18), moves=[*wave, move("y", 2, 0, -1.5, 0, phase=i * 0.3)]))
kit.OWN.add("#FFF8E0" if DAY else "#A8B0F0")
r2 = np.random.RandomState(3)
for i in range(12):
    w = int(r2.randint(5, 14))
    layers.append(pixels(["x" * w], {"x": "#FFF8E0" if DAY else "#A8B0F0"}, C, 0.41, AT, (round(r2.uniform(-200, 200), 1), round(60 + 200 * r2.rand(), 1)), moves=[move("alpha", 6, 0, 0.55, 0, phase=round(r2.rand(), 2)), move("x", 6, -5, 5, -5, phase=round(r2.rand(), 2))]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#6AA4DC", "#98C4EC", "#C8DCF0", "#FCE8C8"] if DAY else ["#0E1444", "#1C2468", "#323C88", "#5A5AA0"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.30, 0.48, 0.62], L, still=1.4)
