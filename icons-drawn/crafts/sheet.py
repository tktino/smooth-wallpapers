"""Each craft on its own wallpaper, by day and at night: large, and at 48 dots."""
import sys, json, pathlib
from PIL import Image, ImageFilter
R = pathlib.Path(sys.argv[1]); J = "phone messages camera mail maps music calendar weather".split()
def wall(t, at, w, h):
    a = json.loads((R / f"wallpapers/{t}/wallpaper.json").read_text()); l = next(x for x in a["lights"] if x["at"] == at); im = Image.open(R / f"wallpapers/{t}" / l["tall"]).convert("RGB"); y = int(im.height * .60)
    q = im.crop((90, y, 90 + 900, y + int(900 * h / w))); return q.resize((w, h), Image.LANCZOS)
def lay(to, ic, x, y, px):
    z = ic.resize((px, px), Image.LANCZOS); m = Image.new("L", to.size); m.paste(z.getchannel("A").point(lambda v: v * 2 // 5), (x, y + max(1, px // 45))); to.paste((0, 0, 0), (0, 0), m.filter(ImageFilter.GaussianBlur(px / 40))); to.paste(z, (x, y), z)
W, H = 1520, 900; out = Image.new("RGB", (W * 2 + 20, H * 2 + 20), "#808488")
for r, (m, t) in enumerate((("thread", "white-thread"), ("glaze", "tile-street"))):
    for c, at in enumerate((1, 3)):
        g = wall(t, at, W, H)
        for i, j in enumerate(J):
            ic = Image.open(f"{m}/{j}.webp"); lay(g, ic, 20 + i % 4 * 375, 15 + i // 4 * 375, 355); lay(g, ic, 184 + i * 150, 806, 48)
        out.paste(g, (c * (W + 20), r * (H + 20)))
out.save("crafts-sheet.webp", quality=90, method=6)
for r in (0, 1): out.crop((0, r * (H + 20), W * 2 + 20, r * (H + 20) + H)).save(f"half{r}.png")
s = Image.new("RGB", (1400, 480))
for r in (0, 1):
    for c in (0, 1): s.paste(out.crop((c * (W + 20) + 170, r * (H + 20) + 796, c * (W + 20) + 170 + 1160, r * (H + 20) + 864)).resize((1400, 82 * 1), Image.LANCZOS) , (0, (r * 2 + c) * 120))
s.save("small.png")
z = Image.new("RGB", (1740, 870), (60, 90, 150)); a = Image.open("thread/camera.webp"); z.paste(a.resize((864, 864)), (0, 0), a.resize((864, 864))); a = Image.open("glaze/camera.webp"); z.paste(a.resize((864, 864)), (870, 0), a.resize((864, 864))); z.save("near.png")
