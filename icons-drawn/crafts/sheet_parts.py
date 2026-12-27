import json
from PIL import Image, ImageFilter
def wall(R, t, at, w, h):
    a = json.loads((R / f"wallpapers/{t}/wallpaper.json").read_text()); l = next(x for x in a["lights"] if x["at"] == at); im = Image.open(R / f"wallpapers/{t}" / l["tall"]).convert("RGB"); y = int(im.height * .60)
    q = im.crop((0, im.height * 23 // 100, im.width, im.height * 23 // 100 + int(im.width * h / w))); return q.resize((w, h), Image.LANCZOS)
def lay(to, ic, x, y, px):
    z = ic.resize((px, px), Image.LANCZOS); m = Image.new("L", to.size); m.paste(z.getchannel("A").point(lambda v: v * 2 // 5), (x, y + max(1, px // 45))); to.paste((0, 0, 0), (0, 0), m.filter(ImageFilter.GaussianBlur(px / 40))); to.paste(z, (x, y), z)
