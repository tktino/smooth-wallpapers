#!/usr/bin/env python3
"""The extra drawings for single apps, icons/apps.json. See docs/ICONS.md. tools/icons.py runs the check.

  python3 tools/apps.py check                       check the drawings
  python3 tools/apps.py looks                       write the colors of the looks gloss, gold and gold-day into apps.json
  python3 tools/apps.py sheet OUT.png [ID ...]      a sheet of "Drawn" by day and at night, large and at 48 pixels
  python3 tools/apps.py tiles OUT.png [ID ...]      the same drawings on color, in gold by day and in gold at night
  python3 tools/apps.py count COUNTRIES.csv TABLE.csv
        per country, how many of its apps have a drawing. TABLE.csv (package,id) is private and never part of this repository.
        The id "own" is for an app that keeps its own icon on purpose: it is counted apart.

PRIVATE_WORDS may name a file outside the repository with one word on each line that no id or name may hold.
"""
import collections, csv, json, os, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from drawing import Drawings
from icons import ICONS, JOBS, GROUNDS, CLEAR, look_at

LOOKS = ("loose", "night", "gloss", "gold", "gold-day")      # the looks of the four "Drawn" sets
ID = re.compile(r"[a-z]{2,12}-\d\d")
MUST, MAY = {"name", "job", "colors", "layers"}, {"looks"}


def load(path=ICONS / "apps.json"):
    if not path.exists():
        return {}
    o = json.loads(path.read_text())
    if o.get("format") != 1:
        raise ValueError("format has to be 1")
    return o["apps"]


def drawings(apps):
    """The drawings of drawings.json with the apps in place of the jobs. What an app has in "looks" stands where a look has its jobs."""
    base = json.loads((ICONS / "drawings.json").read_text())
    for name, look in base["looks"].items():
        look["jobs"] = {i: a["looks"][name] for i, a in apps.items() if name in a.get("looks", {})}
    return {**base, "jobs": apps}


def words():
    p = os.environ.get("PRIVATE_WORDS")
    return [w.strip().lower() for w in pathlib.Path(p).read_text().splitlines() if w.strip()] if p else []


def check():
    """What is wrong with the drawings, as a list."""
    try:
        apps = load()
        wrong, bad = [], words()
        for i, a in apps.items():
            if not ID.fullmatch(i):
                wrong.append(f"apps.json: {i} is not a neutral id like chat-04")
            if MUST - a.keys() or a.keys() - MUST - MAY:
                wrong.append(f"apps.json: {i}: missing {sorted(MUST - a.keys())}, not known {sorted(a.keys() - MUST - MAY)}")
                continue
            if a["job"] not in JOBS:
                wrong.append(f"apps.json: {i}: there is no job {a['job']}")
            if not 0 < len(a["name"]) <= 24:
                wrong.append(f"apps.json: {i}: a name is 1 to 24 letters")
            if any(re.search(rf"\b{re.escape(w)}\b", f"{i} {a['name']}".lower()) for w in bad):
                wrong.append(f"apps.json: {i}: the name holds a word from the private list")      # the word itself is not said, logs are public
        if wrong or not apps:
            return wrong
        o = drawings(apps)
        todo = [(o, look, i) for look in LOOKS for i in apps]
        with ProcessPoolExecutor() as pool:                      # in the order of todo, so the list reads the same every time
            for (_, look, i), (_, _, out, more) in zip(todo, pool.map(look_at, todo, chunksize=20)):
                wrong += [f"apps.json: {x}" for x in more]
                wrong += [f"apps.json: {i} is hard to see on {g} in {look}, {v:.0f} percent of its outline" for g, v in out.items() if v < CLEAR]
        return wrong
    except (ValueError, KeyError, TypeError) as e:
        return [f"apps.json cannot be used: {e!r}"]


def sheet(out, ids):
    apps = load(); ids = ids or list(apps); d = Drawings(drawings(apps))
    big, small, gap, wide = 216, 48, 24, 5
    cell, rows = (big + gap, big + small + 2 * gap), -(-len(ids) // wide)
    parts = []
    for dark, ground in ((False, GROUNDS["light"]), (True, GROUNDS["dark"])):
        im = Image.new("RGBA", (wide * cell[0] + gap, rows * cell[1] + gap), ground + (255,))
        for n, i in enumerate(ids):
            x, y = gap + n % wide * cell[0], gap + n // wide * cell[1]
            im.alpha_composite(d.icon(i, "loose", big, dark), (x, y))
            im.alpha_composite(d.icon(i, "loose", small, dark), (x + (big - small) // 2, y + big + gap // 2))
        parts.append(im)
    im = Image.new("RGB", (parts[0].width * 2, parts[0].height))
    for n, q in enumerate(parts):
        im.paste(q.convert("RGB"), (n * q.width, 0))
    im.save(out)


def tiles(out, ids):
    apps = load(); ids = ids or list(apps); d = Drawings(drawings(apps)); big, small, gap, wide = 216, 48, 24, 5
    cell, rows = (big + gap, big + small + 2 * gap), -(-len(ids) // wide); parts = []
    for look, dark, ground in (("gloss", False, GROUNDS["light"]), ("gold-day", False, (244, 234, 214)), ("gold", True, (11, 42, 32))):
        im = Image.new("RGBA", (wide * cell[0] + gap, rows * cell[1] + gap), ground + (255,))
        for n, i in enumerate(ids):
            x, y = gap + n % wide * cell[0], gap + n // wide * cell[1]
            im.alpha_composite(d.icon(i, look, big, dark), (x, y))
            im.alpha_composite(d.icon(i, look, small, dark), (x + (big - small) // 2, y + big + gap // 2))
        parts.append(im)
    im = Image.new("RGB", (parts[0].width * 3, parts[0].height))
    for n, q in enumerate(parts):
        im.paste(q.convert("RGB"), (n * q.width, 0))
    im.save(out)


def count(countries, table):
    """Rows of countries.csv: country, rank, app, package, source, date. A row with no package is a country without data."""
    apps = load()
    with open(table, newline="") as f:
        ids = {r["package"]: r["id"] for r in csv.DictReader(f)}
    have, all_, own = collections.Counter(), collections.Counter(), collections.Counter()
    with open(countries, newline="") as f:
        for r in csv.DictReader(f):
            all_[r["country"]] += bool(r["package"])
            have[r["country"]] += ids.get(r["package"]) in apps
            own[r["country"]] += ids.get(r["package"]) == "own"
    for c in sorted(all_):
        print(f"{c}: {have[c]} of {all_[c] - own[c]} have a drawing, {own[c]} keep their own icon" if all_[c] else f"{c}: no data")


def main():
    what, rest = (sys.argv[1:2] or ["check"])[0], sys.argv[2:]
    if what == "check":
        wrong = check()
        if wrong:
            sys.exit("\n".join(wrong))
        print(f"{len(load())} app drawings are fine")
    elif what == "sheet" and rest:
        sheet(rest[0], rest[1:])
    elif what == "tiles" and rest:
        tiles(rest[0], rest[1:])
    elif what == "looks":
        import apptones
        apptones.write()
    elif what == "count" and len(rest) == 2:
        count(*rest)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
