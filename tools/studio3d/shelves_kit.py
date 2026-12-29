"""Parts for shelf rooms. Every room keeps the heights of shelves_common, and takes its own wall, window,
posts, goods on the shelves, roof line, floor and sky from here. Shader pieces are plain strings."""
from interiors import room
from shelves_common import K, PLANKS, LAMPS, lights

WINDOWS = {"round": "length(c) - .50", "square": "box2(c, float2(.50, .43), .12)",
           "arch": "min(box2(c - float2(0, -.17), float2(.47, .30), .03), length(c - float2(0, .09)) - .47)",
           "octagon": "max(max(abs(c.x), abs(c.y)) - .47, (abs(c.x) + abs(c.y)) * .7071 - .50)",
           "hexagon": "max(abs(c.x) * .866 + abs(c.y) * .5, abs(c.y)) - .48",
           "cloud": "min(length(c) - .46, min(length(c - float2(-.30, -.12)) - .30, length(c - float2(.30, -.12)) - .30))"}

# ---- what an icon stands on. All share the heights and the four places; the top of a footing is c.y = 0.
# A footing is its own part, one for each icon, so the app can put it under any grid.
FOOT = {
    "none": "",
    "steps": "ADD(box(c - float3(0, -.055, 0), float3(.204, .055, .17), .022), 5)",
    "stones": "ADD(egg(c - float3(0, -.062, 0), float3(.182, .064, .17)), 5)",
    "clouds": "ADD(egg(c - float3(0, -.055, 0), float3(.150, .056, .13)), 5) for (int e = -1; e <= 1; e += 2) ADD(egg(c - float3(.105 * float(e), -.058, .02), float3(.085, .048, .10)), 5)",
    "saucers": "ADD(cyl(c - float3(0, -.040, 0), .172, .040, .024), 5) ADD(cyl(c - float3(0, -.090, 0), .110, .014, .006), 6)",
    "hover": "ADD(cyl(c - float3(0, -.038, 0), .170, .038, .020), 5) ADD(cyl(c - float3(0, -.092, 0), .110, .010, .004), 19) ADD(cyl(c - float3(0, -.118, 0), .060, .014, .006), 6)",
    "stands": "ADD(cyl(c - float3(0, -.028, 0), .175, .028, .018), 5) ADD(cyl(c - float3(0, -.085, 0), .040, .036, .010), 6) ADD(cyl(c - float3(0, -.124, 0), .100, .012, .008), 6)",
    "swings": "ADD(box(c - float3(0, -.040, 0), float3(.178, .040, .13), .016), 5) for (int e = -1; e <= 1; e += 2) { ADD(rod(c, float3(.163 * float(e), -.02, .04), float3(.163 * float(e), .30, -.08), .008), 6) ADD(ball(c - float3(.163 * float(e), -.002, .05), .018), 6) }",
    "ledges": "ADD(box(c - float3(0, -.038, 0), float3(.174, .038, .14), .012), 5) ADD(box(c - float3(0, -.102, -.04), float3(.030, .030, .09), .010), 6)",
    "crates": "ADD(box(c - float3(0, -.020, 0), float3(.180, .020, .14), .008), 5) ADD(box(c - float3(0, -.085, 0), float3(.180, .020, .14), .008), 5) for (int e = -1; e <= 1; e++) ADD(box(c - float3(.145 * float(e), -.052, 0), float3(.028, .040, .12), .006), 6)",
    "cushions": "ADD(box(c - float3(0, -.052, 0), float3(.170, .052, .14), .050), 5) for (int e = -1; e <= 1; e += 2) ADD(ball(c - float3(.160 * float(e), -.085, .13), .022), 6)",
}

def footing(kind):
    return ("    float level[5] = {1.46, 1.00, 0.54, 0.08, -0.46};\n"
            "    for (int i = 0; i < 5; i++) { float n = clamp(floor(p.x / .4217), -8.0, 7.0); float3 c = p - float3((n + .5) * .4217, level[i], .12);\n"
            "      " + FOOT[kind] + " }\n")

# ---- the two posts that close the sides ----
def posts(kind):
    body = {
        "round": "ADD(cyl(c - float3(0, 1.15, 0), .085, 2.05, .02), 7) for (int k = 0; k < 4; k++) ADD(cyl(c - float3(0, -.55 + 1.12 * float(k), 0), .108, .035, .012), 4)",
        "bamboo": "for (int a = -1; a <= 1; a += 2) { float y = c.y - .34 * floor(c.y / .34 + .5); float3 o = c - float3(.048 * float(a), 0, 0); ADD(max(length(o.xz) - .046 - .009 * (1.0 - smoothstep(.0, .030, abs(y))), abs(c.y - 1.15) - 2.05) * .9, 7) }",
        "bricks": "float n = clamp(floor((p.y + .78) / .095), 0.0, 40.0); float shift = fract(n * .5) > .25 ? .012 : -.012; ADD(box(p - float3(x + shift, -.735 + .095 * n, .16), float3(.100, .040, .17), .014), 7)",
        "stones": "float n = clamp(floor((p.y + .78) / .165), 0.0, 25.0); float w = .092 + .024 * h1(float3(n, float(s), 4.0)); ADD(box(p - float3(x, -.70 + .165 * n, .16), float3(w, .074, .17), .040) * .9, 7)",
        "beam": "ADD(box(c - float3(0, 1.15, 0), float3(.095, 2.05, .16), .02), 7) for (int k = 0; k < 4; k++) { float3 o = c - float3(0, -.55 + 1.12 * float(k), 0); ADD(box(o, float3(.108, .048, .172), .010), 4) ADD(ball(o - float3(0, 0, .18), .022), 4) }",
        "trunk": "float bend = .018 * sin(p.y * 4.0 + float(s)); ADD(max(length(float2(c.x - bend, c.z)) - .092 - .012 * sin(p.y * 13.0), abs(c.y - 1.15) - 2.05) * .7, 7)",
        "pipe": "ADD(cyl(c - float3(0, 1.15, 0), .062, 2.05, .01), 7) for (int k = 0; k < 6; k++) ADD(cyl(c - float3(0, -.62 + .70 * float(k), 0), .090, .040, .014), 4)",
    }[kind]
    return "for (int s = -1; s <= 1; s += 2) { float x = float(s) * 1.01; float3 c = p - float3(x, 0, .16); " + body + " }\n"

# ---- what stands on the shelves past a phone's edge; `o` is the middle of the foot, `k` a number of its own, `tone` 11..14 ----
GOODS = {
    "jars": "float t = .066 + .036 * h1(k); float3 c = o - float3(0, t, 0); ADD(cyl(c, .072, t, .030), tone) ADD(cyl(c - float3(0, t + .014, 0), .052, .018, .008), 4)",
    "bottles": "float t = .060 + .030 * h1(k); float3 c = o - float3(0, t, 0); ADD(cyl(c, .052, t, .030), tone) ADD(cyl(c - float3(0, t + .040, 0), .018, .046, .006), tone) ADD(ball(c - float3(0, t + .095, 0), .022), 9)",
    "balls": "float r = .060 + .034 * h1(k); float3 c = o - float3(0, r, 0); ADD(ball(c, r), tone) ADD(ringy(float3(c.x, c.z, c.y), r, .006), 21)",
    "boxes": "float t = .050 + .040 * h1(k); float3 c = o - float3(0, t, 0); ADD(box(c, float3(.090, t, .085), .012), tone) ADD(box(c, float3(.018, t + .003, .088), .004), 21) if (h1(k + 2.0) > .5) ADD(box(c - float3(0, t + .040, 0), float3(.060, .040, .060), .010), 11 + (tone + 1) % 4)",
    "discs": "float3 c = o - float3(0, .112, 0); ADD(max(length(c.xy) - .108, abs(c.z + .02 * h1(k)) - .014), 9) ADD(max(length(c.xy) - .040, abs(c.z) - .030), tone)",
    "books": "for (int b = 0; b < 4; b++) { float t = .085 + .050 * h1(k + float(b)); float3 c = o - float3(-.078 + .052 * float(b), t, 0); int shade = 11 + (tone + b) % 4; ADD(box(c, float3(.022, t, .085), .010), shade) ADD(box(c - float3(0, t * .55, .002), float3(.023, .008, .087), .003), 4) }",
    "crystals": "for (int b = -1; b <= 1; b++) { float t = .055 + .070 * h1(k + float(b) + 1.0); float2 q = rot(float2(o.x - .055 * float(b), o.y - t), -.28 * float(b)); float3 c = float3(q.x, q.y, o.z); ADD(max(max(abs(c.x) * .866 + abs(c.z) * .5, abs(c.z)) - .026, abs(c.y) + abs(c.x) * .9 - t), tone) }",
    "pots": "float t = .048 + .030 * h1(k); float3 c = o - float3(0, t, 0); ADD(cyl(c, .060 + .16 * clamp(c.y, -t, t), t, .010) * .9, 8) ADD(cyl(c - float3(0, t, 0), .082, .015, .006), 8) ADD(egg(c - float3(0, t + .055, 0), float3(.074, .058, .060)), 15) ADD(ball(c - float3(.022, t + .100, .034), .024), tone)",
    "cups": "float3 c = o - float3(0, .050, 0); ADD(max(cyl(c, .062, .050, .020), -cyl(c - float3(0, .030, 0), .050, .045, .01)), tone) ADD(ringy(float3(c.x - .068, c.z, c.y), .026, .009), tone) ADD(cyl(c + float3(0, .052, 0), .085, .006, .003), 21)",
    "toys": "float3 c = o - float3(0, .065, 0); if (h1(k) > .5) { ADD(ball(c, .065), tone) ADD(ball(c - float3(0, .095, 0), .045), 11 + (tone + 1) % 4) ADD(cyl(c - float3(0, .145, 0), .030, .018, .006), 4) } else { ADD(box(c, float3(.062, .065, .062), .012), tone) ADD(ball(c - float3(0, 0, .066), .028), 21) }",
}

def goods(kind):
    return ("for (int i = 0; i < 5; i++) for (int s = -1; s <= 1; s += 2) for (int j = 0; j < 8; j++) { float3 k = float3(float(i), float(j), float(s));\n"
            "      float3 o = p - float3(float(s) * (1.33 + .29 * float(j)), level[i], .13); int tone = 11 + (i + j + s + 1) % 4; " + GOODS[kind] + " }\n")

# ---- the roof line ----
TOPS = {
    "tiles": "for (int r = 0; r < 3; r++) { float y = 3.32 - .105 * float(r); float z = .50 + .055 * float(r); float x = p.x + (r % 2 == 0 ? 0.0 : .085); x = x - .17 * floor(x / .17 + .5); float2 q = float2(x, p.y - y); ADD(push(min(box2(q - float2(0, .06), float2(.078, .06), .012), length(q) - .078), p.z - z, .028, .016), 20) }",
    "awning": "ADD(box(p - float3(0, 3.36, .22), float3(4.0, .12, .30), .03), 6) { float n = floor(p.x / .16 + .5); float2 q = float2(p.x - .16 * n, p.y - 3.17); float flap = min(box2(q - float2(0, .055), float2(.076, .055), .006), length(q) - .076); ADD(push(flap, p.z - .56, .022, .010) * .9, fract(n * .5) > .25 ? 22.0 : 20.0) }",
    "flags": "ADD(box(p - float3(0, 3.33, .22), float3(4.0, .14, .30), .04), 6) for (int i = -12; i <= 12; i++) { float x = .155 * float(i); float x1 = x + .155; float y = 3.17 - .10 * abs(sin(x * 2.6)); float y1 = 3.17 - .10 * abs(sin(x1 * 2.6)); ADD(rod(p, float3(x, y, .56), float3(x1, y1, .56), .008), 21) float3 c = p - float3(x + .077, (y + y1) * .5 - .005, .56); ADD(push(max(max(abs(c.x) * .90 + (-c.y - .14) * .44, c.y), -c.y - .14), c.z, .008, .004), 11 + (i + 40) % 4) }",
    "icicles": "ADD(box(p - float3(0, 3.33, .22), float3(4.0, .13, .32), .06), 6) for (int i = -14; i <= 14; i++) { float3 k = float3(float(i), 2.0, 7.0); float x = .125 * float(i) + .04 * h1(k); float t = .07 + .15 * h1(k + 1.0); ADD(egg(p - float3(x, 3.22, .54), float3(.085, .050, .060)), 21) float3 c = p - float3(x, 3.20 - t * .5, .54); ADD(max(length(c.xz) - .030 * clamp((c.y + t * .5) / t, 0.0, 1.0) - .004, abs(c.y) - t * .5) * .8, 20) }",
    "lanterns": "ADD(box(p - float3(0, 3.36, .22), float3(4.0, .12, .30), .03), 6) for (int i = -5; i <= 5; i++) { if (i >= -1 && i <= 1) continue; float x = .34 * float(i); float y = 2.98 + .09 * float((i + 10) % 2); float3 c = p - float3(x, y, .52); ADD(rod(c, float3(0, .08, 0), float3(0, .30, 0), .006), 4) ADD(egg(c, float3(.092, .078, .085)), (i + 10) % 2 == 0 ? 22.0 : 20.0) ADD(cyl(c - float3(0, .078, 0), .038, .012, .004), 4) ADD(cyl(c + float3(0, .078, 0), .038, .012, .004), 4) ADD(rod(c, float3(0, -.09, 0), float3(0, -.17, 0), .009), 4) }",
    "vines": "ADD(box(p - float3(0, 3.36, .22), float3(4.0, .12, .30), .03), 6) for (int v = 0; v < 6; v++) { float x0 = v < 3 ? -.94 + .15 * float(v) : .64 + .15 * float(v - 3); int many = 5 + (v * 5) % 7; for (int i = 0; i < many; i++) { float t = float(i); float y = 3.20 - .082 * t; float x = x0 + .040 * sin(t * .9 + float(v)); float side = i % 2 == 0 ? 1.0 : -1.0; ADD(rod(p, float3(x, y + .082, .56), float3(x0 + .040 * sin((t + 1.0) * .9 + float(v)), y, .56), .009), 16) float2 q = rot(float2(p.x - x - side * .050, p.y - y), side * .5); ADD(egg(float3(q.x, q.y, p.z - .57), float3(.058, .032, .020)), i % 3 == 0 ? 15.0 : 16.0) } }",
    "pipes": "ADD(rod(p, float3(-3.0, 3.26, .45), float3(3.0, 3.26, .45), .065), 4) ADD(rod(p, float3(-3.0, 3.10, .35), float3(3.0, 3.10, .35), .032), 6) for (int i = -8; i <= 8; i++) { float x = .42 * float(i); float3 c = p - float3(x, 3.26, .45); ADD(max(length(c.yz) - .085, abs(c.x) - .030), 7) if (i % 2 != 0) { ADD(rod(c, float3(0, -.05, .06), float3(0, -.19, .08), .012), 4) ADD(ball(c - float3(0, -.22, .08), .034), 19) } }",
    "beads": "ADD(box(p - float3(0, 3.34, .22), float3(4.0, .13, .30), .04), 6) for (int i = -13; i <= 13; i++) { float x = .135 * float(i); int many = abs(i) < 5 ? 1 : 3 + (i + 20) % 4; for (int j = 0; j < many; j++) ADD(ball(p - float3(x, 3.17 - .066 * float(j), .54), j == many - 1 ? .034 : .022), 11 + (i + j + 40) % 4) }",
}

# ---- things on the floor; each at its own x. They are written around c ----
def at(x, y, z, body):
    return "{ float3 c = p - float3(%.3f, %.3f, %.3f); %s }\n" % (x, y, z, body)

def barrel(x, ident=10): return at(x, -.61, .42, "ADD(max(length(c.xz) - (.150 - .9 * c.y * c.y), abs(c.y) - .17) * .8, %d) for (int k = -1; k <= 1; k += 2) ADD(length(float2(length(c.xz) - .139, c.y - .11 * float(k))) - .016, 4)" % ident)
def crate(x, ident=5): return at(x, -.655, .42, "ADD(box(c, float3(.170, .125, .140), .012), %d) for (int k = -1; k <= 1; k += 2) ADD(box(c - float3(0, .065 * float(k), .142), float3(.176, .022, .008), .004), 6) ADD(egg(c - float3(-.06, .145, 0), float3(.058, .058, .058)), 11) ADD(egg(c - float3(.05, .140, .03), float3(.055, .055, .055)), 13)" % ident)
def pot(x, z=.55): return at(x, -.70, z, "ADD(cyl(c, .080 + .2 * clamp(c.y, -.08, .08), .080, .012) * .9, 8) ADD(cyl(c - float3(0, .082, 0), .108, .018, .008), 8) for (int k = 0; k < 7; k++) { float a = -1.3 + .43 * float(k); float2 q = rot(float2(c.x, c.y - .09), a); ADD(egg(float3(q.x, q.y - .10, c.z - .012 * float(k % 3)), float3(.032, .105, .016)), k % 2 == 0 ? 15.0 : 16.0) }")
def stack(x, a=11, b=13, c_=12): return at(x, -.745, .52, "for (int i = 0; i < 3; i++) { float3 o = c - float3(.02 * float(i %% 2), .068 * float(i), 0); int shade = i == 0 ? %d : (i == 1 ? %d : %d); ADD(box(o, float3(.150 - .020 * float(i), .030, .100), .012), shade) ADD(box(o - float3(0, 0, .098), float3(.135 - .020 * float(i), .017, .006), .002), 21) }" % (a, b, c_))
def lantern(x, z=.60): return at(x, -.66, z, "ADD(cyl(c, .055, .080, .030), 19) ADD(cyl(c + float3(0, .100, 0), .085, .022, .008), 4) ADD(cyl(c - float3(0, .100, 0), .075, .022, .010), 4) ADD(ringy(float3(c.x, c.y - .155, c.z).xzy, .040, .009), 4) for (int k = 0; k < 4; k++) { float a = 1.5708 * float(k) + .78; ADD(rod(c, float3(.068 * cos(a), -.09, .068 * sin(a)), float3(.068 * cos(a), .09, .068 * sin(a)), .008), 4) }")
def ball_(x, r, ident, z=.64): return at(x, -.78 + r, z, "ADD(ball(c, %.3f), %d) ADD(ringy(c, %.3f, .008), 21)" % (r, ident, r))
def cones(x, ident=11): return at(x, -.78, .60, "for (int i = 0; i < 3; i++) { float3 o = c - float3(.115 * float(i), 0, .03 * float(i %% 2)); float t = i == 1 ? .26 : .18; ADD(max(length(o.xz) - .060 * clamp(1.0 - o.y / t, 0.0, 1.0), max(-o.y, o.y - t)) * .8, %d + i %% 3) ADD(ball(o - float3(0, t + .006, 0), .018), 21) }" % ident)
def mug(x, ident=12, z=.70): return at(x, -.705, z, "ADD(max(cyl(c, .066, .072, .022), -cyl(c - float3(0, .040, 0), .052, .060, .01)), %d) ADD(ringy(float3(c.x - .072, c.z, c.y), .034, .011), %d) ADD(cyl(c - float3(0, .040, 0), .052, .006, .002), 6)" % (ident, ident))
def stool(x, ident=12): return at(x, -.66, .46, "ADD(cyl(c - float3(0, .065, 0), .160, .028, .016), %d) for (int i = -1; i <= 1; i++) ADD(rod(c, float3(.085 * float(i), .05, .03), float3(.125 * float(i), -.115, .06), .020), 6) ADD(egg(c - float3(0, .135, 0), float3(.130, .050, .100)), 23)" % ident)

# ---- the sky in the window. c is from its middle; what moves the eye stays above the time or below the date ----
SKIES = {
    "clouds": ("float d = 1.0; float2 c0[6] = {{-.27, .26}, {-.19, .29}, {-.11, .255}, {.17, -.30}, {.25, -.265}, {.33, -.305}}; for (int k = 0; k < 6; k++) d = min(d, length(c - c0[k]) - (k % 3 == 1 ? .080 : .058)); if (d < 0.0) m = shine(lin(0xF4F8FC) * 1.4);", "stars"),
    "hills": ("if (c.y < -.27 + .07 * sin(c.x * 7.0)) m = shine(lin(0x4F8A5A) * 1.2); if (c.y < -.36 + .05 * sin(c.x * 11.0 + 2.0)) m = shine(lin(0x2F6440) * 1.2);", "hills"),
    "city": ("float n = floor(c.x / .11 + .5); if (c.y < -.33 + .11 * h1(float3(n, 8.0, 1.0))) m = shine(lin(0x23486E) * 1.2);", "city"),
    "snow": ("float2 cell = floor(c * 14.0); if (abs(c.y - .04) > .24 && h1(float3(cell.x, cell.y, 9.0)) > .86 && length(c * 14.0 - cell - .5) < .16) m = shine(lin(0xFFFFFF) * 1.4);", "snow"),
    "bubbles": ("float2 cell = floor(c * 9.0); if (abs(c.x) > .30 && h1(float3(cell.x, cell.y, 9.0)) > .70 && abs(length(c * 9.0 - cell - .5) - .24) < .06) m = shine(lin(0xBDEBF0) * 1.4);", "bubbles"),
    "space": ("float2 cell = floor(c * 14.0); if (h1(float3(cell.x, cell.y, 6.0)) > .86 && length(c * 14.0 - cell - .5) < .09) m = shine(lin(0xFFF2D0) * 1.5); float pl = length(c - float2(.27, .27)) - .085; if (pl < 0.0) m = shine(mix(lin(0xE08A4A), lin(0x8A3E6A), clamp((c.x - .20) * 6.0, 0.0, 1.0)) * 1.2);", "space"),
    "plain": ("", "stars"),
}

def sky(day, night, decor):
    code, kind = SKIES[decor]
    s = "{ float2 c = p.xy - float2(0, 2.50); float up = clamp(c.y + .5, 0.0, 1.0);\n      if (L == 1) { m = shine(mix(lin(0x%06X), lin(0x%06X), up) * 1.5); %s }\n" % (*day, code)
    s += "      else { m = paint(p, mix(lin(0x%06X), lin(0x%06X), up)); float2 cell = floor(p.xy * 13.0); float2 pt = float2(h1(float3(cell.x, cell.y, 3.0)), h1(float3(cell.x, cell.y, 4.0))) * .7 + .15; if (h1(float3(cell.x, cell.y, 6.0)) > .83 && length(p.xy * 13.0 - cell - pt) < .06 + .07 * h1(float3(cell.x, cell.y, 5.0))) m.glow = float3(.9, .85, .7);\n" % night
    s += {"hills": "        if (c.y < -.27 + .07 * sin(c.x * 7.0)) m = paint(p, lin(0x16301F));", "city": "        float n = floor(c.x / .11 + .5); if (c.y < -.33 + .11 * h1(float3(n, 8.0, 1.0))) { m = paint(p, lin(0x0A1020)); float2 w = floor(c * 40.0); if (h1(float3(w.x, w.y, 2.0)) > .80) m.glow = float3(.9, .65, .25); }",
          "space": "        float pl = length(c - float2(.27, .27)) - .085; if (pl < 0.0) m = shine(lin(0xC07040));", "bubbles": "        m.glow *= .25;"}.get(kind, "        if (length(c - float2(.29, .26)) < .058) m = shine(lin(0xFFF0C8) * 1.4);")
    return s + " } }"

# ---- walls and floors ----
def wall(kind, a, b=0):
    a = "lin(0x%06X)" % a
    return {"planks": "{ float g = fract(p.x / .21 + .5); m = paint(p, %s * (.92 + .16 * h1(float3(floor(p.x / .21 + .5), 1.0, 1.0)))); if (g < .035 || g > .965) m.col *= .6; }" % a,
            "boards": "{ float g = fract(p.y / .19); m = paint(p, %s * (.93 + .14 * h1(float3(floor(p.y / .19), 2.0, 1.0)))); if (g < .045) m.col *= .62; }" % a,
            "tiles": "{ float2 g = float2(fract(p.x / .17), fract(p.y / .17)); m = plaster(p, %s * (.90 + .20 * h1(float3(floor(p.x / .17), floor(p.y / .17), 1.0))), .2); if (g.x < .040 || g.y < .040) m.col = lin(0x%06X) * .7; }" % (a, b),
            "bricks": "{ float row = floor(p.y / .115); float x = p.x / .25 + (fract(row * .5) > .25 ? .5 : 0.0); float2 g = float2(fract(x), fract(p.y / .115)); m = plaster(p, %s * (.86 + .28 * h1(float3(floor(x), row, 1.0))), .5); if (g.x < .045 || g.y < .10) m.col = lin(0x%06X) * .75; }" % (a, b),
            "plaster": "m = plaster(p, %s, .7);" % a,
            "stripes": "{ m = paint(p, %s); if (fract(p.x / .26) > .5) m.col = lin(0x%06X); }" % (a, b),
            "dots": "{ m = paint(p, %s); float row = floor(p.y / .16); float x = p.x / .16 + (fract(row * .5) > .25 ? .5 : 0.0); if (length(float2(fract(x) - .5, fract(p.y / .16) - .5)) < .16) m.col = lin(0x%06X); }" % (a, b)}[kind]

def floor(a, b):
    return "m = boards(p, lin(0x%06X), lin(0x%06X), .20);" % (a, b)

def checks(a, b):
    return "{ float2 g = floor(p.xz / .16); m = plaster(p, fract((g.x + g.y) * .5) > .25 ? lin(0x%06X) : lin(0x%06X), .2); }" % (a, b)

BASE = {4: "gilt(p, lin(0xB98A3A))", 5: "wood(p, lin(0x5A2F17), lin(0x8A5029))", 6: "wood(p, lin(0x2E170C), lin(0x472613))", 7: "wood(p, lin(0x4A2614), lin(0x74401F))",
        8: "plaster(p, lin(0xB5603A), .6)", 9: "lacquer(lin(0x241C28), .35)", 10: "wood(p, lin(0x4A2614), lin(0x74401F))",
        11: "lacquer(lin(0xC4472F), .25)", 12: "lacquer(lin(0x2E8C88), .3)", 13: "lacquer(lin(0xE0AC3C), .25)", 14: "lacquer(lin(0x7A62A8), .25)",
        15: "lacquer(lin(0x8CCB52), .2)", 16: "lacquer(lin(0x3F8F3C), .2)", 20: "lacquer(lin(0xB4432C), .3)", 21: "lacquer(lin(0xEDE3CF), .05)", 22: "lacquer(lin(0xB8362E), .2)", 23: "cloth(p, lin(0xC24B55))"}

def paint_(c, coat=.25): return "lacquer(lin(0x%06X), %s)" % (c, coat)
def woody(a, b): return "wood(p, lin(0x%06X), lin(0x%06X))" % (a, b)

def build(ident, wall_, floor_, day, night, decor, window, post, good, top, things, colors=None, glow=.55, foot=None):
    """glow: where along the floor the small night light stands."""
    d = WINDOWS[window]
    shape = ("\n    ADD(p.z, 1)\n    ADD(p.y + .78, 2)\n    { float2 c = p.xy - float2(0, 2.50); float w = %s; ADD(push(w, p.z, .030, .015), 3) ADD(push(abs(w - .045) - .055, p.z - .02, .060, .022), 4) }\n" % d
             + (footing(foot) + (posts(post) if foot == "none" else "") if foot else PLANKS + posts(post) + goods(good)) + "    " + TOPS[top] + "\n" + "".join(things))
    mats = {**BASE, **(colors or {})}
    look = "\n    if (id < 1.5) %s\n    else if (id < 2.5) %s\n    else if (id < 3.5) %s\n" % (wall_, floor_, sky(day, night, decor))
    for i in [x for x in sorted(mats) if x != 19]:
        look += "    else if (id < %d.5) m = %s;\n" % (i, mats[i]) if i < 19 else ""
    look += "    else if (id < 19.5) { m = shine(lin(0xFFD27A)); m.glow = float3(1.6, 1.05, .45); }\n"
    for i in [x for x in sorted(mats) if x > 19]:
        look += "    else if (id < %d.5) m = %s;\n" % (i, mats[i])
    look += "    else m = lacquer(lin(0xEDE3CF), .1);\n    "
    room(ident, **K, shape=shape, look=look, lamp=LAMPS + [((glow, -.50, .85), .10, (.60, .40, .20))], lights=lights(((glow, -.48, .82), .05, (6.0, 3.0, 1.0))))
