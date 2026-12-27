# Two crafts, all 60 of each

Sixty stitched objects for White Thread (`cloth/`) and sixty glazed ones for Tile Street (`glaze/`), 432 dots wide on clear ground. They wait for the owner's yes and are not in `icons/` yet.

- `cloth-60.webp`, `glaze-60.webp`: all 60 large on their own wallpaper, by day (left) and at night.
- `cloth-at-48.webp`, `glaze-at-48.webp`: all 60 at 48 dp, two dots for each dp, on their own wallpaper and three busy ones, by day (top) and at night.
- `seen.txt`: how much of the outline stands out at 3 to 1, in percent, on light, middle and dark ground, on the own dock and on the own wallpaper. `busy.txt`: the same on five wallpapers, the lowest ones named.

`python3 make.py cloth` and `python3 make.py glaze` draw them, with `objects.py` for the shapes of 52 and `cloth.py` and `glaze.py` for the first eight and the material. `seen.py`, `sheet60.py` and `busy.py` need the path of a checkout of `main`.

- **White Thread.** Kogin from Tsugaru: white cotton that runs along the weft of indigo hemp. Every stitch goes over 1, 3 or 5 threads, counted by the program. Undyed linen, a pale indigo, blue thread on linen, the dashed seams and the cord round the edge are our own additions, not old custom. The horse bit pattern is left out, because it is said to protect people in the mountains. Sources: [kogin.net, patterns](https://kogin.net/rekishi3.html), [kogin.net, three kinds](https://kogin.net/rekishi2.html), [Embroiderers' Guild of America](https://egausa.org/embroidery-technique-from-around-the-world-kogin/).
- **Tile Street.** Faience: metal colors on white tin glaze. Cobalt, antimony yellow, manganese and copper green. Tiles cut along the contour of a figure were made in Portugal in the 18th and 19th centuries. The objects themselves are ours, and so are the flowers, taken from the wallpaper, and the thin cobalt line round the white rim. Music is a Portuguese guitar with the snail scroll of the Lisbon model; its twelve strings are six pairs, drawn as six lines. Sources: [Azulejo](https://pt.wikipedia.org/wiki/Azulejo), [a welcome figure in the National Tile Museum](https://artsandculture.google.com/asset/female-welcome-figure/0wG97omgoDwwyw), [Portuguese guitar](https://en.wikipedia.org/wiki/Portuguese_guitar).
- **Not confirmed by a source we could read:** in which order the tile painters set outline and wash, and the fan shape of the guitar's head. So the theme must not state either as a fact.

Travel came later, as number 61: `make.py cloth travel`, `make.py glaze travel weather`. The large sheets here still show 60.
