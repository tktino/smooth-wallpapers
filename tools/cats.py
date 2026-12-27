"""Two cats, with every marking in its place: GRAY, a plump tabby with white, and BLACK, with long hair.
Cat is one of them in a pose, Stage shows what they do. GRAY is Tiny, who sees everything; BLACK is Socks, who is up to something."""
import math
import numpy as np
from kit import move
from paint import *
from tale import plain_wall

np.seterr(divide="ignore", over="ignore", invalid="ignore")            # numpy on a Mac warns of nothing at every @
GRAY, BLACK = 4, 5                                               # materials
HEAD = {GRAY: (1.70, 0.20, 0.94), BLACK: (1.68, 0.22, 0.98)}     # how high and how far forward the head is, its size


def lean(p, v, u, kind, ears):
    """Places in the space of an ear. ears: how many degrees each of the two is turned outwards, first the one at u < 0."""
    a = np.radians((-24 if kind == GRAY else -17) - np.where(u < 0, ears[0], ears[1])) if ears != (0, 0) else math.radians(-24 if kind == GRAY else -17)
    c, s = np.cos(a), np.sin(a)
    return (p - 0.265) * c + (v - 0.30) * s, -(p - 0.265) * s + (v - 0.30) * c


def skull(u, v, w, kind, ears=(0, 0), yawn=0.0):
    p = np.abs(u)
    h = ball(u, v - 0.02, w, 0.44, 0.37, 0.39)
    h = melt(h, ball(p - 0.21, v + 0.10, w - 0.13, 0.26, 0.23, 0.26), 0.08)
    h = melt(h, ball(p - 0.095, v + 0.175, w - 0.35, 0.120, 0.092, 0.115), 0.05)
    h = melt(h, stick(u, v, w, (0, 0.12, 0.33), (0, -0.105, 0.455), 0.095, 0.058), 0.05)
    h = melt(h, ball(u, v + 0.27 + 0.10 * yawn, w - 0.31 + 0.03 * yawn, 0.10 + 0.02 * yawn, 0.07 + 0.03 * yawn, 0.10), 0.05)
    a_, b_ = lean(p, v, u, kind, ears)
    ear = np.maximum(np.maximum(np.abs(a_) * 0.90 + b_ * 0.42 - 0.165, -0.24 - b_), np.abs(w + 0.03) - 0.045)
    ear = np.maximum(ear, -np.maximum(np.maximum(np.abs(a_) * 0.90 + b_ * 0.42 - 0.128, -0.10 - b_), -0.02 - w)) * 0.75   # hollow in front
    return melt(h, ear, 0.04)


def seg(u, v, a, b, wide0, wide1):
    """A brush stroke from a to b on the face."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(u - a[0] - dx * t, v - a[1] - dy * t) < wide0 + (wide1 - wide0) * t


def face(u, v, w, nz, kind, tick, hair, closed=False, wide=0.058, gaze=(0, 0), lid=0.0, ears=(0, 0), yawn=0.0):
    """The head of a cat in its own coordinates, about -0.5 to 0.5. closed may be -1 or 1: only the eye on that side. yawn opens the mouth (0 to 1). gaze moves the pupils (right, up, and towards the nose), lid lets the eyes droop (0 to 1)."""
    q = np.abs(u)
    if closed in (-1, 1) and closed is not True:                 # one eye shut, one open
        a, b = (face(u, v, w, nz, kind, tick, hair, k, wide, gaze, lid, ears, yawn) for k in (True, False))
        shut = (np.sign(u) == closed)[:, None]
        return np.where(shut, a[0], b[0]), np.where(shut, a[1], b[1])
    black, white = rgb("#16120F"), rgb("#FFFCF5")
    emit = np.zeros((len(u), 3), F)
    head = np.ones(len(u), bool)
    front = w > 0.05
    if kind == GRAY:
        c = np.zeros((len(u), 3), F)
        # the face
        fur = mix(rgb("#54463A"), rgb("#B49A78"), np.clip(0.5 * hair + 0.62 * tick - 0.05, 0, 1))
        c = np.where(head[:, None], fur, c)
        bridge = front & (q < 0.085) & (v < 0.10)
        c = np.where(bridge[:, None], mix(rgb("#6A4C32"), rgb("#96734C"), 0.5 * hair + 0.5 * tick), c)
        crown = head & (v > 0.23 + 0.55 * np.clip(q - 0.13, 0, 1) + 0.04 * tick) & (q < 0.27)
        lines = np.zeros(len(u), bool)
        for a, b, w0, w1 in (((0.030, 0.30), (0.022, 0.13), 0.020, 0.008), ((0.085, 0.30), (0.070, 0.15), 0.020, 0.010), ((0.155, 0.29), (0.115, 0.12), 0.022, 0.012), ((0.225, 0.27), (0.200, 0.17), 0.018, 0.008), ((0.115, 0.12), (0.090, 0.05), 0.012, 0.010),
                             ((0.300, 0.035), (0.460, 0.030), 0.016, 0.030), ((0.290, -0.075), (0.430, -0.110), 0.012, 0.022), ((0.250, -0.130), (0.370, -0.190), 0.010, 0.018), ((0.330, 0.150), (0.430, 0.120), 0.012, 0.022)):
            lines |= seg(q, v, a, b, w0, w1)
        c = np.where((crown | front & lines & (tick > 0.10))[:, None], mix(black, rgb("#2E261E"), tick), c)
        behind = (w < -0.05) & (v > -0.24) & (((np.abs(q - 0.125 + 0.10 * (0.2 - v)) < 0.020) | (np.abs(q - 0.235 + 0.06 * (0.2 - v)) < 0.018)) & (v < 0.30) | (q < 0.055 + 0.22 * np.clip(v - 0.02, 0, 1)))
        c = np.where((behind & (tick > 0.12))[:, None], mix(black, rgb("#2E261E"), tick), c)
        pale = front & (np.hypot(q - 0.182, (v - 0.020)) < 0.150) & (np.hypot(q - 0.182, v - 0.020) > 0.105) & ((v > 0.07) | (v < -0.03))
        c = np.where((pale & ~lines)[:, None], mix(rgb("#A88C6A"), rgb("#D8C09A"), tick), c)
        # white on one side of the muzzle only, up to the corner of the eye; brown on the other
        left = front & (u < -0.058 + 0.02 * (tick - 0.5)) & (v < -0.045 - 0.75 * np.clip(-u - 0.17, 0, 1) - 0.9 * np.clip(u + 0.10, 0, 1)) & (v > -0.40)
        low = front & (v < -0.205 - 0.10 * np.clip(u, 0, 0.2) - 0.25 * np.clip(q - 0.18, 0, 1) + 0.02 * tick)
        c = np.where((left | low)[:, None], white * (0.84 + 0.22 * hair)[:, None], c)
        tan = front & (u > 0.030) & (u < 0.105) & (v < -0.150) & (v > -0.215)
        c = np.where(tan[:, None], mix(rgb("#8A5E38"), rgb("#D8A468"), tick), c)
        spots = front & (u > 0.09) & (u < 0.21) & (np.hypot(np.modf(np.abs(u * 26 + 20))[0] - 0.5, np.modf(np.abs(v * 26 + 20))[0] - 0.5) < 0.28) & (v < -0.13) & (v > -0.21)
        c = np.where(spots[:, None], rgb("#3A2A1E"), c)
        eyes, rim, deep, nose, lip = ("#B4D476", "#6EA84E"), "#F2DE7A", "#20140E", "#4A2A22", "#6A4A40"
    else:
        c = mix(rgb("#100E10"), rgb("#4A4248"), np.clip(hair * 1.7 - 0.62 + 0.25 * (tick - 0.5), 0, 1))
        soft = front & (q < 0.075) & (v < -0.02) & (v > -0.12)
        c = np.where(soft[:, None], rgb("#3A353C") * (0.8 + 0.4 * hair)[:, None], c)
        eyes, rim, deep, nose, lip = ("#FFEE7E", "#E0B436"), "#B88C2E", "#080608", "#5A4C50", "#050405"
    # the ears: hair in front of pink skin, a tan rim
    a_, b_ = lean(q, v, u, kind, ears)
    inside = head & (np.abs(a_) * 0.90 + b_ * 0.42 < 0.128) & (b_ > -0.10) & (w > -0.10) & (nz > 0.3) & (v > 0.24)
    tuft = np.sin(a_ * 95 + b_ * 30) > 0.15
    if kind == GRAY:
        c = np.where(inside[:, None], np.where((tuft & (b_ < 0.16))[:, None], rgb("#C0A280"), mix(rgb("#B87A70"), rgb("#7A5444"), (b_ + 0.05) * 4)), c)
        rim_ = head & (v > 0.30) & (np.abs(np.abs(a_) * 0.90 + b_ * 0.42 - 0.146) < 0.016) & (w > -0.03)
        c = np.where(rim_[:, None], rgb("#A87C4E"), c)
    else:
        c = np.where(inside[:, None], np.where((tuft & (b_ < 0.14))[:, None], rgb("#7A665C"), rgb("#4A3230")), c)
    # the eyes: nearly round, dark lids, a wet light in them
    e, f = q - 0.182, v - 0.020 - 0.16 * (q - 0.182)
    r = np.hypot(e, f / 0.96)
    if closed:
        lid = front & (np.abs(f + 0.012 - 2.4 * e * e) < 0.014) & (np.abs(e) < 0.105)
        c = np.where((front & (r < 0.100))[:, None], (rgb("#6A5844") if kind == GRAY else rgb("#2A2428")) * (0.8 + 0.4 * hair)[:, None], c)
        c = np.where(lid[:, None], rgb("#0C0808") if kind == GRAY else rgb("#8A7A70"), c)
    else:
        c = np.where((front & (r < 0.122))[:, None], rgb(deep) if kind == GRAY else rgb("#3A2A22"), c)
        corner = front & seg(q, v, (0.105, -0.028), (0.072, -0.085), 0.018, 0.010)
        c = np.where(corner[:, None], rgb(deep), c)
        ball_ = front & (r < 0.103)
        iris = mix(rgb(eyes[0]), rgb(eyes[1]), (f + 0.05) * 8)
        iris = np.where((r > 0.084)[:, None], rgb(rim), iris) * (0.92 + 0.16 * (np.sin(np.arctan2(f, e) * 22) > 0))[:, None]
        c = np.where(ball_[:, None], iris, c)
        g = u - np.sign(u) * 0.182
        pupil = front & (r < 0.095) & (np.hypot((g - gaze[0] + np.sign(u) * (gaze[2] if len(gaze) > 2 else 0)) / wide, (f - gaze[1]) / 0.066) < 1)
        c = np.where(pupil[:, None], rgb("#07080A"), c)
        hi = front & ((np.hypot(g + 0.026, f - 0.036) < 0.021) | (np.hypot(g - 0.032, f + 0.040) < 0.011))
        emit = np.where((ball_ & ~pupil)[:, None], c * 0.42, emit)
        emit = np.where(hi[:, None], rgb("#FFFFFF"), emit)
        if lid:
            over = front & (r < 0.112) & (f > 0.103 - 0.206 * lid - 0.25 * e)
            edge_ = over & (f < 0.103 - 0.206 * lid - 0.25 * e + 0.022)
            c = np.where(over[:, None], (rgb("#8A7050") if kind == GRAY else rgb("#3A3238")) * (0.8 + 0.4 * hair)[:, None], c)
            c = np.where(edge_[:, None], rgb("#0C0808"), c)
            emit = np.where(over[:, None], 0, emit)
    tip = front & (w > 0.30) & (np.abs(u) < 0.058 * np.clip((v + 0.172) / 0.052, 0, 1)) & (v < -0.104)
    c = np.where(tip[:, None], rgb(nose), c)
    hole = front & (w > 0.30) & (np.hypot(q - 0.026, v + 0.138) < 0.010)
    c = np.where(hole[:, None], rgb("#B0705A") if kind == GRAY else rgb("#0A0608"), c)
    mouth = front & (w > 0.25) & (((q < 0.007) & (v < -0.168) & (v > -0.212)) | (np.abs(np.hypot(q - 0.045, v + 0.200) - 0.046) < 0.009) & (v < -0.205))
    c = np.where(mouth[:, None], rgb(lip), c)
    if yawn > 0:
        a, b = u / (0.115 * yawn), (v + 0.215 + 0.085 * yawn) / (0.115 * yawn)
        gape = front & (w > 0.15) & (a * a + b * b < 1)
        c = np.where(gape[:, None], rgb("#4A1420"), c)
        c = np.where((gape & (a * a * 1.7 + (b + 0.62) ** 2 * 1.6 < 0.75))[:, None], rgb("#F08C98"), c)
        c = np.where((gape & (np.abs(np.abs(a) - 0.52) < 0.17) & (b > 0.42))[:, None], rgb("#FFFFFF"), c)
        emit = np.where(gape[:, None], c * 0.55, emit)
    return c, emit


def sitting(X, Y, Z, kind, tick, hair, head):
    """The markings of the body of a cat that sits."""
    v = (Y - HEAD[kind][0]) / HEAD[kind][2]
    black, white = rgb("#16120F"), rgb("#FFFCF5")
    if kind == GRAY:
        c = mix(rgb("#4E4236"), rgb("#A8916F"), np.clip(0.55 * hair + 0.62 * tick - 0.08, 0, 1))       # every hair has a light band
        bend = np.where(np.abs(X) > 0.30, np.abs(X) * 30 - 5.0 * (Y - 0.75) ** 2 + 3.4 * rough(X * 3, Y * 3, Z * 3), Y * 30 + 2.2 * rough(X * 3, Y * 3, Z * 3))
        q_, back = np.abs(X), Z < -0.10
        arch = Y * 27 + 9.0 * q_ + 14 * q_ * q_ + 2.6 * rough(X * 4, Y * 3, Z * 3)       # from the spine down its sides
        bend = np.where(back, arch, bend)
        stripe = (np.sin(bend) > 0.02 + 0.45 * tick + 0.5 * np.clip(rough(X * 5 + 9, Y * 7) - 0.55, 0, 1) * back) & ~head
        stripe |= back & (q_ < 0.055 + 0.03 * hair) & ~head                              # and a dark line along it
        c = np.where(stripe[:, None], mix(black, rgb("#3A3026"), tick), c)
        # the tail: rings, and a black tip
        tail_ = (X < -0.50) & (Y < 0.26) & (Z > 0.0) | (Y < 0.24) & (Z > 0.60) & (X < -0.32)
        t = Z * 1.0 + np.clip(X + 0.76, 0, 1) * 1.2
        rings = tail_ & (np.sin(t * 34) > 0.05) | tail_ & (X > -0.62) & (Z > 0.52)
        c = np.where(rings[:, None], black, c)
        # white: a collar all around, the chest, the front legs, the hind feet
        edge = 0.05 * (hair - 0.5) * 2
        bib = np.interp(Y, [0.0, 0.50, 0.72, 0.95, 1.18, 1.30, 1.36], [0.33, 0.33, 0.27, 0.32, 0.41, 0.70, 0.70]) + edge
        chest = (np.abs(X + 0.02) < bib) & (Z > 0.02) & ~tail_
        collar = (Y > 1.20 + 0.35 * np.clip(0.30 - np.abs(X), 0, 1) * 0 + edge) & (Y < 1.52) & ~head & (v < -0.10)
        feet = (Y < 0.19) & (Z > 0.16) & (np.abs(X) < 0.62) & ~tail_
        slip = seg(X, Y, (-0.52, 0.80), (-0.36, 0.56), 0.030, 0.055) & (Z > 0)        # the white slip on its shoulder
        c = np.where((chest | collar | feet | slip)[:, None], white * (0.80 + 0.26 * hair)[:, None], c)
    else:
        c = mix(rgb("#15100E"), rgb("#54443A"), np.clip(hair * 1.9 - 0.74 + 0.22 * (tick - 0.5), 0, 1))     # black that turns brown in the light
        frill = 0.16 * (rough(X * 11 + 3 * Y, Y * 3.2, 1.0, 3) - 0.5) * 2
        bib = (np.hypot((X - 0.08 - 0.20 * np.clip(1.2 - Y, 0, 1)) / 0.33, (Y - 1.22) / 0.27) < 1 + frill * 1.5 + 0.55 * (np.sin(np.arctan2(Y - 1.30, X - 0.08) * 15 + 3 * hair) * np.clip(1.28 - Y, 0, 0.5))) & (Z > 0.12) & ~head
        wisps = ((np.abs(X + 0.02 + 0.45 * (1.05 - Y)) < 0.05 * np.clip((Y - 0.74) / 0.2, 0, 1) + 0.03 * hair) & (Y > 0.76) | (np.abs(X - 0.14 - 0.25 * (1.05 - Y)) < 0.05 * np.clip((Y - 0.68) / 0.2, 0, 1) + 0.03 * hair) & (Y > 0.70)) & (Y < 1.08) & (Z > 0.1)
        toes = (Y < 0.150 + 0.03 * tick) & (Z > 0.34) & (np.abs(X) < 0.31) | (Y < 0.165) & (Z > 0.26) & (np.abs(X) > 0.33) & (np.abs(X) < 0.60)
        tail_ = (X > 0.62) & (Y < 0.34) | (Y < 0.30) & (Z > 0.62) & (X > 0.30)
        c = np.where(((bib | wisps | toes) & ~tail_)[:, None], white * (0.70 + 0.40 * hair)[:, None], c)
    toe = (Y < 0.10) & (Z > 0.50) & (np.abs(np.modf(np.abs((np.abs(X) - 0.17) / 0.075 + 10.5))[0] - 0.5) < 0.09) & (np.abs(X) < 0.28)
    c = np.where(toe[:, None], c * 0.55, c)
    return c


def chain(x, y, z, way, thick):
    """A leg or a tail through the points of `way`, as thick at each as `thick` says."""
    d = None
    for i, (a, b) in enumerate(zip(way, way[1:])):
        e = stick(x, y, z, a, b, thick[i], thick[i + 1])
        d = e if d is None else melt(d, e, 0.03)
    return d


# where the head is in each pose, and which way it looks: (x, y, z), (turn, nod, tilt) in degrees
POSES = {"sit": None, "curl": ((-0.42, 0.40, 0.62), (14, 12, 16)), "loaf": ((0, 0.98, 0.50), (0, 0, 0)), "peek": ((0, 0, 0), (0, 0, 0)), "flop": ((-0.98, 0.44, 0.34), (6, 0, 62))}
TAILS = {"sit": [(0.35, 0.12, -0.20), (0.80, 0.10, 0.12), (0.76, 0.09, 0.46), (0.52, 0.09, 0.68)], "curl": [(0.70, 0.20, 0.25), (0.62, 0.15, 0.72), (0.20, 0.13, 0.98), (-0.20, 0.13, 1.02)],
         "loaf": [(0.45, 0.14, -0.40), (0.78, 0.12, 0.05), (0.72, 0.10, 0.48), (0.42, 0.10, 0.80)], "peek": None, "flop": [(0.95, 0.20, 0.05), (1.35, 0.13, 0.22), (1.55, 0.12, 0.55), (1.40, 0.12, 0.86)]}


class Cat:
    """One of them, in a pose. at: (x, y, z, size). turn: (to its left, nod, tilt) of the head in degrees. swing moves the tip
    of the tail, paw lifts a front paw to a place (x, y, z) of its own space, face turns the whole cat around, way is another
    tail, breath 0 to 1. closed, wide, gaze, lid: see face()."""

    def __init__(self, kind, at, pose="sit", head=None, turn=None, swing=0, paw=None, face=0, way=None, breath=0, mirror=False, closed=False, wide=0.058, gaze=(0, 0), lid=0.0, paws=True, ears=(0, 0), yawn=0.0, reach=None):
        """reach: {number of a limb: how far its paw goes from where it lies}"""
        self.ears, self.yawn, self.reach = tuple(ears), yawn, reach or {}
        self.paws, self.brows = paws, 1                          # brows = 0: under a hat
        self.kind, self.at, self.pose, self.swing, self.paw, self.face, self.breath, self.mirror = kind, at, pose, swing, paw, face, breath, mirror
        self.eyes = dict(closed=closed, wide=wide, gaze=gaze, lid=lid, ears=self.ears, yawn=yawn)
        y, z, self.k = HEAD[kind]
        place, look = POSES[pose] or ((0, y, z), (0, 0, 0))
        self.head, self.turn = head or place, turn or look
        self.way = [list(q) for q in (way or TAILS[pose] or [])]
        if self.way:
            self.way[-1][0] -= 0.05 * swing
            self.way[-1][1] += 0.05 * abs(swing)
            self.way[-1][2] += 0.05 * swing
        # the whole cat may look the other way; a head that is turned
        c, s = math.cos(math.radians(face)), math.sin(math.radians(face))
        self.whole = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
        y, n, t = (math.radians(q) for q in self.turn)
        Y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
        N = np.array([[1, 0, 0], [0, math.cos(n), -math.sin(n)], [0, math.sin(n), math.cos(n)]])
        T = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])
        self.R = Y @ N @ T                                       # from the head to the body

    def body(self, x, y, z):
        x0, y0, z0, s = self.at
        x, y, z = (x - x0) / s, (y - y0) / s, (z - z0) / s
        R = self.whole
        if self.face:
            x, z = R[0, 0] * x + R[0, 2] * z, R[2, 0] * x + R[2, 2] * z
        return (-x if self.mirror else x), y, z

    def skull(self, x, y, z):
        """Places on its head, from those of its body."""
        a, b, c = (x - self.head[0]) / self.k, (y - self.head[1]) / self.k, (z - self.head[2]) / self.k
        R = self.R
        return a * R[0, 0] + b * R[1, 0] + c * R[2, 0], a * R[0, 1] + b * R[1, 1] + c * R[2, 1], a * R[0, 2] + b * R[1, 2] + c * R[2, 2]

    def limbs(self):
        """Where the paws are, and their legs: (from, to)."""
        return [[a, tuple(np.add(b, self.reach[i])) if i in self.reach else b] for i, (a, b) in enumerate(self.rest())]

    def rest(self):
        if not self.paws:
            return [[(0, -1.0, -0.1), (0, -1.2, -0.1)]]
        if self.pose == "sit":
            out = [[(s * 0.18, 0.85, 0.16), (s * 0.165, 0.12, 0.40)] for s in (-1, 1)]
            if self.paw is not None:
                i = 0 if self.paw[0] < 0 else 1
                out[i] = [((-1 if i == 0 else 1) * 0.24, 0.84, 0.20), tuple(self.paw)]
            return out
        if self.pose == "peek":
            out = [[(s * 0.34, -0.26, -0.02), (s * 0.36, -0.37, 0.40)] for s in (-1, 1)]
            if self.paw is not None:
                out[0 if self.paw[0] < 0 else 1] = [(math.copysign(0.36, self.paw[0]), -0.42, 0.10), tuple(self.paw)]
            return out
        if self.pose == "flop":
            u = 0.05 * self.breath
            return [[(-0.50, 0.42, 0.22), (-0.56, 0.52 + u, 0.72)], [(-0.36, 0.22, 0.25), (-0.30, 0.16, 0.82)], [(0.55, 0.40, 0.18), (0.42, 0.50 - u, 0.72)], [(0.62, 0.20, 0.20), (0.74, 0.15, 0.80)]]
        if self.pose == "curl":
            return [[(-0.10, 0.18, 0.70), (-0.40, 0.09, 0.98)]]
        return [[(s * 0.18, 0.20, 0.55), (s * 0.15, 0.08, 0.80)] for s in (-1, 1)]

    def trunk(self, x, Y, z):
        long, q, g, b = self.kind == BLACK, np.abs(x), self.pose, 0.022 * self.breath
        if g == "sit":
            d = ball(x, Y - 0.62, z + 0.16, 0.58, 0.72, 0.52)
            d = melt(d, ball(x, Y - 1.02, z - 0.06, 0.41, 0.54, 0.34), 0.16)
            d = melt(d, ball(q - 0.42, Y - 0.32, z + 0.02, 0.30, 0.33, 0.44), 0.10)
            d = melt(d, ball(q - 0.27, Y - 0.92, z - 0.06, 0.19, 0.32, 0.22), 0.10)
            d = np.minimum(d, ball(q - 0.47, Y - 0.075, z - 0.38, 0.120, 0.080, 0.180))
            if long:
                d = melt(d, ball(x, Y - 1.20, z - 0.10, 0.52, 0.36, 0.38), 0.12)
                d = melt(d, ball(q - 0.40, Y - 1.46, z - 0.08, 0.17, 0.24, 0.20), 0.10)
            else:
                d = melt(d, ball(x, Y - 1.32, z - 0.08, 0.36, 0.20, 0.30), 0.10)
        elif g == "curl":
            d = ball(x, Y - 0.34, z, 1.00, 0.46 + b, 0.80)
            d = melt(d, ball(x - 0.48, Y - 0.40, z - 0.18, 0.50, 0.46 + b, 0.52), 0.12)         # haunch
            d = melt(d, ball(x + 0.45, Y - 0.34, z - 0.20, 0.50, 0.38, 0.48), 0.12)             # shoulder
        elif g == "loaf":
            d = ball(x, Y - 0.42, z + 0.10, 0.62, 0.50 + b, 0.78)
            d = melt(d, ball(x, Y - 0.56, z - 0.36, 0.44, 0.46, 0.36), 0.14)
            d = melt(d, ball(q - 0.42, Y - 0.26, z + 0.28, 0.28, 0.30, 0.42), 0.10)
        elif g == "flop":
            d = ball(x, Y - 0.36, z, 1.00, 0.38 + b, 0.42)
            d = melt(d, ball(x + 0.62, Y - 0.38, z - 0.10, 0.40, 0.34, 0.38), 0.10)
            d = melt(d, ball(x - 0.62, Y - 0.34, z - 0.04, 0.44, 0.36, 0.44), 0.10)
        else:
            d = ball(x, Y + 0.95, z + 0.10, 0.58, 0.80, 0.44)
        if g != "sit" and long:                                  # the ruff
            h = self.head
            d = melt(d, ball(x - h[0] * 0.86, Y - h[1] + (0.30 if g != "flop" else 0.02), z - h[2] + 0.22, 0.50, 0.38, 0.34), 0.12)
        for i, (a, e) in enumerate(self.limbs()):
            r = (0.165, 0.115) if long else (0.150, 0.105)
            d = melt(d, stick(x, Y, z, a, e, *r), 0.06)
            to = np.subtract(e, a) / np.linalg.norm(np.subtract(e, a))
            if g in ("flop",) or self.paw is not None and tuple(e) == tuple(self.paw):
                d = np.minimum(d, ball(x - e[0], Y - e[1], z - e[2], 0.130, 0.125, 0.130))
            else:
                d = np.minimum(d, ball(x - e[0], Y - e[1] + (0.035 if g == "sit" else 0), z - e[2] - 0.07, 0.130, 0.090, 0.165))
        return d

    def tail(self, x, Y, z):
        if not self.way:
            return np.full(np.shape(x), 9.0, F)
        n = len(self.way)
        side = -1 if self.pose == "sit" and self.kind == GRAY and not self.mirror else 1
        w = np.interp(np.linspace(0, 1, n), [0, 0.35, 0.8, 1], [0.15, 0.20, 0.22, 0.12] if self.kind == BLACK else [0.095, 0.095, 0.092, 0.085])
        return chain(x * side, Y, z, self.way, w)

    def dist(self, x, y, z):
        """Far from the cat it is enough to know that it is far."""
        x0, y0, z0, s = self.at
        ends = [(0, 0, 0), (0.9, 0.2, 0), (0, 1.2, 0)] + [tuple(np.add(self.head, (0, 0.55, 0.2)))] + [tuple(q) for q in self.way] + [e for _, e in self.limbs()]
        reach = max(np.linalg.norm(np.subtract(e, (0, 0.8, 0))) for e in ends) + 0.45
        x, y, z = np.broadcast_arrays(x, y, z)
        far = np.sqrt((x - x0) ** 2 + (y - y0 - 0.8 * s) ** 2 + (z - z0) ** 2) - reach * s
        near = far < 0.9
        if near.any():
            far[near] = self.shape(x[near], y[near], z[near])
        return far

    def shape(self, x, y, z):
        x, Y, z = self.body(x, y, z)
        long = self.kind == BLACK
        t, l = self.trunk(x, Y, z), self.tail(x, Y, z)
        d = np.minimum(t, l)
        a = np.arctan2(z, x)
        if long:
            fur = 0.13 * (rough(x * 5 + 0.4 * np.sin(Y * 6), Y * 2.4, z * 5, 3) - 0.5) + 0.030 * np.sin(a * 36 + 5 * rough(x * 3, Y * 3, z * 3))
        else:
            fur = 0.022 * (rough(x * 15, Y * 9, z * 15, 2) - 0.5)
        near = np.min([np.sqrt((x - e[0]) ** 2 + (Y - e[1]) ** 2 + (z - e[2]) ** 2) for _, e in self.limbs()], 0)
        d = d + fur * (0.2 + 0.8 * step(0.14, 0.28, near)) * np.where(l < t, 0.6, 1)
        u, v, w = self.skull(x, Y, z)
        h = skull(u, v, w, self.kind, self.ears, self.yawn) * self.k
        if long:
            h = h + 0.05 * (rough(u * 6, v * 4, w * 6, 2) - 0.5) * step(0.30, 0.45, np.hypot(u, v + 0.05)) * (v < 0.25)
        return np.minimum(d, h) * self.at[3] * (0.66 if long else 0.82)

    def coat(self, p, n):
        x, Y, z = self.body(*p.T)
        kind, g = self.kind, self.pose
        u, v, w = self.skull(x, Y, z)
        t, l = self.trunk(x, Y, z), self.tail(x, Y, z)
        head = skull(u, v, w, kind, self.ears, self.yawn) * self.k < np.minimum(t, l) + 0.012
        tick = chance(np.floor(x * 58), np.floor(Y * 34), np.floor(z * 40))
        hair = rough(x * 15 + 2 * np.sin(Y * 5), Y * 6, z * 15, 3)
        black, white = rgb("#16120F"), rgb("#FFFCF5") * (0.78 + 0.28 * hair)[:, None]
        tail = l < t
        if g == "sit":
            c = sitting(x, Y, z, kind, tick, hair, head)
            if self.way != [list(q) for q in TAILS["sit"]] or kind == GRAY:
                plain = mix(rgb("#4E4236"), rgb("#A8916F"), np.clip(0.55 * hair + 0.62 * tick - 0.08, 0, 1)) if kind == GRAY else c
                c = np.where(tail[:, None], plain, c)
        else:
            if kind == GRAY:
                c = mix(rgb("#4E4236"), rgb("#A8916F"), np.clip(0.55 * hair + 0.62 * tick - 0.08, 0, 1))
                if g == "curl":
                    bend = np.arctan2(z + 0.15, x) * 13 + 3.0 * rough(x * 3, Y * 3, z * 3) + 2.0 * Y
                else:
                    bend = x * 26 + 4.0 * (Y - 0.4) ** 2 + 3.4 * rough(x * 3, Y * 3, z * 3) if g == "flop" else np.abs(x) * 6 - z * 22 + 3.4 * rough(x * 3, Y * 3, z * 3)
                c = np.where((np.sin(bend) > 0.05 + 0.45 * tick)[:, None], mix(black, rgb("#3A3026"), tick), c)
                spine = (Y > 0.66) & (np.abs(np.hypot(x, z + 0.1) - 0.36) < 0.06) if g == "curl" else np.zeros(len(x), bool)
                c = np.where(spine[:, None], black, c)
            else:
                c = mix(rgb("#15100E"), rgb("#54443A"), np.clip(hair * 1.9 - 0.74 + 0.22 * (tick - 0.5), 0, 1))
            h = np.array(self.head)
            down = self.R @ np.array([0.0, -0.42, 0.16]) * self.k       # under the chin
            r = np.sqrt(((x - h[0] - down[0]) / 1.05) ** 2 + (Y - h[1] - down[1]) ** 2 + (z - h[2] - down[2]) ** 2)
            bib = r < (0.36 if kind == GRAY else 0.27) + 0.22 * (rough(x * 9, Y * 4, z * 6, 3) - 0.5)
            if g == "flop":
                bib |= (z > 0.24 + 0.1 * hair) & (np.abs(x + 0.05) < 0.62) & (kind == GRAY)
            c = np.where((bib & ~tail)[:, None], white, c)
        for a, e in self.limbs():                                # white paws; the tabby has white legs
            r = np.sqrt((x - e[0]) ** 2 + (Y - e[1]) ** 2 + (z - e[2]) ** 2)
            to = np.subtract(a, e) / np.linalg.norm(np.subtract(a, e))
            up_ = (x - e[0]) * to[0] + (Y - e[1]) * to[1] + (z - e[2]) * to[2]
            off = np.sqrt(np.maximum(r * r - up_ * up_, 0))
            long_ = 0.42 if kind == GRAY else 0.13 + 0.05 * tick
            c = np.where((((off < 0.18) & (up_ < long_) & (r < 0.5)) & ~tail)[:, None], white, c)
            if g == "flop":                                      # the pads under its paws
                X, W = x - e[0], Y - e[1]
                pad = (z > e[2] + 0.085) & ((np.hypot(X, (W + 0.025) * 1.2) < 0.048) | (np.hypot(np.abs(np.abs(X) - 0.028) - 0.028, W - 0.062 + 1.8 * np.abs(X) ** 1.5) < 0.019))
                c = np.where(pad[:, None], rgb("#E8909A") if a[1] > 0.3 or kind == GRAY else rgb("#3A2A2E"), c)
            elif r.min() < 0.3:
                X = x - e[0]
                toe = (z > e[2] + 0.08) & (r < 0.26) & (Y < e[1] + 0.02) & (np.abs(np.abs(X) - 0.036) < 0.010)
                c = np.where(toe[:, None], c * 0.55, c)
        if kind == GRAY and self.way:                            # rings, and a black tip
            way = np.array(self.way)
            side = -1 if g == "sit" and not self.mirror else 1
            P = np.stack([x * side, Y, z], 1)
            best, far, run = np.full(len(x), 9.0), np.zeros(len(x)), 0.0
            for a, b in zip(way, way[1:]):
                e = b - a
                s = np.clip(((P - a) @ e) / (e @ e), 0, 1)
                r = np.linalg.norm(P - a - s[:, None] * e, axis=1)
                far, best = np.where(r < best, run + s * np.linalg.norm(e), far), np.minimum(best, r)
                run += np.linalg.norm(e)
            c = np.where((tail & ((np.sin(far * 32) > 0.05) | (far > run - 0.20)))[:, None], black, c)
        emit = np.zeros_like(p)
        if head.any():
            m = n[head] @ self.whole.T
            if self.mirror:
                m[:, 0] = -m[:, 0]
            c = c.astype(F)
            c[head], emit[head] = face(-u[head] if self.mirror else u[head], v[head], w[head], (m @ self.R)[:, 2], kind, tick[head], hair[head], **self.eyes)
        return c, emit

    def out(self, q):
        """From a place on its head to one in the room."""
        b = self.R @ np.array(q) * self.k + np.array(self.head)
        if self.mirror:
            b[0] = -b[0]
        b = self.whole.T @ b
        return [b[i] * self.at[3] + self.at[i] for i in range(3)]


def cat(x, y, z, kind, at, swing=0):
    """A cat that sits and looks at us."""
    return Cat(kind, at, swing=swing).dist(x, y, z)


def coat(p, n, kind, at, closed=False, wide=0.058):
    return Cat(kind, at, closed=closed, wide=wide).coat(p, n)


def whiskers(p, on, FINE, cats, light=0.92, hidden=None):
    """Drawn hair by hair: long and white, also over the eyes. cats: a list of Cat, or {kind: at}."""
    for one in [Cat(k, a) for k, a in cats.items()] if isinstance(cats, dict) else cats:
        if (one.whole.T @ one.R @ np.array([0, 0, 1.0]))[2] < -0.05:         # its face looks away from us
            continue
        kind = one.kind
        far, many, c = (0.46, 5, (1.0, 0.99, 0.95)) if kind == GRAY else (0.68, 7, (1.0, 1.0, 1.0))
        for side in (-1, 1):
            hairs = []
            for i in range(many):
                t = i / (many - 1)
                g = 0.30 - 1.25 * t
                l = far * (1 - 0.35 * abs(t - 0.45) + 0.12 * float(chance(i, side + 2, kind)))
                hairs.append(((0.135 + 0.07 * (i % 2), -0.125 - 0.105 * t, 0.42), (0.125 + 0.55 * l * math.cos(g * 0.6), -0.150 + 0.50 * l * math.sin(g * 0.6) + 0.04, 0.46), (0.125 + l * math.cos(g), -0.17 + l * math.sin(g) - 0.10, 0.36)))
            for i in range((2 if kind == BLACK else 1) * one.brows):
                hairs.append(((0.12 + 0.045 * i, 0.150, 0.34), (0.15 + 0.04 * i, 0.27, 0.38), (0.22 + 0.075 * i, 0.40 - 0.02 * i, 0.32)))
            for a, b, e in hairs:
                last = None
                for j in range(140):
                    t = j / 139
                    q = [(1 - t) ** 2 * a[m] + 2 * t * (1 - t) * b[m] + t * t * e[m] for m in range(3)]
                    X, Y = FINE.spot(*one.out((side * q[0], q[1], q[2])))
                    i_, j_ = int(FINE.wide / 2 + X / FINE.cell), int(FINE.up + Y / FINE.cell)
                    if (i_, j_) != last and 0 <= i_ < FINE.wide and 0 <= j_ < p.shape[0] and not (hidden is not None and hidden[j_, i_]):
                        a_ = (0.25 + 2.2 * t if t < 0.27 else 0.86 - 0.45 * (t - 0.27)) * (1.0 if kind == BLACK else 0.80)
                        p[j_, i_] = p[j_, i_] * (1 - a_) + np.array(c) * a_ * light
                        on[j_, i_] = True
                        last = (i_, j_)


class Stage:
    """Draws the cats in smaller pixels over a room, and what they do. build(state) gives the Scene, cast(state) the cats in
    it; state is a dict of what is different from the quiet picture."""

    def __init__(self, shot, build, cast, up, down, wide, light=0.95, fine=0.75, room=None, back=None):
        self.shot = Shot(shot.at, shot.eye, shot.floor, shot.scale / fine, up, down, wide, shot.cell * fine)
        self.build, self.cast, self.light, self.back = build, cast, light, back
        self.near, self.on = self.close({})
        if room is not None:                                     # big pixels at the edge of a cat must not look out from under it
            s, wider = self.shot, self.on.copy()
            for _ in range(3):
                wider = grown(wider)
            off = np.zeros(self.on.shape)
            for dy in (0.04, 0.96):
                for dx in (0.04, 0.96):
                    y = np.clip(np.floor((np.arange(up + down) + dy - up) * fine + shot.up).astype(int), 0, shot.up + shot.down - 1)
                    x = np.clip(np.floor((np.arange(wide) + dx - wide / 2) * fine + shot.wide / 2).astype(int), 0, shot.wide - 1)
                    off = np.maximum(off, np.abs(self.near - room[y][:, x]).sum(-1))
            self.on |= wider & (off > 0.12)

    def close(self, state):
        cats = self.cast(state)
        p, _, _ = self.shot.take(self.build(state), self.back, 2)
        only = self.build({**state, "alone": True})             # just where the cats are, not how they look
        only.light = lambda p, d, h: np.zeros((len(p), 3), F)
        _, c, _ = self.shot.take(only, None, 2)
        on = c > 0.4
        whiskers(p, on, self.shot, cats, self.light)
        return p, on

    def pics(self, times=3):
        return [(self.near, self.on)] * times

    def layers(self, sheet, depth=0.4):
        return self.shot.cut(sheet, sheet.rows(self.near, self.on, 0.012), depth)

    def act(self, sheet, every, state, *keys, depth=0.4, least=0.08, over=None):
        """What looks different in this state, there while the keys (time, 0 or 1) say so. over: the state it changes."""
        p, on = self.close(state)
        change = np.abs(p - (self.close(over)[0] if over else self.near)).sum(-1)
        new = change > least
        n = np.pad(new, 1).astype(int)
        new &= n[:-2, 1:-1] + n[2:, 1:-1] + n[1:-1, :-2] + n[1:-1, 2:] + n[:-2, :-2] + n[2:, 2:] + n[:-2, 2:] + n[2:, :-2] > 1
        new, out = grown(new), []
        for y0, y1, x0, x1 in islands(new):
            one = np.zeros_like(new)
            one[y0:y1, x0:x1] = new[y0:y1, x0:x1]
            out += self.shot.cut(sheet, sheet.rows(p, one, 0.012), depth, moves=[move("alpha", every, *keys, ease="step")])
        return out


def grown(m):
    """A mask, one pixel wider all around."""
    n = np.pad(m, 1)
    return n[1:-1, 1:-1] | n[:-2, 1:-1] | n[2:, 1:-1] | n[1:-1, :-2] | n[1:-1, 2:]


def islands(m, gap=3, deep=3):
    """Boxes (y0, y1, x0, x1) around the parts of a mask that lie apart."""
    ys, xs = np.where(m)
    if not len(ys):
        return []
    box_ = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)
    y0, y1, x0, x1 = box_
    best = None
    for axis in (0, 1):
        on = np.where(m[y0:y1, x0:x1].any(1 - axis))[0]
        d = np.diff(on)
        if len(d) and d.max() > gap and deep:
            other = (x1 - x0) if axis == 0 else (y1 - y0)
            if best is None or d.max() * other > best[0]:
                best = (d.max() * other, axis, on[d.argmax()] + 1)
    if best is None or best[0] < 150:
        return [box_]
    a, b = np.zeros_like(m), np.zeros_like(m)
    if best[1] == 0:
        k = y0 + best[2]
        a[:k], b[k:] = m[:k], m[k:]
    else:
        k = x0 + best[2]
        a[:, :k], b[:, k:] = m[:, :k], m[:, k:]
    return islands(a, gap, deep - 1) + islands(b, gap, deep - 1)


def home(shot, build, cast, up=218, down=14, wide=288, wall=(4, 40), light=0.95, between=(), keep=()):
    """The quiet picture of a room and the cats in it: (stage, sheet, layers, the plain color of its wall). between: layers
    that pass behind the cats; keep: colors that must not get lost."""
    pic, cover, _ = shot.take(build({}))
    mask = cover > 0.5
    plain = plain_wall(pic, mask, *wall)
    stage = Stage(shot, build, cast, up, down, wide, light, room=pic)
    sheet = Sheet([(pic, mask)] + stage.pics(), 91, (plain, *keep))
    return stage, sheet, shot.cut(sheet, sheet.rows(pic, mask), 0.4) + list(between) + stage.layers(sheet), plain


def dress(p, n, m, base, emit, cats, first=80):
    """Puts the coats on: cat i has the material first + i."""
    for i, one in enumerate(cats):
        f = m == first + i
        if f.any():
            base[f], emit[f] = one.coat(p[f], n[f])
