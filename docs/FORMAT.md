# The format, version 1

What Smooth Launcher and this repository have agreed on. `tools/build.py` writes and checks all of it.

## catalog.json

| Field | What it says |
| --- | --- |
| `format` | 1. A launcher that does not know the number leaves the list alone and keeps what it has. |
| `home` | What every `path` is added to. For people and other tools: the launcher has this address built in and does not follow another. |
| `updated` | The day the newest wallpaper was added |
| `categories` | `id`, `name` and `about` of each, in the order they are shown |
| `weather` | Layers for six kinds of weather, for the places that follow it. See [LIVING.md](LIVING.md). |
| `wallpapers` | Newest first |

One wallpaper:

| Field | What it says |
| --- | --- |
| `id` | Its folder. Never changes, because devices remember it. |
| `name`, `about`, `by`, `license`, `added`, `tags` | For people |
| `category` | The `id` of its category. A launcher puts one it does not know at the end. |
| `kind` | `live`, `picture` or `scene` |
| `needs` | The version of the format it needs. A launcher leaves out what is too new for it, and any kind it does not know. |
| `builtin` | The launcher ships this one under this name, so nothing has to be downloaded |
| `colors` | Four main colors, for a tile whose picture is still on its way |
| `preview` | `thumb`, `tall`, `wide`, and `motion` for live ones |
| `files` | The wallpaper itself: `live`, `tall`, `wide`, `depthTall`, `depthWide` |
| `lights` | Only scenes: the pictures by time of day, `at` 0 first light, 1 day, 2 evening, 3 night |
| `loop` | Only live ones: how many seconds one round takes |
| `light`, `versions` | The light of `live` (`day` or `night`), and the same picture in the other one. See [LIVING.md](LIVING.md). |
| `living` | A place with 16 pictures, for every season and part of the day. See [LIVING.md](LIVING.md). |
| `peak` | Only scenes: where the top of the subject is, as a share of width and height, in `tall` and `wide` |
| `subject` | Only live wallpapers, and only where a launcher would pick wrong: where the subject stands, so that the launcher can keep it clear of widgets. Six numbers: x and y of a point as a layer's `at`, then left, top, right and bottom from that point in units. |

A file is `{"path", "bytes", "sha256"}`, and `w` and `h` for a picture.

**Scenes** have two to four lights. Their pictures are 1082 × 2342 and 2200 × 1400, because a device holds all lights at once. `frontTall` and `frontWide` are the upper part of the same pictures, at full width, with everything behind the clock cut away. They end where no clock reaches, about a quarter of the height below `peak`. `peak` is where the clock comes to stand, so it has to be the highest point of the subject in every light.

## Depth maps

Gray, any size, stretched over the picture. Black is far, white is near. 96 × 96 is enough for soft shapes; use up to 448 on the long side for sharp edges.

## live.json

A live wallpaper is a pure function of time: the same file, window and second always give the same picture. It fills any window by itself, so one file does for phones, tablets and foldables.

**Units.** The short side of the window is 360 units. Pixels, paths and speeds are in units. Places (`at`) are shares of the window, 0 to 1.

| Field | What it says |
| --- | --- |
| `format` | 1 |
| `fps` | How often it has to be drawn, 5 to 60. Lower is kinder to the battery. |
| `clock` | How deep the clock stands. Layers with a greater `depth` are drawn in front of it. |
| `still` | The second that makes the best picture: for previews, less motion and battery saving |
| `loop` | After how many seconds it is back where it began, see [Loops](#loops). A launcher does not need it to draw. |
| `ground` | `colors` from top to bottom, and `at`, where each one is |
| `layers` | Drawn in order, 64 at most |

Every layer may have `depth` (0 far to 1 near, 0 if left out), `alpha` and `moves`.

**`pixels`**: a small bitmap.
`rows` are lines of text, one letter for each pixel; `colors` gives each letter its color, and letters without one are clear. `cell` is the width of a pixel. `at` and `off` (units) place it, `hold` is the point of it that goes there (`[0.5, 1]` is the middle of its lower edge). `tile` repeats it across the window.

**`path`**: a vector shape.
`d` is an SVG path in units with capital M L H V C Q Z only. `fill`, `stroke` and `width` paint it, `at` and `off` place its zero point. `tile` is a number: repeat it every so many units.

**`fall`**: snow, confetti, leaves.
`count` things for a window of 360 × 780 units, more in a larger one. `sprites` take turns, each with `rows` and `colors`. `speed` is units a second downward. `sway` is how far they swing and `swing` how many seconds that takes. `drift` is wind, in units a second. `snap` moves them from pixel to pixel instead of smoothly.

**`scatter`**: stars, lights in windows.
`count` as above, one pixel each. `colors` are picked from. `every` is how long one twinkle takes, `glow` its lowest and highest alpha, `between` the part of the height they are in.

**`burst`**: fireworks.
Every `every` seconds, shifted by `phase`, a spark climbs for `rise` seconds from `from` units below, then `sparks` fly out to `reach` over `life` seconds and sink by `fall`. `wander` moves each one a little. `colors` take turns, `tip` is the color of fresh sparks.

**`moves`** change a layer over time: `what` is `x`, `y`, `scale`, `turn` (degrees) or `alpha`. It runs through `keys`, pairs of time (0 to 1) and value, once `every` seconds, shifted by `phase`. `ease` is `smooth`, `line` or `step`. Moves that change the same thing add up; `scale` and `alpha` multiply.

**Chance.** Where things are scattered has to be the same everywhere, so it comes from this, in 32 bit whole numbers that wrap around (`>>>` fills with zeros):

```
h = seed * 374761393 + i * 668265263 + k * 1274126177
h = (h ^ (h >>> 13)) * 1274126177
h = h ^ (h >>> 16)
chance = (h & 0xFFFFFF) / 16777216
```

`i` is the number of the thing and `k` the number of the question asked about it. [`tools/smooth_live.py`](../tools/smooth_live.py) is the reference: when in doubt, what it draws is right.

**Limits.** 256 KB, 64 layers, sprites up to 256 × 256, and 800 moving dots in all.

## Pixel art stays pixel art

Every dot has the same size, a whole number of screen pixels, and everything moves from dot to dot. A file cannot promise that alone, because screens differ. So a launcher draws every live file, wallpaper or weather look, like this:

1. **The dot** of a picture is the smallest `cell` among its `pixels` layers that carries a twentieth or more of all their colored pixels. A file without `pixels` layers has none and is drawn as it is.
2. **Its size** on the screen is `k = ceil(dot × shorter side / 360 − 0.25)` pixels. Where `dot × shorter side / 360` is below 1.5, dots would be too small to see, and the picture is drawn as it is. At 1080 wide the usual dot of 5/3 is 5, at 1440 it is 7, at 720 it is 4. This shows rather a little less of the picture than more, because nothing is painted beyond it.
3. **Draw small**: on a bitmap of `ceil(width / k)` by `ceil(height / k)`, with `1 / dot` pixels for a unit, places rounded to whole pixels, sprites without a filter and paths without soft edges. Chance (`count`) takes the size of this small window.
4. **Enlarge** by exactly `k`, without a filter, from the upper left corner, and cut off what stands over. Never stretch it to fit.

`Live.dots()` in [tools/smooth_live.py](../tools/smooth_live.py) does this, and the previews here are made with it.

What the files do for it: nothing in a picture is finer than its dot. `tools/kit.py` sees to that whenever it saves, `tools/grid.py` for files that are there already, and `tools/build.py` refuses the rest. For new pixel art take a `cell` of 3 (large dots, as in Pocket Post) or 5/3 (fine ones), use one `cell` for everything, and move with `step` by whole dots.

## Pictures that answer a finger

A touch file belongs to one live file and says what in it can be tapped and what happens then. It is data only. Somebody who does not know it loses nothing.

```json
{ "format": 1,
  "things": {
    "window": { "say": "Socks and Tiny", "at": [0.5, 0.5], "box": [-235, -180, 470, 295], "off": [], "answers": [
      { "name": "look", "seconds": 2.6, "best": 1, "then": [["tiny", "look", 0], ["socks", "look", 0.35]], "layers": [] } ] },
    "socks": { "say": "Socks", "at": [0.5, 0.5], "box": [25, -58, 105, 188], "off": [16, 17], "answers": [
      { "name": "look", "seconds": 2.03, "best": 0.49, "layers": [ ... ] },
      { "name": "paw", "seconds": 1.4, "best": 0.56, "then": [["tiny", "look", 0.5]], "layers": [ ... ] },
      { "name": "yawn", "seconds": 1.66, "best": 0.65, "rare": true, "layers": [ ... ] } ] } } }
```

| Field | What it says |
| --- | --- |
| `say` | Its name, for screen readers |
| `at`, `box` | Where a tap counts: a place as for layers, then left, top, width and height in units, counted from there. At least 48 by 48. Where two overlap, the later one wins. |
| `with` | The number of a layer of the live file that takes the thing along, or left out. Then its `box` and all layers of its answers are shifted by the `x` and `y` moves of that layer, at the second of the loop: a tram rings its bell while it drives. |
| `over` | Its answers are drawn right after the layer of the live file with this number, also when that one rests. Left out: on top of everything. |
| `off` | The numbers of the layers of the live file that rest while one of its answers plays, counted from 0. No two things share one. |
| `answers` | Choose one at random, but never the last one again, unless it is the only one. One with `rare` should come about one time in ten. |
| `seconds` | How long it takes |
| `best` | With Reduce motion, show only this second of it, for about two seconds, with a soft fade |
| `then` | Who joins in: the thing, its answer, and how many seconds after the tap. One that is busy already is left alone. |
| `layers` | Layers as in a live file, placed the same way. Draw them where `over` says, in this order. Their time starts at 0 with the tap and ends at `seconds`. `every` of each move is `seconds`, so each runs once. |

At the start and at the end an answer shows the resting picture, dot for dot, at any second of the loop, so nobody sees a cut. The rest of the live file goes on as before. While something answers, a tap on it does nothing.

`play()` in [tools/touch.py](../tools/touch.py) is the reference, `check()` there makes sure of all this.

## Loops

Every live wallpaper in this repository is a perfect loop. `loop` is 4 to 60 seconds, and after that the picture is the same again, with nothing to see at the seam.

- The `every` of each move goes into `loop` a whole number of times. So does the `every` of a `scatter`, which is one time here: `[4, 4]` and not `[2, 7]`. The helpers in `tools/kit.py` split a sky of stars into three such layers.
- `fall` and `burst` depend on chance and on the size of the window and never come back to where they were. The launcher can draw them, but they are not accepted here. `falling()` and `firework()` in `tools/kit.py` do the same with moves.
- A move may jump from its last key to its first only where nobody sees it: outside the window, at `alpha` 0, by a whole `tile`, or by a turn that looks the same. `step` is fine for sprites that take turns.

`tools/build.py` checks this by drawing the picture right before and right after every such point, in three window sizes, and by comparing the first picture with the one a loop later.

## The clock

The time and the date stand in the upper quarter of a tall screen: from 8 to 92 percent of the width and from 4.5 to 25.5 percent of the height. They are white, and the launcher darkens the picture behind them as much as the still picture needs. In this repository:

- `clock` is 1 in every live wallpaper, so no layer is ever drawn in front of the time.
- Nothing much brighter than the still picture may pass there, because the shade does not follow it.
- Hard edges and things that move stay out of it.

`tools/clock.py` measures all of that over one whole loop, and `tools/build.py` refuses a wallpaper that fails.

## Shapes that overlap

Shapes in one filled `path` that overlap have to run the same way around. Where one runs the other way, there is a hole. `tools/build.py` checks this too.

## Changing the format

New fields and kinds get a new number in `needs`, so launchers that are already out there leave those wallpapers out and keep working. A field never changes its meaning.
