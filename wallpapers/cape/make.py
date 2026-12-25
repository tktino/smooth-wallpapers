"""Renders a lighthouse on a cape in flat shapes, from first light to night. Needs numpy. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from render import SCENE, grain, peak, save, save_depth, save_front
from smooth_live import Live
import numpy as np

HERE = pathlib.Path(__file__).parent
LOOKS = [  # first light, day, evening, night
    dict(sky=["#7C93C8", "#D9B6CC", "#FBCDB4", "#FFE6BE"], sun="#FFF1D2", cloud="#FBDCD6", far="#B8A6C6", mid="#9088B2", sea=["#C9A9BE", "#A08FB4", "#7780A8", "#54688F"], glint="#FFE3C0", rock=["#8B7490", "#6C5A7C", "#4E4465"], grass=["#8D9A86", "#6B7F78"], white="#FFEDE0", red="#D9605A", dark="#5A3F5C", lamp="#FFE9A8", beam=0.10, near="#3B3753"),
    dict(sky=["#3F9BD8", "#7CC1E8", "#BFE3EE", "#EDF6EA"], sun="#FFFBE6", cloud="#FFFFFF", far="#9CC3D6", mid="#6FA3BE", sea=["#6FC0CF", "#3E9FBB", "#2482A6", "#17688F"], glint="#E4FBF6", rock=["#C7A98A", "#A5866E", "#7F6659"], grass=["#8DBB5E", "#5F9850"], white="#FFFFFF", red="#E4483F", dark="#7A3B3A", lamp="#FFF3C0", beam=0.0, near="#3E7A4C"),
    dict(sky=["#3B3772", "#9A4C86", "#F08066", "#FFCB7E"], sun="#FFE2A0", cloud="#F59A82", far="#8C5688", mid="#6A4478", sea=["#E08672", "#A85F82", "#6E4A7E", "#473A6A"], glint="#FFD08A", rock=["#8E4F62", "#6A3C5A", "#472C4C"], grass=["#7A6A5E", "#574C58"], white="#FFD9BE", red="#C8434A", dark="#4C2444", lamp="#FFE08A", beam=0.16, near="#2E2042"),
    dict(sky=["#070E28", "#122248", "#24406C", "#47658E"], sun="#E6EEFF", cloud="#3A5480", far="#22395F", mid="#1A2E52", sea=["#2C4C78", "#1E3A64", "#152C52", "#0E2142"], glint="#BCD2F2", rock=["#3A4668", "#2A3454", "#1B2340"], grass=["#2F4A5C", "#223A4E"], white="#B9C6E4", red="#8A3850", dark="#1A1F3C", lamp="#FFE9A0", beam=0.26, near="#0A1530")]
TOP = {"tall": (0.5, 0.285), "wide": (0.31, 0.28)}
SEA = {"tall": 0.505, "wide": 0.60}


def scene(name, i):
    c, (px, py), sea = LOOKS[i], TOP[name], SEA[name]
    w, h = SCENE[name]
    wide, high = 360 * w / min(w, h), 360 * h / min(w, h)
    r = random.Random(6)
    at, hz = (px, py), (0.5, sea)
    foot = 118 if name == "tall" else 78                       # how tall the tower is
    k = foot / 118
    L = []
    if i == 3:
        L += [path("".join(rect(r.uniform(-wide / 2, wide / 2), -r.uniform(20, high * sea), s, s) for _ in range(int(wide / 2.6))), "#DDE8FF", 0, hz, alpha=a) for s, a in ((0.7, 0.6), (1.1, 0.8), (1.7, 0.9))]
    spot = [(0.84, sea - 0.045, 30), (0.80, 0.13, 24), (0.17, sea - 0.02, 34), (0.80, 0.15, 19)][i]
    L += glow(c["sun"], spot[2] * 5, 0.09, 6, 0, spot[:2], near=0.3) + [path(oval(0, 0, spot[2]), c["sun"], 0, spot[:2])]
    if i == 3:
        L += [path(oval(-6, -4, 4) + oval(5, 5, 5.5) + oval(7, -7, 2.6), "#C6D3EE", 0, spot[:2])]
    for x, y, s, a in ((-0.30, 0.12, 1.0, 0.8), (0.34, 0.235, 0.8, 0.7), (-0.42, 0.33, 0.7, 0.6), (0.10, 0.065, 0.6, 0.6)):
        y = y * sea / 0.505
        L.append(path("".join(oval(dx * s, dy * s, a_ * s) for dx, dy, a_ in ((-46, 0, 15), (-22, -11, 23), (8, -15, 27), (36, -3, 19))) + rect(-62 * s, 0, 118 * s, 15 * s), c["cloud"], 0.05, (0.5 + x, y), alpha=a * (0.5 if i == 3 else 1)))
    L += [path(hills(620, [8, 34, 18, 46, 14, 26, 6]) .replace("900", "4"), c["far"], 0.12, (0.55, sea), tile=620), path(curve([(60, 4), (100, -14), (150, -30), (200, -22), (260, -40), (330, -20), (420, 4)]) + "Z", c["mid"], 0.16, (0.45, sea))]
    L += [path(rect(-wide, 0, 2 * wide, high), c["sea"][0], 0.2, hz)]
    for q in range(1, 4):                                       # the sea in bands, each with its own waves
        y = (high * (1 - sea)) * (0.055, 0.15, 0.30)[q - 1]
        step = 26 + 22 * q
        L.append(path(f"M{n(-wide)} 0" + "".join(f"Q{n(x + step / 2)} {n(-2.2 * q)} {n(x + step)} 0" for x in range(int(-wide), int(wide), step)) + f"L{n(wide + 90)} {n(high)}L{n(-wide)} {n(high)}Z", c["sea"][q], 0.2 + 0.05 * q, hz, (0, y)))
    r = random.Random(3)
    for d, a in ((0, 0.7), (1, 0.4)):
        L.append(path("".join(rect((spot[0] - 0.5) * wide + r.gauss(0, 7 + y * 0.18) - l / 2, y, l, 1.0 + y * 0.012) for y in [2 + 3.6 * j ** 1.12 for j in range(26)] for l in [r.uniform(6, 20 + y * 0.25)]), c["glint"], 0.24, hz, alpha=a * (0.45 if i == 1 else 0.9)))
    # The cape: cliffs in three tones under a cap of grass. All of it hangs on the top of the tower.
    f = foot
    b = high * (sea - py) + 26 * k                              # where the cliff meets the water
    cliff = [(-26, f + 4), (-60, f + 12), (-84, f + 30), (-92, b * 0.80), (-112, b * 0.92), (-124, b + 6), (60, b + 16), (900, b + 40), (900, f + 26), (190, f + 20), (120, f + 6), (60, f - 2), (20, f)]
    q = lambda l: [(x * k, y) for x, y in l]
    L += [path(poly(q(cliff)), c["rock"][0], 0.5, at),
          path(poly(q([(-20, f + 18), (4, f + 40), (-6, b * 0.86), (16, b + 12), (60, b + 16), (900, b + 40), (900, f + 26), (120, f + 14), (40, f + 8)])), c["rock"][1], 0.52, at),
          path(poly(q([(74, f + 22), (92, b * 0.84), (84, b * 0.95), (110, b + 22), (900, b + 40), (900, f + 34), (170, f + 26)])), c["rock"][2], 0.54, at),
          path("".join(poly(q([(x, y), (x + 9, y + 3), (x + 5, y + 26), (x - 2, y + 22)])) for x, y in ((-66, f + 34), (-44, f + 62), (-74, b * 0.88), (22, b * 0.9), (46, f + 48), (128, b * 0.9), (160, f + 60))), c["rock"][2], 0.55, at, alpha=0.45),
          path(curve(q([(-86, f + 32), (-62, f + 10), (-26, f + 1), (20, f - 3), (62, f - 5), (120, f + 3), (190, f + 15), (900, f + 18)])) + "L" + "L".join(f"{n(x * k)} {n(y)}" for x, y in ((900, f + 40), (240, f + 34), (205, f + 24), (170, f + 34), (140, f + 20), (104, f + 26), (74, f + 14), (46, f + 22), (18, f + 12), (-14, f + 22), (-40, f + 16), (-64, f + 30))) + "Z", c["grass"][0], 0.56, at),
          path(curve(q([(60, f + 2), (120, f + 5), (190, f + 17), (900, f + 20)])) + f"L{n(900 * k)} {n(f + 30)}L{n(190 * k)} {n(f + 22)}L{n(120 * k)} {n(f + 12)}Z", c["grass"][1], 0.57, at),
          path("".join(oval(x * k, y, a * k, 4.5 * k) for x, y, a in ((-118, b + 7, 26), (-70, b + 11, 30), (-10, b + 15, 34), (50, b + 19, 36), (120, b + 26, 44))), c["glint"], 0.53, at, alpha=0.55)]
    if c["beam"]:
        for side, turn in ((-1, 5), (1, -4)):
            L.append(path(poly([(0, -3 * k), (side * 620, -74), (side * 620, 58), (0, 3 * k)]), c["lamp"], 0.3, at, (0, 19 * k), alpha=c["beam"], moves=[move("turn", 9, turn, turn)]))
            L.append(path(poly([(0, -2 * k), (side * 620, -34), (side * 620, 24), (0, 2 * k)]), c["lamp"], 0.3, at, (0, 19 * k), alpha=c["beam"], moves=[move("turn", 9, turn, turn)]))
        L += glow(c["lamp"], 40 * k, 0.12, 5, 0.6, at, (0, 19 * k))
    z = lambda l: [(x * k, y * k) for x, y in l]
    side = lambda y: 9.5 + (y - 32) * 0.085                     # the tower grows wider downward
    L.append(path(poly(z([(-side(32), 32), (side(32), 32), (side(119), 121), (-side(119), 121)])), c["white"], 0.6, at))
    for y in (48, 80):
        L.append(path(poly(z([(-side(y), y), (side(y), y), (side(y + 16), y + 16), (-side(y + 16), y + 16)])), c["red"], 0.6, at))
    L += [path(poly(z([(side(32) * 0.25, 32), (side(32), 32), (side(119), 121), (side(119) * 0.25, 121)])), c["dark"], 0.61, at, alpha=0.22),
          path(rect(-13.5 * k, 29 * k, 27 * k, 3.6 * k) + rect(-9.5 * k, 26 * k, 19 * k, 3 * k), c["dark"], 0.62, at), path(rect(-7 * k, 12 * k, 14 * k, 14 * k), c["lamp"], 0.62, at), path(rect(-7.4 * k, 12 * k, 1.4 * k, 14 * k) + rect(-0.7 * k, 12 * k, 1.4 * k, 14 * k) + rect(6 * k, 12 * k, 1.4 * k, 14 * k), c["dark"], 0.62, at),
          path(curve(z([(-10, 12), (-7, 6.5), (0, 3.2), (7, 6.5), (10, 12)])) + "Z", c["red"], 0.62, at), path(rect(-0.8 * k, 0, 1.6 * k, 4 * k), c["dark"], 0.62, at),
          path(rect(-2 * k, 68 * k, 4 * k, 6 * k) + rect(-2 * k, 101 * k, 4 * k, 6 * k), c["lamp"] if i in (0, 2, 3) else c["dark"], 0.63, at),
          path(rect(30 * k, f - 20 * k, 40 * k, 22 * k), c["white"], 0.6, at), path(rect(56 * k, f - 20 * k, 14 * k, 22 * k), c["dark"], 0.6, at, alpha=0.2), path(poly([(26 * k, f - 19 * k), (36 * k, f - 32 * k), (64 * k, f - 32 * k), (74 * k, f - 19 * k)]), c["red"], 0.61, at),
          path(rect(37 * k, f - 13 * k, 6 * k, 7 * k) + rect(47 * k, f - 13 * k, 6 * k, 7 * k), c["lamp"] if i != 1 else c["dark"], 0.62, at)]
    if i < 3:
        L.append(path("".join(curve([(x - 7 * s, y - 2 * s), (x - 3 * s, y - 4.5 * s), (x, y)]) + curve([(x, y), (x + 3 * s, y - 4.5 * s), (x + 7 * s, y - 2 * s)]) for x, y, s in ((-92, 6, 1.1), (-116, 22, 0.8), (-74, 30, 0.7), (88, -8, 0.9))), None, 0.4, at, stroke=c["dark"], width=1.3))
    # A sail, and grass right in front.
    sx, sy = (0.17, 0.66) if name == "tall" else (0.80, 0.74)
    L += [path(poly([(-15, 0), (17, 0), (12, 7), (-10, 7)]), c["dark"], 0.45, (sx, sy)), path(poly([(1, -36), (1, -3), (17, -3)]), c["white"], 0.45, (sx, sy)), path(poly([(-1, -30), (-1, -3), (-13, -3)]), c["red"], 0.45, (sx, sy)), path(rect(-20, 9, 42, 1.4) + rect(-12, 13, 28, 1.2), c["glint"], 0.45, (sx, sy), alpha=0.6)]
    r = random.Random(12)
    for t, (low, d, ink) in enumerate(((0.90, 0.85, c["rock"][2]), (0.955, 0.95, c["near"]))):
        pts = [(-wide / 2 - 20 + (wide + 40) * j / 8, r.uniform(-16, 14)) for j in range(9)]
        blades = "".join(poly([(x, 40), (x + lean, -tall), (x + 3.2, 40)]) for x, lean, tall in ((r.uniform(-wide / 2, wide / 2), r.uniform(-9, 9), r.uniform(6, 34)) for _ in range(int(wide / (3.4 - t)))))
        L += [path(curve(pts) + f"L{n(wide)} {n(high)}L{n(-wide)} {n(high)}Z", ink, d, (0.5, low)), path(blades, ink, d, (0.5, low))]
    return {"format": 1, "clock": 0.5, "ground": {"colors": c["sky"], "at": [0, sea * 0.45, sea * 0.82, sea]}, "layers": L}


about = {}
for name, size in SCENE.items():
    for i in range(4):
        live = Live(scene(name, i))
        full, front = live.draw(*size, 0), live.draw(*size, 0, True)
        # What stands before the clock is cut from the finished picture, so its soft edges fit.
        a, m = np.asarray(full.convert("RGB"), np.float32) / 255, np.asarray(front.getchannel("A"), np.float32) / 255
        a = grain(a, 0.006, i)
        save(a, HERE / f"{name}-{i}.webp", size)
        save_front(a, m, HERE / f"front-{name}-{i}.webp", size, TOP[name][1])
        if i == 1:
            col = m[:, int(size[0] * (TOP[name][0] - 0.004)):int(size[0] * (TOP[name][0] + 0.004)) + 1].max(1) > 0.5
            about[name] = [TOP[name][0], round(float(np.argmax(col)) / size[1], 4)]
            flat = scene(name, i)
            gray = lambda d: "#" + "%02X" % round(255 * d) * 3
            flat["ground"] = {"colors": ["#000000", "#000000"], "at": [0, 1]}
            flat["layers"] = [{**q, **{k: gray(q["depth"]) for k in ("fill", "stroke") if q.get(k)}, "alpha": 1} for q in flat["layers"] if q.get("alpha", 1) > 0.5 and q["depth"] >= 0.1]
            save_depth(np.asarray(Live(flat).draw(*size, 0).convert("L"), np.float32) / 255, HERE / f"depth-{name}.webp")
print("cape peak", about)
peak(__file__, about)
