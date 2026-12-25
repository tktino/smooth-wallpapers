# Smooth Wallpapers

**The wallpapers that Smooth Launcher shows in its gallery, for everyone to see.**

## The wallpapers

<!-- gallery: tools/build.py writes this part -->

### Live pixels

Small pictures of big pixels, always moving.

| **2027** | **Snowfall** | **Aurora** | **Neon Rain** |
| :---: | :---: | :---: | :---: |
| <img src="wallpapers/2027/preview/motion.webp" width="200" alt="2027"> | <img src="wallpapers/snowfall/preview/motion.webp" width="200" alt="Snowfall"> | <img src="wallpapers/aurora/preview/motion.webp" width="200" alt="Aurora"> | <img src="wallpapers/neon-rain/preview/motion.webp" width="200" alt="Neon Rain"> |
| The old year drops out, the new one falls into place. Pixel numbers and fireworks over a smooth night. | Bitmap snow on gray. The near flakes fall in front of the clock, the far ones behind it. | Northern lights in stepped curtains over a sleeping pixel forest. | A wet city at night. The signs flicker, the street mirrors them. |

| **Autumn Line** | **Window Cat** |   |   |
| :---: | :---: | :---: | :---: |
| <img src="wallpapers/autumn-line/preview/motion.webp" width="200" alt="Autumn Line"> | <img src="wallpapers/window-cat/preview/motion.webp" width="200" alt="Window Cat"> |  |  |
| A little red train crosses a viaduct while the leaves come down. | A cat in the afternoon sun. It blinks, and its tail never rests. |   |   |

### Live art

Drawn with shapes instead of pixels, and just as alive.

| **Koi** | **Blossom** | **Lanterns** | **Orrery** |
| :---: | :---: | :---: | :---: |
| <img src="wallpapers/koi/preview/motion.webp" width="200" alt="Koi"> | <img src="wallpapers/blossom/preview/motion.webp" width="200" alt="Blossom"> | <img src="wallpapers/lanterns/preview/motion.webp" width="200" alt="Lanterns"> | <img src="wallpapers/orrery/preview/motion.webp" width="200" alt="Orrery"> |
| Three koi circle under lily pads, seen from above. | A cherry branch in front of a pale mountain, and petals on the wind. | Paper lanterns rise from a lake at dusk. | A brass model of the planets on old paper, turning at its own pace. |

| **Night Drive** | **Fireflies** | **Jellyfish** | **Quarter Turn** |
| :---: | :---: | :---: | :---: |
| <img src="wallpapers/night-drive/preview/motion.webp" width="200" alt="Night Drive"> | <img src="wallpapers/fireflies/preview/motion.webp" width="200" alt="Fireflies"> | <img src="wallpapers/jellyfish/preview/motion.webp" width="200" alt="Jellyfish"> | <img src="wallpapers/quarter-turn/preview/motion.webp" width="200" alt="Quarter Turn"> |
| A striped sun, two palms and a grid that never ends. | A clearing at night, and the small lights that live there. | Three jellyfish breathe in the last light from above. | Bold tiles that turn a quarter, one after another. |

### Day and night

One place that follows the light, from morning to night.

| **Ridge** | **Wave** | **Orbit** | **Dunes** |
| :---: | :---: | :---: | :---: |
| <img src="wallpapers/ridge/preview/tall.webp" width="200" alt="Ridge"> | <img src="wallpapers/wave/preview/tall.webp" width="200" alt="Wave"> | <img src="wallpapers/orbit/preview/tall.webp" width="200" alt="Orbit"> | <img src="wallpapers/dunes/preview/tall.webp" width="200" alt="Dunes"> |
| A mountain by a lake, from first light to a night of stars. | One long wave of color, by day and by night. | The edge of a planet, by day and by night. | A star dune, from first light to a night of stars. |

| **Islands** | **Canyon** | **Cape** |   |
| :---: | :---: | :---: | :---: |
| <img src="wallpapers/islands/preview/tall.webp" width="200" alt="Islands"> | <img src="wallpapers/canyon/preview/tall.webp" width="200" alt="Canyon"> | <img src="wallpapers/cape/preview/tall.webp" width="200" alt="Cape"> |  |
| A green rock in a warm sea, all day long. | A red butte above a canyon that glows in the evening. | A lighthouse in flat shapes. Its beam comes on when the sun goes. |   |

### Pictures with depth

Still pictures the clock can stand in.

| **Marble** | **Paper Cut** | **Spheres** | **Halo** |
| :---: | :---: | :---: | :---: |
| <img src="wallpapers/marble/preview/tall.webp" width="200" alt="Marble"> | <img src="wallpapers/papercut/preview/tall.webp" width="200" alt="Paper Cut"> | <img src="wallpapers/spheres/preview/tall.webp" width="200" alt="Spheres"> | <img src="wallpapers/halo/preview/tall.webp" width="200" alt="Halo"> |
| Teal ink, ivory and veins of gold. | A valley cut from sheets of paper, each with its own shade. | Glazed spheres in every size, in the light of one window. | A planet that throws its shade on its own rings. |

<!-- end of gallery -->

## What this is

Smooth Launcher is a home screen for Android. This repository is where its wallpapers live. The launcher reads one list, [`catalog.json`](catalog.json), shows small previews, and downloads a wallpaper only when you pick it. A new wallpaper added here shows up in the app without an app update.

It comes in three kinds:

| Kind | What it is |
| --- | --- |
| **Live** | A small text file that says what to draw and how it moves: pixels, vector shapes, snow, stars, fireworks. The launcher draws it itself, so it is sharp on every screen and small. |
| **Picture** | One picture, with a depth map if it has one. |
| **Scene** | Several pictures of one place, from morning to night. The launcher blends them as the day goes on. |

## Categories

The gallery is sorted into categories, and the launcher shows them in the same order as this page. They are listed in [`categories.json`](categories.json), and every wallpaper names the one it belongs to.

## Quick grabs and hi-fi

Every wallpaper comes in more than one size, so looking around is fast and the one you keep is sharp.

| File | Size | For |
| --- | --- | --- |
| `preview/thumb.webp` | 216 × 468, up to 24 KB | The tiles in the gallery |
| `preview/tall.webp`, `preview/wide.webp` | 540 × 1170 and 880 × 560 | A closer look |
| `preview/motion.webp` | 270 × 585, 6 seconds | Seeing a live one move, on this page |
| `live.json` | 6 to 90 KB | The live wallpaper itself |
| `still-tall.webp`, `still-wide.webp` | 1440 × 3120 and 2560 × 1600 | A live one standing still, in hi-fi |
| `tall-*.webp`, `wide-*.webp` | 1082 × 2342 and 2200 × 1400 | Scenes, in every light |
| `tall.webp`, `wide.webp` | 1440 × 3120 and 2560 × 1600 | Pictures, in hi-fi |

## Depth

Wallpapers can say how near each part is, and the launcher uses that twice: the clock stands *in* the picture, behind what is near and in front of what is far, and everything shifts a little as you tilt the device.

- **Live** wallpapers give every layer a depth from 0 (far) to 1 (near). In Snowfall the big flakes fall in front of the clock and the small ones behind it.
- **Pictures** and **scenes** bring a gray map, `depth-*.webp`: black is far, white is near.
- **Scenes** also bring `front-*.webp`, what stands before the clock, already cut out.

## How the launcher finds it

```
https://raw.githubusercontent.com/tktino/smooth-wallpapers/main/catalog.json
```

Every file in the list has its path, size in bytes and SHA-256. The launcher throws away a file that does not match. Nothing here is a program: a live wallpaper is a list of shapes and numbers, and no code is downloaded.

The gallery is in the edition of Smooth Launcher that you install yourself. The Play Store edition has no internet access, so it shows only the wallpapers it comes with.

The whole format is in [docs/FORMAT.md](docs/FORMAT.md).

## Add a wallpaper

1. Make a folder in `wallpapers/`, named with small letters, digits and dashes.
2. Put your files and a `wallpaper.json` in it. The ones that are there are good to copy from.
3. Run the build. It makes the previews, checks everything and writes the list. It needs Python 3.9 or later.

```bash
pip install pillow
```

```bash
python3 tools/build.py
```

Most wallpapers are made by a short script, `make.py`, in their folder. Change it, run it, and build again. Live ones use the helpers in `tools/kit.py`. Rendered ones use `tools/render.py`, which also needs `numpy`.

Only add pictures you made yourself or may share, and say who made them in `by`.

## License

You may download these wallpapers and use them on your own devices. See [LICENSE](LICENSE) for the rest.
