# -*- coding: utf-8 -*-
"""Retrouve les pronostics apres une perte (phase 1, 25/12/2026).

  python scripts/restaurer_matchs.py .             montre ce qui manque, n'ecrit rien
  python scripts/restaurer_matchs.py . --ecrire    remet matchs.txt en etat dans le dossier de travail (sans commit ni push)

Pour chaque match, l'outil reprend son bloc le plus recent dans tout l'historique Git, sauf si ce bloc a perdu son resultat ou s'il a
ete coupe : il reprend alors le precedent. Les matchs et les resultats ajoutes depuis la perte sont gardes. Un match qui existe deja a
quelques jours pres (sans doute reporte), ou le meme jour avec une equipe en commun (sans doute un nom corrige), n'est pas remis : il est
signale. Un retrait declare dans site-src/baisse-acceptee.json n'est pas remis non plus."""
import datetime, json, os, re, subprocess, sys, unicodedata

FICHIER = "site-src/matchs.txt"


def git(depot, *a):
    r = subprocess.run(["git", "-C", depot, *a], capture_output=True)
    if r.returncode: raise SystemExit("git : " + r.stderr.decode("utf-8", "replace").strip()[:200])
    return r.stdout.decode("utf-8", "replace")


def blocs(t): return re.split(r"\n[ \t]*---[ \t]*\n", t.replace("\r\n", "\n"))          # memes separateurs que la fabrication


def champ(b, k):
    m = re.search(rf"^\s*{k}\s*:[ \t]*(.+)$", b, re.M | re.I); return m.group(1).strip() if m else ""


def cle(b):                                          # un match = son jour et ses deux equipes ; None = commentaire ou bloc sans match
    c = (champ(b, "date")[:10], champ(b, "equipe1"), champ(b, "equipe2"))
    try: datetime.date.fromisoformat(c[0]); return c if all(c) else None
    except ValueError: return None                   # date mal ecrite : la fabrication ignore aussi ce bloc


def choisir(neuf, vieux):                            # le bloc le plus recent, sauf s'il est coupe ou s'il a perdu son resultat
    rn, rv = champ(neuf, "resultat"), champ(vieux, "resultat")
    pn, coupe = champ(neuf, "pronostic"), vieux != neuf and vieux.startswith(neuf.rstrip("\n"))
    if coupe or len(vieux) > 1.25 * len(neuf) and pn in ("", champ(vieux, "pronostic")) and not (rn and rv and rn != rv):
        return vieux if rv or not rn else re.sub(r"^(bookmaker:.*)$", lambda m: m.group(1) + "\nresultat: " + rn, vieux, count=1, flags=re.M)
    return vieux if rv and not rn and pn in ("", champ(vieux, "pronostic")) else neuf      # un pari corrige ne redevient jamais l'ancien


def nom(k):                                          # equipe1-equipe2, ecrit comme dans site-src/garde_donnees.py
    return "-".join(re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()).strip("-") for x in k[1:])


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # un nom turc ou arabe ne doit pas arreter l'outil sous Windows
    ecrire, depot = "--ecrire" in sys.argv[2:], git(sys.argv[1], "rev-parse", "--show-toplevel").strip()
    if git(depot, "rev-parse", "--is-shallow-repository").strip() == "true":
        raise SystemExit("Copie allegee du depot : l'historique est incomplet. Faire d'abord git fetch --unshallow, puis relancer.")
    chemin = os.path.join(depot, FICHIER)
    actuel = open(chemin, "rb").read().decode("utf-8", "replace") if os.path.exists(chemin) else ""
    V = [("actuel", actuel)]                         # du plus recent au plus ancien
    for h in git(depot, "log", "--full-history", "--format=%H", "--", FICHIER).split():
        try: V.append((h[:7], git(depot, "show", f"{h}:{FICHIER}")))
        except SystemExit: continue                  # version ou le fichier etait supprime
    bon, K = {}, []                                  # bon : le bloc retenu pour chaque match ; K : les matchs de chaque version
    for _, t in V:
        K.append(set())
        for b in blocs(t):
            k = cle(b)
            if k and "\ufffd" not in b: K[-1].add(k); bon[k] = choisir(bon[k], b) if k in bon else b
    if not bon: raise SystemExit("Aucun match dans l'historique.")
    jour = lambda k: datetime.date.fromisoformat(k[0])
    delai = lambda k: 15 if champ(bon[k], "resultat").lower() in ("gagne", "perdu") else 120      # un match non joue peut etre reporte de loin
    proche = lambda k, L: [x for x in L if x != k and (x[1:] == k[1:] and abs((jour(x) - jour(k)).days) <= delai(k) or x[0] == k[0] and set(x[1:]) & set(k[1:]))]
    try: R = json.load(open(os.path.join(depot, "site-src", "baisse-acceptee.json"), encoding="utf-8-sig"))["retires"]; voulus = {R} if isinstance(R, str) else set(R)
    except (OSError, ValueError, KeyError, TypeError): voulus = set()
    garde = lambda k: k not in K[0] and nom(k) in voulus             # retrait declare par Marc : ne pas remettre
    i = max(range(len(V)), key=lambda i: (len(K[i]), -i))           # la version la plus complete donne l'ordre du fichier
    A, faits, doute = [], set(), []
    for b in blocs(V[i][1]):
        k = cle(b)
        if k in faits or k and garde(k): continue    # bloc en double, ou retrait voulu
        if k and k not in K[0] and proche(k, K[0] - K[i]): doute.append((k, proche(k, K[0])[0])); continue    # reporte depuis : la date actuelle gagne
        x = bon.get(k, b); A.append(b if x.strip() == b.strip() else x.strip("\n"))
        if k: faits.add(k)
    for k in [k for k in bon if k not in faits and k not in {d[0] for d in doute}][::-1]:
        if garde(k): continue
        elif k not in K[0] and proche(k, faits): doute.append((k, proche(k, faits)[0]))
        else: A.append(bon[k].strip("\n")); faits.add(k)
    A[-1] = A[-1].rstrip("\n"); sortie = "\n---\n".join(A) + "\n"
    paris, ici = {}, {}
    for b in blocs(actuel): ici[cle(b)] = b; paris.setdefault(cle(b), set()).add(champ(b, "pronostic"))
    vu = lambda k: next(V[j][0] for j in range(len(V)) if k in K[j])      # derniere version qui avait ce match
    rendus = sorted(k for k in faits if k not in K[0])
    resultats = [k for k in K[0] if champ(bon[k], "resultat") and not champ(ici[k], "resultat")]
    print(f"fichier actuel : {len(K[0])} matchs | historique : {len(V) - 1} versions, la plus complete a {len(K[i])} matchs ({V[i][0]})")
    print(f"matchs retrouves : {len(rendus)} | resultats retrouves : {len(resultats)}")
    for k in rendus: print("   ", *k, "| encore present dans", vu(k))
    for k in resultats: print("    resultat remis :", *k, "|", champ(bon[k], "resultat"))
    for k in sorted(k for k in bon if garde(k)): print("    retrait declare, non remis :", *k)
    garder = {b.strip() for b in A}
    for b in blocs(actuel):
        if b.strip() and (not cle(b) or "\ufffd" in b) and b.strip() not in garder: print("A VERIFIER, bloc du fichier actuel non repris :", " / ".join(b.split("\n"))[:160])
    for k, x in doute: print(f"A VERIFIER, non remis : {k[1]} - {k[2]} du {k[0]} (il existe {x[1]} - {x[2]} le {x[0]} : match reporte ou nom corrige ?)")
    for k in sorted(K[0]):
        if len(bon[k]) > 1.25 * len(ici[k]): print(f"A VERIFIER, texte plus long repris : {k[1]} - {k[2]} du {k[0]}")
    for k in paris:
        if k and len(paris[k]) > 1: print(f"A VERIFIER, un seul pari garde : {k[1]} - {k[2]} du {k[0]} ({len(paris[k])} paris differents dans le fichier actuel)")
    print(f"fichier remis en etat : {len(faits)} matchs")
    if ecrire:
        os.makedirs(os.path.dirname(chemin), exist_ok=True)
        with open(chemin, "w", encoding="utf-8", newline="\n") as f: f.write(sortie)
        print("ecrit dans le dossier de travail ; a relire (git diff), puis a publier par le circuit habituel")
    else: print("rien n'est ecrit (ajouter --ecrire)")


if __name__ == "__main__": main()
