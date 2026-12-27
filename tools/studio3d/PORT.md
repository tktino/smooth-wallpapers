# The studio without Metal

Only two files are for the Mac: `studio.swift` (runs the jobs) and `studio.metal` (follows the light). Everything else is Python with numpy and Pillow and stays as it is. To port it, make a program that takes the same two arguments and writes the same files, and let `program()` in `tools/studio.py` choose it when there is no Metal.

    studio <source> <jobs.json>

`shoot()` writes the source: `studio.metal` with `//ROOM` replaced by the `map()` and `look()` of one room from `interiors.py`. `plates()` does the same for the icon plates. So the program compiles a new source for every room. Those pieces are written in the shading language of Metal: `float3`, `mix`, `smoothstep`, `fract`, swizzles such as `p.zxy` and `(p - c).xzy`, default arguments, `lin(0xF1E6E2)`. **Do not rewrite the 25 rooms.** Give the new language these words, or translate the text by a script.

## A job
`w`, `h`, `spp`, `u` (64 floats), `out`, and if wanted `depth` and `calm` (passes of smoothing, 4 when absent).
- `out`: w x h x 4 float32, no header, first row on top. Red, green, blue as linear light, before the film curve. The fourth is the part of the samples that hit something with a number of 10 or more: that is what stands before the clock.
- `depth`: w x h float32, how far away the first thing is, as a mean over the samples; 40 where there is nothing.

## Buffers
All are w x h x 4 float32 and begin at zero. `trace` adds to 0, 1 and 2.

| Buffer | xyz | w |
| --- | --- | --- |
| 0 `sum` | light | samples |
| 1 `alb` | color of the first thing; 1 if it glows or is glass | 1 if its number is 10 or more |
| 2 `nor` | direction of its surface | distance |
| 3 | second buffer for smoothing | |

`trace` runs `spp / 4` times with 4 samples each. The strips of rows in `studio.swift` (`u[62]`) only keep the screen of a Mac smooth: with `u[62] = 0` and the full height it is the same.

## The numbers in `u`
Made by `numbers()` in `tools/studio.py`.

| Place | What |
| --- | --- |
| 0, 1, 2, 3 | width, height, number of the pass, samples in a pass (set by the program) |
| 4-6 | eye |
| 7, 8 | height of the view in meters at the thing in the middle, distance to it |
| 9, 10 | shift of the view, right and up |
| 11 | light: 0 first light, 1 day, 2 evening, 3 night |
| 12-14, 15-17, 18 | direction to the sun, its color and strength, how soft it is |
| 19-28 | window the sun falls through: kind (0 none, 1 plane x, 2 plane z, 3 plane y), where, middle (2), half size (2), panes (2), arch, leaves |
| 29 | 1 = parallel view, for the icon plates |
| 30-32 | light of the room behind the camera |
| 33-35, 36-38, 39 | large window in that room, seen only in reflections: direction, color, size |
| 40-46, 47-53, 54-60 | up to three lamps: place (3), radius, color (3). Radius 0 = none |
| 50, 51 | for icon plates instead: number of the material, width of the ring |
| 62 | first row |

**Camera.** Lengths are in meters, y is up, the wall is z = 0, one looks along -z. The picture plane does not tilt: the view is shifted instead, so upright lines stay upright. For a pixel, with `sx`, `sy` from -0.5 to 0.5: target = eye + (u9 + sx * u7 * w / h, u10 - sy * u7, -u8), and the ray goes from the eye to it. The place in the pixel is random, the sum of two random numbers less a half.

## Light
- Shapes are distance fields. `march` goes on by 0.92 of the distance, at most 260 steps, and hits at 0.00035 + 0.00005 t. `free_` (is the way to a light free?) takes 140 steps.
- Up to 9 bounces. After the third a path may end by chance, with weight. One sample gives at most 14, a bounce at most 10 or 12: without these limits there are white dots.
- Sun and lamps are asked for directly at every matte hit. A lamp also glows when seen or mirrored (numbers 50-52), but not when a matte bounce hits it, or it would count twice. **By day (light 1) a lamp is off** and is drawn as a cream-colored ball.
- In this order: glow, glass (1.46), metal, clear coat, then matte with sheen. On the first hit the coat is mirrored at least 30 % of the time, with weight.
- **Random numbers:** xorshift32 for each pixel and pass, begun with `mixbits(i * 9781 + pass * 26699 + 77) | 1`. Yours may be others. But `h1` and `noise` with `mixbits` have to be exact, in 32-bit whole numbers that wrap: marble, burl and plaster are drawn with them, and another noise is another stone.
- Metal compiles with fast math. Look for "not a number" in `pow` of a negative and `sqrt` below zero. The rounding of `float` is enough, `half` is not.

## Smoothing
Light is divided by samples, then by (color + 0.03), so that patterns stay sharp. Then 4 passes of `calm`, 5 x 5 points, 1, 2, 4 and 8 pixels apart, with strength 0.55 / 1.6^pass. A neighbor counts less if direction, distance, brightness, color or "stands before the clock" differ. Then times (color + 0.03) again. If your graphics card has a better way to remove noise, show me both at full size before you use it: it must not wash out veins, cloth and grooves.

## Samples and time
`--make`: 64 samples, 128 for oxblood, butter-check, plum-theater and burl-and-black, in 8 pictures: tall 1082 x 2342 and wide 2200 x 1400, four lights each. `--look`: 48 samples at 0.7 of the size, tall, day and night, with icons and widgets on top. Icon plates: 160 samples, 648 x 648. On the Mac a room took about 2.5 minutes, moss-and-concrete about ten times as long. If you have time to spare, take 256 samples: it removes the grain listed below.

## What day and night change
`LIGHTS` in `studio.py`: sun, room, window and lamps for the four lights. In the evening the sun comes from the other side; in first light and evening it stands lower (`low`). A room can change this with `lights`, and glowing things have a list `s[L]` in their `look`. `develop()` then sets the exposure, 0.95, 0.80, 1.0, 1.55, and the film curve. That is Python and stays.

## How to know that it is right
Four rooms from the Mac are in `wallpapers/`: cobalt-room, emerald-lounge, quiet-arches and rose-marble. **To compare, take `interiors.py` from commit `48c7768`**: it is the one those pictures were made with. After it I changed cobalt-room. Make cobalt-room into **another folder** (`make()` writes over `wallpapers/<id>`) and compare all 8 pictures.
1. Shapes: lay both over each other. Edges have to be in the same place to the pixel, also in `front-*` and `depth-*`.
2. Light: make both 32 times smaller and compare. I expect a mean difference of 1 to 2 out of 255 and no place far beyond. I have not measured this, so tell me what you find.
3. Pattern: the veins in rose-marble and the pits in quiet-arches have to be the same ones. If not, `h1` is wrong.
4. Try a room with glass too, glass-block, amber-glass or pool-house. None of the four has any, and there is no finished picture from the Mac to compare it with.

Then `python3 tools/studio.py --look <folder> <id>`, look, and only then `--make <id>`.

## The 25 rooms
"Preview" means `--look` on the Mac: tall only, day and night only. **First light, evening and the wide picture of those rooms have not been seen in the present state.** All previews passed the contrast check of signs and text.

| Room | State | What to do |
| --- | --- | --- |
| cobalt-room | only to compare | the round table stands half inside the sofa and looks pointed at both ends. Make again after the fix, before it is published |
| emerald-lounge | **done** | |
| quiet-arches | **done** | |
| rose-marble | **done** | fine grain on the upper edge of the lamp by day; better with 256 samples, not urgent |
| lilac-squiggle | make again | the side curves were cut off flat and the bends had bumps. Now drawn with `worm()`, which has compiled but **has not been seen** |
| olive-linen | preview good | make |
| paper-moon | preview good | make |
| ombre-drape | preview good | make |
| sorbet-cutouts | preview good | make |
| amber-glass | preview good | make; look at the bright line in the middle of the glass at full size |
| butter-check | grain | black lacquer is grainy by day: 256 samples, then look |
| oxblood | grain | light dots on the curtain and the floor by day: 256 samples, then look |
| liquid-chrome | preview good | make; large dark spot in the chrome, see whether it looks like a mirror or a hole. Still uses `squiggle()` at the side: look for bumps and flat ends in the wide picture |
| seventies-swirl | change first | the swirl looks like rough stucco. Take `bh` down to about a third |
| shell-room | change first | the chair is lumpy like clay. Less or finer bump, it should be velvet |
| onyx-glow | change first | the wall is black by day too, so day and night look alike. Lighter by day |
| sunset-steps | change first | looks flat, like paper. It needs plaster, softer edges and longer shadows. The wall also cuts the feet off the clock |
| pool-house | change first | the wall cuts the feet off the clock over the full width |
| cloud-chair, burl-and-black, plum-theater, stripe-pop, glass-block, mint-terrazzo | not looked at again | preview first |
| moss-and-concrete | not looked at again | last, it is slow |

"Change first" in this table is how things stood in `48c7768`. **I have made those changes since, and those for cobalt-room and liquid-chrome, but nobody has seen them:** the Mac does not render any more. Make a preview of these seven first and show me.

## Mistakes to look for
At full size, all four lights, tall **and** wide:
- things that float: look at the foot and its shadow (the first rose-marble)
- shapes cut off flat, mostly at the sides of the wide picture (lilac-squiggle)
- bumps where a curve bends: the distance is wrong, not the light
- grain and white dots on black lacquer, chrome and curtains
- surfaces that look like clay or stucco because `bh` is too high
- the clock: a round thing may touch its foot in the middle, a wall may not cut it off over the full width. Nothing bright or busy behind it
- day and night that look alike

## Publishing
First six: cobalt-room, emerald-lounge, quiet-arches, rose-marble, lilac-squiggle, olive-linen. `themes/shelves.json` names just those now. The full list for later is `tools/studio3d/shelves-all.json`; the checker refuses a shelf that names a theme that is not there. When I have said yes to the pictures: rebase on `main`, then `tools/build.py`, `tools/build.py --check`, `tools/looks.py`, `tools/themes.py`, `tools/themes.py --check`. **None of these has run on the modern rooms yet.** Nothing here may copy a known piece of furniture or name a brand.
