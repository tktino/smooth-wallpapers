"""python3 tools/styles/sheet.py <picture>   all styles in one picture: large on top, below at the size of a home on a light, a dark and a colorful wallpaper of ours"""
import sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageOps
from look import JOBS, np, one, pathlib, styles

ROOT = pathlib.Path(__file__).resolve().parents[2] / "wallpapers"
GROUNDS = ("quiet-arches/tall-1.webp", "star-map/still-tall.webp", "lilac-squiggle/tall-1.webp")
BIG, REAL, WIDE, TOP, ROW = 220, 144, 2040, 290, 196


def light(p):
    a = np.asarray(p.convert("RGB"), np.float32) / 255; return float((np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) @ [.2126, .7152, .0722]).mean())


def main():
    s = styles(); keys = list(s); high = TOP * ((len(keys) + 1) // 2) + 20; low = ROW * len(keys) + 40
    grounds = [ImageOps.fit(Image.open(ROOT / g).convert("RGB"), (WIDE, low), centering=(.5, .35)) for g in GROUNDS]
    dark = [light(g) < .18 for g in grounds]                       # light ink stands out more below this, dark ink above
    print(dict(zip(GROUNDS, ((round(light(g), 3), d) for g, d in zip(grounds, dark)))))
    big = [(k, j, BIG, i % 2 == 1) for i, k in enumerate(keys) for j in JOBS]; small = [(k, j, REAL, d) for d in sorted(set(dark)) for k in keys for j in JOBS]
    with ProcessPoolExecutor(4) as x:
        pics = dict(zip(big + small, x.map(one, big + small, chunksize=12)))
    o = Image.new("RGB", (3 * WIDE, high + low), "#EEF1F7"); w = ImageDraw.Draw(o); w.rectangle((WIDE * 3 // 2, 0, WIDE * 3, high), fill="#10142A")
    font = ImageFont.load_default(34) if hasattr(ImageFont, "load_default") and ImageFont.load_default.__code__.co_argcount else ImageFont.load_default()
    for i, k in enumerate(keys):
        x0, y0 = i % 2 * (WIDE * 3 // 2), i // 2 * TOP
        w.text((x0 + 24, y0 + 10), s[k]["name"], fill=("#141A2E", "#F4F6FF")[i % 2], font=font)
        for n, j in enumerate(JOBS):
            im = pics[k, j, BIG, i % 2 == 1]; o.paste(im, (x0 + 16 + n * 253, y0 + 58), im)
    for g, (p, d) in enumerate(zip(grounds, dark)):
        o.paste(p, (g * WIDE, high))
        for i, k in enumerate(keys):
            for n, j in enumerate(JOBS):
                im = pics[k, j, REAL, d]; o.paste(im, (g * WIDE + 24 + n * 168, high + 42 + i * ROW), im)
    o.save(sys.argv[1], quality=90)


if __name__ == "__main__":
    main()
