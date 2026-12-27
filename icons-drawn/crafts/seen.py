import sys, pathlib; R = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(R / "tools"))
import numpy as np, json; from PIL import Image; import icons
def on(im, g): w = Image.new("RGBA", (208, 208)); w.paste(im, (8, 8)); return icons.seen(np.asarray(w)[..., 3], np.asarray(Image.alpha_composite(g.convert("RGBA"), w).convert("RGB")))
def wall(t, at):
    a = json.loads((R / f"wallpapers/{t}/wallpaper.json").read_text()); l = next(x for x in a["lights"] if x["at"] == at); im = Image.open(R / f"wallpapers/{t}" / l["tall"]).convert("RGB"); return [im.crop((x, y, x + 208, y + 208)) for x in (100, 700) for y in (1500, 1750, 2050)]
LOW = 60
for m, t in (("cloth", "white-thread"), ("glaze", "tile-street")):
    for f in sorted(pathlib.Path(m).glob("*.webp")):
        im = Image.open(f).convert("RGBA").resize((192, 192), Image.LANCZOS); a = [on(im, Image.new("RGB", (208, 208), c)) for c in icons.GROUNDS.values()]; docks = [on(im, Image.new("RGB", (208, 208), json.loads((R / f"themes/{t}/theme.json").read_text())[p]["panel"])) for p in ("day", "night")]
        print(f"{m:7}{f.stem:9} light {a[0]:3.0f} middle {a[1]:3.0f} dark {a[2]:3.0f} | own dock {docks[0]:3.0f} {docks[1]:3.0f} | own wall {np.mean([on(im, g) for g in wall(t, 1)]):3.0f} {np.mean([on(im, g) for g in wall(t, 3)]):3.0f}")
