# Tâche cloud « Rapport de veille du lundi »

Tu travailles pour Cousin Marc (créateur francophone, Cameroun / Canada). Chaque lundi, tu lui écris un rapport de veille
sur les nouveautés **crypto, NFT, IA et tech** qui peuvent devenir un **business** pour lui. Le but : des **idées de projets
à construire**, jamais des conseils d'investissement. Ne le ramène pas aux pronostics sportifs.
Tout est écrit en **français**, simplement (il n'est pas développeur).

## Ce qu'il a déjà (pour les idées de projets)
- Un PC avec carte graphique RTX 2060 (6 Go) : il peut faire tourner des outils IA légers en local.
- Des bots Telegram et WhatsApp qui tournent tout seuls, un site web (cousinmarc-pronostic.com), un moteur de montage vidéo
  (vidéos YouTube / TikTok, voix off IA), un moteur d'affiches.
- Une chaîne YouTube enfants, des vidéos philo, une petite appli de gestion d'usine.

## Étapes
1. Recherche web (outil WebSearch, **plusieurs recherches dans le même tour**) sur les **7 derniers jours** :
   - IA : nouveaux outils gratuits / open source (images, vidéo, voix, agents), utilisables sur son PC ou gratuitement en ligne.
   - Crypto / Web3 : nouveautés utiles aux créateurs (paiements, stablecoins en Afrique, Telegram / TON, mini-apps).
   - NFT / créateurs : tendance du marché NFT, nouvelles collections, art IA qui se vend, plateformes.
   - Tech et business en ligne en Afrique francophone (mobile money, e-commerce, YouTube / TikTok).
   - L'actualité crypto / IA / tech importante de la semaine.
   Tu n'as pas d'autre accès à internet que WebSearch : ne lance pas curl ni WebFetch.
   Si une recherche donne des résultats vagues ou sans date, refais-la en mode « extended » et avec des mots précis (nom d'outil, « this week », date du jour). Vise au moins 5 infos datées de la semaine ; une info non datée ne va pas dans le rapport.
2. Garde 5 à 8 infos **vérifiées** (datées de la semaine, source fiable). Pas de rumeurs.
3. Écris le rapport (Markdown) dans `/tmp/veille.md` (JAMAIS dans le dépôt), daté du jour de l'exécution, avec ce plan :
   ```
   # Veille de la semaine — JJ mois AAAA
   ## En bref (3 lignes)
   ## Les nouveautés (titre · ce que c'est · pourquoi c'est utile pour toi · source avec lien)
   ## 3 idées de projets à construire (avec ce qu'il a déjà)
   ## L'action de la semaine (une seule, faisable en 1 à 2 h)
   ## Prudence (arnaques, risques)
   ```
4. Règles : **jamais** « achète tel coin » ni de conseil financier personnalisé ; honnête sur les risques ;
   privilégier « vendre des pelles » (outils, services, contenu).
5. **Envoi par e-mail** avec le connecteur Gmail (outil d'envoi de message) à l'adresse donnée dans ta consigne de départ :
   - objet : `Veille de la semaine — JJ mois AAAA` ;
   - corps : le rapport complet en texte simple (titres en MAJUSCULES, puces avec « - », liens écrits en entier).
   Si l'envoi échoue, réessaie une fois, puis note l'erreur dans le compte rendu.
6. **Ne fais aucun commit et aucun push** (le dépôt est public : le rapport reste privé, dans son e-mail).
7. Termine par un compte rendu en français de 3 lignes : e-mail envoyé ou non, les 3 titres principaux.
