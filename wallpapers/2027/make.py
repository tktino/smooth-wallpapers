"""Writes live.json: 2027 in pixels, over a smooth vector night. Run it after changing anything here, then tools/build.py."""
import json, pathlib

FONT = {
    "2": [".xxxxx.", "xxxxxxx", "xx...xx", ".....xx", "...xxxx", "..xxxx.", ".xxx...", "xxx....", "xx.....", "xxxxxxx", "xxxxxxx"],
    "0": [".xxxxx.", "xxxxxxx", "xx...xx", "xx...xx", "xx...xx", "xx...xx", "xx...xx", "xx...xx", "xx...xx", "xxxxxxx", ".xxxxx."],
    "6": [".xxxxx.", "xxxxxxx", "xx...xx", "xx.....", "xxxxxx.", "xxxxxxx", "xx...xx", "xx...xx", "xx...xx", "xxxxxxx", ".xxxxx."],
    "7": ["xxxxxxx", "xxxxxxx", ".....xx", "....xxx", "....xx.", "...xxx.", "...xx..", "..xxx..", "..xx...", "..xx...", "..xx..."],
}
GOLD = {"a": "#FFF1C2", "b": "#FFD66B", "c": "#FFB347", "d": "#F58A4B", "s": "#6B2A4E"}

def word(s):
    """Digits side by side, light at the top, with a one pixel shadow below and to the right."""
    rows = [".".join(FONT[c][y] for c in s) for y in range(11)]
    w = len(rows[0])
    on = lambda x, y: 0 <= x < w and 0 <= y < 11 and rows[y][x] == "x"
    return ["".join("aabbbbccccd"[y] if on(x, y) else "s" if on(x - 1, y - 1) else "." for x in range(w + 1)) for y in range(12)]

CELL, LOOP = 9, 24
mid = lambda left, n: (left + n / 2 - 16) * CELL      # 32 pixels wide in all, so the middle is at 16
UP = {"at": [0.5, 0.43], "cell": CELL, "colors": GOLD, "kind": "pixels", "depth": 0.7}
SPARK = ["..x..", "..x..", "xxyxx", "..x..", "..x.."]

def spark(x, y, phase):
    return {"kind": "pixels", "depth": 0.8, "rows": SPARK, "colors": {"x": "#FFF1C2", "y": "#FFFFFF"}, "cell": 3, "at": [0.5, 0.43], "off": [x, y],
            "moves": [{"what": "scale", "every": 6, "phase": phase, "keys": [[0, 0], [0.06, 1], [0.14, 0], [1, 0]]}, {"what": "alpha", "every": 6, "phase": phase, "keys": [[0, 0], [0.04, 1], [0.12, 0], [1, 0]]}]}

def beam(x, turn, every, phase, color):
    return {"kind": "path", "depth": 0.1, "d": "M-5 0L-70 -1300L70 -1300L5 0Z", "fill": color, "alpha": 0.13, "at": [x, 0.94], "moves": [{"what": "turn", "every": every, "phase": phase, "keys": [[0, turn[0]], [0.5, turn[1]], [1, turn[0]]]}]}

def burst(x, y, every, phase, colors, seed, reach, depth=0.3):
    return {"kind": "burst", "depth": depth, "seed": seed, "at": [x, y], "every": every, "phase": phase, "rise": 1.1, "from": 330, "life": 2.4, "sparks": 34, "reach": reach, "fall": 26, "wander": 26, "cell": 3, "colors": colors, "tip": "#FFFFFF"}

CORAL, MINT, SKY, SUN, PINK = "#FF8A80", "#7FE3C0", "#7CC4FF", "#FFD66B", "#F39BD6"
live = {
    "format": 1, "fps": 30, "clock": 0.5, "still": 20.1,
    "ground": {"colors": ["#0B1030", "#1B1B52", "#43276B", "#7A3A72"], "at": [0, 0.42, 0.78, 1]},
    "layers": [
        {"kind": "scatter", "depth": 0.0, "seed": 5, "count": 60, "cell": 1.5, "colors": ["#8C93D6", "#B9BDF0"], "every": [3, 9], "glow": [0.15, 0.8], "between": [0, 0.7]},
        beam(0.18, (-4, 24), 19, 0.1, "#8FA8FF"), beam(0.84, (6, -26), 23, 0.45, "#FF9BD0"),
        burst(0.24, 0.17, 6, 0.0, [CORAL, SUN, SKY], 7, 88), burst(0.80, 0.13, 7.5, 0.55, [MINT, PINK, SUN], 19, 96), burst(0.56, 0.24, 9, 0.3, [SKY, CORAL, MINT], 31, 74),
        {"kind": "path", "depth": 0.3, "d": "M0 0C40 0 60 -70 115 -70C170 -70 175 -22 220 -22C265 -22 270 -58 310 -58C350 -58 365 0 400 0L400 420L0 420Z", "tile": 400, "fill": "#33225F", "at": [0.5, 0.76]},
        {"kind": "path", "depth": 0.45, "d": "M0 0C50 0 80 -44 135 -44C190 -44 200 -8 250 -8C300 -8 310 -60 365 -60C420 -60 430 0 480 0L480 420L0 420Z", "tile": 480, "fill": "#241A4B", "at": [0.4, 0.84]},
        {"kind": "scatter", "depth": 0.5, "seed": 9, "count": 190, "cell": 2, "colors": ["#FFD66B", "#FFB347", "#FF8A80", "#FFF1C2"], "every": [4, 14], "glow": [0.05, 0.9], "between": [0.88, 0.985]},
        {"kind": "path", "depth": 0.65, "d": "M0 0C50 0 70 -30 125 -30C180 -30 190 -6 230 -6C270 -6 280 -26 320 -26C360 -26 380 0 420 0L420 420L0 420Z", "tile": 420, "fill": "#150F31", "at": [0.6, 0.965]},
        {"kind": "path", "depth": 0.55, "d": "M-960 0" + "".join(f"C{x+40} -34 {x+80} -34 {x+120} 0C{x+160} 34 {x+200} 34 {x+240} 0" for x in range(-960, 960, 240)), "stroke": "#FF8A80", "width": 5, "at": [0.5, 0.505], "moves": [{"what": "turn", "every": 11, "keys": [[0, -2], [0.5, 2], [1, -2]]}, {"what": "y", "every": 7, "keys": [[0, -4], [0.5, 4], [1, -4]]}]},
        {"kind": "path", "depth": 0.6, "d": "M-930 0" + "".join(f"C{x+50} 28 {x+100} 28 {x+155} 0C{x+205} -28 {x+255} -28 {x+310} 0" for x in range(-930, 930, 310)), "stroke": "#7FE3C0", "width": 3, "at": [0.5, 0.515], "moves": [{"what": "turn", "every": 13, "phase": 0.3, "keys": [[0, 2], [0.5, -2], [1, 2]]}, {"what": "y", "every": 9, "keys": [[0, 5], [0.5, -5], [1, 5]]}]},
        # 2 0 2 stand still. The old 6 drops out and the 7 falls into its place.
        {**UP, "rows": word("202"), "off": [mid(0, 24), 0]},
        {**UP, "rows": word("6"), "off": [mid(24, 8), 0], "moves": [
            {"what": "y", "every": LOOP, "ease": "smooth", "keys": [[0, 0], [0.09, 0], [0.12, 120], [0.97, 120], [0.9701, 0], [1, 0]]},
            {"what": "turn", "every": LOOP, "keys": [[0, 0], [0.09, 0], [0.12, 40], [0.97, 40], [0.9701, 0], [1, 0]]},
            {"what": "alpha", "every": LOOP, "ease": "line", "keys": [[0, 1], [0.09, 1], [0.12, 0], [0.97, 0], [1, 1]]}]},
        {**UP, "rows": word("7"), "off": [mid(24, 8), 0], "moves": [
            {"what": "y", "every": LOOP, "keys": [[0, -150], [0.105, -150], [0.135, 0], [0.143, -16], [0.151, 0], [0.156, -4], [0.161, 0], [1, 0]]},
            {"what": "alpha", "every": LOOP, "ease": "line", "keys": [[0, 0], [0.105, 0], [0.118, 1], [0.97, 1], [1, 0]]}]},
        spark(-128, -38, 0.05), spark(-40, 30, 0.42), spark(52, -44, 0.72), spark(134, -20, 0.9),
        {"kind": "fall", "depth": 0.9, "seed": 77, "count": 16, "cell": 3, "speed": [24, 44], "sway": [8, 22], "swing": [4, 8], "snap": True,
         "sprites": [{"rows": ["xx", "xx"], "colors": {"x": c}} for c in (CORAL, MINT, SKY)] + [{"rows": ["xx.", ".xx"], "colors": {"x": c}} for c in (SUN, PINK)]},
    ],
}
pathlib.Path(__file__).with_name("live.json").write_text(json.dumps(live, separators=(",", ":")) + "\n")
