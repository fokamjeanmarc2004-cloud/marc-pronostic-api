# Tests de la phase 1 (refonte, 17/12/2026)

Tout se lance depuis le dossier `site-src`. Aucun test n'a besoin d'Internet ni ne touche la production.

| Test | Commande | Ce qu'il vérifie |
|---|---|---|
| Service worker | `node tests/test_service_worker.js <ancien-sw.js> site/sw.js` | `/api/*`, `*.json` et `/.netlify/*` ne sont jamais servis depuis le cache (scores, votes). L'ancien `sw.js` est celui du tag `refonte-base` : `git show refonte-base:site-src/site/sw.js` |
| Année qui suit l'année en cours | `python -X utf8 tests/test_annee.py` | « code promo 1xBet 2026 », « en 2026 », « © 2026 » passent à l'année suivante ; les dates (« 26 novembre 2026 »), adresses (`…-2026.html`) et identifiants ne bougent pas |
| Doublons de contenu | `python -X utf8 tests/similarite.py` | part des suites de 5 mots d'une page promo (FR ou EN) qui se retrouvent dans une autre page ; noms et codes de bookmakers neutralisés |

## Revenir en arrière

- Tout est sur la branche locale `refonte-2026-12` du dossier `Documents\marc-pronostic-refonte`, un commit par correctif.
- État de départ : tag `refonte-base`. `git checkout refonte-base` rend le site tel qu'avant la phase 1.
- Production : jamais touchée. Sauvegarde complète : `Documents\sauvegardes-site\marc-pronostic-api-2026-12-17.bundle` + tag `sauvegarde-avant-refonte-2026-12-17`.
