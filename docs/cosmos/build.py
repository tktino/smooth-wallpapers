"""Puts cosmos.html together from page.html, sky.js and scenes.js: one file that needs nothing else."""
import pathlib
h = pathlib.Path(__file__).parent
(h / "cosmos.html").write_text((h / "page.html").read_text().replace("/*SKY*/", (h / "sky.js").read_text()).replace("/*SCENES*/", (h / "scenes.js").read_text()))
# the painted four: the same engine and lists, their own drawings and page
scenes = (h / "scenes.js").read_text().split("// ---- the page")[0]
(h / "art.html").write_text((h / "art-page.html").read_text().replace("/*SKY*/", (h / "sky.js").read_text()).replace("/*SCENES*/", scenes).replace("/*PIXEL*/", (h / "pixel.js").read_text()).replace("/*ART*/", (h / "art.js").read_text().replace("\nif (typeof document", "\n" + (h / "four.js").read_text() + "\nif (typeof document")).replace("/*unused*/", (h / "art.js").read_text()))
# pixel art as wallpapers of their own: the same page, with the switch on
(h / "pixel.html").write_text((h / "art.html").read_text().replace("<title>Cosmos, painted", "<title>Cosmos, pixel art").replace("<b>Cosmos, painted</b>", "<b>Cosmos, pixel art</b>").replace('<input id="pixel" type="checkbox">', '<input id="pixel" type="checkbox" checked>'))
