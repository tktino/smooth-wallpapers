"""Pearl Rising: a disk of real shell comes up out of a sea of lacquer. By day a pale sun over deep green, at night a moon over night blue.
The disk is one round piece: its lines of growth cross it as wide, shallow arcs, and its shimmer goes from rose to green. The sea is a dark mirror with a few calm waves. The disk's light lies on it as a soft column that narrows toward us, and each crest shines like shell where it faces the disk and fades to both sides. Four dots of the finished picture are one unit.
Needs numpy and Pillow. Then run tools/build.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/styles")]
import numpy as np
from PIL import Image, ImageDraw
from mosaic import edt
from patchwork import Table
from pebbles import disc, lin, step
from two import both, fine

F = np.float32; R, UP = 38., 19.                                  # half the disk, and how far its middle stands above the sea
PLACES = {"tall": dict(size=(270.5, 585.5), at=(152., 200.), sky=(128, 186), deep=75., foot=120., stir=.16),
          "wide": dict(size=(550., 350.), at=(352., 152.), sky=(110, 146), deep=66., foot=100., stir=.09)}
LOOK = {"day": dict(top="#255D4E", mid="#306A5A", near="#93BDA8", far="#1B5647", deep="#0C3A2E", foot="#0B3328", rim="#A8D8C4", disk="#FFEFD0 #F8CFC8 #E9D9EA #CBE6DA #9FD6CF #8DBBDC".split(), glow="#FBE6D2", much=.42),
        "night": dict(top="#050816", mid="#0B1434", near="#2C3F86", far="#0E1A48", deep="#060C24", foot="#04081A", rim="#8FA4E6", disk="#FFF0DA #F2C9D3 #D6CFF0 #B5DCE8 #8CD0D2 #78AEDE".split(), glow="#A9BBFF", much=.34)}
STOPS = (0, .22, .42, .60, .78, 1)
SHELL = "#FFE7BE #F9B7C0 #CDB8F0 #8FC4F0 #74D2CB #A9E2BE".split()     # the crests: once through the shimmer
SHINE = .62
GAUSS = np.exp(-(np.linspace(-22, 22, 45) / 9.) ** 2 / 2); GAUSS = (GAUSS / GAUSS.sum()).astype(F)      # no edge in the sky where one shade meets the next


def ramp(v, xs, cs): return np.stack([np.interp(v, xs, [c[i] for c in cs]) for i in range(3)], -1).astype(F)


def paint(name, i, scale):
    O = PLACES[name]; (W, H), (CX, CY) = O["size"], O["at"]; SEA = CY + UP; k = 4 * scale; L = {a: lin(b) if isinstance(b, str) else b for a, b in LOOK["night" if i == 3 else "day"].items()}; t = Table(W, H, k); X, Y, n = t.x, t.y, t.n; sea = step(SEA - .15, SEA + .15, Y); disk = [lin(c) for c in L["disk"]]
    sky = sum(w * ramp(Y[:, :1] + o, (0, *O["sky"], SEA), (L["top"], L["mid"], L["mid"] * .7 + L["near"] * .3, L["near"] * .85 + L["mid"] * .15)) for o, w in zip(np.linspace(-22, 22, 45), GAUSS)) * np.ones_like(X)[..., None]; water = ramp(Y, (SEA, SEA + 26, SEA + O["foot"], H), (L["far"] * .5 + L["deep"] * .5, L["deep"] * .9, L["deep"] * .8, L["foot"]))
    dx, dy = X - CX, Y - CY; d = np.hypot(dx, dy); side = np.exp(-(dx / 120) ** 2); low = np.exp(-np.clip(SEA - Y, 0, None) / 24.)[..., None]; sky = sky * (1 - low * (.42 * (1 - side))[..., None])
    halo = (np.exp(-np.clip(d - R, 0, None) / 13.) * .8 + np.exp(-np.clip(d - R, 0, None) / 34.) * .35) * step(CY - 60, CY - 26, Y); sky = sky + (L["glow"] - sky) * (np.clip(halo * L["much"], 0, 1) * .55)[..., None]
    # the lacquer: many thin coats, rubbed by hand
    rub = t.blur(n["fine"], 1.2, 60.); rub = rub / rub.std(); wide = t.blur(n["fine"], 14, 90.); wide = wide / wide.std(); pic = sky * (1 - sea[..., None]) + water * sea[..., None]
    pic = pic * (1 + (.004 * rub + .014 * wide) * (.35 + .65 * step(CY - 65, CY + 30, Y)))[..., None]
    # the disk: one whole piece. The shell grew from a point below its left side; warm toward the light, cool away from it
    f = 6; q = np.array(disc(CX, CY, R, n=720)) * k; (x0, y0), (x1, y1) = np.floor(q.min(0)).astype(int) - 2, np.ceil(q.max(0)).astype(int) + 2; im = Image.new("L", ((x1 - x0) * f, (y1 - y0) * f)); ImageDraw.Draw(im).polygon([((x - x0) * f, (y - y0) * f) for x, y in q], fill=255)
    m = np.zeros_like(X); m[y0:y1, x0:x1] = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), F) / 255; m *= step(SEA - .45, SEA - .65, Y)
    soft = t.blur(n["fine"], 22.); g = np.hypot(dx + 36, (dy - 33) * 1.15) + .9 * soft / soft.std() + .5 * np.sin((dx - dy) / 21.); z = np.clip(.5 + (dx * .62 + dy * .78) / R * .46 + .17 * np.sin((g - 20) / 10.5) + .05 * np.sin((g + 9) / 6.1), 0, 1)
    y_ = np.mod(g / 3.1 + .35 * np.sin(g / 9.), 1); col = ramp(z, STOPS, disk) * (1 + .030 * (y_ - .5) - .058 * np.exp(-((y_ - .5) / .13) ** 2) + .035 * np.sin((g - 6) / 8.) + .008 * n["fine"])[..., None]
    col = col + np.array([1, .97, .92], F) * (.07 * np.exp(-((dx + 13) ** 2 + (dy + 15) ** 2) / 330.))[..., None]; col = col * (1 - .10 * step(R * .80, R, d) * step(-.4, .9, (dx + dy) / R))[..., None]
    into = edt(np.pad(m > .5, 1))[1:-1, 1:-1].astype(F) / k; s = t.blur(m, .30 * k); gy, gx = np.gradient(s); way = np.clip((gx * .55 + gy * .83) / (np.hypot(gx, gy) + 1e-6), -1, 1); col = col * (1 + .24 * np.exp(-(into / .5) ** 2) * way)[..., None]
    sky_ = pic.copy(); bed = np.clip(t.blur(m, .8 * k) * 1.5, 0, 1) * (1 - m); pic = pic * (1 - .55 * bed)[..., None] * (1 - m[..., None]) + col * m[..., None]
    # the sea: a few calm waves, wider apart the nearer they are, bend the sky it mirrors; the disk itself is not in it, only its light
    v = np.clip(Y - SEA, 0, None); slow = t.blur(n["soft"], 9, 60.); slow = slow / slow.std(); way_ = 3.9 * np.log1p(v / 13.) + O["stir"] * slow + .10 * np.sin(X / 41. + .6) + .05 * np.sin(X / 19. + v / 34.) + .10 * np.sin(X / 10.5 + v / 8.5); s_ = np.sin(2 * np.pi * way_) + .32 * np.sin(4 * np.pi * way_ + 1.1 + X / 60.); rough = v / (v + 26.)
    ry = SEA - .56 * v + 17. * rough * s_ - .8; swim = 4. * rough * np.cos(2 * np.pi * way_); mirror = np.zeros_like(pic); col_ = np.clip(np.round((X + swim) * k - .5).astype(int), 0, t.W - 1)
    for o in np.linspace(-1, 1, 25): w_ = np.clip(np.minimum(ry + o * (.6 + .075 * v), SEA - 1.2) * k - .5, 0, t.H - 2); i0 = w_.astype(int); fr = (w_ - i0)[..., None]; mirror += (sky_[i0, col_] * (1 - fr) + sky_[i0 + 1, col_] * fr) / 25
    much = (1 - .75 * step(36, 74, v) * np.exp(-(dx / 80) ** 2)) * (.05 + .34 * np.exp(-v / 22.) + .26 * np.exp(-v / 80.)) * (1 + .5 * np.exp(-(dx / 52) ** 2)) * (1 + .22 * s_ * np.exp(-v / 90.)); tint = L["near"] / L["near"].max()
    gloss = water * (1 + .10 * s_ * np.exp(-v / 80.))[..., None] + mirror * (.62 * tint + .38) * 1.25 * (much * SHINE * np.exp(-(v / 98.) ** 6))[..., None]
    # the light of the disk: a soft column in its own colors, as wide as the disk where it begins, narrower and fainter toward us
    go = np.clip(1 - v / O["deep"], 0, 1); half = 4. + 27. * go ** 1.5; off = dx + 2.2 * rough * np.cos(2 * np.pi * way_) + 1.4 * slow * rough; beam = np.exp(-np.abs(off / half) ** 2.3) * go ** 1.2 * step(0, .34, go) * (1 - .55 * rough ** .7 * (.5 - .5 * s_ / 1.3)); hue = np.clip(.46 + off / R * .36 + .16 * np.sin(v / 9.5 + off / 30.), 0, 1)
    beam = (.66 * beam)[..., None]; gloss = gloss * (1 - beam) + ramp(hue, STOPS, disk) * (.80 + .20 * tint) * beam
    # the crests: lit like shell where they face the disk. Nothing has an outline; the light only fades, to both sides and down the near slope of the wave
    ph = way_ - .25; no = np.clip(np.round(ph), 0, 11).astype(int); u = ph - no; g = np.random.default_rng(6); mid = g.uniform(-.30, .30, 12)[no]; own = g.uniform(.72, 1., 12)[no]; tone = g.uniform(-.16, .16, 12)[no]; reach = half * 1.12 + 3.
    along = np.exp(-np.abs((dx - mid * half) / reach) ** 2.4 * 1.1) * (.80 + .20 * np.sin(X / 7.3 + 2.1 * no)); thick = (.12 + .05 * along) * (.50 + .50 * go); slope = step(-thick, -thick * .45, u) * step(thick * 1.75, -.01, u) * step(-.02, .10, way_ - .13)
    line = np.mod((X * .30 + v * .9 + 1.6 * n["soft"]) / 2.6, 1); sh = np.mod(.10 + dx / 74. + tone + .10 * np.sin(X / 9. + no) + u * .5, 1); shell = ramp(sh, np.linspace(0, 1, 7), [lin(c) for c in (*SHELL, SHELL[0])]) * (1 - .05 * np.exp(-((line - .5) / .16) ** 2) + .012 * n["fine"])[..., None]
    a = (np.clip(along * own * slope * go ** .62 * step(.08, .42, go) * 1.25, 0, 1) * .95)[..., None]; gloss = gloss * (1 - a) + shell * a
    pic = pic * (1 - sea[..., None]) + gloss * sea[..., None]; pic = pic + L["rim"] * (.10 * np.exp(-((Y - SEA) / .35) ** 2))[..., None]
    lo = np.clip((Y - SEA) / (H - SEA), 0, 1); near = np.where(Y > SEA, .14 + .64 * lo ** .7, .06); near = near * (1 - m) + .24 * m
    return fine(np.clip(pic, 0, 1).astype(F), .0045), m, np.clip(near, 0, 1).astype(F)


if __name__ == "__main__":
    both(__file__, {"name": "Pearl Rising", "about": "A round piece of shell rises over a sea of dark lacquer. By day a pale sun over green, by night a moon over blue.", "added": "2026-12-29", "tags": ["moon", "sun", "sea", "pearl", "shell", "lacquer", "calm", "waves", "day and night"]}, paint, {"tall": round((200 - R) / 585.5 - .025, 3), "wide": round((152 - R) / 350 - .025, 3)}, over=1.25, jobs=2, quality=92)
