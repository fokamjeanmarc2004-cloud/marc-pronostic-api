# -*- coding: utf-8 -*-
"""Analyse quotidienne multi-sports de Cousin Marc : football, basket, hockey sur glace.

Moteur de calcul. Il lit des sources publiques (ESPN, 365scores) en lecture seule et ne publie rien lui-meme :
c'est production.py qui ecrit dans le depot. Aucune cote n'est inventee, aucun pari n'est force.

  python analyse/analyse_jour.py --instant "2026-12-22 05:30" --cache cache --sortie sorties   (essai local, rien n'est publie)
"""
import os, sys, json, re, math, time, hashlib, argparse, datetime, unicodedata, urllib.request, urllib.error

UTC = datetime.timezone.utc
DLA = datetime.timezone(datetime.timedelta(hours=1))           # Douala = UTC+1 toute l'annee
UA = {"User-Agent": "Mozilla/5.0 (compatible; CousinMarcCalendrier/1.0; +https://cousinmarc-pronostic.com)", "Accept": "application/json"}
ESPN = ("https://site.web.api.espn.com", "https://site.api.espn.com")
S365 = "https://webws.365scores.com/web/{}/?appTypeId=5&langId=1&timezoneName=Africa/Douala&{}"

# ------------------------------------------------------------------ reglages
CRENEAUX_BOT = (6, 13, 16, 21)        # heures (Douala) ou le bot annonce sur Telegram
MARGE_AVANT_MATCH_MIN = 15            # un match n'est retenu que s'il commence au moins 15 min apres l'annonce
DELAI_PUBLICATION_MIN = 20            # temps laisse au site pour se reconstruire avant une annonce
VARIETE_MAX_MEME_PARI = 3             # au-dela, on prefere un autre pari valable du meme match s'il existe (jamais force)
MAX_APPROFONDIS = {"foot": 40, "basket": 22, "hockey": 26}   # matchs etudies en detail par passage
MAX_PARIS = {"foot": 6, "basket": 4, "hockey": 3}            # paris conseilles par journee
MIN_MATCHS = {"foot": 6, "basket": 8, "hockey": 8}           # matchs officiels joues par equipe avant l'instant
ECART_MODELE_MARCHE = 0.15            # au-dela, le modele et les cotes ne sont pas d'accord : pas de pari
SEUILS = {                            # probabilite minimale pour conseiller un pari
    "foot": {"1": .68, "2": .68, "1X": .82, "X2": .82, "O15": .80, "O25": .70, "U35": .84, "BTTS": .68},
    "basket": {"1": .70, "2": .70, "TOT": .62},
    "hockey": {"1": .64, "2": .64, "TOT": .62},
}
SANS_COTE = 0.03                      # exigence en plus quand la source ne donne aucune cote
PLAFOND_SANS_COTE = 0.90              # sans cote pour recouper, le modele seul ne depasse jamais 90 %
COTE_TROP_BASSE = 0.88                # probabilite implicite au-dela de laquelle la cote (environ 1,10) n'a plus d'interet

FR_LIGUE = {"eng.1": "Premier League", "esp.1": "Liga", "ita.1": "Serie A", "ger.1": "Bundesliga", "fra.1": "Ligue 1",
    "uefa.champions": "Ligue des Champions", "uefa.europa": "Ligue Europa", "uefa.europa.conf": "Ligue Conférence",
    "uefa.nations": "Ligue des nations UEFA", "caf.nations": "CAN", "caf.nations_qual": "Éliminatoires CAN 2027",
    "caf.champions": "Ligue des champions CAF", "caf.confed": "Coupe de la Confédération CAF",
    "por.1": "Liga Portugal", "ned.1": "Eredivisie", "tur.1": "Süper Lig", "bel.1": "Pro League (Belgique)",
    "sco.1": "Premiership (Écosse)", "eng.2": "Championship", "esp.2": "Liga 2", "ita.2": "Serie B", "ger.2": "2. Bundesliga",
    "fra.2": "Ligue 2", "ksa.1": "Saudi Pro League", "rsa.1": "Premiership (Afrique du Sud)", "gre.1": "Super League (Grèce)",
    "eng.fa": "FA Cup", "eng.league_cup": "Coupe de la Ligue anglaise", "esp.copa_del_rey": "Coupe du Roi",
    "esp.super_cup": "Supercoupe d'Espagne", "ita.coppa_italia": "Coupe d'Italie", "ita.super_cup": "Supercoupe d'Italie",
    "ger.dfb_pokal": "Coupe d'Allemagne", "fra.coupe_de_france": "Coupe de France", "por.taca.portugal": "Coupe du Portugal",
    "usa.1": "MLS", "mex.1": "Liga MX", "bra.1": "Championnat du Brésil", "arg.1": "Championnat d'Argentine", "aus.1": "A-League"}
PRIO1 = {"uefa.champions", "uefa.europa", "uefa.europa.conf", "eng.1", "esp.1", "ita.1", "ger.1", "fra.1", "caf.nations",
         "caf.nations_qual", "caf.champions", "caf.confed", "uefa.nations", "fifa.world", "uefa.euro"}
PRIO2 = {"eng.fa", "eng.league_cup", "esp.copa_del_rey", "esp.super_cup", "ita.coppa_italia", "ita.super_cup", "ger.dfb_pokal",
         "fra.coupe_de_france", "por.1", "ned.1", "tur.1", "bel.1", "sco.1", "eng.2", "ksa.1", "rsa.1", "egy.1", "gre.1"}
AFRIQUE = {"Cameroon", "Ivory Coast", "Senegal", "Morocco", "Algeria", "Tunisia", "Egypt", "Nigeria", "Ghana", "South Africa", "Mali",
           "Burkina Faso", "DR Congo", "Congo", "Gabon", "Benin", "Togo", "Guinea", "Kenya", "Africa"}
PAYS_FR = {"Cameroon": "Cameroun", "Ivory Coast": "Côte d'Ivoire", "Senegal": "Sénégal", "Morocco": "Maroc", "Algeria": "Algérie", "Tunisia": "Tunisie",
           "Egypt": "Égypte", "South Africa": "Afrique du Sud", "Uganda": "Ouganda", "Tanzania": "Tanzanie", "Zambia": "Zambie", "Guinea": "Guinée", "Benin": "Bénin",
           "Russia": "Russie", "Czech Republic": "Tchéquie", "Czechia": "Tchéquie", "Poland": "Pologne", "Denmark": "Danemark", "China": "Chine", "Australia": "Australie",
           "South Korea": "Corée du Sud", "Spain": "Espagne", "Italy": "Italie", "Germany": "Allemagne", "Greece": "Grèce", "Turkey": "Turquie", "Türkiye": "Turquie",
           "Argentina": "Argentine", "Brazil": "Brésil", "Japan": "Japon", "Sweden": "Suède", "Switzerland": "Suisse", "Finland": "Finlande", "Slovakia": "Slovaquie",
           "Austria": "Autriche", "Israel": "Israël", "Lithuania": "Lituanie", "Belgium": "Belgique", "Netherlands": "Pays-Bas", "Hungary": "Hongrie", "Uruguay": "Uruguay"}
PAYS_FR.update({"Saudi Arabia": "Arabie saoudite", "UAE": "Émirats arabes unis", "Turkiye": "Turquie", "Scotland": "Écosse", "Sudan": "Soudan", "Ethiopia": "Éthiopie",
                "Libya": "Libye", "Netherlands": "Pays-Bas", "Qatar": "Qatar", "Portugal": "Portugal", "France": "France", "Nigeria": "Nigeria", "Kenya": "Kenya"})
# 365scores, football hors Afrique : seulement les supercoupes, coupes nationales et premieres divisions des pays ci-dessous, quand ESPN ne les donne pas
SUIVIS_365 = {"Saudi Arabia", "UAE", "Qatar", "Italy", "Spain", "France", "Germany", "Portugal", "Netherlands", "Turkiye", "Turkey", "Türkiye", "Greece", "Belgium", "Scotland"}
AFRIQUE_PLUS = {"Uganda", "Sudan", "Angola", "Ethiopia", "Tanzania", "Libya", "Zambia", "Zimbabwe", "Rwanda", "Mauritania", "Niger", "Burundi", "Botswana", "Namibia",
                "Mozambique", "Malawi", "Gambia", "Liberia", "Sierra Leone", "Cape Verde", "Chad", "Madagascar", "Equatorial Guinea", "Central African Republic"}
SUPERCOUPE = re.compile(r"super ?cup|supercopp?a|supercopa|super ?coupe|troph[ée]e des champions", re.I)
COUPE_365 = re.compile(r"\bcup\b|\bcopa\b|\bcoupe\b|\bcoppa\b|pokal|ta[cç]a", re.I)
LIGUES_365 = ("UAE Pro League", "Stars League", "Pro League (Arabie saoudite)", "Saudi Pro League")
# ligue ESPN ou chercher le vrai nom et le logo d'une equipe lue chez 365scores (meme pays, une seule equipe possible, sinon rien)
LIGUE_PAYS = {"Saudi Arabia": "ksa.1", "Turkiye": "tur.1", "Turkey": "tur.1", "Türkiye": "tur.1", "Greece": "gre.1", "Italy": "ita.1", "Spain": "esp.1", "France": "fra.1",
              "Germany": "ger.1", "Portugal": "por.1", "Netherlands": "ned.1", "Belgium": "bel.1", "Scotland": "sco.1", "South Africa": "rsa.1", "Nigeria": "nga.1",
              "Ghana": "gha.1", "Kenya": "ken.1", "Uganda": "uga.1"}
SANS_PAYS = {"", "Europe", "International", "World", "Africa", "USA", "Asia", "South America", "North & Central America"}
DEUXIEME = re.compile(r"division 2|ligue 2|league 2|second|2nd|1st division|national 2|pro b|\bb\b|liga 2|segunda", re.I)
BASKET_TOP = ("NBA", "EuroLeague", "Eurocup", "FIBA Champions League", "Basketball Africa League", "BAL", "LNB Élite", "Liga ACB", "ACB", "Liga Endesa",
              "Lega A", "Lega Basket", "BBL", "Basket League (Grèce)", "BSL", "Super Lig (Turquie)", "VTB United League", "ABA League", "FIBA Europe Cup",
              "CBA (Chine)", "NBL (Australie)")
HOCKEY_TOP = ("KHL", "SHL", "Liiga", "National League (Suisse)", "DEL", "Extraliga (Tchéquie)")
HORS_PERIMETRE = re.compile(r"\(w\)|\.w\.|women|femen|fémin|feminin|frauen|reina|première ligue|premiere ligue|\bwsl\b|nwsl|ncaa|g league|u-?\d\d|u\d\d|youth|friendl|amical|reserve|primavera|junior|all.star", re.I)
J_FR = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
M_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
J_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
M_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
BK_FR = "La cote exacte dépend du bookmaker : compare avant de jouer. Tu peux jouer ce pronostic sur 1xBet, Melbet, Paripesa ou WinWin : inscris-toi avec le code promo FFN pour avoir ton bonus."
BK_EN = "Odds vary from one bookmaker to another, so compare before you bet. You can play this prediction on 1xBet, Melbet, Paripesa or WinWin: sign up with the promo code FFN to get your welcome bonus."
AUTO_FR = "Analyse automatique : elle est calculée à partir des statistiques et des cotes relevées. Elle est distincte du coupon Côte de 2 de Cousin Marc."
TEMPS_FR = "Le pari porte sur le temps réglementaire (90 minutes et arrêts de jeu), sans prolongation ni tirs au but."
TEMPS_EN = "The bet covers regular time (90 minutes plus stoppage time), not extra time or penalties."
AUTO_EN = "Automatic analysis: it is computed from statistics and recorded odds. It is separate from Cousin Marc's own Côte de 2 coupon."


# ------------------------------------------------------------------ outils
def nrm(s):
    s = unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(fc|sc|cf|afc|ac|as|bc|kk|hc|club|de|the|el|al|cd|ud|sv|fk|if|bk)\b", " ", s)
    return [w for w in re.sub(r"[^a-z0-9 ]", " ", s).split() if w]

def meme_equipe(a, b):
    x, y = set(nrm(a)), set(nrm(b))
    if not x or not y: return False
    if x <= y or y <= x: return True
    return len(x & y) >= max(1, min(len(x), len(y)) - 0) and len(x & y) / len(x | y) >= 0.6

def jumeau(m, q):
    """Meme match lu dans les deux sources sous deux ecritures : meme sport, coups d'envoi a 20 minutes pres, une equipe commune."""
    return (m["sport"] == q["sport"] and abs((q["utc"] - m["utc"]).total_seconds()) <= 20 * 60
            and any(meme_equipe(m[x]["n"], q[y]["n"]) for x in ("dom", "ext") for y in ("dom", "ext")))

def dec(us):                       # cote americaine -> cote decimale
    try: us = float(us)
    except (TypeError, ValueError): return None
    if us == 0: return None
    return round(1 + (us / 100 if us > 0 else 100 / -us), 2)

def phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def pois(l, k): return math.exp(-l) * l ** k / math.factorial(k)
def grille(lh, la, n=13):
    g = [[pois(lh, i) * pois(la, j) for j in range(n)] for i in range(n)]
    t = sum(map(sum, g)); return [[x / t for x in r] for r in g]
def P(g, f): return sum(g[i][j] for i in range(len(g)) for j in range(len(g)) if f(i, j))
def fr(x, n=1): return (f"{x:.{n}f}").replace(".", ",")
def pl(n, mot, pluriel=None): return f"{n} {mot if n < 2 else (pluriel or mot + 's')}"
def pc(p): return f"{round(100 * p)} %"
def quand(t, en=False):
    d = t.astimezone(DLA)
    if en: return f"{J_EN[d.weekday()]} {d.day} {M_EN[d.month - 1]} at {d:%H:%M}"
    return f"{J_FR[d.weekday()]} {d.day}{'er' if d.day == 1 else ''} {M_FR[d.month - 1]} à {d.hour} h {d:%M}"
def iso(s):
    s = s.replace("Z", "+00:00")
    if re.search(r"T\d\d:\d\d[+-]", s): s = s[:16] + ":00" + s[16:]
    return datetime.datetime.fromisoformat(s).astimezone(UTC)


class Net:
    """Lectures GET uniquement, avec memoire sur disque (essais reproductibles) et compte des echecs par source."""
    def __init__(self, cache=None, pannes=(), hors_ligne=False):
        self.cache, self.pannes, self.hors = cache, set(pannes), hors_ligne
        self.lus, self.echecs, self.memo, self.t0 = {}, {}, {}, {}
        if cache: os.makedirs(cache, exist_ok=True)

    def lire(self, source, url):
        if url in self.memo: return self.memo[url]
        self.memo[url] = d = self._lire(source, url)
        return d

    def _lire(self, source, url):
        if source in self.pannes:
            self.echecs[source] = self.echecs.get(source, 0) + 1; return None
        f = os.path.join(self.cache, source + "-" + hashlib.sha1(url.encode()).hexdigest()[:20] + ".json") if self.cache else None
        if f and os.path.exists(f):
            with open(f, encoding="utf-8") as h: d = json.load(h)
            self.lus[source] = self.lus.get(source, 0) + 1; return d
        if self.hors:
            self.echecs[source] = self.echecs.get(source, 0) + 1; return None
        urls = [url.replace("HOST", h) for h in ESPN] if "HOST" in url else [url]
        for essai in range(3):
            for u in urls:
                try:
                    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=35) as r:
                        d = json.loads(r.read().decode("utf-8"))
                    self.lus[source] = self.lus.get(source, 0) + 1
                    self.t0.setdefault(source, datetime.datetime.now(UTC))
                    if f:
                        with open(f, "w", encoding="utf-8") as h: json.dump(d, h)
                    time.sleep(0.12)
                    return d
                except urllib.error.HTTPError as e:
                    if e.code in (400, 404, 410) and u == urls[-1]: break
                except Exception:
                    pass
            time.sleep(1.5 + essai * 2)
        self.echecs[source] = self.echecs.get(source, 0) + 1
        return None


# ------------------------------------------------------------------ collecte
ETATS_ESPN = {"STATUS_POSTPONED": "reporté", "STATUS_CANCELED": "annulé", "STATUS_ABANDONED": "abandonné",
              "STATUS_SUSPENDED": "suspendu", "STATUS_DELAYED": "retardé", "STATUS_FORFEIT": "forfait"}

def sc(x):
    v = x.get("score")
    if isinstance(v, dict): v = v.get("value")
    try: return float(v)
    except (TypeError, ValueError): return None

def match_espn(ev, sport, chemin):
    try:
        c = ev["competitions"][0]; cs = {x["homeAway"]: x for x in c["competitors"]}
        st = ev["status"]["type"]; h, a = cs["home"], cs["away"]
        blob = json.dumps(c.get("odds") or "")
        lg = re.search(r'"league": "([a-z0-9._-]+)"', blob)
        slug = lg.group(1) if lg else (chemin.split("/")[1] if "/all" not in chemin else None)
        saison = (ev.get("season") or {}).get("slug") or ""
        return {"id": str(ev["id"]), "src": "espn", "sport": sport, "chemin": chemin, "slug": slug, "saison": saison,
                "comp": FR_LIGUE.get(slug) or {"nba": "NBA", "nhl": "NHL"}.get(slug) or re.sub(r"^\d{4}(-\d\d)?-", "", saison).replace("-", " ").strip().title() or "?",
                "utc": iso(ev["date"]), "x": ETATS_ESPN.get(st.get("name")), "etat": st.get("state"), "a_confirmer": c.get("timeValid") is False,
                "dom": {"id": str(h["team"]["id"]), "n": h["team"].get("displayName") or h["team"].get("name"), "eid": str(h["team"]["id"]), "logo": h["team"].get("logo")},
                "ext": {"id": str(a["team"]["id"]), "n": a["team"].get("displayName") or a["team"].get("name"), "eid": str(a["team"]["id"]), "logo": a["team"].get("logo")},
                "neutre": bool(c.get("neutralSite")), "sc": (sc(h), sc(a)) if st.get("completed") else None,
                "detail_fin": st.get("shortDetail") or st.get("detail") or ""}
    except (KeyError, IndexError, TypeError, ValueError):
        return None

NOMS_365 = {("Super Cup", "Saudi Arabia"): "Supercoupe d'Arabie saoudite", ("Turkiye Cup", "Turkiye"): "Coupe de Turquie", ("Greece Cup", "Greece"): "Coupe de Grèce",
            ("Kings Cup", "Saudi Arabia"): "Coupe du Roi (Arabie saoudite)", ("King Cup", "Saudi Arabia"): "Coupe du Roi (Arabie saoudite)"}
def nom_365(nom, pays):
    nom = re.sub(r"\s*-\s*(Regular Season|Group Stage|Group [A-Z0-9]+|Championship Round|Relegation Round|Playoffs?|Final|Semi Finals?|Quarter Finals?|Round of \d+|\d+(st|nd|rd|th) Round|3rd Place)$", "", nom).strip()
    if nom in ("NBA", "NHL", "KHL") or pays in SANS_PAYS: return nom
    return NOMS_365.get((nom, pays)) or f"{nom} ({PAYS_FR.get(pays, pays)})"

def match_365(g, sport, comps, pays):
    try:
        txt = (g.get("statusText") or "").lower()
        x = "annulé" if "cancel" in txt else "abandonné" if "abandon" in txt else "suspendu" if "suspend" in txt else "reporté" if "postp" in txt else None
        sg = g.get("statusGroup"); h, a = g["homeCompetitor"], g["awayCompetitor"]
        cp = comps.get(g.get("competitionId")) or {}
        s = lambda c: float(c["score"]) if isinstance(c.get("score"), (int, float)) and c["score"] >= 0 else None
        return {"id": "s" + str(g["id"]), "src": "s365", "sport": sport, "cid": g.get("competitionId"), "slug": None, "saison": "",
                "comp": nom_365(g.get("competitionDisplayName") or cp.get("name") or "?", pays.get(cp.get("countryId"), "")), "pays": pays.get(cp.get("countryId"), ""),
                "utc": iso(g["startTime"]), "x": x, "etat": "post" if sg == 4 else "in" if sg == 3 else "pre", "a_confirmer": False,
                "dom": {"id": str(h["id"]), "n": h.get("name"), "court": h.get("shortName")}, "ext": {"id": str(a["id"]), "n": a.get("name"), "court": a.get("shortName")},
                "finale": (g.get("stageName") or "").strip().lower() == "final", "neutre": (g.get("stageName") or "").strip().lower() == "final",
                "sc": (s(h), s(a)) if sg == 4 else None, "detail_fin": g.get("statusText") or ""}
    except (KeyError, TypeError, ValueError):
        return None

FICHIER_LIGUES = os.environ.get("CM_LIGUES") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "ligues-espn.json")
FICHIER_LOGOS = os.environ.get("CM_LOGOS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "logos-officiels.json")
_LOGOS_OFF = None
def logo_officiel(sport, m, k):
    """Logo pris sur le site officiel de la ligue (fichier logos-officiels.json), pour une equipe lue chez 365scores et sans logo ESPN.
    La cle est le sport et l'identifiant de l'equipe chez 365scores, jamais son nom : deux clubs homonymes ne peuvent pas etre confondus."""
    global _LOGOS_OFF
    if _LOGOS_OFF is None:
        try:
            with open(FICHIER_LOGOS, encoding="utf-8") as h: _LOGOS_OFF = (json.load(h) or {}).get("s365") or {}
        except (OSError, ValueError, AttributeError): _LOGOS_OFF = {}
    if m.get("src") != "s365": return None
    g = (_LOGOS_OFF.get(sport) or {}).get(str((m.get(k) or {}).get("id")))
    f = g.get("f") if isinstance(g, dict) else None
    return {"f": f} if isinstance(f, str) and re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", f) else None
def ligues_espn(net, evs, maxi=70):
    """Nom et code de chaque ligue de football ESPN (le tableau general ne les donne pas). Une lecture par ligue inconnue, puis memoire."""
    carte = {}
    if os.path.exists(FICHIER_LIGUES):
        with open(FICHIER_LIGUES, encoding="utf-8") as h: carte = json.load(h)
    n = 0
    for ev in evs:
        k = (re.search(r"~l:(\d+)", ev.get("uid") or "") or [None, None])[1]
        if not k or k in carte or n >= maxi: continue
        d = net.lire("espn", f"HOST/apis/site/v2/sports/soccer/all/summary?event={ev['id']}"); n += 1
        lg = ((d or {}).get("header") or {}).get("league") or {}
        if lg.get("slug"): carte[k] = {"slug": lg["slug"], "nom": lg.get("name") or lg["slug"]}
    if n:
        with open(FICHIER_LIGUES, "w", encoding="utf-8", newline="\n") as h: json.dump(carte, h, ensure_ascii=False, indent=0, sort_keys=True)
    return carte

def collecte(net, debut, fin):
    """Tous les matchs des trois sports entre debut et fin. Renvoie (matchs, etat des lectures par sport)."""
    jours = sorted({(debut + datetime.timedelta(hours=h)).astimezone(DLA).date() for h in range(0, int((fin - debut).total_seconds() // 3600) + 1, 6)}
                   | {debut.astimezone(DLA).date(), (fin - datetime.timedelta(minutes=1)).astimezone(DLA).date()})
    lect = {s: {"espn": None, "s365": None} for s in ("foot", "basket", "hockey")}
    brut = {"espn": [], "s365": []}
    for sport, chemins in (("foot", ["soccer/all"]), ("basket", ["basketball/nba"]), ("hockey", ["hockey/nhl"])):
        ok = 0; n = 0
        for ch in chemins:
            for j in jours:
                d = net.lire("espn", f"HOST/apis/site/v2/sports/{ch}/scoreboard?dates={j:%Y%m%d}&limit=1000")
                n += 1
                if d is None: continue
                ok += 1
                evs = [ev for ev in d.get("events") or [] if debut <= iso(ev.get("date", "2000-01-01T00:00Z")) < fin]
                carte = ligues_espn(net, evs) if sport == "foot" else {}
                for ev in evs:
                    m = match_espn(ev, sport, ch)
                    if not m: continue
                    lg = carte.get((re.search(r"~l:(\d+)", ev.get("uid") or "") or [None, None])[1])
                    if lg: m["slug"] = lg["slug"]; m["comp"] = FR_LIGUE.get(lg["slug"]) or lg["nom"]
                    brut["espn"].append(m)
        lect[sport]["espn"] = "ok" if ok == n else "partiel" if ok else "panne"
    for sport, sid in (("foot", 1), ("basket", 2), ("hockey", 4)):
        ok = 0
        for j in jours:
            d = net.lire("s365", S365.format("games/allscores", f"sports={sid}&startDate={j:%d/%m/%Y}&endDate={j:%d/%m/%Y}&showOdds=false"))
            if d is None: continue
            ok += 1
            comps = {c["id"]: c for c in d.get("competitions") or []}
            pays = {c["id"]: c.get("name", "") for c in d.get("countries") or []}
            for g in d.get("games") or []:
                m = match_365(g, sport, comps, pays)
                if m: brut["s365"].append(m)
        lect[sport]["s365"] = "ok" if ok == len(jours) else "partiel" if ok else "panne"
    vus, tous = set(), []
    for m in brut["espn"] + brut["s365"]:
        if m["id"] in vus or not (debut <= m["utc"] < fin): continue
        vus.add(m["id"]); tous.append(m)
    # recoupement : un meme match lu dans les deux sources -> on garde ESPN (cotes) et on note l'ecart d'horaire
    e = [m for m in tous if m["src"] == "espn"]; s = [m for m in tous if m["src"] == "s365"]
    pris = set()
    for m in e:
        for q in s:
            if q["id"] in pris or q["sport"] != m["sport"] or abs((q["utc"] - m["utc"]).total_seconds()) > 26 * 3600: continue
            if meme_equipe(m["dom"]["n"], q["dom"]["n"]) and meme_equipe(m["ext"]["n"], q["ext"]["n"]):
                pris.add(q["id"]); m.setdefault("doubles", []).append(q["id"])
                m["recoupe"] = {"ecart_min": round((q["utc"] - m["utc"]).total_seconds() / 60), "x": q["x"], "id365": (q["dom"]["id"], q["ext"]["id"])}
                break
    for q in s:                                            # noms ecrits differemment (« Inter Milan » / « Internazionale », « LA Clippers » / « Los Angeles Clippers ») : jamais deux analyses du meme match
        m = None if q["id"] in pris else next((m for m in e if jumeau(m, q)), None)
        if m: pris.add(q["id"]); m.setdefault("doubles", []).append(q["id"])
    return e + [q for q in s if q["id"] not in pris], lect


def equipes_espn(net, slug):
    """Equipes d'une ligue ESPN (nom, nom court, logo). Une lecture par ligue et par passage."""
    memo = net.__dict__.setdefault("_equipes", {})
    if slug not in memo:
        d = net.lire("espn", f"HOST/apis/site/v2/sports/soccer/{slug}/teams?limit=200"); L = []
        try:
            for t in d["sports"][0]["leagues"][0]["teams"]:
                t = t["team"]; logo = next((x.get("href") for x in t.get("logos") or [] if x.get("href")), None)
                L.append({"id": str(t["id"]), "n": t.get("displayName") or t.get("name"), "court": t.get("shortDisplayName"), "logo": logo})
        except (KeyError, IndexError, TypeError):
            L = []
        memo[slug] = L
    return memo[slug]

def equipe_espn(net, pays, e):
    """L'equipe ESPN qui correspond a cette equipe 365scores, dans la premiere division du meme pays. Aucun a-peu-pres : une seule equipe possible, sinon None."""
    slug = LIGUE_PAYS.get(pays)
    if not slug or re.search(r"\b(b|ii|2|u\d\d|reserves?|youth)$", " ".join(nrm(e["n"]))): return None
    L = equipes_espn(net, slug); noms = [nrm(x) for x in (e["n"], e.get("court")) if x]
    egal = [t for t in L if any(nrm(y) and nrm(y) in noms for y in (t["n"], t["court"]) if y)]
    if len(egal) == 1: return egal[0]
    if egal: return None
    long_ = nrm(e["n"])
    debut = [t for t in L if nrm(t["n"]) and long_[:len(nrm(t["n"]))] == nrm(t["n"])]
    return debut[0] if len(debut) == 1 else None


def priorite(m):
    """1 = le plus suivi ; 9 = hors perimetre (feminines, jeunes, amicaux, universitaire)."""
    txt = f"{m['comp']} {m['saison']} {m.get('slug') or ''}"
    if HORS_PERIMETRE.search(txt): return 9
    if m["sport"] == "foot":
        if m["src"] == "espn":
            s = m.get("slug") or ""
            if s in PRIO1: return 1
            if s in PRIO2: return 2
            if re.search(r"\.1$", s): return 3
            if re.search(r"cup|copa|coupe|pokal|coppa|taca|super", s + m["saison"]): return 4
            return 5 if s else 6
        if DEUXIEME.search(m["comp"]): return 8
        if m.get("pays") in AFRIQUE or re.search(r"caf|africa", m["comp"], re.I): return 2      # 365scores : premieres divisions et coupes d'Afrique
        if m.get("pays") in SUIVIS_365:
            if SUPERCOUPE.search(m["comp"]) or m["comp"].startswith("Supercoupe"): return 2
            if (COUPE_365.search(m["comp"]) and not re.search(r"league cup|trophy", m["comp"], re.I)) or m["comp"].startswith(LIGUES_365) or m["comp"].startswith("Coupe d"): return 4
        return 5 if m.get("pays") in AFRIQUE_PLUS else 8
    if m["sport"] == "basket":
        if m["comp"] == "NBA": return 1
        if DEUXIEME.search(m["comp"]): return 8
        return 2 if any(m["comp"].lower().startswith(k.lower()) for k in BASKET_TOP) else 8
    return 1 if m["comp"] == "NHL" else 2 if any(m["comp"].lower().startswith(k.lower()) for k in HOCKEY_TOP) else 8


# ------------------------------------------------------------------ historique et statistiques
def hist_espn(net, chemin, tid):
    d = net.lire("espn", f"HOST/apis/site/v2/sports/{chemin}/teams/{tid}/schedule")
    if d is None: return None
    out = []
    for ev in d.get("events") or []:
        try:
            c = ev["competitions"][0]; st = c["status"]["type"]
            if not st.get("completed") or st.get("name") in ETATS_ESPN: continue
            moi = next(x for x in c["competitors"] if str(x["team"]["id"]) == str(tid)); adv = next(x for x in c["competitors"] if x is not moi)
            p, k = sc(moi), sc(adv)
            if p is None or k is None: continue
            lg = (ev.get("league") or {}).get("abbreviation") or (ev.get("season") or {}).get("displayName") or ""
            det = (st.get("shortDetail") or st.get("detail") or "")
            out.append({"t": iso(ev["date"]), "dom": moi["homeAway"] == "home", "p": p, "c": k, "adv": adv["team"].get("displayName", "?"),
                        "comp": lg, "prol": bool(re.search(r"OT|SO|AET|Pen", det)), "amical": bool(re.search(r"friendl", lg, re.I))})
        except (KeyError, IndexError, StopIteration, TypeError, ValueError):
            continue
    return out

def hist_365(net, tid):
    d = net.lire("s365", S365.format("games/results", f"competitors={tid}"))
    if d is None: return None
    out = []
    for g in d.get("games") or []:
        try:
            if g.get("statusGroup") != 4: continue
            h, a = g["homeCompetitor"], g["awayCompetitor"]; dom = str(h["id"]) == str(tid)
            moi, adv = (h, a) if dom else (a, h)
            if not isinstance(moi.get("score"), (int, float)) or moi["score"] < 0 or adv.get("score", -1) < 0: continue
            cn = g.get("competitionDisplayName") or ""
            out.append({"t": iso(g["startTime"]), "dom": dom, "p": float(moi["score"]), "c": float(adv["score"]), "adv": adv.get("name", "?"), "comp": cn,
                        "prol": bool(re.search(r"OT|SO|Pen|ET", g.get("statusText") or "")), "amical": bool(re.search(r"friendl", cn, re.I))})
        except (KeyError, TypeError, ValueError):
            continue
    return out

def stats(hist, instant):
    H = sorted([g for g in hist if g["t"] < instant - datetime.timedelta(hours=3, minutes=15) and not g["amical"]], key=lambda g: g["t"])   # seuls les matchs surement termines
    if not H: return {"n": 0}
    moy = lambda L, k: (sum(g[k] for g in L) / len(L)) if L else None
    res = lambda g: "V" if g["p"] > g["c"] else "N" if g["p"] == g["c"] else "D"
    D, E, d10, d6 = [g for g in H if g["dom"]], [g for g in H if not g["dom"]], H[-10:], H[-6:]
    cnt = lambda L, f: sum(1 for g in L if f(g))
    comps = {}
    for g in H: comps[g["comp"]] = comps.get(g["comp"], 0) + 1
    return {"n": len(H), "v": cnt(H, lambda g: g["p"] > g["c"]), "nul": cnt(H, lambda g: g["p"] == g["c"]), "d": cnt(H, lambda g: g["p"] < g["c"]),
            "p": moy(H, "p"), "c": moy(H, "c"), "ndom": len(D), "pdom": moy(D, "p"), "cdom": moy(D, "c"), "vdom": cnt(D, lambda g: g["p"] > g["c"]),
            "next": len(E), "pext": moy(E, "p"), "cext": moy(E, "c"), "vext": cnt(E, lambda g: g["p"] > g["c"]),
            "n10": len(d10), "p10": moy(d10, "p"), "c10": moy(d10, "c"), "v10": cnt(d10, lambda g: g["p"] > g["c"]), "p6": moy(d6, "p"), "c6": moy(d6, "c"),
            "forme": [{"r": res(g), "p": int(g["p"]), "c": int(g["c"]), "adv": g["adv"], "j": g["t"].astimezone(DLA).strftime("%d/%m"), "dom": g["dom"]} for g in H[-5:]],
            "tot10": [g["p"] + g["c"] for g in d10], "btts10": cnt(d10, lambda g: g["p"] > 0 and g["c"] > 0), "cs10": cnt(d10, lambda g: g["c"] == 0),
            "muet10": cnt(d10, lambda g: g["p"] == 0), "prol10": cnt(d10, lambda g: g["prol"]),
            "repos_h": (instant - H[-1]["t"]).total_seconds() / 3600, "dernier": H[-1]["t"], "comp": max(comps, key=comps.get), "comps": sorted(k for k, v in comps.items() if v >= 4),
            "ecart": (sum((g["p"] - g["c"] - (moy(H, "p") - moy(H, "c"))) ** 2 for g in H) / len(H)) ** 0.5}

def lire_cotes(net, m, simulation):
    """Cotes relevees par ESPN (DraftKings) pour ce match. Jamais inventees : None si la source n'en donne pas."""
    if m["src"] != "espn": return None, None
    d = net.lire("espn", f"HOST/apis/site/v2/sports/{m['chemin']}/summary?event={m['id']}")
    if d is None: return None, None
    lg = ((d.get("header") or {}).get("league") or {})
    if lg.get("slug") and not m.get("slug"): m["slug"] = lg["slug"]
    if m["sport"] == "foot" and m["comp"] not in FR_LIGUE.values():
        m["comp"] = FR_LIGUE.get(m.get("slug")) or lg.get("name") or m["comp"]
    pk = (d.get("pickcenter") or [None])[0]
    cotes = None
    if pk:
        g = lambda o: dec((pk.get(o) or {}).get("moneyLine"))
        cotes = {"maison": (pk.get("provider") or {}).get("name") or "DraftKings", "c1": g("homeTeamOdds"), "c2": g("awayTeamOdds"), "cx": g("drawOdds"),
                 "ligne": pk.get("overUnder"), "plus": dec(pk.get("overOdds")), "moins": dec(pk.get("underOdds")), "ecart": pk.get("spread"),
                 "favori": "1" if (pk.get("homeTeamOdds") or {}).get("favorite") else "2" if (pk.get("awayTeamOdds") or {}).get("favorite") else None}
        if not any(cotes[k] for k in ("c1", "c2", "ligne")): cotes = None
    absents = None
    if not simulation:                 # la liste des blesses est celle d'aujourd'hui : inutilisable pour rejouer un jour passe
        absents = {}
        for t in d.get("injuries") or []:
            n = sum(1 for i in t.get("injuries") or [] if (i.get("status") or "").lower() in ("out", "injured reserve", "suspension"))
            absents[str((t.get("team") or {}).get("id"))] = n
    return cotes, absents


# ------------------------------------------------------------------ modeles
def lisse(x, n, vers, k): return vers if x is None else (x * n + vers * k) / (n + k)

def implicites(cotes, cles):
    v = [cotes.get(k) for k in cles]
    if not all(v): return None
    inv = [1 / x for x in v]; s = sum(inv)
    return [x / s for x in inv]

def marches_foot(sh, sa, cotes, neutre=False):
    ah = lisse(sh["pdom"], sh["ndom"], lisse(sh["p"], sh["n"], 1.45, 6), 4); da = lisse(sa["cext"], sa["next"], lisse(sa["c"], sa["n"], 1.45, 6), 4)
    aa = lisse(sa["pext"], sa["next"], lisse(sa["p"], sa["n"], 1.15, 6), 4); dh = lisse(sh["cdom"], sh["ndom"], lisse(sh["c"], sh["n"], 1.15, 6), 4)
    if neutre:                                   # terrain neutre : moyennes de toute la saison, sans avantage du terrain
        ah, da = lisse(sh["p"], sh["n"], 1.30, 6), lisse(sa["c"], sa["n"], 1.30, 6); aa, dh = lisse(sa["p"], sa["n"], 1.30, 6), lisse(sh["c"], sh["n"], 1.30, 6)
    lh = .7 * (ah + da) / 2 + .3 * (sh["p6"] + sa["c6"]) / 2; la = .7 * (aa + dh) / 2 + .3 * (sa["p6"] + sh["c6"]) / 2
    g = grille(max(lh, .2), max(la, .2))
    p1, px = P(g, lambda i, j: i > j), P(g, lambda i, j: i == j); p2 = 1 - p1 - px
    imp = implicites(cotes, ("c1", "cx", "c2")) if cotes else None
    n10 = sh["n10"] + sa["n10"]
    emp = lambda f: (sum(1 for t in sh["tot10"] + sa["tot10"] if f(t)) / n10) if n10 else None
    M = {"1": [p1, imp and imp[0], cotes and cotes["c1"], None], "2": [p2, imp and imp[2], cotes and cotes["c2"], None],
         "1X": [p1 + px, imp and imp[0] + imp[1], None, None], "X2": [p2 + px, imp and imp[2] + imp[1], None, None],
         "O15": [P(g, lambda i, j: i + j >= 2), None, None, emp(lambda t: t >= 2)], "O25": [P(g, lambda i, j: i + j >= 3), None, None, emp(lambda t: t >= 3)],
         "U35": [P(g, lambda i, j: i + j <= 3), None, None, emp(lambda t: t <= 3)],
         "BTTS": [P(g, lambda i, j: i > 0 and j > 0), None, None, (sh["btts10"] + sa["btts10"]) / n10 if n10 else None]}
    if cotes and cotes.get("ligne") and cotes.get("plus") and cotes.get("moins"):
        io = implicites(cotes, ("plus", "moins")); L = cotes["ligne"]
        for code, lig, k, c in (("O15", 1.5, 0, "plus"), ("O25", 2.5, 0, "plus"), ("U35", 3.5, 1, "moins")):
            if abs(L - lig) < 0.01: M[code][1], M[code][2] = io[k], cotes[c]
    sp = max(((i, j) for i in range(6) for j in range(6)), key=lambda x: g[x[0]][x[1]])
    return M, {"lh": lh, "la": la, "p1": p1, "px": px, "p2": p2, "score": sp}

def marches_us(sport, sh, sa, cotes, neutre):
    nba = sport == "basket"
    bh = .6 * (sh["p"] + sa["c"]) / 2 + .4 * (sh["p10"] + sa["c10"]) / 2; ba = .6 * (sa["p"] + sh["c"]) / 2 + .4 * (sa["p10"] + sh["c10"]) / 2
    av = 0 if neutre else (2.6 if nba else 0.22)
    fat = lambda s: (1.5 if nba else 0.12) if s["repos_h"] < 30 else 0         # match la veille : petite penalite
    eh, ea = bh + av / 2 - fat(sh), ba - av / 2 - fat(sa)
    w = min(sh["n"], sa["n"]) / (min(sh["n"], sa["n"]) + 4.0)
    M = {}
    if nba:
        sd = max(10.5, min(14.0, (sh["ecart"] + sa["ecart"]) / 2 * 0.85)); m = (eh - ea) * w; p1 = phi(m / sd)
        tot, sdt = eh + ea, 17.0 if (sh["p"] + sh["c"]) > 190 else 14.5
        ptot = lambda L: 1 - phi((L - tot) / sdt)
        info = {"eh": eh, "ea": ea, "marge": m, "total": tot, "p1": p1, "score": (round(eh), round(ea))}
    else:
        g = grille(max(eh, .6), max(ea, .6)); pr1, prx = P(g, lambda i, j: i > j), P(g, lambda i, j: i == j)
        p1 = .5 + (pr1 + prx * .52 - .5) * w
        tot = eh + ea; ptot = lambda L: P(g, lambda i, j: i + j > L)
        sp = max(((i, j) for i in range(8) for j in range(8) if i != j), key=lambda x: g[x[0]][x[1]])
        info = {"eh": eh, "ea": ea, "marge": eh - ea, "total": tot, "p1": p1, "score": sp, "nul60": prx}
    imp = implicites(cotes, ("c1", "c2")) if cotes else None
    M["1"] = [p1, imp and imp[0], cotes and cotes["c1"], None]; M["2"] = [1 - p1, imp and imp[1], cotes and cotes["c2"], None]
    L = (cotes or {}).get("ligne") or (None if nba else 5.5)
    if L:
        io = implicites(cotes, ("plus", "moins")) if cotes else None
        n10 = sh["n10"] + sa["n10"]; over = sum(1 for t in sh["tot10"] + sa["tot10"] if t > L) / n10 if n10 else None
        po = ptot(L)
        M["TOT+"] = [po, io and io[0], cotes and cotes.get("plus"), over]; M["TOT-"] = [1 - po, io and io[1], cotes and cotes.get("moins"), None if over is None else 1 - over]
        info["ligne"] = L
    return M, info

def juger(sport, M, cotes, memes_ligues):
    """Pour chaque marche : probabilite retenue, seuil, verdict. Renvoie la liste triee (le meilleur d'abord)."""
    out = []
    for code, (mod, imp, cote, emp) in M.items():
        fam = "TOT" if code.startswith("TOT") else code
        seuil = SEUILS[sport][fam] + (0 if imp is not None else SANS_COTE)
        pf = min(mod, PLAFOND_SANS_COTE) if imp is None else (mod + imp) / 2
        raison, rk = None, None
        def non(k, txt, **a):
            nonlocal raison, rk
            raison, rk = txt, dict(a, k=k)
        if imp is not None and imp >= COTE_TROP_BASSE: non("cote_basse", f"cote trop basse pour avoir un intérêt (probabilité implicite {pc(imp)})", a=round(100 * imp))
        elif imp is not None and abs(mod - imp) > ECART_MODELE_MARCHE: non("desaccord", f"le modèle ({pc(mod)}) et les cotes ({pc(imp)}) ne sont pas d'accord", a=round(100 * mod), b=round(100 * imp))
        elif not memes_ligues and (imp is None or fam not in ("1", "2", "1X", "X2")): non("ligues_diff", "équipes de ligues différentes : leurs chiffres ne se comparent pas directement")
        elif not memes_ligues and imp < seuil - .03: non("ligues_diff_cotes", f"équipes de ligues différentes et cotes insuffisantes ({pc(imp)})", a=round(100 * imp))
        elif pf < seuil: non("sous_seuil", f"probabilité sous le seuil de {pc(seuil)}", a=round(100 * seuil))
        elif imp is not None and mod < imp - .04: non("sans_valeur", f"cote sans valeur : les cotes annoncent {pc(imp)}, le modèle seulement {pc(mod)}", a=round(100 * imp), b=round(100 * mod))
        elif emp is not None and emp < seuil - .08: non("dix_derniers", f"les 10 derniers matchs ne confirment pas ({pc(emp)})", a=round(100 * emp))
        elif fam == "TOT" and (mod < .64 or emp is None or emp < .68): non("ecart_ligne", "écart trop faible avec la ligne du marché")
        elif code == "U35" and imp is None: non("u35_sans_cote", "pari à cote habituellement très basse, et la source ne donne pas de cote pour le vérifier")
        out.append({"code": code, "modele": mod, "implicite": imp, "cote": cote, "constat": emp, "p": pf, "seuil": seuil, "ok": raison is None, "raison": raison, "rk": rk})
    out.sort(key=lambda x: (not x["ok"], -(x["p"] - x["seuil"])))
    return out


# ------------------------------------------------------------------ redaction
def lib(code, m, info, en=False):
    """Libelle exact du pari. en=False : francais ; True : anglais ; None : (fr, en, es, ar)."""
    h, a = m["dom"]["n"], m["ext"]["n"]; L = info.get("ligne"); sp = m["sport"]
    u = {"basket": ("points", "points", "puntos", "نقطة")}.get(sp, ("buts", "goals", "goles", "هدف"))
    ot = (" (prolongation incluse)", " (incl. overtime)", " (prórroga incluida)", " (شاملاً الوقت الإضافي)") if sp == "hockey" else ("", "", "", "")
    lf, le = fr(L or 0), f"{L or 0:g}"
    un = "but" if sp != "basket" else "point"
    T = {"1": (f"Victoire de {h}{ot[0]}", f"{h} to win{ot[1]}", f"Gana {h}{ot[2]}", f"فوز {h}{ot[3]}"),
         "2": (f"Victoire de {a}{ot[0]}", f"{a} to win{ot[1]}", f"Gana {a}{ot[2]}", f"فوز {a}{ot[3]}"),
         "1X": (f"{h} ou match nul", f"{h} or draw", f"{h} o empate", f"{h} أو تعادل"), "X2": (f"{a} ou match nul", f"{a} or draw", f"{a} o empate", f"{a} أو تعادل"),
         "O15": ("Plus de 1,5 but dans le match", "Over 1.5 goals", "Más de 1,5 goles", "أكثر من 1.5 هدف"),
         "O25": ("Plus de 2,5 buts dans le match", "Over 2.5 goals", "Más de 2,5 goles", "أكثر من 2.5 هدف"),
         "U35": ("Moins de 3,5 buts dans le match", "Under 3.5 goals", "Menos de 3,5 goles", "أقل من 3.5 هدف"),
         "BTTS": ("Les deux équipes marquent", "Both teams to score", "Ambos equipos marcan", "كلا الفريقين يسجل"),
         "TOT+": (f"Plus de {lf} {u[0]} dans le match{ot[0]}", f"Over {le} {u[1]}{ot[1]}", f"Más de {lf} {u[2]}{ot[2]}", f"أكثر من {le} {u[3]}{ot[3]}"),
         "TOT-": (f"Moins de {lf} {u[0]} dans le match{ot[0]}", f"Under {le} {u[1]}{ot[1]}", f"Menos de {lf} {u[2]}{ot[2]}", f"أقل من {le} {u[3]}{ot[3]}")}
    return T[code] if en is None else T[code][1 if en else 0]

def forme_txt(s): return "-".join(x["r"] for x in s["forme"])
def detail_forme(s): return ", ".join(f"{x['r']} {x['p']}-{x['c']} {'contre' if x['dom'] else 'chez'} {x['adv']} ({x['j']})" for x in s["forme"])

def phrase_equipe(nom, s, sport, dom):
    lieu = (f"À domicile : {pl(s['vdom'], 'victoire')} en {s['ndom']} matchs" if dom else f"À l'extérieur : {pl(s['vext'], 'victoire')} en {s['next']} matchs") if (s["ndom"] if dom else s["next"]) else ""
    if sport == "foot":
        base = f"{nom} : {pl(s['v'], 'victoire')}, {pl(s['nul'], 'nul')}, {pl(s['d'], 'défaite')} en {s['n']} matchs officiels cette saison, {fr(s['p'], 2)} buts marqués et {fr(s['c'], 2)} encaissés par match en moyenne."
        dix = f"Sur ses {s['n10']} derniers matchs : {sum(1 for t in s['tot10'] if t >= 2)} avec 2 buts ou plus, {s['btts10']} où les deux équipes ont marqué, {s['muet10']} sans marquer."
    elif sport == "basket":
        base = f"{nom} : {pl(s['v'], 'victoire')} et {pl(s['d'], 'défaite')}, {fr(s['p'])} points marqués et {fr(s['c'])} encaissés par match."
        dix = f"Sur ses {s['n10']} derniers matchs : {pl(s['v10'], 'victoire')}, {fr(s['p10'])} points marqués et {fr(s['c10'])} encaissés en moyenne."
    else:
        base = f"{nom} : {pl(s['v'], 'victoire')} et {pl(s['d'], 'défaite')} (prolongations comprises) en {s['n']} matchs, {fr(s['p'], 2)} buts marqués et {fr(s['c'], 2)} encaissés par match."
        dix = f"Sur ses {s['n10']} derniers matchs : {pl(s['v10'], 'victoire')}, {s['prol10']} allé(s) en prolongation."
    return f"{base} {lieu + '. ' if lieu else ''}{dix} Cinq derniers : {detail_forme(s)}."

def risque(code, m, sh, sa, info, j, absents):
    h, a, sp = m["dom"]["n"], m["ext"]["n"], m["sport"]
    if sp == "foot":
        if code in ("1", "2"): r = f"le match nul reste à {pc(info['px'])} selon le modèle, et il fait perdre ce pari"
        elif code in ("1X", "X2"): r = f"une victoire de {a if code == '1X' else h}, estimée à {pc(info['p2'] if code == '1X' else info['p1'])}"
        elif code == "O15":
            bas = sum(1 for t in sh["tot10"] + sa["tot10"] if t < 2); r = f"un match fermé : {bas} des {sh['n10'] + sa['n10']} derniers matchs des deux équipes ont fini avec 0 ou 1 but"
        elif code == "U35": r = "un but précoce qui ouvre le match : 4 buts suffisent à faire perdre ce pari"
        else: r = f"une équipe qui ne marque pas : {h} est resté muet {sh['muet10']} fois sur {sh['n10']}, {a} {sa['muet10']} fois sur {sa['n10']}"
    elif sp == "basket":
        if code in ("1", "2"):
            fav = sh if code == "1" else sa; nf = h if code == "1" else a
            r = f"un écart attendu de seulement {fr(abs(info['marge']))} points : un soir d'adresse de l'adversaire suffit" if abs(info["marge"]) < 6 else f"un relâchement de {nf}, qui a perdu {fav['n10'] - fav['v10']} de ses {fav['n10']} derniers matchs"
            if fav["repos_h"] < 30: r += f" ; {nf} a joué la veille"
        else: r = "le rythme du match : un quart-temps très lent ou très rapide fait basculer un pari sur le total"
    else:
        r = "au hockey, le gardien titulaire n'est connu qu'au dernier moment et un favori perd souvent : le pari reste incertain" if code in ("1", "2") else "un match fermé ou un but dans une cage vide change le total en fin de rencontre"
    if absents:
        nb = absents.get(m["dom"]["id"] if code != "2" else m["ext"]["id"], 0)
        if nb >= 3 and code in ("1", "2"): r += f" ; {nb} joueurs annoncés absents côté {h if code == '1' else a} (liste ESPN du jour)"
    return r[0].upper() + r[1:] + "."

def raisonnement(code, m, sh, sa, info, j):
    h, a, sp = m["dom"]["n"], m["ext"]["n"], m["sport"]
    n = sh["n10"] + sa["n10"]
    if sp == "foot":
        if code == "O15": return f"les deux équipes pèsent ensemble {fr(info['lh'] + info['la'], 2)} buts attendus, et {sum(1 for t in sh['tot10'] + sa['tot10'] if t >= 2)} de leurs {n} derniers matchs ont eu au moins 2 buts. Il suffit de 2 buts, peu importe qui marque."
        if code == "O25": return f"{fr(info['lh'] + info['la'], 2)} buts attendus et {sum(1 for t in sh['tot10'] + sa['tot10'] if t >= 3)} de leurs {n} derniers matchs avec 3 buts ou plus."
        if code == "U35": return f"seulement {fr(info['lh'] + info['la'], 2)} buts attendus et {sum(1 for t in sh['tot10'] + sa['tot10'] if t <= 3)} de leurs {n} derniers matchs avec 3 buts ou moins."
        if code == "BTTS": return f"les deux équipes ont marqué toutes les deux dans {sh['btts10'] + sa['btts10']} de leurs {n} derniers matchs, et chacune est attendue au-dessus d'un but."
        fav, nf, av = (sh, h, "à domicile") if code in ("1", "1X") else (sa, a, "à l'extérieur")
        return f"{nf} marque {fr(fav['p'], 2)} buts par match et en encaisse {fr(fav['c'], 2)}, et le modèle comme les cotes le placent devant {av}" + (" ; le nul en plus couvre deux résultats sur trois." if code in ("1X", "X2") else ".")
    if code in ("1", "2"):
        fav, adv, nf = (sh, sa, h) if code == "1" else (sa, sh, a)
        u = "points" if sp == "basket" else "buts"
        return f"{nf} a un meilleur bilan ({fav['v']}-{fav['d']} contre {adv['v']}-{adv['d']}) et un meilleur écart moyen ({fr(fav['p'] - fav['c'], 1 if sp == 'basket' else 2)} {u} par match contre {fr(adv['p'] - adv['c'], 1 if sp == 'basket' else 2)})" + (", avec l'avantage du terrain." if code == "1" else ", même à l'extérieur.")
    return f"le modèle attend {fr(info['total'], 0 if sp == 'basket' else 2)} {'points' if sp == 'basket' else 'buts'} pour une ligne à {fr(info['ligne'])}, et {pc(j['constat'])} des {n} derniers matchs des deux équipes sont allés dans ce sens."

def niveau(p): return "élevée" if p >= .80 else "intermédiaire" if p >= .68 else "spéculative"

def rediger(m, sh, sa, info, J, cotes, absents, simulation):
    """Texte complet de l'analyse (francais), avec ou sans pari conseille."""
    h, a, sp = m["dom"]["n"], m["ext"]["n"], m["sport"]
    best = J[0] if J and J[0]["ok"] else None
    L = [AUTO_FR, f"{'Coup d’envoi' if sp == 'foot' else 'Début du match'} {quand(m['utc'])} (heure de Douala)" + (f", nuit du {(m['utc'].astimezone(DLA) - datetime.timedelta(days=1)).day} au {m['utc'].astimezone(DLA).day}" if m["utc"].astimezone(DLA).hour < 6 else "") + f". {m['comp']}."]
    L.append(phrase_equipe(h, sh, sp, True)); L.append(phrase_equipe(a, sa, sp, False))
    if sp == "foot": L.append(f"Buts attendus par le modèle : {fr(info['lh'], 2)} pour {h}, {fr(info['la'], 2)} pour {a}. Probabilités : {pc(info['p1'])} {h}, {pc(info['px'])} nul, {pc(info['p2'])} {a}."
                              + ((" La source annonce une finale" if m.get("finale") else " La source annonce un terrain neutre") + " : le modèle ne compte aucun avantage du terrain." if m.get("neutre") else ""))
    elif sp == "basket": L.append(f"Score attendu par le modèle : {round(info['eh'])}-{round(info['ea'])} (écart {fr(abs(info['marge']))} points pour {h if info['marge'] > 0 else a}, total {fr(info['total'], 0)} points).")
    else: L.append(f"Buts attendus par le modèle : {fr(info['eh'], 2)} pour {h}, {fr(info['ea'], 2)} pour {a}. Probabilité d'égalité après 60 minutes : {pc(info['nul60'])}.")
    if cotes:
        bouts = [f"{h} {fr(cotes['c1'], 2)}" if cotes["c1"] else "", f"nul {fr(cotes['cx'], 2)}" if cotes.get("cx") else "", f"{a} {fr(cotes['c2'], 2)}" if cotes["c2"] else ""]
        if cotes.get("ligne") and cotes.get("plus"): bouts.append(f"plus de {fr(cotes['ligne'])} : {fr(cotes['plus'], 2)}, moins : {fr(cotes['moins'], 2)}")
        L.append(f"Cotes relevées ({cotes['maison']}, via ESPN{', valeur de clôture' if simulation else ''}) : " + ", ".join(b for b in bouts if b) + ".")
    else: L.append("Cotes : la source n'en fournit pas pour ce match. Aucune cote n'est donnée ici : vérifie-la chez ton bookmaker.")
    top = J[:3]
    L.append("Marchés comparés : " + " ; ".join(f"{lib(x['code'], m, info)} {pc(x['p'])}" + (f" (constaté sur les 10 derniers matchs : {pc(x['constat'])})" if x["constat"] is not None else "") for x in top) + ".")
    if best:
        c = f" Cote relevée : {fr(best['cote'], 2)}." if best["cote"] else " Cote non fournie par la source pour ce pari."
        L.append(f"Choix de l'analyse : {lib(best['code'], m, info)}. Probabilité estimée {pc(best['p'])}, confiance {niveau(best['p'])}.{c}" + (" " + TEMPS_FR if sp == "foot" else ""))
        L.append("Raisonnement : " + raisonnement(best["code"], m, sh, sa, info, best))
        L.append("Principal risque : " + risque(best["code"], m, sh, sa, info, best, absents))
    else:
        x = J[0]
        L.append(f"Pas de pari conseillé sur ce match. Meilleure piste : {lib(x['code'], m, info)} ({pc(x['p'])}). Elle est écartée : {x['raison']}.")
    src = "ESPN (calendrier, résultats de la saison" + (", cotes " + cotes["maison"] if cotes else "") + ")" if m["src"] == "espn" else "365scores (calendrier et résultats de la saison)"
    if m.get("recoupe"): src += ", horaire recoupé avec 365scores" + ("" if abs(m["recoupe"]["ecart_min"]) < 10 else f" (écart de {m['recoupe']['ecart_min']} min)")
    L.append(f"Sources : {src}. Chiffres arrêtés avant le match.")
    return "\n".join(L)

def faits(m, sh, sa, info, J, cotes):
    """Les chiffres de l'analyse, sans phrase : le site les met en forme dans ses quatre langues."""
    sp = m["sport"]
    def eq(s, dom):
        d = {"n": s["n"], "v": s["v"], "d": s["d"], "p": round(s["p"], 2), "c": round(s["c"], 2),
             "lieu": [s["vdom"], s["ndom"]] if dom else [s["vext"], s["next"]], "forme": "".join(x["r"] for x in s["forme"]), "n10": s["n10"]}
        if sp == "foot": d.update({"nul": s["nul"], "o2": sum(1 for t in s["tot10"] if t >= 2), "btts": s["btts10"], "muet": s["muet10"]})
        else: d.update({"v10": s["v10"], "p10": round(s["p10"], 2), "c10": round(s["c10"], 2)})
        if sp == "hockey": d["prol10"] = s["prol10"]
        return d
    if sp == "foot": mod = {"a": round(info["lh"], 2), "b": round(info["la"], 2), "p1": round(100 * info["p1"]), "px": round(100 * info["px"]), "p2": round(100 * info["p2"])}
    elif sp == "basket": mod = {"a": round(info["eh"]), "b": round(info["ea"]), "marge": round(info["marge"], 1), "total": round(info["total"])}
    else: mod = {"a": round(info["eh"], 2), "b": round(info["ea"], 2), "nul60": round(100 * info["nul60"])}
    ck = None
    if cotes: ck = {k: cotes.get(k) for k in ("maison", "c1", "cx", "c2", "ligne", "plus", "moins") if cotes.get(k)}
    return {"eq": [eq(sh, True), eq(sa, False)], "mod": mod, "cotes": ck, "ligne": info.get("ligne"),
            "marches": [{"code": x["code"], "p": round(100 * x["p"]), "constat": None if x["constat"] is None else round(100 * x["constat"]), "ok": x["ok"]} for x in J[:3]],
            "raison": J[0].get("rk") if not J[0]["ok"] else None}

def bloc_site(m, sh, sa, info, best, cotes, texte_fr):
    """Bloc au format de matchs.txt (jamais ecrit dans le depot par ce programme)."""
    d = m["utc"].astimezone(DLA)
    p3 = lib(best["code"], m, info, None)
    out = [f"date: {d:%Y-%m-%d %H:%M}", f"competition: {m['comp']}"]
    if m["sport"] != "foot": out.append(f"sport: {m['sport']}")
    out += [f"equipe1: {m['dom']['n']}", f"equipe2: {m['ext']['n']}", f"pronostic: {p3[0]}", f"pronostic_en: {p3[1]}", f"pronostic_es: {p3[2]}", f"pronostic_ar: {p3[3]}",
            "cote:" + (f" {best['cote']}" if best["cote"] else ""), "bookmaker: 1xbet"]
    if m["sport"] == "foot": out.append("proba: {}-{}-{}".format(*arrondi100([info["p1"], info["px"], info["p2"]])))
    elif m["sport"] == "basket": out.append("proba: {}-{}".format(*arrondi100([info["p1"], 1 - info["p1"]])))
    h, a = m["dom"]["n"], m["ext"]["n"]
    en = [AUTO_EN, f"{'Kick-off' if m['sport'] == 'foot' else 'Start'} {quand(m['utc'], True)} in Douala and Lagos, {(d - datetime.timedelta(hours=1)):%H:%M} in Accra and Dakar. {m['comp']}.",
          f"{h}: won {sh['v']}, lost {sh['d']}" + (f", drew {sh['nul']}" if m["sport"] == "foot" else "") + f" of {sh['n']} competitive games this season, {sh['p']:.2f} scored and {sh['c']:.2f} conceded per game. Last five: {'-'.join({'V': 'W', 'N': 'D', 'D': 'L'}[x['r']] for x in sh['forme'])}.",
          f"{a}: won {sa['v']}, lost {sa['d']}" + (f", drew {sa['nul']}" if m["sport"] == "foot" else "") + f" of {sa['n']} competitive games this season, {sa['p']:.2f} scored and {sa['c']:.2f} conceded per game. Last five: {'-'.join({'V': 'W', 'N': 'D', 'D': 'L'}[x['r']] for x in sa['forme'])}.",
          f"Analysis pick: {p3[1]}. Estimated probability {round(100 * best['p'])}%." + (f" Recorded odds: {best['cote']} ({cotes['maison']} via ESPN)." if best["cote"] else " No odds supplied by the source for this bet.") + (" " + TEMPS_EN if m["sport"] == "foot" else ""), BK_EN]
    out.append("analyse_en: " + "\n".join(en)); out.append("analyse: " + texte_fr + "\n" + BK_FR)
    return "\n".join(out)

def arrondi100(v):
    r = [int(100 * x) for x in v]; reste = 100 - sum(r)
    ordre = sorted(range(len(v)), key=lambda i: -(100 * v[i] - r[i]))
    for i in ordre[:reste]: r[i] += 1
    return r

def verdict(code, hs, as_, ligne=None):
    t = hs + as_
    return {"1": hs > as_, "2": as_ > hs, "1X": hs >= as_, "X2": as_ >= hs, "O15": t >= 2, "O25": t >= 3, "U35": t <= 3, "BTTS": hs > 0 and as_ > 0,
            "TOT+": ligne is not None and t > ligne, "TOT-": ligne is not None and t < ligne}.get(code)


# ------------------------------------------------------------------ passage
def creneau_suivant(instant):
    """Prochaine annonce Telegram possible (creneaux du bot), en laissant au site le temps de se reconstruire."""
    d = instant.astimezone(DLA)
    for k in range(0, 3):
        for h in CRENEAUX_BOT:
            t = (d + datetime.timedelta(days=k)).replace(hour=h, minute=0, second=0, microsecond=0)
            if t >= d + datetime.timedelta(minutes=DELAI_PUBLICATION_MIN): return t.astimezone(UTC)

def journee(instant):
    """Journee sportive : de 6 h (Douala) a 6 h le lendemain. Avant 6 h, on prepare celle qui commence a 6 h."""
    d = instant.astimezone(DLA); deb = d.replace(hour=6, minute=0, second=0, microsecond=0)
    return deb.astimezone(UTC), (deb + datetime.timedelta(hours=24)).astimezone(UTC)

def passage(instant, net, etat=None, simulation=False, site=None):
    """Un passage complet. etat = selections deja faites pour cette journee (jamais refaites, jamais doublees).
    site (facultatif, en production) : objet qui connait le site -> nom(sport, nom_source), deja(match), compte(sport, debut, fin)."""
    etat = etat or {"paris": {}, "analyses": {}}
    deb, fin = journee(instant); annonce = creneau_suivant(instant)
    seuil_t = annonce + datetime.timedelta(minutes=MARGE_AVANT_MATCH_MIN)
    tous, lect = collecte(net, deb, fin)
    if site:
        for m in tous:
            for k in ("dom", "ext"): m[k]["src_n"] = m[k]["n"]; m[k]["n"] = site.nom(m["sport"], m[k]["n"])
    R = {"instant": instant.astimezone(DLA).strftime("%Y-%m-%d %H:%M"), "journee": [deb.astimezone(DLA).strftime("%Y-%m-%d %H:%M"), fin.astimezone(DLA).strftime("%Y-%m-%d %H:%M")],
         "annonce": annonce.astimezone(DLA).strftime("%Y-%m-%d %H:%M"), "simulation": simulation, "sports": {}, "paris": [], "analyses": [], "suivi": [], "suivi_horaires": [], "blocs": [], "nouveaux": []}
    R["doubles"] = sorted([i, m["id"]] for m in tous for i in m.get("doubles", []))      # [lecture 365scores ecartee, lecture ESPN gardee] du meme match
    for sport in ("foot", "basket", "hockey"):
        L = [m for m in tous if m["sport"] == sport]
        for m in L: m["prio"] = priorite(m)
        S = {"lectures": lect[sport], "trouves": len(L), "par_competition": {}, "reportes": [], "a_confirmer": 0, "deja_commences": 0, "hors_perimetre": 0, "deja_sur_le_site": 0,
             "etudies": 0, "non_etudies": 0, "insuffisant": 0, "paris": 0, "analyses_sans_pari": 0, "indisponible": 0}
        for m in L:
            S["par_competition"][m["comp"]] = S["par_competition"].get(m["comp"], 0) + 1
            if m["x"] or (m.get("recoupe") or {}).get("x"): S["reportes"].append(f"{m['dom']['n']} – {m['ext']['n']} ({m['comp']}) : {m['x'] or m['recoupe']['x']}")
        # suivi des paris deja faits : report, changement d'horaire
        for mid, p in etat["paris"].items():
            m = next((x for x in L if x["id"] == mid), None)
            if p["sport"] != sport: continue
            if iso(p["utc"]) <= instant: continue               # deja commence : plus rien a surveiller avant le match
            if m is None: R["suivi"].append(f"{p['match']} : le match n'apparaît plus dans la source, à vérifier avant le coup d'envoi."); continue
            if m["x"]: R["suivi"].append(f"{p['match']} : match {m['x']} depuis la sélection. Pari à retirer.")
            elif abs((m["utc"] - iso(p["utc"])).total_seconds()) >= 300:
                R["suivi"].append(f"{p['match']} : horaire modifié, maintenant {quand(m['utc'])}.")
                R["suivi_horaires"].append({"id": mid, "utc": m["utc"].strftime("%Y-%m-%dT%H:%MZ"), "douala": m["utc"].astimezone(DLA).strftime("%Y-%m-%d %H:%M")})
        cand = []
        for m in L:
            if m["prio"] >= 8: S["hors_perimetre"] += 1
            elif m["x"] or (m.get("recoupe") or {}).get("x"): pass
            elif m["a_confirmer"]: S["a_confirmer"] += 1
            elif m["utc"] < seuil_t: S["deja_commences"] += 1
            elif m["id"] in etat["paris"]: pass
            elif site and site.deja(m): S["deja_sur_le_site"] += 1
            else: cand.append(m)
        cand.sort(key=lambda m: (m["prio"], m["utc"]))
        S["non_etudies"] = max(0, len(cand) - MAX_APPROFONDIS[sport]); cand = cand[:MAX_APPROFONDIS[sport]]
        retenus = []
        for m in cand:
            if sport == "foot" and m["src"] == "s365" and m.get("pays") in LIGUE_PAYS:
                for k in ("dom", "ext"):
                    t = equipe_espn(net, m["pays"], dict(m[k], n=m[k].get("src_n", m[k]["n"])))
                    if t:
                        m[k].setdefault("src_n", m[k]["n"]); m[k].update({"eid": t["id"], "logo": t["logo"]})
                        if m[k]["n"] == m[k]["src_n"]: m[k]["n"] = site.nom(sport, t["n"]) if site else t["n"]
            if m["src"] == "espn":
                ch = "soccer/all" if sport == "foot" else m["chemin"]
                hh, ha = hist_espn(net, ch, m["dom"]["id"]), hist_espn(net, ch, m["ext"]["id"])
            else:
                hh, ha = hist_365(net, m["dom"]["id"]), hist_365(net, m["ext"]["id"])
            if hh is None or ha is None: S["indisponible"] += 1; continue
            sh, sa = stats(hh, instant), stats(ha, instant)
            S["etudies"] += 1
            if sh["n"] < MIN_MATCHS[sport] or sa["n"] < MIN_MATCHS[sport] or sh["ndom"] < 2 or sa["next"] < 2: S["insuffisant"] += 1; continue
            cotes, absents = lire_cotes(net, m, simulation)
            M, info = marches_foot(sh, sa, cotes, m["neutre"]) if sport == "foot" else marches_us(sport, sh, sa, cotes, m["neutre"])
            J = juger(sport, M, cotes, bool(set(sh["comps"]) & set(sa["comps"])))
            retenus.append((m, sh, sa, info, J, cotes, absents))
        retenus.sort(key=lambda r: -(r[4][0]["p"] - r[4][0]["seuil"]) if r[4][0]["ok"] else 9)
        mes = [p for p in etat["paris"].values() if p["sport"] == sport]
        deja = len(mes) + (site.compte(sport, deb, fin, etat) if site else 0)
        par_pari = {}
        for p in mes: par_pari[p["pari"]] = par_pari.get(p["pari"], 0) + 1
        for (m, sh, sa, info, J, cotes, absents) in retenus:
            best = J[0] if J[0]["ok"] else None
            if best and deja >= MAX_PARIS[sport]:
                best = None; J = [dict(J[0], ok=False, raison=f"le maximum de {MAX_PARIS[sport]} paris conseillés pour la journée est atteint", rk={"k": "max_atteint", "a": MAX_PARIS[sport]})] + J[1:]
            if best and par_pari.get(best["code"], 0) >= VARIETE_MAX_MEME_PARI:
                # variete : un autre pari du meme match qui passe lui aussi ses seuils est prefere ; s'il n'y en a pas, on garde le meilleur
                autre = next((x for x in J[1:] if x["ok"] and par_pari.get(x["code"], 0) < VARIETE_MAX_MEME_PARI), None)
                if autre: J = [autre] + [x for x in J if x is not autre]; best = autre
            txt = rediger(m, sh, sa, info, J, cotes, absents, simulation)
            fiche = {"id": m["id"], "sport": sport, "comp": m["comp"], "match": f"{m['dom']['n']} – {m['ext']['n']}", "e1": m["dom"]["n"], "e2": m["ext"]["n"], "utc": m["utc"].strftime("%Y-%m-%dT%H:%MZ"),
                     "douala": m["utc"].astimezone(DLA).strftime("%Y-%m-%d %H:%M"), "source": m["src"], "chemin": m.get("chemin"), "slug_ligue": m.get("slug"), "prio": m["prio"],
                     "ids": [m["dom"]["id"], m["ext"]["id"]], "noms_source": [m["dom"].get("src_n", m["dom"]["n"]), m["ext"].get("src_n", m["ext"]["n"])],
                     "recoupe": m.get("recoupe"), "cotes": cotes, "faits": faits(m, sh, sa, info, J, cotes),
                     "lg": [({"i": m[k]["eid"], "u": m[k]["logo"]} if m[k].get("eid") and m[k].get("logo") else logo_officiel(sport, m, k)) for k in ("dom", "ext")],
                     "marches": [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in x.items()} for x in J], "texte": txt,
                     "ligne": info.get("ligne"), "score_final": m["sc"], "prepare_a": R["instant"], "annonce": R["annonce"]}
            if best:
                deja += 1; S["paris"] += 1; par_pari[best["code"]] = par_pari.get(best["code"], 0) + 1
                fiche.update({"pari": best["code"], "libelle": lib(best["code"], m, info), "libelle_en": lib(best["code"], m, info, True), "libelles": lib(best["code"], m, info, None), "p": round(best["p"], 3), "cote": best["cote"]})
                R["paris"].append(fiche); R["blocs"].append(bloc_site(m, sh, sa, info, best, cotes, txt))
                etat["paris"][m["id"]] = {"sport": sport, "match": fiche["match"], "e1": fiche["e1"], "e2": fiche["e2"], "comp": m["comp"], "utc": fiche["utc"], "douala": fiche["douala"],
                                          "pari": best["code"], "ligne": info.get("ligne"), "libelle": fiche["libelle"], "libelle_en": fiche["libelle_en"], "p": fiche["p"], "cote": best["cote"],
                                          "source": m["src"], "chemin": m.get("chemin"), "slug_ligue": m.get("slug"), "prepare_a": R["instant"], "lg": fiche["lg"]}
                etat["analyses"].pop(m["id"], None)
                R["nouveaux"].append(m["id"])
            else:
                S["analyses_sans_pari"] += 1; R["analyses"].append(fiche); etat["analyses"][m["id"]] = {"sport": sport, "match": fiche["match"]}
        # diagnostic : panne, pas de rencontre ou pas de selection
        pannes = [k for k, v in lect[sport].items() if v == "panne"]
        if len(pannes) == 2: S["diagnostic"] = "PANNE DE SOURCE : aucune source n'a répondu. On ne sait pas s'il y a des matchs."
        elif not L and pannes: S["diagnostic"] = f"PANNE PARTIELLE : {', '.join(pannes)} injoignable et aucun match dans l'autre source. Résultat incertain."
        elif not L: S["diagnostic"] = "AUCUNE RENCONTRE : les sources ont répondu, aucun match dans la journée."
        elif not cand and not retenus: S["diagnostic"] = "AUCUNE RENCONTRE À ÉTUDIER : matchs déjà commencés, reportés ou hors périmètre."
        elif S["paris"]: S["diagnostic"] = f"SÉLECTION : {S['paris']} pari(s) conseillé(s)" + (f" ; source {pannes[0]} en panne, couverture réduite" if pannes else "") + "."
        else: S["diagnostic"] = "AUCUNE SÉLECTION : des matchs ont été étudiés, aucun pari n'atteint le seuil." + (f" Source {pannes[0]} en panne, couverture réduite." if pannes else "")
        R["sports"][sport] = S
    R["lectures"] = {"lues": net.lus, "echecs": net.echecs}
    return R, etat


def message_telegram(R):
    """Texte que le bot enverrait pour les NOUVEAUX paris de ce passage (rien n'est envoye ici)."""
    N = [p for p in R["paris"] if p["id"] in R["nouveaux"]]
    if not N: return ""
    ico = {"foot": "⚽", "basket": "🏀", "hockey": "🏒"}
    s = "📊 ANALYSES AUTOMATIQUES\n🇬🇧 AUTOMATIC ANALYSES\nCalculées à partir des statistiques. Distinctes du coupon Côte de 2 de Cousin Marc.\n"
    for p in sorted(N, key=lambda p: p["utc"]):
        s += f"\n{ico[p['sport']]} {p['douala'][11:]} · {p['match']} ({p['comp']})\n✅ {p['libelle']}\n🇬🇧 {p['libelle_en']}\n"
    return s

def rapport(R):
    S = R["sports"]; noms = {"foot": "Football", "basket": "Basket", "hockey": "Hockey sur glace"}
    L = [f"# Passage du {R['instant']} (heure de Douala)" + (" — SIMULATION" if R["simulation"] else ""), "",
         f"Journée étudiée : du {R['journee'][0]} au {R['journee'][1]}. Annonce Telegram possible à {R['annonce'][11:]} ; seuls les matchs qui commencent au moins {MARGE_AVANT_MATCH_MIN} minutes après sont retenus.", "",
         "| Sport | Matchs trouvés | Étudiés en détail | Paris conseillés | Analyses sans pari | Diagnostic |", "|---|---|---|---|---|---|"]
    for k in ("foot", "basket", "hockey"):
        s = S[k]; L.append(f"| {noms[k]} | {s['trouves']} | {s['etudies']} | {s['paris']} | {s['analyses_sans_pari']} | {s['diagnostic']} |")
    for k in ("foot", "basket", "hockey"):
        s = S[k]; L += ["", f"## {noms[k]}", "", f"- Lectures : ESPN {s['lectures']['espn']}, 365scores {s['lectures']['s365']}.",
                        f"- Matchs trouvés : {s['trouves']} ; déjà commencés ou trop proches : {s['deja_commences']} ; hors périmètre (féminines, jeunes, amicaux, universitaire, ligues non suivies) : {s['hors_perimetre']} ; horaire à confirmer : {s['a_confirmer']}.",
                        f"- Étudiés en détail : {s['etudies']} ; données insuffisantes : {s['insuffisant']} ; statistiques injoignables : {s['indisponible']} ; non étudiés faute de place (priorité plus basse) : {s['non_etudies']}."]
        if s["reportes"]: L.append("- Reportés ou annulés : " + " ; ".join(s["reportes"][:12]) + ".")
        top = sorted(s["par_competition"].items(), key=lambda x: -x[1])
        if top: L.append("- Par compétition : " + ", ".join(f"{c} {n}" for c, n in top[:28]) + (f", et {len(top) - 28} autres" if len(top) > 28 else "") + ".")
    if R["suivi"]: L += ["", "## Suivi des paris déjà préparés", ""] + [f"- {x}" for x in R["suivi"]]
    L += ["", "## Paris conseillés", ""]
    if not R["paris"]: L.append("Aucun pari conseillé à ce passage.")
    for p in sorted(R["paris"], key=lambda p: p["utc"]): L += [f"### {p['match']} — {p['libelle']}", "", p["texte"].replace("\n", "\n\n"), ""]
    L += ["", "## Analyses sans pari conseillé", ""]
    if not R["analyses"]: L.append("Aucune.")
    for p in sorted(R["analyses"], key=lambda p: p["utc"]): L += [f"### {p['match']} ({p['comp']}, {p['douala'][11:]})", "", p["texte"].replace("\n", "\n\n"), ""]
    return "\n".join(L) + "\n"


def executer(instant, net, sortie, reel=None):
    """Fait un passage et ecrit ses fichiers dans <sortie>/<journee>/. Renvoie (resultat, dossier)."""
    reel = reel or datetime.datetime.now(UTC)
    simulation = instant < reel - datetime.timedelta(minutes=30)
    deb, _ = journee(instant); nom = deb.astimezone(DLA).strftime("%Y-%m-%d")
    dossier = os.path.join(sortie, nom); os.makedirs(dossier, exist_ok=True)
    fe = os.path.join(dossier, "etat.json")
    etat = None
    if os.path.exists(fe):
        with open(fe, encoding="utf-8") as h: etat = json.load(h)
    R, etat = passage(instant, net, etat, simulation)
    tag = instant.astimezone(DLA).strftime("%Hh%M")
    def ecrire(nom_f, texte):
        with open(os.path.join(dossier, nom_f), "w", encoding="utf-8", newline="\n") as h: h.write(texte)
    ecrire("etat.json", json.dumps(etat, ensure_ascii=False, indent=1))
    ecrire(f"passage-{tag}.json", json.dumps(R, ensure_ascii=False, indent=1))
    ecrire(f"rapport-{tag}.md", rapport(R))
    ecrire(f"blocs-{tag}.txt", "\n---\n".join(R["blocs"]) + ("\n" if R["blocs"] else ""))
    ecrire(f"telegram-{tag}.txt", message_telegram(R))
    return R, dossier


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instant"); ap.add_argument("--cache"); ap.add_argument("--sortie", default="sorties")
    ap.add_argument("--panne", action="append", default=[]); ap.add_argument("--hors-ligne", action="store_true")
    a = ap.parse_args()
    instant = datetime.datetime.strptime(a.instant, "%Y-%m-%d %H:%M").replace(tzinfo=DLA).astimezone(UTC) if a.instant else datetime.datetime.now(UTC)
    R, _ = executer(instant, Net(a.cache, a.panne, a.hors_ligne), a.sortie)
    for k, s in R["sports"].items(): print(f"{k:7} trouvés {s['trouves']:4} | étudiés {s['etudies']:3} | paris {s['paris']} | sans pari {s['analyses_sans_pari']:2} | {s['diagnostic']}")
    print("lectures", R["lectures"])

if __name__ == "__main__":
    main()
