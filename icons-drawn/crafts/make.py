import sys, pathlib, importlib
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
def one(q):
    m, k = q; o = importlib.import_module(m); p = pathlib.Path(m) / f"{k}.webp"; p.parent.mkdir(exist_ok=True); o.ALL[k]().picture().save(p, "WEBP", quality=92, method=6); return k, dict(getattr(o, "COUNTS", {}))
if __name__ == "__main__":
    m = sys.argv[1]; J = sys.argv[2:] or list(importlib.import_module(m).ALL)
    with ProcessPoolExecutor(5, max_tasks_per_child=None) if sys.version_info > (3, 11) else ProcessPoolExecutor(5) as e:
        for k, c in e.map(one, [(m, j) for j in J]): print(k, sorted(c))
    g = Image.new("RGB", (4 * 450, 2 * 450), {"thread": (52, 84, 142), "glaze": (232, 228, 214)}[m])
    for i, k in enumerate(importlib.import_module(m).ALL): z = Image.open(f"{m}/{k}.webp"); g.paste(z, (i % 4 * 450 + 9, i // 4 * 450 + 9), z)
    g.save(f"{m}-look.png")
