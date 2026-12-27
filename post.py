#!/usr/bin/env python3
"""Says on the status page what a worker is doing. The page is public: no addresses, no names of machines, nothing private.

  python3 post.py nvidia --job "Paints the 24 icon sets" --count 7 --of 24 --what "Save Point is painted" --picture sheet.png --says "Seven sets, by day and at night"
  python3 post.py nvidia --state waiting --what "Waits for the rooms"      (or --state done)

Run it in a clone of the branch `status`. What is left out stays as it was. It commits and pushes only its own files."""
import argparse, datetime, json, pathlib, re, subprocess, sys

AT = pathlib.Path(__file__).resolve().parent
NAMES = {"lead": "Lead", "nvidia": "Nvidia worker", "amd": "AMD worker", "themes": "Themes worker", "app": "App worker"}
a = argparse.ArgumentParser()
a.add_argument("who", choices=NAMES)
a.add_argument("--job"), a.add_argument("--what"), a.add_argument("--state", choices=("working", "waiting", "done"))
a.add_argument("--count", type=int), a.add_argument("--of", type=int), a.add_argument("--picture"), a.add_argument("--says")
o = a.parse_args()
git = lambda *c: subprocess.run(["git", "-C", str(AT), *c], capture_output=True, text=True)
if git("branch", "--show-current").stdout.strip() != "status":
    sys.exit("This is not the branch `status`.")
for t in filter(None, (o.job, o.what, o.says)):
    if len(t) > 140 or re.search(r"\b\d{1,3}(\.\d{1,3}){3}\b|\S+@\S+|/home/|/Users/|\.local\b", t):
        sys.exit("Too long, or it holds an address or a path: " + t)
git("pull", "-q", "--rebase")
f = AT / "state" / f"{o.who}.json"
s = json.loads(f.read_text()) if f.exists() else {"name": NAMES[o.who], "log": []}
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
if o.job and o.job != s.get("job"):
    s.pop("count", 0), s.pop("of", 0)
s.update({k: v for k, v in (("job", o.job), ("count", o.count), ("of", o.of)) if v is not None})
s["state"], s["at"] = o.state or "working", now
s.setdefault("job", "")
if o.what:
    s["log"] = ([{"at": now, "what": o.what}] + s["log"])[:12]
mine = [str(f)]
if o.picture:
    from PIL import Image
    im = Image.open(o.picture).convert("RGB")
    im.thumbnail((960, 1400))
    p = AT / "pictures" / f"{o.who}-{now[8:16].replace('T', '-').replace(':', '')}.webp"
    if s.get("picture"):
        (AT / s["picture"]).unlink(missing_ok=True)
        mine.append(str(AT / s["picture"]))
    im.save(p, "WEBP", quality=80)
    s["picture"], s["pictureSays"] = f"pictures/{p.name}", o.says or ""
    mine.append(str(p))
f.write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n")
i = AT / "state" / "index.json"
i.write_text(json.dumps([w for w in NAMES if (AT / "state" / f"{w}.json").exists()]) + "\n")
git("add", "-A", "--", *mine, str(i))
git("commit", "-qm", f"{NAMES[o.who]}: {o.what or o.job or s['state']}")
for _ in range(4):
    if git("push", "-q", "origin", "HEAD:status").returncode == 0:
        print("on the page")
        break
    git("pull", "-q", "--rebase", "-X", "theirs")
else:
    sys.exit("Could not push: " + git("status", "-sb").stdout)
