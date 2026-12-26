# Living wallpapers

Two ways for a wallpaper to follow the world outside. Both are made of ordinary live files, see [FORMAT.md](FORMAT.md). A launcher that does not know them shows the wallpaper as it always did.

## Day and night

An entry in `catalog.json` may have `light`, the light of its `live` file (`day` or `night`), and `versions`, the same picture in another one:

```json
"light": "day",
"versions": [{"when": {"light": "night"}, "live": {"path": "…"}, "thumb": {"path": "…"}, "tall": {"path": "…"}}]
```

`thumb` and `tall` are its previews, in the sizes of those in `preview`.

Both have the same `loop`, so a launcher can fade from one to the other at the same second. Leave out a version whose `when` has something you do not know.

## Places with seasons and weather

An entry with `living` is one place in 16 pictures: four seasons in four parts of the day. The weather is the same for all places and is listed once, at the top of `catalog.json`.

| Where | What |
| --- | --- |
| `living` | A list of `season`, `part` and `scene`, a file |
| `weather` (top of the catalog) | A list of `weather`, `part` and `layers`, a file |

| | One of |
| --- | --- |
| `season` | `spring`, `summer`, `autumn`, `winter` |
| `part` | `dawn`, `day`, `dusk`, `night` |
| `weather` | `clear`, `cloudy`, `rain`, `storm`, `snow`, `fog` |

**A scene** is a live file with one more field: `sky` says how many of its first layers are the sky (the stars).

**A weather file** has `back` and `front`, two lists of layers. It may have `ground`, which replaces the one of the scene, and `stars`: when it is `false`, the sky of the scene is left out.

**Putting them together.** Take a scene and a weather file of the same `part`. The picture is, from back to front:

1. `ground`: of the weather if it has one, else of the scene
2. the first `sky` layers of the scene, unless `stars` is `false`
3. `back` of the weather
4. all other layers of the scene
5. `front` of the weather

The result is a live wallpaper like any other: at most 64 layers, a loop of 60 seconds, nothing in front of the clock. `together()` in [`tools/world.py`](../tools/world.py) is the reference.

Each of the two files keeps to the limit of 256 KB for a live file. Together they can have up to 370 KB, so check the size of each before you put them together, not after.

A device needs one scene and one weather file at a time, about 265 KB on average, 370 KB at most. When the hour or the weather changes, fade slowly at the same second of the loop.

## What a launcher has to know

- **Season**, from the month: spring is March to May. South of the equator it is half a year later.
- **Part of the day**, from sunrise and sunset at the place: dawn and dusk are about 40 minutes to either side. Without a place: dawn from 6 to 8, day until 18, dusk until 20, then night.
- **Weather**, from the forecast for this hour. For the symbols of MET Norway, the first that fits: `thunder` in the name is `storm`, `snow` is `snow`, `rain` or `sleet` is `rain`, `fog` is `fog`, `cloudy` and `partlycloudy` are `cloudy`, all others are `clear`.

Nothing of this comes to this repository. Which files a device gets says something about its season and weather, so a launcher that wants to say even less can get all of them at once.

Without a place, a forecast, or when it is too old: `clear`, by the clock and the month.

## When something does not fit

- **Between the tropics** (latitude 23.4 north to 23.4 south) four seasons are wrong: use `summer` all year.
- **A weather file is missing**, or its size or sum is not the one in the catalog: show the scene alone. A scene is a whole live file, so the screen is never empty.
- **A version or a scene is missing**: stay with the `live` file of the entry.
- **Reduce motion, or a battery saver**: draw one picture, at the second that `still` names in the file, and draw again only when the version changes. For a place that is the `still` of the scene.
