# Where the cosmos pictures come from
- Moon, Saturn, sky, land: drawn by our own code (art.js). Only the Earth uses outside pictures (below).
- Positions of the Moon's seas and large craters, Saturn's ring radii: published measurements, typed in as numbers.
- Orbits: JPL's approximate planet elements. Moon, Jupiter's moons, ring tilt: J. Meeus, Astronomical Algorithms.
- Checked against JPL Horizons. Star places checked against the Yale Bright Star Catalogue (NASA HEASARC bsc5p).

## The two pictures of the Earth (inside earth-tex.js, made smaller to 2048 x 1024)
- Day: Blue Marble Next Generation, January 2004 (world.200401.3x5400x2700.jpg). Credit: NASA Earth Observatory.
- Night: Black Marble 2016 (BlackMarble_2016_01deg.jpg). Credit: NASA Earth Observatory.
- Terms read on 2026-12-31: https://www.nasa.gov/nasa-brand-center/images-and-media/ (NASA material is generally
  not under US copyright; name NASA as the source; never suggest NASA endorses a product; no NASA logos) and the
  Blue Marble Next Generation page (credit "NASA Earth Observatory"). No page stating a credit line for the 2016
  night picture was read.
- The app should show "Earth pictures: NASA Earth Observatory" with its other credits.

## Where the pictures are not exact (never call them exact in a text for people)
- Jupiter's moons are on the right side and in the right order, but drawn closer in. No Great Red Spot.
- Star trails have faint added stars around the 110 real ones.
- Moon surface and the Milky Way's look are painted; their places are computed. Saturn's slant on screen is chosen.
- Meteor streaks (first prototype) show where, not how many.
- Overhead has faint added stars and a painted Milky Way; its firs are invented.
- Planets from above: directions from the Sun are computed, distances and sizes are not to scale.
- Meteor streaks in "Your sky now" show where a shower comes from, never how many or when one falls.
- Highest constellation is chosen among figures with five or more drawn stars, and enlarged to fill about two thirds
  of the width: it is not shown at its true size.
- The Earth has no clouds, and its land and ice are January's all year: in July the north shows snow that is not there.
- City lights are from 2016 and drawn brighter than the eye would see them. The blue air at the edge is painted.
