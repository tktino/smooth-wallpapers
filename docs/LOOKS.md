# Weather looks

A look is a small world for a weather app. It has one live picture for each kind of weather, by day, at dusk and at night: 13 states in 3 parts of the day.

`looks/looks.json` lists them. Each has `id`, `name`, `about`, `preview` (a small WebP of a fair day, 360 by 240), `bytes` (all its scenes together, 4 MB at most) and `scenes`, a list of `state`, `part` and `live` (path, bytes, sha256). The files are ordinary live files, see [FORMAT.md](FORMAT.md), drawn for a window of 3 by 2. They count from the middle, so a place of another shape shows the middle by itself.

A scene may also have `touch` (path, bytes, sha256): what answers a finger in it, see [FORMAT.md](FORMAT.md#pictures-that-answer-a-finger). Then the look has `touch`, the bytes of all these files together, 6 MB at most and about a sixth of that on the way when the server may compress. Get them together with the scenes, from the same list: the numbers in `off` belong to that very scene.

| State | When |
| --- | --- |
| `clear`, `fair`, `partly`, `cloudy` | by how much cloud there is |
| `fog` | fog |
| `rain`, `sleet`, `snow` | what falls |
| `showers` | rain while the sun comes through |
| `storm` | thunder, whatever falls |
| `hot`, `frost`, `wind` | 32 °C and more, below 0 °C, 11 m/s and more. Only when nothing falls and there is no fog |

For the symbols of MET Norway, the first that fits: `thunder` in the name is `storm`; `snow` is `snow`; `sleet` is `sleet`; `rainshowers` is `showers`; `rain` is `rain`; `fog`, `cloudy` and `fair` are themselves; `partlycloudy` is `partly`; `clearsky` is `clear`. `_polartwilight` is `dusk`. This covers all of its names.

Light and heavy rain share a picture for now, so say the amount in words.

Draw them as [FORMAT.md](FORMAT.md#pixel-art-stays-pixel-art) says, with the real size of the place in pixels: small, then enlarged by a whole number, without a filter and never stretched. **One thing is different:** a look ends where its window ends, so round the size of a dot up, `k = ceil(x)`, or the edges stay bare.

With Reduce motion, draw one picture, at the second that `still` names.

## Making one

`looks/<id>/make.py` draws it, with `tools/looks.py` for the sky, the light and what falls. `python3 looks/<id>/make.py` draws all 39, `python3 looks/<id>/make.py storm night` only one. Then add it to `looks/about.json` and run `python3 tools/looks.py`: it checks that nothing is missing, sizes, layers and loops, and makes the preview.

To let things answer, `draw` gives `(layers, things)`, see `looks/cat-window/make.py` and `tools/touch.py`: an answer is a list of beats, and only the dots that change are kept.

Fetch a look whole when somebody chooses it. One scene at a time would tell the server what the weather is where that person lives.
