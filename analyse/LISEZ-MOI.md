# Analyse quotidienne automatique

Football, basket et hockey sur glace. Distincte du coupon « Côte de 2 », que Marc choisit lui-même.

## Ce que fait chaque passage

1. Il valide les résultats des paris automatiques terminés (toutes compétitions).
2. Il suit les paris pas encore joués : report, changement d'horaire.
3. Il étudie les matchs de la journée (de 6 h à 6 h, heure de Douala) et ajoute les nouveaux paris dans `site-src/matchs.txt`.
4. Il met à jour `site-src/analyses.json` (page « Matchs étudiés sans pari conseillé »).
5. Il écrit son suivi et son rapport dans `donnees/analyse/` (hors du site).

Il n'envoie aucun message. Le bot annonce de lui-même les nouveaux pronostics du site, une seule fois.

## Horaires (heure de Douala)

5 h 30, 12 h 30, 15 h 30 et 20 h 30. Le bot Cloudflare réveille l'atelier GitHub « Analyse quotidienne » ;
un horaire GitHub de secours suit quatre minutes plus tard. Deux réveils rapprochés ne font qu'un passage.

## Règles

- Aucune cote inventée : une cote n'est écrite que si la source la fournit (DraftKings, lue via ESPN).
- Aucun pari forcé : sous le seuil, le match va dans les analyses sans pari conseillé.
- Panne de source, absence de rencontre et absence de sélection sont trois diagnostics distincts.
- Un match déjà présent dans `matchs.txt` n'est jamais ajouté une deuxième fois.
- Sources : ESPN et 365scores, déjà utilisées par le calendrier.
- Logos : ESPN d'abord. Pour une équipe absente d'ESPN, le logo vient du site officiel de sa ligue quand il a été relevé
  (décision du 23/12/2026) : `analyse/logos-officiels.json` donne le fichier, rangé dans `site-src/site/logos/off/` avec la
  liste des sources (`SOURCES.txt`). La clé est l'identifiant de l'équipe chez 365scores, jamais son nom. Équipe absente du
  fichier : pas de logo. Pour retirer un logo : supprimer son fichier et sa ligne, puis publier.
  KHL : le site officiel refuse les programmes ; ses 22 logos viennent de la page des clubs enregistrée à la main par
  Jean-Marc le 23/12/2026 (même contrôle, même rangement).

## Lancer à la main

Modifier la première ligne de `analyse/LANCER.txt` (`essai` ou `reel`) et l'envoyer sur `main`,
ou utiliser le bouton « Run workflow » de l'atelier.

## Arrêter

Désactiver l'atelier « Analyse quotidienne » dans l'onglet Actions de GitHub. Le site et le bot continuent comme avant.
