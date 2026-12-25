"""Two cats who sit and look at us, with every marking in its place: GRAY, a plump tabby with white, and BLACK, with long hair.
cat() is their shape, coat() their colors, whiskers() draws those hair by hair. at: (x, y, z, size)."""
import math
import numpy as np
from paint import *

GRAY, BLACK = 4, 5                                               # materials
HEAD = {GRAY: (1.70, 0.20, 0.94), BLACK: (1.68, 0.22, 0.98)}     # how high and how far forward the head is, its size




def cat(x, y, z, kind, at, swing=0):
    """A cat that sits and looks at us. GRAY is a plump tabby with short hair, BLACK has long hair, a ruff and a bushy tail."""
    long = kind == BLACK
    x0, y0, z0, s = at
    x, Y, z = (x - x0) / s, (y - y0) / s, (z - z0) / s
    q = np.abs(x)
    d = ball(x, Y - 0.62, z + 0.16, 0.58, 0.72, 0.52)
    d = melt(d, ball(x, Y - 1.02, z - 0.06, 0.41, 0.54, 0.34), 0.16)
    d = melt(d, ball(q - 0.42, Y - 0.32, z + 0.02, 0.30, 0.33, 0.44), 0.10)
    d = melt(d, ball(q - 0.27, Y - 0.92, z - 0.06, 0.19, 0.32, 0.22), 0.10)               # shoulders
    d = melt(d, stick(q, Y, z, (0.18, 0.85, 0.16), (0.165, 0.12, 0.40), 0.150, 0.105), 0.06)
    d = np.minimum(d, ball(q - 0.17, Y - 0.085, z - 0.47, 0.130, 0.090, 0.165))
    d = np.minimum(d, ball(q - 0.47, Y - 0.075, z - 0.38, 0.120, 0.080, 0.180))         # hind feet
    side = -1 if kind == GRAY else 1
    way = [(0.35, 0.12, -0.20), (0.80, 0.10, 0.12), (0.76, 0.09, 0.46), (0.52 - 0.05 * swing, 0.09 + 0.05 * abs(swing), 0.68 + 0.05 * swing)]
    e = None
    for i, (a, b) in enumerate(zip(way, way[1:])):
        c = stick(x * side, Y, z, a, b, (0.17, 0.20, 0.22)[i] if long else 0.095, (0.20, 0.22, 0.12)[i] if long else 0.090)
        e = c if e is None else np.minimum(e, c)
    d = np.minimum(d, e)
    yc, zc, k = HEAD[kind]
    if long:                                                     # the ruff
        d = melt(d, ball(x, Y - 1.20, z - 0.10, 0.52, 0.36, 0.38), 0.12)
        d = melt(d, ball(q - 0.40, Y - 1.46, z - 0.08, 0.17, 0.24, 0.20), 0.10)
    else:
        d = melt(d, ball(x, Y - 1.32, z - 0.08, 0.36, 0.20, 0.30), 0.10)
    u, v, w = x / k, (Y - yc) / k, (z - zc) / k
    p = np.abs(u)
    h = ball(u, v - 0.02, w, 0.44, 0.37, 0.39)
    h = melt(h, ball(p - 0.21, v + 0.10, w - 0.13, 0.26, 0.23, 0.26), 0.08)
    h = melt(h, ball(p - 0.095, v + 0.175, w - 0.35, 0.120, 0.092, 0.115), 0.05)
    h = melt(h, stick(u, v, w, (0, 0.12, 0.33), (0, -0.105, 0.455), 0.095, 0.058), 0.05)
    h = melt(h, ball(u, v + 0.27, w - 0.31, 0.10, 0.07, 0.10), 0.05)
    a_, b_ = spin(p - 0.265, v - 0.30, -24 if kind == GRAY else -17)
    ear = np.maximum(np.maximum(np.abs(a_) * 0.90 + b_ * 0.42 - 0.165, -0.24 - b_), np.abs(w + 0.03) - 0.045)
    ear = np.maximum(ear, -np.maximum(np.maximum(np.abs(a_) * 0.90 + b_ * 0.42 - 0.128, -0.10 - b_), -0.02 - w)) * 0.75   # hollow in front
    d = np.minimum(np.minimum(d, h * k), melt(h, ear, 0.04) * k)
    a = np.arctan2(z, x)
    face = np.exp(-((u / 0.34) ** 2 + ((v + 0.03) / 0.30) ** 2)) * (w > 0.1)
    fur = (0.13 * (rough(x * 5 + 0.4 * np.sin(Y * 6), Y * 2.4, z * 5, 3) - 0.5) + 0.030 * np.sin(a * 36 + 5 * rough(x * 3, Y * 3, z * 3)) * (Y < 1.5)) if long else 0.022 * (rough(x * 15, Y * 9, z * 15, 2) - 0.5)
    return (d + fur * (1 - np.clip(face * 1.3, 0, 1)) * (1 - 0.8 * step(0.22, 0.34, v)) * (1 - 0.75 * step(0.24, 0.10, Y) * (z > 0.2) * (q < 0.62))) * s * (0.66 if long else 0.82)


def seg(u, v, a, b, wide0, wide1):
    """A brush stroke from a to b on the face."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(u - a[0] - dx * t, v - a[1] - dy * t) < wide0 + (wide1 - wide0) * t


def coat(p, n, kind, at, closed=False, wide=0.058):
    """The markings of each cat: colors, and what shines in its eyes."""
    x0, y0, z0, s = at
    X, Y, Z = (p[:, 0] - x0) / s, (p[:, 1] - y0) / s, (p[:, 2] - z0) / s
    yc, zc, k = HEAD[kind]
    u, v, w = X / k, (Y - yc) / k, (Z - zc) / k
    q = np.abs(u)
    emit = np.zeros_like(p)
    head = (v > -0.36) & (np.hypot(u / 0.66, v / 0.95) < 1) & (w > -0.42) & ((v > -0.30) | (w > 0.16) & (q < 0.24))
    front = head & (w > 0.05)
    tick = chance(np.floor(X * 58), np.floor(Y * 34), np.floor(Z * 40))
    hair = rough(X * 15 + 2 * np.sin(Y * 5), Y * 6, Z * 15, 3)
    black, white = rgb("#16120F"), rgb("#FFFCF5")
    if kind == GRAY:
        c = mix(rgb("#4E4236"), rgb("#A8916F"), np.clip(0.55 * hair + 0.62 * tick - 0.08, 0, 1))       # every hair has a light band
        bend = np.where(np.abs(X) > 0.30, np.abs(X) * 30 - 5.0 * (Y - 0.75) ** 2 + 3.4 * rough(X * 3, Y * 3, Z * 3), Y * 30 + 2.2 * rough(X * 3, Y * 3, Z * 3))
        stripe = (np.sin(bend) > 0.02 + 0.45 * tick) & ~head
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
        # the face
        fur = mix(rgb("#54463A"), rgb("#B49A78"), np.clip(0.5 * hair + 0.62 * tick - 0.05, 0, 1))
        c = np.where(head[:, None], fur, c)
        bridge = front & (q < 0.085) & (v < 0.10)
        c = np.where(bridge[:, None], mix(rgb("#6A4C32"), rgb("#96734C"), 0.5 * hair + 0.5 * tick), c)
        crown = head & (v > 0.23 + 0.55 * np.clip(q - 0.13, 0, 1) + 0.04 * tick) & (q < 0.27)
        lines = np.zeros(len(p), bool)
        for a, b, w0, w1 in (((0.030, 0.30), (0.022, 0.13), 0.020, 0.008), ((0.085, 0.30), (0.070, 0.15), 0.020, 0.010), ((0.155, 0.29), (0.115, 0.12), 0.022, 0.012), ((0.225, 0.27), (0.200, 0.17), 0.018, 0.008), ((0.115, 0.12), (0.090, 0.05), 0.012, 0.010),
                             ((0.300, 0.035), (0.460, 0.030), 0.016, 0.030), ((0.290, -0.075), (0.430, -0.110), 0.012, 0.022), ((0.250, -0.130), (0.370, -0.190), 0.010, 0.018), ((0.330, 0.150), (0.430, 0.120), 0.012, 0.022)):
            lines |= seg(q, v, a, b, w0, w1)
        c = np.where((crown | front & lines & (tick > 0.10))[:, None], mix(black, rgb("#2E261E"), tick), c)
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
        c = mix(rgb("#15100E"), rgb("#54443A"), np.clip(hair * 1.9 - 0.74 + 0.22 * (tick - 0.5), 0, 1))     # black that turns brown in the light
        c = np.where(head[:, None], mix(rgb("#100E10"), rgb("#4A4248"), np.clip(hair * 1.7 - 0.62 + 0.25 * (tick - 0.5), 0, 1)), c)
        frill = 0.16 * (rough(X * 11 + 3 * Y, Y * 3.2, 1.0, 3) - 0.5) * 2
        bib = (np.hypot((X - 0.08 - 0.20 * np.clip(1.2 - Y, 0, 1)) / 0.33, (Y - 1.22) / 0.27) < 1 + frill * 1.5 + 0.55 * (np.sin(np.arctan2(Y - 1.30, X - 0.08) * 15 + 3 * hair) * np.clip(1.28 - Y, 0, 0.5))) & (Z > 0.12) & ~head
        wisps = ((np.abs(X + 0.02 + 0.45 * (1.05 - Y)) < 0.05 * np.clip((Y - 0.74) / 0.2, 0, 1) + 0.03 * hair) & (Y > 0.76) | (np.abs(X - 0.14 - 0.25 * (1.05 - Y)) < 0.05 * np.clip((Y - 0.68) / 0.2, 0, 1) + 0.03 * hair) & (Y > 0.70)) & (Y < 1.08) & (Z > 0.1)
        toes = (Y < 0.150 + 0.03 * tick) & (Z > 0.34) & (np.abs(X) < 0.31) | (Y < 0.165) & (Z > 0.26) & (np.abs(X) > 0.33) & (np.abs(X) < 0.60)
        tail_ = (X > 0.62) & (Y < 0.34) | (Y < 0.30) & (Z > 0.62) & (X > 0.30)
        c = np.where(((bib | wisps | toes) & ~tail_)[:, None], white * (0.70 + 0.40 * hair)[:, None], c)
        soft = front & (q < 0.075) & (v < -0.02) & (v > -0.12)
        c = np.where(soft[:, None], rgb("#3A353C") * (0.8 + 0.4 * hair)[:, None], c)
        eyes, rim, deep, nose, lip = ("#FFEE7E", "#E0B436"), "#B88C2E", "#080608", "#5A4C50", "#050405"
    toe = (Y < 0.10) & (Z > 0.50) & (np.abs(np.modf(np.abs((np.abs(X) - 0.17) / 0.075 + 10.5))[0] - 0.5) < 0.09) & (np.abs(X) < 0.28)
    c = np.where(toe[:, None], c * 0.55, c)
    # the ears: hair in front of pink skin, a tan rim
    a_, b_ = spin(q - 0.265, v - 0.30, -24 if kind == GRAY else -17)
    inside = head & (np.abs(a_) * 0.90 + b_ * 0.42 < 0.128) & (b_ > -0.10) & (w > -0.10) & (n[:, 2] > 0.3) & (v > 0.24)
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
        pupil = front & (np.hypot(e / wide, f / 0.066) < 1)
        c = np.where(pupil[:, None], rgb("#07080A"), c)
        g = u - np.sign(u) * 0.182
        hi = front & ((np.hypot(g + 0.026, f - 0.036) < 0.021) | (np.hypot(g - 0.032, f + 0.040) < 0.011))
        emit = np.where((ball_ & ~pupil)[:, None], c * 0.42, emit)
        emit = np.where(hi[:, None], rgb("#FFFFFF"), emit)
    tip = front & (w > 0.30) & (np.abs(u) < 0.058 * np.clip((v + 0.172) / 0.052, 0, 1)) & (v < -0.104)
    c = np.where(tip[:, None], rgb(nose), c)
    hole = front & (w > 0.30) & (np.hypot(q - 0.026, v + 0.138) < 0.010)
    c = np.where(hole[:, None], rgb("#B0705A") if kind == GRAY else rgb("#0A0608"), c)
    mouth = front & (w > 0.25) & (((q < 0.007) & (v < -0.168) & (v > -0.212)) | (np.abs(np.hypot(q - 0.045, v + 0.200) - 0.046) < 0.009) & (v < -0.205))
    c = np.where(mouth[:, None], rgb(lip), c)
    return c, emit


def whiskers(p, on, FINE, cats, light=0.92):
    """Drawn hair by hair: long and white, also over the eyes."""
    for kind, far, many, c in ((GRAY, 0.46, 5, (1.0, 0.99, 0.95)), (BLACK, 0.68, 7, (1.0, 1.0, 1.0))):
        x0, y0, z0, s = cats[kind]
        yc, zc, k = HEAD[kind]
        for side in (-1, 1):
            hairs = []
            for i in range(many):
                t = i / (many - 1)
                g = 0.30 - 1.25 * t
                l = far * (1 - 0.35 * abs(t - 0.45) + 0.12 * float(chance(i, side + 2, kind)))
                hairs.append(((0.135 + 0.07 * (i % 2), -0.125 - 0.105 * t, 0.42), (0.125 + 0.55 * l * math.cos(g * 0.6), -0.150 + 0.50 * l * math.sin(g * 0.6) + 0.04, 0.46), (0.125 + l * math.cos(g), -0.17 + l * math.sin(g) - 0.10, 0.36)))
            for i in range(2 if kind == BLACK else 1):
                hairs.append(((0.12 + 0.045 * i, 0.150, 0.34), (0.15 + 0.04 * i, 0.27, 0.38), (0.22 + 0.075 * i, 0.40 - 0.02 * i, 0.32)))
            for a, b, e in hairs:
                last = None
                for j in range(140):
                    t = j / 139
                    q = [(1 - t) ** 2 * a[m] + 2 * t * (1 - t) * b[m] + t * t * e[m] for m in range(3)]
                    X, Y = FINE.spot(x0 + side * q[0] * k * s, y0 + (yc + q[1] * k) * s, z0 + (zc + q[2] * k) * s)
                    i_, j_ = int(FINE.wide / 2 + X / FINE.cell), int(FINE.up + Y / FINE.cell)
                    if (i_, j_) != last and 0 <= i_ < FINE.wide and 0 <= j_ < p.shape[0]:
                        a_ = (0.25 + 2.2 * t if t < 0.27 else 0.86 - 0.45 * (t - 0.27)) * (1.0 if kind == BLACK else 0.80)
                        p[j_, i_] = p[j_, i_] * (1 - a_) + np.array(c) * a_ * light
                        on[j_, i_] = True
                        last = (i_, j_)
