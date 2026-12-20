"""Test : les libelles d'annee suivent l'annee en cours, les dates et les adresses ne bougent pas.
Lancer : python -X utf8 tests/test_annee.py   (extrait la fonction de build2.py, ne lance pas le build)"""
import re, sys, os
src = open(os.path.join(os.path.dirname(__file__), "..", "build2.py"), encoding="utf-8").read()
bloc = src[src.index("_MOIS = ("):src.index("_AN = str(_NOW.year)")]
ns = {"re": re}; exec(bloc, ns)
f = ns["rouler_annee"]
doit_changer = [
    ("<title>Code Promo 1xBet 2026 : FFN | Cousin Marc</title>", "<title>Code Promo 1xBet 2027 : FFN | Cousin Marc</title>"),
    ("Quel est le meilleur code promo 1xBet en 2026 ?", "Quel est le meilleur code promo 1xBet en 2027 ?"),
    ("<h1>Promo Code <span>1xBet</span> 2026</h1>", "<h1>Promo Code <span>1xBet</span> 2027</h1>"),
    ("© 2026 Cousin Marc Pronostic", "© 2027 Cousin Marc Pronostic"),
    ("الرمز الترويجي 1xBet في 2026؟", "الرمز الترويجي 1xBet في 2027؟"),
]
ne_doit_pas_changer = [
    "le jeudi 26 novembre 2026 à 21h00", "Thursday November 26, 2026 at 21:00", "Mis à jour décembre 2026",
    "taux du 15 nov. 2026", "Du 4 au 14 novembre 2026", "diciembre de 2026", "يوم الأربعاء 4 نوفمبر 2026",
    '<a href="comment-sinscrire-1xbet-2026.html">', 'id="winwin-2026"', "codepromowinwin2026", '"datePublished": "2026-06-01"',
    "coupon-cote2-2026-06-27.jpg", "style.css?v=2026-12l", "27/06/2026",
]
ok = True
for avant, apres in doit_changer:
    r, n = f(avant, "2027")
    if r != apres or n < 1: ok = False; print("ECHEC (doit changer):", avant, "->", r)
for t in ne_doit_pas_changer:
    r, n = f(t, "2027")
    if r != t or n: ok = False; print("ECHEC (ne doit pas changer):", t, "->", r)
print("RESULTAT :", "PASS" if ok else "FAIL", f"({len(doit_changer)} changements attendus, {len(ne_doit_pas_changer)} protections)")
sys.exit(0 if ok else 1)
