"""Puts cosmos.html together from page.html, sky.js and scenes.js: one file that needs nothing else."""
import pathlib
h = pathlib.Path(__file__).parent
(h / "cosmos.html").write_text((h / "page.html").read_text().replace("/*SKY*/", (h / "sky.js").read_text()).replace("/*SCENES*/", (h / "scenes.js").read_text()))
