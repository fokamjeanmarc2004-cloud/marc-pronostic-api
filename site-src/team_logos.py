# Logos des equipes + identifiant ESPN de chaque match (pour le score en direct).
#
# Pour chaque match de matchs.txt, on cherche la rencontre dans le tableau des scores ESPN
# (meme source que le worker pour les resultats), on garde :
#   - l'id ESPN du match (le site s'en sert pour afficher le score en direct),
#   - le logo de chaque equipe, telecharge une seule fois dans site/logos/eq/ (96 px).
# Tout est mis en cache dans espn_ids.json : un match deja trouve ne coute plus aucun appel.
# Si ESPN ne repond pas (pas de reseau...), le site se construit quand meme, sans logo.
import os, re, json, datetime, unicodedata, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_FILE = os.path.join(HERE, "espn_ids.json")
LOGO_DIR = os.path.join(HERE, "site", "logos", "eq")
API = "https://site.api.espn.com/apis/site/v2/sports/{}/scoreboard?dates={}"

LEAGUE = {"Ligue des nations UEFA": "soccer/uefa.nations", "Liga 2": "soccer/esp.2", "Éliminatoires CAN 2027": "soccer/caf.nations_qual",
          "Ligue des Champions": "soccer/uefa.champions", "Ligue Europa": "soccer/uefa.europa", "Ligue Conférence": "soccer/uefa.europa.conf",
          "Premier League": "soccer/eng.1", "Liga": "soccer/esp.1", "Ligue 1": "soccer/fra.1", "Serie A": "soccer/ita.1", "Bundesliga": "soccer/ger.1",
          "Championship": "soccer/eng.2", "Serie B": "soccer/ita.2", "2. Bundesliga": "soccer/ger.2", "Ligue 2": "soccer/fra.2",
          "Eerste Divisie": "soccer/ned.2", "Eredivisie": "soccer/ned.1", "Liga Portugal": "soccer/por.1", "Süper Lig": "soccer/tur.1",
          "Pro League": "soccer/bel.1", "Scottish Premiership": "soccer/sco.1", "Matchs amicaux": "soccer/fifa.friendly",
          "Ligue des champions CAF": "soccer/caf.champions", "Coupe de la Confédération CAF": "soccer/caf.confed", "MLS": "soccer/usa.1",
          "Saudi Pro League": "soccer/ksa.1", "NBA": "basketball/nba", "NHL": "hockey/nhl"}
# Competitions ajoutees par l'analyse automatique (analyse/production.py) : nom affiche -> ligue ESPN. Jamais de logo hors ESPN.
try:
    for _k, _v in json.load(open(os.path.join(HERE, "ligues-analyse.json"), encoding="utf-8")).items():
        if isinstance(_v, str) and re.match(r"^(soccer|basketball|hockey)/[a-z0-9._-]+$", _v): LEAGUE.setdefault(_k, _v)
except (OSError, ValueError, AttributeError):
    pass


def _plain(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s)).strip()


def _alias():
    """Noms FR -> noms ESPN : on reprend la table FOOT_ALIAS du worker (une seule liste a tenir a jour)."""
    out = {"psg": "paris saint germain", "inter": "internazionale", "barcelone": "barcelona", "naples": "napoli", "seville": "sevilla"}
    p = os.path.join(HERE, "..", "worker", "src", "index.js")
    try:
        src = open(p, encoding="utf-8").read()
        blk = src[src.index("const FOOT_ALIAS"):]
        blk = blk[:blk.index("};")]
        for k1, k2, v in re.findall(r'(?:"([^"]+)"|([A-Za-z_]\w*))\s*:\s*"([^"]+)"', blk):
            out[k1 or k2] = v
    except (OSError, ValueError):
        pass
    return out


ALIAS = _alias()
STOP = {"fc", "afc", "ac", "as", "sc", "cf", "rc", "ssc", "tsg", "vfb", "1"}


def _tokens(name):
    p = _plain(name)
    p = ALIAS.get(p, p)
    return [w for w in p.split(" ") if w and w not in STOP]


def same(a, b):
    """Tous les mots du nom le plus court sont dans le plus long (meme regle que footSame du worker)."""
    A, B = _tokens(a), _tokens(b)
    if not A or not B: return False
    s, l = (A, B) if len(A) <= len(B) else (B, A)
    return all(w in l for w in s)


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (cousinmarc-site build)"})
    with urllib.request.urlopen(req, timeout=8) as r:
        return r.read()


_BOARDS = {}
def _board(league, day):
    k = (league, day)
    if k not in _BOARDS:
        try: _BOARDS[k] = json.loads(_get(API.format(league, day))).get("events", [])
        except Exception: _BOARDS[k] = None
    return _BOARDS[k]


def _logo(league, team):
    """Telecharge le logo une fois (96 px, fond transparent). Renvoie le chemin relatif au site."""
    url = team.get("logo") or ""
    tid = team.get("id") or ""
    if not url or not tid: return ""
    sport = league.split("/")[0]
    name = f"{sport}-{re.sub(r'[^a-z0-9]', '', str(tid).lower())}.png"
    dest = os.path.join(LOGO_DIR, name)
    if not os.path.exists(dest):
        m = re.match(r"https://a\.espncdn\.com(/i/.+\.png)$", url)
        src = f"https://a.espncdn.com/combiner/i?img={m.group(1)}&h=96&w=96" if m else url
        try:
            data = _get(src)
            if not data.startswith(b"\x89PNG"): return ""
            os.makedirs(LOGO_DIR, exist_ok=True)
            open(dest, "wb").write(data)
        except Exception:
            return ""
    return "logos/eq/" + name


SPORT_ESPN = {"foot": "soccer", "football": "soccer", "basket": "basketball", "basketball": "basketball", "nba": "basketball", "hockey": "hockey", "nhl": "hockey"}
_DIRECT = {"n": 0, "ko": False}
_OFF = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
def logo_direct(sport, g, maxi=120):
    """Logo d'une equipe donne par l'analyse automatique : soit ESPN (identifiant + adresse a.espncdn.com, meme fichier que les autres logos),
    soit un logo de site officiel de ligue deja range dans logos/off (cle « f »). Jamais d'autre source. Reseau absent -> pas de logo, le site se construit quand meme."""
    if not isinstance(g, dict): return ""
    f = str(g.get("f") or "")
    if f:                                        # logo pris sur le site officiel de la ligue, deja range dans le depot (logos/off) : rien a telecharger
        return "logos/off/" + f + ".webp" if _OFF.match(f) and os.path.exists(os.path.join(HERE, "site", "logos", "off", f + ".webp")) else ""
    u, i = str(g.get("u") or ""), str(g.get("i") or "")
    if not re.match(r"^https://a\.espncdn\.com/i/teamlogos/[A-Za-z0-9/_.-]+\.png$", u) or ".." in u or not re.match(r"^[A-Za-z0-9]+$", i): return ""
    sp = SPORT_ESPN.get(str(sport or "foot").strip().lower())
    if not sp: return ""
    name = f"{sp}-{i.lower()}.png"
    if os.path.exists(os.path.join(LOGO_DIR, name)): return "logos/eq/" + name
    if _DIRECT["ko"] or _DIRECT["n"] >= maxi: return ""
    _DIRECT["n"] += 1
    r = _logo(sp + "/x", {"logo": u, "id": i})
    if not r: _DIRECT["ko"] = True               # ESPN ne repond pas : on n'insiste pas pendant cette construction
    return r


def _equipes_analyse():
    try: d = json.load(open(os.path.join(HERE, "equipes-analyse.json"), encoding="utf-8"))
    except (OSError, ValueError): return {}
    return d if isinstance(d, dict) else {}


def _find(m, league):
    ko = m["dt"] - datetime.timedelta(hours=1)  # heure de Douala -> UTC
    days = []
    for d in (ko, ko - datetime.timedelta(days=1), ko + datetime.timedelta(days=1)):
        if d.strftime("%Y%m%d") not in days: days.append(d.strftime("%Y%m%d"))
    reached = False
    for day in days:
        evs = _board(league, day)
        if evs is None: continue
        reached = True
        for e in evs:
            cs = (e.get("competitions") or [{}])[0].get("competitors") or []
            if len(cs) != 2: continue
            names = [c.get("team", {}) for c in cs]
            def match(t, nm): return any(same(nm, t.get(f, "")) for f in ("displayName", "shortDisplayName", "name") if t.get(f))
            for i, j in ((0, 1), (1, 0)):
                if match(names[i], m["equipe1"]) and match(names[j], m["equipe2"]):
                    return {"l": league, "e": str(e.get("id")), "d": day,
                            "t1": str(names[i].get("id", "")), "t2": str(names[j].get("id", "")),
                            "g1": _logo(league, names[i]), "g2": _logo(league, names[j])}
    return None if reached else "offline"


def _final(c):
    """Score final ESPN du match (f1 = equipe1, f2 = equipe2) si le match est termine."""
    evs = _board(c["l"], c["d"])
    if evs is None: return "offline"
    for e in evs:
        if str(e.get("id")) != c["e"]: continue
        if ((e.get("status") or {}).get("type") or {}).get("state") != "post": return None
        sc = {str((x.get("team") or {}).get("id")): str(x.get("score", "")) for x in (e.get("competitions") or [{}])[0].get("competitors") or []}
        if sc.get(c["t1"], "") != "" and sc.get(c["t2"], "") != "": return sc[c["t1"]], sc[c["t2"]]
    return None


def attach(matchs, max_lookups=400):
    """Ajoute m['espn'] = {l, e, d, t1, t2, g1, g2} aux matchs (si trouves). Ne plante jamais."""
    try: cache = json.load(open(CACHE_FILE, encoding="utf-8"))
    except (OSError, ValueError): cache = {}
    now = datetime.datetime.now()
    changed, lookups, offline, eqa = False, 0, False, None
    for m in matchs:
        c = cache.get(m["slug"])
        league = LEAGUE.get(m.get("competition", ""))
        if c is None and league and not offline and lookups < max_lookups and m["dt"] > now - datetime.timedelta(days=120):
            lookups += 1
            r = _find(m, league)
            if r == "offline":
                offline = True  # pas de reseau : on n'insiste pas
            elif r:
                cache[m["slug"]] = c = r; changed = True
            elif m["dt"] < now - datetime.timedelta(days=1):
                cache[m["slug"]] = c = {"none": 1}; changed = True  # match passe introuvable : on ne recherche plus
        if c and not c.get("none") and "f1" not in c and not offline and lookups < max_lookups + 150                 and m["dt"] < now - datetime.timedelta(hours=2, minutes=30):
            lookups += 1
            r = _final(c)
            if r == "offline": offline = True
            elif r: c["f1"], c["f2"] = r; changed = True
        if c and not c.get("none"):
            # logo efface ou absent : on le reprend du cache des autres matchs de la meme equipe
            for k in ("g1", "g2"):
                if c.get(k) and not os.path.exists(os.path.join(HERE, "site", c[k])): c[k] = ""
            m["espn"] = c
        else:
            # match absent d'ESPN (lu ailleurs par l'analyse automatique) : logos seuls, sans score en direct.
            # Les logos sont ranges par match et par jour (sport|equipe1|equipe2|date), jamais par simple nom d'equipe.
            if eqa is None: eqa = _equipes_analyse()
            sp = (m.get("sport") or "foot").strip().lower()
            g = eqa.get(f"{'foot' if sp in ('foot', 'football') else sp}|{m.get('equipe1', '')}|{m.get('equipe2', '')}|{m['dt']:%Y-%m-%d}")
            g = [logo_direct(sp, x) for x in g] if isinstance(g, list) and len(g) == 2 else []
            if any(g): m["espn"] = {"g1": g[0], "g2": g[1]}
    if changed:
        json.dump(cache, open(CACHE_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    n = sum(1 for m in matchs if m.get("espn"))
    print(f"  logos/ESPN : {n}/{len(matchs)} matchs reconnus ({lookups} recherches{', hors ligne' if offline else ''})")
