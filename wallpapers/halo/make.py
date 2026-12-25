"""Renders a planet with rings that throws its shade on them. Needs numpy. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from render import *

SUN = np.array([-0.70, -0.40, 0.59], np.float32); SUN /= np.linalg.norm(SUN)
TILT, ROLL = math.radians(17), math.radians(-24)
AX = np.array([math.sin(ROLL) * math.cos(TILT), -math.cos(ROLL) * math.cos(TILT), math.sin(TILT)], np.float32)      # where the pole points
for name, size in PICTURE.items():
    W, H = size[0] * 5 // 4, size[1] * 5 // 4
    u = min(W, H)
    cx, cy, R = (0.50, 0.475, 0.300) if name == "tall" else (0.60, 0.56, 0.30)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (x - W * cx) / (u * R), (y - H * cy) / (u * R)
    col = ramp(y / H, [(0, "#0B0D22"), (0.5, "#141534"), (1, "#0A0A1C")])
    gx, gy = x / u, y / u
    mist = np.clip(fbm(gx * 1.4 + 0.8 * fbm(gx * 2, gy * 2, 4, 5), gy * 1.4, 6, 3) + 0.10, 0, 1)
    col += (mist * 0.60)[..., None] * rgb("#5A3E8E") + (np.clip(fbm(gx * 1.7 + 4, gy * 1.7, 6, 13), 0, 1) ** 1.3 * 0.62)[..., None] * rgb("#B0506E")
    r = np.random.RandomState(4)
    for _ in range(int(W * H / 5200)):
        a, b, m = r.randint(2, W - 3), r.randint(2, H - 3), r.rand() ** 7
        k = 1 + int(m > 0.45)
        col[b:b + 1 + k, a:a + 1 + k] += (0.18 + 0.85 * m) * ramp(np.array([r.rand()]), [(0, "#BFD0FF"), (0.6, "#FFFFFF"), (1, "#FFD9B0")])[0]
    rr = X * X + Y * Y
    Zp = np.sqrt(np.clip(1 - rr, 0, None))
    N = np.dstack([X, Y, Zp])
    lat = N @ AX
    side = np.cross(AX, np.array([0, 0, 1], np.float32)); side /= np.linalg.norm(side)
    lon = np.arctan2(N @ side, N @ np.cross(side, AX))
    swirl = 0.055 * fbm(lon * 2.2, lat * 9, 5, 31) + 0.03 * fbm(lon * 6, lat * 22, 4, 36)
    v = np.clip(0.5 + 0.5 * np.sin((lat + swirl) * 13) * 0.55 + 0.34 * fbm(lat * 9 + swirl * 9, lat * 0 + 2.0, 4, 41) + 0.10 * fbm(lon * 5, (lat + swirl) * 26, 4, 45), 0, 1)
    body = ramp(v, [(0, "#8C4A54"), (0.25, "#C97A5E"), (0.5, "#EBB27C"), (0.72, "#F8DDB0"), (1, "#FFF3DC")])
    storm = np.exp(-(((lon - 0.35) / 0.24) ** 2 + ((lat + 0.36) / 0.075) ** 2) * 1.5)
    body = body * (1 - 0.75 * storm[..., None]) + rgb("#D8583F") * 0.75 * storm[..., None]
    # Rings: the plane through the middle, square to the pole.
    def rings(q):
        band = 0.55 + 0.45 * fbm(q * 34, q * 0 + 1.5, 4, 52) + 0.18 * noise(q * 160, q * 0 + 4.0, 55)
        solid = step(1.34, 1.42, q) * step(2.42, 2.34, q) * (1 - 0.94 * step(1.915, 1.93, q) * step(2.02, 2.005, q)) * (1 - 0.8 * step(2.24, 2.25, q) * step(2.28, 2.27, q))
        return np.clip(band, 0.12, 1) * solid
    hit = AX @ SUN
    t = -(N @ AX) / hit
    s = N + SUN * t[..., None]
    cast = np.where(t > 0, rings(np.sqrt((s * s).sum(-1))), 0)
    day = N @ SUN
    lit = step(-0.12, 0.55, day) * (1 - 0.72 * cast)
    limb = 0.55 + 0.45 * Zp ** 0.6
    ball = body * (lit * limb)[..., None] * 0.88 + body * rgb("#3A2F6A") * 0.22 + (np.clip(1 - Zp, 0, 1) ** 3 * step(-0.2, 0.5, day) * 0.30)[..., None] * rgb("#FFB98A")
    edge = np.clip((1 - np.sqrt(rr)) * u * R + 0.5, 0, 1)
    glow_ = np.exp(-np.clip(np.sqrt(rr) - 1, 0, None) / 0.07) * step(-0.5, 0.7, (X * SUN[0] + Y * SUN[1]) / np.sqrt(rr + 1e-4)) * 0.32
    col += glow_[..., None] * rgb("#FFA878")
    Zr = -(X * AX[0] + Y * AX[1]) / AX[2]
    q = np.sqrt(rr + Zr * Zr)
    dens = rings(q)
    P = np.dstack([X, Y, Zr])
    along = P @ SUN
    dark = step(1.03, 0.97, np.sqrt(np.clip(q * q - along * along, 0, None))) * (along < 0)
    hue = ramp(np.clip((q - 1.34) / 1.08, 0, 1), [(0, "#A97B72"), (0.35, "#EBCBA2"), (0.55, "#F6E3C6"), (0.7, "#C9A08E"), (1, "#8E7C98")])
    ring_ = hue * (0.55 + 0.55 * dens)[..., None] * (1 - 0.90 * dark)[..., None]
    a = (np.clip(dens * 1.25, 0, 0.96))[..., None]
    behind = ((Zr < 0) | (rr > 1))[..., None]
    col = np.where(behind, col * (1 - a) + ring_ * a, col)
    col = col * (1 - edge[..., None]) + np.clip(ball, 0, 1.2) * edge[..., None]
    fore = ((Zr > 0) & (rr <= 1.02))[..., None]
    col = np.where(fore, col * (1 - a) + ring_ * a, col)
    d = np.where(edge > 0.5, 0.45 + 0.22 * Zp, 0)
    d = np.where((dens > 0.1) & ((Zr > 0) | (rr > 1)), np.clip(0.45 + 0.20 * Zr, 0.12, 1), d)
    # A small moon, nearer than all of it.
    mx, my, mr = (0.80, 0.665, 0.052) if name == "tall" else (0.27, 0.70, 0.06)
    A, B = (x - W * mx) / (u * mr), (y - H * my) / (u * mr)
    C = np.sqrt(np.clip(1 - A * A - B * B, 0, None))
    n = np.dstack([A, B, C])
    rough = fbm(A * 1.8 + 3, B * 1.8, 5, 71)
    face = rgb("#C9C2D4") * (0.75 + 0.45 * rough)[..., None] * step(-0.05, 0.75, n @ SUN + 0.10 * fbm(A * 6, B * 6, 3, 75))[..., None] * 1.05 + 0.03
    k = np.clip((1 - np.hypot(A, B)) * u * mr + 0.5, 0, 1)[..., None]
    col = col * (1 - k) + face * k
    d = np.where(k[..., 0] > 0.5, 0.95, d)
    save(grain(np.clip(col, 0, 1), 0.006), pathlib.Path(__file__).with_name(f"{name}.webp"), size)
    save_depth(d, pathlib.Path(__file__).with_name(f"depth-{name}.webp"))
