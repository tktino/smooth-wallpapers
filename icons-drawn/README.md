# Drawn icons

Every app is a thing of its own: its own outline, several colors, layers with light and shadow. All drawn here, nothing traced. No logo of another company is in it or gets redrawn.

`icons.js` has the first 20 apps, `icons2.js` the next 40. A layer names its **role** (body, second body, accent, light, deep, soft), not its color. So one drawing serves every look: `loose` without a plate, `night` on a dark tile, `gloss` on a tile in the color of the app, `tone` in the colors of a wallpaper.

`sheet60.html` shows all 60, `gloss.html` the three other looks, `test.html?a=20&z=30` ten apps large and at 48 pixels on several wallpapers, `homes.html` four homes. The homes and the 48 pixel rows need wallpapers beside them as `a.webp` to `d.webp` and `busy.webp` (branch `modern-rooms`, and the aquarium).

**Apps without a drawing** keep their own icon in their own colors, cut to our outline (`brand()`). The seven in the homes are made up.

**Contrast** (`check.html`): along the outline of each drawing, how much stands out at least 3 to 1 from what lies beside it. Every app reaches 60 percent or more in every look. `loose` and `tone` get a thin rim for that: dark, or light when the wallpaper is dark. So the app must say whether the wallpaper is dark (last argument of `icon()`). For `loose` this is measured on plain light, middle and dark, not on a real busy picture.

## More families, eight apps each, to choose from

`families.html`: **Cut paper** (sheets with holes on top of each other, grain, a shadow under each sheet) and **Enamel** (flat colors in cells with a gold line between them, no tile). Each has drawings of its own; they are not the 60 in other colors. Looked at large and at 48 pixels on white, near black and a busy wallpaper; their contrast is not measured.
