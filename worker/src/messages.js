// Fichier genere automatiquement a partir des textes valides (promo.py / telegram_coupons.py).
// Pour modifier un texte : change-le ici, entre les guillemets.
export const RESP = "\n\n🔞 18+ · Joue de façon responsable.";
export const FOOTER = "\n\n🔞 18+ · Joue de façon responsable.";
export const HELP = "📸 Envoie la photo du coupon avec une légende :\n• cote2 → Côte de 2 (+ accueil)\n• tpi 1xbet 25/12 → Pair/Impair 1xBet (25/12 = jour des matchs)\n• tpi melbet 25/12 → Pair/Impair Melbet\n• tpi 1xbet effacer → retire ce coupon du site (pareil pour melbet)\n• resultat → page Résultats\n• vip → galerie VIP du site (2e ligne : match · cote · gain)\n• vip canal → galerie VIP + publication dans le canal\n\n⚽ Résultat d'un match (message texte, sans photo) :\nscore Roma Real 2-1 gagné\n(gagné, perdu ou remboursé ; une ligne par match)\n\n🎟️ Code de réservation du jour (message texte) :\ncode 1xbet ABC123\n(une ligne par bookmaker : code melbet XYZ789 ; « code effacer » pour l'enlever)\nIl s'affiche sur le site sous la Côte de 2, seulement aujourd'hui.\n\nTu peux écrire ton commentaire sur les lignes suivantes : il sera ajouté au message du canal.\nAjoute « site » après le mot-clé (ex : cote2 site) pour publier seulement sur le site.\nAjoute « canal » après le mot-clé (ex : cote2 canal) pour publier seulement dans le canal.\nLégende « canal » seule : n'importe quelle photo, dans le canal seulement.\n\nLe site et le canal sont mis à jour en 5 à 15 minutes.";
export const COUPON_DU_JOUR = "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/cote2.jpg";
export const TARGETS = [
 {
  "pattern": "^(cote|côte)\\s*(de\\s*)?2$|^c2$",
  "file": "cote2.jpg",
  "label": "Côte de 2 + coupon du jour de l'accueil",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n⚽ COUPON CÔTE DE 2 DU JOUR\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n👉 Détails : https://cousinmarc-pronostic.com/cote-de-2.html\n\n🎯 1XBET — Code promo : FFN\n\n🌐 https://tinyurl.com/3vptk7a4\n📲 https://tinyurl.com/7vucc2fu\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "pattern": "^tpi\\s*1\\s*x\\s*bet$|^tpi\\s*1xbet$|^pair\\s*impair\\s*1xbet$",
  "file": "tpi-1xbet.jpg",
  "label": "Total Pair/Impair · 1xBet",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎲 TOTAL PAIR / IMPAIR DU {jour}\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n👉 Le pari expliqué : https://cousinmarc-pronostic.com/total-pair-impair.html\n\n🎯 1XBET — Code promo : FFN\n\n🌐 https://tinyurl.com/3vptk7a4\n📲 https://tinyurl.com/7vucc2fu\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "pattern": "^tpi\\s*melbet$|^pair\\s*impair\\s*melbet$",
  "file": "tpi-melbet.jpg",
  "label": "Total Pair/Impair · Melbet",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎲 TOTAL PAIR / IMPAIR DU {jour}\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n👉 Le pari expliqué : https://cousinmarc-pronostic.com/total-pair-impair.html\n\n🎯 MELBET — Code promo : FFN\n\n🌐 https://tinyurl.com/48f3ukrb\n📲 https://tinyurl.com/4nsmfukc\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "pattern": "^(resultat|résultat|resultats|résultats)$",
  "file": "result-photo.jpg",
  "label": "Résultats",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🏆 ENCORE UN COUPON GAGNANT !\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n✅ Bravo à tous ceux qui ont suivi\n\n📊 Tous les résultats : https://cousinmarc-pronostic.com/resultats.html\n🎯 Pas encore de compte ? Code promo FFN : https://cousinmarc-pronostic.com\n\nLes gains passés ne garantissent pas les gains futurs.\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 }
];
export const PROMOS = [
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-inscris-toi.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🔔 INSCRIS-TOI MAINTENANT\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 1XBET — Code promo : FFN\n\n🌐 https://tinyurl.com/3vptk7a4\n📲 https://tinyurl.com/7vucc2fu\n\n\n🎯 PARIPESA — Code promo : FFN\n\n🌐 https://paripesa.bet/flex4\n📲 https://paripesa.bet/cousinmarc\n\n\n🎯 MELBET — Code promo : FFN\n\n🌐 https://tinyurl.com/48f3ukrb\n📲 https://tinyurl.com/4nsmfukc\n\n🎯 WINWIN — Code promo : FFN\n\n🌐 https://slim.link/FFN\n📲 https://slim.link/FFN_APK\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🌐 = site · 📲 = application"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-tous-les-codes.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n📊 MES RÉSULTATS, GAGNÉS OU PERDUS\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nJe ne cache rien : chaque pronostic du site affiche son résultat après le match ✅ ❌\n\n👉 https://cousinmarc-pronostic.com/resultats.html\n\n🎯 Joue mes pronostics sur 1xBet, Melbet, Paripesa ou WinWin avec le code promo FFN\n👉 Tous les liens : https://cousinmarc-pronostic.com\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-1xbet.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🔥 PAS ENCORE DE COMPTE 1XBET ?\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 1XBET — Code promo : FFN\n🎁 300% sur ton 1er dépôt (jusqu'à 300 000 FCFA)\n\n🌐 https://tinyurl.com/3vptk7a4\n📲 https://tinyurl.com/7vucc2fu\n📲 Dépôt et retrait par Mobile Money\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🌐 = site · 📲 = application"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-quel-bookmaker.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🤔 QUEL BOOKMAKER CHOISIR ?\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nDonne ton pays et ton moyen de paiement\n(Orange Money, MTN, Wave, crypto…)\net je te donne ton TOP 3 avec le bon code promo 👇\n\n🧭 https://cousinmarc-pronostic.com/quel-bookmaker-choisir.html\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-melbet.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🟡 MELBET : TON BONUS T'ATTEND\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 MELBET — Code promo : FFN\n🎁 300% sur ton 1er dépôt (jusqu'à 300 000 FCFA)\n\n🌐 https://tinyurl.com/48f3ukrb\n📲 https://tinyurl.com/4nsmfukc\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🌐 = site · 📲 = application"
 },
 {
  "image": "COUPON_DU_JOUR",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n⚽ COUPON CÔTE DE 2 DU JOUR\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nUn coupon court pour viser une cote autour de 2.\nGratuit, sur le site et ici sur le canal 👇\n\n👉 https://cousinmarc-pronostic.com/cote-de-2.html\n\nPas encore de compte ?\n\n🎯 1XBET — Code promo : FFN\n\n🌐 https://tinyurl.com/3vptk7a4\n📲 https://tinyurl.com/7vucc2fu\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🌐 = site · 📲 = application"
 },
 {
  "image": "https://cousinmarc-pronostic.com/affiche-1win.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🚀 1WIN : JUSQU'À 500% DE BONUS\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 1WIN — Code promo : ESS22\n🎁 jusqu'à 500% sur tes 4 premiers dépôts\n\n🌐 https://1win.com/\n\n⚠️ Pour 1win, le code est ESS22 (pas FFN)\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 ESS22 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🌐 = site · 📲 = application"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-code-aide.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n❓ TON CODE PROMO NE MARCHE PAS ?\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nCode refusé, oublié à l'inscription,\nbonus pas reçu, retrait bloqué…\nToutes les solutions sont ici 👇\n\n🛠️ https://cousinmarc-pronostic.com/code-promo-ne-marche-pas.html\n\nToujours bloqué ? Écris-moi en privé avec une capture.\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-paripesa.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🟠 PARIPESA : MÊME CODE, MÊME BONUS\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 PARIPESA — Code promo : FFN\n🎁 300% sur ton 1er dépôt (jusqu'à 300 000 FCFA)\n\n🌐 https://paripesa.bet/flex4\n📲 https://paripesa.bet/cousinmarc\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🌐 = site · 📲 = application"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-1xbet.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n⚽ LA CÔTE DE 2 GRATUITE, CHAQUE JOUR\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nChaque jour, un coupon autour de cote 2 publié ici et sur le site 👇\n\n🎯 Côte de 2 : https://cousinmarc-pronostic.com/cote-de-2.html\n🎲 Total pair / impair : https://cousinmarc-pronostic.com/total-pair-impair.html\n\n🔔 Active les notifications du canal pour ne rien rater.\n\n🎯 1XBET — Code promo : FFN\n🌐 https://tinyurl.com/3vptk7a4\n📲 https://tinyurl.com/7vucc2fu\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-winwin.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🟢 WINWIN : INSCRIS-TOI AVEC FFN\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 WINWIN — Code promo : FFN\n🎁 300% sur ton 1er dépôt (jusqu'à 300 000 FCFA)\n\n🌐 https://slim.link/FFN\n📲 Android : https://slim.link/FFN_APK\n🍏 iPhone : https://apps.apple.com/sc/app/win-win-sports-betting/id6747608407\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🌐 = site · 📲 = application"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-megapari-goldpari.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n💎 2 AUTRES BOOKMAKERS AVEC FFN\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 MEGAPARI — Code promo : FFN\n🎁 300% sur ton 1er dépôt (jusqu'à 300 000 FCFA)\n\n🌐 https://4646532.megapari-359310.net\n📖 Guide : https://cousinmarc-pronostic.com/code-promo-megapari.html\n\n\n🎯 GOLDPARI — Code promo : FFN\n🎁 300% sur ton 1er dépôt (jusqu'à 300 000 FCFA)\n\n🌐 https://slim.link/yHtzWdS\n📲 https://slim.link/5gRZnVB\n📖 Guide : https://cousinmarc-pronostic.com/code-promo-goldpari.html\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🌐 = site · 📲 = application"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-tous-les-codes.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎟️ TOUS MES CODES PROMO\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🔥 FFN → 1xBet · Melbet · Paripesa · WinWin · Megapari · GoldPari\n🔥 ESS22 → 1win · Linebet\n🔥 FJM → BetAndYou · Fastparie\n🔥 CMF → Betwiner\n\n📖 Mes guides complets :\n1xBet : https://cousinmarc-pronostic.com/code-promo-1xbet.html\nMelbet : https://cousinmarc-pronostic.com/code-promo-melbet.html\n1win : https://cousinmarc-pronostic.com/code-promo-1win.html\nBetwiner : https://cousinmarc-pronostic.com/code-promo-betwiner.html\n\n👉 Tous les liens (site + application) :\nhttps://cousinmarc-pronostic.com\n\n⚠️ Le code s'entre UNE seule fois, à l'inscription.\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-tous-les-codes.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n📊 MES PRONOSTICS ET ANALYSES\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nChaque semaine, j'analyse les grands matchs : forme des équipes, mon pronostic et la cote.\nLe résultat est affiché après le match, gagné ou perdu.\n\n👉 https://cousinmarc-pronostic.com/pronostics.html\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📲 SUIS-MOI PARTOUT\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n✈️ Telegram : https://t.me/marc_prono\n💬 WhatsApp : https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h\n▶️ YouTube : https://youtube.com/@prossport\n🎵 TikTok : https://www.tiktok.com/@cousinmarcc\n🌐 Site : https://cousinmarc-pronostic.com\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 }
];

// Message VIP du dimanche 13h (un texte different chaque dimanche, image neuve du jour promo/visuels/AAAA-MM/JJ-vip.jpg)
export const VIP_RAPPELS = [
 "━━━━━━━━━━━━━━━━━━━━━━━━━━\n⭐ RAPPEL : REJOINS LE VIP\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nLe ticket sur l'image est passé dans le VIP 👆\n\n🎯 Côte de 2 VIP tous les jours\n🚀 Grosses cotes plusieurs fois par semaine\n⚡ Pronostics en live pendant les matchs\n\n💳 1 mois 25 000 FCFA · 3 mois 65 000 FCFA · 1 an 240 000 FCFA\n📲 Orange Money, MTN, Wave ou crypto\n\n👉 https://cousinmarc-pronostic.com/vip.html\n━━━━━━━━━━━━━━━━━━━━━━━━━━\nAucun gain n'est garanti.",
 "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🔥 LES MEILLEURS COUPONS SONT DANS LE VIP\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nDans le canal gratuit, tu as la côte de 2.\nDans le VIP, tu as en plus mes grosses cotes, le live et mes conseils en direct.\n\n🏆 Mes tickets gagnants : https://cousinmarc-pronostic.com/vip.html#preuves\n\n💳 Dès 25 000 FCFA par mois (moins cher en 3 mois ou 1 an) · Orange Money, MTN, Wave ou crypto\n👉 https://cousinmarc-pronostic.com/vip.html\n━━━━━━━━━━━━━━━━━━━━━━━━━━\nAucun gain n'est garanti.",
 "━━━━━━━━━━━━━━━━━━━━━━━━━━\n💎 POURQUOI REJOINDRE LE VIP ?\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n✅ Mes coupons avant tout le monde\n✅ Une côte de 2 VIP chaque jour\n✅ Des grosses cotes (5, 8, 10 et plus)\n✅ Tu me poses tes questions directement\n\n💳 1 mois 25 000 FCFA · 3 mois 65 000 FCFA · 1 an 240 000 FCFA\n👉 https://cousinmarc-pronostic.com/vip.html\n━━━━━━━━━━━━━━━━━━━━━━━━━━\nAucun gain n'est garanti.",
 "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🗓️ NOUVELLE SEMAINE : REJOINS LE VIP\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nUne nouvelle semaine de coupons commence demain.\nRegarde le ticket sur l'image, puis rejoins-nous 👇\n\n💳 Dès 25 000 FCFA par mois (moins cher en 3 mois ou 1 an)\n📲 Paiement Orange Money, MTN, Wave ou crypto\n\n👉 https://cousinmarc-pronostic.com/vip.html\n━━━━━━━━━━━━━━━━━━━━━━━━━━\nAucun gain n'est garanti.",
 "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎯 TU VEUX JOUER COMME MOI ?\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nDans le VIP, je partage les coupons que je joue moi-même, avec la cote et l'heure.\nTu n'as plus qu'à copier.\n\n🏆 Mes derniers tickets : https://cousinmarc-pronostic.com/vip.html#preuves\n💳 Dès 25 000 FCFA par mois (moins cher en 3 mois ou 1 an)\n👉 https://cousinmarc-pronostic.com/vip.html\n━━━━━━━━━━━━━━━━━━━━━━━━━━\nAucun gain n'est garanti."
];
export const VIP_IMAGE = "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-vip.jpg";

// 13h du lundi au samedi : un sujet par jour (index = jour : 1 lundi ... 6 samedi ; jeudi = MIDI_BK)
export const MIDI = [
 null,
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-tous-les-codes.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n📊 BILAN DU WEEK-END\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nLe week-end de foot est terminé : tous mes pronostics sont affichés sur le site avec leur résultat, gagné ou perdu ✅ ❌\n\n👉 https://cousinmarc-pronostic.com/resultats.html\n\nNouvelle semaine, nouveaux coupons : la côte de 2 continue chaque jour ici 💪\n\n🎯 Pas encore de compte ? Inscris-toi avec le code promo FFN :\n👉 https://cousinmarc-pronostic.com\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-tous-les-codes.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n⚽ LES GROS MATCHS DE LA SEMAINE\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nLigue des champions, Ligue Europa, championnats : j'analyse les matchs les plus attendus.\nForme des équipes, mon pronostic et la cote, tout est sur le site 👇\n\n👉 https://cousinmarc-pronostic.com/pronostics.html\n\n🎯 Joue-les sur 1xBet, Melbet, Paripesa ou WinWin avec le code promo FFN.\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-inscris-toi.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n📲 T'INSCRIRE AVEC LE CODE PROMO FFN EN 4 ÉTAPES\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n1️⃣ Ouvre le lien du bookmaker (site ou application)\n2️⃣ Choisis ton pays et ta monnaie (FCFA)\n3️⃣ Dans la case « code promo », écris FFN\n4️⃣ Fais ton 1er dépôt par Mobile Money : bonus jusqu'à 300%\n\n🎯 1XBET\n🌐 https://tinyurl.com/3vptk7a4\n📲 https://tinyurl.com/7vucc2fu\n\n🎯 MELBET\n🌐 https://tinyurl.com/48f3ukrb\n📲 https://tinyurl.com/4nsmfukc\n\n⚠️ Le code s'entre UNE seule fois, à l'inscription.\n\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 null,
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-tous-les-codes.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🔥 PROGRAMME DU WEEK-END\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nPremier League, Liga, Serie A, Ligue 1, Bundesliga : les matchs à ne pas rater ce week-end.\nMes analyses et mes pronostics sont sur le site 👇\n\n👉 https://cousinmarc-pronostic.com/pronostics.html\n⚽ Côte de 2 du jour : https://cousinmarc-pronostic.com/cote-de-2.html\n\n🎯 Prépare ton compte avant le week-end : code promo FFN\n👉 https://cousinmarc-pronostic.com\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-tous-les-codes.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n📢 NE RATE AUCUN DE MES COUPONS\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\nAbonne-toi partout pour recevoir mes pronostics dès qu'ils sortent 👇\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📲 SUIS-MOI PARTOUT\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n✈️ Telegram : https://t.me/marc_prono\n💬 WhatsApp : https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h\n▶️ YouTube : https://youtube.com/@prossport\n🎵 TikTok : https://www.tiktok.com/@cousinmarcc\n🌐 Site : https://cousinmarc-pronostic.com\n\n👥 Partage le canal à tes amis parieurs !\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 }
];

// Jeudi 13h : bookmaker de la semaine (tourne chaque semaine)
export const MIDI_BK = [
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-1xbet.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🔵 BOOKMAKER DE LA SEMAINE : 1XBET\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 1XBET — Code promo : FFN\n🎁 300% sur ton 1er dépôt (jusqu'à 300 000 FCFA)\n💳 Dépôt et retrait par Mobile Money\n\n🌐 https://tinyurl.com/3vptk7a4\n📲 https://tinyurl.com/7vucc2fu\n\n👉 Guide complet : https://cousinmarc-pronostic.com\n\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-melbet.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🟡 BOOKMAKER DE LA SEMAINE : MELBET\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 MELBET — Code promo : FFN\n🎁 300% sur ton 1er dépôt (jusqu'à 300 000 FCFA)\n💳 Dépôt et retrait par Mobile Money\n\n🌐 https://tinyurl.com/48f3ukrb\n📲 https://tinyurl.com/4nsmfukc\n\n👉 Guide complet : https://cousinmarc-pronostic.com\n\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-paripesa.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🟠 BOOKMAKER DE LA SEMAINE : PARIPESA\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 PARIPESA — Code promo : FFN\n🎁 300% sur ton 1er dépôt (jusqu'à 300 000 FCFA)\n💳 Dépôt et retrait par Mobile Money\n\n🌐 https://paripesa.bet/flex4\n📲 https://paripesa.bet/cousinmarc\n\n👉 Guide complet : https://cousinmarc-pronostic.com\n\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-winwin.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n🟢 BOOKMAKER DE LA SEMAINE : WINWIN\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 WINWIN — Code promo : FFN\n🎁 300% sur ton 1er dépôt (jusqu'à 300 000 FCFA)\n💳 Dépôt et retrait par Mobile Money\n\n🌐 https://slim.link/FFN\n📲 https://slim.link/FFN_APK\n\n👉 Guide complet : https://cousinmarc-pronostic.com\n\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 },
 {
  "image": "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/promo-megapari-goldpari.jpg",
  "text": "━━━━━━━━━━━━━━━━━━━━━━━━━━\n💎 BOOKMAKER DE LA SEMAINE : GOLDPARI\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🎯 GOLDPARI — Code promo : FFN\n🎁 300% sur ton 1er dépôt (jusqu'à 300 000 FCFA)\n💳 Dépôt et retrait par Mobile Money\n\n🌐 https://slim.link/yHtzWdS\n📲 https://slim.link/5gRZnVB\n\n👉 Guide complet : https://cousinmarc-pronostic.com\n\n📺 Tuto création de compte :\n\nhttps://youtu.be/Z-vnaLR3jYM\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n🎁 CODE PROMO OBLIGATOIRE À L'INSCRIPTION :\n🔥 FFN 🔥\n━━━━━━━━━━━━━━━━━━━━━━━━━━"
 }
];

// ---------------------------------------------------------------- Version anglaise (ajoutee sous le texte francais dans le canal)
// Cle = meme position que dans PROMOS / MIDI / MIDI_BK / VIP_RAPPELS, ou nom du fichier pour TARGETS.
const S = "https://cousinmarc-pronostic.com";
export const EN_TITLE = "🇬🇧 ENGLISH";
export const EN_RESP = "🔞 18+ · Joue de façon responsable / Play responsibly.";
export const EN = {
 targets: {
  "cote2.jpg": `⚽ Today's odds-of-2 coupon\n👉 ${S}/odds-of-2.html\n🎁 Promo code FFN when you register (1xBet).`,
  "tpi-1xbet.jpg": `🎲 Total odd/even for {jour}\n👉 How this bet works: ${S}/total-odd-even.html\n🎁 Promo code FFN when you register (1xBet).`,
  "tpi-melbet.jpg": `🎲 Total odd/even for {jour}\n👉 How this bet works: ${S}/total-odd-even.html\n🎁 Promo code FFN when you register (Melbet).`,
  "result-photo.jpg": `🏆 Another winning coupon! Well done to everyone who followed.\n📊 All results: ${S}/results.html`,
 },
 promos: [
  `🔔 Sign up now on 1xBet, Paripesa, Melbet or WinWin with promo code FFN (links above).\n📖 ${S}/promo-codes.html`,
  `📊 I hide nothing: every prediction shows its result after the match ✅ ❌\n👉 ${S}/results.html\n🎁 Promo code FFN`,
  `🔥 No 1xBet account yet? Register with promo code FFN: 300% on your 1st deposit.\n📖 ${S}/1xbet-promo-code.html`,
  `🤔 Which bookmaker should you pick? Tell me your country and payment method (Mobile Money, crypto…), I'll give you your top 3.\n🧭 ${S}/which-bookmaker.html`,
  `🟡 Melbet: register with promo code FFN, 300% on your 1st deposit.\n📖 ${S}/melbet-promo-code.html`,
  `⚽ Free odds-of-2 coupon every day, on the site and here.\n👉 ${S}/odds-of-2.html\n🎁 Promo code FFN (1xBet)`,
  `🚀 1win: up to 500% on your first 4 deposits. For 1win the promo code is ESS22 (not FFN).\n📖 ${S}/1win-promo-code.html`,
  `❓ Promo code not working? Code refused, forgotten or bonus not received: send me a screenshot in private.\n🛠️ ${S}/promo-code-not-working.html`,
  `🟠 Paripesa: same promo code FFN, same 300% bonus.\n📖 ${S}/paripesa-promo-code.html`,
  `⚽ Free odds-of-2 coupon every day: ${S}/odds-of-2.html\n🎲 Total odd/even: ${S}/total-odd-even.html\n🔔 Turn on notifications!`,
  `🟢 WinWin: register with promo code FFN, 300% on your 1st deposit (Android and iPhone links above).`,
  `💎 Megapari and GoldPari also take promo code FFN: 300% on your 1st deposit.\n📖 ${S}/promo-codes.html`,
  `🎟️ All my promo codes: FFN, ESS22, FJM, CMF (list above). Enter the code ONCE, when you register.\n📖 ${S}/promo-codes.html`,
  `📊 Every week I analyse the big matches: form, my pick and the odds. Result shown after the match.\n👉 ${S}/predictions.html`,
 ],
 midi: [
  null,
  `📊 Weekend review: all my predictions are on the site with their result ✅ ❌\n👉 ${S}/results.html\n🎁 Promo code FFN`,
  `⚽ The big matches of the week (Champions League, Europa League, leagues): my analyses and picks.\n👉 ${S}/predictions.html`,
  `📲 Register with promo code FFN in 4 steps: open the link, pick your country and currency, type FFN in the promo code box, make your 1st deposit.\n📖 ${S}/how-to-register-1xbet-2026.html`,
  null,
  `🔥 Weekend schedule: Premier League, La Liga, Serie A, Ligue 1, Bundesliga.\n👉 ${S}/predictions.html\n🎁 Get your account ready: promo code FFN`,
  `📢 Don't miss any coupon: follow me on Telegram, WhatsApp, YouTube and TikTok (links above). Share the channel with your friends!`,
 ],
 midibk: [
  `🔵 Bookmaker of the week: 1xBet. Promo code FFN, 300% on your 1st deposit, Mobile Money.\n📖 ${S}/1xbet-promo-code.html`,
  `🟡 Bookmaker of the week: Melbet. Promo code FFN, 300% on your 1st deposit, Mobile Money.\n📖 ${S}/melbet-promo-code.html`,
  `🟠 Bookmaker of the week: Paripesa. Promo code FFN, 300% on your 1st deposit, Mobile Money.\n📖 ${S}/paripesa-promo-code.html`,
  `🟢 Bookmaker of the week: WinWin. Promo code FFN, 300% on your 1st deposit, Mobile Money.\n📖 ${S}/promo-codes.html`,
  `💎 Bookmaker of the week: GoldPari. Promo code FFN, 300% on your 1st deposit, Mobile Money.\n📖 ${S}/goldpari-promo-code.html`,
 ],
 vip: [
  `⭐ Join the VIP: daily VIP odds-of-2, big odds several times a week, live tips.\n👉 ${S}/vip-en.html\nNo win is guaranteed.`,
  `🔥 The best coupons are in the VIP: big odds, live tips and direct advice.\n👉 ${S}/vip-en.html\nNo win is guaranteed.`,
  `💎 Why join the VIP? My coupons first, a daily VIP odds-of-2, big odds (5, 8, 10+), and you can ask me directly.\n👉 ${S}/vip-en.html\nNo win is guaranteed.`,
  `🗓️ New week of coupons starts tomorrow: join the VIP.\n👉 ${S}/vip-en.html\nNo win is guaranteed.`,
  `🎯 Want to play like me? In the VIP I share the coupons I play myself, with odds and time.\n👉 ${S}/vip-en.html\nNo win is guaranteed.`,
 ],
 resp: "🔞 18+ · Joue de façon responsable / Play responsibly.",
 vip_post: `⭐ Another winning ticket in the VIP!\n👉 ${S}/vip-en.html\nNo win is guaranteed.`,
};

// Texte francais + bloc anglais (si la legende reste sous la limite Telegram de 1024 caracteres)
export function withEn(fr, en, max = 1024) {
  const tail = "\n\n" + EN_RESP;
  const both = en ? `${fr}\n\n${EN_TITLE}\n${en}${tail}` : fr + tail;
  return both.length <= max ? both : fr + tail;
}
