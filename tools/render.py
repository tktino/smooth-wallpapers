"""Helpers for wallpapers that are rendered instead of drawn: noise, land under a sky, and saving with depth. Needs numpy."""
import json, math, pathlib
import numpy as np
from PIL import Image, ImageFilter

PICTURE = {"tall": (1440, 3120), "wide": (2560, 1600)}
SCENE = {"tall": (1082, 2342), "wide": (2200, 1400)}
_table = np.random.RandomState(7).rand(256, 256).astype(np.float32)


def noise(x, y, seed=0):
    """Smooth chance between -1 and 1."""
    x, y = np.asarray(x, np.float32) + seed * 17.3, np.asarray(y, np.float32) + seed * 31.7
    i, j = np.floor(x), np.floor(y)
    f, g = x - i, y - j
    f, g = f * f * f * (f * (f * 6 - 15) + 10), g * g * g * (g * (g * 6 - 15) + 10)
    i, j = i.astype(np.int32), j.astype(np.int32)
    t = lambda a, b: _table[(j + b) & 255, (i + a) & 255]
    return ((t(0, 0) * (1 - f) + t(1, 0) * f) * (1 - g) + (t(0, 1) * (1 - f) + t(1, 1) * f) * g) * 2 - 1


def fbm(x, y, octaves=5, seed=0, ridged=False):
    s, a, total = 0, 1.0, 0.0
    for k in range(octaves):
        n = noise(x * 2 ** k * 1.013 ** k, y * 2 ** k * 1.013 ** k, seed + k)
        s = s + a * ((1 - np.abs(n)) * 2 - 1 if ridged else n)
        total, a = total + a, a * 0.5
    return s / total


def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def ramp(v, stops):
    """Colors along v: stops are pairs of place and color."""
    at, cols = [s[0] for s in stops], np.array([rgb(s[1]) for s in stops])
    return np.stack([np.interp(v, at, cols[:, k]) for k in range(3)], -1).astype(np.float32)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def image(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))


def grain(a, much=0.012, seed=1):
    """A little noise, so soft skies show no steps."""
    return a + np.random.RandomState(seed).normal(0, much, a.shape[:2])[..., None]


def fine(a, much=2.0, seed=3):
    """A very fine two-tone grain over the smooth places of a finished picture, a level or two of 255. Without it WebP packs a soft sky into flat blocks of 8 by 8, and a good dark screen shows them as stripes."""
    def mean(x, r=6):
        for _ in range(2):
            c = np.cumsum(np.pad(x, ((r + 1, r), (0, 0)), mode="edge"), 0, dtype=float)
            x = ((c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1)).T
        return x
    a = np.clip(np.asarray(a, np.float32), 0, 1)
    g = a @ np.array([.2126, .7152, .0722], np.float32)
    rough = np.sqrt(np.maximum(mean(g * g) - mean(g) ** 2, 0)) * 255
    n = np.random.RandomState(seed).normal(size=g.shape)
    n = np.sign(n - .2 * (np.roll(n, 1, 0) + np.roll(n, -1, 0) + np.roll(n, 1, 1) + np.roll(n, -1, 1)))
    return (a + (n * np.clip((6 - rough) / 4, 0, 1) * much / 255)[..., None]).astype(np.float32)


def pack(a, path, most):
    """Saves with fine grain and the best quality that stays under most kB. Where the packing still shows in the sky, other strengths of grain are tried and the calmest is kept."""
    path, best = pathlib.Path(path), None
    for much in (2.0, 1.85, 2.2, 1.7):
        im = image(fine(a, much))
        for q in range(97, 79, -1):
            im.save(path, "WEBP", quality=q, method=6)
            if path.stat().st_size <= most * 1000:
                break
        trace = blocks(Image.open(path))
        if best is None or trace < best[0]:
            best = trace, q, path.read_bytes()
        if trace < 1.4:
            break
    path.write_bytes(best[2])
    return best[1]


def blocks(im):
    """How much larger the jumps at every eighth column and row of the sky are than all others: 1 is no trace of packing, 3 and more shows."""
    t = np.asarray(im.convert("RGB"), float)[: im.height // 4, :, 1]
    out = []
    for x in (t, t.T):
        d = np.abs(np.diff(x, axis=1)).mean(0)
        i = np.arange(1, len(d) + 1) % 8 == 0
        out.append(float(d[i].mean() / max(d[~i].mean(), 1e-6)))
    return max(out)


def soft(a, r):
    return np.asarray(image(a).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


def save_depth(d, path, long=448):
    im = image(np.clip(d, 0, 1))
    k = long / max(im.size)
    im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).save(path, "WEBP", quality=92, method=6)


def save(a, path, size, quality=91):
    im = a if isinstance(a, Image.Image) else image(a)
    if im.size != size:
        im = im.resize(size, Image.LANCZOS)
    im.save(path, "WEBP", quality=quality, method=6, alpha_quality=95)


def save_front(a, mask, path, size, top):
    """What stands before the clock: the upper part of the picture at full width, down to where no clock reaches. It fades out at its end."""
    im = image(np.dstack([np.clip(a, 0, 1), mask])).resize(size, Image.LANCZOS)
    end = round(size[1] * (top + 0.25))
    out = np.asarray(im)[:end].copy()
    out[-80:, :, 3] = (out[-80:, :, 3] * np.linspace(1, 0, 80)[:, None]).astype(np.uint8)
    out[out[..., 3] == 0] = 0
    Image.fromarray(out).save(path, "WEBP", quality=91, method=6, alpha_quality=95)


# ---- Land
LIGHTS = ("first light", "day", "evening", "night")


def land(here, height, paint, lights, eye, peaks, horizon, back, far=60.0, near=0.35, water=None, field=(0.62, 1.05), fog=26.0):
    """
    Looks over land and saves tall and wide pictures in four lights, their fronts and depth.
    height(x, z) is the land. paint(x, z, h, slope, light) is its color. peaks are the places of the top of the subject on the screen.
    back is how far the clock stands: nearer land goes before it. field is how wide the view is, for each window.
    """
    here, about = pathlib.Path(here).resolve().parent, {}
    for (name, size), view in zip(SCENE.items(), field):
        W, H = size[0] * 3 // 2, size[1] * 3 // 2
        px, py = peaks[name]
        f = W / (2 * view) if name == "tall" else H / (2 * view * 0.62)
        cx, hy = W * px, H * horizon[name]
        z = near * (far / near) ** np.linspace(0, 1, 1500, dtype=np.float32)
        X = ((np.arange(W, dtype=np.float32) + 0.5 - cx) / f)[None, :] * z[:, None]
        Z = np.broadcast_to(z[:, None], X.shape)
        top = eye + (hy - H * py) * back[0] / f                   # so tall that it ends where the clock wants it
        land_ = lambda x, q: height(x, q, top)
        h = land_(X, Z)
        flat = h if water is None else np.maximum(h, water)
        e = 0.004 * Z + 0.002
        nx, nz = (land_(X + e, Z) - h) / e, (land_(X, Z + e) - h) / e
        sy = hy + f * (eye - flat) / Z
        low = np.minimum.accumulate(sy, 0)
        rows = np.arange(H, dtype=np.float32) + 0.5
        hit = np.empty((H, W), np.float32)
        for c in range(W):
            col = low[:, c]
            k = np.searchsorted(-col, -rows, "left")
            k1 = np.clip(k, 1, len(z) - 1)
            a, b = col[k1 - 1], sy[k1, c]
            hit[:, c] = np.where(k >= len(z), -1, k1 - 1 + np.clip((a - rows) / np.maximum(a - b, 1e-4), 0, 1))
        sky = hit < 0
        q = np.clip(hit, 0, len(z) - 1.001)
        k0, w = q.astype(np.int32), (q - np.floor(q))
        cols = np.broadcast_to(np.arange(W), hit.shape)
        at = lambda g: g[k0, cols] * (1 - w) + g[k0 + 1, cols] * w
        gz, gh, gx_, gz_, raw = at(Z), at(flat), at(nx), at(nz), at(h)
        gx = (cols + 0.5 - cx) / f * gz
        if water is not None:
            wet = (raw <= water + 0.002) & ~sky
        front = np.where(sky, 0, step(back[1] + 0.02, back[1], gz)).astype(np.float32)
        d = np.where(sky, 0, 0.16 + 0.84 * np.clip((1 / gz - 1 / far) / (1 / 1.6 - 1 / far), 0, 1) ** 0.42)
        save_depth(d, here / f"depth-{name}.webp")
        l = 1 / np.sqrt(gx_ ** 2 + gz_ ** 2 + 1)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        xx, yy = (xx - cx) / W, yy / H
        for i, L in enumerate(lights):
            a, b = math.radians(L["from"]), math.radians(L["high"])
            sun = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)], np.float32)
            lit = np.clip((-gx_ * sun[0] + sun[1] - gz_ * sun[2]) * l, 0, 1)
            # Shade: walk from the land towards the light, on a coarser net.
            sx, sz, sh = X[::3, ::4], Z[::3, ::4], flat[::3, ::4]
            dark = np.ones(sx.shape, np.float32)
            for s in np.geomspace(0.02, 5.5, 26):
                over = land_(sx + sun[0] * s, np.maximum(sz + sun[2] * s, 0.01)) - (sh + 0.004 + sun[1] * s)
                dark = np.minimum(dark, 1 - np.clip(over / (0.05 * s + 0.004), 0, 1))
            dark = np.asarray(Image.fromarray(dark).resize((W, len(z)), Image.BILINEAR), np.float32)
            shade = at(dark)
            H_ = H * (horizon[name] + 0.02)
            up = np.clip(1 - yy * H / H_, 0, 1)
            air = ramp(1 - up, L["sky"])
            spot = L.get("spot")
            if spot:
                ox, oy = (spot[0] - 0.5) * (1 if name == "tall" else 0.62) * 1.0, spot[1] * horizon[name]
                r = np.hypot((xx - ox) * W, (yy - oy) * H) / min(W, H)
                air += rgb(spot[3])[None, None] * (0.55 * np.exp(-(r / 0.16) ** 1.0) + 0.25 * np.exp(-r / 0.5))[..., None] * spot[4]
            clouds = step(L["clouds"][0], L["clouds"][0] + 0.5, fbm(xx * W / min(W, H) * 2.2 + 3 * i, yy * H / min(W, H) * 7, 6, 40 + i)) * step(0.02, 0.4, up) * step(1.0, 0.55, up) if L.get("clouds") else 0
            if L.get("clouds"):
                air = air * (1 - clouds[..., None] * 0.75) + rgb(L["clouds"][1]) * clouds[..., None] * 0.75
            if L.get("stars"):
                rs = np.random.RandomState(5)
                s = np.zeros((H, W), np.float32)
                for _ in range(int(L["stars"] * W * H / 5e6)):
                    u, v = rs.randint(2, W - 2), rs.randint(2, H - 2)
                    m = rs.rand() ** 4
                    s[v - 1:v + 1, u - 1:u + 1] += 0.25 + 0.75 * m
                milky = np.exp(-((xx * 1.2 + (yy - 0.2) * 1.3 + 0.06 * fbm(xx * 6, yy * 12, 4, 60)) / 0.13) ** 2) * (0.6 + 0.6 * fbm(xx * 9, yy * 18, 5, 70))
                air += (np.clip(milky, 0, 1) * 0.16)[..., None] * rgb("#B8B4F0") + s[..., None] * step(0.0, 0.35, up)[..., None]
            if spot and spot[2]:
                disc = step(spot[2] + 0.002, spot[2] - 0.001, r)[..., None]
                face = 1 - (0.12 * step(-0.1, 0.5, fbm(xx * 26, yy * 26 * H / W, 4, 80)))[..., None] if L.get("stars") else 1
                air = air * (1 - disc) + np.clip(rgb(spot[3]) * 0.35 + 0.72, 0, 1) * face * disc
            base = paint(gx, gz, raw, l, i)
            amb = rgb(L["shade"]) * (0.55 + 0.45 * l)[..., None]
            ground = base * (amb + rgb(L["light"]) * (L["power"] * lit * shade)[..., None])
            if water is not None:
                ripple = fbm(gx * 16 / (0.4 + gz * 0.16), gz * 60 / (0.4 + gz * 0.55), 4, 90)
                mirror = ramp(np.clip(0.55 + 0.36 * np.exp(-gz / 7) * -1 + 0.4 * np.exp(-gz / 30) + 0.10 * ripple, 0, 1), L["sky"])
                sea = rgb(L["sea"]) * (0.85 + 0.25 * ripple)[..., None]
                edge = 0.35 + 0.65 * np.clip(gz / 14, 0, 1)
                sea = sea * (1 - edge[..., None]) + mirror * edge[..., None]
                shoal = np.exp(-np.clip(water - raw, 0, 9) / 0.10)
                sea = sea * (1 - 0.55 * shoal[..., None]) + rgb(L["shoal"]) * 0.55 * shoal[..., None]
                foam = step(0.80, 0.96, shoal + 0.12 * fbm(gx * 14, gz * 14, 3, 95))
                sea += foam[..., None] * 0.35 * (rgb(L["light"]) * L["power"] * 0.6 + rgb(L["shade"]))
                if spot:
                    path_ = np.exp(-(((xx - ox) * W / min(W, H)) / (0.05 + 0.10 * (yy - horizon[name]).clip(0))) ** 2) * step(0.12, 0.55, ripple + 0.25)
                    sea += (path_ * 0.8 * spot[4])[..., None] * rgb(spot[3])
                ground = np.where(wet[..., None], sea, ground)
            mist = (1 - np.exp(-(gz / fog) ** 1.35))[..., None] * L.get("haze", 1)
            ground = ground * (1 - np.clip(mist, 0, 1)) + ramp(np.full(gz.shape, 0.985), L["sky"]) * np.clip(mist, 0, 1)
            full = np.where(sky[..., None], air, ground)
            full = grain(np.clip(full, 0, 1), 0.010, i + 1)
            save(full, here / f"{name}-{i}.webp", size)
            save_front(full, front, here / f"front-{name}-{i}.webp", size, py)
        sub = front[:, max(0, int(cx - W * 0.03)):int(cx + W * 0.03)] > 0.5
        about[name] = [round(px, 4), round(float(np.argmax(sub.any(1)) / H), 4)]
    print(here.name, "peak", about)
    return about


def lights_json(at=(0, 1, 2, 3)):
    return [{"at": a, "tall": f"tall-{a}.webp", "wide": f"wide-{a}.webp", "frontTall": f"front-tall-{a}.webp", "frontWide": f"front-wide-{a}.webp"} for a in at]


def peak(here, about):
    """Writes where the subject ends into wallpaper.json, so both always agree."""
    f = pathlib.Path(here).resolve().with_name("wallpaper.json")
    if f.exists():
        o = json.loads(f.read_text())
        o["peak"] = about
        f.write_text(json.dumps(o, indent=2) + "\n")
