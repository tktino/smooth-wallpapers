"""The new look, a third batch: real things with material and light, each for one app.
A thing: (shape, look of its own ids from 40 on)."""
from newten import STUFF as BASE

MORE = """
static Look more_(int k, float3 p, float3 n) { Look m = shiny(0x808080);
    if (k == 67) { m = glassy(float3(.10, .62, .22)); m.coatrough = .02; }                       // bottle glass
    else if (k == 68) { float3 g = cells(p * 24); m = dull(p, 0x9A6A32); m.col *= .65 + .7 * smoothstep(.0, .5, g.y - g.x); }   // cork
    else if (k == 69) m = shiny(0x0A1650, .08);                  // navy
    else if (k == 53) m = shiny(0x04383C, .08);                  // dark teal
    else if (k == 54) m = dull(p * 2, 0x1140A8);                 // blue ribbon
    else if (k == 55) m = shiny(0xD9CDB2, .12);                  // ivory porcelain
    else if (k == 56) m = shiny(0x0C2478, .10);                  // blue porcelain
    else if (k == 57) { m = steel(lin(0xC9CDD6), .07); m.glow = room(n, .34); }   // silver
    else if (k == 58) { m = shiny(0x02301C, .02); m.glow = lin(0x0A8A4A) * .06 + lin(0x7FE0A0) * .55 * smoothstep(.36, .24, p.y); }   // emerald shade, lit from inside
    else if (k == 59) { m = shiny(0x2E7FC8, .10); }              // sky blue
    else if (k == 60) { float f = fract((p.x + 1.2) / .30); m = shiny(0x241208, .10); bool hole = abs(abs(p.z) - .185) < .030 && fract(p.x / .10) < .55; bool frame = abs(p.z) < .130 && f > .10 && f < .90; if (frame) { float warm = fract(p.x / .60 + .35); m.col = lin(warm < .5 ? 0xC8641A : 0xE9C46A); m.glow = m.col * .30; } if (hole) { m.col = lin(0xE8E2D4); m.glow = float3(.25); } }   // film
    else if (k == 61) m = dull(p, 0x2C5E8C);                     // cover of the book
    else if (k == 62) { float a = step(.5, fract((p.x + p.y) * 9)), b = step(.5, fract((p.x - p.y) * 9)); m = dull(p * 3, 0x0E6C70); m.col = mix(m.col, lin(0xB7DCD6), .5 * abs(a - b)); }   // cloth swatch
    else if (k == 63) m = dull(p * 3, 0x5A2E96);                 // pressed petals
    else if (k == 64) m = dull(p * 3, 0x3E6A2A);                 // stem
    else if (k == 65) { float r = length(p - float3(0, -.16, 0)); float3 d = (p - float3(0, -.16, 0)) / max(r, .001); float lat = asin(clamp(d.y, -1.0, 1.0)); float row = floor(lat * 6.6); float col = floor(atan2(d.x, d.z) * max(3.0, floor(15 * cos((row + .5) / 6.6)))/ 3.14159);
        float c = h1(float3(col + 41, row + 17, 3)); float low = .30 + .70 * smoothstep(-.75, .35, d.y); m = steel(lin(c < .22 ? 0x2A2E38 : 0xC9CDD8) * low, .03); m.glow = (room(n, .16) + (c > .80 ? float3(.75, .77, .82) : (c > .72 ? float3(.55, .30, .10) : (c > .66 ? float3(.16, .20, .48) : float3(0))))) * low; }   // mirror tiles
    else if (k == 66) m = dull(p, 0x141418);                     // matte black
    return m; }
"""

STUFF = BASE.replace("static Look stuff(", MORE + "static Look stuff(", 1).replace("    m.glow += float3(.13, .17, .25)", "    else if (k >= 50) m = more_(k, p, n);\n    m.glow += float3(.13, .17, .25)", 1)

THINGS = {
    # A message in a bottle: thick green glass, a cork, a rolled paper inside
    "bottle": ("""
    float3 q = p; { float2 turn = rot(float2(q.x, q.y), .62); q = float3(turn.x, turn.y, q.z); } 
    { float round_ = length(q.yz); float body = both(round_ - .44, abs(q.x + .30) - .56, .16); float neck = both(round_ - .165, abs(q.x - .52) - .32, .03); float glass_ = smin(body, neck, .22);
      float inside = smin(both(round_ - .385, abs(q.x + .30) - .505, .13), both(round_ - .115, abs(q.x - .56) - .36, .02), .18); ADD(max(glass_, -inside) * .8, 67) }
    ADD(ringy(float3(q.y, q.x - .82, q.z), .175, .040), 67)
    ADD(both(length(q.yz) - .125 - .02 * (q.x - .9), abs(q.x - .93) - .13, .025), 68)
    { float3 s = q - float3(-.32, -.04, 0); { float2 turn = rot(float2(s.x, s.y), .08); s = float3(turn.x, turn.y, s.z); } ADD(both(length(s.yz) - .226, abs(s.x) - .47, .02), 10) ADD(both(length(s.yz) - .240, abs(s.x - .02) - .062, .012), 16) }
""", ""),
    # A hand megaphone, white enamel with dark teal
    "megaphone": ("""
    float3 q = p; { float2 a = rot(q.xz, .50); q = float3(a.x, q.y, a.y); }
    { float t = clamp((q.x + .52) / 1.20, 0.0, 1.0); float r = .17 + .42 * t * t * .5 + .42 * t * .5; float round_ = length(q.yz); ADD(both(abs(round_ - r) - .032, abs(q.x - .08) - .60, .012) * .8, 15)
      ADD(ringy(float3(q.y, q.x - .68, q.z), .59, .055) * .9, 53) ADD(ringy(float3(q.y, q.x - .26, q.z), .395, .030) * .9, 53) }
    ADD(both(length(q.yz) - .195, abs(q.x + .70) - .19, .05), 53) ADD(both(length(q.yz) - .10, abs(q.x + .94) - .08, .02), 14) ADD(ringy(float3(q.y, q.x + 1.02, q.z), .115, .032), 57)
    ADD(bar_(q, float3(-.42, -.16, 0), float3(-.56, -.72, 0), .085, .105), 53) ADD(bar_(q, float3(-.56, -.72, 0), float3(-.58, -.80, 0), .12, .12), 14)
    ADD(bar_(q, float3(-.34, -.28, 0), float3(-.36, -.46, 0), .035, .035), 57)
""", ""),
    # A shop counter bell, silver on a navy base
    "bell": ("""
    float3 q = p; { float2 a = rot(q.yz, .34); q = float3(q.x, a.x, a.y); }
    ADD(cyl(q - float3(0, -.58, 0), .94, .11, .07), 69) ADD(ringy(q - float3(0, -.47, 0), .84, .030), 57)
    { float3 s = q - float3(0, -.36, 0); ADD(both(egg(s, float3(.76, .66, .76)), -s.y, .02), 57) ADD(ringy(s, .755, .045), 57) }
    ADD(cyl(q - float3(0, .34, 0), .075, .10, .015), 57) ADD(both(egg(q - float3(0, .43, 0), float3(.21, .17, .21)), .43 - q.y, .02), 69) ADD(ringy(q - float3(0, .435, 0), .19, .026), 57)
""", ""),
    # An open scrapbook: a pressed flower, a cloth swatch, a ribbon
    "scrapbook": ("""
    float3 q = p; { float2 a = rot(q.yz, .14); q = float3(q.x, a.x, a.y); } float z = q.z - .16 * abs(q.x);
    ADD(push(box2(q.xy, float2(1.02, .74), .06), z + .085, .045, .02) * .9, 61)
    ADD(push(box2(float2(abs(q.x) - .485, q.y), float2(.465, .665), .035), z, .045, .015) * .9, 10)
    { float2 a = q.xy - float2(-.50, .16); float front = z - .060;
      ADD(push(line2(q.xy, float2(-.50, .14), float2(-.40, -.46)) - .016, front, .012, .006) * .9, 64)
      ADD(push(box2(rot(q.xy - float2(-.33, -.20), -.7), float2(.14, .050), .05), front, .012, .006) * .9, 64)
      for (int i = 0; i < 5; i++) { float t = 1.2566 * float(i) + .25; float2 c = a - .17 * float2(sin(t), cos(t)); ADD(push(length(c) - .125, front - .004 * float(i), .016, .008) * .9, 63) }
      ADD(egg(float3(a, front - .03), float3(.085, .085, .040)), 10) }
    { float2 c = rot(q.xy - float2(.50, .12), .16); float zig = .016 * abs(fract(c.x * 11) - .5) * 4 - .016; ADD(push(box2(c, float2(.29, .30 + zig), .005), z - .062, .016, .004) * .85, 62)
      ADD(push(box2(rot(c - float2(0, .31), -.10), float2(.14, .055), .01), z - .086, .006, .002) * .9, 35) }
    ADD(push(box2(q.xy - float2(.52, -.42), float2(.26, .012), .01), z - .050, .006, .003) * .9, 61) ADD(push(box2(q.xy - float2(.47, -.51), float2(.21, .012), .01), z - .050, .006, .003) * .9, 61)
    { float2 r = q.xy - float2(.015 + .02 * sin(q.y * 5), -.12); ADD(push(max(box2(r, float2(.075, .80), .01), .09 - abs(r.x) * 1.4 - (r.y + .80)), q.z - .085, .016, .006) * .8, 54) }
""", ""),
    # Two theatre masks, one glad and one sad, with ribbons
    "masks": ("""
    for (int i = 0; i < 2; i++) { float3 q = p - (i == 0 ? float3(-.36, .24, -.20) : float3(.34, -.18, .14)); 
      int clay = i == 0 ? 56 : 55;
      float wid = .50 * (.56 + .44 * smoothstep(-.62, .22, q.y)); float d2 = (length(float2(q.x / wid, q.y / .64)) - 1) * min(wid, .60);
      float zz = q.z - .20 * max(1 - (q.x * q.x) / .28 - (q.y * q.y) / .70, 0.0);
      float2 e = float2(abs(q.x) - .185, q.y - .13); e = rot(e, i == 0 ? .35 : -.34); float eye = length(e * float2(1, 1.8)) - .135;
      float2 mo = float2(q.x, q.y + (i == 0 ? .27 : .34)); float bend = mo.y + (i == 0 ? -1.0 : 1.0) * 1.35 * (mo.x * mo.x - .045); float mouth = max(abs(mo.x) - .24, abs(bend) - .085 * clamp(1 - mo.x * mo.x * 13, 0.0, 1.0) - .014);
      float plate = both(both(both(d2, abs(zz) - .040, .02), -eye, .02), -mouth, .02); ADD(plate * .7, clay)
      ADD((length(float2(d2, zz)) - .062) * .7, clay)
      ADD((length(float2(eye, zz - .02)) - .030) * .6, clay) ADD((length(float2(mouth, zz - .02)) - .028) * .6, clay)
      { float2 b = float2(abs(q.x) - .19, q.y - .31); float lift = i == 0 ? b.y + 2.2 * b.x * b.x : b.y + .38 * b.x; ADD(max(length(float2(lift, zz - .055)) - .030, abs(b.x) - .12) * .6, i == 0 ? 57 : 13) }
      ADD(max(length(float2(q.x, zz - .05)) - .022 - .025 * smoothstep(.12, -.10, q.y), abs(q.y + .03) - .14) * .6, clay) }
""", ""),
    # A fountain pen leaning on a bottle of ink
    "pen": ("""
    { float3 b = p - float3(-.36, -.38, -.10); { float2 a = rot(b.xz, .30); b = float3(a.x, b.y, a.y); }
      ADD(box(b, float3(.48, .40, .30), .15), 69) ADD(box(b - float3(0, -.02, .295), float3(.30, .20, .014), .012), 10) ADD(box(b - float3(0, -.02, .312), float3(.19, .020, .004), .004), 69)
      ADD(cyl(b - float3(0, .47, 0), .20, .09, .02), 57) ADD(cyl(b - float3(0, .60, 0), .25, .075, .03), 57) }
    { float3 tip = float3(-.20, -.80, .42); float3 d = normalize(float3(.66, .80, -.10)); float3 r = p - tip; float t = dot(r, d); float3 off = r - d * t;
      float nib = max(length(off * float3(1, 1, 2.6)) - .105 * clamp(t / .30, 0.0, 1.0) - .004, abs(t - .17) - .17); nib = max(nib, -max(length(off.xy) - .006 - .02 * step(t, .02), t - .22)); ADD(nib * .6, 57)
      ADD(max(length(off) - .095 - .015 * clamp((t - .3) / .2, 0.0, 1.0), abs(t - .45) - .14) * .9, 14)
      ADD(max(length(off) - .130, abs(t - .62) - .035) * .9, 57)
      ADD(both(length(off) - .145, abs(t - 1.18) - .54, .11) * .9, 69)
      ADD(max(length(off) - .150, abs(t - 1.42) - .028) * .9, 57) ADD(length(r - d * 1.74) - .105, 57)
      ADD(bar_(p, tip + d * 1.48 + float3(0, 0, .17), tip + d * 1.05 + float3(0, 0, .17), .028, .022), 57) }
""", ""),
    # A desk lamp with an emerald shade
    "desklamp": ("""
    float3 q = p; { float2 a = rot(q.yz, .20); q = float3(q.x, a.x, a.y); a = rot(q.xz, .20); q = float3(a.x, q.y, a.y); }
    ADD(cyl(float3(q.x * .72, q.y + .70, q.z), .46, .075, .05) * .9, 13) ADD(cyl(float3(q.x * .78, q.y + .60, q.z), .30, .045, .03) * .9, 13)
    ADD(bar_(q, float3(0, -.58, 0), float3(0, .28, -.14), .065, .055), 13) ADD(length(q - float3(0, -.34, -.035)) - .095, 13)
    { float3 s = q - float3(0, .26, .02); float round_ = length(s.yz * float2(1.12, 1.0)); float shade = both(round_ - .44, abs(s.x) - .84, .20); float inside = both(round_ - .39, abs(s.x) - .80, .17); ADD(max(max(shade, -inside), -s.y) * .85, 58)
      ADD(both(both(abs(round_ - .425) - .030, abs(s.x) - .70, .02), abs(s.y - .02) - .030, .012) * .85, 13) ADD(cyl(float3(s.y - .39, s.x, s.z), .065, .40, .03), 13)
      ADD(both(length(s.yz - float2(.10, 0)) - .13, abs(s.x) - .56, .08), 24) }
    for (int i = 0; i < 6; i++) { ADD(length(q - float3(.42, .22 - .07 * float(i), .34)) - .026, 13) } ADD(egg(q - float3(.42, -.22, .34), float3(.055, .075, .055)), 13)
""", ""),
    # A splicing block: a strip of film on a sky blue block, the blade raised
    "splicer": ("""
    float3 q = p; { float2 a = rot(q.yz, .52); q = float3(q.x, a.x, a.y); a = rot(q.xz, -.16); q = float3(a.x, q.y, a.y); }
    ADD(box(q - float3(0, -.30, 0), float3(.82, .17, .40), .07), 59) ADD(box(q - float3(0, -.50, 0), float3(.90, .045, .46), .03), 14)
    ADD(box(q - float3(0, -.105, 0), float3(1.12, .016, .245), .006), 60)
    { float3 s = float3(abs(q.x) - .50, q.y + .075, abs(q.z) - .30); ADD(box(s, float3(.20, .035, .030), .012), 57) ADD(cyl(s - float3(.14, .035, .005), .045, .030, .012), 57) }
    { float3 s = q - float3(.68, -.02, -.40); ADD(cyl(float3(s.y, s.x, s.z), .095, .13, .025), 57)
      float3 tip = float3(-1.02, .78, .26); ADD(bar_(s, float3(0, .02, 0), tip, .060, .060), 57) ADD(length(s - tip) - .15, 14)
      float3 e = tip; float t = clamp(dot(s, e) / dot(e, e), .18, .72); float3 near_ = s - e * t; ADD(box(float3(near_.x, near_.y + .13, near_.z), float3(.035, .15, .018), .008) * .8, 57) }
""", ""),
    # A spyglass on three legs, white and black
    "spyglass": ("""
    float3 q = p; { float2 a = rot(q.xz, -.35); q = float3(a.x, q.y, a.y); }
    { float3 s = q - float3(0, .24, 0); { float2 turn = rot(float2(s.x, s.y), .34); s = float3(turn.x, turn.y, s.z); } s /= 1.30; float round_ = length(s.yz);
      ADD(1.3 * both(round_ - .215, abs(s.x - .34) - .46, .025), 15) ADD(1.3 * both(round_ - .175, abs(s.x + .36) - .30, .025), 15) ADD(1.3 * both(round_ - .12, abs(s.x + .78) - .16, .02), 14)
      ADD(1.3 * both(round_ - .265, abs(s.x - .84) - .11, .03), 14) ADD(1.3 * both(round_ - .235, abs(s.x + .08) - .050, .012), 13) ADD(1.3 * both(round_ - .195, abs(s.x + .64) - .035, .01), 13) ADD(1.3 * both(round_ - .25, abs(s.x - .60) - .025, .008), 13)
      ADD(1.3 * both(round_ - .20, abs(s.x - .955) - .012, .006), 20) ADD(1.3 * both(round_ - .145, abs(s.x + .95) - .045, .015), 14) }
    ADD(cyl(q - float3(0, -.09, 0), .11, .08, .02), 13) ADD(cyl(q - float3(0, -.21, 0), .17, .070, .025), 57)
    ADD(bar_(q, float3(0, -.22, 0), float3(-.55, -.80, .22), .095, .080), 13) ADD(bar_(q, float3(0, -.22, 0), float3(.55, -.80, .22), .095, .080), 13) ADD(bar_(q, float3(0, -.22, 0), float3(.05, -.78, -.52), .090, .076), 13)
    ADD(length(q - float3(-.55, -.81, .22)) - .10, 57) ADD(length(q - float3(.55, -.81, .22)) - .10, 57) ADD(length(q - float3(.05, -.79, -.52)) - .095, 57)
""", ""),
    # A ball of small mirrors on a cord
    "mirrorball": ("""
    float3 c = p - float3(0, -.16, 0);
    { float r = length(c); float3 d = c / max(r, .001); float lat = asin(clamp(d.y, -1.0, 1.0)); float row = floor(lat * 6.6); float around = max(3.0, floor(15 * cos((row + .5) / 6.6))) / 3.14159;
      float a = abs(fract(lat * 6.6) - .5), b = abs(fract(atan2(d.x, d.z) * around) - .5); float groove = .022 * max(smoothstep(.40, .48, a), smoothstep(.40, .48, b)); ADD((r - .76 + groove) * .7, 65) }
    ADD(cyl(p - float3(0, .63, 0), .14, .065, .025), 57) ADD(hoop(p - float3(0, .75, 0), .065, .022), 57) ADD(bar_(p, float3(0, .80, 0), float3(0, 1.10, 0), .022, .022), 66)
""", ""),
}
