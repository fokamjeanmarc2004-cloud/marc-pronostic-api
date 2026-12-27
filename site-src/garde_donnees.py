# -*- coding: utf-8 -*-
"""Garde des pronostics (phase 1, 25/12/2026) : la fabrication du site s'arrete si un match, un resultat ou les textes ont disparu.

- Netlify garde alors en ligne la derniere version reussie : le site reste juste au lieu d'etre vide.
- Deux reperes : la fiche enregistree dans le depot (site/temoin.json du dernier commit : une fabrication d'essai non publiee ne compte
  pas ; si elle manque, le plancher ecrit ici) et la fiche de la version en ligne. Une panne de reseau n'arrete jamais la fabrication.
- La fiche garde la liste des affiches : une perte se voit meme si d'autres matchs ont ete ajoutes depuis. Aucune affiche n'a disparu
  dans les versions du 21/10 au 25/12/2026 : la tolerance est donc nulle. Un match reporte garde son affiche.
- Retrait voulu (un doublon, un nom d'equipe corrige) : le message d'arret donne la ligne a copier dans baisse-acceptee.json, a cote de
  ce fichier. Elle vaut pour toute fiche fabriquee avant sa date de fin ; les fiches suivantes ne connaissent plus ces matchs.
"""
import datetime, json, os, subprocess, urllib.request
from collections import Counter

ICI = os.path.dirname(os.path.abspath(__file__))
TEMOIN_URL = "https://cousinmarc-pronostic.com/temoin.json"
TEMOIN_DEPOT = os.path.join(ICI, "site", "temoin.json")
PLANCHER = {"matchs": 438, "resultats": 432}      # verifie le 25/12/2026


def aujourdhui():                                 # heure du Cameroun (UTC+1)
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1)).date()


def compter(matchs):
    return {"matchs": len(matchs), "resultats": sum(1 for m in matchs if m.get("resultat"))}


def poids(matchs):                                # nombre de caracteres des textes
    return sum(len(m.get(k) or "") for m in matchs for k in ("pronostic", "analyse", "analyse_en", "analyse_ar"))


def affiches(matchs):                             # les deux equipes, sans le jour ; « + » = resultat connu
    return sorted(m["slug"][10:-11] + ("+" if m.get("resultat") else "") for m in matchs)


def fiche(d):                                     # une fiche utilisable, ou None
    bonne = isinstance(d, dict) and all(isinstance(d.get(k), int) for k in ("matchs", "resultats")) and isinstance(d.get("affiches", []), list)
    return d if bonne and all(isinstance(x, str) for x in d.get("affiches", [])) else None


def lire_temoin(url=None):
    """Fiche de la version en ligne, ou None si elle n'existe pas encore ou si le site ne repond pas."""
    try:
        q = urllib.request.Request(url or os.environ.get("CM_TEMOIN") or TEMOIN_URL, headers={"User-Agent": "cousinmarc-garde", "Cache-Control": "no-cache"})
        with urllib.request.urlopen(q, timeout=8) as r: return fiche(json.load(r))
    except Exception as e:
        print("  garde : fiche en ligne non lue,", type(e).__name__); return None


def lire_depot():
    """Fiche du dernier commit ; le fichier du dossier seulement si Git ne la donne pas. None si elle n'existe pas."""
    try:
        r = subprocess.run(["git", "-C", ICI, "show", "HEAD:./site/temoin.json"], capture_output=True)
        if r.returncode == 0: return fiche(json.loads(r.stdout))
        if subprocess.run(["git", "-C", ICI, "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode == 0: return None   # aucune fiche publiee : celle du dossier vient d'un essai
    except (OSError, ValueError): pass
    try: return fiche(json.load(open(TEMOIN_DEPOT, encoding="utf-8")))
    except (OSError, ValueError): return None


def lire_accord():
    """{"retires": ["venezia-bologna"], "jusquau": "2027-01-02"} : seuls les matchs nommes peuvent manquer, 31 jours au plus."""
    try:
        d = json.load(open(os.path.join(ICI, "baisse-acceptee.json"), encoding="utf-8-sig")); fin = datetime.date.fromisoformat(d["jusquau"])
        if (fin - aujourdhui()).days > 31: raise ValueError("date a plus de 31 jours")
        return Counter(map(str, [d["retires"]] if isinstance(d["retires"], str) else d["retires"])), fin.isoformat()
    except FileNotFoundError: pass
    except (OSError, ValueError, KeyError, TypeError) as e: print("  garde : baisse-acceptee.json ignore :", type(e).__name__, e)
    return Counter(), ""


def problemes(matchs, temoin=None, accord=(Counter(), ""), depot=None):
    """Ce que les fiches connaissent et que le fichier n'a plus : (lignes a afficher, tous les absents). Des ajouts ne cachent pas une perte."""
    n, ici, texte, lignes, absents = compter(matchs), affiches(matchs), poids(matchs), [], Counter()
    nus = lambda L: Counter(x.rstrip("+") for x in L)
    finis = lambda L: Counter(x[:-1] for x in L if x.endswith("+"))
    for nom, r in (("derniere version enregistree", depot) if depot else ("plancher", PLANCHER), ("site en ligne", temoin or {})):
        retires = accord[0] if str(r.get("jour") or "") <= accord[1] else Counter(); m = nus(r.get("affiches") or []) - nus(ici)
        if r.get("affiches"):
            res = finis(r["affiches"]) - finis(ici) - m; absents |= m | res
            for quoi, c in (("match(s)", m - retires), ("resultat(s)", res - retires)):
                if c: lignes.append(f"{sum(c.values())} {quoi} disparu(s) ({nom}) : " + ", ".join(sorted(c)[:12]) + (" ..." if len(c) > 12 else ""))
        else:
            lignes += [f"{n[k]} {k} au lieu d'au moins {r[k] - sum(retires.values())} ({nom})" for k in n if r and n[k] < r[k] - sum(retires.values())]
        if isinstance(r.get("textes"), int) and texte < .97 * r["textes"] - 4000 * sum((m & retires).values()):      # analyses effacees ; un match retire expres en emporte 4000 caracteres au plus
            absents["textes"] = 1
            if not retires["textes"]: lignes.append(f"textes des pronostics : {texte} caracteres au lieu de {r['textes']} ({nom})")
    return lignes, absents


def arreter(lignes, absents, declares=Counter()):
    voulu = json.dumps({"retires": sorted(absents.elements()), "jusquau": (aujourdhui() + datetime.timedelta(days=7)).isoformat()})
    raise SystemExit("\n".join(["", "=" * 70, "ARRET DE LA FABRICATION : des pronostics ont disparu. Ne rien publier.", *("  - " + l for l in lignes),
                                "Le site en ligne n'est pas modifie.",
                                "1. Copie en retard ? git pull, puis relancer.",
                                "2. Toujours bloque ? Depuis la racine du depot, voir ce qui manque (rien n'est ecrit) : python scripts/restaurer_matchs.py .",
                                "   puis le remettre : python scripts/restaurer_matchs.py . --ecrire",
                                "3. Nom d'equipe corrige ou retrait voulu par Marc ? Ne pas utiliser --ecrire. Declarer les noms dans site-src/baisse-acceptee.json"
                                + (" : " + voulu if absents and len(absents - declares) <= 5 else " (voir le debut de site-src/garde_donnees.py)."),
                                "Tache automatique : ne jamais ecrire ce fichier. Remettre ce qu'on vient de changer ou de retirer, puis relancer.",
                                "Si l'arret revient, ne rien publier. Dans tous les cas, recopier ce message dans le compte rendu.", "=" * 70]))


def verifier(matchs):
    """A appeler juste apres la lecture de matchs.txt, avant d'ecrire la moindre page."""
    n, temoin, accord = compter(matchs), lire_temoin(), lire_accord()
    depot = lire_depot(); lignes, absents = problemes(matchs, temoin, accord, depot)
    try: brut = open(os.path.join(ICI, "matchs.txt"), encoding="utf-8").read()
    except OSError: brut = ""
    if "\n<<<<<<< " in brut or "\n>>>>>>> " in brut: lignes.append("marques de conflit Git dans matchs.txt : ne pas les effacer a la main, un match se perdrait. Reprendre la version d'avant, puis remettre chaque bloc en entier")
    if lignes: arreter(lignes, absents, accord[0])
    if not depot: print(f"  garde : aucune fiche dans Git, seuls le plancher ({PLANCHER['matchs']} et {PLANCHER['resultats']}) et le site en ligne protegent")
    print(f"  garde : {n['matchs']} matchs, {n['resultats']} resultats" + (f" (en ligne : {temoin['matchs']} et {temoin['resultats']})" if temoin else " (fiche en ligne absente)"))


def terminer(dossier, matchs, pages):
    """A appeler tout a la fin : ecrit la fiche de cette fabrication. Moins de pages : un avertissement seulement (un menage peut etre voulu)."""
    avant = (lire_depot() or {}).get("pages")
    if isinstance(avant, int) and pages < 0.97 * avant: print(f"  ATTENTION : {pages} pages fabriquees au lieu de {avant} la derniere fois")
    d = dict(compter(matchs), pages=pages, jour=aujourdhui().isoformat(), textes=poids(matchs), affiches=affiches(matchs))
    with open(os.path.join(dossier, "temoin.json"), "w", encoding="utf-8", newline="\n") as h: json.dump(d, h)
    print(f"  garde : fiche ecrite, {d['matchs']} matchs, {d['resultats']} resultats, {pages} pages")
