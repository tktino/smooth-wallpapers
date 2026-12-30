"""python3 tools/styles/look.py <picture> <style>...   the twelve icons of some styles, large, on a light and a dark ground, and at 144 pixels"""
import importlib, json, sys
from concurrent.futures import ProcessPoolExecutor
from pen import *
from PIL import Image, ImageFilter
from icons import blur
from drawing import Drawings, NIGHT, WHITE

SOURCES = ("lines", "colors", "special")
WHOLE = {"filled": "filled-outline", "stickers": "sticker", "gradients": "gradient", "pixels": "pixel", "neons": "neon", "flats": "flat", "panes": "frosted-glass", "outlines": "colored-outline", "blocks": "building-blocks", "inks": "two-inks", "lino": "linocut", "foot": "on-foot", "stained": "stained-glass", "clear": "big-and-clear", "prints": "woodblock", "lacquer": "gold-and-black",
         "bag": "adventure-bag", "glowshade": "colored-shadow", "corner": "pastel-corner", "thread": "blocks-and-thread", "cards": "color-cards", "lit": "lit-tiles", "ribbon": "one-ribbon", "chubby": "chubby", "grayblack": "gray-and-black", "orbit": "small-planets", "palegray": "one-dot-of-black", "oneblue": "line-and-one-blue", "movers": "little-movers", "party": "street-party", "nighttiles": "night-tiles", "lampline": "line-with-a-lamp", "gapline": "broken-line", "folders": "folder-for-each",
         "pebbles": "little-stones", "soaps": "pastel-shelf", "crochet": "crochet", "chalks": "drawn-night", "topiary": "topiary", "gouache": "drawn-color", "lanterns": "paper-lanterns", "strung": "strung-beads", "patchwork": "patchwork", "scissors": "clay-and-paper", "willow": "woven-willow", "cardboard": "cardboard", "stems": "fuzzy-wire", "scratched": "rainbow-scratch", "stoneware": "stoneware", "terrazzo": "terrazzo", "balsa": "balsa-glider", "glossy": "pocket-gloss", "knife": "whittled-wood", "copper": "hammered-copper", "tabletop": "paper-and-steel", "blownglass": "blown-glass", "dialup": "dial-up-tunes", "plastic": "soft-plastic", "candle": "candlelight", "mended": "mended-in-gold", "gems": "cut-gems", "shells": "shell-and-lacquer", "builtofsand": "built-of-sand", "pencils": "colored-pencil", "bright": "bright-metal", "balancing": "balancing-act", "plaster": "pink-plaster", "velvet": "velvet-and-brass", "alabaster": "alabaster", "puffer": "puffer", "paletteknife": "palette-knife", "finds": "forest-finds", "patches": "sewn-on", "brushwork": "blue-brushwork", "popdots": "loud-dots", "coast": "washed-ashore", "library": "leather-and-brass",
         "rolled": "rolled-paper", "iced": "iced-cookies", "fifties": "mid-century", "snowed": "snowed-in", "burin": "burin-and-ink", "chalk": "five-chalks", "balloons": "foil-balloons", "pressed": "pressed-flowers", "cogs": "cogs-and-springs", "inlaid": "inlaid-wood", "molded": "poured-sweets", "tintoys": "tin-toys", "felt": "felt", "glazed": "tile-street", "littletown": "little-town", "washes": "watercolor", "clay": "modeling-clay", "folds": "folded-paper", "enameled": "enamel", "cotton": "white-thread"}         # those with all 61


def styles():
    out = {}
    for m in SOURCES:
        if (pathlib.Path(__file__).parent / f"{m}.py").exists():
            out |= importlib.import_module(m).STYLES
    for m, k in WHOLE.items():
        if (pathlib.Path(__file__).parent / f"{m}.py").exists():
            out[k] = {**importlib.import_module(m).STYLE, "fit": k}
    return out


FIT = json.loads(p.read_text()) if (p := pathlib.Path(__file__).with_name("fit.json")).exists() else {}     # from fit.py: size and place, so that all weigh the same


def edge(im, solid, dark, width=1.2):
    """The thin soft edge that the launcher lays under a thing: as edged() in tools/icons.py on icon-sets."""
    a = im.getchannel("A"); b = np.asarray(a, np.float32) / 255; z = blur(np.clip((b - .6) / .3, 0, 1), width * im.width / 108)
    q = np.zeros((*b.shape, 4), np.uint8); q[..., :3] = WHITE if dark else NIGHT; q[..., 3] = np.clip(z * 2, 0, 1) * (1 - np.clip((b - .6) / .2, 0, 1)) * solid * 255
    return Image.alpha_composite(Image.fromarray(q), im)


def rimmed(im, width, color, size=.955):
    """A clean edge of paper around the whole thing, so that dark parts hold on a dark ground. It is a part of the picture. The thing gets a little smaller to make room."""
    px = im.width; k = round(px * size); o = Image.new("RGBA", im.size, (0, 0, 0, 0)); o.paste(im.resize((k, k), Image.LANCZOS), ((px - k) // 2,) * 2)
    a = np.asarray(o.getchannel("A")); r = width * px / 108; z = a.copy()
    for q in range(48):
        for w in (r, r / 2):
            z = np.maximum(z, np.roll(a, (round(w * np.sin(q * np.pi / 24)), round(w * np.cos(q * np.pi / 24))), (0, 1)))
    b = Image.new("RGBA", im.size, color); b.putalpha(Image.fromarray(np.uint8(np.clip((z / 255 - .2) / .6, 0, 1) * 255 + .5))); im = Image.alpha_composite(b, o); im.putalpha(b.getchannel("A")); return im


def icon(s, job, px, dark):
    """One icon. dark is what it stands on."""
    if "draw" in s:
        im = s["draw"](job, px, dark)
    else:
        c = {**s["colors"], **(s.get("night", {}) if dark else {})}
        q = s["jobs"][job]; q = {**q, "colors": {**q.get("colors", {}), **(q.get("night", {}) if dark else {})}}
        if s.get("fit") in FIT:
            z, x, y = FIT[s["fit"]][job]; q = {**q, "layers": [{"group": q["layers"], "size": z, "move": [x, y]}]}
        im = Drawings({"format": 1, "colors": c, "jobs": {job: q}, "looks": {"x": {}}}).icon(job, "x", px)
    if s.get("rim"):
        im = rimmed(im, *s["rim"])
    if s.get("halo"):                                            # Line and Glyph change their ink, so their edge is the other one
        im = edge(im, s["halo"], (not dark) if "night" in s else dark, s.get("edge", 1.2))
    return im


def one(a):
    k, job, px, dark = a
    return icon(styles()[k], job, px, dark)


def main():
    to, want = sys.argv[1], sys.argv[2:]
    P, Q, n = 210, 96, len(JOBS)
    jobs = [(k, j, px, d) for k in want for d in (False, True) for px in (P, Q) for j in JOBS]
    with ProcessPoolExecutor(4) as x:
        pics = dict(zip(jobs, x.map(one, jobs, chunksize=8)))
    W = 6 * (P + 24) + 24; H = 2 * (P + 24) + Q + 36
    o = Image.new("RGB", (W * 2, H * len(want)))
    for r, k in enumerate(want):
        for d in (False, True):
            o.paste(("#EEF1F7", "#10142A")[d], (W * d, H * r, W * d + W, H * r + H))
            for i, j in enumerate(JOBS):
                im = pics[k, j, P, d]; o.paste(im, (W * d + 24 + i % 6 * (P + 24), H * r + 16 + i // 6 * (P + 24)), im)
                im = pics[k, j, Q, d]; o.paste(im, (W * d + 24 + i * (W - 24) // n, H * r + 2 * (P + 24) + 20), im)
    o.save(to)


if __name__ == "__main__":
    main()
