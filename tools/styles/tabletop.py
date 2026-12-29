"""Paper and Steel: things from a desk, as good desktop pictures looked when screens first had room for them. The kit and the first six are in desk.py.
  python3 tools/styles/try.py tabletop <picture.png>"""
import numpy as np
from functools import lru_cache
from PIL import Image
import desk as dk
import glossy as pg
from desk import *

X, Y = dk.X0, dk.Y0
THINGS = (phone, mail, files, photos, settings, music)


def put(s, d, t, side, *c, at=None, ax=None, k=None):      # a flat thing with thickness, its light from the far edge to the near one
    s.shadow(d, t + .012, .016, .46); s.lay(aa(d - .0025), side); s.slab(d, t, side); f = ramp(at, *c) if at is not None else np.zeros((N, N, 3)) + rgb(c[0]); s.lay(aa(d), f if k is None else f * k[..., None]); s.edge(d, .8); return s

def pen(s, x0, y0, x1, y1, r, col, tip="wood", band="#D9DEE2"):    # from the tip to the end
    L = np.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; u = (dk.X - x0) * ux + (dk.Y - y0) * uy; v = -(dk.X - x0) * uy + (dk.Y - y0) * ux
    if ux < 0: v = -v
    q = v / r * .5 + .5; cone = r * 3.6; w = r * np.clip(u / cone, .06, 1); d = np.maximum(np.maximum(np.abs(v) - w, -u), u - L); s.shadow(d, .026, .013, .5)
    s.lay(aa(d), ramp(q, *col)); c = np.maximum(d, u - cone)
    if tip == "wood": s.tint(aa(c), ramp(v / np.maximum(w, 1e-4) * .5 + .5, "#FBE3BC", "#D7A766", "#9A6A34")); s.tint(aa(np.maximum(d, u - cone * .33)), col[1])
    else: s.tint(aa(c), ramp(v / np.maximum(w, 1e-4) * .5 + .5, "#FFFFFF", "#AEB6BD", "#565F67")); 
    b = np.maximum(d, np.abs(u - L * .86) - .014); s.tint(aa(b), ramp(q, "#FFFFFF", band, "#6C757D")); 
    if tip == "wood": s.tint(aa(np.maximum(d, L * .885 - u)), ramp(q, "#F7B7AE", "#D9695C", "#9A352B"))
    s.tint(np.exp(-((q - .24) / .07) ** 2) * aa(np.maximum(d, cone - u)), "#FFFFFF", .55); return d

def ring(s, d, w, *c): g = np.gradient(blur(d, .003), axis=0) * N; s.lay(aa(np.abs(d) - w), ramp(.5 - .5 * g * np.sign(d), *c))

def messages():
    s = Ic(); small(1, .49, .50)
    for x, y, a, w, h, col, side, tx in ((.60, .37, 14, .285, .195, ("#FFFFFF", "#E4E8EC"), "#8D979F", 1), (.42, .62, -12, .335, .215, ("#7CC0F5", "#2B7FD6", "#1C5FB4"), "#123F7C", 0)):
        with On(x, y, a, .88) as (U, V):
            b = pg.box(0, 0, w, h, .110); t = pg.poly((-.02 if tx else -.16, h - .03), (.10 if tx else -.02, h - .03), (.16 if tx else -.24, h + .115)); m = np.clip(.02 - np.abs(b - t), 0, 1); d = np.minimum(b, t) - m * m * 9
            put(s, d, .026, side, *col, at=V / (2 * h) + .5)
            for i, l in enumerate((.72, .60, .42)): s.tint(aa(pg.box(-w * (1 - l) * .72, -.085 + .080 * i, w * l, .0125, .012)), "#8F9AA4" if tx else "#FFFFFF", .95)
    return s.done()

def camera():
    s = Ic(); small(1, .50, .50)
    with On(.50, .52, -11, .90) as (U, V):
        b = pg.box(0, .02, .400, .245, .055); h = pg.box(.02, -.225, .135, .055, .022); d = np.minimum(b, h); s.lay(aa(pg.box(-.265, -.235, .055, .035, .012)), ramp(U * 9 + 3, "#FFFFFF", "#7E8790")); put(s, d, .050, "#23282D", "#FAFBFC", "#DDE2E6", "#D3D9DE", at=(V + .28) / .5)
        g = np.maximum(b + .004, np.abs(V - .045) - .130); s.tint(aa(g), ramp((V + .09) / .26, "#2A2F36", "#13161A") * (1 + .16 * noise(31, 2.2, 2.2))[..., None]); s.tint(np.exp(-np.abs(g) / .003), "#0B0D0F", .6)
        q = pg.box(-.265, -.140, .075, .036, .008); s.tint(aa(q - .006), "#5D666E"); s.tint(aa(q), ramp(V * 10 + 1.9, "#FFFFFF", "#B9D3E8", "#F4F8FA")); s.tint(aa(pg.box(.03, -.215, .060, .030, .006)), "#1A2530"); s.tint(aa(pg.box(.02, -.223, .040, .010, .004)), "#7FA9CC", .8); s.tint(aa(pg.circ(.285, -.145, .018)), "#D8301F")
        for R, c in ((.205, ("#FFFFFF", "#7B848C")), (.186, ("#2A2F34", "#565F67")), (.150, ("#0E1012", "#2B3035")), (.112, ("#6E86B8", "#1B2350"))):
            q = pg.circ(.03, .050, R); 
            if R > .2: s.tint(blur(aa(down(q, .03)), .018) * aa(d - .02), "#000000", .6)
            s.lay(aa(q), ramp((V + .15) / .40, *c))
        q = np.hypot(U - .03, V - .05); s.lay(aa(pg.circ(.03, .05, .075)), ramp(q / .08, "#05060A", "#2A1C58", "#3E6FB0")); s.lay(aa(pg.circ(-.005, .010, .026)), "#FFFFFF", .85); s.lay(aa(pg.circ(.068, .092, .012)), "#BFD6FF", .6)
        for a in range(0, 360, 12): x, y = .03 + .195 * np.cos(np.radians(a)), .05 + .195 * np.sin(np.radians(a)); s.lay(aa(pg.circ(x, y, .0035)), "#59626A", .8)
    return s.done()

def maps():
    s = Ic()
    with On(.48, .53, -19, .82) as (U, V):
        w, h = .400, .300; f = (U + w) / (2 * w) * 4; k = np.floor(np.clip(f, 0, 3.99)); t = f - k; z = .018 * np.abs(((f + 1) % 2) - 1); d = np.maximum(np.abs(U) - w, np.abs(V + z) - h); W = V + z
        put(s, d, .010, "#A79F88", "#F4EFD8"); n = noise(41, 60, 60); s.tint(aa(d) * sm(.15, .55, n + 1.4 * (U + .1)), "#BFE0A6"); s.tint(aa(d) * sm(.0, .10, noise(43, 90, 90) * .06 - W - .13 + .30 * U), "#8EC5E8")
        for a, b, c, e in ((-.4, .05, .4, -.12), (-.18, -.3, -.06, .3), (.17, -.3, .11, .3), (-.4, .21, .4, .14)): q = pg.seg(a, b - .0, c, e, .0085); s.tint(aa(q - .004) * aa(d), "#C39A4E", .8); s.tint(aa(q) * aa(d), "#FFF7C9")
        p = [(-.31, .17), (-.15, .15), (-.10, .02), (.12, -.03), (.145, -.19)]; q = np.min([pg.seg(*p[i], *p[i + 1], .0095) for i in range(4)], 0); s.tint(aa(q) * (((U + V * .7) * 26 % 1) < .66), "#D22B20"); s.tint(aa(np.abs(pg.circ(.145, -.215, .030)) - .008), "#D22B20")
        s.tint(aa(d), ramp(np.where(k % 2 == 0, t, 1 - t), "#FFFFFF", "#6E674F"), .20); s.edge(d, .8)
    pen(s, .465, .690, .900, .255, .036, ("#FF9A8C", "#D22B20", "#7E130C")); return s.done()

def calendar():
    s = Ic()
    with On(.48, .52, 13, .90) as (U, V):
        w, h = .335, .335; d = pg.box(0, 0, w, h, .014); put(s, d, .040, "#2A3036", "#FFFFFF", "#F0EFEA", at=V / .7 + .5)
        for k in (.010, .020, .030): pass
        b = np.maximum(d, V + .165); s.tint(aa(b), ramp((V + .34) / .18, "#F0705E", "#C52B1E", "#A31B12")); s.tint(aa(np.abs(V + .165) - .002) * aa(d), "#6E100A", .7); s.tint(aa(pg.box(0, -.235, .150, .018, .004)), "#FFFFFF", .92)
        for j in range(5):
            for i in range(7):
                if (j, i) in ((0, 0), (0, 1), (4, 5), (4, 6)): continue
                s.tint(aa(pg.box(-.264 + .088 * i, -.105 + .088 * j, .029, .027, .004)), "#D88278" if i == 6 else "#8C979F", .9)
        x, y = -.264 + .088 * 3, -.105 + .088 * 2; a = np.arctan2(V - y, U - x); s.tint(aa(np.abs(np.hypot((U - x) / 1.15, V - y) - .058 - .004 * np.sin(a * 1.5)) - .0075), "#D22B20", .95)
        for x in (-.20, 0, .20): q = pg.circ(x, -.285, .017); s.tint(aa(q), "#3A0A06", .85); r_ = pg.seg(x, -.375, x, -.288, .0125); s.shadow(r_, .008, .006, .4); s.lay(aa(r_), ramp((U - x) / .025 + .5, "#FFFFFF", "#B9C1C8", "#5E676F"))
    pen(s, .610, .690, .905, .925, .034, ("#6C757D", "#2A2F34", "#0D0F11"), "metal", "#D22B20"); return s.done()

def clock():
    s = Ic(); small(1, .5, .5); d = circ(.5, .51, .415); s.shadow(d, .022, .020, .5); s.lay(aa(d - .003), "#4A535B"); s.lay(aa(d), ramp((dk.Y - .1) / .82, "#FFFFFF", "#C3CAD0", "#8D969E", "#D9DEE2")); s.rim(d); i = circ(.5, .51, .350); s.tint(aa(i - .008), ramp((dk.Y - .15) / .7, "#4F5860", "#FFFFFF")); s.tint(aa(i), ramp((dk.Y - .16) / .7, "#EFF1F2", "#FFFFFF"))
    s.tint(blur(aa(-i), .02) * aa(i) * sm(.75, .1, dk.Y), "#000000", .5)
    for k in range(60):
        a = np.radians(6 * k); r0 = .275 if k % 15 == 0 else .290 if k % 5 == 0 else .312; s.tint(aa(seg(.5 + r0 * np.cos(a), .51 + r0 * np.sin(a), .5 + .325 * np.cos(a), .51 + .325 * np.sin(a), .0115 if k % 15 == 0 else .0075 if k % 5 == 0 else .0025)), "#23292E")
    for a, r, w, c in ((-60 - 0, .175, .0165, "#1E2328"), (54, .265, .0125, "#1E2328"), (150, .285, .0045, "#D22B20")):
        a = np.radians(a); q = seg(.5 - .05 * np.cos(a), .51 - .05 * np.sin(a), .5 + r * np.cos(a), .51 + r * np.sin(a), w); s.tint(blur(aa(down(q, .014)), .008), "#000000", .35); s.tint(aa(q), c); s.tint(aa(q + w * .55), "#59636C" if c != "#D22B20" else c, .8)
    s.tint(aa(circ(.5, .51, .024)), "#D22B20"); s.tint(aa(circ(.496, .504, .008)), "#FFB3A8"); s.tint(aa(i) * sm(.01, -.01, dk.Y - .40 + .35 * (dk.X - .5) ** 2 * 3), "#FFFFFF", .28); return s.done()

def video():
    s = Ic(); small(.86, .535, .50)
    with On(.47, .47, 0, .88) as (U, V):
        z = np.linspace(0, 1, 40); cx, cy = .02 + .50 * z, .370 + .085 * np.sin(z * 4.2); f = np.min([pg.seg(cx[i], cy[i], cx[i + 1], cy[i + 1], .052) for i in range(39)], 0); al = np.clip((U - .02) / .50, 0, 1); c = V - (.370 + .085 * np.sin(al * 4.2)); s.shadow(f, .014, .010, .4); s.lay(aa(f), ramp(al, "#4A382F", "#7A6152", "#35261F")); s.tint(aa(np.abs(np.abs(c) - .040) - .0075) * ((U * 30 % 1) < .5) * aa(f + .004), "#EDE6DC", .9); s.tint(aa(np.abs(c) - .023) * ((U * 11 % 1) < .86) * aa(f), "#D9A860", .8)
        d = pg.circ(0, 0, .375); s.shadow(d, .046, .024, .5); s.slab(d, .042, ramp((dk.X - .1) / .75, "#59626B", "#DDE2E6", "#6B747C")); s.lay(aa(d - .003), "#4A535B"); a = np.arctan2(V, U); s.lay(aa(d), ramp(.5 + .5 * np.cos(2 * (a - .8)), "#A9B1B9", "#FAFBFC")); s.rim(d); s.edge(d, .8); s.tint(np.exp(-np.abs(d + .022) / .004), "#6C757D", .6)
        for k in range(5):
            t = np.radians(72 * k - 90); x, y = .225 * np.cos(t), .225 * np.sin(t); q = pg.circ(x, y, .092); s.tint(aa(q - .007), ramp((V - y) / .19 + .5, "#6C757D", "#FFFFFF")); s.tint(aa(q), "#2B1F1A"); s.tint(aa(q) * (np.abs(np.sin(np.hypot(U, V) * 260)) > .5), "#5E493D", .7); s.tint(aa(q) * sm(.02, -.09, V - y), "#000000", .5)
        q = pg.circ(0, 0, .080); s.tint(aa(q - .005), "#6C757D"); s.tint(aa(q), ramp((V + .08) / .16, "#FFFFFF", "#AEB6BD")); s.tint(aa(pg.box(0, 0, .022, .022, .003, .4)), "#15181B")
    return s.done()

def browser():
    s = Ic(); small(.93, .52, .50); f = np.maximum(np.hypot((dk.X - .5) / 2.6, dk.Y - .905) - .080, -9); s.shadow(f, .014, .014, .5); s.slab(f, .012, "#4A2C10"); s.lay(aa(f), ramp((dk.X - .29) / .42, "#8A5524", "#E2A45C", "#7A4619")); s.edge(f, .7)
    p = box(.5, .82, .022, .06, .006); s.lay(aa(p), ramp((dk.X - .478) / .044, "#FFF1BC", "#D2A03A", "#6F4A10")); a = np.arctan2(dk.Y - .43, dk.X - .5); arc = np.maximum(np.abs(circ(.5, .43, .385)) - .016, -((dk.X - .5) * .921 + (dk.Y - .43) * .389)) ; g = np.gradient(blur(circ(.5, .43, .385), .003), axis=0) * N; s.shadow(arc, .012, .010, .35); s.lay(aa(arc), ramp(.5 + .5 * np.cos(a * 2 - 1.2), "#7E5714", "#FFF0B4", "#C28F2C")); s.rim(arc, .3)
    o = circ(.5, .43, .335); s.lay(aa(o - .002), "#0D3560"); x, y = (dk.X - .5) / .335, (dk.Y - .43) / .335; r2 = np.clip(x * x + y * y, 0, 1); z = np.sqrt(1 - r2); t = -.40; x1, y1 = x * np.cos(t) - y * np.sin(t), x * np.sin(t) + y * np.cos(t); lon, lat = np.arctan2(x1, z), np.arcsin(np.clip(y1, -1, 1))
    s.lay(aa(o), ramp(np.sqrt((x + .3) ** 2 + (y + .4) ** 2) / 1.45, "#A6DBFA", "#3E93DB", "#1B5CA8", "#0C2F63"))
    L = np.zeros((N, N))
    for lo, la, w, h, b in ((-.75, -.55, .42, .28, .5), (-.35, .30, .24, .46, .2), (-.95, -.15, .2, .2, 0), (.55, -.50, .50, .25, -.2), (.45, .15, .28, .42, .1), (.95, .10, .22, .26, .4), (1.1, .65, .24, .14, 0)): c, n = np.cos(b), np.sin(b); u, v = (lon - lo) * np.cos(lat), lat - la; L = np.maximum(L, 1.25 - np.hypot((u * c + v * n) / w, (-u * n + v * c) / h))
    m = sm(.20, .27, L + .16 * noise(51, 22, 22) + .10 * noise(52, 8, 8)); s.tint(m * aa(o), ramp(.35 + .5 * (y * .6 + x * .3) + .12 * noise(53, 16, 16), "#F2E3A0", "#B9CE74", "#6FA24B", "#2F6B3A"))
    for q in np.arange(-3, 3.1, .5236): s.tint(np.exp(-np.abs(lon - q) * z / .008) * aa(o), "#FFFFFF", .22)
    for q in np.arange(-1.2, 1.3, .4): s.tint(np.exp(-np.abs(lat - q) / .008) * aa(o), "#FFFFFF", .22)
    s.tint(aa(o) * sm(.72, 1, np.sqrt(r2)) * sm(-.6, .7, y + .3 * x), "#04142E", .65); s.tint(np.exp(-(((x + .34) / .26) ** 2 + ((y + .52) / .17) ** 2)), "#FFFFFF", .7)
    for q in (-1, 1): X1, Y1 = .5 + q * .385 * np.sin(.40), .43 - q * .385 * np.cos(.40); k = circ(X1, Y1, .026); s.lay(aa(k), ramp((dk.Y - Y1) / .05 + .5, "#FFF6CE", "#D2A03A", "#7E5714")); s.rim(k, .3)
    return s.done()

def weather():
    s = Ic()
    h = seg(.60, .60, .895, .895, .017); s.shadow(h, .016, .010, .45); rod(s, .60, .60, .895, .895, .017, "#FFFFFF", "#AEB6BD", "#4F5860"); g = seg(.845, .845, .915, .915, .034); s.shadow(g, .018, .010, .5); rod(s, .845, .845, .915, .915, .034, "#E9A66B", "#A24E1E", "#5E250C")
    with On(.455, .455, 11, .93) as (U, V):
        a = np.arctan2(V, U); r = np.hypot(U, V); k = (a / (2 * np.pi) * 8) % 1; R = .405 * (1 - .085 * np.sin(np.pi * k)); d = (r - R) * .95; s.shadow(d, .055, .030, .5); s.slab(d, .012, "#0E2F55"); i = np.floor(a / (2 * np.pi) * 8) % 8; nx, ny = np.cos((i + .5) * np.pi / 4 + .19), np.sin((i + .5) * np.pi / 4 + .19); lit = .62 - .40 * ny - .10 * nx - .16 * (r / .4 - .5)
        s.lay(aa(d - .003), "#0E2F55"); s.lay(aa(d), np.where((i % 2 == 0)[..., None], ramp(lit, "#0E3A72", "#2B72C4", "#7DB6EE"), ramp(lit, "#C08A1C", "#F2C64A", "#FCE08A"))); s.tint(np.exp(-np.minimum(k, 1 - k) * r * 6.28 / 8 / .0035) * aa(d), "#0B2240", .55); s.tint(np.exp(-np.abs(np.minimum(k, 1 - k) * r * .785 - .010) / .006) * aa(d) * sm(0, .15, r), "#FFFFFF", .22)
        for q in range(8): t = q * np.pi / 4; x, y = .405 * np.cos(t), .405 * np.sin(t); s.lay(aa(pg.circ(x, y, .0125)), "#D9DEE2"); s.lay(aa(pg.circ(x, y - .003, .006)), "#FFFFFF")
        s.tint(blur(aa(pg.circ(0, .014, .030)), .008), "#000000", .5); s.lay(aa(pg.circ(0, 0, .028)), ramp((V + .03) / .06, "#FFFFFF", "#7E8790")); s.edge(d, .5)
    for x, y, q in ((.28, .32, .013), (.35, .22, .009), (.60, .30, .012), (.23, .50, .010), (.50, .62, .013), (.40, .70, .009), (.66, .50, .009)): e = np.hypot(dk.X - x, (dk.Y - y) * 1.1) - q; s.tint(blur(aa(down(e, .005)), .003), "#001028", .5); s.tint(aa(e), ramp((dk.Y - y) / (2 * q) + .5, "#8FB9E6", "#F4FAFF"), .75); s.tint(aa(np.hypot(dk.X - x + q * .3, dk.Y - y + q * .4) - q * .25), "#FFFFFF")
    return s.done()

def store():     # a boxed program and its disc
    s = Ic(); small(1, .52, .50)
    with On(.68, .66, 0, .86) as (U, V):
        r = np.hypot(U, V); a = np.arctan2(V, U); d = pg.circ(0, 0, .270); s.shadow(d, .012, .012, .45); s.slab(d, .007, "#7E8790"); q = np.clip(np.cos(2 * (a - .6)), 0, 1) ** 7; hue = np.stack([.5 + .5 * np.cos(6.28 * (r * 6 + k) + 2 * np.sin(a * 2)) for k in (0, .33, .66)], -1); s.lay(aa(d - .002), "#6C757D"); s.lay(aa(d), ramp(.5 + .5 * np.cos(2 * (a - .6)), "#98A1A9", "#F8FAFB") * (1 - .38 * q[..., None] * (1 - hue))); s.tint(aa(pg.circ(0, 0, .072)), "#E4E8EB"); s.tint(aa(np.abs(pg.circ(0, 0, .072)) - .002), "#7E8790", .8); s.lay(aa(pg.circ(0, 0, .032)), "#4A535B")
    A, B, C, D = (.115, .180), (.560, .125), (.575, .745), (.150, .835); sd = poly((.115, .180), (.150, .835), (.072, .760), (.045, .150)); tp = poly((.115, .180), (.560, .125), (.480, .100), (.045, .150)); fr = poly(A, B, C, D); w = un3(sd, tp, fr); s.shadow(w, .022, .020, .55); s.lay(aa(w - .003), "#0F3B5C"); s.lay(aa(sd), ramp((dk.Y - .15) / .68, "#1E6C9E", "#0F3F63")); s.lay(aa(tp), "#8CCBEB")
    s.lay(aa(fr), ramp((dk.Y - .14) / .68, "#5DB4E4", "#2A86C4", "#1A5E98")); x, y = .345, .42; t = np.arctan2(dk.Y - y, dk.X - x); r = np.hypot(dk.X - x, dk.Y - y); f = r - .128 * (1 + .16 * np.cos(6 * t + .5)); s.tint(blur(aa(down(f, .012)), .010) * aa(fr), "#06263E", .5); s.tint(aa(f), ramp((dk.Y - y) / .28 + .5, "#FFF0A0", "#F9B52B", "#E0761A")); s.tint(aa(circ(x, y, .046)), ramp((dk.Y - y) / .09 + .5, "#FFFFFF", "#F6DCC0"))
    for k, w in ((0, .135), (1, .095)): e = np.maximum(np.abs(dk.X - .355) - w, np.abs(dk.Y - .640 - .050 * k + (dk.X - .355) * .17) - .011); s.tint(aa(e), "#FFFFFF", .92)
    s.edge(fr, .8); s.tint(aa(fr) * sm(.01, -.01, dk.X * .9 + dk.Y * .5 - .52), "#FFFFFF", .16); return s.done()
un3 = lambda *d: np.min(d, 0)

def notes():
    s = Ic()
    with On(.47, .50, -15, .87) as (U, V):
        w, h = .310, .360; c = pg.box(0, .012, w + .014, h + .012, .022); put(s, c, .030, "#123F2A", "#2F7D57", "#1C5A3C", at=V + .5); d = pg.box(0, .004, w, h, .010); s.slab(d, .012, "#C9C6BA"); s.lay(aa(d), ramp(V / .72 + .5, "#FFFFFF", "#F1F0E8")); s.edge(d, .6)
        for k in range(9): s.tint(aa(np.abs(V + .205 - .064 * k) - .0016) * aa(d), "#8FB7D6", .85)
        s.tint(aa(np.abs(U + .215) - .0018) * aa(d), "#E08A80", .9)
        for k, l in enumerate((.40, .46, .30, .43, .36)): s.tint(aa(np.abs(V + .213 - .064 * k - .007 * np.sin(U * 120 + 2 * k) * (1 + .8 * np.sin(U * 41 + 3 * k))) - .0033) * (U > -.185) * (U < -.185 + l), "#2C4A8C", .85)
        for k in range(11): x = -.27 + .054 * k; s.tint(aa(pg.circ(x, -h + .030, .0115)), "#2B3036", .85); q = pg.seg(x + .004, -h - .030, x, -h + .026, .0065); s.shadow(q, .006, .004, .35); s.lay(aa(q), ramp((U - x) / .016 + .5, "#FFFFFF", "#AEB6BD", "#4F5860"))
    pen(s, .420, .735, .865, .360, .031, ("#FFE79A", "#EDB021", "#9A6608")); return s.done()

def calculator():
    s = Ic(); d = box(.5, .51, .315, .420, .050); s.shadow(d, .024, .018, .5); s.lay(aa(d - .003), "#4A535B"); s.lay(aa(d), metal(d, .09, .93, 7, .025)); s.rim(d); s.edge(d, .8); q = box(.5, .215, .255, .078, .014); s.tint(aa(q - .009), ramp((Y - .13) / .17, "#59626A", "#FFFFFF")); s.tint(aa(q), ramp((Y - .137) / .156, "#9FB08F", "#C9D6B4")); s.tint(aa(q) * sm(.20, .13, Y), "#26301E", .45)
    G = {"4": "bcfg", "8": "abcdefg", "0": "abcdef", "6": "acdefg"}
    for j, c in enumerate("4806"):
        x, y, a, b = .455 + .078 * j, .215, .021, .024
        for g, (x0, y0, x1, y1) in dict(a=(-1, -2, 1, -2), b=(1, -2, 1, 0), c=(1, 0, 1, 2), d=(-1, 2, 1, 2), e=(-1, 0, -1, 2), f=(-1, -2, -1, 0), g=(-1, 0, 1, 0)).items():
            if g in G[c]: s.tint(aa(seg(x + x0 * a + (y0 != 0) * 0, y + y0 * b * .98, x + x1 * a, y + y1 * b * .98, .0062)), "#1E2A18", .92)
    for j in range(4):
        for i in range(4):
            x, y = .295 + .1367 * i, .385 + .138 * j; o = i == 3; k = box(x, y, .054, .050, .022); s.tint(blur(aa(down(k, .012)), .008), "#000000", .5); c = ("#FFC27A", "#EE8420", "#B4560C") if o else ("#6C757D", "#3A4148", "#1F2327"); s.tint(aa(k), ramp((Y - y) / .10 + .5, *c)); s.edge(k, .7); q = (X - x, Y - y)
            if o: W = aa(np.abs(q[1]) - .0055) * (np.abs(q[0]) < .022) if j != 0 else aa(circ(x, y - .020, .0065)) + aa(circ(x, y + .020, .0065)) + aa(np.abs(q[1]) - .005) * (np.abs(q[0]) < .024); W = np.maximum(W, aa(np.abs(q[0]) - .0055) * (np.abs(q[1]) < .022)) if j == 2 else W; W = aa(np.abs(np.abs(q[1]) - .011) - .005) * (np.abs(q[0]) < .022) if j == 3 else W; s.tint(W, "#FFFFFF")
            else: s.tint(aa(circ(x, y - .002, .0085)), "#E9EDF0", .95)
    return s.done()
THINGS += (messages, camera, maps, calendar, clock, video, browser, weather, store, notes, calculator)


def smin(a, b, k): h = np.clip(k - np.abs(a - b), 0, 1); return np.minimum(a, b) - h * h / (4 * k)

def puff(s, d, r, *c, o=1.):   # a soft body: light where it turns up
    g = blur(d, .006); gy = np.gradient(g, axis=0) * N; e = np.sqrt(np.clip(1 - np.clip(-d / r, 0, 1), 0, 1)); s.lay(aa(d), ramp(.5 - .5 * gy * e, *c), o); return gy * e

def tube(pts, r):      # a smooth line through the points
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); q = []
    for k in range(1, len(p) - 2):
        t = np.linspace(0, 1, 22, endpoint=k == len(p) - 3)[:, None]; a, b, c, d = p[k - 1:k + 3]; q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    q = np.vstack(q); return np.min([seg(*q[i], *q[i + 1], r) for i in range(len(q) - 1)], 0)

def cable(s, pts, r, *c, t=.014): d = tube(pts, r); s.shadow(d, t, .009, .45); s.lay(aa(d), ramp(.5 - np.gradient(blur(d, .002), axis=0) * N * .5, *c)); return d

def games():      # an oval pad with a round stick and three buttons of one color in a slanted row
    s = Ic(); cable(s, [(.50, .42), (.50, .28), (.59, .18), (.72, .21), (.83, .14), (.90, .06)], .012, "#1C2024", "#8A939B")
    with On(.49, .57, -9, .88) as (U, V):
        d = np.hypot(U, V / .56); d = (d - .410) * .72; d = blur(d, .006); put(s, d, .046, "#101F3C", "#7E9BD0", "#3E62A6", "#27457F", at=(V + .23) / .46); i = d + .030; s.tint(np.exp(-np.abs(i) / .003), "#101F3C", .6); s.tint(np.exp(-np.abs(down(i, .005)) / .003), "#C7D8F6", .5)
        q = pg.circ(-.195, -.005, .115); s.tint(aa(q - .005), ramp((V + .12) / .23, "#101F3C", "#A9C0EC")); s.tint(aa(q), ramp((V + .12) / .23, "#0D1322", "#2A3448")); k = pg.circ(-.195, -.022, .078); s.tint(blur(aa(down(k, .030)), .014) * aa(q), "#000000", .7); s.slab(k, .022, "#59626B"); s.lay(aa(k - .002), "#4F5860"); s.lay(aa(k), ramp((V + .10) / .156, "#FFFFFF", "#D3D9DE", "#8E979F")); s.edge(k, .9); s.tint(aa(pg.circ(-.195, -.022, .052)), ramp((V + .075) / .104, "#A6AFB7", "#F4F6F7"))
        for x, y in ((.105, .070), (.200, .005), (.295, -.060)): q = pg.circ(x, y, .043); s.tint(aa(q - .007), ramp((V - y) / .1 + .5, "#101F3C", "#A9C0EC")); s.lay(aa(q), ramp((V - y) / .086 + .5, "#FFC98C", "#F08A24", "#B4560C")); s.tint(aa(np.hypot((U - x) / 1.6, V - y + .019) - .012), "#FFFFFF", .7)
        for x in (-.030, .025): q = pg.box(x, .150, .019, .009, .009); s.tint(aa(q), "#101F3C"); s.edge(q, .5)
    return s.done()

def health():
    s = Ic(); t = np.linspace(-np.pi + .62, np.pi - .62, 90); hx, hy = 16 * np.sin(t) ** 3 / 17, -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 17; k = (hy[-1] - hy[-2]) / (hx[-1] - hx[-2]); hy = np.append(hy, hy[-1] - k * hx[-1]); hx = np.append(hx, 0); c, n = np.cos(-.20), np.sin(-.20); d = poly(*zip(.44 + .375 * (hx * c - hy * n), .475 + .345 * (hx * n + hy * c))) - .016; d = blur(d, .006)
    s.shadow(d, .055, .028, .5); s.slab(d, .040, "#6E0D08"); b = blur(aa(d), .050); gy = np.gradient(b, axis=0) * N; gx = np.gradient(b, axis=1) * N; s.lay(aa(d - .002), "#6E0D08"); s.lay(aa(d), ramp(.46 + .055 * gy + .015 * gx, "#8E150C", "#C8291C", "#E8503F", "#FF9F90")); s.edge(d, .7, .003); s.tint(np.exp(-(((dk.X - .30) / .075) ** 2 + ((dk.Y - .335) / .040) ** 2)), "#FFFFFF", .65)
    cable(s, [(.93, .12), (.96, .30), (.86, .46), (.90, .62), (.80, .74), (.64, .66)], .021, "#161A1E", "#3A4249", "#A7B0B9", t=.024)
    q = circ(.600, .620, .120); s.shadow(q, .040, .018, .55); s.slab(q, .026, "#59626B"); s.lay(aa(q), ramp((dk.Y - .50) / .24, "#FFFFFF", "#C3CAD0", "#7E8790")); s.rim(q); i = circ(.600, .620, .088); a = np.arctan2(dk.Y - .62, dk.X - .60); s.tint(aa(i - .006), "#6C757D"); s.tint(aa(i), ramp(.5 + .5 * np.cos(2 * (a + .9)), "#AEB6BD", "#FFFFFF")); return s.done()

def contacts():
    s = Ic()
    with On(.46, .50, -14, .88) as (U, V):
        w, h = .300, .370
        for k, c in enumerate((("#F6B0A6", "#D23F31"), ("#FBDC8C", "#E3A021"), ("#A6DBA3", "#3F9147"), ("#9DCBF3", "#2F77C6"))): y = -.255 + .170 * k; t = pg.box(w + .012, y, .042, .070, .012); s.shadow(t, .026, .010, .4); s.slab(t, .010, "#7A7466"); s.lay(aa(t), ramp((V - y) / .14 + .5, *c)); s.edge(t, .7)
        p = pg.box(.006, .010, w, h - .004, .012); s.slab(p, .040, ramp((dk.Y * 170) % 1, "#FFFFFF", "#CFCABC")); d = pg.box(0, 0, w, h, .026); s.shadow(p, .055, .02, .4); s.slab(d, .010, "#3A1D0C"); L = noise(61, 3, 3); s.lay(aa(d - .002), "#3A1D0C"); s.lay(aa(d), ramp(V / .74 + .5, "#A4643A", "#7B431F", "#5C2E12") * (1 + .05 * L)[..., None]); s.edge(d, .5); s.tint(aa(np.abs(U + w - .050) - .003) * aa(d), "#2E1406", .7); s.tint(aa(np.abs(U + w - .044) - .0015) * aa(d), "#D9A06E", .6)
        s.tint(aa(np.abs(d + .022) - .0016) * (((U + V) * 55 % 1) < .6), "#E8C79A", .75); q = pg.box(.030, -.080, .150, .130, .010); s.tint(aa(q - .006), "#D9A93E"); s.tint(aa(q), ramp((V + .21) / .26, "#FFFFFF", "#EDEAE0")); f = np.minimum(pg.circ(.030, -.115, .046), np.maximum(np.hypot((U - .030) / 1.35, (V - .055)) - .082, V - .035)); s.tint(aa(f), "#5F6E7C")
        for x in (0, .5): pass
        s.tint(aa(pg.box(.03, .155, .090, .010, .004)), "#D9A93E", .9)
    pen(s, .430, .800, .870, .335, .029, ("#6B8FD0", "#233F80", "#0B1838"), "metal", "#E8C15A"); return s.done()

def wallet():
    s = Ic()
    with On(.49, .52, -13, .88) as (U, V):
        for x, y, a, c in ((.04, -.215, .05, ("#CDE6C4", "#7FB184")), (-.02, -.19, -.03, ("#F0EAD2", "#C9B988"))):
            u, v = (U - x) * np.cos(a) + (V - y) * np.sin(a), -(U - x) * np.sin(a) + (V - y) * np.cos(a); b = np.maximum(np.abs(u) - .315, np.abs(v) - .120); s.shadow(b, .010, .008, .35); s.lay(aa(b - .002), "#6F7A66"); s.lay(aa(b), ramp(v * 4 + .5, *c)); s.tint(aa(np.abs(np.maximum(np.abs(u) - .290, np.abs(v) - .095)) - .002), "#5E8062", .6); s.tint(aa(np.abs(np.hypot(u, v) - .06) - .003), "#5E8062", .6)
        d = pg.box(0, .040, .385, .255, .045); L = noise(62, 3, 3); s.shadow(d, .050, .024, .5); s.slab(d, .038, "#2E1507"); s.lay(aa(d - .002), "#2E1507"); s.lay(aa(d), ramp((V + .22) / .5, "#B8764A", "#8A4C24", "#6A3614") * (1 + .05 * L)[..., None]); s.edge(d, .6); s.tint(aa(np.abs(d + .022) - .0018) * (((U + V) * 48 % 1) < .6), "#EBCB9D", .8)
        t = pg.box(.330, .040, .105, .062, .040); s.tint(blur(aa(down(t, .014)), .010) * aa(d), "#1A0A02", .6); s.lay(aa(t - .002), "#2E1507"); s.lay(aa(t), ramp((V + .02) / .12, "#A9683C", "#6E3817") * (1 + .05 * L)[..., None]); s.edge(t, .5); q = pg.circ(.285, .040, .026); s.tint(blur(aa(down(q, .006)), .005), "#000000", .5); s.tint(aa(q), ramp((V - .014) / .052, "#FFF3C4", "#D8A93E", "#7E5714"))
    q = np.hypot(dk.X - .235, (dk.Y - .800) / .88) - .088; s.shadow(q, .026, .012, .5); s.slab(q, .018, "#8A6118"); s.lay(aa(q), ramp((dk.Y - .72) / .16, "#FFF3C4", "#EFC24F", "#C28F2C")); s.edge(q, .8); s.tint(aa(np.abs(q + .016) - .003), "#8A6118", .8); s.tint(aa(np.abs(np.abs(dk.X - .235) + np.abs(dk.Y - .800) - .034) - .005), "#8A6118", .8); return s.done()

def bank():
    s = Ic(); small(1, .5, .50); st = lambda y0, y1: ramp((dk.Y - y0) / (y1 - y0), "#F0E4C8", "#DCCBA4", "#AB9A72")
    b = box(.5, .845, .420, .040, .006); s.shadow(b, .020, .018, .5); s.lay(aa(b - .003), "#6E6655"); s.lay(aa(b), st(.80, .89)); s.rim(b, .25); b = box(.5, .775, .375, .032, .004); s.lay(aa(b), st(.74, .81)); s.dark(b, .3)
    c = box(.5, .565, .335, .185, .002); s.lay(aa(c), ramp((dk.Y - .38) / .37, "#4B4437", "#8C8370")); dr = np.maximum(box(.5, .640, .050, .110, .004), -9); s.lay(aa(dr), ramp((dk.Y - .53) / .22, "#1C3A5C", "#3C6C9C"))
    for x in (.195, .345, .655, .805):
        q = box(x, .565, .045, .180, .004); s.tint(blur(aa(q - .004), .010) * aa(c), "#000000", .4); f = (dk.X - x) / .090 + .5; s.lay(aa(q), ramp(f, "#C9C1AE", "#FFFFFF", "#D9D2C1", "#8F8671")); s.tint(aa(q) * (np.abs(np.sin(f * 14)) < .30), "#8F8671", .45)
        for y in (.385, .745): q = box(x, y, .060, .016, .004); s.lay(aa(q), st(y - .02, y + .02)); s.dark(q, .3)
    e = box(.5, .345, .400, .030, .004); s.lay(aa(e), st(.31, .38)); s.tint(blur(aa(down(e, .02)), .012) * aa(c), "#000000", .5); t = poly((.5, .105), (.925, .315), (.075, .315)); s.lay(aa(t - .003), "#6E6655"); s.lay(aa(t), st(.10, .33)); s.edge(t, .9); i = poly((.5, .150), (.815, .300), (.185, .300)); s.tint(aa(i), ramp((dk.Y - .15) / .15, "#A79E88", "#D9D2C1")); q = circ(.5, .243, .036); s.lay(aa(q), ramp((dk.Y - .207) / .072, "#FFF3C4", "#D8A93E", "#7E5714")); return s.done()

def shopping():
    s = Ic(); small(1, .5, .51)
    for y0, sh in ((.045, .75), (.075, 1.)): h = np.maximum(np.abs(np.hypot((dk.X - .5) / 1., (dk.Y - .330 - y0) * .85) - .130) - .014, dk.Y - .345 - y0); s.lay(aa(h), ramp((dk.X - .36) / .28, "#F6D98C", "#B98432", "#F2D07A") * sh)
    d = poly((.170, .340), (.790, .340), (.845, .910), (.130, .910)); sd = poly((.790, .340), (.865, .300), (.915, .845), (.845, .910)); s.shadow(un3(d, sd), .024, .020, .5); s.lay(aa(sd - .003), "#6E0D08"); s.lay(aa(sd), ramp((dk.Y - .3) / .6, "#B9281C", "#7E120B")); s.lay(aa(d - .003), "#7E120B"); u = (dk.X - .485) / (.31 + (dk.Y - .34) * .084); s.lay(aa(d), ramp((dk.Y - .34) / .57, "#FFFFFF", "#EDE8DC")); st = aa((np.abs(((u + 1) * 3.5) % 1 - .5) - .25) * .09); s.tint(st * aa(d), ramp((dk.Y - .34) / .57, "#EE5A49", "#C52B1E"))
    f = np.maximum(d, dk.Y - .385); s.tint(aa(f), "#FFFFFF", .25); s.tint(np.exp(-np.abs(dk.Y - .385) / .003) * aa(d), "#7E120B", .5)
    h = np.maximum(np.abs(np.hypot(dk.X - .485, (dk.Y - .440) * .62) - .115) - .016, dk.Y - .440); s.shadow(h, .014, .009, .45); s.lay(aa(h), ramp((dk.X - .35) / .27, "#FFE9A8", "#C99440", "#FFE29A")); s.edge(h, .6)
    for x in (.370, .600): q = circ(x, .440, .021); s.lay(aa(q), ramp((dk.Y - .42) / .04, "#FFF3C4", "#A97B22"))
    s.edge(d, .7); s.tint(aa(d) * sm(.72, .86, dk.X + .0 * dk.Y), "#000000", .10); return s.done()

def food():
    s = Ic()
    with On(.45, .50, 0, .90) as (U, V):
        d = pg.circ(0, 0, .385); s.shadow(d, .040, .024, .5); s.slab(d, .024, "#8D979F"); s.lay(aa(d - .002), "#7E8790"); s.lay(aa(d), ramp((V + .38) / .76, "#FFFFFF", "#EEF1F3", "#D3D9DE")); s.edge(d, .8); i = pg.circ(0, 0, .275); s.tint(np.exp(-np.abs(i) / .006), "#8D979F", .7); s.tint(aa(i), ramp((V + .28) / .55, "#D5DBE0", "#FFFFFF")); s.tint(aa(np.abs(pg.circ(0, 0, .345)) - .006), "#2F77C6", .85)
        for x, y, r, a in ((-.10, .02, .125, 0), (.07, -.075, .110, 1), (.085, .085, .110, 2)):
            for q in range(5): t = a + q * 1.256; l = np.hypot(((U - x) * np.cos(t) + (V - y) * np.sin(t) - r * .75) / 1.5, -(U - x) * np.sin(t) + (V - y) * np.cos(t)) - .050; s.tint(blur(aa(down(l, .008)), .007) * aa(i), "#0B2A0C", .35); s.lay(aa(l), ramp(.5 - (V - y) * 2.2, "#2F7A2C", "#6DB84B", "#B6E27A")); s.tint(aa(np.abs(-(U - x) * np.sin(t) + (V - y) * np.cos(t)) - .0025) * aa(l), "#E6F7C2", .6)
        for x, y, r in ((-.115, -.030, .078), (.095, .010, .083), (-.015, .120, .072)):
            q = pg.circ(x, y, r); s.tint(blur(aa(down(q, .012)), .009), "#2A0A00", .5); s.lay(aa(q), ramp((V - y) / (2 * r) + .5, "#FF8E76", "#DE3322", "#A81A10")); s.lay(aa(q + r * .16), ramp((V - y) / (2 * r) + .5, "#FF9F80", "#EE5A3C"))
            for k in range(6): t = k * 1.047 + x * 9; e = np.hypot(((U - x) * np.cos(t) + (V - y) * np.sin(t) - r * .47) / 1.5, -(U - x) * np.sin(t) + (V - y) * np.cos(t)) - r * .15; s.lay(aa(e), "#C22A18"); s.lay(aa(e + r * .07), "#FFD98A", .9)
    f = seg(.905, .900, .800, .470, .0185); t = un3(*[seg(.800 + k - .11 * .24 + .004, .455, .772 + k * 1.05, .215, .0085) for k in (-.036, -.004, .028, .060)]); n = np.maximum(np.hypot((dk.X - .793) / 1., (dk.Y - .425)) - .058, -(dk.Y - .400)); d = un3(smin(f, n, .05), t); s.shadow(d, .022, .012, .55); s.lay(aa(d - .002), "#4F5860"); s.lay(aa(d), ramp((dk.X - .74 - (dk.Y - .45) * .22) / .12, "#FFFFFF", "#C3CAD0", "#7E8790")); s.edge(d, .8); return s.done()

def flights():
    s = Ic()
    with On(.44, .60, 20, .86) as (U, V):
        d = np.maximum(pg.box(0, 0, .345, .180, .016), -un3(pg.circ(.17, -.18, .020), pg.circ(.17, .18, .020))); put(s, d, .010, "#8D979F", "#FFFFFF", "#ECEDE8", at=V * 2.7 + .5); s.tint(aa(np.maximum(d, V + .110)), ramp((V + .18) / .07, "#5FA8E8", "#2B6FC4")); s.tint(aa(np.abs(U - .17) - .002) * ((V * 32 % 1) < .5) * aa(d), "#7E8790")
        for y, l in ((-.055, .22), (-.010, .30), (.035, .17), (.080, .26)): s.tint(aa(pg.box(-.30 + l / 2, y, l / 2, .0085, .002)), "#8D979F", .85)
        for k in range(16): s.tint(aa(np.abs(U - .205 - k * .0075) - (.0012 + .0016 * (k * 7 % 3 > 0))) * (np.abs(V - .035) < .095), "#2B3036", .9)
    with On(.55, .43, -48, .95) as (U, V):       # a small model of an airplane, from above, its nose to the right
        A = np.abs(V); body = pg.seg(-.33, 0, .30, 0, .048); body = np.maximum(body, A - .048 * np.clip((U + .40) / .22, .1, 1)); wing = pg.poly((.13, 0), (.04, 0), (-.13, .360), (-.075, .360)); wing = np.maximum(np.minimum(wing, wing[::1]), -9)
        def both(p): m = pg.poly(*p); q = pg.poly(*[(a, -b) for a, b in p]); return np.minimum(m, q)
        wing = both(((.150, 0), (-.030, 0), (-.150, .365), (-.085, .365))); tail = both(((-.250, 0), (-.335, 0), (-.390, .135), (-.340, .135))); en = un3(*[pg.seg(.030 - .0, e, .085, e, .024) for e in (-.150, .150)]); al = un3(body, wing, tail, en); s.shadow(al, .070, .024, .42)
        s.lay(aa(en - .002), "#4F5860"); s.lay(aa(en), ramp(.5 - np.gradient(en, axis=0) * N * .5, "#59626B", "#C3CAD0", "#FFFFFF")); s.slab(un3(wing, tail), .010, "#6C757D"); s.lay(aa(un3(wing, tail) - .002), "#59626B"); s.lay(aa(un3(wing, tail)), ramp(.5 + V * 1.2, "#FFFFFF", "#CDD4DA", "#A6AFB7")); s.edge(un3(wing, tail), .9); s.tint(aa(np.maximum(un3(wing, tail), .300 - A)), "#D8301F"); s.tint(aa(np.maximum(tail, .095 - A)), "#D8301F")
        s.shadow(body, .008, .008, .35); s.lay(aa(body - .002), "#59626B"); puff(s, body, .05, "#7E8790", "#E4E8EB", "#FFFFFF"); s.tint(aa(np.maximum(body, np.abs(U - .285) - .012)), "#1A2530"); s.tint(aa(np.abs(V + .0) - .006) * (U < .20) * aa(body + .01), "#D8301F", .9)
    return s.done()

def travel():
    s = Ic()
    with On(.49, .53, -12, .88) as (U, V):
        h = np.maximum(np.abs(pg.box(0, -.295, .105, .070, .035)) - .017, V + .240); s.shadow(h, .020, .012, .5); s.lay(aa(h), ramp((V + .39) / .13, "#C98A52", "#5C2E12")); s.edge(h, .6)
        d = pg.box(0, .02, .395, .275, .045); L = noise(63, 3.5, 3.5); s.shadow(d, .070, .028, .5); s.slab(d, .060, "#143D46"); s.lay(aa(d - .002), "#0D2E36"); s.lay(aa(d), ramp((V + .26) / .55, "#4FA5AC", "#2B7C86", "#1D5E68") * (1 + .045 * L)[..., None]); s.edge(d, .7); s.tint(aa(np.abs(d + .018) - .0018) * (((U + V) * 46 % 1) < .6), "#E7D8AE", .7)
        for x in (-.225, .225): b = np.maximum(d - .002, np.abs(U - x) - .030); s.tint(blur(aa(b - .004), .006) * aa(d), "#000000", .4); s.lay(aa(b), ramp((U - x) / .06 + .5, "#B8764A", "#8A4C24", "#6A3614")); s.slab(np.maximum(b, V - .30) * 1, 0, "#3A1D0C"); q = pg.box(x, -.130, .042, .032, .008); s.lay(aa(np.abs(q) - .008), ramp((V + .17) / .08, "#FFF3C4", "#D8A93E", "#7E5714")); s.lay(aa(pg.box(x, -.130, .004, .030, .002)), "#FFE9A0")
        for x in (-.355, .355):
            for y in (-.215, .255): c = np.maximum(d, pg.circ(x * 1.10, y * 1.09, .095)); s.lay(aa(c), ramp((V - y) / .16 + .5, "#C98A52", "#7B431F")); s.edge(c, .4)
        st = pg.circ(0, .050, .098); s.tint(aa(st), "#F7F3E4"); s.tint(aa(st + .010), ramp((V + .05) / .2, "#FBD071", "#EE8A3A")); s.tint(aa(np.maximum(st + .010, .075 + .012 * np.sin(U * 45) - V)), "#2B6FC4"); s.tint(aa(np.maximum(st + .010, pg.poly((-.035, .080), (.045, .080), (.012, -.010)))), "#FFFFFF")
    cable(s, [(.60, .245), (.70, .20), (.79, .27), (.80, .36)], .007, "#5C2E12", "#D9A06E", t=.010)
    with On(.815, .455, 78, .95) as (U, V): t = np.maximum(pg.box(0, 0, .105, .055, .016), -pg.circ(-.080, 0, .014)); put(s, t, .012, "#5C2E12", "#F6D9A8", "#D9A561", at=U * 4 + .5); [s.tint(aa(pg.box(.018, y, .055, .006, .002)), "#6A3614", .8) for y in (-.018, .012)]
    return s.done()

def car():
    s = Ic()
    with On(.50, .50, -32, .86) as (U, V):       # a small toy car from above, its front to the right
        A = np.abs(V); w = un3(*[pg.box(x, y, .070, .036, .016) for x in (-.235, .235) for y in (-.185, .185)]); s.shadow(w, .040, .018, .5); s.slab(w, .030, "#0B0D0F"); s.lay(aa(w), "#23282D"); d = np.maximum(pg.box(0, 0, .430, .195, .105), A - .195 - .015 * np.cos(U * 7)); d = blur(d, .004)
        s.shadow(d, .055, .026, .5); s.slab(d, .046, ramp((dk.X - .1) / .8, "#4E0906", "#8E150C", "#4E0906")); s.lay(aa(d - .002), "#5E0B07"); puff(s, d, .07, "#8E150C", "#D8301F", "#EE5A49", "#FFC2B8"); s.edge(d, .6)
        for q in (pg.box(.290, 0, .001, .135, .001), pg.box(-.330, 0, .001, .120, .001)): s.tint(np.exp(-np.abs(q) / .003), "#6E0D08", .5)
        cab = np.maximum(pg.box(-.045, 0, .225, .160, .070), -9); s.tint(aa(cab - .005), "#3A0705"); s.lay(aa(cab), ramp(.45 - U * 1.2, "#0F1B28", "#33506C", "#0F1B28")); wf = np.maximum(cab, .080 - U); s.tint(aa(wf) * sm(.03, -.03, U * .5 + V + .02), "#BFE0F7", .55); rf = pg.box(-.060, 0, .120, .135, .040); s.tint(blur(aa(rf - .004), .006), "#000000", .3); s.lay(aa(rf), ramp(.5 + V * 2.6 + U, "#FF9484", "#DE3A29", "#B0221A")); s.edge(rf, .7)
        for y in (-.030, .030): s.tint(aa(np.abs(V - y) - .014) * aa(d + .012) * (1 - aa(cab - .004) * (1 - aa(rf))), "#FFFFFF", .92)
        for y in (-.125, .125): q = np.hypot((U - .392) * 1.5, V - y) - .032; s.lay(aa(q - .004), "#6C757D"); s.lay(aa(q), ramp((V - y) * 14 + .5, "#FFFFFF", "#FFE9A0")); q = pg.box(-.412, y, .010, .034, .006); s.lay(aa(q), "#FFB23C")
        for y in (-.205, .205): q = pg.box(.115, y, .022, .020, .008); s.lay(aa(q - .002), "#5E0B07"); s.lay(aa(q), "#E8503F")
        s.tint(np.exp(-(((U - .24) / .10) ** 2 + ((V + .09) / .020) ** 2)), "#FFFFFF", .6)
    return s.done()

def train():
    s = Ic(); small(1, .5, .50)
    for x in (-1, 1): r_ = poly((.5 + x * .175, .835), (.5 + x * .215, .835), (.5 + x * .380, .955), (.5 + x * .315, .955)); s.lay(aa(r_ - .002), "#3A4148"); s.lay(aa(r_), ramp((dk.Y - .83) / .12, "#7E8790", "#F4F6F7"))
    for y, w in ((.865, .27), (.925, .36)): b = box(.5, y, w, .014, .004); s.shadow(b, .008, .008, .4); s.lay(aa(b), "#7B4A25"); s.edge(b, .5)
    d = smin(box(.5, .47, .300, .355, .060), box(.5, .27, .245, .195, .150), .05); s.shadow(d, .022, .020, .5); s.lay(aa(d - .003), "#2A3036"); s.lay(aa(d), metal(d, .06, .82, 71, .02)); s.rim(d); s.edge(d, .8); lo = np.maximum(d, .565 - dk.Y); s.tint(aa(lo), ramp((dk.Y - .56) / .26, "#5FA0E0", "#2563B0", "#153F7C")); s.tint(aa(np.abs(dk.Y - .572) - .010) * aa(d), "#FFD24A")
    for x in (-1, 1): q = box(.5 + x * .128, .355, .110, .125, .026); s.tint(aa(q - .009), ramp((dk.Y - .22) / .27, "#59626B", "#FFFFFF")); s.tint(aa(q), ramp((dk.Y - .23) / .25, "#1B3146", "#4C7598", "#22394E")); s.tint(aa(q) * sm(.012, -.012, (dk.X - .5 - x * .128) + (dk.Y - .355) * .8 + .03), "#DDF0FF", .40)
    q = box(.5, .155, .100, .030, .010); s.tint(aa(q - .005), "#59626B"); s.tint(aa(q), "#171B1F"); [s.tint(aa(box(.5 + k * .034, .155, .012, .010, .003)), "#FFB23C") for k in (-1.5, -.5, .5, 1.5)]
    for x in (.290, .710): q = circ(x, .665, .044); s.tint(aa(q - .010), ramp((dk.Y - .61) / .11, "#FFFFFF", "#59626B")); s.tint(aa(q), ramp(np.hypot(dk.X - x, dk.Y - .655) / .05, "#FFFFFF", "#FFF0B8", "#E9B850"))
    b = box(.5, .800, .325, .038, .014); s.shadow(b, .012, .010, .5); s.lay(aa(b - .002), "#15181B"); s.lay(aa(b), ramp((dk.Y - .76) / .08, "#4A535B", "#15181B")); s.edge(b, .4); q = box(.5, .800, .055, .026, .008); s.lay(aa(q), ramp((dk.Y - .77) / .055, "#C3CAD0", "#59626B")); return s.done()

def fitness():
    s = Ic()
    with On(.47, .55, 14, .84) as (U, V):
        d = pg.box(0, 0, .300, .270, .040) + .004 * noise(72, 9, 9) * .35; d = blur(d, .003); s.shadow(d, .034, .020, .45)
        for k, c in ((.034, "#8DB3D6"), (.017, "#A9CBE8")): s.lay(aa(down(d, k)), c); s.tint(blur(aa(np.abs(down(d, k)) - .002), .002) * aa(down(d, k)), "#4C7598", .6)
        s.lay(aa(d - .002), "#4C7598"); s.lay(aa(d), ramp(V * 1.8 + .5, "#E9F4FD", "#C2DDF3", "#A3C7E6") * (1 + .05 * noise(73, 2.5, 2.5))[..., None])
        for y in (-.150, .150): s.tint(aa(np.abs(np.abs(V - y) - .018) - .008) * aa(d), "#2B6FC4", .8)
    with On(.51, .46, -34, .90) as (U, V):
        al = un3(*[pg.box(x, 0, w, h, .018) for x, w, h in ((-.300, .040, .165), (.300, .040, .165), (-.215, .038, .125), (.215, .038, .125))], pg.seg(-.385, 0, .385, 0, .026)); s.shadow(al, .075, .024, .30); c = ("#5B646D", "#23282D", "#0D0F11")
        b = pg.seg(-.385, 0, .385, 0, .028); s.lay(aa(b - .002), "#4F5860"); s.lay(aa(b), ramp(V / .056 + .5, "#FFFFFF", "#D3D9DE", "#7E8790")); s.tint(aa(b) * (np.abs(U) < .15) * (np.sin(U * 520 + V * 400) * np.sin(U * 520 - V * 400) > 0), "#59626B", .45)
        for x, w, h in ((-.215, .038, .125), (.215, .038, .125), (-.300, .040, .165), (.300, .040, .165)): q = pg.box(x, 0, w, h, .018); s.shadow(q, .010, .008, .4); s.lay(aa(q - .002), "#0D0F11"); s.lay(aa(q), ramp(V / (2 * h) + .5, "#454D55", "#2A2F35", "#15181B", "#0D0F11")); s.edge(q, .4); s.tint(np.exp(-((V + h * .55) / (h * .13)) ** 2) * aa(q + .006), "#FFFFFF", .5); s.tint(aa(np.abs(U - x) - .004) * aa(q), "#D8301F", .95)
    return s.done()

def news():
    s = Ic()
    with On(.47, .50, -13, .87) as (U, V):
        w, h = .355, .365; d = pg.box(0, 0, w, h, .006); s.shadow(d, .042, .020, .5); s.slab(d, .034, ramp((dk.Y * 120) % 1, "#F2EEE2", "#A9A290")); s.lay(aa(d - .002), "#7E7868"); s.lay(aa(d), ramp(V / .73 + .5, "#FFFFFF", "#F2EFE5", "#E2DDCE") * (1 + .008 * noise(74, 2, 2))[..., None]); s.edge(d, .7)
        for x, l in ((-.215, .070), (-.050, .078), (.115, .070), (.245, .043)): s.tint(aa(pg.box(x, -.295, l, .034, .004)), "#23282D", .95)
        s.tint(aa(np.abs(V + .240) - .0025) * (np.abs(U) < .32), "#59626B"); p = pg.box(-.150, -.085, .165, .125, .002); s.tint(aa(p), ramp((V + .21) / .25, "#7FB4DE", "#E9F3F8")); s.tint(aa(np.maximum(p, -.030 + .012 * np.sin(U * 30) - V)), "#6C8E5A"); q = np.maximum(p, pg.poly((-.21, -.035), (-.10, -.035), (-.10, -.105), (-.155, -.145), (-.21, -.105))); s.tint(aa(q), "#F7EFDF"); s.tint(aa(np.maximum(p, pg.poly((-.230, -.100), (-.080, -.100), (-.155, -.160)))), "#C2432F"); s.tint(aa(pg.box(-.155, -.058, .016, .024, .002)), "#5C2E12")
        for k in range(5): s.tint(aa(pg.box(.185, -.195 + k * .054, .130 if k < 1 else .130 - .035 * (k == 4), .014 if k < 1 else .0075, .002)), "#3A4148" if k < 1 else "#9AA2A9")
        for c in range(3):
            for k in range(6): s.tint(aa(pg.box(-.215 + .2125 * c, .085 + k * .042, .090 - .028 * (k == 5), .0065, .002)), "#9AA2A9")
    with On(.685, .735, -28, .90) as (U, V):      # reading glasses
        g = un3(*[np.abs(np.hypot((U - x) / 1.12, V) - .092) - .011 for x in (-.130, .130)], np.maximum(np.abs(np.hypot(U, V + .000) - .036) - .010, V + .010)); arm = un3(pg.seg(-.235, -.015, -.150, -.170, .009), pg.seg(.235, -.015, .150, -.175, .009), pg.seg(-.150, -.170, .120, -.185, .009)); 
        for x in (-.130, .130): e = np.hypot((U - x) / 1.12, V) - .088; s.lay(aa(e), "#D9EAF6", .38); s.lay(aa(e) * sm(.01, -.01, (U - x) + V + .03), "#FFFFFF", .42)
        a = un3(g, arm); s.shadow(a, .026, .010, .5); s.lay(aa(a), ramp(.5 - np.gradient(blur(a, .002), axis=0) * N * .5, "#3A0F07", "#8E3A1E", "#F0A77E"))
    return s.done()

def books():
    s = Ic()
    def book(x, y, a, w, h, t, c, dark):
        with On(x, y, a, .84) as (U, V):
            d = pg.box(0, 0, w, h, .012); s.shadow(d, t + .014, .020, .5); lo = down(d, t); s.lay(aa(lo - .002), dark); s.slab(lo, .0, dark); pg_ = pg.box(.010, -.006, w - .012, h - .012, .008)
            for k in np.linspace(t - .010, .008, 16): s.lay(aa(down(pg_, k)), ramp((k * 190) % 1 + np.zeros((N, N)), "#FFFFFF", "#D6D0BF"))
            sp = np.maximum(d, U + w - .020); [s.lay(aa(down(sp, k)), ramp(1 - k / t + np.zeros((N, N)), c[2], c[1])) for k in np.linspace(t, 0, 18)]
            s.slab(d, .009, dark); s.lay(aa(d - .002), dark); s.lay(aa(d), ramp(V / (2 * h) + .5 + U * .2, *c) * (1 + .03 * noise(75, 2, 2))[..., None]); s.edge(d, .7); s.tint(np.exp(-np.abs(U + w - .050) / .004) * aa(d), "#000000", .35); return U, V
    book(.50, .610, 14, .335, .250, .085, ("#6FB08A", "#2F7D57", "#174B32"), "#0D3020"); U, V = book(.475, .400, -12, .300, .225, .080, ("#E2705E", "#B9281C", "#7E120B"), "#4E0906")
    with On(.475, .400, -12, .84) as (U, V):
        s.tint(aa(np.abs(pg.box(.020, 0, .235, .175, .010)) - .003), "#F2CF72", .95); q = np.maximum(np.abs(U - .020), np.abs(V)) - 0; e = pg.box(.020, -.045, .120, .050, .004); s.tint(aa(e), "#F2CF72", .95); s.tint(aa(pg.box(.020, -.045, .080, .010, .002)), "#7E120B"); s.tint(aa(np.abs(U - .020) + np.abs(V - .085) - .030), "#F2CF72", .95)
        r_ = np.maximum(np.maximum(np.abs(U - .170 - .015 * np.sin(V * 9)) - .018, .235 - V), V - .420 + .5 * np.abs(U - .175) * -1); s.shadow(r_, .010, .008, .4); s.lay(aa(r_), ramp((U - .15) / .04, "#FFE9A0", "#E3A021", "#B4760C"))
    return s.done()

def recorder():
    s = Ic(); small(1, .5, .50); cable(s, [(.215, .800), (.16, .90), (.30, .935), (.42, .85), (.55, .90), (.70, .86), (.84, .92), (.93, .84)], .015, "#0D0F11", "#3A4148", "#9AA3AB")
    x0, y0, x1, y1 = .225, .785, .640, .350; L = np.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; u = (dk.X - x0) * ux + (dk.Y - y0) * uy; v = -(dk.X - x0) * uy + (dk.Y - y0) * ux; w = .046 + .040 * np.clip(u / L, 0, 1) ** 1.3; h = np.maximum(np.abs(v) - w, np.maximum(-u, u - L)); b = circ(.715, .272, .165); al = un3(h, b); s.shadow(al, .055, .026, .5)
    s.lay(aa(h - .002), "#0D0F11"); s.lay(aa(h), ramp(v / w * .5 + .5, "#9CC0F0", "#2F62B0", "#1C4482", "#123062")); s.tint(np.exp(-((v / w + .50) / .13) ** 2) * aa(h + .005), "#FFFFFF", .5); q = box(.440, .560, .050, .019, .010, np.arctan2(uy, ux)); s.lay(aa(q - .004), "#0B0D0F"); s.lay(aa(q), ramp((dk.Y - .53) / .06, "#FF9484", "#C52B1E"))
    c = np.maximum(np.abs(v) - .098, np.abs(u - L - .008) - .030); s.lay(aa(b - .002), "#3A4148"); m = (np.sin(230 * (dk.X + dk.Y)) * .5 + .5) * (np.sin(230 * (dk.X - dk.Y)) * .5 + .5); z = np.hypot(dk.X - .665, dk.Y - .205) / .26; s.lay(aa(b), ramp(z, "#FFFFFF", "#F1F4F6", "#CDD4DA", "#AEB6BD")); s.tint(aa(b + .004) * sm(.45, .7, m), "#23282D", .60); s.tint(np.exp(-(((dk.X - .665) / .06) ** 2 + ((dk.Y - .195) / .038) ** 2)), "#FFFFFF", .55)
    s.lay(aa(c - .002), "#4F5860"); s.lay(aa(c), ramp(v / .196 + .5, "#FFFFFF", "#D3D9DE", "#7E8790", "#AEB6BD")); return s.done()
THINGS += (games, health, contacts, wallet, bank, shopping, food, flights, travel, car, train, fitness, news, books, recorder)


GOLD = ("#FFF3C4", "#E3B84C", "#A97B22", "#7E5714"); LEA = ("#B8764A", "#8A4C24", "#6A3614"); WOOD = ("#E8BE86", "#C98F52", "#A56C34")

def wood(U, V, seed=80, k=.10): return 1 + k * noise(seed, 40, 1.6) * .6 + .04 * np.sin(V * 130 + 5 * noise(seed + 1, 50, 9))

def podcasts():
    s = Ic(); small(1, .5, .50); cable(s, [(.225, .80), (.20, .90), (.36, .94), (.52, .87), (.66, .93), (.80, .90)], .012, "#0D0F11", "#3A4148", "#AEB6BD")
    b = np.maximum(np.abs(np.hypot((dk.X - .5) / .96, (dk.Y - .50) / 1.06) - .335) - .034, dk.Y - .56); s.shadow(b, .024, .016, .45); s.lay(aa(b - .002), "#0D1B33"); q = (.335 - np.hypot((dk.X - .5) / .96, (dk.Y - .50) / 1.06)) / .068 + .5; s.lay(aa(b), ramp(q * .5 + (dk.Y - .13) / .9, "#5B7FB8", "#23406F", "#13264A")); s.edge(b, .8); i = np.maximum(np.abs(np.hypot((dk.X - .5) / .96, (dk.Y - .50) / 1.06) - .306) - .008, dk.Y - .56); s.tint(aa(i), "#0A1428", .8)
    for x in (-1, 1):
        c = .5 + x * .300; p = box(c - x * .055, .640, .062, .165, .055); e = box(c + x * .030, .640, .060, .150, .050); s.shadow(un3(p, e), .024, .018, .5); s.lay(aa(p - .002), "#0B0D0F"); s.lay(aa(p), ramp((dk.X - c) * x * 6 + .8, "#5C2E12", "#A9683C", "#7B431F")); s.edge(p, .4); s.lay(aa(e - .002), "#4F5860"); s.lay(aa(e), ramp((dk.Y - .49) / .30, "#FFFFFF", "#CDD4DA", "#8E979F")); s.rim(e, .35); s.edge(e, .9); r_ = box(c + x * .030, .640, .022, .095, .02); s.tint(aa(r_), ramp((dk.Y - .54) / .20, "#FFB46A", "#E8751C", "#B4560C"))
    return s.done()

def radio():
    s = Ic(); small(1, .5, .52); a = seg(.80, .27, .565, .075, .0095); s.shadow(a, .010, .008, .35); s.lay(aa(a - .002), "#4F5860"); rod(s, .80, .27, .565, .075, .0095, "#FFFFFF", "#AEB6BD", "#59626B"); k = circ(.560, .072, .018); s.lay(aa(k - .002), "#4F5860"); s.lay(aa(k), ramp((dk.Y - .055) / .036, "#FFFFFF", "#7E8790"))
    d = box(.5, .570, .420, .300, .055); s.shadow(d, .024, .020, .5); s.lay(aa(d - .003), "#5E0B07"); s.lay(aa(d), ramp((dk.Y - .27) / .60, "#F0705E", "#CC3223", "#96180F")); s.edge(d, .9); s.dark(d, .4, .010); f = box(.5, .570, .385, .262, .034); s.tint(aa(f - .005), "#5E0B07", .7); s.lay(aa(f), metal(f, .30, .84, 81, .025))
    g = box(.300, .590, .150, .205, .018); s.tint(aa(g - .005), ramp((dk.Y - .38) / .42, "#6C757D", "#FFFFFF")); s.tint(aa(g), "#23282D"); u, v = (dk.X * 38) % 1 - .5, (dk.Y * 38) % 1 - .5; s.tint(aa(g + .008) * sm(.36, .30, np.hypot(u, v)), "#050607"); s.tint(aa(g + .008) * sm(.30, .36, np.hypot(u, v)) * 1, "#59626B", .85)
    w = box(.665, .425, .175, .070, .010); s.tint(aa(w - .005), ramp((dk.Y - .35) / .15, "#59626B", "#FFFFFF")); s.tint(aa(w), ramp((dk.Y - .355) / .14, "#E9D9A6", "#FFF6D6")); [s.tint(aa(box(.515 + .0215 * k, .400 if k % 5 else .406, .0018, .012 if k % 5 else .020, 0)), "#4A3A18") for k in range(15)]; [s.tint(aa(box(.515 + .0215 * k, .462, .010, .005, .001)), "#7A6636", .8) for k in range(0, 15, 3)]; s.tint(aa(box(.715, .425, .0040, .066, 0)), "#D8301F")
    q = circ(.735, .660, .105); s.tint(blur(aa(down(q, .022)), .014), "#000000", .5); s.tint(aa(q - .003), "#4F5860"); a = np.arctan2(dk.Y - .66, dk.X - .735); s.tint(aa(q), ramp((dk.Y - .555) / .21, "#FFFFFF", "#A6AFB7", "#59626B")); s.tint(aa(circ(.735, .660, .080)), ramp(.5 + .4 * np.cos(2 * (a + 1.57)), "#AEB6BD", "#FFFFFF")); s.tint(aa(circ(.765, .610, .012)), "#D8301F")
    for y in (.585, .665, .745): q = box(.545, y, .034, .022, .008); s.tint(aa(q - .004), "#59626B"); s.tint(aa(q), ramp((dk.Y - y) / .044 + .5, "#FFFFFF", "#AEB6BD")); 
    return s.done()

def tv():
    s = Ic(); small(1, .5, .50); f = poly((.27, .79), (.73, .79), (.80, .895), (.20, .895)); s.shadow(f, .014, .014, .5); s.lay(aa(f - .002), "#2A3036"); s.lay(aa(f), ramp((dk.Y - .79) / .10, "#2A3036", "#4A535B", "#23282D")); d = box(.5, .455, .430, .360, .060); s.shadow(d, .020, .020, .5); s.lay(aa(d - .003), "#3A4148"); s.lay(aa(d), ramp((dk.Y - .095) / .72, "#FFFFFF", "#E4E8EB", "#CDD4DA")); s.rim(d); s.edge(d, .9)
    b = box(.5, .420, .370, .280, .052); s.tint(aa(b - .008), ramp((dk.Y - .14) / .56, "#59626B", "#FFFFFF")); s.tint(aa(b), "#121518"); e = box(.5, .420, .335, .246, .050); e = e + .10 * ((dk.X - .5) ** 2 + (dk.Y - .42) ** 2) * .35 - .010; i = np.floor(np.clip((dk.X - .165) / .67, 0, .999) * 7).astype(int); c = np.array([rgb(h) for h in ("#F2F2F0", "#F4D836", "#38C4DC", "#46B84C", "#D34FB4", "#DE3A29", "#2C5CC8")])[i]; s.tint(aa(e), c * (1 - .22 * (((dk.X - .5) / .34) ** 2 + ((dk.Y - .42) / .25) ** 2)[..., None])); s.tint(aa(e) * (np.sin(dk.Y * 900) > 0), "#000000", .10); lo = np.maximum(e, .585 - dk.Y); g = np.floor((dk.X - .165) / .67 * 5) / 4; s.tint(aa(lo), np.repeat(np.clip(g * .9 + .04, 0, 1)[..., None], 3, 2))
    s.tint(aa(e) * sm(.02, -.02, (dk.X - .5) * .8 + dk.Y - .30 + .5 * (dk.X - .5) ** 2), "#FFFFFF", .22)
    for k in range(4): q = circ(.640 + .044 * k, .755, .0125); s.tint(aa(q - .003), "#6C757D"); s.tint(aa(q), ramp((dk.Y - .742) / .026, "#FFFFFF", "#AEB6BD"))
    q = circ(.140, .755, .011); s.tint(aa(q - .003), "#6C757D"); s.tint(aa(q), "#53C23F"); [s.tint(aa(box(.21 + .014 * k, .755, .003, .017, .002)), "#59626B", .8) for k in range(14)]; return s.done()

def glyph(s, U, V, x, y, z, which, col):
    S_ = dict(A=((-1, 1.1, 0, -1.1), (0, -1.1, 1, 1.1), (-.58, .35, .58, .35)), W=((-.12, -1.25, .16, -.88), (-1.1, -.62, 1.1, -.62), (.52, -.60, -1.05, 1.15), (-.55, -.60, 1.08, 1.15)))[which]
    for a, b, c, e in S_: s.tint(aa(pg.seg(x + a * z, y + b * z, x + c * z, y + e * z, z * .155)), col)

def translate():
    s = Ic(); small(1, .5, .5)
    for x, y, a, c, side, g in ((.345, .400, -13, ("#F0705E", "#CC3223", "#A81F14"), "#5E0B07", "A"), (.635, .590, 10, ("#6FB4F0", "#2B74CC", "#1C559E"), "#0E2F5C", "W")):
        with On(x, y, a, .92) as (U, V):
            d = pg.box(0, 0, .250, .290, .022); L = noise(82, 2.5, 2.5); s.shadow(d, .068, .024, .5); lo = down(d, .058); s.lay(aa(lo - .002), side); s.lay(aa(lo), side); p = pg.box(.010, .0, .236, .278, .01); [s.lay(aa(down(p, k)), ramp((k * 210) % 1 + np.zeros((N, N)), "#FFFFFF", "#CFC9B8")) for k in np.linspace(.050, .010, 13)]; [s.lay(aa(down(np.maximum(d, U + .235), k)), c[1] if k < .03 else c[2]) for k in np.linspace(.058, 0, 12)]
            s.slab(d, .008, side); s.lay(aa(d - .002), side); s.lay(aa(d), ramp(V / .58 + .5, *c) * (1 + .03 * L)[..., None]); s.edge(d, .8); s.tint(np.exp(-np.abs(U + .200) / .004) * aa(d), "#000000", .35); glyph(s, U, V, .022, .004 if g == "A" else .012, .115, g, "#FFFFFF")
    return s.done()

def school():
    s = Ic()
    with On(.48, .49, -13, .88) as (U, V):
        d = pg.box(0, 0, .395, .315, .026); w = wood(U, V); s.shadow(d, .040, .022, .5); s.slab(d, .030, "#5E3512"); s.lay(aa(d - .002), "#5E3512"); s.lay(aa(d), ramp(V / .63 + .5, *WOOD) * w[..., None]); s.edge(d, .7); [s.tint(aa(np.abs(np.abs(U) - np.abs(V) - .080) - .0012) * (np.abs(U) > .335) * aa(d), "#5E3512", .6)]
        i = pg.box(0, 0, .335, .255, .006); s.tint(aa(i - .004), "#4A290D"); s.tint(aa(i), ramp(V / .5 + .5, "#2E3A40", "#3C4A50", "#46555C") * (1 + .05 * noise(83, 30, 12))[..., None]); s.tint(blur(aa(-i), .010) * aa(i) * sm(.1, -.25, V), "#000000", .6); ch = .75 + .25 * noise(84, 1.2, 1.2)
        glyph(s, U, V, -.200, -.090, .062, "A", "#F4F6F4"); 
        for q in (np.abs(pg.poly((.010, -.025), (.200, -.025), (.010, -.170))) - .005, np.abs(pg.circ(-.170, .115, .062)) - .005, pg.seg(.020, .070, .245, .070, .005), pg.seg(.020, .115, .200, .115, .005), pg.seg(.020, .160, .270, .160, .005)): s.tint(aa(q) * np.clip(ch, 0, 1), "#F4F6F4", .92)
    d = seg(.560, .800, .800, .665, .026); s.shadow(d, .022, .012, .5); s.lay(aa(d - .002), "#8D979F"); rod(s, .560, .800, .800, .665, .026, "#FFFFFF", "#F4F2EA", "#BDB8A8"); sp = box(.215, .800, .105, .050, .018, .25); s.shadow(sp, .040, .016, .5); s.slab(sp, .034, "#8A6118"); s.lay(aa(sp), ramp((dk.Y - .75) / .11, "#FBE08E", "#E3B03A") * (1 + .10 * noise(85, 3, 3))[..., None]); s.edge(sp, .6); return s.done()

def drawing():
    s = Ic()
    with On(.47, .50, -10, .86) as (U, V):
        a = np.arctan2(V, U); r = np.hypot(U / 1.08, V); d = r - .365 * (1 + .05 * np.cos(2 * a + .6) + .035 * np.sin(3 * a)); d = np.maximum(d, -(np.hypot((U - .26), (V - .285) / 1.1) - .120)); d = blur(d, .006); d = np.maximum(d, -(np.hypot((U - .085) / 1.25, V - .175) - .046)); s.shadow(d, .032, .022, .5); s.slab(d, .022, "#7A4A1E"); s.lay(aa(d - .002), "#7A4A1E"); s.lay(aa(d), ramp(V / .72 + .5, "#F0CB96", "#D9A564", "#BD8444") * wood(U, V, 86, .08)[..., None]); s.edge(d, .8)
        for x, y, z, c in ((-.255, .110, .058, "#D8301F"), (-.290, -.040, .055, "#F28A1C"), (-.205, -.170, .057, "#FFD22E"), (-.050, -.240, .055, "#4FAE48"), (.110, -.225, .056, "#2C6FD1"), (.245, -.130, .054, "#7A3FB8"), (-.110, .215, .050, "#FFFFFF")):
            q = np.hypot(U - x, V - y) - z * (1 + .12 * np.sin(3 * np.arctan2(V - y, U - x) + x * 20)); s.tint(blur(aa(down(q, .010)), .007), "#2A1404", .5); c0 = rgb(c); s.lay(aa(q), ramp((V - y) / (2 * z) + .5, "#%02X%02X%02X" % tuple(int(255 * v) for v in np.clip(c0 * .7 + .3, 0, 1)), c, "#%02X%02X%02X" % tuple(int(255 * v) for v in c0 * .68))); s.tint(np.exp(-(((U - x + z * .25) / (z * .38)) ** 2 + ((V - y + z * .48) / (z * .16)) ** 2)), "#FFFFFF", .8)
    x0, y0, x1, y1 = .420, .610, .905, .150; L = np.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; u = (dk.X - x0) * ux + (dk.Y - y0) * uy; v = -(dk.X - x0) * uy + (dk.Y - y0) * ux
    h = np.maximum(np.abs(v) - .021 * np.interp(u, [.15, .28, .45, L], [.75, 1.1, .8, .35]), np.maximum(.17 - u, u - L)); f = np.maximum(np.abs(v) - .020, np.abs(u - .150) - .045); t = np.maximum(np.abs(v) - .029 * np.sqrt(np.clip(u / .055, 0, 1)) * np.interp(u, [0, .05, .11], [1, 1, .72]), np.maximum(-u, u - .110)); al = un3(h, f, t); s.shadow(al, .034, .014, .5); s.lay(aa(al - .002), "#2A1404"); s.lay(aa(h), ramp(v / .044 + .5, "#6B9BE0", "#2255A8", "#0F2C60")); s.lay(aa(f), ramp(v / .04 + .5, "#FFFFFF", "#D3D9DE", "#6C757D")); s.lay(aa(t), ramp(v / .058 + .5, "#B98350", "#6E431E", "#4A290D")); s.lay(aa(np.maximum(t, u - .062)), ramp(v / .058 + .5, "#F2705E", "#C52B1E", "#8E150C")); return s.done()

def recipes():
    s = Ic()
    with On(.47, .49, -12, .87) as (U, V):
        w, h = .400, .290; c = pg.box(0, .008, w + .012, h + .010, .014); put(s, c, .022, "#1E3A20", "#3F8A4A", "#2A6634", at=V + .5); A_ = np.abs(U); top = V + .016 * np.exp(-A_ / .06) - .014 * np.sin(np.clip(A_ / w, 0, 1) * np.pi); d = np.maximum(A_ - w, np.abs(top) - h); [s.lay(aa(down(d, k)), ramp((k * 260) % 1 + np.zeros((N, N)), "#FFFFFF", "#CFC9B8")) for k in np.linspace(.018, .002, 9)]; sh = 1 - .34 * np.exp(-A_ / .035) - .05 * np.cos(A_ * 9); s.lay(aa(d), rgb("#FFFDF5") * sh[..., None]); s.edge(d, .6)
        p = np.maximum(np.abs(U + .205) - .145, np.abs(top + .090) - .125); s.tint(aa(p), ramp((top + .215) / .25, "#FBE3B0", "#F2C46E")); q = np.hypot((U + .205), (top + .085) * 1.15); s.tint(aa(np.maximum(q - .100, p)), "#FFFFFF"); s.tint(aa(np.maximum(q - .078, p)), "#D8432E"); s.tint(aa(np.hypot(U + .225, top + .105) - .022), "#6DB84B"); s.tint(aa(np.hypot(U + .180, top + .070) - .020), "#FFE08A"); s.tint(aa(np.hypot(U + .215, top + .055) - .013), "#6DB84B")
        for k, l in enumerate((.26, .30, .22)): s.tint(aa(np.maximum(np.abs(U + .350 - l / 2) - l / 2, np.abs(top - .095 - .050 * k) - .0062)), "#9AA2A9")
        s.tint(aa(np.maximum(np.abs(U - .165) - .100, np.abs(top + .215) - .013)), "#3F8A4A")
        for k in range(8): l = (.29, .27, .30, .20, .29, .30, .26, .16)[k]; s.tint(aa(np.maximum(np.abs(U - .070 - l / 2) - l / 2, np.abs(top + .160 - .048 * k) - .0062)), "#9AA2A9")
    x0, y0, x1, y1 = .600, .745, .910, .235; L = np.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; u = (dk.X - x0) * ux + (dk.Y - y0) * uy; v = -(dk.X - x0) * uy + (dk.Y - y0) * ux; b = np.hypot(u / 1.45, v) - .070; h = np.maximum(np.abs(v) - .019, np.maximum(-u, u - L)); d = smin(b, h, .035); s.shadow(d, .034, .014, .5); s.lay(aa(d - .002), "#5E3512"); s.lay(aa(d), ramp(v / .14 + .5, "#F0CB96", "#C98F52", "#8E5A28")); s.edge(d, .7); i = np.hypot((u + .004) / 1.45, v) - .052; s.tint(aa(i), ramp((dk.Y - y0) / .16 + .5, "#7A4A1E", "#C98F52", "#E8BE86")); return s.done()

def coffee():
    s = Ic(); small(1, .5, .5)
    with On(.47, .52, 0, .88) as (U, V):
        d = pg.circ(0, 0, .400); s.shadow(d, .034, .022, .5); s.slab(d, .020, "#6C757D"); s.lay(aa(d - .002), "#6C757D"); s.lay(aa(d), ramp((V + .4) / .8, "#FFFFFF", "#EDF0F2", "#D0D6DB")); s.edge(d, .8); s.tint(np.exp(-np.abs(pg.circ(0, 0, .30)) / .006), "#8D979F", .6); s.tint(aa(np.abs(pg.circ(0, 0, .362)) - .007), "#C52B1E", .9)
        hd = np.maximum(np.abs(np.hypot((U - .285) / 1.15, V + .115) - .075) - .024, -(U - .15) * .8); s.shadow(hd, .060, .016, .4); s.slab(hd, .030, "#A6AFB7"); s.lay(aa(hd - .002), "#6C757D"); s.lay(aa(hd), ramp((V + .22) / .2, "#FFFFFF", "#D0D6DB")); s.edge(hd, .8)
        c = pg.circ(0, -.055, .250); s.shadow(c, .085, .030, .42); s.slab(c, .060, ramp((dk.X - .22) / .5, "#A6AFB7", "#FFFFFF", "#8E979F")); s.lay(aa(c - .002), "#6C757D"); s.lay(aa(c), ramp((V + .3) / .5, "#FFFFFF", "#E4E8EB")); s.edge(c, .9); i = pg.circ(0, -.055, .218); s.tint(aa(i), ramp((V + .28) / .44, "#9AA3AB", "#FFFFFF")); k = pg.circ(0, -.040, .200); s.tint(aa(k), "#3A1D0C"); r = np.hypot(U, V + .040); t = np.arctan2(V + .040, U); s.tint(aa(k + .006), ramp(r / .2, "#A9683C", "#8A4C24", "#6A3614"))
        z = np.sin(3.0 * t - r * 34); s.tint(aa(k + .020) * sm(.0, .5, z) * sm(.02, .07, r) * sm(.19, .13, r), "#F4E3C8", .92); s.tint(aa(pg.circ(0, -.040, .030)), "#F4E3C8", .9); s.tint(np.exp(-(((U + .08) / .055) ** 2 + ((V + .155) / .022) ** 2)), "#FFFFFF", .5)
    x0, y0, x1, y1 = .660, .835, .930, .520; L = np.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; u = (dk.X - x0) * ux + (dk.Y - y0) * uy; v = -(dk.X - x0) * uy + (dk.Y - y0) * ux; b = np.hypot(u / 1.5, v) - .046; h = np.maximum(np.abs(v) - np.interp(u, [.05, .2, L], [.010, .010, .021]), np.maximum(-u, np.hypot(np.maximum(u - L + .02, 0), v) - .021)); d = smin(b, np.maximum(h, u - L), .030); s.shadow(d, .026, .012, .5); s.lay(aa(d - .002), "#3A4148"); s.lay(aa(d), ramp(v / .092 + .5, "#FFFFFF", "#CDD4DA", "#7E8790")); s.edge(d, .8); i = np.hypot(u / 1.5, v) - .034; s.tint(aa(i), ramp((dk.Y - y0) / .08 + .5, "#59626B", "#C3CAD0", "#FFFFFF")); return s.done()

def tickets():
    s = Ic(); small(1, .5, .5)
    for x, y, a, c, side in ((.560, .400, 16, ("#9CC9F2", "#3F86D0", "#2A62A8"), "#153F7C"), (.440, .600, -18, ("#FFDf8E".upper(), "#F2B83A", "#D9921C"), "#8A5A0C")):
        with On(x, y, a, .88) as (U, V):
            d = pg.box(0, 0, .365, .190, .014); d = np.maximum(d, -un3(pg.circ(-.365, 0, .044), pg.circ(.365, 0, .044), *[pg.circ(.205, y_, .014) for y_ in (-.19, .19)])); put(s, d, .014, side, *c, at=V / .38 + .5, k=1 + .025 * noise(88, 3, 3)); i = np.abs(np.maximum(pg.box(-.075, 0, .235, .150, .006), -9)) - .0035; s.tint(aa(i), side, .75); s.tint(aa(np.abs(U - .205) - .0028) * ((V * 26 % 1) < .55) * aa(d), side, .9)
            t = np.arctan2(V, U + .075); r = np.hypot(U + .075, V); k = np.abs(((t + np.pi / 2) / (2 * np.pi) * 5 + .5) % 1 - .5) * 2; st = pg.poly(*[(-.075 + R_ * np.cos(np.pi / 5 * i - np.pi / 2), R_ * np.sin(np.pi / 5 * i - np.pi / 2)) for i in range(10) for R_ in ((.105, .046)[i % 2],)]); s.tint(aa(st * .7), side); [s.tint(aa(pg.box(q, 0, .024, .1, .002)), side, .35) for q in (-.255, .105)]; [s.tint(aa(pg.box(.285, -.075 + .05 * q, .040, .010, .002)), side, .8) for q in range(4)]
    return s.done()

def flashlight():
    s = Ic(); x0, y0, x1, y1 = .150, .850, .600, .400; L = np.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; u = (X - x0) * ux + (Y - y0) * uy; v = -(X - x0) * uy + (Y - y0) * ux
    e = np.maximum(np.abs(v) - .125 - .26 * (u - L - .10), -(u - L - .10)); s.lay(np.clip(aa(blur(e, .010) * .22 + .01), 0, 1) * sm(L + .42, L + .10, u) , "#FFD95A", .95); s.lay(np.clip(aa(blur(e + .035, .010) * .22 + .01), 0, 1) * sm(L + .40, L + .10, u), "#FFF6C8", .9)
    b = np.maximum(np.abs(v) - .066, np.maximum(-u, u - L)); c = np.maximum(np.abs(v) - np.interp(u, [L - .06, L + .055], [.066, .125]), np.maximum(L - .06 - u, u - L - .055)); h = np.maximum(np.abs(v) - .132, np.maximum(L + .040 - u, u - L - .115)); h = np.maximum(h, -9); al = un3(b, c, h); s.shadow(al, .046, .022, .5); s.lay(aa(al - .003), "#5E0B07")
    s.lay(aa(b), ramp(v / .132 + .5, "#FFA294", "#E03C2B", "#A81F14", "#6E0D08")); s.lay(aa(c), ramp(v / .20 + .5, "#FFA294", "#E03C2B", "#A81F14", "#6E0D08")); m = ("#FFFFFF", "#DDE2E6", "#8E979F", "#4F5860"); s.lay(aa(h), ramp(v / .264 + .5, *m)); s.tint(aa(np.abs(u - L - .055) - .003) * aa(h), "#4F5860", .7); q = np.hypot((u - L - .112) / .30, v) - .118; s.lay(aa(q * .4), ramp(v / .24 + .5, "#FFFFFF", "#FFF0B0", "#F2C24A")); q = np.maximum(np.abs(v) - .068, np.abs(u - .030) - .032); s.lay(aa(q), ramp(v / .136 + .5, *m)); [s.tint(aa(np.abs(u - .115 - .034 * k) - .006) * aa(b), "#5E0B07", .55) for k in range(5)]
    k = np.maximum(np.abs(v + .012) - .022, np.abs(u - L + .150) - .048); k = np.minimum(k, 9); s.tint(aa(k - .005), "#5E0B07", .8); s.tint(aa(k), ramp(v / .044 + .77, "#FFFFFF", "#AEB6BD")); s.tint(np.exp(-((v + .044) / .007) ** 2) * aa(un3(b, c)) * (np.abs(u - .30) < .30), "#FFFFFF", .55); return s.done()

def compass():
    s = Ic(); small(1, .5, .52)
    with On(.5, .53, 0, .92) as (U, V):
        k = np.abs(pg.circ(0, -.450, .058)) - .014; s.shadow(k, .014, .010, .45); s.lay(aa(k - .002), "#5E3E0A"); s.lay(aa(k), ramp((V + .52) / .14, *GOLD)); b = pg.box(0, -.385, .035, .030, .008); s.lay(aa(b - .002), "#5E3E0A"); s.lay(aa(b), ramp((U + .035) / .07, *GOLD))
        d = pg.circ(0, 0, .375); s.shadow(d, .048, .024, .5); s.slab(d, .040, ramp((dk.X - .12) / .76, "#7E5714", "#FFE9A0", "#A97B22", "#5E3E0A")); s.lay(aa(d - .002), "#5E3E0A"); s.lay(aa(d), ramp((V + .37) / .74, "#FFF7D6", "#E3B84C", "#B4862A")); s.edge(d, .9); i = pg.circ(0, 0, .305); s.tint(aa(i - .008), ramp((V + .31) / .62, "#7E5714", "#FFF7D6")); s.tint(aa(i), "#FBF6E6"); s.tint(blur(aa(-i), .016) * aa(i) * sm(.2, -.3, V), "#000000", .55)
        for q in range(72): a = np.radians(5 * q); r0 = .245 if q % 18 == 0 else .262 if q % 6 == 0 else .276; s.tint(aa(pg.seg(r0 * np.cos(a), r0 * np.sin(a), .290 * np.cos(a), .290 * np.sin(a), .0065 if q % 18 == 0 else .004 if q % 6 == 0 else .0018)), "#4A3A18")
        for q in range(4): a = np.radians(90 * q + 45); s.tint(aa(pg.poly((.115 * np.cos(a), .115 * np.sin(a)), (.035 * np.cos(a + .8), .035 * np.sin(a + .8)), (.035 * np.cos(a - .8), .035 * np.sin(a - .8)))), "#C9B27A", .9)
        a = np.radians(-58); c, n = np.cos(a), np.sin(a); nd = [((.225 * c, .225 * n), (-.040 * n, .040 * c), (.040 * n, -.040 * c)), ((-.225 * c, -.225 * n), (-.040 * n, .040 * c), (.040 * n, -.040 * c))]; w = un3(pg.poly(*nd[0]), pg.poly(*nd[1])); s.tint(blur(aa(down(w, .016)), .008) * aa(i), "#000000", .45); hl = (-U * n + V * c) > 0
        for p, (l, dk_) in zip(nd, (("#F2705E", "#B4241A"), ("#6B8FC4", "#23406F"))): m = aa(pg.poly(*p)); s.tint(m, np.where(hl[..., None], rgb(dk_), rgb(l)))
        q = pg.circ(0, 0, .024); s.tint(aa(q), ramp((V + .024) / .048, *GOLD)); s.tint(aa(i) * sm(.012, -.012, V + .10 + .5 * U + .5 * U * U), "#FFFFFF", .30)
    return s.done()

def scanner():
    s = Ic(); small(1, .5, .5)
    with On(.50, .50, -10, .84) as (U, V):
        d = pg.box(0, 0, .385, .420, .040); s.shadow(d, .074, .026, .5); s.slab(d, .062, ramp((dk.Y - .2) / .7, "#4A535B", "#23282D")); lo = down(d, .062); s.lay(aa(d - .002), "#3A4148"); s.lay(aa(d), ramp(V / .84 + .5, "#FFFFFF", "#DDE2E6", "#BCC4CB")); s.edge(d, 1, .003); s.rim(d, .3); g = pg.box(0, -.040, .325, .325, .010); s.tint(aa(g - .006), ramp((V + .37) / .66, "#4F5860", "#FFFFFF")); s.tint(aa(g), ramp((V + .37) / .66, "#1A2A38", "#33506A"))
        p = pg.box(-.045, -.060, .235, .265, .003); s.tint(blur(aa(down(p, .008)), .006) * aa(g), "#000000", .5); s.tint(aa(p), "#FDFCF6"); q = pg.box(-.130, -.215, .100, .070, .002); s.tint(aa(q), ramp((V + .285) / .14, "#7FB4DE", "#CFE6F4")); s.tint(aa(np.maximum(q, -.195 + .012 * np.sin(U * 40) - V)), "#5E9A50"); [s.tint(aa(pg.box(.080, -.262 + .035 * k, .075, .0055, .001)), "#8E979F") for k in range(4)]; [s.tint(aa(pg.box(-.045 - .03 * (k == 5), -.105 + .044 * k, .185 - .03 * (k == 5), .0055, .001)), "#8E979F") for k in range(6)]
        l = np.abs(V - .070); s.tint(aa(g) * np.exp(-(l / .045) ** 2), "#5CF0A0", .55); s.tint(aa(np.maximum(g, l - .009)), "#EFFFF4"); s.tint(aa(np.maximum(g, np.abs(V - .092) - .011)), "#15181B", .9)
        for k in range(3): q = pg.box(.180 + .058 * k, .362, .020, .018, .008); s.tint(aa(q - .004), "#59626B"); s.tint(aa(q), ramp((V - .345) / .036, "#FFFFFF", "#AEB6BD") if k else ramp((V - .345) / .036, "#8FE58A", "#2F9A3A"))
    return s.done()
THINGS += (podcasts, radio, tv, translate, school, drawing, recipes, coffee, tickets, flashlight, compass, scanner)


ST = ("#FFFFFF", "#D3D9DE", "#8E979F", "#59626B")

def passwords():
    s = Ic(); small(1, .5, .5); r0 = np.abs(circ(.335, .285, .150)) - .016; s.shadow(r0, .020, .012, .45); s.lay(aa(r0 - .002), "#3A4148"); s.lay(aa(r0), ramp(.5 - np.gradient(blur(r0, .002), axis=0) * N * .5, "#59626B", "#D3D9DE", "#FFFFFF"))
    for x0, y0, a, z, c, e in ((.365, .420, 42, 1.0, ST, "#3A4148"), (.300, .425, 78, .92, GOLD, "#5E3E0A")):
        with On(x0, y0, a, 1) as (U, V):
            U, V = U / z, V / z; hd = np.maximum(pg.circ(.040, 0, .112), -pg.circ(-.022, 0, .034)); sh = pg.box(.310, 0, .200, .030, .012); d = smin(hd, sh, .03); 
            for u_, h_ in ((.300, .030), (.345, .018), (.390, .038), (.435, .022), (.475, .030)): d = np.minimum(d, pg.box(u_, .025 + h_ * .5, .0155, .018 + h_ * .5, .003))
            d = d * z; s.shadow(d, .030, .014, .5); s.slab(d, .012, e); s.lay(aa(d - .002), e); s.lay(aa(d), ramp((dk.Y - y0 + .12 + .3 * (dk.X - x0)) / .52, *c[:3], c[0])); s.edge(d, .8); s.tint(aa(np.abs(V - .002) - .006) * (U > .13) * (U < .49), e, .55); q = pg.circ(.062, 0, .062); s.tint(np.exp(-np.abs(q) / .003), e, .6)
    f = np.maximum(r0, -(dk.X - .335) * .2 - (dk.Y - .285) - .02); s.lay(aa(np.maximum(r0, (dk.X - .22) * 1.0)), ramp((dk.Y - .13) / .3, "#FFFFFF", "#8E979F"))
    with On(.665, .290, 24, .95) as (U, V): d = np.maximum(pg.box(0, 0, .175, .100, .030), -pg.circ(-.130, 0, .020)); put(s, d, .016, "#7E120B", "#F2705E", "#D8301F", "#B4241A", at=V * 5 + .5); [s.tint(aa(pg.box(.035, y, w, .009, .004)), "#FFFFFF", .92) for y, w in ((-.030, .095), (.012, .070))]
    cable(s, [(.460, .235), (.495, .200), (.545, .235)], .009, "#4F5860", "#D3D9DE", t=.010); return s.done()

def security():
    s = Ic(); small(1, .5, .5); k = np.maximum(np.abs(np.where(dk.Y < .330, np.hypot(dk.X - .5, dk.Y - .330), np.abs(dk.X - .5)) - .180) - .042, dk.Y - .52); t = (.180 - np.where(dk.Y < .33, np.hypot(dk.X - .5, dk.Y - .33), np.abs(dk.X - .5))) / .084 + .5; s.shadow(k, .010, .012, .35); s.lay(aa(k - .003), "#3A4148"); s.lay(aa(k), ramp(t, "#8E979F", "#FFFFFF", "#D3D9DE", "#7E8790"))
    d = box(.5, .665, .310, .245, .050); s.shadow(d, .026, .020, .55); s.lay(aa(d - .003), "#5E3E0A"); s.lay(aa(d), ramp((dk.Y - .42) / .49, "#FFF1BC", "#E9BE50", "#C6922C", "#A97B22") * (1 + .03 * noise(91, 60, .8))[..., None]); s.edge(d, .9); s.dark(d, .4, .010); [s.tint(aa(np.abs(dk.Y - y) - .0025) * aa(d), "#7E5714", .6) for y in (.480, .850)]; [s.tint(aa(np.abs(dk.Y - y - .005) - .002) * aa(d), "#FFFFFF", .5) for y in (.480, .850)]
    p = circ(.5, .665, .105); s.tint(aa(p - .006), "#7E5714"); s.tint(aa(p), ramp((dk.Y - .56) / .21, *ST[:3])); h = np.minimum(circ(.5, .640, .034), poly((.486, .650), (.514, .650), (.526, .730), (.474, .730))); s.tint(aa(h), "#15181B"); s.tint(aa(down(h, .006)) * (1 - aa(h)), "#FFFFFF", .7); return s.done()

def assistant():
    s = Ic(); small(1, .5, .50); b = np.hypot((dk.X - .5) / 1.0, (dk.Y - .800) / .30) - .400; b = np.maximum(b * .35, -9); s.shadow(b, .030, .022, .5); s.slab(b, .036, "#2A1404"); s.lay(aa(b - .002), "#2A1404"); s.lay(aa(b), ramp((dk.X - .1) / .8, "#6A3614", "#B8764A", "#5E2E10")); s.edge(b, .6)
    d = np.maximum(np.hypot((dk.X - .5) / 1.05, (dk.Y - .740) / 1.18) - .335, dk.Y - .745); r_ = np.maximum(np.hypot((dk.X - .5), (dk.Y - .745) / .20) - .375, -9) * .4; s.tint(blur(aa(down(r_, .030)), .014) * aa(b), "#000000", .55); s.lay(aa(r_ - .002), "#5E3E0A"); s.lay(aa(r_), ramp((dk.X - .12) / .76, "#A97B22", "#FFF3C4", "#C6922C", "#7E5714")); s.edge(r_, .7)
    x = (dk.X - .5) / .352; f = x / np.sqrt(np.clip(1 - ((dk.Y - .74) / .395) ** 2, .05, 1)); s.lay(aa(d - .002), "#5E3E0A"); s.lay(aa(d), ramp((f + 1) / 2, "#8A6118", "#E3B84C", "#FFF6CE", "#F2CF72", "#C6922C", "#8A6118", "#D9AE4B")); s.tint(np.exp(-((f + .28) / .10) ** 2) * aa(d + .02) * sm(.36, .46, dk.Y), "#FFFFFF", .75); s.tint(aa(d) * sm(.60, .745, dk.Y), "#5E3E0A", .35); s.edge(d, .8)
    n = box(.5, .315, .028, .045, .006); s.shadow(n, .006, .006, .4); s.lay(aa(n - .002), "#3A4148"); s.lay(aa(n), ramp((dk.X - .472) / .056, *ST)); k = box(.5, .262, .068, .024, .022); s.shadow(k, .014, .008, .5); s.lay(aa(k - .002), "#3A4148"); s.lay(aa(k), ramp((dk.Y - .238) / .048, *ST[:3])); s.edge(k, .8); return s.done()

def search():
    s = Ic(); small(1, .5, .5); x, y, R = .405, .390, .290; ux = uy = .7071; u = (dk.X - x) * ux + (dk.Y - y) * uy; v = -(dk.X - x) * uy + (dk.Y - y) * ux
    g = circ(x, y, R); e = np.abs(g) - .036; n = np.maximum(np.abs(v) - .026, np.maximum(R - u, u - R - .100)); h = np.maximum(np.abs(v) - .052 - .008 * np.sin(np.clip((u - R - .08) / .30, 0, 1) * np.pi), np.maximum(R + .080 - u, np.hypot(np.maximum(u - .640, 0), v) - .053)); al = un3(e, n, h); s.shadow(al, .050, .022, .5)
    s.lay(aa(g), ramp((dk.Y - .1) / .58, "#CFE6F6", "#E9F5FC", "#A9CFEA"), .55); s.lay(aa(g + .034) * np.exp(-np.maximum(-g - .034, 0) / .030), "#1C559E", .40); s.lay(aa(np.maximum(circ(x, y, R - .055), circ(x + .10, y + .16, .36) * -1)), "#FFFFFF", .60); s.lay(aa(np.maximum(circ(x, y, R - .060), -circ(x - .05, y - .07, R - .045))), "#FFFFFF", .45)
    s.lay(aa(n - .002), "#3A4148"); s.lay(aa(n), ramp(v / .052 + .5, *ST)); s.lay(aa(h - .002), "#0B1838"); s.lay(aa(h), ramp(.5 - v / .12, "#0F2C60", "#23508F", "#4C80C8", "#9CC0F0")); s.tint(np.exp(-((v + .026 * -1 + .052 * 0) / .008) ** 2) * 0, "#FFFFFF"); c = np.maximum(np.abs(v) - .058, np.abs(u - R - .092) - .016); s.lay(aa(c - .002), "#5E3E0A"); s.lay(aa(c), ramp(.5 - v / .116, *GOLD[::-1]))
    s.lay(aa(e - .003), "#2A3036"); t = np.arctan2(dk.Y - y, dk.X - x); k = (g + .036) / .072; s.lay(aa(e), ramp(k, "#7E8790", "#FFFFFF", "#C3CAD0", "#6C757D") * (.88 + .12 * np.cos(2 * (t + 2.1)))[..., None]); return s.done()

def downloads():
    s = Ic(); small(1, .5, .5); bk = poly((.175, .470), (.825, .470), (.905, .700), (.095, .700)); s.lay(aa(bk - .003), "#2A3036"); s.lay(aa(bk), ramp((dk.Y - .47) / .23, "#6C757D", "#2A3036"))
    for x, c in ((0, 1),): pass
    pp = poly((.225, .505), (.775, .505), (.840, .700), (.160, .700)); s.lay(aa(pp), ramp((dk.Y - .5) / .2, "#FFFFFF", "#CFC9B8")); [s.tint(aa(np.abs(dk.Y - y) - .004) * (np.abs(dk.X - .5) < .22), "#8E979F", .7) for y in (.590, .625)]
    f = box(.5, .785, .420, .115, .030); s.shadow(f, .022, .020, .55); s.lay(aa(f - .003), "#4A535B"); s.lay(aa(f), metal(f, .67, .90, 92)); s.rim(f); s.edge(f, .9); l = box(.5, .785, .150, .042, .008); s.tint(aa(l - .009), ramp((dk.Y - .73) / .11, "#FFFFFF", "#7E8790")); s.tint(aa(l), "#FFFEF8"); [s.tint(aa(box(.5, .775 + .022 * k, .090 - .03 * k, .005, .001)), "#59626B", .8) for k in (0, 1)]
    a = poly((.405, .085), (.595, .085), (.595, .325), (.715, .325), (.500, .590), (.285, .325), (.405, .325)) - .012; a = blur(a, .004); s.shadow(a, .034, .020, .5); s.lay(aa(a - .003), "#0E2F5C"); b = blur(aa(a), .018); gy = np.gradient(b, axis=0) * N; gx = np.gradient(b, axis=1) * N; s.lay(aa(a), ramp(.48 + .016 * gy + .010 * gx - (dk.Y - .33) * .25, "#153F7C", "#2B6FC4", "#6FB4F0", "#D3EBFF")); s.edge(a, .8); return s.done()

def cloud():      # a drive that is reached from far away: a steel box with a small dish on it
    s = Ic(); small(.95, .49, .50)
    with On(.485, .585, -14, .80) as (U, V):
        d = pg.box(0, 0, .385, .370, .034); s.shadow(d, .076, .026, .5); s.slab(d, .066, ramp((dk.X - .1) / .8, "#23282D", "#4A535B", "#23282D")); s.lay(aa(d - .002), "#2A3036"); s.lay(aa(d), ramp(V / .74 + .5, "#FFFFFF", "#DDE2E6", "#C9D0D6") * (1 + .02 * noise(93, 40, 1))[..., None]); s.rim(d, .4); s.edge(d, .8, .003); i = pg.box(0, 0, .335, .318, .040); s.tint(np.exp(-np.abs(i) / .004), "#7E8790", .8); s.tint(np.exp(-np.abs(down(i, .005)) / .003), "#FFFFFF", .8)
        for x in (-.350, .350):
            for y in (-.335, .335): q = pg.circ(x, y, .017); s.tint(aa(q - .003), "#59626B"); s.tint(aa(q), ramp((V - y) / .034 + .5, *ST[:3])); s.tint(aa(pg.box(x, y, .012, .003, 0, .7)), "#3A4148")
        l = pg.box(-.050, .215, .215, .062, .008); s.tint(aa(l - .003), "#8E979F"); s.tint(aa(l), "#FFFEF8"); [s.tint(aa(pg.box(-.090 - .02 * k, .198 + .030 * k, .130 - .03 * k, .006, .001)), "#8E979F") for k in range(2)]; q = pg.circ(.245, .215, .018); s.tint(aa(q - .004), "#59626B"); s.tint(aa(q), "#53C23F"); s.tint(aa(pg.circ(.240, .209, .006)), "#E3FFD8")
        f = pg.circ(-.010, -.045, .105); s.tint(blur(aa(down(f, .020)), .016) * aa(d), "#000000", .45); s.slab(f, .018, "#4A535B"); s.lay(aa(f - .002), "#3A4148"); s.lay(aa(f), ramp((V + .15) / .21, *ST[:3])); s.edge(f, .8)
    p = seg(.500, .520, .505, .400, .022); s.lay(aa(p - .002), "#3A4148"); s.lay(aa(p), ramp((dk.X - .48) / .046, *ST))
    with On(.515, .290, 38, 1) as (U, V):       # the dish looks up to the right
        o = np.hypot(U / 1.0, V / .62) ; e = (o - .245) * .75; bk = np.maximum(np.hypot(U / .245, (V - .02) / .235) - 1, -9) * .2; w = np.minimum(e, bk); s.shadow(w, .034, .020, .45); s.lay(aa(bk - .002), "#3A4148"); s.lay(aa(bk), ramp((U + .245) / .49, "#59626B", "#D3D9DE", "#7E8790")); s.lay(aa(e - .002), "#4A535B"); s.lay(aa(e), "#F6F8F9"); i = (o - .222) * .75; s.tint(aa(i), ramp((U * .7 + V * .9 + .22) / .44, "#8E979F", "#D3D9DE", "#FFFFFF")); s.edge(e, .8)
        for a in (-.170, .170): q = pg.seg(a, .030, 0, -.205, .0065); s.lay(aa(q - .0015), "#4F5860"); s.lay(aa(q), "#D3D9DE")
        k = pg.circ(0, -.215, .036); s.shadow(k, .012, .008, .4); s.lay(aa(k - .002), "#8A3F08"); s.lay(aa(k), ramp(np.hypot(U + .012, V + .23) / .06, "#FFD9AE", "#F08A24", "#B4560C"))
    return s.done()

def home():
    s = Ic(); small(1, .5, .5); gr = np.hypot((dk.X - .5), (dk.Y - .860) / .22) - .440; gr = gr * .4; s.shadow(gr, .022, .020, .5); s.slab(gr, .024, "#2A5A24"); s.lay(aa(gr - .002), "#23501E"); s.lay(aa(gr), ramp((dk.Y - .77) / .18, "#A6DB72", "#5EA63E") * (1 + .10 * noise(94, 2.5, 2.5))[..., None])
    ch = box(.700, .270, .042, .110, .003); s.lay(aa(ch - .002), "#5E1E10"); s.lay(aa(ch), ramp((dk.X - .658) / .084, "#D9745A", "#A83F28")); c = box(.700, .165, .054, .016, .003); s.lay(aa(c), "#E9E2D2"); w = np.maximum(box(.5, .640, .285, .230, .002), -9); s.shadow(w, .010, .018, .35); s.lay(aa(w - .002), "#8A7A54"); s.lay(aa(w), ramp((dk.Y - .4) / .47, "#EBD9A8", "#FFF3CF", "#F2DFAE")); [s.tint(aa(np.abs(dk.Y - .46 - .034 * k) - .0014) * aa(w), "#B9A26A", .55) for k in range(12)]
    gb = poly((.5, .165), (.790, .430), (.210, .430)); s.lay(aa(gb), "#F7E7BB"); rf = un3(poly((.5, .085), (.5, .200), (.120, .545), (.065, .485)), poly((.5, .085), (.5, .200), (.880, .545), (.935, .485))); s.tint(blur(aa(down(rf, .030)), .016) * aa(un3(w, gb)), "#3A2208", .55); s.lay(aa(rf - .003), "#5E0B07"); s.lay(aa(rf), ramp((np.abs(dk.X - .5) * .9 - (dk.Y - .085)) * 5 + .85, "#8E150C", "#D8301F", "#FF9484")); [s.tint(aa(np.abs(np.abs(dk.X - .5) - .045 - .052 * k) - .0018) * aa(rf), "#7E120B", .5) for k in range(8)]; s.edge(rf, .8)
    dr = box(.5, .765, .062, .105, .004); s.lay(aa(dr - .010), "#FFFFFF"); s.lay(aa(dr), ramp((dk.X - .438) / .124, "#4C80C8", "#2255A0")); [s.tint(np.exp(-np.abs(box(.5, y, .038, .034, .002)) / .0025), "#0F2C60", .6) for y in (.720, .805)]; k = circ(.545, .770, .008); s.lay(aa(k), "#F2CF72"); o = circ(.5, .345, .045); s.lay(aa(o - .009), "#FFFFFF"); s.lay(aa(o), ramp((dk.Y - .3) / .09, "#22394E", "#7FA9CC"))
    for x in (.315, .685): q = box(x, .640, .062, .066, .002); s.lay(aa(q - .010), "#FFFFFF"); s.lay(aa(q), ramp((dk.Y - .57) / .13, "#22394E", "#4C7598", "#A9CFEA")); s.lay(aa(np.minimum(np.abs(dk.X - x), np.abs(dk.Y - .640)) - .004) * aa(q), "#FFFFFF"); b = box(x, .730, .080, .018, .004); s.lay(aa(b), ramp((dk.Y - .71) / .04, "#C98F52", "#7A4A1E")); [s.lay(aa(circ(x + .032 * j, .708, .018)), ("#E8503F", "#FFD24A", "#E8503F")[j + 1]) for j in (-1, 0, 1)]
    p = poly((.445, .872), (.555, .872), (.605, .955), (.395, .955)); s.lay(aa(p) * aa(gr), ramp((dk.Y - .87) / .08, "#D9D2C1", "#B9B09B")); return s.done()

def people():     # two turned wooden pieces, one plain and one painted red: no faces
    s = Ic(); small(1, .5, .5)
    for x, y, z, c, e, g in ((.650, .450, .90, ("#FFB3A8", "#E03C2B", "#A81F14", "#6E0D08"), "#4E0906", .02), (.365, .500, 1.0, ("#FFF0D2", "#EBC38A", "#C08A4C", "#8E5A28"), "#5E3512", .10)):
        hd = np.hypot(dk.X - x, dk.Y - y + .235 * z) - .138 * z; yy = (dk.Y - y) / z; hw = np.interp(yy, [-.16, -.08, .02, .30, .40], [.090, .135, .158, .168, .160]) * z; hw = hw * 1.0; bd = np.maximum(np.abs(dk.X - x) - hw, np.maximum((-.14 - yy) * z, np.where(dk.Y > y + .36 * z, (np.hypot((dk.X - x) / (.165 * z), (dk.Y - y - .36 * z) / (.045 * z)) - 1) * .05, -9))); al = un3(hd, bd); s.shadow(al, .022, .022, .5); s.lay(aa(al - .003), e); gr = (1 + g * (.6 * noise(101, 3, 60) + .5 * np.sin((dk.X - x) * 130 + 3 * noise(102, 14, 60))))[..., None]
        s.lay(aa(bd), np.clip(ramp((dk.X - x) / (2 * hw) + .5, c[1], c[0], c[1], c[2], c[3]) * gr, 0, 1)); s.tint(blur(aa(down(hd, .020 * z)), .014) * aa(bd), e, .6); s.lay(aa(hd - .002), e); s.lay(aa(hd), np.clip(ramp(np.hypot(dk.X - x + .045 * z, dk.Y - y + .290 * z) / (.225 * z), "#FFFFFF", c[0], c[1], c[2]) * gr, 0, 1)); s.tint(np.exp(-(((dk.X - x + .050 * z) / .034) ** 2 + ((dk.Y - y + .300 * z) / .022) ** 2)), "#FFFFFF", .75)
        if g > .05: s.tint(aa(np.abs(yy - .02 - .12 * ((dk.X - x) / z) ** 2 * -4) - .014) * aa(bd), "#C52B1E", .9)
        else: s.tint(aa(np.abs(yy - .02 - .12 * ((dk.X - x) / z) ** 2 * -4) - .014) * aa(bd), "#F6E3C0", .95)
    return s.done()

def pets():
    s = Ic(); small(1, .5, .5)
    with On(.47, .47, 0, .82) as (U, V):
        d = pg.circ(0, 0, .390); s.shadow(d, .120, .028, .5); s.slab(d, .105, ramp((dk.X - .08) / .78, "#7E120B", "#F2705E", "#C52B1E", "#6E0D08")); s.lay(aa(d - .002), "#6E0D08"); s.lay(aa(d), ramp((V + .39) / .78, "#FFB3A8", "#E03C2B")); s.edge(d, .8); i = pg.circ(0, 0, .335); s.tint(aa(i), ramp((V + .33) / .6, "#5E0B07", "#B4241A")); f = pg.circ(0, .010, .310); s.tint(aa(f), "#4A290D"); r = np.random.default_rng(5)
        for k in range(150):
            a, q = r.uniform(0, 6.28), .290 * np.sqrt(r.uniform(0, 1)); x, y = q * np.cos(a), .010 + q * np.sin(a) - .020 * (1 - q / .29); z = r.uniform(.026, .036); t = pg.circ(x, y, z); n = np.abs(U - x) < .06; s.tint(blur(aa(down(t, .008)), .004) * aa(i) if k % 5 == 0 else aa(down(t, .006)) * aa(i), "#1A0A02", .5); s.lay(aa(t), ramp((V - y) / (2 * z) + .5, *(("#EBB878", "#B9763A", "#7A4A1E"), ("#D9A05E", "#9C5E2A", "#5E3512"))[k % 2])); s.tint(aa(pg.circ(x - .006, y - .010, .007)), "#FFE3B8", .6)
    x0, y0, x1, y1 = .540, .860, .850, .660; L = np.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; k = un3(*[circ(x + j * .038 * -uy + o * ux * .012, y + j * .038 * ux, .049) for x, y, o in ((x0, y0, -1), (x1, y1, 1)) for j in (-1, 1)]); d = smin(k, seg(x0, y0, x1, y1, .036), .03); s.shadow(d, .032, .014, .55); s.slab(d, .014, "#A89A78"); s.lay(aa(d - .002), "#6E6040"); b = blur(aa(d), .014); s.lay(aa(d), ramp(.45 + .016 * np.gradient(b, axis=0) * N, "#D9C9A0", "#F7EED6", "#FFFFFF")); s.edge(d, .8); return s.done()

def plants():
    s = Ic(); small(1, .5, .5); sc = np.hypot(dk.X - .5, (dk.Y - .880) / .22) - .245; sc = sc * .4; s.shadow(sc, .020, .018, .5); s.slab(sc, .018, "#7A2F14"); s.lay(aa(sc - .002), "#6E2A12"); s.lay(aa(sc), ramp((dk.X - .25) / .5, "#B9552E", "#F0A27A", "#A84A26"))
    for x1, y1, w, b, sh in ((.150, .330, .060, -.10, .80), (.850, .310, .060, .10, .80), (.300, .140, .062, -.06, .92), (.690, .120, .062, .06, .92), (.500, .060, .066, .02, 1), (.225, .520, .052, -.12, 1), (.775, .505, .052, .12, 1)):
        x0, y0 = .5 + (x1 - .5) * .18, .600; T_ = (dk.Y - y0) / (y1 - y0); t = np.clip(T_, -.05, 1.02); cx = x0 + (x1 - x0) * t + b * np.sin(np.clip(t, 0, 1) * np.pi) * .9; hw = w * np.sin(np.clip(t, 0, 1) ** .62 * np.pi) ** .9 + .006; sl = np.sqrt(1 + ((x1 - x0) / (y1 - y0)) ** 2); d = np.maximum((np.abs(dk.X - cx) - hw) / sl, np.maximum(-T_, T_ - 1) * abs(y1 - y0)); s.lay(blur(aa(down(d, .012)), .010), "#0B2A0C", .35); s.lay(aa(d - .002), "#1C4A1E"); q = (dk.X - cx) / np.maximum(hw, .004); s.lay(aa(d), np.clip(ramp(.5 + .5 * np.sign(q) * .35 + .25 * q + (1 - t) * .25, "#B6E27A", "#6DB84B", "#2F7A2C") * sh, 0, 1)); s.tint(aa(np.abs(dk.X - cx) - .0035) * aa(d), "#DDF5B0", .8)
    p = poly((.300, .610), (.700, .610), (.645, .880), (.355, .880)); s.shadow(p, .010, .012, .4); s.lay(aa(p - .003), "#6E2A12"); s.lay(aa(p), ramp((dk.X - .3) / .4, "#B9552E", "#F0A27A", "#CF6A40", "#8E3A1C")); r_ = box(.5, .600, .228, .042, .010); s.tint(blur(aa(down(r_, .022)), .012) * aa(p), "#2A0A00", .55); s.lay(aa(r_ - .003), "#6E2A12"); s.lay(aa(r_), ramp((dk.X - .27) / .46, "#C9613A", "#FFC0A0", "#DD7A50", "#9C4524")); s.edge(r_, .7); return s.done()

def sleep():
    s = Ic()
    with On(.49, .51, -12, .86) as (U, V):
        d = pg.box(0, 0, .400, .285, .090); d = d + .055 * np.exp(-((np.abs(U) - .10) ** 2 / .035)) * np.exp(-((np.abs(V) - .30) ** 2 / .010)) * .6; d = blur(d, .010); s.shadow(d, .060, .028, .48); s.slab(d, .040, "#8FA6C6"); s.lay(aa(d - .002), "#5E7698"); b = blur(aa(d), .060); gy, gx = np.gradient(b, axis=0) * N, np.gradient(b, axis=1) * N; s.lay(aa(d), ramp(.60 + .055 * gy + .02 * gx, "#B9CBE2", "#DDE8F5", "#F6FAFE", "#FFFFFF")); s.edge(d, .8); e = np.abs(d + .030); s.tint(np.exp(-e / .004), "#8FA6C6", .8)
        for x, y, a, l in ((-.30, -.17, .7, .09), (.30, -.17, 2.4, .09), (-.31, .17, -.6, .08), (.31, .17, -2.5, .08), (-.06, .21, .05, .10)): q = pg.seg(x, y, x + l * np.cos(a), y + l * np.sin(a), .001); s.tint(np.exp(-np.maximum(q, 0) / .010), "#8FA6C6", .55)
    with On(.51, .47, 9, .88) as (U, V):
        m = smin(np.hypot((U + .150) / 1.30, (V - .010)) - .135, np.hypot((U - .150) / 1.30, (V - .010)) - .135, .06); m = np.maximum(m, -(np.hypot(U, (V - .195) / 1.2) - .075)); st = un3(pg.seg(-.31, -.005, -.415, .020, .014), pg.seg(.31, -.005, .415, .020, .014)); s.shadow(st, .010, .008, .4); s.lay(aa(st), ramp((V + .03) / .06, "#5B62B8", "#23285E")); m = blur(m, .004); s.shadow(m, .030, .016, .5); s.slab(m, .012, "#121640"); s.lay(aa(m - .002), "#121640"); b = blur(aa(m), .022); s.lay(aa(m), ramp(.42 + .020 * np.gradient(b, axis=0) * N, "#1B2058", "#343C94", "#6A73D0", "#C3C8F6")); s.tint(np.exp(-np.abs(m + .018) / .003) * (((U * 60 + V * 40) % 1) < .62), "#C3C8F6", .8)
        q = np.maximum(pg.circ(.155, .005, .070), -pg.circ(.187, -.018, .060)); s.tint(aa(q), "#FFE08A"); [s.tint(aa(np.abs((U - x) * .7 + (V - y) * .7) + np.abs((U - x) * .7 - (V - y) * .7) - z), "#FFE08A") for x, y, z in ((-.19, -.030, .020), (-.120, .045, .014), (-.235, .050, .011))]
    return s.done()

def calm():
    s = Ic(); small(1, .5, .5); g = np.exp(-(((dk.X - .5) / .21) ** 2 + ((dk.Y - .285) / .20) ** 2) * 1.4); s.lay(np.clip(g * .75 - .12, 0, 1) * (np.hypot(dk.X - .5, dk.Y - .285) < .33), "#FFC85A"); d = np.hypot(dk.X - .5, (dk.Y - .840) / .26) - .385; d = d * .42; s.shadow(d, .034, .022, .5); s.slab(d, .026, "#23282D"); s.lay(aa(d - .002), "#23282D"); s.lay(aa(d), ramp((dk.Y - .74) / .2, *ST[:3])); s.edge(d, .9); i = np.hypot(dk.X - .5, (dk.Y - .840) / .26) - .310; s.tint(aa(i * .42), ramp((dk.Y - .76) / .16, "#7E8790", "#DDE2E6")); hd = np.abs(np.hypot(dk.X - .905, dk.Y - .800) - .052) - .015; s.shadow(hd, .012, .010, .4); s.lay(aa(hd - .002), "#3A4148"); s.lay(aa(hd), ramp((dk.Y - .74) / .13, *ST))
    c = np.maximum(np.abs(dk.X - .5) - .150, np.maximum(.435 - dk.Y, np.hypot(dk.X - .5, (dk.Y - .820) / .28) - .150)); c = np.where(dk.Y > .82, np.maximum(np.abs(dk.X - .5) - .150, (np.hypot(dk.X - .5, (dk.Y - .820) / .28) - .150) * .4), np.maximum(np.abs(dk.X - .5) - .150, .435 - dk.Y)); s.tint(blur(aa(down(c, .02)), .016) * aa(d), "#000000", .5); s.lay(aa(c - .002), "#8A5A0C"); s.lay(aa(c), ramp((dk.X - .35) / .30, "#F2C66A", "#FFF6DA", "#F9DDA0", "#D09A3C")); s.tint(aa(c) * sm(.62, .43, dk.Y), "#FFB040", .45)
    t = np.hypot(dk.X - .5, (dk.Y - .435) / .28) - .150; t = t * .42; s.lay(aa(t - .002), "#C28A2C"); s.lay(aa(t), ramp((dk.Y - .39) / .09, "#FFF0C0", "#FFD98A")); p = (np.hypot(dk.X - .5, (dk.Y - .440) / .28) - .100) * .42; s.tint(aa(p), ramp((dk.Y - .41) / .06, "#F2B24A", "#FFF2C8")); dr = un3(seg(.385, .45, .385, .560, .017), circ(.385, .575, .021)); s.lay(blur(aa(dr - .002), .003), "#C28A2C", .7); s.lay(aa(dr), ramp((dk.X - .37) / .035, "#FFF6DA", "#F2CE84")); w = seg(.5, .438, .503, .375, .0075); s.lay(aa(w), "#3A2208")
    y = (.415 - dk.Y) / .300; hw = .068 * np.sqrt(np.clip(y / .20, 0, 1)) * np.clip((1 - y) / .80, 0, 1) ** .9 ; cx = .5 + .012 * np.sin(y * 5); f = np.maximum(np.abs(dk.X - cx) - hw, np.maximum(-y, y - 1) * .3); f = np.where((y < 0) | (y > 1), .05, f); s.lay(aa(blur(f, .006) * .5), ramp(np.abs(dk.X - cx) / np.maximum(hw, .01), "#FFFDF0", "#FFE27A", "#F58A1F")); s.lay(np.exp(-(((dk.X - .5) / .020) ** 2 + ((dk.Y - .388) / .020) ** 2)), "#4C80E0", .55); return s.done()

def sports():
    s = Ic(); x0, y0 = .400, .375; ux, uy = np.cos(np.radians(47)), np.sin(np.radians(47)); small(1, .5, .5); u = (dk.X - x0) * ux + (dk.Y - y0) * uy; v = -(dk.X - x0) * uy + (dk.Y - y0) * ux; e = np.hypot(u / 1.22, v) - .255; r_ = np.abs(e) - .026; h = np.maximum(np.abs(v) - .034, np.maximum(.470 - u, u - .715)); th = un3(seg(x0 + ux * .215 - uy * .175, y0 + uy * .215 + ux * .175, x0 + ux * .485 - uy * .012, y0 + uy * .485 + ux * .012, .018), seg(x0 + ux * .215 + uy * .175, y0 + uy * .215 - ux * .175, x0 + ux * .485 + uy * .012, y0 + uy * .485 - ux * .012, .018)); al = un3(r_, h, th)
    gd = np.minimum(np.abs(((u * 19) % 1) - .5) / 19, np.abs(((v * 19) % 1) - .5) / 19) - .0030; gd = np.maximum(gd, e); s.lay(blur(aa(down(gd, .026)), .006), "#000000", .30); s.shadow(al, .034, .016, .5); s.lay(aa(gd - .0012), "#8E979F", .8); s.lay(aa(gd), "#FFFFFF")
    for d in (th, r_): s.lay(aa(d - .003), "#0E2C58"); s.lay(aa(d), ramp(.5 - np.gradient(blur(d, .003), axis=0) * N * .5, "#123C78", "#2B6FC4", "#BFDDFB"))
    s.tint(aa(np.abs(np.arctan2(v, u) - 2.6) - .20) * aa(r_), "#FFFFFF", .85); s.tint(aa(np.abs(np.arctan2(v, u) + 2.6) - .20) * aa(r_), "#FFFFFF", .85); s.lay(aa(h - .003), "#15181B"); s.lay(aa(h), ramp(v / .068 + .5, "#4A535B", "#2A3036", "#0D0F11")); s.tint(aa(h) * (((u * 26 + v * 9) % 1) < .14), "#8E979F", .7); k = np.maximum(np.abs(v) - .040, np.abs(u - .715) - .016); s.lay(aa(k - .002), "#0E2C58"); s.lay(aa(k), ramp(v / .08 + .5, "#BFDDFB", "#2B6FC4", "#123C78"))
    x, y, R = .300, .790, .130; b = circ(x, y, R); s.shadow(b, .036, .018, .5); s.lay(aa(b - .003), "#5E7A0C"); s.lay(aa(b), ramp(np.hypot(dk.X - x + .04, dk.Y - y + .05) / .20, "#FBFFC8", "#DCEB4A", "#B4CC26", "#7E9A14") * (1 + .10 * noise(95, 2, 2))[..., None]); [s.tint(aa(np.abs(circ(x + sg * .150, y + sg * .045, .125)) - .0065) * aa(b), "#FFFFFF", .95) for sg in (-1, 1)]; return s.done()

def work():
    s = Ic()
    with On(.49, .55, -10, .88) as (U, V):
        h = np.maximum(np.abs(pg.box(0, -.300, .120, .080, .035)) - .019, V + .235); s.shadow(h, .022, .012, .5); s.lay(aa(h - .002), "#0B0D0F"); s.lay(aa(h), ramp((V + .40) / .15, "#7E8790", "#23282D")); d = pg.box(0, .005, .400, .265, .034); L = noise(96, 3, 3); s.shadow(d, .078, .028, .5); s.slab(d, .066, "#2A1207"); s.lay(aa(d - .002), "#1E0C04"); s.lay(aa(d), ramp(V / .53 + .5, "#94552E", "#6E3817", "#4E240C") * (1 + .05 * L)[..., None]); s.edge(d, .5); s.tint(aa(np.abs(d + .020) - .0018) * (((U + V) * 48 % 1) < .6), "#D9A06E", .7)
        f = np.maximum(pg.box(0, -.100, .395, .175, .034), np.hypot(U / 1.6, V + .33) - .395); s.tint(blur(aa(down(f, .014)), .010) * aa(d), "#0A0400", .6); s.lay(aa(np.maximum(f, d)), ramp((V + .26) / .34, "#A9683C", "#7B431F") * (1 + .05 * L)[..., None]); s.tint(aa(np.abs(np.maximum(f, d) + .016) - .0016) * (((U - V) * 48 % 1) < .6), "#E8C79A", .65); s.edge(np.maximum(f, d), .5)
        for x in (-.200, .200): q = pg.box(x, .070, .040, .054, .010); s.shadow(q, .012, .008, .5); s.lay(aa(q - .002), "#5E3E0A"); s.lay(aa(q), ramp((V - .016) / .108, *GOLD[:3])); s.edge(q, .8); s.tint(aa(pg.circ(x, .070, .013)), "#3A2208"); s.tint(aa(pg.box(x, .088, .004, .016, .002)), "#3A2208")
    return s.done()

def gifts():
    s = Ic(); small(1, .5, .53)
    with On(.49, .50, -16, .86) as (U, V):
        d = pg.box(0, 0, .365, .330, .010); s.shadow(d, .110, .030, .5); s.slab(d, .100, ramp((dk.X - .1) / .8, "#12525A", "#1D6E78", "#0E3F46")); lo = np.maximum(np.abs(U) - .048, 0); s.lay(aa(d - .002), "#0E3F46"); s.lay(aa(d), ramp(V / .66 + .5, "#7FD0D4", "#3BA3AC", "#24808A")); s.tint(aa(np.hypot(((U * 9 + (np.floor(V * 9) % 2) * .5) % 1) - .5, (V * 9 % 1) - .5) / 9 - .0125) * aa(d), "#FFFFFF", .75); s.edge(d, .8)
        for a, b in ((U, V), (V, U)): q = np.maximum(np.abs(a) - .046, d); s.tint(blur(aa(q - .004), .006) * aa(d), "#0A2C30", .45); s.lay(aa(q), ramp(a / .092 + .5, "#F2705E", "#D8301F", "#B4241A"))
        for k in np.linspace(.100, .004, 26): s.lay(aa(down(np.maximum(np.abs(U) - .046, np.maximum(np.abs(V - .322) - .008, V - .330)), k)), ramp(U / .092 + .5, "#C52B1E", "#96180F"))
    x, y = .490, .455
    for sg in (-1, 1): t = poly((x, y), (x + sg * .070, y + .020), (x + sg * .230, y + .190), (x + sg * .165, y + .195), (x + sg * .140, y + .250)); s.shadow(t, .018, .010, .45); s.lay(aa(t - .002), "#7E120B"); s.lay(aa(t), ramp((dk.Y - y) / .25, "#A81F14", "#E8503F", "#C52B1E"))
    for sg in (-1, 1):
        u, v = (dk.X - x) * sg, dk.Y - y + .045 + .22 * np.maximum((dk.X - x) * sg, 0); l = np.maximum(np.abs(v) - .105 * np.sin(np.clip(u / .265, 0, 1) ** .62 * np.pi) ** .75 - .004, np.maximum(-u, u - .265)); l = blur(l, .004); s.shadow(l, .040, .016, .5); s.lay(aa(l - .002), "#7E120B"); s.lay(aa(l), ramp(v / .22 + .5, "#FFB3A8", "#EE5A49", "#C52B1E", "#96180F")); i = np.maximum(np.abs(v - .012) - .050 * np.sin(np.clip((u - .085) / .150, 0, 1) * np.pi) ** .8, np.maximum(.085 - u, u - .235)); s.tint(aa(blur(i, .004)), "#6E0D08", .85); s.edge(l, .8)
    k = box(x, y - .015, .048, .052, .024); s.shadow(k, .016, .010, .5); s.lay(aa(k - .002), "#7E120B"); s.lay(aa(k), ramp((dk.Y - y + .065) / .10, "#FFB3A8", "#E03C2B", "#A81F14")); s.edge(k, .8); return s.done()

def tasks():
    s = Ic()
    with On(.46, .52, 11, .88) as (U, V):
        d = pg.box(0, 0, .325, .415, .026); s.shadow(d, .032, .020, .5); s.slab(d, .020, "#4A290D"); s.lay(aa(d - .002), "#4A290D"); s.lay(aa(d), ramp(V / .83 + .5, *WOOD) * wood(U, V, 97)[..., None]); s.edge(d, .7); p = pg.box(0, .030, .280, .355, .004); s.shadow(p, .008, .008, .4); s.lay(aa(p), ramp(V / .7 + .5, "#FFFFFF", "#F2F0E8")); s.edge(p, .5)
        for k in range(4):
            y = -.170 + .135 * k; q = pg.box(-.185, y, .038, .038, .005); s.tint(aa(np.abs(q) - .0045), "#59626B"); s.tint(aa(pg.box(.070, y - .012, .155 - .03 * (k % 2), .0085, .002)), "#8E979F"); s.tint(aa(pg.box(.035 - .01 * k, y + .020, .110, .0065, .002)), "#C3CAD0")
            if k < 3: s.tint(aa(un3(pg.seg(-.212, y - .006, -.190, y + .022, .0105), pg.seg(-.190, y + .022, -.135, y - .055, .0105))), "#D8301F")
        c = np.minimum(pg.box(0, -.370, .130, .040, .012), pg.box(0, -.415, .062, .036, .020)); s.shadow(c, .018, .010, .5); s.lay(aa(c - .002), "#3A4148"); s.lay(aa(c), ramp((V + .45) / .12, *ST[:3])); s.edge(c, .8); s.tint(aa(pg.circ(0, -.418, .016)), "#2A3036")
    pen(s, .560, .800, .925, .420, .032, ("#A6E08A", "#3F9A44", "#1C5A28")); return s.done()

def meetings():
    s = Ic(); small(1, .5, .5)
    with On(.5, .5, 0, .86) as (U, V):
        for k, c in enumerate((("#F2705E", "#C52B1E", "#7E120B"), ("#FBD071", "#E3A021", "#8A5A0C"), ("#8FD08A", "#3F9147", "#1C4A1E"), ("#7FB8F0", "#2B6FC4", "#123C78"), ("#C39AE6", "#7A3FB8", "#43206E"), ("#FFB46A", "#E8751C", "#8A3F08"))):
            a = np.radians(60 * k - 90); x, y = .370 * np.cos(a), .370 * np.sin(a); u, v = (U - x) * np.cos(a) + (V - y) * np.sin(a), -(U - x) * np.sin(a) + (V - y) * np.cos(a); bx = lambda w, h, r, ox=0: (lambda qx, qy: np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r)(np.abs(u - ox) - w + r, np.abs(v) - h + r); q = bx(.075, .092, .030); s.shadow(q, .040, .018, .5); s.slab(q, .024, c[2]); s.lay(aa(q - .002), c[2]); s.lay(aa(q), ramp((V - y) / .19 + .5, c[0], c[1])); s.edge(q, .7); b = bx(.020, .098, .018, .070); s.shadow(b, .008, .006, .4); s.lay(aa(b - .002), c[2]); s.lay(aa(b), ramp((V - y) / .2 + .5, c[0], c[1])); s.edge(b, .8)
        d = pg.circ(0, 0, .300); s.shadow(d, .070, .026, .5); s.slab(d, .030, "#4A290D"); s.lay(aa(d - .002), "#4A290D"); s.lay(aa(d), ramp(V / .6 + .5, "#E8BE86", "#C98F52", "#A9683A") * wood(U, V, 98, .09)[..., None]); s.edge(d, .8); s.tint(np.exp(-np.abs(d + .022) / .003), "#5E3512", .6)
        for k in range(6): a = np.radians(60 * k - 90); x, y = .205 * np.cos(a), .205 * np.sin(a); u, v = (U - x) * np.cos(a) + (V - y) * np.sin(a), -(U - x) * np.sin(a) + (V - y) * np.cos(a); q = np.maximum(np.abs(u) - .046, np.abs(v) - .036); s.tint(blur(aa(down(q, .006)), .005), "#2A1404", .45); s.lay(aa(q), "#FFFFFF"); [s.tint(aa(np.maximum(np.abs(u - j) - .003, np.abs(v) - .024)), "#8E979F", .8) for j in (-.020, 0, .020)]
        g = pg.circ(0, 0, .072); s.tint(blur(aa(down(g, .016)), .010), "#2A1404", .5); s.lay(aa(g - .002), "#59626B"); s.lay(aa(g), ramp((V + .07) / .14, *ST[:3])); s.lay(aa(pg.circ(0, 0, .050)), ramp((V + .05) / .1, "#2F7A2C", "#8FD04F")); s.edge(g, .8)
    return s.done()
THINGS += (passwords, security, assistant, search, downloads, cloud, home, people, pets, plants, sleep, calm, sports, work, gifts, tasks, meetings)


THINGS = {f.__name__: f for f in THINGS}


@lru_cache(4)

def whole(job): return THINGS[job]()


def draw(job, px, night=False):
    """The thing is a little smaller than the picture, so that the soft edge of the launcher has room round it."""
    k = round(px * .96); im = Image.new("RGBA", (px, px), (0, 0, 0, 0)); im.paste(whole(job).resize((k, k), Image.LANCZOS), ((px - k) // 2,) * 2); return im


STYLE = dict(name="Paper and Steel", has=tuple(THINGS), draw=draw, halo=.95)
