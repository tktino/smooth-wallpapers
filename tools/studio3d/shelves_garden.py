"""The garden shelves: a potting wall with a tiled eave and a round gate to the sky, on the same shelf heights."""
from interiors import room
from shelves_common import K, PLANKS, LAMPS, lights

room("garden-shelves", **K, shape="""
    ADD(p.z, 1)
    ADD(p.y + .78, 2)
    { float2 c = p.xy - float2(0, 2.50); ADD(push(length(c) - .50, p.z, .030, .015), 3)                                   // the round gate
      float a = atan2(c.y, c.x); float step = 6.2832 / 18.0; float n = floor(a / step + .5); a = a - step * n; float r = length(c);
      float2 q = float2(r * cos(a) - .575, r * sin(a)); ADD(push(box2(q, float2(.070, .085), .028), p.z - .02, .055 + .022 * h1(float3(n, 1.0, 2.0)), .022), 7) }
""" + PLANKS + """
    for (int s = -1; s <= 1; s += 2) { float x = float(s) * 1.02;                                                          // two piers of single stones
      float n = clamp(floor((p.y + .78) / .165), 0.0, 25.0); float w = .095 + .022 * h1(float3(n, float(s), 4.0));
      ADD(box(p - float3(x, -.70 + .165 * n, .16), float3(w, .074, .17), .036) * .9, 7)
      for (int i = 0; i < 5; i++) for (int j = 0; j < 6; j++) { float3 key = float3(float(i), float(j), float(s));       // pots beyond a phone's edge
        float tall = .050 + .040 * h1(key); float3 c = p - float3(float(s) * (1.30 + .27 * float(j)), level[i] + tall, .13);
        ADD(cyl(c, .062 + .16 * clamp(c.y, -tall, tall), tall, .010) * .9, 10) ADD(cyl(c - float3(0, tall, 0), .086, .016, .006), 10)
        ADD(egg(c - float3(0, tall + .060, 0), float3(.075, .062, .060)), 15 + (i + j) % 2)
        ADD(ball(c - float3(.025, tall + .115, .035), .024), 11 + (i + j + s + 1) % 4) } }
    for (int r = 0; r < 3; r++) { float y = 3.32 - .105 * float(r); float z = .50 + .055 * float(r);                        // the eave, tile by tile
      float x = p.x + (r % 2 == 0 ? 0.0 : .085); x = x - .17 * floor(x / .17 + .5); float2 q = float2(x, p.y - y);
      float tile = min(box2(q - float2(0, .06), float2(.078, .06), .012), length(q) - .078); ADD(push(tile, p.z - z, .028, .016), 20) }
    for (int v = 0; v < 4; v++) { float x0 = v == 0 ? -.86 : (v == 1 ? -.66 : (v == 2 ? .70 : .88)); int many = v == 0 ? 9 : (v == 1 ? 5 : (v == 2 ? 6 : 10));   // wisteria
      for (int i = 0; i < many; i++) { float t = float(i); float y = 3.00 - .068 * t; float wide = .060 * (1.0 - t / float(many + 1));
        for (int k = -1; k <= 1; k++) { float3 key = float3(float(v), t, float(k)); float3 c = p - float3(x0 + float(k) * wide + .018 * (h1(key) - .5), y + .028 * (h1(key + 2.0) - .5), .60 + .02 * h1(key + 4.0));
          ADD(ball(c, .020 + .018 * (1.0 - t / float(many))), h1(key + 6.0) > .5 ? 14 : 17) } }
      for (int i = 0; i < 4; i++) { float side = i % 2 == 0 ? 1.0 : -1.0; float2 t = rot(p.xy - float2(x0 + side * (.070 + .012 * float(i)), 3.07 - .040 * float(i)), side * .6);
        ADD(egg(float3(t.x, t.y, p.z - .56), float3(.070, .034, .020)), 16) } }
    { float3 c = p - float3(-.62, -.62, .42); float bulge = .165 - .8 * c.y * c.y; ADD(max(length(c.xz) - bulge, abs(c.y) - .17) * .8, 5)       // a water butt
      for (int k = -1; k <= 1; k += 2) ADD(length(float2(length(c.xz) - (.165 - .8 * .0121), c.y - .11 * float(k))) - .016, 4) }
    { float3 c = p - float3(-.18, -.69, .50); ADD(cyl(c, .100, .085, .025), 12) ADD(rod(c, float3(.08, -.03, 0), float3(.24, .09, 0), .022), 12) ADD(ball(c - float3(.25, .10, 0), .036), 4)     // a watering can
      ADD(ringy(float3(c.x + .085, c.z, c.y - .035), .070, .016), 12) ADD(ringy(float3(c.x, c.z, c.y - .090), .085, .010), 4) }
    for (int b = 0; b < 2; b++) { float s = b == 0 ? 1.0 : -1.0; float3 c = p - float3(b == 0 ? .20 : .40, -.71, .60); c.x = c.x;                   // two small birds of our own
      float3 f = float3(c.x * s, c.y, c.z); ADD(egg(f, float3(.075, .062, .058)), b == 0 ? 11 : 13) ADD(ball(f - float3(.050, .060, 0), .042), b == 0 ? 11 : 13)
      ADD(rod(f, float3(.085, .060, 0), float3(.125, .050, 0), .010), 23) ADD(ball(f - float3(.070, .072, .036), .008), 24)
      ADD(egg(f - float3(-.015, .000, .050), float3(.048, .030, .018)), 21) ADD(rod(f, float3(-.05, 0, 0), float3(-.130, .040, 0), .016), b == 0 ? 11 : 13) }
    for (int i = 0; i < 9; i++) { float t = float(i); float3 at = float3(.55 + .058 * t, -.70 + .045 * h1(float3(t, 3.0, 1.0)), .52 + .12 * h1(float3(t, 5.0, 2.0)));      // flowers
      ADD(rod(p, float3(at.x, -.78, at.z), at, .007), 16) float3 c = p - at;
      for (int k = 0; k < 5; k++) { float a = 1.2566 * float(k); ADD(egg(c - float3(.030 * cos(a), .030 * sin(a), 0), float3(.022, .022, .012)), 11 + (i * 3) % 4) }
      ADD(ball(c - float3(0, 0, .012), .014), 23)
      ADD(egg(p - float3(at.x - .02, -.755, at.z + .03), float3(.060, .022, .030)), 15) }
    """, look="""
    if (id < 1.5) { float row = floor(p.y / .115); float x = p.x / .25 + (fract(row * .5) > .25 ? .5 : 0.0); float2 g = float2(fract(x), fract(p.y / .115));
      m = plaster(p, lin(0x93A488) * (.86 + .28 * h1(float3(floor(x), row, 1.0))), .5); if (g.x < .045 || g.y < .10) m.col = lin(0xC9C3AE) * .75; }
    else if (id < 2.5) { float2 cell = floor(float2(p.x / .24, p.z / .17)); m = plaster(p, lin(0x8A7D68) * (.8 + .4 * h1(float3(cell.x, cell.y, 2.0))), .6); }
    else if (id < 3.5) { float up = clamp((p.y - 2.0) / 1.0, 0.0, 1.0);
      if (L == 1) { float d = 1.0; float2 c0[6] = {{-.27, 2.74}, {-.19, 2.77}, {-.11, 2.735}, {.17, 2.18}, {.25, 2.215}, {.33, 2.175}}; for (int k = 0; k < 6; k++) d = min(d, length(p.xy - c0[k]) - (k % 3 == 1 ? .085 : .062));
        m = shine(mix(mix(lin(0x3E78AE), lin(0x285C94), up), lin(0xF4F8FC), 1.0 - smoothstep(-.008, .008, d)) * 1.5); }
      else { m = paint(p, mix(lin(0x3A3466), lin(0x101838), up)); float2 cell = floor(p.xy * 13.0); float2 at = float2(h1(float3(cell.x, cell.y, 3.0)), h1(float3(cell.x, cell.y, 4.0))) * .7 + .15;
        if (h1(float3(cell.x, cell.y, 6.0)) > .80 && length(p.xy * 13.0 - cell - at) < .05 + .09 * h1(float3(cell.x, cell.y, 5.0))) m.glow = float3(.9, .85, .7); } }
    else if (id < 4.5) m = gilt(p, lin(0x8A6A3A));
    else if (id < 5.5) m = wood(p, lin(0x6A4A2C), lin(0x9A7448));
    else if (id < 6.5) m = wood(p, lin(0x3A2818), lin(0x584028));
    else if (id < 7.5) { m = plaster(p, lin(0x9C968A), .7); m.col *= .8 + .4 * noise(p * 11.0); }
    else if (id < 10.5) { m = plaster(p, lin(0xB5603A), .6); m.col *= .85 + .3 * noise(p * 14.0); }
    else if (id < 11.5) m = lacquer(lin(0xD9566B), .25);
    else if (id < 12.5) m = lacquer(lin(0x3E8A8C), .35);
    else if (id < 13.5) m = lacquer(lin(0xE8B13C), .25);
    else if (id < 14.5) m = lacquer(lin(0x8F6CC0), .2);
    else if (id < 15.5) m = lacquer(lin(0x8CCB52), .2);
    else if (id < 16.5) m = lacquer(lin(0x3F8F3C), .2);
    else if (id < 17.5) m = lacquer(lin(0xB79BE0), .2);
    else if (id < 20.5) { m = lacquer(lin(0x3F6E78), .3); m.col *= .8 + .4 * noise(p * 14.0); }
    else if (id < 21.5) m = lacquer(lin(0xEDE3CF), .05);
    else if (id < 23.5) m = lacquer(lin(0xF2A23A), .2);
    else m = lacquer(lin(0x1A1420), .5);
    """, lamp=LAMPS + [((.55, -.30, 1.10), .14, (.60, .40, .20))], lights=lights(((.50, -.42, .90), .06, (2.2, 1.2, .45))))
