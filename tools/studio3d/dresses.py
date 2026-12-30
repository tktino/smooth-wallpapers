"""What icons, widgets and the dock of every room are made of. stuff: what plates are made of, in the words of studio.metal; P is a place on it, another one for every plate.
ring: a rim round every icon. trim: a thin edge round widgets, with its color and width."""

BRASS, CHROME, INK = "steel(float3(1.0, .62, .20), .22)", "steel(float3(.95, .95, .97), .06)", "lacquer(lin(0x15110F), .03)"
lac = lambda h, r=.05: f"lacquer(lin(0x{h}), {r})"
vel = lambda h: f"velvet(P, lin(0x{h}), .8)"
mar = lambda a, b, much=.7: f"marble(P, lin(0x{a}), lin(0x{b}), 1.1, {much})"
tra = lambda h: f"travertine(P, lin(0x{h}))"
pla = lambda h: f"plaster(P * 1.6, lin(0x{h}), .7)"
bur = lambda a, b: f"burl(P * .8, lin(0x{a}), lin(0x{b}))"
woo = lambda a, b: f"wood(P * .7, lin(0x{a}), lin(0x{b}))"
clo = lambda h: f"cloth(P, lin(0x{h}))"
ter = lambda a, b, c, d: f"lacquer(terrazzo(P * .8, lin(0x{a}), lin(0x{b}), lin(0x{c}), lin(0x{d})), .08)"

DRESSES = {}


def dress(ident, name, about, wall, tags, shape, font, corner, day, night):
    """day, night: ink, panel, accent, sign, stuff, ring, trim"""
    keys = ("ink", "panel", "accent", "sign", "stuff", "ring", "trim")
    DRESSES[ident] = dict(name=name, about=about, wall=wall, tags=tags, shape=shape, font=font, corner=corner, day=dict(zip(keys, day)), night=dict(zip(keys, night)))


dress("cobalt-room", "Cobalt Room", "One blue on every wall, and an orange that does not care.", "A room in one blue, with a large orange lamp in its doorway.", ["blue", "orange", "velvet", "color", "bold"], "Smooth", "Space Grotesk", 30,
      ("#0E1A6E", "#EDEFFB", "#D9430A", "#FFFFFF", [lac("1B2FD0"), vel("1B34C8"), lac("A63C09", .02)], None, None),
      ("#F2F3FF", "#0D1763", "#FF8A4A", "#FFE6D6", [lac("1A33C3"), vel("2D53FF"), lac("99340A", .02)], None, None))
dress("sorbet-cutouts", "Sorbet Cutouts", "Three painted shapes that wandered into a peach room.", "Mint, raspberry and blue, cut out large and left standing in the sun.", ["pastel", "peach", "mint", "pink", "shapes", "fun"], "Circle", "Nunito", 36,
      ("#5A2430", "#FBE9DA", "#C03350", "#4A1C28", [pla("A9DDB4"), pla("F6A9B4"), pla("9CCDEE"), pla("FBD08A")], None, None),
      ("#FFEDE0", "#4A2A30", "#FFA9A0", "#FFF3E8", [pla("2E6B4C"), pla("9A2C46"), pla("245C8A"), pla("8A5418")], None, None))
dress("rose-marble", "Rose Marble", "Veined stone, soft pink, and one red lamp.", "A kitchen of pink and marble. The red lamp is the only one who is loud.", ["marble", "pink", "red", "lamp", "kitchen", "stone"], "Soft", "Lora", 26,
      ("#4A1E28", "#F8ECE9", "#B0141C", "#5A0E18", [mar("F6ECE8", "A8848C", .55), mar("F3E4E0", "A8848C", .5), pla("F2C4BF")], None, ("#D9A06A", 1.1)),
      ("#FBEAE6", "#4C2029", "#FF9A8E", "#FFEFEA", [lac("8E1019", .03), lac("6E2A34"), lac("A8323A", .04)], None, ("#D9A06A", 1.1)))
dress("emerald-lounge", "Emerald Lounge", "Green velvet, black lacquer, brass. Dinner is at nine.", "A lounge that dresses up: velvet, brass and black.", ["green", "emerald", "velvet", "brass", "lounge", "dark"], "Circle", "Lora", 28,
      ("#0B3A28", "#EDF2EA", "#8A5A10", "#FFF3D6", [vel("0E7A4C"), vel("0B6640"), lac("0A5A38")], BRASS, ("#C8923E", 1.4)),
      ("#F2EFDC", "#0C2A1E", "#F0BE66", "#FFE9B8", [vel("0A5836"), lac("0E1512"), vel("084A2E")], BRASS, ("#C8923E", 1.4)))
dress("oxblood", "Oxblood", "Red over red, polished until it answers.", "A red arch before a fluted red wall, and one pale ball.", ["red", "burgundy", "arch", "gloss"], "Circle", "Space Grotesk", 30,
      ("#4A070D", "#F9ECE8", "#A5121C", "#FFF1EC", [lac("8E101A", .02), lac("6E0F16", .02), lac("A5121C", .02)], None, None),
      ("#FFECE6", "#3E080D", "#FF9A8A", "#FFE3DA", [lac("6A0C14", .02), lac("4A0A10", .02), lac("7E0E18", .02)], None, None))
dress("quiet-arches", "Quiet Arches", "Cut stone, one after the other, down to the light.", "Arches of travertine that lead to a small warm light.", ["travertine", "stone", "arch", "beige", "calm", "warm"], "Arch", "Lora", 28,
      ("#43301F", "#F5EBDD", "#9A5522", "#42301F", [tra("DCC099"), tra("C5A377"), pla("E7D1B1")], None, None),
      ("#F8EBD8", "#3A2B1E", "#F2B676", "#FBEBD2", [tra("6A4E34"), tra("5A402A"), pla("54402E")], None, None))
dress("butter-check", "Butter Check", "Butter walls, a checkered floor, and a very good tower.", "A tower of glossy rings on a checkered floor.", ["yellow", "checkerboard", "black and white", "fun", "retro"], "Circle", "Inter", 28,
      ("#241A0E", "#FFF3D2", "#B8280F", "#1C1510", [lac("F6EEDF"), lac("F6CB5C"), lac("F9DF98")], None, ("#1C1510", 1.6)),
      ("#FFF0CC", "#2A2016", "#F7C64E", "#FFF1D2", [lac("17120F"), lac("5E4408"), lac("7A1C10")], None, ("#F0C45A", 1.2)))
dress("ombre-drape", "Ombre Drape", "A curtain that starts as air and ends as ink.", "Blue that deepens down a curtain, and a lamp the color of tomatoes.", ["blue", "lilac", "curtain", "gradient", "lamp", "red"], "Smooth", "Nunito", 32,
      ("#1C2A6A", "#EEF0FB", "#C8341C", "#FFFFFF", [lac("4C6CC8"), lac("7A60BE"), lac("2E4CAE")], None, None),
      ("#F0F0FF", "#1A2360", "#FF9478", "#FFEDE4", [lac("20348C"), lac("4C3690"), lac("162468")], None, None))
dress("seventies-swirl", "Seventies Swirl", "Tufted waves, burl wood, and a lamp like a small moon.", "A tufted arch in caramel and rust, with a globe lamp before it.", ["70s", "retro", "orange", "brown", "burl", "swirl"], "Soft", "Nunito", 30,
      ("#4A2110", "#FBEBCF", "#A8441A", "#43200E", [lac("F0B048"), lac("F3DDB4"), lac("EE9A58")], None, None),
      ("#FCEBCB", "#45200F", "#F6B24A", "#FFEBC8", [bur("2E1208", "7A4018"), lac("7A2A12"), lac("8A4A10")], None, None))
dress("liquid-chrome", "Liquid Chrome", "A mirror that melted, and liked it.", "Liquid metal in a lilac room, with one bright green ball.", ["chrome", "silver", "lilac", "y2k", "liquid", "glossy"], "Circle", "Space Grotesk", 34,
      ("#2A2648", "#EFEDF7", "#5A3AB8", "#241F42", [lac("DCD8EC", .02), lac("CFC6EA", .02), lac("E8D4E4", .02)], CHROME, ("#D8DAE4", 1.6)),
      ("#F3F0FF", "#26223F", "#DDF75A", "#F4F1FF", [lac("2E2A50", .02), lac("3E2C62", .02), lac("26304E", .02)], CHROME, ("#A6A8BC", 1.4)))
dress("shell-room", "Shell Room", "A velvet seat that thinks it is a pearl.", "A shell of blush velvet, wide enough for two.", ["pink", "blush", "shell", "velvet", "brass", "soft"], "Flower", "Nunito", 34,
      ("#5E231E", "#FCEAE4", "#B0342C", "#561C18", [lac("F6BFB0", .12), lac("F9D2C4", .12), lac("F2AC9C", .12)], None, ("#D9A06A", 1.2)),
      ("#FFEAE2", "#54231F", "#FFB49C", "#FFEBE2", [lac("9A3C34", .12), lac("7E2C28", .12), lac("8A2430", .12)], None, ("#D9A06A", 1.2)))
dress("sunset-steps", "Sunset Steps", "Walls the color of late afternoon, and a way up.", "Pink, orange and violet walls under an open sky.", ["pink", "orange", "purple", "stairs", "sky", "architecture"], "Square", "Space Grotesk", 18,
      ("#4A1440", "#FFEFE0", "#C02A5A", "#FFFFFF", [pla("D43A68"), pla("7A3EB4"), pla("C84E10")], None, None),
      ("#FFEBDD", "#3E1440", "#FFAE5A", "#FFF0E0", [pla("8E1E48"), pla("4A2280"), pla("8E3A0C")], None, None))
dress("olive-linen", "Olive and Linen", "Pleats, reeded oak, and a green that stays calm.", "A pleated lamp on reeded wood, in a room of olive.", ["olive", "green", "lamp", "wood", "linen", "midcentury"], "Soft", "Lora", 24,
      ("#33340F", "#F5EFDD", "#96481A", "#FFF6E0", [lac("5E6128", .2), woo("7A4420", "9A5E30"), lac("A5531E", .1)], None, None),
      ("#F7EFD8", "#2E3014", "#EDB25E", "#FBEBCB", [lac("5B6122", .2), woo("3E2010", "6A3C1C"), lac("6E3412", .1)], None, None))
dress("amber-glass", "Amber Glass", "Blown glass with a small fire inside.", "Amber glass stacked on a brass foot, with a light inside.", ["amber", "glass", "brown", "brass", "glow", "warm"], "Circle", "Lora", 32,
      ("#4A2209", "#FAEBD6", "#9C4A0C", "#FFF1D8", [lac("9A4E10", .01), lac("7E3A0A", .01), lac("8A4A1A", .01)], BRASS, ("#C8923E", 1.2)),
      ("#FDEBD0", "#38190A", "#FFB04E", "#FFE8C2", [lac("5E2A08", .01), lac("4A1E08", .01), lac("6E380C", .01)], BRASS, ("#C8923E", 1.2)))
dress("lilac-squiggle", "Lilac Squiggle", "A straight line had enough.", "A glossy red squiggle in a lilac room.", ["lilac", "purple", "red", "squiggle", "gloss", "fun"], "Smooth", "Space Grotesk", 34,
      ("#371C66", "#F3ECFC", "#B80F22", "#3A1A6E", [lac("B192E4"), lac("F3ABCB"), lac("D0BFF8")], None, None),
      ("#F5EDFF", "#2E1A54", "#FF8A98", "#FFF0F2", [lac("4A2C86"), lac("960E1C", .02), lac("3A2070")], None, None))
dress("onyx-glow", "Onyx Glow", "Honey stone with a light behind it.", "A disc of honey onyx, lit from behind.", ["onyx", "stone", "gold", "black", "glow", "dark"], "Circle", "Lora", 28,
      ("#3A1C08", "#FBEACB", "#9A4A0E", "#3A1A06", [mar("F6D294", "B8641C", .8), mar("F9DDAA", "C87828", .7), mar("F2C684", "A8581C", .7)], BRASS, ("#C8923E", 1.3)),
      ("#FCEACA", "#1E1410", "#F6B65A", "#FFDFA0", [mar("1C1512", "7A5028", .5), lac("0E0B0A", .02), mar("241812", "7A5028", .5)], BRASS, ("#C8923E", 1.3)))
dress("pool-house", "Pool House", "Pink walls, still water, nobody else around.", "A pink wall, an open sky and still water.", ["pool", "pink", "turquoise", "summer", "sky", "tiles"], "Smooth", "Nunito", 32,
      ("#0C4650", "#EAF7F4", "#C2413C", "#FFFFFF", [lac("127E82"), lac("C4504A"), lac("0E6C78")], None, None),
      ("#E9FAF7", "#0C353E", "#FFA79E", "#EFFFFB", [lac("0E555A"), lac("86322E"), lac("0A4450")], None, None))
dress("moss-and-concrete", "Moss and Concrete", "Hard edges, and something soft that moved in.", "A ring of concrete with moss in its lap.", ["concrete", "moss", "gray", "green", "raw", "nature"], "Soft", "Inter", 22,
      ("#23292A", "#ECEEEA", "#3F6A1C", "#22292A", [pla("C6C8C2"), pla("D6D7D1"), pla("B9C6A0")], None, None),
      ("#EEF0EA", "#262B2C", "#A9D05A", "#F1F3EC", [pla("3E4445"), pla("34502A"), pla("2E3334")], None, None))
dress("paper-moon", "Paper Moon", "Folded paper, oak, and a light you can sleep beside.", "Three paper lanterns, one on the other, before slats of oak.", ["paper", "lantern", "oak", "wood", "warm", "calm"], "Circle", "Nunito", 34,
      ("#43301C", "#FAF1E0", "#96561C", "#3E2A18", [clo("F6ECD8"), woo("D2A878", "E2BE90"), clo("EFE0C4")], None, None),
      ("#FBEFD9", "#382616", "#FFC477", "#FFEFD2", [woo("4A2C16", "6E4626"), clo("5A3E24"), woo("38200E", "583618")], None, None))
dress("cloud-chair", "Cloud Chair", "The softest seat in the house is already yours.", "A large soft chair, with a round orange cushion.", ["cream", "boucle", "chair", "soft", "beige", "cozy"], "Smooth", "Nunito", 36,
      ("#4A3426", "#F9F1E6", "#AE4220", "#4A2E20", [clo("F5EDE0"), clo("EADBC8"), vel("F0C4A8")], None, None),
      ("#FAF0E4", "#40302A", "#FFA47C", "#FFF1E4", [vel("8E3A1C"), clo("5E483C"), clo("4C3A32")], None, None))
dress("burl-and-black", "Burl and Black", "Wood with a wild grain, and black that keeps it in line.", "A dome of brass on a black table, with burl behind it.", ["burl", "wood", "black", "brass", "office", "dark"], "Soft", "Inter", 20,
      ("#2E170A", "#F7EBDB", "#A2400F", "#FFF0DA", [bur("4A2410", "7E4620"), INK, bur("3E1C0C", "6E3A18")], None, ("#C8923E", 1.0)),
      ("#FAEBD8", "#1A1210", "#F2A95A", "#FFE6C4", [INK, bur("2A1208", "5A2E12"), lac("7E2410", .03)], None, ("#C8923E", 1.0)))
dress("plum-theater", "Plum Theater", "Heavy curtains, low light, first row.", "A curved velvet sofa before a plum curtain, and three glass moons on a brass stem.", ["plum", "purple", "velvet", "pink", "curtain", "brass"], "Circle", "Lora", 30,
      ("#4A1038", "#FAEBF3", "#A81C56", "#FFF0F4", [vel("9A1E58"), vel("6E1A52"), lac("84164A")], None, ("#C8923E", 1.2)),
      ("#FFEAF3", "#3A1030", "#FFB46E", "#FFE9DC", [vel("6E1244"), vel("4A1240"), lac("5A1036")], None, ("#C8923E", 1.2)))
dress("stripe-pop", "Stripe Pop", "A ball, a cone, a drum. Grown-ups may play too.", "Building blocks for grown-ups before a striped wall.", ["stripes", "blue", "red", "yellow", "shapes", "playful"], "Circle", "Space Grotesk", 26,
      ("#12295E", "#F6F1E4", "#CC2712", "#FFFFFF", [lac("2A5CC0"), lac("CC2A14", .02), lac("18784C")], None, None),
      ("#F8F2E2", "#142A60", "#FFC93A", "#FFF6E0", [lac("173A86"), lac("8A170C", .02), lac("0E5234")], None, None))
dress("glass-block", "Glass Block", "A sunset, kept in cubes.", "Glass blocks with a sunset behind them.", ["glass", "80s", "coral", "blue", "gradient", "glow"], "Square", "Space Grotesk", 22,
      ("#16364C", "#EEF4F6", "#C23A1A", "#FFFFFF", [lac("2F6A90", .01), lac("C24A34", .01), lac("4A5E9E", .01)], None, ("#FFFFFF", 1.4)),
      ("#EEF6FA", "#142C40", "#FF9C84", "#FFF1EA", [lac("1C4866", .01), lac("8E2C1E", .01), lac("323E78", .01)], None, ("#B8CCD8", 1.0)))
dress("mint-terrazzo", "Mint Terrazzo", "Chips of everything, polished flat.", "Terrazzo steps and a round apricot moon, in mint.", ["mint", "green", "terrazzo", "apricot", "fresh", "stone"], "Soft", "Nunito", 28,
      ("#123F34", "#F1F8F2", "#B84A20", "#0F3A30", [ter("F6F0E8", "F3CDBA", "BFDCCF", "D8D2CA"), lac("A9DDC8"), lac("F8C2A2")], None, None),
      ("#EFFAF3", "#12382E", "#FFB08A", "#F2FFF8", [lac("1A5C4C"), ter("1C4A3E", "2A6A58", "3A5A4E", "163C32"), lac("8A3E1C")], None, None))

# The icon set that a theme brings along
ICONS = {"cobalt-room": "drawn-color", "quiet-arches": "drawn-gold", "lilac-squiggle": "drawn", "olive-linen": "enamel", "rose-marble": "enamel", "emerald-lounge": "velvet-and-brass",
         "stripe-pop": "little-town", "pool-house": "pink-plaster", "onyx-glow": "drawn-night",
         "butter-check": "balancing-act", "sorbet-cutouts": "toy-shelf", "shell-room": "pastel-shelf", "liquid-chrome": "bright-metal",
         "plum-theater": "glass-shelf",
         "burl-and-black": "gold-and-black", "oxblood": "soft-glow", "ombre-drape": "blue-studio", "sunset-steps": "building-blocks"}
