#!/usr/bin/env python3
"""Cars on a wire between snowy peaks. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 18, 60)
    for summit, cx, slope, day, night in ((56, 72, .9, .4, .14), (44, 180, 1.0, .55, .18), (92, 124, .6, .2, .08)):
        top = summit + np.abs(X - cx) * slope + noise(cx % 9, X * 3) * 2
        v = land(p, v, top, day, night)
        v = np.where((Y >= top) & (Y < summit + 20 + noise(2, X * 5) * 4), .0 if not p.night else .75, v)
    v = land(p, v, 136 + noise(4, X) * 5, .05, .22)
    for cx in range(8, 256, 15):
        v = put(p, v, poly([(cx, 126 + cx % 9), (cx + 5, 146), (cx - 5, 146)]), .9, .1)
    cable = lambda x: 98 - (x - 128) * .28
    v = np.where(np.abs(Y - cable(X)) < .7, 1 if not p.night else .8, v)
    p.ground(v)
    y, x = grid(26, 22)
    car = (seg(11, 0, 11, 9, .8, y, x)) | ((np.abs(x - 11) <= 9) & (y >= 9) & (y < 23)) | (ellipse(11, 22, 9, 3, y, x))
    win = ((np.abs(x - 6) <= 2) | (np.abs(x - 15) <= 2)) & (y >= 12) & (y < 17)
    for ph in (0, .5):
        moves = [{"what": "x", "every": 48, "keys": [[0, 0], [1, snap(400)]], "ease": "line", "phase": ph},
                 {"what": "y", "every": 48, "keys": [[0, 0], [1, -snap(112)]], "ease": "line", "phase": ph}]
        thing(p, car, -83, round(cable(-72)), 1.0, moves, keep=win)
    weather(p, "snow", 9, 4, top=0, h=120)


write(__file__, 'Ink Cable Car', 'Cars on a wire between snowy peaks.', ['mountains', 'winter'], paint, 48)
