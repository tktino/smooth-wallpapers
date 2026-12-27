"""What answers a finger: the cats of tools/cats.py, frame by frame. See "Pictures that answer a finger" in docs/FORMAT.md."""
import json, math
import numpy as np


def between(a, b, f):
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def posed(cat, f=1.0, turn=None, head=(0, 0, 0), paw=None, reach=None, ears=(0, 0), yawn=0.0, tail=None, **eyes):
    """The same cat, on its way (f from 0 to 1) to a pose. turn: where its head looks then; head: how far that moves;
    paw: where a front paw goes, for one that sits; reach: how far paws go, for the others; tail: how its end moves. eyes: closed, wide, lid."""
    say = dict(cat.say)
    more = dict(eyes)
    if turn is not None:
        more["turn"] = between(cat.turn, turn, f)
    if any(head):
        more["head"] = tuple(np.add(cat.head, np.multiply(head, f)))
    if paw is not None:
        s = -1 if paw[0] < 0 else 1
        more["paw"] = between((s * 0.165, 0.12, 0.40), paw, f)
    if reach:
        more["reach"] = {i: tuple(np.multiply(v, f)) for i, v in reach.items()}
    if tail is not None:
        more["way"] = [list(np.add(q, np.multiply(tail, f * i / (len(cat.way) - 1)))) for i, q in enumerate(cat.way)]
    say.update(more, ears=tuple(e * f for e in ears), yawn=yawn * f)
    new = type(cat)(**say)
    new.say = say
    return new


class Answer:
    """What happens after a tap. beats: (seconds, frame) one after the other, each frame a dict for posed(), or None for the
    resting picture. best: the number of the beat that is shown with Reduce motion. then: (who, answer, after how many seconds).
    more: layers of its own, made by a function that is given how long the answer takes."""

    def __init__(self, name, beats, best, rare=False, then=(), more=None):
        self.name, self.rare, self.then, self.more = name, rare, then, more
        self.beats = [(0.04, None), *beats, (0.04, None)]        # it begins and ends as if nothing had been
        self.seconds = round(sum(b for b, _ in self.beats), 3)
        self.best = round(sum(b for b, _ in self.beats[:best + 1]) + self.beats[best + 1][0] / 2, 3)


LETTERS = [chr(c) for c in [*range(48, 58), *range(65, 91), *range(97, 123), *range(161, 383)] if c != 173]


def inked(sheet, pic, mask, dither):
    """The picture in the colors of its sheet: an array of #RRGGBB, empty where nothing is."""
    ink = np.array([sheet.ink.get(chr(i), "") for i in range(128)], dtype="U7")
    return ink[np.array([[ord(c) for c in r] for r in sheet.rows(pic, mask, dither)])]


def dots(ink, cell, depth, **more):
    """Layers for an array of colors, one for each part that lies apart."""
    from cats import islands
    out = []
    for y0, y1, x0, x1 in islands(ink != "", 4):
        a = ink[y0:y1, x0:x1]
        colors = sorted(set(a.ravel()) - {""})
        of = {**dict(zip(colors, LETTERS)), "": "."}
        assert len(colors) <= len(LETTERS)
        out.append({"kind": "pixels", "cell": cell, "depth": depth, "at": [0, 0], "off": [x0 * cell, y0 * cell], "hold": [0, 0], "colors": {of[c]: c for c in colors}, "rows": ["".join(of[c] for c in r) for r in a], **more})
    return out


def thing(say, box, answers, frame, rest, sheet, cell, depth, colors=56):
    """box: where a tap counts, (left, top, width, height) in dots. frame(pose) gives (picture, mask, tips) like rest, which
    is the resting picture. Gives what goes into the file, and which dots have to rest: (thing, solid, tips)."""
    from paint import Sheet
    pic, mask, tips = rest
    still = inked(sheet, pic, mask, 0.02)
    shots, order = {}, []
    for a in answers:
        for _, pose in a.beats:
            k = repr(pose)
            if pose is not None and k not in shots:
                shots[k] = frame(pose)
                order.append(k)
    new = {}
    for k, (p, m, _) in shots.items():
        d = np.pad(m & (np.abs(p - pic).max(-1) > 0.045), 1).astype(int)
        few = sum(np.roll(np.roll(d, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1)) < 3   # single specks are noise
        new[k] = (d.astype(bool) & ~few)[1:-1, 1:-1] | (m & ~mask)
    some = [(shots[k][0], new[k]) for k in order if new[k].any()]
    own = Sheet(some, colors)
    gone = np.zeros(mask.shape, bool)                            # what is sky in one of the frames
    for p, m, t in shots.values():
        gone |= mask & ~m
    hair = np.zeros(mask.shape, bool)                            # whiskers before the pane, wherever one of them moves
    if any((t != tips).any() for _, _, t in shots.values()):
        ys, xs = np.where(np.any([t != tips for _, _, t in shots.values()], 0))
        hair[ys.min():ys.max() + 1, xs.min():xs.max() + 1] = True
    hair &= tips
    ink, soft = {"None": np.where(gone, still, "")}, {"None": np.where(hair, inked(sheet, pic, tips, 0.02), "")}
    for k in order:
        p, m, t = shots[k]
        ink[k] = np.where(new[k], inked(own, p, m, 0.02), np.where(gone & m, still, ""))
        t = t & (hair | ~tips)
        soft[k] = np.where(t, np.where((np.abs(p - pic).max(-1) < 0.02) & tips, inked(sheet, pic, tips, 0.02), inked(own, p, t, 0.02)), "")
    out = []
    for a in answers:
        layers = []
        for k in dict.fromkeys(repr(q) for _, q in a.beats):
            keys, at = [], 0.0
            for s, q in a.beats:
                on = 1 if repr(q) == k else 0
                if not keys or keys[-1][1] != on:
                    keys.append([round(at / a.seconds, 4), on])
                at += s
            keys.append([1, keys[-1][1]])
            show = [{"what": "alpha", "every": a.seconds, "phase": 0, "ease": "step", "keys": keys}]
            layers += dots(ink[k], cell, depth, moves=show) + dots(soft[k], cell, depth + 0.01, alpha=0.5, moves=show)
        layers += a.more(a.seconds) if a.more else []
        out.append({"name": a.name, "seconds": a.seconds, "best": a.best, **({"rare": True} if a.rare else {}), **({"then": [list(t) for t in a.then]} if a.then else {}), "layers": layers})
    return {"say": say, "box": list(box), "answers": out}, gone, hair


def play(scene, things, taps, t):
    """The live file at second t of its loop, while answers play. taps: (who, name of the answer, seconds since the tap). The reference for launchers."""
    rest, top = set(), []
    for who, name, s in taps:
        a = next(a for a in things[who]["answers"] if a["name"] == name)
        if not 0 <= s < a["seconds"]:
            continue
        rest |= set(things[who]["off"])
        for l in a["layers"]:                                    # their time is that of the answer, not that of the loop
            top.append({**l, "moves": [{**m, "phase": m.get("phase", 0) + (s - t) / m["every"]} for m in l.get("moves", [])]})
    return {**scene, "layers": [l for i, l in enumerate(scene["layers"]) if i not in rest] + top}


def check(o, file, name, wrong):
    """Everything docs/FORMAT.md promises about this file. o: the live file it belongs to."""
    from smooth_live import Live
    text = file.read_text()
    f = json.loads(text)
    say = lambda ok, what: ok or wrong.append(f"{name}: {what}")
    say(len(text.encode()) <= 256 * 1024, f"{len(text.encode()) // 1024} KB, 256 at most")
    say(f["format"] == 1 and f["things"], "nothing in it")
    live, n = Live(o), len(o["layers"])
    w, h = (648, 432)
    look = lambda q, t: np.asarray(Live(q).dots(w, h, t).convert("RGB"), int)
    used = [i for t in f["things"].values() for i in t["off"]]
    say(len(used) == len(set(used)) and all(0 <= i < n for i in used), "layers in `off` that are not there, or that two things share")
    cells = {round(l["cell"], 3) for t in f["things"].values() for a in t["answers"] for l in a["layers"] if l["kind"] == "pixels"}
    say(all(abs(c / live.dot - round(c / live.dot)) < 0.01 for c in cells), f"dots of another size: {cells}, not {live.dot}")
    for who, t in f["things"].items():
        x, y, a, b = t["box"]
        say(t["at"] == [0.5, 0.5], f"{who}: at")
        say(a >= 48 and b >= 48, f"{who}: too small for a finger")
        say(t["say"] and any(not q.get("rare") for q in t["answers"]), f"{who}: no name, or only rare answers")
        for q in t["answers"]:
            who_ = f"{who} {q['name']}"
            say(1 <= q["seconds"] + 0.2 and q["seconds"] <= 3.2 and 0 < q["best"] < q["seconds"], f"{who_}: seconds")
            say(len(q["layers"]) + n - len(t["off"]) <= 140, f"{who_}: {len(q['layers'])} layers")
            for a in q.get("then", []):
                say(a[0] in f["things"] and any(z["name"] == a[1] for z in f["things"][a[0]]["answers"]), f"{who_}: {a} does not exist")
            for l in q["layers"]:
                say(all(m["every"] == q["seconds"] for m in l.get("moves", [])), f"{who_}: a move with another time")
            if not q["layers"]:
                continue
            for s, t0 in ((0.0, 4.0), (q["seconds"] - 0.005, 9.0)):   # it starts and ends as the resting picture
                say((look(play(o, f["things"], [(who, q["name"], s)], t0), t0) == look(o, t0)).all(), f"{who_}: one can see it jump at {s:.2f} s")
            t0 = 6.0
            say((look(play(o, f["things"], [(who, q["name"], q["best"])], t0), t0) != look(o, t0)).any(-1).sum() > 60, f"{who_}: nobody would notice it")
