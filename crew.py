#!/usr/bin/env python3
"""Keeps the role cards of dev.getprisms.com true. One command, run by Dev site about every 20 minutes.

  python3 crew.py                       looks: what is out, the newest talk lines, what the page says.
                                        Takes each role's last report time from the talk page and posts that.
  python3 crew.py --set themes working 05:35 "The first ten icons of a new set are drawn" --set releases waiting now -
  python3 crew.py --halt "All work has stopped for now"

--set ROLE STATE TIME TEXT: STATE is working, waiting, done or keep. TIME is when it was so: now, HH:MM (UTC)
a full time such as 2026-12-30T05:35:00Z, or - to change only the
STATE (no new report). TEXT "-" keeps the last one. The page is PUBLIC: write only what
you have checked, without code, plans, addresses or names of machines. Nothing from the private repository is
copied by itself; only the time and the author of a talk line are used.
It writes the branch live-crew (one commit, replaced) and nothing else."""
import argparse, datetime as dt, json, pathlib, re, subprocess, sys

sys.dont_write_bytecode = True
import post  # git(), stamp()

AT = pathlib.Path(__file__).resolve().parent
ROLES = ("lead", "app", "tests", "releases", "themes", "library", "photo", "weather", "place", "view", "handles", "touch", "store", "craft", "video", "files", "preview", "dev")
AUTHORS = {"manager": "lead", "app worker": "app", "nvidia": "tests", "release watch": "releases", "themes": "themes",
           "library": "library", "photo home": "photo", "real weather": "weather", "true place": "place", "clear view": "view", "corner handles": "handles", "fine touch": "touch", "store pages": "store", "store craft": "craft", "store video": "video",
           "prism files": "files", "dev site": "dev",
           "settings preview": "preview"}
REF = "refs/heads/live-crew"
FORBIDDEN = re.compile(r"\b\d{1,3}(\.\d{1,3}){3}\b|\S+@\S+|/home/|/Users/|\.local\b|https?://|session_|\b(AMD|Nvidia|Mac)\b", re.I)


def read(plans, *c):
    return subprocess.run(["git", "-C", str(plans), *c], capture_output=True, text=True, timeout=90, check=True).stdout


def when(t):
    now = dt.datetime.now(dt.timezone.utc)
    if t == "now":
        return post.stamp()
    if re.fullmatch(r"\d\d:\d\d", t):
        d = now.replace(hour=int(t[:2]), minute=int(t[3:]), second=0)
        if d > now + dt.timedelta(minutes=2):
            d -= dt.timedelta(days=1)
    else:
        d = dt.datetime.fromisoformat(t.replace("Z", "+00:00"))
    if d > now + dt.timedelta(minutes=2):
        sys.exit("That time has not come yet: " + t)
    return post.stamp(d.timestamp())


def talk(plans):
    """(time, author, heading) of every line on the talk page."""
    text = read(plans, "show", "origin/free:docs/plans/themes-talk.md")
    for m in re.finditer(r"^\*\*(\w+ \d+, \d{4}), (\d\d:\d\d) UTC, (.+?)(?= to |:).*$", text, re.M):
        d = dt.datetime.strptime(m[1] + " " + m[2], "%B %d, %Y %H:%M").replace(tzinfo=dt.timezone.utc)
        who = re.sub(r"\s*\(.*", "", m[3]).strip().lower()
        yield post.stamp(d.timestamp()), who, m[0].strip("*")


def publish(change):
    for _ in range(4):
        post.git("fetch", "-q", "--depth=1", "origin", f"+{REF}:refs/live/crew")
        old = post.git("rev-parse", "-q", "--verify", "refs/live/crew")
        s = json.loads(post.git("show", f"{old}:now.json") or "{}") if old else {}
        s.setdefault("roles", {})
        change(s)
        blob = post.git("hash-object", "-w", "--stdin", put=json.dumps(s, indent=1).encode())
        tree = post.git("mktree", put=f"100644 blob {blob}\tnow.json\n".encode())
        c = post.git("commit-tree", tree, "-m", "Dev site: reports")
        r = subprocess.run(["git", "-C", str(AT), "push", "-q", f"--force-with-lease={REF}:{old}", "origin", f"{c}:{REF}"],
                           capture_output=True, text=True, timeout=60)
        if r.returncode == 0:
            return s
    sys.exit("Could not push: " + r.stderr.strip()[-300:])


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--set", nargs=4, action="append", default=[], metavar=("ROLE", "STATE", "TIME", "TEXT"))
    a.add_argument("--halt", metavar="TEXT", help="every role is finished, TEXT is the lead's last report")
    a.add_argument("--plans", default=str(AT.parent / "smooth-launcher-plans"), help="a checkout of the private repository")
    o = a.parse_args()
    sets = []
    for role, state, t, text in o.set:
        if role not in ROLES or state not in ("working", "waiting", "done", "keep"):
            sys.exit(f"Unknown role or state: {role} {state}")
        if len(text) > 140 or FORBIDDEN.search(text):
            sys.exit("Too long, or not for a public page: " + text)
        if t == "-" and text != "-":
            sys.exit("A new TEXT needs its TIME: " + role)
        sets.append((role, state, None if t == "-" else when(t), None if text == "-" else text))
    if o.halt and (len(o.halt) > 140 or FORBIDDEN.search(o.halt)):
        sys.exit("Too long, or not for a public page: " + o.halt)

    heard, lines = {}, []
    try:
        read(o.plans, "fetch", "-q", "origin")
        lines = list(talk(o.plans))
    except (OSError, subprocess.SubprocessError) as e:
        print("The talk page was NOT read:", e, file=sys.stderr)
    for t, who, _ in lines:
        role = AUTHORS.get(who)
        if role and t <= post.stamp():
            heard[role] = max(t, heard.get(role, ""))

    def change(s):
        s["checked"] = post.stamp()
        for role, t in heard.items():
            r = s["roles"].setdefault(role, {})
            r["seen"] = max(t, r.get("seen", ""))
        for role, state, t, text in sets:
            r = s["roles"].setdefault(role, {})
            if t:
                r["seen"] = max(t, r.get("seen", ""))
            if state != "keep":
                r["state"] = state
                if t:
                    r["at"] = t
            if text:
                r["log"] = ([{"at": t, "what": text}] + r.get("log", []))[:6]
        if o.halt:
            now = post.stamp()
            for role in ROLES:
                s["roles"].setdefault(role, {}).update(state="done", at=now)
            lead = s["roles"]["lead"]
            lead["seen"], lead["log"] = now, ([{"at": now, "what": o.halt}] + lead.get("log", []))[:6]

    s = publish(change)
    if not (sets or o.halt):
        subprocess.run(f"bash <(git -C '{o.plans}' show origin/free:docs/plans/handover/watch-releases.sh) --peek",
                       shell=True, executable="/bin/bash")
        print("\nNewest talk lines (private, do not copy):")
        for _, _, line in lines[-8:]:
            print("  " + line[:220])
    print("\nOn the page, checked", s["checked"])
    for role in ROLES:
        r = s["roles"].get(role, {})
        log = r.get("log") or [{}]
        print(f"  {role:9} {r.get('state', '-'):8} seen {r.get('seen', '-'):21} {log[0].get('what', '')}")


if __name__ == "__main__":
    main()
