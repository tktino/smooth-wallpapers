#!/usr/bin/env python3
"""Says on dev.getprisms.com what a worker is doing. The page is public: no addresses, no names of machines, nothing private.

  python3 post.py nvidia --job "Paints the 24 icon sets" --what "Save Point is painted" --picture sheet.png --says "Seven sets, by day and at night"
  python3 post.py nvidia --count 7 --of 24          (--state waiting, --state done; --count is left out when --beat counts files)
  python3 post.py nvidia --beat --files "../smooth-wallpapers/icons/*/preview-day.webp" --of 24      keep this running in the background

--beat reports every minute that the machine is on, when Claude last did something on it (only the time, never what)
and how many files are finished. Narrow it to this project with --folder "<project folder>/*". Every worker has a branch of its own, live-<who>, with one commit that is replaced.
Run it in a clone of the branch `status`. What is left out stays as it was."""
import argparse, datetime, glob, json, os, pathlib, re, subprocess, sys, time

AT = pathlib.Path(__file__).resolve().parent
NAMES = {"lead": "Lead", "app": "App worker", "amd": "AMD worker", "nvidia": "Nvidia worker", "signs": "Icon artist",
         "themes": "Themes worker", "chrome": "Website and store worker"}
ME = ["-c", "user.name=tktino", "-c", "user.email=1619850+tktino@users.noreply.github.com"]


def git(*c, put=None, raw=False):
    r = subprocess.run(["git", "-C", str(AT), *ME, *c], input=put, capture_output=True, timeout=60)
    return r.stdout if raw else r.stdout.decode().strip()


def stamp(t=None):
    t = datetime.datetime.fromtimestamp(t, datetime.timezone.utc) if t else datetime.datetime.now(datetime.timezone.utc)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def last_active(folder):
    """The time of the newest line any Claude session here wrote. Nothing is read, only the clock of the file."""
    t = [os.path.getmtime(f) for f in glob.glob(os.path.expanduser(f"~/.claude/projects/{folder}.jsonl"))]
    return stamp(max(t)) if t else None


def change(who, new, picture=None):
    """Puts `new` over what is on the page. Somebody else may have written meanwhile: then once more from the start."""
    ref = f"refs/heads/live-{who}"
    for _ in range(4):
        git("fetch", "-q", "--depth=1", "origin", f"+{ref}:refs/live/{who}")
        old = git("rev-parse", "-q", "--verify", f"refs/live/{who}")
        s = json.loads(git("show", f"{old}:now.json") or "{}") if old else {}
        s.setdefault("log", []), s.setdefault("job", "")
        s["name"] = NAMES[who]
        n = dict(new)
        if n.get("job") and n["job"] != s["job"]:
            s.pop("count", 0), s.pop("of", 0)
        if n.get("what"):
            s["log"] = ([{"at": stamp(), "what": n["what"]}] + s["log"])[:15]
        n.pop("what", 0)
        s.update({k: v for k, v in n.items() if v is not None})
        tree = []
        blob = git("hash-object", "-w", "--stdin", put=picture) if picture else git("rev-parse", "-q", "--verify", f"{old}:now.webp") if old else ""
        if blob:
            tree.append(f"100644 blob {blob}\tnow.webp")
            s["picture"] = "now.webp"
        text = json.dumps(s, indent=1, ensure_ascii=False).encode()
        tree.append(f"100644 blob {git('hash-object', '-w', '--stdin', put=text)}\tnow.json")
        c = git("commit-tree", git("mktree", put=("\n".join(tree) + "\n").encode()), "-m", f"{NAMES[who]}, now")
        r = subprocess.run(["git", "-C", str(AT), "push", "-q", f"--force-with-lease={ref}:{old}", "origin", f"{c}:{ref}"], capture_output=True, text=True, timeout=60)
        if r.returncode == 0:
            return True
        time.sleep(1)
    print("Could not push:", r.stderr.strip()[-300:], file=sys.stderr)
    return False


def main():
    a = argparse.ArgumentParser()
    a.add_argument("who", choices=NAMES)
    a.add_argument("--job"), a.add_argument("--what"), a.add_argument("--state", choices=("working", "waiting", "done"))
    a.add_argument("--count", type=int), a.add_argument("--of", type=int), a.add_argument("--picture"), a.add_argument("--says")
    a.add_argument("--beat", action="store_true"), a.add_argument("--files"), a.add_argument("--folder", default="*/*")
    a.add_argument("--every", type=int, default=60)
    o = a.parse_args()
    for t in filter(None, (o.job, o.what, o.says)):
        if len(t) > 140 or re.search(r"\b\d{1,3}(\.\d{1,3}){3}\b|\S+@\S+|/home/|/Users/|\.local\b", t):
            sys.exit("Too long, or it holds an address or a path: " + t)
    pic = None
    if o.picture:
        import io
        from PIL import Image
        im, b = Image.open(o.picture).convert("RGB"), io.BytesIO()
        im.thumbnail((960, 1400))
        im.save(b, "WEBP", quality=80)
        pic = b.getvalue()
    n = {"job": o.job, "what": o.what, "count": o.count, "of": o.of, "pictureSays": (o.says or "") if pic else None}
    if not o.beat or o.job or o.what or o.state:
        n.update(state=o.state or "working", at=stamp(), active=stamp())
        if not change(o.who, n, pic):
            sys.exit(1)
        print("on the page")
    while o.beat:
        try:
            change(o.who, {"beat": stamp(), "active": last_active(o.folder), "of": o.of,
                           "count": len(glob.glob(o.files)) if o.files else None})
        except Exception as e:  # The network may be gone for a while: go on when it is back.
            print("No beat:", e, file=sys.stderr)
        time.sleep(max(30, o.every))


if __name__ == "__main__":
    main()
