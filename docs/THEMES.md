# Themes, version 1

A theme dresses a whole home at once: the wallpaper, the icons, the widgets and the dock. There are three kinds. A `room` is a modern interior that we invented: one color, one large shape, real materials and light. A `craft` comes from one place and one craft, and it says which. A `scene` is a place we made up: a hill, a street, a lake. A theme is data: pictures, colors and a few numbers. There is no code in it.

Three pictures are enough to make one for yourself: [MAKE-YOUR-OWN.md](MAKE-YOUR-OWN.md).

`tools/themes.py` checks every theme and writes `themes/themes.json`. The previews are pictures of the real home, written by a test of the launcher, or drawn by `tools/preview.py`, which puts everything where the launcher puts it. Both are taken in with `--from`, and a picture of the real home may replace a drawn one at any time. When a color, a picture or an icon of a theme changes, the check asks for new ones. `tools/dress.py` puts one on and draws a home with it, by day and by night. A launcher does the same.

The check also looks behind the clock, where it really stands: white must be 4.5 to 1 there on the bare picture, by day and by night, with at most 5 % hard edges. What stands in front may cover the foot of one or two digits, as a peak does, but never cut all four with a straight edge. `python3 tools/preview.py --behind` prints the numbers. Where a wall or a sky is too bright, `python3 tools/deepen.py <wallpaper>` makes it deeper and leaves what stands in front as it is.

```
python3 themes/<id>/make.py           paints the parts
python3 tools/dress.py <id> <folder>  a whole home, to look at
python3 tools/preview.py <id>         draws its previews, day and night
python3 tools/themes.py               check, list
python3 tools/themes.py --from <folder>  new previews from a folder, then check and list
python3 tools/themes.py --check       change nothing, fail when something is wrong
```

## themes.json

`format` is 1. A launcher that does not know the number leaves the list alone. `updated` is the day of the newest theme or change. `shelves` are the rows of the store, in their order: `id`, `name`, `about` and the ids of its `themes`. They are written in `themes/shelves.json`, where a shelf names its themes or takes all of one `kind`. A theme may stand on several and stands on one at least. The shelf `new` holds every theme, the newest first, so a new theme goes to its front. The shelf `updated` is not written by hand: `tools/themes.py` makes it from the themes that have `updated`, the latest first, puts it after `new`, and leaves it out while there is none. Everything on them is free: there is no price in this format and no place for one. `themes` holds what is in every `theme.json`, and `preview` (`day`, `night`), `files` (`path`, `bytes`, `sha256`, `w`, `h` for every picture) and `bytes`, all of them together. `needs` is the version of this format that a theme needs.

## theme.json

| Field | What it says |
| --- | --- |
| `id` | Its folder. Never changes. |
| `kind` | `room`, `scene` or `craft`. Left out, it is `craft`. The list always says it. |
| `name`, `about` | For people |
| `place`, `craft` | Only for a craft, and needed there |
| `story` | Only for a craft. Three short pieces: where this comes from. Everything in it stands in a source. |
| `sources` | Only for a craft. Two or more, `name` and `url`, opened and read |
| `by`, `license`, `added` | As for wallpapers |
| `wallpaper` | The `id` of a wallpaper of kind `scene`. It has a light for day and for night. |
| `updated`, `changes` | Both or neither. `changes` says what is different since the theme came out: a `day` and one short sentence, `what`, each, the newest first. Only for changes a person sees. `updated` is the newest day. |
| `ready` | `false` for a theme that still lacks something. It is checked like the others, but stands in no list and on no shelf. |
| `icons` | May be left out. The `id` of a set in `icons/icons.json`, worn in place of `plates` and `sign`, by day and at night. A set has its own two sides. A launcher that does not know the field or the set, or cannot load it, takes the plates, so they are always needed. Rims go by what an icon stands on: the wallpaper on home, the dock in the dock. |
| `shape` | Of icons: Smooth, Circle, Soft, Square, Pebble, Leaf, Drop, Arch, Flower, Clover, Hexagon, Pentagon, Shield, Egg or Gem |
| `font` | Inter, Nunito, Lora or Space Grotesk |
| `corner` | How round a widget is, in dp |
| `day`, `night` | How it looks in each light |

One light:

| Field | What it says |
| --- | --- |
| `ink` | Words on a widget |
| `accent` | The one thing on a widget that stands out |
| `panel` | One plain color for places too small for cloth or clay. It is the color of the card. |
| `plates` | One to six grounds for icons, 432 × 432, nothing clear. The middle 288 × 288 is seen, the rest is for movement. An app always gets the same one: the first eight digits of the SHA-256 of its id, as a number, modulo how many there are. |
| `sign` | What the one-colored picture of an app is made of |
| `card` | What widgets are made of |
| `dock` | The same for the dock. Left out, the dock is made like a card. |

A light may also say `"names": "dark"`: app names are dark there and the wallpaper under them is not darkened. A launcher that does not know it writes them white.

**`sign`** has a `color`, and may have `image` (a material, stretched over the whole icon and seen only where the sign is), `grid` (`[across, down]`: the sign is set on a grid first, as in embroidery), `edge` (light on its upper edge, below 0 for one that is pressed in), `shadow` (how dark, 0 to 1) and `dark` (its color), and `rim` (`color` and `width`: a line around it).

**`card`** has a `tile`, a picture that repeats without a seam, 3 pixels for one dp. It may have a `border` in nine parts: a square picture whose corners are `slice` pixels large. The parts between the corners repeat a whole number of times and are stretched a little to fit. `corner` is how round the picture is, in pixels, and the border is made larger or smaller until that is as round as the widget. `inset` is how far words stay from the edge, in dp. The launcher keeps words as far from a round corner as from the sides, so it takes `inset` or what the corner needs, whichever is larger: about 18 at a corner of 24, 20 at 28, 22 at 36. A card without a border has 15 dp of air at its sides; leave a border at least 8 between its innermost line and the words, better 13, on all four sides. The number of the battery becomes smaller by itself when room is short.

**A scene** (`"kind": "scene"`) is a theme for a wallpaper that is neither a room nor a craft: a street, a coast, a game. It is invented like a room and has none of the fields of a craft. `tools/cards.py` draws what its widgets and dock are made of; the edge belongs to the picture, as the squares of a cab or the awning of a shop. No two themes wear the same icon set.

## Icons of apps stay theirs

- An app that brings a one-colored picture (Android 13 and newer) gets it made of the material of the theme.
- An app without one stands on the plate whole, in its own colors and at 62 % of the size, with nothing laid over it.
- Nobody else's sign is drawn again, traced or kept in this repository.

## What is checked

- Signs on every plate: 4.5 to 1 against what is beside them, and 3 to 1 in the worst places
- `ink` on the card: 4.5 to 1, and 7 to 1 on `panel`. `accent`: 3 to 1.
- Sizes, names and fields, no field that nobody knows, and 3 MB at most without the wallpaper
- For a craft: two sources or more, with addresses. For a room: none of the fields of a craft

## Where a theme may come from

A room is drawn from nothing but its own colors, shapes and materials: no piece of furniture or lamp that somebody is known for, no copied photograph, no names of designers or brands. `tools/studio.py` renders it, `tools/studio3d/interiors.py` says what stands in it, and `tools/studio3d/dresses.py` says what its icons and widgets are made of.

A craft is one place, one craft, by name. Nothing that is sacred or kept for certain people, no texts, no costumes, no people as types. No design that belongs to somebody living, and no registered pattern. If one cannot be sure, another craft is chosen. A new color for something that is there already is not a theme.
