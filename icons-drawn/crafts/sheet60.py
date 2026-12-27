"""sheet60.py <smooth-wallpapers> <folder of busy.py pictures>: all 60 of each craft, large on its own wallpaper by day and at night, and at 48 dp on five wallpapers."""
import sys, pathlib; from sheet_parts import wall, lay; from PIL import Image
R, B = map(pathlib.Path, sys.argv[1:3]); sys.path.insert(0, str(R / "tools")); from icons import JOBS
for m, t in (("cloth", "white-thread"), ("glaze", "tile-street")):
    W, H = 1200, 1980; out = Image.new("RGB", (W * 2 + 20, H), "#808488")
    for c, at in enumerate((1, 3)):
        g = wall(R, t, at, W, H)
        for i, j in enumerate(JOBS): lay(g, Image.open(f"{m}/{j}.webp"), 12 + i % 6 * 197, 8 + i // 6 * 197, 188)
        out.paste(g, (c * (W + 20), 0))
    out.save(f"{m}-60.webp", quality=88, method=6)
    names = ["white-thread" if m == "cloth" else "tile-street", "cooling-fields", "hover-race", "pocket-post"]; o = Image.new("RGB", (4 * 834 - 10, 2 * 1140 - 10), "#808488")
    for x, n in enumerate(names):
        for y, p in enumerate(("day", "night")): o.paste(Image.open(B / f"{m}-{n}-{p}.png"), (x * 834, y * 1140))
    o.save(f"{m}-at-48.webp", quality=86, method=6)
