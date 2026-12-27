# Make your own theme

Three pictures are enough. Any app that paints pictures can make them, for example Gemini. Everything exact is done by `tools/from_pictures.py`: it cuts the icons, finds the colors, makes widgets and dock, and checks that all of it can be read by day and by night.

Say what you love in the first message, in place of the words in brackets. Send the other two in the same conversation, so that everything belongs together.

**1. The day**

> Paint a tall phone wallpaper, 9:16: **[a small harbor in the morning, with wooden boats]**. Rich detail, natural daylight, one clear subject in the lower two thirds. The upper third is calm and empty, one soft color, because a clock stands there. No words, no numbers, no logos, no people, no frame.

**2. The night**

> The same picture at night. Keep every thing where it is and the same view. Only the light changes: a dark, calm sky and a few warm lamps low in the picture. No words.

**3. The materials**

> Now one sheet, 2:3, with six square samples of materials from this place: two across, three down, all the same size, with a thin white gap. Each square is filled to its edges with one material, seen straight from above, close up, in even light: for example painted wood, rope, sailcloth, wet stone, rusted iron, blue enamel. Keep the middle of every square calm. One of the six is very plain. No objects, no words, no shadows from outside.

Then:

```
python3 tools/from_pictures.py mine day.png night.png sheet.png "Morning harbor"
```

Some apps hand over one ZIP with `day.png`, `night.png`, `materials.png` and `theme.json`:

```
python3 tools/from_pictures.py mine prism-theme.zip
```

Only one wallpaper is needed. What is missing is made from what is there, a field that is wrong is left out, and a color that cannot be read is moved until it can.

`mine/home.jpg` shows a whole home by day and by night. `mine/theme.json` and its parts are a theme like the others, only without a story and sources.

## Good to know

- Rounded squares, uneven gaps and other sizes are fine. A sheet on its side is read as three across and two down.
- The calmest of the six becomes the widgets and the dock.
- If a material is too lively for a sign to be read on it, it is made calmer in steps, until it can be.
- Signs of apps are never painted, and nobody should ask for them. The apps bring their own.
- A theme you made is yours and stays with you. For the gallery there are more rules, in [THEMES.md](THEMES.md): an invented room with nothing copied in it, or a real craft with sources that were read, and never anything that belongs to somebody else.
