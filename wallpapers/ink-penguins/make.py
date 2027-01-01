#!/usr/bin/env python3
"""Penguins on the ice, one of them forever looking round. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 19, 100), 164, 40, 10)
    for summit, cx, w in ((68, 60, 34), (58, 200, 40), (80, 128, 26)):
        v = put(p, v, poly([(cx - w, 104), (cx - w * .4, summit + 10), (cx, summit), (cx + w * .6, summit + 18), (cx + w, 104)]), .16, .3)
    v = water(p, v, 104)
    ice = poly([(56, 128), (80, 114), (180, 112), (204, 130), (196, 146), (62, 148)])
    v = put(p, v, ice, .02, .6)
    v = np.where(ice & (Y > 139), .35 if not p.night else .3, v)
    p.ground(v)
    def bird(look, flap):
        y, x = grid(40, 26)
        body = ellipse(13, 25, 9, 13, y, x)
        head = ellipse(13, 10, 6.5, 7, y, x)
        belly = ellipse(13 + look * 1.5, 27, 5.5, 10, y, x)
        beak = poly([(13 + look * 5, 9), (13 + look * 11, 11), (13 + look * 5, 13)], y, x)
        wings = seg(5, 20, 2 - flap, 31 - flap * 3, 1.8, y, x) | seg(21, 20, 24 + flap, 31 - flap * 3, 1.8, y, x)
        feet = ellipse(9, 38, 4, 1.6, y, x) | ellipse(17, 38, 4, 1.6, y, x)
        eye = ellipse(13 + look * 3, 8, 1.2, 1.2, y, x)
        m = body | head | beak | wings | feet
        ink = (m & ~belly & ~eye) | (belly & grow(~belly))
        if p.night:                                            # pale dots are the light here: the white front lit, the dark back not
            ink = (m & grow(~m)) | (belly & ~eye) | beak | feet | eye
        return ink, m & ~ink
    order = [1, 1, 1, -1, -1, 1]
    for col, row, ph, every in ((86, 84, 0, 12), (116, 88, 2, 8), (150, 82, 4, 24)):
        for q in range(12):
            look, flap = order[((q + ph) % 12) // 2], 1 if (q + ph) % 12 in (7, 9) else 0
            ink, paper = bird(look, flap)
            p.over(ink, paper, col, row, turns(every, 12, q), halo=1)
    weather(p, "snow", 10, 15, top=0, h=110)
    waves(p, (154,))


write(__file__, 'Ink Penguins', 'Penguins on the ice, one of them forever looking round.', ['penguins', 'ice'], paint, 24)
