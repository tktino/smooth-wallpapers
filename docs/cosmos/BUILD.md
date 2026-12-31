# Cosmos wallpapers: what the builder needs

Reference: `art.js` (drawing), `sky.js` (positions), `scenes.js` (star and line lists). Live page: `art.html`.
The app's `Heaven` already has Sun, Moon, five planets, heights, bearings and lit side: keep it. Only add the
stars with their lines, precession, Saturn's ring tilt, Jupiter's moons, the tilt of the Moon's face and the
tilt of Jupiter's equator.

## Cost
Time for one painting at 1080 x 2340 in desktop Chrome **with the graphics chip off**, three runs. A phone
will differ: measure there before deciding anything.

| Wallpaper | First painting | Again, from the kept bitmap | Kept bitmap | Computed | Paint anew when |
|---|---|---|---|---|---|
| Moon | 1.3 to 1.9 s | 12 to 17 ms | 734 x 734 | phase, lit side, tilt, distance | lit share moves 1 %, or the face turns 3 degrees |
| Saturn | 1.3 to 1.9 s | 5 to 18 ms | 1068 x 660 | ring tilt, sun angle | tilt moves 0.01 degrees (days apart) |
| Your sky | 25 to 40 ms | 10 to 30 ms | none | stars, planets, Sun, Moon, sky colour | each minute while seen |
| Jupiter | 50 to 105 ms | 8 to 15 ms | 314 x 314 | four moons, tilt | moons each minute; planet once |
| Star trails | 35 to 65 ms | 33 to 52 ms | none | three hours of arcs | every few minutes while seen |
| Milky Way | 0.7 to 1.0 s | 40 to 52 ms | 540 x 1053 | galaxy place for each dot, best direction | every 5 minutes while seen |

## Rules
- Paint the three slow ones off the main thread and keep the bitmap. Never on a timer while nothing is seen.
- The Moon's surface (grey and height) can be worked out once and kept; then only the light is new each time.
- Words are off unless switched on, and never at the lower edge.
- Moon below the horizon: it is still shown, turned as the numbers give it through the ground; the words say
  it is below. Jupiter and Saturn likewise.
- Milky Way while the Sun is higher than 12 degrees below the horizon: the coming night is shown (first time
  the Sun is 14 degrees down, else the darkest of the next day), and the words say its time.
- Place never leaves the device.

## Pixel art (a set of its own: `pixel.html`, `pixel.js`)
The same six, in our own set of colours, enlarged without a filter. Words are drawn over it at full size.

**The grid comes from the window:** one dot is `d = floor(min(width / 180, height / 390))` screen pixels, the grid
is `width / d` by `height / d`, one dot is 2 units. A wider window shows more sky at the sides, never more than
once round. Do not scale a fixed grid.

Time at 1080 x 2340 (grid 180 x 390) in desktop Chrome with the graphics chip off, three runs:

| Wallpaper | First painting | Again | Kept bitmap before the colours are set |
|---|---|---|---|
| Moon | 160 to 200 ms | 16 to 18 ms | 122 x 122 |
| Saturn | 110 to 155 ms | 6 to 16 ms | 178 x 110 |
| Your sky | 11 to 22 ms | 9 to 18 ms | none |
| Jupiter | 10 to 23 ms | 7 to 14 ms | 54 x 54 |
| Star trails | 15 to 31 ms | 10 to 32 ms | none |
| Milky Way | 70 to 280 ms | 10 to 19 ms | 180 x 351 |

## Notes for later (wide screens)
- The Moon, Saturn and Jupiter may be about a third larger than on a phone, as long as widgets keep their place.
- Star trails: leave out an arc that stands far outside the others (one long one shows at the left).

## The other four (`four.js`): Overhead, Sun today, Planets from above, Highest constellation
Painted first, pixel versions on the same pages. Time for one painting at 1080 x 2340, desktop Chrome with the
graphics chip off, three runs.

| Wallpaper | Painted, first | Painted, again | Pixel, first | Computed | Paint anew when |
|---|---|---|---|---|---|
| Overhead | 120 to 270 ms | 8 to 10 ms | 26 to 44 ms | dome of the galaxy (468 x 468 kept), stars, planets, Moon | every 5 minutes while seen |
| Sun today | 18 to 36 ms | 11 to 20 ms | 22 to 37 ms | the day's path, sunrise and sunset | each minute while seen |
| Planets from above | 8 to 12 ms | 8 to 13 ms | 8 to 23 ms | eight places and their tails | once a day |
| Highest constellation | 28 to 52 ms | 20 to 44 ms | 6 to 25 ms | which figure is highest | every few minutes while seen |

- Sunrise and sunset: the Sun's centre at -0.833 degrees, to the minute. The day runs midnight to midnight by the
  Sun at the place, so a time zone that does not match cannot split it.
- By day Highest constellation shows the coming night's and says its time.
- Meteor showers are part of "Your sky now": on a shower's nights, five streaks away from its radiant.

## Earth now (earth.js, earth-tex.js)
- A globe seen from straight above the person's place; the Sun's place (planet('sun') and sidereal) decides day,
  night and twilight. City lights on the night side. A ring marks the person.
- Repaint every 2 minutes (the day line moves half a degree in that time). Painted: the globe is at most 670 dots
  across; pixel: 134. Desktop first paint 99 ms and again 7 ms (pixel 11 and 4), after the two pictures are read.
- Read the two pictures once: 2048 x 1024 each, about 16 MB of memory unpacked. Ship them as two JPEG files
  (about 220 KB and 130 KB), not as text, and show "Earth pictures: NASA Earth Observatory" in the credits.
- Not measured on a phone.

