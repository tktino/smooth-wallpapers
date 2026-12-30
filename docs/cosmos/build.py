"""Puts cosmos.html together from page.html, sky.js and scenes.js: one file that needs nothing else."""
import pathlib
h = pathlib.Path(__file__).parent
(h / "cosmos.html").write_text((h / "page.html").read_text().replace("/*SKY*/", (h / "sky.js").read_text()).replace("/*SCENES*/", (h / "scenes.js").read_text()))
# the painted four: the same engine and lists, their own drawings and page
scenes = (h / "scenes.js").read_text().split("// ---- the page")[0]
(h / "art.html").write_text((h / "art-page.html").read_text().replace("/*SKY*/", (h / "sky.js").read_text()).replace("/*SCENES*/", scenes).replace("/*ART*/", (h / "art.js").read_text()))
