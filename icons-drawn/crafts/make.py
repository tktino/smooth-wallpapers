import sys, pathlib, importlib
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
def one(q):
    m, k = q; o = importlib.import_module(m); p = pathlib.Path(m) / f"{k}.webp"; p.parent.mkdir(exist_ok=True); o.ALL[k]().picture().save(p, "WEBP", quality=92, method=6); return k, dict(getattr(o, "COUNTS", {}))
if __name__ == "__main__":
    m = sys.argv[1]; J = sys.argv[2:] or list(importlib.import_module(m).ALL)
    with ProcessPoolExecutor(5, max_tasks_per_child=None) if sys.version_info > (3, 11) else ProcessPoolExecutor(5) as e:
        for k, c in e.map(one, [(m, j) for j in J]): print(k, sorted(c))
    import glob
    K = "phone messages mail camera photos maps calendar clock music video browser files weather settings store notes calculator games health contacts wallet bank shopping food flights car train fitness news books recorder podcasts radio tv translate school drawing recipes coffee tickets flashlight compass scanner passwords security assistant search downloads cloud home people pets plants sleep calm sports work gifts tasks meetings travel".split()
    for p in range(4):
        g = Image.new("RGB", (5 * 380, 4 * 380), {"cloth": (52, 84, 142), "glaze": (214, 212, 204)}[m])
        for i, k in enumerate(K[p * 20:p * 20 + 20]):
            f = pathlib.Path(m) / f"{k}.webp"
            if f.exists(): z = Image.open(f).resize((370, 370), Image.LANCZOS); g.paste(z, (i % 5 * 380 + 5, i // 5 * 380 + 5), z)
        g.save(f"{m}-{p}.png")
