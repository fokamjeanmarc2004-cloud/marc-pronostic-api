"""Mesure de duplication entre les pages promo d'un meme type (EN / FR).
Methode : texte de <main>, noms de bookmakers et codes remplaces par BK / CODE (sinon le seul changement de nom
ferait paraitre les pages differentes), puis part des suites de 5 mots qui existent aussi dans au moins une AUTRE page.
Usage : python -X utf8 tests/similarite.py [dossier_site]"""
import re, os, sys, html
D = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else os.path.join(os.path.dirname(__file__), "..", "site")
SANS_LISTES = "--sans-listes" in sys.argv
sys.path.insert(0, os.path.dirname(__file__))
NOMS = ["1xBet","1xBit","Melbet","Paripesa","Megapari","WinWin","GoldPari","Linebet","1win","Fastparie","BetAndYou","Betwiner","Afroparie","Afropari","Betwinner","Melbet"]
def texte(path):
    t = open(path, encoding="utf-8").read()
    m = re.search(r"<main.*?</main>", t, re.S); t = m.group(0) if m else t
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    if SANS_LISTES:   # la liste « autres bookmakers » est de la navigation, pas du contenu : on ne la compte pas
        t = re.sub(r'<div class="related">.*?</div>\s*</section>', " ", t, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    for n in NOMS: t = re.sub(re.escape(n), "BK", t, flags=re.I)
    t = re.sub(r"\b(FFN|FJM|ESS22|CMF)\b", "CODE", t)
    return re.findall(r"\w+", t.lower())
def mesure(fichiers):
    sh = {}
    for f in fichiers:
        w = texte(os.path.join(D, f)); sh[f] = {tuple(w[i:i+5]) for i in range(len(w) - 4)}
    out = {}
    for f, s in sh.items():
        autres = set().union(*[v for k, v in sh.items() if k != f]) if len(sh) > 1 else set()
        out[f] = (len(s & autres) / max(1, len(s)), len(s))
    return out
if __name__ == "__main__":
    groupes = {"EN": [f for f in os.listdir(D) if re.fullmatch(r"[\w\-]+-promo-code\.html", f)],
               "FR": [f for f in os.listdir(D) if re.fullmatch(r"code-promo-[\w\-]+\.html", f) and f.count("-") == 2]}
    for g, fs in groupes.items():
        if len(fs) < 2: continue
        r = mesure(sorted(fs)); moy = sum(v[0] for v in r.values()) / len(r)
        print(f"{g} : {len(fs)} pages, duplication moyenne {moy:.0%} (min {min(v[0] for v in r.values()):.0%}, max {max(v[0] for v in r.values()):.0%})")
        for f, (p, n) in sorted(r.items()): print(f"   {f:38s} {p:4.0%}  ({n} suites de 5 mots)")
