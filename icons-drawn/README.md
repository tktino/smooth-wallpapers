# Drawn icons

Every app is a thing of its own: its own outline, several colors, layers with light and shadow. All drawn here, nothing traced. No logo of another company is in it or gets redrawn.

`icons.js` has the first 20 apps, `icons2.js` the next 40. A layer names its **role** (body, second body, accent, light, deep, soft), not its color. So one drawing serves every look: `loose` without a plate, `night` on a dark tile, `gloss` on a tile in the color of the app, `tone` in the colors of a wallpaper.

`sheet60.html` shows all 60, `gloss.html` the three other looks, `test.html?a=20&z=30` ten apps large and at 48 pixels on several wallpapers, `homes.html` four homes. The homes and the 48 pixel rows need wallpapers beside them as `a.webp` to `d.webp` and `busy.webp` (branch `modern-rooms`, and the aquarium).

**Apps without a drawing** keep their own icon in their own colors, cut to our outline (`brand()`). The seven in the homes are made up.

**Contrast** (`check.html`): along the outline of each drawing, how much stands out at least 3 to 1 from what lies beside it. Every app reaches 60 percent or more in every look. `loose` and `tone` have a rim for that, one for each ground: thin and dark on a light wallpaper, stronger on a middle one, light on a dark one. So the app must say which of the three it is (last argument of `icon()`: `light`, `middle` or `dark`). Measured on plain light, middle and dark, not on a real busy picture.

## drawings.json, for the app

Written by `export.html` out of the drawings; do not change it by hand. The page also reads the file again, knowing nothing else, and compares the result with the drawings in all looks: the same, but for a few dots at the edge of the ball of Sports. The shadows of the layers are left out of that comparison.

- **Shape:** format 1, as agreed with the worker who builds the reader. 108 by 108 units.
- **`jobs`:** for each app `name`, its `colors` and its `layers` from back to front. A layer is a `path`, `rect` [x, y, width, height, corner], `circle` [x, y, radius] or a `group` of layers.
- **On a layer:** `fill` or `line` (with `width`, round ends and corners) name a role, or are a color when they begin with `#`. `solid` is how much covers. `turn` [degrees, x, y], clockwise. `clip` is a path. `shadow`: the layer, or the group as a whole, throws a shadow down the screen.
- **The color of a role** is the first found of: `looks[look].jobs[app].colors`, `jobs[app].colors`, `looks[look].colors`, `colors`. Always two, from upper left to lower right. Eight digits are red, green, blue, opacity.
- **A look** may have `plate` (its own colors, or true and one for each app), `shine`, a `line` along the plate and `rim`. On a plate the drawing has .66 of its size.
- **`rim`:** around the whole drawing together, behind it: `width`, `color`, `solid` for a `light`, `middle` and `dark` ground.
- **`tone`** has places and no colors: `t0` very light, `t1` light, `t2` middle, `t3` deep, `t4` the dark ground, `t5` deepest color that still shows. The app fills them from the wallpaper.

## Two more families, all 60 apps each

- **Enamel** (`enamel.js`, `enamel.webp`): flat colors in cells with a gold line between them, no tile.
- **Cut paper** (`paper.js`, `paper.webp`): a tile of colored sheets with a hole that fits the app, the thing in it, grain, a shadow under each sheet.

Both have drawings of their own; they are not the first 60 in other colors. `family.html?f=enamel` (or `paper`, with `&rows=1` for 48 pixels) shows them, `homes2.html` four homes. `small.webp` has the 48 pixel rows.

One picture serves every ground: enamel has a dark edge around its gold, paper a deep and a light sheet under its tile.

**As pictures for the app:** `enamel/` and `paper/`, 60 WebP each, 432 by 432 on a clear ground, without the shadow on the wallpaper. `set.json` in each lists them with size and checksum and names the picture for each job, by day and at night. Written by `pictures.sh` and `sets.py`.

**Contrast** (`check2.html`, takes minutes): the outline of every app in both families stands out 3 to 1 on 60 percent or more, on plain light, middle and dark. For paper the thing in the hole is measured against the sheets too: 45 of 60 reach 60 percent, 15 are under it (lowest Calm and Maps with 22, Notes 31, Calendar 38). The shadow helps there and they were clear by eye at 48 pixels.

## Widgets for enamel and paper

`widgets.js`, `widgets.webp`, `widgets-weather.webp`: clock, date, battery (160 by 160), weather, music, notes (336 by 160). Each is a thing that shows its value: a pocket watch, a jar that fills, a plant with a leaf for every eighth of the battery, a landscape with seven kinds of weather. `widget(family, name, values)`.

**Checked** (`check3.html`): 144 texts, with long and low values and every weather: each at least 4.5 to 1 against what lies under it, none touches another or leaves the widget. The song, the artist and the notes were tried in one length only; the app must shorten longer ones.

## Two new families, all 60 apps each

- **A little town** (`town.js`, `town.webp`, `town-48.webp`): every app is a building of its own, seen from above. What stands on the roof says which app it is; some are the thing itself (calendar, files, radio, books, coffee, lighthouse). One thin dark edge.
- **Watercolor and ink** (`wash.js`, `watercolor.webp`, `watercolor-48.webp`): washes that run lighter and darker, and an ink line, on paper cut out closely around the thing.

`all.html?f=town` (or `wash`, with `&s=1` for 48 pixels) shows them. `pictures.sh town wash` makes the pictures for the app; they are on the branch `icons-town-watercolor`, not on `main`.

**Checked:** the outline of all 120 stands out 3 to 1 on 60 percent or more, on plain light, middle and dark (`check4.html`); none is cut off at the edge of its picture (`check5.html`). On five busy wallpapers, day and night: `busy.py`, `busy-town.webp`, `busy-wash.webp`. Not checked: a phone.

`two.webp` shows the first eight of each, before they were changed.
