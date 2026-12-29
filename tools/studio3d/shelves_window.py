"""The window shelves: a wallpaper made to hold a home screen. The clock stands in the round window, each row of
icons has a shelf, the dock has the lowest. Heights are parts of a tall screen: y = 2.0 + (.29 - part) * 4.15."""
from interiors import room

# parts of the height where things stand: four rows and the dock
SHELVES = (.420, .531, .642, .753, .883)

room("window-shelves", hero=(0, 2.0, .22), eye=2.35, tall=4.15, wide=4.2, sun=(-.34, .46, .82), window={}, turns=False,
    shape="""
    ADD(p.z, 1)
    ADD(p.y + .78, 2)
    { float2 c = p.xy - float2(0, 2.50); ADD(push(length(c) - .50, p.z, .030, .015), 3)                                   // the round window
      ADD(push(abs(length(c) - .545) - .055, p.z - .02, .060, .025), 4) }
    float level[5] = {1.46, 1.00, 0.54, 0.08, -0.46};
    for (int i = 0; i < 5; i++) { float y = level[i];
      ADD(box(p - float3(0, y - .040, .12), float3(4.0, .040, .15), .016), 5)
      ADD(box(p - float3(0, y - .095, .03), float3(4.0, .022, .04), .008), 6)
      for (int s = -1; s <= 1; s += 2) { float x = .90;
        for (int j = 0; j < 24; j++) { float3 key = float3(float(i), float(j), float(s));                                    // books beyond a phone's edge
          float w = .028 + .030 * h1(key); float t = .10 + .075 * h1(key + 3.0); float lean = j % 6 == 5 ? -.22 : 0.0;
          x += w + (j % 6 == 5 ? .06 : (j % 6 == 0 && j > 0 ? .16 * h1(key + 9.0) + .05 : .004)); float3 c = p - float3((float(s) * (x + .30)), y + t, .11); float2 q = rot(float2(c.x, c.y), lean * float(s)); c = float3(q.x, q.y, c.z);
          int tone = 11 + (i + j + s + 1) % 4; ADD(box(c, float3(w, t, .095), .014), tone)
          ADD(box(c - float3(0, t * .62, .002), float3(w + .002, .010, .096), .004), 4) ADD(box(c - float3(0, -t * .62, .002), float3(w + .002, .010, .096), .004), 4)
          ADD(box(c - float3(0, t, .004), float3(w * .62, .006, .082), .002), 21) x += w; } } }
    ADD(box(p - float3(0, 3.20, .22), float3(3.2, .14, .30), .05), 10)                                                     // the beam
    for (int s = -1; s <= 1; s += 2) { float x = float(s) * 1.00;                                                          // the two great books that close the nook
      ADD(box(p - float3(x, 1.15, .18), float3(.115, 2.05, .26), .05), 7)
      for (int k = 0; k < 2; k++) { float y = k == 0 ? 2.55 : -.30; ADD(box(p - float3(x, y, .442), float3(.115, .045, .006), .004), 4) } }
    for (int v = 0; v < 3; v++) { float x0 = v == 0 ? -.72 : (v == 1 ? .74 : .10); int many = v == 0 ? 11 : (v == 1 ? 8 : 3);  // trailing leaves
      for (int i = 0; i < many; i++) { float t = float(i); float y = 3.06 - .085 * t; float x = x0 + .07 * sin(t * .9 + float(v));
        float side = (i % 2 == 0) ? 1.0 : -1.0;
        ADD(rod(p, float3(x, y + .085, .52), float3(x0 + .07 * sin((t + 1.0) * .9 + float(v)), y, .52), .011), 16)
        ADD(egg(p - float3(x + side * .065, y, .54), float3(.070, .040, .022)), 16) } }
    for (int r = 0; r < 3; r++) { float y = 3.30 - .105 * float(r); float z = .50 + .055 * float(r);                      // a roof of single tiles
      float x = p.x + (r % 2 == 0 ? 0.0 : .085); x = x - .17 * floor(x / .17 + .5); float2 q = float2(x, p.y - y);
      float tile = min(box2(q - float2(0, .06), float2(.078, .06), .012), length(q) - .078); ADD(push(tile, p.z - z, .028, .016), 20) }
    for (int b = 0; b < 4; b++) {                                                                                          // bushes of single leaves
      float3 at = b == 0 ? float3(-.84, 2.98, .55) : (b == 1 ? float3(.86, 3.02, .55) : (b == 2 ? float3(-.80, -.70, .42) : float3(.84, -.72, .46)));
      float3 r = b < 2 ? float3(.34, .26, .20) : float3(.24, .22, .18); float3 c = p - at; float o = length(c / r);
      if (o < 1.30) { float3 cell = floor(c / .082); float3 f = c - (cell + .5) * .082; float turn = 6.28 * h1(cell + float(b));
        float2 t = rot(float2(f.x, f.y), turn); float leaf = egg(float3(t.x, t.y, f.z), float3(.043, .024, .016));
        int tone = h1(cell + 7.0) > .5 ? 16 : 15; ADD(max(leaf, (o - 1.0) * .18) * .6, tone) }
      else ADD((o - 1.15) * .16, 16) }
    { float3 c = p - float3(-.24, -.65, .46); ADD(egg(c, float3(.14, .11, .12)), 21) ADD(rod(c, float3(.10, -.02, 0), float3(.23, .08, 0), .022), 21) ADD(ringy(float3(c.x + .14, c.z, c.y), .065, .018), 21) ADD(ball(c - float3(0, .125, 0), .030), 4) }
    for (int i = 0; i < 2; i++) { float3 c = p - float3(.02 + .24 * float(i), -.72, .52 - .06 * float(i)); ADD(cyl(c, .065, .055, .02), 21) ADD(ringy(c - float3(0, .055, 0), .060, .010), 4) }
    for (int i = 0; i < 3; i++) { ADD(box(p - float3(-.56, -.74 + .068 * float(i), .40), float3(.15 - .02 * float(i), .030, .10), .012), 11 + (i * 2) % 4) }
    for (int i = 0; i < 3; i++) { float3 c = p - float3(.50 + .10 * float(i), -.72 - (i == 1 ? -.03 : 0.0), .48); float tall = i == 1 ? .085 : .055; ADD(cyl(c, .036, tall, .012), 22) ADD(egg(c - float3(0, tall + .045, 0), float3(.018, .038, .018)), 19) }
    for (int i = 0; i < 2; i++) { float3 c = p - float3(.93 - .10 * float(i), -.73 + .02 * float(i), .62); ADD(cyl(c, .022, .045, .01), 21) ADD(max(egg(c - float3(0, .05, 0), float3(.062, .048, .062)), .04 - c.y), 20) }
    """, look="""
    if (id < 1.5) { float g = fract(p.x / .21 + .5); m = paint(p, lin(0x506078) * (.92 + .16 * h1(float3(floor(p.x / .21 + .5), 1.0, 1.0)))); if (g < .035 || g > .965) m.col *= .6; }
    else if (id < 2.5) m = boards(p, lin(0x4A2A18), lin(0x6E4226), .22);
    else if (id < 3.5) { float up = clamp((p.y - 2.0) / 1.0, 0.0, 1.0);
      if (L == 1) { float d = 1.0; float2 c0[6] = {{-.27, 2.74}, {-.19, 2.77}, {-.11, 2.735}, {.17, 2.30}, {.25, 2.335}, {.33, 2.295}}; for (int k = 0; k < 6; k++) d = min(d, length(p.xy - c0[k]) - (k % 3 == 1 ? .085 : .062));
        m = shine(mix(mix(lin(0x3E78AE), lin(0x285C94), up), lin(0xF4F8FC), 1.0 - smoothstep(-.008, .008, d)) * 1.5); }
      else { m = paint(p, mix(lin(0x5A3052), lin(0x141A3C), up)); float c = clamp(length(p.xy - float2(0, 2.50)) / .5, 0.0, 1.0); m.glow = float3(.95, .48, .22) * pow(c, 5.0) * .04;
        float2 cell = floor(p.xy * 13.0); float2 at = float2(h1(float3(cell.x, cell.y, 3.0)), h1(float3(cell.x, cell.y, 4.0))) * .7 + .15; float big = h1(float3(cell.x, cell.y, 5.0));
        if (h1(float3(cell.x, cell.y, 6.0)) > .80 && length(p.xy * 13.0 - cell - at) < .05 + .09 * big) m.glow += float3(.9, .8, .6) * (.5 + big); } }
    else if (id < 4.5) m = gilt(p, lin(0xC8912F));
    else if (id < 5.5) m = wood(p, lin(0x5A2F17), lin(0x8A5029));
    else if (id < 6.5) m = wood(p, lin(0x2E170C), lin(0x472613));
    else if (id < 7.5) m = cloth(p, lin(0x3A4772));
    else if (id < 10.5) m = wood(p, lin(0x4A2614), lin(0x74401F));
    else if (id < 11.5) m = lacquer(lin(0xC4472F), .25);
    else if (id < 12.5) m = lacquer(lin(0x4E8A55), .25);
    else if (id < 13.5) m = lacquer(lin(0xD9A23A), .25);
    else if (id < 14.5) m = lacquer(lin(0x7A62A8), .25);
    else if (id < 15.5) m = lacquer(lin(0x8CCB52), .2);
    else if (id < 16.5) m = lacquer(lin(0x3F8F3C), .2);
    else if (id < 19.5) { m = shine(lin(0xFFD27A)); m.glow = float3(1.6, 1.05, .45); }
    else if (id < 20.5) { m = lacquer(lin(0xB4432C), .3); m.col *= .85 + .3 * noise(p * 14.0); }
    else if (id < 21.5) m = lacquer(lin(0xEDE3CF), .05);
    else m = lacquer(lin(0xB0302A), .1);
    """, lamp=[((0, 2.50, .95), .35, (.55, .38, .22)), ((-1.3, 1.2, 2.2), .60, (.90, .62, .36)), ((.55, -.30, 1.10), .14, (.90, .48, .18))],
    lights={0: dict(lamp=8.0), 1: dict(lamp=9.0, power=2.4, room=(.62, .58, .56)), 2: dict(lamp=16.0), 3: dict(lamp=9.0, power=.18, room=(.022, .028, .060), much=.20,
        lamps=[((0, 2.50, .95), .35, (.55, .38, .22)), ((-1.3, 1.2, 2.2), .60, (.85, .58, .34)), ((.60, -.48, .72), .05, (8.0, 4.0, 1.3))])})
