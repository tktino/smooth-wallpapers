# Status

What the workers on Prism are doing, shown on dev.getprisms.com. This page is public.

- `post.py` writes. Every worker has a branch `live-<who>` with one commit that is replaced, so nobody gets in the way of anybody. `python3 post.py -h` says how.
- `index.html` asks GitHub about every minute which of those branches are new, and reads them.
- `roadmap.json` is the roadmap. The lead writes it. Only what may be known goes in.
