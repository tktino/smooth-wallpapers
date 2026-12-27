# Icon sets

A set has one picture for each purpose of an app: phone, camera, mail. They are own designs, never the logo of a brand or a protected sign.

`icons/<set>/<purpose>.webp` is 192 by 192 pixels on a clear ground, drawn as 64 by 64 with a dark line around it, so it can be seen on any wallpaper. To keep it pixel art, take every third pixel to get the 64 by 64, enlarge that by the largest whole number that fits, without a filter, and put it in the middle. `icons/<set>/make.py` draws them.

**Cozy Magic** has the first 20: phone, messages, mail, camera, photos, browser, calendar, clock, calculator, maps, music, settings, files, notes, contacts, store, weather, video, health, games.

The set rests at 20 until Prism is public: it takes about 60 to be of use on a home screen. Which app gets which picture is up to the launcher, and not part of this repository yet.

Sets of the other kind say how any sign is drawn and what it stands on, so they dress every app: see [HANDS.md](HANDS.md).
