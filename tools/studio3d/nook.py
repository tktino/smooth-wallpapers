"""The book nook: a wallpaper made to hold a home screen. The clock stands in the round window, each row of
icons has a shelf, the dock has the lowest. Heights are parts of a tall screen: y = 2.0 + (.29 - part) * 4."""
from interiors import room

# parts of the height where things stand: four rows and the dock
SHELVES = (.425, .540, .655, .770, .905)

room("book-nook", hero=(0, 2.0, .22), eye=2.35, tall=4.0, wide=3.4, sun=(-.55, .62, .56), window={}, turns=False,
    shape="""
    ADD(p.z, 1)
    ADD(p.y + .85, 2)
    { float2 c = p.xy - float2(0, 2.50); ADD(push(length(c) - .50, p.z, .030, .015), 3)                                   // the round window
      ADD(push(abs(length(c) - .545) - .055, p.z - .02, .060, .025), 4) }
    float level[5] = {1.46, 1.00, 0.54, 0.08, -0.46};
    for (int i = 0; i < 5; i++) { float y = level[i];
      ADD(box(p - float3(0, y - .040, .12), float3(3.2, .040, .15), .016), 5)
      ADD(box(p - float3(0, y - .095, .03), float3(3.2, .022, .04), .008), 6)
      for (int s = -1; s <= 1; s += 2) { for (int j = 0; j < 6; j++) { float n = float((i * 7 + j * 3 + s + 9) % 5);        // books beyond a phone's edge
          float x = float(s) * (1.08 + .105 * float(j)); float t = .12 + .030 * n; ADD(box(p - float3(x, y + t, .11), float3(.044, t, .095), .014), 11 + (i + j + (s + 1)) % 4) } } }
    ADD(box(p - float3(0, 3.20, .22), float3(3.2, .14, .30), .05), 10)                                                     // the beam
    for (int s = -1; s <= 1; s += 2) { float x = float(s) * 1.00;                                                          // the two great books that close the nook
      ADD(box(p - float3(x, 1.15, .18), float3(.115, 2.05, .26), .05), 7)
      for (int k = 0; k < 2; k++) { float y = k == 0 ? 2.55 : -.30; ADD(box(p - float3(x, y, .185), float3(.120, .050, .262), .02), 4) } }
    for (int v = 0; v < 3; v++) { float x0 = v == 0 ? -.72 : (v == 1 ? .74 : .10); int many = v == 0 ? 11 : (v == 1 ? 8 : 3);  // trailing leaves
      for (int i = 0; i < many; i++) { float t = float(i); float y = 3.06 - .085 * t; float x = x0 + .07 * sin(t * .9 + float(v));
        float side = (i % 2 == 0) ? 1.0 : -1.0;
        ADD(rod(p, float3(x, y + .085, .52), float3(x0 + .07 * sin((t + 1.0) * .9 + float(v)), y, .52), .011), 16)
        ADD(egg(p - float3(x + side * .065, y, .54), float3(.070, .040, .022)), 16) } }
    """, look="""
    if (id < 1.5) m = plaster(p, lin(0x56678C), .7);
    else if (id < 2.5) m = boards(p, lin(0x4A2A18), lin(0x6E4226), .22);
    else if (id < 3.5) { float c = clamp(length(p.xy - float2(0, 2.50)) / .5, 0.0, 1.0); m = paint(p, lin(0xF6D79A)); float s[4] = {.55, .50, .80, .95}; m.glow = mix(float3(1.0, .80, .46), float3(.95, .55, .20), c * c) * s[L]; }
    else if (id < 4.5) m = gilt(p, lin(0xC8912F));
    else if (id < 5.5) m = wood(p, lin(0x5A2F17), lin(0x8A5029));
    else if (id < 6.5) m = wood(p, lin(0x2E170C), lin(0x472613));
    else if (id < 7.5) m = cloth(p, lin(0x26304F));
    else if (id < 10.5) m = wood(p, lin(0x4A2614), lin(0x74401F));
    else if (id < 11.5) m = lacquer(lin(0xC4472F), .25);
    else if (id < 12.5) m = lacquer(lin(0x4E8A55), .25);
    else if (id < 13.5) m = lacquer(lin(0xD9A23A), .25);
    else if (id < 14.5) m = lacquer(lin(0x7A62A8), .25);
    else m = lacquer(lin(0x5FA84A), .18);
    """, lamp=[((0, 2.50, .75), .22, (.90, .62, .30)), ((-1.3, .9, 1.6), .25, (.80, .52, .28))],
    lights={0: dict(lamp=6.0), 1: dict(lamp=4.0), 2: dict(lamp=16.0), 3: dict(lamp=22.0, power=.30, room=(.022, .028, .055), much=.22)})
