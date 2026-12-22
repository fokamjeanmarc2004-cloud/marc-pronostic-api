# -*- coding: utf-8 -*-
"""
Calendrier automatique de toutes les competitions du site (Cousin Marc).

Tourne chaque nuit sur le PC (tache Windows "Cousin Marc - Calendrier", scripts/calendrier-nuit.cmd) :
  1. recupere sur ESPN (et LiveScore pour les ligues qu'ESPN n'a pas) tous les matchs deja programmes (jusqu'a 8 mois pour le foot,
     2 mois pour NBA / NHL / NFL, debut de saison pour la MLB) ;
  2. calcule un pronostic pour chaque match a partir du classement (buts / points marques
     et encaisses, avantage du terrain) ;
  3. ajoute le score final et gagne / perdu pour les matchs termines (10 derniers jours) ;
  4. ecrit site-src/calendrier.json, lu par build2.py (pages competition, page
     « Toutes les competitions », pages aujourd'hui / demain).

Un pronostic ne change plus quand le match est a moins de 48 h (on garde celui publie).
Heures = heure de Douala (UTC+1).
"""
import datetime, json, math, os, sys, time, urllib.request, urllib.error, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site-src", "calendrier.json")
LOG = os.path.join(ROOT, "donnees", "calendrier-log.txt")
HOSTS = ("https://site.web.api.espn.com", "https://site.api.espn.com")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; CousinMarcCalendrier/1.0; +https://cousinmarc-pronostic.com)",
           "Accept": "application/json"}

# (nom FR = champ competition du site, nom EN, drapeau, sport, chemin ESPN, horizon en jours)
F, B, H, BB, NF = "foot", "basket", "hockey", "baseball", "nfl"
LEAGUES = [
    ("Éliminatoires CAN 2027", "AFCON 2027 qualifiers", "🌍", F, "soccer/caf.nations_qual", 365),
    ("Coupe d'Afrique des Nations 2027", "Africa Cup of Nations 2027", "🌍", F, "soccer/caf.nations", 365),
    ("Ligue des nations UEFA", "UEFA Nations League", "🇪🇺", F, "soccer/uefa.nations", 365),
    ("Matchs amicaux", "International friendlies", "🤝", F, "soccer/fifa.friendly", 365),
    ("Ligue des nations CONCACAF", "CONCACAF Nations League", "🌎", F, "soccer/concacaf.nations.league", 365),
    ("Ligue des Champions", "Champions League", "⭐", F, "soccer/uefa.champions", 240),
    ("Ligue Europa", "Europa League", "🟠", F, "soccer/uefa.europa", 240),
    ("Ligue Conférence", "Conference League", "🟢", F, "soccer/uefa.europa.conf", 240),
    ("Premier League", "Premier League", "🇬🇧", F, "soccer/eng.1", 240),
    ("Liga", "La Liga", "🇪🇸", F, "soccer/esp.1", 240),
    ("Serie A", "Serie A", "🇮🇹", F, "soccer/ita.1", 240),
    ("Bundesliga", "Bundesliga", "🇩🇪", F, "soccer/ger.1", 240),
    ("Ligue 1", "Ligue 1", "🇫🇷", F, "soccer/fra.1", 240),
    ("Championship", "Championship (England)", "🇬🇧", F, "soccer/eng.2", 240),
    ("Liga 2", "Segunda División (Spain)", "🇪🇸", F, "soccer/esp.2", 240),
    ("Serie B", "Serie B (Italy)", "🇮🇹", F, "soccer/ita.2", 240),
    ("2. Bundesliga", "2. Bundesliga (Germany)", "🇩🇪", F, "soccer/ger.2", 240),
    ("Ligue 2", "Ligue 2 (France)", "🇫🇷", F, "soccer/fra.2", 240),
    ("Liga Portugal 2", "Liga Portugal 2", "🇵🇹", F, "ls:portugal/segunda-liga", 240),
    ("Eerste Divisie", "Eerste Divisie (Netherlands)", "🇳🇱", F, "soccer/ned.2", 240),
    ("Eredivisie", "Eredivisie (Netherlands)", "🇳🇱", F, "soccer/ned.1", 240),
    ("Liga Portugal", "Liga Portugal", "🇵🇹", F, "soccer/por.1", 240),
    ("Süper Lig", "Süper Lig (Turkey)", "🇹🇷", F, "soccer/tur.1", 240),
    ("Pro League", "Belgian Pro League", "🇧🇪", F, "soccer/bel.1", 240),
    ("Scottish Premiership", "Scottish Premiership", "🏴", F, "soccer/sco.1", 240),
    ("Super League Grèce", "Greek Super League", "🇬🇷", F, "soccer/gre.1", 240),
    ("Championnat d'Ukraine", "Ukrainian Premier League", "🇺🇦", F, "ls:ukraine/premier-league", 240),
    ("Championnat de Russie", "Russian Premier League", "🇷🇺", F, "soccer/rus.1", 240),
    ("Ekstraklasa", "Ekstraklasa (Poland)", "🇵🇱", F, "ls:poland/ekstraklasa", 240),
    ("Bundesliga autrichienne", "Austrian Bundesliga", "🇦🇹", F, "soccer/aut.1", 240),
    ("Super League Suisse", "Swiss Super League", "🇨🇭", F, "ls:switzerland/super-league", 240),
    ("Superliga Danemark", "Danish Superliga", "🇩🇰", F, "soccer/den.1", 240),
    ("Allsvenskan", "Allsvenskan (Sweden)", "🇸🇪", F, "soccer/swe.1", 365),
    ("Eliteserien", "Eliteserien (Norway)", "🇳🇴", F, "soccer/nor.1", 365),
    ("FA Cup", "FA Cup", "🇬🇧", F, "soccer/eng.fa", 240),
    ("Carabao Cup", "Carabao Cup (League Cup)", "🇬🇧", F, "soccer/eng.league_cup", 240),
    ("Copa del Rey", "Copa del Rey", "🇪🇸", F, "soccer/esp.copa_del_rey", 240),
    ("Supercoupe d'Espagne", "Spanish Super Cup", "🇪🇸", F, "soccer/esp.super_cup", 240),
    ("Coupe de France", "Coupe de France", "🇫🇷", F, "soccer/fra.coupe_de_france", 240),
    ("Coppa Italia", "Coppa Italia", "🇮🇹", F, "soccer/ita.coppa_italia", 240),
    ("DFB-Pokal", "DFB-Pokal (German Cup)", "🇩🇪", F, "soccer/ger.dfb_pokal", 240),
    ("Ligue des champions CAF", "CAF Champions League", "🌍", F, "ls:africa/champions-league-group-a+champions-league-group-b+champions-league-group-c+champions-league-group-d|soccer/caf.champions", 240),
    ("Coupe de la Confédération CAF", "CAF Confederation Cup", "🌍", F, "ls:africa/confederations-cup-group-a+confederations-cup-group-b+confederations-cup-group-c+confederations-cup-group-d|soccer/caf.confed", 240),
    ("Championnat d'Égypte", "Egyptian Premier League", "🇪🇬", F, "ls:egypt/premier-league", 240),
    ("Championnat d'Afrique du Sud", "South African Premiership", "🇿🇦", F, "soccer/rsa.1", 240),
    ("Elite One Cameroun", "Elite One (Cameroon)", "🇨🇲", F, "ls:cameroon/elite-1", 240),
    ("Ligue 1 Côte d'Ivoire", "Ivory Coast Ligue 1", "🇨🇮", F, "s365:7302", 240),
    ("Ligue 1 Sénégal", "Senegal Ligue 1", "🇸🇳", F, "s365:7700", 240),
    ("Botola Pro Maroc", "Botola Pro (Morocco)", "🇲🇦", F, "ls:morocco/botola-pro", 240),
    ("Ligue 1 Algérie", "Algerian Ligue 1", "🇩🇿", F, "ls:algeria/ligue-1-2025", 240),
    ("Ligue 1 Tunisie", "Tunisian Ligue 1", "🇹🇳", F, "ls:tunisia/ligue-i", 240),
    ("NPFL Nigeria", "NPFL (Nigeria)", "🇳🇬", F, "ls:nigeria/npfl", 240),
    ("Ghana Premier League", "Ghana Premier League", "🇬🇭", F, "ls:ghana/premier-league", 240),
    ("Ligue 1 Bénin", "Benin Ligue 1", "🇧🇯", F, "ls:benin/ligue-1", 240),
    ("Ligue 1 Burkina Faso", "Burkina Faso Ligue 1", "🇧🇫", F, "ls:burkina-faso/ligue-1", 240),
    ("Championnat du Gabon", "Gabon National Championship", "🇬🇦", F, "ls:gabon/championnat-division-1", 240),
    ("Kenya Premier League", "Kenyan Premier League", "🇰🇪", F, "ls:kenya/premier-league", 240),
    # deuxiemes divisions africaines
    ("Ligue 2 Égypte", "Egyptian Second Division", "🇪🇬", F, "ls:egypt/2-division-a", 240),
    ("Ligue 2 Afrique du Sud", "South African Championship (2nd div.)", "🇿🇦", F, "ls:south-africa/1st-division", 240),
    ("Ligue 2 Algérie", "Algerian Ligue 2", "🇩🇿", F, "s365:5802", 240),
    ("Botola 2 Maroc", "Botola 2 (Morocco)", "🇲🇦", F, "s365:5651", 240),
    ("Ligue 2 Tunisie", "Tunisian Ligue 2", "🇹🇳", F, "s365:555", 240),
    # coupes africaines (nationales et continentales)
    ("Supercoupe CAF", "CAF Super Cup", "🌍", F, "s365:5581", 365),
    ("CHAN", "African Nations Championship (CHAN)", "🌍", F, "s365:6265", 365),
    ("Coupe d'Égypte", "Egypt Cup", "🇪🇬", F, "ls:egypt/cup", 240),
    ("Coupe de la Ligue égyptienne", "Egyptian League Cup", "🇪🇬", F, "s365:7808", 240),
    ("Coupe d'Algérie", "Algerian Cup", "🇩🇿", F, "s365:558", 240),
    ("Coupe du Trône", "Moroccan Throne Cup", "🇲🇦", F, "s365:5420", 240),
    ("Coupe de Tunisie", "Tunisian Cup", "🇹🇳", F, "s365:5558", 240),
    ("Nedbank Cup", "Nedbank Cup (South Africa)", "🇿🇦", F, "s365:5084", 240),
    ("Carling Knockout", "Carling Knockout (South Africa)", "🇿🇦", F, "s365:415", 240),
    ("Coupe du Ghana", "Ghana FA Cup", "🇬🇭", F, "s365:6098", 240),
    ("Coupe du Kenya", "Kenya FA Cup", "🇰🇪", F, "s365:5811", 240),
    ("MLS", "MLS (USA)", "🇺🇸", F, "soccer/usa.1", 365),
    ("Brasileirão", "Brasileirão (Brazil)", "🇧🇷", F, "soccer/bra.1", 365),
    ("Liga argentine", "Argentine Liga", "🇦🇷", F, "soccer/arg.1", 365),
    ("Liga MX", "Liga MX (Mexico)", "🇲🇽", F, "soccer/mex.1", 240),
    ("Copa Libertadores", "Copa Libertadores", "🌎", F, "soccer/conmebol.libertadores", 365),
    ("Copa Sudamericana", "Copa Sudamericana", "🌎", F, "soccer/conmebol.sudamericana", 365),
    ("Ligue des champions CONCACAF", "CONCACAF Champions Cup", "🌎", F, "soccer/concacaf.champions", 365),
    ("J1 League", "J1 League (Japan)", "🇯🇵", F, "soccer/jpn.1", 365),
    ("K League 1", "K League 1 (South Korea)", "🇰🇷", F, "ls:korea-republic/k-league-1", 365),
    ("Saudi Pro League", "Saudi Pro League", "🇸🇦", F, "soccer/ksa.1", 240),
    ("Ligue des champions AFC", "AFC Champions League Elite", "🌏", F, "soccer/afc.champions", 365),
    ("Chinese Super League", "Chinese Super League", "🇨🇳", F, "soccer/chn.1", 365),
    ("Indian Super League", "Indian Super League", "🇮🇳", F, "soccer/ind.1", 240),
    ("A-League", "A-League (Australia)", "🇦🇺", F, "soccer/aus.1", 240),
    ("NBA", "NBA", "🏀", B, "basketball/nba", 60),
    ("NHL", "NHL (ice hockey)", "🏒", H, "hockey/nhl", 60),
    ("MLB", "MLB (baseball)", "⚾", BB, "baseball/mlb", 365),
    ("NFL", "NFL (American football)", "🏈", NF, "football/nfl", 90),
]
MAX_UP = 380          # matchs a venir gardes par competition (les plus proches)
KEEP_PAST = 10        # jours de resultats gardes
FREEZE_H = 48         # pronostic fige a moins de 48 h du match

# Noms francais des selections (ESPN donne les noms anglais)
PAYS_FR = {"Cameroon": "Cameroun", "Ivory Coast": "Côte d'Ivoire", "Senegal": "Sénégal", "Morocco": "Maroc", "Algeria": "Algérie",
    "Tunisia": "Tunisie", "Egypt": "Égypte", "South Africa": "Afrique du Sud", "Congo DR": "RD Congo", "DR Congo": "RD Congo", "Congo": "Congo",
    "Equatorial Guinea": "Guinée équatoriale", "Guinea": "Guinée", "Guinea-Bissau": "Guinée-Bissau", "Cape Verde": "Cap-Vert", "Cape Verde Islands": "Cap-Vert",
    "Gambia": "Gambie", "Mauritania": "Mauritanie", "Libya": "Libye", "Ethiopia": "Éthiopie", "Zambia": "Zambie", "Namibia": "Namibie", "Tanzania": "Tanzanie",
    "Uganda": "Ouganda", "Sudan": "Soudan", "South Sudan": "Soudan du Sud", "Central African Republic": "Centrafrique", "Comoros": "Comores",
    "Somalia": "Somalie", "Eritrea": "Érythrée", "Chad": "Tchad", "Mauritius": "Maurice", "Madagascar": "Madagascar", "Gabon": "Gabon", "Benin": "Bénin",
    "Togo": "Togo", "Niger": "Niger", "Nigeria": "Nigeria", "Ghana": "Ghana", "Kenya": "Kenya", "Burkina Faso": "Burkina Faso", "Mali": "Mali",
    "Sierra Leone": "Sierra Leone", "Liberia": "Liberia", "Rwanda": "Rwanda", "Burundi": "Burundi", "Malawi": "Malawi", "Mozambique": "Mozambique",
    "Angola": "Angola", "Zimbabwe": "Zimbabwe", "Botswana": "Botswana", "Lesotho": "Lesotho", "Eswatini": "Eswatini", "Djibouti": "Djibouti",
    "Germany": "Allemagne", "Spain": "Espagne", "England": "Angleterre", "Italy": "Italie", "Netherlands": "Pays-Bas", "Belgium": "Belgique",
    "Switzerland": "Suisse", "Scotland": "Écosse", "Wales": "Pays de Galles", "Northern Ireland": "Irlande du Nord", "Republic of Ireland": "Irlande",
    "Croatia": "Croatie", "Serbia": "Serbie", "Denmark": "Danemark", "Norway": "Norvège", "Sweden": "Suède", "Finland": "Finlande", "Poland": "Pologne",
    "Czechia": "Tchéquie", "Slovakia": "Slovaquie", "Hungary": "Hongrie", "Austria": "Autriche", "Romania": "Roumanie", "Bulgaria": "Bulgarie",
    "Greece": "Grèce", "Turkey": "Turquie", "Türkiye": "Turquie", "Turkiye": "Turquie", "Albania": "Albanie", "Slovenia": "Slovénie",
    "Bosnia-Herzegovina": "Bosnie-Herzégovine", "North Macedonia": "Macédoine du Nord", "Georgia": "Géorgie", "Armenia": "Arménie",
    "Iceland": "Islande", "Estonia": "Estonie", "Latvia": "Lettonie", "Lithuania": "Lituanie", "Cyprus": "Chypre", "Malta": "Malte",
    "Moldova": "Moldavie", "Belarus": "Biélorussie", "Faroe Islands": "Îles Féroé", "San Marino": "Saint-Marin", "Brazil": "Brésil",
    "Argentina": "Argentine", "Mexico": "Mexique", "United States": "États-Unis", "USA": "États-Unis", "Colombia": "Colombie", "Uruguay": "Uruguay",
    "Chile": "Chili", "Peru": "Pérou", "Ecuador": "Équateur", "Japan": "Japon", "South Korea": "Corée du Sud", "Saudi Arabia": "Arabie saoudite",
    "Australia": "Australie", "Qatar": "Qatar", "Iran": "Iran", "Canada": "Canada", "Jamaica": "Jamaïque", "Haiti": "Haïti", "Panama": "Panama",
    "Costa Rica": "Costa Rica", "Honduras": "Honduras", "China PR": "Chine", "China": "Chine", "France": "France", "Portugal": "Portugal",
    "Ukraine": "Ukraine", "Russia": "Russie", "Israel": "Israël", "Kosovo": "Kosovo", "Montenegro": "Monténégro", "Luxembourg": "Luxembourg",
    "Andorra": "Andorre", "Liechtenstein": "Liechtenstein", "Gibraltar": "Gibraltar", "Kazakhstan": "Kazakhstan", "Azerbaijan": "Azerbaïdjan",
    "New Zealand": "Nouvelle-Zélande", "Iraq": "Irak", "Jordan": "Jordanie", "United Arab Emirates": "Émirats arabes unis", "Oman": "Oman"}


def log(msg):
    print(msg)
    LOGLINES.append(msg)
    if "echec" in msg or "injoignable" in msg: FAILS[0] += 1   # panne reseau pendant la competition en cours
LOGLINES = []
FAILS = [0]


def get(path):
    """JSON ESPN (2 serveurs, 3 essais)."""
    last = None
    for attempt in range(3):
        for host in HOSTS:
            try:
                req = urllib.request.Request(host + path, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=40) as r:
                    return json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}"
                if e.code in (400, 404):
                    return None
            except Exception as e:  # reseau
                last = str(e)
        time.sleep(2 + attempt * 3)
    log(f"   ! echec {path} : {last}")
    return None


UTC = datetime.timezone.utc
NOW = datetime.datetime.now(UTC)
def dla(iso):  # "2026-12-12T15:00Z" -> datetime Douala (naif)
    d = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return (d.astimezone(UTC) + datetime.timedelta(hours=1)).replace(tzinfo=None)


# ------------------------------------------------------------------ LiveScore (ligues absentes d'ESPN)
# Chemin "ls:pays/ligue[+ligue2...]" : une requete par ligue donne toute la saison + le classement,
# heures deja en heure de Douala (dernier parametre = decalage horaire +1).
# "ls:...|soccer/xxx" : si LiveScore n'a aucun match a venir, on prend ESPN a la place.
LS_URL = "https://prod-public-api.livescore.com/v1/api/app/stage/soccer/{}/1?MD=1"
_LS = {}
_LS_KO = set()   # chemins LiveScore injoignables : la panne doit aussi compter pour les matchs (sinon calendrier vide)
def ls_stages(path):
    if path in _LS:
        if path in _LS_KO: log(f"   ! LiveScore {path[3:]} injoignable (deja en panne pour le classement)")
        return _LS[path]
    ccd, scds = path[3:].split("|")[0].split("/")
    out = []
    for scd in scds.split("+"):
        d = None
        for attempt in range(3):
            try:
                req = urllib.request.Request(LS_URL.format(f"{ccd}/{scd}"), headers=HEADERS)
                with urllib.request.urlopen(req, timeout=40) as r:
                    d = json.loads(r.read().decode("utf-8")); break
            except urllib.error.HTTPError as e:
                if e.code in (400, 404, 410): break
                time.sleep(3 + attempt * 3)
            except Exception:
                time.sleep(3 + attempt * 3)
        if d is None: log(f"   ! LiveScore {ccd}/{scd} injoignable"); _LS_KO.add(path)
        out += (d or {}).get("Stages", []) or []
        time.sleep(0.8)
    _LS[path] = out
    return out


def ls_standings(path):
    groups, table = [], {}
    stages = ls_stages(path)
    for st in stages:
        tabs = ((st.get("LeagueTable") or {}).get("L") or [{}])[0].get("Tables", []) or []
        for tb in tabs:
            if tb.get("LTT", 1) != 1: continue          # 1 = classement general (2/3 = domicile / exterieur)
            rows = []
            for t in tb.get("team", []):
                row = {"id": "ls" + str(t.get("Tid")), "n": t.get("Tnm", "?"), "gp": int(t.get("pld", 0) or 0),
                       "w": int(t.get("win", 0) or 0), "d": int(t.get("drw", 0) or 0), "l": int(t.get("lst", 0) or 0), "otl": 0,
                       "pts": int(t.get("pts", 0) or 0), "pf": float(t.get("gf", 0) or 0), "pa": float(t.get("ga", 0) or 0),
                       "rk": int(t.get("rnk", 0) or 0)}
                rows.append(row); table[row["id"]] = row
            rows.sort(key=lambda r: r["rk"] or 999)
            n = st.get("Snm", "").split(": ")[-1] if len(stages) > 1 else (tb.get("name") or "")
            groups.append({"n": n, "rows": rows})
    return groups, table


_LS_POST = {"FT", "AET", "AP", "Pen.", "FT Pen"}
_LS_OFF = {"Postp.", "Canc.", "Aband.", "Int.", "AAW", "ToFi", "Susp.", "Del.", "WO", "Awarded"}
def ls_events(path, days):
    """Matchs LiveScore convertis au format ESPN utilise par main()."""
    lo = (NOW - datetime.timedelta(days=KEEP_PAST)).replace(tzinfo=None)
    hi = (NOW + datetime.timedelta(days=days)).replace(tzinfo=None)
    stages = ls_stages(path); out = []
    for st in stages:
        rnd = st.get("Snm", "").split(": ")[-1] if len(stages) > 1 else None
        for e in st.get("Events", []) or []:
            try:
                loc = datetime.datetime.strptime(str(e["Esd"]), "%Y%m%d%H%M%S")       # heure de Douala
                utc = loc - datetime.timedelta(hours=1)
                if not (lo <= utc <= hi): continue
                eps = e.get("Eps", "NS")
                if eps in _LS_OFF: name, state = {"Canc.": "STATUS_CANCELED", "Aband.": "STATUS_ABANDONED", "Susp.": "STATUS_SUSPENDED", "Int.": "STATUS_SUSPENDED"}.get(eps, "STATUS_POSTPONED" if eps == "Postp." else "STATUS_AWARDED"), "post"
                elif eps == "NS": name, state = "STATUS_SCHEDULED", "pre"
                elif eps in _LS_POST: name, state = "STATUS_FINAL", "post"
                else: name, state = "STATUS_IN_PROGRESS", "in"
                t1, t2 = e["T1"][0], e["T2"][0]
                ev = {"id": "ls" + str(e["Eid"]), "date": utc.strftime("%Y-%m-%dT%H:%MZ"),
                      "status": {"type": {"state": state, "name": name, "completed": state == "post"}},
                      "competitions": [{"competitors": [
                          {"homeAway": "home", "team": {"id": "ls" + str(t1.get("ID")), "displayName": t1.get("Nm")}, "score": e.get("Tr1")},
                          {"homeAway": "away", "team": {"id": "ls" + str(t2.get("ID")), "displayName": t2.get("Nm")}, "score": e.get("Tr2")}],
                          "notes": [{"headline": rnd}] if rnd else []}]}
                if loc.hour == 1 and loc.minute == 0 and state == "pre": ev["_tb"] = 1   # 00:00 UTC = heure pas encore fixee
                out.append(ev)
            except (KeyError, IndexError, ValueError, TypeError):
                continue
    return out


# ------------------------------------------------------------------ 365scores (Cote d'Ivoire, Senegal)
# Chemin "s365:<id competition>". Ces ligues publient leur programme journee par journee :
# les matchs apparaissent ici des que la ligue les annonce.
S365 = "https://webws.365scores.com/web/{}/?appTypeId=5&langId=1&timezoneName=Africa/Douala&competitions={}"
def s365_get(kind, cid, url=None):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url or S365.format(kind, cid), headers=HEADERS)
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (400, 404, 410): break
        except Exception:
            pass
        time.sleep(3 + attempt * 3)
    log(f"   ! 365scores {kind} {cid} injoignable")
    return None


def s365_standings(path):
    d = s365_get("standings", path[5:]) or {}
    groups, table = [], {}
    for st in d.get("standings", [])[:1]:
        byg = {}
        for r in st.get("rows", []):
            byg.setdefault(r.get("groupNum", 0), []).append(r)
        gnames = {x.get("num"): x.get("name") for x in st.get("groups", []) or []}
        for gn, grows in byg.items():
          rows = []
          for r in grows:
            c = r.get("competitor", {})
            row = {"id": "s" + str(c.get("id")), "n": c.get("name", "?"), "gp": int(r.get("gamePlayed", 0) or 0),
                   "w": int(r.get("gamesWon", 0) or 0), "d": int(r.get("gamesEven", 0) or 0), "l": int(r.get("gamesLost", 0) or 0), "otl": 0,
                   "pts": int(r.get("points", 0) or 0), "pf": float(r.get("for", 0) or 0), "pa": float(r.get("against", 0) or 0),
                   "rk": int(r.get("position", 0) or 0)}
            rows.append(row); table[row["id"]] = row
          rows.sort(key=lambda r: r["rk"] or 999)
          groups.append({"n": gnames.get(gn, "") if len(byg) > 1 else "", "rows": rows})
    return groups, table


def s365_pages(kind, cid, maxp=15):
    """fixtures : on suit les pages suivantes (20 matchs par page)."""
    d = s365_get(kind, cid); out = list((d or {}).get("games", []) or [])
    n = 0
    while kind.endswith("fixtures") and d and (d.get("paging") or {}).get("nextPage") and n < maxp:
        time.sleep(0.6)
        d = s365_get(kind, cid, "https://webws.365scores.com" + d["paging"]["nextPage"]); n += 1
        g = (d or {}).get("games") or []
        if not g: break
        out += g
    return out


def s365_events(path, days):
    cid = path[5:]; out, seen = [], set()
    lo = NOW - datetime.timedelta(days=KEEP_PAST); hi = NOW + datetime.timedelta(days=days)
    for kind in ("games/results", "games/fixtures"):
        for g in s365_pages(kind, cid):
            try:
                if g["id"] in seen: continue
                seen.add(g["id"])
                t = datetime.datetime.fromisoformat(g["startTime"]).astimezone(UTC)
                if not (lo <= t <= hi): continue
                sg, txt = g.get("statusGroup"), (g.get("statusText") or "").lower()
                if any(w in txt for w in ("postp", "cancel", "abandon", "suspend")):
                    name = "STATUS_CANCELED" if "cancel" in txt else "STATUS_ABANDONED" if "abandon" in txt else "STATUS_SUSPENDED" if "suspend" in txt else "STATUS_POSTPONED"
                    state = "post"
                elif sg == 4: name, state = "STATUS_FINAL", "post"
                elif sg == 3: name, state = "STATUS_IN_PROGRESS", "in"
                else: name, state = "STATUS_SCHEDULED", "pre"
                hc, ac = g["homeCompetitor"], g["awayCompetitor"]
                sc = lambda c: c.get("score") if (c.get("score") is not None and c.get("score") >= 0) else None
                out.append({"id": "s" + str(g["id"]), "date": t.strftime("%Y-%m-%dT%H:%MZ"),
                            "status": {"type": {"state": state, "name": name, "completed": state == "post"}},
                            "competitions": [{"competitors": [
                                {"homeAway": "home", "team": {"id": "s" + str(hc.get("id")), "displayName": hc.get("name")}, "score": sc(hc)},
                                {"homeAway": "away", "team": {"id": "s" + str(ac.get("id")), "displayName": ac.get("name")}, "score": sc(ac)}]}]})
            except (KeyError, ValueError, TypeError):
                continue
        time.sleep(0.8)
    return out


# ------------------------------------------------------------------ classements
def stat_map(entry):
    out = {}
    for s in entry.get("stats", []):
        n = s.get("name") or s.get("type")
        v = s.get("value")
        if n and isinstance(v, (int, float)):
            out[n] = float(v)
    return out


def standings(path, season=None):
    """Renvoie (groupes pour l'affichage, table par id d'equipe)."""
    if path.startswith("ls:"): return ls_standings(path)
    if path.startswith("s365:"): return s365_standings(path)
    sport, lg = path.split("/")
    q = f"/apis/v2/sports/{sport}/{lg}/standings" + (f"?season={season}" if season else "")
    d = get(q)
    groups, table = [], {}
    if not d:
        return groups, table
    def walk(node):
        if node.get("standings", {}).get("entries"):
            rows = []
            for e in node["standings"]["entries"]:
                t = e.get("team", {})
                s = stat_map(e)
                gp = s.get("gamesPlayed") or (s.get("wins", 0) + s.get("losses", 0) + s.get("ties", 0) + s.get("otLosses", 0) + s.get("overtimeLosses", 0))
                pf = s.get("pointsFor", s.get("goalsFor"))
                pa = s.get("pointsAgainst", s.get("goalsAgainst"))
                if pf is None and "avgPointsFor" in s: pf = s["avgPointsFor"] * (gp or 0)
                if pa is None and "avgPointsAgainst" in s: pa = s["avgPointsAgainst"] * (gp or 0)
                row = {"id": str(t.get("id")), "n": t.get("displayName") or t.get("name", "?"), "gp": int(gp or 0),
                       "w": int(s.get("wins", 0)), "d": int(s.get("ties", 0)), "l": int(s.get("losses", 0)),
                       "otl": int(s.get("otLosses", s.get("overtimeLosses", 0))),
                       "pts": int(s.get("points", 0)), "pf": float(pf or 0), "pa": float(pa or 0),
                       "rk": int(s.get("rank", 0) or 0)}
                rows.append(row)
                table[row["id"]] = row
            if any(r["rk"] for r in rows):
                rows.sort(key=lambda r: r["rk"] or 999)
            groups.append({"n": node.get("name", ""), "rows": rows})
        for c in node.get("children", []) or []:
            walk(c)
    walk(d)
    return groups, table


# ------------------------------------------------------------------ modeles
def pois(l, k): return math.exp(-l) * l ** k / math.factorial(k)
def phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def grid(lh, la, n=10):
    m = [[pois(lh, i) * pois(la, j) for j in range(n)] for i in range(n)]
    tot = sum(map(sum, m))
    return [[x / tot for x in r] for r in m]


def foot_model(th, ta, mu):
    """Poisson : force d'attaque / defense lissee vers la moyenne, avantage du terrain."""
    def rates(t):
        gp = max(t["gp"], 1); w = t["gp"] / (t["gp"] + 6.0)
        att = 1 + w * ((t["pf"] / gp) / mu - 1); df = 1 + w * ((t["pa"] / gp) / mu - 1)
        return max(att, .35), max(df, .35)
    ah, dh = rates(th); aa, da = rates(ta)
    lh, la = mu * ah * da * 1.12, mu * aa * dh * 0.90
    g = grid(lh, la)
    n = len(g)
    ph = sum(g[i][j] for i in range(n) for j in range(n) if i > j)
    pd = sum(g[i][i] for i in range(n))
    pa = 1 - ph - pd
    tot = lambda f: sum(g[i][j] for i in range(n) for j in range(n) if f(i + j))
    btts = sum(g[i][j] for i in range(1, n) for j in range(1, n))
    sc = max(((i, j) for i in range(6) for j in range(6)), key=lambda x: g[x[0]][x[1]])
    hs = 1 - sum(g[0][j] for j in range(n)); as_ = 1 - sum(g[i][0] for i in range(n))
    return {"ph": ph, "pd": pd, "pa": pa, "o15": tot(lambda s: s >= 2), "o25": tot(lambda s: s >= 3), "u35": tot(lambda s: s <= 3),
            "btts": btts, "hs": hs, "as": as_, "sc": f"{sc[0]}-{sc[1]}", "lh": lh, "la": la}


def foot_pick(p, h, a, salt):
    hf, af = fr_name(h), fr_name(a)
    c = [  # (code, texte FR, texte EN, proba, seuil "cote correcte")
        ("H", f"Victoire de {hf}", f"{h} to win", p["ph"], .54),
        ("A", f"Victoire de {af}", f"{a} to win", p["pa"], .52),
        ("1X", f"{hf} ou match nul", f"{h} or draw", p["ph"] + p["pd"], .76),
        ("X2", f"{af} ou match nul", f"{a} or draw", p["pa"] + p["pd"], .74),
        ("O25", "Plus de 2,5 buts dans le match", "Over 2.5 goals", p["o25"], .57),
        ("O15", "Plus de 1,5 but dans le match", "Over 1.5 goals", p["o15"], .79),
        ("U35", "Moins de 3,5 buts dans le match", "Under 3.5 goals", p["u35"], .74),
        ("BTTS", "Les deux équipes marquent", "Both teams to score", p["btts"], .57),
        ("NBTTS", "Les deux équipes ne marquent pas toutes les deux", "Both teams to score: No", 1 - p["btts"], .60),
        ("HS", f"{hf} marque au moins un but", f"{h} to score", p["hs"], .83),
    ]
    best = max(c, key=lambda x: (x[3] - x[4]) + ((zlib.crc32((salt + x[0]).encode()) % 100) / 2500.0))
    return best


def us_pick(sport, th, ta, h, a, neutral=False):
    """Basket / hockey / baseball / NFL : marge attendue -> probabilite (loi normale)."""
    gh, ga = max(th["gp"], 1), max(ta["gp"], 1)
    sd, edge = {"basket": (12.5, 2.2), "baseball": (4.3, .25), "nfl": (13.5, 1.8), "hockey": (2.4, .2)}[sport]
    eh = (th["pf"] / gh + ta["pa"] / ga) / 2 + (0 if neutral else edge / 2)
    ea = (ta["pf"] / ga + th["pa"] / gh) / 2 - (0 if neutral else edge / 2)
    w = min(th["gp"], ta["gp"]) / (min(th["gp"], ta["gp"]) + 4.0)
    m = (eh - ea) * w
    if sport == "hockey":
        g = grid(max(eh, .5), max(ea, .5), 12); n = len(g)
        ph = sum(g[i][j] for i in range(n) for j in range(n) if i > j); pd = sum(g[i][i] for i in range(n))
        ph_ot = ph + pd * .52; pa_ot = 1 - ph_ot
        o55 = sum(g[i][j] for i in range(n) for j in range(n) if i + j >= 6)
        sc = max(((i, j) for i in range(8) for j in range(8) if i != j), key=lambda x: g[x[0]][x[1]])
        fav_h = ph_ot >= pa_ot
        pw = max(ph_ot, pa_ot)
        if pw >= .58 or (o55 < .55 and 1 - o55 < .6):
            t = h if fav_h else a
            return ("H" if fav_h else "A", f"{t} gagne (prolongation incluse)", f"{t} to win (incl. overtime)", pw,
                    f"{round(100*ph_ot)}-{round(100*pa_ot)}", f"{sc[0]}-{sc[1]}")
        if o55 >= .55:
            return ("O55", "Plus de 5,5 buts dans le match", "Over 5.5 goals", o55, f"{round(100*ph_ot)}-{round(100*pa_ot)}", f"{sc[0]}-{sc[1]}")
        return ("U65", "Moins de 6,5 buts dans le match", "Under 6.5 goals", sum(g[i][j] for i in range(n) for j in range(n) if i + j <= 6),
                f"{round(100*ph_ot)}-{round(100*pa_ot)}", f"{sc[0]}-{sc[1]}")
    ph = phi(m / sd)
    fav_h = ph >= .5
    t = h if fav_h else a
    sh, sa = round(eh), round(ea)
    if sh == sa: sh, sa = (sh + 1, sa) if fav_h else (sh, sa + 1)
    if fav_h and sh < sa: sh, sa = sa, sh
    if not fav_h and sa < sh: sh, sa = sa, sh
    verb = {"basket": ("gagnent", "to win"), "baseball": ("gagnent", "to win"), "nfl": ("gagnent", "to win")}[sport]
    return ("H" if fav_h else "A", f"{t} {verb[0]}", f"{t} {verb[1]}", max(ph, 1 - ph), f"{round(100*ph)}-{100-round(100*ph)}", f"{sh}-{sa}")


def fr_name(n): return PAYS_FR.get(n, n)


def norm_team(n):
    import unicodedata, re
    n = unicodedata.normalize("NFD", n or "").encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\b(fc|sc|cf|club|ac|as|el|al)\b", " ", n)
    return re.sub(r"[^a-z0-9]", "", n)


def verdict(code, hs, as_):
    t = hs + as_
    return {"H": hs > as_, "A": as_ > hs, "1X": hs >= as_, "X2": as_ >= hs, "O25": t >= 3, "O15": t >= 2, "U35": t <= 3,
            "BTTS": hs > 0 and as_ > 0, "NBTTS": not (hs > 0 and as_ > 0), "HS": hs > 0, "O55": t >= 6, "U65": t <= 6}.get(code)


# ------------------------------------------------------------------ matchs
def events(path, days):
    """Foot et MLB : un mois par requete. NBA / NHL / NFL : un jour par requete (ESPN coupe les gros mois)."""
    if path.startswith("ls:"): return ls_events(path, days)
    if path.startswith("s365:"): return s365_events(path, days)
    out, seen = [], set()
    start = (NOW - datetime.timedelta(days=KEEP_PAST)).date()
    end = (NOW + datetime.timedelta(days=days)).date()
    qs = []
    if path.startswith("soccer") or path.startswith("baseball"):
        y, m = start.year, start.month
        while (y, m) <= (end.year, end.month):
            qs.append(f"{y}{m:02d}")
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    else:
        d = start
        while d <= end:
            qs.append(f"{d:%Y%m%d}"); d += datetime.timedelta(days=1)
    empty = 0
    for q in qs:
        data = get(f"/apis/site/v2/sports/{path}/scoreboard?dates={q}&limit=1000")
        if data is None and q == qs[0] and len(qs) > 3:
            data = get(f"/apis/site/v2/sports/{path}/scoreboard?dates={qs[1]}&limit=1000")
            if data is None:
                log(f"   ! {path} : ligue non disponible sur ESPN pour l'instant"); return out
        evs = (data or {}).get("events", []) or []
        for ev in evs:
            if ev.get("id") not in seen:
                seen.add(ev.get("id")); out.append(ev)
        time.sleep(0.15)
    return out


_XST = {"STATUS_POSTPONED": "ppd", "STATUS_CANCELED": "can", "STATUS_ABANDONED": "ab", "STATUS_SUSPENDED": "sus"}


def main():
    old, old_comps = {}, {}
    if os.path.exists(OUT):
        try:
            old_comps = json.load(open(OUT, encoding="utf-8")).get("comps", {})
            for comp, c in old_comps.items():
                for e in c.get("ev", []):
                    old[e["id"]] = e
        except Exception as e:
            log(f"ancien calendrier illisible : {e}")
    comps, team_tables, total = {}, {}, 0
    team_names = {}
    # 1) classements (sert aussi pour les coupes : force de chaque equipe dans son championnat)
    stand = {}
    for fr, en, fl, sport, path, days in LEAGUES:
        g, t = standings(path)
        if sport == BB and (not t or max((r["gp"] for r in t.values()), default=0) < 20):
            g2, t2 = standings(path, NOW.year)              # avant le debut de saison : saison precedente
            if not t2 or max((r["gp"] for r in t2.values()), default=0) < 20:
                g2, t2 = standings(path, NOW.year - 1)
            if t2: g, t = g2, t2
        stand[fr] = (g, t)
        if sport == F:
            for tid, r in t.items():
                if r["gp"] >= 4 and (tid not in team_tables or r["gp"] > team_tables[tid][0]["gp"]):
                    gpall = sum(x["gp"] for x in t.values()) or 1
                    team_tables[tid] = (r, sum(x["pf"] for x in t.values()) / gpall)
                    k = norm_team(r["n"])          # meme club, autre source (coupes 365scores <-> championnat LiveScore)
                    team_names[k] = None if (k in team_names and team_names[k] != tid) else tid
    # 2) matchs + pronostics
    only = set(sys.argv[1:])
    if only:
        try: comps.update(json.load(open(OUT, encoding="utf-8")).get("comps", {}))
        except Exception: pass
    for fr, en, fl, sport, path, days in LEAGUES:
        if only and fr not in only: continue
        FAILS[0] = 0
        evs = events(path, days)
        g, table = stand[fr]
        if "|" in path and not any(x["status"]["type"]["state"] == "pre" for x in evs):
            alt = path.split("|")[1]
            log(f"   {fr} : rien a venir sur LiveScore, repli sur ESPN {alt}")
            evs = events(alt, days); g, table = standings(alt)
        gp_all = sum(r["gp"] for r in table.values()) or 0
        mu = (sum(r["pf"] for r in table.values()) / gp_all) if gp_all else 1.35
        if sport == F and not (0.6 < mu < 2.4): mu = 1.35
        rows = []
        for ev in evs:
            try:
                if (ev.get("season") or {}).get("type") == 1: continue   # matchs de preparation (pre-saison)
                c = ev["competitions"][0]
                cs = c["competitors"]
                hm = next(x for x in cs if x.get("homeAway") == "home"); aw = next(x for x in cs if x.get("homeAway") == "away")
                ht, at = hm["team"], aw["team"]
                h, a = ht.get("displayName") or ht.get("name"), at.get("displayName") or at.get("name")
                if not h or not a or "TBD" in (h + a) or ("/" in h + a and not str(ev["id"]).startswith(("ls", "s"))): continue  # "Vainqueur A/B" ESPN
                dt = dla(ev["date"])
                st = ev.get("status", {}).get("type", {})
                state = st.get("state", "pre")
                xst = _XST.get(st.get("name"))
                if st.get("name") == "STATUS_AWARDED": continue
                hid, aid = str(ht.get("id")), str(at.get("id"))
                prev = old.get(str(ev["id"]))
                e = {"id": str(ev["id"]), "t": dt.strftime("%Y-%m-%d %H:%M"), "h": h, "a": a}
                if sport == F and fr_name(h) != h: e["hf"] = fr_name(h)
                if sport == F and fr_name(a) != a: e["af"] = fr_name(a)
                if c.get("neutralSite"): e["ns"] = 1
                if ev.get("_tb"): e["tb"] = 1
                rnd = (c.get("notes") or [{}])[0].get("headline") if c.get("notes") else None
                if rnd: e["r"] = rnd[:60]
                if xst:          # reporte, annule, arrete, suspendu : signale tel quel, sans pronostic ni resultat
                    e["x"] = xst; rows.append(e); continue
                # pronostic
                hours = (dt - (NOW + datetime.timedelta(hours=1)).replace(tzinfo=None)).total_seconds() / 3600
                keep = prev and prev.get("k") and (hours < FREEZE_H or state != "pre")
                if keep:
                    for k in ("k", "pf", "pe", "c", "pr", "sc"):
                        if k in prev: e[k] = prev[k]
                elif state == "pre":   # jamais de pronostic calcule apres coup
                    pk = None
                    if sport == F:
                        th, ta = table.get(hid), table.get(aid)
                        m_h, m_a = mu, mu
                        if not (th and ta and th["gp"] >= 3 and ta["gp"] >= 3):
                            if hid not in team_tables and team_names.get(norm_team(h)): hid = team_names[norm_team(h)]
                            if aid not in team_tables and team_names.get(norm_team(a)): aid = team_names[norm_team(a)]
                            th = team_tables.get(hid, (None,))[0]; ta = team_tables.get(aid, (None,))[0]
                            if th and ta:
                                m_h = team_tables[hid][1]; m_a = team_tables[aid][1]
                        if th and ta and th["gp"] >= 3 and ta["gp"] >= 3:
                            p = foot_model(th, ta, (m_h + m_a) / 2)
                            code, tf, te, pr, _ = foot_pick(p, h, a, e["id"])
                            pk = {"k": code, "pf": tf, "pe": te, "c": round(100 * pr),
                                  "pr": f"{round(100*p['ph'])}-{round(100*p['pd'])}-{100-round(100*p['ph'])-round(100*p['pd'])}", "sc": p["sc"]}
                    else:
                        th, ta = table.get(hid), table.get(aid)
                        if th and ta and th["gp"] >= 3 and ta["gp"] >= 3:
                            code, tf, te, pr, prs, sc = us_pick(sport, th, ta, h, a, bool(c.get("neutralSite")))
                            pk = {"k": code, "pf": tf, "pe": te, "c": round(100 * pr), "pr": prs, "sc": sc}
                    if pk: e.update(pk)
                    elif prev and prev.get("k"):
                        for k in ("k", "pf", "pe", "c", "pr", "sc"):
                            if k in prev: e[k] = prev[k]
                # resultat
                if state == "post" and st.get("completed"):
                    try:
                        hs, as_ = int(float(hm.get("score") or 0)), int(float(aw.get("score") or 0))
                        e["fs"] = f"{hs}-{as_}"
                        if e.get("k"):
                            v = verdict(e["k"], hs, as_)
                            if v is not None: e["ok"] = 1 if v else 0
                    except (TypeError, ValueError):
                        pass
                elif state == "in":
                    e["live"] = 1
                if state == "post" and "fs" not in e: continue
                rows.append(e)
            except (StopIteration, KeyError, IndexError, ValueError) as err:
                continue
        rows.sort(key=lambda x: x["t"])
        up = [r for r in rows if "fs" not in r][:MAX_UP]
        old_up = [x for x in (old_comps.get(fr) or {}).get("ev", []) if "fs" not in x and not x.get("x") and x["t"] > (NOW + datetime.timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")]
        if not rows and old_up:
            log(f"   {fr} : la source ne renvoie plus aucun match alors que {len(old_up)} etaient programmes : calendrier precedent garde")
            comps[fr] = old_comps[fr]; continue
        past = [r for r in rows if "fs" in r]
        if not rows and not g:
            log(f"{fr:35s} 0 match")
        disp = []
        if not rows and path.startswith(("ls:", "s365:")): g = []   # competition finie : pas de vieux classement
        for grp in g[:8]:
            disp.append({"n": grp["n"], "rows": [[r["rk"], fr_name(r["n"]) if sport == F else r["n"], r["gp"], r["w"], r["d"], r["l"], r["pts"], round(r["pf"]), round(r["pa"]), r["otl"]] for r in grp["rows"][:30]]})
        if FAILS[0] and fr in old_comps:
            log(f"   {fr} : source injoignable, calendrier precedent garde")
            comps[fr] = old_comps[fr]; continue
        comps[fr] = {"en": en, "fl": fl, "sport": sport, "lg": path.split("|")[0].split("/")[-1].split("+")[0], "ev": past + up, "tab": disp}
        npk = sum(1 for r in up if r.get("k"))
        nx = sum(1 for r in up if r.get("x"))
        if nx: log(f"   {fr} : {nx} match(s) reporte(s) ou annule(s) signale(s)")
        total += len(up) if not only else 1000
        if rows: log(f"{fr:35s} {len(up):4d} a venir ({npk} pronostics) · {len(past)} termines · prochain {up[0]['t'] if up else '-'} · dernier {up[-1]['t'] if up else '-'}")
    data = {"maj": (NOW + datetime.timedelta(hours=1)).strftime("%Y-%m-%d %H:%M"), "comps": comps}
    if total < 50 and old:
        log(f"!! seulement {total} matchs recuperes : ancien calendrier garde (ESPN injoignable ?)")
        write_log(); sys.exit(0)
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    log(f"TOTAL {total} matchs a venir · {os.path.getsize(OUT)//1024} Ko")
    write_log()


def write_log():
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    open(LOG, "w", encoding="utf-8").write(f"Calendrier {NOW:%Y-%m-%d %H:%M} UTC\n" + "\n".join(LOGLINES) + "\n")


if __name__ == "__main__":
    main()
