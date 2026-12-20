# Police des titres (Bricolage Grotesque, licence OFL)
`BricolageGrotesque-titres.woff2` (13,5 Ko) = la police Google « Bricolage Grotesque » (graisses 700 et 800) reduite aux
caracteres latins utilises par le site (ASCII, accents, guillemets, euro, fleche), sans crenage (kerning) pour rester legere.
Le build l'integre en base64 dans le <head> de chaque page : aucune requete de police, donc affichage plus rapide.
Le texte courant utilise la police systeme du telephone (Roboto sur Android, San Francisco sur iPhone) : zero telechargement.
Pour la regenerer : voir les commandes fontTools dans tests/LISEZMOI.md (section « Polices »).
