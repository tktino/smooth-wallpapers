# Drawn icons

Every app is a thing of its own: its own outline, several colors, layers with light and shadow. All drawn here, nothing traced. No logo of another company is in it or gets redrawn.

`icons.js` has the first 20 apps, `icons2.js` the next 40. A layer names its **role** (body, second body, accent, light, deep, soft), not its color. So one drawing serves every look: `loose` without a plate, `night` on a dark tile, `gloss` on a tile in the color of the app, `tone` in the colors of a wallpaper.

`sheet60.html` shows all 60, `gloss.html` the three other looks, `test.html?a=20&z=30` ten apps large and at 48 pixels on several wallpapers, `homes.html` four homes. The homes and the 48 pixel rows need wallpapers beside them as `a.webp` to `d.webp` and `busy.webp` (branch `modern-rooms`, and the aquarium).

**Apps without a drawing** keep their own icon in their own colors, cut to our outline (`brand()`). The seven in the homes are made up.

**Contrast** (`check.html`): along the outline of each drawing, how much stands out at least 3 to 1 from what lies beside it. Every app reaches 60 percent or more in every look. `loose` and `tone` have a rim for that, one for each ground: thin and dark on a light wallpaper, stronger on a middle one, light on a dark one. So the app must say which of the three it is (last argument of `icon()`: `light`, `middle` or `dark`). Measured on plain light, middle and dark, not on a real busy picture.

## drawings.json, for the app

Written by `export.html` out of the drawings; do not change it by hand. The page also reads the file again, knowing nothing else, and compares the result with the drawings in all looks: the same, but for a few dots at the edge of the ball of Sports. The shadows of the layers are left out of that comparison.

- **Space:** 108 by 108 units, `outline` is our tile.
- **`jobs`**: one entry for each app, with its own colors `a`, `b`, `c` and its `layers`, from back to front. A layer is a `path`, `rect` [x, y, width, height, corner], `circle` [x, y, radius], `ellipse` [x, y, radius x, radius y] or a `group` of layers.
- **On a layer:** `fill` and `line.color` name a role, or are a color when they begin with `#`. Lines have round ends and corners, unless `line.flat` (then flat ends). `opacity`. `turn` [degrees, x, y], clockwise around that point. `clip`: cut to the job's `clip` shape. `shadow`: the layer, or the group as a whole, throws the `shadow` of the file; it always falls down the screen, also inside a turned group.
- **The color of a role** is the first found of: `looks[look].jobs[app]`, `looks[look].colors`, `jobs[app].colors`, `colors`. Always two: a gradient over the box of that one shape without its line, from and to as in `gradient`. Eight digits are red, green, blue, opacity.
- **A look** may have a `tile` (its own, or one for each app), `edge`, `shine` [color, opacity, place from top to bottom], `scale` around the middle and `rim`.
- **`rim`:** around the whole drawing together, behind it, `width` in units.
- **`tone`** has places and no colors: `t0` very light, `t1` light, `t2` middle, `t3` deep, `t4` the dark ground, `t5` deepest color that still shows. The app fills them from the wallpaper.

## Two more families, all 60 apps each

- **Enamel** (`enamel.js`, `enamel.webp`): flat colors in cells with a gold line between them, no tile.
- **Cut paper** (`paper.js`, `paper.webp`): a tile of colored sheets with a hole that fits the app, the thing in it, grain, a shadow under each sheet.

Both have drawings of their own; they are not the first 60 in other colors. `family.html?f=enamel` (or `paper`, with `&rows=1` for 48 pixels) shows them, `homes2.html` four homes. `small.webp` has the 48 pixel rows.

`enamel(name, bare, ground)` and `paper(name, bare, ground)`: the ground is `light`, `middle` or `dark` as above. It changes only the edge: a darker edge around the gold on a middle wallpaper, and for paper a thin deep or light sheet under the tile.

**Contrast** (`check2.html`, takes minutes): the outline of every app in both families stands out 3 to 1 on 60 percent or more, on plain light, middle and dark. For paper the thing in the hole is measured against the sheets too: 47 of 60 reach 60 percent, 13 are under it (lowest Calm and Maps with 22, Notes 31, Calendar 38). The shadow helps there and they were clear by eye at 48 pixels.
