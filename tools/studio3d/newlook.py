"""Real things with material and light, one scene each. A trial of a new look for the drawings for single apps.
A thing: (shape, look of its own ids from 40 on)."""

STUFF = """
static float3 room(float3 n, float much) { float y = 2 * n.z * n.y; float up = smoothstep(.10, .75, y), low = smoothstep(-.05, -.60, y); return float3(.93, .96, 1.0) * much * (.10 + .95 * up + .28 * low); }
static float grain(float3 p) { float3 k = cells(p * 46 + .35 * noise(p * 9)); return smoothstep(.02, .30, k.y - k.x); }
// about the distance to an ellipse with half axes r
static float oval(float2 p, float2 r) { return (length(p / r) - 1) * min(r.x, r.y); }
static Look stuff(float id, float3 p, float3 n) { Look m; int k = int(id + .5);
    float3 r = 2 * n.z * n - float3(0, 0, 1);                                                                                             // where a mirror looks
    if (k == 10) { m.col = lin(0x083A2E); m.coat = 1; m.coatrough = .02;                                                                  // deep green enamel, one window in it
        m.glow = float3(.62, .68, .72) * smoothstep(.035, -.015, box2(rot(r.xy - float2(-.46, .50), .5), float2(.11, .20), .05)); }
    else if (k == 11) { m.col = lin(0x50290F) * (.97 + .05 * noise(p * 14)); m.coat = .55; m.coatrough = .30; m.rough = .65; }            // smooth tan leather
    else if (k == 12) { m = steel(lin(0x8C919C), .07);                                                                                     // steel: bright sky, dark band, pale floor
        float sky = smoothstep(.30, .42, r.y) * (1 - .55 * smoothstep(.70, .95, r.y)); float side = smoothstep(.06, .0, abs(r.x + .62) - .08) + .7 * smoothstep(.05, .0, abs(r.x - .70) - .05);
        m.glow = float3(.92, .95, 1.0) * (.52 * sky + .40 * side + .12 * smoothstep(-.35, -.75, r.y)); }
    else if (k == 13) { float3 g = cells(p * 70); m.col = float3(.030, .026, .025) * (.55 + .9 * smoothstep(.0, .35, g.y - g.x)); m.rough = .95; }   // woven cloth
    else if (k == 14) { m.col = lin(0x6E4526); m.rough = .8; }                                                                            // thread
    else if (k == 15) { m.col = lin(0x34150A); m.coat = .4; m.coatrough = .34; m.rough = .7; }                                            // piping of the seam
    return m; }
"""

THINGS = {
    # Over-ear headphones: two cups, each held on both sides by a steel fork, a steel band with a padded leather top
    "music": ("""
    float3 s = float3(abs(p.x), p.y, p.z); float K = 1.17; float3 c = (s - float3(.66, -.40, 0)) / K;
    // the shell: one rounded body, fuller on the outside
    { float d = push(oval(c.zy, float2(.31, .41)), c.x - .01, .10, .085); ADD(smin(d, egg(c - float3(.075, 0, 0), float3(.11, .34, .255)), .05) * .9 * K, 10) }
    ADD((length(float2(oval(c.zy, float2(.262, .355)), c.x - .122)) * .9 - .017) * K, 12)
    ADD(egg(c - float3(.165, 0, 0), float3(.042, .135, .10)) * K, 12)
    // the cushion: full and soft, pressed flat where it lies on the cup, a seam round its edge, cloth in the hole
    { float e = oval(c.zy, float2(.215, .31)); float pad = (length(float2(e, (c.x + .14) * 1.05)) - .105) * .85; ADD(both(pad, c.x + .085, .03) * K, 11)
      ADD((length(float2(e - .098, c.x + .155)) - .011) * K, 15) ADD((length(float2(e - .045, c.x + .236)) - .007) * K, 15) }
    ADD(push(oval(c.zy, float2(.135, .23)), c.x + .15, .025, .01) * K, 13)
    // the fork: a half ring round the shell, a pivot at the front and one at the back
    ADD(max((length(float2(oval(c.zy, float2(.355, .47)), c.x)) - .050) * .85, -c.y) * K, 12)
    { float3 q = float3(c.x, c.y, abs(c.z) - .350); ADD(push(length(q.xy) - .082, q.z, .055, .025) * K, 12) ADD(push(length(q.xy) - .032, q.z - .060, .010, .006) * K, 10) }
    ADD(box(s - float3(.66, .13, 0), float3(.055, .095, .075), .04), 12)
    // the band
    float e = oval(p.xy - float2(0, .11), float2(.66, .78));
    ADD(max(push(abs(e) - .033, p.z, .095, .022), .11 - p.y) * .9, 12)
    { float an = atan2(p.x, p.y - .11); float crease = .003 * pow(max(sin(an * 30), 0.0), 10.0) * smoothstep(.45, .62, abs(an));
      float cut = .47 - p.y; float pad = length(float2(e, p.z * .70)) - .102 + crease; ADD(both(pad, cut, .09) * .8, 11)
      // short single stitches
      ADD(both(both(pad - .004, abs(abs(p.z) - .098) - .006, .004), max(.55 - p.y, (abs(fract(an * 15) - .5) - .30) * .05), .004) * .7, 14) }
    ADD(box(float3(s.x - .535, s.y - .545, s.z), float3(.060, .09, .092), .05), 12)
""", ""),
}
