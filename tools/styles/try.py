"""One style, drawn and checked, without touching any shared file.
  python3 -W ignore tools/styles/try.py <module> <picture.png> [workers]
The module has STYLE = dict(name=..., has=(jobs...), draw=lambda job, px, dark: an RGBA picture, halo=.95 if the app shall lay its soft edge under it).
Left on light, right on dark, below at the size of home. Says what vanishes or can hardly be seen; says nothing when all is fine."""
import importlib, sys
sys.path[:0] = ["tools", "tools/styles"]
import icons
from PIL import Image
from concurrent.futures import ProcessPoolExecutor

HALO = {"width": 1.2, "solid": .95}


def one(a):
    mod, job, dark = a; st = importlib.import_module(mod).STYLE; big = st["draw"](job, 432, dark); im = big.resize((192, 192), Image.LANCZOS); h = HALO if st.get("halo") else None; bad = []
    for g, c in icons.GROUNDS.items():
        full = icons.edged(im, h, g == "dark") if h else im; gone = icons.lost(im, full, c)
        seen = icons.seen_soft(im, full, c, 2 if g == "middle" else 3) if h else icons.seen(*icons.lay(im, c))
        if gone > 5: bad.append(f"a part of {gone:.0f} percent vanishes on {g}")
        if seen < 60: bad.append(f"only {seen:.0f} percent of the outline seen on {g}")
    b = im.getchannel("A").getbbox()
    if min(b[:2]) < 1 or max(b[2:]) > 191: bad.append("touches the border of the picture")
    return job, dark, icons.edged(big, h, bool(dark)) if h else big, bad


if __name__ == "__main__":
    mod, out = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 3; st = importlib.import_module(mod).STYLE; jobs = [j for j in icons.JOBS if j in st["has"]]
    with ProcessPoolExecutor(n) as e: got = list(e.map(one, [(mod, j, d) for d in (0, 1) for j in jobs]))
    c, z, s = 8 if len(jobs) <= 16 else 11, 168, 84; rows = -(-len(jobs) // c); half = c * z; low = -(-len(jobs) // (c * 2)); sheet = Image.new("RGB", (2 * half, rows * z + low * s), (238, 241, 247)); sheet.paste((16, 18, 38), (half, 0, 2 * half, sheet.height))
    for k, (j, d, im, bad) in enumerate(got):
        i = k % len(jobs); x = half * d
        t = im.resize((z - 18, z - 18), Image.LANCZOS); sheet.paste(t, (x + i % c * z + 9, i // c * z + 9), t); t = im.resize((66, 66), Image.LANCZOS); sheet.paste(t, (x + i % (2 * c) * s + 9, rows * z + i // (2 * c) * s + 9), t)
        for b in bad: print(j, "night:" if d else "day:", b)
    sheet.save(out); print(len(jobs), "drawn, of 61")
