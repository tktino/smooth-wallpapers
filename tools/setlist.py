"""The icon sets, in the order in which people see them. tools/sets.py paints them.
A set is a hand (tools/hands.py), a material (tools/stuff.py), an outline and its colors. Two sets differ in at least two of
the first three: a new color alone is no new set. for_whom is one sentence, for us: who would love it. No name, no set."""
W = "#FFFFFF"
ICONS = []


def icons(ident, name, about, for_whom, tags, hand, stuff, shape, corner, font, edge, day, night, **more):
    """day, night: grounds (a plate each), other colors of the material, colors of the sign, what stands behind the picture,
    then the card that widgets are made of: ground, other colors, ink, accent. edge: seam, rim or plain, its color by day and at night, its width."""
    f = lambda v, c: dict(ground=v[0].split(), more=v[1].split(), sign=v[2].split(), back=v[3],
                          card=dict(ground=v[4], more=v[5].split(), ink=v[6], accent=v[7], edge=[edge[0], c, edge[2] if len(edge) > 2 else 1.0]))
    c = edge[1].split()
    ICONS.append(dict(id=ident, name=name, about=about, tags=tags.split(", "), hand=hand, stuff=stuff, shape=shape, corner=corner, font=font,
                      day=f(day, c[0]), night=f(night, c[-1]), **more))


icons("sunday-mending", "Sunday Mending", "Every app is sewn on, with a turned edge.", "Whoever keeps a tin of buttons.",
      "embroidery, denim, thread, sewing, blue, cozy", "satin", "denim", "Soft", 22, "Nunito", ("seam", "#E3A04A", 1.3),
      ("#24406E #2E5288 #1C2F52", "", "#FFF6E4 #F0A63C", "#E8E2D6", "#1E3862", "", W, "#FFD08A"),
      ("#14243F #1B3052 #0F1A2E", "", "#F6E3C2 #D98A2C", "#11151E", "#111E36", "", "#F2F5FF", "#FFC070"), rough=.05)
icons("save-point", "Save Point", "Sixteen dots across, and a hard shadow.", "Whoever still knows the sound of a cartridge.",
      "pixel, 8 bit, retro, game, dots, sky", "pixel", "dots", "Square", 6, "Space Grotesk", ("rim", "#4E5AC0 #3A3480", 3.0),
      ("#2B3A9E #7A2E8C #0E6A78 #9A2C3E", "#5A3FB0 #A8327A", "#FFE77A #150F33", "#DDE3F6", "#2B3690", "#34409C", W, "#FFE77A"),
      ("#10163E #2C1238 #06303A #3A1220", "#241A5E #4A1A4E", "#FFD95E #04040C", "#0B0D1A", "#141A46", "#1A2050", "#F2F0FF", "#FFD95E"), thick=0, bevel=0)
icons("candy-shop", "Candy Shop", "Blown up, glossy, and slightly too sweet.", "Whoever picks the pink one.",
      "candy, balloon, glossy, pink, bright, fun, cute", "puffy", "lacquer", "Circle", 34, "Nunito", ("plain", W),
      ("#FFE2EC #FFEFD2 #DDF2FF #E4F7DF", W, "#B4005A", "#FFF3F6", "#FFE3EB", W, "#4A1026", "#B8104A"),
      ("#5A1636 #5E3A10 #123E62 #1C4A26", W, "#FF9CC0", "#1A0D14", "#4A152E", W, "#FFF0F5", "#FF9CC0"), bevel=1.3)
icons("closing-time", "Closing Time", "Glass tubes, a dark wall, one light left on.", "Whoever walks home the long way.",
      "neon, night, light, dark, bar, city", "neon", "concrete", "Smooth", 28, "Space Grotesk", ("rim", "#FF5D8F #FF3F7F", 1.0),
      ("#3A3446 #2E3A4C #433440", "", "#FF6A9C", "#C9C4D2", "#3A3446", "", W, "#FFA9C6"),
      ("#15111C #101722 #1A1018", "", "#FF3F7F", "#07060A", "#17121F", "", "#FFF2F8", "#FF86B0"), rough=.05)
icons("cut-paper", "Cut Paper", "Three sheets, three pairs of scissors.", "Whoever is good with glue.",
      "paper, layers, craft, orange, warm, cutout", "paper", "sheet", "Flower", 24, "Nunito", ("plain", W),
      ("#FFF3DE #FFE6D0 #E9F2E6", "", "#B02A12 #F9BE66 #2F8F8A", "#F3E4CC", "#FFF6E6", "", "#3B2417", "#B23A1B"),
      ("#2A2140 #1E2C42 #3A2036", "", "#FFB48A #A83C20 #5A2A48", "#0F0C16", "#2C2342", "", "#FFF2E4", "#FFAA7E"))
icons("grandmas-sweater", "Grandma's Sweater", "The signs are knitted in, stitch by stitch.", "Whoever is cold in July.",
      "knit, wool, sweater, cozy, winter, red, green", "knitted", "knit", "Soft", 30, "Nunito", ("plain", W),
      ("#B23A32 #2F6B4F #2F5488 #8A3A6A", "", "#FFF4DE", "#EADFCB", "#EFE3CC", "", "#3A2618", "#A8321E"),
      ("#6E1F1C #1D4634 #1C3560 #542040", "", "#FFE6BC", "#1B1512", "#4A1D1C", "", "#FFEEDC", "#FFB48A"), rough=.055, zoom=3.0)
icons("drawing-office", "Drawing Office", "Center lines, measured twice.", "Whoever owns three rulers.",
      "blueprint, plan, blue, lines, architect, technical", "plan", "ruled", "Square", 14, "Space Grotesk", ("rim", "#CFE4FF #7CA8E0", .8),
      ("#1756B8 #1A5CC2", W, "#FFFFFF #CFE4FF", "#DCE6F4", "#1654B2", W, W, "#D6E8FF"),
      ("#0A2A60 #0C2F6A", "#9CC0F0", "#E4F0FF #7FAEEA", "#050B18", "#0C2C64", "#7FA8E0", "#EAF3FF", "#9CC8FF"), thick=0)
icons("type-case", "Type Case", "Cut into wood, red at the bottom.", "Whoever smells books before reading them.",
      "wood, carved, oak, natural, warm, letterpress", "cut", "wood", "Arch", 20, "Lora", ("plain", W),
      ("#DDB787 #D2A874 #E2C094", "#A87A48", "#8E1E12", "#EFE6D8", "#DDB787", "#A87A48", "#2E1A08", "#7A2A0A"),
      ("#5A3818 #4E3014 #64401E", "#2A1608", "#FFC46A", "#130E09", "#40280F", "#241206", "#FFF0D8", "#FFBE74"), rough=.045)
icons("second-period", "Second Period", "Chalk, with the dust that comes with it.", "Whoever sat by the window.",
      "chalk, school, board, green, drawing, black", "chalk", "slate", "Square", 16, "Nunito", ("rim", "#B07A46 #7E5228", 3.0),
      ("#2E4A3E #33413C #2A3A4A", "#DDE6DE", W, "#E3E2D8", "#2B3B36", "#B8C4BA", "#F8FAF2", "#FFE07A"),
      ("#16261F #1A2320 #141D28", "#A8B4AA", "#FFF3BE", "#0A0D0C", "#151E1B", "#6E7A70", "#F2F6EC", "#FFD95E"))
icons("good-brooch", "The Good Brooch", "Green glass between golden wires.", "Whoever inherited something small and heavy.",
      "enamel, gold, jewel, green, elegant, vintage", "enamel", "lacquer", "Gem", 26, "Lora", ("rim", "#E0B45C #C8963E", 1.6),
      ("#12454E #0F3E5A #3E1F4E", W, "#FFD98A #1E8C86", "#EEE6D8", "#12454E", W, "#FFFAEC", "#FFDC94"),
      ("#0A2A30 #092638 #27122F", W, "#F0C468 #14645E", "#090B0C", "#0A2A30", W, "#FFF6DE", "#F0C468"), bevel=1.3)
icons("sunday-paper", "Funny Pages", "Printed in dots, a little off the line.", "Whoever read the comics first.",
      "comic, halftone, dots, print, retro, yellow", "halftone", "sheet", "Circle", 12, "Space Grotesk", ("rim", "#17130F #FFE85A", 1.4),
      ("#FFF3C8 #FFE0DC #D9F0F8", "", "#17130F #E8402E", "#FFF9EA", "#FFF6D8", "", "#17130F", "#B8241A"),
      ("#1E2A7A #6A1444 #0A4456", "", "#FFE85A #F2487A", "#0C0D16", "#1A2468", "", W, "#FFE85A"), thick=0)
icons("wet-clay", "Wet Clay", "Pressed in with a stamp, dried in the sun.", "Whoever has a bowl that is not round.",
      "clay, pottery, terracotta, beige, earth, calm", "pressed", "clay", "Pebble", 30, "Lora", ("plain", W),
      ("#E2B08A #D9A07A #E8C09C", "", "#4A1E0E", "#F4E8DA", "#E8C09C", "", "#35200A", "#8A2A0A"),
      ("#6E4230 #5E3828 #7A4C36", "", "#FFDDB8", "#15100C", "#4E2E1C", "", "#FFF0E0", "#FFB684"), rough=.045, card_stuff="slab")
icons("street-number", "Street Number", "White on enamel, one chip in the corner.", "Whoever likes a sign that means it.",
      "enamel, red, simple, classic, bold, clear", "solid", "lacquer", "Smooth", 20, "Inter", ("rim", W, 1.6),
      ("#C8261C #1F4E9E #1E6A44", W, W, "#ECEAE4", "#FBF9F3", W, "#1C1614", "#B81F16"),
      ("#7E130D #112E62 #0F4028", W, "#FFF2E2", "#0D0B0B", "#26201E", W, "#FFF6EE", "#FF9C8C"), bevel=1.2)
icons("ink-and-rain", "Ink and Rain", "One brush, no second try.", "Whoever writes letters by hand.",
      "brush, ink, watercolor, paper, art, calm", "brush", "watercolor", "Pebble", 28, "Lora", ("plain", W),
      ("#A9C9E4 #E9C0C4 #C4DDB4 #EAD8A4", "#FBF7EE #F6E4D8", "#17161C", "#F4EFE4", "#D2E2EE", "#FAF6EC #F0E4DC", "#1E2638", "#96284A"),
      ("#24405E #5A2A3C #26442E #5E421C", "#10131E #1E2A4A", "#FFF7E8", "#0E1018", "#1E3450", "#141C2C #3A2440", "#F6F4EC", "#FFB0BE"), bevel=.5, rough=.05)
icons("frozen-lake", "Frozen Lake", "Clear pieces on black ice.", "Whoever skates before the others are up.",
      "ice, glass, winter, blue, cold, clear", "glass", "ice", "Hexagon", 28, "Inter", ("rim", "#FFFFFF #8CCBE6", 1.2),
      ("#123F60 #16456A #1C4076", "#CFEBF8", W, "#E4F0F6", "#C2E0EE", "#F6FCFF", "#12283A", "#9A1E48"),
      ("#0E2C40 #0A2636 #143050", "#8CC8E0", "#F2FCFF", "#071016", "#12344A", "#4E8CAA", "#F0FAFF", "#9BE4FF"), rough=.05)
icons("front-desk", "Front Desk", "A thin gold line on white stone.", "Whoever checks out late.",
      "marble, gold, thin, elegant, hotel, minimal", "hair", "marble", "Circle", 20, "Lora", ("rim", "#C8A468 #B8945A", 1.1),
      ("#EFEDE8 #F3F0EA #E9E9EA", "#A09A92", "#6E430A", "#DAD6CF", "#F3F1EC", "#A8A39C", "#1F1E22", "#8E5A12"),
      ("#26262C #2C2A30 #202228", "#8A7A5E", "#F2CE8A", "#101014", "#232329", "#8A7A5E", "#F8F4EA", "#EBC27C"), bevel=.9)
icons("pit-lane", "Pit Lane", "Orange on carbon, nothing that weighs anything.", "Whoever brakes late.",
      "carbon, racing, sport, orange, black, tech", "line", "carbon", "Smooth", 22, "Space Grotesk", ("rim", "#E8502A", 1.3),
      ("#33363D #2B2E35", W, "#FF9A5C", "#DADCE0", "#34373E", "", W, "#FFA07C"),
      ("#1B1D22 #16181C", W, "#FF7A36", "#0B0C0E", "#1B1D22", "", "#F6F7F9", "#FF8A5C"), rough=.05)
icons("two-of-a-kind", "Two of a Kind", "A line, and one quiet color behind it.", "Whoever wants it tidy, with a smile.",
      "two tone, light, blue, clean, simple, soft", "two", "sheet", "Leaf", 28, "Inter", ("plain", W),
      ("#FFFFFF #F2F5FF", "", "#1B2A6B #9DBBFF", "#E2E8F8", "#FAFBFF", "", "#131D4D", "#2D49C4"),
      ("#1A2142 #161D3A", "", "#E6ECFF #3D55B4", "#0A0D1A", "#1A2142", "", "#F2F4FF", "#A9C0FF"))
icons("warm-tabby", "Warm Tabby", "Fur you can almost hear.", "Whoever cannot get up because of the cat.",
      "cat, tabby, fur, animal, pet, cute, brown", "puffy", "tabby", "Smooth", 36, "Nunito", ("plain", W),
      ("#A06C3C #AA7644 #966236", "#4A2A14 #DDB27C", "#FFE9D6", "#F1E7D6", "#DDB484", "#B4844E #EED2A8", "#2C1C0E", "#7A260A"),
      ("#5E3E22 #664628 #56381E", "#1E120A #96703E", "#FFC8B4", "#17120E", "#4A3824", "#2E2114 #6A5438", "#FFF2DE", "#FFBE7E"), rough=.05)
icons("donut-morning", "Donut Morning", "Chocolate on icing. Sprinkles included.", "Whoever has breakfast twice.",
      "donut, sprinkles, chocolate, sweet, pink, food, cute", "raised", "sprinkles", "Circle", 34, "Nunito", ("plain", W),
      ("#F9B4CB #FBE8CE #BDE6DC #D8C8F2", "#FFFFFF #F2C230 #3E8FD6 #E5484D #4FB06A", "#4A1E12", "#FFF1E6", "#FFE0EA", "#FFFFFF #F6D77A #9CC4EA #F0A0A4", "#3E1A26", "#A01E50"),
      ("#7E2848 #5E341C #1A524C #44302E", "#FFFFFF #F2C230 #7CC0F2 #FF8A8E #8EE0A0", "#FFF0DC", "#1E1218", "#4E1A30", "#7A3450 #7A5A2A #3A5A7A #7A3A40", "#FFF2F5", "#FFB0CC"), bevel=1.4, rough=.06)
icons("little-galaxy", "Little Galaxy", "Cut out of the night, with stars left in.", "Whoever stays outside a little longer.",
      "space, stars, galaxy, night, purple, blue", "solid", "stars", "Drop", 32, "Space Grotesk", ("plain", W),
      ("#2A3C8E #5A2E8A #1D5C80 #7E2C66", "#8FA6F2 #FFE2B8", "#FFF6DC", "#D6DBF2", "#22347C", "#4C62B8 #FFE2B8", W, "#FFD98A"),
      ("#0B1030 #1E0E34 #08202E #2A0E24", "#5468C0 #FFD9A0", "#FFE9B0", "#05060E", "#0A0F2A", "#26336E #FFD9A0", "#F2F4FF", "#FFCF7A"), rough=.05)
icons("stepping-stones", "Stepping Stones", "Pale stones in deep moss.", "Whoever talks to the fern.",
      "moss, green, garden, stone, nature, forest", "raised", "moss", "Clover", 28, "Lora", ("plain", W),
      ("#4E8A2E #5E8E30 #3E7A3C", "#A8C85A", "#F6F0E0", "#E6EAD8", "#E9EBDD", "#B8C89A", "#22301A", "#7A3A0A"),
      ("#24481A #2E501A #1C3E22", "#5E8A30", "#E6E0CC", "#0C120A", "#1A2C14", "#34502A", "#F4FAE6", "#C8E88A"), card_stuff="sheet")
icons("motherboard", "Motherboard", "Every sign is soldered.", "Whoever opens things to look inside.",
      "circuit, tech, computer, green, gold, geek", "enamel", "circuit", "Square", 16, "Space Grotesk", ("rim", "#E8C060 #B8903A", 1.2),
      ("#12694A #1A4E8A #7A2230", "#D8B45C", "#FFDF94 #0B3A2A", "#E0E8E2", "#0E5A40", "#3E8A62", W, "#FFE08A"),
      ("#083A28 #0C2A50 #46101A", "#A07A30", "#F4C968 #051E15", "#070D0A", "#072A1E", "#1C5A40", "#ECFFF4", "#F4C95A"), bevel=.8, rough=.05)
icons("block-print", "Block Print", "Cut in lino, printed on the kitchen table.", "Whoever has ink on the sleeve.",
      "linocut, print, paper, green, craft, folk", "linocut", "sheet", "Smooth", 14, "Lora", ("rim", "#1E3A34 #C8B68E", 1.2),
      ("#F2E8D4 #EFDCC0 #E2E8D8", "", "#1E3A34 #1E3A34", "#E4DAC4", "#F6EEDD", "", "#1B2A26", "#9A3216"),
      ("#1C332E #3A241C #22283A", "", "#F0E2C0 #C8B68E", "#0B100E", "#1C2E2A", "", "#F6EFDC", "#F0B070"), thick=0)
