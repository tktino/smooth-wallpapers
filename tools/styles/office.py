"""Pocket Office, drawn by tools/small3d.py from tools/studio3d/office.py. Here the pictures are only taken from their folder and checked."""
import pathlib
from PIL import Image

HOME = pathlib.Path(__file__).resolve().parents[2] / "icons-3d-office"


def draw(job, px, dark):
    im = Image.open(HOME / f"{job}.webp").convert("RGBA")
    return im if px == im.width else im.resize((px, px), Image.LANCZOS)


STYLE = dict(name="Pocket Office", has=tuple(sorted(f.stem for f in HOME.glob("*.webp"))), draw=draw, halo=.95)
