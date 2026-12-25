# Smooth Wallpapers

**The wallpapers that Smooth Launcher shows in its gallery, for everyone to see.**

| 2027 | Snowfall | Ridge | Wave | Orbit |
| --- | --- | --- | --- | --- |
| ![2027, moving](wallpapers/2027/preview/motion.webp) | ![Snowfall, moving](wallpapers/snowfall/preview/motion.webp) | ![Ridge](wallpapers/ridge/preview/tall.webp) | ![Wave](wallpapers/wave/preview/tall.webp) | ![Orbit](wallpapers/orbit/preview/tall.webp) |
| Live | Live | Day and night | Day and night | Day and night |

## What this is

Smooth Launcher is a home screen for Android. This repository is where its wallpapers live. The launcher reads one list, [`catalog.json`](catalog.json), shows small previews, and downloads a wallpaper only when you pick it. A new wallpaper added here shows up in the app without an app update.

It comes in three kinds:

| Kind | What it is |
| --- | --- |
| **Live** | A small text file that says what to draw and how it moves: pixels, vector shapes, snow, stars, fireworks. The launcher draws it itself, so it is sharp on every screen and only a few kilobytes. |
| **Picture** | One picture, with a depth map if it has one. |
| **Scene** | Several pictures of one place, from morning to night. The launcher blends them as the day goes on. |

## Quick grabs and hi-fi

Every wallpaper comes in more than one size, so looking around is fast and the one you keep is sharp.

| File | Size | For |
| --- | --- | --- |
| `preview/thumb.webp` | 216 × 468, up to 24 KB | The tiles in the gallery |
| `preview/tall.webp`, `preview/wide.webp` | 540 × 1170 and 880 × 560 | A closer look |
| `preview/motion.webp` | 270 × 585, 6 seconds | Seeing a live one move, on this page |
| `live.json` | 6 to 7 KB | The live wallpaper itself |
| `still-tall.webp`, `still-wide.webp` | 1440 × 3120 and 2560 × 1600 | A live one standing still, in hi-fi |
| `tall-*.webp`, `wide-*.webp` | 1082 × 2342 and 2200 × 1400 | Scenes, at the size they were made |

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

The two live ones are written by a short script, `make.py`, in their folder. Change it, run it, and build again.

Only add pictures you made yourself or may share, and say who made them in `by`.

## License

You may download these wallpapers and use them on your own devices. See [LICENSE](LICENSE) for the rest.
