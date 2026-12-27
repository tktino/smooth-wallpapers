"""Night glass: blown bodies one can see through, in deep blue, violet and teal, and one small warm lamp in each thing.
The bodies are hollow. The tracer bends the light in their walls, so what stands behind shows through them, and the wallpaper too.
A thing: (shape, where its lamp is, how far the lamp reaches, {id: (kind, color)}). Kinds: glass (its color is what gets through both walls), lamp, ice, ink."""
HEAD = """
#define WALL .055
static float blown(float d, float t = WALL) { return max(d, -(d + t)); }
static Look clear_(uint c, float3 p, float3 n, float3 lamp, float reach, uint warm) { Look m; m.glass = 1; float3 k = lin(c); m.tint = pow(max(k, float3(.05, .03, .004)), float3(1 / (2.6 * WALL))); m.col = .5;
    float e = pow(1 - clamp(n.z, 0.0, 1.0), 2.2); float3 l = p - lamp; float near = exp(-dot(l, l) / (reach * reach));
    float3 h = normalize(float3(-.42, .66, .62)); float s = smoothstep(.90, 1.0, dot(n, h));
    m.glow = k * (.05 + 1.25 * e) + lin(warm) * near * (.13 + .75 * e) + float3(.80, .88, 1.0) * .42 * s; return m; }
static Look bulb(uint c, float3 n) { Look m; m.col = 0; float z = clamp(dot(n, normalize(float3(-.25, .35, .9))), 0.0, 1.0); m.glow = lin(c) * (.70 + 1.7 * z * z) + float3(1.0, .85, .55) * 1.3 * pow(z, 5.0); return m; }
static Look frost(uint c) { Look m; m.col = lin(c); m.rough = .9; m.glow = lin(c) * .42; return m; }
static Look ink(uint c) { Look m; m.col = lin(c); m.coat = .4; m.coatrough = .3; return m; }
"""
WARM = 0xFFB040
BLUE, VIOLET, TEAL, ICE = 0x2C50E6, 0x7436EA, 0x109CB0, 0xE4ECFF
GLASS = {
    "Messages": ("""
    { float3 q = p - float3(.24, .30, -.32); float d = box2(q.xy, float2(.74, .50), .30); d = smin(d, tri2(q.xy, float2(.30, -.35), float2(.62, -.35), float2(.66, -.70)) - .05, .10); ADD(blown(push(d, q.z, .20, .16)), 11) }
    { float3 q = p - float3(-.20, -.16, .20); float d = box2(q.xy, float2(.80, .54), .32); d = smin(d, tri2(q.xy, float2(-.58, -.38), float2(-.18, -.38), float2(-.60, -.80)) - .05, .10); ADD(blown(push(d, q.z, .24, .19)), 10)
      ADD(egg(float3(abs(q.x + .21) - .21, q.y, q.z - .24), float3(.125, .125, .09)), 12) ADD(egg(float3(q.x - .42, q.y, q.z - .23), float3(.15, .15, .12)), 13) }
""", (.22, -.16, .20), .52, {10: ("glass", BLUE), 11: ("glass", TEAL), 12: ("ice", ICE), 13: ("lamp", WARM)}),
    "Camera": ("""
    { float body = push(box2(p.xy + float2(0, .10), float2(1.0, .66), .26), p.z, .32, .19), top = push(box2(p.xy - float2(0, .58), float2(.40, .22), .14), p.z, .24, .13); ADD(blown(smin(body, top, .16)), 10) }
    ADD(push(box2(p.xy - float2(-.70, .64), float2(.15, .08), .06), p.z, .13, .07), 12)
    { float3 q = p - float3(0, -.12, .42); ADD(hoop(q, .47, .105), 11) ADD(egg(q + float3(0, 0, .10), float3(.31, .31, .20)), 13) }
    ADD(egg(p - float3(.74, .30, .33), float3(.10, .10, .06)), 12)
""", (0, -.12, .32), .62, {10: ("glass", BLUE), 11: ("glass", VIOLET), 12: ("ice", ICE), 13: ("lamp", WARM)}),
    "Weather": ("""
    { float3 q = p - float3(.34, .34, -.26); ADD(length(q) - .40, 13) float a = atan2(q.y, q.x), k = 6.28319 / 9; float w = round(a / k); a = a - k * w; float r = length(q.xy); float3 c = float3(r * cos(a), r * sin(a), q.z); if (w > -1.5 && w < 4.5) ADD(rod(c, float3(.60, 0, 0), float3(.73, 0, 0), .085), 14) else ADD(length(c - float3(.28, 0, 0)) - .05, 13) }
    { float3 q = p - float3(-.12, -.34, .24); float z = q.z * 1.15; float d = length(float3(q.x + .52, q.y + .06, z)) - .36; d = smin(d, length(float3(q.x + .04, q.y - .20, z)) - .50, .10); d = smin(d, length(float3(q.x - .54, q.y + .03, z)) - .40, .10);
      d = smin(d, box(float3(q.x, q.y + .22, z), float3(.86, .20, .30), .19), .08); ADD(blown(d) * .87, 10) }
""", (.34, .34, -.1), .62, {10: ("glass", BLUE), 13: ("lamp", WARM), 14: ("lamp", 0xFF8A30)}),
    "Clock": ("""
    float3 q = p - float3(0, -.08, 0);
    ADD(blown(disc(q, .84, .27, .20)), 10) ADD(disc(q - float3(0, 0, .25), .60, .07, .05), 13)
    { float3 b = float3(abs(q.x), q.y, q.z); float3 c = b - float3(.53, .70, 0); c = float3(rot(c.xy, -.64), c.z); float bell = max(length(float3(c.x, c.y * 1.1, c.z)) - .33, -c.y - .03); ADD(blown(smin(bell, bell + .02, .05) - .035), 11)
      ADD(rod(b, float3(.50, -.76, 0), float3(.66, -.96, 0), .12), 12) }
    ADD(rod(q, float3(0, 0, .345), float3(0, .40, .345), .06), 14) ADD(rod(q, float3(0, 0, .345), float3(.28, .16, .345), .06), 14)
""", (0, -.08, .05), .80, {10: ("glass", VIOLET), 11: ("glass", TEAL), 12: ("ice", 0x7FA0FF), 13: ("lamp", 0xFFD9A0), 14: ("ink", 0x1C1650)}),
}
# What gets out through the glass is the wallpaper: the picture is thin there. DENSE says how much of the glass itself stays.
DENSE = .84


def program(text):
    """The tracer, taught to leave the picture thin where one looks through glass only."""
    def sub(a, b):
        nonlocal text
        assert text.count(a) == 1, a
        text = text.replace(a, b)
    sub("float3 inside = 1;", "float3 inside = 1; float pa = 1; bool thru = true;")
    sub("float3 e = around(r.d, u); c += f * (b == 0 ? e : min(e, 12.0)); break; }",
        "float3 e = around(r.d, u); if (b > 0 && thru) { pa = 1 - (1 - %.3f) * min(1.0, max(f.x, max(f.y, f.z))); c += pa * f * e + (1 - pa) * around(float3(0, 0, -1), u); break; } c += f * (b == 0 ? e : min(e, 12.0)); break; }" % DENSE)
    # A lamp keeps its warm color behind blue glass, which would swallow it.
    sub("c += f * m.glow * min(", "float3 f_ = f; if (all(m.col == 0) && thru && b > 0) f_ = max(f, float3(.62f * max(f.x, max(f.y, f.z)))); c += f_ * m.glow * min(")
    sub("if (m.glass > 0) { float eta", "if (m.glass <= 0) thru = false; if (m.glass > 0) { float eta")
    sub("if (q.f() < F) { r = {p + n * .003, reflect(r.d, n)}; }", "if (q.f() < F) { if (b == 0) thru = false; r = {p + n * .003, reflect(r.d, n)}; }")
    sub("float4(a0, id0 >= 10 ? 1 : 0)", "float4(a0, id0 >= 10 ? pa : 0)")
    return text.replace("b < 9; b++", "b < 14; b++")


def look_of(lamp, reach, parts):
    at = "float3(%s)" % ", ".join(f"{v:.3f}" for v in lamp)
    how = {"glass": lambda c: f"clear_(0x{c:06X}, p, n, {at}, {reach}, 0x{WARM:06X})", "lamp": lambda c: f"bulb(0x{c:06X}, n)", "ice": lambda c: f"frost(0x{c:06X})", "ink": lambda c: f"ink(0x{c:06X})"}
    return " else ".join(f"if (id < {i}.5) m = {how[k](c)};" for i, (k, c) in sorted(parts.items()))
