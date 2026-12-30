# Status

What the workers on Prism are doing, shown on dev.getprisms.com. This page is public.

- `post.py` writes. Every worker has a branch `live-<who>` with one commit that is replaced, so nobody gets in the way of anybody. `python3 post.py -h` says how.
- `index.html` asks GitHub about every minute which of those branches are new, and reads them.
- `crew.py` is the one command of the role "Dev site": it writes `live-crew`, the checked reports of all roles. `python3 crew.py -h` says how.
- A card is "Working" only after a report of the last 45 minutes or a live heartbeat; then it rests by itself.
- `roadmap.json` is the roadmap. The lead writes it. Only what may be known goes in.
