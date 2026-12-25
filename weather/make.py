"""Writes the weather for all living places: six kinds in four parts of the day. Run it after changing anything here, then tools/build.py."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import numpy as np
from kit import *
from paint import *
from world import *

HERE = pathlib.Path(__file__).resolve().parent
CELL = 5 / 3
# light side, body and shade of clouds
FAIR = {"dawn": ("#FFE6D2", "#F3BFC0", "#A89AC8"), "day": ("#FFFFFF", "#D3E3F3", "#8FB0D6"), "dusk": ("#FFD0A0", "#E88A8E", "#7E5C9C"), "night": ("#7486BC", "#3E4E88", "#1E2A5C")}
GRAY = {"dawn": ("#D9C4C4", "#A79DAE", "#756F8A"), "day": ("#D3DAE2", "#A3AEBC", "#75808F"), "dusk": ("#C49A98", "#836C88", "#50476C"), "night": ("#46527A", "#28325A", "#141B3A")}
DARK = {"dawn": ("#9A8E9E", "#686279", "#403D56"), "day": ("#8D98A8", "#5C6779", "#384152"), "dusk": ("#8E6A80", "#4E4262", "#2B2644"), "night": ("#333D62", "#1A2142", "#0B1028")}
OVER = {"cloudy": {"dawn": ("#A99FB0", "#C9B0B2", "#DCC0B4"), "day": ("#8696A8", "#A6B4C2", "#C6D0D8"), "dusk": ("#4E4668", "#84688A", "#C08A88"), "night": ("#0E1430", "#1A2348", "#2A3560")},
        "rain": {"dawn": ("#6E6A80", "#8C8494", "#A79C9E"), "day": ("#5E6B7C", "#7C8999", "#9CA8B2"), "dusk": ("#393450", "#5E5070", "#8A6C7C"), "night": ("#0A0F26", "#131A38", "#202A4C")},
        "storm": {"dawn": ("#4C4A60", "#625D72", "#7E7680"), "day": ("#3C4656", "#545F70", "#727D88"), "dusk": ("#282440", "#423A58", "#644F66"), "night": ("#070A1C", "#0E142C", "#1A2240")},
        "snow": {"dawn": ("#9FA0B8", "#C0B8C8", "#DACCD0"), "day": ("#8F9FB2", "#B2BFCD", "#D4DCE4"), "dusk": ("#5A5478", "#8C7696", "#B895A0"), "night": ("#141B3A", "#242F58", "#3A4872")},
        "fog": {"dawn": ("#B0A8B8", "#CCBEC4", "#DCCCCA"), "day": ("#9FADB8", "#BAC6CE", "#D0D9DE"), "dusk": ("#6C6484", "#94809A", "#B498A0"), "night": ("#161D3A", "#28325A", "#3A466E")}}
# a thin veil over the place: less sun, less color
VEIL = {"cloudy": 0.16, "rain": 0.28, "storm": 0.38, "snow": 0.16, "fog": 0.24}


def bank(kind, colors, high, cell, y, drift, seed, depth, alpha=1.0, wide=250, **how):
    """One row of clouds that goes once around in the whole loop. y: its lower edge, as a share of the screen."""
    pic, mask = clouds(wide, high, seed, *colors, **how)
    sheet = Sheet([(pic, mask)], 26)
    rows = sheet.rows(pic, mask, 0.05)
    # Above and below there is nothing: one row, repeated from left to right only, so the sprite is laid out twice as wide by hand
    rows = [r + r[:1] for r in rows]                              # one pixel over the next piece: no line between them
    span = wide * cell
    out = []
    for k in range(-1, 2):
        out.append(pixels(rows, {a: b for a, b in sheet.ink.items() if a in set("".join(rows))}, cell, depth, (0.5, y), (round((k - 0.5) * span, 3), 0), (0, 1), alpha=alpha, moves=[move("x", LOOP, *((-span / 2, span / 2) if drift > 0 else (span / 2, -span / 2)), ease="line")]))
    return out


def dots(grid, cell, hold=(0.5, 1)):
    """The pixels of one letter as small squares in a path: much shorter where most of the picture is empty."""
    w, h, out = len(grid[0]), len(grid), {}
    for x in range(w):
        y = 0
        while y < h:
            ch = grid[y][x]
            e = y
            while e < h and grid[e][x] == ch:
                e += 1
            if ch != ".":
                a, b = x * cell - w * cell * hold[0], y * cell - h * cell * hold[1]
                out.setdefault(ch, []).append(f"M{a:.1f} {b:.1f}H{a + cell:.1f}V{b + (e - y) * cell:.1f}H{a:.1f}Z")
            y = e
    return {k: "".join(v) for k, v in out.items()}


def falling_group(rows, color, cell, at, off, high, every, phase, slant=0.0, alpha=0.6, depth=0.95, extra=()):
    d = "".join(dots(rows, cell).values())
    return path(d, color, depth, at, off, moves=[move("y", every, 0, high, phase=phase, ease="line"), move("x", every, -slant * high / 2, slant * high / 2, phase=phase, ease="line"), move("alpha", every, (0, 0), (0.10, alpha), (0.82, alpha), (1, 0), phase=phase), *extra])


def rain(heavy, part):
    """Streaks come out of the air below the clock and are gone before the lower edge. Drops spring from the ground."""
    ink = {"a": {"dawn": "#E4DCE4", "day": "#E6EEF6", "dusk": "#D8C4D8", "night": "#8FA2D4"}[part], "b": {"dawn": "#A9A4B4", "day": "#AAB8C6", "dusk": "#94809C", "night": "#4E5F96"}[part]}
    out, n = [], 9 if heavy else 7
    slant = -0.26 if heavy else -0.10
    for g in range(n):
        W, H = 370, 90
        grid = [["."] * W for _ in range(H)]
        near = g % 3 == 0
        for i in range((60 if heavy else 46) if not near else (26 if heavy else 20)):
            x, y, l = int(chance(i, g, 1.0) * W), int(chance(i, g, 2.0) * (H - 18)), int((10 if near else 5) + chance(i, g, 3.0) * (7 if near else 4))
            for k in range(l):
                q = int(round(x + slant * k))
                if 0 <= q < W and y + k < H:
                    grid[y + k][q] = "a"
        every = (0.75 if near else 1.0) if heavy else (1.0 if near else 1.25)
        out.append(falling_group(["".join(r) for r in grid], ink["a"], CELL * (1.25 if near else 1), (0.5, 0.27), (0, 100), 520, every, g / n, slant, 0.60 if near else 0.34))
    ring = [[".....", "..a..", "....."], [".a.a.", "a...a", ".aaa."], ["a...a", ".....", "a...a"]]
    for g in range(2):
        spots = [(float(chance(i, g, 5.0)) - 0.5, float(chance(i, g, 6.0))) for i in range(12)]
        for f in range(2):
            grid = [["."] * 340 for _ in range(110)]
            for a, b in spots:
                x, y = int(170 + a * 330), int(4 + b * 98)
                for r, line in enumerate(ring[f + 1]):
                    for c, ch in enumerate(line):
                        if ch != "." and 0 <= y + r < 110 and 0 <= x + c < 340:
                            grid[y + r][x + c] = ch
            out.append(path("".join(dots(["".join(r) for r in grid], CELL, (0.5, 0)).values()), ink["a"], 0.93, (0.5, 0.74), (g * 17 - 9, 0), alpha=0.50, moves=[move("alpha", 0.75, *([(0, 0), (0.45, 1), (0.62, 0), (1, 0)] if f == 0 else [(0, 0), (0.62, 1), (0.85, 0), (1, 0)]), phase=g / 3, ease="step")]))
    return out


def snow(part):
    ink = {"a": {"dawn": "#FFF4F2", "day": "#FFFFFF", "dusk": "#F6E2EE", "night": "#C4D0F4"}[part], "b": {"dawn": "#E0D2DC", "day": "#DCE6F0", "dusk": "#C4A8C4", "night": "#7C8CC4"}[part]}
    big = [[".a.", "aaa", ".a."], ["a.a.a", ".aaa.", "aaaaa", ".aaa.", "a.a.a"], ["aa", "aa"]]
    out = []
    for g in range(12):
        near = g % 3
        W, H = 370, 70
        grid = [["."] * W for _ in range(H)]
        for i in range((54, 26, 11)[near]):
            x, y = int(chance(i, g, 1.0) * (W - 6)), int(chance(i, g, 2.0) * (H - 6))
            shape = (["b"], ["ab", "ba"], big[i % 3])[near]
            for r, line in enumerate(shape):
                for c, ch in enumerate(line):
                    if ch != ".":
                        grid[y + r][x + c] = ch
        every = (12, 10, 7.5)[near]
        out.append(falling_group(["".join(r) for r in grid], ink["b" if near == 0 else "a"], CELL * (1, 1, 1.2)[near], (0.5, 0.27), (0, 40), 590, every, (g / 12 * 1.0 + near * 0.17) % 1, 0.0, (0.7, 0.9, 0.95)[near], extra=[move("x", every / 2, -9, 9, -9, phase=g * 0.23 % 1)]))
    return out


def fog(part, front):
    """Long banks of mist, scattered at the edges, that wander against each other."""
    c = {"dawn": ("#F0E2E0", "#D8C8D0"), "day": ("#EEF3F5", "#D2DCE2"), "dusk": ("#D4B8BC", "#A890A8"), "night": ("#5A6A98", "#3C4A78")}[part]
    out = []
    for i, (y, high, al, sway, every) in enumerate(((0.50, 46, 0.50, 16, 30), (0.60, 54, 0.46, -22, 20), (0.72, 58, 0.50, 26, 30), (0.86, 62, 0.55, -20, 20)) if front else ((0.42, 40, 0.42, 14, 30),)):
        cell, W, high = 3.4, 190, int(high * 0.72)
        x, v = np.meshgrid(np.arange(W), (np.arange(high * 1) + 0.5) / high)
        n = rough(x * 0.030 + i * 9, v * 2.2 + i, i * 2.0, 5)
        k = np.sin(np.pi * np.clip(v, 0, 1)) ** 1.1 * np.clip((n - 0.30) * 3.2, 0, 1)
        d = np.tile(BAYER, (high // 4 + 1, W // 4 + 1))[:high, :W]
        for lev in range(3):
            on = k * 3 + d > lev + 0.5
            rows = ["".join("x" if q else "." for q in r) for r in on]
            if any("x" in r for r in rows):
                out.append(pixels(rows, {"x": c[0] if lev else c[1]}, cell, 0.9 if front else 0.05, (0.5, y), (0, 0), alpha=round(al * 0.62, 2), moves=[move("x", every, -sway, sway, -sway, phase=i * 0.27)]))
    return out


def bolt(seed, high=92):
    """Lightning far away: it forks on its way down."""
    grid = [["."] * 60 for _ in range(high)]
    r = np.random.RandomState(seed)

    def go(x, y, to, thick):
        while y < to:
            x += r.choice([-1, 0, 1, 1 if r.rand() < 0.5 else -1])
            for k in range(-(thick // 2), thick - thick // 2):
                if 0 <= int(x + k) < 60:
                    grid[y][int(x + k)] = "a" if thick > 1 and k == 0 or thick == 1 and r.rand() < 0.6 else "b"
            y += 1
            if thick > 1 and r.rand() < 0.045:
                go(x + r.choice([-2, 2]), y, min(to, y + 12 + r.randint(20)), 1)
    go(30, 0, high, 2)
    return ["".join(q) for q in grid]


def moon():
    """Not quite full, with its seas. It stands beside the clock's lower edge, on the right."""
    x, y = np.meshgrid((np.arange(34) + 0.5) / 17 - 1, (np.arange(34) + 0.5) / 17 - 1)
    r = np.hypot(x, y)
    seas = np.clip((rough(x * 1.6 + 3, y * 1.6 + 1, 5.0, 5) - 0.46) * 5, 0, 1)
    c = mix(rgb("#F6F2E2"), rgb("#A9AFC4"), seas * 0.8) * np.clip(1.15 - 0.9 * np.clip(x * 0.8 + y * 0.35, 0, 1) ** 2, 0, 1)[..., None]
    on = (r < 0.96) & (np.hypot(x + 0.28, y + 0.10) < 1.12)
    sheet = Sheet([(c ** (1 / 2.2), on)], 16)
    glow = np.clip(1 - np.hypot(*np.meshgrid(np.linspace(-1, 1, 60), np.linspace(-1, 1, 60))), 0, 1) ** 1.6 + np.tile(BAYER, (15, 15)) * 0.5 > 0.28
    at = (0.80, 0.325)
    return [pixels(["".join("x" if q else "." for q in r_) for r_ in glow], {"x": "#5A6CB0"}, 2.4, 0.01, at, alpha=0.30), *sheet.cut(sheet.rows(c ** (1 / 2.2), on, 0.04), CELL, 0.02, at)]


def make(kind, part):
    back, front, o = [], [], {}
    if kind == "clear":
        back = bank(kind, FAIR[part], 52, CELL, 0.40, 1, 8.0, 0.03, 0.95 if part != "night" else 0.6, many=2, big=0.62, side=0.6 if part == "dusk" else -0.6)
        if part == "night":
            back = moon() + back
    else:
        a, b, c = OVER[kind][part]
        o["ground"], o["stars"] = {"colors": [a, a, b, c], "at": [0, 0.20, 0.38, 0.56]}, False
        low, high_ = (DARK, GRAY)[kind in ("cloudy", "snow")][part], GRAY[part]
        if kind == "fog":
            back = fog(part, False)
        else:
            side = 0.6 if part == "dusk" else -0.6
            back = bank(kind, low, 62, CELL * 1.5, 0.385, -1, 11.0, 0.02, 0.75, 200, many=4, big=0.62, full=True, thick=0.8, side=side) + bank(kind, low if kind != "cloudy" else FAIR[part] if part != "night" else high_, 60, CELL, 0.455, 1, 5.0, 0.04, 1.0, many=4, big=0.58, side=side)
        veil = {"dawn": "#8A8298", "day": "#7C8896", "dusk": "#4C4260", "night": "#0C1230"}[part] if kind != "snow" else {"dawn": "#B0A8BC", "day": "#AEBBC8", "dusk": "#6A5E80", "night": "#1C2650"}[part]
        front = [path(rect(-3000, -3000, 6000, 6000), veil, 0.88, (0.5, 0.5), alpha=VEIL[kind])]
    if kind in ("rain", "storm"):
        front += rain(kind == "storm", part)
    if kind == "snow":
        front += snow(part)
    if kind == "fog":
        front += fog(part, True)
    if kind == "storm":
        for i, (x, t) in enumerate(((0.24, 0.12), (0.78, 0.47), (0.52, 0.80))):
            glow = [move("alpha", LOOP, (0, 0), (t, 0), (t + 0.0025, 0.9), (t + 0.006, 0.35), (t + 0.009, 0.75), (t + 0.022, 0), (1, 0), ease="line")]
            back.append(pixels(bolt(5 + i), {"a": "#FFFFFF", "b": "#B8B4F0"}, CELL, 0.05, (x, 0.40), (0, 0), (0.5, 0), moves=glow))
            w, h = 110, 44
            X, Y = np.meshgrid((np.arange(w) + 0.5) / w * 2 - 1, (np.arange(h) + 0.5) / h * 2 - 1)
            on = np.clip(1 - np.hypot(X, Y), 0, 1) ** 1.3 + np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w] * 0.8 > 0.42
            back.append(pixels(["".join("x" if q else "." for q in r) for r in on], {"x": "#C8C4F4"}, 2.4, 0.045, (x, 0.40), (0, 0), alpha=0.5, moves=glow))
    clean = lambda l: [spell({k: v for k, v in q.items() if k[0] != "_"}) for q in looped(l, LOOP)]
    o.update(back=clean(back), front=clean(front))
    text = json.dumps({"format": 1, "loop": LOOP, **o}, separators=(",", ":")) + "\n"
    print(f"{kind} {part}: {len(back)} + {len(front)} layers, {len(text) // 1024} KB" + (" - TOO MUCH, 26 layers at most" if len(back) + len(front) > 26 else ""))
    (HERE / f"{kind}-{part}.json").write_text(text)


if __name__ == "__main__":
    for k in WEATHERS:
        for p in PARTS:
            make(k, p)
