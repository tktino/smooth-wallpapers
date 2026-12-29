"""One water lily on still, dark water. By day it is open, and light comes through its petals from behind; at night it has half closed, and the moon lies in strips on the water beside it.
Flower and leaves are built here as thin surfaces, and pond.cu follows the light through them and on the water. Needs numpy, Pillow, an NVIDIA card and its compiler, see tools/studio3d/studio_cpp.py.
Then run tools/build.py."""
import ctypes, os, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/studio3d")]
import numpy as np
from PIL import Image
from two import both
import studio_cpp

F, HERE = np.float32, pathlib.Path(__file__).resolve().parent
unit = lambda a: np.asarray(a, float) / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


class Shape:
    """Triangles out of grids of points, and the tree that finds them quickly."""
    def __init__(self): self.P, self.N, self.T, self.M = [], [], [], []

    def sheet(self, P, uv, mat, wrap=False):
        a, b = np.gradient(P, axis=0), np.gradient(P, axis=1)
        if wrap: b[:, 0] = b[:, -1] = (P[:, 1] - P[:, -2]) / 2
        q = lambda A: np.concatenate([np.stack([A[:-1, :-1], A[1:, :-1], A[1:, 1:]], 2).reshape(-1, 3, A.shape[-1]), np.stack([A[:-1, :-1], A[1:, 1:], A[:-1, 1:]], 2).reshape(-1, 3, A.shape[-1])])
        p, n, t = q(P), q(unit(np.cross(a, b))), q(uv); ok = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-9
        self.P.append(p[ok]); self.N.append(n[ok].reshape(-1, 9)); self.T.append(t[ok].reshape(-1, 6)); self.M.append(np.full(ok.sum(), mat))

    def tree(self):
        P = np.concatenate(self.P); lo, hi = P.min(1), P.max(1); C = (lo + hi) / 2; order = np.arange(len(P)); nodes = [None]; todo = [(0, 0, len(P))]
        while todo:
            k, a, b = todo.pop(); o = order[a:b]; l, h = lo[o].min(0), hi[o].max(0)
            if b - a <= 4: nodes[k] = (l, h, a, b - a); continue
            c = C[o]; ax = int(np.argmax(c.max(0) - c.min(0))); m = (b - a) // 2; order[a:b] = o[np.argpartition(c[:, ax], m)]; q = len(nodes); nodes += [None, None]; nodes[k] = (l, h, q, 0); todo += [(q, a, a + m), (q + 1, a + m, b)]
        n = np.zeros((len(nodes), 8), F); n[:, :3] = [x[0] - 1e-5 for x in nodes]; n[:, 4:7] = [x[1] + 1e-5 for x in nodes]; n.view(np.int32)[:, 3] = [x[2] for x in nodes]; n.view(np.int32)[:, 7] = [x[3] for x in nodes]
        P = P[order]; t = np.zeros((len(P), 3, 4), F); t[:, 0, :3] = P[:, 0]; t[:, 1, :3] = P[:, 1] - P[:, 0]; t[:, 2, :3] = P[:, 2] - P[:, 0]
        return n, t, np.concatenate([np.concatenate(self.N), np.concatenate(self.T)], 1)[order].astype(F), np.concatenate(self.M)[order].astype(np.int32)


def lily(s_, at, night, seed=2):
    r = np.random.default_rng(seed); O = np.array(at, float)
    whorls = [(8, 9, 1.22, .315, .10, .02, 0), (8, 25, 1.18, .300, .10, .05, .5), (8, 43, 1.06, .270, .09, .08, .25), (7, 60, .92, .225, .07, .11, .1), (6, 74, .74, .170, .05, .13, .6)]
    for k, (n, el, L, W, r0, y0, ph) in enumerate(whorls):
        if night: el = (46, 60, 71, 80, 86)[k]; L *= 1.04
        for i in range(n):
            a = 2 * np.pi * (i + ph) / n + r.normal(0, .05); e = np.radians(el + r.normal(0, 3)); l = L * r.uniform(.94, 1.05); w = W * r.uniform(.93, 1.07); s = np.linspace(0, 1, 40); t = np.linspace(-1, 1, 21); curl = np.radians((20 if k < 3 else 10) + r.normal(0, 4)) * (1.35 if night else 1); g = e - .35 * curl + curl * s ** 1.0 * 1.2 - np.radians(22 if not night else 4) * s ** 4
            x = r0 + np.r_[0, np.cumsum(np.cos(g[1:]))] * l / 39; y = y0 + np.r_[0, np.cumsum(np.sin(g[1:]))] * l / 39; half = w * (.20 + .80 * np.sin(np.pi * np.clip(s, 0, 1) ** .92 * .5 + 0) ** 1.0) * np.clip(1 - s ** 3.4, 0, 1) ** .62; out = np.array([np.cos(a), 0, np.sin(a)]); side = np.array([-np.sin(a), 0, np.cos(a)]); up = np.array([0, 1., 0]); nn = -np.sin(g)[:, None] * out + np.cos(g)[:, None] * up
            cup = (.42 if not night else .62) * half[:, None] * t[None] ** 2 + .010 * np.sin(s[:, None] * 7 + i) * t[None] + .012 * np.sin(s[:, None] * 13 + i * 2) * np.abs(t[None]) ** 3
            P = O + x[:, None, None] * out + y[:, None, None] * up + (half[:, None] * t[None] * (1 - .10 * t[None] ** 2))[..., None] * side + cup[..., None] * nn[:, None]
            s_.sheet(P, np.stack([np.repeat(s[:, None], 21, 1), np.repeat(t[None], 40, 0)], -1), k)
    if not night:
        for i in range(120):
            a = i * 2.39996; q = np.sqrt((i + .5) / 120); s = np.linspace(0, 1, 12); l = .26 + .16 * q + r.uniform(-.02, .02); lean = np.radians(86 - 44 * q); out = np.array([np.cos(a), 0, np.sin(a)]); p = O + np.array([0, .13, 0]) + out * (.02 + .10 * q) + (s * l * np.cos(lean))[:, None] * out + (s * l * np.sin(lean) - .0 * s)[:, None] * np.array([0, 1., 0]) - (.16 * q * s ** 2.5 * l)[:, None] * out; th = np.linspace(0, 2 * np.pi, 7); side = np.array([-np.sin(a), 0, np.cos(a)]); rr = (.0095 + .006 * np.exp(-((s - .86) / .14) ** 2)) * np.clip((1 - s) * 14, .05, 1)
            s_.sheet(p[:, None] + (np.cos(th)[None, :, None] * side + np.sin(th)[None, :, None] * out) * rr[:, None, None], np.stack([np.repeat(s[:, None], 7, 1), np.repeat(th[None], 12, 0)], -1), 11, True)


def pad(B, x, z, R, notch, y=.018, seed=0):
    r = np.random.default_rng(seed); m = 200; a = np.linspace(.055, 2 * np.pi - .055, m); s = np.linspace(0, 1, 34) ** .8; p1, p2, p3 = r.uniform(0, 6.28, 3); rim = 1 + .010 * np.sin(3 * a + p1) + .006 * np.sin(7 * a + p2) - .10 * np.exp(-np.minimum(a, 2 * np.pi - a) / .10); q = s[:, None] * R * rim[None]
    h = y + .030 * np.clip((s[:, None] - .90) / .10, 0, 1) ** 2 * (1 + .8 * np.sin(5 * a + p3))[None] * R + .008 * np.sin(4 * a + p2)[None] * s[:, None] ** 2 + .010 * (1 - np.exp(-(s[:, None] / .08) ** 2)); P = np.stack([x + q * np.cos(a + notch)[None], h, z + q * np.sin(a + notch)[None]], -1); B.sheet(P, np.stack([np.repeat(s[:, None], m, 1), np.repeat(a[None], 34, 0)], -1), 10)


PADS = [(-1.55, 1.05, 1.18, 2.2), (1.72, .75, 1.02, 3.7), (.35, 2.35, 1.12, 5.2), (-2.05, 3.35, 1.05, .4), (2.25, 3.05, .95, 1.4), (-.15, 4.75, 1.10, 4.0), (1.95, -1.75, .66, 2.9), (-2.55, -.95, .62, 5.6)]
FRONT = [(1.85, 5.45, .98, 2.6), (-1.80, 6.15, 1.0, 1.9), (.60, 7.35, 1.02, 4.9)]      # only the tall picture looks down so far
MORE = [(-3.75, 1.75, 1.10, 1.1), (4.05, 1.65, 1.15, 4.6), (-4.55, 3.95, 1.05, 2.8), (4.55, 3.85, 1.0, 5.4), (-5.55, .35, .86, 3.6), (6.15, .55, .92, .7), (5.05, -1.55, .62, 2.0), (-6.45, 2.35, .95, 5.1), (6.75, 2.75, .95, 3.2)]


class Card(studio_cpp.Card):
    def __init__(self):
        self.c = ctypes.CDLL("libcuda.so.1"); self.do("cuInit", 0); d, x, a, b, m = ctypes.c_int(), ctypes.c_void_p(), ctypes.c_int(), ctypes.c_int(), ctypes.c_void_p()
        self.do("cuDeviceGet", ctypes.byref(d), int(os.environ.get("STUDIO_CARD", 0))); self.do("cuCtxCreate_v2", ctypes.byref(x), 4, d); self.do("cuDeviceGetAttribute", ctypes.byref(a), 75, d); self.do("cuDeviceGetAttribute", ctypes.byref(b), 76, d)
        self.do("cuModuleLoadData", ctypes.byref(m), self.compile((HERE / "pond.cu").read_text(), f"{a.value}{b.value}", pathlib.Path(tempfile.gettempdir()))); self.k = ctypes.c_void_p(); self.do("cuModuleGetFunction", ctypes.byref(self.k), m, b"run")

    def put(self, a):
        a = np.ascontiguousarray(a); p = ctypes.c_uint64(); self.do("cuMemAlloc_v2", ctypes.byref(p), ctypes.c_size_t(a.nbytes)); self.do("cuMemcpyHtoD_v2", p, a.ctypes.data_as(ctypes.c_void_p), ctypes.c_size_t(a.nbytes)); return p

    def shoot(self, w, h, many, u, shape, step=4, rows=304):
        o = self.put(np.zeros((h, w, 4), F)); q = [o, self.put(u), *[self.put(m) for m in shape]]; p = (ctypes.c_void_p * 6)(*[ctypes.addressof(i) for i in q])
        for k in range(0, many, step):
            for y in range(0, h, rows): u[2:5] = k, step, y; self.do("cuMemcpyHtoD_v2", q[1], u.ctypes.data_as(ctypes.c_void_p), ctypes.c_size_t(u.nbytes)); self.do("cuLaunchKernel", self.k, (w + 7) // 8, (min(rows, h - y) + 7) // 8, 1, 8, 8, 1, 0, None, p, None); self.do("cuCtxSynchronize")
        a = np.zeros((h, w, 4), F); self.do("cuMemcpyDtoH_v2", a.ctypes.data_as(ctypes.c_void_p), o, ctypes.c_size_t(a.nbytes)); [self.do("cuMemFree_v2", i) for i in q]; return a[..., :3] / a[..., 3:]


def film(a):
    """Bright light rolls off and keeps its color, and what is very bright glows a little beyond its edge."""
    h, w = a.shape[:2]; k = np.exp(-.5 * (np.arange(-24, 25) / 8) ** 2); k /= k.sum(); far = lambda i: np.apply_along_axis(np.convolve, 1, np.apply_along_axis(np.convolve, 0, i, k, "same"), k, "same")
    g = [np.asarray(Image.fromarray(np.maximum(a[..., j] - .75, 0)).resize((w // 4, h // 4), Image.BOX)) for j in range(3)]; a = a + .22 * np.stack([np.asarray(Image.fromarray(far(i).astype(F)).resize((w, h), Image.BICUBIC)) for i in g], -1)
    a = np.maximum(a, 0); l = (a @ np.array([.2126, .7152, .0722], F))[..., None]; f = lambda x: np.where(x < .42, x, .42 + .58 * (1 - np.exp(-(x - .42) / .58))); m = np.clip(l * .7, 0, .65); return np.clip(a * f(l) / np.maximum(l, 1e-5) * (1 - m) + f(a) * m, 0, 1)


def paint(name, i, over):
    w, h = {"tall": (1082, 2342), "wide": (2200, 1400)}[name]; w, h = round(w * over), round(h * over); wide, night = name == "wide", i == 3
    s = Shape(); lily(s, (0, .03, 0), night); [pad(s, *p, seed=k) for k, p in enumerate(PADS + (MORE if wide else FRONT))]; shape = s.tree()
    eye = np.array([0, 9.6, 14.2]); Z = unit(np.array([0, 0, .35 if wide else 2.05]) - eye); X = unit(np.cross(Z, [0, 1, 0])); Y = np.cross(X, Z); tn = np.tan(np.radians((23.5 if wide else 30) / 2))
    fx, fy = (.365, .42) if wide else (.205, .345); d = unit(X * ((fx - .5) * w / (h * .5) * tn) + Y * ((.5 - fy) * 2 * tn) + Z); moon = unit(np.array([d[0], -d[1], d[2]]))      # where it stands in the sky, so that it lies there on the water
    u = np.zeros(64, F); u[:2] = w, h; u[5] = tn; u[6] = np.dot(np.array([0, .35, .5]) - eye, Z); u[7] = .10; u[8:20] = *eye, *X, *Y, *Z; u[37:40] = moon; u[40] = .029; u[42] = .30 if night else .75
    if night: u[20:23] = moon; u[23:27] = 2.0, 2.25, 2.7, .30; u[27] = 1; u[28:31] = .085, .115, .22; u[31:34] = .006, .012, .030; u[34:37] = .003, .011, .026; u[41] = 11; u[47] = (-1.77 if wide else -2.11) - (eye + d * eye[1] / -d[1])[2]      # the same waves under the moon in both pictures
    else: u[20:23] = unit([-.42, .72, -.56]); u[23:27] = 6.6, 5.9, 4.9, .34; u[28:31] = .80, 1.15, 1.30; u[31:34] = .050, .16, .18; u[34:37] = .008, .088, .108
    card = Card(); a = card.shoot(w, h, 320, u, shape); u[46] = 1; u[7] = 0; m = card.shoot(w, h, 16, u, shape); c = film(a); c = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
    return np.clip(c + np.random.default_rng(1).normal(0, .0045, c.shape[:2])[..., None], 0, 1).astype(F) ** 2.2, m[..., 0], m[..., 1]


if __name__ == "__main__":
    both(__file__, {"name": "One Quiet Lily", "category": "nature", "about": "A water lily on still, dark water. At night it half closes, and the moon lies in strips beside it.", "added": "2026-12-29",
                    "tags": ["water lily", "flower", "pond", "water", "leaves", "moon", "calm", "realistic", "day and night"]}, paint, {"tall": .2126, "wide": .2814}, over=1.5, jobs=1, quality=92)
