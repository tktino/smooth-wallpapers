# Icon sets and widget sets, version 1

A theme dresses a whole home. A set dresses one part of it: only the icons, or only the widgets and the dock. The wallpaper stays. A set is written like that part of a theme ([THEMES.md](THEMES.md)), so whoever can read a theme can read a set.

`icons/icons.json` and `widgets/widgets.json` are the lists. `format` is 1; a launcher that does not know the number leaves the list alone. `updated` is the day of the newest set. `icons` or `widgets` holds the sets, in the order in which people should see them.

| Field | What it says |
| --- | --- |
| `id`, `name`, `about`, `tags`, `by`, `license`, `added`, `needs` | As for themes and wallpapers |
| `colors` | Up to four of its colors, for the search by color |
| `shape` | Icons only: the shape, one of those in THEMES.md |
| `corner`, `font` | Widgets only: how round, in dp, and the font of numbers and names |
| `day`, `night` | Icons: `plates` and `sign`. Widgets: `ink`, `accent`, `panel` and `card`. Every field means what it means in a theme. Paths are relative to the folder of the set. |
| `preview` | `day` and `night`, 540 x 540 |
| `files`, `bytes` | Every file with `path` (from the root of this repository), `bytes`, `sha256`, `w`, `h`, and all of them together |

There is no `dock` in a widget set: the dock is made like a card.

## How they are made

`tools/stuff.py` has the materials: wool, denim, marble, honey, fur of a cat. They are worked out from numbers, with height and light, so nothing here comes from somebody's photo. `tools/setlist.py` says which set is made of what. `tools/sets.py` paints them, checks them and writes the lists.

A new set is one entry in `tools/setlist.py`. A new color for a set that is there already is not a new set.

## What is checked

- Signs on every plate: 4.5 to 1 against what is beside them, 3 to 1 in the worst places
- Words on a card: `ink` 4.5 to 1 and `accent` 3 to 1 on its worst spot; `ink` 6 to 1 on `panel`
- Sizes and names, no files that are missing, 1.5 MB at most
- The lists say what is in the folders, and nothing in `tools/setlist.py` has changed since the sets were painted
