"""Paints a jogakbo, a Korean wrapping cloth sewn from leftover ramie, hanging in front of a window. Needs numpy.
Run it after changing anything here, then tools/build.py. python3 make.py quick <folder> only draws two, to look at.
What was checked: seams are turned in and overcast, so they are double and look dark against the light; the pieces are uneven
rectangles and slanted ones, because they are what was left; ramie is undyed, or dyed with indigo, safflower, gardenia and mugwort."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import numpy as np
from craft import *
from render import SCENE

# The cloth: middle, half as wide, top and foot, in units from the middle of the picture.
PLACE = {"tall": (0, 152, -166, 262), "wide": (0, 176, -62, 150)}
CLOTH = ["#F3EAD2", "#EFE3C4", "#F6F0DF", "#E6D9B8", "#F0E6CC", "#D8E2D6", "#B9CBD6", "#7E9FBE", "#3E5F93", "#253C6B", "#F0C8B8", "#E59A8C", "#C9544E", "#F2D27A", "#E3B048", "#C4CFA6", "#8AA07A", "#C9B6CF", "#8E7BA6"]
OFTEN = [9, 8, 8, 6, 7, 5, 5, 4, 3, 1.6, 4, 2.6, 1.3, 4, 2, 4, 2, 2.4, 1.2]
LIGHTS = [  # first light, day, evening, night
    dict(sun="#FFD3B0", sky="#D8CCE6", power=1.45, low=0.62, wall="#5A4A52", glow=0.15, floor="#4A3A36", spot=(0.55, -0.1), leaf=0.55),
    dict(sun="#FFF3DA", sky="#F6F2EC", power=1.95, low=1.05, wall="#6E5C4C", glow=0.16, floor="#6E5642", spot=(0.35, -0.55), leaf=0.62),
    dict(sun="#FFB878", sky="#E8A09C", power=1.55, low=0.52, wall="#50343A", glow=0.17, floor="#4A2E28", spot=(-0.5, 0.0), leaf=0.6),
    dict(sun="#FFD9A6", sky="#5A68A8", power=1.4, low=0.24, wall="#1B1820", glow=0.075, floor="#17130F", spot=(0.0, 0.42), leaf=0.0)]


def cloth_colors(n, seed):
    """Neighbors are seldom alike, and most of it is undyed."""
    r = np.random.RandomState(seed)
    p = np.array(OFTEN) / sum(OFTEN)
    c = np.stack([lin(h) for h in CLOTH])[r.choice(len(CLOTH), n, p=p)]
    return np.clip(c * r.uniform(0.9, 1.06, (n, 1)).astype(F) * (1 + r.normal(0, 0.018, (n, 3)).astype(F)), 0, 1)


def paint(name, i, over):
    c, (mx, half, top, foot) = LIGHTS[i], PLACE[name]
    w, h = SCENE[name]
    x, y = grid(w, h, over=over)
    px = 360 / min(w, h) / over
    H = 360 * h / min(w, h)
    # The cloth hangs from a rod in a few soft folds, deeper toward its foot.
    v = (y - top) / (foot - top)
    hang = np.clip(v, 0, 1)
    fold = lambda x: 7.5 * np.sin(x * 0.043 + 0.6) * (0.35 + 0.65 * hang) + 3.4 * np.sin(x * 0.101 + 2.1 + v * 0.8) * (0.4 + hang * 0.6) + 1.6 * noise(x * 0.03, y * 0.012, 4)
    z = fold(x - mx)
    slope = np.gradient(z, axis=1) / px
    u = x - mx + 0.55 * z * 0.5
    t = y - 0.5 * z * hang - 1.4 * np.sin(x * 0.03) * hang
    q = Patchwork(u, t, 11 if name == "tall" else 5).cut(-half, top, half, foot, 34, 0.09, 0.24, 0.0)
    col = cloth_colors(len(q.pieces), 23 if name == "tall" else 31)[q.piece]
    edge = rounded(u, t - (top + foot) / 2, half, (foot - top) / 2, 1.2)
    on = cover(edge, px)
    hem = np.minimum(q.seam, np.abs(edge + 1.3))
    # Threads: each piece is laid its own way, so its weave is a little different.
    turn = (q.piece % 7 - 3) * 0.012
    th = weave(u + t * turn + q.piece * 3.7, t - u * turn + q.piece * 1.9, 1.55, 3, 1.5)
    shade = 1 + 0.05 * noise(u * 0.05, t * 0.05, 9) + 0.10 * noise((q.piece * 13 % 97).astype(F), q.piece * 0.37, 2)
    # Light behind it: a window with bars, a sun, and a twig outside.
    sx, sy = c["spot"]
    sun, sky = lin(c["sun"]), lin(c["sky"])
    far = np.hypot((x - mx) / half - sx, ((y - (top + foot) / 2) / ((foot - top) / 2) - sy) * 0.9)
    back = mix(sky * c["low"], sun * c["power"], np.exp(-far ** 2 * (0.9 if i < 3 else 1.5)))
    if i < 3:
        bar = 1 - 0.40 * np.exp(-(np.abs(np.mod(x - mx + half / 3, half * 2 / 3) - half / 3) / 5.0) ** 2) - 0
        rows = (foot - top) / 4
        bar *= 1 - 0.32 * np.exp(-(np.abs(np.mod(y - top + rows / 2, rows) - rows / 2) / 5.0) ** 2)
        twig = [(half * 0.98, top + 20), (half * 0.55, top + 62), (half * 0.12, top + 84), (-half * 0.36, top + 128)]
        twig2 = [(half * 1.0, foot - 150), (half * 0.62, foot - 128), (half * 0.3, foot - 84)]
        lv = np.maximum(leaves(x - mx, y, twig, 46, 4, 11, 0.42), leaves(x - mx, y, twig2, 38, 8, 7, 0.42))
        lv = blur(lv, 3.4 / px)
        back = back * bar[..., None] * (1 - c["leaf"] * lv)[..., None]
    # Through one layer, and through the three of a seam.
    seam = cover(np.abs(hem) - 1.7, 0.7)
    lip = np.exp(-((hem - 1.75) / 0.42) ** 2)
    thin = col ** 1.05
    many = thin * thin * 0.50 + thin * 0.10
    body = thin + (many - thin) * (seam * 0.86)[..., None]
    body = body * (1 - 0.18 * lip)[..., None]
    sewn = stitches(hem, q.along, 1.75, 2.5, 1.5, 0.62, px * 1.2, 0.8)
    lit = back * body * (th * shade)[..., None] * (1 - 0.34 * np.clip(slope * 2.3, -0.8, 1.2))[..., None]
    room = lin(c["wall"]) * 0.5
    front = col * room * (0.55 * (1 + np.clip(-slope * 2.2, -0.7, 0.9)))[..., None]
    cloth = lit + front
    cloth = cloth * (1 - 0.30 * sewn)[..., None] + (sewn * 0.16)[..., None] * (lin("#FFF6E0") * (0.35 + back.mean(-1, keepdims=True)))
    # The wall, in the shade beside so much light.
    plaster = 1 + 0.16 * fbm(x * 0.02, y * 0.02, 5, 3) + 0.035 * noise(x * 0.8, y * 0.8, 5) + 0.05 * np.maximum(fbm(x * 0.5, y * 0.03, 3, 6), 0)
    around = np.maximum(rounded(x - mx, y - (top + foot) / 2, half, (foot - top) / 2, 4), 0)
    wall = lin(c["wall"]) * plaster[..., None] * (0.62 + 0.5 * step(-H / 2, H / 2, y) * 0.4)[..., None] + sun * (c["glow"] * np.exp(-around / 26))[..., None] * plaster[..., None]
    # The floor of long boards, and the colors that fall on it.
    line = foot + (22 if name == "tall" else 18)
    deep = np.clip((y - line) / (H / 2 - line), 0, 1)
    k = 1 / (0.30 + deep * 0.9)                                  # nearer is larger
    fx, fy = (x - mx) * k, 60 * (1 / 0.30 - k)
    board = np.floor(fx / 46 + 0.5)
    gap = np.abs(np.mod(fx / 46 + 0.5, 1) - 0.5)
    wood = 1 + 0.20 * noise(board * 7.1, board * 3.3, 6) + 0.16 * fbm(fx * 0.22 + board * 9, fy * 0.018 + board * 4, 4, 8) + 0.05 * np.sin(fx * 1.3 + 4 * noise(fx * 0.05, fy * 0.02, 3) + board * 2)
    wood *= 1 - 0.55 * step(0.488, 0.5, gap)
    floor = lin(c["floor"]) * wood[..., None] * (0.55 + 0.30 * deep)[..., None]
    if i < 3:
        r2 = Patchwork(fx * 0.62 + fy * 0.10 * (-1 if sx > 0 else 1), fy * 1.6 - 150, 11 if name == "tall" else 5).cut(-half, -half, half, half, 50, 0.09, 0.24, 0.1)
        fall = cloth_colors(len(r2.pieces), 23)[r2.piece] * (1 - 0.55 * np.exp(-(r2.seam / 2.4) ** 2))[..., None]
        reach = cover(np.abs(fx * 0.62 + fy * 0.10 * (-1 if sx > 0 else 1)) - half * 0.94, 9) * np.exp(-deep * 0.7) * step(0, 0.10, deep)
        fall = np.stack([blur(fall[..., j] * reach, 2.0 / px) for j in range(3)], -1)
        floor = floor + fall * sun * (lin(c["floor"]) * 2.2 + 0.05) * wood[..., None] * c["power"] * 0.62
    else:
        floor = floor + sun * (0.10 * np.exp(-((x - mx) / 90) ** 2 - deep * 2.4))[..., None] * wood[..., None]
    board_top = cover(line - 7 - y, px) * cover(y - line, px)     # a low rail where wall and floor meet
    rail = lin(c["floor"]) * (0.8 + 0.12 * fbm(x * 0.02, y * 0.4, 4, 2))[..., None] * (1.25 - 0.8 * step(line - 7, line, y))[..., None]
    a = np.where((y < line)[..., None], wall, floor)
    a = mix(a, rail, board_top[..., None])
    # The cloth throws a soft shadow on nothing but the wall beside it.
    sh = blur(cover(rounded(x - mx - 2, y - (top + foot) / 2 - 4, half, (foot - top) / 2, 2), px), 5 / px)
    a = a * (1 - 0.45 * sh * (y < line))[..., None]
    a = mix(a, cloth, on[..., None])
    # The rod: bamboo, with loops of cloth over it.
    ry = top - 9
    r = np.abs(y - ry) / 4.6
    rod = cover(np.maximum(np.abs(y - ry) - 4.6, np.abs(x - mx) - half - 15), px)
    knot = np.exp(-(np.abs(np.mod(x - mx + 31, 83) - 41) / 1.2) ** 2)
    round_ = np.sqrt(np.clip(1 - r * r, 0, 1))
    wood2 = lin("#C79A5E") * ({0: 0.50, 1: 0.62, 2: 0.42, 3: 0.13}[i] * (0.25 + 0.95 * np.clip(round_ * 0.8 - (y - ry) / 4.6 * 0.45, 0, 1.3)) * (1 - 0.45 * knot) * (1 + 0.10 * noise(x * 0.05, y * 1.5, 7)))[..., None]
    a = mix(a, wood2, rod[..., None])
    n = 6 if name == "tall" else 7
    loops = np.zeros(x.shape, F)
    for j in range(n):
        lx = mx - half + 10 + (2 * half - 20) * j / (n - 1)
        one = cover(np.maximum(np.abs(x - lx) - 5.5, np.maximum(ry - 6.2 - y, y - top - 6)), px)
        s = np.clip((y - ry + 6) / 13, 0, 1)
        tint = lin(["#F0E6CC", "#7E9FBE", "#F3EAD2", "#E59A8C", "#EFE3C4", "#B4C79A", "#F3EAD2"][j])
        lum = {0: 0.62, 1: 0.85, 2: 0.50, 3: 0.13}[i] * (0.55 + 0.75 * np.sin(math.pi * np.clip(s, 0.02, 0.9)) ** 0.7)
        inner = 1 - 0.28 * np.exp(-((np.abs(x - lx) - 4.0) / 0.5) ** 2)
        a = mix(a, tint * (lum * inner * weave(x, y, 1.55, 2, 1))[..., None], one[..., None])
        loops = np.maximum(loops, one)
    # Light that hangs in the room.
    halo = np.stack([blur(a[..., j] * on, 26 / px) for j in range(3)], -1)
    a = a + halo * (0.10 if i < 3 else 0.12)
    a = a * (1 - 0.30 * np.clip(np.hypot(x / 360 * min(w, h) / w * 2, y / H * 1.6) - 0.55, 0, 1))[..., None]
    a = a * (1 + np.random.RandomState(i).normal(0, 0.016, a.shape[:2])[..., None].astype(F))
    before = np.maximum(np.maximum(rod, loops), on)
    depth = np.maximum(0.16 + before * 0.42, 0.16 + np.clip((y - foot - 20) / 60, 0, 1) * 0.55)
    return film(np.maximum(a, 0)), before, depth


PEAK = {k: (PLACE[k][2] - 15.5) / 360 / SCENE[k][1] * min(SCENE[k]) + 0.5 for k in SCENE}


if __name__ == "__main__":
    scene(__file__, {"name": "Scrap Light", "order": 1, "about": "A Korean wrapping cloth, sewn from what was left over, with the sun behind it.",
                     "tags": ["korea", "jogakbo", "patchwork", "ramie", "cloth", "sewing", "window", "craft", "colorful", "calm", "day and night"]}, paint, PEAK)
