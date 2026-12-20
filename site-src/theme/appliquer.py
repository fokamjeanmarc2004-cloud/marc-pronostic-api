"""Apercu rapide du theme clair SANS reconstruire le site (iteration du CSS).
Remplace, dans site/style.css, tout ce qui suit le marqueur par theme/clair.css (le marqueur est ajoute s'il manque).
Le build (build2.py) fait la meme chose a chaque construction : ce script ne sert que pendant la mise au point."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
MARQ = "/*==THEME-CLAIR==*/"
css_path = os.path.join(ICI, "..", "site", "style.css")
css = open(css_path, encoding="utf-8").read()
base = css.split(MARQ)[0]
th = open(os.path.join(ICI, "clair.css"), encoding="utf-8").read()
th += "\n/*==IDENTITE==*/\n" + open(os.path.join(ICI, "identite.css"), encoding="utf-8").read()
open(css_path, "w", encoding="utf-8").write(base + MARQ + "\n" + th)
print("theme applique :", len(th), "octets")
