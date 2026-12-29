"""The bakery shelves: a striped awning, loaves and jars, and a little brick oven, on the same shelf heights."""
from interiors import room
from shelves_common import K, PLANKS, LAMPS, lights

room("bakery-shelves", **K, shape="""
    ADD(p.z, 1)
    ADD(p.y + .78, 2)
    { float2 c = p.xy - float2(0, 2.50); ADD(push(length(c) - .50, p.z, .030, .015), 3)                                   // the shop window
      ADD(push(abs(length(c) - .548) - .058, p.z - .02, .065, .025), 7) }
""" + PLANKS + """
    for (int s = -1; s <= 1; s += 2) { float x = float(s) * 1.01;                                                          // two piers of single bricks
      float n = clamp(floor((p.y + .78) / .095), 0.0, 40.0); float shift = fract(n * .5) > .25 ? .012 : -.012;
      ADD(box(p - float3(x + shift, -.735 + .095 * n, .16), float3(.100, .040, .17), .014), 8)
      for (int i = 0; i < 5; i++) for (int j = 0; j < 8; j++) { float3 key = float3(float(i), float(j), float(s));       // bread and jars beyond a phone's edge
        float3 at = float3(float(s) * (1.31 + .29 * float(j)), level[i], .13);
        if (h1(key) > .5) { float3 c = p - at - float3(0, .070, 0); ADD(egg(c, float3(.120, .072, .085)), 9)
          for (int k = -1; k <= 1; k++) ADD(rod(c, float3(.050 * float(k) - .018, .058, .050), float3(.050 * float(k) + .018, .070, -.010), .012), 21) }
        else { float tall = .070 + .035 * h1(key + 3.0); float3 c = p - at - float3(0, tall, 0); ADD(cyl(c, .072, tall, .030), 11 + (i + j + s + 1) % 4)
          ADD(cyl(c - float3(0, tall + .014, 0), .052, .018, .008), 5) } } }
    ADD(box(p - float3(0, 3.36, .22), float3(4.0, .12, .30), .03), 6)                                                      // the awning, stripe by stripe
    { float n = floor(p.x / .16 + .5); float x = p.x - .16 * n; float2 q = float2(x, p.y - 3.17);
      float flap = min(box2(q - float2(0, .055), float2(.076, .055), .006), length(q) - .076);
      ADD(push(flap, p.z - .56, .022, .010) * .9, fract(n * .5) > .25 ? 22.0 : 21.0) }
    for (int b = 0; b < 4; b++) { float x0 = b == 0 ? -.82 : (b == 1 ? -.64 : (b == 2 ? .66 : .84)); float y0 = b == 1 || b == 2 ? 3.00 : 2.86;   // hanging wheat
      ADD(rod(p, float3(x0, 3.12, .62), float3(x0, y0, .62), .006), 6)
      for (int k = -2; k <= 2; k++) { float3 end = float3(x0 + .036 * float(k), y0 - .19 + .012 * float(k * k), .62);
        ADD(rod(p, float3(x0, y0, .62), end, .006), 13) ADD(egg(p - end, float3(.020, .058, .018)), 13) }
      ADD(ringy(p - float3(x0, y0 - .02, .62), .022, .010), 22) }
    { float3 c = p - float3(.55, -.78, .34); float dome = max(length(c * float3(1.0, 1.05, 1.3)) - .34, -c.y) * .75;          // the oven
      float2 m = float2(c.x, max(c.y - .075, 0.0)); float mouth = length(m) - .125; mouth = max(mouth, .02 - c.y);
      ADD(max(max(dome, -mouth), -c.y), 8) ADD(max(mouth + .010, abs(c.z - .06) - .03), 19)
      ADD(max(abs(length(m) - .142) - .022, max(.02 - c.y, abs(c.z - .262) - .030)), 7)
      ADD(cyl(c - float3(.16, .36, -.04), .042, .09, .008), 8) }
    { float3 c = p - float3(-.62, -.64, .42); ADD(egg(c, float3(.165, .150, .130)), 24) ADD(cyl(c - float3(0, .150, 0), .070, .045, .025), 24)          // a sack of flour
      ADD(ringy(c - float3(0, .140, 0), .066, .012), 22) }
    { float3 c = p - float3(-.20, -.70, .50); ADD(max(cyl(c, .150, .070, .030), -cyl(c - float3(0, .06, 0), .125, .060, .02)), 5)                        // a basket of rolls
      ADD(ringy(c - float3(0, .070, 0), .140, .016), 6)
      for (int i = 0; i < 4; i++) { float t = float(i); ADD(egg(c - float3(-.085 + .057 * t, .075 + (i == 1 || i == 2 ? .035 : 0.0), .02 * sin(t * 2.0)), float3(.062, .045, .055)), 9) } }
    ADD(rod(p, float3(-.02, -.745, .74), float3(.26, -.745, .70), .034), 5)                                                // a rolling pin
    ADD(rod(p, float3(-.09, -.745, .75), float3(-.02, -.745, .74), .014), 6) ADD(rod(p, float3(.26, -.745, .70), float3(.33, -.745, .69), .014), 6)
    for (int s = -1; s <= 1; s += 2) { float3 c = p - float3(float(s) * .92, -.695, .72); ADD(cyl(c, .070, .075, .022), s < 0 ? 12 : 11) ADD(cyl(c - float3(0, .092, 0), .052, .016, .008), 5) }
    """, look="""
    if (id < 1.5) { float2 g = float2(fract(p.x / .17), fract(p.y / .17)); m = plaster(p, lin(0x7E9C98) * (.90 + .20 * h1(float3(floor(p.x / .17), floor(p.y / .17), 1.0))), .2);
      if (g.x < .040 || g.y < .040) m.col = lin(0xDCD3BE) * .7; }
    else if (id < 2.5) { float2 g = floor(p.xz / .16); m = plaster(p, fract((g.x + g.y) * .5) > .25 ? lin(0xD8C7A4) : lin(0x8E5B3C), .2); }
    else if (id < 3.5) { float up = clamp((p.y - 2.0) / 1.0, 0.0, 1.0);
      if (L == 1) { float d = 1.0; float2 c0[3] = {{.17, 2.18}, {.25, 2.215}, {.33, 2.175}}; for (int k = 0; k < 3; k++) d = min(d, length(p.xy - c0[k]) - (k == 1 ? .085 : .062));
        m = shine(mix(mix(lin(0x3E78AE), lin(0x285C94), up), lin(0xF4F8FC), 1.0 - smoothstep(-.008, .008, d)) * 1.5); }
      else { m = paint(p, mix(lin(0x4A3060), lin(0x121A40), up)); float2 cell = floor(p.xy * 13.0); float2 at = float2(h1(float3(cell.x, cell.y, 3.0)), h1(float3(cell.x, cell.y, 4.0))) * .7 + .15;
        if (h1(float3(cell.x, cell.y, 6.0)) > .82 && length(p.xy * 13.0 - cell - at) < .05 + .08 * h1(float3(cell.x, cell.y, 5.0))) m.glow = float3(.9, .85, .7); } }
    else if (id < 4.5) m = gilt(p, lin(0x9A7440));
    else if (id < 5.5) m = wood(p, lin(0x9A6432), lin(0xC89258));
    else if (id < 6.5) m = wood(p, lin(0x46260F), lin(0x6C3E1C));
    else if (id < 7.5) m = lacquer(lin(0xEDE3CF), .15);
    else if (id < 8.5) { m = plaster(p, lin(0xB4553A), .7); m.col *= .75 + .5 * noise(p * 17.0); }
    else if (id < 9.5) { m = plaster(p, lin(0xC07A30), .35); m.col *= .75 + .5 * noise(p * 22.0); }
    else if (id < 11.5) m = lacquer(lin(0xC4472F), .3);
    else if (id < 12.5) m = lacquer(lin(0x4E8A55), .3);
    else if (id < 13.5) m = lacquer(lin(0xE0AC3C), .2);
    else if (id < 14.5) m = lacquer(lin(0x5A7AB8), .3);
    else if (id < 19.5) { m = shine(lin(0xFF9A3C)); m.glow = float3(1.8, .80, .22) * (.5 + noise(p * 24.0)); }
    else if (id < 21.5) m = lacquer(lin(0xF1E8D4), .05);
    else if (id < 22.5) m = lacquer(lin(0xB8362E), .2);
    else m = cloth(p, lin(0xD9C9A0));
    """, lamp=LAMPS + [((.55, -.62, .80), .06, (1.2, .55, .18))], lights=lights(((.55, -.62, .80), .05, (8.0, 3.4, 1.0))))
