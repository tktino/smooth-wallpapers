"""Real things with material and light, one scene each. A trial of a new look for the drawings for single apps.
A thing: (shape, look of its own ids from 40 on)."""

STUFF = """
static float3 room(float3 n, float much) { float y = 2 * n.z * n.y; float up = smoothstep(.10, .75, y), low = smoothstep(-.05, -.60, y); return float3(.93, .96, 1.0) * much * (.10 + .95 * up + .28 * low); }
static float grain(float3 p) { float3 k = cells(p * 46 + .35 * noise(p * 9)); return smoothstep(.02, .30, k.y - k.x); }
// about the distance to an ellipse with half axes r
static float oval(float2 p, float2 r) { return (length(p / r) - 1) * min(r.x, r.y); }
static Look stuff(float id, float3 p, float3 n) { Look m; int k = int(id + .5);
    if (k == 10) { m.col = lin(0x1F6F5C); m.coat = 1; m.coatrough = .05; m.glow = lin(0x1F6F5C) * .05; }                               // green enamel
    else if (k == 11) { float g = grain(p); m.col = lin(0xB0692F) * (.82 + .24 * g); m.coat = .30; m.coatrough = .36; m.rough = .8; }    // tan leather
    else if (k == 12) { m = steel(lin(0xD8DBE0), .22); m.glow = room(n, .50); }                                                          // steel
    else if (k == 13) { m.col = float3(.020, .019, .020) * (.8 + .4 * grain(p * 2)); m.rough = .9; }                                     // cloth over the driver
    else if (k == 14) { m.col = lin(0xE9D2AE); m.rough = .8; }                                                                           // thread
    return m; }
"""

THINGS = {
    # Over-ear headphones: two cups, each held on both sides by a steel fork, a steel band with a padded leather top
    "music": ("""
    float3 s = float3(abs(p.x), p.y, p.z); float3 c = s - float3(.70, -.42, 0);
    // the shell: one rounded body, fuller on the outside
    { float d = push(oval(c.zy, float2(.31, .41)), c.x - .01, .10, .085); ADD(smin(d, egg(c - float3(.075, 0, 0), float3(.11, .34, .255)), .05) * .9, 10) }
    ADD(length(float2(oval(c.zy, float2(.262, .355)), c.x - .122)) * .9 - .012, 12)
    ADD(egg(c - float3(.165, 0, 0), float3(.04, .13, .095)), 12)
    // the cushion, a soft leather ring on the inner side, and the cloth inside it
    ADD((length(float2(oval(c.zy, float2(.215, .31)), (c.x + .155) * 1.15)) - .097) * .85, 11)
    ADD(push(oval(c.zy, float2(.16, .25)), c.x + .11, .03, .01), 13)
    // the fork: a half ring round the shell, a pivot at the front and one at the back
    ADD(max((length(float2(oval(c.zy, float2(.355, .47)), c.x)) - .036) * .85, -c.y), 12)
    { float3 q = float3(c.x, c.y, abs(c.z) - .345); ADD(push(length(q.xy) - .070, q.z, .045, .022), 12) ADD(push(length(q.xy) - .028, q.z - .048, .010, .006), 10) }
    ADD(box(s - float3(.70, .085, 0), float3(.040, .085, .055), .03), 12)
    // the band
    float e = oval(p.xy - float2(0, .09), float2(.70, .80));
    ADD(max(push(abs(e) - .024, p.z, .075, .016), .09 - p.y) * .9, 12)
    { float cut = .46 - p.y; float pad = length(float2(e, p.z * .72)) - .093; ADD(-smin(-pad, cut, .09) * .85, 11)
      ADD(max(length(float2(e + .001, abs(p.z) - .083)) - .105, max(.53 - p.y, abs(abs(p.z) - .060) - .006)) * .8, 14) }
    ADD(box(float3(s.x - .575, s.y - .535, s.z), float3(.075, .075, .105), .055), 12)
""", ""),
}
