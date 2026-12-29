"""The kit of Paper and Steel, and its first six things. A thing of daily use lies on a desk and is seen from above, turned a little, with a small tool across it; what belongs to the phone itself stands straight.
Close to a photograph, still a drawing. One light from above, a soft shadow under everything. Units: 0..1, y down, drawn three times as large as it is saved. The other fifty-five are in tabletop.py."""
import numpy as np
import glossy as pg
from glossy import N, X, Y, rgb, aa, sm, circ, box, seg, poly, ramp, blur, noise
from PIL import Image
X0, Y0 = X, Y
class On:                       # draw in the plane of the desk: middle, turn, how flat it is seen
    def __init__(s, x, y, a, k=.80): a = np.radians(a); s.v = (x, y, np.cos(a), np.sin(a), k)
    def __enter__(s):
        x, y, c, n, k = s.v; s.o = pg.X, pg.Y; u, w = X - x, (Y - y) / k; pg.X, pg.Y = u * c + w * n, -u * n + w * c; return pg.X, pg.Y
    def __exit__(s, *_): pg.X, pg.Y = s.o
down = lambda d, t: d[np.clip(np.arange(N) - int(t * N), 0, N - 1)]            # the same shape, t lower
class Ic:
    def __init__(s):
        global X, Y
        X, Y = pg.X, pg.Y = X0, Y0; s.c = np.zeros((N, N, 3)); s.a = np.zeros((N, N))
    def lay(s, m, c, o=1.):
        m = np.clip(m, 0, 1) * o; c = rgb(c) if isinstance(c, str) else c; s.c = s.c * (1 - m)[..., None] + c * m[..., None]; s.a = s.a * (1 - m) + m; return s
    def tint(s, m, c, o=1.): m = (np.clip(m, 0, 1) * o * (s.a > .001))[..., None]; s.c = s.c * (1 - m) + (rgb(c) if isinstance(c, str) else c) * s.a[..., None] * m; return s
    def shadow(s, d, t=.012, r=.012, o=.42): s.lay(blur(aa(down(d, t)), r), "#000000", o); return s.lay(blur(aa(down(d, t * .4)), r * .3), "#000000", o * .6)
    def slab(s, d, t, side):    # thickness below a shape
        for k in np.linspace(t, 0, 14)[:-1]: s.lay(aa(down(d, k)), side if isinstance(side, str) else side)
        return s
    def edge(s, d, o=.6, w=.0022, c="#FFFFFF"): g = np.gradient(blur(d, .004), axis=0) * N; return s.tint(np.exp(-np.abs(d + w * 1.4) / w) * np.clip(-g, 0, 1) * aa(d), c, o)
    def dark(s, d, o=.35, w=.004): g = np.gradient(blur(d, .004), axis=0) * N; return s.tint(np.exp(-np.abs(d) / w) * np.clip(g + .15, 0, 1) * aa(d), "#000000", o)
    def rim(s, d, o=.55, w=.0035): return s.tint(np.exp(-np.maximum(-d, 0) / w) * aa(d), "#2A3036", o)
    def done(s):
        a = np.dstack([s.c, s.a]).reshape(432, 3, 432, 3, 4).mean((1, 3)); a[..., :3] /= np.maximum(a[..., 3:], 1e-6); return Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + .5))
def small(k, x, y):              # draws the next thing smaller, its middle at x, y
    global X, Y
    X = pg.X = (pg.X - x) / k + .5; Y = pg.Y = (pg.Y - y) / k + .5
def rod(s, x0, y0, x1, y1, r, *c, t=.02):   # a round bar with light from above
    d = seg(x0, y0, x1, y1, r); L = np.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    if ny < 0: nx, ny = -nx, -ny
    q = ((X - x0) * nx + (Y - y0) * ny) / r; s.lay(aa(d), ramp((q + 1) / 2, *c)); return d
STEEL = ("#FFFFFF", "#D4D9DE", "#8E969E", "#C3C9CF")
def phone():
    s = Ic()
    with On(.52, .55, 24, .82) as (U, V):
        d = pg.box(0, 0, .345, .265, .016); s.shadow(d, .016, .016); s.slab(d, .012, "#B9B4A4"); s.lay(aa(d), ramp(V / .53 + .5, "#FFFFFF", "#EDEBE2"))
        for k in range(6): s.tint(aa(np.abs(V + .125 - k * .064) - .0016) * (np.abs(U) < .32), "#8FB2CF", .8)
        s.tint(aa(np.abs(V + .185) - .0022) * (np.abs(U) < .345), "#D2574B", .9)
        for k, w in enumerate((.20, .27, .16, .24, .20)): s.tint(aa(np.abs(V + .140 - k * .064 - .005 * np.sin(U * 130 + k) * (1 + np.sin(U * 47 + 2 * k))) - .0028) * (U > -.29) * (U < -.29 + w * 1.5), "#39434E", .75)
        s.edge(d)
    z = np.linspace(0, 1, 150); cx = .245 + .30 * z + .020 * np.cos(z * 75); cy = .765 + .105 * np.sin(z * 2.6) + .024 * np.sin(z * 75); cord = np.min([seg(cx[i], cy[i], cx[i + 1], cy[i + 1], .0075) for i in range(149)], 0)
    s.shadow(cord, .014, .008, .45); s.lay(aa(cord), ramp(.5 - np.gradient(blur(cord, .002), axis=0) * N * .5, "#15181B", "#7A848E"))
    with On(.49, .45, -42, .90) as (U, V):   # the receiver lies on its face
        body = np.abs(V) - (.050 + .016 * np.abs(U / .33) ** 2.5); body = np.maximum(body, np.abs(U) - .33); ends = np.minimum(pg.circ(-.300, 0, .104), pg.circ(.300, 0, .104)); h = np.clip(.05 - np.abs(body - ends), 0, 1); d = np.minimum(body, ends) - h * h * 5
        d = blur(d, .003); s.shadow(d, .046, .026, .5); s.slab(d, .046, "#0E1013"); g = blur(d, .012); gy = np.gradient(g, axis=0) * N; e = np.exp(-np.maximum(-d, 0) / .030)
        s.lay(aa(d), ramp(.36 - .5 * gy * e, "#14171A", "#282D33", "#434B54", "#B4BEC8"))
        for x in (-.300, .300):              # the back of each cap: a low round step
            q = pg.circ(x, 0, .070); gq = np.gradient(blur(q, .004), axis=0) * N; s.tint(np.exp(-np.abs(q) / .004) * np.clip(-gq, 0, 1), "#BFC9D3", .75); s.tint(np.exp(-np.abs(q) / .005) * np.clip(gq, 0, 1), "#000000", .6); s.tint(aa(q), ramp((V + .07) / .14 * 0 + .5 + .45 * np.clip(gq, -1, 1) * sm(-.07, 0, q), "#3D454E", "#2B3138", "#1C2024"), .8)
        s.tint(np.exp(-((V + .018) / .010) ** 2) * (1 - sm(.17, .25, np.abs(U))), "#FFFFFF", .55)
    return s.done()
def mail():
    s = Ic()
    with On(.50, .53, -22, .84) as (U, V):
        w, h = .405, .275; d = pg.box(0, 0, w, h, .010); s.shadow(d, .020, .018, .48); s.slab(d, .016, "#B8AF9B"); pap = noise(4, 1.5, 1.5); s.lay(aa(d), ramp(V / .55 + .5, "#FBF8EF", "#E9E3D2") * (1 + .010 * pap)[..., None])
        lo = np.maximum(pg.poly((-w, h), (w, h), (.03, -.02), (-.03, -.02)), d); s.tint(blur(aa(lo - .002), .006), "#4A4130", .35); s.tint(aa(lo), ramp(V / .3, "#FFFDF6", "#EFE9DA"))
        f = np.maximum(np.maximum(pg.poly((-w, -h - .01), (w, -h - .01), (w, -h + .02), (.035, .075), (-.035, .075), (-w, -h + .02)), d), -9); s.tint(blur(aa(down(f, .012)), .010), "#3B3322", .55); s.tint(aa(f), ramp((V + h) / .36, "#FFFFFF", "#F3EEE0") * (1 + .008 * pap)[..., None]); s.dark(f, .30, .003)
        r = np.arctan2(V - .035, U + .03); q = pg.circ(-.03, .035, .086 + .005 * np.sin(5 * r) + .004 * np.sin(8 * r + 1)); s.tint(blur(aa(down(q, .009)), .007), "#2A0A06", .6); gy = -(V - .035) / .088; s.tint(aa(q), ramp(.5 + .42 * gy * sm(.04, .086, np.hypot(U + .03, V - .035)), "#6E0D08", "#B3231A", "#EE7565")); i = pg.circ(-.03, .035, .056); s.tint(np.exp(-np.abs(i) / .0035), "#5B0805", .8)
        for k in range(4): a = np.pi / 4 * k; s.tint(aa(pg.seg(-.03 - .034 * np.cos(a), .035 - .034 * np.sin(a), -.03 + .034 * np.cos(a), .035 + .034 * np.sin(a), .0042)), "#5B0805", .8)
        s.edge(d); 
    small(1, .595, .515); b = poly((.235, .885), (.262, .862), (.640, .415), (.690, .455), (.330, .855)); s.shadow(b, .022, .012, .45); m = ((X - .24) * .76 + (Y - .88) * .65); k = (X - .24) * .77 + (Y - .885) * .64      # letter opener: blade and handle
    s.lay(aa(b), ramp(.5 + k * 7, "#FFFFFF", "#DDE2E7", "#7F8890", "#EDF0F3")); s.edge(b, .8); s.dark(b, .4)
    g = seg(.655, .435, .860, .190, .034); s.shadow(g, .026, .014, .5); rod(s, .655, .435, .860, .190, .034, "#E9A66B", "#A24E1E", "#6A2C0E", "#8E431A"); s.tint(aa(seg(.668, .407, .842, .198, .0045)), "#FFFFFF", .6)
    for t in (.03, .93): x, y = .655 + .205 * t, .435 - .245 * t; s.tint(aa(np.abs((X - x) * .64 - (Y - y) * .77) - .012) * aa(g), ramp(.5 + ((X - x) * .77 + (Y - y) * .64) * 14, "#FFF3C4", "#D8A93E", "#7E5714"), 1)
    return s.done()
def metal(d, a, b, seed=1, k=.03): return ramp((Y - a) / (b - a), "#F4F6F8", "#D3D8DD", "#B3BAC1") * (1 + k * noise(seed, 60, .8))[..., None]
def files():
    s = Ic(); d = box(.5, .53, .345, .425, .030); s.shadow(d, .018, .014, .5); s.lay(aa(d - .003), "#4A535B"); s.lay(aa(d), metal(d, .10, .96)); s.dark(d, .5, .008); s.rim(d)
    top = np.maximum(d, Y - .150); s.lay(aa(top), ramp((Y - .1) / .05, "#FFFFFF", "#E3E7EA")); s.edge(d, .9)
    q = box(.5, .775, .300, .150, .012); s.tint(aa(q - .006), "#343B42", .9); s.tint(aa(q), metal(q, .62, .93, 2)); s.edge(q, .9); s.dark(q, .4)
    o = box(.5, .335, .300, .155, .010); s.tint(aa(o - .006), "#23282D", .95)                      # the upper drawer stands open: sheets in it, its front nearer and larger
    for k, (c, x) in enumerate((("#3E7FC4", .33), ("#E0A32E", .47), ("#4B9B58", .61), ("#C9483B", .69))):
        y = .225 + .030 * k; f = np.minimum(box(.5, y + .16, .283 + .006 * k, .14, .008), box(x, y + .017, .066, .026, .010)); s.lay(blur(aa(f - .003), .006), "#000000", .4); s.lay(aa(f), ramp((Y - y) / .10, *{"#3E7FC4": ("#8CBBE8", "#3A78BA"), "#E0A32E": ("#F9D980", "#D9982A"), "#4B9B58": ("#97D09C", "#43904F"), "#C9483B": ("#EE9184", "#BF4236")}[c])); s.lay(aa(box(x, y + .012, .045, .010, .003)), "#FFFFFF", .9); s.edge(f, .7)
    f = box(.5, .490, .362, .148, .016); s.shadow(f, .034, .020, .55); s.lay(aa(f - .003), "#4A535B"); s.lay(aa(f), metal(f, .34, .64, 3)); s.rim(f); s.edge(f, .7); s.dark(f, .55, .006)
    for y, z in ((.490, 1.), (.775, .86)):
        l = box(.5, y - .055, .118 * z, .036 * z, .006); s.tint(aa(l - .009), ramp((Y - y + .1) / .09, "#FFFFFF", "#7D868E")); s.tint(aa(l), "#FFFEF8")
        for w, j in ((.07, -.010), (.045, .010)): s.tint(aa(box(.5, y - .055 + j * z, w * z, .0035, .001)), "#59636D", .8)
        h = box(.5, y + .062, .110 * z, .020 * z, .018 * z); s.tint(blur(aa(down(h, .018)), .010), "#000000", .55); s.tint(aa(h), ramp((Y - y - .042) / .04, "#FFFFFF", "#C9CFD5", "#6C757D", "#A9B1B8"))
    return s.done()
def photos():
    s = Ic(); small(.88, .47, .47)
    def pic(U, V, w, h, kind):
        y = V / h
        if kind: c = ramp(.5 + y * .5, "#F3C96B", "#EFA04B", "#D9683E"); return c
        c = ramp((y + 1) / 1.15, "#2C74BE", "#8CC4E8", "#E4F1F3"); sea = ramp((y - .12) / .9, "#2F93A8", "#14566F"); m = aa((.14 - y) * .3); c = c * (1 - m[..., None]) + sea * m[..., None]; r = noise(12, 30, 2.4) * .5; return c * (1 + .07 * r * m)[..., None]
    with On(.56, .47, 17, .86) as (U, V):
        d = pg.box(0, 0, .335, .255, .006); s.shadow(d, .016, .014); s.slab(d, .007, "#B7B7B2"); s.lay(aa(d - .003), "#7D8790"); s.lay(aa(d), "#F6F4EC"); p = pg.box(0, 0, .305, .225, .001); s.tint(aa(p), pic(U, V, .305, .225, 1)); s.tint(aa(pg.circ(.17, -.02, .07)) * aa(p), "#FFF3B8"); s.tint(aa(.075 + .02 * np.sin(U * 14) - V) * aa(p), "#6E2F3E"); s.edge(d)
    with On(.45, .53, -17, .86) as (U, V):
        d = pg.box(0, 0, .375, .285, .006); s.shadow(d, .022, .020, .5); s.slab(d, .009, "#B7B7B2"); s.lay(aa(d - .003), "#7D8790"); s.lay(aa(d), "#F6F4EC"); p = pg.box(0, 0, .342, .252, .001); s.tint(aa(p), pic(U, V, .342, .252, 0))
        hull = np.maximum(pg.poly((-.16, .045), (.17, .030), (.115, .110), (-.115, .110)), p); s.tint(blur(aa(down(hull, .035)), .012) * aa(p), "#0A2C3A", .5); s.tint(aa(hull), ramp((V - .03) / .08, "#F0604B", "#9E1D14")); s.tint(aa(np.abs(V - .052 + .045 * U) - .005) * aa(hull), "#FFFFFF", .95)
        s.tint(aa(pg.seg(.005, .04, .005, -.215, .0045)), "#7A5230"); s.tint(aa(pg.poly((.018, -.205), (.018, .020), (.150, .012))), ramp((U - .01) / .14, "#FFFFFF", "#DCE3E8")); s.tint(aa(pg.poly((-.008, -.185), (-.008, .022), (-.115, .028))), ramp((U + .12) / .12, "#F6B93C", "#FBDD86"))
        s.tint(aa(p) * sm(.02, -.02, U * .5 + V + .16 + .02 * np.sin(U * 5)), "#FFFFFF", .20); s.edge(d)
    small(1.28, .366, .335)
    with On(.735, .770, -62, .92) as (U, V):       # a roll of film, its tongue out
        t = np.maximum(pg.box(-.02, .165, .068, .13, .004), -9); s.shadow(t, .010, .008, .4); s.lay(aa(t), ramp(U * 5 + .6, "#5A4238", "#2C1D18", "#6B5044"))
        for k in range(7):
            for x in (-.078, .038): s.tint(aa(pg.box(x, .065 + k * .036, .0065, .0095, .003)), "#D8CFC4", .9)
    a, b = (.655, .745), (.800, .822); d = seg(*a, *b, .070); L = np.hypot(b[0] - a[0], b[1] - a[1]); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; al = (X - a[0]) * ux + (Y - a[1]) * uy; cr = -(X - a[0]) * uy + (Y - a[1]) * ux
    d = np.maximum(np.abs(cr) - .072, np.maximum(-al - .030, al - L - .030)); d = np.maximum(d, -9); s.shadow(d, .030, .018, .55); s.lay(aa(d), ramp((cr + .072) / .144, "#FFF6CF", "#F2BE2C", "#C98A12", "#8C5A08")); s.tint(aa(np.abs(al - L * .5) - .032) * aa(d), ramp((cr + .072) / .144, "#A9D3A0", "#3D8B45", "#1F5528"))
    for e in (-.030, L + .030): c = np.maximum(np.abs(cr) - .080, np.abs(al - e) - .011); s.lay(aa(c), ramp((cr + .08) / .16, "#FFFFFF", "#AEB5BB", "#3E444A", "#7C848B"))
    c = np.maximum(np.abs(cr) - .026, np.abs(al + .058) - .019); s.lay(aa(c), ramp((cr + .026) / .052, "#7B828A", "#1C1F23", "#3A3F45"))
    return s.done()
def settings():
    s = Ic(); d = box(.5, .515, .415, .400, .045); s.shadow(d, .020, .016, .5); s.lay(aa(d - .003), "#4A535B"); s.lay(aa(d), metal(d, .11, .92, 5, .035)); s.rim(d); s.edge(d, .7); s.dark(d, .5, .010)
    for x in (.135, .865):
        for y in (.165, .865): q = circ(x, y, .021); s.tint(aa(q - .004), "#5E666E", .7); s.tint(aa(q), ramp((Y - y) * 22 + .5, "#FFFFFF", "#8A939B")); s.tint(aa(box(x, y, .015, .003, .001, .6 + x * 3)), "#3C4349", .9)
    t = np.arctan2(Y - .50, X - .365)
    for k in range(11): a = np.radians(135 + 27 * k); s.tint(aa(seg(.365 + .222 * np.cos(a), .50 + .222 * np.sin(a), .365 + (.252 if k % 5 else .262) * np.cos(a), .50 + (.252 if k % 5 else .262) * np.sin(a), .0045 if k % 5 else .0065)), "#2D343B", .9)
    k0 = circ(.365, .50, .195); s.tint(blur(aa(down(k0, .035)), .022), "#000000", .6); s.tint(aa(k0), ramp((Y - .30) / .40, "#FBFCFD", "#A7AFB7", "#565F68")); s.tint(aa(circ(.365, .50, .182)), ramp((Y - .32) / .36, "#808A94", "#E8ECEF")); f = circ(.365, .50, .165); s.tint(aa(f), ramp(.5 + .5 * np.cos(2 * (t + 1.57)) * .8, "#A9B1B9", "#FFFFFF") * (1 + .02 * np.sin(np.hypot(X - .365, Y - .5) * 900))[..., None])
    a = np.radians(-62); s.tint(aa(seg(.365 + .075 * np.cos(a), .50 + .075 * np.sin(a), .365 + .145 * np.cos(a), .50 + .145 * np.sin(a), .013)), "#C3271B"); s.tint(aa(seg(.365 + .078 * np.cos(a), .496 + .075 * np.sin(a), .365 + .142 * np.cos(a), .496 + .145 * np.sin(a), .004)), "#FFA59A", .8)
    w = box(.745, .435, .082, .150, .018); s.tint(aa(w - .010), ramp((Y - .27) / .33, "#5D656D", "#FFFFFF")); s.tint(aa(w), "#15181B"); u = np.maximum(w + .010, Y - .435); v = np.maximum(w + .010, .435 - Y)
    s.tint(aa(u), ramp((Y - .29) / .145, "#2A2F34", "#5C656E")); s.tint(aa(v), ramp((Y - .435) / .145, "#C6CDD3", "#6F7982", "#3A4148")); s.tint(aa(box(.745, .360, .005, .030, .003)), "#FFFFFF", .95); s.tint(aa(np.abs(circ(.745, .512, .022)) - .0045), "#20262B", .9)
    q = circ(.745, .715, .034); s.tint(aa(q - .010), ramp((Y - .67) / .09, "#6A737B", "#FFFFFF")); s.tint(aa(q), ramp((Y - .68) / .07, "#1F6E1D", "#53C23F", "#B9F58E")); s.tint(aa(box(.745, .701, .017, .008, .008)), "#FFFFFF", .85)
    return s.done()
def music():
    s = Ic(); small(.86, .465, .50)
    with On(.50, .49, 0, .86) as (U, V):       # a player for discs, from above
        r = np.hypot(U, V + .03); t = np.arctan2(V + .03, U); d = pg.circ(0, 0, .420)
        s.shadow(d, .045, .026, .5); s.slab(d, .042, ramp((X - .1) / .8, "#12161D", "#3C475A", "#1C222C", "#0E1116")); s.lay(aa(d), ramp((Y - .1) / .8, "#4E5B70", "#232B38")); s.edge(d, 1, .003); s.dark(d, .3)
        l = pg.circ(0, -.030, .335); s.tint(np.exp(-np.abs(l) / .004), "#69737C", .8); s.tint(aa(l + .004), ramp((Y - .15) / .65, "#3F4B5E", "#1D2430")); g = pg.circ(0, -.030, .275); s.tint(aa(g - .009), ramp((Y - .2) / .5, "#6B747D", "#FFFFFF")); s.tint(aa(g), "#1D2227")
        c = pg.circ(0, -.030, .255); q = np.cos(2 * (t - .75)) ** 9; hue = np.stack([.5 + .5 * np.cos(6.28 * (r * 5.5 + k) + 2 * np.sin(t * 2)) for k in (0, .33, .66)], -1); s.tint(aa(c), ramp(.5 + .5 * np.cos(2 * (t - .75)), "#8D969E", "#F6F8FA") * (1 - .34 * np.clip(q, 0, 1)[..., None] * (1 - hue)))
        s.tint(aa(pg.circ(0, -.030, .098)), ramp((V + .1) / .2, "#F7A03A", "#D9551C")); s.tint(aa(np.abs(pg.circ(0, -.030, .072)) - .003), "#FFFFFF", .7); s.tint(aa(pg.circ(0, -.030, .034)), "#EEF1F3"); s.tint(aa(pg.circ(0, -.030, .022)), ramp((V + .02) / .04, "#4A535B", "#AEB7BF"))
        s.tint(aa(g) * sm(.03, -.05, V + .30 * U + .06 - .4 * U * U), "#FFFFFF", .30)
        for x, w in ((-.085, .026), (0, .040), (.085, .026)): b = pg.box(x, .362 - .25 * x * x * 4, w, .019, .019); s.tint(aa(b - .005), "#6E7780", .8); s.tint(aa(b), ramp((V - .343) / .04, "#FFFFFF", "#9AA3AB"))
        s.tint(aa(pg.poly((-.009, .352), (-.009, .372), (.012, .362))), "#2E7A34")
    p = [(.955, .455), (.985, .62), (.90, .73), (.80, .72), (.745, .80), (.80, .895), (.70, .955)]; z = np.linspace(0, 1, 60); from numpy import interp
    k = np.linspace(0, 1, len(p)); cx, cy = (np.convolve(np.pad(np.interp(z, k, [q[i] for q in p]), 5, mode="edge"), np.ones(11) / 11, "valid") for i in (0, 1)); cord = np.min([seg(cx[i], cy[i], cx[i + 1], cy[i + 1], .0095) for i in range(59)], 0)
    cord = np.clip(cord, None, .2); s.shadow(cord, .014, .008, .45); s.lay(aa(cord), ramp(.5 - np.gradient(blur(cord, .003), axis=0) * N * .5, "#1D2126", "#6C757E")); 
    for x, y, a in ((.915, .400, 35), (.700, .900, 160)):      # an earphone from the side: gray dish, dark soft pad, short stalk
        a = np.radians(a); ux, uy = np.cos(a), np.sin(a); u = (X - x) * ux + (Y - y) * uy; v = -(X - x) * uy + (Y - y) * ux; lit = .5 + .5 * v / .085 * (1 if ux > 0 else -1)
        stalk = np.maximum(np.abs(v - .055) - .020, np.abs(u + .012) - .022) if False else seg(x - .02 * ux, y - .02 * uy, x - .02 * ux - .0 * uy, y - .02 * uy + .098, .019); dish = np.maximum(np.hypot(u * 1.55, v) - .085, u - .012); pad = np.maximum(np.hypot((u - .010) * 1.5, v) - .078, -(u - .012)); w = np.minimum(np.minimum(dish, pad), stalk)
        s.shadow(w, .022, .014, .55); s.lay(aa(stalk), ramp((X - x + .02 * ux) / .038 + .5, "#C9D0D6", "#6D767F")); s.lay(aa(pad), ramp(lit, "#6A737C", "#2B3036", "#0D0F11")); s.lay(aa(dish), ramp(lit, "#FFFFFF", "#CDD4DA", "#7E8790")); s.edge(w, .8)
    return s.done()
