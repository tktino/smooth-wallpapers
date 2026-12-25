"""Writes live.json: budgies on a wire, and one that never sits still. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 16, (0.5, 0.50)
def bird(x, body, wing, face, p, look=1, extra=(), y=0, depth=0.5):
    """Round, with a long tail. It bobs, blinks and turns its head now and then."""
    s = look
    f = lambda l: [(a * s, b) for a, b in l]
    m = [*extra, move("y", 2, 0, -2.5, 0, phase=p)]
    h = m + [move("turn", 8, (0, 0), (0.3, 0), (0.34, 13), (0.5, 13), (0.54, 0), (0.75, 0), (0.78, -9), (0.88, -9), (0.92, 0), (1, 0), phase=p)]
    at = (x, y - 36)
    q = lambda l: [(a, b + 36) for a, b in l]
    return [path(poly(f([(-6, 20), (8, 20), (-4, 84), (-12, 84)])), wing, depth, A, (x, y - 14), moves=m), path(curve(f([(-22, -4), (-16, -34), (0, -46), (16, -34), (22, -4), (14, 22), (-12, 22)]), True), body, depth, A, (x, y - 14), moves=m), path(curve(f([(-22, -8), (-8, -22), (2, 0), (-6, 34), (-16, 26)]), True), wing, depth, A, (x, y - 14), moves=m),
            path(curve(f([(-18, 2), (-15, -20), (2, -29), (18, -18), (19, 2), (8, 12), (-10, 12)]), True), face, depth, A, at, moves=h), path("".join(oval(s * a, b, 2.2) for a, b in ((0, 9), (8, 9), (15, 6))), wing, depth, A, at, moves=h), path(poly(f([(15, -8), (25, -2), (15, 5)])), "#F2A541", depth, A, at, moves=h),
            path(oval(s * 9, -9, 3.6), "#22283A", depth, A, at, moves=h + [move("alpha", 4, (0, 1), (0.9, 0), (0.94, 1), (1, 1), phase=p, ease="step")]), path(rect(s * 9 - 4, -9, 8, 1.8), "#22283A", depth, A, at, moves=h + [move("alpha", 4, (0, 0), (0.9, 1), (0.94, 0), (1, 0), phase=p, ease="step")]),
            path(poly([(-6, 6), (-6, 14)], False) + poly([(4, 6), (4, 14)], False), None, depth, A, (x, y - 2), stroke="#D98A7A", width=3, **({"moves": list(extra)} if extra else {}))]
sag = lambda y: curve([(-900, y - 30), (-450, y + 6), (0, y + 14), (450, y + 6), (900, y - 30)])
# One flies a round and lands where it sat
fly = [move("x", L, (0, 0), (0.45, 0), (0.55, 84), (0.65, 40), (0.78, -190), (0.88, -120), (0.97, 0), (1, 0)), move("y", L, (0, 0), (0.45, 0), (0.55, -120), (0.65, -190), (0.78, -130), (0.88, -40), (0.97, 0), (1, 0))]
flap = lambda up: path(curve([(0, 0), (-14, -44 * up), (-44, -52 * up), (-34, -14 * up), (-12, 12)], True) + curve([(0, 0), (14, -44 * up), (44, -52 * up), (34, -14 * up), (12, 12)], True), "#F2B134", 0.6, A, (62, -26))
flying = [(0, 0), (0.45, 1), (0.97, 0), (1, 0)]
wings = [{**flap(u), "moves": fly + [move("alpha", L, *flying, ease="step"), a]} for u, a in zip((1, -0.7), flick(2, 0.25))]
leaf = [[(curve([(-9, 0), (0, -5), (10, 0), (0, 5)], True), c)] for c in ("#7FC98A", "#F2A6B8", "#5FB08A")]
layers = [
    path(oval(0, 0, 86), "#FFF6D0", 0.02, (0.5, 0.24)), *glow("#FFF6D0", 190, 0.1, 5, 0.02, (0.5, 0.24), near=0.5),
    *[path(oval(0, 0, 60, 22) + oval(-44, 8, 34, 16) + oval(46, 9, 40, 16) + oval(10, -14, 34, 20), "#FFFFFF", 0.05, (0, y), alpha=0.8, tile=t, moves=[move("x", 16, 0, t, ease="line")]) for y, t in ((0.14, 400), (0.36, 330))],
    path(hills(520, [40, 90, 60, 120, 74, 100]), "#A8DCC0", 0.1, (0.3, 0.86), tile=520), path(hills(440, [30, 66, 40, 84, 50]), "#7FC8A8", 0.2, (0.5, 0.94), tile=440),
    path(sag(-6), None, 0.4, A, stroke="#4A4F6A", width=2.6, moves=[move("y", 2, 0, 1.4, 0)]), path(sag(70), None, 0.3, A, stroke="#7C82A0", width=1.8),
    *bird(-124, "#5FC8D8", "#2F8FA8", "#F2FBFF", 0.1), *bird(-62, "#8FD86A", "#4F9A4A", "#FFF3A0", 0.45, -1), *bird(0, "#F28AA8", "#C85A80", "#FFE8EE", 0.7), *bird(124, "#A89AF0", "#6F62C0", "#F4F0FF", 0.3, -1),
    *bird(62, "#FFD24B", "#E8A02F", "#FFF8D0", 0.9, -1, fly, depth=0.6), *wings, *falling(8, (26, 34), leaf, L, 3, -14, (14, 26), (4, 6), 0.9)]
write(__file__, layers, ["#8FD6F0", "#C9EEF2", "#FDEFD8"], [0, 0.45, 0.8], L, still=2)
