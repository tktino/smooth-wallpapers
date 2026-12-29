"""What every shelf room shares, so that one home screen layout fits them all: a round opening for the clock at
(0, 2.50), four shelves for icon rows, a fifth for the dock, and the floor at -.78."""

# parts of a tall screen's height where things stand: four rows and the dock
SHELVES = (.420, .531, .642, .753, .883)

K = dict(hero=(0, 2.0, .22), eye=2.35, tall=4.15, wide=4.2, sun=(-.12, .22, .97), window={}, turns=False)

PLANKS = """
    float level[5] = {1.46, 1.00, 0.54, 0.08, -0.46};
    for (int i = 0; i < 5; i++) { float y = level[i];
      ADD(box(p - float3(0, y - .040, .12), float3(4.0, .040, .15), .016), 5)
      ADD(box(p - float3(0, y - .095, .03), float3(4.0, .022, .04), .008), 6)
      for (int s = -1; s <= 1; s += 2) { float3 c = p - float3(float(s) * .90, y - .14, .07); ADD(max(box(c, float3(.022, .070, .09), .008), (c.z - c.y) * .7 - .055), 4) } }
"""


def lights(lantern):
    """lantern: the small light that burns near the floor or the roof at night."""
    return {0: dict(lamp=8.0), 1: dict(lamp=9.0, power=2.4, room=(.62, .58, .56)), 2: dict(lamp=16.0),
            3: dict(lamp=9.0, power=.18, room=(.022, .028, .060), much=.20,
                    lamps=[((0, 2.50, .95), .35, (.55, .38, .22)), ((-1.3, 1.2, 2.2), .60, (.85, .58, .34)), lantern])}


LAMPS = [((0, 2.50, .95), .35, (.55, .38, .22)), ((-1.3, 1.2, 2.2), .60, (.90, .62, .36))]
