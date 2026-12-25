"""For the pictures from inside a computer: a little robot, things made of cubes, and boards with traces. Used beside paint.py."""
import math
import numpy as np
import kit
from kit import *
from paint import *

SHELL, SCREEN, EYE, JOINT, TRIM = 90, 91, 92, 93, 94
ROBOT = {SHELL: "#F6F0E2", SCREEN: "#182444", EYE: "#8CF4FF", JOINT: "#6E7A92", TRIM: "#FF8C5A"}


class Robot:
    """Stands at (x, y, z), turned by `turn` degrees. hands: where they are, seen from the robot. sit: legs to the front."""

    def __init__(self, x, y, z, turn=0, hands=((-0.40, 0.40, 0.14), (0.40, 0.40, 0.14)), sit=False, size=1.0, eyes=True, nod=0.0):
        self.at, self.turn, self.hands, self.sit, self.size, self.eyes, self.nod = (x, y, z), turn, hands, sit, size, eyes, nod

    def local(self, x, y, z):
        s = self.size
        a, c = spin(x - self.at[0], z - self.at[2], self.turn)
        return a / s, (y - self.at[1]) / s, c / s

    def head(self, u, v, w):
        a, b = spin(u, v - 0.70, self.nod)
        return a, b + 0.70, w

    def parts(self, x, y, z):
        u, v, w = self.local(x, y, z)
        s = self.size * 0.9
        far = np.sqrt(u * u + (v - 0.7) ** 2 + w * w) - 1.15
        near = far < 0.4
        out = {k: np.where(near, 9.0, far + 0.1).astype(F) for k in ROBOT}
        if near.any():
            u, v, w = u[near], v[near], w[near]
            a, b, c = self.head(u, v, w)
            shell = np.minimum(box(u, v - 0.42, w, 0.205, 0.215, 0.165, 0.08), box(a, b - 0.97, c, 0.375, 0.285, 0.25, 0.10))
            shell = np.maximum(shell, -box(a, b - 0.97, c - 0.26, 0.295, 0.205, 0.04, 0.05))
            screen = box(a, b - 0.97, c - 0.205, 0.31, 0.22, 0.02, 0.02)
            if self.eyes:
                eye = np.minimum(ball(np.abs(a) - 0.125, b - 0.99, c - 0.235, 0.052, 0.080, 0.025), np.maximum(np.maximum(np.abs(np.hypot(a, b - 0.90) - 0.055) - 0.014, np.abs(c - 0.232) - 0.02), b - 0.895))
            else:                                                # asleep: two small arcs
                eye = np.maximum(np.maximum(np.abs(np.hypot(np.abs(a) - 0.125, b - 1.01) - 0.055) - 0.015, np.abs(c - 0.232) - 0.02), b - 1.005)
            legs = [((q, 0.24, 0.0), (q, 0.10, 0.0)) if not self.sit else ((q, 0.24, 0.10), (q, 0.23, 0.34)) for q in (-0.105, 0.105)]
            joint = np.min([stick(u, v, w, p, q, 0.055) for p, q in legs], 0)
            joint = np.minimum(joint, stick(a, b, c, (0, 1.24, 0), (0, 1.42, 0), 0.020))
            joint = np.minimum(joint, box(u, v - 0.66, w, 0.09, 0.06, 0.09, 0.02))
            for k, h in zip((-1, 1), self.hands):
                sh = (k * 0.225, 0.54, 0.0)
                mid = ((sh[0] + h[0]) / 2 + k * 0.09, (sh[1] + h[1]) / 2 - 0.07, (sh[2] + h[2]) / 2 - 0.02)
                joint = np.minimum(joint, np.minimum(stick(u, v, w, sh, mid, 0.042), stick(u, v, w, mid, h, 0.042)))
                shell = np.minimum(shell, ball(u - h[0], v - h[1], w - h[2], 0.078))
            for q in (-0.105, 0.105):
                shell = np.minimum(shell, box(u - q, v - 0.055, w - 0.045, 0.085, 0.055, 0.125, 0.045) if not self.sit else box(u - q, v - 0.24, w - 0.40, 0.080, 0.105, 0.055, 0.045))
            trim = np.minimum(ball(a, b - 1.46, c, 0.062), ball(np.abs(a) - 0.40, b - 0.97, c, 0.045, 0.105, 0.105))
            trim = np.minimum(trim, box(u, v - 0.44, w - 0.16, 0.075, 0.06, 0.02, 0.015))
            for k, q in ((SHELL, shell), (SCREEN, screen), (EYE, eye), (JOINT, joint), (TRIM, trim)):
                out[k][near] = q
        for k in ROBOT:
            yield out[k] * s, k

    def eye(self, side):
        """Where an eye is in space; for a blink on top of the picture."""
        a, b = spin(np.float32(side * 0.125), np.float32(0.29), -self.nod)
        t = math.radians(self.turn)
        x, z = float(a), 0.25
        return self.at[0] + self.size * (x * math.cos(t) - z * math.sin(t) * -1 * (1 if self.turn >= 0 else 1)), self.at[1] + self.size * (0.70 + float(b)), self.at[2] + self.size * (z * math.cos(t) - x * math.sin(t))


def robot_paint(p, m, base, emit, gloss, shine=1.15):
    for k, c in ROBOT.items():
        on = m == k
        if on.any():
            base[on] = rgb(c) * (0.94 + 0.10 * rough(p[on, 0] * 6, p[on, 1] * 6, p[on, 2] * 6, 2))[:, None]
            if k == EYE:
                emit[on] = rgb(c) * shine
            gloss[on] = {SHELL: 0.45, SCREEN: 0.9, JOINT: 0.4, TRIM: 0.4}.get(k, 0)


class Cubes:
    """Many small cubes in groups; groups that are far away cost nothing."""

    def __init__(self, soft=0.12):
        self.groups, self.soft = [], soft

    def add(self, cubes, turn=0.0, at=(0, 0, 0)):
        """cubes: (x, y, z, half size, color, light) seen from `at`."""
        c = np.array([q[:4] for q in cubes], F)
        self.groups.append((V(*at), turn, c, np.stack([rgb(q[4]) for q in cubes]), np.array([q[5] for q in cubes], F), c[:, :3].mean(0), float((np.linalg.norm(c[:, :3] - c[:, :3].mean(0), axis=1) + c[:, 3] * 1.75).max())))

    def local(self, g, x, y, z):
        a, c = spin(x - g[0][0], z - g[0][2], g[1])
        return a, y - g[0][1], c

    def dist(self, x, y, z):
        out = np.full(x.shape, 9.0, F)
        for g in self.groups:
            a, b, c = self.local(g, x, y, z)
            far = np.sqrt((a - g[5][0]) ** 2 + (b - g[5][1]) ** 2 + (c - g[5][2]) ** 2) - g[6]
            near = (far < 0.25) & (far < out)
            out = np.where(near, out, np.minimum(out, np.maximum(far, 0.05)))
            if near.any():
                a, b, c, o = a[near], b[near], c[near], out[near]
                for q in g[2]:
                    o = np.minimum(o, box(a - q[0], b - q[1], c - q[2], q[3], q[3], q[3], q[3] * self.soft))
                out[near] = o
        return out

    def paint(self, p):
        """Color and light of the cube each point belongs to."""
        x, y, z = p.T
        best, col, lit = np.full(len(p), 9.0, F), np.zeros((len(p), 3), F), np.zeros(len(p), F)
        for g in self.groups:
            a, b, c = self.local(g, x, y, z)
            for q, k, l in zip(g[2], g[3], g[4]):
                d = np.maximum(np.maximum(np.abs(a - q[0]), np.abs(b - q[1])), np.abs(c - q[2])) - q[3]
                on = d < best
                best[on], col[on], lit[on] = d[on], k, l
        return col, lit


def traces(x, z, wide=0.55, seed=0.0):
    """The lines and round pads of a circuit board: 1 on a line, 2 on a pad, 0 beside."""
    u, v = x / wide, z / wide
    i = np.floor(u + 0.5)
    bend = np.floor(v / 3 + chance(i, seed)) * 3
    turn_ = np.clip(np.abs(np.modf(np.abs(v / 3 + chance(i, seed) + 40))[0] * 3 - 1.5) - 0.5, 0, 1)
    side = np.where(chance(i, bend, seed) < 0.5, 0.0, 0.5) * 0 + 0.0
    line = np.abs(u - i - side) < 0.055
    j = np.floor(v + 0.5)
    cross = (np.abs(v - j) < 0.055) & (chance(np.floor(u), j, seed + 3) < 0.34)
    line &= chance(i, np.floor(v), seed + 1) < 0.70
    pad = np.hypot(u - i, v - j)
    has = chance(i, j, seed + 2) < 0.24
    out = np.where(line | cross, 1, 0)
    return np.where(has & (pad < 0.16), np.where(pad < 0.07, 0, 2), out)


def blink(robot, shot, cell, depth, every=6, phase=0.0, color="#182444"):
    """Both eyes shut for a moment."""
    out = []
    for s in (-1, 1):
        x, y = shot.spot(*robot.eye(s))
        k = robot.size * shot.scale
        w, h = max(3, round(0.15 * k)), max(3, round(0.20 * k))
        out.append(pixels(["x" * w] * h, {"x": color}, cell, depth, shot.at, (round(x, 1), round(y, 1)), moves=[move("alpha", every, (0, 0), (0.46, 1), (0.50, 0), (1, 0), phase=phase, ease="step")]))
    return out
