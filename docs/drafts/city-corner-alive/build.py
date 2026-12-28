"""Draws the picture at rest and everything it can show, and writes live.json and shows.json for one light."""
import multiprocessing as mp
from PIL import Image
from alive import *
part = sys.argv[1]
LOOP_, FPS, DEEP = 60, 12, 0.3
NIGHT = part == "night"
FAR, NEAR, STOP, END = 38.0, 13.6, -1.2, 60.0
OX, OY = -WIDE / 2, -HIGH * 0.5                                  # counted from the middle of the window


def area_of(s):
    (a, b), _ = tram_at(s)
    pts = [spot(a + i * 2.8, j, b + k * 2.8) for i in (-1, 1) for j in (0, 3) for k in (-1, 1)] if s < 8 else [spot(a + i * 1.2, j, b + k * 2.7) for i in (-1, 1) for j in (0, 3) for k in (-1, 1)]
    x, y = zip(*pts)
    m = 8 if s < 20 else 4
    return max(0, int(min(x)) - m), min(WIDE, int(max(x)) + m), max(0, int(min(y)) - m), min(HIGH, int(max(y)) + m)


def tram_frame(q):
    s, door = q
    a = area_of(s)
    if a[1] - a[0] < 3:
        return a, None, None
    (x, z), th = tram_at(s)
    lamps = [((x + 3.4 * math.cos(th), 0.7, z + 3.4 * math.sin(th)), "#FFE6A0", 0.9)] if NIGHT else []
    p, m = shoot(part, a, lamps=lamps, tram=s, door=door)
    return a, p, m


def cat_frame(q):
    f, amp = q
    k = f * 2 * math.pi                                          # one round is two beats
    nod = math.cos(2 * k) * 0.5 + 0.5
    side = math.cos(k)
    a = CAT
    p, m = shoot(part, a, play=amp > 0, cat=the_cat(part, turn=(14 * side, 10 * nod, 9 * side), head=(0.05 * side, -0.085 * nod, 0.03 * nod), tail=(0.34 * side, 0.12 * nod, 0.0), f=amp, closed=nod > 0.6 and amp > 0.9))
    return a, p, m


x, y = spot(3.6, 6.74, -2.2)
CAT = (int(x) - 26, int(x) + 34, int(y) - 40, int(y) + 6)
x0, y0 = spot(-6.8, 10.9, -1.6)
x1, y1 = spot(-2.35, 2.7, -1.6)
HOUSE_ = (int(x0) - 1, int(x1) + 2, int(y0) - 1, int(y1) + 2)


def rest_(k):
    return shoot(part, HOUSE_, windows=k) if k else shoot(part)


def ease(f):
    return f * f * (3 - 2 * f)


def go(a, b, seconds, how=ease):
    n = round(seconds * FPS)
    return [(round(a + (b - a) * how((i + 1) / n), 3), 0.0) for i in range(n)]


def place(l):
    """Counted from the middle of the window."""
    return {**l, "at": [0.5, 0.5], "off": [round(l["off"][0] + OX * CELL, 2), round(l["off"][1] + OY * CELL, 2)]}


if __name__ == "__main__":
    t0 = time.time()
    ways = {("", "far"): go(END, FAR, 2.6), ("far", "near"): go(FAR, NEAR, 3.5), ("near", "here"): go(NEAR, STOP, 4.0) + [(STOP, d) for d in (0.0, 0.0, 0.25, 0.5, 0.75, 1.0)],
            ("here", ""): [(STOP, d) for d in (0.75, 0.5, 0.25, 0.0, 0.0)] + go(STOP, -25.0, 3.4, lambda f: f * f)}
    stand = {"far": (FAR, 0.0), "near": (NEAR, 0.0), "here": (STOP, 1.0)}
    trams = list(dict.fromkeys([*stand.values(), *(q for w in ways.values() for q in w)]))
    dance = [(i / 12, 1.0) for i in range(12)]
    swing = [(0.0, a) for a in (0.0, 0.25, 0.5, 0.75)]
    with mp.get_context("fork").Pool(4) as pool:
        r0 = pool.map_async(rest_, range(11), 1)
        r1 = pool.map_async(tram_frame, trams, 1)
        r2 = pool.map_async(cat_frame, dance + swing, 1)
        houses, trams_, cats_ = r0.get(), dict(zip(trams, r1.get())), dict(zip(dance + swing, r2.get()))
    pic, mask = houses[0]
    print("drawn", round(time.time() - t0), "s", flush=True)

    def full(a, p, m):
        P, M = pic.copy(), mask.copy()
        P[a[2]:a[3], a[0]:a[1]], M[a[2]:a[3], a[0]:a[1]] = p, m
        return P, M

    def changed(P, M):
        d = np.pad(M & (np.abs(P - pic).max(-1) > 0.045), 1).astype(int)
        few = sum(np.roll(np.roll(d, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1)) < 3
        return ((d.astype(bool) & ~few)[1:-1, 1:-1]) | (M & ~mask)

    sheet = Sheet([(pic, mask)], 90)
    rest_cat = full(*cats_[(0.0, 0.0)])
    everything = []

    def frames_of(shots, colors=60):
        """{name: (picture, mask)} to {name: colors of the dots that change}, all with one palette."""
        new = {k: changed(P, M) for k, (P, M) in shots.items()}
        own = Sheet([(P, new[k]) for k, (P, M) in shots.items() if new[k].any()], colors)
        return {k: np.where(new[k], touch.inked(own, P, M, 0.0), "") for k, (P, M) in shots.items()}

    def fading(s, a, P, M):
        """The light around the tram ends softly."""
        j, i = np.mgrid[0:HIGH, 0:WIDE] + 0.5
        e = np.minimum(np.minimum(i - a[0] if a[0] > 0 else 99, a[1] - i if a[1] < WIDE else 99), np.minimum(j - a[2], a[3] - j))
        k = np.clip(e / 7, 0, 1)[..., None]
        return pic + (P - pic) * k, M
    tram_ink = frames_of({s: fading(s, a, *full(a, p, m)) for s, (a, p, m) in trams_.items() if p is not None}, 76)
    cat_ink = frames_of({k: full(*v) for k, v in cats_.items()}, 60)
    steps = []
    for k in range(1, 11):
        P, M = full(HOUSE_, *houses[k])
        B, _ = full(HOUSE_, *houses[k - 1]) if k > 1 else (pic, mask)
        steps.append((P, (np.abs(P - B).max(-1) > 0.045)))
    own = Sheet([(P, d) for P, d in steps], 24)
    lights = [np.where(d, touch.inked(own, P, d, 0.0), "") for P, d in steps]

    def layers(ink, **more):
        return [place(l) for l in touch.dots(ink, CELL, DEEP, **more)]

    def film(inks, seconds):
        """One picture after the other, each for the same time."""
        n, out = len(inks), []
        for i, ink in enumerate(inks):
            if ink is None or not (ink != "").any():
                continue
            keys = [[0, 0]] * (i > 0) + [[round(i / n, 5), 1]] + ([[round((i + 1) / n, 5), 0], [1, 0]] if i < n - 1 else [[1, 1]])
            out += layers(ink, moves=[{"what": "alpha", "every": seconds, "phase": 0, "ease": "step", "keys": keys}])
        return out

    def way(a, b):
        w = ways[a, b]
        s = round(len(w) / FPS, 3)
        return {"from": a, "to": b, "seconds": s, "layers": film([tram_ink.get(q) for q in w], s)}

    def glint(s, big, every=3.0):
        """The lamps of the tram get a little brighter and darker."""
        (x, z), th = tram_at(s)
        out = []
        for side in (-0.5, 0.5):
            u, v = spot(x + 2.7 * math.cos(th) - side * math.sin(th), 0.86, z + 2.7 * math.sin(th) + side * math.cos(th))
            rows = [".x.", "xxx", ".x."] if big else ["x"]
            out.append(place(pixels(rows, {"x": "#FFF6D0"}, CELL, DEEP, (0, 0), (int(u) * CELL, int(v) * CELL), (0, 0) if not big else (1 / 3, 1 / 3), moves=[move("alpha", every, 0, 0.8, 0)])))
        return out
    ride = {"say": "A ride", "over": None, "off": [], "states": {
        "far": {"seconds": 3.0, "layers": layers(tram_ink[stand["far"]]) + glint(FAR, False)},
        "near": {"seconds": 3.0, "layers": layers(tram_ink[stand["near"]]) + glint(NEAR, True)},
        "here": {"seconds": 3.0, "layers": layers(tram_ink[stand["here"]]) + glint(STOP, True)[-1:]}},
        "ways": [way(*k) for k in ways]}
    charge = {"say": "The charge", "over": None, "off": [], "adds": True, "states": {str(i + 1): {"seconds": 3.0, "layers": layers(l)} for i, l in enumerate(lights)}, "ways": []}
    nx, ny = spot(2.8, 7.5, -1.8)
    NOTE_ = ["..xxx", "..x.x", "..x..", "xxx..", "xxx.."]
    def notes(s):
        ink = {"x": "#FFFFFF" if not NIGHT else "#FFE6A8"}
        return [place(touch.flies(NOTE_, ink, CELL, (int(nx) - 1) * CELL, int(ny) * CELL, [(0.05 + 1.2 * i, 0, 0), (0.45 + 1.2 * i, -4, -8), (0.8 + 1.2 * i, 1, -17), (1.15 + 1.2 * i, -3, -26)], s, fade=0.9)) for i in range(2)]
    music = {"say": "Music", "over": None, "off": "cat", "states": {"on": {"seconds": 2.4, "layers": film([cat_ink[k] for k in dance] * 2, 2.4)}},
             "ways": [{"from": "", "to": "on", "seconds": 0.4, "layers": film([cat_ink[k] for k in swing], 0.4)}, {"from": "on", "to": "", "seconds": 0.4, "layers": film([cat_ink[k] for k in swing[::-1]], 0.4)}]}
    # the same picture twice in one round is one layer with two turns
    def once(ls):
        by = {}
        for l in ls:
            k = json.dumps([l["rows"], l["colors"], l["off"]])
            if k in by:
                a, b = by[k]["moves"][0]["keys"], l["moves"][0]["keys"]
                on = lambda keys, t: [v for q, v in keys if q <= t][-1]
                ts = sorted({q for q, _ in a} | {q for q, _ in b})
                by[k]["moves"][0]["keys"] = [[t, max(on(a, t), on(b, t))] for t in ts]
            else:
                by[k] = l
        return list(by.values())
    music["states"]["on"]["layers"] = once(music["states"]["on"]["layers"]) + notes(2.4)

    # ---- the picture at rest
    base = []
    j, i = np.mgrid[0:HIGH, 0:WIDE] + 0.5
    hor = ROW0 - 6.4 * SCALE                                     # where the street would end
    ground = {"colors": ["#1F5DA8", "#2F70B8", "#7FB6E0", "#D2EAF6"], "at": [0, 0.27, 0.42, 0.56]} if not NIGHT else {"colors": ["#0A1030", "#0E173E", "#22306A", "#40508E"], "at": [0, 0.27, 0.42, 0.56]}
    if NIGHT:                                                    # stars, only below the clock and small; and a moon
        r = np.random.RandomState(5)
        for g in range(3):
            c = np.full((HIGH, WIDE), "", dtype="U7")
            for _ in range(16):
                c[int(128 + r.rand() * 70), int(r.rand() * WIDE)] = "#C8D4F8"
            c = c[:, :]
            ys = np.where((c != "").any(1))[0]
            rows = ["".join("x" if q else "." for q in c[v]) for v in range(ys[0], ys[-1] + 1)]
            for a in (0, 176):
                base.append(place(pixels([q[a:a + 176] for q in rows], {"x": "#C8D4F8"}, CELL, 0.02, (0, 0), (a * CELL, ys[0] * CELL), (0, 0), moves=[move("alpha", 6, 0.75, 0.35, 0.75, phase=round(g / 3, 3))])))
        mx, my = 252, 152
        d = np.hypot(i - mx, j - my)
        on = (d < 9.5) & (np.hypot(i - mx + 5, j - my + 3) > 8.5)
        base += [place(l) for l in touch.dots(np.where(on, "#F2E8C8", ""), CELL, 0.03)]
    far_ = "#9CC3E2" if not NIGHT else "#2A3A74"                 # the town behind
    for n in (0, 1):
        w = 13 + 5 * n
        q = np.floor(i / w + 0.4 * n)
        top = hor - 14 - 26 * chance(q, n + 2.0) + 6 * n
        on = (j > top) & (j < hor + 6)
        c = np.array(["#%02X%02X%02X" % tuple(int(255 * v) for v in np.clip(rgb8(far_) * f, 0, 1)) for f in (1.05, 0.93)])[n]
        town = np.where(on, c, "") if n == 0 else np.where(on, c, town)
        if NIGHT:
            win = on & (np.modf(i / 3)[0] < 0.4) & (np.modf(j / 4)[0] < 0.45) & (j > top + 3) & (chance(np.floor(i / 3), np.floor(j / 4), n) < 0.2)
            town = np.where(win, "#B89A68", town)
    if part == "day":                                            # a few clouds, lower than the clock, once around in a minute
        p, m = puffs(WIDE, 34, 11, *PUFF["day"], many=3)
        # softer than the white of the clock
        p = p * 0.93 + rgb8("#9CC8EA") * 0.07
        s2 = Sheet([(p, m)], 10)
        rows = s2.rows(p, m, 0.03)
        used = lambda rs: set("".join(rs)) - {"."}
        base.append({**place(pixels(rows, {k: v for k, v in s2.ink.items() if k in used(rows)}, CELL, 0.05, (0, 0), (0, 142 * CELL), (0, 0))), "_two": True})
        l = base.pop()
        l.pop("_two")
        for a in (0, 1):                                         # two halves, each narrow enough, twice
            part_ = [r[a * 176:(a + 1) * 176] for r in l["rows"]]
            for b in (0, 1):
                far = WIDE * CELL
                base.append({**l, "rows": part_, "off": [round(l["off"][0] + a * 176 * CELL - b * far, 2), l["off"][1]], "colors": {k: v for k, v in l["colors"].items() if k in used(part_)}, "moves": [move("x", LOOP_, 0, far, ease="line")]})
    street_ = np.where(mask, touch.inked(sheet, pic, mask, 0.02), town)
    low = np.where(np.arange(HIGH)[:, None] > hor + 5, np.where(street_ == "", far_, street_), street_)   # nothing is open below the horizon
    for a in (0, 176):
        for b0, b1 in ((0, 250), (250, HIGH)):
            c = np.full((HIGH, WIDE), "", dtype="U7")
            c[b0:b1, a:a + 176] = low[b0:b1, a:a + 176]
            ys, xs = np.where(c != "")
            sub = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            colors = sorted(set(sub.ravel()) - {""})
            of = {**dict(zip(colors, touch.LETTERS)), "": "."}
            base.append(place({"kind": "pixels", "cell": CELL, "depth": 0.1, "at": [0, 0], "off": [xs.min() * CELL, ys.min() * CELL], "hold": [0, 0], "colors": {of[q]: q for q in colors}, "rows": ["".join(of[q] for q in r) for r in sub]}))
    shows = {"charge": charge, "ride": ride, "music": music}
    at = len(base) - 1
    n0 = len(base)
    base += layers(cat_ink[(0.0, 0.0)])
    for s in shows.values():
        s["over"] = at
    music["over"] = len(base) - 1
    music["off"] = list(range(n0, len(base)))
    live = {"format": 1, "fps": 15, "clock": 1, "still": 0, "loop": LOOP_, "ground": ground, "layers": base}
    for name, o in (("live", live), ("shows", {"format": 1, "shows": shows})):
        f = HERE / f"out/{name}-{part}.json"
        f.write_text(json.dumps(o, separators=(",", ":"), ensure_ascii=False))
        print(name, f.stat().st_size // 1024, "KB", len(base) if name == "live" else {k: [sum(len(q["layers"]) for q in (*s["states"].values(),)), [len(w["layers"]) for w in s["ways"]], len(json.dumps(s, ensure_ascii=False)) // 1024] for k, s in shows.items()})
    print(round(time.time() - t0), "s")
