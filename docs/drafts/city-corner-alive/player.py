"""The reference: the picture at a second of its loop while shows are on. now: {show: ("state", name, seconds since it began) or ("way", number, seconds)}"""
def play(scene, shows, now, t):
    rest, top = set(), {}
    for who, (kind, name, s) in now.items():
        w = shows[who]
        if kind == "state":
            ks = list(w["states"]); some = [w["states"][k] for k in (ks[:ks.index(name) + 1] if w.get("adds") else [name])]
            s = s % w["states"][name]["seconds"]
        else:
            some = [w["ways"][name]]
        rest |= set(w["off"])
        for q in some:
            for l in q["layers"]:
                top.setdefault(w["over"], []).append({**l, "moves": [{**m, "phase": m.get("phase", 0) + (min(s, q["seconds"] - 1e-6) - t) / m["every"]} for m in l.get("moves", [])]})
    return {**scene, "layers": [q for i, l in enumerate(scene["layers"]) for q in ([] if i in rest else [l]) + top.get(i, [])]}
