# Icon sets, version 1

An icon set dresses every app: also apps that nobody here has heard of, and apps that do not exist yet. That works because a set brings no picture of any app. It says how a sign is **drawn**, what it **stands on**, and which colors it has. The app brings the sign.

`icons/icons.json` is the list. `format` is 1; a launcher that does not know the number leaves the list alone. `icons` holds the sets in the order in which people should see them.

| Field | What it says |
| --- | --- |
| `id`, `name`, `about`, `tags`, `by`, `license`, `added`, `needs` | As for themes and wallpapers |
| `colors` | Up to four of its colors, for the search by color |
| `shape` | The outline, one of those in [THEMES.md](THEMES.md) |
| `corner`, `font` | How round widgets are, in dp, and the font of their numbers and names |
| `day`, `night` | The set in one light, see below. Paths are relative to the folder of the set |
| `preview` | `day` and `night`: nine icons. `day-widgets` and `night-widgets`: what widgets look like with it. 540 x 540 |
| `files`, `bytes` | Every file with `path` (from the root of this repository), `bytes`, `sha256`, `w`, `h`, and all of them together |

In one light:

| Field | What it says |
| --- | --- |
| `plates` | 1 to 6 pictures, 432 x 432, of which the middle 288 are seen. An app always gets the same one |
| `sign.hand` | How signs are drawn, see the next list |
| `sign.colors` | One to three. The first is the sign itself, the others are what this hand needs them for |
| `sign.stitch` | Only for `knitted`: how wide and how high a stitch is on the plate, in units of which the plate has 108 |
| `ink`, `accent`, `panel`, `card` | What widgets, folders and the dock wear, as in a theme |

## The hands

All of them start from one thing: how far a point is from the edge of the sign. `tools/hands.py` has the numbers. A sign is 24 parts wide and stands on the plate at 0.46 of its 108 units.

| Hand | What it does | Second and third color |
| --- | --- | --- |
| `line`, `hair` | One line, 1.75 or 0.85 parts wide | |
| `solid` | Filled | |
| `two` | A line, and a color behind it | the color behind |
| `cut` | A window in the plate, with what lies deeper | |
| `raised`, `pressed` | Standing out, or stamped in | |
| `pixel` | 16 dots across, with a hard shadow | the shadow |
| `satin` | Sewn with thread, and a turned edge | the edge |
| `knitted` | Every stitch of the plate has one color | |
| `brush`, `chalk` | Drawn by hand, wet or dry | |
| `neon` | A glass tube, and its light on the wall | |
| `paper` | Three sheets, one on the other | the second and the lowest sheet |
| `halftone` | Printed in dots inside a line | the dots |
| `glass` | A thick clear piece that bends what is behind it | |
| `plan` | A fine line with center lines and its width | the ruled lines |
| `puffy` | Blown up like a balloon | |
| `enamel` | Color between wires of metal | the enamel |
| `linocut` | Cut in lino, with the traces of the knife | the traces |

### What sign an app gets
1. Its own one-colored picture, if it brings one. If that is made of lines (thinner than 2.7 parts), it stays a drawing of lines, and closed parts can be filled.
2. For about sixty jobs (telephone, camera, calendar) our own sign from `tools/signs.json`, if somebody wants that.
3. Nothing usable: its whole icon, in its own colors, on the plate. No logo is redrawn or given another color.

## What makes a set a set

Two sets differ in at least two of hand, material and outline. A new color alone is a choice inside a set. `tools/sets.py` refuses anything else.

The materials in `tools/stuff.py` are worked out from numbers, with height and light. Nothing here comes from somebody's photo, and no brand, logo or character is in it.

A new set is one entry in `tools/setlist.py`; then `python3 tools/sets.py`.

## What is checked

- A sign as it is drawn: 3 to 1 against what is right beside it, on every plate, by day and at night
- Words on a card: `ink` 4.5 to 1 and `accent` 3 to 1 on its worst spot; `ink` 6 to 1 on `panel`
- No missing files, 1.5 MB at most, and the list says what is in the folders
