"""Paints a tiled house front under the roofs of Lisbon. Needs numpy. Then run tools/build.py.
What was checked: house fronts covered with pattern tiles from the 19th century on, tin glaze, stencil, tiles of about 14 cm, four of
them to a picture that repeats. The house and the pattern are our own."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from craft import *
from azulejo import WHITE, glaze, motif
from render import SCENE

TILE = 11.25                                                      # 14 cm, in units: 32 of them across a phone
EAVE = {"tall": -164, "wide": -78}
LIGHTS = [  # first light, day, evening, night
    dict(up="#6F8FC4", down="#F2C6B0", sun="#FFD0AC", power=0.75, sky="#B4C0E0", fill=0.50, slant=0.9, lamp=0, glass="#8FA0C4"),
    dict(up="#3E78BE", down="#8FBBE2", sun="#FFF2D8", power=1.02, sky="#C4D6F0", fill=0.42, slant=0.55, lamp=0, glass="#4E6A92"),
    dict(up="#5A5A96", down="#F0A07C", sun="#FFB27A", power=0.86, sky="#A8A0CC", fill=0.42, slant=-1.0, lamp=0.25, glass="#B08890"),
    dict(up="#070B1E", down="#141C3A", sun="#000000", power=0.0, sky="#6A82CC", fill=0.24, slant=0.0, lamp=1, glass="#FFC880")]


def paint(name, i, over):
    c = LIGHTS[i]
    w, h = SCENE[name]
    x, y = grid(w, h, over=over)
    px = 360 / min(w, h) / over
    W, H = 360 * w / min(w, h), 360 * h / min(w, h)
    top = EAVE[name]
    # ---- Sky
    t = np.clip((y + H / 2) / (top + H / 2), 0, 1)
    sky = mix(lin(c["up"]), lin(c["down"]), t ** 1.5)
    cloud = np.clip(fbm(x * 0.006 + 3, y * 0.018, 5, 11) * 1.3 - 0.05, 0, 1) * t
    sky = mix(sky, lin(c["down"]) * 1.12 + 0.01, (cloud * (0.45 if i < 3 else 0.2))[..., None])
    # ---- The wall: height, color, shine, and how much light the roof keeps away
    gx, gy = x / TILE, (y - top) / TILE
    ix, iy = np.floor(gx), np.floor(gy)
    fx, fy = gx - ix, gy - iy
    soft = px / TILE / 2
    mx, my = np.mod(gx / 2 + 0.5, 1) - 0.5, np.mod(gy / 2 + 0.5, 1) - 0.5
    rnd = lambda s: noise(ix * 13.7 + 0.5, iy * 9.1 + 0.5, s)
    blue, gold, pale = motif(mx, my, soft * 1.2, 1)
    base = lin(WHITE) * (0.92 + 0.09 * rnd(2) + 0.03 * noise(x * 0.3, y * 0.3, 3))[..., None]
    base = mix(base, base * lin("#F6E8C8"), np.clip(rnd(9) * 1.2 - 0.35, 0, 0.55))      # some came from another firing
    wall = glaze(base, ix, iy, blue, gold, pale, x * 0.5, y * 0.5)
    e = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * TILE
    grout = 1 - cover(0.17 - e, px * 1.2)
    wall = mix(wall, lin("#8E8A80"), (grout * 0.75)[..., None])
    rough = fbm(x * 0.02, y * 0.03, 4, 21)
    wall = wall * (1 - 0.13 * np.clip(rough + 0.2, 0, 1) * (0.5 + 0.5 * grout))[..., None]
    high = 0.34 * (1 - np.exp(-e / 0.30)) + 0.05 * noise(x * 0.35, y * 0.35, 4)
    high = high + (fx - 0.5) * rnd(7) * 0.22 + (fy - 0.5) * rnd(8) * 0.22           # no two lie quite flat
    shine = np.ones(x.shape, F)
    stone = lin("#DCD2BE") * (0.94 + 0.06 * fbm(x * 0.09, y * 0.09, 4, 31) + 0.03 * noise(x * 0.9, y * 0.9, 32))[..., None]
    shade = np.zeros(x.shape, F)
    glow = np.zeros(x.shape + (3,), F)

    def put(d, col, up, gloss_=0.0):
        nonlocal wall, high, shine
        k = cover(d, px * 1.3)
        wall = mix(wall, col, k[..., None])
        high = high * (1 - k) + up * k
        shine = shine * (1 - k) + gloss_ * k

    def cast(d, far, much=0.6):
        """The shadow of a thing with outline d on what is behind it."""
        nonlocal shade
        shade = np.maximum(shade, much * np.clip(0.5 - d / far, 0, 1))
    # ---- Windows
    gap = 168 if name == "tall" else 128
    n = 2 if name == "tall" else 4
    wy, ww, wh = top + (190 if name == "tall" else 138), 33, 66 if name == "tall" else 58
    for q in range(n):
        cx = (q - (n - 1) / 2) * gap
        u, v = x - cx, y - wy
        lean = c["slant"] * 5
        cast(rounded(u - lean, v - 5, ww + 10, wh + 10, 2), 5, 0.5 if c["power"] else 0.25)
        frame = rounded(u, v, ww + 9, wh + 9, 1.5)
        put(frame, stone, 2.6 * (1 - np.exp(-np.maximum(-frame, 0) / 1.1)))
        head = rounded(u, v + wh + 11.5, ww + 13, 3.6, 1.2)       # a ledge over it
        put(head, stone * 1.02, 4.0 * (1 - np.exp(-np.maximum(-head, 0) / 1.4)))
        hole = rounded(u, v, ww, wh, 0.8)
        put(hole, lin("#3A3A38"), np.full(x.shape, -1.0, F))
        # Two green doors of glass, each with four panes
        s = np.abs(u) - ww / 2
        door = np.maximum(np.abs(s) - ww / 2 + 1.0, np.abs(v) - wh + 1.0)
        green = lin("#2E5B47") * (0.93 + 0.07 * noise(u * 0.2, v * 1.4, 40))[..., None]
        put(door, green, 0.8 * (1 - np.exp(-np.maximum(-door, 0) / 0.8)), 0.35)
        pane_h = 2 * (wh - 4) / 4
        pv = np.mod(v + wh - 4, pane_h) - pane_h / 2
        pane = np.maximum(np.abs(s) - ww / 2 + 4.6, np.abs(pv) - pane_h / 2 + 1.5)
        pane = np.maximum(pane, np.abs(v) - wh + 5.4)
        k = cover(pane, px * 1.3)
        look = mix(lin(c["glass"]), lin(c["glass"]) * 0.42, np.clip((v + wh) / (2 * wh) + 0.25 * noise(u * 0.05 + q * 9, v * 0.03, 50), 0, 1))
        if c["lamp"] == 1:                                        # a curtain with a lamp behind it, in one window only a little
            fold = 0.80 + 0.20 * np.sin(u * 1.1 + 0.8 * noise(u * 0.1, v * 0.02, 51))
            much = [0.85, 0.30, 0.7, 0.16][q % 4]
            look = lin("#FFC98A") * (much * fold * (0.55 + 0.6 * np.exp(-((v - 8) / 46) ** 2)))[..., None]
        else:
            look = look + (0.10 * np.clip(0.5 + 2 * np.sin((u + v * 0.6) * 0.085 + q), 0, 1))[..., None] * lin(c["sky"])
        wall = mix(wall, look * 0, k[..., None])
        glow = glow * (1 - k[..., None]) + look * k[..., None]
        high, shine = high * (1 - k), shine * (1 - k)
        cast(np.maximum(np.maximum(hole, 0) * 9, v + wh - 9), 4, 0.55 if c["power"] else 0.3)
        # A balcony of iron
        by = wh - 9
        rail = np.minimum(np.abs(v - (by - 34)) - 1.0, np.abs(v - (by + 13)) - 0.9)
        rod = np.abs(np.mod(u + 3.2, 6.4) - 3.2) - 0.42
        curl = np.abs(np.hypot(np.mod(u + 6.4, 12.8) - 6.4, v - (by - 25)) - 4.6) - 0.38
        iron = np.minimum(rail, np.where((v > by - 34) & (v < by + 13), np.minimum(np.where(v > by - 20, rod, 9), curl), 9))
        iron = np.maximum(iron, np.abs(u) - ww - 12)
        slab = rounded(u, v - by - 16.5, ww + 17, 3.0, 1.2)
        for_shadow = np.maximum(np.roll(np.roll(iron, round(5 / px), 0), round(lean * 0.9 / px), 1), 0)
        shade = np.maximum(shade, (0.42 if c["power"] else 0) * cover(for_shadow - 0.1, 1.4))
        cast(rounded(u - lean, v - by - 25, ww + 15, 8, 2), 7, 0.6)
        put(slab, stone * 0.98, 5 * (1 - np.exp(-np.maximum(-slab, 0) / 1.4)))
        k = cover(iron, px * 1.3)
        wall = mix(wall, lin("#1C2422"), k[..., None])
        glow = glow * (1 - k[..., None])
        high, shine = high * (1 - k) + k * 6, shine * (1 - k) + 0.25 * k
    # ---- The stone foot of the house on tall ones
    foot = H / 2 - (46 if name == "tall" else 10)
    k = cover(foot - y, px * 1.3)
    wall = mix(wall, stone * 0.93, k[..., None])
    high = high * (1 - k) + k * (3 + 0.4 * noise(x * 0.12, y * 0.12, 60) - 1.6 * np.exp(-np.abs(np.mod(x, 74) - 37) / 0.8))
    shine = shine * (1 - k)
    # ---- Cornice and roof
    v = y - top
    prof = np.interp(v, [8, 10, 10.5, 15, 16, 21, 24, 27, 28, 32, 33], [9, 9, 7.6, 7.2, 5.6, 5.2, 3.6, 3.2, 2.2, 1.8, 0]).astype(F)
    k = cover(v - 33, px * 1.3)
    wall = mix(wall, stone, k[..., None])
    high, shine = high * (1 - k) + prof * k, shine * (1 - k)
    glow = glow * (1 - k[..., None])
    shade = np.maximum(shade * (1 - k), np.where(v > 33, 0.74 * (1 - step(33, 33 + (30 if abs(c["slant"]) < 0.7 else 18), v)), 0) * (1 if c["power"] else 0.55))
    r = 7.2                                                       # round clay tiles, seen from the street
    col = np.floor(x / (2 * r))
    u = x - (col + 0.5) * 2 * r
    drop = 0.7 * noise(col * 5.3, 0.5, 70)
    arch = np.hypot(u, (v - 9 - drop) * 0.95) - r * 0.98
    lip = np.maximum(arch, v - 9.5 - drop)
    clay = lin("#C4704A") * (0.86 + 0.16 * noise(col * 3.1, 2.5, 71) + 0.10 * fbm(x * 0.14, y * 0.14, 4, 72))[..., None]
    k = cover(lip, px * 1.3)
    wall = mix(wall, clay, k[..., None])
    dome = np.sqrt(np.clip(1 - (u / r) ** 2, 0, 1)) * 6 + 7
    high, shine = high * (1 - k) + dome * k, shine * (1 - k)
    hollow = np.maximum(np.hypot(u, (v - 11 - drop) * 0.95) - r * 0.70, v - 9.2 - drop)
    k = cover(hollow, px * 1.3)
    wall = mix(wall, lin("#4A2618"), k[..., None])
    solid = np.maximum(cover(lip, px * 1.3), cover(8.6 - v, px * 1.3))
    if c["power"]:                                                # the roof of the house across the street, and its chimney
        far = c["slant"] / abs(c["slant"])
        edge = y - (H * (0.36 if name == "tall" else 0.30) + far * x * 0.42)
        k = far * (x - far * W * 0.22)
        edge = np.maximum(edge, np.minimum(13 - np.abs(k), y - (H * (0.36 if name == "tall" else 0.30) + far * x * 0.42) + 30))
        shade = np.maximum(shade, 0.62 * step(-2.2, 2.2, edge) * solid * (v > 0))
    # ---- Light
    s = np.array([-0.62 * np.sign(c["slant"] or 1) * (0.5 + 0.5 * abs(c["slant"])), -0.62, 0.52], F)
    lit = relief(high, 1 / px, s, 0.62)
    soft_ = relief(high, 1 / px, (0, -0.35, 0.9), 0.5)
    a = wall * (lin(c["sky"]) * c["fill"] * (soft_ * (1 - 0.45 * shade))[..., None] + lin(c["sun"]) * (c["power"] * np.clip(lit, 0, 1.7) * (1 - shade))[..., None])
    if c["power"]:                                                # the sky in the glaze
        g = gloss(high, 1 / px, s, 26, 0.6) * shine * (1 - shade)
        a = a + (g * 0.16 * c["power"])[..., None] * lin(c["sun"])
    if c["lamp"]:                                                 # a street lamp, low on the left
        lx, ly = (-W * 0.36, H * 0.30) if name == "tall" else (-W * 0.30, H * 0.42)
        far = np.hypot(x - lx, y - ly)
        much = c["lamp"] * 0.95 / (1 + (far / 105) ** 2) ** 1.3
        ang = relief(high, 1 / px, (-0.45, 0.45, 0.6), 0.5)
        a = a + wall * lin("#FFD9A6") * (much * np.clip(ang, 0, 1.6))[..., None]
        a = a + (gloss(high, 1 / px, (-0.4, 0.4, 0.8), 40, 0.6) * shine * much * 0.10)[..., None] * lin("#FFC47C")
    a = a + glow
    a = np.where(solid[..., None] > 0, mix(sky, a, solid[..., None]), sky)
    a = a * (1 - 0.20 * np.clip(np.hypot(x / W * 2, y / H * 2) - 0.8, 0, 1))[..., None]
    a = a * (1 + np.random.RandomState(i).normal(0, 0.010, a.shape[:2])[..., None].astype(F))
    depth = 0.05 + solid * (0.45 + 0.30 * np.clip(high / 9, 0, 1))
    return film(np.maximum(a, 0) * 1.12), solid, depth


PEAK = {k: (EAVE[k] + 2.2) / 360 / SCENE[k][1] * min(SCENE[k]) + 0.5 for k in SCENE}

if __name__ == "__main__":
    scene(__file__, {"name": "Tile Street", "order": 3, "about": "A house front in Lisbon, glazed against rain and sun, and washed by both.",
                     "tags": ["portugal", "lisbon", "azulejo", "tiles", "house", "street", "windows", "balcony", "blue", "craft", "city", "day and night"]}, paint, PEAK, quality=80)
    from deepen import deepen
    deepen(pathlib.Path(__file__).resolve().parent.name)                 # the sky behind the clock
