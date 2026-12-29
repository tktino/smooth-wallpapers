"""The porthole shelves: a boat cabin that looks out to sea, on the same shelf heights as the window shelves."""
from interiors import room
from shelves_common import K, PLANKS, LAMPS, lights

room("porthole-shelves", **K, shape="""
    ADD(p.z, 1)
    ADD(p.y + .78, 2)
    { float2 c = p.xy - float2(0, 2.50); ADD(push(length(c) - .50, p.z, .030, .015), 3)                                   // the porthole
      ADD(push(abs(length(c) - .565) - .075, p.z - .02, .070, .030), 4)
      ADD(push(abs(length(c) - .503) - .014, p.z - .06, .030, .012), 4)
      float a = atan2(c.y, c.x); float step = 6.2832 / 12.0; a = a - step * floor(a / step + .5); float r = length(c);
      ADD(ball(float3(r * cos(a) - .57, r * sin(a), p.z - .095), .024), 23) }
""" + PLANKS + """
    for (int s = -1; s <= 1; s += 2) { float x = float(s) * 1.00;                                                          // two posts wound with rope
      ADD(cyl(p - float3(x, 1.15, .16), .085, 2.05, .02), 6)
      for (int k = 0; k < 2; k++) { float mid = k == 0 ? 2.62 : -.20; float y = p.y - mid;
        if (abs(y) < .24) { float t = y - .040 * floor(y / .040 + .5); ADD(length(float2(length(float2(p.x - x, p.z - .16)) - .090, t)) - .021, 24) }
        else ADD(abs(y) - .22, 24) }
      for (int i = 0; i < 5; i++) for (int j = 0; j < 7; j++) { float3 key = float3(float(i), float(j), float(s));       // glass floats beyond a phone's edge
        float r = .062 + .034 * h1(key); float3 c = p - float3(float(s) * (1.27 + .235 * float(j)), level[i] + r, .13);
        int tone = 11 + (i + j + s + 1) % 4; ADD(ball(c, r), tone) ADD(ringy(float3(c.x, c.z, c.y), r, .007), 24) } }
    ADD(box(p - float3(0, 3.33, .22), float3(3.2, .14, .30), .04), 10)                                                     // the deck beam
    for (int i = -9; i <= 9; i++) { float x = .155 * float(i); float y = 3.17 - .10 * abs(sin(x * 2.6));                    // a string of flags
      float x1 = x + .155; float y1 = 3.17 - .10 * abs(sin(x1 * 2.6));
      ADD(rod(p, float3(x, y, .56), float3(x1, y1, .56), .008), 24)
      float3 c = p - float3(x + .077, (y + y1) * .5 - .005, .56); float tri = max(max(abs(c.x) * .90 + (-c.y - .14) * .44, c.y), -c.y - .14);
      ADD(push(tri, c.z, .008, .004), 11 + (i + 40) % 4) }
    for (int s = -1; s <= 1; s += 2) { float3 c = p - float3(float(s) * .80, 2.90, .50);                                   // two lanterns
      ADD(rod(c, float3(0, .12, 0), float3(0, .34, 0), .008), 4) ADD(cyl(c - float3(0, .105, 0), .075, .018, .008), 4) ADD(ringy(float3(c.x, c.y - .14, c.z).xzy, .032, .008), 4)
      ADD(cyl(c, .052, .085, .03), 19) ADD(cyl(c + float3(0, .105, 0), .075, .018, .008), 4)
      for (int k = 0; k < 4; k++) { float a = 1.5708 * float(k) + .78; ADD(rod(c, float3(.064 * cos(a), -.10, .064 * sin(a)), float3(.064 * cos(a), .10, .064 * sin(a)), .007), 4) } }
    { float3 c = p - float3(-.60, -.66, .42); ADD(box(c, float3(.24, .115, .13), .02), 7) ADD(max(cyl(float3(c.y - .115, c.x, c.z), .130, .24, .01), .115 - c.y), 7)     // the sea chest
      for (int s = -1; s <= 1; s += 2) ADD(box(c - float3(float(s) * .14, .03, .004), float3(.022, .145, .132), .008), 4)
      ADD(box(c - float3(0, .07, .135), float3(.035, .045, .008), .006), 23) }
    for (int i = 0; i < 4; i++) { float3 c = p - float3(-.12, -.755 + .042 * float(i), .55); ADD(ringy(c, .135 - .012 * float(i), .026), 24) }   // a coil of rope
    { float3 c = p - float3(.62, -.62, .42); float bulge = .150 - .9 * c.y * c.y; ADD(max(length(c.xz) - bulge, abs(c.y) - .17) * .8, 10)   // a barrel
      for (int k = -1; k <= 1; k += 2) ADD(length(float2(length(c.xz) - (.150 - .9 * .0121), c.y - .11 * float(k))) - .016, 4) }
    { float3 c = p - float3(.22, -.70, .56); ADD(cyl(c, .100, .040, .02), 4) ADD(cyl(c - float3(0, .040, 0), .080, .006, .003), 21) ADD(rod(c, float3(-.05, .052, .02), float3(.05, .052, -.02), .008), 22) }   // a compass
    for (int s = -1; s <= 1; s += 2) { float3 c = p - float3(float(s) * .92, -.69, .68); ADD(ball(c, .090), s < 0 ? 12 : 11) ADD(ringy(float3(c.x, c.z, c.y), .090, .009), 24) }
    """, look="""
    if (id < 1.5) { float row = floor(p.y / .19); float g = fract(p.y / .19); m = paint(p, lin(0xB9CDC6) * (.93 + .14 * h1(float3(row, 2.0, 1.0)))); if (g < .045) m.col *= .62; }
    else if (id < 2.5) m = boards(p, lin(0x5A3418), lin(0x84532C), .17);
    else if (id < 3.5) { float2 c = p.xy - float2(0, 2.50); float horizon = -.36; float up = clamp((c.y - horizon) / .86, 0.0, 1.0);
      if (L == 1) { if (c.y > horizon) m = shine(mix(lin(0x4A86BA), lin(0x255890), up) * 1.5);
        else { float wave = step(.80, noise(float3(c.x * 14.0, c.y * 75.0, 1.0))); m = shine(mix(lin(0x1C6470), lin(0x8FD0D0), wave * .7) * 1.4); } }
      else { if (c.y > horizon) { m = paint(p, mix(lin(0x243A66), lin(0x0C1230), up)); float2 cell = floor(p.xy * 13.0); float2 at = float2(h1(float3(cell.x, cell.y, 3.0)), h1(float3(cell.x, cell.y, 4.0))) * .7 + .15;
            if (h1(float3(cell.x, cell.y, 6.0)) > .82 && length(p.xy * 13.0 - cell - at) < .05 + .08 * h1(float3(cell.x, cell.y, 5.0))) m.glow = float3(.9, .85, .7);
            if (length(c - float2(.30, .24)) < .060) m = shine(lin(0xFFF0C8) * 1.4); }
          else { m = paint(p, lin(0x0B1830)); if (abs(c.x - .30) < .11 && noise(float3(c.x * 16.0, c.y * 80.0, 1.0)) > .62) m.glow = float3(.55, .48, .30); } } }
    else if (id < 4.5) m = gilt(p, lin(0xB98A3A));
    else if (id < 5.5) m = wood(p, lin(0x6E3A1A), lin(0xA4642F));
    else if (id < 6.5) m = wood(p, lin(0x33190C), lin(0x512B15));
    else if (id < 7.5) m = wood(p, lin(0x1E4A52), lin(0x2C6670));
    else if (id < 10.5) m = wood(p, lin(0x4A2614), lin(0x74401F));
    else if (id < 11.5) m = lacquer(lin(0xC4472F), .25);
    else if (id < 12.5) m = lacquer(lin(0x2E8C88), .35);
    else if (id < 13.5) m = lacquer(lin(0xE0AC3C), .25);
    else if (id < 14.5) m = lacquer(lin(0xEDE3CF), .15);
    else if (id < 19.5) { m = shine(lin(0xFFD27A)); m.glow = float3(1.6, 1.05, .45); }
    else if (id < 21.5) m = lacquer(lin(0xEDE3CF), .05);
    else if (id < 22.5) m = lacquer(lin(0xB0302A), .2);
    else if (id < 23.5) m = gilt(p, lin(0xE0B050));
    else m = cloth(p, lin(0xC2A46E));
    """, lamp=LAMPS + [((.80, 2.90, .80), .06, (.90, .52, .20))], lights=lights(((-.80, 2.88, .80), .06, (2.4, 1.3, .45))))
