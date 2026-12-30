"""For the work on the sketch only, goes away with the finished scene: homes, the picture with only the clock, and the numbers.
  python3 -W ignore wallpapers/after-you/look.py <folder with tall-day.png and tall-night.png>      from the root of the repository"""
import io, json, os, pathlib, shutil, subprocess, sys, tarfile, tempfile
import numpy as np
from PIL import Image
if __name__ == "__main__":
    at = pathlib.Path(sys.argv[1]).resolve(); R = pathlib.Path(tempfile.mkdtemp()); z = subprocess.run(["git", "archive", "origin/main", "tools", "icons/on-foot", "icons/sets.json", "themes/still-turning"], capture_output=True, check=True).stdout; tarfile.open(fileobj=io.BytesIO(z)).extractall(R)
    t = R / "themes/after-you"; shutil.copytree(R / "themes/still-turning", t); o = json.loads((t / "theme.json").read_text()); o.update(id="after-you", name="After You", wallpaper="after-you", icons="on-foot"); o["day"]["accent"] = "#9A5A10"; o["night"]["accent"] = "#FFC65C"; (t / "theme.json").write_text(json.dumps(o))
    for f in t.glob("*/*.webp"):
        if f.stem in ("border", "dock"): a = np.asarray(Image.open(f).convert("RGBA")).copy(); a[..., :3] = (214, 170, 92) if f.parent.name == "day" else (110, 122, 150); Image.fromarray(a).save(f, lossless=True)
    w = R / "wallpapers/after-you"; w.mkdir(parents=True); (w / "wallpaper.json").write_text(json.dumps(dict(id="after-you", lights=[dict(at=1, tall="tall-1.png"), dict(at=3, tall="tall-3.png")], peak=dict(tall=[.5, .236]))))
    for a, b in (("day", 1), ("night", 3)): shutil.copy(at / f"tall-{a}.png", w / f"tall-{b}.png")
    subprocess.run([sys.executable, "-W", "ignore", "tools/preview.py", "after-you"], cwd=R, env=dict(os.environ, PREVIEWS=str(at)), check=True)
    sys.path.insert(0, str(R / "tools")); os.chdir(R); import preview as P
    o = P.theme("after-you"); out, homes = Image.new("RGB", (1110, 1170), "white"), Image.new("RGB", (1110, 1170), "white")
    for i, part in enumerate(("day", "night")):
        full, _ = P.wall(o, part); im = full.convert("RGB").resize((540, 1170), Image.LANCZOS); a = np.asarray(Image.open(f"tools/clock/nunito-{part}.png"), float) / 255; v = np.asarray(im, float).copy(); v[:a.shape[0]] = v[:a.shape[0]] * (1 - a[..., None]) + 252 * a[..., None]; out.paste(Image.fromarray(np.uint8(v)), (i * 570, 0)); homes.paste(Image.open(at / f"after-you-{part}.png").convert("RGB").resize((540, 1170)), (i * 570, 0))
        q = np.asarray(full.convert("RGB"), float) / 255; L = P.lum(q); names = min(1.05 / (np.percentile(L[y + 95:y + 143, x - 90:x + 90], 99) + .05) for y in (1530, 1782) for x in (164, 414, 665, 916))
        r, g, b = q[..., 0], q[..., 1], q[..., 2]; m = (r - b > .55) & (g > r * .6) & (r > .6); m[:560] = 0; m[1000:] = 0; xs = np.where(m.sum(0) > 3)[0]
        print(part, "white behind the clock %.1f to 1, names at worst %.1f to 1, bare picture; the last yellow ends at x %d of 1080, free beside it %.1f percent" % (P.behind(o, part)[0], names, xs.max(), (1080 - xs.max()) / 10.8))
    out.save(at / "clock.png"); homes.save(at / "homes.png")
