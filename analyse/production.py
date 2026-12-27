# -*- coding: utf-8 -*-
"""Passage de production de l'analyse quotidienne (football, basket, hockey).

Lance par l'atelier GitHub « Analyse quotidienne ». A chaque passage :
  1. valide les resultats des paris automatiques termines (toutes competitions, KHL, EuroLeague, CBA, Afrique...) ;
  2. suit les paris pas encore joues (report, changement d'horaire) ;
  3. etudie les matchs de la journee (6 h -> 6 h, heure de Douala) et ajoute les nouveaux paris dans site-src/matchs.txt ;
  4. met a jour site-src/analyses.json (analyses sans pari conseille, lues par le site) ;
  5. ecrit son etat et son rapport dans donnees/analyse/ (hors du site : pas de reconstruction).
Il n'envoie aucun message : le bot annonce de lui-meme les nouveaux pronostics du site, sans doublon.
Il ne touche jamais au coupon « Côte de 2 », aux prix, aux codes ni aux blocs ecrits par quelqu'un d'autre
(sauf pour y ajouter le resultat d'un pari qu'il a lui-meme publie).

  python analyse/production.py --depot .            passage reel
  python analyse/production.py --depot . --essai    lecture seule du site : rapport dans donnees/analyse/essai/
"""
import os, sys, re, json, argparse, datetime, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyse_jour as A

UTC, DLA = A.UTC, A.DLA
DELAI_FIN_MIN = {"foot": 110, "basket": 120, "hockey": 140}     # attente apres le coup d'envoi avant de chercher le score final
ABANDON_JOURS = 4                                               # au-dela, un pari non valide sort du suivi (rien n'est ecrit sur le site)
PASSAGE_MIN_ECART_MIN = 45                                      # deux reveils rapproches (bot + horaire GitHub) : le second ne refait rien
MAX_ANALYSES_SITE = 70
AR_RES = {"gagne": "التوقع ناجح ✅", "perdu": "التوقع خاسر ❌", "rembourse": "أُلغي الرهان"}
STOP = {"fc", "afc", "ac", "as", "sc", "cf", "rc", "ssc", "tsg", "vfb", "1"}
ALIAS_BASE = {"psg": "paris saint germain", "inter": "internazionale", "barcelone": "barcelona", "naples": "napoli", "seville": "sevilla"}


def plain(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s)).strip()


def lire(p, defaut=None):
    try:
        with open(p, encoding="utf-8") as h: return json.load(h)
    except (OSError, ValueError):
        return defaut


def ecrire(p, texte, nl="\n"):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as h: h.write(texte.replace("\r\n", "\n").replace("\n", nl))


def ecrire_json(p, d, indent=1):
    ecrire(p, json.dumps(d, ensure_ascii=False, indent=indent, sort_keys=True) + "\n")


# ------------------------------------------------------------------ le site (matchs.txt)
MATCHS_MIN = 400      # en dessous, le fichier est abime (438 matchs le 25/12/2026) ; le compte exact est fait par site-src/garde_donnees.py


class Site:
    """Lecture et modification prudente de site-src/matchs.txt : ajout de blocs a la fin, ajout d'un resultat dans un bloc."""
    def __init__(self, depot):
        self.chemin = os.path.join(depot, "site-src", "matchs.txt")
        with open(self.chemin, encoding="utf-8", newline="") as h: brut = h.read()
        self.nl = "\r\n" if "\r\n" in brut else "\n"
        self.avant = brut.replace("\r\n", "\n")
        self.blocs = self.avant.split("\n---\n")
        self.alias = dict(ALIAS_BASE)
        try:
            src = open(os.path.join(depot, "worker", "src", "index.js"), encoding="utf-8").read()
            blk = src[src.index("const FOOT_ALIAS"):]; blk = blk[:blk.index("};")]
            for k1, k2, v in re.findall(r'(?:"([^"]+)"|([A-Za-z_]\w*))\s*:\s*"([^"]+)"', blk): self.alias[k1 or k2] = v
        except (OSError, ValueError):
            pass
        self.index()

    def champ(self, b, k):
        m = re.search(rf"^{k}:[ \t]*(.*)$", b, re.M)
        return m.group(1).strip() if m else ""

    def index(self):
        self.fiches = []
        for i, b in enumerate(self.blocs):
            if len(re.findall(r"^date:", b, re.M)) != 1: continue
            try: dt = datetime.datetime.strptime(self.champ(b, "date"), "%Y-%m-%d %H:%M").replace(tzinfo=DLA)
            except ValueError: continue
            sp = (self.champ(b, "sport") or "foot").lower()
            sp = {"football": "foot", "basketball": "basket", "nba": "basket", "nhl": "hockey"}.get(sp, sp)
            self.fiches.append({"i": i, "dt": dt, "date": self.champ(b, "date"), "e1": self.champ(b, "equipe1"), "e2": self.champ(b, "equipe2"), "sport": sp,
                                "comp": self.champ(b, "competition"), "res": self.champ(b, "resultat")})

    def jetons(self, nom):
        p = plain(nom); p = self.alias.get(p, p)
        return [w for w in p.split(" ") if w and w not in STOP]

    def meme(self, a, b):                      # meme regle que le bot et que les logos : les mots du plus court sont dans le plus long
        x, y = self.jetons(a), self.jetons(b)
        if not x or not y: return False
        s, l = (x, y) if len(x) <= len(y) else (y, x)
        return all(w in l for w in s)

    def nom(self, sport, n):
        """Nom deja utilise sur le site pour cette equipe (egalite stricte des mots, jamais d'a-peu-pres) ; sinon le nom de la source."""
        if not hasattr(self, "_noms"):
            self._noms = {}
            for f in self.fiches:
                for e in (f["e1"], f["e2"]):
                    k = (f["sport"], frozenset(self.jetons(e)))
                    d = self._noms.setdefault(k, {}); d[e] = d.get(e, 0) + 1
        d = self._noms.get((sport, frozenset(self.jetons(n))))
        return max(d, key=d.get) if d else n

    def deja(self, m):
        """Ce match a-t-il deja un pronostic sur le site (routine, bot, ou passage precedent) ?"""
        for f in self.fiches:
            if abs((f["dt"] - m["utc"]).total_seconds()) > 20 * 3600: continue
            for a, b in ((m["dom"], m["ext"]), (m["ext"], m["dom"])):
                if any(self.meme(f["e1"], x) for x in (a["n"], a.get("src_n", a["n"]))) and any(self.meme(f["e2"], x) for x in (b["n"], b.get("src_n", b["n"]))): return True
        return False

    def compte(self, sport, deb, fin, etat):
        """Pronostics du site dans la journee pour ce sport, hors ceux du moteur (deja comptes par ailleurs)."""
        miens = {(p.get("douala"), p.get("e1"), p.get("e2")) for p in etat["paris"].values()}
        return sum(1 for f in self.fiches if f["sport"] == sport and deb <= f["dt"] < fin and (f["date"], f["e1"], f["e2"]) not in miens)

    def trouver(self, p):
        for f in self.fiches:
            if f["e1"] == p["e1"] and f["e2"] == p["e2"] and f["date"][:10] == p["douala"][:10]: return f
        return None

    def ajouter(self, bloc):
        self.blocs[-1] = self.blocs[-1].rstrip("\n")
        self.blocs.append(bloc.rstrip("\n") + "\n")
        self.index(); self.__dict__.pop("_noms", None)

    def changer_heure(self, f, douala):
        b = self.blocs[f["i"]]
        self.blocs[f["i"]] = re.sub(r"^date:.*$", "date: " + douala, b, count=1, flags=re.M); self.index()

    def poser_resultat(self, f, res, fr, en, ar):
        """Meme forme que le bot : « resultat: » apres « bookmaker: », et une phrase a la fin de chaque analyse."""
        lines = self.blocs[f["i"]].split("\n")
        k = next((j for j, l in enumerate(lines) if l.startswith("bookmaker:")), None)
        if k is None: return False
        lines.insert(k + 1, f"resultat: {res}")
        starts = [j for j, l in enumerate(lines) if re.match(r"^(analyse_en|analyse_ar|analyse)\s*:", l)]
        last = len(lines) - 1
        while last > 0 and not lines[last].strip(): last -= 1
        ins = []
        for n, s in enumerate(starts):
            end = starts[n + 1] - 1 if n + 1 < len(starts) else last
            key = lines[s].split(":")[0].strip()
            ins.append((end, fr if key == "analyse" else en if key == "analyse_en" else ar))
        for end, txt in sorted(ins, reverse=True): lines.insert(end + 1, txt)
        self.blocs[f["i"]] = "\n".join(lines); self.index()
        return True

    def texte(self): return "\n---\n".join(self.blocs)
    def change(self): return self.texte() != self.avant
    @staticmethod
    def _totaux(t): return len(re.findall(r"^date:[ \t]*\d{4}-\d\d-\d\d \d\d:\d\d", t, re.M)), len(re.findall(r"^resultat:[ \t]*\S", t, re.M))
    def controler(self):
        """Garde (phase 1, 25/12/2026) : un fichier deja abime est refuse des la lecture, avant d'ecrire quoi que ce soit (paris suivis, analyses, bilan)."""
        n, fiche = self._totaux(self.avant)[0], lire(os.path.join(os.path.dirname(self.chemin), "site", "temoin.json")) or {}
        mini = max(MATCHS_MIN, int(.97 * (fiche.get("matchs") or 0)))      # 3 % de marge : un retrait voulu ne bloque pas le moteur
        if n < mini: raise SystemExit(f"PROTECTION : matchs.txt est abime, {n} matchs lus, il en faut au moins {mini}. Rien n'est ecrit.\nVoir ce qui manque : python scripts/restaurer_matchs.py .\nLe remettre : python scripts/restaurer_matchs.py . --ecrire")
    def enregistrer(self):
        """Le moteur ajoute, il ne retire jamais. Toutes les lignes d'avant doivent encore etre la, dans le meme ordre
        (sauf l'heure d'un match reporte et un resultat corrige). Sinon rien n'est ecrit et l'atelier s'arrete en erreur."""
        n = self._totaux; fixes = lambda t: [l.rstrip() for l in t.split("\n") if l.strip() and not l.startswith(("date:", "resultat:"))]
        (m0, r0), (m1, r1), suite = n(self.avant), n(self.texte()), iter(fixes(self.texte()))
        if m1 < m0 or r1 < r0 or not all(l in suite for l in fixes(self.avant)):
            raise SystemExit(f"PROTECTION : des lignes disparaitraient (matchs {m0} -> {m1}, resultats {r0} -> {r1}). Rien n'est ecrit.")
        ecrire(self.chemin, self.texte(), self.nl)


# ------------------------------------------------------------------ scores finaux
def score_final(net, p):
    """Etat et score final d'un pari suivi, lus dans la source qui a servi a le choisir. Rien n'est devine."""
    ident = p["id"]
    if p["source"] == "espn":
        d = net.lire("espn", f"HOST/apis/site/v2/sports/{p['chemin']}/summary?event={ident}")
        if d is None: return {"etat": "panne"}
        try:
            c = d["header"]["competitions"][0]; st = c["status"]["type"]
            cs = {x["homeAway"]: x for x in c["competitors"]}
        except (KeyError, IndexError, TypeError):
            return {"etat": "inconnu"}
        nom = st.get("name") or ""
        if nom in A.ETATS_ESPN: return {"etat": "reporte", "detail": A.ETATS_ESPN[nom]}
        if not st.get("completed"): return {"etat": "pas_fini", "detail": st.get("shortDetail") or nom}
        try: hs, as_ = int(float(cs["home"]["score"])), int(float(cs["away"]["score"]))
        except (KeyError, TypeError, ValueError): return {"etat": "inconnu"}
        det = f"{nom} {st.get('shortDetail') or ''} {st.get('detail') or ''}"
        prol = bool(re.search(r"AET|PEN|OT\b|/SO|Shootout|Overtime|Extra", det, re.I))
        reg = None
        if prol and p["sport"] == "foot":
            try:
                lh, la = cs["home"].get("linescores") or [], cs["away"].get("linescores") or []
                if len(lh) >= 2 and len(la) >= 2: reg = (sum(int(float(x.get("displayValue", x.get("value")))) for x in lh[:2]), sum(int(float(x.get("displayValue", x.get("value")))) for x in la[:2]))
            except (TypeError, ValueError): reg = None
        return {"etat": "fini", "hs": hs, "as": as_, "prol": prol, "reg": reg, "detail": st.get("shortDetail") or ""}
    d = net.lire("s365", A.S365.format("game", f"gameId={ident[1:]}"))
    if d is None: return {"etat": "panne"}
    g = d.get("game") or {}
    txt = g.get("statusText") or ""
    if re.search(r"postp|cancel|abandon|suspend", txt, re.I): return {"etat": "reporte", "detail": txt}
    if g.get("statusGroup") != 4: return {"etat": "pas_fini", "detail": txt}
    try: hs, as_ = g["homeCompetitor"]["score"], g["awayCompetitor"]["score"]
    except KeyError: return {"etat": "inconnu"}
    if not isinstance(hs, (int, float)) or not isinstance(as_, (int, float)) or hs < 0 or as_ < 0: return {"etat": "inconnu", "detail": txt}
    prol = bool(re.search(r"OT|SO\b|Pen|ET\b|Extra|Overtime|Shoot", txt))
    reg = None
    if prol and p["sport"] == "foot":
        for s in g.get("stages") or []:
            if re.search(r"90|full ?time|regular", s.get("name") or "", re.I) and s.get("homeCompetitorScore", -1) >= 0:
                reg = (int(s["homeCompetitorScore"]), int(s["awayCompetitorScore"]))
    return {"etat": "fini", "hs": int(hs), "as": int(as_), "prol": prol, "reg": reg, "detail": txt}


def juger_pari(p, sc):
    """Verdict du pari exact. Renvoie (resultat ou None, score affiche (h, a), note). None = a valider a la main, rien n'est ecrit."""
    code, sp, hs, as_ = p["pari"], p["sport"], sc["hs"], sc["as"]
    if sp == "foot":
        if sc["prol"]:
            if sc["reg"]: hs, as_ = sc["reg"]
            elif min(hs, as_) == 0: hs, as_ = 0, 0                  # egalite a la fin du temps reglementaire et une equipe a 0 : c'etait 0-0
            elif code in ("1", "2"): return "perdu", None, "match nul à la fin du temps réglementaire"
            elif code in ("1X", "X2"): return "gagne", None, "match nul à la fin du temps réglementaire"
            else: return None, None, "prolongation : score à 90 minutes non fourni par la source"
        ok = A.verdict(code, hs, as_)
        return ("gagne" if ok else "perdu"), (hs, as_), ("score à la fin du temps réglementaire" if sc["prol"] else "")
    if hs == as_:                                                   # tirs au but non comptes par la source : vainqueur inconnu
        if code in ("1", "2"): return None, None, "égalité affichée par la source (tirs au but) : vainqueur à vérifier"
        tot = hs + as_ + (1 if sp == "hockey" else 0)
    else: tot = hs + as_
    if code in ("1", "2"): return ("gagne" if A.verdict(code, hs, as_) else "perdu"), (hs, as_), ("après prolongation" if sc["prol"] else "")
    L = p.get("ligne")
    if L is None: return None, None, "ligne du pari inconnue"
    if tot == L: return "rembourse", (hs, as_), "total égal à la ligne"
    return ("gagne" if (tot > L) == (code == "TOT+") else "perdu"), (hs, as_), ("après prolongation" if sc["prol"] else "")


def regler(site, suivi, net, now, journal):
    """Valide les paris termines. Modifie le site (resultat) et le suivi."""
    restants = []
    for p in suivi["paris"]:
        t = A.iso(p["utc"]); age_j = (now - t).total_seconds() / 86400
        if now < t + datetime.timedelta(minutes=DELAI_FIN_MIN[p["sport"]]): restants.append(p); continue
        f = site.trouver(p)
        if f is None:
            if age_j > ABANDON_JOURS: journal["clos"].append(dict(p, res="bloc introuvable"))
            else: p["note"] = "bloc introuvable sur le site"; restants.append(p)
            continue
        if f["res"]:
            journal["clos"].append(dict(p, res=f["res"], par="bot")); suivi["bilan"].append(resume_bilan(p, f["res"], None, "bot")); continue
        sc = score_final(net, p)
        if sc["etat"] == "reporte" and age_j >= 1:
            fr = f"Match {sc.get('detail') or 'reporté'} : le pari est annulé et remboursé par la plupart des bookmakers (vérifie les règles du tien)."
            en = "Match postponed or cancelled: the bet is void and refunded by most bookmakers (check your bookmaker's rules)."
            if site.poser_resultat(f, "rembourse", fr, en, AR_RES["rembourse"]):
                journal["resultats"].append(f"{p['match']} : match {sc.get('detail') or 'reporté'}, pari annulé (remboursé)"); suivi["bilan"].append(resume_bilan(p, "rembourse", None, "moteur")); continue
        if sc["etat"] != "fini":
            p["note"] = {"panne": "source injoignable", "pas_fini": "match pas encore terminé selon la source", "reporte": "match reporté : en attente", "inconnu": "score illisible"}[sc["etat"]]
            if age_j > ABANDON_JOURS: journal["clos"].append(dict(p, res="non validé : " + p["note"]))
            else: restants.append(p)
            continue
        res, aff, note = juger_pari(p, sc)
        if res is None:
            p["note"] = "à valider à la main : " + note
            if age_j > ABANDON_JOURS: journal["clos"].append(dict(p, res="non validé : " + note))
            else: restants.append(p)
            journal["a_la_main"].append(f"{p['match']} ({p['libelle']}) : {note}")
            continue
        h, a = aff if aff else (sc["hs"], sc["as"]); s = f"{h}-{a}"
        plus_fr = f" ({note})" if note else ""; plus_en = {"après prolongation": " (after overtime)", "score à la fin du temps réglementaire": " (regular time)", "total égal à la ligne": " (total equal to the line)"}.get(note, "")
        fin_fr = {"gagne": "Pronostic gagné ✅.", "perdu": "Pronostic perdu ❌.", "rembourse": "Pari remboursé."}[res]
        fin_en = {"gagne": "Prediction won ✅.", "perdu": "Prediction lost ❌.", "rembourse": "Bet refunded."}[res]
        fr = f"Score final : {p['e1']} {s} {p['e2']}{plus_fr}. {fin_fr}"
        en = f"Final score: {p['e1']} {s} {p['e2']}{plus_en}. {fin_en}"
        ar = f"النتيجة النهائية: {s}. {AR_RES[res]}"
        if site.poser_resultat(f, res, fr, en, ar):
            ico = {"foot": "⚽", "basket": "🏀", "hockey": "🏒"}[p["sport"]]
            journal["resultats"].append(f"{ico} {p['match']} {s} : {p['libelle']} → {res}{plus_fr}")
            suivi["bilan"].append(resume_bilan(p, res, s, "moteur"))
        else:
            p["note"] = "ligne bookmaker absente du bloc"; restants.append(p)
    suivi["paris"] = restants


def resume_bilan(p, res, score, par):
    return {"j": p["douala"][:10], "sp": p["sport"], "comp": p["comp"], "m": p["match"], "pari": p["pari"], "p": p.get("p"), "cote": p.get("cote"), "res": res, "sc": score, "par": par}


# ------------------------------------------------------------------ passage
def analyses_site(R, ancien, journee, etat):
    """Contenu de site-src/analyses.json. Une analyse deja publiee n'est remplacee que si son verdict change (moins de reconstructions du site)."""
    prec = {a["id"]: a for a in (ancien or {}).get("analyses", [])} if (ancien or {}).get("journee") == journee else {}
    for f in R["analyses"]:
        n = {"id": f["id"], "sp": f["sport"], "comp": f["comp"], "e1": f["e1"], "e2": f["e2"], "dh": f["douala"], "src": f["source"], "prio": f["prio"],
             "recoupe": bool(f.get("recoupe")), "ecart_min": (f.get("recoupe") or {}).get("ecart_min", 0), "maj": R["instant"]}
        n.update(f["faits"])
        if any(f.get("lg") or []): n["lg"] = f["lg"]
        o = prec.get(f["id"])
        cle = lambda x: ((x["marches"][0]["code"] if x.get("marches") else None), (x.get("raison") or {}).get("k"), x["dh"], bool(x.get("lg")))
        if o is None or cle(o) != cle(n): prec[f["id"]] = n
    for i, j in R.get("doubles") or []:                    # lecture 365scores d'un passage precedent, reconnue depuis comme le meme match qu'une lecture ESPN :
        if j in prec or j in etat["paris"]: prec.pop(i, None)   # elle ne reste pas a cote d'elle (retiree seulement si l'autre est bien affichee)
    for i in etat["paris"]: prec.pop(i, None)
    L = sorted(prec.values(), key=lambda a: (a["prio"], a["dh"], a["e1"]))[:MAX_ANALYSES_SITE]
    L.sort(key=lambda a: (a["dh"], a["e1"]))
    sports = {}
    for k, s in R["sports"].items():
        d = s["diagnostic"].split(" :")[0].split(":")[0].strip()
        code = {"PANNE DE SOURCE": "panne", "PANNE PARTIELLE": "panne_partielle", "AUCUNE RENCONTRE": "aucune_rencontre", "AUCUNE RENCONTRE À ÉTUDIER": "rien_a_etudier",
                "SÉLECTION": "selection", "AUCUNE SÉLECTION": "aucune_selection"}.get(d, "aucune_selection")
        if code in ("aucune_selection", "rien_a_etudier") and any(p["sport"] == k for p in etat["paris"].values()): code = "selection"
        sports[k] = {"diag": code, "trouves": s["trouves"], "reportes": len(s["reportes"]), "sources": s["lectures"]}
    paris = sorted(({"sp": p["sport"], "comp": p["comp"], "e1": p["e1"], "e2": p["e2"], "dh": p["douala"], "code": p["pari"], "ligne": p.get("ligne"), **({"lg": p["lg"]} if any(p.get("lg") or []) else {})} for p in etat["paris"].values()), key=lambda x: x["dh"])
    return {"journee": journee, "sports": sports, "analyses": L, "paris": paris}


def analyses_a_publier(ancien, contenu, site_modifie):
    """Chaque ecriture dans site-src fait reconstruire le site (quota Netlify). Le fichier des analyses n'est donc reecrit que si cela en vaut la peine :
    nouvelle journee, site deja modifie a ce passage (paris, resultats, horaires), panne apparue ou reparee, ou au moins 5 nouveaux matchs etudies."""
    if not ancien or ancien.get("journee") != contenu["journee"] or site_modifie: return True
    panne = lambda d: {k: (v or {}).get("diag") in ("panne", "panne_partielle") for k, v in (d.get("sports") or {}).items()}
    if panne(ancien) != panne(contenu): return True
    vus = {a["id"] for a in ancien.get("analyses") or []}
    return sum(1 for a in contenu["analyses"] if a["id"] not in vus) >= 5


def rapport(R, journal, suivi, nouveaux, changements, duree):
    noms = {"foot": "Football", "basket": "Basket", "hockey": "Hockey sur glace"}
    L = [f"# Analyse automatique — passage du {R['instant']} (heure de Douala)", "",
         f"Journée étudiée : du {R['journee'][0]} au {R['journee'][1]}. Prochaine annonce du bot : {R['annonce'][11:]}. Durée : {duree:.0f} s.", "",
         "| Sport | Matchs trouvés | Étudiés | Nouveaux paris | Analyses sans pari | Déjà sur le site | Diagnostic |", "|---|---|---|---|---|---|---|"]
    for k in ("foot", "basket", "hockey"):
        s = R["sports"][k]; L.append(f"| {noms[k]} | {s['trouves']} | {s['etudies']} | {s['paris']} | {s['analyses_sans_pari']} | {s['deja_sur_le_site']} | {s['diagnostic']} |")
    L += ["", f"Lectures : {R['lectures']['lues']} ; échecs : {R['lectures']['echecs'] or 'aucun'}.", "", "## Nouveaux paris publiés sur le site", ""]
    L += [f"- {p['douala']} · {p['match']} ({p['comp']}) : {p['libelle']} — {round(100 * p['p'])} %, cote {p['cote'] or 'non fournie par la source'}" for p in nouveaux] or ["Aucun à ce passage."]
    L += ["", "## Résultats validés à ce passage", ""] + ([f"- {x}" for x in journal["resultats"]] or ["Aucun."])
    if journal["a_la_main"]: L += ["", "## À valider à la main", ""] + [f"- {x}" for x in journal["a_la_main"]]
    if R["suivi"] or changements: L += ["", "## Suivi des paris déjà publiés", ""] + [f"- {x}" for x in R["suivi"] + changements]
    for k in ("foot", "basket", "hockey"):
        s = R["sports"][k]
        if s["reportes"]: L += ["", f"## {noms[k]} : matchs reportés ou annulés (écartés)", ""] + [f"- {x}" for x in s["reportes"][:15]]
    L += ["", "## Paris en attente de résultat", ""] + ([f"- {p['douala']} · {p['match']} : {p['libelle']}" + (f" — {p['note']}" if p.get("note") else "") for p in suivi["paris"]] or ["Aucun."])
    b = suivi["bilan"]; g = sum(1 for x in b if x["res"] == "gagne"); pe = sum(1 for x in b if x["res"] == "perdu")
    L += ["", f"Bilan des paris automatiques validés depuis la mise en service : {g} gagné(s), {pe} perdu(s) sur {len(b)}."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--depot", default="."); ap.add_argument("--essai", action="store_true"); ap.add_argument("--force", action="store_true")
    ap.add_argument("--instant"); ap.add_argument("--cache"); ap.add_argument("--hors-ligne", action="store_true"); ap.add_argument("--panne", action="append", default=[])
    a = ap.parse_args()
    t0 = datetime.datetime.now(UTC)
    now = datetime.datetime.strptime(a.instant, "%Y-%m-%d %H:%M").replace(tzinfo=DLA).astimezone(UTC) if a.instant else t0
    base = os.path.join(a.depot, "donnees", "analyse")
    fs = os.path.join(base, "suivi.json")
    suivi = lire(fs) or {"paris": [], "bilan": [], "dernier_passage": None}
    if suivi.get("dernier_passage") and not (a.force or a.essai or a.instant):
        ecart = (now - A.iso(suivi["dernier_passage"])).total_seconds() / 60
        if 0 <= ecart < PASSAGE_MIN_ECART_MIN:
            print(f"Passage déjà fait il y a {ecart:.0f} min : rien à refaire."); return 0
    os.environ.setdefault("CM_LIGUES", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ligues-espn.json"))
    net = A.Net(a.cache, a.panne, a.hors_ligne)
    site = Site(a.depot); site.controler()
    journal = {"resultats": [], "a_la_main": [], "clos": []}

    # 1. resultats des paris termines
    regler(site, suivi, net, now, journal)

    # 2 et 3. passage : suivi des paris a venir, puis nouveaux paris
    deb, _ = A.journee(now); jour = deb.astimezone(DLA).strftime("%Y-%m-%d")
    fe = os.path.join(base, jour, "etat.json")
    etat = lire(fe)
    R, etat = A.passage(now, net, etat, simulation=bool(a.instant), site=site)
    changements = []
    connus = {p["id"]: p for p in suivi["paris"]}
    for x in R.get("suivi_horaires", []):
        p = connus.get(x["id"]); f = p and site.trouver(p)
        if not f or f["res"]: continue
        if x["douala"][:10] == p["douala"][:10]:
            site.changer_heure(f, x["douala"]); changements.append(f"{p['match']} : heure corrigée sur le site, {p['douala'][11:]} → {x['douala'][11:]}.")
            p["douala"], p["utc"] = x["douala"], x["utc"]
            if p["id"] in etat["paris"]: etat["paris"][p["id"]].update({"douala": x["douala"], "utc": x["utc"]})
        else: changements.append(f"{p['match']} : le match change de jour ({x['douala']}). Le bloc n'est pas modifié ; pari à surveiller.")
    nouveaux = [p for p in R["paris"] if p["id"] in R["nouveaux"]]
    ligues = lire(os.path.join(a.depot, "site-src", "ligues-analyse.json"), {})
    ligues_avant = json.dumps(ligues, sort_keys=True)
    equipes = lire(os.path.join(a.depot, "site-src", "equipes-analyse.json"), {})      # logos des equipes des paris publies, ranges par match (le site les garde pour ses fiches)
    equipes_avant = json.dumps(equipes, sort_keys=True)
    for p, bloc in zip(R["paris"], R["blocs"]):
        if p["id"] not in R["nouveaux"]: continue
        site.ajouter(bloc)
        suivi["paris"].append(dict(etat["paris"][p["id"]], id=p["id"], journee=jour))
        if p["source"] == "espn" and p.get("slug_ligue") and p["sport"] == "foot": ligues.setdefault(p["comp"], "soccer/" + p["slug_ligue"])
        lg = (list(p.get("lg") or []) + [None, None])[:2]
        if p["source"] != "espn" and any(lg): equipes[f"{p['sport']}|{p['e1']}|{p['e2']}|{p['douala'][:10]}"] = lg     # par match et par jour : un club homonyme ne recoit jamais ce logo

    # 4. analyses sans pari conseille
    fa = os.path.join(a.depot, "site-src", "analyses.json")
    ancien = lire(fa)
    contenu = analyses_site(R, ancien, R["journee"], etat)
    sans_date = lambda d: json.dumps({k: v for k, v in (d or {}).items() if k != "maj"}, ensure_ascii=False, sort_keys=True)
    analyses_changees = sans_date(ancien) != sans_date(contenu) and analyses_a_publier(ancien, contenu, site.change())
    contenu["maj"] = R["instant"]

    duree = (datetime.datetime.now(UTC) - t0).total_seconds()
    txt = rapport(R, journal, suivi, nouveaux, changements, duree)
    resume = {"instant": R["instant"], "journee": jour, "nouveaux": len(nouveaux), "resultats": len(journal["resultats"]), "a_la_main": len(journal["a_la_main"]),
              "sports": {k: {x: s[x] for x in ("trouves", "etudies", "paris", "analyses_sans_pari", "deja_sur_le_site", "insuffisant", "indisponible", "diagnostic", "lectures")} for k, s in R["sports"].items()},
              "lectures": R["lectures"], "duree_s": round(duree), "site_modifie": False, "essai": a.essai}
    if a.essai:
        ecrire(os.path.join(base, "essai", "rapport.md"), txt)
        ecrire(os.path.join(base, "essai", "blocs.txt"), "\n---\n".join(b for p, b in zip(R["paris"], R["blocs"]) if p["id"] in R["nouveaux"]) + "\n")
        ecrire_json(os.path.join(base, "essai", "analyses.json"), contenu)
        ecrire_json(os.path.join(base, "essai", "resume.json"), resume)
        print(txt); return 0
    site_modifie = site.change()
    if site_modifie: site.enregistrer()
    if analyses_changees: ecrire_json(fa, contenu, indent=None)
    if json.dumps(ligues, sort_keys=True) != ligues_avant: ecrire_json(os.path.join(a.depot, "site-src", "ligues-analyse.json"), ligues)
    if json.dumps(equipes, sort_keys=True) != equipes_avant: ecrire_json(os.path.join(a.depot, "site-src", "equipes-analyse.json"), equipes)
    suivi["dernier_passage"] = now.strftime("%Y-%m-%dT%H:%MZ"); suivi["bilan"] = suivi["bilan"][-600:]
    ecrire_json(fs, suivi); ecrire_json(fe, etat)
    ecrire(os.path.join(base, "dernier-rapport.md"), txt)
    resume["site_modifie"] = site_modifie or analyses_changees
    with open(os.path.join(base, "journal.jsonl"), "a", encoding="utf-8", newline="\n") as h: h.write(json.dumps(resume, ensure_ascii=False) + "\n")
    msg = f"Analyse automatique {R['instant'][8:10]}/{R['instant'][5:7]} {R['instant'][11:]} : " + ", ".join(f"{sum(1 for p in nouveaux if p['sport'] == k)} {k}" for k in ("foot", "basket", "hockey")) + f" ; {len(journal['resultats'])} résultat(s)"
    ecrire(os.path.join(base, "message-commit.txt"), msg + "\n")
    print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
