"""Vraies dates de mise à jour des pages (lot 1 « Google », 24/12/2026).

Avant : chaque construction du site écrivait « Mis à jour <mois en cours> » et la date du jour dans les données lues par
Google, même quand la page n'avait pas changé. Maintenant la date vient de dates-pages.json :
    {"page.html": {"date": "2026-12-20", "texte": "<empreinte du texte propre de la page>"}}

- La date ne change que si le texte propre à la page change. Les blocs automatiques (cartes de matchs, menus, pied de page,
  scripts) ne comptent pas : ils changent tout seuls.
- La construction (Netlify) n'écrit jamais ce registre. Si un texte a changé sans que sa date suive, la page garde sa
  dernière date connue, elle sort des dates du plan du site et la construction le signale dans son journal.
- Après une vraie modification de texte :  python dates_pages.py --enregistrer 2026-12-24  (après python build2.py)
"""
import hashlib, html, json, os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
REGISTRE = os.path.join(ICI, "dates-pages.json")
MOIS = {
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
    "ar": ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"],
}
_AUTO = [re.compile(x, re.S | re.I) for x in (
    r"<!--.*?-->", r"<(script|style|svg|template|noscript)\b.*?</\1>",
    r"<nav\b.*?</nav>", r"<footer\b.*?</footer>",
    r'<a class="mcard\b.*?</a>',                                   # cartes de matchs
    r'<p class="(?:eyebrow|heromaj)\b[^>]*>.*?</p>',               # la ligne « Mis à jour … » elle-même
)]

_M = "|".join(m.lower() for l in MOIS.values() for m in l)
_DATE = re.compile(r"\b(?:\d{1,2}(?:er)?\s+(?:de\s+)?(?:%s)|(?:%s)\s+\d{1,2},?|(?:%s))\s+(?:de\s+)?20\d\d\b" % (_M, _M, _M))


def texte_propre(page):
    """Mots écrits pour cette page : titre, description, en-tête et contenu principal, sans les blocs automatiques."""
    g = lambda rx: (re.search(rx, page, re.S) or [0, ""])[1]
    debut = [g(r"<title>(.*?)</title>"), g(r'<meta name="description" content="([^"]*)"')]
    corps = re.search(r'<header class="hero\b.*?</header>', page, re.S)
    main = re.search(r"<main\b.*?</main>", page, re.S)
    t = (corps[0] if corps else "") + " " + (main[0] if main else "")
    for rx in _AUTO:
        t = rx.sub(" ", t)
    t = html.unescape(" ".join(debut) + " " + re.sub(r"<[^>]+>", " ", t)).lower()
    t = _DATE.sub(" date ", t)                       # une date écrite automatiquement n'est pas une modification
    return " ".join(re.findall(r"\w+", re.sub(r"\b20\d\d\b", "aaaa", t)))   # l'année des titres avance seule : idem


def empreinte(page):
    return hashlib.sha256(texte_propre(page).encode("utf-8")).hexdigest()[:16]


_MOT = {"fr": "Mis à jour ", "en": "Updated ", "es": "Actualizado en ", "ar": "تحديث "}


def charger(chemin=REGISTRE):
    """Registre des dates ; vide si le fichier manque (les pages n'affichent alors aucune date, jamais une fausse)."""
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


_DATES = charger()


def iso(page):
    """Vraie date « AAAA-MM-JJ » de la page, ou "" si elle n'est pas connue."""
    return (_DATES.get(page) or {}).get("date", "")


def mois(lang, date):
    """« décembre 2026 », « December 2026 », « diciembre de 2026 »… à partir d'une date AAAA-MM-JJ."""
    a, m = date[:4], int(date[5:7])
    return MOIS[lang][m - 1] + (" de " if lang == "es" else " ") + a


def phrase(lang, page, avant=" · ", mot=None):
    """« · Mis à jour décembre 2026 » avec la vraie date de la page ; rien du tout si la date n'est pas connue."""
    d = iso(page)
    return avant + (_MOT[lang] if mot is None else mot) + mois(lang, d) if d else ""


def controler(sortie):
    """Pages du registre dont le texte a changé depuis la date enregistrée (ou qui n'existent plus)."""
    change, absentes = [], []
    for page, r in sorted(_DATES.items()):
        p = os.path.join(sortie, page)
        if not os.path.exists(p):
            absentes.append(page)
        elif empreinte(open(p, encoding="utf-8").read()) != r["texte"]:
            change.append(page)
    return change, absentes



def dater_plan(plan, exclues=()):
    """Ajoute <lastmod> dans sitemap.xml aux pages du registre dont le texte est bien celui de la date enregistrée."""
    n = 0

    def un(m):
        nonlocal n
        d = "" if m[2] in exclues else iso(m[2])
        n += bool(d)
        return m[0] + (f"<lastmod>{d}</lastmod>" if d else "")

    with open(plan, encoding="utf-8") as f:
        t = re.sub(r"<loc>(https?://[^/<]+/)([^<]*)</loc>", un, f.read())
    with open(plan, "w", encoding="utf-8") as f:
        f.write(t)
    return n


def enregistrer(sortie, date, chemin=REGISTRE):
    """Après une vraie modification : la nouvelle date est donnée aux seules pages dont le texte a changé."""
    if not re.fullmatch(r"20\d\d-[01]\d-[0-3]\d", date):
        raise SystemExit("Date attendue : AAAA-MM-JJ")
    reg = charger(chemin)
    change, absentes = controler(sortie)
    for page in change:
        reg[page] = {"date": date, "texte": empreinte(open(os.path.join(sortie, page), encoding="utf-8").read())}
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(reg, ensure_ascii=False, indent=0, sort_keys=True) + "\n")
    print(len(change), "page(s) datée(s) du", date, ":", ", ".join(change) or "-")
    if absentes:
        print("Absentes du site construit (laissées dans le registre) :", ", ".join(absentes))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--enregistrer":
        enregistrer(os.path.join(ICI, "site"), sys.argv[2])
    else:
        print(__doc__)
