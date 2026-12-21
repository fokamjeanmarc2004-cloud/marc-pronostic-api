# -*- coding: utf-8 -*-
import os, re, html, json, shutil, datetime, unicodedata, urllib.parse
_MOIS_FR = ["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]
_MOIS_EN = ["January","February","March","April","May","June","July","August","September","October","November","December"]
_MOIS_ES = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]
_MOIS_AR = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
_NOW = datetime.date.today()
MAJ_FR = f"{_MOIS_FR[_NOW.month-1]} {_NOW.year}"
MAJ_EN = f"{_MOIS_EN[_NOW.month-1]} {_NOW.year}"
MAJ_ES = f"{_MOIS_ES[_NOW.month-1]} de {_NOW.year}"
MAJ_AR = f"{_MOIS_AR[_NOW.month-1]} {_NOW.year}"

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
# ---- Alertes sur le telephone (OneSignal, gratuit) : colle ici l'« App ID » de ton compte OneSignal. Vide = alertes desactivees.
ONESIGNAL_APP_ID = "305653bb-3d42-470a-a673-57451d48f99d"
APP_JS_V = "4"
SCORE_SLUG = {"fr": "pronostic-score-exact", "en": "correct-score-predictions"}
HIER_SLUG = {"fr": "pronostic-foot-hier", "en": "football-predictions-yesterday"}
DIRECT_SLUG = {"fr": "matchs-en-direct", "en": "live-scores"}
# 06/12/2026 (demande de Marc) : page « Matchs en direct » retiree (scores restes bloques). True pour la remettre.
DIRECT_ACTIF = False
CONCOURS_SLUG = {"fr": "concours-pronostics", "en": "prediction-contest"}
# Lot du concours (decision de Marc) : modifie ces deux lignes pour changer le cadeau
CONCOURS_LOT = {"fr": "24 h de VIP offertes", "en": "24 hours of free VIP"}
# 02/12/2026 (demande de Marc : alleger le site) : concours et vote retires pour l'instant. Mettre True pour les remettre.
CONCOURS_ACTIF = False
VOTE_ACTIF = False
os.makedirs(OUT, exist_ok=True)
BASE = "https://cousinmarc-pronostic.com"

# --- Données bookmakers : site + app + codes ---
BOOKMAKERS = [
    {
        "slug": "code-promo-1xbet", "name": "1xBet", "code": "FFN", "reg_code": None,
        "site": "https://tinyurl.com/3vptk7a4",
        "apps": [("Application", "https://tinyurl.com/7vucc2fu")],
        "bonus_max": "100% jusqu'à 130€",
        "countries": [
            ("Sénégal", "jusqu'à 260 000 XOF"), ("Burkina Faso", "jusqu'à 78 000 XOF"),
            ("Cameroun", "jusqu'à 100 000 XAF"), ("Congo (RDC)", "jusqu'à 221 000 CDF"),
            ("Maroc", "jusqu'à 970 MAD"), ("Zone euro", "jusqu'à 130 €"),
        ],
    },
    {
        "slug": "code-promo-melbet", "name": "Melbet", "code": "FFN", "reg_code": None,
        "site": "https://tinyurl.com/48f3ukrb",
        "apps": [("Application", "https://tinyurl.com/4nsmfukc")],
        "bonus_max": "100% sur 1er dépôt",
        "countries": [
            ("Sénégal", "jusqu'à 130 000 XOF"), ("Cameroun", "jusqu'à 100 000 XAF"),
            ("Côte d'Ivoire", "jusqu'à 130 000 XOF"), ("Maroc", "jusqu'à 1 000 MAD"),
            ("Zone euro", "jusqu'à 100 €"),
        ],
    },
    {
        "slug": "code-promo-paripesa", "name": "Paripesa", "code": "FFN", "reg_code": None,
        "site": "https://paripesa.bet/flex4",
        "apps": [("Application", "https://paripesa.bet/cousinmarc")],
        "bonus_max": "100% sur 1er dépôt",
        "countries": [
            ("Sénégal", "jusqu'à 100 000 XOF"), ("Cameroun", "jusqu'à 100 000 XAF"),
            ("Congo (RDC)", "jusqu'à 150 000 CDF"), ("Zone euro", "jusqu'à 100 €"),
        ],
    },
    {
        "slug": "code-promo-megapari", "name": "Megapari", "code": "FFN", "reg_code": None,
        "site": "https://4646532.megapari-359310.net",
        "apps": [],
        "bonus_max": "100% jusqu'à 130€",
        "countries": [
            ("Cameroun", "jusqu'à 100 000 XAF"), ("Sénégal", "jusqu'à 130 000 XOF"),
            ("Zone euro", "jusqu'à 130 €"),
        ],
    },
    {
        "slug": "code-promo-winwin", "name": "WinWin", "code": "FFN", "reg_code": None,
        "site": "https://slim.link/FFN",
        "apps": [("Android", "https://slim.link/FFN_APK"), ("iPhone", "https://apps.apple.com/sc/app/win-win-sports-betting/id6747608407")],
        "bonus_max": "100% sur 1er dépôt",
        "countries": [("Cameroun", "jusqu'à 100 000 XAF"), ("Afrique", "selon devise locale")],
    },
    {
        "slug": "code-promo-betandyou", "name": "BetAndYou", "code": "FJM", "reg_code": None,
        "site": "https://betandyouafrica.com",
        "apps": [],
        "bonus_max": "100% sur 1er dépôt",
        "countries": [("Afrique", "selon devise locale"), ("Zone euro", "jusqu'à 100 €")],
    },
    {
        "slug": "code-promo-betwiner", "name": "Betwiner", "code": "CMF", "reg_code": None,
        "site": "https://betwinner2.com/fr",
        "apps": [],
        "bonus_max": "100% sur 1er dépôt",
        "countries": [("Afrique", "selon devise locale"), ("Zone euro", "jusqu'à 100 €")],
    },
    {
        "slug": "code-promo-linebet", "name": "Linebet", "code": "ESS22", "reg_code": None,
        "site": "https://linebet.press/ess22",
        "apps": [],
        "bonus_max": "100% sur 1er dépôt",
        "countries": [
            ("Cameroun", "jusqu'à 100 000 XAF"), ("Sénégal", "jusqu'à 130 000 XOF"),
            ("Nigeria", "selon devise locale"), ("Zone euro", "jusqu'à 100 €"),
        ],
    },
    {
        "slug": "code-promo-1xbit", "name": "1xBit", "code": "FFN", "reg_code": None,
        "site": "https://refpa04636.pro/L?tag=b_5738120m_3429c_&site=5738120&ad=3429",
        "apps": [],
        "bonus_max": "Bonus de bienvenue en crypto (jusqu'à 7 BTC)",
        "countries": [
            ("Bitcoin (BTC)", "dépôts & retraits"), ("USDT / Ethereum", "acceptés"),
            ("Inscription", "rapide, sans KYC"), ("International", "paris en crypto"),
        ],
    },
    {
        "slug": "code-promo-fastparie", "name": "Fastparie", "code": "FJM", "reg_code": None,
        "site": "https://refpa15124.com/L?tag=d_4221683m_77525c_&site=4221683&ad=77525",
        "apps": [],
        "bonus_max": "100% sur 1er dépôt",
        "countries": [
            ("Sénégal", "bonus de bienvenue"), ("Cameroun", "bonus de bienvenue"),
            ("Côte d'Ivoire", "bonus de bienvenue"), ("Zone euro", "bonus de bienvenue"),
        ],
    },
    {
        "slug": "code-promo-afroparie", "name": "Afroparie", "code": "FFN", "reg_code": None,
        "site": "https://refpa84423.com/L?tag=d_3630898m_73229c_&site=3630898&ad=73229",
        "apps": [],
        "bonus_max": "100% sur 1er dépôt",
        "countries": [
            ("Sénégal", "bonus de bienvenue"), ("Cameroun", "bonus de bienvenue"),
            ("Côte d'Ivoire", "bonus de bienvenue"), ("Zone euro", "bonus de bienvenue"),
        ],
    },
    {
        "slug": "code-promo-1win", "name": "1win", "code": "ESS22", "reg_code": None,
        "site": "https://1win.com/",
        "apps": [],
        "bonus_max": "500% sur les 4 premiers dépôts",
        "countries": [
            ("Afrique francophone", "jusqu'à 500%"), ("Maghreb", "jusqu'à 500%"),
            ("Zone euro", "jusqu'à 500%"), ("International", "jusqu'à 500%"),
        ],
    },
    {
        "slug": "code-promo-goldpari", "name": "GoldPari", "code": "FFN", "reg_code": None,
        "site": "https://slim.link/yHtzWdS",
        # 18/12/2026 : lien d'application definitif fourni par Marc (slim.link/B4GqyFz -> 3 redirections -> goldpari.com ... goldpari.apk, HTTP 200).
        # L'ancien lien slim.link/5gRZnVB renvoyait 404.
        "apps": [("Application", "https://slim.link/B4GqyFz")],
        "bonus_max": "300% jusqu'à 200$",
        "countries": [],
    },
]

SOCIAL = [
    ("Telegram", "https://t.me/marc_prono"),
    ("WhatsApp", "https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h"),
    ("YouTube", "https://youtube.com/@prossport"),
    ("TikTok", "https://www.tiktok.com/@cousinmarcc"),
    ("Facebook", "https://www.facebook.com/1041369209050714"),
    ("Instagram", "https://instagram.com/mr.f.fn"),
    ("Snapchat", "https://www.snapchat.com/add/cousinmarc"),
]

BRAND = {
    "code-promo-1xbet": "#3b8ef0",
    "code-promo-melbet": "#ffd23f",
    "code-promo-paripesa": "#ff7a2f",
    "code-promo-megapari": "#e23b4e",
    "code-promo-winwin": "#1fc7a0",
    "code-promo-betandyou": "#6c7bff",
    "code-promo-betwiner": "#2fc46b",
    "code-promo-linebet": "#ff4757",
    "code-promo-1xbit": "#0fb9c4",
    "code-promo-fastparie": "#c026d3",
    "code-promo-afroparie": "#16a34a",
    "code-promo-1win": "#2563eb",
    "code-promo-goldpari": "#b8860b",
}

# Contenu unique par bookmaker (SEO anti-duplication) : bonus réel + intro par langue
BK_CONTENT = {
 "code-promo-1xbet": {
  "bonus": {"fr":"100% sur le 1er dépôt","en":"100% on 1st deposit","es":"100% en el 1er depósito","ar":"100% على أول إيداع"},
  "intro": {
   "fr":"1xBet est l'un des plus grands bookmakers au monde : des milliers d'événements chaque jour, des cotes parmi les plus élevées et des dépôts Mobile Money très pratiques en Afrique.",
   "en":"1xBet is one of the biggest bookmakers in the world, with thousands of daily events, some of the highest odds and convenient Mobile Money deposits across Africa.",
   "es":"1xBet es una de las casas de apuestas más grandes del mundo, con miles de eventos diarios, cuotas de las más altas y depósitos Mobile Money muy prácticos en África.",
   "ar":"1xBet من أكبر شركات المراهنات في العالم، مع آلاف الأحداث يوميًا ونسب من الأعلى وإيداعات Mobile Money عملية في إفريقيا."}},
 "code-promo-melbet": {
  "bonus": {"fr":"100% sur le 1er dépôt","en":"100% on 1st deposit","es":"100% en el 1er depósito","ar":"100% على أول إيداع"},
  "intro": {
   "fr":"Melbet se distingue par la richesse de ses marchés football et ses cotes compétitives, avec une application mobile fluide et des retraits rapides en devise locale.",
   "en":"Melbet stands out for its rich football markets and competitive odds, with a smooth mobile app and fast withdrawals in local currency.",
   "es":"Melbet destaca por su amplia oferta de mercados de fútbol y cuotas competitivas, con una app móvil fluida y retiros rápidos en moneda local.",
   "ar":"يتميّز Melbet بأسواق كرة قدم غنية ونسب تنافسية، مع تطبيق سلس وسحوبات سريعة بالعملة المحلية."}},
 "code-promo-paripesa": {
  "bonus": {"fr":"100% sur le 1er dépôt","en":"100% on 1st deposit","es":"100% en el 1er depósito","ar":"100% على أول إيداع"},
  "intro": {
   "fr":"Paripesa est apprécié pour sa simplicité et sa rapidité, avec une offre solide sur le football africain et international et des paiements adaptés aux pays francophones.",
   "en":"Paripesa is loved for its simplicity and speed, with strong coverage of African and international football and payments suited to French-speaking countries.",
   "es":"Paripesa es apreciada por su sencillez y rapidez, con una sólida oferta de fútbol africano e internacional y pagos adaptados a los países francófonos.",
   "ar":"يُقدَّر Paripesa لبساطته وسرعته، مع تغطية قوية لكرة القدم الإفريقية والدولية ووسائل دفع مناسبة للدول الناطقة بالفرنسية."}},
 "code-promo-megapari": {
  "bonus": {"fr":"100% sur le 1er dépôt","en":"100% on 1st deposit","es":"100% en el 1er depósito","ar":"100% على أول إيداع"},
  "intro": {
   "fr":"Megapari propose une plateforme moderne : large choix de sports, casino intégré et promotions régulières, en plus d'un bonus de bienvenue généreux.",
   "en":"Megapari offers a modern platform with a wide range of sports, an integrated casino, regular promotions and a generous welcome bonus.",
   "es":"Megapari ofrece una plataforma moderna con una amplia variedad de deportes, casino integrado, promociones frecuentes y un generoso bono de bienvenida.",
   "ar":"يوفّر Megapari منصّة عصرية بتشكيلة واسعة من الرياضات وكازينو مدمج وعروض منتظمة إضافةً إلى مكافأة ترحيب سخية."}},
 "code-promo-winwin": {
  "bonus": {"fr":"100% sur le 1er dépôt","en":"100% on 1st deposit","es":"100% en el 1er depósito","ar":"100% على أول إيداع"},
  "intro": {
   "fr":"WinWin est un bookmaker en pleine croissance en Afrique, avec une application légère, des cotes attractives et des paiements Mobile Money pratiques.",
   "en":"WinWin is a fast-growing bookmaker in Africa, with a lightweight app, attractive odds and convenient Mobile Money payments.",
   "es":"WinWin es una casa de apuestas en pleno crecimiento en África, con una app ligera, cuotas atractivas y pagos Mobile Money prácticos.",
   "ar":"WinWin شركة مراهنات سريعة النمو في إفريقيا، بتطبيق خفيف ونسب جذّابة ومدفوعات Mobile Money عملية."}},
 "code-promo-betandyou": {
  "bonus": {"fr":"100% sur le 1er dépôt","en":"100% on 1st deposit","es":"100% en el 1er depósito","ar":"100% على أول إيداع"},
  "intro": {
   "fr":"BetAndYou réunit paris sportifs et casino sur une seule plateforme, avec des promotions fréquentes et une prise en main simple, idéale pour débuter.",
   "en":"BetAndYou combines sports betting and casino on a single platform, with frequent promotions and a simple, beginner-friendly experience.",
   "es":"BetAndYou reúne apuestas deportivas y casino en una sola plataforma, con promociones frecuentes y un manejo sencillo, ideal para principiantes.",
   "ar":"يجمع BetAndYou بين المراهنات الرياضية والكازينو في منصّة واحدة، مع عروض متكرّرة وتجربة بسيطة مناسبة للمبتدئين."}},
 "code-promo-betwiner": {
  "bonus": {"fr":"100% sur le 1er dépôt","en":"100% on 1st deposit","es":"100% en el 1er depósito","ar":"100% على أول إيداع"},
  "intro": {
   "fr":"Betwinner offre une couverture sportive très large, des cotes élevées et de nombreuses options de paiement, dont le Mobile Money et les cryptomonnaies.",
   "en":"Betwinner offers very broad sports coverage, high odds and many payment options, including Mobile Money and cryptocurrencies.",
   "es":"Betwinner ofrece una cobertura deportiva muy amplia, cuotas altas y numerosas opciones de pago, incluyendo Mobile Money y criptomonedas.",
   "ar":"يوفّر Betwinner تغطية رياضية واسعة جدًا ونسبًا مرتفعة وخيارات دفع متعدّدة، منها Mobile Money والعملات الرقمية."}},
 "code-promo-linebet": {
  "bonus": {"fr":"100% sur le 1er dépôt","en":"100% on 1st deposit","es":"100% en el 1er depósito","ar":"100% على أول إيداع"},
  "intro": {
   "fr":"Linebet mise sur la rapidité : inscription express, paris en direct fluides et retraits rapides, avec une bonne offre sur le football et l'eSport.",
   "en":"Linebet focuses on speed: express registration, smooth live betting and fast withdrawals, with strong football and eSports coverage.",
   "es":"Linebet apuesta por la rapidez: registro exprés, apuestas en vivo fluidas y retiros rápidos, con buena oferta de fútbol y eSports.",
   "ar":"يركّز Linebet على السرعة: تسجيل فوري ومراهنات مباشرة سلسة وسحوبات سريعة، مع تغطية جيّدة لكرة القدم والرياضات الإلكترونية."}},
 "code-promo-1xbit": {
  "bonus": {"fr":"Bonus crypto jusqu'à 7 BTC","en":"Crypto bonus up to 7 BTC","es":"Bono cripto hasta 7 BTC","ar":"مكافأة كريبتو حتى 7 BTC"},
  "intro": {
   "fr":"1xBit est un bookmaker 100% crypto : tu paries en Bitcoin, USDT ou Ethereum, sans vérification d'identité, avec des transactions rapides et anonymes.",
   "en":"1xBit is a 100% crypto bookmaker: bet in Bitcoin, USDT or Ethereum, with no identity verification and fast, anonymous transactions.",
   "es":"1xBit es una casa de apuestas 100% cripto: apuesta en Bitcoin, USDT o Ethereum, sin verificación de identidad y con transacciones rápidas y anónimas.",
   "ar":"1xBit شركة مراهنات بالعملات الرقمية بالكامل: راهن بعملة Bitcoin أو USDT أو Ethereum دون التحقّق من الهوية، مع معاملات سريعة ومجهولة."}},
 "code-promo-fastparie": {
  "bonus": {"fr":"100% sur le 1er dépôt","en":"100% on 1st deposit","es":"100% en el 1er depósito","ar":"100% على أول إيداع"},
  "intro": {
   "fr":"Fastparie est pensé pour la rapidité : inscription simple, paris football en quelques clics et paiements adaptés à l'Afrique francophone.",
   "en":"Fastparie is built for speed: simple registration, football betting in a few clicks and payments suited to French-speaking Africa.",
   "es":"Fastparie está pensada para la rapidez: registro sencillo, apuestas de fútbol en pocos clics y pagos adaptados al África francófona.",
   "ar":"صُمّم Fastparie من أجل السرعة: تسجيل بسيط ومراهنات كرة قدم بنقرات قليلة ووسائل دفع مناسبة لإفريقيا الناطقة بالفرنسية."}},
 "code-promo-afroparie": {
  "bonus": {"fr":"100% sur le 1er dépôt","en":"100% on 1st deposit","es":"100% en el 1er depósito","ar":"100% على أول إيداع"},
  "intro": {
   "fr":"Afroparie est un bookmaker orienté public africain, avec une interface en français, des cotes locales et des dépôts Mobile Money faciles à utiliser.",
   "en":"Afroparie is a bookmaker focused on the African audience, with a French interface, local odds and easy Mobile Money deposits.",
   "es":"Afroparie es una casa de apuestas orientada al público africano, con interfaz en francés, cuotas locales y depósitos Mobile Money fáciles de usar.",
   "ar":"Afroparie شركة مراهنات موجّهة للجمهور الإفريقي، بواجهة بالفرنسية ونسب محلية وإيداعات Mobile Money سهلة الاستخدام."}},
 "code-promo-1win": {
  "bonus": {"fr":"Jusqu'à 500% sur les 1ers dépôts","en":"Up to 500% on first deposits","es":"Hasta 500% en los primeros depósitos","ar":"حتى 500% على أول الإيداعات"},
  "intro": {
   "fr":"1win est réputé pour son bonus de bienvenue très élevé (jusqu'à 500% sur les premiers dépôts), son casino intégré et son application rapide.",
   "en":"1win is known for its very high welcome bonus (up to 500% on your first deposits), its integrated casino and its fast app.",
   "es":"1win es conocido por su bono de bienvenida muy alto (hasta 500% en los primeros depósitos), su casino integrado y su app rápida.",
   "ar":"يشتهر 1win بمكافأة ترحيب مرتفعة جدًا (حتى 500% على أول إيداعاتك) وكازينو مدمج وتطبيق سريع."}},
}

# ---------------------------------------------------------------- Bonus code promo FFN (300 %)
# Bookmakers du code promo FFN : 300 % jusqu'a 300 000 FCFA dans les pays FCFA (1xBit exclu : 100 % crypto, pas de FCFA)
FFN300 = {"code-promo-1xbet", "code-promo-melbet", "code-promo-paripesa", "code-promo-megapari",
          "code-promo-winwin", "code-promo-afroparie", "code-promo-goldpari"}
B300 = {"fr": "300% jusqu'à 300 000 FCFA", "en": "300% up to 300,000 FCFA", "es": "300% hasta 300 000 FCFA", "ar": "300% حتى 300 000 فرنك CFA"}
FCFA_PAYS = ["Cameroun", "Côte d'Ivoire", "Sénégal", "Burkina Faso", "Bénin", "Mali", "Togo"]
for _b in BOOKMAKERS:
    if _b["slug"] in FFN300:
        _b["bonus_max"] = B300["fr"]
        _keep = [(c, v) for c, v in _b["countries"] if c not in FCFA_PAYS and c not in ("Afrique", "Afrique francophone")]
        _b["countries"] = [(c, B300["fr"]) for c in FCFA_PAYS] + _keep
        BK_CONTENT.setdefault(_b["slug"], {})["bonus"] = dict(B300)
FFN300_NAMES = {_b["name"] for _b in BOOKMAKERS if _b["slug"] in FFN300}

def pct(x, lang="fr", long=False):
    """'300%' pour les bookmakers du code promo FFN, sinon '100%'. x = bookmaker (dict) ou son nom."""
    hit = (x.get("slug") in FFN300) if isinstance(x, dict) else (x in FFN300_NAMES)
    if not hit: return "100%"
    return ("300% (" + B300[lang].split(" ", 1)[1] + ")") if long else "300%"

def bk_bonus(b, lang):
    return BK_CONTENT.get(b["slug"], {}).get("bonus", {}).get(lang, b.get("bonus_max", ""))
def bk_intro(b, lang):
    return BK_CONTENT.get(b["slug"], {}).get("intro", {}).get(lang, "")

# Dimensions des affiches 2026 (JPG compresses, max 1200 px de large ; WebP en priorite)
AFFICHE_DIMS = {
 "1xbet":1122,"1xbit":1122,"afroparie":1200,"betandyou":1122,"betwiner":1200,
 "fastparie":1200,"goldpari":1122,"linebet":1122,"megapari":1122,"melbet":1122,
 "paripesa":1122,"winwin":1122,"1win":1200,
}
AFFICHE_DIMS_H = {
 "1xbet":1402,"1xbit":1402,"afroparie":400,"betandyou":1402,"betwiner":900,
 "fastparie":400,"goldpari":1402,"linebet":1402,"megapari":1402,"melbet":1402,
 "paripesa":1402,"winwin":1402,"1win":400,
}
# Lot 5 (19/12/2026) : affiche Afroparie refaite (bouton dessine « Telecharger l'application »), nouveau nom pour eviter l'ancienne image en cache
AFFICHE_FICHIER = {"afroparie": "afroparie-2"}
def affiche_img(b, lang):
    fn = b["slug"].replace("code-promo-", "")
    alts = {
     "fr": f"Affiche code promo {b['name']} 2026 : {b['code']} — Cousin Marc",
     "en": f"{b['name']} promo code 2026 poster: {b['code']} — Cousin Marc",
     "es": f"Póster código promocional {b['name']} 2026: {b['code']} — Cousin Marc",
     "ar": f"ملصق الرمز الترويجي {b['name']} 2026: {b['code']} — Cousin Marc",
    }
    alt = alts.get(lang, alts["fr"])
    w = AFFICHE_DIMS.get(fn, 520); h = AFFICHE_DIMS_H.get(fn, 520)
    return (f'<div class="wrap" style="padding:6px 20px 0">'
            f'<a href="{b["site"]}" rel="sponsored nofollow" style="display:block;max-width:460px;margin:0 auto">'
            f'<picture><source srcset="affiche-{AFFICHE_FICHIER.get(fn, fn)}.webp" type="image/webp">'
            f'<img src="affiche-{AFFICHE_FICHIER.get(fn, fn)}.jpg" alt="{alt}" loading="lazy" decoding="async" width="{w}" height="{h}" '
            f'style="width:100%;height:auto;display:block;border-radius:22px;box-shadow:0 14px 40px rgba(0,0,0,.4)"></picture></a></div>')


# ===== MUR DES GAGNANTS (vrais coupons payes) =====
WINNERS = [
 ("win-01.jpg","4 426 500 F"),("win-02.jpg","2 059 771 F"),("win-03.jpg","2 750 000 F"),
 ("win-04.jpg","3 582 211 F"),("win-05.jpg","2 162 500 F"),("win-06.jpg","2 660 000 F"),
 ("win-07.jpg","2 530 858 F"),("win-08.jpg","2 400 000 F"),("win-09.jpg","4 268 352 F"),
 ("win-10.jpg","5 117 482 F"),
]
WALL_L = {
 "fr": ("\U0001F3C6 Ils ont gagne\u0301 avec Cousin Marc",
        "S\u00e9lection de coupons pay\u00e9s r\u00e9cemment partag\u00e9s par la communaut\u00e9. Les r\u00e9sultats pass\u00e9s ne garantissent pas les r\u00e9sultats futurs.","Pay\u00e9"),
 "en": ("\U0001F3C6 They won with Cousin Marc",
        "A selection of recently paid coupons shared by the community. Past results do not guarantee future results.","Paid"),
 "es": ("\U0001F3C6 Ganaron con Cousin Marc",
        "Una selecci\u00f3n de cupones pagados recientemente compartidos por la comunidad. Los resultados pasados no garantizan resultados futuros.","Pagado"),
 "ar": ("\U0001F3C6 \u0644\u0642\u062f \u0631\u0628\u062d\u0648\u0627 \u0645\u0639 Cousin Marc",
        "\u0645\u062c\u0645\u0648\u0639\u0629 \u0645\u062e\u062a\u0627\u0631\u0629 \u0645\u0646 \u0627\u0644\u0642\u0633\u0627\u0626\u0645 \u0627\u0644\u0645\u062f\u0641\u0648\u0639\u0629 \u0645\u0624\u062e\u0631\u064b\u0627 \u0648\u0627\u0644\u062a\u064a \u0634\u0627\u0631\u0643\u0647\u0627 \u0623\u0641\u0631\u0627\u062f \u0627\u0644\u0645\u062c\u062a\u0645\u0639. \u0627\u0644\u0646\u062a\u0627\u0626\u062c \u0627\u0644\u0633\u0627\u0628\u0642\u0629 \u0644\u0627 \u062a\u0636\u0645\u0646 \u0646\u062a\u0627\u0626\u062c \u0645\u0633\u062a\u0642\u0628\u0644\u064a\u0629.","\u0645\u062f\u0641\u0648\u0639"),
}
WALL_RECENT = 15   # on ne garde que les 15 derniers tickets de la page VIP...
WALL_SHOW = 10     # ...et on affiche les 10 plus grosses cotes parmi eux
WALL_ODDS = {"fr": "Cote", "en": "Odds", "es": "Cuota", "ar": "النسبة"}

def _wall_items():
    """Les plus grosses cotes parmi les tickets les plus recents (VIP_PROOFS, du plus recent au plus ancien).
    Mis a jour tout seul a chaque ajout de ticket : les vieux coupons sortent du carrousel."""
    def odd(c):
        try: return float(str(c).replace(",", "."))
        except ValueError: return 0
    recent = [p for p in VIP_PROOFS[:WALL_RECENT] if os.path.exists(os.path.join(OUT, p[0]))]
    return sorted(recent, key=lambda p: -odd(p[2]))[:WALL_SHOW]

# ---------------------------------------------------------------- Page « Mes gains » (tous les tickets gagnants) + bandeau-lien
GAINS_SLUG = {"fr": "gains.html", "en": "winning-tickets.html", "es": "tickets-ganadores.html", "ar": "gains-ar.html"}
GAINS_L = {
 "fr": {"band": "🏆 Mes tickets gagnants", "bandsub": "Toutes les photos des gains, gagnés ensemble", "btn": "Voir tous les gains", "title": "Mes gains : tous les tickets gagnants | Cousin Marc",
        "h1": "Mes <span class=\"hl\">gains</span>", "desc": "Tous les tickets gagnants de Cousin Marc, en photos : grosses cotes, combinés et paris en direct.", "eyebrow": "Tickets gagnants", "odds": "Cote", "vip": "Rejoindre le VIP", "vipsub": "Reçois mes coupons avant les matchs"},
 "en": {"band": "🏆 My winning tickets", "bandsub": "Every photo of the wins we cashed together", "btn": "See all wins", "title": "My wins: all winning tickets | Cousin Marc",
        "h1": "My <span class=\"hl\">wins</span>", "desc": "All of Cousin Marc's winning tickets in photos: big odds, combos and live bets.", "eyebrow": "Winning tickets", "odds": "Odds", "vip": "Join the VIP", "vipsub": "Get my coupons before the games"},
 "es": {"band": "🏆 Mis tickets ganadores", "bandsub": "Todas las fotos de las ganancias", "btn": "Ver todas", "title": "Mis ganancias: todos los tickets ganadores | Cousin Marc",
        "h1": "Mis <span class=\"hl\">ganancias</span>", "desc": "Todos los tickets ganadores de Cousin Marc en fotos: cuotas altas, combinadas y apuestas en directo.", "eyebrow": "Tickets ganadores", "odds": "Cuota", "vip": "Unirme al VIP", "vipsub": "Recibe mis cupones antes de los partidos"},
 "ar": {"band": "🏆 تذاكري الرابحة", "bandsub": "كل صور الأرباح", "btn": "عرض كل الأرباح", "title": "أرباحي: كل التذاكر الرابحة | كوزين مارك",
        "h1": "<span class=\"hl\">أرباحي</span>", "desc": "كل التذاكر الرابحة لكوزين مارك بالصور: احتمالات عالية ورهانات مباشرة.", "eyebrow": "تذاكر رابحة", "odds": "النسبة", "vip": "انضم إلى VIP", "vipsub": "احصل على قسائمي قبل المباريات"},
}
def gains_band(lang):
    L = GAINS_L[lang]
    # trophée dessiné à la place de l'emoji 🏆
    tro = ('<span class="gbico" aria-hidden="true"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" '
           'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 21h8"/><path d="M12 17v4"/>'
           '<path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3v2a3 3 0 0 1-3 3"/><path d="M7 5H4v2a3 3 0 0 0 3 3"/></svg></span>')
    band = L["band"].replace("🏆", "").strip()
    return (f'<section class="gainsband"><div class="wrap"><div class="gb"><div><b>{tro}{band}</b><span>{L["bandsub"]}</span></div>'
            f'<a class="cta" href="{RESULTS_SLUG[lang]}">{L["btn"]} →</a></div></div></section>')


def winners_wall(lang):
    title, sub, paid = WALL_L.get(lang, WALL_L["fr"])
    ol = WALL_ODDS.get(lang, "Cote")
    cards = "".join(
      f'<div class="wcard"><img src="{img}" alt="{html.escape(titre)} : coupon gagnant {gain}" loading="lazy" decoding="async" width="720" height="760">'
      f'<div class="wbadge">✅ {paid} · {gain}<span class="wodd">{ol} {cote}</span></div></div>'
      for img, titre, cote, _live, gain in _wall_items())
    track = cards + cards.replace('<div class="wcard">', '<div class="wcard wdup" aria-hidden="true">')
    css = ""
    return (f'<section class="winsec">{css}'
      f'<div class="wrap" style="text-align:center"><h2 style="justify-content:center">{title}</h2>'
      f'<p style="max-width:600px;margin:8px auto 0">{sub}</p></div>'
      f'<div class="winmarq"><div class="wtrack">{track}</div></div>'
      f'</section>')



ARTICLES = [
{
"slug":"comment-sinscrire-1xbet-2026",
"title":"Comment s'inscrire sur 1xBet en 2026 (guide étape par étape)",
"date_iso":"2026-06-17","date_fr":"17 juin 2026",
"desc":"Guide complet pour s'inscrire sur 1xBet en 2026 : étapes, code promo FFN et vérification du compte. Expliqué simplement par Cousin Marc.",
"excerpt":"Ouvrir un compte 1xBet en moins de 5 minutes : la procédure complète, étape par étape, avec le code promo pour le bonus maximum.",
"body":"""<p class="meta">Par Cousin Marc</p>
<p>Tu veux ouvrir un compte 1xBet mais tu ne sais pas par où commencer ? Je te montre la procédure complète. Ça prend moins de 5 minutes.</p>
<h2>Ce qu'il te faut avant de commencer</h2>
<ul>
<li>Un numéro de téléphone valide</li>
<li>Une adresse email</li>
<li>Un moyen de paiement (Orange Money, MTN MoMo, Moov Money, carte...)</li>
<li>Avoir 18 ans ou plus</li>
</ul>
<h2>Les étapes d'inscription</h2>
<ol class="steps">
<li><b>Ouvre la page d'inscription</b> de 1xBet via le bouton sur ma page dédiée.</li>
<li><b>Choisis ton pays et ta devise.</b> Le bonus s'adapte automatiquement à ta zone.</li>
<li><b>Remplis tes informations</b> : téléphone, email et un mot de passe solide.</li>
<li><b>Saisis le code promo <span style="color:var(--gold)">FFN</span></b> dans le champ prévu, avant de valider. C'est lui qui débloque le bonus maximum.</li>
<li><b>Valide ton compte</b> puis fais ton premier dépôt pour activer le bonus.</li>
</ol>
<h2>🎥 Le tuto en vidéo</h2>
<p>Je montre l'inscription complète et comment créer un compte authentique, étape par étape :</p>
<div class="video yt-facade" data-yt="EnBk9p_Akvc" data-yt-title="Comment s'inscrire - tuto Cousin Marc"><img src="yt/EnBk9p_Akvc.webp" alt="Comment s'inscrire - tuto Cousin Marc" loading="lazy"><span class="ytf-play">▶</span></div>
<p style="margin-top:12px"><a href="https://youtu.be/EnBk9p_Akvc" rel="nofollow" style="color:var(--gold);font-weight:700">▶️ Regarder sur YouTube</a> &nbsp;·&nbsp; <a href="https://youtube.com/@prossport" rel="nofollow" style="color:var(--gold);font-weight:700">S'abonner à la chaîne</a></p>
<p style="margin-top:10px">📱 Nouveau tuto inscription 1xBet (version courte, avec le code <b>FFN</b>), choisis ta langue : <a href="https://youtube.com/shorts/SJKZVnmO65M" rel="nofollow" style="color:var(--gold);font-weight:700">🇫🇷 Français</a> &nbsp;·&nbsp; <a href="https://youtube.com/shorts/Gl9BeZE_FxE" rel="nofollow" style="color:var(--gold);font-weight:700">🇬🇧 English</a> &nbsp;·&nbsp; <a href="https://youtube.com/shorts/vUIsSVGUUEE" rel="nofollow" style="color:var(--gold);font-weight:700"><bdi>🇸🇦 العربية</bdi></a></p>
<p style="margin-top:6px">🎬 Guide complet en vidéo (3 min, chapitres + 3 erreurs à éviter), choisis ta langue : <a href="https://youtu.be/AbdDsUazc_8" rel="nofollow" style="color:var(--gold);font-weight:700">🇫🇷 Français</a> &nbsp;·&nbsp; <a href="https://youtu.be/mb_spbpV_0s" rel="nofollow" style="color:var(--gold);font-weight:700">🇬🇧 English</a> &nbsp;·&nbsp; <a href="https://youtu.be/r0QYlI6IXww" rel="nofollow" style="color:var(--gold);font-weight:700"><bdi>🇸🇦 العربية</bdi></a></p>
<h2>N'oublie pas le code promo</h2>
<p>Le champ « code promo » apparaît pendant l'inscription. Si tu l'oublies à ce moment-là, tu ne pourras pas l'ajouter après coup. Colle donc bien <b>FFN</b> avant de finaliser. Tous les détails sont sur ma page <a href="code-promo-1xbet.html">code promo 1xBet</a>.</p>
<h2>Vérifie ton compte dès le début</h2>
<p>Pour retirer tes gains sans blocage plus tard, pense à vérifier ton identité dans les paramètres de ton compte dès l'inscription. Ça t'évite les mauvaises surprises au moment du retrait.</p>
<div class="note">⚠️ Réservé aux 18 ans et +. Le pari comporte des risques, ne mise que ce que tu peux te permettre de perdre.</div>""",
"cta_slug":"code-promo-1xbet","cta_label":"Voir le code promo 1xBet",
},
{
"slug":"deposer-retirer-paris-afrique",
"title":"Comment retirer ses gains sur 1xBet, Melbet, Paripesa (Mobile Money + Crypto)",
"date_iso":"2026-06-16","date_fr":"16 juin 2026",
"desc":"Comment retirer ses gains sur 1xBet, Melbet, Paripesa en Afrique : Mobile Money (Orange Money, MTN, Moov) et cryptomonnaie, expliqué en vidéo par Cousin Marc.",
"excerpt":"Comment retirer ton argent sur les sites de paris en Afrique : Mobile Money et crypto, expliqué simplement et en vidéo.",
"body":"""<p class="meta">Par Cousin Marc</p>
<p>En Afrique, la plupart des parieurs utilisent le mobile money. Voici comment alimenter ton compte et récupérer tes gains, simplement.</p>
<h2>🎥 Le tuto en vidéo</h2>
<p>Je te montre tout en vidéo : le retrait par Mobile Money (Orange Money, MTN, Moov) et par cryptomonnaie, étape par étape.</p>
<div class="video yt-facade" data-yt="ogsHWfjycBE" data-yt-title="Comment retirer ses gains - tuto Cousin Marc"><img src="yt/ogsHWfjycBE.webp" alt="Comment retirer ses gains - tuto Cousin Marc" loading="lazy"><span class="ytf-play">▶</span></div>
<p style="margin-top:12px"><a href="https://youtu.be/ogsHWfjycBE" rel="nofollow" style="color:var(--gold);font-weight:700">▶️ Regarder sur YouTube</a> &nbsp;·&nbsp; <a href="https://youtube.com/@prossport" rel="nofollow" style="color:var(--gold);font-weight:700">S'abonner à la chaîne</a></p>
<h2>Les moyens de paiement les plus utilisés</h2>
<ul>
<li>Orange Money</li>
<li>MTN Mobile Money (MoMo)</li>
<li>Moov Money</li>
<li>Wave (selon les pays)</li>
<li>Cartes bancaires, et crypto sur certains sites</li>
</ul>
<h2>Comment déposer</h2>
<ol class="steps">
<li><b>Connecte-toi</b> à ton compte sur le site ou l'application.</li>
<li><b>Va dans la section « Dépôt ».</b></li>
<li><b>Choisis ton mobile money</b> (Orange Money, MTN...).</li>
<li><b>Entre le montant</b> puis valide avec le code reçu par SMS.</li>
</ol>
<h2>Comment retirer tes gains</h2>
<ol class="steps">
<li><b>Va dans « Retrait ».</b></li>
<li><b>Choisis le même moyen</b> que pour ton dépôt.</li>
<li><b>Entre le montant</b> et confirme.</li>
</ol>
<h2>Retrait par cryptomonnaie</h2>
<p>Certains sites permettent aussi de retirer en crypto (USDT, Bitcoin, TON...). Pour ça, il te faut un portefeuille crypto (wallet). Dans la section « Retrait », choisis la crypto, colle l'adresse de ton wallet, entre le montant et confirme. C'est souvent rapide, mais vérifie bien l'adresse avant de valider : une erreur d'adresse est irréversible.</p>
<h2>Délais et conseils</h2>
<ul>
<li>Les dépôts sont en général <b>instantanés</b>.</li>
<li>Les retraits prennent de quelques minutes à quelques heures.</li>
<li>Garde le <b>même moyen</b> pour le dépôt et le retrait.</li>
<li>Vérifie ton compte (identité) avant de demander un gros retrait.</li>
</ul>
<h2>Sécurité</h2>
<p>Ne partage jamais ton code de confirmation mobile money ni ton mot de passe. Aucun « agent » sérieux ne te demandera ça en message privé. Méfie-toi des faux comptes qui usurpent mon nom.</p>
<div class="note">⚠️ Réservé aux 18 ans et +. Joue de manière responsable.</div>""",
"cta_slug":"","cta_label":"",
},
{
"slug":"5-conseils-parier-football",
"title":"5 conseils pour mieux parier sur le football",
"date_iso":"2026-06-15","date_fr":"15 juin 2026",
"desc":"5 conseils simples pour parier plus malin sur le foot : budget, cotes, combinés, analyse et jeu responsable. Les bases par Cousin Marc.",
"excerpt":"Parier, c'est d'abord du plaisir. Voici 5 principes simples pour éviter les erreurs classiques et parier plus malin.",
"body":"""<p class="meta">Par Cousin Marc</p>
<p>Parier sur le foot, c'est avant tout du plaisir. Mais quelques principes simples peuvent t'éviter les erreurs les plus courantes. Voici mes 5 conseils.</p>
<h2>1. Fixe-toi un budget</h2>
<p>Décide à l'avance combien tu peux miser sur le mois, et ne dépasse jamais cette somme. Ne parie jamais avec de l'argent dont tu as besoin pour autre chose.</p>
<h2>2. Comprends les cotes</h2>
<p>Une cote, c'est une probabilité. Plus la cote est haute, moins l'événement est probable. Une cote de 1.50 est « plus sûre » qu'une cote de 4.00, mais rapporte moins. Apprends à lire ça avant de miser.</p>
<h2>3. Évite les combinés à rallonge</h2>
<p>Mettre 10 matchs dans un seul coupon, c'est tentant pour la grosse cote, mais il suffit d'un seul match raté pour tout perdre. Les combinés courts (2 à 4 matchs) sont plus réalistes.</p>
<h2>4. Analyse avant de parier</h2>
<p>Regarde la forme des équipes, les blessures, les confrontations passées, le contexte du match. Un pari réfléchi vaut mieux que dix paris au feeling.</p>
<h2>5. Joue de manière responsable</h2>
<p>Le pari n'est pas un moyen de gagner sa vie. Si ça devient une source de stress ou que tu paries pour « te refaire », fais une pause. Lis ma page <a href="jeu-responsable.html">jeu responsable</a>.</p>
<div class="note">⚠️ Réservé aux 18 ans et +. Aucun pronostic n'est garanti.</div>""",
"cta_slug":"","cta_label":"",
},
]

# Correspondance slug FR -> slug EN pour les articles
ARTICLE_FR2EN = {
"comment-sinscrire-1xbet-2026":"how-to-register-1xbet-2026",
"deposer-retirer-paris-afrique":"how-to-withdraw-1xbet-melbet-paripesa",
"5-conseils-parier-football":"5-tips-football-betting",
}

ARTICLE_FR2ES = {
"comment-sinscrire-1xbet-2026":"como-registrarse-1xbet-2026",
"deposer-retirer-paris-afrique":"como-retirar-1xbet-melbet-paripesa",
"5-conseils-parier-football":"5-consejos-apuestas-futbol",
}

ARTICLES_ES = [
{
"slug":"como-registrarse-1xbet-2026","fr_slug":"comment-sinscrire-1xbet-2026",
"title":"Cómo registrarse en 1xBet en 2026 (guía paso a paso)",
"date_iso":"2026-06-17","date_es":"17 de junio de 2026",
"desc":"Guía completa para registrarse en 1xBet en 2026: pasos, código promocional FFN y verificación de la cuenta. Explicado de forma sencilla por Cousin Marc.",
"excerpt":"Abre una cuenta de 1xBet en menos de 5 minutos: el proceso completo paso a paso, con el código promocional para el bono máximo.",
"body":"""<p class="meta">Por Cousin Marc</p>
<p>¿Quieres abrir una cuenta de 1xBet pero no sabes por dónde empezar? Te muestro todo el proceso. Tardarás menos de 5 minutos.</p>
<h2>Lo que necesitas antes de empezar</h2>
<ul>
<li>Un número de teléfono válido</li>
<li>Una dirección de correo electrónico</li>
<li>Un método de pago (Orange Money, MTN MoMo, tarjeta...)</li>
<li>Ser mayor de 18 años</li>
</ul>
<h2>Los pasos del registro</h2>
<ol class="steps">
<li><b>Abre la página de registro</b> de 1xBet con el botón de mi página dedicada.</li>
<li><b>Elige tu país y tu moneda.</b> El bono se adapta automáticamente a tu zona.</li>
<li><b>Rellena tus datos</b>: teléfono, correo y una contraseña segura.</li>
<li><b>Introduce el código promocional <span style="color:var(--gold)">FFN</span></b> en el campo correspondiente, antes de confirmar. Es lo que desbloquea el bono máximo.</li>
<li><b>Confirma tu cuenta</b> y haz tu primer depósito para activar el bono.</li>
</ol>
<h2>🎥 El tutorial en vídeo</h2>
<p>Muestro el registro completo y cómo crear una cuenta auténtica, paso a paso:</p>
<div class="video yt-facade" data-yt="EnBk9p_Akvc" data-yt-title="Cómo registrarse - tutorial Cousin Marc"><img src="yt/EnBk9p_Akvc.webp" alt="Cómo registrarse - tutorial Cousin Marc" loading="lazy"><span class="ytf-play">▶</span></div>
<p style="margin-top:12px"><a href="https://youtu.be/EnBk9p_Akvc" rel="nofollow" style="color:var(--gold);font-weight:700">▶️ Ver en YouTube</a> &nbsp;·&nbsp; <a href="https://youtube.com/@prossport" rel="nofollow" style="color:var(--gold);font-weight:700">Suscribirse al canal</a></p>
<p style="margin-top:10px">📱 Nuevo tutorial de registro 1xBet (versión corta, con el código <b>FFN</b>), elige tu idioma: <a href="https://youtube.com/shorts/SJKZVnmO65M" rel="nofollow" style="color:var(--gold);font-weight:700">🇫🇷 Français</a> &nbsp;·&nbsp; <a href="https://youtube.com/shorts/Gl9BeZE_FxE" rel="nofollow" style="color:var(--gold);font-weight:700">🇬🇧 English</a> &nbsp;·&nbsp; <a href="https://youtube.com/shorts/vUIsSVGUUEE" rel="nofollow" style="color:var(--gold);font-weight:700"><bdi>🇸🇦 العربية</bdi></a></p>
<p style="margin-top:6px">🎬 Guía completa en video (3 min, capítulos + 3 errores a evitar), elige tu idioma: <a href="https://youtu.be/AbdDsUazc_8" rel="nofollow" style="color:var(--gold);font-weight:700">🇫🇷 Français</a> &nbsp;·&nbsp; <a href="https://youtu.be/mb_spbpV_0s" rel="nofollow" style="color:var(--gold);font-weight:700">🇬🇧 English</a> &nbsp;·&nbsp; <a href="https://youtu.be/r0QYlI6IXww" rel="nofollow" style="color:var(--gold);font-weight:700"><bdi>🇸🇦 العربية</bdi></a></p>
<h2>No olvides el código promocional</h2>
<p>El campo «código promocional» aparece durante el registro. Si lo olvidas en ese momento, no podrás añadirlo después. Así que pega bien <b>FFN</b> antes de finalizar. Todos los detalles están en mi página <a href="1xbet-codigo-promocional.html">código promocional 1xBet</a>.</p>
<h2>Verifica tu cuenta desde el principio</h2>
<p>Para retirar tus ganancias más tarde sin bloqueos, recuerda verificar tu identidad en los ajustes de tu cuenta nada más registrarte. Te evita sorpresas desagradables al retirar.</p>
<div class="note">⚠️ Solo mayores de 18 años. Apostar implica riesgos, apuesta solo lo que puedas permitirte perder.</div>""",
"cta_slug":"1xbet-codigo-promocional","cta_label":"Ver el código promocional 1xBet",
},
{
"slug":"como-retirar-1xbet-melbet-paripesa","fr_slug":"deposer-retirer-paris-afrique",
"title":"Cómo retirar tus ganancias en 1xBet, Melbet, Paripesa (Mobile Money + Cripto)",
"date_iso":"2026-06-16","date_es":"16 de junio de 2026",
"desc":"Cómo retirar tus ganancias en 1xBet, Melbet, Paripesa: Mobile Money (Orange Money, MTN, Moov) y criptomonedas, explicado en vídeo por Cousin Marc.",
"excerpt":"Cómo retirar tu dinero en los sitios de apuestas: Mobile Money y cripto, explicado de forma sencilla y en vídeo.",
"body":"""<p class="meta">Por Cousin Marc</p>
<p>Muchos apostadores usan el mobile money o las criptomonedas. Aquí te explico cómo recargar tu cuenta y recuperar tus ganancias, de forma sencilla.</p>
<h2>🎥 El tutorial en vídeo</h2>
<p>Te muestro todo en vídeo: el retiro por Mobile Money (Orange Money, MTN, Moov) y por criptomoneda, paso a paso.</p>
<div class="video yt-facade" data-yt="ogsHWfjycBE" data-yt-title="Cómo retirar ganancias - tutorial Cousin Marc"><img src="yt/ogsHWfjycBE.webp" alt="Cómo retirar ganancias - tutorial Cousin Marc" loading="lazy"><span class="ytf-play">▶</span></div>
<p style="margin-top:12px"><a href="https://youtu.be/ogsHWfjycBE" rel="nofollow" style="color:var(--gold);font-weight:700">▶️ Ver en YouTube</a> &nbsp;·&nbsp; <a href="https://youtube.com/@prossport" rel="nofollow" style="color:var(--gold);font-weight:700">Suscribirse al canal</a></p>
<h2>Los métodos de pago más usados</h2>
<ul>
<li>Orange Money</li>
<li>MTN Mobile Money (MoMo)</li>
<li>Moov Money</li>
<li>Tarjetas bancarias</li>
<li>Criptomonedas en algunos sitios</li>
</ul>
<h2>Cómo depositar</h2>
<ol class="steps">
<li><b>Inicia sesión</b> en tu cuenta en el sitio o la app.</li>
<li><b>Ve a la sección «Depósito».</b></li>
<li><b>Elige tu método</b> (Mobile Money, tarjeta...).</li>
<li><b>Introduce el importe</b> y confirma con el código recibido por SMS.</li>
</ol>
<h2>Cómo retirar tus ganancias</h2>
<ol class="steps">
<li><b>Ve a «Retiro».</b></li>
<li><b>Elige el mismo método</b> que usaste para depositar.</li>
<li><b>Introduce el importe</b> y confirma.</li>
</ol>
<h2>Retiro por criptomoneda</h2>
<p>Algunos sitios permiten retirar en cripto (USDT, Bitcoin, TON...). Para eso necesitas una cartera (wallet). En la sección «Retiro», elige la cripto, pega la dirección de tu wallet, introduce el importe y confirma. Suele ser rápido, pero verifica bien la dirección antes de confirmar: un error de dirección es irreversible.</p>
<h2>Plazos y consejos</h2>
<ul>
<li>Los depósitos suelen ser <b>instantáneos</b>.</li>
<li>Los retiros tardan de unos minutos a unas horas.</li>
<li>Usa el <b>mismo método</b> para depositar y retirar.</li>
<li>Verifica tu cuenta (identidad) antes de pedir un retiro grande.</li>
</ul>
<h2>Seguridad</h2>
<p>Nunca compartas tu código de confirmación ni tu contraseña. Ningún «agente» serio te pedirá eso por mensaje privado. Desconfía de las cuentas falsas que usurpan mi nombre.</p>
<div class="note">⚠️ Solo mayores de 18 años. Juega de forma responsable.</div>""",
"cta_slug":"","cta_label":"",
},
{
"slug":"5-consejos-apuestas-futbol","fr_slug":"5-conseils-parier-football",
"title":"5 consejos para apostar mejor en el fútbol",
"date_iso":"2026-06-15","date_es":"15 de junio de 2026",
"desc":"5 consejos sencillos para apostar de forma más inteligente en el fútbol: presupuesto, cuotas, combinadas, análisis y juego responsable. Lo básico por Cousin Marc.",
"excerpt":"Apostar es ante todo diversión. Aquí tienes 5 principios sencillos para evitar los errores clásicos y apostar mejor.",
"body":"""<p class="meta">Por Cousin Marc</p>
<p>Apostar en el fútbol es ante todo diversión. Pero unos pocos principios sencillos pueden ahorrarte los errores más comunes. Aquí van mis 5 consejos.</p>
<h2>1. Fíjate un presupuesto</h2>
<p>Decide de antemano cuánto puedes apostar al mes, y nunca lo superes. Nunca apuestes con dinero que necesitas para otra cosa.</p>
<h2>2. Entiende las cuotas</h2>
<p>Una cuota es una probabilidad. Cuanto más alta es la cuota, menos probable es el evento. Una cuota de 1.50 es «más segura» que una de 4.00, pero paga menos. Aprende a leer eso antes de apostar.</p>
<h2>3. Evita las combinadas interminables</h2>
<p>Poner 10 partidos en un solo boleto es tentador por la cuota alta, pero basta un partido fallado para perderlo todo. Las combinadas cortas (2 a 4 partidos) son más realistas.</p>
<h2>4. Analiza antes de apostar</h2>
<p>Mira el estado de forma de los equipos, las lesiones, los enfrentamientos pasados, el contexto del partido. Una apuesta pensada vale más que diez apuestas por intuición.</p>
<h2>5. Juega de forma responsable</h2>
<p>Apostar no es una forma de ganarse la vida. Si se convierte en fuente de estrés o apuestas para «recuperar», haz una pausa. Lee mi página <a href="juego-responsable.html">juego responsable</a>.</p>
<div class="note">⚠️ Solo mayores de 18 años. Ningún pronóstico está garantizado.</div>""",
"cta_slug":"","cta_label":"",
},
]

ARTICLE_FR2AR = {
"comment-sinscrire-1xbet-2026":"comment-sinscrire-1xbet-2026-ar",
"deposer-retirer-paris-afrique":"deposer-retirer-paris-afrique-ar",
"5-conseils-parier-football":"5-conseils-parier-football-ar",
}

ARTICLES_AR = [
{
"slug":"comment-sinscrire-1xbet-2026-ar","fr_slug":"comment-sinscrire-1xbet-2026",
"title":"كيفية التسجيل في 1xBet في 2026 (دليل خطوة بخطوة)",
"date_iso":"2026-06-17","date_ar":"17 يونيو 2026",
"desc":"دليل كامل للتسجيل في 1xBet في 2026: الخطوات، الرمز الترويجي FFN والتحقق من الحساب. شرح مبسّط من Cousin Marc.",
"excerpt":"افتح حساب 1xBet في أقل من 5 دقائق: العملية كاملة خطوة بخطوة، مع الرمز الترويجي للحصول على أقصى مكافأة.",
"body":"""<p class="meta">بقلم Cousin Marc</p>
<p>تريد فتح حساب 1xBet لكنك لا تعرف من أين تبدأ؟ سأشرح لك العملية كاملة. تستغرق أقل من 5 دقائق.</p>
<h2>ما تحتاجه قبل البدء</h2>
<ul>
<li>رقم هاتف صالح</li>
<li>عنوان بريد إلكتروني</li>
<li>وسيلة دفع (Orange Money، MTN MoMo، بطاقة بنكية...)</li>
<li>أن يكون عمرك 18 عامًا أو أكثر</li>
</ul>
<h2>خطوات التسجيل</h2>
<ol class="steps">
<li><b>افتح صفحة التسجيل</b> في 1xBet عبر الزر الموجود في صفحتي المخصصة.</li>
<li><b>اختر بلدك وعملتك.</b> تتكيّف المكافأة تلقائيًا مع منطقتك.</li>
<li><b>أدخل بياناتك</b>: الهاتف، البريد الإلكتروني وكلمة مرور قوية.</li>
<li><b>أدخل الرمز الترويجي <span style="color:var(--gold)">FFN</span></b> في الحقل المخصص قبل التأكيد. هو الذي يفعّل أقصى مكافأة.</li>
<li><b>أكّد حسابك</b> ثم قم بإيداعك الأول لتفعيل المكافأة.</li>
</ol>
<h2>🎥 الشرح بالفيديو</h2>
<p>أعرض التسجيل الكامل وكيفية إنشاء حساب صحيح، خطوة بخطوة:</p>
<div class="video yt-facade" data-yt="EnBk9p_Akvc" data-yt-title="كيفية التسجيل - شرح Cousin Marc"><img src="yt/EnBk9p_Akvc.webp" alt="كيفية التسجيل - شرح Cousin Marc" loading="lazy"><span class="ytf-play">▶</span></div>
<p style="margin-top:12px"><a href="https://youtu.be/EnBk9p_Akvc" rel="nofollow" style="color:var(--gold);font-weight:700">▶️ المشاهدة على YouTube</a> &nbsp;·&nbsp; <a href="https://youtube.com/@prossport" rel="nofollow" style="color:var(--gold);font-weight:700">اشترك في القناة</a></p>
<p style="margin-top:10px">📱 شرح جديد للتسجيل في 1xBet (نسخة قصيرة مع الرمز <b>FFN</b>)، اختر لغتك : <a href="https://youtube.com/shorts/SJKZVnmO65M" rel="nofollow" style="color:var(--gold);font-weight:700">🇫🇷 Français</a> &nbsp;·&nbsp; <a href="https://youtube.com/shorts/Gl9BeZE_FxE" rel="nofollow" style="color:var(--gold);font-weight:700">🇬🇧 English</a> &nbsp;·&nbsp; <a href="https://youtube.com/shorts/vUIsSVGUUEE" rel="nofollow" style="color:var(--gold);font-weight:700"><bdi>🇸🇦 العربية</bdi></a></p>
<p style="margin-top:6px">🎬 الدليل الكامل بالفيديو (3 دقائق، فصول + 3 أخطاء يجب تجنبها)، اختر لغتك : <a href="https://youtu.be/AbdDsUazc_8" rel="nofollow" style="color:var(--gold);font-weight:700">🇫🇷 Français</a> &nbsp;·&nbsp; <a href="https://youtu.be/mb_spbpV_0s" rel="nofollow" style="color:var(--gold);font-weight:700">🇬🇧 English</a> &nbsp;·&nbsp; <a href="https://youtu.be/r0QYlI6IXww" rel="nofollow" style="color:var(--gold);font-weight:700"><bdi>🇸🇦 العربية</bdi></a></p>
<h2>لا تنسَ الرمز الترويجي</h2>
<p>يظهر حقل «الرمز الترويجي» أثناء التسجيل. إذا نسيته في تلك اللحظة، لن تتمكن من إضافته لاحقًا. لذا أدخل <b>FFN</b> قبل إنهاء التسجيل. كل التفاصيل في صفحتي <a href="1xbet-promo-ar.html">الرمز الترويجي 1xBet</a>.</p>
<h2>تحقق من حسابك من البداية</h2>
<p>لسحب أرباحك لاحقًا دون عوائق، تذكّر التحقق من هويتك في إعدادات حسابك فور التسجيل. هذا يجنّبك المفاجآت غير السارة عند السحب.</p>
<div class="note">⚠️ للبالغين فقط (18 عامًا فأكثر). المراهنة تنطوي على مخاطر، راهن فقط بما يمكنك تحمّل خسارته.</div>""",
"cta_slug":"1xbet-promo-ar","cta_label":"عرض الرمز الترويجي 1xBet",
},
{
"slug":"deposer-retirer-paris-afrique-ar","fr_slug":"deposer-retirer-paris-afrique",
"title":"كيفية سحب أرباحك على 1xBet، Melbet، Paripesa (Mobile Money + العملات الرقمية)",
"date_iso":"2026-06-16","date_ar":"16 يونيو 2026",
"desc":"كيفية سحب أرباحك على 1xBet، Melbet، Paripesa: Mobile Money والعملات الرقمية، مشروح بالفيديو من Cousin Marc.",
"excerpt":"كيفية سحب أموالك من مواقع المراهنات: Mobile Money والعملات الرقمية، بشرح مبسّط وبالفيديو.",
"body":"""<p class="meta">بقلم Cousin Marc</p>
<p>يستخدم الكثير من المراهنين المحافظ الإلكترونية أو العملات الرقمية. إليك كيفية شحن حسابك واسترداد أرباحك ببساطة.</p>
<h2>🎥 الشرح بالفيديو</h2>
<p>أعرض لك كل شيء بالفيديو: السحب عبر Mobile Money وعبر العملات الرقمية، خطوة بخطوة.</p>
<div class="video yt-facade" data-yt="ogsHWfjycBE" data-yt-title="كيفية سحب الأرباح - شرح Cousin Marc"><img src="yt/ogsHWfjycBE.webp" alt="كيفية سحب الأرباح - شرح Cousin Marc" loading="lazy"><span class="ytf-play">▶</span></div>
<p style="margin-top:12px"><a href="https://youtu.be/ogsHWfjycBE" rel="nofollow" style="color:var(--gold);font-weight:700">▶️ المشاهدة على YouTube</a> &nbsp;·&nbsp; <a href="https://youtube.com/@prossport" rel="nofollow" style="color:var(--gold);font-weight:700">اشترك في القناة</a></p>
<h2>وسائل الدفع الأكثر استخدامًا</h2>
<ul>
<li>Orange Money</li>
<li>MTN Mobile Money (MoMo)</li>
<li>Moov Money</li>
<li>البطاقات البنكية</li>
<li>العملات الرقمية على بعض المواقع</li>
</ul>
<h2>كيفية الإيداع</h2>
<ol class="steps">
<li><b>سجّل الدخول</b> إلى حسابك على الموقع أو التطبيق.</li>
<li><b>اذهب إلى قسم «الإيداع».</b></li>
<li><b>اختر وسيلتك</b> (Mobile Money، بطاقة...).</li>
<li><b>أدخل المبلغ</b> ثم أكّد بالرمز المستلَم عبر الرسائل القصيرة.</li>
</ol>
<h2>كيفية سحب أرباحك</h2>
<ol class="steps">
<li><b>اذهب إلى «السحب».</b></li>
<li><b>اختر نفس الوسيلة</b> التي استخدمتها للإيداع.</li>
<li><b>أدخل المبلغ</b> وأكّد.</li>
</ol>
<h2>السحب بالعملات الرقمية</h2>
<p>تتيح بعض المواقع السحب بالعملات الرقمية (USDT، Bitcoin، TON...). لذلك تحتاج إلى محفظة. في قسم «السحب»، اختر العملة، الصق عنوان محفظتك، أدخل المبلغ وأكّد. غالبًا ما يكون سريعًا، لكن تحقق جيدًا من العنوان قبل التأكيد: خطأ في العنوان لا يمكن التراجع عنه.</p>
<h2>المدد والنصائح</h2>
<ul>
<li>الإيداعات عادةً <b>فورية</b>.</li>
<li>عمليات السحب تستغرق من دقائق إلى ساعات.</li>
<li>استخدم <b>نفس الوسيلة</b> للإيداع والسحب.</li>
<li>تحقق من حسابك (الهوية) قبل طلب سحب كبير.</li>
</ul>
<h2>الأمان</h2>
<p>لا تشارك أبدًا رمز التأكيد أو كلمة المرور. لا يطلب منك أي «وكيل» جاد ذلك عبر رسالة خاصة. احذر من الحسابات المزيفة التي تنتحل اسمي.</p>
<div class="note">⚠️ للبالغين فقط (18 عامًا فأكثر). العب بمسؤولية.</div>""",
"cta_slug":"","cta_label":"",
},
{
"slug":"5-conseils-parier-football-ar","fr_slug":"5-conseils-parier-football",
"title":"5 نصائح للمراهنة بذكاء على كرة القدم",
"date_iso":"2026-06-15","date_ar":"15 يونيو 2026",
"desc":"5 نصائح بسيطة للمراهنة بذكاء على كرة القدم: الميزانية، الاحتمالات، المركّبات، التحليل والمراهنة المسؤولة. الأساسيات من Cousin Marc.",
"excerpt":"المراهنة متعة قبل كل شيء. إليك 5 مبادئ بسيطة لتجنّب الأخطاء الشائعة والمراهنة بذكاء.",
"body":"""<p class="meta">بقلم Cousin Marc</p>
<p>المراهنة على كرة القدم متعة قبل كل شيء. لكن بعض المبادئ البسيطة قد تجنّبك أكثر الأخطاء شيوعًا. إليك نصائحي الخمس.</p>
<h2>1. حدّد ميزانية</h2>
<p>قرّر مسبقًا كم يمكنك أن تراهن شهريًا، ولا تتجاوز هذا المبلغ أبدًا. لا تراهن أبدًا بمال تحتاجه لشيء آخر.</p>
<h2>2. افهم الاحتمالات</h2>
<p>الاحتمال هو احتمالية. كلما ارتفع الاحتمال، قلّ ترجيح وقوع الحدث. احتمال 1.50 «أكثر أمانًا» من احتمال 4.00، لكنه يربح أقل. تعلّم قراءة ذلك قبل المراهنة.</p>
<h2>3. تجنّب المركّبات الطويلة</h2>
<p>وضع 10 مباريات في قسيمة واحدة مغرٍ بسبب الاحتمال الكبير، لكن خسارة مباراة واحدة تكفي لخسارة كل شيء. المركّبات القصيرة (من 2 إلى 4 مباريات) أكثر واقعية.</p>
<h2>4. حلّل قبل المراهنة</h2>
<p>انظر إلى حالة الفرق، الإصابات، المواجهات السابقة، سياق المباراة. رهان مدروس خير من عشرة رهانات بالحدس.</p>
<h2>5. العب بمسؤولية</h2>
<p>المراهنة ليست وسيلة لكسب العيش. إذا أصبحت مصدر توتر أو راهنت كي «تعوّض» خسارتك، توقّف قليلًا. اقرأ صفحتي <a href="jeu-responsable-ar.html">المراهنة المسؤولة</a>.</p>
<div class="note">⚠️ للبالغين فقط (18 عامًا فأكثر). لا يوجد توقّع مضمون.</div>""",
"cta_slug":"","cta_label":"",
},
]

ARTICLES_EN = [
{
"slug":"how-to-register-1xbet-2026","fr_slug":"comment-sinscrire-1xbet-2026",
"title":"How to Register on 1xBet in 2026 (Step-by-Step Guide)",
"date_iso":"2026-06-17","date_en":"June 17, 2026",
"desc":"Complete guide to register on 1xBet in 2026: steps, promo code FFN and account verification. Explained simply by Cousin Marc.",
"excerpt":"Open a 1xBet account in under 5 minutes: the full step-by-step process, with the promo code for the maximum bonus.",
"body":"""<p class="meta">By Cousin Marc</p>
<p>Want to open a 1xBet account but don't know where to start? Let me walk you through the whole process. It takes less than 5 minutes.</p>
<h2>What you need before you start</h2>
<ul>
<li>A valid phone number</li>
<li>An email address</li>
<li>A payment method (Orange Money, MTN MoMo, Moov Money, card...)</li>
<li>To be 18 or older</li>
</ul>
<h2>The registration steps</h2>
<ol class="steps">
<li><b>Open the 1xBet registration page</b> using the button on my dedicated page.</li>
<li><b>Choose your country and currency.</b> The bonus adapts automatically to your region.</li>
<li><b>Fill in your details</b>: phone, email and a strong password.</li>
<li><b>Enter the promo code <span style="color:var(--gold)">FFN</span></b> in the dedicated field before confirming. This is what unlocks the maximum bonus.</li>
<li><b>Confirm your account</b> then make your first deposit to activate the bonus.</li>
</ol>
<h2>🎥 Video tutorial</h2>
<p>I show the full registration and how to create a genuine account, step by step:</p>
<div class="video yt-facade" data-yt="mb_spbpV_0s" data-yt-title="How to register - Cousin Marc tutorial"><img src="yt/mb_spbpV_0s.webp" alt="How to register - Cousin Marc tutorial" loading="lazy"><span class="ytf-play">▶</span></div>
<p style="margin-top:12px"><a href="https://youtu.be/mb_spbpV_0s" rel="nofollow" style="color:var(--gold);font-weight:700">▶️ Watch on YouTube</a> &nbsp;·&nbsp; <a href="https://youtube.com/@prossport" rel="nofollow" style="color:var(--gold);font-weight:700">Subscribe to the channel</a></p>
<p style="margin-top:10px">📱 New 1xBet sign-up tutorial (short version, with code <b>FFN</b>), pick your language: <a href="https://youtube.com/shorts/SJKZVnmO65M" rel="nofollow" style="color:var(--gold);font-weight:700">🇫🇷 Français</a> &nbsp;·&nbsp; <a href="https://youtube.com/shorts/Gl9BeZE_FxE" rel="nofollow" style="color:var(--gold);font-weight:700">🇬🇧 English</a> &nbsp;·&nbsp; <a href="https://youtube.com/shorts/vUIsSVGUUEE" rel="nofollow" style="color:var(--gold);font-weight:700"><bdi>🇸🇦 العربية</bdi></a></p>
<p style="margin-top:6px">🎬 Full video guide (3 min, chapters + 3 mistakes to avoid), pick your language: <a href="https://youtu.be/AbdDsUazc_8" rel="nofollow" style="color:var(--gold);font-weight:700">🇫🇷 Français</a> &nbsp;·&nbsp; <a href="https://youtu.be/mb_spbpV_0s" rel="nofollow" style="color:var(--gold);font-weight:700">🇬🇧 English</a> &nbsp;·&nbsp; <a href="https://youtu.be/r0QYlI6IXww" rel="nofollow" style="color:var(--gold);font-weight:700"><bdi>🇸🇦 العربية</bdi></a></p>
<h2>Don't forget the promo code</h2>
<p>The "promo code" field appears during registration. If you forget it at that moment, you cannot add it afterwards. So make sure to paste <b>FFN</b> before finalizing. All the details are on my <a href="1xbet-promo-code.html">1xBet promo code</a> page.</p>
<h2>Verify your account from the start</h2>
<p>To withdraw your winnings later without any blocks, remember to verify your identity in your account settings right after signing up. It saves you nasty surprises at withdrawal time.</p>
<div class="note">⚠️ 18+ only. Betting involves risk, only stake what you can afford to lose.</div>""",
"cta_slug":"1xbet-promo-code","cta_label":"See the 1xBet promo code",
},
{
"slug":"how-to-withdraw-1xbet-melbet-paripesa","fr_slug":"deposer-retirer-paris-afrique",
"title":"How to Withdraw Your Winnings on 1xBet, Melbet, Paripesa (Mobile Money + Crypto)",
"date_iso":"2026-06-16","date_en":"June 16, 2026",
"desc":"How to withdraw your winnings on 1xBet, Melbet, Paripesa in Africa: Mobile Money (Orange Money, MTN, Moov) and cryptocurrency, explained on video by Cousin Marc.",
"excerpt":"How to withdraw your money on betting sites in Africa: Mobile Money and crypto, explained simply and on video.",
"body":"""<p class="meta">By Cousin Marc</p>
<p>In Africa, most bettors use mobile money. Here's how to fund your account and get your winnings out, simply.</p>
<h2>🎥 Video tutorial</h2>
<p>I show you everything on video: withdrawal by Mobile Money (Orange Money, MTN, Moov) and by cryptocurrency, step by step.</p>
<div class="video yt-facade" data-yt="ogsHWfjycBE" data-yt-title="How to withdraw winnings - Cousin Marc tutorial"><img src="yt/ogsHWfjycBE.webp" alt="How to withdraw winnings - Cousin Marc tutorial" loading="lazy"><span class="ytf-play">▶</span></div>
<p style="margin-top:12px"><a href="https://youtu.be/ogsHWfjycBE" rel="nofollow" style="color:var(--gold);font-weight:700">▶️ Watch on YouTube</a> &nbsp;·&nbsp; <a href="https://youtube.com/@prossport" rel="nofollow" style="color:var(--gold);font-weight:700">Subscribe to the channel</a></p>
<h2>The most used payment methods</h2>
<ul>
<li>Orange Money</li>
<li>MTN Mobile Money (MoMo)</li>
<li>Moov Money</li>
<li>Wave (depending on country)</li>
<li>Bank cards, and crypto on some sites</li>
</ul>
<h2>How to deposit</h2>
<ol class="steps">
<li><b>Log in</b> to your account on the site or the app.</li>
<li><b>Go to the "Deposit" section.</b></li>
<li><b>Choose your mobile money</b> (Orange Money, MTN...).</li>
<li><b>Enter the amount</b> then confirm with the code received by SMS.</li>
</ol>
<h2>How to withdraw your winnings</h2>
<ol class="steps">
<li><b>Go to "Withdrawal".</b></li>
<li><b>Choose the same method</b> you used for your deposit.</li>
<li><b>Enter the amount</b> and confirm.</li>
</ol>
<h2>Withdrawal by cryptocurrency</h2>
<p>Some sites also let you withdraw in crypto (USDT, Bitcoin, TON...). For that, you need a crypto wallet. In the "Withdrawal" section, choose the crypto, paste your wallet address, enter the amount and confirm. It's often fast, but double-check the address before confirming: an address mistake is irreversible.</p>
<h2>Timing and tips</h2>
<ul>
<li>Deposits are generally <b>instant</b>.</li>
<li>Withdrawals take from a few minutes to a few hours.</li>
<li>Keep the <b>same method</b> for deposit and withdrawal.</li>
<li>Verify your account (identity) before requesting a large withdrawal.</li>
</ul>
<h2>Security</h2>
<p>Never share your mobile money confirmation code or your password. No serious "agent" will ever ask you for that in a private message. Beware of fake accounts impersonating my name.</p>
<div class="note">⚠️ 18+ only. Play responsibly.</div>""",
"cta_slug":"","cta_label":"",
},
{
"slug":"5-tips-football-betting","fr_slug":"5-conseils-parier-football",
"title":"5 Tips to Bet Smarter on Football",
"date_iso":"2026-06-15","date_en":"June 15, 2026",
"desc":"5 simple tips to bet smarter on football: budget, odds, accumulators, analysis and responsible gambling. The basics by Cousin Marc.",
"excerpt":"Betting is first about fun. Here are 5 simple principles to avoid the classic mistakes and bet smarter.",
"body":"""<p class="meta">By Cousin Marc</p>
<p>Betting on football is first and foremost about fun. But a few simple principles can save you from the most common mistakes. Here are my 5 tips.</p>
<h2>1. Set yourself a budget</h2>
<p>Decide in advance how much you can stake for the month, and never go over it. Never bet with money you need for something else.</p>
<h2>2. Understand the odds</h2>
<p>Odds represent a probability. The higher the odds, the less likely the event. Odds of 1.50 are "safer" than odds of 4.00, but pay less. Learn to read that before staking.</p>
<h2>3. Avoid endless accumulators</h2>
<p>Putting 10 matches in a single slip is tempting for the big odds, but a single missed match loses everything. Short accumulators (2 to 4 matches) are more realistic.</p>
<h2>4. Analyze before betting</h2>
<p>Look at team form, injuries, past head-to-heads, the match context. One thoughtful bet beats ten gut-feeling bets.</p>
<h2>5. Play responsibly</h2>
<p>Betting is not a way to make a living. If it becomes a source of stress or you bet to "win it back", take a break. Read my <a href="responsible-gambling.html">responsible gambling</a> page.</p>
<div class="note">⚠️ 18+ only. No prediction is guaranteed.</div>""",
"cta_slug":"","cta_label":"",
},
]

ICONS = {
"Telegram":'<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M21.9 4.3 18.6 19.1c-.2 1-.9 1.3-1.8.8l-4.9-3.6-2.4 2.3c-.3.3-.5.5-1 .5l.3-4.9 9-8.1c.4-.3-.1-.5-.6-.2L6.8 13.5l-4.8-1.5c-1-.3-1-1 .2-1.5l18.8-7.2c.9-.3 1.6.2 1.3 1z"/></svg>',
"WhatsApp":'<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.5 15.3L2 22l4.8-1.5A10 10 0 1 0 12 2zm5.5 14.1c-.2.7-1.4 1.3-2 1.4-.5.1-1.1.1-1.8-.1-.4-.1-1-.3-1.7-.6-3-1.3-4.9-4.3-5-4.5-.2-.2-1.2-1.6-1.2-3s.7-2.1 1-2.4c.2-.3.5-.4.7-.4h.5c.2 0 .4 0 .6.5l.8 1.9c.1.2.1.3 0 .5l-.4.6c-.2.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.4 2.4 1.5.2.1.4.1.6-.1l.8-1c.2-.2.3-.2.6-.1l1.9.9c.3.1.5.2.6.4.1.2.1.7-.1 1.4z"/></svg>',
"YouTube":'<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M23 7.5c-.3-1-1-1.8-2-2C19 5 12 5 12 5s-7 0-9 .5c-1 .2-1.7 1-2 2C.5 9.5.5 12 .5 12s0 2.5.5 4.5c.3 1 1 1.8 2 2C5 19 12 19 12 19s7 0 9-.5c1-.2 1.7-1 2-2 .5-2 .5-4.5.5-4.5s0-2.5-.5-4.5zM9.8 15.3V8.7l5.7 3.3-5.7 3.3z"/></svg>',
"Facebook":'<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.5h-1.2c-1.2 0-1.6.8-1.6 1.5V12h2.7l-.4 2.9h-2.3v7A10 10 0 0 0 22 12z"/></svg>',
"Instagram":'<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M12 4.5c2.5 0 2.8 0 3.8.1.9 0 1.4.2 1.7.3.4.2.7.4 1 .7.3.3.5.6.7 1 .1.3.3.8.3 1.7.1 1 .1 1.3.1 3.7s0 2.7-.1 3.7c0 .9-.2 1.4-.3 1.7-.2.4-.4.7-.7 1-.3.3-.6.5-1 .7-.3.1-.8.3-1.7.3-1 .1-1.3.1-3.8.1s-2.8 0-3.8-.1c-.9 0-1.4-.2-1.7-.3-.4-.2-.7-.4-1-.7-.3-.3-.5-.6-.7-1-.1-.3-.3-.8-.3-1.7-.1-1-.1-1.3-.1-3.7s0-2.7.1-3.7c0-.9.2-1.4.3-1.7.2-.4.4-.7.7-1 .3-.3.6-.5 1-.7.3-.1.8-.3 1.7-.3 1-.1 1.3-.1 3.8-.1zM12 8.1a3.9 3.9 0 1 0 0 7.8 3.9 3.9 0 0 0 0-7.8zm0 6.4a2.5 2.5 0 1 1 0-5 2.5 2.5 0 0 1 0 5zm4-6.6a.9.9 0 1 1-1.8 0 .9.9 0 0 1 1.8 0z"/></svg>',
"TikTok":'<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M16.6 5.82A4.28 4.28 0 0 1 15.54 3h-3.09v12.4a2.59 2.59 0 0 1-2.59 2.5 2.6 2.6 0 0 1-2.59-2.6 2.6 2.6 0 0 1 3.38-2.48V9.66a5.73 5.73 0 0 0-.79-.05 5.68 5.68 0 0 0-5.68 5.68A5.68 5.68 0 0 0 9.86 21a5.68 5.68 0 0 0 5.68-5.68V9.01a7.33 7.33 0 0 0 4.3 1.38V7.3a4.3 4.3 0 0 1-3.24-1.48z"/></svg>',
"Snapchat":'<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M12 2.5c2.5 0 4.2 1.8 4.3 4.3 0 .6 0 1.1-.1 1.7.3.2.7.2 1 0 .2-.1.4-.1.6-.1.5 0 .8.4.8.8 0 .5-.4.7-.9 1-.5.2-1 .4-1.1.7-.1.3.1.6.3.9.6 1 1.7 1.8 2.8 2.1.3.1.6.3.6.6 0 .6-1.1 1-1.9 1.1-.2 0-.3.2-.4.4-.1.3-.1.6-.4.7-.2.1-.5.1-.8.1-.5 0-1 0-1.5.2-.5.2-1 .7-1.9.7s-1.4-.5-1.9-.7c-.5-.2-1-.2-1.5-.2-.4 0-.6 0-.8-.1-.3-.1-.3-.4-.4-.7-.1-.2-.2-.4-.4-.4-.8-.1-1.9-.5-1.9-1.1 0-.3.2-.5.6-.6 1.1-.3 2.2-1.1 2.8-2.1.2-.3.4-.6.3-.9-.1-.3-.6-.5-1.1-.7-.5-.3-.9-.5-.9-1 0-.4.4-.8.9-.8.2 0 .4 0 .6.1.3.2.7.2 1 0-.1-.6-.1-1.1-.1-1.7C7.8 4.3 9.5 2.5 12 2.5z"/></svg>',
}

CSS = """
/* ==========================================================
   COUSIN MARC — design 2026 « clair & pro »
   Blanc · noir · vert. Mobile d'abord.
   ========================================================== */
:root{
  --bg:#ffffff;--soft:#f4f6f3;--soft2:#eef1ed;
  --ink:#0a0d0b;--ink2:#2a302c;--muted:#5d6862;--line:#e3e7e4;
  --green:#2563eb;--green-d:#1d4ed8;--green-ink:#1d4ed8;--green-soft:#eef4ff;
  --red:#e5322d;--radius:18px;
  --shadow:0 1px 2px rgba(10,13,11,.04),0 8px 24px rgba(10,13,11,.06);
  --shadow-lg:0 2px 4px rgba(10,13,11,.04),0 24px 60px rgba(10,13,11,.10);
  --display:"Bricolage Grotesque",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
  --sans:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  /* anciens noms (styles en ligne du generateur) remappes sur le theme clair */
  --pitch:#ffffff;--pitch-deep:var(--soft);--gold:var(--green-ink);--gold-deep:var(--green-d);
  --orange:#ff6b2c;--mist:var(--muted);--floodlight:var(--ink);--turf:var(--green-soft);
  --text2:var(--ink2);--home-green:var(--green-ink);
}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth;background:var(--bg);-webkit-text-size-adjust:100%}
body{font-family:var(--sans);background:var(--bg);color:var(--ink);font-size:16px;line-height:1.65;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
img{max-width:100%}
a{color:inherit}
p{color:var(--ink2)}
b,strong{color:var(--ink);font-weight:700}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
main.wrap{max-width:880px}
h1,h2,h3,h4{font-family:var(--display);color:var(--ink);letter-spacing:-.025em;line-height:1.1}
h1{font-size:clamp(36px,6.4vw,64px);font-weight:800}
h2{font-size:clamp(24px,3.6vw,32px);font-weight:800;margin-bottom:14px;display:flex;align-items:center;gap:12px;flex-wrap:wrap}
h3{font-size:20px;font-weight:700}
.hl{color:var(--green-ink);background:linear-gradient(180deg,transparent 62%,rgba(37,99,235,.22) 62%);padding:0 .06em}
.muted{color:var(--muted)}
::selection{background:rgba(37,99,235,.25)}
:focus-visible{outline:3px solid var(--green);outline-offset:2px;border-radius:6px}

/* ---------- BARRE DE NAVIGATION ---------- */
nav.top{position:sticky;top:0;z-index:60;background:rgba(255,255,255,.88);backdrop-filter:saturate(1.6) blur(14px);-webkit-backdrop-filter:saturate(1.6) blur(14px);border-bottom:1px solid var(--line)}
nav.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:64px}
nav.top .logo{display:flex;align-items:center;gap:9px;text-decoration:none;font-family:var(--display);font-weight:800;font-size:20px;letter-spacing:-.03em;color:var(--ink);white-space:nowrap}
nav.top .logo .dot{width:12px;height:12px;border-radius:50%;background:var(--green);box-shadow:0 0 0 4px var(--green-soft)}
nav.top .logo b{color:var(--green-ink)}
[dir="rtl"] nav.top .logo{direction:ltr}
/* ---------- BANDEAU DEFILANT + BANDE AFRIQUE ---------- */
.ticker{position:relative;background:linear-gradient(90deg,#1d4ed8,#2563eb 50%,#1d4ed8);color:#fff;overflow:hidden;white-space:nowrap;font-size:13px;font-weight:700;line-height:1;direction:ltr}
.ticker::after{content:"";position:absolute;left:0;right:0;bottom:0;height:3px;background:linear-gradient(90deg,#16a34a 0 33.34%,#dc2626 33.34% 66.67%,#facc15 66.67%)}
.ticker-track{display:inline-flex;padding:10px 0 12px;animation:tickmove 42s linear infinite;will-change:transform}
.ticker:hover .ticker-track{animation-play-state:paused}
.ticker a{color:#fff;text-decoration:none;padding:0 22px;unicode-bidi:plaintext}
.ticker a:hover{text-decoration:underline}
.ticker a+a::before{content:"";display:inline-block;width:5px;height:5px;border-radius:50%;background:#facc15;margin:0 22px 1px -22px;vertical-align:middle}
@keyframes tickmove{from{transform:translateX(0)}to{transform:translateX(-50%)}}
@media(prefers-reduced-motion:reduce){.ticker-track{animation:none}.ticker{overflow-x:auto}}
/* code promo FFN qui brille doucement + cartes qui se soulevent */
.tcode,.codebox .code{background-image:linear-gradient(100deg,transparent 30%,rgba(255,255,255,.75) 50%,transparent 70%);background-size:220% 100%;background-repeat:no-repeat;background-position:-120% 0;animation:ffnshine 4.5s ease-in-out infinite}
@keyframes ffnshine{0%,55%{background-position:-120% 0}100%{background-position:220% 0}}
@media(prefers-reduced-motion:reduce){.tcode,.codebox .code{animation:none}}
.tcard,.bkrow,.mcard{transition:transform .18s,box-shadow .18s}
@media(hover:hover){.tcard:hover,.mcard:hover{transform:translateY(-3px);box-shadow:var(--shadow-lg)}}
.related a.flagc{border-left:5px solid var(--fc,#2563eb)}
.related a.flagc .bk::before{content:attr(data-flag) " ";font-size:20px}
.toplinks{display:none;align-items:center;gap:4px;list-style:none}
.toplinks a{display:block;text-decoration:none;font-weight:600;font-size:14.5px;color:var(--ink2);padding:8px 12px;border-radius:999px;transition:background .15s,color .15s}
.toplinks a:hover{background:var(--soft);color:var(--ink)}
.toplinks a.vip{background:var(--ink);color:#fff;padding:8px 16px}
.topcart{position:relative;display:inline-flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:50%;background:var(--soft);text-decoration:none;font-size:19px}
.topcart[hidden]{display:none}
.topcart span{position:absolute;top:-4px;right:-4px;min-width:18px;height:18px;border-radius:9px;background:#e0a800;color:#0b1a3a;font-size:11px;font-weight:800;display:flex;align-items:center;justify-content:center}
.toplinks a.vip:hover{background:#000}
.toplang{display:none;gap:2px;list-style:none;margin-left:6px;padding-left:10px;border-left:1px solid var(--line)}
.toplang a{display:block;font-size:13px;font-weight:700;letter-spacing:.04em;text-decoration:none;color:var(--muted);padding:6px 7px;border-radius:8px}
.toplang a:hover{color:var(--ink);background:var(--soft)}
.navright{display:flex;align-items:center;gap:4px}
.burger{width:44px;height:44px;border:1px solid var(--line);background:#fff;border-radius:12px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;cursor:pointer}
.burger span{display:block;width:18px;height:2px;background:var(--ink);border-radius:2px}
@media(min-width:960px){.toplinks,.toplang{display:flex}}

/* panneau mobile */
.navmask{position:fixed;inset:0;background:rgba(10,13,11,.35);opacity:0;pointer-events:none;transition:opacity .2s;z-index:90}
.navmask.open{opacity:1;pointer-events:auto}
.navpanel{position:fixed;top:0;right:0;bottom:0;width:min(340px,88vw);background:#fff;z-index:100;transform:translateX(105%);transition:transform .25s ease;display:flex;flex-direction:column;padding:20px;box-shadow:var(--shadow-lg);overflow-y:auto}
[dir="rtl"] .navpanel{right:auto;left:0;transform:translateX(-105%)}
.navpanel.open{transform:none}
.navpanel-head{font-family:var(--display);font-weight:800;font-size:22px;padding:6px 6px 16px;border-bottom:1px solid var(--line);margin-bottom:10px}
.navpanel-links{display:flex;flex-direction:column;gap:2px}
.navpanel-links a{display:flex;align-items:center;gap:12px;padding:13px 10px;border-radius:12px;text-decoration:none;font-weight:600;font-size:16px;color:var(--ink)}
.navpanel-links a:hover,.navpanel-links a.active{background:var(--green-soft);color:var(--green-ink)}
.navpanel-links .ic{width:24px;text-align:center}
.navpanel-lang{margin-top:auto;padding-top:16px;border-top:1px solid var(--line)}
.langrow{display:flex;gap:8px;list-style:none;flex-wrap:wrap}
.langlink{display:inline-block;text-decoration:none;font-weight:700;font-size:13px;padding:8px 14px;border:1px solid var(--line);border-radius:999px;color:var(--ink2)}
.langlink:hover{border-color:var(--ink);color:var(--ink)}

/* ---------- BANDEAU VIDEO ---------- */
.ytbar{display:flex;align-items:center;gap:14px;margin:18px auto 0;max-width:880px;padding:10px;border:1px solid var(--line);border-radius:16px;background:#fff}
.ytthumb{position:relative;flex:0 0 auto;width:112px;border-radius:10px;overflow:hidden;display:block;line-height:0}
.ytthumb img{width:112px;height:64px;object-fit:cover;display:block}
.ytplay{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:18px;color:#fff;background:rgba(0,0,0,.28)}
.ytinfo{flex:1;min-width:0;display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
.yttitle{font-weight:700;font-size:14.5px;color:var(--ink)}
.ytsub{display:inline-block;background:var(--red);color:#fff;font-weight:700;font-size:13px;padding:8px 14px;border-radius:999px;text-decoration:none;white-space:nowrap}

/* ---------- HERO DES PAGES ---------- */
.hero{position:relative;padding:56px 0 48px;background:
  radial-gradient(900px 420px at 92% -10%,rgba(37,99,235,.13),transparent 60%),
  linear-gradient(180deg,var(--soft),#fff);border-bottom:1px solid var(--line)}
.hero .wrap{max-width:1120px}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-size:13px;font-weight:600;color:var(--muted);margin-bottom:16px}
.eyebrow::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--green)}
.hero h1{margin-bottom:16px}
.hero .sub{font-size:18px;max-width:560px;color:var(--ink2)}
.hero .btnrow{justify-content:flex-start}
@media(min-width:900px){
  .hero .wrap:has(.codebox){display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);column-gap:56px;align-items:center}
  .hero .wrap:has(.codebox)>*{grid-column:1}
  .hero .wrap:has(.codebox)>.codebox{grid-column:2;grid-row:1 / span 5;margin:0}
}
.hero-points{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px;list-style:none}
.hero-point{font-size:13px;font-weight:600;padding:7px 12px;border-radius:999px;background:#fff;border:1px solid var(--line)}
.combadge{display:inline-block;margin-top:16px;font-size:14px;padding:8px 14px;border-radius:999px;background:#fff;border:1px solid var(--line)}

/* ---------- CARTE CODE PROMO ---------- */
.codebox{position:relative;margin:28px 0 0;background:#fff;border:1px solid var(--line);border-radius:24px;padding:26px 24px 22px;box-shadow:var(--shadow-lg);text-align:center;max-width:460px}
.codebox .lab{display:block;font-size:13px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}
.codebox .code{margin:14px 0 10px;font-family:var(--display);font-weight:800;font-size:clamp(44px,9vw,64px);letter-spacing:.08em;line-height:1;color:var(--ink);background:var(--green-soft);border:2px dashed var(--green);border-radius:16px;padding:18px 10px}
.codebox small{display:block;font-size:13px;color:var(--muted)}
.stamp{display:inline-block;margin-bottom:12px;font-size:13px;font-weight:700;color:var(--green-ink);background:var(--green-soft);border-radius:999px;padding:5px 12px}
.stamp br{display:none}
.stamp .st-txt::before{content:"✓ "}
.copybtn{margin-top:16px;width:100%;cursor:pointer;font:inherit;font-weight:700;font-size:16px;color:#fff;background:var(--ink);border:none;border-radius:14px;padding:15px 18px;transition:transform .1s,background .15s}
.copybtn:hover{background:#000}
.copybtn:active{transform:scale(.98)}
.reg{margin-top:12px;font-size:14px;color:var(--ink2)}

/* ---------- BOUTONS ---------- */
.btnrow{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:24px}
.cta{display:inline-flex;align-items:center;justify-content:center;gap:8px;text-decoration:none;font-weight:700;font-size:15.5px;color:#fff;background:var(--green);border:1px solid var(--green);border-radius:14px;padding:14px 22px;transition:background .15s,transform .1s,box-shadow .15s;box-shadow:0 6px 18px rgba(37,99,235,.25)}
.cta:hover{background:#1d4ed8;box-shadow:0 8px 24px rgba(37,99,235,.35)}
.cta:active{transform:scale(.98)}
.cta.alt{background:#fff;color:var(--ink);border-color:var(--line);box-shadow:none}
.cta.alt:hover{border-color:var(--ink)}

/* ---------- AFFICHE ---------- */
.wrap>a>picture img,picture img{border-radius:20px!important;box-shadow:var(--shadow-lg)!important;border:1px solid var(--line)!important}

/* ---------- SECTIONS DE CONTENU ---------- */
main.wrap>section,main>section{padding:44px 0;border-bottom:1px solid var(--line)}
main.wrap>section:last-child{border-bottom:none}
section p+p{margin-top:12px}
section ul,section ol{padding-left:22px;margin:12px 0}
[dir="rtl"] section ul,[dir="rtl"] section ol{padding-left:0;padding-right:22px}
section li{margin:6px 0;color:var(--ink2)}
.num{display:inline-flex;align-items:center;justify-content:center;font-family:var(--sans);font-size:13px;font-weight:800;letter-spacing:.04em;color:var(--green-ink);background:var(--green-soft);border-radius:999px;padding:4px 10px}
ol.steps{list-style:none;padding:0;margin:18px 0;counter-reset:st;display:grid;gap:10px}
ol.steps li{counter-increment:st;position:relative;padding:16px 16px 16px 60px;background:var(--soft);border-radius:14px;margin:0}
[dir="rtl"] ol.steps li{padding:16px 60px 16px 16px}
ol.steps li::before{content:counter(st);position:absolute;left:16px;top:14px;width:30px;height:30px;border-radius:50%;background:var(--ink);color:#fff;font-weight:800;font-size:14px;display:flex;align-items:center;justify-content:center}
[dir="rtl"] ol.steps li::before{left:auto;right:16px}
.note{margin-top:18px;padding:16px 18px;border-radius:14px;background:var(--green-soft);border:1px solid rgba(37,99,235,.25);color:var(--ink2);font-size:15px}
.note .cta{box-shadow:none}
.tablecard{margin-top:14px;border:1px solid var(--line);border-radius:16px;overflow:hidden;overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:15px}
th{background:var(--soft);text-align:left;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);font-weight:700;padding:12px 16px}
[dir="rtl"] th{text-align:right}
td{padding:13px 16px;border-top:1px solid var(--line);color:var(--ink2)}
td:last-child{font-weight:800;color:var(--ink)}
details{border:1px solid var(--line);border-radius:14px;margin-top:10px;background:#fff;overflow:hidden}
summary{cursor:pointer;list-style:none;padding:16px 48px 16px 18px;font-weight:700;position:relative}
[dir="rtl"] summary{padding:16px 18px 16px 48px}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";position:absolute;right:18px;top:50%;transform:translateY(-50%);font-size:22px;font-weight:400;color:var(--muted)}
[dir="rtl"] summary::after{right:auto;left:18px}
details[open] summary::after{content:"–"}
details>p,details>div{padding:0 18px 16px}

/* ---------- AUTEUR / RESEAUX ---------- */
.author{display:flex;align-items:center;gap:14px;margin-top:8px}
.av{width:52px;height:52px;flex:0 0 auto;border-radius:50%;background:var(--ink);color:#fff;font-family:var(--display);font-weight:800;display:flex;align-items:center;justify-content:center}
.nm{font-weight:800}
.ro{font-size:14px;color:var(--muted)}
.social{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
.social a{display:inline-flex;align-items:center;gap:8px;text-decoration:none;font-size:14px;font-weight:600;padding:9px 14px;border:1px solid var(--line);border-radius:999px;background:#fff}
.social a:hover{border-color:var(--ink)}
.social svg{width:18px;height:18px}
/* reseaux sociaux aux couleurs de chaque marque */
.social a{color:#fff;border:none;font-weight:700;transition:transform .15s,filter .15s}
.social a:hover{transform:translateY(-1px);filter:brightness(1.08)}
.social a[href*="t.me"]{background:#229ed9}
.social a[href*="whatsapp"]{background:#25d366}
.social a[href*="youtube"]{background:#ff0000}
.social a[href*="facebook"]{background:#1877f2}
.social a[href*="instagram"]{background:linear-gradient(45deg,#f9a825,#e1306c 45%,#833ab4)}
.social a[href*="snapchat"]{background:#fffc00;color:#111}
.social a[href*="tiktok"]{background:#010101;color:#fff}
.social a[href*="tiktok"] svg{filter:drop-shadow(-1.5px -1px 0 #25f4ee) drop-shadow(1.5px 1px 0 #fe2c55)}
.truststats{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:18px}
.truststat{background:var(--soft);border-radius:14px;padding:14px;text-align:center}
.truststat b{display:block;font-family:var(--display);font-size:26px}
.truststat span{font-size:13px;color:var(--muted)}

/* ---------- GRILLES DE BOOKMAKERS ---------- */
.related,.hubgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px;margin-top:16px}
.related a,.hubcard{display:block;text-decoration:none;background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px 16px;transition:border-color .15s,transform .15s,box-shadow .15s}
.related a:hover,.hubcard:hover{border-color:var(--ink);transform:translateY(-2px);box-shadow:var(--shadow)}
.related .bk,.hubcard .bk{font-weight:800;font-size:16px;color:var(--ink)!important}
.related .cd,.hubcard .cd{font-size:13px;color:var(--muted);margin-top:2px}
.hubcard .bn{font-size:14px;color:var(--ink2);margin:4px 0 8px}
.hubcard .cd{display:inline-block;font-weight:800;color:var(--ink);background:var(--green-soft);border:1px dashed var(--green);border-radius:8px;padding:2px 9px}

/* ---------- MUR DES GAGNANTS ---------- */
.winsec{padding:56px 0;overflow:hidden;background:var(--soft);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.winmarq{overflow:hidden;margin-top:26px;-webkit-mask-image:linear-gradient(90deg,transparent,#000 5%,#000 95%,transparent);mask-image:linear-gradient(90deg,transparent,#000 5%,#000 95%,transparent)}
.wtrack{display:flex;gap:14px;width:max-content;animation:wmarq 60s linear infinite}
.winsec:hover .wtrack{animation-play-state:paused}
.wcard{width:200px;flex:0 0 auto;background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden;box-shadow:var(--shadow)}
.wcard img{width:100%;height:300px;object-fit:contain;object-position:center top;display:block;background:#fff}
.wodd{display:block;margin-top:3px;font-size:13px;color:var(--mist);font-weight:700}
html.cm-lite .wdup{display:none}
.wbadge{padding:10px 6px;text-align:center;color:var(--green-ink);font-weight:800;font-size:13px}
@keyframes wmarq{from{transform:translateX(0)}to{transform:translateX(-50%)}}
@media(prefers-reduced-motion:reduce){.wtrack{animation:none}.winmarq{overflow-x:auto}.wdup{display:none}}

/* ---------- VIDEO / COUPONS / ARTICLES ---------- */
.video,.yt-facade{position:relative;aspect-ratio:16/9;border-radius:18px;overflow:hidden;background:#000;margin-top:16px;cursor:pointer}
.yt-facade img{width:100%;height:100%;object-fit:cover;display:block}
.ytf-play{position:absolute;inset:0;margin:auto;width:68px;height:48px;border-radius:14px;background:var(--red);color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px}
.couponimg{display:block;width:100%;max-width:560px;margin:16px auto 0;border-radius:18px;border:1px solid var(--line);box-shadow:var(--shadow)}
.postlist{display:grid;gap:12px;margin-top:16px}
.postcard{display:block;text-decoration:none;background:#fff;border:1px solid var(--line);border-radius:16px;padding:18px 20px;transition:border-color .15s,box-shadow .15s}
.postcard:hover{border-color:var(--ink);box-shadow:var(--shadow)}
.postcard .date,.meta{font-size:13px;color:var(--muted)}
.postcard .pt{font-family:var(--display);font-weight:700;font-size:20px;margin:4px 0 6px;color:var(--ink)}
.postcard .ex{font-size:15px;color:var(--ink2)}
.postcard .more{display:inline-block;margin-top:8px;font-weight:700;color:var(--green-ink)}
.article h2{margin-top:30px}
.legalbody h2{margin-top:26px;font-size:22px}

/* ---------- PIED DE PAGE ---------- */
footer{background:var(--ink);color:#c9d1cc;margin-top:64px;padding:56px 0 110px}
footer .cols{display:grid;grid-template-columns:repeat(2,1fr);gap:28px}
@media(min-width:820px){footer .cols{grid-template-columns:repeat(5,1fr)}}
footer h4{font-family:var(--sans);font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:#fff;margin-bottom:12px}
footer a{display:block;color:#c9d1cc;text-decoration:none;font-size:14.5px;padding:4px 0}
footer a:hover{color:#fff}
footer p{color:#8f9a94;font-size:13px}
footer .warn{margin-top:36px;padding:16px 18px;border-radius:14px;border:1px solid rgba(255,255,255,.12);font-size:13.5px;color:#c9d1cc;line-height:1.6}
footer .warn a{display:inline;color:#93c5fd!important}
@media(min-width:641px){footer{padding-bottom:48px}}

/* ---------- BARRE COLLANTE MOBILE ---------- */
.stickybar{position:fixed;left:10px;right:10px;bottom:10px;z-index:70;display:flex;align-items:center;gap:8px;background:#fff;border:1px solid var(--line);border-radius:18px;padding:8px;box-shadow:var(--shadow-lg)}
.sb-code{font-family:var(--display);font-weight:800;font-size:18px;letter-spacing:.06em;padding:8px 12px;background:var(--green-soft);border:1px dashed var(--green);border-radius:12px}
.sb-copy{font:inherit;font-weight:700;font-size:14px;cursor:pointer;border:1px solid var(--line);background:#fff;border-radius:12px;padding:10px 12px;color:var(--ink)}
.sb-go{flex:1;text-align:center;text-decoration:none;font-weight:800;font-size:14px;color:#fff;background:var(--green);border-radius:12px;padding:11px 10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@media(min-width:900px){.stickybar{display:none}}
body.has-sticky{padding-bottom:0}

/* ---------- ACCUEIL ---------- */
.home-hero{padding:56px 0 40px;background:
  radial-gradient(800px 380px at 100% 0%,rgba(37,99,235,.14),transparent 60%),
  linear-gradient(180deg,var(--soft),#fff 85%)}
.home-hero h1{font-size:clamp(44px,8.4vw,88px);line-height:.98;letter-spacing:-.04em;max-width:820px}
.home-hero h1 em{font-style:normal;color:var(--green-ink)}
.home-hero .lead{font-size:clamp(17px,2.2vw,20px);max-width:600px;margin-top:20px;color:var(--ink2)}
.home-hero .btnrow{justify-content:flex-start;margin-top:28px}
.home-trust{display:grid;grid-template-columns:repeat(4,auto);justify-content:start;gap:12px 28px;margin-top:30px;font-size:14px;color:var(--muted)}
.home-trust b{display:block;font-family:var(--display);font-size:26px;color:var(--ink);letter-spacing:-.02em}
.topcodes{display:grid;grid-template-columns:1fr;gap:12px;margin-top:40px}
@media(min-width:760px){.topcodes{grid-template-columns:repeat(3,1fr)}}
.tcard{position:relative;background:#fff;border:1px solid var(--line);border-radius:22px;padding:20px;box-shadow:var(--shadow);display:flex;flex-direction:column;gap:12px}
.tcard .trank{position:absolute;top:18px;right:18px;font-size:13px;font-weight:800;color:var(--muted)}
[dir="rtl"] .tcard .trank{right:auto;left:18px}
.tcard .tname{display:flex;align-items:center;gap:10px;font-family:var(--display);font-weight:800;font-size:22px}
.blogo{width:40px;height:40px;flex:0 0 auto;border-radius:12px;display:flex;align-items:center;justify-content:center;color:#fff;font-family:var(--sans);font-weight:800;font-size:14px}
.tcard .tbonus{font-size:14.5px;color:var(--ink2);min-height:24px}
.tcode{display:flex;align-items:center;justify-content:space-between;gap:8px;background:var(--green-soft);border:2px dashed var(--green);border-radius:14px;padding:8px 8px 8px 16px}
[dir="rtl"] .tcode{padding:8px 16px 8px 8px}
.tcode span{font-family:var(--display);font-weight:800;font-size:26px;letter-spacing:.08em}
.tcode button{font:inherit;font-weight:700;font-size:13.5px;cursor:pointer;border:none;border-radius:10px;padding:9px 12px;background:var(--ink);color:#fff}
.tcard .tactions{display:flex;gap:8px}
.tcard .tactions a{flex:1;text-align:center;text-decoration:none;font-weight:700;font-size:14px;border-radius:12px;padding:11px 8px}
.tcard .tgo{background:var(--green);color:#fff}
.tcard .tmore{border:1px solid var(--line);color:var(--ink)}
.tcard .tmore:hover{border-color:var(--ink)}
.hsec{padding:64px 0;border-top:1px solid var(--line)}
.hsec-head{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-bottom:24px}
.hsec-head h2{margin:0;font-size:clamp(28px,4.4vw,44px)}
.hsec-head p{max-width:520px;margin-top:8px}
.kicker{font-size:13px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--green-ink);margin-bottom:8px}
.bklist{border:1px solid var(--line);border-radius:22px;overflow:hidden;background:#fff}
.bkrow .bkname{font-weight:800;font-size:16.5px;color:var(--ink)}
.bkrow .bkbonus{font-size:13.5px;color:var(--muted)}
.bkrow .bkcode{font-family:var(--display);font-weight:800;letter-spacing:.06em;background:var(--green-soft);border:1px dashed var(--green);border-radius:10px;padding:6px 12px;color:var(--ink)}
.coupon-grid{display:grid;gap:22px;align-items:start}
@media(min-width:860px){.coupon-grid{grid-template-columns:1.1fr .9fr}}
.coupon-card{background:#fff;border:1px solid var(--line);border-radius:22px;padding:14px;box-shadow:var(--shadow)}
.coupon-card img,.coupon-card .couponimg{display:block;width:100%;max-width:none;margin:0;border:none;box-shadow:none;border-radius:14px}
.facts{display:grid;gap:10px}
.fact{display:flex;gap:14px;align-items:flex-start;background:var(--soft);border-radius:16px;padding:16px 18px}
.fact .fi{width:36px;height:36px;flex:0 0 auto;border-radius:10px;background:#fff;display:flex;align-items:center;justify-content:center;font-size:18px;border:1px solid var(--line)}
.fact b{display:block}
.fact span{font-size:14.5px;color:var(--muted)}
.countrygrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px}
.countrygrid a{display:flex;align-items:center;gap:10px;text-decoration:none;font-weight:700;background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px 16px}
.countrygrid a:hover{border-color:var(--ink)}
.tgband{display:grid;gap:20px;align-items:center;background:var(--ink);color:#fff;border-radius:28px;padding:36px 28px;margin:64px auto 0}
.tgband h2{color:#fff;font-size:clamp(26px,4vw,40px)}
.tgband p{color:#c9d1cc;max-width:520px}
.tgband .cta{justify-self:start}
@media(min-width:820px){.tgband{grid-template-columns:1fr auto;padding:44px 48px}}
.about-grid{display:grid;gap:24px}
@media(min-width:820px){.about-grid{grid-template-columns:1fr 1fr;align-items:center}}

/* ---------- VIP / DIVERS ---------- */
.label{font-size:13px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.ico{display:inline-flex}

/* ---------- LOGOS ---------- */
img.blogo{width:40px;height:40px;flex:0 0 auto;border-radius:12px;object-fit:cover;border:1px solid var(--line);background:#fff;display:block}
img.cblogo{display:block;width:64px;height:64px;margin:0 auto 12px;border-radius:18px;object-fit:cover;border:1px solid var(--line);box-shadow:var(--shadow)}
span.cblogo{display:flex;width:64px;height:64px;margin:0 auto 12px;border-radius:18px;align-items:center;justify-content:center;font-weight:800}
.rlogo{width:28px;height:28px;border-radius:8px;object-fit:cover;border:1px solid var(--line);vertical-align:middle;margin-right:10px;display:inline-block}
[dir="rtl"] .rlogo{margin-right:0;margin-left:10px}
span.rlogo{display:inline-flex;align-items:center;justify-content:center;font-size:10px;font-weight:800}

/* ---------- VIDEO EN TETE ---------- */
.vidhero{padding:28px 0 32px;background:var(--ink);color:#fff}
.vidgrid{display:grid;gap:20px;align-items:center}
@media(min-width:860px){.vidgrid{grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:40px}.vidhero{padding:40px 0 44px}}
.vidhero .yt-facade{margin:0;aspect-ratio:16/9;border-radius:20px;box-shadow:0 20px 60px rgba(0,0,0,.45);border:1px solid rgba(255,255,255,.08)}
.vidhero .yt-facade:hover .ytf-play{transform:scale(1.08)}
.vidhero .ytf-play{width:76px;height:54px;font-size:24px;border-radius:16px;transition:transform .15s;box-shadow:0 8px 24px rgba(0,0,0,.35)}
.vidtext .kicker{color:#93c5fd}
.vidtext h2{color:#fff;font-size:clamp(24px,3.4vw,36px);margin-bottom:10px}
.vidtext p{color:#c9d1cc}
.vidtext .ytsub{display:inline-block;margin-top:16px;background:var(--red);color:#fff;font-weight:700;font-size:14px;padding:11px 18px;border-radius:12px;text-decoration:none}

/* ---------- LISTE DES BOOKMAKERS (avec boutons) ---------- */
.verified{display:inline-flex;align-items:center;gap:6px;font-size:13.5px;font-weight:700;color:var(--green-ink);background:var(--green-soft);border-radius:999px;padding:7px 14px;margin:0 0 14px}
.bkrow{display:grid;grid-template-columns:auto 1fr auto;grid-template-areas:"logo info info" "code code join";gap:10px 14px;align-items:center;padding:14px 16px;border-top:1px solid var(--line)}
.bkrow:first-child{border-top:none}
.bkrow:hover{background:var(--soft)}
.bkrow .blogo{grid-area:logo}
.bkinfo{grid-area:info;text-decoration:none;display:flex;flex-direction:column;min-width:0}
.bkinfo:hover .bkname{text-decoration:underline}
.bkcodebox{grid-area:code;display:flex;align-items:center;justify-content:space-between;gap:8px;background:var(--green-soft);border:1px dashed var(--green);border-radius:12px;padding:5px 5px 5px 14px}
[dir="rtl"] .bkcodebox{padding:5px 14px 5px 5px}
.bkcodebox .bkcode{background:none;border:none;padding:0;font-size:17px}
.bkcodebox button,.tcode button{font:inherit;font-weight:700;font-size:13px;cursor:pointer;border:none;border-radius:9px;padding:8px 12px;background:var(--ink);color:#fff}
.bkjoin{grid-area:join;text-align:center;text-decoration:none;font-weight:700;font-size:14.5px;color:#fff;background:var(--green);border-radius:12px;padding:11px 16px;white-space:nowrap}
.bkjoin:hover{background:var(--green-d)}
@media(min-width:720px){
  .bkrow{grid-template-columns:auto 1fr 210px 130px;grid-template-areas:"logo info code join";padding:12px 18px}
}

/* ---------- BARRE MOBILE ACCUEIL ---------- */
.homebar .sb-go{background:var(--red)}
.sb-tg{flex:0 0 44px;width:44px;height:44px;border-radius:12px;background:#229ed9;display:flex;align-items:center;justify-content:center}
.stickybar{bottom:calc(10px + env(safe-area-inset-bottom,0px))}

/* ---------- COMPARATEUR ---------- */
.cmp{background:#fff;border:1px solid var(--line);border-radius:22px;padding:22px;box-shadow:var(--shadow)}
.cmp-step+.cmp-step{margin-top:18px}
.cmp-q{display:flex;align-items:center;gap:10px;font-weight:800;color:var(--ink);margin-bottom:10px}
.cmp-q span{width:26px;height:26px;border-radius:50%;background:var(--ink);color:#fff;font-size:13px;display:flex;align-items:center;justify-content:center}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{font:inherit;font-weight:600;font-size:14.5px;cursor:pointer;border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:999px;padding:9px 15px;transition:border-color .15s,background .15s}
.chip:hover{border-color:var(--ink)}
.chip.on{background:var(--ink);border-color:var(--ink);color:#fff}
/* pays du comparateur aux couleurs du drapeau */
.cmp-c .chip[data-v]{color:#fff;font-weight:800;border:none;padding:10px 17px;text-shadow:0 1px 3px rgba(0,0,0,.75);box-shadow:inset 0 0 0 999px rgba(0,0,0,.28);transition:transform .15s,box-shadow .15s}
.cmp-c .chip[data-v]:hover{transform:translateY(-1px);box-shadow:inset 0 0 0 999px rgba(0,0,0,.18)}
.cmp-c .chip[data-v].on{outline:3px solid var(--ink);outline-offset:2px;box-shadow:inset 0 0 0 999px rgba(0,0,0,.12)}
.cmp-c .chip[data-v="cameroun"]{background:linear-gradient(90deg,#007a5e 0 33.3%,#ce1126 33.3% 66.6%,#fcd116 66.6%)}
.cmp-c .chip[data-v="cote-divoire"]{background:linear-gradient(90deg,#f77f00 0 33.3%,#e8e8e8 33.3% 66.6%,#009e60 66.6%)}
.cmp-c .chip[data-v="senegal"]{background:linear-gradient(90deg,#00853f 0 33.3%,#fdef42 33.3% 66.6%,#e31b23 66.6%)}
.cmp-c .chip[data-v="rdc"]{background:linear-gradient(150deg,#007fff 0 38%,#f7d618 38% 43%,#ce1021 43% 57%,#f7d618 57% 62%,#007fff 62%)}
.cmp-c .chip[data-v="benin"]{background:linear-gradient(90deg,#008751 0 40%,transparent 40%),linear-gradient(180deg,#fcd116 0 50%,#e8112d 50%)}
.cmp-c .chip[data-v="mali"]{background:linear-gradient(90deg,#14b53a 0 33.3%,#fcd116 33.3% 66.6%,#ce1126 66.6%)}
.cmp-c .chip[data-v="togo"]{background:linear-gradient(#d21034,#d21034) 0 0/34% 60% no-repeat,repeating-linear-gradient(180deg,#006a4e 0 20%,#ffce00 20% 40%)}
.cmp-c .chip[data-v="burkina-faso"]{background:linear-gradient(180deg,#ef2b2d 0 50%,#009e49 50%)}
.cmp-c .chip[data-v="nigeria"]{background:linear-gradient(90deg,#008751 0 33.3%,#e8e8e8 33.3% 66.6%,#008751 66.6%)}
.cmp-c .chip[data-v="ghana"]{background:linear-gradient(180deg,#ce1126 0 33.3%,#fcd116 33.3% 66.6%,#006b3f 66.6%)}
.cmp-c .chip[data-v="kenya"]{background:linear-gradient(180deg,#000 0 30%,#fff 30% 35%,#bb0000 35% 65%,#fff 65% 70%,#006600 70%)}
.cmp-c .chip[data-v="uganda"]{background:repeating-linear-gradient(180deg,#000 0 16.6%,#fcdc04 16.6% 33.3%,#d90000 33.3% 50%)}
.cmp-c .chip[data-v="zambia"]{background:linear-gradient(90deg,#198a00 0 60%,#de2010 60% 73%,#000 73% 86%,#ef7d00 86%)}
.cmp-c .chip[data-v="gabon"]{background:linear-gradient(180deg,#009e60 0 33.3%,#fcd116 33.3% 66.6%,#3a75c4 66.6%)}
.cmp-c .chip[data-v="tchad"]{background:linear-gradient(90deg,#002664 0 33.3%,#fecb00 33.3% 66.6%,#c60c30 66.6%)}
.cmp-c .chip[data-v="autre"]{background:linear-gradient(135deg,#3b82f6,#1d4ed8)}
/* vrai logo Telegram dans les boutons */
.tgi{display:inline-block;width:20px;height:20px;vertical-align:-4px;margin-right:7px;flex:none}
.cmp-out:empty{display:none}
.cmp-out{margin-top:22px;padding-top:20px;border-top:1px solid var(--line)}
.cmp-title{font-family:var(--display);font-weight:800;font-size:20px;color:var(--ink);margin-bottom:12px}
.cmp-list{display:grid;gap:12px}
@media(min-width:760px){.cmp-list{grid-template-columns:repeat(3,1fr)}}
.cmp-card{position:relative;border:1px solid var(--line);border-radius:18px;padding:16px;display:flex;flex-direction:column;gap:12px}
.cmp-card.best{border:2px solid var(--green);box-shadow:var(--shadow)}
.cmp-badge{position:absolute;top:-11px;left:14px;font-size:13px;font-weight:800;background:var(--green);color:#fff;border-radius:999px;padding:3px 10px}
[dir="rtl"] .cmp-badge{left:auto;right:14px}
.cmp-head{display:flex;gap:12px;align-items:center}
.cmp-head b{display:block;font-size:17px}
.cmp-head span{font-size:13.5px;color:var(--muted)}
.cmp-card .tactions{display:flex;gap:8px}
.cmp-card .tactions a{flex:1;text-align:center;text-decoration:none;font-weight:700;font-size:14px;border-radius:12px;padding:11px 8px}
.cmp-card .tgo{background:var(--green);color:#fff}
.cmp-card .tmore{border:1px solid var(--line);color:var(--ink)}
.cmp-note{font-size:13px;color:var(--muted);margin-top:14px}
.cmp-note a{color:var(--green-ink);font-weight:700}

/* ---------- MATCHS ---------- */
.mgrid{display:grid;gap:12px;margin-top:8px}
@media(min-width:760px){.mgrid{grid-template-columns:repeat(2,1fr)}}
@media(min-width:1000px){.hsec .mgrid{grid-template-columns:repeat(3,1fr)}}
.mcard{position:relative;display:block;text-decoration:none;background:#fff;border:1px solid var(--line);border-radius:18px;padding:18px;transition:border-color .15s,box-shadow .15s}
a.mcard:hover{border-color:var(--ink);box-shadow:var(--shadow)}
.mcard.big{margin-top:18px;max-width:560px;box-shadow:var(--shadow-lg);padding:22px}
.mmeta{font-size:13px;color:var(--muted);font-weight:600}
.mteams{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:8px 0 12px;font-family:var(--display);font-size:22px;color:var(--ink)}
.mcard.big .mteams{font-size:28px}
.mteams span{font-family:var(--sans);font-size:13px;font-weight:700;color:var(--muted)}
.mpick{display:flex;align-items:center;justify-content:space-between;gap:10px;background:var(--green-soft);border:1px dashed var(--green);border-radius:12px;padding:10px 14px;font-weight:700;color:var(--ink)}
.mpick b{font-family:var(--display);font-size:20px;color:var(--green-ink)}
.mstatus{position:absolute;top:16px;right:16px;font-size:13px;font-weight:800;border-radius:999px;padding:3px 10px}
[dir="rtl"] .mstatus{right:auto;left:16px}
.mstatus.soon{background:var(--soft);color:var(--muted)}
.mstatus.win{background:#e7f8ee;color:#0f7a3d}
.mstatus.lose{background:#fdecec;color:#b42318}
.mstatus.void{background:#fff4e5;color:#9a5b00}
button.cta{font:inherit;font-weight:700;cursor:pointer}

/* ---------- PAGE VIP ---------- */
.vhero{padding:56px 0 44px;background:radial-gradient(900px 420px at 90% -10%,rgba(37,99,235,.35),transparent 60%),var(--ink);color:#fff}
.vhero .eyebrow{color:#93c5fd}
.vhero .eyebrow::before{background:#93c5fd}
.vhero h1{color:#fff;font-size:clamp(38px,7vw,72px);line-height:1.02;letter-spacing:-.035em;max-width:860px}
.vhero h1 em{font-style:normal;color:#93c5fd}
.vhero .lead{color:#c9d1cc;font-size:clamp(17px,2.2vw,20px);max-width:640px;margin-top:18px}
.vhero .btnrow{justify-content:flex-start;margin-top:26px}
.vhero .cta.alt{background:transparent;color:#fff;border-color:rgba(255,255,255,.25)}
.vhero .cta.alt:hover{border-color:#fff}
.vperday{margin-top:14px;color:#c9d1cc;font-size:15px}
.vperday b{color:#fff}
.vhero .home-trust{color:#9aa5a0}
.vhero .home-trust b{color:#fff}
.vcmp th:nth-child(2),.vcmp th:nth-child(3),.vcmp td:nth-child(2),.vcmp td:nth-child(3){text-align:center;width:22%}
.vcmp td:last-child{color:var(--green-ink);font-weight:800;background:var(--green-soft)}
.vcmp th:last-child{color:var(--green-ink);background:var(--green-soft)}
.vcmp td.no{color:#a3aba7}
.vsteps{display:grid;gap:12px;margin-top:6px}
.vstep{display:flex;gap:14px;align-items:flex-start;background:var(--soft);border-radius:16px;padding:18px}
.vstep .fi{width:42px;height:42px;flex:0 0 auto;border-radius:12px;background:#fff;border:1px solid var(--line);display:flex;align-items:center;justify-content:center;font-size:20px}
.vstep b{display:block;font-size:17px;margin-bottom:2px}
.vstep p{font-size:15px}
.vprice{max-width:460px;margin:8px auto 0;text-align:center;background:#fff;border:2px solid var(--green);border-radius:24px;padding:28px 24px;box-shadow:var(--shadow-lg)}
.vamount{font-family:var(--display);font-weight:800;font-size:64px;line-height:1;margin:8px 0 4px;letter-spacing:-.03em}
.vsmall{color:var(--muted);font-size:14px}
.vprice ul{list-style:none;padding:0;margin:20px 0;text-align:left;display:grid;gap:8px}
[dir="rtl"] .vprice ul{text-align:right}
.vprice li{position:relative;padding-left:30px;margin:0;color:var(--ink2)}
.vprice li::before{content:"✓";position:absolute;left:0;top:2px;width:20px;height:20px;border-radius:50%;background:var(--green-soft);color:var(--green-ink);font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center}
[dir="rtl"] .vprice li{padding-left:0;padding-right:30px}
[dir="rtl"] .vprice li::before{left:auto;right:0}
.vprice .cta{width:100%}
.vcryptos{display:grid;gap:12px}
@media(min-width:760px){.vcryptos{grid-template-columns:repeat(2,1fr)}}
.vcrypto{background:#fff;border:1px solid var(--line);border-radius:18px;padding:18px;text-align:center}
.vcrypto.reco{border:2px solid var(--green);box-shadow:var(--shadow)}
.vc-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:6px 8px}
.vc-head b{font-size:19px}
.vc-head span{font-size:13px;color:var(--muted)}
.vc-head .vbadge{font-size:11.5px;font-weight:800;background:var(--green);color:#fff;border-radius:999px;padding:3px 10px}
.vvol{font-size:13px;color:#9a5b00;margin-top:6px}
.vcrypto img{display:block;width:164px;height:164px;margin:12px auto;border:1px solid var(--line);border-radius:12px;padding:6px;background:#fff}
.vaddr{word-break:break-all;font-weight:700;font-size:13px;background:var(--soft);border-radius:10px;padding:10px;color:var(--ink)}
.vcopy{font:inherit;font-weight:700;font-size:14px;cursor:pointer;border:none;border-radius:12px;padding:11px 18px;margin-top:10px;background:var(--ink);color:#fff;width:100%}
.vwarn{margin-top:10px;font-size:13px;color:#9b1c1c;background:rgba(229,50,45,.07);border-radius:10px;padding:9px}
.vproof{text-align:center;margin-top:24px}
.vproof .cta{background:#229ed9;border-color:#229ed9;font-size:17px;padding:16px 26px}
.vproof p{max-width:460px;margin:12px auto 0;color:var(--muted);font-size:14px}

.vpay-h{font-size:22px;margin-top:22px}
.vmomos{display:grid;gap:12px}
@media(min-width:760px){.vmomos{grid-template-columns:repeat(2,1fr)}}
.vmomo{background:#fff;border:2px solid var(--green);border-radius:18px;padding:18px;box-shadow:var(--shadow)}
.vm-head{display:flex;align-items:center;gap:10px}
.vm-head b{font-size:18px}
.vm-logo{width:40px;height:40px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:12px;color:#0a0d0b}
.vm-num{font-family:var(--display);font-weight:800;font-size:28px;letter-spacing:.02em;margin:14px 0 10px;direction:ltr;unicode-bidi:embed}
[dir="rtl"] .vm-num{text-align:right}
.vm-row{display:flex;justify-content:space-between;gap:10px;font-size:14.5px;padding:8px 0;border-top:1px solid var(--line)}
.vm-row span{color:var(--muted)}
.vmomo .vcopy{margin-top:12px}
.cdj{margin:14px auto 0;max-width:520px;background:#0f1a33;color:#fff;border:2px solid var(--gold);border-radius:16px;padding:14px 16px;text-align:left}
.cdj *{opacity:1}
.cdj-h{margin:0;font-weight:800;font-size:17px}
.cdj-sub{margin:4px 0 10px;font-size:13.5px;color:#c9d3e6}
.cdj-row{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:8px}
.cdj-bk{font-weight:700;min-width:70px}
.cdj-code{color:#ffd34d;font-size:22px;letter-spacing:2px;font-family:ui-monospace,Consolas,monospace;flex:1}
.cdj .cdj-btn{width:auto;margin-top:0;padding:9px 16px}
.cdj-reg{margin:6px 0 0;font-size:13.5px}
.cdj-reg a{color:var(--gold);text-decoration:none}
.cdj-warn{margin:10px 0 0;font-size:12px;color:#aab6cc}
.cdj-h,.cdj-bk,.cdj-reg{color:#fff}
.vote{margin:22px 0 0;background:rgba(255,255,255,.04);border:1px solid var(--line);border-radius:16px;padding:14px 16px;color:var(--ink)}
.vote-h{margin:0;font-weight:800;font-size:18px}.vote-sub{margin:2px 0 10px;font-size:13.5px;color:var(--muted)}
.vote-btns{display:grid;grid-template-columns:repeat(auto-fit,minmax(90px,1fr));gap:8px}
.vote-btns button{position:relative;overflow:hidden;font:inherit;font-weight:700;font-size:14px;padding:12px 8px;border-radius:12px;border:1px solid var(--line);background:rgba(255,255,255,.05);color:var(--ink);cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:2px}
.vote-btns button span,.vote-btns button i{position:relative;z-index:1}.vote-btns button i{font-style:normal;font-size:13px;color:var(--muted)}
.vote.shown .vote-btns button::before{content:"";position:absolute;left:0;top:0;bottom:0;width:var(--p,0%);background:rgba(245,179,1,.28)}
.vote-btns button.mine{border-color:var(--gold);box-shadow:0 0 0 2px var(--gold) inset}.vote-btns button:disabled{cursor:default}
.vote-n{margin:8px 0 0;font-size:13px;color:var(--muted);min-height:1em}
/* Installer l'appli : pastille compacte, visible seulement en haut et en bas de page (jamais au milieu du contenu), masquée sur VIP / boutique */
#cm-inst{position:fixed;inset-inline-end:12px;bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:80;display:flex;align-items:center;max-width:calc(100vw - 24px);background:#0f1a33;color:#fff;border:2px solid var(--gold);border-radius:999px;padding:3px;padding-inline-start:14px;box-shadow:0 8px 24px rgba(0,0,0,.28);transition:transform .2s ease,opacity .2s ease}
#cm-inst.ci-off{transform:translateY(calc(100% + 32px));opacity:0;visibility:hidden;pointer-events:none;transition:transform .2s ease,opacity .2s ease,visibility 0s linear .2s}
#cm-inst .ci-go{font:inherit;font-weight:800;font-size:14px;min-height:40px;flex:1 1 auto;min-width:0;white-space:normal;line-height:1.15;background:var(--gold);color:#1a1205;border:0;border-radius:999px;padding:4px 14px;cursor:pointer}
#cm-inst .ci-x{font:inherit;font-size:22px;line-height:1;flex:none;min-width:44px;min-height:44px;background:transparent;color:#fff;border:0;cursor:pointer}
#cm-inst .ci-tip{position:absolute;bottom:calc(100% + 8px);inset-inline-end:0;width:min(300px,calc(100vw - 24px));margin:0;padding:8px 12px;font-size:13px;color:#dfe6f3;background:#0f1a33;border:2px solid var(--gold);border-radius:12px}
@media(prefers-reduced-motion:reduce){#cm-inst,#cm-inst.ci-off{transition:none}}
.vwarn{color:#9b1c1c}
p.vwarn[style]{background:var(--green-soft);color:var(--green-ink);font-weight:600}
/* ---------- BARRE D'ONGLETS MOBILE ---------- */
.topffn{display:flex;align-items:center;height:44px;padding:0 12px;border-radius:12px;border:1.5px dashed var(--green);background:var(--green-soft);color:var(--ink);font:inherit;font-family:var(--display);font-weight:800;font-size:15px;letter-spacing:.04em;cursor:pointer;white-space:nowrap}
.topffn:active{transform:scale(.96)}
@media(min-width:960px){.topffn{display:none}}
.toptg{display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:12px;background:#229ed9}
.tabbar{position:fixed;left:0;right:0;bottom:0;z-index:70;display:grid;grid-template-columns:repeat(5,1fr);align-items:end;background:rgba(255,255,255,.96);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-top:1px solid var(--line);padding:6px 4px calc(6px + env(safe-area-inset-bottom,0px))}
.tabbar a{display:flex;flex-direction:column;align-items:center;gap:2px;text-decoration:none;font-size:11.5px;font-weight:600;color:var(--muted);padding:4px 0}
.tabbar a .ti{font-size:20px;line-height:1;filter:grayscale(1);opacity:.75}
.tabbar a.on{color:var(--green-ink)}
.tabbar a.on .ti{filter:none;opacity:1}
.tabbar .tb-vip{color:var(--ink)}
.tb-ffn{justify-self:center;margin-top:-26px;width:64px;height:64px;border-radius:50%;border:4px solid #fff;background:var(--green);color:#fff;font:inherit;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 8px 20px rgba(37,99,235,.35);transition:background .15s,transform .1s}
.tb-ffn b{font-family:var(--display);font-size:16px;letter-spacing:.06em;line-height:1}
.tb-ffn small{font-size:10px;font-weight:600;opacity:.9}
.tb-ffn:active{transform:scale(.95)}
.tb-ffn.ok{background:#0f7a3d}
body.has-sticky .tabbar{display:none}
@media(min-width:960px){.tabbar,.toptg{display:none}}


/* ---------- LISTE REPLIABLE ---------- */
.bklist.folded .bkrow:nth-child(n+6){display:none}
.bkmore{display:block;width:100%;margin-top:10px;font:inherit;font-weight:700;font-size:15px;cursor:pointer;background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px;color:var(--ink)}
.bkmore:hover{border-color:var(--ink)}
.vmodes{display:grid;gap:12px;margin-top:6px}
@media(min-width:760px){.vmodes{grid-template-columns:repeat(2,1fr)}}
.vmode{background:#fff;border:1px solid var(--line);border-radius:18px;padding:18px;display:flex;flex-direction:column;gap:10px}
.vmode-h{display:flex;gap:12px;align-items:center}
.vmode-h .fi{width:44px;height:44px;flex:0 0 auto;border-radius:12px;background:var(--soft);display:flex;align-items:center;justify-content:center;font-size:22px}
.vmode-h b{display:block;font-size:18px;color:var(--ink)}
.vmode-h small{font-size:13px;color:var(--green-ink);font-weight:700}
.vmode p{font-size:15px}
.vrisk{align-self:flex-start;font-size:13px;font-weight:700;color:var(--muted);background:var(--soft);border-radius:999px;padding:4px 10px}
.vproof-period{font-weight:700;color:var(--green-ink);background:var(--green-soft);border-radius:12px;padding:10px 14px;margin:4px 0 16px;font-size:15px}
.vproofs{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px;align-items:start}
.vproof-card{margin:0;background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden;box-shadow:var(--shadow)}
.vproof-card img{display:block;width:100%;height:auto}
.vproof-card figcaption{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;padding:10px 14px;border-top:1px solid var(--line);font-size:14px}
.vproof-card figcaption span{flex:1 1 auto;font-weight:600;color:var(--ink)}
.vproof-card figcaption b{font-family:var(--display);font-size:18px;color:var(--green-ink)}
.vproof-card figcaption em{font-style:normal;font-size:12px;font-weight:800;color:#fff;background:var(--red);border-radius:6px;padding:2px 7px}
.vproof-card figcaption strong{flex-basis:100%;color:#0f7a3d;font-size:15px}
.vplans{display:grid;gap:12px;margin-top:8px}
@media(min-width:760px){.vplans{grid-template-columns:repeat(3,1fr);align-items:stretch}}
.vplan{position:relative;background:#fff;border:1px solid var(--line);border-radius:20px;padding:22px 18px 18px;text-align:center;display:flex;flex-direction:column}
.vplan.best{border:2px solid var(--green);box-shadow:var(--shadow-lg)}
@media(max-width:759px){.vplan.best{order:-1;margin-top:10px}}
.vbest{position:absolute;top:-12px;left:50%;transform:translateX(-50%);white-space:nowrap;font-size:13px;font-weight:800;background:var(--green);color:#fff;border-radius:999px;padding:4px 12px}
.vp-name{font-weight:800;color:var(--ink);font-size:16px}
.vp-price{font-family:var(--display);font-weight:800;font-size:34px;line-height:1.05;letter-spacing:-.03em;margin:6px 0 2px;color:var(--ink)}
.vp-xaf{font-weight:700;color:var(--ink2);font-size:15px}
.vp-pm{color:var(--muted);font-size:13.5px;margin-top:2px}
.vp-save{color:#0f7a3d;font-weight:800;font-size:13.5px;margin:8px 0 14px}
.vplan .cta{margin-top:auto;width:100%}
.vincluded{max-width:560px;margin:22px auto 0;background:var(--soft);border-radius:18px;padding:18px 20px}
.vincluded ul{list-style:none;padding:0;margin:10px 0 0;display:grid;gap:8px}
.vincluded li{position:relative;padding-left:28px;margin:0;color:var(--ink2)}
.vincluded li::before{content:"✓";position:absolute;left:0;top:1px;width:20px;height:20px;border-radius:50%;background:#fff;color:var(--green-ink);font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center}
[dir="rtl"] .vincluded li{padding-left:0;padding-right:28px}
[dir="rtl"] .vincluded li::before{left:auto;right:0}
/* ---------- RTL ---------- */
[dir="rtl"] body{font-family:system-ui,"Noto Naskh Arabic","Segoe UI",Tahoma,sans-serif}
[dir="rtl"] h1,[dir="rtl"] h2,[dir="rtl"] h3{font-family:system-ui,"Noto Naskh Arabic","Segoe UI",Tahoma,sans-serif;letter-spacing:0}
[dir="rtl"] th{text-align:right}
[dir="rtl"] .code,[dir="rtl"] .bk,[dir="rtl"] .hero h1 .hl,[dir="rtl"] .tcode span,[dir="rtl"] .bkcode,[dir="rtl"] .sb-code{direction:ltr;unicode-bidi:embed}

/* ---------- PETITS ECRANS ---------- */
@media(max-width:640px){
  .hero{padding:36px 0 32px}
  .hero .sub{font-size:16.5px}
  .codebox{padding:22px 16px 18px}
  .btnrow .cta{flex:1 1 100%}
  .ytbar{margin:12px 12px 0}
  .ytthumb,.ytthumb img{width:88px}
  .ytthumb img{height:52px}
  .hsec{padding:48px 0}
  .home-trust{gap:10px 18px;font-size:13px}
  .home-trust b{font-size:22px}
  .tgband{border-radius:22px;margin:48px 16px 0}
}
"""

def _lang_items(current, fr=None, en=None, es=None, ar=None):
    out = ""
    if current != "fr" and fr: out += f'<li><a href="{fr}" class="langlink">FR</a></li>'
    if current != "en" and en: out += f'<li><a href="{en}" class="langlink">EN</a></li>'
    if current != "es" and es: out += f'<li><a href="{es}" class="langlink">ES</a></li>'
    if current != "ar" and ar: out += f'<li><a href="{ar}" class="langlink">AR</a></li>'
    return out

BURGER_SCRIPT = """<script>(function(){
  var b=document.querySelector('.burger'), p=document.querySelector('.navpanel'), ov=document.querySelector('.navmask');
  if(!b||!p)return;
  var focusables=function(){return p.querySelectorAll('a,button');};
  function open(){
    p.classList.add('open');ov.classList.add('open');b.setAttribute('aria-expanded','true');document.body.style.overflow='hidden';
    var f=focusables();if(f.length)f[0].focus();
    document.addEventListener('keydown',onKey);
  }
  function close(){
    p.classList.remove('open');ov.classList.remove('open');b.setAttribute('aria-expanded','false');document.body.style.overflow='';
    document.removeEventListener('keydown',onKey);
    b.focus();
  }
  function onKey(e){
    if(e.key==='Escape'){close();return;}
    if(e.key==='Tab'){
      var f=focusables();if(!f.length)return;
      var first=f[0],last=f[f.length-1];
      if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}
      else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}
    }
  }
  b.addEventListener('click',function(){p.classList.contains('open')?close():open();});
  ov.addEventListener('click',close);
  p.querySelectorAll('a').forEach(function(a){a.addEventListener('click',close);});
  var p2=location.pathname, h=location.hash, key='';
  if(h==='#bookmakers'){key='codes';}
  else if(/vip/i.test(p2)){key='vip';}
  else if(p2.indexOf('cote-de-2.html')>-1||p2.indexOf('odds-of-2.html')>-1||p2.indexOf('cuota-de-2.html')>-1||p2.indexOf('cote-2-ar.html')>-1){key='cote2';}
  else if(p2.indexOf('total-pair-impair.html')>-1||p2.indexOf('total-odd-even.html')>-1||p2.indexOf('total-par-impar.html')>-1||p2.indexOf('total-pair-impair-ar.html')>-1){key='tpi';}
  else if(p2.indexOf('resultats.html')>-1||p2.indexOf('results.html')>-1||p2.indexOf('resultados.html')>-1||p2.indexOf('resultats-ar.html')>-1){key='resultats';}
  else if(p2.indexOf('index.html')>-1||p2.indexOf('promo-codes.html')>-1||p2.indexOf('codigos-promocionales.html')>-1||p2.indexOf('promo-codes-ar.html')>-1||p2==='/'||p2===''){key='accueil';}
  if(key){var el=p.querySelector('a[data-key="'+key+'"]');if(el)el.classList.add('active');}
})();</script>"""


# ---------------------------------------------------------------- Icones du menu : vraies images (ballon, trophee, logos) + SVG dores
def _ic(src):
    return f'<img src="{src}" alt="" width="34" height="34" loading="lazy" decoding="async">'
def _crown(gid="cg", solid=False):
    if solid:
        return ('<svg class="crown" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M3 17.6 2 7.2l5.2 4.1L12 3.6l4.8 7.7L22 7.2l-1 10.4z"/>'
                '<rect x="3" y="18.6" width="18" height="2.4" rx="1.1" fill="currentColor"/></svg>')
    return (f'<svg class="crown" viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#fff3b0"/><stop offset=".55" stop-color="#facc15"/><stop offset="1" stop-color="#b7791f"/></linearGradient></defs>'
            f'<path fill="url(#{gid})" stroke="#7a4b00" stroke-width=".5" d="M3 17.6 2 7.2l5.2 4.1L12 3.6l4.8 7.7L22 7.2l-1 10.4z"/>'
            f'<circle cx="12" cy="3.4" r="1.4" fill="url(#{gid})"/><circle cx="2" cy="7" r="1.2" fill="url(#{gid})"/><circle cx="22" cy="7" r="1.2" fill="url(#{gid})"/>'
            f'<rect x="3" y="18.6" width="18" height="2.4" rx="1.1" fill="url(#{gid})"/></svg>')
_DICE = ('<svg viewBox="0 0 32 32" width="28" height="28" aria-hidden="true"><defs><linearGradient id="dgm" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff7d1"/>'
         '<stop offset="1" stop-color="#e0a800"/></linearGradient></defs><rect x="4" y="4" width="24" height="24" rx="6" fill="url(#dgm)"/>'
         '<g fill="#1a1205"><circle cx="11" cy="11" r="2.3"/><circle cx="21" cy="21" r="2.3"/><circle cx="16" cy="16" r="2.3"/><circle cx="21" cy="11" r="2.3"/><circle cx="11" cy="21" r="2.3"/></g></svg>')
_FFN = '<span class="icffn" translate="no">FFN</span>'
_I_LIVE = '<img src="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 34 34%27%3E%3Ccircle cx=%2717%27 cy=%2717%27 r=%2715%27 fill=%27%23ef4444%27 opacity=%27.25%27/%3E%3Ccircle cx=%2717%27 cy=%2717%27 r=%278%27 fill=%27%23ef4444%27/%3E%3C/svg%3E" alt="" width="34" height="34">'
# Identité visuelle (étape A, 18/12/2026) : 10 icônes 3D en SVG (pastille marine, VIP en or) dans UN fichier ico/menu-icons.svg, mis en cache une seule fois.
# Générateur : refonte-2026-12/identite/gen_icons.py. Les anciennes images (logo CM rond, ballons, étiquette FFN, emoji) ne sont plus utilisées dans le menu.
def _svgi(name, size=44, cls="mi"):
    return (f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
            f'<use href="/ico/menu-icons.svg#i-{name}"/></svg>')
_I = {"home": _svgi("home"), "codes": _svgi("codes"), "prono": _svgi("prono"), "comps": _svgi("comps"), "cote2": _svgi("cote2"),
      "tpi": _svgi("tpi"), "guide": _svgi("guide"), "res": _svgi("res"), "shop": _svgi("shop"), "vip": _svgi("vip")}
SHOP_SLUG = {"fr": "livres.html", "en": "shop.html", "es": "tienda.html", "ar": "boutique-ar.html"}
CODES_SLUG = {"fr": "codes-promo.html", "en": "bookmaker-promo-codes.html", "es": "codigos-promocionales-casas.html", "ar": "codes-promo-ar.html"}
NAV_L = {
  "fr": {"title": "Menu", "items": [("accueil", _I["home"], "Accueil", "index.html"), ("codes", _I["codes"], "Codes promo", "codes-promo.html"),
         ("analyses", _I["prono"], "Pronostics", "pronostics.html"), ("comps", _I["comps"], "Compétitions", "competitions.html"), ("cote2", _I["cote2"], "Côte de 2", "cote-de-2.html"),
         ("tpi", _I["tpi"], "Total Pair/Impair", "total-pair-impair.html"), ("guide", _I["guide"], "Guide des paris", "guide-paris-sportifs.html"), ("resultats", _I["res"], "Résultats", "resultats.html"),
         ("livres", _I["shop"], "Boutique", "livres.html"), ("vip", _I["vip"], "VIP", "vip.html")]},
  "en": {"title": "Menu", "items": [("accueil", _I["home"], "Home", "promo-codes.html"), ("codes", _I["codes"], "Promo codes", "bookmaker-promo-codes.html"),
         ("analyses", _I["prono"], "Predictions", "predictions.html"), ("comps", _I["comps"], "All competitions", "all-competitions.html"), ("cote2", _I["cote2"], "Odds of 2", "odds-of-2.html"),
         ("tpi", _I["tpi"], "Total Odd/Even", "total-odd-even.html"), ("resultats", _I["res"], "Results", "results.html"),
         ("livres", _I["shop"], "Shop", "shop.html"), ("vip", _I["vip"], "VIP", "vip-en.html")]},
  "es": {"title": "Menú", "items": [("accueil", _I["home"], "Inicio", "codigos-promocionales.html"), ("codes", _I["codes"], "Códigos promo", "codigos-promocionales-casas.html"),
         ("analyses", _I["prono"], "Pronósticos", "pronosticos.html"), ("comps", _I["comps"], "Competiciones", "all-competitions.html"), ("cote2", _I["cote2"], "Cuota de 2", "cuota-de-2.html"),
         ("tpi", _I["tpi"], "Total Par/Impar", "total-par-impar.html"), ("resultats", _I["res"], "Resultados", "resultados.html"),
         ("livres", _I["shop"], "Tienda", "tienda.html"), ("vip", _I["vip"], "VIP", "vip-es.html")]},
  "ar": {"title": "القائمة", "items": [("accueil", _I["home"], "الرئيسية", "promo-codes-ar.html"), ("codes", _I["codes"], "الرموز الترويجية", "codes-promo-ar.html"),
         ("analyses", _I["prono"], "التوقعات", "pronostics-ar.html"), ("comps", _I["comps"], "المسابقات", "all-competitions.html"), ("cote2", _I["cote2"], "رهان بضعف 2", "cote-2-ar.html"),
         ("tpi", _I["tpi"], "زوجي/فردي", "total-pair-impair-ar.html"), ("resultats", _I["res"], "النتائج", "resultats-ar.html"),
         ("livres", _I["shop"], "المتجر", "boutique-ar.html"), ("vip", _I["vip"], "VIP", "vip-ar.html")]},
}

def burger_html():
    return '<button class="burger" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>'

def navpanel_html(lang="fr", lang_links=""):
    d = NAV_L.get(lang, NAV_L["fr"])
    items = "".join(f'<a href="{href}" data-key="{key}"><span class="ic">{ic}</span>{label}</a>' for key,ic,label,href in d["items"])
    return (f'<div class="navmask"></div>\n<nav class="navpanel">\n'
            f'<div class="navpanel-head"><span>{d["title"]}</span></div>\n'
            f'<div class="navpanel-links">{items}</div>\n'
            f'<div class="navpanel-lang">{lang_links}</div>\n'
            f'</nav>{BURGER_SCRIPT}')

VIP_SLUG = {"fr":"vip.html","en":"vip-en.html","es":"vip-es.html","ar":"vip-ar.html"}
TOPLINKS_L = {
  "fr": [("Codes promo","codes-promo.html"),("Pronostics","pronostics.html"),("Côte de 2","cote-de-2.html"),("Guide des paris","guide-paris-sportifs.html"),("Résultats","resultats.html"),("Boutique","livres.html")],
  "en": [("Promo codes","bookmaker-promo-codes.html"),("Predictions","predictions.html"),("Odds of 2","odds-of-2.html"),("Results","results.html"),("Shop","shop.html")],
  "es": [("Códigos","codigos-promocionales-casas.html"),("Pronósticos","pronosticos.html"),("Cuota de 2","cuota-de-2.html"),("Resultados","resultados.html"),("Tienda","tienda.html")],
  "ar": [("الرموز","codes-promo-ar.html"),("التوقعات","pronostics-ar.html"),("رهان بضعف 2","cote-2-ar.html"),("النتائج","resultats-ar.html"),("المتجر","boutique-ar.html")],
}
HOME_L = {"fr":"index.html","en":"promo-codes.html","es":"codigos-promocionales.html","ar":"promo-codes-ar.html"}

TABBAR_L = {
  "fr": ("Accueil", "Codes", "Copier", "Livres", "VIP", "Copié !", "livres.html"),
  "en": ("Home", "Codes", "Copy", "Coupon", "VIP", "Copied!", "odds-of-2.html"),
  "es": ("Inicio", "Códigos", "Copiar", "Cupón", "VIP", "¡Copiado!", "cuota-de-2.html"),
  "ar": ("الرئيسية", "الرموز", "نسخ", "القسيمة", "VIP", "تم النسخ", "cote-2-ar.html"),
}
TABBAR_SCRIPT = """<script>(function(){var t=document.querySelector('.tabbar');if(!t)return;var p=location.pathname.split('/').pop()||'index.html';
t.querySelectorAll('a[data-p]').forEach(function(a){if(a.getAttribute('data-p')===p&&!location.hash)a.classList.add('on');});
var b=t.querySelector('.tb-ffn');b.addEventListener('click',function(){var l=b.querySelector('small'),o=l.textContent;
try{cmCopy('FFN');}catch(e){}l.textContent=b.getAttribute('data-ok');b.classList.add('ok');
if(typeof gtag==='function')gtag('event','copy_promo_code',{page_path:location.pathname,source:'tabbar'});
setTimeout(function(){l.textContent=o;b.classList.remove('ok');},1600);});})();</script>"""

def tabbar_html(lang):
    home, codes, copy, coupon, vip, ok, cslug = TABBAR_L[lang]
    h = HOME_L[lang]
    return (f'<nav class="tabbar" aria-label="Navigation rapide">'
            f'<a href="{h}" data-p="{h}"><span class="ti">{_svgi("home", 30, "ti-i")}</span>{home}</a>'
            f'<a href="{h}#bookmakers"><span class="ti">{_svgi("codes", 30, "ti-i")}</span>{codes}</a>'
            f'<button type="button" class="tb-ffn" data-ok="{ok}" aria-label="{copy} FFN"><b translate="no">FFN</b><small>{copy}</small></button>'
            f'<a href="{cslug}" data-p="{cslug}"><span class="ti">{_svgi("shop" if lang == "fr" else "cote2", 30, "ti-i")}</span>{coupon}</a>'
            f'<a href="{VIP_SLUG[lang]}" data-p="{VIP_SLUG[lang]}" class="tb-vip"><span class="ti">{_svgi("vip", 30, "ti-i")}</span>{vip}</a>'
            f'</nav>' + TABBAR_SCRIPT)

TICKER_L = {
 "fr": [("🔥 Coupon côte de 2 du jour", "cote-de-2.html"), ("⚽ Pronostics des grands matchs", "pronostics.html"),
        ("🎁 Code promo FFN : bonus jusqu'à 100 %", "#bookmakers"), ("⭐ VIP 25 000 FCFA / mois", VIP_SLUG["fr"]),
        ("✅ Mes tickets gagnants", VIP_SLUG["fr"] + "#preuves"), ("📲 Rejoins le canal Telegram", "https://t.me/marc_prono")],
 "en": [("🔥 Daily 2-odds coupon", HOME_L["en"]), ("🎁 Promo code FFN: bonus up to 100%", HOME_L["en"]),
        ("⭐ VIP from $30 / month", VIP_SLUG["en"]), ("✅ My winning tickets", VIP_SLUG["en"] + "#preuves"),
        ("📲 Join the Telegram channel", "https://t.me/marc_prono")],
 "es": [("🔥 Cupón de cuota 2 del día", HOME_L["es"]), ("🎁 Código promocional FFN: bono hasta 100 %", HOME_L["es"]),
        ("⭐ VIP 25 000 FCFA / mes", VIP_SLUG["es"]), ("✅ Mis boletos ganadores", VIP_SLUG["es"] + "#preuves"),
        ("📲 Únete al canal de Telegram", "https://t.me/marc_prono")],
 "ar": [("🔥 كوبون الأودز 2 اليومي", HOME_L["ar"]), ("🎁 كود البروموشن FFN: بونص حتى 100%", HOME_L["ar"]),
        ("⭐ VIP بـ 25 000 فرنك شهرياً", VIP_SLUG["ar"]), ("✅ تذاكري الرابحة", VIP_SLUG["ar"] + "#preuves"),
        ("📲 انضم إلى قناة تيليجرام", "https://t.me/marc_prono")],
}

TICKER_ON = False   # bandeau defilant en haut (desactive a la demande de Marc)

# Mes coupons joues (photos dans site/), affiches sur l'accueil et la page Pronostics
# (fichier, titre, cote, code coupon WinWin ou "", matchs)
COUPONS_LDC = [   # vide = section masquee (coupons du 20-21 oct. retires le 1er nov.)
]

def coupons_ldc_html():
    if not COUPONS_LDC: return ""
    cards = ""
    for f, t, c, code, m in COUPONS_LDC:
        if not os.path.exists(os.path.join(OUT, f)): continue
        cp = (f'<div class="tcode" style="margin-top:8px"><span translate="no">{code}</span>'
              f'<button class="copybtn-mini" onclick="copyCode(this,\'{code}\')">📋 Copier le code coupon</button></div>') if code else ""
        cards += (f'<figure class="vproof-card"><img src="{f}" alt="{html.escape(t)} cote {c} — Cousin Marc" loading="lazy">'
                  f'<figcaption><span>{html.escape(t)}</span><b>@{c}</b><strong style="color:var(--ink2);font-weight:600;font-size:13px">{html.escape(m)}</strong>{cp}</figcaption></figure>')
    return f'<div class="vproofs">{cards}</div>' if cards else ""

def ticker_html(lang):
    if not TICKER_ON: return ""
    ext = lambda h: ' target="_blank" rel="nofollow"' if h.startswith("http") else ""
    one = "".join(f'<a href="{h}"{ext(h)}>{t}</a>' for t, h in TICKER_L[lang])
    return f'<div class="ticker" aria-label="Infos"><div class="ticker-track">{one}{one}</div></div>'

TOPCART_SCRIPT = "<script>(function(){try{var c=JSON.parse(sessionStorage.getItem('cm_cart')||'[]'),a=document.getElementById('topcart');if(a&&c.length){a.hidden=false;a.querySelector('span').textContent=c.length}}catch(e){}})()</script>"

LANG_NAMES = {"fr": "Français", "en": "English", "es": "Español", "ar": "العربية"}
LANG_ARIA = {"fr": "Choisir la langue", "en": "Choose language", "es": "Elegir idioma", "ar": "اختر اللغة"}
GLOBE_SVG = ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9.2"/>'
             '<path d="M2.8 12h18.4M12 2.8c2.6 2.6 3.9 5.7 3.9 9.2s-1.3 6.6-3.9 9.2M12 2.8C9.4 5.4 8.1 8.5 8.1 12s1.3 6.6 3.9 9.2"/></svg>')
LANGDD_SCRIPT = ("<script>document.addEventListener('click',function(e){document.querySelectorAll('details.langdd[open]').forEach(function(d){if(!d.contains(e.target))d.removeAttribute('open')})});"
                 "document.addEventListener('keydown',function(e){if(e.key==='Escape')document.querySelectorAll('details.langdd[open]').forEach(function(d){d.removeAttribute('open')})});</script>")

def topnav(lang, langs_html, top_langs):
    links = "".join(f'<li><a href="{h}">{t}</a></li>' for t,h in TOPLINKS_L[lang])
    links += f'<li><a class="vip" href="{VIP_SLUG[lang]}">{_crown(solid=True)}VIP</a></li>'
    return (ticker_html(lang) + f'<nav class="top"><div class="wrap">'
            f'<a class="logo" href="{HOME_L[lang]}" translate="no"><img src="logo-cm-96.png?v=1" width="40" height="40" alt="" style="width:40px;height:40px;border-radius:50%;flex:none">cousin<b>marc</b></a>'
            f'<div class="navright"><ul class="toplinks">{links}</ul>{top_langs}'
            f'<a class="topcart" id="topcart" href="{SHOP_SLUG[lang]}" hidden aria-label="Panier">🛒<span></span></a>{TOPCART_SCRIPT}'
            f'{burger_html()}</div>'
            f'</div></nav>\n{navpanel_html(lang, langs_html)}{LANGDD_SCRIPT}')

def _top_langs(current, **kw):
    items = "".join(f'<a href="{kw[k]}" hreflang="{k}" lang="{k}"><b>{k.upper()}</b>{LANG_NAMES[k]}</a>' for k in ("fr","en","es","ar") if k != current and kw.get(k))
    return (f'<details class="langdd"><summary aria-label="{current.upper()} : {LANG_ARIA[current]}" title="{LANG_ARIA[current]}">{GLOBE_SVG}<b>{current.upper()}</b></summary>'
            f'<div class="langmenu"><span class="cur"><b>{current.upper()}</b>{LANG_NAMES[current]}<i>✓</i></span>{items}</div></details>')

def nav_fr(en="promo-codes.html", es=None, ar="promo-codes-ar.html"):
    return topnav("fr", f'<ul class="langrow">{_lang_items("fr", en=en, es=es, ar=ar)}</ul>', _top_langs("fr", en=en, es=es, ar=ar))

def nav_en(fr="index.html", es=None, ar="promo-codes-ar.html"):
    return topnav("en", f'<ul class="langrow">{_lang_items("en", fr=fr, es=es, ar=ar)}</ul>', _top_langs("en", fr=fr, es=es, ar=ar))

def nav_es(fr="index.html", en="promo-codes.html", ar="promo-codes-ar.html"):
    return topnav("es", f'<ul class="langrow">{_lang_items("es", fr=fr, en=en, ar=ar)}</ul>', _top_langs("es", fr=fr, en=en, ar=ar))

def nav_ar(fr="index.html", en="promo-codes.html", es="codigos-promocionales.html"):
    return topnav("ar", f'<ul class="langrow">{_lang_items("ar", fr=fr, en=en, es=es)}</ul>', _top_langs("ar", fr=fr, en=en, es=es))

NAV = nav_fr(es="codigos-promocionales.html")

def social_html():
    return "\n".join(f'<a href="{u}" rel="nofollow">{ICONS.get(n,"")}<span>{n}</span></a>' for n,u in SOCIAL)

_BAND_L = {"fr": ("Boutique", "Livres et manuels de pronostics : formation, par sport, expert.", "Entrer dans la boutique"),
           "en": ("Shop", "Betting books and manuals: training, by sport, expert.", "Visit the shop"),
           "es": ("Tienda", "Libros y manuales de pronósticos: formación, por deporte, experto.", "Entrar en la tienda"),
           "ar": ("المتجر", "كتب وأدلة التوقعات: تدريب، حسب الرياضة، مستوى الخبراء.", "ادخل المتجر")}
def livres_band(lang):
    a, b, c = _BAND_L[lang]
    a = a.replace("📚 ", "")
    covers = "".join(f'<img src="livre-cv-{k}.webp" alt="" width="60" height="80" loading="lazy" decoding="async">' for k in ("p-foot", "multi", "p-tennis", "p-hockey", "virtuels"))
    return (f'<aside class="lvband" id="lvband"><div class="wrap lvin">'
            f'<a class="lvcovers" href="{SHOP_SLUG[lang]}" aria-hidden="true" tabindex="-1">{covers}</a>'
            f'<div class="lvtxt"><b>{a}</b><span>{b}</span></div>'
            f'<a class="lvgo" href="{SHOP_SLUG[lang]}">{c} {"←" if lang == "ar" else "→"}</a></div>'
            f'<script>if(/livre|shop|tienda|boutique/.test(location.pathname)){{var x=document.getElementById("lvband");if(x)x.remove()}}</script></aside>\n')

def footer_html():
    return livres_band("fr") + f"""<footer><div class="wrap">
<div class="cols">
<div>
<h4>Navigation</h4>
<a href="codes-promo.html">Codes promo</a>
<a href="cote-de-2.html">Côte de 2</a>
<a href="pronostics.html">Pronostics</a>
<a href="resultats.html">Résultats</a>
<a href="competitions.html">Compétitions</a>
<a href="bilan.html">Mon bilan</a>
<a href="livres.html">Boutique</a>
<a href="actualites.html">Actualités</a>
<a href="a-propos.html">À propos</a>
</div>
<div>
<h4>Bookmakers</h4>
{''.join(f'<a href="{b["slug"]}.html">Code promo {b["name"]}</a>' for b in BOOKMAKERS)}
</div>
<div>
<h4>Infos</h4>
<a href="comment-sinscrire-1xbet-2026.html">Comment s'inscrire</a>
<a href="deposer-retirer-paris-afrique.html">Comment retirer</a>
<a href="jeu-responsable.html">Jeu responsable</a>
<a href="mentions-legales.html">Mentions légales</a>
<a href="quel-bookmaker-choisir.html">Quel bookmaker choisir ?</a>
<a href="code-promo-ne-marche-pas.html">Code promo qui ne marche pas</a>
</div>
<div>
<h4>Pays</h4>
{country_links_footer()}
</div>
<div>
<h4>Réseaux</h4>
<a href="https://t.me/marc_prono" rel="nofollow">Telegram</a>
<a href="https://youtube.com/@prossport" rel="nofollow">YouTube</a>
<a href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">WhatsApp</a>
</div>
</div>
<div class="warn">⚠️ Réservé aux 18 ans et +. Le jeu comporte des risques : endettement, dépendance, isolement. Jouez de manière responsable et ne misez que ce que vous pouvez vous permettre de perdre. <a href="jeu-responsable.html" style="color:var(--gold)">En savoir plus</a></div>
<p style="margin-top:18px">© 2026 Cousin Marc Pronostic · Code promo FFN · 18+ · Joue de façon responsable</p>
</div></footer>
<script>function copyCode(btn,code){{cmCopy(code).then(function(){{var t=btn.textContent;btn.textContent="✅ Copié !";setTimeout(function(){{btn.textContent=t;}},1500);}});}}</script>"""


def faq_jsonld(name, code, extra=()):
    qs = list(extra) + [
        (f"Quel est le code promo {name} en 2026 ?",
         f"Le code promo {name} valable en 2026 est {code}. Il s'utilise à l'inscription et débloque le bonus de bienvenue de {pct(name, 'fr', True)} sur le premier dépôt."),
        (f"Comment utiliser le code promo {name} {code} ?",
         f"Pendant l'inscription sur {name}, colle le code promo {code} dans le champ « Code promo ». Le bonus est crédité automatiquement après le premier dépôt."),
        (f"Le code promo {name} est-il gratuit ?",
         f"Oui, le code promo {code} est 100% gratuit. Il sert uniquement à activer le bonus de bienvenue."),
    ]
    data = {"@context":"https://schema.org","@type":"FAQPage",
            "mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in qs]}
    return json.dumps(data, ensure_ascii=False, indent=2)

STICKY_L = {"fr":("📋 Copier","S'inscrire"),"en":("📋 Copy","Register"),"es":("📋 Copiar","Registrarse"),"ar":("📋 نسخ","التسجيل")}
STICKY_BAR_ON = False   # barre collante en bas d'ecran (desactivee : bas de l'ecran laisse libre)

def sticky_bar(b, lang="fr"):
    if not STICKY_BAR_ON:
        return ""
    cp, go = STICKY_L.get(lang, STICKY_L["fr"])
    return (f'<div class="stickybar"><span class="sb-code">{b["code"]}</span>'
            f'<button class="sb-copy" aria-label="Copier le code promo {b["code"]}" onclick="copyCode(this,\'{b["code"]}\')">{cp}</button>'
            f'<a class="sb-go" href="{b["site"]}" rel="sponsored nofollow">{joinlab(b,lang,go+" "+b["name"]) if b["name"] in JOIN_APK else go+" "+b["name"]}</a></div>'
            f'<script>document.body.classList.add("has-sticky")</script>')

FEAT_L = {"fr":("Recommande du moment","Voir le code"),"en":("Featured pick","See code"),
          "es":("Recomendado","Ver código"),"ar":("الأنسب لك الآن","عرض الرمز")}
def featured_html(lang):
    b = BOOKMAKERS[0]
    tag, cta = FEAT_L.get(lang, FEAT_L["fr"])
    bonus = BK_CONTENT.get(b["slug"],{}).get("bonus",{}).get(lang, b["bonus_max"])
    if lang == "en": slug = en_slug(b)
    elif lang == "es": slug = es_slug(b)
    elif lang == "ar": slug = ar_slug(b)
    else: slug = b["slug"]
    return (f'<a class="featured" href="{slug}.html">'
            f'<div class="flogo" style="background:{BRAND[b["slug"]]}">{b["name"][:2].upper()}</div>'
            f'<div class="finfo"><div class="ftag">⭐ {tag}</div>'
            f'<div class="fname" translate="no">{b["name"]}</div>'
            f'<div class="fbonus">{bonus} · {b["code"]}</div></div>'
            f'<span class="fgo">{cta}</span></a>')

# Afroparie : le lien partenaire mene a un telechargement d'APK (pas a une page d'inscription) -> libelles honnetes
JOIN_APK = {"Afroparie": {"fr": "Télécharger l'appli", "en": "Get the app", "es": "Descargar la app", "ar": "تحميل التطبيق"}}
def joinlab(b, lang, default):
    return JOIN_APK.get(b["name"], {}).get(lang, default)

def buttons(b):
    out = f'<a class="cta" href="{b["site"]}" rel="sponsored nofollow">🌐 {joinlab(b,"fr",chr(83)+"\'inscrire sur le site")}</a>'
    for label, url in b["apps"]:
        icon = "🤖" if label in ("Android","Application") else "🍏"
        out += f'<a class="cta alt" href="{url}" rel="sponsored nofollow">{icon} {label}</a>'
    return out

def reg_block(b):
    if b["reg_code"]:
        return f'<div class="reg">Code d\'inscription : <b>{b["reg_code"]}</b></div>'
    return ""

def country_rows(b):
    return "\n".join(f'<tr><td>{html.escape(c)}</td><td>{html.escape(v)}</td><td>{b["code"]}</td></tr>' for c,v in b["countries"])

def related_block(current):
    cards=""
    for b in BOOKMAKERS:
        if b["slug"]==current: continue
        cards += f'<a href="{b["slug"]}.html" style="border-left:3px solid {BRAND[b["slug"]]}"><div class="bk" translate="no">{bk_logo(b, "rlogo", 28)}{b["name"]}</div><div class="cd">Code : {b["code"]}</div></a>\n'
    return cards


# ===== BANDEAU VIDEO YOUTUBE (haut de toutes les pages) =====
YT_VID = "Z-vnaLR3jYM"
# video principale des pages anglaises / arabes : tuto dans leur langue (Paripesa EN = la plus vue en anglais)
YT_VID_L = {"en": "mb_spbpV_0s", "ar": "r0QYlI6IXww"}
YT_CHAN = "https://youtube.com/@prossport"
YT_L = {
 "fr": ("Regarde le tuto en vidéo", "S'abonner à la chaîne"),
 "en": ("Watch the video tutorial", "Subscribe to the channel"),
 "es": ("Mira el tutorial en vídeo", "Suscríbete al canal"),
 "ar": ("شاهد الشرح بالفيديو", "اشترك في القناة"),
}
VIDEO_L = {
 "fr": ("Commence ici", "Regarde la vidéo avant de t'inscrire", "Je t'explique pas à pas comment créer ton compte, entrer le code promo et faire ton premier dépôt.", "S'abonner à la chaîne", "Lire la vidéo"),
 "en": ("Start here", "Watch the video before you sign up", "Step by step: how to create your account, enter the promo code and make your first deposit.", "Subscribe to the channel", "Play video"),
 "es": ("Empieza aquí", "Mira el vídeo antes de registrarte", "Paso a paso: cómo crear tu cuenta, poner el código promocional y hacer tu primer depósito.", "Suscríbete al canal", "Reproducir vídeo"),
 "ar": ("ابدأ من هنا", "شاهد الفيديو قبل التسجيل", "خطوة بخطوة: كيف تنشئ حسابك وتدخل الرمز الترويجي وتقوم بأول إيداع.", "اشترك في القناة", "تشغيل الفيديو"),
}
# icône dessinée (au lieu de l'emoji 📊) : même trait que le reste, prend la couleur du texte
ICON_CHART = ('<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" '
              'stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h16"/><path d="M7 16v-5"/><path d="M12 16V7"/><path d="M17 16v-8"/></svg>')

def video_block(lang):
    kick, title, sub, subscribe, play = VIDEO_L.get(lang, VIDEO_L["fr"])
    vid = YT_VID_L.get(lang, YT_VID)
    return (f'<section class="vidhero" id="video"><div class="wrap vidgrid">'
      f'<div class="yt-facade" data-yt="{vid}" data-yt-title="{title}" role="button" tabindex="0" aria-label="{play} : {title}">'
      f'<img src="yt/{vid}.webp" alt="{title} — Cousin Marc" width="480" height="360" loading="lazy" decoding="async">'
      f'<span class="ytf-play" aria-hidden="true">▶</span></div>'
      f'<div class="vidtext"><p class="kicker">🎥 {kick}</p><h2>{title}</h2><p>{sub}</p>'
      f'<a class="ytsub" href="{YT_CHAN}" target="_blank" rel="nofollow">▶ {subscribe}</a></div>'
      f'</div></section>')

def youtube_banner(lang):
    title, sub = YT_L.get(lang, YT_L["fr"])
    vid = YT_VID_L.get(lang, YT_VID)
    css = ""
    return (f'{css}<div class="ytbar wrap">'
      f'<a class="ytthumb" href="https://youtu.be/{vid}" target="_blank" rel="nofollow">'
      f'<img src="yt/{vid}.webp" alt="{title} - Cousin Marc" loading="lazy" width="132" height="78">'
      f'<span class="ytplay">▶</span></a>'
      f'<div class="ytinfo"><div class="yttitle">🎥 {title}</div>'
      f'<a class="ytsub" href="{YT_CHAN}" target="_blank" rel="nofollow">▶ {sub}</a></div>'
      f'</div>')


# ---------------------------------------------------------------- Animations entre les pages (decoratif)
# Le petit script choisit une animation au hasard au clic, et la page suivante la joue a l'ouverture.
# Navigateurs sans « View Transitions » : seules les bulles s'affichent, la page s'ouvre normalement.
VT_HEAD = """<script>(function(){try{var R=matchMedia('(prefers-reduced-motion: reduce)').matches,n=navigator,L=(n.deviceMemory&&n.deviceMemory<=4)||(n.connection&&n.connection.saveData)||(/Android/.test(n.userAgent)&&(n.hardwareConcurrency||8)<=4);if(L)document.documentElement.classList.add('cm-lite');if(R||L)return;var d=document.documentElement,k='cmvt',v=JSON.parse(sessionStorage.getItem(k)||'null');if(v&&Date.now()-v.t<4000){d.setAttribute('data-vt',v.a);d.style.setProperty('--vx',v.x+'%');d.style.setProperty('--vy',v.y+'%');if(v.a==='bulles')addEventListener('DOMContentLoaded',function(){cmBubbles(16,null)});}sessionStorage.removeItem(k);
function mk(c,st){var e=document.createElement('i');e.className=c;e.setAttribute('aria-hidden','true');for(var p in st)e.style[p]=st[p];return e;}
window.cmBubbles=function(n,pt){var w=document.createElement('div');w.className='cm-bubbles';w.setAttribute('aria-hidden','true');for(var i=0;i<n;i++){var z=10+Math.random()*(pt?22:46);var b=mk('cm-b',{width:z+'px',height:z+'px'});if(pt){b.style.left=pt.x+'px';b.style.top=pt.y+'px';var a=Math.random()*6.283,r=40+Math.random()*90;b.style.setProperty('--dx',Math.cos(a)*r+'px');b.style.setProperty('--dy',Math.sin(a)*r+'px');b.classList.add('burst');}else{b.style.left=(Math.random()*100)+'vw';b.style.animationDelay=(Math.random()*.35)+'s';b.style.animationDuration=(.9+Math.random()*.7)+'s';b.style.setProperty('--sw',(Math.random()*40-20)+'px');}w.appendChild(b);}document.body.appendChild(w);setTimeout(function(){w.remove()},1900);};
addEventListener('click',function(e){var t=e.target.closest('a,button,.chip,.cta');if(!t||e.button||e.ctrlKey||e.metaKey||e.shiftKey)return;var h=t.getAttribute&&t.getAttribute('href');if(!h||h.charAt(0)==='#'||t.target==='_blank'||/^(mailto|tel|javascript):/.test(h))return;var u=new URL(h,location.href);if(u.origin!==location.origin)return;var A=['glisse'];sessionStorage.setItem(k,JSON.stringify({a:A[Math.floor(Math.random()*A.length)],x:Math.round(e.clientX/innerWidth*100),y:Math.round(e.clientY/innerHeight*100),t:Date.now()}));},true);var SQ='a.cta,.tgo,.tmore,.bkjoin,.copybtn-mini,.toptg,.topffn,.chip,.social a,.langlink,.navpanel-links a,button';addEventListener('pointerdown',function(e){var t=e.target.closest&&e.target.closest(SQ);if(!t)return;var r=document.createElement('i');r.className='cm-rip';r.setAttribute('aria-hidden','true');r.style.left=e.clientX+'px';r.style.top=e.clientY+'px';document.body.appendChild(r);setTimeout(function(){r.remove()},750);t.classList.remove('cm-sq');void t.offsetWidth;t.classList.add('cm-sq');setTimeout(function(){t.classList.remove('cm-sq')},520);if(navigator.vibrate&&e.pointerType==='touch')try{navigator.vibrate(8)}catch(_){}},{passive:true});addEventListener('DOMContentLoaded',function(){if(!('IntersectionObserver' in window))return;var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('cm-wet');io.unobserve(x.target);}})},{threshold:.12});document.querySelectorAll('.tcard,.mcard,.coupon-card,.vproof-card,.hubcard,.fact,.tgband,.bkrow').forEach(function(el){var b=el.getBoundingClientRect();if(b.top>innerHeight)io.observe(el);});});}catch(_){}})();</script>"""

CSS += r"""
/* ---------- Animations entre les pages (decoratif, desactive si « reduire les animations ») ---------- */
@view-transition{navigation:auto}
::view-transition-old(root),::view-transition-new(root){animation-duration:.5s;animation-timing-function:cubic-bezier(.2,.7,.2,1)}
html[data-vt="cercle"]::view-transition-old(root){animation:none}
html[data-vt="cercle"]::view-transition-new(root){animation:vt-cercle .6s cubic-bezier(.2,.7,.2,1) both}
@keyframes vt-cercle{from{clip-path:circle(0 at var(--vx,50%) var(--vy,50%))}to{clip-path:circle(150% at var(--vx,50%) var(--vy,50%))}}
html[data-vt="glisse"]::view-transition-old(root){animation:vt-out .35s ease both}
html[data-vt="glisse"]::view-transition-new(root){animation:vt-up .5s cubic-bezier(.2,.7,.2,1) both}
@keyframes vt-out{to{opacity:0;transform:translateY(-24px)}}
@keyframes vt-up{from{opacity:0;transform:translateY(40px)}}
html[data-vt="zoom"]::view-transition-old(root){animation:vt-zout .35s ease both}
html[data-vt="zoom"]::view-transition-new(root){animation:vt-zin .5s cubic-bezier(.2,.7,.2,1) both}
@keyframes vt-zout{to{opacity:0;transform:scale(1.04)}}
@keyframes vt-zin{from{opacity:0;transform:scale(.94)}}
html[data-vt="bulles"]::view-transition-old(root){animation:vt-fade .4s ease both}
html[data-vt="bulles"]::view-transition-new(root){animation:vt-fadein .5s ease both}
@keyframes vt-fade{to{opacity:0}}
@keyframes vt-fadein{from{opacity:0}}
/* bulles d'eau */
.cm-bubbles{position:fixed;inset:0;pointer-events:none;z-index:9999;overflow:hidden}
.cm-b{position:absolute;bottom:-70px;border-radius:50%;
  background:radial-gradient(circle at 30% 28%,rgba(255,255,255,.95) 0 10%,rgba(191,219,254,.55) 22%,rgba(59,130,246,.18) 58%,rgba(59,130,246,.05) 70%);
  border:1.5px solid rgba(147,197,253,.75);box-shadow:inset -3px -4px 8px rgba(29,78,216,.18),0 0 10px rgba(147,197,253,.35);
  animation:cm-rise 1.2s cubic-bezier(.3,.6,.4,1) forwards}
@keyframes cm-rise{0%{transform:translate(0,0) scale(.6);opacity:0}15%{opacity:1}50%{transform:translate(var(--sw,0),-55vh) scale(1)}100%{transform:translate(calc(var(--sw,0) * -1),-115vh) scale(1.1);opacity:0}}
.cm-b.burst{bottom:auto;margin:-8px 0 0 -8px;animation:cm-burst .65s cubic-bezier(.2,.8,.3,1) forwards}
@keyframes cm-burst{0%{transform:translate(0,0) scale(.3);opacity:.95}80%{opacity:.8}100%{transform:translate(var(--dx),var(--dy)) scale(1);opacity:0}}
@media(prefers-reduced-motion:reduce){@view-transition{navigation:none}.cm-bubbles{display:none}}
"""

def match_og_image(m, lang="fr"):
    """Image de partage (WhatsApp/Telegram/Facebook) propre a chaque match : site/og/<slug>.jpg.
    Generee en local (Pillow + polices Windows) ; sur Netlify (sans Pillow) on reutilise le fichier deja commite."""
    rel = f"og/{m['slug_en'] if lang == 'en' else m['slug']}.jpg"
    path = os.path.join(OUT, rel)
    if os.path.exists(path):
        return f"{BASE}/{rel}"
    try:
        from PIL import Image, ImageDraw, ImageFont
        fdir = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
        F = lambda name, size: ImageFont.truetype(os.path.join(fdir, name), size)
        F("seguibl.ttf", 10)
    except Exception:
        return None
    W, H = 1200, 630
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):  # degrade nuit de stade
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(8 + 10 * t), int(14 + 26 * t), int(28 + 40 * t)))
    d.ellipse([W // 2 - 260, 150, W // 2 + 260, 670], outline=(40, 70, 110), width=3)   # rond central
    d.line([(W // 2, 0), (W // 2, H)], fill=(30, 55, 90), width=2)
    lime, gold, white, grey = (182, 255, 59), (255, 200, 61), (255, 255, 255), (170, 185, 205)
    def fit(text, font, maxw, start):
        s = start
        while s > 30 and d.textlength(text, font=F(font, s)) > maxw:
            s -= 4
        return F(font, s)
    en = lang == "en"
    tl = lambda t: TEAM_L.get(t, {}).get("en", t) if en else t
    if en:
        jour = f'{m["dt"]:%A} {m["dt"].day} {_MOIS_EN[m["dt"].month - 1]} · {m["dt"]:%H:%M} (Lagos / Douala)'.upper()
        comp = COMP_L.get(m.get("competition", ""), {}).get("en", m.get("competition") or "Football")
    else:
        jour = f'{_JOURS_FR[m["dt"].weekday()]} {m["dt"].day} {_MOIS_FR[m["dt"].month - 1]} · {m["dt"]:%H}h{m["dt"]:%M} (Douala)'.upper()
        comp = m.get("competition") or "Football"
    pick = (m.get("pronostic_en") or m["pronostic"]) if en else m["pronostic"]
    lab_txt, promo_txt = ("MY PREDICTION", "PROMO CODE FFN") if en else ("MON PRONOSTIC", "CODE PROMO FFN")
    d.text((60, 50), comp.upper(), font=F("segoeuib.ttf", 30), fill=gold)
    d.text((60, 92), jour, font=F("segoeuib.ttf", 26), fill=grey)
    d.text((W - 60, 50), "COUSIN MARC", font=F("seguibl.ttf", 30), fill=white, anchor="ra")
    teams = f'{tl(m["equipe1"])}  –  {tl(m["equipe2"])}'.upper()
    ft = fit(teams, "seguibl.ttf", W - 120, 96)
    d.text((W // 2, 250), teams, font=ft, fill=white, anchor="mm")
    lab = F("segoeuib.ttf", 28)
    pr = fit(pick.upper(), "seguibl.ttf", W - 220, 60)
    pw = max(d.textlength(pick.upper(), font=pr), d.textlength(lab_txt, font=lab)) + 80
    d.rounded_rectangle([W // 2 - pw / 2, 330, W // 2 + pw / 2, 470], radius=28, fill=(14, 30, 52), outline=lime, width=4)
    d.text((W // 2, 365), lab_txt, font=lab, fill=grey, anchor="mm")
    d.text((W // 2, 425), pick.upper(), font=pr, fill=lime, anchor="mm")
    d.rectangle([0, H - 90, W, H], fill=(5, 10, 20))
    d.text((60, H - 45), promo_txt, font=F("seguibl.ttf", 38), fill=gold, anchor="lm")
    d.text((W - 60, H - 45), "cousinmarc-pronostic.com", font=F("segoeuib.ttf", 30), fill=white, anchor="rm")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, "JPEG", quality=86, optimize=True)
    return f"{BASE}/{rel}"

_ORG_LD = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "Organization", "name": "Cousin Marc Pronostic",
    "alternateName": ["Cousin Marc", "كوزين مارك"], "url": BASE + "/", "logo": BASE + "/logo-cousin-marc.png",
    "sameAs": [u for _, u in SOCIAL]}, ensure_ascii=False) + '</script>'

# Police des titres integree en base64 dans le <head> (18/12/2026) : une police en fichier separe, meme prechargee, ouvre une connexion
# de plus et retardait l'affichage principal d'environ 0,5 s en simulation mobile. Texte courant = police systeme (aucun telechargement).
import base64 as _b64
_FONT_TITRES = _b64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "theme", "polices", "BricolageGrotesque-titres.woff2"), "rb").read()).decode()
FONT_FACE_HTML = (
 '<style>@font-face{font-family:"Bricolage Grotesque";font-style:normal;font-weight:700 800;font-display:swap;'
 'src:url(data:font/woff2;base64,' + _FONT_TITRES + ') format("woff2");'
 'unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}</style>')
# Google Analytics : le stub gtag() et la file dataLayer restent en ligne (aucun evenement perdu : ils sont rejoues au chargement),
# seul le gros fichier gtag/js (184 Ko) est charge APres la page : premiere interaction (toucher, defilement, clavier), OU GA_DELAY_MS
# apres la fin du chargement, OU quand le visiteur quitte/cache la page. Mettre GA_DELAY_MS = 0 pour revenir au chargement immediat.
GA_DELAY_MS = 3500
GTAG_HEAD = """<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-4LDDTEQ1GB');
(function(){var done=0,D=__D__;function go(){if(done)return;done=1;var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id=G-4LDDTEQ1GB';document.head.appendChild(s)}
if(!D){go();return}
['pointerdown','keydown','scroll','touchstart'].forEach(function(e){addEventListener(e,go,{once:true,passive:true})});
addEventListener('visibilitychange',function(){if(document.visibilityState==='hidden')go()});addEventListener('pagehide',go);
if(document.readyState==='complete')setTimeout(go,D);else addEventListener('load',function(){setTimeout(go,D)})})();</script>""".replace("__D__", str(GA_DELAY_MS))

# ---- Correctif 21/12/2026 : le menu des langues suit les vraies traductions (hreflang) de la page. Sans traduction,
# le lien vers l'accueil de l'autre langue est annonce comme tel (« accueil »), jamais presente comme une traduction.
_LANG_HOME = {"fr": "index.html", "en": "promo-codes.html", "es": "codigos-promocionales.html", "ar": "promo-codes-ar.html"}
_LANG_REPLI = {"fr": ("accueil", "Pas de traduction de cette page : page d'accueil en {n}"),
               "en": ("home page", "No translation of this page: {n} home page"),
               "es": ("inicio", "Esta página no está traducida: página de inicio en {n}"),
               "ar": ("الرئيسية", "لا توجد ترجمة لهذه الصفحة: الصفحة الرئيسية بلغة {n}")}
def _nav_langs(nav, lang, alternates, canonical):
    if "langdd" not in nav: return nav
    alt = {}
    for k, u in zip(("fr", "en", "es", "ar"), alternates or ()):
        if u: alt[k] = u.replace(BASE + "/", "") or _LANG_HOME[k]
    here = canonical.replace(BASE + "/", "").replace(BASE, "")
    is_home = here in ("", "index.html") or here in _LANG_HOME.values()
    mot, expl = _LANG_REPLI.get(lang, _LANG_REPLI["fr"])
    for k in ("fr", "en", "es", "ar"):
        if k == lang: continue
        K = k.upper()
        dd = re.compile(r'<a href="([^"]*)" hreflang="' + k + r'" lang="' + k + r'"><b>' + K + r'</b>' + re.escape(LANG_NAMES[k]) + r'</a>')
        row = re.compile(r'<li><a href="([^"]*)" class="langlink">' + K + r'</a></li>')
        if k in alt:
            nav = dd.sub(lambda m_: f'<a href="{alt[k]}" hreflang="{k}" lang="{k}"><b>{K}</b>{LANG_NAMES[k]}</a>', nav)
            nav = row.sub(lambda m_: f'<li><a href="{alt[k]}" class="langlink">{K}</a></li>', nav)
        elif not is_home:
            t = html.escape(expl.format(n=LANG_NAMES[k]), quote=True)
            nav = dd.sub(lambda m_: (f'<a href="{m_.group(1)}" hreflang="{k}" lang="{k}" title="{t}"><b>{K}</b>{LANG_NAMES[k]}<small class="repli">{mot}</small></a>'
                                     if m_.group(1) in _LANG_HOME.values() else m_.group(0)), nav)
            nav = row.sub(lambda m_: (f'<li><a href="{m_.group(1)}" class="langlink" title="{t}">{K}</a></li>' if m_.group(1) in _LANG_HOME.values() else m_.group(0)), nav)
    return nav

def head(title, desc, canonical, extra="", nav=None, lang="fr", alternates=None, image=None, show_youtube=True, preload_img=None):
    if nav is None: nav = NAV
    nav = _nav_langs(nav, lang, alternates, canonical)
    hreflang = ""
    if alternates:
        fr_url, en_url = alternates[0], alternates[1]
        es_url = alternates[2] if len(alternates) > 2 else None
        ar_url = alternates[3] if len(alternates) > 3 else None
        hreflang = f'<link rel="alternate" hreflang="fr" href="{fr_url}"><link rel="alternate" hreflang="en" href="{en_url}">'
        if es_url:
            hreflang += f'<link rel="alternate" hreflang="es" href="{es_url}">'
        if ar_url:
            hreflang += f'<link rel="alternate" hreflang="ar" href="{ar_url}">'
        hreflang += f'<link rel="alternate" hreflang="x-default" href="{fr_url}">'
    oglocale = {"fr":"fr_FR","en":"en_US","es":"es_ES","ar":"ar_AR"}.get(lang,"fr_FR")
    diratt = ' dir="rtl"' if lang=="ar" else ''
    if lang == "ar" and "كوزين مارك" not in title:   # les gens cherchent aussi le nom en lettres arabes
        title = title.replace("| Cousin Marc", "| كوزين مارك Cousin Marc")
    ogimg = image if image else f"{BASE}/og-cousinmarc-v3.jpg"
    # Polices hebergees (17-18/12/2026) : plus de feuille Google bloquante ni de 2 origines a joindre. Fichiers OFL dans site/fonts/.
    # L'arabe garde la feuille Google pour IBM Plex Sans Arabic seulement.
    FONTS_AR = ""  # phase 3 : plus de police Google pour l'arabe (police systeme Android, page plus rapide)
    PRELOAD_HERO = "".join(f'<link rel="preload" as="image" href="{u}" fetchpriority="high"{(" media=" + chr(34) + m + chr(34)) if m else ""}>' for u, m in (preload_img or ()))
    return f"""<!DOCTYPE html>
<html lang="{lang}"{diratt}><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
{PRELOAD_HERO}{FONT_FACE_HTML}{FONTS_AR}
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
{hreflang}
<meta name="robots" content="index, follow">
<link rel="icon" href="favicon.ico?v=3" sizes="any"><link rel="icon" type="image/svg+xml" href="favicon.svg?v=3">
<link rel="icon" type="image/png" sizes="48x48" href="favicon-48.png?v=3"><link rel="icon" type="image/png" sizes="192x192" href="favicon-192.png?v=3">
<link rel="apple-touch-icon" href="apple-touch-icon.png?v=3"><meta name="theme-color" content="#070d1a">{_ORG_LD if canonical.rstrip("/") in (BASE, BASE + "/index.html") else ""}<link rel="manifest" href="manifest.json"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="default"><meta name="apple-mobile-web-app-title" content="Cousin Marc"><meta name="mobile-web-app-capable" content="yes"><script>if("serviceWorker"in navigator)addEventListener("load",function(){{navigator.serviceWorker.register("/sw.js").catch(function(){{}})}})</script><script src="app.js?v={APP_JS_V}" defer></script>
<meta property="og:type" content="website"><meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}"><meta property="og:url" content="{canonical}">
<meta property="og:locale" content="{oglocale}">
<meta property="og:image" content="{ogimg}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}"><meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{ogimg}">
{extra}
{GTAG_HEAD}
<script>/* copie avec secours : les navigateurs intégrés (Facebook, Telegram, vieux Android) n'ont pas toujours navigator.clipboard */
function cmCopy(t){{return new Promise(function(ok){{function fb(){{var a=document.createElement("textarea");a.value=t;a.setAttribute("readonly","");a.style.position="fixed";a.style.top="0";a.style.opacity="0";document.body.appendChild(a);a.select();a.setSelectionRange(0,t.length);try{{document.execCommand("copy");}}catch(_){{}}a.remove();ok();}}
if(navigator.clipboard&&window.isSecureContext){{navigator.clipboard.writeText(t).then(ok,fb);}}else{{fb();}}}});}}</script>
<script>document.addEventListener("click",function(e){{try{{
  var t=e.target.closest('a[rel*="sponsored"]');
  if(t&&typeof gtag==="function"){{gtag("event","affiliate_click",{{"link_url":t.href,"link_text":t.textContent.trim(),"page_path":location.pathname}});}}
  var c=e.target.closest(".copybtn,.copybtn-mini,.sb-copy");
  if(c&&typeof gtag==="function"){{gtag("event","copy_promo_code",{{"page_path":location.pathname}});}}
  var tg=e.target.closest("#cm-tg,a[href*='t.me/']");
  if(tg&&typeof gtag==="function"){{gtag("event","telegram_click",{{"page_path":location.pathname}});}}
  var wa=e.target.closest("a[href*='whatsapp.com']");
  if(wa&&typeof gtag==="function"){{gtag("event","whatsapp_click",{{"page_path":location.pathname}});}}
  var yt=e.target.closest(".yt-facade");
  if(yt){{
    var id=yt.getAttribute("data-yt"), ttl=yt.getAttribute("data-yt-title")||"";
    var ifr=document.createElement("iframe");
    ifr.src="https://www.youtube.com/embed/"+id+"?autoplay=1";
    ifr.title=ttl;ifr.loading="lazy";ifr.allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";ifr.allowFullscreen=true;
    ifr.style.position="absolute";ifr.style.inset="0";ifr.style.width="100%";ifr.style.height="100%";ifr.style.border="0";
    yt.innerHTML="";yt.appendChild(ifr);
    if(typeof gtag==="function")gtag("event","video_play",{{"video_id":id,"page_path":location.pathname}});
  }}
}}catch(err){{}}}});
document.addEventListener("keydown",function(e){{var f=e.target.closest&&e.target.closest(".yt-facade");if(f&&(e.key==="Enter"||e.key===" ")){{e.preventDefault();f.click();}}}});</script>
<link rel="stylesheet" href="style.css?v=2026-12n"><script>
document.addEventListener("DOMContentLoaded",function(){{
  try{{
    var b=Math.floor(Date.now()/600000); /* recharge les coupons toutes les 10 min */
    document.querySelectorAll("[data-gh]").forEach(function(e){{
      var u=e.getAttribute("data-gh")+"?t="+b;
      if(e.tagName==="IMG"){{
        /* image lointaine (coupon GitHub, 100 Ko) : on ne la charge qu'a ~400 px de l'ecran, pas au demarrage */
        if(e.loading==="lazy"&&"IntersectionObserver" in window){{
          new IntersectionObserver(function(en,ob){{en.forEach(function(x){{if(x.isIntersecting){{e.src=u;ob.disconnect();}}}});}},{{rootMargin:"400px 0px"}}).observe(e);
        }} else {{ e.src=u; }}
      }}
      else if(e.tagName==="SOURCE"){{ e.src=u; var v=e.closest("video"); if(v){{ v.load(); }} }}
    }});
  }}catch(e){{}}
  try{{
    if(!document.getElementById("cm-tg")){{
      var t=document.createElement("a");
      t.id="cm-tg"; t.href="https://t.me/marc_prono"; t.target="_blank"; t.rel="nofollow";
      t.setAttribute("aria-label","Telegram Cousin Marc");
      t.innerHTML='<svg width="30" height="30" viewBox="0 0 24 24" fill="#fff"><path d="M9.78 18.65l.28-4.23 7.68-6.92c.34-.31-.07-.46-.52-.19L7.74 13.3 3.64 12c-.88-.25-.89-.86.2-1.3l15.97-6.16c.73-.33 1.43.18 1.15 1.3l-2.72 12.81c-.19.91-.74 1.13-1.5.71l-4.14-3.05-1.99 1.93c-.23.23-.42.42-.83.42z"/></svg>';
      var sb=document.querySelector(".stickybar");
      if(true){{ /* bulle Telegram retiree : bas de page libre (Telegram est dans le bas de page) */ }}
      else if(sb&&window.innerWidth<900){{
        /* mobile avec barre du bas : le bouton Telegram s'integre a la barre (ne cache plus le contenu) */
        t.className="sb-tg"; t.querySelector("svg").setAttribute("width","24"); t.querySelector("svg").setAttribute("height","24");
        sb.appendChild(t);
      }} else {{
        var s=t.style;
        s.position="fixed"; s.bottom="18px"; s.width="56px"; s.height="56px";
        s.background="#229ED9"; s.borderRadius="50%"; s.display="flex";
        s.alignItems="center"; s.justifyContent="center";
        s.boxShadow="0 6px 18px rgba(0,0,0,.3)"; s.zIndex="80";
        if(document.documentElement.dir==="rtl"){{ s.left="18px"; }} else {{ s.right="18px"; }}
        document.body.appendChild(t);
      }}
    }}
  }}catch(e){{}}
}});
</script>{VT_HEAD}</head><body>{nav}{video_block(lang) if show_youtube else ""}"""


# ===== CONTENU ENRICHI (SEO) pour WinWin & Megapari =====
EXTRA_LABELS = {
 "fr":{"avis":"Avis sur","atouts":"Les atouts","faq":"Questions fréquentes"},
 "en":{"avis":"Review of","atouts":"Highlights","faq":"FAQ"},
 "es":{"avis":"Reseña de","atouts":"Ventajas","faq":"Preguntas frecuentes"},
 "ar":{"avis":"مراجعة","atouts":"المزايا","faq":"أسئلة شائعة"},
}
BK_EXTRA = {
 "code-promo-winwin": {
  "fr":{"rev":["WinWin est un bookmaker en forte croissance en Afrique francophone, très populaire au Cameroun, au Sénégal, en Côte d'Ivoire et au Bénin. En 2026, il se distingue par une application mobile légère qui fonctionne même avec une connexion lente, des cotes compétitives sur le football africain et international, et des dépôts et retraits en Mobile Money rapides et sans frais cachés.","Avec le code promo WinWin FFN, tu actives le bonus de bienvenue maximum dès ton premier dépôt. Le code se saisit une seule fois, à la création de ton compte. WinWin propose aussi les paris en direct, le cash-out et des promotions régulières, ce qui en fait une vraie alternative aux grands noms du marché."],
   "pros":["Application légère, idéale même en connexion faible","Dépôts et retraits Mobile Money rapides","Cotes attractives sur le football africain","Code promo FFN pour le bonus maximum"],
   "faq":[("Le code promo WinWin FFN est-il gratuit ?","Oui, le code promo FFN est 100% gratuit. Tu le saisis à l'inscription pour débloquer ton bonus de bienvenue, sans aucun frais."),("Comment déposer sur WinWin en Afrique ?","WinWin accepte le Mobile Money (Orange Money, MTN MoMo, Moov Money…) selon ton pays. Le dépôt est instantané et le retrait rapide.")]},
  "en":{"rev":["WinWin is a fast-growing bookmaker in French-speaking Africa, very popular in Cameroon, Senegal, Ivory Coast and Benin. In 2026 it stands out with a lightweight mobile app that works even on a slow connection, competitive odds on African and international football, and fast Mobile Money deposits and withdrawals with no hidden fees.","With the WinWin promo code FFN, you unlock the maximum welcome bonus on your first deposit. You enter the code once, when creating your account. WinWin also offers live betting, cash-out and regular promotions, making it a real alternative to the big names."],
   "pros":["Lightweight app, great even on a weak connection","Fast Mobile Money deposits and withdrawals","Attractive odds on African football","FFN promo code for the maximum bonus"],
   "faq":[("Is the WinWin promo code FFN free?","Yes, the FFN code is 100% free. Enter it at registration to unlock your welcome bonus, with no fees."),("How do I deposit on WinWin in Africa?","WinWin accepts Mobile Money (Orange Money, MTN MoMo, Moov Money…) depending on your country. Deposits are instant and withdrawals are fast.")]},
  "es":{"rev":["WinWin es una casa de apuestas en pleno crecimiento en el África francófona, muy popular en Camerún, Senegal, Costa de Marfil y Benín. En 2026 destaca por una aplicación móvil ligera que funciona incluso con conexión lenta, cuotas competitivas en el fútbol africano e internacional, y depósitos y retiros Mobile Money rápidos y sin comisiones ocultas.","Con el código promocional WinWin FFN, activas el bono de bienvenida máximo en tu primer depósito. El código se introduce una sola vez, al crear tu cuenta. WinWin también ofrece apuestas en vivo, cash-out y promociones regulares."],
   "pros":["App ligera, ideal incluso con conexión débil","Depósitos y retiros Mobile Money rápidos","Cuotas atractivas en el fútbol africano","Código FFN para el bono máximo"],
   "faq":[("¿El código promocional WinWin FFN es gratis?","Sí, el código promocional FFN es 100% gratuito. Introdúcelo al registrarte para desbloquear tu bono de bienvenida, sin comisiones."),("¿Cómo depositar en WinWin?","WinWin acepta Mobile Money (Orange Money, MTN MoMo, Moov Money…) según tu país. El depósito es instantáneo y el retiro rápido.")]},
  "ar":{"rev":["WinWin شركة مراهنات سريعة النمو في إفريقيا الناطقة بالفرنسية، وتحظى بشعبية كبيرة في الكاميرون والسنغال وساحل العاج وبنين. في 2026 تتميّز بتطبيق خفيف يعمل حتى مع اتصال ضعيف، ونسب تنافسية على كرة القدم الإفريقية والدولية، وإيداعات وسحوبات Mobile Money سريعة دون رسوم خفية.","باستخدام رمز WinWin الترويجي FFN، تفعّل أقصى مكافأة ترحيب عند إيداعك الأول. يُدخل الرمز مرة واحدة عند إنشاء الحساب. كما يوفّر WinWin المراهنة المباشرة وسحب الأرباح المبكر وعروضًا منتظمة."],
   "pros":["تطبيق خفيف مناسب حتى مع اتصال ضعيف","إيداعات وسحوبات Mobile Money سريعة","نسب جذّابة على كرة القدم الإفريقية","رمز FFN للحصول على المكافأة القصوى"],
   "faq":[("هل رمز WinWin الترويجي FFN مجاني؟","نعم، الرمز الترويجي FFN مجاني 100%. أدخله عند التسجيل لتفعيل مكافأة الترحيب دون أي رسوم."),("كيف أودع في WinWin؟","يقبل WinWin خدمة Mobile Money (Orange Money، MTN MoMo، Moov Money…) حسب بلدك. الإيداع فوري والسحب سريع.")]},
 },
 "code-promo-megapari": {
  "fr":{"rev":["Megapari est une plateforme moderne qui réunit paris sportifs et casino, avec une couverture impressionnante : des milliers d'événements chaque jour, un très large choix de marchés et des cotes parmi les plus élevées. En 2026, Megapari séduit de plus en plus de parieurs grâce à son interface fluide, ses promotions fréquentes et son bonus de bienvenue généreux.","En saisissant le code promo Megapari FFN à l'inscription, tu débloques le bonus maximum sur ton premier dépôt. Megapari accepte de nombreux moyens de paiement, dont le Mobile Money et les cryptomonnaies, et propose un service client réactif."],
   "pros":["Paris sportifs + casino sur une seule plateforme","Cotes élevées et marchés très variés","Paiements Mobile Money et cryptomonnaies","Code promo FFN pour le bonus maximum"],
   "faq":[("Quel est le code promo Megapari en 2026 ?","Le code promo Megapari est FFN. Saisis-le à l'inscription pour activer ton bonus de bienvenue maximum."),("Megapari propose-t-il un casino ?","Oui, Megapari combine paris sportifs et casino en ligne (machines à sous, jeux en direct) sur la même plateforme.")]},
  "en":{"rev":["Megapari is a modern platform that combines sports betting and casino, with impressive coverage: thousands of events every day, a very wide choice of markets and some of the highest odds. In 2026, Megapari is winning over more and more bettors thanks to its smooth interface, frequent promotions and generous welcome bonus.","By entering the Megapari promo code FFN at registration, you unlock the maximum bonus on your first deposit. Megapari accepts many payment methods, including Mobile Money and cryptocurrencies, and offers responsive customer support."],
   "pros":["Sports betting + casino on one platform","High odds and a very wide range of markets","Mobile Money and crypto payments","FFN promo code for the maximum bonus"],
   "faq":[("What is the Megapari promo code in 2026?","The Megapari promo code is FFN. Enter it at registration to activate your maximum welcome bonus."),("Does Megapari have a casino?","Yes, Megapari combines sports betting and an online casino (slots, live games) on the same platform.")]},
  "es":{"rev":["Megapari es una plataforma moderna que combina apuestas deportivas y casino, con una cobertura impresionante: miles de eventos cada día, una amplísima variedad de mercados y algunas de las cuotas más altas. En 2026, Megapari conquista a cada vez más apostadores gracias a su interfaz fluida, sus promociones frecuentes y su generoso bono de bienvenida.","Al introducir el código promocional Megapari FFN al registrarte, desbloqueas el bono máximo en tu primer depósito. Megapari acepta muchos métodos de pago, incluyendo Mobile Money y criptomonedas, y ofrece un servicio al cliente ágil."],
   "pros":["Apuestas deportivas + casino en una plataforma","Cuotas altas y mercados muy variados","Pagos Mobile Money y criptomonedas","Código FFN para el bono máximo"],
   "faq":[("¿Cuál es el código promocional de Megapari en 2026?","El código promocional de Megapari es FFN. Introdúcelo al registrarte para activar tu bono de bienvenida máximo."),("¿Megapari tiene casino?","Sí, Megapari combina apuestas deportivas y casino en línea (tragamonedas, juegos en vivo) en la misma plataforma.")]},
  "ar":{"rev":["Megapari منصّة عصرية تجمع بين المراهنات الرياضية والكازينو، بتغطية مذهلة: آلاف الأحداث يوميًا وتشكيلة واسعة جدًا من الأسواق ونِسب من الأعلى. في 2026 يكسب Megapari المزيد من المراهنين بفضل واجهته السلسة وعروضه المتكرّرة ومكافأة الترحيب السخية.","بإدخال رمز Megapari الترويجي FFN عند التسجيل، تفتح أقصى مكافأة على إيداعك الأول. يقبل Megapari وسائل دفع عديدة منها Mobile Money والعملات الرقمية، ويوفّر دعم عملاء سريع الاستجابة."],
   "pros":["مراهنات رياضية + كازينو في منصّة واحدة","نسب مرتفعة وأسواق متنوّعة جدًا","مدفوعات Mobile Money وعملات رقمية","رمز FFN للحصول على المكافأة القصوى"],
   "faq":[("ما هو رمز Megapari الترويجي في 2026؟","رمز Megapari الترويجي هو FFN. أدخله عند التسجيل لتفعيل أقصى مكافأة ترحيب."),("هل يوفّر Megapari كازينو؟","نعم، يجمع Megapari بين المراهنات الرياضية والكازينو (سلوتس وألعاب مباشرة) على المنصّة نفسها.")]},
 },
}

# ---- Faits verifies sur les sites officiels (lus le 23/11/2026) : Megapari et Paripesa ----
FACTS_LABEL = {"fr": "Ce que dit la marque (site officiel, consulté le 23 novembre 2026)",
               "en": "What the brand says (official site, checked on 23 November 2026)",
               "es": "Lo que dice la marca (sitio oficial, consultado el 23 de noviembre de 2026)"}
BK_EXTRA["code-promo-paripesa"] = {
 "fr": {"rev": ["Paripesa est un bookmaker en ligne qui met en avant un catalogue large : plus de 1 000 événements par jour en avant-match et des paris en direct disponibles 24 heures sur 24. Il fait partie de la même famille de plateformes que 1xBet et Melbet, avec le même type d'interface, ce qui facilite la prise en main si tu connais déjà l'une d'elles."],
   "pros": ["Plus de 1 000 événements par jour en avant-match (selon le site officiel)", "Paris en direct 24h/24 avec plus de 30 marchés sur la plupart des sports", "Nombreux types de paris : simple, combiné, système, chaîne, patent, etc.", "Code promo FFN pour le bonus de bienvenue"],
   "faq": [("Quel est le code promo Paripesa en 2026 ?", "Le code promo Paripesa est FFN. Saisis-le à l'inscription pour activer ton bonus de bienvenue."),
           ("Peut-on avoir plusieurs comptes Paripesa ?", "Non. Selon les règles officielles, chaque client ne peut avoir qu'un seul compte : la règle s'applique par famille, adresse e-mail, adresse IP, carte bancaire ou portefeuille électronique."),
           ("Paripesa peut-il demander une vérification d'identité ?", "Oui. Les règles prévoient que l'agence peut demander une pièce d'identité ou un passeport et organiser une visioconférence. La réponse est donnée dans un délai de 5 jours ouvrables après cet échange."),
           ("Comment sont versés les gains sur Paripesa ?", "Selon la présentation officielle, les gains sont versés par le même moyen que celui utilisé pour le dépôt."),
           ("Comment contacter le support Paripesa ?", "En ligne depuis le site, par le formulaire de contact, ou par e-mail à support-fr@paripesa.com.")],
   "facts": ["Sports proposés : football, tennis, basket-ball, volley-ball, hockey sur glace, boxe, handball, cricket, snooker, Formule 1, cyclisme et bien d'autres.",
             "Marchés en direct : corners, cartons jaunes, coups francs, handicap européen, score exact, plus/moins de buts, première équipe à marquer.",
             "Les moyens de paiement et les montants minimum changent selon le pays : sélectionne ton pays sur la page « Dépôt » du site officiel avant de déposer."]},
 "en": {"rev": ["Paripesa is an online bookmaker that highlights a wide catalogue: more than 1,000 pre-match events a day and live betting available around the clock. It belongs to the same family of platforms as 1xBet and Melbet and uses a similar interface, which makes it easy to pick up if you already know one of them."],
   "pros": ["More than 1,000 pre-match events a day (per the official site)", "Live betting 24/7 with 30+ markets on most sports", "Many bet types: single, accumulator, system, chain, patent and more", "FFN promo code for the welcome bonus"],
   "faq": [("What is the Paripesa promo code in 2026?", "The Paripesa promo code is FFN. Enter it at registration to activate your welcome bonus."),
           ("Can I have several Paripesa accounts?", "No. Under the official rules each customer may hold only one account, applied per family, e-mail address, IP address, bank card or e-wallet."),
           ("Can Paripesa ask for ID verification?", "Yes. The rules allow the company to request an ID card or passport and hold a video call. A reply is given within 5 working days after the call."),
           ("How are winnings paid on Paripesa?", "According to the official presentation, winnings are paid out by the same method used for the deposit."),
           ("How do I contact Paripesa support?", "Online from the website, through the contact form, or by e-mail at support-fr@paripesa.com.")],
   "facts": ["Sports offered: football, tennis, basketball, volleyball, ice hockey, boxing, handball, cricket, snooker, Formula 1, cycling and many more.",
             "Live markets include corners, yellow cards, free kicks, European handicap, correct score, over/under and first team to score.",
             "Payment methods and minimum amounts change by country: select your country on the official 'Deposit' page before you deposit."]},
 "es": {"rev": ["Paripesa es una casa de apuestas en línea que destaca por un catálogo amplio: más de 1.000 eventos diarios en pre-partido y apuestas en vivo disponibles las 24 horas. Pertenece a la misma familia de plataformas que 1xBet y Melbet y tiene una interfaz parecida, lo que facilita empezar si ya conoces alguna de ellas."],
   "pros": ["Más de 1.000 eventos diarios en pre-partido (según el sitio oficial)", "Apuestas en vivo 24/7 con más de 30 mercados en la mayoría de deportes", "Muchos tipos de apuesta: simple, combinada, sistema, cadena, patent y más", "Código FFN para el bono de bienvenida"],
   "faq": [("¿Cuál es el código promocional de Paripesa en 2026?", "El código promocional de Paripesa es FFN. Introdúcelo al registrarte para activar tu bono de bienvenida."),
           ("¿Puedo tener varias cuentas en Paripesa?", "No. Según las reglas oficiales, cada cliente solo puede tener una cuenta: se aplica por familia, correo electrónico, dirección IP, tarjeta bancaria o monedero electrónico."),
           ("¿Paripesa puede pedir verificación de identidad?", "Sí. Las reglas prevén que la empresa pida un documento de identidad o pasaporte y realice una videollamada. La respuesta se da en un plazo de 5 días hábiles."),
           ("¿Cómo se pagan las ganancias en Paripesa?", "Según la presentación oficial, las ganancias se abonan por el mismo medio utilizado para el depósito."),
           ("¿Cómo contactar con el soporte de Paripesa?", "En línea desde el sitio web, mediante el formulario de contacto o por correo a support-fr@paripesa.com.")],
   "facts": ["Deportes: fútbol, tenis, baloncesto, voleibol, hockey sobre hielo, boxeo, balonmano, críquet, snooker, Fórmula 1, ciclismo y muchos más.",
             "Mercados en vivo: córners, tarjetas amarillas, tiros libres, hándicap europeo, resultado exacto, más/menos goles y primer equipo en marcar.",
             "Los métodos de pago y los mínimos cambian según el país: elige tu país en la página « Depósito » del sitio oficial antes de depositar."]},
}
BK_EXTRA["code-promo-megapari"]["fr"]["facts"] = [
  "Offre : paris sportifs avant-match et en direct, machines à sous, casino en direct, jeux Aviator et Crash, sports virtuels, loteries et e-sport.",
  "Plus de 500 résultats possibles sur un seul événement et diffusions en direct, selon la présentation officielle.",
  "Paiements annoncés : Visa, Mastercard, plus de 20 cryptomonnaies et des systèmes de paiement locaux (la liste dépend du pays).",
  "Support multilingue 24h/24 et 7j/7, interface disponible dans plus de 60 langues, applications Android et iOS, et possibilité de parier via Telegram."]
BK_EXTRA["code-promo-megapari"]["en"]["facts"] = [
  "Offer: pre-match and live sports betting, slots, live casino, Aviator and Crash games, virtual sports, lotteries and esports.",
  "500+ possible outcomes on a single event and live streams, according to the official presentation.",
  "Announced payments: Visa, Mastercard, 20+ cryptocurrencies and local payment systems (the list depends on the country).",
  "Multilingual support 24/7, interface in 60+ languages, Android and iOS apps, and the option to bet through Telegram."]
BK_EXTRA["code-promo-megapari"]["es"]["facts"] = [
  "Oferta: apuestas deportivas pre-partido y en vivo, tragaperras, casino en vivo, juegos Aviator y Crash, deportes virtuales, loterías y esports.",
  "Más de 500 resultados posibles en un solo evento y retransmisiones en directo, según la presentación oficial.",
  "Pagos anunciados: Visa, Mastercard, más de 20 criptomonedas y sistemas de pago locales (la lista depende del país).",
  "Soporte multilingüe 24/7, interfaz en más de 60 idiomas, apps Android e iOS y posibilidad de apostar por Telegram."]

def bk_extra(b, lang):
    d = BK_EXTRA.get(b["slug"], {}).get(lang)
    if not d:
        return ""
    lab = EXTRA_LABELS.get(lang, EXTRA_LABELS["fr"])
    revs = "".join(f"<p>{p}</p>" for p in d["rev"])
    if d.get("facts"):
        revs += (f'<p style="font-weight:800;margin-top:14px">{FACTS_LABEL.get(lang, FACTS_LABEL["fr"])} :</p><ul style="margin-top:6px">'
                 + "".join(f"<li>{x}</li>" for x in d["facts"]) + "</ul>")
    pros = "".join(f"<li>{x}</li>" for x in d["pros"])
    faqs = "".join(f'<div style="margin-top:12px"><b>{q}</b><br><span style="color:var(--mist)">{a}</span></div>' for q, a in d["faq"])
    vid_html = ""
    if b["slug"] == "code-promo-winwin":
        vlab = {"fr":"Tuto vidéo : télécharger WinWin et créer ton compte","en":"Video tutorial: download WinWin and create your account","es":"Tutorial en vídeo: descargar WinWin y crear tu cuenta","ar":"شرح بالفيديو: تحميل WinWin وإنشاء حسابك"}.get(lang, "Tuto WinWin")
        vid_html = (f'<p style="font-weight:800;margin-top:18px">\U0001F3A5 {vlab}</p>'
                    f'<div class="video yt-facade" data-yt="_ZuV0yzf95g" data-yt-title="{vlab}"><img src="yt/_ZuV0yzf95g.webp" alt="{vlab}" loading="lazy"><span class="ytf-play">▶</span></div>')
    return (f'<section style="border-bottom:none">'
            f'<h2><span class="num">★</span> {lab["avis"]} {b["name"]}</h2>'
            f'{revs}'
            f'<p style="font-weight:800;margin-top:14px">{lab["atouts"]} :</p><ul style="margin-top:6px">{pros}</ul>'
            f'<p style="font-weight:800;margin-top:16px">{lab["faq"]}</p>{faqs}'
            f'{vid_html}'
            f'</section>')


TITLE_OVERRIDE = {
 "code-promo-winwin": {
   "fr": ("Code Promo WinWin 2026 : FFN → Bonus 300% jusqu'à 300 000 FCFA (MTN MoMo, Orange Money)",
          "Code promo WinWin FFN : bonus de bienvenue 300% jusqu'à 300 000 FCFA au Cameroun. Dépôt MTN Mobile Money et Orange Money, retrait rapide, appli Android et iPhone. Tuto vidéo par Cousin Marc."),
   "en": ("WinWin Promo Code 2026: FFN → 300% Bonus up to 300,000 FCFA (MTN MoMo, Orange Money)",
          "WinWin promo code FFN: 300% welcome bonus up to 300,000 FCFA in Cameroon. Deposit with MTN Mobile Money or Orange Money, fast withdrawals, Android and iPhone app. Video tutorial by Cousin Marc."),
 },
 "code-promo-1xbet": {
   "fr": ("Code Promo 1xBet 2026 : FFN → Bonus 300% jusqu'à 300 000 FCFA | Cousin Marc",
          "Code promo 1xBet 100% gratuit et vérifié : utilise FFN à l'inscription pour activer ton bonus de bienvenue de 300% jusqu'à 300 000 FCFA. Dépôt Mobile Money, guide complet par Cousin Marc."),
   "en": ("1xBet Promo Code 2026: FFN → 300% Bonus up to 300,000 FCFA | Cousin Marc",
          "Free, verified 1xBet promo code: use FFN at signup to activate your 300% welcome bonus up to 300,000 FCFA. Mobile Money deposits, full guide by Cousin Marc."),
 },
 "code-promo-1xbit": {
   "fr": ("Code Promo 1xBit Gratuit 2026 : FFN → Bonus Crypto jusqu'à 7 BTC (Sans KYC) | Cousin Marc",
          "Code promo 1xBit gratuit et vérifié : utilise FFN à l'inscription pour activer ton bonus crypto jusqu'à 7 BTC. Dépôts Bitcoin, USDT, Ethereum, sans vérification d'identité. Guide complet par Cousin Marc."),
   "en": ("1xBit Promo Code 2026 Free: FFN → Crypto Bonus up to 7 BTC (No KYC) | Cousin Marc",
          "Free, verified 1xBit promo code: use FFN at signup to activate your crypto bonus up to 7 BTC. Bitcoin, USDT and Ethereum deposits, no ID verification. Full guide by Cousin Marc."),
 },
 "code-promo-afroparie": {
   "fr": ("Code Promo Afropari (Afroparie) 2026 : FFN → 300% jusqu'à 300 000 FCFA | Cousin Marc",
          "Code promo Afroparie 100% gratuit et vérifié : utilise FFN à l'inscription pour activer ton bonus de bienvenue de 300% jusqu'à 300 000 FCFA. Dépôt Mobile Money rapide, interface en français. Guide complet par Cousin Marc."),
   "en": ("Afropari Promo Code 2026 (Afroparie): FFN → 300% Bonus up to 300,000 FCFA | Cousin Marc",
          "Free, verified Afroparie promo code: use FFN at signup to activate your 300% welcome bonus up to 300,000 FCFA. Fast Mobile Money deposits, French interface. Full guide by Cousin Marc."),
 },
}
COUNTRY_TITLE_OVERRIDE = {
 ("code-promo-melbet", "cameroun"): (
   "Code Promo Melbet Cameroun 2026 : FFN → 300% jusqu'à 300 000 FCFA (MTN MoMo, Orange Money)",
   "Code promo Melbet gratuit et vérifié pour le Cameroun : FFN à l'inscription = bonus de 300% sur ton 1er dépôt, jusqu'à 300 000 FCFA. Dépôt MTN Mobile Money ou Orange Money, à Douala, Yaoundé et partout au Cameroun."),
}
def _cty_title_desc(b, c, default_title, default_desc):
    o = COUNTRY_TITLE_OVERRIDE.get((b["slug"], c["slug"]))
    return o if o else (default_title, default_desc)
def _title_desc(b, lang, default_title, default_desc):
    o = TITLE_OVERRIDE.get(b["slug"], {}).get(lang)
    return o if o else (default_title, default_desc)


# ---------------------------------------------------------------- Guides detailles par bookmaker (pages code promo FR)
_VERIF = datetime.date.today()
VERIF_FR = f"{_VERIF.day} {_MOIS_FR[_VERIF.month - 1]} {_VERIF.year}"

def _calc_rows(rate=3, cap=300000):
    out = ""
    for dep in (1000, 5000, 10000, 25000, 50000, 100000):
        bonus = min(dep * rate, cap)
        out += f'<tr><td>{dep:,} FCFA</td><td><b>+ {bonus:,} FCFA</b></td><td>{dep + bonus:,} FCFA</td></tr>'.replace(",", " ")
    return out

BK_GUIDE_FR = {
 "code-promo-melbet": lambda b: f"""
<section id="fiche">
<h2>Code promo Melbet FFN : la fiche en bref</h2>
<div class="tablecard"><table>
<tbody>
<tr><td>Code promo</td><td><b>FFN</b> (à saisir une seule fois, à l'inscription)</td></tr>
<tr><td>Bonus de bienvenue</td><td><b>300% sur ton 1er dépôt</b>, jusqu'à 300 000 FCFA</td></tr>
<tr><td>Pays</td><td>Cameroun, Côte d'Ivoire, Sénégal, Burkina Faso, Bénin, Mali, Togo, RDC et la plupart des pays d'Afrique</td></tr>
<tr><td>Paiement</td><td>MTN Mobile Money, Orange Money, Moov Money, Wave, M-Pesa, Airtel Money, crypto (selon le pays)</td></tr>
<tr><td>Application</td><td>Android et iPhone (le code promo FFN marche aussi dans l'application)</td></tr>
</tbody></table></div>
</section>
<section id="meilleur-code">
<h2>Quel est le meilleur code promo Melbet ?</h2>
<p>Sur internet, tu trouves des dizaines de « codes promo Melbet ». Ils ne se valent pas : beaucoup activent seulement le bonus standard de 100%, d'autres ne marchent pas dans ton pays.</p>
<p>Le bon réflexe, c'est de comparer <b>le pourcentage</b> et <b>le plafond dans ta devise</b>. Avec <b>FFN</b>, le bonus monte à <b>300% de ton premier dépôt, jusqu'à 300 000 FCFA</b> : c'est trois fois plus que le bonus de base.</p>
<p>Attention : tu ne peux utiliser <b>qu'un seul code</b>, et seulement au moment de l'inscription. Si tu as déjà un compte Melbet, un nouveau code ne s'applique pas à ce compte.</p>
</section>
<section id="calcul-bonus">
<h2>Combien tu reçois : calcul du bonus Melbet</h2>
<p>Le bonus est de 3 fois ton premier dépôt (300%), plafonné à 300 000 FCFA. Quelques exemples :</p>
<div class="tablecard"><table>
<thead><tr><th>Ton 1er dépôt</th><th>Bonus avec FFN</th><th>Total pour parier</th></tr></thead>
<tbody>{_calc_rows()}</tbody></table></div>
<div class="note" style="margin-top:14px"><label for="calc-dep" style="font-weight:700">Calcule ton bonus :</label>
<input id="calc-dep" type="number" min="0" step="500" placeholder="Ton dépôt en FCFA" style="margin:8px 8px 0 0;padding:10px 12px;border-radius:12px;border:1px solid var(--line);font:inherit;width:190px">
<b id="calc-out"></b>
<script>(function(){{var i=document.getElementById('calc-dep'),o=document.getElementById('calc-out');i.addEventListener('input',function(){{var d=Math.max(0,parseInt(i.value||0,10)),bo=Math.min(d*3,300000);o.textContent=d?('Bonus : + '+bo.toLocaleString('fr-FR')+' FCFA · Total : '+(d+bo).toLocaleString('fr-FR')+' FCFA'):'';}});}})();</script></div>
<p style="font-size:13px;color:var(--mist);margin-top:10px">Montants indicatifs. Le montant exact s'affiche dans ton compte après le dépôt.</p>
</section>
<section id="conditions">
<h2>Conditions du bonus Melbet : à lire avant de déposer</h2>
<ul class="steps">
<li><b>Le bonus n'est pas retirable tout de suite.</b> Il doit d'abord être rejoué un certain nombre de fois, en général en paris combinés d'au moins 3 matchs, avec une cote minimale par match.</li>
<li><b>Les règles exactes dépendent de ton pays.</b> Tu les trouves dans ton compte, rubrique « Promotions » ou « Bonus », juste après ton dépôt. Lis-les avant de parier.</li>
<li><b>Un seul bonus par personne</b> (même téléphone, même numéro Mobile Money, même adresse). Un deuxième compte peut être bloqué.</li>
<li><b>Ton compte doit être complet</b> (nom, date de naissance, numéro de téléphone vérifié) pour pouvoir retirer tes gains.</li>
</ul>
</section>
<section id="depot-retrait">
<h2>Dépôt et retrait sur Melbet en Afrique</h2>
<div class="tablecard"><table>
<thead><tr><th>Pays</th><th>Moyens de paiement les plus utilisés</th></tr></thead>
<tbody>
<tr><td><a href="code-promo-melbet-cameroun.html">Cameroun</a></td><td>MTN Mobile Money, Orange Money</td></tr>
<tr><td>Côte d'Ivoire</td><td>Orange Money, MTN, Moov Money, Wave</td></tr>
<tr><td>Sénégal</td><td>Wave, Orange Money, Free Money</td></tr>
<tr><td><a href="code-promo-melbet-burkina-faso.html">Burkina Faso</a></td><td>Orange Money, Moov Money</td></tr>
<tr><td>Bénin</td><td>MTN Mobile Money, Moov Money</td></tr>
<tr><td>Mali</td><td>Orange Money, Moov Money</td></tr>
<tr><td>Togo</td><td>T-Money, Flooz</td></tr>
<tr><td><a href="code-promo-melbet-rdc.html">RDC</a></td><td>M-Pesa, Orange Money, Airtel Money</td></tr>
</tbody></table></div>
<p style="margin-top:12px">Pour retirer : menu « Retirer », même moyen de paiement que pour le dépôt, puis confirmation sur ton téléphone. Si un retrait bloque, <a href="code-promo-ne-marche-pas.html">voici les solutions</a>. Pour le pas à pas complet : <a href="deposer-retirer-paris-afrique.html">déposer et retirer sur Melbet, étape par étape</a>.</p>
</section>
<section id="par-pays">
<h2>Code promo Melbet par pays : la liste 2026</h2>
<p>Bonne nouvelle : <b>le code promo Melbet est le même dans tous les pays</b>, c'est <b>FFN</b>. Il est valable aujourd'hui. Ce qui change d'un pays à l'autre, c'est la devise du bonus et les moyens de paiement.</p>
<h3>Code promo Melbet Cameroun</h3>
<p>Au Cameroun, inscris-toi en francs CFA (XAF) avec le code <b>FFN</b>, puis dépose avec MTN Mobile Money ou Orange Money. Le guide complet : <a href="code-promo-melbet-cameroun.html">code promo Melbet Cameroun</a>.</p>
<h3>Code promo Melbet Côte d'Ivoire</h3>
<p>En Côte d'Ivoire, le code est aussi <b>FFN</b>, en francs CFA (XOF). Les dépôts se font avec Orange Money, MTN, Moov Money ou Wave. Que tu sois à Abidjan, Bouaké ou Yamoussoukro, l'inscription se fait en 2 minutes depuis ton téléphone.</p>
<h3>Code promo Melbet Sénégal</h3>
<p>Au Sénégal, mets <b>FFN</b> à l'inscription et choisis le franc CFA (XOF). Wave et Orange Money sont les moyens de dépôt les plus simples.</p>
<h3>Code promo Melbet Burkina Faso, Mali, Bénin, Togo</h3>
<p>Même code <b>FFN</b> dans toute la zone franc CFA : Orange Money et Moov Money au Burkina et au Mali, MTN et Moov au Bénin, T-Money et Flooz au Togo. Voir aussi <a href="code-promo-melbet-burkina-faso.html">code promo Melbet Burkina Faso</a>.</p>
<h3>Code promo Melbet RDC</h3>
<p>En RDC, le code <b>FFN</b> marche avec un compte en francs congolais ou en dollars. Dépôts avec M-Pesa, Orange Money ou Airtel Money : <a href="code-promo-melbet-rdc.html">code promo Melbet RDC</a>.</p>
<h3>Code promo Melbet Tunisie, Maroc et Maghreb</h3>
<p>FFN est un code partenaire international : il se saisit de la même façon partout où Melbet accepte les inscriptions. Choisis ta devise (dinar, dirham…) dans le formulaire : le plafond du bonus s'affiche dans cette devise.</p>
</section>
<section id="coupon">
<h2>Code promo ou code coupon Melbet : quelle différence ?</h2>
<p>On confond souvent les deux :</p>
<ul class="steps">
<li><b>Le code promo (FFN)</b> sert une seule fois, à l'inscription, pour activer ton bonus de bienvenue.</li>
<li><b>Le code coupon</b> sert à charger un ticket déjà préparé par quelqu'un : tu l'entres dans le coupon de paris de Melbet et les mêmes matchs s'ajoutent à ton ticket.</li>
</ul>
<p>Je partage mes coupons du jour sur ma chaîne Telegram et dans la <a href="cote-de-2.html">côte de 2 du jour</a>. Mes analyses de match sont dans l'onglet <a href="pronostics.html">Analyses</a>.</p>
</section>
<section id="application">
<h2>Application Melbet : Android et iPhone</h2>
<p>L'application Melbet est plus rapide que le site sur un petit réseau. Sur Android, elle s'installe depuis le lien officiel (fichier APK : autorise l'installation depuis cette source si ton téléphone le demande). Sur iPhone, elle se trouve sur l'App Store.</p>
<p>Le champ « Code promo » est aussi dans l'application : <b>FFN</b> fonctionne exactement comme sur le site. Que tu sois à Abidjan, Dakar, Ouagadougou, Douala ou Yaoundé, tout se fait en ligne, depuis ton téléphone.</p>
</section>
""",
}

BK_FAQ_FR = {
 "code-promo-melbet": [
  ("Quel est le meilleur code promo Melbet en 2026 ?", "Le code promo FFN : il donne 300% sur le premier dépôt, jusqu'à 300 000 FCFA, contre 100% pour le bonus de base. Il s'utilise une seule fois, à l'inscription."),
  ("J'ai oublié de mettre le code promo Melbet, que faire ?", "Le code ne peut pas être ajouté après l'inscription. Contacte le support Melbet depuis ton compte, sans faire de dépôt, et explique que tu voulais utiliser le code promo FFN. Ne crée pas de deuxième compte : il risque d'être bloqué."),
  ("Le code promo Melbet marche-t-il au Cameroun et en Côte d'Ivoire ?", "Oui. FFN fonctionne au Cameroun, en Côte d'Ivoire, au Sénégal, au Burkina Faso, au Bénin, au Mali, au Togo, en RDC et dans la plupart des pays où Melbet est disponible."),
  ("Quelle différence entre code promo et code coupon Melbet ?", "Le code promo (FFN) active le bonus à l'inscription. Le code coupon sert à charger un ticket de paris déjà préparé dans ton coupon Melbet."),
  ("Quel dépôt faire pour avoir le bonus maximum ?", "Avec 300%, un dépôt de 100 000 FCFA donne le bonus maximum de 300 000 FCFA. Un dépôt de 10 000 FCFA donne 30 000 FCFA de bonus."),
  ("Quel est le code promo Melbet en Côte d'Ivoire en 2026 ?", "C'est FFN, le même code qu'au Cameroun, au Sénégal ou en RDC. Inscris-toi en francs CFA (XOF) et dépose avec Orange Money, MTN, Moov Money ou Wave."),
 ],
}


# Sections communes aux bookmakers du code promo FFN (fiche, calcul, conditions, paiements, coupon, application)
_PAY_ROWS = [("Cameroun", "MTN Mobile Money, Orange Money"), ("Côte d'Ivoire", "Orange Money, MTN, Moov Money, Wave"),
             ("Sénégal", "Wave, Orange Money, Free Money"), ("Burkina Faso", "Orange Money, Moov Money"),
             ("Bénin", "MTN Mobile Money, Moov Money"), ("Mali", "Orange Money, Moov Money"), ("Togo", "T-Money, Flooz"),
             ("RDC", "M-Pesa, Orange Money, Airtel Money")]

def _ffn_common(b, links=None):
    name, code = b["name"], b["code"]
    links = links or {}
    pays = ""
    for c, m in _PAY_ROWS:
        cell = f'<a href="{links[c]}">{c}</a>' if c in links else c
        pays += f"<tr><td>{cell}</td><td>{m}</td></tr>"
    return f"""
<section id="fiche">
<h2>Code promo {name} {code} : la fiche en bref</h2>
<div class="tablecard"><table><tbody>
<tr><td>Code promo</td><td><b>{code}</b> (à saisir une seule fois, à l'inscription)</td></tr>
<tr><td>Bonus de bienvenue</td><td><b>300% sur ton 1er dépôt</b>, jusqu'à 300 000 FCFA</td></tr>
<tr><td>Pays</td><td>Cameroun, Côte d'Ivoire, Sénégal, Burkina Faso, Bénin, Mali, Togo, RDC et la plupart des pays d'Afrique</td></tr>
<tr><td>Paiement</td><td>MTN Mobile Money, Orange Money, Moov Money, Wave, M-Pesa, Airtel Money, crypto (selon le pays)</td></tr>
{('<tr><td>Application</td><td>Android et iPhone (' + code + " marche aussi dans l'application)</td></tr>") if b.get("apps") else ""}
</tbody></table></div>
</section>
<section id="calcul-bonus">
<h2>Combien tu reçois : calcul du bonus {name}</h2>
<p>Le bonus est de 3 fois ton premier dépôt (300%), plafonné à 300 000 FCFA. Quelques exemples :</p>
<div class="tablecard"><table>
<thead><tr><th>Ton 1er dépôt</th><th>Bonus avec {code}</th><th>Total pour parier</th></tr></thead>
<tbody>{_calc_rows()}</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:10px">Montants indicatifs. Le montant exact s'affiche dans ton compte après le dépôt.</p>
</section>
<section id="conditions">
<h2>Conditions du bonus {name} : à lire avant de déposer</h2>
<ul class="steps">
<li><b>Le bonus n'est pas retirable tout de suite.</b> Il doit d'abord être rejoué un certain nombre de fois, en général en paris combinés d'au moins 3 matchs, avec une cote minimale par match.</li>
<li><b>Les règles exactes dépendent de ton pays.</b> Tu les trouves dans ton compte, rubrique « Promotions » ou « Bonus », juste après ton dépôt.</li>
<li><b>Un seul bonus par personne</b> (même téléphone, même numéro Mobile Money, même adresse). Un deuxième compte peut être bloqué.</li>
<li><b>Ton compte doit être complet</b> (nom, date de naissance, téléphone vérifié) pour pouvoir retirer tes gains.</li>
</ul>
</section>
<section id="depot-retrait">
<h2>Dépôt et retrait sur {name} en Afrique</h2>
<div class="tablecard"><table>
<thead><tr><th>Pays</th><th>Moyens de paiement les plus utilisés</th></tr></thead>
<tbody>{pays}</tbody></table></div>
<p style="margin-top:12px">Pour retirer : menu « Retirer », même moyen de paiement que pour le dépôt, puis confirmation sur ton téléphone. Le pas à pas complet : <a href="deposer-retirer-paris-afrique.html">déposer et retirer sur {name}</a>. Un blocage ? <a href="code-promo-ne-marche-pas.html">Voici les solutions</a>.</p>
</section>
<section id="coupon">
<h2>Code promo ou code coupon {name} : quelle différence ?</h2>
<ul class="steps">
<li><b>Le code promo ({code})</b> sert une seule fois, à l'inscription, pour activer ton bonus de bienvenue.</li>
<li><b>Le code coupon</b> sert à charger un ticket déjà préparé par quelqu'un : tu l'entres dans le coupon de paris de {name} et les mêmes matchs s'ajoutent à ton ticket.</li>
</ul>
<p>Je partage mes coupons du jour sur Telegram et dans la <a href="cote-de-2.html">côte de 2 du jour</a>. Mes analyses de match sont dans l'onglet <a href="pronostics.html">Analyses</a>.</p>
</section>
"""

BK_GUIDE_FR["code-promo-1xbet"] = lambda b: f"""
{_ffn_common(b, {"Sénégal": "code-promo-1xbet-senegal.html"})}
<section id="meilleur-code">
<h2>Quel est le meilleur code promo 1xBet ?</h2>
<p>Il existe des centaines de codes promo 1xBet sur internet. Pour choisir, regarde deux choses : <b>le pourcentage du bonus</b> et <b>le plafond dans ta devise</b>. Avec <b>FFN</b>, tu reçois <b>300% de ton premier dépôt, jusqu'à 300 000 FCFA</b>, soit trois fois le bonus de base de 100%.</p>
<p>Tu ne peux utiliser qu'<b>un seul code</b>, une seule fois, au moment de créer ton compte. Il ne s'ajoute pas à un compte qui existe déjà.</p>
</section>
<section id="generateur">
<h2>« Générateur de code promo 1xBet » : attention aux arnaques</h2>
<p>Beaucoup de gens cherchent un « générateur de code promo 1xBet ». <b>Ça n'existe pas.</b> Un code promo n'est pas fabriqué au hasard par une application : c'est un code partenaire fixe, attribué par 1xBet à une personne (comme FFN pour Cousin Marc).</p>
<ul class="steps">
<li>Un site ou une appli qui « génère » des codes, des bonus gratuits ou des coupons gagnants à coup sûr cherche ton argent ou tes identifiants.</li>
<li>Ne donne jamais ton mot de passe 1xBet, ton code Mobile Money ou un code reçu par SMS.</li>
<li>Le bonus officiel se débloque seulement avec un code partenaire à l'inscription, puis un vrai dépôt.</li>
</ul>
</section>
<section id="facultatif">
<h2>Le champ « Code promo (si vous en avez un) » sur 1xBet</h2>
<p>Dans le formulaire d'inscription 1xBet, le champ code promo (« Code promo (si vous en avez un) ») est facultatif : tu peux créer ton compte sans le remplir. <b>Mais si tu le laisses vide, tu n'auras pas le bonus de 300%.</b> Et après l'inscription, il est trop tard pour l'ajouter.</p>
<p>Avant de valider, vérifie donc que <b>FFN</b> est bien écrit dans ce champ, en majuscules, sans espace. Le guide en images : <a href="comment-sinscrire-1xbet-2026.html">comment s'inscrire sur 1xBet en 2026</a>.</p>
</section>
<section id="par-pays">
<h2>Code promo 1xBet par pays : la liste 2026</h2>
<p><b>Le code promo 1xBet est le même partout : FFN.</b> Il est valable aujourd'hui. Seuls la devise du bonus et les moyens de paiement changent selon ton pays.</p>
<h3>Code promo 1xBet Côte d'Ivoire</h3>
<p>En Côte d'Ivoire, inscris-toi en francs CFA (XOF) avec <b>FFN</b>. Dépôts et retraits avec Orange Money, MTN, Moov Money ou Wave.</p>
<h3>Code promo 1xBet Burkina Faso et Mali</h3>
<p>Au Burkina Faso et au Mali, c'est aussi <b>FFN</b>, en francs CFA. Orange Money et Moov Money sont les plus utilisés pour déposer.</p>
<h3>Code promo 1xBet Sénégal</h3>
<p>Au Sénégal, le code <b>FFN</b> s'utilise avec Wave, Orange Money ou Free Money. Le guide dédié : <a href="code-promo-1xbet-senegal.html">code promo 1xBet Sénégal</a>.</p>
<h3>Code promo 1xBet Cameroun</h3>
<p>Au Cameroun, choisis le franc CFA (XAF), mets <b>FFN</b> et dépose avec MTN Mobile Money ou Orange Money.</p>
<h3>Code promo 1xBet RDC et Congo-Brazzaville</h3>
<p>En RDC, <b>FFN</b> marche avec un compte en francs congolais ou en dollars (M-Pesa, Orange Money, Airtel Money). Au Congo-Brazzaville, inscris-toi en francs CFA (XAF) avec le même code.</p>
<h3>Code promo 1xBet Maroc et Tunisie</h3>
<p>FFN est un code partenaire international : il se saisit de la même façon partout où 1xBet accepte les inscriptions. Choisis ta devise (dirham, dinar…) dans le formulaire : le plafond du bonus s'affiche dans cette devise.</p>
</section>
<section id="codes-celebrites">
<h2>Codes promo 1xBet de célébrités : ça change quoi ?</h2>
<p>Tu as peut-être vu des codes promo 1xBet associés à des artistes ou des influenceurs. Ce sont aussi des codes partenaires : ils activent le bonus de bienvenue de la même façon. Ce qui compte, ce n'est pas le nom derrière le code, c'est <b>le bonus réellement obtenu dans ta devise</b>.</p>
<p>Pour l'Afrique francophone, FFN te donne 300% jusqu'à 300 000 FCFA, avec en plus mes coupons, mes analyses et l'aide de la communauté si tu bloques.</p>
</section>
<section id="inscription-methodes">
<h2>Les façons de s'inscrire sur 1xBet</h2>
<p>1xBet propose plusieurs formulaires : en un clic, par numéro de téléphone, par e-mail ou via un réseau social. <b>Dans tous les cas, le champ code promo est présent</b> : colle FFN avant de valider.</p>
<p>Je te conseille l'inscription <b>par numéro de téléphone</b> : ton compte est lié à ton numéro, ce qui facilite les dépôts et retraits Mobile Money et la récupération du compte.</p>
</section>
<section id="application">
<h2>Application 1xBet : Android et iPhone</h2>
<p>L'application 1xBet est plus rapide que le site sur un petit réseau. Sur Android, elle s'installe depuis le lien officiel (fichier APK : autorise l'installation depuis cette source si ton téléphone le demande). Sur iPhone, elle se trouve sur l'App Store. Le code promo FFN fonctionne de la même manière dans l'application.</p>
</section>
"""

BK_FAQ_FR["code-promo-1xbet"] = [
  ("Quel est le meilleur code promo 1xBet en 2026 ?", "Le code promo FFN : il donne 300% sur le premier dépôt, jusqu'à 300 000 FCFA, contre 100% pour le bonus de base. Il s'utilise une seule fois, à l'inscription."),
  ("Un générateur de code promo 1xBet, ça marche ?", "Non. Les codes promo 1xBet sont des codes partenaires fixes : aucun site ni application ne peut en générer. Ces « générateurs » sont des arnaques ; ne donne jamais ton mot de passe ni ton code Mobile Money."),
  ("Pourquoi le code promo est « facultatif » sur 1xBet ?", "Parce que tu peux t'inscrire sans code. Mais sans code, tu n'as pas le bonus de 300%, et tu ne peux plus l'ajouter après l'inscription. Mets FFN avant de valider."),
  ("J'ai oublié le code promo 1xBet à l'inscription, que faire ?", "Contacte le support 1xBet depuis ton compte avant de faire ton premier dépôt et explique que tu voulais utiliser le code promo FFN. Ne crée pas de deuxième compte : il risque d'être bloqué."),
  ("Combien de bonus pour 10 000 FCFA déposés sur 1xBet ?", "Avec 300%, un dépôt de 10 000 FCFA donne 30 000 FCFA de bonus, soit 40 000 FCFA pour parier. Le bonus maximum de 300 000 FCFA est atteint avec un dépôt de 100 000 FCFA."),
  ("Quel est le code promo 1xBet au Burkina Faso, au Mali ou en Côte d'Ivoire ?", "C'est FFN dans tous ces pays. Le code est le même partout : seuls la devise du bonus et les moyens de paiement (Orange Money, Moov Money, MTN, Wave) changent."),
]


def _ffn_best(name, code="FFN"):
    return f"""
<section id="meilleur-code">
<h2>Quel est le meilleur code promo {name} ?</h2>
<p>Pour comparer deux codes promo {name}, regarde <b>le pourcentage du bonus</b> et <b>le plafond dans ta devise</b>. Avec <b>{code}</b>, tu reçois <b>300% de ton premier dépôt, jusqu'à 300 000 FCFA</b>, soit trois fois le bonus de base.</p>
<p>Un seul code par personne, une seule fois, au moment de l'inscription : il ne s'ajoute pas à un compte déjà créé.</p>
</section>"""

def _ffn_app(name, has_app):
    if not has_app:
        return ""
    return f"""
<section id="application">
<h2>Application {name} : Android et iPhone</h2>
<p>L'application {name} est plus légère que le site sur un petit réseau. Sur Android, elle s'installe depuis le lien officiel (fichier APK : autorise l'installation depuis cette source si ton téléphone le demande). Le champ « Code promo » est aussi dans l'application : <b>FFN</b> marche exactement comme sur le site.</p>
</section>"""

def _ffn_faq(name, extra=()):
    return list(extra) + [
        (f"Quel est le meilleur code promo {name} en 2026 ?", f"Le code promo FFN : il donne 300% sur le premier dépôt, jusqu'à 300 000 FCFA, contre 100% pour le bonus de base. Il s'utilise une seule fois, à l'inscription."),
        (f"J'ai oublié le code promo {name} à l'inscription, que faire ?", f"Le code ne peut pas être ajouté après coup. Contacte le support {name} depuis ton compte, avant ton premier dépôt, et explique que tu voulais utiliser FFN. Ne crée pas de deuxième compte : il risque d'être bloqué."),
        (f"Combien de bonus pour 10 000 FCFA déposés sur {name} ?", "Avec 300%, un dépôt de 10 000 FCFA donne 30 000 FCFA de bonus, soit 40 000 FCFA pour parier. Le maximum de 300 000 FCFA est atteint avec 100 000 FCFA déposés."),
    ]

BK_GUIDE_FR["code-promo-paripesa"] = lambda b: _ffn_common(b) + _ffn_best("Paripesa") + """
<section id="paripesa-senegal">
<h2>Paripesa au Sénégal, en Côte d'Ivoire et au Cameroun</h2>
<p>Paripesa est surtout utilisé en Afrique de l'Ouest et du Centre. Au Sénégal, les dépôts se font en général avec Wave ou Orange Money ; en Côte d'Ivoire avec Orange Money, MTN, Moov ou Wave ; au Cameroun avec MTN Mobile Money ou Orange Money. Le code <b>FFN</b> est le même dans tous ces pays, seul le plafond du bonus dépend de ta devise.</p>
<p>Astuce : choisis bien ton pays et ta devise dans le formulaire. Ils ne se changent pas facilement après l'inscription, et ce sont eux qui déterminent tes moyens de paiement.</p>
</section>""" + _ffn_app("Paripesa", True)

BK_GUIDE_FR["code-promo-winwin"] = lambda b: _ffn_common(b) + _ffn_best("WinWin") + """
<section id="winwin-2026">
<h2>Le code promo WinWin 2026 en un mot : FFN</h2>
<p>Tu as peut-être cherché « codepromowinwin2026 » ou « code promo WinWin 2026 » : la réponse tient en trois lettres, <b>FFN</b>. Le code ne change pas d'une année à l'autre, il reste valable en 2026.</p>
<p>WinWin est un bookmaker récent, pensé pour le mobile, avec dépôts et retraits par Mobile Money.</p>
</section>
<section id="application">
<h2>Application WinWin : Android et iPhone</h2>
<p>WinWin a une application <b>Android</b> (fichier APK, depuis le lien officiel) et une application <b>iPhone</b> sur l'App Store. Les deux liens sont dans les boutons en haut de cette page. Le champ « Code promo » est présent dans les deux : mets <b>FFN</b> avant de valider ton inscription.</p>
</section>"""

BK_GUIDE_FR["code-promo-megapari"] = lambda b: _ffn_common(b) + _ffn_best("Megapari") + """
<section id="verifier-coupon">
<h2>Vérifier un coupon Megapari</h2>
<p>Pour savoir où en est ton ticket, ouvre ton compte Megapari puis <b>l'historique des paris</b> : chaque coupon y apparaît avec son statut (en cours, gagné, perdu) et le détail des matchs.</p>
<p>Si quelqu'un te donne un <b>code coupon</b>, tu peux le charger dans le coupon de paris pour voir les matchs avant de jouer. Méfie-toi des « coupons sûrs à 100% » vendus sur les réseaux : aucun pronostic n'est garanti.</p>
</section>
<section id="par-pays">
<h2>Code promo Megapari au Cameroun, au Sénégal et en Côte d'Ivoire</h2>
<p>Le code promo Megapari est <b>FFN</b> dans tous les pays. Au Cameroun, inscris-toi en francs CFA (XAF) et dépose avec MTN Mobile Money ou Orange Money. Au Sénégal et en Côte d'Ivoire, choisis le franc CFA (XOF) : Wave, Orange Money, MTN ou Moov Money selon ton pays.</p>
<p>Le code se met une seule fois, au moment de l'inscription, sur le site comme dans l'application.</p>
</section>"""

BK_GUIDE_FR["code-promo-goldpari"] = lambda b: _ffn_common(b) + _ffn_best("GoldPari") + """
<section id="goldpari">
<h2>GoldPari avec le code promo FFN</h2>
<p>GoldPari fait partie des bookmakers partenaires du code <b>FFN</b> : même code que sur 1xBet, Melbet, Paripesa, WinWin et Megapari, et même bonus de 300% sur le premier dépôt, jusqu'à 300 000 FCFA.</p>
<p>Tu peux avoir un compte sur plusieurs bookmakers différents avec le même code promo FFN : c'est un seul compte par bookmaker qui est interdit, pas l'utilisation du même code chez plusieurs.</p>
</section>""" + _ffn_app("GoldPari", True)

BK_GUIDE_FR["code-promo-afroparie"] = lambda b: """
<section id="afropari">
<h2>Afropari ou Afroparie : c'est le même bookmaker</h2>
<p>Tu verras les deux orthographes, <b>Afropari</b> et <b>Afroparie</b> : il s'agit du même site de paris. Le code promo est le même dans les deux cas : <b>FFN</b>, pour un bonus de <b>300% sur ton premier dépôt, jusqu'à 300 000 FCFA</b>.</p>
<p>Le code promo Afropari et le « bonus code » Afropari, c'est aussi la même chose : un code à coller une seule fois dans le formulaire d'inscription.</p>
</section>""" + _ffn_common(b) + _ffn_best("Afropari (Afroparie)")

BK_FAQ_FR["code-promo-paripesa"] = _ffn_faq("Paripesa", [("Le code promo Paripesa marche-t-il au Sénégal ?", "Oui. FFN fonctionne au Sénégal, en Côte d'Ivoire, au Cameroun et dans la plupart des pays où Paripesa est disponible. Seul le plafond du bonus dépend de ta devise.")])
BK_FAQ_FR["code-promo-winwin"] = _ffn_faq("WinWin", [("Quel est le code promo WinWin 2026 ?", "Le code promo WinWin 2026 est FFN. Il donne 300% sur le premier dépôt, jusqu'à 300 000 FCFA, sur Android comme sur iPhone.")])
BK_FAQ_FR["code-promo-megapari"] = _ffn_faq("Megapari", [("Comment vérifier un coupon Megapari ?", "Ouvre ton compte Megapari puis l'historique des paris : chaque coupon y apparaît avec son statut et le détail des matchs.")])
BK_FAQ_FR["code-promo-goldpari"] = _ffn_faq("GoldPari", [("Puis-je utiliser FFN sur GoldPari et sur 1xBet ?", "Oui. Tu peux t'inscrire avec FFN chez plusieurs bookmakers différents. Ce qui est interdit, c'est d'avoir deux comptes chez le même bookmaker.")])
BK_FAQ_FR["code-promo-afroparie"] = _ffn_faq("Afropari", [("Afropari et Afroparie, c'est pareil ?", "Oui, ce sont deux orthographes du même bookmaker. Le code promo est FFN dans les deux cas : 300% sur le premier dépôt, jusqu'à 300 000 FCFA.")])


# Guide des bookmakers hors FFN (1win, Betwiner, Linebet, Fastparie) : pas de montant invente,
# on reprend seulement b["bonus_max"] ; le plafond exact s'affiche dans le compte selon la devise.
def _other_guide(b, extra=""):
    name, code, bonus = b["name"], b["code"], b["bonus_max"]
    pays = "".join(f"<tr><td>{c}</td><td>{m}</td></tr>" for c, m in _PAY_ROWS)
    return f"""
<section id="fiche">
<h2>Code promo {name} {code} : la fiche en bref</h2>
<div class="tablecard"><table><tbody>
<tr><td>Code promo</td><td><b>{code}</b> (à saisir une seule fois, à l'inscription)</td></tr>
<tr><td>Bonus de bienvenue</td><td><b>{bonus}</b> (le plafond exact dépend de ta devise)</td></tr>
<tr><td>Pays</td><td>Afrique francophone (Cameroun, Côte d'Ivoire, Sénégal, Burkina, Mali, Bénin, Togo, RDC…) et de nombreux autres pays</td></tr>
<tr><td>Paiement</td><td>Mobile Money (MTN, Orange, Moov, Wave, M-Pesa…), carte bancaire, crypto, selon le pays</td></tr>
</tbody></table></div>
</section>
<section id="utiliser-code">
<h2>Comment utiliser le code promo {name} {code}</h2>
<ol class="steps">
<li>Ouvre {name} avec le bouton de cette page et choisis <b>Inscription</b>.</li>
<li>Choisis ton <b>pays</b> et ta <b>devise</b> (FCFA, CDF, dirham…) : ils ne se changent pas facilement après.</li>
<li>Dans le champ <b>« Code promo »</b>, écris <b>{code}</b>, en majuscules, sans espace.</li>
<li>Valide, complète ton profil, puis fais ton <b>premier dépôt</b> : le bonus s'ajoute automatiquement.</li>
</ol>
<p>Le champ code promo est souvent marqué « facultatif » : tu peux t'inscrire sans, mais <b>sans code, pas de bonus</b>, et on ne peut pas l'ajouter après l'inscription.</p>
</section>
<section id="conditions">
<h2>Conditions du bonus {name} : à lire avant de déposer</h2>
<ul class="steps">
<li><b>Le bonus n'est pas retirable tout de suite.</b> Il doit d'abord être rejoué un certain nombre de fois, souvent en paris combinés avec une cote minimale.</li>
<li><b>Les règles exactes dépendent de ton pays</b> : tu les trouves dans ton compte, rubrique « Bonus » ou « Promotions », juste après ton dépôt.</li>
<li><b>Un seul compte par personne</b> (même téléphone, même numéro Mobile Money). Un deuxième compte peut être bloqué, avec ses gains.</li>
<li><b>Ton profil doit être complet</b> (nom, date de naissance, téléphone vérifié) pour pouvoir retirer.</li>
</ul>
</section>
<section id="depot-retrait">
<h2>Dépôt et retrait sur {name} en Afrique</h2>
<div class="tablecard"><table>
<thead><tr><th>Pays</th><th>Moyens de paiement les plus utilisés</th></tr></thead>
<tbody>{pays}</tbody></table></div>
<p style="margin-top:12px">Les moyens proposés peuvent varier : vérifie dans la caisse de {name} avant de déposer. Retire toujours vers le même moyen que ton dépôt. Le pas à pas : <a href="deposer-retirer-paris-afrique.html">déposer et retirer en Afrique</a>. Un souci avec le code ? <a href="code-promo-ne-marche-pas.html">Voici les solutions</a>.</p>
</section>
{extra}
<section id="autres-codes">
<h2>{name} ou un bookmaker avec le code promo FFN ?</h2>
<p>Tu peux avoir un compte chez plusieurs bookmakers différents. Si tu veux comparer, mon code <b>FFN</b> donne <b>300% sur le premier dépôt, jusqu'à 300 000 FCFA</b> chez mes partenaires principaux : <a href="code-promo-1xbet.html">1xBet</a>, <a href="code-promo-melbet.html">Melbet</a>, <a href="code-promo-paripesa.html">Paripesa</a> et <a href="code-promo-winwin.html">WinWin</a>.</p>
<p>Mes analyses de match sont dans l'onglet <a href="pronostics.html">Analyses</a>, et mon <a href="cote-de-2.html">coupon gratuit du jour</a> est publié chaque matin : tu peux les jouer sur {name} aussi.</p>
</section>
"""

def _other_faq(name, code, bonus, extra=()):
    return list(extra) + [
        (f"J'ai oublié le code promo {name}, que faire ?", f"Le code ne peut pas être ajouté après l'inscription. Contacte le support {name} depuis ton compte, avant ton premier dépôt, et explique que tu voulais utiliser {code}. Ne crée pas de deuxième compte."),
        (f"Le code promo {name} marche-t-il au Cameroun et en Côte d'Ivoire ?", f"Oui. {code} fonctionne dans les pays où {name} accepte les inscriptions, dont le Cameroun, la Côte d'Ivoire et le Sénégal. Seul le plafond du bonus change selon ta devise."),
        (f"Quel bonus avec le code promo {name} {code} ?", f"Le bonus de bienvenue est de {bonus}. Le plafond exact dépend de ta devise et s'affiche dans ton compte après l'inscription."),
    ]

BK_GUIDE_FR["code-promo-1win"] = lambda b: _other_guide(b, """
<section id="bonus-1win">
<h2>Le bonus 1win : jusqu'à 500% sur les premiers dépôts</h2>
<p>Particularité de 1win : le bonus de bienvenue n'est pas versé sur un seul dépôt, il est <b>réparti sur tes premiers dépôts</b>, avec un pourcentage qui baisse à chaque fois. Au total, il peut atteindre <b>500%</b>. Le détail exact (pourcentage par dépôt, plafond dans ta devise) s'affiche dans ton compte, rubrique « Bonus ».</p>
<p>Conseil : lis bien les conditions de mise avant de faire ton premier dépôt, et ne dépose que ce que tu peux te permettre de perdre.</p>
</section>
<section id="application">
<h2>Application 1win : Android et iPhone</h2>
<p>1win a une application Android (fichier APK depuis le site officiel) et une version iPhone. Le code <b>ESS22</b> se met dans le formulaire d'inscription de l'application, exactement comme sur le site.</p>
</section>""")
BK_FAQ_FR["code-promo-1win"] = _other_faq("1win", "ESS22", "jusqu'à 500% sur les premiers dépôts",
    [("Comment marche le bonus 500% de 1win ?", "Le bonus est réparti sur tes premiers dépôts, avec un pourcentage dégressif. Au total, il peut atteindre 500%. Le détail s'affiche dans ton compte 1win après l'inscription avec le code ESS22.")])

BK_GUIDE_FR["code-promo-betwiner"] = lambda b: _other_guide(b, """
<section id="orthographe">
<h2>Betwiner ou Betwinner : c'est le même bookmaker</h2>
<p>Tu verras les deux orthographes, <b>Betwiner</b> (un seul n) et <b>Betwinner</b> : il s'agit du même site de paris. Le code promo de Cousin Marc est le même dans les deux cas : <b>CMF</b>.</p>
<p>Betwinner est très présent en Afrique francophone, avec un large choix de matchs, des paris en direct et des dépôts par Mobile Money.</p>
</section>""")
BK_FAQ_FR["code-promo-betwiner"] = _other_faq("Betwiner", "CMF", "100% sur le 1er dépôt",
    [("Betwiner et Betwinner, c'est pareil ?", "Oui, ce sont deux orthographes du même bookmaker. Le code promo est CMF dans les deux cas.")])

BK_GUIDE_FR["code-promo-linebet"] = lambda b: _other_guide(b, """
<section id="linebet">
<h2>Linebet en Afrique</h2>
<p>Linebet est un bookmaker en ligne présent en Afrique de l'Ouest et du Centre, au Cameroun, au Sénégal ou au Nigeria notamment. Le code promo <b>ESS22</b> est le même dans tous les pays : seul le plafond du bonus dépend de ta devise.</p>
<p>Comme pour tous les bookmakers, choisis bien ton pays et ta devise à l'inscription, et garde le même numéro Mobile Money pour tes dépôts et tes retraits.</p>
</section>
<section id="meilleur-code">
<h2>Quel est le meilleur code promo Linebet ?</h2>
<p>Tu verras beaucoup de codes Linebet sur internet. Ils donnent tous accès au <b>même bonus de bienvenue</b> : c'est Linebet qui fixe le pourcentage et le plafond, pas le code. Aucun code ne « double » le bonus, et aucun code ne se vend.</p>
<p>La vraie différence, c'est ce que tu trouves derrière le code. Avec <b>ESS22</b>, tu as mon guide d'inscription, mes pronostics gratuits chaque jour et une réponse sur Telegram si ton bonus ne s'affiche pas.</p>
</section>
<section id="pays">
<h2>Code promo Linebet par pays : la liste 2026</h2>
<p>Le code promo Linebet est <b>ESS22</b> dans tous les pays. Ce qui change, c'est la devise du compte et le plafond du bonus.</p>
<h3>Code promo Linebet Cameroun</h3>
<p>Au Cameroun, inscris-toi en choisissant le franc CFA (XAF) et colle <b>ESS22</b> dans le champ « Code promo ». Le bonus de 100% sur le premier dépôt va jusqu'à 100 000 XAF.</p>
<h3>Code promo Linebet Sénégal</h3>
<p>Au Sénégal, le compte est en franc CFA (XOF). Le code reste <b>ESS22</b> et le bonus de 100% va jusqu'à 130 000 XOF.</p>
<h3>Code promo Linebet Nigeria</h3>
<p>Au Nigeria, le compte est en naira. Le code est toujours <b>ESS22</b> ; le plafond du bonus s'affiche en naira dans ton compte après l'inscription.</p>
<h3>Code promo Linebet Côte d'Ivoire, Burkina Faso, Mali, Bénin, Togo, Guinée, RDC</h3>
<p>Dans ces pays aussi, le code est <b>ESS22</b>. Choisis la devise de ton pays à l'inscription : le plafond exact du bonus est indiqué dans la rubrique « Bonus » de ton compte.</p>
<p>Montants indicatifs : Linebet peut les modifier selon ses promotions. Vérifie toujours le montant affiché dans ton compte avant de déposer.</p>
</section>""")
BK_FAQ_FR["code-promo-linebet"] = _other_faq("Linebet", "ESS22", "100% sur le 1er dépôt",
    [("Quel est le meilleur code promo Linebet ?", "Tous les codes Linebet donnent le même bonus de bienvenue, fixé par Linebet. Avec ESS22, tu as en plus le guide d'inscription et les pronostics gratuits de Cousin Marc."),
     ("Le code promo Linebet ESS22 marche-t-il au Nigeria et au Sénégal ?", "Oui. ESS22 est le même code dans tous les pays où Linebet accepte les inscriptions. Seuls la devise du compte et le plafond du bonus changent.")])

BK_GUIDE_FR["code-promo-fastparie"] = lambda b: _other_guide(b, """
<section id="orthographe">
<h2>Fastpari ou Fastparie : c'est le même bookmaker</h2>
<p>Tu verras <b>Fastpari</b> et <b>Fastparie</b> : c'est le même site de paris. Le code promo de Cousin Marc est le même dans les deux cas : <b>FJM</b>.</p>
<p>Fastpari est disponible au Sénégal, au Cameroun, en Côte d'Ivoire et dans d'autres pays d'Afrique, avec des dépôts par Mobile Money.</p>
</section>""")
BK_FAQ_FR["code-promo-fastparie"] = _other_faq("Fastparie", "FJM", "100% sur le 1er dépôt",
    [("Fastpari et Fastparie, c'est pareil ?", "Oui, ce sont deux orthographes du même bookmaker. Le code promo est FJM dans les deux cas.")])

def _bk_toc(page):
    """Ajoute un identifiant à chaque titre H2 du contenu et construit le sommaire (liens internes à la page)."""
    i = page.find("<main"); j = page.find("</main>")
    if i < 0 or j < 0: return page
    body, items, used = page[i:j], [], set()
    def one(m):
        attrs, inner = m.group(1), m.group(2)
        txt = re.sub(r'<span class="num">.*?</span>', "", inner); txt = html.unescape(re.sub(r"<[^>]+>", "", txt)).strip()
        if not txt or txt.startswith("●"): return m.group(0)
        mid = re.search(r'id="([^"]+)"', attrs)
        sid = mid.group(1) if mid else "s-" + re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", txt).encode("ascii", "ignore").decode().lower()).strip("-")[:50]
        if sid in used: return m.group(0)
        used.add(sid); items.append((sid, txt))
        return m.group(0) if mid else f'<h2 id="{sid}"{attrs}>{inner}</h2>'
    body = re.sub(r"<h2([^>]*)>(.*?)</h2>", one, body, flags=re.S)
    if len(items) < 4: return page
    toc = ('<nav class="toc" aria-label="Sommaire"><details open><summary>Sommaire de la page</summary><ol>'
           + "".join(f'<li><a href="#{a}">{html.escape(t)}</a></li>' for a, t in items) + "</ol></details></nav>")
    k = body.find(">") + 1
    return page[:i] + body[:k] + toc + body[k:] + page[j:]

def bookmaker_page(b):
    return _bk_toc(_bookmaker_page(b))

def _bookmaker_page(b):
    name, code, slug = b["name"], b["code"], b["slug"]
    _crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Accueil", "item": f"{BASE}/"},
        {"@type": "ListItem", "position": 2, "name": "Codes promo", "item": f"{BASE}/codes-promo.html"},
        {"@type": "ListItem", "position": 3, "name": f"Code promo {name}", "item": f"{BASE}/{slug}.html"}]}
    _art = {"@context": "https://schema.org", "@type": "Article", "headline": f"Code promo {name} 2026 : {code}", "inLanguage": "fr",
            "dateModified": _NOW.isoformat(), "datePublished": "2026-06-01", "mainEntityOfPage": f"{BASE}/{slug}.html",
            "image": f"{BASE}/affiche-" + AFFICHE_FICHIER.get(slug.replace("code-promo-", ""), slug.replace("code-promo-", "")) + ".jpg",
            "author": {"@type": "Person", "name": "Cousin Marc", "url": f"{BASE}/a-propos.html"},
            "publisher": {"@type": "Organization", "name": "Cousin Marc Pronostic", "logo": {"@type": "ImageObject", "url": f"{BASE}/logo-cm-512.png"}}}
    extra = (f'<script type="application/ld+json">\n{faq_jsonld(name, code, BK_FAQ_FR.get(slug, ()))}\n</script>'
             f'<script type="application/ld+json">{json.dumps(_crumb, ensure_ascii=False)}</script>'
             f'<script type="application/ld+json">{json.dumps(_art, ensure_ascii=False)}</script>')
    _t, _d = _title_desc(b, "fr",
        f"Code Promo {name} 2026 : {code} → {bk_bonus(b,'fr')} | Cousin Marc",
        f"Code promo {name} 2026 : utilise {code} à l'inscription et active ton bonus ({bk_bonus(b,'fr')}). Guide d'inscription pas à pas par Cousin Marc.")
    return head(_t, _d,
        f"{BASE}/{slug}.html", extra, nav=nav_fr(en=f"{en_slug(b)}.html", es=f"{es_slug(b)}.html", ar=f"{ar_slug(b)}.html"), alternates=(f"{BASE}/{slug}.html", f"{BASE}/{en_slug(b)}.html", f"{BASE}/{es_slug(b)}.html", f"{BASE}/{ar_slug(b)}.html"), image=f"{BASE}/affiche-" + AFFICHE_FICHIER.get(slug.replace("code-promo-",""), slug.replace("code-promo-","")) + ".jpg") + f"""
<header class="hero"><div class="wrap">
<nav class="crumb" aria-label="Fil d'Ariane"><a href="index.html">Accueil</a> › <a href="codes-promo.html">Codes promo</a> › <span>Code promo {name}</span></nav>
<p class="eyebrow">Cousin Marc Pronostic · Mis à jour {MAJ_FR}</p>
<h1>Code Promo <span class="hl" translate="no">{name}</span> 2026</h1>
<p class="sub">Active ton bonus de bienvenue <b>({bk_bonus(b,'fr')})</b> avec le code officiel ci-dessous. Vérifié et testé par Cousin Marc.</p>
<div class="codebox">{bk_logo(b, "cblogo", 64)}<div class="stamp"><span class="st-txt">Vérifié par CM</span></div>
<div class="lab">Code promo officiel</div>
<div class="code">{code}</div>
<small>À coller dans le champ « Code promo » à l'inscription</small>
<div><button class="copybtn" aria-label="Copier le code promo {code}" onclick="copyCode(this,'{code}')">📋 Copier le code</button></div>
{reg_block(b)}
</div>
<div class="btnrow">{buttons(b)}</div>
</div></header>
{affiche_img(b,'fr')}
<main class="wrap">
<section>
<h2><span class="num">01</span> C'est quoi le code promo {name} ?</h2>
<p>{bk_intro(b,'fr')}</p>
<p>Le code promo <b>{code}</b> est un code partenaire officiel : tu le saisis une seule fois à l'inscription pour activer le bonus de bienvenue de {name}.</p>
</section>
<section>
<h2><span class="num">02</span> Comment s'inscrire sur {name}</h2>
<ol class="steps">
<li><b>Ouvre {name}</b> via le bouton « {joinlab(b,"fr","S'inscrire sur le site")} » {"ou l'application" if b["apps"] else ""}.</li>
<li><b>Choisis ton pays et ta devise</b> — le bonus s'adapte automatiquement.</li>
<li><b>Colle le code <span style="color:var(--gold)">{code}</span></b> dans le champ « Code promo » avant de valider.</li>
<li><b>Effectue ton premier dépôt</b> : le bonus de {pct(b)} est crédité immédiatement.</li>
<li><b>Place tes paris</b> en suivant les pronostics de la communauté.</li>
</ol>
<div class="note" style="display:flex;flex-wrap:wrap;align-items:center;gap:14px;justify-content:space-between">
<span>🎥 Besoin d'aide en vidéo ? Je montre l'inscription complète et comment créer un compte authentique sur ma chaîne YouTube.</span>
<a class="cta" href="https://youtu.be/EnBk9p_Akvc" rel="nofollow" style="background:#ff0000;color:#fff">▶️ Voir le tuto YouTube</a>
</div>
</section>
<section>
<h2><span class="num">03</span> Bonus {name} par pays</h2>
<p>Avec le code <b>{b['code']}</b>, le bonus est de <b>{pct(b)} sur ton premier dépôt</b>{', jusqu’à 300 000 FCFA dans les pays FCFA' if b['slug'] in FFN300 else ''}, plafonné selon ta devise :</p>
<div class="tablecard"><table>
<thead><tr><th>Pays</th><th>Bonus maximum</th><th>Code</th></tr></thead>
<tbody>
{country_rows(b)}
</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:12px">Montants indicatifs, susceptibles d'évoluer selon les promotions en cours.</p>
</section>
{BK_GUIDE_FR[slug](b) if slug in BK_GUIDE_FR else ""}
<section>
<h2><span class="num">04</span> Pourquoi me faire confiance ?</h2>
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">Pronostiqueur foot · communauté de 100 000+ abonnés</div></div></div>
<p style="margin-top:16px">Je publie des analyses foot pour l'Afrique depuis plusieurs années. J'utilise {name} moi-même : j'ai testé l'inscription, les dépôts et les retraits avec le code promo {code} avant de le partager.</p>
<div class="social">{social_html()}</div>
</section>
<section>
<h2><span class="num">05</span> Questions fréquentes</h2>
<details open><summary>Le code promo {name} {code} est-il gratuit ?</summary><p>Oui, totalement. Le code promo {code} ne coûte rien. Il sert uniquement à activer le bonus de bienvenue maximum à l'inscription.</p></details>
<details><summary>Où saisir le code promo sur {name} ?</summary><p>Pendant la création de ton compte, un champ « Code promo » apparaît dans le formulaire. Colles-y {code} avant de valider. Si tu l'oublies, tu ne pourras pas l'ajouter après coup.</p></details>
<details><summary>Le code marche-t-il dans mon pays ?</summary><p>Oui. {code} fonctionne dans tous les pays où {name} est disponible. Seul le montant maximum du bonus change selon ta devise.</p></details>
<details><summary>Puis-je utiliser {code} sur l'application mobile ?</summary><p>Absolument. Que tu t'inscrives depuis le site ou l'application, le champ code promo est présent et {code} fonctionne pareil.</p></details>
{"".join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in BK_FAQ_FR.get(slug, ()))}
<p style="margin-top:14px">Un souci avec le code ou le bonus ? <a href="code-promo-ne-marche-pas.html">Voir toutes les solutions →</a></p>
</section>
{country_block_for_bk(b)}
<section>
<h2><span class="num">06</span> Autres bookmakers & codes promo</h2>
<p>Compare les bonus des autres plateformes partenaires :</p>
<div class="related">
{bk_extra(b,'fr')}
{related_block(slug)}
</div>
</section>
<section style="text-align:center;border-bottom:none">
<h2 style="justify-content:center">Prêt à activer ton bonus ?</h2>
<p style="max-width:480px;margin:10px auto 0">Inscris-toi maintenant avec le code <b style="color:var(--gold)">{code}</b>.</p>
<div class="btnrow">{buttons(b)}</div>
</section>
</main>
{footer_html()}
{sticky_bar(b,'fr')}
</body></html>"""

HOME_T = {
 "fr": dict(eyebrow="Cousin Marc · Mis à jour {maj}", h1="Pronostics foot &amp; codes promo <em>vérifiés.</em>",
   lead="Coupon du jour · codes officiels · guides d'inscription.",
   verified="Codes vérifiés le {d}", bar_copy="📋 Copier", bar_video="▶ Vidéo", more="Voir les {n} autres bookmakers", cta1="Voir les codes promo", cta2="Coupon du jour",
   trust=[("100K+","abonnés"),("{n}","bookmakers"),("4","langues"),("18+","jeu responsable")],
   copy="Copier", copy_aria="Copier le code promo", join="S'inscrire", guide="Guide",
   c_kick="Aujourd'hui", c_h2="Le coupon du jour", c_p="Publié sur le site et sur Telegram. Vérifie toujours le ticket avant de miser.",
   c_alt="Coupon Côte de 2 du jour — Cousin Marc",
   facts=[("🎯","Objectif côte 2","Une sélection courte, pensée pour doubler la mise."),("🆓","Gratuit","Le coupon est publié gratuitement chaque jour de match."),("📊","Résultats publiés","Les tickets passés sont visibles, gagnés comme perdus.")],
   c_full="Voir le coupon complet", c_res="Résultats",
   b_kick="Codes promo 2026", b_h2="Tous les bookmakers", b_p="Un code à saisir une seule fois à l'inscription pour activer le bonus de bienvenue. Clique pour le guide complet.",
   b_note="Bonus et conditions variables selon le pays. Liens partenaires : une commission peut être perçue, sans coût pour toi.",
   p_kick="Afrique", p_h2="Codes promo par pays", p_p="Devises, moyens de paiement et bookmakers disponibles dans ton pays.",
   a_kick="Qui est derrière ?", a_p="Le site rassemble mes analyses football, les coupons publiés et les guides des plateformes partenaires. Les liens d'affiliation sont signalés.",
   a_l1="Pronostics", a_l2="À propos", a_ro="Pronostics football · guides · communauté",
   tg_h2="Le coupon arrive d'abord sur Telegram.", tg_p="Rejoins la chaîne pour recevoir les nouveaux coupons et codes dès leur publication.", tg_cta="Rejoindre Telegram",
   urls=dict(cote2="cote-de-2.html", res="resultats.html", prono="pronostics.html", about="a-propos.html")),
 "en": dict(eyebrow="Cousin Marc · Updated {maj}", h1="Football tips &amp; <em>verified</em> promo codes.",
   lead="Today's coupon, official bookmaker promo codes and simple guides to sign up, deposit and withdraw in Africa. Clear and free.",
   verified="Codes checked on {d}", bar_copy="📋 Copy", bar_video="▶ Video", more="See the other {n} bookmakers", cta1="See the promo codes", cta2="Today's coupon",
   trust=[("100K+","followers"),("{n}","bookmakers"),("4","languages"),("18+","play responsibly")],
   copy="Copy", copy_aria="Copy promo code", join="Sign up", guide="Guide",
   c_kick="Today", c_h2="Today's coupon", c_p="Posted on the site and on Telegram. Always check the ticket before you bet.",
   c_alt="Today's odds of 2 coupon — Cousin Marc",
   facts=[("🎯","Target odds: 2","A short selection built to double your stake."),("🆓","Free","The coupon is published for free on every match day."),("📊","Published results","Past tickets stay visible, won or lost.")],
   c_full="See the full coupon", c_res="Results",
   b_kick="Promo codes 2026", b_h2="All bookmakers", b_p="Enter the code once when you sign up to unlock the welcome bonus. Tap for the full guide.",
   b_note="Bonuses and terms vary by country. Partner links: we may earn a commission at no cost to you.",
   a_kick="Who's behind it?", a_p="This site gathers my football analysis, published coupons and partner bookmaker guides. Affiliate links are clearly marked.",
   a_l1="Predictions", a_l2="About", a_ro="Football tips · guides · community",
   tg_h2="Coupons land on Telegram first.", tg_p="Join the channel to get new coupons and codes as soon as they're posted.", tg_cta="Join Telegram",
   urls=dict(cote2="odds-of-2.html", res="results.html", prono="predictions.html", about="about.html")),
 "es": dict(eyebrow="Cousin Marc · Actualizado {maj}", h1="Pronósticos de fútbol y códigos promo <em>verificados.</em>",
   lead="El cupón del día, los códigos oficiales de las casas de apuestas y guías para registrarte, depositar y retirar. Claro y gratis.",
   verified="Códigos verificados el {d}", bar_copy="📋 Copiar", bar_video="▶ Vídeo", more="Ver las otras {n} casas", cta1="Ver los códigos", cta2="Cupón del día",
   trust=[("100K+","seguidores"),("{n}","casas de apuestas"),("4","idiomas"),("18+","juego responsable")],
   copy="Copiar", copy_aria="Copiar el código promocional", join="Registrarse", guide="Guía",
   c_kick="Hoy", c_h2="El cupón del día", c_p="Publicado en el sitio y en Telegram. Revisa siempre el ticket antes de apostar.",
   c_alt="Cupón cuota de 2 del día — Cousin Marc",
   facts=[("🎯","Objetivo cuota 2","Una selección corta para duplicar la apuesta."),("🆓","Gratis","El cupón se publica gratis cada día de partido."),("📊","Resultados publicados","Los tickets pasados siguen visibles, ganados o perdidos.")],
   c_full="Ver el cupón completo", c_res="Resultados",
   b_kick="Códigos promocionales 2026", b_h2="Todas las casas de apuestas", b_p="Introduce el código una sola vez al registrarte para activar el bono de bienvenida. Toca para ver la guía.",
   b_note="Bonos y condiciones variables según el país. Enlaces de socios: podemos recibir una comisión sin coste para ti.",
   a_kick="¿Quién está detrás?", a_p="El sitio reúne mis análisis de fútbol, los cupones publicados y las guías de las casas asociadas. Los enlaces de afiliado están señalados.",
   a_l1="Pronósticos", a_l2="Acerca de", a_ro="Pronósticos de fútbol · guías · comunidad",
   tg_h2="El cupón llega primero a Telegram.", tg_p="Únete al canal para recibir los nuevos cupones y códigos en cuanto se publican.", tg_cta="Unirse a Telegram",
   urls=dict(cote2="cuota-de-2.html", res="resultados.html", prono="pronosticos.html", about="acerca-de.html")),
 "ar": dict(eyebrow="Cousin Marc · تحديث {maj}", h1="توقعات كرة القدم ورموز ترويجية <em>موثوقة.</em>",
   lead="قسيمة اليوم، الرموز الترويجية الرسمية لمواقع المراهنات، وأدلة بسيطة للتسجيل والإيداع والسحب. واضح ومجاني.",
   verified="تم التحقق من الرموز في {d}", bar_copy="📋 نسخ", bar_video="▶ شاهد الفيديو", more="عرض {n} مواقع أخرى", cta1="عرض الرموز الترويجية", cta2="قسيمة اليوم",
   trust=[("100K+","متابع"),("{n}","موقع مراهنات"),("4","لغات"),("18+","لعب مسؤول")],
   copy="نسخ", copy_aria="نسخ الرمز الترويجي", join="التسجيل", guide="الدليل",
   c_kick="اليوم", c_h2="قسيمة اليوم", c_p="تُنشر على الموقع وعلى تيليغرام. تحقق دائمًا من التذكرة قبل المراهنة.",
   c_alt="قسيمة رهان بضعف 2 لليوم — Cousin Marc",
   facts=[("🎯","الهدف: احتمال 2","اختيار قصير لمضاعفة الرهان."),("🆓","مجاني","تُنشر القسيمة مجانًا في كل يوم مباريات."),("📊","نتائج منشورة","التذاكر السابقة تبقى ظاهرة، رابحة أو خاسرة.")],
   c_full="عرض القسيمة كاملة", c_res="النتائج",
   b_kick="الرموز الترويجية 2026", b_h2="كل مواقع المراهنات", b_p="أدخل الرمز مرة واحدة عند التسجيل لتفعيل مكافأة الترحيب. اضغط لعرض الدليل الكامل.",
   b_note="المكافآت والشروط تختلف حسب البلد. روابط شركاء: قد نحصل على عمولة دون أي تكلفة عليك.",
   a_kick="من وراء الموقع؟", a_p="يجمع الموقع تحليلاتي لكرة القدم والقسائم المنشورة وأدلة المواقع الشريكة. روابط الإحالة مُشار إليها بوضوح.",
   a_l1="التوقعات", a_l2="من نحن", a_ro="توقعات كرة القدم · أدلة · مجتمع",
   tg_h2="القسيمة تصل أولًا على تيليغرام.", tg_p="انضم إلى القناة لتصلك القسائم والرموز الجديدة فور نشرها.", tg_cta="الانضمام إلى تيليغرام",
   urls=dict(cote2="cote-2-ar.html", res="resultats-ar.html", prono="pronostics-ar.html", about="a-propos-ar.html")),
}
_BONUS_TR = {
 "en": [("100% sur 1er dépôt","100% first deposit"),("100% sur le 1er dépôt","100% first deposit"),("jusqu'à","up to"),("sur les 4 premiers dépôts","on first 4 deposits"),("Bonus de bienvenue en crypto","Crypto welcome bonus")],
 "es": [("100% sur 1er dépôt","100% primer depósito"),("100% sur le 1er dépôt","100% primer depósito"),("jusqu'à","hasta"),("sur les 4 premiers dépôts","en los 4 primeros depósitos"),("Bonus de bienvenue en crypto","Bono de bienvenida en cripto")],
 "ar": [("100% sur 1er dépôt","100% على الإيداع الأول"),("100% sur le 1er dépôt","100% على الإيداع الأول"),("jusqu'à","حتى"),("sur les 4 premiers dépôts","على أول 4 إيداعات"),("Bonus de bienvenue en crypto","مكافأة ترحيب بالعملات الرقمية")],
}
def home_bonus(b, lang):
    v = BK_CONTENT.get(b["slug"], {}).get("bonus", {}).get(lang)
    if v: return v
    v = b["bonus_max"]
    for a, c in _BONUS_TR.get(lang, []): v = v.replace(a, c)
    return v

def _home_slug(b, lang):
    return {"en": en_slug, "es": es_slug, "ar": ar_slug}.get(lang, lambda x: x["slug"])(b)

def _logo_txt(hexcol):
    h = hexcol.lstrip("#")
    r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    return "#0a0d0b" if (0.299*r + 0.587*g + 0.114*b) > 165 else "#ffffff"

def bk_logo(b, cls="blogo", size=40):
    fn = b["slug"].replace("code-promo-", "")
    if os.path.exists(os.path.join(OUT, "logos", fn + ".png")):
        return f'<img class="{cls}" src="logos/{fn}.png" alt="Logo {b["name"]}" width="{size}" height="{size}" loading="lazy" decoding="async">'
    col = BRAND.get(b["slug"], "#0a0d0b")
    return f'<span class="{cls}" style="background:{col};color:{_logo_txt(col)}" aria-hidden="true">{b["name"][:2].upper()}</span>'

BKMORE_L = {"fr": "Voir les {n} bookmakers", "en": "See all {n} bookmakers", "es": "Ver los {n} bookmakers", "ar": "عرض كل المواقع ({n})"}

def home_matchs_html(n=6):
    """Accueil : les prochains matchs (le plus proche d'abord), complétés par les derniers résultats."""
    lim = datetime.datetime.utcnow() + datetime.timedelta(hours=1) - datetime.timedelta(hours=2)   # heure de Douala - 2 h
    nxt = sorted([m for m in MATCHS if not m.get("resultat") and m["dt"] >= lim], key=lambda m: m["dt"])[:n]
    ids = {id(m) for m in nxt}
    items = nxt + [m for m in MATCHS if id(m) not in ids][:n - len(nxt)]
    return f'<div class="mgrid">{"".join(match_card(m) for m in items)}</div>' if items else ""

HERO_M, HERO_D = "fond-accueil-m.webp?v=3", "fond-accueil.webp?v=3"

def home_page(lang, title, desc, canonical, nav, alternates, footer):
    T = HOME_T[lang]
    maj = {"fr": MAJ_FR, "en": MAJ_EN, "es": MAJ_ES, "ar": MAJ_AR}[lang]
    U = T["urls"]
    top = ""
    for i, sl in enumerate(["code-promo-1xbet", "code-promo-melbet", "code-promo-paripesa"], 1):
        b = _bk(sl)
        top += (f'<article class="tcard"><span class="trank">#{i}</span>'
                f'<div class="tname" translate="no">{bk_logo(b)}{b["name"]}</div>'
                f'<div class="tbonus">{home_bonus(b, lang)}</div>'
                f'<div class="tcode"><span translate="no">{b["code"]}</span>'
                f'<button class="copybtn-mini" aria-label="{T["copy_aria"]} {b["code"]}" onclick="copyCode(this,\'{b["code"]}\')">{T["copy"]}</button></div>'
                f'<div class="tactions"><a class="tgo" href="{b["site"]}" rel="sponsored nofollow">{joinlab(b,lang,T["join"])}</a>'
                f'<a class="tmore" href="{_home_slug(b, lang)}.html">{"Code promo" if lang == "fr" else T["guide"]} <span translate="no">{b["name"]}</span></a></div></article>')
    rows = "".join(
        f'<div class="bkrow">{bk_logo(b)}'
        f'<a class="bkinfo" href="{_home_slug(b, lang)}.html"><span class="bkname" translate="no">{b["name"]}</span><span class="bkbonus">{home_bonus(b, lang)}</span></a>'
        f'<div class="bkcodebox"><span class="bkcode" translate="no">{b["code"]}</span>'
        f'<button class="copybtn-mini" aria-label="{T["copy_aria"]} {b["code"]}" onclick="copyCode(this,\'{b["code"]}\')">{T["copy"]}</button></div>'
        f'<a class="bkjoin" href="{b["site"]}" rel="sponsored nofollow">{joinlab(b,lang,T["join"])}</a></div>'
        for b in BOOKMAKERS)
    day = {"fr": f"{_NOW.day} {_MOIS_FR[_NOW.month-1]} {_NOW.year}", "en": f"{_MOIS_EN[_NOW.month-1]} {_NOW.day}, {_NOW.year}",
           "es": f"{_NOW.day} de {_MOIS_ES[_NOW.month-1]} de {_NOW.year}", "ar": f"{_NOW.day} {_MOIS_AR[_NOW.month-1]} {_NOW.year}"}[lang]
    verified = T["verified"].replace("{d}", day)
    trust = "".join(f'<div><b>{v.replace("{n}", str(len(BOOKMAKERS)))}</b>{t}</div>' for v, t in T["trust"])
    facts = "".join(f'<div class="fact"><span class="fi">{i}</span><div><b>{t}</b><span>{d}</span></div></div>' for i, t, d in T["facts"])
    # bilan reel des pronostics publies (calcule depuis matchs.txt)
    _done = sorted([m for m in MATCHS if _RES_FR.get(m.get("resultat", "").lower(), (0, ""))[1] in ("win", "lose")], key=lambda m: m["dt"])
    _w = sum(1 for m in _done if _RES_FR[m["resultat"].lower()][1] == "win")
    bilan = ""
    if _done:
        _pc = round(100 * _w / len(_done))
        _last = "✅ " + " · ".join(html.escape(f'{_team_l(m["equipe1"], lang) if lang in ("en", "ar") else m["equipe1"]}–{_team_l(m["equipe2"], lang) if lang in ("en", "ar") else m["equipe2"]}') for m in [x for x in _done if _RES_FR[x["resultat"].lower()][1] == "win"][-3:][::-1])
        _d30 = [m for m in _done if m["dt"] >= datetime.datetime.now() - datetime.timedelta(days=30)]
        _p30 = round(100 * sum(1 for m in _d30 if _RES_FR[m["resultat"].lower()][1] == "win") / len(_d30)) if len(_d30) >= 5 else None
        _lab = {"fr": (f"Mon bilan : <b>{_w} pronostics gagnés sur {len(_done)}</b> ({_pc} %)", "Derniers gagnés", "Voir tous mes résultats"),
                "en": (f"My record: <b>{_w} predictions won out of {len(_done)}</b> ({_pc}%)", "Latest wins", "See all my results"),
                "es": (f"Mi balance: <b>{_w} pronósticos ganados de {len(_done)}</b> ({_pc} %)", "Últimos ganados", "Ver todos mis resultados"),
                "ar": (f"حصيلتي: <b>{_w} توقعات رابحة من {len(_done)}</b> ({_pc}%)", "آخر التوقعات الرابحة", "كل نتائجي")}[lang]
        if _p30 is not None and _p30 > _pc and _p30 >= 60:
            _lab = (_lab[0] + {"fr": f" · <b>{_p30} %</b> sur les 30 derniers jours", "en": f" · <b>{_p30}%</b> over the last 30 days",
                               "es": f" · <b>{_p30} %</b> en los últimos 30 días", "ar": f" · <b>{_p30}%</b> خلال آخر 30 يومًا"}[lang],) + _lab[1:]
        _short = {"fr": f"de réussite · {_w}/{len(_done)} gagnés", "en": f"success rate · {_w}/{len(_done)} won", "es": f"de acierto · {_w}/{len(_done)} ganados", "ar": f"نسبة النجاح · {_w}/{len(_done)} رابحة"}[lang]
        _tgt = {"fr": "bilan.html", "en": "track-record.html"}.get(lang, U["res"])
        bilan = f'<a class="reslink" href="{_tgt}"><span class="ico" aria-hidden="true">{ICON_CHART}</span><b>{_pc} %</b> {_short}<i>→</i></a>'
    countries = ""
    matchs_home = ""
    compare_home = ""
    coupons_home = ""
    if lang == "fr" and coupons_ldc_html():
        coupons_home = (f'<section class="hsec" id="mes-coupons"><div class="wrap">'
                        f'<div class="hsec-head"><div><p class="kicker">Mes tickets joués</p><h2>🎫 Mes coupons Ligue des champions</h2>'
                        f'<p>Les combinés que j\'ai joués avec mon argent. Tu peux reprendre les mêmes matchs sur WinWin (inscription avec le code promo FFN).</p></div></div>'
                        f'{coupons_ldc_html()}<p class="muted" style="font-size:13px;margin-top:12px">18+ · Un pronostic n\'est jamais sûr. Ne mise que ce que tu peux perdre.</p></div></section>')
    if lang == "fr" and combine_html():
        matchs_home += f'<section class="hsec" id="combine"><div class="wrap">{combine_html(wrap=False)}</div></section>'
    if lang == "fr" and MATCHS:
        matchs_home += (f'<section class="hsec" id="pronostics"><div class="wrap">'
                       f'<div class="hsec-head"><div><p class="kicker">À jouer</p><h2>Mes prochains pronostics</h2>'
                       f'<p>Le pronostic et la cote de chaque match. Clique pour lire l\'analyse.</p></div><a class="cta alt" href="pronostics.html">Tous les pronostics</a></div>'
                       f'{home_matchs_html(6)}</div></section>')
    if lang == "fr":
        compare_home = (f'<section class="hsec" id="comparateur"><div class="wrap">'
                        f'<div class="hsec-head"><div><p class="kicker">En 10 secondes</p><h2>Quel bookmaker pour toi ?</h2>'
                        f'<p>Choisis ton pays et ton moyen de paiement, je te donne ton top 3 avec le bon code.</p></div></div>'
                        f'{comparator_html()}</div></section>')
    if lang == "en":
        countries = ('<section class="hsec" id="countries"><div class="wrap">'
                     '<div class="hsec-head"><div><p class="kicker">By country</p><h2>Betting promo codes in your country</h2>'
                     '<p>Bookmakers, bonus, mobile money and kick-off times for players in English-speaking Africa.</p></div></div>'
                     '<div class="related">' + "".join(f'<a href="{cty_en_slug(c)}.html"><div class="bk">{c["name"]}</div><div class="cd">Promo codes &amp; mobile money</div></a>' for c in COUNTRIES_EN)
                     + '</div></div></section>')
    # FR : la grille des pays doublait le comparateur "Quel bookmaker pour toi ?" (les pages pays restent dans le bas de page)
    resp = {"fr": "18+ · Joue de façon responsable, ne mise que ce que tu peux perdre.",
            "en": "18+ · Play responsibly, only stake what you can afford to lose.",
            "es": "18+ · Juega con responsabilidad, apuesta solo lo que puedas perder.",
            "ar": "+18 · العب بمسؤولية ولا تراهن إلا بما يمكنك خسارته."}[lang]
    more = {"fr": "Voir les {n} bookmakers", "en": "See all {n} bookmakers", "es": "Ver las {n} casas", "ar": "عرض كل المواقع ({n})"}[lang].replace("{n}", str(len(BOOKMAKERS)))
    # accueil : un seul bloc d'ouverture (titre, codes, s'inscrire), la vidéo d'inscription juste après
    return head(title, desc, canonical, nav=nav, lang=lang, alternates=alternates, show_youtube=False,
                preload_img=((HERO_M, "(max-width:760px)"), (HERO_D, "(min-width:761px)"))) + f"""
<header class="home-hero hero-photo hero-accueil"><div class="wrap">
<h1>{T["h1"]}</h1>
<p class="lead">{T["lead"]}</p>
<div class="btnrow"><a class="cta" href="#bookmakers">{T["cta1"]}</a><a class="cta alt" href="#coupon-du-jour">{T["cta2"]}</a></div>
{bilan}
<div class="topcodes">{top}</div>
<p class="heromaj">{T["eyebrow"].replace("{maj}", maj)} · {resp}</p>
</div></header>

{video_block(lang)}

{coupons_home}

{compare_home}

<section class="hsec" id="coupon-du-jour"><div class="wrap">
<div class="hsec-head"><div><p class="kicker">{T["c_kick"]}</p><h2>{T["c_h2"]}</h2></div></div>
<div class="coupon-grid">
<div class="coupon-card">{cote2_history_html(lang, T["c_alt"])}</div>
<div class="facts facts1"><div class="btnrow" style="justify-content:flex-start;margin-top:0"><a class="cta" href="{U["cote2"]}">{T["c_full"]}</a></div>
<a class="resbox" href="{U["res"]}"><span class="ico" aria-hidden="true">{ICON_CHART}</span><b>{T["c_res"]}</b><i>→</i></a></div>
</div>
</div></section>

<section class="hsec" id="bookmakers"><div class="wrap">
<div class="hsec-head"><div><p class="kicker">{T["b_kick"]}</p><h2>{T["b_h2"]}</h2></div></div>
<div class="bklist bkfold">{rows}</div>
<div class="bkmorewrap"><button type="button" class="bkmore" onclick="this.parentNode.previousElementSibling.classList.remove('bkfold');this.parentNode.remove()">{more}</button></div>
</div></section>

{gains_band(lang)}

{matchs_home}

{countries if lang != "fr" else ""}

<section class="hsec"><div class="wrap about-grid">
<div><p class="kicker">{T["a_kick"]}</p><h2>Cousin Marc</h2>
<p>{T["a_p"]}</p>
<div class="btnrow" style="justify-content:flex-start"><a class="cta alt" href="{U["prono"]}">{T["a_l1"]}</a><a class="cta alt" href="{U["about"]}">{T["a_l2"]}</a></div></div>
<div><div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">{T["a_ro"]}</div></div></div>
<div class="social">{social_html()}</div></div>
</div></section>

<div class="wrap"><div class="tgband"><div><h2>{T["tg_h2"]}</h2><p>{T["tg_p"]}</p></div>
<a class="cta" href="https://t.me/marc_prono" rel="nofollow">{T["tg_cta"]}</a></div></div>
{footer()}
</body></html>"""

def index_page():
    return home_page("fr",
        "Cousin Marc Pronostic : Pronostics Foot & Codes Promo 2026 (FFN)",
        "Pronostics foot, coupon du jour et codes promo bookmakers 2026. Retrouve les analyses de Cousin Marc et les codes officiels dont FFN.",
        f"{BASE}/", NAV, (f"{BASE}/", f"{BASE}/promo-codes.html", f"{BASE}/codigos-promocionales.html", f"{BASE}/promo-codes-ar.html"),
        footer_html)

def pronostics_page():
    now = datetime.datetime.now()
    upcoming = sorted([m for m in MATCHS if not m.get("resultat") and m["dt"] >= now - datetime.timedelta(hours=3)], key=lambda m: m["dt"])
    done = sorted([m for m in MATCHS if m not in upcoming], key=lambda m: m["dt"], reverse=True)
    res = [_RES_FR.get(m.get("resultat", "").lower(), (None, None))[1] for m in MATCHS]
    w, l = res.count("win"), res.count("lose")
    stats = f'<div><b>{len(MATCHS)}</b>analyses publiées</div><div><b>{len(upcoming)}</b>matchs à venir</div>'
    if w + l:
        stats += f'<div><b>{w}</b>gagnés</div>' + (f'<div><b>{round(100 * w / (w + l))} %</b>de réussite</div>' if 100 * w / (w + l) >= 60 else "")
    comps = sorted({m.get("competition", "Football") for m in MATCHS})
    chips = '<button type="button" class="chip on" data-f="*">Tout</button>' + "".join(
        f'<button type="button" class="chip" data-f="{html.escape(c)}">{html.escape(c)}</button>' for c in comps)

    def by_day(lst):
        out, day = "", None
        for m in lst:
            d = m["dt"].date()
            if d != day:
                if day is not None: out += "</div></div>"
                day = d
                out += (f'<div class="daygroup"><h3>{_JOURS_FR[m["dt"].weekday()].capitalize()} {m["dt"].day} {_MOIS_FR[m["dt"].month-1]}</h3><div class="mgrid">')
            out += match_card(m).replace('<a class="mcard"', f'<a class="mcard" data-c="{html.escape(m.get("competition", "Football"))}"', 1)
        return out + ("</div></div>" if day is not None else "")

    itemlist = json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "Pronostics et analyses foot de Cousin Marc",
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f'{BASE}/{m["slug"]}.html', "name": f'Pronostic {m["equipe1"]} vs {m["equipe2"]}'}
                            for i, m in enumerate(upcoming + split_done(done)[0])]}, ensure_ascii=False)
    up_html = by_day(upcoming) or '<p class="muted">Les prochaines analyses arrivent bientôt. Rejoins le Telegram pour être prévenu.</p>'
    recent, old_by_month = split_done(done)
    done_html = (f'<section id="termines"><h2><span class="num">✓</span> Matchs terminés</h2>'
                 f'<p>Mes analyses restent en ligne après le match, avec le résultat.</p>{by_day(recent)}{archive_links_html("fr", old_by_month)}</section>') if done else ""
    coupons = (f'<section id="mes-coupons"><h2><span class="num">🎫</span> Mes coupons joués</h2>'
               f'<p>Les combinés que j\'ai joués. Tu peux reprendre les mêmes matchs sur WinWin (inscription avec le code promo FFN).</p>{coupons_ldc_html()}</section>') if coupons_ldc_html() else ""
    return head(
        "Pronostics foot du jour : analyses des grands matchs | Cousin Marc",
        "Mes analyses et pronostics gratuits des grands matchs : Ligue des champions, Premier League, Liga, Ligue 1… Mon avis, la cote et le résultat, mis à jour chaque semaine.",
        f"{BASE}/pronostics.html", nav=nav_fr(en="predictions.html", es="pronosticos.html", ar="pronostics-ar.html"),
        alternates=(f"{BASE}/pronostics.html", f"{BASE}/predictions.html", f"{BASE}/pronosticos.html", f"{BASE}/pronostics-ar.html"),
        extra=f'<script type="application/ld+json">{itemlist}</script>') + f"""
<style>
.astats{{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}}
.astats div{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:10px 16px;font-size:13px;color:var(--muted);font-weight:600}}
.astats b{{display:block;font-family:var(--display);font-size:24px;color:var(--ink)}}
.afilter{{position:sticky;top:64px;z-index:5;background:var(--bg,#fff);padding:10px 0;margin-bottom:6px}}
.daygroup{{margin-top:22px}}
.daygroup h3{{font-size:15px;text-transform:uppercase;letter-spacing:.06em;color:var(--green-ink);margin-bottom:8px}}
</style>
<header class="hero hero-photo hero-analyse"><div class="wrap">
<p class="eyebrow">📊 Analyses · mis à jour {MAJ_FR}</p>
<h1>Pronostics foot <span class="hl">du jour</span></h1>
<p class="sub">Mes analyses des grands matchs : Ligue des champions, Premier League, Liga, Ligue 1, CAN… Pour chaque match : mon pronostic, la cote, mon avis, puis le résultat.</p>
<div class="astats">{stats}</div>
{nav_links_html("fr")}
</div></header>
<main class="wrap">
{combine_html()}
<section id="a-venir">
<h2><span class="num">⚽</span> Prochains matchs analysés</h2>
<div class="afilter chips" role="group" aria-label="Filtrer par compétition">{chips}</div>
{up_html}
</section>
{coupons}
{done_html}
<section>
<h2><span class="num">●</span> Les analyses en avant-première sur Telegram</h2>
<p>Je confirme chaque pronostic le jour du match, après les compositions, sur mon canal Telegram et ma chaîne WhatsApp. C'est gratuit.</p>
<div class="btnrow" style="justify-content:flex-start">
<a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ Rejoindre le Telegram</a>
<a class="cta alt" href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">💬 Rejoindre le WhatsApp</a>
</div>
<div class="note" style="margin-top:16px">Un pronostic n'est jamais une certitude. Ne mise que ce que tu peux te permettre de perdre. 18+</div>
</section>
<section>
<h2><span class="num">●</span> Parie avec les bons codes promo</h2>
<p>Avant de suivre mes pronos, ouvre ton compte sur un de nos bookmakers partenaires et profite du bonus de bienvenue :</p>
<div class="related">
{related_block("")}
</div>
</section>
</main>
<script>
(function(){{var bs=document.querySelectorAll('.afilter .chip');bs.forEach(function(b){{b.addEventListener('click',function(){{
bs.forEach(function(x){{x.classList.toggle('on',x===b);}});var f=b.getAttribute('data-f');
document.querySelectorAll('#a-venir .mcard,#termines .mcard').forEach(function(c){{c.style.display=(f==='*'||c.getAttribute('data-c')===f)?'':'none';}});
document.querySelectorAll('.daygroup').forEach(function(g){{var v=[].some.call(g.querySelectorAll('.mcard'),function(c){{return c.style.display!=='none';}});g.style.display=v?'':'none';}});
}});}});}})();
</script>
{footer_html()}
</body></html>"""

def apropos_page():
    return head(
        "Cousin Marc Pronostic : qui suis-je, code promo FFN, Telegram & WhatsApp",
        "Cousin Marc, pronostiqueur foot Afrique (100 000+ abonnés). Mon code promo FFN testé sur 1xBet, Melbet, Paripesa, WinWin. Rejoins mes pronostics gratuits sur Telegram et WhatsApp.",
        f"{BASE}/a-propos.html", nav=nav_fr(en="about.html", es="acerca-de.html", ar="a-propos-ar.html"), alternates=(f"{BASE}/a-propos.html", f"{BASE}/about.html", f"{BASE}/acerca-de.html", f"{BASE}/a-propos-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Qui suis-je ?</p>
<h1>Cousin Marc <span class="hl">Pronostic</span></h1>
<p class="sub">Pronostiqueur foot pour l'Afrique francophone. 100 000+ abonnés sur Telegram, WhatsApp, Facebook, YouTube, TikTok et Snapchat.</p>
<div class="codebox"><div class="stamp"><span class="st-txt">Vérifié par CM</span></div>
<div class="lab">Mon code promo (tous bookmakers)</div>
<div class="code">FFN</div>
<small>1xBet · Melbet · Paripesa · WinWin · Megapari</small>
<div><button class="copybtn" aria-label="Copier le code promo FFN" onclick="copyCode(this,'FFN')">📋 Copier le code</button></div>
</div>
<div class="btnrow"><a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ Pronostics Telegram</a><a class="cta alt" href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">💬 WhatsApp</a></div>
</div></header>
<main class="wrap legalbody">
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">Pronostiqueur foot · communauté de 100 000+ abonnés</div></div></div>
<p>Je suis Cousin Marc, pronostiqueur passionné de football. Depuis plusieurs années, j'accompagne une large communauté de parieurs à travers l'Afrique francophone avec des analyses de matchs, des conseils, et une sélection de bons plans bookmakers.</p>
<h2>Ma mission</h2>
<p>T'aider à parier de façon plus informée : comprendre les cotes, choisir les bonnes plateformes, profiter des meilleurs bonus de bienvenue, et le faire de manière responsable.</p>
<h2>Pourquoi mes codes promo ?</h2>
<p>Chaque code promo partagé sur ce site (FFN, et les codes spécifiques par bookmaker) est testé personnellement avant d'être publié. Je vérifie l'inscription, le dépôt et le retrait pour m'assurer que tout fonctionne.</p>
<h2>Ce que tu trouves sur ce site</h2>
<ul>
<li><a href="index.html" style="color:var(--gold);font-weight:700">Les codes promo</a> de {len(BOOKMAKERS)} bookmakers, avec le bonus par pays.</li>
<li><a href="cote-de-2.html" style="color:var(--gold);font-weight:700">Le coupon Côte de 2</a> du jour et le <a href="total-pair-impair.html" style="color:var(--gold);font-weight:700">Total Pair/Impair</a>.</li>
<li><a href="resultats.html" style="color:var(--gold);font-weight:700">Les résultats</a> : preuves de coupons gagnants payés.</li>
<li><a href="paris-sportifs-cameroun.html" style="color:var(--gold);font-weight:700">Les guides par pays</a> : Cameroun, Côte d'Ivoire, Sénégal, RDC, Bénin, Mali, Togo, Burkina.</li>
<li><a href="vip.html" style="color:var(--gold);font-weight:700">L'abonnement VIP</a> pour les pronostics premium.</li>
</ul>
<h2>Rejoins la communauté</h2>
<p>Pour mes pronostics en avant-première et mes analyses détaillées :</p>
<div class="social">{social_html()}</div>
<div class="note">⚠️ Le pari sportif comporte des risques. Je partage des analyses et des bons plans, mais aucun pronostic n'est garanti. Joue de manière responsable.</div>
</main>
{footer_html()}
</body></html>"""

def jeu_responsable_page():
    return head(
        "Jeu Responsable | Cousin Marc Pronostic",
        "Conseils pour parier de manière responsable. Le jeu doit rester un plaisir : limites, signes d'alerte et ressources d'aide.",
        f"{BASE}/jeu-responsable.html", nav=nav_fr(en="responsible-gambling.html", es="juego-responsable.html", ar="jeu-responsable-ar.html"), alternates=(f"{BASE}/jeu-responsable.html", f"{BASE}/responsible-gambling.html", f"{BASE}/juego-responsable.html", f"{BASE}/jeu-responsable-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Important</p>
<h1>Jeu <span class="hl">responsable</span></h1>
</div></header>
<main class="wrap legalbody">
<p>Les paris sportifs doivent rester un divertissement, jamais une source de revenus ni une solution à des difficultés financières. Voici quelques règles essentielles.</p>
<h2>Les règles de base</h2>
<ul>
<li>Réservé aux personnes majeures (18 ans et +).</li>
<li>Ne mise que ce que tu peux te permettre de perdre.</li>
<li>Fixe-toi un budget et des limites de temps, et respecte-les.</li>
<li>Ne parie jamais pour « te refaire » après une perte.</li>
<li>Le pari n'est pas un moyen de gagner de l'argent de façon régulière.</li>
</ul>
<h2>Signes d'alerte</h2>
<ul>
<li>Tu paries plus que prévu, ou avec de l'argent dont tu as besoin.</li>
<li>Tu penses au pari en permanence.</li>
<li>Tu caches tes paris à tes proches.</li>
<li>Tu paries pour échapper à des problèmes ou au stress.</li>
</ul>
<h2>Besoin d'aide ?</h2>
<p>Si le jeu devient un problème pour toi ou un proche, parles-en à une personne de confiance et rapproche-toi d'une structure d'aide locale spécialisée dans la dépendance au jeu. La plupart des bookmakers proposent aussi des outils d'auto-limitation et d'auto-exclusion dans les paramètres de ton compte.</p>
<div class="note">Le jeu doit rester un plaisir. Si ce n'est plus le cas, fais une pause.</div>
</main>
{footer_html()}
</body></html>"""

def mentions_page():
    return head(
        "Mentions légales | Cousin Marc Pronostic",
        "Mentions légales du site Cousin Marc Pronostic : éditeur, hébergement, liens d'affiliation et avertissement sur les paris sportifs.",
        f"{BASE}/mentions-legales.html", nav=nav_fr(en="legal-notice.html", es="aviso-legal.html", ar="mentions-legales-ar.html"), alternates=(f"{BASE}/mentions-legales.html", f"{BASE}/legal-notice.html", f"{BASE}/aviso-legal.html", f"{BASE}/mentions-legales-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Informations</p>
<h1>Mentions <span class="hl">légales</span></h1>
</div></header>
<main class="wrap legalbody">
<h2>Éditeur du site</h2>
<p>Ce site est édité par Cousin Marc Pronostic, dans le cadre d'une activité de création de contenu et d'affiliation autour des paris sportifs.</p>
<h2>Hébergement</h2>
<p>Le site est hébergé par Netlify. Le nom de domaine est enregistré via Cloudflare.</p>
<h2>Liens d'affiliation</h2>
<p>Ce site contient des liens d'affiliation vers des bookmakers partenaires. Lorsqu'un utilisateur s'inscrit via ces liens et le code promo, le site peut percevoir une commission, sans coût supplémentaire pour l'utilisateur. Cela n'influence pas l'honnêteté des informations partagées.</p>
<h2>Avertissement</h2>
<p>Les paris sportifs sont réservés aux personnes majeures (18 ans et +) et comportent des risques financiers. Les informations de ce site sont fournies à titre indicatif. Aucun pronostic n'est garanti. Consulte notre page <a href="jeu-responsable.html" style="color:var(--gold)">Jeu responsable</a>.</p>
<h2>Contenu</h2>
<p>Les montants de bonus, codes et offres sont indicatifs et susceptibles d'évoluer selon les conditions des bookmakers et ton pays de résidence. Vérifie toujours les conditions officielles sur le site du bookmaker.</p>
</main>
{footer_html()}
</body></html>"""


def mentions_page_en():
    return head('Legal Notice | Cousin Marc Pronostic', 'Legal notice for Cousin Marc Pronostic: publisher, hosting, affiliate links and sports betting disclaimer.', f"{BASE}/legal-notice.html", nav=nav_en(fr="mentions-legales.html", es="aviso-legal.html", ar="mentions-legales-ar.html"), lang="en",
        alternates=(f"{BASE}/mentions-legales.html", f"{BASE}/legal-notice.html", f"{BASE}/aviso-legal.html", f"{BASE}/mentions-legales-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Information</p>
<h1>Legal <span class="hl">Notice</span></h1>
</div></header>
<main class="wrap legalbody">
<h2>Publisher</h2>
<p>This site is published by Cousin Marc Pronostic, as part of a content creation and affiliate activity around sports betting.</p>
<h2>Hosting</h2>
<p>The site is hosted by Netlify. The domain name is registered through Cloudflare.</p>
<h2>Affiliate links</h2>
<p>This site contains affiliate links to partner bookmakers. When a user signs up through these links and the promo code, the site may earn a commission at no extra cost to the user.</p>
<h2>Disclaimer</h2>
<p>Sports betting is for adults only (18+) and involves financial risk. Information on this site is provided for guidance only. No prediction is guaranteed. See our <a href="responsible-gambling.html" style="color:var(--gold)">Responsible gambling</a> page.</p>
<h2>Content</h2>
<p>Bonus amounts, codes and offers are indicative and may change according to bookmaker terms and your country of residence. Always check the official terms on the bookmaker's website.</p>
</main>
{footer_html_en()}
</body></html>"""


def mentions_page_es():
    return head('Aviso legal | Cousin Marc Pronostic', 'Aviso legal de Cousin Marc Pronostic: editor, alojamiento, enlaces de afiliación y advertencia sobre las apuestas deportivas.', f"{BASE}/aviso-legal.html", nav=nav_es(fr="mentions-legales.html", en="legal-notice.html", ar="mentions-legales-ar.html"), lang="es",
        alternates=(f"{BASE}/mentions-legales.html", f"{BASE}/legal-notice.html", f"{BASE}/aviso-legal.html", f"{BASE}/mentions-legales-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Información</p>
<h1>Aviso <span class="hl">legal</span></h1>
</div></header>
<main class="wrap legalbody">
<h2>Editor del sitio</h2>
<p>Este sitio es editado por Cousin Marc Pronostic, en el marco de una actividad de creación de contenido y afiliación en torno a las apuestas deportivas.</p>
<h2>Alojamiento</h2>
<p>El sitio está alojado en Netlify. El nombre de dominio está registrado a través de Cloudflare.</p>
<h2>Enlaces de afiliación</h2>
<p>Este sitio contiene enlaces de afiliación a casas de apuestas asociadas. Cuando un usuario se registra mediante estos enlaces y el código promocional, el sitio puede recibir una comisión, sin coste adicional para el usuario.</p>
<h2>Advertencia</h2>
<p>Las apuestas deportivas son solo para mayores de edad (18+) y conllevan riesgos financieros. La información de este sitio es meramente orientativa. Ningún pronóstico está garantizado. Consulta nuestra página <a href="juego-responsable.html" style="color:var(--gold)">Juego responsable</a>.</p>
<h2>Contenido</h2>
<p>Los importes de bonos, códigos y ofertas son orientativos y pueden cambiar según las condiciones de las casas de apuestas y tu país de residencia. Comprueba siempre las condiciones oficiales en su sitio web.</p>
</main>
{footer_html_es()}
</body></html>"""


def mentions_page_ar():
    return head('الإشعار القانوني | Cousin Marc Pronostic', 'الإشعار القانوني لموقع Cousin Marc Pronostic: الناشر، الاستضافة، روابط الشراكة وتنبيه حول المراهنات الرياضية.', f"{BASE}/mentions-legales-ar.html", nav=nav_ar(fr="mentions-legales.html", en="legal-notice.html", es="aviso-legal.html"), lang="ar",
        alternates=(f"{BASE}/mentions-legales.html", f"{BASE}/legal-notice.html", f"{BASE}/aviso-legal.html", f"{BASE}/mentions-legales-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">معلومات</p>
<h1>الإشعار <span class="hl">القانوني</span></h1>
</div></header>
<main class="wrap legalbody">
<h2>ناشر الموقع</h2>
<p>يصدر هذا الموقع عن Cousin Marc Pronostic، في إطار نشاط لإنشاء المحتوى والتسويق بالعمولة حول المراهنات الرياضية.</p>
<h2>الاستضافة</h2>
<p>يستضيف Netlify هذا الموقع، وتم تسجيل اسم النطاق عبر Cloudflare.</p>
<h2>روابط الشراكة</h2>
<p>يحتوي هذا الموقع على روابط شراكة مع مواقع مراهنات شريكة. عندما يسجّل المستخدم عبر هذه الروابط وبالرمز الترويجي، قد يحصل الموقع على عمولة دون أي تكلفة إضافية على المستخدم.</p>
<h2>تنبيه</h2>
<p>المراهنات الرياضية مخصصة للبالغين فقط (18 عامًا فأكثر) وتنطوي على مخاطر مالية. المعلومات الواردة في هذا الموقع للإرشاد فقط، ولا يوجد أي توقع مضمون. اطّلع على صفحة <a href="jeu-responsable-ar.html" style="color:var(--gold)">المراهنة المسؤولة</a>.</p>
<h2>المحتوى</h2>
<p>مبالغ المكافآت والرموز والعروض إرشادية وقد تتغير بحسب شروط مواقع المراهنات وبلد إقامتك. تحقق دائمًا من الشروط الرسمية على موقع المراهنات.</p>
</main>
{footer_html_ar()}
</body></html>"""


# ===== PAGE VIP (abonnement premium crypto) =====
VIP_TG   = "https://t.me/Barcilone"
VIP_PRICE = "400 $"  # prix annuel (voir VIP_PLANS pour toutes les formules)
VIP_PRICE_XAF = "25 000 / 65 000 / 240 000 FCFA"   # montants Mobile Money des 3 formules
# Formules VIP : (cle, prix $, prix FCFA, prix mensuel equivalent, meilleure offre ?)
VIP_PLANS = [
 ("m1", "45 $", "25 000 FCFA", "25 000 FCFA", False),
 ("m3", "108 $", "65 000 FCFA", "≈ 21 700 FCFA", False),
 ("y1", "400 $", "240 000 FCFA", "20 000 FCFA", True),
]

# ---------------------------------------------------------------- VIP : prix dans chaque monnaie (taux du 18 dec. 2026, arrondis ; mettre a jour VIP_FX si les taux bougent beaucoup)
# Lot 5 (19/12/2026) : EUR/USD 1.0704 et ZAR = cours de reference BCE du 2026-12-18 ; les 20 autres monnaies = FloatRates (Fri, 18 Dec 2026 22:55:02 GMT).
# Taux = monnaie pour 1 FCFA = (monnaie pour 1 $) x ($ pour 1 EUR) / 655,957 ; ZAR = (ZAR pour 1 EUR) / 655,957. FCFA et EUR : parite fixe, inchanges.
VIP_FX = [("🇨🇲 🇬🇦 🇹🇩 🇨🇬", "FCFA (XAF)", 1, 1000), ("🇨🇮 🇸🇳 🇧🇯 🇹🇬 🇲🇱 🇧🇫", "FCFA (XOF)", 1, 1000), ("🇳🇬 Nigeria", "Naira (NGN)", 2.2792, 1000), ("🇬🇭 Ghana", "Cedi (GHS)", 0.019517, 5),
          ("🇨🇩 RD Congo", "Franc (CDF)", 3.6961, 1000), ("🇬🇳 Guinée", "Franc (GNF)", 14.548, 5000), ("🇰🇪 Kenya", "Shilling (KES)", 0.2128, 100), ("🇷🇼 Rwanda", "Franc (RWF)", 2.4069, 1000),
          ("🇹🇿 Tanzanie", "Shilling (TZS)", 4.5158, 1000), ("🇺🇬 Ouganda", "Shilling (UGX)", 7.0668, 1000), ("🇲🇦 Maroc", "Dirham (MAD)", 0.016865, 5), ("🇩🇿 Algérie", "Dinar (DZD)", 0.22838, 100),
          ("🇹🇳 Tunisie", "Dinar (TND)", 0.0050807, 1), ("🇪🇬 Égypte", "Livre (EGP)", 0.088358, 10), ("🇿🇦 Afrique du Sud", "Rand (ZAR)", 0.028916, 5), ("🇿🇲 Zambie", "Kwacha (ZMW)", 0.036078, 5),
          ("🇦🇴 Angola", "Kwanza (AOA)", 1.5037, 500), ("🇪🇹 Éthiopie", "Birr (ETB)", 0.26412, 100), ("🇲🇬 Madagascar", "Ariary (MGA)", 7.5441, 1000), ("🇧🇮 Burundi", "Franc (BIF)", 4.9285, 1000),
          ("🇬🇲 Gambie", "Dalasi (GMD)", 0.11812, 50), ("🇲🇷 Mauritanie", "Ouguiya (MRU)", 0.066611, 10), ("🇱🇷 Liberia", "Dollar (LRD)", 0.2636, 100), ("🌍 Crypto / autres pays", "Dollar (USD)", None, 1), ("🇪🇺 Europe", "Euro (EUR)", 0.001524, 1)]
VIP_FX_L = {"fr": ("💱 Le prix dans ta monnaie", "Montants indicatifs, arrondis au taux du 18 décembre 2026 (les taux ont pu bouger depuis). Tu paies par Mobile Money (FCFA) ou en crypto ($) ; ce tableau t'aide à savoir combien ça fait chez toi.", "Pays", "Monnaie", "1 mois", "3 mois", "1 an", "7 jours"),
            "en": ("💱 The price in your currency", "Indicative amounts, rounded at the 18 December 2026 rate (rates may have moved since). You pay by Mobile Money (FCFA) or crypto ($); this table shows what it costs in your country.", "Country", "Currency", "1 month", "3 months", "1 year", "7 days"),
            "es": ("💱 El precio en tu moneda", "Importes orientativos, redondeados al tipo de cambio del 18 de diciembre de 2026 (pueden haber cambiado). Pagas por Mobile Money (FCFA) o cripto ($).", "País", "Moneda", "1 mes", "3 meses", "1 año", "7 días"),
            "ar": ("💱 السعر بعملتك", "مبالغ إرشادية بسعر صرف 18 ديسمبر 2026 (قد تتغير الأسعار). الدفع عبر Mobile Money (فرنك) أو العملات الرقمية ($).", "البلد", "العملة", "شهر", "3 أشهر", "سنة", "7 أيام")}
def vip_fx_html(lang):
    import math
    L = VIP_FX_L[lang]
    def f(x, rate, step, usd):
        if rate is None: return usd
        v = math.ceil(x * rate / step) * step
        return f"{v:,}".replace(",", " ")
    rows = "".join(f'<tr><td>{c}</td><td>{m}</td><td><b>{f(25000, r, st, "45")}</b></td><td>{f(65000, r, st, "108")}</td><td>{f(240000, r, st, "400")}</td></tr>' for c, m, r, st in VIP_FX)
    return (f'<details class="vcbox vfx"><summary>{L[0]}</summary><p class="muted" style="margin:0 0 10px">{L[1]}</p>'
            f'<div class="vfxwrap"><table><thead><tr><th>{L[2]}</th><th>{L[3]}</th><th>{L[4]}</th><th>{L[5]}</th><th>{L[6]}</th></tr></thead><tbody>{rows}</tbody></table></div></details>')
# Photos de grosses cotes gagnantes (fichiers a placer dans le dossier site/), ex. "vip-proof-01.jpg"
# (fichier, match, cote, en direct ?, gain paye ou "")
VIP_PROOFS = [
 ("vip-proof-54.jpg", "⚽ VVV-Venlo – Eindhoven (Eerste Divisie, Eindhoven 1re mi-temps)", "6.19", True, "6 190 000 F"),
 ("vip-proof-55.jpg", "⚽ De Graafschap – Oss (Eerste Divisie, Oss 1re mi-temps)", "5.87", True, "5 870 000 F"),
 ("vip-proof-56.jpg", "⚽ Tunisie – Libye (CAN, Libye 1re mi-temps)", "12.1", True, "4 840 000 F"),
 ("vip-proof-57.jpg", "🏀 Combiné NBA (6 matchs) Hawks – Lakers, Pistons – Wizards…", "25.459", False, "4 455 385 F"),
 ("vip-proof-58.jpg", "⚽ Derby County – Bolton (Championship, Bolton 1re mi-temps)", "7.57", True, "3 785 000 F"),
 ("vip-proof-59.jpg", "⚽ Bangladesh – Pakistan (SAFF Championship, victoire Pakistan)", "7.46", True, "3 730 000 F"),
 ("vip-proof-60.jpg", "⚽ Arabie saoudite – Corée du Sud (amical, Arabie 1re mi-temps)", "14.5", True, "3 625 000 F"),
 ("vip-proof-61.jpg", "⚽ Arabie saoudite – Corée du Sud (amical, Arabie 1re mi-temps)", "6.12", True, "3 060 000 F"),
 ("vip-proof-62.jpg", "⚽ Combiné Ligue Europa (4 matchs) Lillestrøm – Viktoria Plzeň, N.E.C. – Omonia…", "9.924", True, "2 977 267 F"),
 ("vip-proof-63.jpg", "⚽ Combiné Ligue des nations (4 matchs) Angleterre – Croatie, Albanie – Finlande…", "7.77", False, "2 719 743 F"),
 ("vip-proof-64.jpg", "⚽ Arabie saoudite – Corée du Sud (amical, Arabie 1re mi-temps)", "7.67", True, "2 684 500 F"),
 ("vip-proof-65.jpg", "⚽ Inter Miami – Charlotte (MLS, double chance 2X)", "5.11", False, "2 555 000 F"),
 ("vip-proof-66.jpg", "🏀 Lakers – Hawks (NBA, victoire Lakers 1er quart-temps)", "7.02", True, "2 457 000 F"),
 ("vip-proof-67.jpg", "⚽ Combiné (4 matchs) Real Sociedad II – Sporting Gijón…", "9.367", True, "2 341 816 F"),
 ("vip-proof-68.jpg", "🏀 Lakers – Hawks (NBA, double chance 1X 1er quart-temps)", "4.45", True, "2 225 000 F"),
 ("vip-proof-69.jpg", "🏀 Combiné NBA (3 matchs) Hawks – Lakers, Mavericks – Pacers…", "6.222", False, "2 177 990 F"),
 ("vip-proof-70.jpg", "⚽ Anaitasuna – Deportivo Alavés (Coupe du Roi, les deux équipes marquent 1re mi-temps)", "10", True, "2 000 000 F"),
 ("vip-proof-71.jpg", "⚽ VVV-Venlo – Eindhoven (Eerste Divisie, Eindhoven +0,5 but 1re mi-temps)", "3.264", True, "1 632 000 F"),
 ("vip-proof-72.jpg", "⚽ Navalcarnero – Real Betis (Coupe du Roi, Navalcarnero +1,5 but)", "7.44", True, "1 361 520 F"),
 ("vip-proof-49.jpg", "⚽ Fenerbahçe – Liverpool (victoire Fenerbahçe)", "31", False, "4 650 000 F"),
 ("vip-proof-50.jpg", "⚽ Fenerbahçe – Liverpool (victoire Fenerbahçe)", "7.5", False, "3 750 000 F"),
 ("vip-proof-51.jpg", "⚽ Combiné Ligue des champions (4 matchs) RB Leipzig – Manchester City, PSV – Club Bruges…", "10.317", False, "3 611 287 F"),
 ("vip-proof-53.jpg", "⚽ Cardiff – West Ham (Double chance 2X, Championship)", "6.3", False, "1 890 000 F"),
 ("vip-proof-44.jpg", "⚽ Combiné Championship (2 matchs) Blackburn – Stoke, Charlton – Bolton (1ère mi-temps)", "11.833", True, "5 916 900 F"),
 ("vip-proof-45.jpg", "⚽ Combiné Ligue des champions (3 matchs) Galatasaray – Stuttgart, Shakhtar – Sporting, Atlético – Bayern", "11.014", False, "3 855 155 F"),
 ("vip-proof-46.jpg", "⚽ Blackburn – Stoke City (Championship, Stoke 1ère mi-temps)", "6.87", True, "3 435 000 F"),
 ("vip-proof-47.jpg", "⚽ Combiné Ligue des champions (3 matchs) Atlético – Bayern, Villarreal – PSG, Galatasaray – Stuttgart", "9.168", False, "2 292 217 F"),
 ("vip-proof-48.jpg", "⚽ QPR – Burnley (Championship, Burnley 1ère mi-temps)", "4.33", True, "2 165 000 F"),
 ("vip-proof-41.jpg", "⚽ Barcelone – Real Madrid (Clásico, victoire du Real)", "4.06", False, "8 120 000 F"),
 ("vip-proof-42.jpg", "⚽ Torino – Como (Serie A, victoire de Como)", "18", False, "8 100 000 F"),
 ("vip-proof-43.jpg", "⚽ Barcelone – Real Madrid (Clásico, victoire du Real)", "7.1", False, "3 550 000 F"),
 ("vip-proof-35.jpg", "⚽ Fribourg – Wolfsbourg (Coupe d'Allemagne, Wolfsbourg 1re mi-temps)", "8.56", False, "4 280 000 F"),
 ("vip-proof-36.jpg", "⚽ St. Louis City – Portland Timbers (MLS, Portland marque en 1re mi-temps)", "8.4", True, "4 200 000 F"),
 ("vip-proof-37.jpg", "⚽ St. Louis City – Portland Timbers (MLS, Portland 1re mi-temps)", "8", True, "4 000 000 F"),
 ("vip-proof-38.jpg", "⚽ Fribourg – Wolfsbourg (Coupe d'Allemagne, Wolfsbourg 1re mi-temps)", "6.55", False, "3 275 000 F"),
 ("vip-proof-39.jpg", "⚽ Toronto – D.C. United (MLS, D.C. United 1re mi-temps)", "4.51", True, "2 255 000 F"),
 ("vip-proof-40.jpg", "⚽ St. Louis City – Portland Timbers (MLS, Portland 1re mi-temps)", "4.03", True, "2 015 000 F"),
 ("vip-proof-32.jpg", "⚽ Daejeon Hana Citizen – Gwangju (K League 1)", "6.6", False, "4 917 000 F"),
 ("vip-proof-33.jpg", "⚽ Austin – Whitecaps de Vancouver (MLS, Austin 1re mi-temps)", "5.83", False, "3 253 350 F"),
 ("vip-proof-34.jpg", "⚽ Combiné (3 matchs) Machida Zelvia – Avispa Fukuoka…", "8.47", False, "1 313 600 F"),
 ("vip-proof-26.jpg", "⚽ Stade Rennais – OFI Crète (Ligue Europa, OFI 1re mi-temps)", "11", False, "3 850 000 F"),
 ("vip-proof-27.jpg", "⚽ Torreense – Sunderland (Ligue Europa, Torreense 1re mi-temps)", "12.9", False, "3 225 000 F"),
 ("vip-proof-28.jpg", "⚽ Tampines Rovers – Machida Zelvia (Ligue des champions AFC 2)", "10.7", False, "2 675 000 F"),
 ("vip-proof-29.jpg", "⚽ Rubin Kazan – Orenbourg (Coupe de Russie, Orenbourg 1re mi-temps)", "5.03", False, "2 515 000 F"),
 ("vip-proof-30.jpg", "⚽ BG Pathum – Adelaide United (Ligue des champions AFC 2)", "4.53", False, "2 265 000 F"),
 ("vip-proof-31.jpg", "⚽ Torreense – Sunderland (Torreense +0,5 but 1re mi-temps)", "7.7", False, "1 925 000 F"),
 ("vip-proof-23.jpg", "🎾 Sabalenka – Ann Li (WTA Wuhan, en direct)", "6.02", True, "3 010 000 F"),
 ("vip-proof-24.jpg", "🎾 Sabalenka – Ann Li (2e set Ann Li, en direct)", "4.67", True, "2 335 000 F"),
 ("vip-proof-25.jpg", "🎾 Sabalenka – Ann Li (jeu du 3e set, en direct)", "3.62", True, "1 267 000 F"),
 ("vip-proof-21.jpg", "⚽ Combiné Championship : Wolves – Bolton · Burnley – Charlton", "5.63", False, "2 816 700 F"),
 ("vip-proof-20.jpg", "⚽ Wolves – Bolton (Bolton +1.5 buts)", "5.25", False, "2 625 000 F"),
 ("vip-proof-22.jpg", "⚽ Viking – Bayern Munich (Viking +2.5 buts)", "4.72", False, "2 360 000 F"),
 ("vip-proof-19.jpg", "⚽ Combiné Ligue des champions : Lens – Sporting · Atlético – Man Utd · Galatasaray – Barça", "8.92", False, "2 230 449 F"),
 ("vip-proof-18.jpg", "⚽ Combiné Ligue des champions (4 matchs) : Lens – Sporting · Villarreal – Naples · Leipzig – PSV · Viking – Bayern", "7.76", False, "1 940 694 F"),
 ("vip-proof-11.jpg", "⚽ Charlotte – Dallas", "24", False, "6 000 000 F"),
 ("vip-proof-12.jpg", "⚽ Combiné (4 matchs) Feyenoord – AZ…", "11.69", False, "2 924 228 F"),
 ("vip-proof-13.jpg", "🏒 Colorado Avalanche – Toronto Maple Leafs", "8.1", False, "2 835 000 F"),
 ("vip-proof-14.jpg", "⚽ Charlotte – Dallas (Total Charlotte +2.5)", "7.9", False, "2 765 000 F"),
 ("vip-proof-15.jpg", "🏒 Buffalo Sabres – Utah Mammoth", "4.36", True, "2 180 000 F"),
 ("vip-proof-16.jpg", "⚽ Combiné MLS (2 matchs)", "4.16", False, "2 080 000 F"),
 ("vip-proof-17.jpg", "🏒 Colorado – Toronto (1ère période)", "8.1", True, "1 215 000 F"),
 ("vip-proof-07.jpg", "🏒 Dynamo Moscou – Shanghai Dragons", "6.5", False, "6 500 000 F"),
 ("vip-proof-08.jpg", "🏀 U-BT Cluj-Napoca – Reyer Venise", "4.58", False, "4 580 000 F"),
 ("vip-proof-09.jpg", "🏒 Dynamo Moscou – Shanghai Dragons", "8", False, "2 800 000 F"),
 ("vip-proof-10.jpg", "🏒 Combiné KHL (4 matchs)", "10.25", False, "2 564 461 F"),
 ("vip-proof-01.jpg", "⚽ Kazakhstan – Moldavie", "11", True, "2 750 000 F"),
 ("vip-proof-03.jpg", "🏀 Virtus – Maxima Roma", "10.5", False, ""),
 ("vip-proof-04.jpg", "⚽ Almería – Burgos", "8.2", True, ""),
 ("vip-proof-05.jpg", "⚽ Cap-Vert – Rwanda", "7.8", False, ""),
 ("vip-proof-06.jpg", "🏒 Sotchi – Salavat Oufa", "5", False, ""),
]   # prix VIP pour le paiement Mobile Money (a modifier si besoin)
# (operateur, numero affiche, numero a copier, beneficiaire, couleur, logo texte)
MOMO = [
 ("Orange Money", "+237 6 93 56 64 90", "693566490", "FOKAM JEAN MARC", "#ff7900", "OM"),
 ("MTN Mobile Money", "+237 6 79 06 79 38", "679067938", "FOKAM JEAN MARC", "#ffcc00", "MTN"),
 ("Wave", "01 50 18 29 51", "0150182951", "ADADE JEANNE", "#1dc8f2", "W"),
]
# (nom, reseau, adresse, qr, stable, recommande)
CRYPTOS = [
 ("USDT","TRC20 (Tron)","TKqo7hSJK6FfMPfVoeLjXDW7R4FhwsVVcM","vip-usdt-qr.png",True,True),
 ("USDC","Ethereum (ERC20)","0x264cd543f33fc17c9b70a5b8cd64f692b3a002c1","vip-evm-qr.png",True,False),
 ("BTC","Bitcoin","1NThXyzY1ZYCFAoEwwL9Z2PXSojVzMQiio","vip-btc-qr.png",False,False),
 ("ETH","Ethereum (ERC20)","0x264cd543f33fc17c9b70a5b8cd64f692b3a002c1","vip-evm-qr.png",False,False),
 ("BNB","BNB Smart Chain (BEP20)","0x264cd543f33fc17c9b70a5b8cd64f692b3a002c1","vip-evm-qr.png",False,False),
]
VIP_L = {
 "fr": {"proofs_period":'Du 4 au 14 novembre 2026 : 19 nouveaux tickets gagnants, dont un combiné NBA à la cote 25 (4 455 385 F) et un simple à 6 190 000 F, soit plus de 60,6 millions F encaissés. Et depuis le 29 septembre : 70 grosses cotes gagnées, dont 29 en live.',"modes_title":'4 façons de jouer avec le VIP',"modes":[('🎯', 'Côte de 2 VIP', 'Tous les jours', 'Un coupon court pour doubler ta mise, avec mon analyse.', 'Risque modéré'), ('🚀', 'Grosses cotes', 'Plusieurs fois par semaine', "Mes combinés à grosse cote : c'est ce que ma communauté adore. On vise gros avec une petite mise.", 'Risque élevé'), ('⚡', 'Live', 'Pendant les matchs', "Je repère les bons moments en direct et je t'envoie le pari au bon moment.", 'Selon le match'), ('🛡️', 'Haute confiance', "Quand l'occasion se présente", 'Mes sélections les plus solides, pour les jours où tu veux jouer plus prudent.', 'Risque plus faible')],"proofs":'Mes grosses cotes passées',"proofs_sub":'Quelques tickets gagnants partagés avec la communauté. Les gains passés ne garantissent pas les gains futurs.',"momo_title":'Payer par Mobile Money (Orange Money, MTN, Wave)',"momo_sub":"Envoie le montant de ta formule ({xaf}) sur l'un de ces numéros :","momo_name":'Bénéficiaire',"momo_amount":'Montant',"momo_copy":'Copier le numéro',"momo_tip":'Avant de valider, vérifie que le nom affiché correspond au bénéficiaire indiqué : FOKAM JEAN MARC pour Orange Money et MTN, ADADE JEANNE pour Wave.',"crypto_title":'Ou payer en crypto (tous pays)',"title":"VIP Cousin Marc : mes meilleurs coupons en avant-première (25 000 FCFA/mois)",
  "desc":"Le VIP Cousin Marc : coupons exclusifs chaque jour, analyses complètes et canal privé. 25 000 FCFA par mois, 65 000 FCFA les 3 mois ou 240 000 FCFA l'année. Paiement Mobile Money (Orange, MTN, Wave) ou crypto.",
  "eyebrow":"Accès VIP · 25 000 FCFA / mois",
  "h1":"Mes meilleurs coupons, <em>avant tout le monde.</em>",
  "sub":"Sur les canaux gratuits, tu vois une partie de mon travail. Dans le VIP, tu reçois tout : les coupons exclusifs, mes analyses complètes et un accès direct à moi.",
  "cta":"Rejoindre le VIP · 25 000 FCFA", "cta2":"Ce que tu reçois",
  "perday":"<b>25 000 FCFA le mois</b>, ou <b>240 000 FCFA l'année</b> : moins de <b>700 FCFA par jour</b>",
  "trust":[("100K+","personnes suivent Cousin Marc"),("3","formules au choix"),("0","renouvellement automatique")],
  "cmp_title":"Gratuit ou VIP : la différence", "cmp_free":"Gratuit", "cmp_vip":"VIP",
  "cmp_rows":[('Coupon du jour gratuit (côte de 2)', '✓', '✓'), ('Côte de 2 VIP tous les jours', '—', '✓'), ('Grosses cotes (combinés)', '—', '✓'), ('Pronostics en live', '—', '✓'), ('Sélections haute confiance', '—', '✓'), ('Analyse complète de chaque sélection', 'Résumé', '✓'), ('Canal privé + questions directes', '—', '✓')],
  "how_title":"Comment ça se passe dans le VIP",
  "how":[("📲","Les coupons arrivent dans le canal privé","Chaque jour de match, je publie mes sélections VIP dans le canal Telegram réservé aux membres, avant les matchs."),
         ("🧠","Chaque choix est expliqué","Tu sais pourquoi je joue ce match, quelle cote viser et combien de risque il y a. Tu apprends à parier mieux, pas juste à copier."),
         ("💬","Tu peux me poser tes questions","Un doute sur un ticket, une cote qui a bougé ? Tu m'écris directement dans le canal privé.")],
  "price_title":"Choisis ta formule", "price_label":"Inclus dans toutes les formules", "per_month":"/ mois", "plan_cta":"Choisir", "per_day":"/ jour", "plans":{"m1":("1 mois",""),"m3":("3 mois","Économise 10 000 FCFA"),"y1":("1 an","Économise 60 000 FCFA")}, "best":"Meilleure offre",
  "price_list":['Côte de 2 VIP tous les jours', 'Grosses cotes pour viser gros (petite mise)', 'Pronostics en live pendant les matchs', 'Sélections haute confiance', 'Analyses complètes + canal privé', "Paiement unique : pas d'abonnement caché"],
  "price_cta":"Payer maintenant ↓",
  "pay_title":"Payer en 2 minutes", "choose":"Choisis ta crypto et envoie le montant de ta formule (45 $, 108 $ ou 400 $) :",
  "steps":["Choisis ta formule et envoie le montant par Orange Money, MTN ou Wave (en FCFA), ou en crypto (en $).","Fais une capture d'écran de ton paiement.","Envoie-moi la capture sur Telegram en précisant ta formule : je vérifie et je t'ajoute au canal VIP."],
  "copy":"Copier l'adresse","copied":"✓ Copiée","reco":"Recommandé · stable",
  "vol_note":"Cours variable : envoie l'équivalent en $ de ta formule.",
  "warn_net":"Envoie UNIQUEMENT via le réseau","warn_lost":"Un autre réseau = fonds perdus.",
  "tg_btn":"✈ J'ai payé : j'envoie ma preuve",
  "after":"Je vérifie chaque paiement moi-même avant de t'ajouter au canal VIP.",
  "faq_title":"Questions fréquentes",
  "faq":[("Comment je reçois mon accès ?","Après ton paiement, envoie la capture d'écran sur Telegram avec le bouton ci-dessus. Dès que j'ai vérifié le paiement, je t'ajoute au canal VIP privé."),
         ("Je n'ai jamais acheté de crypto, je fais comment ?","Le plus simple est l'USDT sur le réseau TRC20. Tu peux en acheter avec Mobile Money sur une plateforme d'échange (par exemple en P2P), puis l'envoyer à l'adresse USDT indiquée. Si tu bloques, écris-moi sur Telegram avant de payer."),
         ("L'abonnement se renouvelle tout seul ?","Non. Tu paies une seule fois pour la durée choisie (1, 3 ou 12 mois). Rien n'est prélevé ensuite : à la fin, tu choisis de continuer ou non."),
         ("Les gains sont-ils garantis ?","Non, et personne d'honnête ne peut te le promettre. Je partage mes meilleures analyses et je t'explique chaque choix, mais le pari reste un risque. Mise toujours raisonnablement.")],
  "final_title":"Prêt à passer au niveau supérieur ?", "final_sub":"Rejoins le canal privé et reçois mes coupons VIP dès demain.",
  "disc":"18+ · Les paris comportent des risques : aucun gain n'est garanti. Ne mise que ce que tu peux te permettre de perdre."},
 "en": {"proofs_period":'From 4 to 14 November 2026: 19 new winning tickets, including an NBA accumulator at odds of 25 (4,455,385 F) and a single bet worth 6,190,000 F, over 60.6 million F cashed out. And since 29 September: 70 big odds won, 29 of them live.',"modes_title":'4 ways to play with the VIP',"modes":[('🎯', 'VIP odds of 2', 'Every day', 'A short coupon to double your stake, with my analysis.', 'Moderate risk'), ('🚀', 'Big odds', 'Several times a week', 'My big-odds accumulators: what my community loves most. Aim high with a small stake.', 'High risk'), ('⚡', 'Live', 'During matches', 'I spot the right moments live and send you the bet at the right time.', 'Depends on the match'), ('🛡️', 'High confidence', 'When the chance comes', 'My most solid picks, for the days you want to play it safer.', 'Lower risk')],"proofs":'My past big odds',"proofs_sub":"A few winning tickets shared with the community. Past wins don't guarantee future wins.","momo_title":'Pay with Mobile Money (Orange Money, MTN, Wave)',"momo_sub":'Send your plan amount ({xaf}) to one of these numbers:',"momo_name":'Recipient',"momo_amount":'Amount',"momo_copy":'Copy number',"momo_tip":'Before confirming, check that the name shown matches the recipient: FOKAM JEAN MARC for Orange Money and MTN, ADADE JEANNE for Wave.',"crypto_title":'Or pay with crypto (all countries)',"title":"Cousin Marc VIP: my best coupons, before everyone else (25,000 FCFA/month)",
  "desc":"Cousin Marc VIP: exclusive coupons every day, full analysis and a private channel. 25,000 FCFA a month, 65,000 FCFA for 3 months or 240,000 FCFA a year. Mobile Money (Orange, MTN, Wave) or crypto payment.",
  "eyebrow":"VIP access · 25,000 FCFA / month",
  "h1":"My best coupons, <em>before everyone else.</em>",
  "sub":"On the free channels you see part of my work. In the VIP you get everything: exclusive coupons, my full analysis and direct access to me.",
  "cta":"Join the VIP · 25,000 FCFA", "cta2":"What you get",
  "perday":"<b>25,000 FCFA a month</b>, or <b>240,000 FCFA a year</b>: less than <b>700 FCFA a day</b>",
  "trust":[("100K+","people follow Cousin Marc"),("3","plans to choose from"),("0","automatic renewal")],
  "cmp_title":"Free vs VIP: the difference", "cmp_free":"Free", "cmp_vip":"VIP",
  "cmp_rows":[('Free daily coupon (odds of 2)', '✓', '✓'), ('VIP odds of 2 every day', '—', '✓'), ('Big odds (accumulators)', '—', '✓'), ('Live tips', '—', '✓'), ('High-confidence picks', '—', '✓'), ('Full analysis of each pick', 'Summary', '✓'), ('Private channel + direct questions', '—', '✓')],
  "how_title":"How the VIP works",
  "how":[("📲","Coupons land in the private channel","On every match day I post my VIP picks in the members-only Telegram channel, before kick-off."),
         ("🧠","Every pick is explained","You know why I play a match, which odds to target and how much risk there is. You learn to bet better, not just copy."),
         ("💬","You can ask me questions","Unsure about a ticket or the odds moved? Message me directly in the private channel.")],
  "price_title":"Choose your plan", "price_label":"Included in every plan", "per_month":"/ month", "plan_cta":"Choose", "per_day":"/ day", "plans":{"m1":("1 month",""),"m3":("3 months","Save 10,000 FCFA"),"y1":("1 year","Save 60,000 FCFA")}, "best":"Best value",
  "price_list":['VIP odds of 2 every day', 'Big odds to aim high (small stake)', 'Live tips during matches', 'High-confidence picks', 'Full analysis + private channel', 'One-time payment: no hidden subscription'],
  "price_cta":"Pay now ↓",
  "pay_title":"Pay in 2 minutes", "choose":"Choose your crypto and send your plan amount (45 $, 108 $ or 400 $):",
  "steps":["Choose your plan and send the amount via Orange Money, MTN or Wave (in FCFA), or in crypto (in $).","Take a screenshot of your payment.","Send me the screenshot on Telegram with your plan: I check it and add you to the VIP channel."],
  "copy":"Copy address","copied":"✓ Copied","reco":"Recommended · stable",
  "vol_note":"Variable rate: send the $ equivalent of your plan.",
  "warn_net":"Send ONLY via the network","warn_lost":"Any other network = lost funds.",
  "tg_btn":"✈ I've paid: send my proof",
  "after":"I check every payment myself before adding you to the VIP channel.",
  "faq_title":"FAQ",
  "faq":[("How do I get access?","After paying, send the screenshot on Telegram using the button above. As soon as I've checked the payment, I add you to the private VIP channel."),
         ("I've never bought crypto, what do I do?","The easiest is USDT on the TRC20 network. You can buy it with Mobile Money on an exchange (for example via P2P), then send it to the USDT address shown. If you get stuck, message me on Telegram before paying."),
         ("Does it renew automatically?","No. You pay once for the period you choose (1, 3 or 12 months). Nothing is charged afterwards: at the end, you decide whether to continue."),
         ("Are wins guaranteed?","No, and nobody honest can promise that. I share my best analysis and explain every pick, but betting is always a risk. Always stake responsibly.")],
  "final_title":"Ready to level up?", "final_sub":"Join the private channel and get my VIP coupons from tomorrow.",
  "disc":"18+ · Betting involves risk: no win is guaranteed. Only stake what you can afford to lose."},
 "es": {"proofs_period":'Del 4 al 14 de noviembre de 2026: 19 nuevos tickets ganadores, entre ellos una combinada de NBA a cuota 25 (4 455 385 F) y una simple de 6 190 000 F, más de 60,6 millones F cobrados. Y desde el 29 de septiembre: 70 cuotas altas ganadas, 29 de ellas en vivo.',"modes_title":'4 formas de jugar con el VIP',"modes":[('🎯', 'Cuota de 2 VIP', 'Todos los días', 'Un cupón corto para duplicar tu apuesta, con mi análisis.', 'Riesgo moderado'), ('🚀', 'Cuotas altas', 'Varias veces por semana', 'Mis combinadas de cuota alta: lo que más gusta a mi comunidad. Apunta alto con poca apuesta.', 'Riesgo alto'), ('⚡', 'En vivo', 'Durante los partidos', 'Detecto los buenos momentos en directo y te envío la apuesta a tiempo.', 'Según el partido'), ('🛡️', 'Alta confianza', 'Cuando surge la ocasión', 'Mis selecciones más sólidas, para los días en que quieres jugar más prudente.', 'Riesgo menor')],"proofs":'Mis cuotas altas pasadas',"proofs_sub":'Algunos tickets ganadores compartidos con la comunidad. Las ganancias pasadas no garantizan las futuras.',"momo_title":'Pagar con Mobile Money (Orange Money, MTN, Wave)',"momo_sub":'Envía el importe de tu plan ({xaf}) a uno de estos números:',"momo_name":'Beneficiario',"momo_amount":'Importe',"momo_copy":'Copiar número',"momo_tip":'Antes de confirmar, comprueba que el nombre coincide con el beneficiario: FOKAM JEAN MARC para Orange Money y MTN, ADADE JEANNE para Wave.',"crypto_title":'O pagar en cripto (todos los países)',"title":"VIP Cousin Marc: mis mejores cupones, antes que nadie (25 000 FCFA/mes)",
  "desc":"VIP Cousin Marc: cupones exclusivos cada día, análisis completos y canal privado. 25 000 FCFA al mes, 65 000 FCFA por 3 meses o 240 000 FCFA al año. Pago por Mobile Money (Orange, MTN, Wave) o cripto.",
  "eyebrow":"Acceso VIP · 25 000 FCFA / mes",
  "h1":"Mis mejores cupones, <em>antes que nadie.</em>",
  "sub":"En los canales gratuitos ves una parte de mi trabajo. En el VIP lo recibes todo: cupones exclusivos, mis análisis completos y acceso directo a mí.",
  "cta":"Unirme al VIP · 25 000 FCFA", "cta2":"Qué recibes",
  "perday":"<b>25 000 FCFA al mes</b>, o <b>240 000 FCFA al año</b>: menos de <b>700 FCFA al día</b>",
  "trust":[("100K+","personas siguen a Cousin Marc"),("3","planes a elegir"),("0","renovación automática")],
  "cmp_title":"Gratis o VIP: la diferencia", "cmp_free":"Gratis", "cmp_vip":"VIP",
  "cmp_rows":[('Cupón diario gratis (cuota de 2)', '✓', '✓'), ('Cuota de 2 VIP todos los días', '—', '✓'), ('Cuotas altas (combinadas)', '—', '✓'), ('Pronósticos en vivo', '—', '✓'), ('Selecciones de alta confianza', '—', '✓'), ('Análisis completo de cada selección', 'Resumen', '✓'), ('Canal privado + preguntas directas', '—', '✓')],
  "how_title":"Cómo funciona el VIP",
  "how":[("📲","Los cupones llegan al canal privado","Cada día de partido publico mis selecciones VIP en el canal de Telegram exclusivo para miembros, antes de los partidos."),
         ("🧠","Cada elección está explicada","Sabes por qué juego ese partido, qué cuota buscar y cuánto riesgo hay. Aprendes a apostar mejor, no solo a copiar."),
         ("💬","Puedes hacerme preguntas","¿Dudas con un ticket o la cuota cambió? Escríbeme directamente en el canal privado.")],
  "price_title":"Elige tu plan", "price_label":"Incluido en todos los planes", "per_month":"/ mes", "plan_cta":"Elegir", "per_day":"/ día", "plans":{"m1":("1 mes",""),"m3":("3 meses","Ahorra 10 000 FCFA"),"y1":("1 año","Ahorra 60 000 FCFA")}, "best":"Mejor oferta",
  "price_list":['Cuota de 2 VIP todos los días', 'Cuotas altas para apuntar alto (apuesta pequeña)', 'Pronósticos en vivo durante los partidos', 'Selecciones de alta confianza', 'Análisis completos + canal privado', 'Pago único: sin suscripción oculta'],
  "price_cta":"Pagar ahora ↓",
  "pay_title":"Paga en 2 minutos", "choose":"Elige tu cripto y envía el importe de tu plan (45 $, 108 $ o 400 $):",
  "steps":["Elige tu plan y envía el importe por Orange Money, MTN o Wave (en FCFA), o en cripto (en $).","Haz una captura de pantalla de tu pago.","Envíame la captura por Telegram indicando tu plan: la verifico y te añado al canal VIP."],
  "copy":"Copiar dirección","copied":"✓ Copiada","reco":"Recomendado · estable",
  "vol_note":"Cotización variable: envía el equivalente en $ de tu plan.",
  "warn_net":"Envía SOLO por la red","warn_lost":"Otra red = fondos perdidos.",
  "tg_btn":"✈ Ya pagué: envío mi comprobante",
  "after":"Verifico cada pago personalmente antes de añadirte al canal VIP.",
  "faq_title":"Preguntas frecuentes",
  "faq":[("¿Cómo recibo mi acceso?","Después de pagar, envía la captura por Telegram con el botón de arriba. En cuanto verifico el pago, te añado al canal VIP privado."),
         ("Nunca he comprado cripto, ¿qué hago?","Lo más sencillo es USDT en la red TRC20. Puedes comprarlo con Mobile Money en una plataforma de intercambio (por ejemplo en P2P) y enviarlo a la dirección USDT indicada. Si te bloqueas, escríbeme por Telegram antes de pagar."),
         ("¿Se renueva automáticamente?","No. Pagas una sola vez por el periodo elegido (1, 3 o 12 meses). No se cobra nada después: al final decides si continúas."),
         ("¿Las ganancias están garantizadas?","No, y nadie honesto puede prometerlo. Comparto mis mejores análisis y explico cada elección, pero apostar siempre es un riesgo. Apuesta con responsabilidad.")],
  "final_title":"¿Listo para subir de nivel?", "final_sub":"Únete al canal privado y recibe mis cupones VIP desde mañana.",
  "disc":"18+ · Las apuestas conllevan riesgo: ninguna ganancia está garantizada. Apuesta solo lo que puedas permitirte perder."},
 "ar": {"proofs_period":'من 4 إلى 14 نوفمبر 2026: 19 تذكرة رابحة جديدة، منها رهان مركب في NBA بنسبة 25 (4 455 385 F) ورهان بسيط بقيمة 6 190 000 F، أي أكثر من 60.6 مليون F من الأرباح. ومنذ 29 سبتمبر: 70 نسبة كبيرة رابحة، منها 29 مباشرة.',"modes_title":'4 طرق للعب مع VIP',"modes":[('🎯', 'رهان بضعف 2 VIP', 'يوميًا', 'قسيمة قصيرة لمضاعفة رهانك مع تحليلي.', 'مخاطرة متوسطة'), ('🚀', 'نسب كبيرة', 'عدة مرات أسبوعيًا', 'رهاناتي المركبة ذات النسب الكبيرة: ما يحبه مجتمعي أكثر. استهدف ربحًا كبيرًا برهان صغير.', 'مخاطرة عالية'), ('⚡', 'مباشر (لايف)', 'أثناء المباريات', 'ألتقط اللحظات المناسبة مباشرة وأرسل لك الرهان في الوقت المناسب.', 'حسب المباراة'), ('🛡️', 'ثقة عالية', 'عند توفر الفرصة', 'أكثر اختياراتي ثباتًا، للأيام التي تريد فيها اللعب بحذر أكبر.', 'مخاطرة أقل')],"proofs":'نسبي الكبيرة السابقة',"proofs_sub":'بعض التذاكر الرابحة التي شاركتها مع المجتمع. الأرباح السابقة لا تضمن الأرباح المستقبلية.',"momo_title":'الدفع عبر Mobile Money (Orange Money وMTN وWave)',"momo_sub":'أرسل مبلغ خطتك ({xaf}) إلى أحد هذه الأرقام:',"momo_name":'المستفيد',"momo_amount":'المبلغ',"momo_copy":'نسخ الرقم',"momo_tip":'قبل التأكيد، تحقق من أن الاسم يطابق المستفيد: FOKAM JEAN MARC لـ Orange Money وMTN، وADADE JEANNE لـ Wave.',"crypto_title":'أو الدفع بالعملات الرقمية (كل الدول)',"title":"VIP Cousin Marc: أفضل قسائمي قبل الجميع (25 000 فرنك شهريًا)",
  "desc":"VIP Cousin Marc: قسائم حصرية يوميًا وتحليلات كاملة وقناة خاصة. 25 000 فرنك شهريًا، 65 000 فرنك لـ 3 أشهر أو 240 000 فرنك للسنة. الدفع عبر Mobile Money (Orange وMTN وWave) أو بالعملات الرقمية.",
  "eyebrow":"اشتراك VIP · 25 000 فرنك شهريًا",
  "h1":"أفضل قسائمي، <em>قبل الجميع.</em>",
  "sub":"في القنوات المجانية ترى جزءًا من عملي. في VIP تحصل على كل شيء: القسائم الحصرية وتحليلاتي الكاملة وتواصل مباشر معي.",
  "cta":"انضم إلى VIP · 25 000 فرنك", "cta2":"ماذا تحصل عليه",
  "perday":"<b>25 000 فرنك شهريًا</b>، أو <b>240 000 فرنك للسنة</b>: أقل من <b>700 فرنك في اليوم</b>",
  "trust":[("100K+","شخص يتابعون Cousin Marc"),("3","خطط للاختيار"),("0","تجديد تلقائي")],
  "cmp_title":"مجاني أم VIP: الفرق", "cmp_free":"مجاني", "cmp_vip":"VIP",
  "cmp_rows":[('قسيمة يومية مجانية (رهان بضعف 2)', '✓', '✓'), ('رهان بضعف 2 VIP يوميًا', '—', '✓'), ('نسب كبيرة (رهانات مركبة)', '—', '✓'), ('توقعات مباشرة (لايف)', '—', '✓'), ('اختيارات عالية الثقة', '—', '✓'), ('تحليل كامل لكل اختيار', 'ملخص', '✓'), ('قناة خاصة + أسئلة مباشرة', '—', '✓')],
  "how_title":"كيف يعمل VIP",
  "how":[("📲","القسائم تصل إلى القناة الخاصة","في كل يوم مباريات أنشر اختياراتي VIP في قناة تيليغرام المخصصة للأعضاء قبل المباريات."),
         ("🧠","كل اختيار مشروح","تعرف لماذا أختار المباراة وما الاحتمال المستهدف وحجم المخاطرة. تتعلم المراهنة بشكل أفضل، لا مجرد النسخ."),
         ("💬","يمكنك طرح أسئلتك","لديك شك في تذكرة أو تغيرت النسبة؟ راسلني مباشرة في القناة الخاصة.")],
  "price_title":"اختر خطتك", "price_label":"مشمول في كل الخطط", "per_month":"/ شهر", "plan_cta":"اختيار", "per_day":"/ يوم", "plans":{"m1":("شهر واحد",""),"m3":("3 أشهر","وفّر 10 000 فرنك"),"y1":("سنة","وفّر 60 000 فرنك")}, "best":"أفضل عرض",
  "price_list":['رهان بضعف 2 VIP يوميًا', 'نسب كبيرة لأرباح أكبر (رهان صغير)', 'توقعات مباشرة أثناء المباريات', 'اختيارات عالية الثقة', 'تحليلات كاملة + قناة خاصة', 'دفعة واحدة: بدون اشتراك مخفي'],
  "price_cta":"ادفع الآن ↓",
  "pay_title":"ادفع في دقيقتين", "choose":"اختر عملتك وأرسل مبلغ خطتك (45 $ أو 108 $ أو 400 $):",
  "steps":["اختر خطتك وأرسل المبلغ عبر Orange Money أو MTN أو Wave (بالفرنك) أو بالعملات الرقمية (بالدولار).","التقط لقطة شاشة لعملية الدفع.","أرسل لي اللقطة عبر تيليغرام مع ذكر خطتك: أتحقق منها وأضيفك إلى قناة VIP."],
  "copy":"نسخ العنوان","copied":"✓ تم النسخ","reco":"موصى به · مستقر",
  "vol_note":"السعر متغير: أرسل ما يعادل خطتك بالدولار.",
  "warn_net":"أرسل فقط عبر شبكة","warn_lost":"أي شبكة أخرى = ضياع الأموال.",
  "tg_btn":"✈ دفعت: أرسل الإثبات",
  "after":"أتحقق من كل دفعة بنفسي قبل إضافتك إلى قناة VIP.",
  "faq_title":"أسئلة شائعة",
  "faq":[("كيف أحصل على الوصول؟","بعد الدفع، أرسل لقطة الشاشة عبر تيليغرام بالزر أعلاه. بمجرد التحقق من الدفع، أضيفك إلى قناة VIP الخاصة."),
         ("لم أشترِ عملات رقمية من قبل، ماذا أفعل؟","الأسهل هو USDT على شبكة TRC20. يمكنك شراؤه عبر Mobile Money على منصة تداول (مثلًا عبر P2P) ثم إرساله إلى عنوان USDT المعروض. إذا واجهت مشكلة، راسلني على تيليغرام قبل الدفع."),
         ("هل يتجدد الاشتراك تلقائيًا؟","لا. تدفع مرة واحدة للمدة التي تختارها (شهر أو 3 أو 12 شهرًا). لا يُقتطع أي شيء بعد ذلك: في النهاية تقرر المتابعة أو لا."),
         ("هل الأرباح مضمونة؟","لا، ولا يمكن لأي شخص صادق أن يعدك بذلك. أشارك أفضل تحليلاتي وأشرح كل اختيار، لكن المراهنة تبقى مخاطرة. راهن دائمًا بمسؤولية.")],
  "final_title":"جاهز للمستوى التالي؟", "final_sub":"انضم إلى القناة الخاصة واحصل على قسائم VIP بدءًا من الغد.",
  "disc":"+18 · المراهنات تنطوي على مخاطر: لا يوجد ربح مضمون. راهن فقط بما يمكنك تحمّل خسارته."},
}
def vip_page(lang):
    L=VIP_L[lang]; slug=VIP_SLUG[lang]; canonical=f"{BASE}/{slug}"
    navmap={"fr":nav_fr(en=VIP_SLUG["en"],es=VIP_SLUG["es"],ar=VIP_SLUG["ar"]),
            "en":nav_en(fr=VIP_SLUG["fr"],es=VIP_SLUG["es"],ar=VIP_SLUG["ar"]),
            "es":nav_es(fr=VIP_SLUG["fr"],en=VIP_SLUG["en"],ar=VIP_SLUG["ar"]),
            "ar":nav_ar(fr=VIP_SLUG["fr"],en=VIP_SLUG["en"],es=VIP_SLUG["es"])}
    footmap={"fr":footer_html,"en":footer_html_en,"es":footer_html_es,"ar":footer_html_ar}
    alternates=(f"{BASE}/{VIP_SLUG['fr']}",f"{BASE}/{VIP_SLUG['en']}",f"{BASE}/{VIP_SLUG['es']}",f"{BASE}/{VIP_SLUG['ar']}")
    trust="".join(f'<div><b>{v}</b>{t}</div>' for v,t in L["trust"])
    rows="".join(f'<tr><td>{a}</td><td class="{"no" if f=="—" else ""}">{f}</td><td class="yes">{v}</td></tr>' for a,f,v in L["cmp_rows"])
    modes="".join(f'<div class="vmode"><div class="vmode-h"><span class="fi">{i}</span><div><b>{t}</b><small>{f}</small></div></div><p>{d}</p><span class="vrisk">{r}</span></div>' for i,t,f,d,r in L["modes"])
    proofs=""
    if VIP_PROOFS:
        imgs="".join(
            f'<figure class="vproof-card"><img src="{f}" alt="{m} — @{c} — Cousin Marc" loading="lazy">'
            f'<figcaption><span>{m}</span><b>@{c}</b>{"<em>LIVE</em>" if live else ""}{f"<strong>✅ {paid}</strong>" if paid else ""}</figcaption></figure>'
            for f,m,c,live,paid in VIP_PROOFS)
        proofs=(f'<section id="preuves"><h2>{L["proofs"]}</h2><p class="vproof-period">{L["proofs_period"]}</p>'
                f'<div class="vproofs">{imgs}</div><p class="muted" style="font-size:13px;margin-top:12px">{L["proofs_sub"]}</p></section>' + '<script>(function(){var R="https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/preuves/";var g=document.querySelector(".vproofs");if(!g||!window.fetch)return;fetch(R+"preuves.json",{cache:"no-store"}).then(function(r){return r.json()}).then(function(l){l.filter(function(p){return /^tg-/.test(p.file)}).slice(0,30).reverse().forEach(function(p){var f=document.createElement("figure");f.className="vproof-card";var i=document.createElement("img");i.src=R+p.file;i.loading="lazy";i.alt=(p.titre||"")+" - Cousin Marc";var c=document.createElement("figcaption");var s=document.createElement("span");s.textContent=(p.titre||"").replace(/^[^\w(]+/,"");c.appendChild(s);if(p.cote){var b=document.createElement("b");b.textContent="@"+p.cote;c.appendChild(b)}if(p.gain){var t=document.createElement("strong");t.textContent="✅ "+p.gain;c.appendChild(t)}f.appendChild(i);f.appendChild(c);g.insertBefore(f,g.firstChild)})}).catch(function(){})})();</script>')
    how="".join(f'<div class="vstep"><span class="fi">{i}</span><div><b>{t}</b><p>{d}</p></div></div>' for i,t,d in L["how"])
    plist="".join(f'<li>{x}</li>' for x in L["price_list"])
    plans=""
    for key,usd,xaf,pm,best in VIP_PLANS:
        name,save=L["plans"][key]
        badge='<span class="vbest">⭐ '+L["best"]+'</span>' if best else ''
        save_html='<p class="vp-save">'+(save or '&nbsp;')+'</p>'
        cls=' best' if best else ''
        btn='' if best else ' alt'
        plans+=(f'<div class="vplan{cls}">{badge}'
                f'<p class="vp-name">{name}</p><div class="vp-price">{xaf}</div><p class="vp-xaf">{usd} (crypto)</p>'
                + f'<p class="vp-pm">{pm} {L["per_month"]}</p>' + f'{save_html}'
                f'<a class="cta{btn}" href="#paiement">{L["plan_cta"]}</a></div>')
    steps="".join(f'<li>{x}</li>' for x in L["steps"])
    faq="".join(f'<details{" open" if i==0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i,(q,a) in enumerate(L["faq"]))
    faq_ld=json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in L["faq"]]},ensure_ascii=False)
    momo=""
    for op,disp,raw,holder,col,short in MOMO:
        momo+=(f'<div class="vmomo"><div class="vm-head"><span class="vm-logo" style="background:{col}">{short}</span><b>{op}</b></div>'
               f'<div class="vm-num" translate="no">{disp}</div>'
               f'<div class="vm-row"><span>{L["momo_name"]}</span><b translate="no">{holder}</b></div>'
               f'<div class="vm-row"><span>{L["momo_amount"]}</span><b>{VIP_PRICE_XAF}</b></div>'
               f'<button type="button" class="vcopy" onclick="try{{cmCopy(\'{raw}\');this.textContent=\'{L["copied"]}\';}}catch(e){{}}">{L["momo_copy"]}</button></div>')
    cards=""
    for name,net,addr,qr,stable,reco in CRYPTOS:
        badge=f'<span class="vbadge">⭐ {L["reco"]}</span>' if reco else ''
        note=f'<p class="vvol">{L["vol_note"]}</p>' if not stable else ''
        cards+=(f'<div class="vcrypto{" reco" if reco else ""}"><div class="vc-head"><b>{name}</b><span>{net}</span>{badge}</div>{note}'
                f'<img src="{qr}" alt="QR {name} Cousin Marc VIP" width="164" height="164" loading="lazy">'
                f'<div class="vaddr" translate="no">{addr}</div>'
                f'<button type="button" class="vcopy" onclick="try{{cmCopy(\'{addr}\');this.textContent=\'{L["copied"]}\';}}catch(e){{}}">{L["copy"]}</button>'
                f'<p class="vwarn">⚠️ {L["warn_net"]} <b>{net}</b>. {L["warn_lost"]}</p></div>')
    body=f'''
<header class="vhero hero-photo hero-vip"><div class="wrap">
<p class="eyebrow">⭐ {L["eyebrow"]}</p>
<h1>{L["h1"]}</h1>
<div class="btnrow"><a class="cta" href="#paiement">{L["cta"]}</a><a class="cta alt" href="#preuves">{L["proofs"]}</a></div>
</div></header>
<main class="wrap">
<div class="vpaywrap">
<section id="formules">
<h2>{L["price_title"]}</h2>
<div class="vplans">{plans}</div>
{vip_fx_html(lang)}
</section>
<section id="paiement">
<h2>{L["pay_title"]}</h2>
<ol class="steps">{steps}</ol>
<h3 class="vpay-h">📱 {L["momo_title"]}</h3>
<p class="muted" style="margin:6px 0 12px">{L["momo_sub"].replace("{xaf}", "<b>" + VIP_PRICE_XAF + "</b>")}</p>
<div class="vmomos">{momo}</div>
<p class="vwarn" style="margin-top:12px">✅ {L["momo_tip"]}</p>
<details class="vcbox"><summary>💰 {L["crypto_title"]}</summary>
<p class="muted" style="margin:6px 0 12px">{L["choose"]}</p>
<div class="vcryptos">{cards}</div>
</details>
<div class="vproof"><a class="cta" href="{VIP_TG}" target="_blank" rel="nofollow">{L["tg_btn"]}</a><p>{L["after"]}</p></div>
</section>
</div>
<a class="vdown" href="#preuves"><span>{ {"fr": "Mes coupons et analyses validés", "en": "My validated coupons and analyses", "es": "Mis cupones y análisis validados", "ar": "قسائمي وتحليلاتي المؤكدة"}[lang] }</span><i>⬇</i></a>
{proofs}
<section>
<div class="vincluded"><p class="label">{L["price_label"]}</p><ul>{plist}</ul></div>
</section>
<section id="contenu">
<h2>{L["cmp_title"]}</h2>
<div class="tablecard vcmp"><table><thead><tr><th></th><th>{L["cmp_free"]}</th><th>⭐ {L["cmp_vip"]}</th></tr></thead><tbody>{rows}</tbody></table></div>
</section>
<section>
<h2>{L["modes_title"]}</h2>
<div class="vmodes">{modes}</div>
</section>
<section>
<h2>{L["how_title"]}</h2>
<div class="vsteps">{how}</div>
</section>
<section>
<h2>{L["faq_title"]}</h2>
{faq}
</section>
</main>
<div class="wrap"><div class="tgband"><div><h2>{L["final_title"]}</h2><p>{L["final_sub"]}</p></div>
<a class="cta" href="#paiement">{L["cta"]}</a></div></div>
<div class="wrap"><p class="note" style="margin-top:28px">{L["disc"]}</p></div>
{footmap[lang]()}
</body></html>'''
    return head(L["title"], L["desc"], canonical, extra=f'<script type="application/ld+json">{faq_ld}</script>', nav=navmap[lang], lang=lang, alternates=alternates) + body

TEAM_PAGES = set()

def _words(path):
    try:
        t = open(path, encoding="utf-8").read()
    except OSError:
        return 0
    m = re.search(r"(?is)<main\b.*?</main>", t)  # contenu propre a la page, sans menu ni pied de page
    t = m[0] if m else t
    t = re.sub(r"(?is)<(script|style|head)\b.*?</\1>", " ", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return len(re.findall(r"\w+", t))

def sitemap():
    pages = ["", "promo-codes.html", "codigos-promocionales.html", "promo-codes-ar.html",
             "cote-de-2.html", "odds-of-2.html", "cuota-de-2.html", "cote-2-ar.html",
             "pronostics.html", "predictions.html", "pronosticos.html", "pronostics-ar.html",
             "actualites.html", "news.html", "noticias.html", "actualites-ar.html",
             "a-propos.html", "about.html", "acerca-de.html", "a-propos-ar.html",
             "jeu-responsable.html", "responsible-gambling.html", "juego-responsable.html", "jeu-responsable-ar.html", "mentions-legales.html", "legal-notice.html", "aviso-legal.html", "mentions-legales-ar.html",
             TPI_SLUG["fr"], TPI_SLUG["en"], TPI_SLUG["es"], TPI_SLUG["ar"],
             RESULTS_SLUG["fr"], RESULTS_SLUG["en"], RESULTS_SLUG["es"], RESULTS_SLUG["ar"], VIP_SLUG["fr"], VIP_SLUG["en"], VIP_SLUG["es"], VIP_SLUG["ar"]] \
            + [f"{b['slug']}.html" for b in BOOKMAKERS] + [f"{en_slug(b)}.html" for b in BOOKMAKERS] + [f"{es_slug(b)}.html" for b in BOOKMAKERS] + [f"{ar_slug(b)}.html" for b in BOOKMAKERS] \
            + [f"{a['slug']}.html" for a in ARTICLES] + [f"{a['slug']}.html" for a in ARTICLES_EN] + [f"{a['slug']}.html" for a in ARTICLES_ES] + [f"{a['slug']}.html" for a in ARTICLES_AR] \
            + [f"{cty_hub_slug(c)}.html" for c in COUNTRIES] + [f"{cty_en_slug(c)}.html" for c in COUNTRIES_EN] + [f"{TCHAD_AR_SLUG}.html"] \
            + [f"{cty_bk_slug(_bk(s), c)}.html" for c in COUNTRIES for s in c["books"] if (s, c["slug"]) in KEEP_COUNTRY_BK] \
            + list(ARCHIVE_PAGES) \
            + [GUIDE_EN_SLUG + ".html"] \
            + [CODES_SLUG["fr"], CODES_SLUG["en"], CODES_SLUG["es"], CODES_SLUG["ar"]] + [COMPARE_SLUG, COMPARE_SLUG_EN, HELP_SLUG, HELP_SLUG_EN, "affiche.html", "bilan.html", "track-record.html", "livre-analyse-match.html", "livres.html", "shop.html", "tienda.html", "boutique-ar.html", "competitions.html", "all-competitions.html"] + NEW_PAGES + [m["slug"] + ".html" for m in MATCHS] + [m["slug_en"] + ".html" for m in MATCHS if m.get("slug_en")] + [m["slug_ar"] + ".html" for m in MATCHS if m.get("slug_ar")]
    # SEO (dec 2026) : on garde les pages en ligne mais on ne soumet a Google que les pages utiles
    # -> pas les matchs passes depuis plus de 7 jours, pas les pages equipe trop minces (< 300 mots de contenu)
    _limit = _NOW - datetime.timedelta(days=7)
    def _keep(p):
        m = re.search(r"-(\d{4})-(\d{2})-(\d{2})(?:-ar)?\.html$", p)
        if m:
            try:
                return datetime.date(int(m[1]), int(m[2]), int(m[3])) >= _limit
            except ValueError:
                return True
        if p in TEAM_PAGES:
            return _words(os.path.join(OUT, p)) >= 300
        return True
    pages = [p for p in dict.fromkeys(pages) if _keep(p)]
    items = "\n".join(f"  <url><loc>{BASE}/{p}</loc><changefreq>weekly</changefreq></url>" for p in pages)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}\n</urlset>'

def article_jsonld(a):
    canonical=f"{BASE}/{a['slug']}.html"
    data={"@context":"https://schema.org","@type":"Article","headline":a["title"],
          "datePublished":a["date_iso"],"dateModified":a["date_iso"],
          "author":{"@type":"Person","name":"Cousin Marc"},
          "publisher":{"@type":"Organization","name":"Cousin Marc Pronostic","logo":{"@type":"ImageObject","url":"https://cousinmarc-pronostic.com/logo-cousin-marc.png"}},
          "mainEntityOfPage":canonical}
    return json.dumps(data,ensure_ascii=False,indent=2)

def article_cta(a):
    if a.get("cta_slug"):
        return f'<section style="text-align:center;border-bottom:none"><h2 style="justify-content:center">Passe à l\'action</h2><div class="btnrow" style="margin-top:18px"><a class="cta" href="{a["cta_slug"]}.html">{a["cta_label"]}</a></div></section>'
    return '<section style="text-align:center;border-bottom:none"><h2 style="justify-content:center">Mes pronos du jour</h2><p style="max-width:480px;margin:10px auto 0">Retrouve mes pronostics en direct sur Telegram et WhatsApp.</p><div class="btnrow" style="margin-top:18px"><a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a><a class="cta alt" href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">💬 WhatsApp</a></div></section>'

def article_page(a):
    canonical=f"{BASE}/{a['slug']}.html"
    extra=f'<script type="application/ld+json">\n{article_jsonld(a)}\n</script>'
    return head(f"{a['title']} | Cousin Marc Pronostic", a["desc"], canonical, extra, nav=nav_fr(en=f"{ARTICLE_FR2EN[a['slug']]}.html", es=f"{ARTICLE_FR2ES[a['slug']]}.html", ar=f"{ARTICLE_FR2AR[a['slug']]}.html"), alternates=(canonical, f"{BASE}/{ARTICLE_FR2EN[a['slug']]}.html", f"{BASE}/{ARTICLE_FR2ES[a['slug']]}.html", f"{BASE}/{ARTICLE_FR2AR[a['slug']]}.html"))+f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Actualités · {a['date_fr']}</p>
<h1>{a['title']}</h1>
</div></header>
<main class="wrap article">
{a['body']}
<section style="border-bottom:none">
<h3>À propos de l'auteur</h3>
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">Pronostiqueur foot · communauté de 100 000+ abonnés</div></div></div>
<div class="social" style="margin-top:16px">{social_html()}</div>
</section>
{article_cta(a)}
</main>
{footer_html()}
</body></html>"""

def actualites_page():
    cards=""
    for a in sorted(ARTICLES,key=lambda x:x["date_iso"],reverse=True):
        cards+=f'<a class="postcard" href="{a["slug"]}.html"><div class="date">{a["date_fr"]}</div><div class="pt">{a["title"]}</div><div class="ex">{a["excerpt"]}</div><span class="more">Lire l\'article →</span></a>\n'
    return head("Actualités & Guides Paris Sportifs | Cousin Marc Pronostic",
        "Guides et actualités paris sportifs : inscription, dépôts et retraits mobile money, conseils pour parier sur le foot. Par Cousin Marc.",
        f"{BASE}/actualites.html", nav=nav_fr(en="news.html", es="noticias.html", ar="actualites-ar.html"), alternates=(f"{BASE}/actualites.html", f"{BASE}/news.html", f"{BASE}/noticias.html", f"{BASE}/actualites-ar.html"))+f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">⚽ Guides & Actualités</p>
<h1>Actualités <span class="hl">& guides</span></h1>
<p class="sub">Mes guides pour parier malin : inscription, dépôts, retraits et conseils foot.</p>
</div></header>
<main class="wrap">
<section style="border-bottom:none">
<div class="postlist">
{cards}
</div>
</section>
</main>
{footer_html()}
</body></html>"""

COUPON_FAQ_FR = [
    ("Où trouver un coupon 1xBet gratuit aujourd'hui ?", "Sur cette page : mon coupon Côte de 2, gratuit, avec une cote totale autour de 2. Le coupon s'affiche ici lorsqu'il est disponible pour la journée, et il est aussi envoyé sur ma chaîne Telegram."),
    ("Comment charger un code coupon sur 1xBet ?", "Ouvre 1xBet, va dans le coupon de paris, choisis « Charger un coupon » (ou « Code du coupon »), colle le code puis valide : les matchs s'ajoutent à ton ticket. Vérifie la mise avant de confirmer."),
    ("Quand est publié le coupon de demain ?", "Il n'y a pas d'heure fixe : un coupon n'est publié que le jour même, une fois les compositions et les cotes stables, et il s'affiche ici lorsqu'il est disponible pour la journée. Les analyses des gros matchs de demain sont déjà en ligne plus bas sur cette page."),
    ("Un coupon score exact gratuit, ça vaut le coup ?", "Le score exact paie gros mais se trompe très souvent. Je ne le mets jamais dans la Côte de 2 : si tu en joues un, garde une toute petite mise."),
]

def combine_html(wrap=True):
    """Combine du week-end : matchs a venir marques « combine: oui » dans matchs.txt (choisis chaque jeudi)."""
    now = datetime.datetime.now()
    picks = sorted([m for m in MATCHS if m.get("combine", "").lower() in ("oui", "yes", "1") and not m.get("resultat")
                    and m["dt"] >= now - datetime.timedelta(hours=3)], key=lambda m: m["dt"])
    if len(picks) < 2:
        return ""
    total = None
    try:
        total = 1.0
        for m in picks:
            total *= float(m["cote"].replace(",", "."))
    except (KeyError, ValueError, AttributeError):
        total = None
    rows = "".join(
        f'<li><a href="{m["slug"]}.html"><b>{_JOURS_FR[m["dt"].weekday()].capitalize()} {m["dt"]:%H}h{m["dt"]:%M}</b> · '
        f'{html.escape(m["equipe1"])} – {html.escape(m["equipe2"])}</a> : <b>{html.escape(m["pronostic"])}</b>'
        + (f' (cote {html.escape(m["cote"])})' if m.get("cote") else "") + "</li>" for m in picks)
    onex = next(b["site"] for b in BOOKMAKERS if b["slug"] == "code-promo-1xbet")
    tot = (f'<p>Cote totale : <b>{total:.2f}</b> (elle peut varier un peu selon le bookmaker).</p>' if total
           else '<p>La cote totale dépend de ton bookmaker : ajoute les matchs à ton ticket pour la voir.</p>')
    inner = (f'<h2><span class="num">🎟️</span> Mon combiné du week-end</h2>'
             f'<p>{len(picks)} de mes pronostics du week-end réunis en un seul ticket. Clique sur un match pour lire mon analyse.</p>'
             f'<ul class="steps">{rows}</ul>{tot}'
             f'<div class="btnrow" style="justify-content:flex-start"><a class="cta" href="{onex}" rel="sponsored nofollow">🎯 Joue-le sur 1xBet (code promo FFN)</a></div>'
             f'<p style="font-size:13px;color:var(--mist);margin-top:8px">18+ · Un combiné n\'est jamais sûr : ne mise que ce que tu peux perdre.</p>')
    return f'<section id="combine-week-end">{inner}</section>' if wrap else inner

COUPON_FAQ_EN = [
    ("Where can I find a free 1xBet booking code today?", "On this page: my free odds of 2 slip, with total odds around 2. The slip appears here when it is available for the day, and it is also sent on my Telegram channel."),
    ("How do I load a booking code on 1xBet?", "Open 1xBet, go to the bet slip, choose 'Load booking code', paste the code and confirm: the selections are added to your ticket. Check your stake before placing the bet."),
    ("When is tomorrow's slip posted?", "There is no fixed time: a slip is only posted on the day itself, once line-ups and odds are stable, and it appears here when it is available for the day. The analyses of tomorrow's big matches are already on this page."),
    ("Are free correct score tips worth it?", "Correct scores pay big but are wrong very often. I never put them in the odds of 2: if you play one, keep a very small stake."),
]

def _coupon_matchs_html_en():
    now = datetime.datetime.now()
    up = sorted([m for m in MATCHS if not m.get("resultat") and m["dt"] >= now - datetime.timedelta(hours=3)], key=lambda m: m["dt"])
    rows = "".join(
        f'<li data-d="{m["dt"]:%Y-%m-%d}"><a href="{m["slug"]}.html" hreflang="fr"><b>{m["dt"]:%A} {m["dt"].day} {_MOIS_EN[m["dt"].month-1]}, {m["dt"]:%H:%M}</b> · '
        f'{html.escape(TEAM_L.get(m["equipe1"], {}).get("en", m["equipe1"]))} – {html.escape(TEAM_L.get(m["equipe2"], {}).get("en", m["equipe2"]))}'
        f' · my prediction: {html.escape(m.get("pronostic_en") or m["pronostic"])}</a></li>'
        for m in up[:12])
    js = ("<script>(function(){try{var f=function(o){return new Date(Date.now()+o*864e5).toLocaleDateString('en-CA',{timeZone:'Africa/Douala'})},"
          "t=f(0),d=f(1),ls=document.querySelectorAll('#matchs-today li'),n=0;"
          "ls.forEach(function(l){var k=l.getAttribute('data-d');if(k<t)l.style.display='none';if(k===t||k===d){n++;var b=l.querySelector('b');b.textContent=(k===t?'Today':'Tomorrow')+b.textContent.replace(/^[^,]*/,'')}});"
          "if(n)ls.forEach(function(l){var k=l.getAttribute('data-d');if(k!==t&&k!==d)l.style.display='none'})}catch(e){}})();</script>")
    return f'<ul class="steps" id="matchs-today">{rows}</ul>{js}<p style="font-size:13px;color:var(--mist)">Times are Douala/Lagos time (UTC+1).</p>' if rows else '<p>New analyses are coming soon.</p>'

def _coupon_matchs_html():
    now = datetime.datetime.now()
    up = sorted([m for m in MATCHS if not m.get("resultat") and m["dt"] >= now - datetime.timedelta(hours=3)], key=lambda m: m["dt"])
    rows = "".join(
        f'<li data-d="{m["dt"]:%Y-%m-%d}"><a href="{m["slug"]}.html"><b>{_JOURS_FR[m["dt"].weekday()].capitalize()} {m["dt"].day} {_MOIS_FR[m["dt"].month-1]}, {m["dt"]:%H}h{m["dt"]:%M}</b> · '
        f'{html.escape(m["equipe1"])} – {html.escape(m["equipe2"])} · mon pronostic : {html.escape(m["pronostic"])}</a></li>'
        for m in up[:12])
    js = ("<script>(function(){try{var f=function(o){return new Date(Date.now()+o*864e5).toLocaleDateString('en-CA',{timeZone:'Africa/Douala'})},"
          "t=f(0),d=f(1),ls=document.querySelectorAll('#matchs-jour li'),n=0;"
          "ls.forEach(function(l){var k=l.getAttribute('data-d');if(k<t)l.style.display='none';if(k===t||k===d){n++;var b=l.querySelector('b');b.textContent=(k===t?\"Aujourd'hui\":'Demain')+b.textContent.replace(/^[^,]*/,'')}});"
          "if(n)ls.forEach(function(l){var k=l.getAttribute('data-d');if(k!==t&&k!==d)l.style.display='none'})}catch(e){}})();</script>")
    return f'<ul class="steps" id="matchs-jour">{rows}</ul>{js}' if rows else '<p>Les prochaines analyses arrivent bientôt.</p>'

def cote_de_2_page():
    onex = next(b["site"] for b in BOOKMAKERS if b["slug"]=="code-promo-1xbet")
    faq = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in COUPON_FAQ_FR]}, ensure_ascii=False)
    faq_html = "".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in COUPON_FAQ_FR)
    return head(
        "Coupon 1xBet gratuit du jour : la côte de 2 | Cousin Marc",
        "Coupon 1xBet gratuit aujourd'hui : ma côte de 2, affichée ici lorsqu'elle est disponible pour la journée, et les matchs d'aujourd'hui et de demain analysés. Code promo FFN.",
        f"{BASE}/cote-de-2.html", f'<script type="application/ld+json">{faq}</script>', nav=nav_fr(en="odds-of-2.html", es="cuota-de-2.html", ar="cote-2-ar.html"), alternates=(f"{BASE}/cote-de-2.html", f"{BASE}/odds-of-2.html", f"{BASE}/cuota-de-2.html", f"{BASE}/cote-2-ar.html")) + f"""
<header class="hero" style="padding:30px 0 20px"><div class="wrap">
<p class="eyebrow">⚽ Coupon 1xBet gratuit du jour</p>
<h1>Côte de <span class="hl">2</span></h1>
</div></header>
<main class="wrap">
<section style="border-bottom:none;padding-top:20px">
{cote2_history_html("fr","Coupon Cote de 2 de Cousin Marc")}
<p style="text-align:center;color:var(--mist);font-size:14px;margin-top:12px">📅 Le coupon s'affiche ici lorsqu'il est disponible pour la journée.</p>
<div class="btnrow" style="margin-top:20px">
<a class="cta" href="{onex}" rel="sponsored nofollow" data-c2-jouer hidden>🌐 Jouer ce coupon</a>
<a class="cta alt" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a>
</div>
</section>
<section>
<h2><span class="num">●</span> Coupon 1xBet gratuit aujourd'hui</h2>
<p>La Côte de 2, c'est <b>mon coupon gratuit</b> : un combiné de quelques matchs que j'ai analysés, avec une cote totale autour de 2. Le coupon s'affiche ici lorsqu'il est disponible pour la journée, et il est aussi envoyé sur ma chaîne Telegram. Pas besoin de payer ni de s'abonner pour l'avoir.</p>
<p>Tu peux le jouer sur 1xBet, mais aussi sur Melbet, Paripesa ou WinWin : les matchs sont les mêmes, seules les cotes changent un peu d'un bookmaker à l'autre.</p>
</section>
{combine_html()}
<section>
<h2><span class="num">●</span> Les matchs d'aujourd'hui et de demain</h2>
<p>Mes analyses complètes des gros matchs, avec mon pronostic. Clique sur un match pour lire l'analyse :</p>
{_coupon_matchs_html()}
<p style="margin-top:10px"><a href="pronostics.html" style="color:var(--gold);font-weight:700">Voir toutes mes analyses →</a></p>
</section>
<section>
<h2><span class="num">●</span> Comment charger un code coupon sur 1xBet</h2>
<ul class="steps">
<li>Ouvre l'application ou le site 1xBet et connecte-toi.</li>
<li>Va dans le <b>coupon de paris</b> et choisis « Charger un coupon » (ou « Code du coupon »).</li>
<li>Colle le code coupon que je partage sur Telegram et valide : les matchs s'ajoutent à ton ticket.</li>
<li>Vérifie les matchs et la cote, entre ta mise, puis confirme.</li>
</ul>
<p>À ne pas confondre : le <b>code coupon</b> charge un ticket, le <a href="code-promo-1xbet.html">code promo 1xBet FFN</a> sert une seule fois, à l'inscription, pour avoir ton bonus.</p>
</section>
<section>
<h2><span class="num">●</span> Et le coupon de demain ?</h2>
<p>Le coupon de demain n'est jamais publié à l'avance : il s'affiche ici le jour même, lorsqu'il est disponible, quand les compositions et les cotes sont plus sûres. En attendant, les analyses des gros matchs de demain sont déjà dans la liste plus haut. Pour être prévenu dès la publication, rejoins mon <a href="https://t.me/marc_prono" rel="nofollow">Telegram</a>.</p>
</section>
<section>
<h2><span class="num">●</span> Score exact gratuit : mon avis</h2>
<p>Beaucoup cherchent un « coupon score exact gratuit aujourd'hui ». Le score exact paie gros, mais il se trompe la plupart du temps, même pour les meilleurs pronostiqueurs. C'est pour ça que je ne le mets jamais dans la Côte de 2. Si tu veux en jouer un, garde une toute petite mise, et méfie-toi de ceux qui vendent des « scores exacts sûrs » : ça n'existe pas.</p>
</section>
<section>
<h2><span class="num">●</span> C'est quoi la « Côte de 2 » ?</h2>
<p>La « Côte de 2 », c'est un coupon combiné dont la cote totale tourne autour de 2. L'idée est simple : viser un gain régulier en doublant ta mise, avec un risque maîtrisé. Le coupon s'affiche ici lorsqu'il est disponible pour la journée. Mes résultats, gagnés comme perdus, sont sur la page <a href="resultats.html">Résultats</a>.</p>
</section>
<section>
<h2><span class="num">●</span> Questions fréquentes</h2>
{faq_html}
</section>
<section>
<h2><span class="num">●</span> Joue avec le code promo</h2>
<p>Avant de jouer le coupon, ouvre ton compte avec le code <b style="color:var(--gold)">FFN</b> pour profiter du bonus de bienvenue.</p>
<div class="related">{related_block("")}</div>
</section>
<section style="border-bottom:none">
<div class="note">⚠️ Réservé aux 18 ans et +. Aucun coupon n'est garanti à 100%. Joue de manière responsable et ne mise que ce que tu peux te permettre de perdre.</div>
</section>
</main>
{footer_html()}
</body></html>"""

def en_slug(b): return b["name"].lower().replace(" ","")+"-promo-code"

def buttons_en(b):
    out = f'<a class="cta" href="{b["site"]}" rel="sponsored nofollow">🌐 {joinlab(b,"en","Register on the site")}</a>'
    for label, url in b["apps"]:
        icon = "🤖" if label in ("Android","Application") else "🍏"
        lab = "App" if label=="Application" else label
        out += f'<a class="cta alt" href="{url}" rel="sponsored nofollow">{icon} {lab}</a>'
    return out

def country_rows_en(b):
    rows=""
    for c,v in b["countries"]:
        ve = v.replace("jusqu'à","up to").replace("selon devise locale","depending on local currency")
        rows += f'<tr><td>{html.escape(c)}</td><td>{html.escape(ve)}</td><td>{b["code"]}</td></tr>'
    return rows

def faq_jsonld_en(name, code, extra=()):
    qs = list(extra) + [
        (f"What is the {name} promo code in 2026?",
         f"The {name} promo code valid in 2026 is {code}. Enter it during registration to unlock the {pct(name, 'en', True)} welcome bonus on your first deposit."),
        (f"How do I use the {name} promo code {code}?",
         f"During registration on {name}, paste the promo code {code} in the 'Promo code' field. The bonus is credited automatically after your first deposit."),
        (f"Is the {name} promo code free?",
         f"Yes, the promo code {code} is 100% free. It only serves to activate the welcome bonus."),
    ]
    data = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in qs]}
    return json.dumps(data, ensure_ascii=False, indent=2)

def related_block_en(current):
    cards=""
    for b in BOOKMAKERS:
        if b["slug"]==current: continue
        cards += f'<a href="{en_slug(b)}.html" style="border-left:3px solid {BRAND[b["slug"]]}"><div class="bk" translate="no">{bk_logo(b, "rlogo", 28)}{b["name"]}</div><div class="cd">Code: {b["code"]}</div></a>\n'
    return cards

def footer_html_en():
    return livres_band("en") + f"""<footer><div class="wrap">
<div class="cols">
<div><h4>Navigation</h4>
<a href="promo-codes.html">Promo codes</a>
<a href="odds-of-2.html">Odds of 2</a>
<a href="predictions.html">Predictions</a>
<a href="results.html">Results</a>
<a href="all-competitions.html">All competitions</a>
<a href="track-record.html">Track record</a>
<a href="which-bookmaker.html">Which bookmaker?</a>
<a href="promo-code-not-working.html">Promo code not working</a>
<a href="news.html">News</a>
<a href="about.html">About</a>
<a href="legal-notice.html">Legal notice</a>
<a href="index.html">Français</a>
</div>
<div><h4>Bookmakers</h4>
{''.join(f'<a href="{en_slug(b)}.html">{b["name"]}</a>' for b in BOOKMAKERS)}
</div>
<div><h4>Countries</h4>
{''.join(f'<a href="{cty_en_slug(c)}.html">{c["name"]}</a>' for c in COUNTRIES_EN)}
</div>
<div><h4>Networks</h4>
<a href="https://t.me/marc_prono" rel="nofollow">Telegram</a>
<a href="https://youtube.com/@prossport" rel="nofollow">YouTube</a>
<a href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">WhatsApp</a>
</div>
</div>
<div class="warn">⚠️ For adults only. Gambling involves risks: debt, addiction, isolation. Play responsibly and only bet what you can afford to lose. <a href="responsible-gambling.html" style="color:var(--gold)">Learn more</a></div>
<p style="margin-top:18px">© 2026 Cousin Marc Pronostic · Promo code FFN · 18+ · Play responsibly</p>
</div></footer>
<script>function copyCode(btn,code){{cmCopy(code).then(function(){{var t=btn.textContent;btn.textContent="✅ Copied!";setTimeout(function(){{btn.textContent=t;}},1500);}});}}</script>"""

# ---------------------------------------------------------------- Pages PAYS en anglais (public anglophone prioritaire)
# utc = decalage horaire en heure d'hiver europeenne (novembre-mars)
COUNTRIES_EN = [
 {"slug": "cameroon", "name": "Cameroon", "utc": 1, "cur": "CFA franc (XAF)", "cities": "Buea, Bamenda, Limbe, Kumba, Douala and Yaoundé",
  "pay": [("MTN Mobile Money", "Deposit & withdrawal"), ("Orange Money", "Deposit & withdrawal"), ("Cards / crypto", "Depending on the bookmaker")],
  "foot": ["Cameroon is one of Africa's great football nations. The <b>Indomitable Lions</b> have won <b>5 Africa Cup of Nations</b> titles (1984, 1988, 2000, 2002 and 2017) and made history by reaching the World Cup quarter-finals in 1990.",
           "From Buea and Limbe to Bamenda and Kumba, English-speaking Cameroonians follow the Lions as closely as the Premier League. Locally, <b>Coton Sport of Garoua</b> has dominated the Elite One for years, with clubs like Canon Yaoundé and Union Douala as historic names.",
           "Most bettors in Cameroon play the Premier League, the Champions League, La Liga and the Lions' matches, where statistics and odds are the most reliable."],
  "tips": ["Choose <b>Cameroon</b> and <b>XAF</b> when you register: the currency is hard to change later.",
           "Deposit with the same MTN or Orange number as the one on your account: withdrawals go back to that number.",
           "From November to March, a 9pm Champions League game in Paris kicks off at 9pm in Buea and Douala."],
  "team": "Cameroun"},
 {"slug": "nigeria", "name": "Nigeria", "utc": 1, "cur": "naira (NGN)", "cities": "Lagos, Abuja, Port Harcourt, Ibadan and Kano",
  "pay": [("Bank transfer", "Deposit & withdrawal"), ("Debit cards", "Deposit"), ("Mobile wallets", "Depending on the bookmaker"), ("Crypto (USDT)", "Depending on the bookmaker")],
  "foot": ["Nigeria lives and breathes football. The <b>Super Eagles</b> have won the <b>Africa Cup of Nations 3 times</b> (1980, 1994 and 2013) and Nigeria won Olympic gold in 1996, one of the proudest moments in African football.",
           "Nigerian fans are among the biggest Premier League supporters in the world: Arsenal, Chelsea, Manchester United and Liverpool games are the most bet on, from Lagos to Abuja. Locally, Enyimba, Rangers International and Kano Pillars are the historic NPFL clubs.",
           "Sports betting is very popular in Nigeria and is regulated at state level: always check the rules where you live and only bet with money you can afford to lose."],
  "tips": ["Choose <b>Nigeria</b> and <b>NGN</b> at registration if the bookmaker offers them: the bonus cap is then shown in naira.",
           "Use a bank account or card in <b>your own name</b>: withdrawals to someone else's account are usually refused.",
           "Lagos time = Douala time: a 9pm Champions League game in Paris kicks off at 9pm in Lagos from November to March."],
  "team": "Nigeria"},
 {"slug": "ghana", "name": "Ghana", "utc": 0, "cur": "cedi (GHS)", "cities": "Accra, Kumasi, Tamale, Takoradi and Cape Coast",
  "pay": [("MTN MoMo", "Deposit & withdrawal"), ("Telecel Cash", "Deposit & withdrawal"), ("AirtelTigo Money", "Deposit & withdrawal"), ("Cards / crypto", "Depending on the bookmaker")],
  "foot": ["Ghana has won the <b>Africa Cup of Nations 4 times</b> (1963, 1965, 1978 and 1982), and the <b>Black Stars</b> reached the World Cup quarter-finals in 2010, one of the greatest runs by an African team.",
           "In the Ghana Premier League, the big rivalry is <b>Asante Kotoko</b> of Kumasi against <b>Hearts of Oak</b> of Accra. But Ghanaian bettors mostly play the Premier League and the Champions League, where many Ghanaian players have starred.",
           "Mobile money is king in Ghana: MTN MoMo is by far the most used way to deposit."],
  "tips": ["Choose <b>Ghana</b> and <b>GHS</b> at registration if available.",
           "MTN MoMo is usually the fastest way to deposit and withdraw: check the bookmaker's cashier first.",
           "Accra time = GMT: a 9pm Champions League game in Paris kicks off at 8pm in Accra from November to March."],
  "team": "Ghana"},
 {"slug": "kenya", "name": "Kenya", "utc": 3, "cur": "Kenyan shilling (KES)", "cities": "Nairobi, Mombasa, Kisumu, Nakuru and Eldoret",
  "pay": [("M-Pesa", "Deposit & withdrawal"), ("Airtel Money", "Deposit & withdrawal"), ("Cards / crypto", "Depending on the bookmaker")],
  "foot": ["In Kenya, the <b>Harambee Stars</b> and the big Nairobi derby between <b>Gor Mahia</b> and <b>AFC Leopards</b> (the Mashemeji derby) are the heart of local football.",
           "But Kenyan bettors are above all Premier League fans: Arsenal, Manchester United, Chelsea and Liverpool matches are the most played, often late in the evening because of the time difference.",
           "M-Pesa made mobile betting a daily habit in Kenya. Betting is regulated by the Betting Control and Licensing Board (BCLB): always check that the site you use is allowed in Kenya."],
  "tips": ["Choose <b>Kenya</b> and <b>KES</b> at registration if available.",
           "Deposit and withdraw with the same M-Pesa number as the one on your account.",
           "Nairobi is 2 hours ahead of Paris in winter: a 9pm Champions League game kicks off at 11pm in Nairobi."],
  "team": "Kenya"},
 {"slug": "uganda", "name": "Uganda", "utc": 3, "cur": "Ugandan shilling (UGX)", "cities": "Kampala, Entebbe, Jinja, Gulu and Mbarara",
  "pay": [("MTN Mobile Money", "Deposit & withdrawal"), ("Airtel Money", "Deposit & withdrawal"), ("Cards / crypto", "Depending on the bookmaker")],
  "foot": ["The <b>Uganda Cranes</b> carry the hopes of a whole country, and Uganda is one of the co-hosts of <b>AFCON 2027</b> with Kenya and Tanzania: football fever is growing fast.",
           "In the Uganda Premier League, KCCA FC, Vipers SC and SC Villa are among the best-known clubs. Like their neighbours, Ugandan bettors mostly play the Premier League and the Champions League.",
           "MTN Mobile Money and Airtel Money are the usual ways to deposit. Betting is regulated in Uganda: always check that the site you use is allowed."],
  "tips": ["Choose <b>Uganda</b> and <b>UGX</b> at registration if available.",
           "Use the same MTN or Airtel number for deposits and withdrawals.",
           "Kampala is 2 hours ahead of Paris in winter: a 9pm Champions League game kicks off at 11pm in Kampala."],
  "team": "Ouganda"},
 {"slug": "zambia", "name": "Zambia", "utc": 2, "cur": "Zambian kwacha (ZMW)", "cities": "Lusaka, Ndola, Kitwe, Kabwe and Livingstone",
  "pay": [("MTN Mobile Money", "Deposit & withdrawal"), ("Airtel Money", "Deposit & withdrawal"), ("Zamtel Kwacha", "Depending on the bookmaker")],
  "foot": ["Zambia's greatest football moment came in <b>2012</b>, when the <b>Chipolopolo</b> won the Africa Cup of Nations in Libreville, a deeply emotional victory for the whole country.",
           "Zambian clubs like ZESCO United, Power Dynamos and Nkana are well known on the Copperbelt, but Zambian bettors mostly follow the Premier League and the Champions League.",
           "MTN Mobile Money and Airtel Money are the most common ways to deposit."],
  "tips": ["Choose <b>Zambia</b> and <b>ZMW</b> at registration if available.",
           "Deposit and withdraw with the same mobile money number.",
           "Lusaka is 1 hour ahead of Paris in winter: a 9pm Champions League game kicks off at 10pm in Lusaka."],
  "team": "Zambie"},
]
CTY_EN_BOOKS = ["code-promo-1xbet", "code-promo-melbet", "code-promo-paripesa", "code-promo-winwin", "code-promo-megapari", "code-promo-1win", "code-promo-betwiner", "code-promo-linebet"]

def cty_en_slug(c): return f'betting-promo-codes-{c["slug"]}'

def _cty_en_kick(c):
    rows = ""
    for lab, h, mi, ref in (("Champions League (evening game)", 21, 0, 1), ("Champions League (early game)", 18, 45, 1),
                            ("Premier League (Saturday afternoon)", 15, 0, 0), ("Premier League (Super Sunday)", 16, 30, 0)):
        lh = (h + c["utc"] - ref) % 24
        rows += f"<tr><td>{lab}</td><td>{h}:{mi:02d} ({'Paris' if ref else 'London'})</td><td><b>{lh}:{mi:02d}</b></td></tr>"
    return rows

def country_page_en(c):
    slug = cty_en_slug(c)
    rows = ""
    for sl in CTY_EN_BOOKS:
        b = _bk(sl)
        bonus = B300["en"].replace("up to 300,000 FCFA", "capped in your currency") if sl in FFN300 else bk_bonus(b, "en")
        rows += (f'<tr><td><a href="{en_slug(b)}.html" style="color:{BRAND[sl]};font-weight:800" translate="no">{b["name"]}</a></td>'
                 f'<td>{bonus}</td><td><b>{b["code"]}</b></td></tr>')
    pay = "".join(f"<tr><td>{a}</td><td>{u}</td></tr>" for a, u in c["pay"])
    ms = sorted([m for m in MATCHS if c["team"] in (m["equipe1"], m["equipe2"])], key=lambda m: m["dt"], reverse=True)[:4]
    team_html = ""
    if ms:
        team_html = '<h3>National team matches: my predictions</h3><ul class="steps">' + "".join(
            f'<li><a href="{m.get("slug_en") or m["slug"]}.html">{html.escape(TEAM_L.get(m["equipe1"], {}).get("en", m["equipe1"]))} vs '
            f'{html.escape(TEAM_L.get(m["equipe2"], {}).get("en", m["equipe2"]))}</a> ({_MOIS_EN[m["dt"].month-1]} {m["dt"].day}, {m["dt"].year}): '
            f'{html.escape(m.get("pronostic_en") or m["pronostic"])}</li>' for m in ms) + "</ul>"
    qs = [
        (f"What is the best betting promo code in {c['name']} in 2026?", f"Cousin Marc's promo code FFN gives a 300% bonus on your first deposit on 1xBet, Melbet, Paripesa, WinWin and Megapari, capped in your currency. It is entered once, at registration."),
        (f"How do I deposit with mobile money in {c['name']}?", f"Choose {c['name']} and the {c['cur']} at registration, then open the cashier: the payment methods available in {c['name']} ({', '.join(a for a, _ in c['pay'][:2])}…) are listed there."),
        (f"What time are Champions League games in {c['name']}?", f"From November to March, a 9pm Champions League game in Paris kicks off at {(21 + c['utc'] - 1) % 24}:00 in {c['name']}."),
        (f"Does the promo code work in {c['name']}?", f"Yes: the promo code works wherever the bookmaker accepts registrations from {c['name']}. If the site lets you register in your currency, the code and the bonus work. Only the bonus cap changes with your currency."),
    ]
    faq = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qs]}, ensure_ascii=False)
    others = "".join(f'<a href="{cty_en_slug(o)}.html"><div class="bk">{o["name"]}</div><div class="cd">Promo codes</div></a>' for o in COUNTRIES_EN if o is not c)
    return head(f"Betting Promo Codes {c['name']} 2026: Bonus & Mobile Money | Cousin Marc",
        f"Best betting promo codes in {c['name']} for 2026: 1xBet, Melbet, Paripesa, 1win and more. 300% bonus with promo code FFN, deposits by {c['pay'][0][0]}. Guide by Cousin Marc.",
        f"{BASE}/{slug}.html", f'<script type="application/ld+json">{faq}</script>', nav=nav_en(), lang="en") + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">⚽ Sports betting {c['name']} · Updated {MAJ_EN}</p>
<h1>Betting Promo Codes <span class="hl">{c['name']}</span> 2026</h1>
<p class="sub">The best bookmakers for players in {c['name']}, their welcome bonus and the promo code to use. Deposits with {c['pay'][0][0]} and more.</p>
<div class="btnrow"><a class="cta" href="#bookmakers">See the codes</a><a class="cta alt" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a></div>
</div></header>
<main class="wrap">
<section id="bookmakers" style="padding-top:16px">
<h2><span class="num">01</span> Promo codes for {c['name']}: the table</h2>
<div class="tablecard"><table>
<thead><tr><th>Bookmaker</th><th>Welcome bonus</th><th>Code</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:12px">Availability depends on each bookmaker: if the site lets you register from {c['name']} in your currency, the code works. Bonus caps are shown in the {c['cur']} in your account.</p>
</section>
<section id="football">
<h2><span class="num">02</span> Football and betting in {c['name']}</h2>
{''.join(f'<p>{x}</p>' for x in c['foot'])}
{team_html}
</section>
<section>
<h2><span class="num">03</span> How to open an account from {c['name']}</h2>
<ol class="steps">
<li><b>Pick a bookmaker</b> in the table above.</li>
<li><b>Select {c['name']}</b> as your country and the <b>{c['cur']}</b> as your currency, if they are offered.</li>
<li><b>Enter the promo code</b> (FFN for 1xBet, Melbet, Paripesa, WinWin and Megapari) before you confirm: no code, no bonus.</li>
<li><b>Make your first deposit</b>: the welcome bonus is added automatically.</li>
</ol>
<div class="note">⚠️ Use your real details (name, date of birth, phone number). An account that does not match your ID can be blocked when you withdraw.</div>
</section>
<section>
<h2><span class="num">04</span> Deposits and withdrawals in {c['name']}</h2>
<div class="tablecard"><table>
<thead><tr><th>Payment method</th><th>Use</th></tr></thead>
<tbody>{pay}</tbody></table></div>
<p style="margin-top:12px">Always withdraw to the same method you deposited with. The methods offered can change: check the cashier of your bookmaker before depositing.</p>
</section>
<section>
<h2><span class="num">05</span> My tips for betting from {c['name']}</h2>
<ul class="steps">{''.join(f'<li>{t}</li>' for t in c['tips'])}</ul>
</section>
<section id="kick-off">
<h2><span class="num">06</span> What time are the big games in {c['name']}?</h2>
<p>Times in {c['cities'].split(',')[0]} from November to March:</p>
<div class="tablecard"><table>
<thead><tr><th>Match</th><th>European time</th><th>{c['name']} time</th></tr></thead>
<tbody>{_cty_en_kick(c)}</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:10px">Europe moves to summer time on the last Sunday of March: European games then kick off one hour earlier for you.</p>
<p>My predictions for the big games: <a href="predictions.html">predictions page</a> · free slip of the day: <a href="odds-of-2.html">odds of 2</a>.</p>
</section>
<section>
<h2><span class="num">07</span> FAQ: betting promo codes in {c['name']}</h2>
{''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in qs)}
</section>
<section>
<h2><span class="num">08</span> Promo codes in other countries</h2>
<div class="related">{others}</div>
</section>
<section style="border-bottom:none">
<div class="note">⚠️ 18+ only. Betting involves risks: debt, addiction, isolation. Only stake what you can afford to lose, and check the rules in force in {c['name']}. <a href="responsible-gambling.html" style="color:var(--gold)">Learn more</a></div>
</section>
</main>
{footer_html_en()}
</body></html>"""

# ---------------------------------------------------------------- Guides detailles EN (meme profondeur que les pages FR)
# Public anglophone prioritaire : Cameroun anglophone (Buea, Bamenda), Nigeria, Ghana, Kenya, Ouganda, Tanzanie, Zambie...
VERIF_EN = f"{_MOIS_EN[_VERIF.month - 1]} {_VERIF.day}, {_VERIF.year}"
_PAY_ROWS_EN = [
    ("Cameroon (incl. Buea, Bamenda, Limbe)", "MTN Mobile Money, Orange Money"),
    ("Nigeria", "Bank transfer, cards, mobile wallets (depending on the bookmaker)"),
    ("Ghana", "MTN MoMo, Telecel Cash, AirtelTigo Money"),
    ("Kenya", "M-Pesa, Airtel Money"),
    ("Uganda", "MTN Mobile Money, Airtel Money"),
    ("Tanzania", "M-Pesa, Airtel Money, other local wallets"),
    ("Zambia", "MTN Mobile Money, Airtel Money"),
    ("Côte d'Ivoire, Senegal, Burkina, Mali", "Orange Money, MTN, Moov Money, Wave"),
    ("DR Congo", "M-Pesa, Orange Money, Airtel Money"),
]

def _calc_rows_en(rate=3, cap=300000):
    out = ""
    for dep in (1000, 5000, 10000, 25000, 50000, 100000):
        bonus = min(dep * rate, cap)
        out += f'<tr><td>{dep:,} FCFA</td><td><b>+ {bonus:,} FCFA</b></td><td>{dep + bonus:,} FCFA</td></tr>'
    return out

GUIDE_EN_SLUG = "promo-code-guide"
AN_TXT = str(_NOW.year)
_CTRY_EN = {"Sénégal": "Senegal", "Cameroun": "Cameroon", "Côte d'Ivoire": "Ivory Coast", "Congo (RDC)": "DR Congo", "Maroc": "Morocco",
            "Zone euro": "Euro zone", "Afrique": "Africa", "Afrique francophone": "French-speaking Africa", "Maghreb": "Maghreb", "International": "International"}

# Faits relus sur les SITES OFFICIELS des bookmakers (lecture seule, aucune inscription, aucun telechargement), chacun
# revérifié par une seconde lecture independante (17/12/2026). Uniquement : application, support, langues, sports et rubriques,
# mentions de licence telles qu'ECRITES par le site, noms de moyens de paiement. JAMAIS de bonus, de conditions, de cotes, de montants.
# Redaction propre a chaque bookmaker (pas de gabarit) : c'est ce qui rend les pages differentes les unes des autres.
# Pas de ligne pour : Linebet (site protege par un controle anti-robot), Fastparie (site officiel non confirme), 1xBit (pas de page EN).
_d = _NOW
OFFICIAL_FACTS_DATE_EN = f"{_MOIS_EN[_d.month - 1]} {_d.day}, {_d.year}"
_S_MOB, _S_SUP, _S_SPO, _S_FEA, _S_LIC, _S_PAY = "Mobile app", "Support and languages", "Sports and markets", "Other sections of the site", "Licence and safer-play pages", "Payment methods named on the site"
OFFICIAL_FACTS_EN = {
    "GoldPari": ("goldpari.com", [
        (_S_MOB, ["The site advertises native iOS and Android apps, and also offers an APK file and a progressive web app (PWA) for mobile access."]),
        (_S_SUP, ["The main support route is a live chat widget in the bottom-right corner of the page, with email as the other channel.",
                  "The contacts page lists separate email addresses for customer service, data protection, security, legal complaints and agents; it shows no phone number and no opening hours.",
                  "Besides English, the footer language selector offers Amharic, Arabic, Bengali, French, Mongolian, Russian, Nepali, Sinhala, Somali and Uzbek."]),
        (_S_SPO, ["Football, basketball, tennis, ice hockey, cricket, rugby, golf, darts, snooker and American football are listed, with volleyball in the navigation.",
                  "Combat sports (UFC, Bellator, boxing) and motorsport (Formula 1, NASCAR, MotoGP) have their own entries.",
                  "The esports list names CS:GO, Dota 2, League of Legends, Valorant, Rainbow Six Siege and Rocket League."]),
        (_S_FEA, ["Besides pre-match and live betting, the menus list casino, live casino, poker, bingo, Toto, virtual sports, hunting and fishing, and a GoldGames section.",
                  "The sportsbook has a \"Match Zone\" display that shows statistics for a game."]),
        (_S_LIC, ["The site states that it operates under Curaçao licensing (registration number 163921); the footer links a KYC policy that names BRAVECO LLC.",
                  "The footer links Responsible Gaming, Self-Exclusion and Risk Warning pages."]),
        (_S_PAY, ["Visa, Mastercard, AstroPay, Jeton, Skrill, Neteller, Bitcoin, Ethereum, Tether, Litecoin and Tron."])]),
    "WinWin": ("winwin.bet", [
        (_S_MOB, ["WinWin states that it has apps for iOS and Android: the iOS app is listed in the App Store, and the Android app is downloaded from the website itself, not from Google Play."]),
        (_S_SUP, ["Live chat and email are advertised as available 24 hours a day, 7 days a week.",
                  "The contacts page gives separate email addresses for general questions, security, complaints, data protection, partnerships and agents, with no phone number.",
                  "The language selector offers 24 languages, among them Arabic, German, French, Spanish, Russian, Portuguese, Polish, Turkish and Swedish."]),
        (_S_SPO, ["The sportsbook covers football, tennis, basketball, ice hockey, volleyball, cricket, rugby, golf, boxing, MMA, Formula 1, biathlon, baseball, American football, table tennis and esports."]),
        (_S_FEA, ["The Live section has a Multi-LIVE view and a \"Match Zone\" graphic that follows a game in real time.",
                  "Sports betting sits next to a casino, live casino, table games, a Fast Games category, bingo, TV games, virtual sports, Toto and hunting-and-fishing games.",
                  "There are Statistics and Results sections, and long-term bets are grouped under Sports."]),
        (_S_LIC, ["The site states that it operates under a Curaçao licence numbered 1668/JAZ; the pages checked do not name the operating company.",
                  "The footer links a Responsible Gaming rules page; the rules index also has AML and KYC sections."]),
        (_S_PAY, ["Visa, Mastercard, Jeton, Skrill, AstroPay, Bitcoin, Ethereum, Tether (USDT), Litecoin, Tron, Dogecoin, Ripple and Bitcoin Cash."])]),
    "1xBet": ("1xbet.ng, the Nigerian official site; other countries may differ", [
        (_S_MOB, ["The Nigerian site offers an Android app as an APK file from its mobile page. For iPhone, the App Store app is installed after setting the store region to Nigeria.",
                  "A mobile version of the website also exists, with a download banner at the bottom of the screen.",
                  "The mobile page lists pre-match and live betting, live scores, bet history, cash-out from the coupon and live streaming."]),
        (_S_SUP, ["The contacts page lists a general email address, a security department email, a customer support phone line and an official Telegram support bot.",
                  "Official pages on X, Instagram, Facebook, WhatsApp and Telegram are linked."]),
        (_S_SPO, ["The sports menu includes football, tennis, basketball, ice hockey, volleyball, boxing, UFC, Formula 1 and cricket, with esports listed separately."]),
        (_S_FEA, ["Beyond sports, the site has a casino, live casino with blackjack, baccarat and roulette tables, poker, virtual sports, TV games, lotto, toto and a Multi-LIVE section.",
                  "It also includes results and statistics sections, a bet history page and a blog."]),
        (_S_LIC, ["The About page describes 1xBet as a licensed bookmaker in Nigeria, without naming a regulator, a licence number or an operating company.",
                  "The footer links Responsible Gambling, KYC and Anti-Money Laundering policy pages."])]),
    "Paripesa": ("paripesa.com", [
        (_S_MOB, ["The site offers an app for Android and iOS and can also be opened in a mobile browser.",
                  "The Android app is an APK file installed from the site after allowing installation from unknown sources. The iPhone app comes from the App Store, and the page says the App Store region must be changed to Nigeria.",
                  "A home-screen web app (PWA) guide is also provided, with iOS and Android tabs."]),
        (_S_SUP, ["The homepage mentions 24/7 live chat, a contact form and email.",
                  "The contacts page lists separate email departments for general queries, security, technical support, blocked accounts and payment support.",
                  "The language selector lists roughly 55 to 60 languages, including English, French, Spanish, Portuguese, German, Arabic, Russian, Turkish, Hindi and Swahili."]),
        (_S_SPO, ["The About page says the sportsbook covers well-known sports such as football, tennis, basketball and cricket, and also offers head-to-head markets on individual athletes in cycling and golf."]),
        (_S_FEA, ["Live betting is described as running around the clock, with single, accumulator, system, chain, patent and lucky bets.",
                  "Beyond sports, the site has slots, a live casino, bingo, poker, crash games, virtual sports and an esports section."]),
        (_S_LIC, ["The homepage text states that PariPesa is operated by Propus Holding B.V. and is licensed in Curaçao.",
                  "The terms pages include a Responsible Gaming page, and the menu links a separate Self-Exclusion page."]),
        (_S_PAY, ["Jeton, Neteller, Skrill, Perfect Money and Bitcoin; the FAQ adds Cardano, Litecoin and Tether."])]),
    "Megapari": ("megapari.com, which currently forwards to the mirror address mp2590626.pro", [
        (_S_MOB, ["The mobile page offers an Android app as an APK file, installed by hand after allowing installation from unknown sources.",
                  "For iPhone it describes installing the App Store app after changing the Apple account region, or alternatively through Apple's TestFlight.",
                  "A progressive web app (PWA) added from the browser's Share menu is described for both iOS and Android."]),
        (_S_FEA, ["The Live section covers live betting and scores, and its page title mentions live streams.",
                  "The menus list Esports, Virtual sports, Casino, Live Casino, MegaGames, Bingo, TV Games, Scratch Cards, and Hunting and Fishing.",
                  "Statistics, Results and Bet history are available to users."])]),
    "BetAndYou": ("betandyouafrica.com", [
        (_S_MOB, ["The official app page offers Android and iOS versions. Android is an APK file from the website, installed after allowing unknown sources.",
                  "The iOS version is distributed through an Apple TestFlight invitation link; the page does not mention an App Store listing."]),
        (_S_SUP, ["The contacts page lists email addresses for technical support and for a separate security department, plus Facebook, Instagram and TikTok accounts. It shows no phone number, no live chat and no support hours.",
                  "The language selector offers dozens of languages, including English, French, Spanish, Russian, Arabic, Swahili, Turkish and Chinese."]),
        (_S_SPO, ["Football, tennis, basketball, volleyball, ice hockey, golf, boxing, handball, cricket, snooker, Formula 1 and cycling are named, among many other sports.",
                  "The bet types listed are singles, accumulators, system bets and chain bets, plus head-to-head bets between two athletes in individual sports."]),
        (_S_FEA, ["Live betting comes with a Multi-LIVE view and a Fast bet option next to pre-match betting.",
                  "The site also lists slots, live casino, bingo, esports, TV games, virtual sports, hunting and fishing, results, statistics and a bet calculator."]),
        (_S_LIC, ["The About page names the operator as BetAndYou Africa Betting Company; the pages checked show no licence or regulator.",
                  "The terms pages include a Responsible Gaming page."]),
        (_S_PAY, ["The About page names MTN, M-Pesa, Orange, Airtel, Wave and Moov as e-payment providers, and mentions deposits at betting shops."])]),
    "Betwiner": ("betwinner2.com, the address that betwinner.com forwards to", [
        (_S_MOB, ["The mobile page title refers to a BetWinner APK for Android and to an iOS version."]),
        (_S_SUP, ["The site is available in at least English and French, under separate /en and /fr addresses."]),
        (_S_SPO, ["The sports listing shows football, ice hockey, tennis and biathlon events from leagues such as the Bundesliga, Serie A and the KHL.",
                  "The live list also covers basketball, American football and cricket, with NBA, NCAA, NHL and NFL competitions shown.",
                  "The sports menu has separate areas for national teams, big tournaments and long-term bets."]),
        (_S_FEA, ["The live section includes Multi-LIVE, Marble-Live and Fast bet options.",
                  "The site adds a live casino, a slots casino and a Win Games section; the More menu lists esports, poker, bingo, Toto, Lotto, TV games, virtual sports, other games, and hunting and fishing.",
                  "Results, statistics and bet history are linked in the navigation."])]),
    "1win": ("1win.com", [
        (_S_SPO, ["The sportsbook is split into prematch betting, live betting with match streaming, and esports.",
                  "Prematch betting is described as covering more than 40 sports, including football, cricket, tennis and basketball.",
                  "The esports section names CS2, Dota 2, League of Legends and Valorant."]),
        (_S_FEA, ["The casino area has separate sections for slots, fast and crash games, live casino with roulette and blackjack, game shows, poker, in-house 1win games and bonus-buy slots.",
                  "The brand has its own poker page on the official site."]),
        (_S_SUP, ["The site's structured data lists a customer-service telephone line, and official channels on Instagram, X, YouTube and Telegram are linked.",
                  "Language versions include French, Portuguese, Spanish, German, Italian, Polish, Turkish, Arabic, Swahili, Japanese, Indonesian, Thai and Vietnamese."]),
        (_S_PAY, ["The site's structured data lists Visa, Mastercard, cryptocurrency, bank transfer and e-wallets as accepted payment types."])]),
    "Afroparie": ("afropari.com", [
        (_S_MOB, ["The Android app is an APK file offered on the official mobile page, not on Google Play or the App Store; iOS is not mentioned.",
                  "The page describes simplified menus, smartphone-adapted slots, live scores, quick access to bet history and automatic login in the app."]),
        (_S_SUP, ["The contacts page lists separate email addresses for English-language technical support, security, complaints, data protection and agents, plus Telegram and TikTok channels. It shows no phone number and no live chat.",
                  "The site is in English and offers French, Somali, Arabic, Amharic and Swahili through a language selector."]),
        (_S_SPO, ["The menu lists football, ice hockey, basketball, baseball, American football, tennis, golf and volleyball.",
                  "Live betting is described as available around the clock, alongside markets such as European handicap, correct score and over/under.",
                  "The bet types listed are single, accumulator, lucky, chain, patent, multibet, system and bet builder, plus head-to-head markets between two athletes."]),
        (_S_FEA, ["Esports betting shows CS 2, Dota 2 and League of Legends, and the site adds slots, a live casino, bingo, virtual sports and other games.",
                  "Lottery-style TOTO products include TOTO-15 and a Correct Score TOTO."]),
        (_S_LIC, ["The About page presents the brand as Afropari Betting Company, operating at afropari.com.",
                  "The Responsible Gaming rules page sits next to pages on fairness and RNG testing, anti-money laundering, KYC and a risk warning."])]),
    "Melbet": ("the Melbet listing in the Apple App Store", [
        (_S_MOB, ["The App Store lists a Melbet app that needs iOS 15 or later on iPhone and iPadOS 15 or later on iPad; the developer shown is Pelican Entertainment B.V.",
                  "The listing says the app is available in 53 languages and names English, French, Arabic, Hindi, Spanish and Vietnamese."]),
        (_S_SPO, ["The listing describes live betting and live match streaming on the phone, names football, basketball, cricket and esports, and mentions horse racing in its subtitle."])]),
}

def _official_facts_en(b):
    f = OFFICIAL_FACTS_EN.get(b["name"])
    if not f:
        return ""
    src, secs = f
    body = "".join(f'<h3>{html.escape(t)}</h3><ul class="steps">' + "".join(f"<li>{html.escape(x)}</li>" for x in items) + "</ul>" for t, items in secs)
    what = "App Store listing shows" if "App Store" in src else "site shows"
    return (f'<section id="official-site"><h2>What the official {b["name"]} {what}</h2>'
            f'{body}'
            f'<p style="font-size:13px;color:var(--mist);margin-top:10px">Checked against the bookmaker\'s own pages ({html.escape(src)}); each line was confirmed by a second reading. '
            f'No bonus, promotion or amount is described here, and availability changes from one country to another: check it when you register.</p></section>')

def _en_guide(b, extra=""):
    """Page bookmaker EN : uniquement ce qui est propre au bookmaker (bonus, plafonds par pays, liens) + renvoi vers le guide commun.
    Les blocs generiques (conditions, code promo vs code coupon, paiements par pays) sont dans promo-code-guide.html : un seul exemplaire."""
    name, code = b["name"], b["code"]
    ffn = b["slug"] in FFN300
    bonus = B300["en"] if ffn else bk_bonus(b, "en")
    def _cap_en(v):
        return v.replace("jusqu'à", "up to").replace("selon devise locale", "depending on local currency")
    caps = "; ".join(f"{_CTRY_EN.get(c, c)}: {_cap_en(v)}" for c, v in b["countries"])
    rows = (f'<tr><td>Promo code</td><td><b>{code}</b> (enter it once, at registration)</td></tr>'
            f'<tr><td>Welcome bonus</td><td><b>{bonus}</b></td></tr>'
            + (f'<tr><td>Bonus cap by country</td><td>{html.escape(caps)}</td></tr>' if caps else "")
            + f'<tr><td>Mobile app</td><td>{"Link available on this page" if b["apps"] else ("Android app: download it with the button on this page" if b["name"] in JOIN_APK else "Not listed on this page: use the website")}</td></tr>')
    calc = (f"""
<section id="bonus-calculator">
<h2>How much you get: {name} bonus calculator</h2>
<p>With <b>{code}</b> the bonus is 3 times your first deposit (300%), capped at 300,000 FCFA (or the equivalent in your currency). A few examples:</p>
<div class="tablecard"><table>
<thead><tr><th>Your 1st deposit</th><th>Bonus with {code}</th><th>Total to bet</th></tr></thead>
<tbody>{_calc_rows_en()}</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:10px">Indicative amounts. In naira, cedis, shillings or kwacha, the cap is converted into your currency and shown in your account after the deposit.</p>
</section>""" if ffn else "")
    return f"""
<section id="at-a-glance">
<h2>{name} promo code {code}: at a glance</h2>
<div class="tablecard"><table><tbody>{rows}</tbody></table></div>
<p style="margin-top:12px">Before you deposit, read the <a href="{GUIDE_EN_SLUG}.html#terms">bonus terms</a>, the <a href="{GUIDE_EN_SLUG}.html#booking-code">difference between a promo code and a booking code</a> and the <a href="{GUIDE_EN_SLUG}.html#by-country">payment methods by country</a>: they are the same for every bookmaker, so they are written once, in the guide.</p>
</section>
{_official_facts_en(b)}
{calc}
{extra}"""

_GUIDE_FAQ_EN = [
    ("I forgot the promo code at registration, what can I do?", "The code cannot be added afterwards. Contact the bookmaker's support from your account before your first deposit and explain which code you wanted to use. Do not create a second account: it may be blocked."),
    ("Does a promo code work in Nigeria, Ghana, Kenya and Cameroon?", "A partner code works in every country where the bookmaker accepts registrations, including English-speaking Cameroon (Buea, Bamenda). Only the bonus cap changes with your currency."),
    ("What is the difference between a promo code and a booking code?", "The promo code activates the welcome bonus at registration. A booking code loads a betting slip already prepared by someone else."),
]

def promo_guide_en():
    pays = "".join(f"<tr><td>{c}</td><td>{m}</td></tr>" for c, m in _PAY_ROWS_EN)
    links = "".join(f'<li><a href="{en_slug(b)}.html">{b["name"]} promo code {b["code"]}</a></li>' for b in BOOKMAKERS)
    return head(
        "How Betting Promo Codes Work: Terms, Booking Codes, Payments | Cousin Marc",
        "How a betting promo code and a welcome bonus work: wagering terms, promo code vs booking code, payment methods by country. One guide for every bookmaker.",
        f"{BASE}/{GUIDE_EN_SLUG}.html", nav=nav_en(), lang="en",
        extra='<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in _GUIDE_FAQ_EN]}, ensure_ascii=False) + '</script>') + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Guide · Updated {MAJ_EN}</p>
<h1>How betting <span class="hl">promo codes</span> work</h1>
<p class="sub">The rules that are the same on every bookmaker, written once: bonus terms, promo code vs booking code, payment methods by country.</p>
</div></header>
<main class="wrap">
<section id="best-code">
<h2>Which promo code is the best?</h2>
<p>You will find dozens of promo codes online. To compare them, look at two things: <b>the bonus percentage</b> and <b>the cap in your currency</b>. You can only use <b>one code</b>, once, when you create your account. A new code cannot be added to an existing account.</p>
</section>
<section id="terms">
<h2>Bonus terms: read this before you deposit</h2>
<ul class="steps">
<li><b>The bonus cannot be withdrawn straight away.</b> It must first be wagered a number of times, usually on accumulators of at least 3 selections with minimum odds per selection.</li>
<li><b>The exact rules depend on your country.</b> You will find them in your account, under "Promotions" or "Bonuses", right after your deposit.</li>
<li><b>One bonus per person</b> (same phone, same mobile money number, same address). A second account can be blocked.</li>
<li><b>Complete your profile</b> (name, date of birth, verified phone number) to be able to withdraw your winnings.</li>
</ul>
</section>
<section id="register">
<h2>How to register with a promo code: the same steps on every bookmaker</h2>
<ol class="steps">
<li><b>Open the bookmaker</b> with the "Register on the site" button of the promo code page (or in its app).</li>
<li><b>Choose your country and currency</b>: the bonus cap adapts to your currency.</li>
<li><b>Paste the code</b> in the "Promo code" field before you confirm the form. It cannot be added afterwards.</li>
<li><b>Make your first deposit</b>: the welcome bonus is credited according to the terms shown in your account.</li>
<li><b>Place your bets</b>, and read the bonus terms above before you do.</li>
</ol>
</section>
<section id="booking-code">
<h2>Promo code vs booking code: what is the difference?</h2>
<ul class="steps">
<li><b>The promo code</b> is used once, at registration, to activate your welcome bonus.</li>
<li><b>The booking code (coupon code)</b> loads a betting slip someone already prepared: you enter it in the bookmaker's bet slip and the same selections are added to your ticket.</li>
</ul>
<p>I share a free daily slip on Telegram and on the <a href="odds-of-2.html">odds of 2 page</a>. My match analyses are on the <a href="predictions.html">predictions page</a>.</p>
</section>
<section id="by-country">
<h2>Promo codes by country and payment methods</h2>
<p>A promo code does not change from one country to another. What changes is the bonus currency and the payment methods offered in the cashier.</p>
<p><a href="betting-promo-codes-cameroon.html">Cameroon</a> · <a href="betting-promo-codes-nigeria.html">Nigeria</a> · <a href="betting-promo-codes-ghana.html">Ghana</a> · <a href="betting-promo-codes-kenya.html">Kenya</a> · <a href="betting-promo-codes-uganda.html">Uganda</a> · <a href="betting-promo-codes-zambia.html">Zambia</a></p>
<div class="tablecard" style="margin-top:14px"><table>
<thead><tr><th>Country</th><th>Most used payment methods</th></tr></thead>
<tbody>{pays}</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:10px">Always check the cashier of the bookmaker for your country. Online betting is for adults only: check the rules in force where you live before playing.</p>
</section>
<section id="faq">
<h2>Frequently asked questions</h2>
{"".join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in _GUIDE_FAQ_EN)}
</section>
<section>
<h2>Promo code pages by bookmaker</h2>
<ul class="steps">{links}</ul>
</section>
</main>
{footer_html_en()}
</body></html>"""

_EN_EXTRA = {
 "code-promo-1xbet": """
<section id="generator">
<h2>"1xBet promo code generator": beware of scams</h2>
<p>Many people search for a "1xBet promo code generator". <b>It does not exist.</b> A promo code is not created at random by an app: it is a fixed partner code given by 1xBet to one person (like FFN for Cousin Marc).</p>
<ul class="steps">
<li>A site or app that "generates" codes, free bonuses or guaranteed winning slips is after your money or your login details.</li>
<li>Never share your 1xBet password, your mobile money PIN or a code received by SMS.</li>
</ul>
</section>
<section id="optional-field">
<h2>The "Promo code (if you have one)" field on 1xBet</h2>
<p>In the 1xBet sign-up form, the promo code field ("Promo code (if you have one)") is optional: you can create your account without it. <b>But if you leave it empty, you will not get the 300% bonus</b>, and it is too late to add it afterwards. Check that <b>FFN</b> is written in capital letters, without spaces, before you confirm. Full guide: <a href="how-to-register-1xbet-2026.html">how to register on 1xBet in 2026</a>.</p>
</section>
<section id="celebrity-codes">
<h2>1xBet celebrity promo codes: what difference does it make?</h2>
<p>You may have seen 1xBet promo codes linked to artists or influencers. They are partner codes too and activate the welcome bonus the same way. What matters is not the name behind the code, it is <b>the bonus you actually get in your currency</b>.</p>
</section>""",
 "code-promo-megapari": """
<section id="check-coupon">
<h2>How to check a Megapari coupon</h2>
<p>To see the status of your ticket, open your Megapari account then <b>bet history</b>: every slip appears with its status (pending, won, lost) and the details of the matches. Be careful with "100% sure coupons" sold on social media: no prediction is ever guaranteed.</p>
</section>""",
 "code-promo-winwin": """
<section id="winwin-2026">
<h2>The WinWin promo code 2026 in one word: FFN</h2>
<p>Searching for "WinWin promo code 2026"? The answer is three letters: <b>FFN</b>. The code does not change from one year to the next. WinWin is a mobile-first bookmaker with Android and iPhone apps; the promo code field is in both.</p>
</section>""",
 "code-promo-afroparie": """
<section id="spelling">
<h2>Afropari or Afroparie: it is the same bookmaker</h2>
<p>You will see both spellings, <b>Afropari</b> and <b>Afroparie</b>: it is the same betting site, and the promo code is the same in both cases: <b>FFN</b>. "Afropari promo code" and "Afropari bonus code" also mean the same thing.</p>
</section>""",
 "code-promo-1win": """
<section id="bonus-1win">
<h2>The 1win bonus: up to 500% on your first deposits</h2>
<p>1win's welcome bonus is <b>spread over your first deposits</b>, with a percentage that goes down each time. In total it can reach <b>500%</b>. The exact details (percentage per deposit, cap in your currency) are shown in your account under "Bonuses".</p>
</section>""",
 "code-promo-betwiner": """
<section id="spelling">
<h2>Betwiner or Betwinner: it is the same bookmaker</h2>
<p>You will see both spellings, <b>Betwiner</b> and <b>Betwinner</b>: it is the same betting site. Cousin Marc's promo code is the same in both cases: <b>CMF</b>.</p>
</section>""",
 "code-promo-fastparie": """
<section id="spelling">
<h2>Fastpari or Fastparie: it is the same bookmaker</h2>
<p>You will see <b>Fastpari</b> and <b>Fastparie</b>: it is the same betting site. The promo code is the same in both cases: <b>FJM</b>.</p>
</section>""",
}

def _en_faq_extra(b):
    """Une seule question, celle qui porte le bonus propre au bookmaker. Les questions generiques (code oublie, pays, code coupon)
    sont dans le guide commun promo-code-guide.html (FAQPage) : un seul exemplaire au lieu de treize."""
    name, code = b["name"], b["code"]
    ffn = b["slug"] in FFN300
    return [(f"What is the best {name} promo code in {AN_TXT}?", f"The promo code {code}: it gives {B300['en'] if ffn else bk_bonus(b, 'en')} on your first deposit. It can only be used once, at registration.")]

BK_GUIDE_EN = {b["slug"]: (lambda bb: _en_guide(bb, _EN_EXTRA.get(bb["slug"], ""))) for b in BOOKMAKERS if b["slug"] != "code-promo-1xbit"}

def _trust_en(b):
    """Phrase propre a chaque bookmaker, uniquement a partir des donnees de la page (pas d'affirmation non verifiable)."""
    cs = [c for c, _ in b["countries"]]
    ctry = ", ".join(cs[:-1]) + " and " + cs[-1] if len(cs) > 1 else (cs[0] if cs else "")
    apps = [l for l, _ in b["apps"]]
    if apps:
        app_t = "an app link is provided for " + " and ".join(("the " + a if a != "Application" else "the mobile app") for a in apps)
    elif b["name"] in JOIN_APK:
        app_t = f"registration is done in the {b['name']} Android app (download button on this page)"
    else:
        app_t = "registration goes through the website, since no app link is given for it here"
    return (f"On this {b['name']} page you will find the partner code {b['code']}, the bonus table for {ctry}, and the steps to register; "
            f"{app_t}. The page is dated {MAJ_EN}.")

def bookmaker_page_en(b):
    name, code, slug = b["name"], b["code"], b["slug"]
    es = en_slug(b); canonical = f"{BASE}/{es}.html"
    faq_x = _en_faq_extra(b) if slug in BK_GUIDE_EN else []
    _crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/promo-codes.html"},
        {"@type": "ListItem", "position": 2, "name": f"{name} promo code", "item": canonical}]}
    _art = {"@context": "https://schema.org", "@type": "Article", "headline": f"{name} promo code {code}", "inLanguage": "en",
            "dateModified": _NOW.isoformat(), "mainEntityOfPage": canonical,
            "author": {"@type": "Person", "name": "Cousin Marc", "url": f"{BASE}/about.html"},
            "publisher": {"@type": "Organization", "name": "Cousin Marc Pronostic", "logo": {"@type": "ImageObject", "url": f"{BASE}/logo-cm-512.png"}}}
    extra = (f'<script type="application/ld+json">\n{faq_jsonld_en(name, code, faq_x)}\n</script>'
             f'<script type="application/ld+json">{json.dumps(_crumb, ensure_ascii=False)}</script>'
             f'<script type="application/ld+json">{json.dumps(_art, ensure_ascii=False)}</script>')
    alternates = (f"{BASE}/{slug}.html", canonical, f"{BASE}/{es_slug(b)}.html", f"{BASE}/{ar_slug(b)}.html")
    appnote = " or the app" if b["apps"] else ""
    _t, _d = _title_desc(b, "en",
        f"{name} Promo Code 2026: {code} \u2192 {bk_bonus(b,'en')} | Cousin Marc",
        f"{name} promo code 2026: use {code} at registration and activate your bonus ({bk_bonus(b,'en')}). Step-by-step guide by Cousin Marc.")
    return head(_t, _d,
        canonical, extra, nav=nav_en(fr=f"{slug}.html", es=f"{es_slug(b)}.html", ar=f"{ar_slug(b)}.html"), lang="en", alternates=alternates) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Cousin Marc Pronostic · Updated {MAJ_EN}</p>
<h1><span class="hl" translate="no">{name}</span> Promo Code 2026</h1>
<p class="sub">Activate your <b>welcome bonus ({bk_bonus(b,'en')})</b> with the official code below. Checked and tested by Cousin Marc.</p>
<div class="codebox">{bk_logo(b, "cblogo", 64)}<div class="stamp"><span class="st-txt">Verified by CM</span></div>
<div class="lab">Official promo code</div>
<div class="code">{code}</div>
<small>Paste it in the "Promo code" field at registration</small>
<div><button class="copybtn" aria-label="Copy promo code {code}" onclick="copyCode(this,'{code}')">📋 Copy code</button></div>
</div>
<div class="btnrow">{buttons_en(b)}</div>
</div></header>
{affiche_img(b,'en')}
<main class="wrap">
<section>
<h2><span class="num">01</span> What is the {name} promo code?</h2>
<p>{bk_intro(b,'en')}</p>
<p>The promo code <b>{code}</b> is an official partner code: you enter it once at registration to activate {name}'s welcome bonus.</p>
</section>
<section>
<h2><span class="num">02</span> How to register on {name}</h2>
<p>Open {name} with the "{joinlab(b,"en","Register on the site")}" button{appnote}, choose your country and currency, paste <b>{code}</b> in the "Promo code" field before you confirm, then make your first deposit. The steps are the same on every bookmaker: see the <a href="{GUIDE_EN_SLUG}.html#register">step-by-step registration guide</a>.</p>
</section>
<section>
<h2><span class="num">03</span> {name} bonus by country</h2>
<p>With the code <b>{b['code']}</b>, the bonus is <b>{pct(b)} of your first deposit</b>{', up to 300,000 FCFA in FCFA countries' if b['slug'] in FFN300 else ''}, capped by your currency:</p>
<div class="tablecard"><table>
<thead><tr><th>Country</th><th>Maximum bonus</th><th>Code</th></tr></thead>
<tbody>{country_rows_en(b)}</tbody></table></div>
</section>
{BK_GUIDE_EN[slug](b) if slug in BK_GUIDE_EN else ""}
<section>
<h2><span class="num">04</span> Why trust me?</h2>
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">Football tipster · 100,000+ community</div></div></div>
<p style="margin-top:16px">I have been sharing football analysis for Africa for several years. {_trust_en(b)}</p>
</section>
<section>
<h2><span class="num">05</span> Frequently asked questions</h2>
<details open><summary>Is the {name} promo code {code} free?</summary><p>Yes, completely. The promo code {code} costs nothing. It only activates the maximum welcome bonus at registration.</p></details>
<details><summary>Where do I enter the promo code on {name}?</summary><p>During account creation, a "Promo code" field appears in the form. Paste {code} there before confirming. If you forget it, you cannot add it afterwards.</p></details>
{"".join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in faq_x)}
</section>
<section>
<h2><span class="num">06</span> Other bookmakers & promo codes</h2>
{bk_extra(b,'en')}
<div class="related">{related_block_en(slug)}</div>
</section>
<section style="text-align:center;border-bottom:none">
<h2 style="justify-content:center">Ready to claim your bonus?</h2>
<p style="max-width:480px;margin:10px auto 0">Sign up now with the code <b style="color:var(--gold)">{code}</b>.</p>
<div class="btnrow">{buttons_en(b)}</div>
</section>
</main>
{footer_html_en()}
{sticky_bar(b,'en')}
</body></html>"""

def index_page_en():
    return home_page("en",
        "Sports Betting Promo Codes 2026 (FFN) | Cousin Marc",
        "All sports betting promo codes 2026: 1xBet, Melbet, Paripesa, Megapari and more. 100% welcome bonus with Cousin Marc's official codes.",
        f"{BASE}/promo-codes.html", nav_en(es="codigos-promocionales.html"), (f"{BASE}/", f"{BASE}/promo-codes.html", f"{BASE}/codigos-promocionales.html", f"{BASE}/promo-codes-ar.html"), footer_html_en)

def es_slug(b): return b["name"].lower().replace(" ","")+"-codigo-promocional"

def buttons_es(b):
    out = f'<a class="cta" href="{b["site"]}" rel="sponsored nofollow">🌐 {joinlab(b,"es","Registrarse en el sitio")}</a>'
    for label, url in b["apps"]:
        icon = "🤖" if label in ("Android","Application") else "🍏"
        lab = "App" if label=="Application" else label
        out += f'<a class="cta alt" href="{url}" rel="sponsored nofollow">{icon} {lab}</a>'
    return out

def country_rows_es(b):
    rows=""
    for c,v in b["countries"]:
        ve = v.replace("jusqu'à","hasta").replace("selon devise locale","según la moneda local")
        rows += f'<tr><td>{html.escape(c)}</td><td>{html.escape(ve)}</td><td>{b["code"]}</td></tr>'
    return rows

def faq_jsonld_es(name, code):
    qs = [
        (f"¿Cuál es el código promocional de {name} en 2026?",
         f"El código promocional de {name} válido en 2026 es {code}. Introdúcelo al registrarte para desbloquear el bono de bienvenida del {pct(name, 'es', True)} en tu primer depósito."),
        (f"¿Cómo usar el código promocional {name} {code}?",
         f"Durante el registro en {name}, pega el código {code} en el campo «Código promocional». El bono se acredita automáticamente tras tu primer depósito."),
        (f"¿El código promocional de {name} es gratis?",
         f"Sí, el código {code} es 100% gratis. Solo sirve para activar el bono de bienvenida."),
    ]
    data = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in qs]}
    return json.dumps(data, ensure_ascii=False, indent=2)

def related_block_es(current):
    cards=""
    for b in BOOKMAKERS:
        if b["slug"]==current: continue
        cards += f'<a href="{es_slug(b)}.html" style="border-left:3px solid {BRAND[b["slug"]]}"><div class="bk" translate="no">{bk_logo(b, "rlogo", 28)}{b["name"]}</div><div class="cd">Código: {b["code"]}</div></a>\n'
    return cards

def footer_html_es():
    return livres_band("es") + f"""<footer><div class="wrap">
<div class="cols">
<div><h4>Navegación</h4>
<a href="codigos-promocionales.html">Códigos promo</a>
<a href="cuota-de-2.html">Cuota de 2</a>
<a href="total-par-impar.html">Total Par/Impar</a>
<a href="pronosticos.html">Pronósticos</a>
<a href="resultados.html">Resultados</a>
<a href="noticias.html">Noticias</a>
<a href="acerca-de.html">Acerca de</a>
<a href="juego-responsable.html">Juego responsable</a>
<a href="aviso-legal.html">Aviso legal</a>
<a href="index.html">Français</a>
<a href="promo-codes.html">English</a>
</div>
<div><h4>Casas de apuestas</h4>
{''.join(f'<a href="{es_slug(b)}.html">{b["name"]}</a>' for b in BOOKMAKERS)}
</div>
<div><h4>Redes</h4>
<a href="https://t.me/marc_prono" rel="nofollow">Telegram</a>
<a href="https://youtube.com/@prossport" rel="nofollow">YouTube</a>
<a href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">WhatsApp</a>
</div>
</div>
<div class="warn">⚠️ Solo mayores de 18 años. El juego implica riesgos: deudas, adicción, aislamiento. Juega de forma responsable y apuesta solo lo que puedas permitirte perder. <a href="juego-responsable.html" style="color:var(--gold)">Más información</a></div>
<p style="margin-top:18px">© 2026 Cousin Marc Pronostic · Código promocional FFN · +18 · Juega con responsabilidad</p>
</div></footer>
<script>function copyCode(btn,code){{cmCopy(code).then(function(){{var t=btn.textContent;btn.textContent="✅ ¡Copiado!";setTimeout(function(){{btn.textContent=t;}},1500);}});}}</script>"""

def bookmaker_page_es(b):
    name, code, slug = b["name"], b["code"], b["slug"]
    ess = es_slug(b); canonical = f"{BASE}/{ess}.html"
    extra = f'<script type="application/ld+json">\n{faq_jsonld_es(name, code)}\n</script>'
    alternates = (f"{BASE}/{slug}.html", f"{BASE}/{en_slug(b)}.html", canonical, f"{BASE}/{ar_slug(b)}.html")
    appnote = " o la app" if b["apps"] else ""
    return head(
        f"Código Promocional {name} 2026: {code} \u2192 {bk_bonus(b,'es')} | Cousin Marc",
        f"Código promocional {name} 2026: usa {code} al registrarte y activa tu bono ({bk_bonus(b,'es')}). Guía paso a paso por Cousin Marc.",
        canonical, extra, nav=nav_es(fr=f"{slug}.html", en=f"{en_slug(b)}.html", ar=f"{ar_slug(b)}.html"), lang="es", alternates=alternates) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Cousin Marc Pronostic · Actualizado en {MAJ_ES}</p>
<h1>Código Promocional <span class="hl" translate="no">{name}</span> 2026</h1>
<p class="sub">Activa tu <b>bono de bienvenida ({bk_bonus(b,'es')})</b> con el código oficial de abajo. Verificado y probado por Cousin Marc.</p>
<div class="codebox">{bk_logo(b, "cblogo", 64)}<div class="stamp"><span class="st-txt">Verificado por CM</span></div>
<div class="lab">Código promocional oficial</div>
<div class="code">{code}</div>
<small>Pégalo en el campo «Código promocional» al registrarte</small>
<div><button class="copybtn" aria-label="Copiar código promocional {code}" onclick="copyCode(this,'{code}')">📋 Copiar código</button></div>
</div>
<div class="btnrow">{buttons_es(b)}</div>
</div></header>
{affiche_img(b,'es')}
<main class="wrap">
<section>
<h2><span class="num">01</span> ¿Qué es el código promocional de {name}?</h2>
<p>{bk_intro(b,'es')}</p>
<p>El código promocional <b>{code}</b> es un código oficial de socio: lo introduces una sola vez al registrarte para activar el bono de bienvenida de {name}.</p>
</section>
<section>
<h2><span class="num">02</span> Cómo registrarse en {name}</h2>
<ol class="steps">
<li><b>Abre {name}</b> con el botón «{joinlab(b, "es", "Registrarse en el sitio")}»{appnote}.</li>
<li><b>Elige tu país y tu moneda</b>: el bono se adapta automáticamente.</li>
<li><b>Pega el código <span style="color:var(--gold)">{code}</span></b> en el campo «Código promocional» antes de confirmar.</li>
<li><b>Haz tu primer depósito</b>: el bono del {pct(b)} se acredita al instante.</li>
<li><b>Haz tus apuestas</b> siguiendo los pronósticos de la comunidad.</li>
</ol>
</section>
<section>
<h2><span class="num">03</span> Bono de {name} por país</h2>
<p>Con el código <b>{b['code']}</b>, el bono es del <b>{pct(b)} de tu primer depósito</b>{', hasta 300 000 FCFA en los países FCFA' if b['slug'] in FFN300 else ''}, con un tope según tu moneda:</p>
<div class="tablecard"><table>
<thead><tr><th>País</th><th>Bono máximo</th><th>Código</th></tr></thead>
<tbody>{country_rows_es(b)}</tbody></table></div>
</section>
<section>
<h2><span class="num">04</span> ¿Por qué confiar en mí?</h2>
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">Pronosticador de fútbol · comunidad de más de 95.000</div></div></div>
<p style="margin-top:16px">Llevo varios años compartiendo análisis de fútbol. Yo mismo uso {name}: probé el registro, los depósitos y los retiros con el código {code} antes de compartirlo.</p>
</section>
<section>
<h2><span class="num">05</span> Preguntas frecuentes</h2>
<details open><summary>¿El código promocional {name} {code} es gratis?</summary><p>Sí, completamente. El código {code} no cuesta nada. Solo activa el bono de bienvenida máximo al registrarte.</p></details>
<details><summary>¿Dónde introduzco el código promocional en {name}?</summary><p>Durante la creación de la cuenta aparece un campo «Código promocional» en el formulario. Pega {code} ahí antes de confirmar. Si lo olvidas, no podrás añadirlo después.</p></details>
<details><summary>¿Funciona el código en mi país?</summary><p>Sí. {code} funciona en todos los países donde {name} está disponible. Solo cambia el importe máximo del bono según tu moneda.</p></details>
</section>
<section>
<h2><span class="num">06</span> Otras casas de apuestas y códigos</h2>
{bk_extra(b,'es')}
<div class="related">{related_block_es(slug)}</div>
</section>
<section style="text-align:center;border-bottom:none">
<h2 style="justify-content:center">¿Listo para tu bono?</h2>
<p style="max-width:480px;margin:10px auto 0">Regístrate ahora con el código <b style="color:var(--gold)">{code}</b>.</p>
<div class="btnrow">{buttons_es(b)}</div>
</section>
</main>
{footer_html_es()}
{sticky_bar(b,'es')}
</body></html>"""

def index_page_es():
    return home_page("es",
        "Códigos Promocionales de Apuestas 2026 (FFN) | Cousin Marc",
        "Todos los códigos promocionales de apuestas 2026: 1xBet, Melbet, Paripesa, Megapari y más. Bono de bienvenida del 100% con los códigos oficiales de Cousin Marc.",
        f"{BASE}/codigos-promocionales.html", nav_es(), (f"{BASE}/", f"{BASE}/promo-codes.html", f"{BASE}/codigos-promocionales.html", f"{BASE}/promo-codes-ar.html"), footer_html_es)

def predictions_page_en():
    return head(
        "Football Predictions Today: Big Match Analysis | Cousin Marc",
        "Free football predictions from Cousin Marc: match analysis, odds and betting tips. Join the community for early predictions.",
        f"{BASE}/predictions.html", nav=nav_en(fr="pronostics.html", es="pronosticos.html", ar="pronostics-ar.html"), lang="en",
        alternates=(f"{BASE}/pronostics.html", f"{BASE}/predictions.html", f"{BASE}/pronosticos.html", f"{BASE}/pronostics-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">⚽ Analysis & Predictions</p>
<h1>Daily <span class="hl">Predictions</span></h1>
<p class="sub">My free football analysis. For early predictions and VIP accumulators, join my Telegram and WhatsApp community.</p>
{nav_links_html("en")}
<div class="btnrow"><a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a><a class="cta alt" href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">💬 WhatsApp</a></div>
</div></header>
<main class="wrap">
{analyses_block("en")}
<section>
<h2><span class="num">●</span> My predictions are on Telegram &amp; WhatsApp</h2>
<p>I post my daily predictions live, every day, on my Telegram and WhatsApp channels. That's where you'll find my analysis, my accumulators and my tips first. Join the community, it's free.</p>
<div class="btnrow" style="justify-content:flex-start">
<a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ Join the Telegram</a>
<a class="cta alt" href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">💬 Join the WhatsApp</a>
</div>
<div class="social" style="margin-top:22px">{social_html()}</div>
</section>
<section>
<h2><span class="num">●</span> Bet with the right promo codes</h2>
<p>Before following my predictions, open your account with one of our partner bookmakers and enjoy the welcome bonus:</p>
<div class="related">{related_block_en("")}</div>
</section>
</main>
{footer_html_en()}
</body></html>"""

def about_page_en():
    return head(
        "About Cousin Marc Pronostic",
        "Who is Cousin Marc? Football tipster for Africa, community of 100,000+ followers. Analysis, verified promo codes and bettor support.",
        f"{BASE}/about.html", nav=nav_en(fr="a-propos.html", es="acerca-de.html", ar="a-propos-ar.html"), lang="en",
        alternates=(f"{BASE}/a-propos.html", f"{BASE}/about.html", f"{BASE}/acerca-de.html", f"{BASE}/a-propos-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Who am I?</p>
<h1>About <span class="hl">Cousin Marc</span></h1>
</div></header>
<main class="wrap legalbody">
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">Football tipster · 100,000+ community</div></div></div>
<p>I'm Cousin Marc, a football tipster who's passionate about the game. For several years, I have been guiding a large community of bettors across Africa with match analysis, tips, and a selection of bookmaker deals.</p>
<h2>My mission</h2>
<p>To help you bet in a more informed way: understand the odds, choose the right platforms, take advantage of the best welcome bonuses, and do it responsibly.</p>
<h2>Why my promo codes?</h2>
<p>Every promo code shared on this site (FFN, and the bookmaker-specific codes) is personally tested before being published. I check registration, deposit and withdrawal to make sure everything works.</p>
<h2>Join the community</h2>
<p>For my early predictions and detailed analysis:</p>
<div class="social">{social_html()}</div>
<div class="note">⚠️ Sports betting involves risk. I share analysis and deals, but no prediction is guaranteed. Play responsibly.</div>
</main>
{footer_html_en()}
</body></html>"""

def responsible_gambling_page_en():
    return head(
        "Responsible Gambling | Cousin Marc Pronostic",
        "Tips to bet responsibly. Gambling should stay fun: limits, warning signs and help resources.",
        f"{BASE}/responsible-gambling.html", nav=nav_en(fr="jeu-responsable.html", es="juego-responsable.html", ar="jeu-responsable-ar.html"), lang="en",
        alternates=(f"{BASE}/jeu-responsable.html", f"{BASE}/responsible-gambling.html", f"{BASE}/juego-responsable.html", f"{BASE}/jeu-responsable-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Important</p>
<h1>Responsible <span class="hl">Gambling</span></h1>
</div></header>
<main class="wrap legalbody">
<p>Sports betting should remain entertainment, never a source of income nor a solution to financial difficulties. Here are a few essential rules.</p>
<h2>The basic rules</h2>
<ul>
<li>For adults only (18 and over).</li>
<li>Only stake what you can afford to lose.</li>
<li>Set yourself a budget and time limits, and stick to them.</li>
<li>Never bet to "win back" a loss.</li>
<li>Betting is not a way to make money regularly.</li>
</ul>
<h2>Warning signs</h2>
<ul>
<li>You bet more than planned, or with money you need.</li>
<li>You think about betting constantly.</li>
<li>You hide your bets from those close to you.</li>
<li>You bet to escape problems or stress.</li>
</ul>
<h2>Need help?</h2>
<p>If gambling becomes a problem for you or someone close to you, talk to a trusted person and reach out to a local support organization specialized in gambling addiction. Most bookmakers also offer self-limitation and self-exclusion tools in your account settings.</p>
<div class="note">Gambling should stay fun. If it no longer is, take a break.</div>
</main>
{footer_html_en()}
</body></html>"""

def odds_of_2_page_en():
    onex = next(b["site"] for b in BOOKMAKERS if b["slug"]=="code-promo-1xbet")
    faq = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in COUPON_FAQ_EN]}, ensure_ascii=False)
    return head(
        "Free 1xBet Booking Code Today: Odds of 2 | Cousin Marc",
        "Free 1xBet booking code today: my odds of 2 slip, shown here when it is available for the day, plus today's and tomorrow's big matches with my predictions. Promo code FFN.",
        f"{BASE}/odds-of-2.html", f'<script type="application/ld+json">{faq}</script>', nav=nav_en(fr="cote-de-2.html", es="cuota-de-2.html", ar="cote-2-ar.html"), lang="en",
        alternates=(f"{BASE}/cote-de-2.html", f"{BASE}/odds-of-2.html", f"{BASE}/cuota-de-2.html", f"{BASE}/cote-2-ar.html")) + f"""
<header class="hero" style="padding:30px 0 20px"><div class="wrap">
<p class="eyebrow">⚽ Free 1xBet slip of the day</p>
<h1>Odds of <span class="hl">2</span></h1>
</div></header>
<main class="wrap">
<section style="border-bottom:none;padding-top:20px">
{cote2_history_html("en","Cousin Marc Odds of 2 coupon")}
<p style="text-align:center;color:var(--mist);font-size:14px;margin-top:12px">📅 The slip appears here when it is available for the day.</p>
<div class="btnrow" style="margin-top:20px">
<a class="cta" href="{onex}" rel="sponsored nofollow" data-c2-jouer hidden>🌐 Play this coupon</a>
<a class="cta alt" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a>
</div>
</section>
<section>
<h2><span class="num">●</span> Free 1xBet booking code today</h2>
<p>The Odds of 2 is <b>my free coupon</b>: a short accumulator of matches I have analysed, with total odds around 2. The slip appears here when it is available for the day, and it is also sent on my Telegram channel. No payment, no subscription needed.</p>
<p>You can play it on 1xBet, but also on Melbet, Paripesa or WinWin: the matches are the same, only the odds change slightly from one bookmaker to another.</p>
</section>
<section>
<h2><span class="num">●</span> Today's and tomorrow's matches</h2>
<p>My full analyses of the big matches, with my prediction (analyses written in French):</p>
{_coupon_matchs_html_en()}
<p style="margin-top:10px"><a href="predictions.html" style="color:var(--gold);font-weight:700">See all my predictions →</a></p>
</section>
<section>
<h2><span class="num">●</span> How to load a booking code on 1xBet</h2>
<ul class="steps">
<li>Open the 1xBet app or website and log in.</li>
<li>Go to the <b>bet slip</b> and choose "Load booking code" (or "Coupon code").</li>
<li>Paste the code I share on Telegram and confirm: the selections are added to your ticket.</li>
<li>Check the matches and the odds, enter your stake, then place the bet.</li>
</ul>
<p>Do not confuse them: the <b>booking code</b> loads a slip, the <a href="1xbet-promo-code.html">1xBet promo code FFN</a> is used once, at registration, to get your bonus.</p>
</section>
<section>
<h2><span class="num">●</span> What about tomorrow's slip?</h2>
<p>Tomorrow's slip is never posted in advance: it appears here on the day itself, when it is available, once line-ups and odds are more reliable. Meanwhile, the analyses of tomorrow's big matches are already in the list above. To be notified as soon as it is out, join my <a href="https://t.me/marc_prono" rel="nofollow">Telegram</a>.</p>
</section>
<section>
<h2><span class="num">●</span> Free correct score tips: my opinion</h2>
<p>Many people look for "free correct score tips today". Correct scores pay big, but they are wrong most of the time, even for the best tipsters. That is why I never put one in the odds of 2. If you play one, keep a very small stake, and beware of anyone selling "sure correct scores": they do not exist.</p>
</section>
<section>
<h2><span class="num">●</span> What is the "Odds of 2"?</h2>
<p>The "Odds of 2" is an accumulator coupon whose total odds are around 2. The idea is simple: aim for a steady win by doubling your stake, with controlled risk. The slip appears here when it is available for the day. My results, won and lost, are on the <a href="results.html">results page</a>.</p>
</section>
<section>
<h2><span class="num">●</span> Frequently asked questions</h2>
{"".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in COUPON_FAQ_EN)}
</section>
<section>
<h2><span class="num">●</span> Play with the promo code</h2>
<p>Before playing the coupon, open your account with the code <b style="color:var(--gold)">FFN</b> to enjoy the welcome bonus.</p>
<div class="related">{related_block_en("")}</div>
</section>
<section style="border-bottom:none">
<div class="note">⚠️ 18+ only. No coupon is guaranteed 100%. Play responsibly and only stake what you can afford to lose.</div>
</section>
</main>
{footer_html_en()}
</body></html>"""

def article_jsonld_en(a):
    canonical=f"{BASE}/{a['slug']}.html"
    data={"@context":"https://schema.org","@type":"Article","headline":a["title"],
          "datePublished":a["date_iso"],"dateModified":a["date_iso"],
          "author":{"@type":"Person","name":"Cousin Marc"},
          "publisher":{"@type":"Organization","name":"Cousin Marc Pronostic","logo":{"@type":"ImageObject","url":"https://cousinmarc-pronostic.com/logo-cousin-marc.png"}},
          "mainEntityOfPage":canonical}
    return json.dumps(data,ensure_ascii=False,indent=2)

def article_cta_en(a):
    if a.get("cta_slug"):
        return f'<section style="text-align:center;border-bottom:none"><h2 style="justify-content:center">Take action</h2><div class="btnrow" style="margin-top:18px"><a class="cta" href="{a["cta_slug"]}.html">{a["cta_label"]}</a></div></section>'
    return '<section style="text-align:center;border-bottom:none"><h2 style="justify-content:center">My predictions of the day</h2><p style="max-width:480px;margin:10px auto 0">Find my live predictions on Telegram and WhatsApp.</p><div class="btnrow" style="margin-top:18px"><a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a><a class="cta alt" href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">💬 WhatsApp</a></div></section>'

def article_page_en(a):
    canonical=f"{BASE}/{a['slug']}.html"
    extra=f'<script type="application/ld+json">\n{article_jsonld_en(a)}\n</script>'
    return head(f"{a['title']} | Cousin Marc Pronostic", a["desc"], canonical, extra,
        nav=nav_en(fr=f"{a['fr_slug']}.html", es=f"{ARTICLE_FR2ES[a['fr_slug']]}.html", ar=f"{ARTICLE_FR2AR[a['fr_slug']]}.html"), lang="en",
        alternates=(f"{BASE}/{a['fr_slug']}.html", canonical, f"{BASE}/{ARTICLE_FR2ES[a['fr_slug']]}.html", f"{BASE}/{ARTICLE_FR2AR[a['fr_slug']]}.html"))+f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">News · {a['date_en']}</p>
<h1>{a['title']}</h1>
</div></header>
<main class="wrap article">
{a['body']}
<section style="border-bottom:none">
<h3>About the author</h3>
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">Football tipster · 100,000+ community</div></div></div>
<div class="social" style="margin-top:16px">{social_html()}</div>
</section>
{article_cta_en(a)}
</main>
{footer_html_en()}
</body></html>"""

def news_page_en():
    cards=""
    for a in sorted(ARTICLES_EN,key=lambda x:x["date_iso"],reverse=True):
        cards+=f'<a class="postcard" href="{a["slug"]}.html"><div class="date">{a["date_en"]}</div><div class="pt">{a["title"]}</div><div class="ex">{a["excerpt"]}</div><span class="more">Read the article →</span></a>\n'
    return head("Sports Betting News & Guides | Cousin Marc Pronostic",
        "Sports betting guides and news: registration, mobile money deposits and withdrawals, tips to bet on football. By Cousin Marc.",
        f"{BASE}/news.html", nav=nav_en(fr="actualites.html", es="noticias.html", ar="actualites-ar.html"), lang="en",
        alternates=(f"{BASE}/actualites.html", f"{BASE}/news.html", f"{BASE}/noticias.html", f"{BASE}/actualites-ar.html"))+f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">⚽ Guides &amp; News</p>
<h1>News <span class="hl">&amp; guides</span></h1>
<p class="sub">My guides to bet smart: registration, deposits, withdrawals and football tips.</p>
</div></header>
<main class="wrap">
<section style="border-bottom:none">
<div class="postlist">
{cards}
</div>
</section>
</main>
{footer_html_en()}
</body></html>"""

def predictions_page_es():
    return head(
        "Pronósticos de Fútbol de Hoy: Análisis de los Grandes Partidos | Cousin Marc",
        "Pronósticos de fútbol gratis de Cousin Marc: análisis de partidos, cuotas y consejos de apuestas. Únete a la comunidad para los pronósticos en primicia.",
        f"{BASE}/pronosticos.html", nav=nav_es(fr="pronostics.html", en="predictions.html", ar="pronostics-ar.html"), lang="es",
        alternates=(f"{BASE}/pronostics.html", f"{BASE}/predictions.html", f"{BASE}/pronosticos.html", f"{BASE}/pronostics-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">⚽ Análisis y Pronósticos</p>
<h1>Pronósticos <span class="hl">del día</span></h1>
<p class="sub">Mis análisis de fútbol gratis. Para los pronósticos en primicia y las combinadas VIP, únete a mi comunidad de Telegram y WhatsApp.</p>
<div class="btnrow"><a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a><a class="cta alt" href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">💬 WhatsApp</a></div>
</div></header>
<main class="wrap">
{analyses_block("es")}
<section>
<h2><span class="num">●</span> Mis pronósticos están en Telegram y WhatsApp</h2>
<p>Publico mis pronósticos del día en directo, cada día, en mis canales de Telegram y WhatsApp. Ahí encontrarás mis análisis, mis combinadas y mis consejos en primicia. Únete a la comunidad, es gratis.</p>
<div class="btnrow" style="justify-content:flex-start">
<a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ Unirse al Telegram</a>
<a class="cta alt" href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">💬 Unirse al WhatsApp</a>
</div>
<div class="social" style="margin-top:22px">{social_html()}</div>
</section>
<section>
<h2><span class="num">●</span> Apuesta con los códigos correctos</h2>
<p>Antes de seguir mis pronósticos, abre tu cuenta en una de nuestras casas de apuestas asociadas y aprovecha el bono de bienvenida:</p>
<div class="related">{related_block_es("")}</div>
</section>
</main>
{footer_html_es()}
</body></html>"""

def about_page_es():
    return head(
        "Acerca de Cousin Marc Pronostic",
        "¿Quién es Cousin Marc? Pronosticador de fútbol, comunidad de más de 95.000 seguidores. Análisis, códigos promocionales verificados y apoyo a los apostadores.",
        f"{BASE}/acerca-de.html", nav=nav_es(fr="a-propos.html", en="about.html", ar="a-propos-ar.html"), lang="es",
        alternates=(f"{BASE}/a-propos.html", f"{BASE}/about.html", f"{BASE}/acerca-de.html", f"{BASE}/a-propos-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">¿Quién soy?</p>
<h1>Acerca de <span class="hl">Cousin Marc</span></h1>
</div></header>
<main class="wrap legalbody">
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">Pronosticador de fútbol · comunidad de más de 95.000</div></div></div>
<p>Soy Cousin Marc, pronosticador apasionado del fútbol. Desde hace varios años, acompaño a una amplia comunidad de apostadores con análisis de partidos, consejos y una selección de ofertas de casas de apuestas.</p>
<h2>Mi misión</h2>
<p>Ayudarte a apostar de forma más informada: entender las cuotas, elegir las plataformas adecuadas, aprovechar los mejores bonos de bienvenida y hacerlo de manera responsable.</p>
<h2>¿Por qué mis códigos promocionales?</h2>
<p>Cada código promocional compartido en este sitio (FFN y los códigos específicos por casa) se prueba personalmente antes de publicarse. Verifico el registro, el depósito y el retiro para asegurarme de que todo funciona.</p>
<h2>Únete a la comunidad</h2>
<p>Para mis pronósticos en primicia y mis análisis detallados:</p>
<div class="social">{social_html()}</div>
<div class="note">⚠️ Las apuestas deportivas implican riesgos. Comparto análisis y ofertas, pero ningún pronóstico está garantizado. Juega de forma responsable.</div>
</main>
{footer_html_es()}
</body></html>"""

def responsible_gambling_page_es():
    return head(
        "Juego Responsable | Cousin Marc Pronostic",
        "Consejos para apostar de forma responsable. El juego debe seguir siendo un placer: límites, señales de alerta y recursos de ayuda.",
        f"{BASE}/juego-responsable.html", nav=nav_es(fr="jeu-responsable.html", en="responsible-gambling.html", ar="jeu-responsable-ar.html"), lang="es",
        alternates=(f"{BASE}/jeu-responsable.html", f"{BASE}/responsible-gambling.html", f"{BASE}/juego-responsable.html", f"{BASE}/jeu-responsable-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Importante</p>
<h1>Juego <span class="hl">responsable</span></h1>
</div></header>
<main class="wrap legalbody">
<p>Las apuestas deportivas deben seguir siendo un entretenimiento, nunca una fuente de ingresos ni una solución a dificultades económicas. Aquí tienes algunas reglas esenciales.</p>
<h2>Las reglas básicas</h2>
<ul>
<li>Solo para mayores de edad (18 años o más).</li>
<li>Apuesta solo lo que puedas permitirte perder.</li>
<li>Fíjate un presupuesto y límites de tiempo, y respétalos.</li>
<li>Nunca apuestes para «recuperar» una pérdida.</li>
<li>Apostar no es una forma de ganar dinero de manera regular.</li>
</ul>
<h2>Señales de alerta</h2>
<ul>
<li>Apuestas más de lo previsto, o con dinero que necesitas.</li>
<li>Piensas en apostar constantemente.</li>
<li>Ocultas tus apuestas a tus seres queridos.</li>
<li>Apuestas para escapar de problemas o del estrés.</li>
</ul>
<h2>¿Necesitas ayuda?</h2>
<p>Si el juego se convierte en un problema para ti o para alguien cercano, háblalo con una persona de confianza y acude a una organización local de ayuda especializada en la adicción al juego. La mayoría de las casas de apuestas también ofrecen herramientas de autolimitación y autoexclusión en los ajustes de tu cuenta.</p>
<div class="note">El juego debe seguir siendo un placer. Si ya no lo es, haz una pausa.</div>
</main>
{footer_html_es()}
</body></html>"""

def cuota_de_2_page_es():
    onex = next(b["site"] for b in BOOKMAKERS if b["slug"]=="code-promo-1xbet")
    return head(
        "Cuota de 2 del día: el boleto de Cousin Marc",
        "El boleto Cuota de 2 del día de Cousin Marc: una apuesta combinada con una cuota cercana a 2, que se muestra aquí cuando está disponible para el día. Código promocional FFN.",
        f"{BASE}/cuota-de-2.html", nav=nav_es(fr="cote-de-2.html", en="odds-of-2.html", ar="cote-2-ar.html"), lang="es",
        alternates=(f"{BASE}/cote-de-2.html", f"{BASE}/odds-of-2.html", f"{BASE}/cuota-de-2.html", f"{BASE}/cote-2-ar.html")) + f"""
<header class="hero" style="padding:30px 0 20px"><div class="wrap">
<p class="eyebrow">⚽ Boleto del día</p>
<h1>Cuota de <span class="hl">2</span></h1>
</div></header>
<main class="wrap">
<section style="border-bottom:none;padding-top:20px">
{cote2_history_html("es","Boleto Cuota de 2 de Cousin Marc")}
<p style="text-align:center;color:var(--mist);font-size:14px;margin-top:12px">📅 El boleto se muestra aquí cuando está disponible para el día.</p>
<div class="btnrow" style="margin-top:20px">
<a class="cta" href="{onex}" rel="sponsored nofollow" data-c2-jouer hidden>🌐 Jugar este boleto</a>
<a class="cta alt" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a>
</div>
</section>
<section>
<h2><span class="num">●</span> ¿Qué es la «Cuota de 2»?</h2>
<p>La «Cuota de 2» es un boleto combinado cuya cuota total ronda el 2. La idea es sencilla: buscar una ganancia regular duplicando tu apuesta, con un riesgo controlado. El boleto se muestra aquí cuando está disponible para el día.</p>
</section>
<section>
<h2><span class="num">●</span> Juega con el código promocional</h2>
<p>Antes de jugar el boleto, abre tu cuenta con el código <b style="color:var(--gold)">FFN</b> para aprovechar el bono de bienvenida.</p>
<div class="related">{related_block_es("")}</div>
</section>
<section style="border-bottom:none">
<div class="note">⚠️ Solo mayores de 18 años. Ningún boleto está garantizado al 100%. Juega de forma responsable y apuesta solo lo que puedas permitirte perder.</div>
</section>
</main>
{footer_html_es()}
</body></html>"""

def article_jsonld_es(a):
    canonical=f"{BASE}/{a['slug']}.html"
    data={"@context":"https://schema.org","@type":"Article","headline":a["title"],
          "datePublished":a["date_iso"],"dateModified":a["date_iso"],
          "author":{"@type":"Person","name":"Cousin Marc"},
          "publisher":{"@type":"Organization","name":"Cousin Marc Pronostic","logo":{"@type":"ImageObject","url":"https://cousinmarc-pronostic.com/logo-cousin-marc.png"}},
          "mainEntityOfPage":canonical}
    return json.dumps(data,ensure_ascii=False,indent=2)

def article_cta_es(a):
    if a.get("cta_slug"):
        return f'<section style="text-align:center;border-bottom:none"><h2 style="justify-content:center">Pasa a la acción</h2><div class="btnrow" style="margin-top:18px"><a class="cta" href="{a["cta_slug"]}.html">{a["cta_label"]}</a></div></section>'
    return '<section style="text-align:center;border-bottom:none"><h2 style="justify-content:center">Mis pronósticos del día</h2><p style="max-width:480px;margin:10px auto 0">Encuentra mis pronósticos en directo en Telegram y WhatsApp.</p><div class="btnrow" style="margin-top:18px"><a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a><a class="cta alt" href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">💬 WhatsApp</a></div></section>'

def article_page_es(a):
    canonical=f"{BASE}/{a['slug']}.html"
    extra=f'<script type="application/ld+json">\n{article_jsonld_es(a)}\n</script>'
    en_eq = ARTICLE_FR2EN[a['fr_slug']]
    return head(f"{a['title']} | Cousin Marc Pronostic", a["desc"], canonical, extra,
        nav=nav_es(fr=f"{a['fr_slug']}.html", en=f"{en_eq}.html", ar=f"{ARTICLE_FR2AR[a['fr_slug']]}.html"), lang="es",
        alternates=(f"{BASE}/{a['fr_slug']}.html", f"{BASE}/{en_eq}.html", canonical, f"{BASE}/{ARTICLE_FR2AR[a['fr_slug']]}.html"))+f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Noticias · {a['date_es']}</p>
<h1>{a['title']}</h1>
</div></header>
<main class="wrap article">
{a['body']}
<section style="border-bottom:none">
<h3>Sobre el autor</h3>
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">Pronosticador de fútbol · comunidad de más de 95.000</div></div></div>
<div class="social" style="margin-top:16px">{social_html()}</div>
</section>
{article_cta_es(a)}
</main>
{footer_html_es()}
</body></html>"""

def news_page_es():
    cards=""
    for a in sorted(ARTICLES_ES,key=lambda x:x["date_iso"],reverse=True):
        cards+=f'<a class="postcard" href="{a["slug"]}.html"><div class="date">{a["date_es"]}</div><div class="pt">{a["title"]}</div><div class="ex">{a["excerpt"]}</div><span class="more">Leer el artículo →</span></a>\n'
    return head("Noticias y Guías de Apuestas | Cousin Marc Pronostic",
        "Guías y noticias de apuestas deportivas: registro, depósitos y retiros, consejos para apostar al fútbol. Por Cousin Marc.",
        f"{BASE}/noticias.html", nav=nav_es(fr="actualites.html", en="news.html", ar="actualites-ar.html"), lang="es",
        alternates=(f"{BASE}/actualites.html", f"{BASE}/news.html", f"{BASE}/noticias.html", f"{BASE}/actualites-ar.html"))+f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">⚽ Guías y Noticias</p>
<h1>Noticias <span class="hl">y guías</span></h1>
<p class="sub">Mis guías para apostar con cabeza: registro, depósitos, retiros y consejos de fútbol.</p>
</div></header>
<main class="wrap">
<section style="border-bottom:none">
<div class="postlist">
{cards}
</div>
</section>
</main>
{footer_html_es()}
</body></html>"""

def ar_slug(b): return b["name"].lower().replace(" ","")+"-promo-ar"

# ===== PAGE PAYS EN ARABE : TCHAD (l'arabe y est langue officielle, franc CFA comme au Cameroun) =====
TCHAD_AR_SLUG = "promo-codes-tchad-ar"

def country_page_tchad_ar():
    rows = ""
    for sl in CTY_EN_BOOKS:
        b = _bk(sl)
        bonus = B300["ar"] if sl in FFN300 else bk_bonus(b, "ar")
        rows += (f'<tr><td><a href="{ar_slug(b)}.html" style="color:{BRAND[sl]};font-weight:800" translate="no">{b["name"]}</a></td>'
                 f'<td>{bonus}</td><td><b>{b["code"]}</b></td></tr>')
    kick = "".join(f"<tr><td>{a}</td><td>{e}</td><td><b>{l}</b></td></tr>" for a, e, l in (
        ("دوري أبطال أوروبا (مباراة المساء)", "21:00 (باريس)", "21:00"),
        ("دوري أبطال أوروبا (المباراة المبكرة)", "18:45 (باريس)", "18:45"),
        ("الدوري الإنجليزي (السبت بعد الظهر)", "15:00 (لندن)", "16:00"),
        ("الدوري الإنجليزي (الأحد)", "16:30 (لندن)", "17:30")))
    qs = [
        ("ما هو أفضل رمز ترويجي للمراهنات في تشاد سنة 2026؟", "رمز Cousin Marc هو FFN: يعطيك مكافأة 300% على أول إيداع في 1xBet وMelbet وParipesa وWinWin وMegapari، حتى 300 000 فرنك CFA. يُكتب مرة واحدة فقط عند التسجيل."),
        ("كيف أودع بـ Airtel Money أو Moov Money في تشاد؟", "اختر تشاد والفرنك CFA (XAF) عند التسجيل، ثم افتح صفحة الإيداع: طرق الدفع المتاحة في تشاد تظهر هناك. أودع واسحب دائمًا بنفس الرقم المسجل في حسابك."),
        ("في أي ساعة تُلعب مباريات دوري أبطال أوروبا في تشاد؟", "من نوفمبر إلى مارس، مباراة الساعة 21:00 في باريس تبدأ الساعة 21:00 في انجامينا، لأن تشاد على نفس توقيت باريس ودوالا في الشتاء."),
        ("هل يعمل الرمز الترويجي FFN في تشاد؟", "نعم، إذا قبل الموقع التسجيل من تشاد بالفرنك CFA، فإن الرمز والمكافأة يعملان. الحد الأقصى للمكافأة هو نفسه كما في الكاميرون لأن العملة واحدة."),
    ]
    faq = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qs]}, ensure_ascii=False)
    return head("رمز ترويجي 1xBet تشاد 2026: مكافأة 300% وAirtel Money | كوزين مارك",
        "أفضل الرموز الترويجية للمراهنات في تشاد 2026: 1xBet وMelbet وParipesa و1win. مكافأة 300% حتى 300 000 فرنك CFA مع الرمز الترويجي FFN، والإيداع بـ Airtel Money وMoov Money. دليل كوزين مارك.",
        f"{BASE}/{TCHAD_AR_SLUG}.html", f'<script type="application/ld+json">{faq}</script>', nav=nav_ar(), lang="ar") + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">⚽ المراهنات الرياضية في تشاد · تحديث نوفمبر 2026</p>
<h1>رموز ترويجية للمراهنات في <span class="hl">تشاد</span> 2026</h1>
<p class="sub">أفضل مواقع المراهنة للاعبين في تشاد، مكافأة الترحيب في كل موقع والرمز الذي تستعمله. الإيداع بـ Airtel Money وMoov Money وبالفرنك CFA.</p>
<div class="btnrow"><a class="cta" href="#bookmakers">شاهد الرموز</a><a class="cta alt" href="https://t.me/marc_prono" rel="nofollow">✈️ تيليغرام</a></div>
</div></header>
<main class="wrap">
<section id="bookmakers" style="padding-top:16px">
<h2><span class="num">01</span> الرموز الترويجية في تشاد: الجدول</h2>
<div class="tablecard"><table>
<thead><tr><th>الموقع</th><th>مكافأة الترحيب</th><th>الرمز</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:12px">التوفر يختلف من موقع لآخر: إذا قبل الموقع تسجيلك من تشاد بالفرنك CFA، فالرمز يعمل. تحقق دائمًا من القوانين المعمول بها في بلدك قبل المراهنة.</p>
</section>
<section id="football">
<h2><span class="num">02</span> كرة القدم والمراهنات في تشاد</h2>
<p>في تشاد، اللغتان الرسميتان هما <b>العربية والفرنسية</b>، ولذلك أكتب لك هذا الدليل بالعربية (وهو متوفر أيضًا <a href="paris-sportifs-tchad.html" hreflang="fr">بالفرنسية</a>). يتابع المشجعون في <b>انجامينا وأبشي ومندو وسار</b> منتخب <b>الساو</b> بكل حماس، لكن أكثر المباريات التي يراهنون عليها هي مباريات الدوري الإنجليزي ودوري أبطال أوروبا والدوري الإسباني.</p>
<p>تشاد تستعمل <b>الفرنك CFA (XAF)</b> مثل الكاميرون: نفس العملة ونفس حدود المكافأة، ونفس التوقيت تقريبًا. لذلك تصلح لك كل توقعاتي وقسائمي اليومية كما هي.</p>
<p>الدفع بالهاتف هو الأكثر استعمالًا: <b>Airtel Money</b> و<b>Moov Money</b> هما الطريقتان المعتادتان للإيداع والسحب.</p>
</section>
<section>
<h2><span class="num">03</span> كيف تفتح حسابًا من تشاد</h2>
<ol class="steps">
<li><b>اختر موقعًا</b> من الجدول أعلاه.</li>
<li><b>اختر تشاد</b> كبلد و<b>الفرنك CFA (XAF)</b> كعملة: من الصعب تغيير العملة بعد ذلك.</li>
<li><b>اكتب الرمز الترويجي</b> (FFN في 1xBet وMelbet وParipesa وWinWin وMegapari) قبل التأكيد: بدون رمز لا توجد مكافأة.</li>
<li><b>قم بأول إيداع</b>: تُضاف مكافأة الترحيب تلقائيًا.</li>
</ol>
<div class="note">⚠️ استعمل معلوماتك الحقيقية (الاسم، تاريخ الميلاد، رقم الهاتف). الحساب الذي لا يطابق بطاقة هويتك قد يُحظر عند السحب.</div>
</section>
<section>
<h2><span class="num">04</span> الإيداع والسحب في تشاد</h2>
<div class="tablecard"><table>
<thead><tr><th>طريقة الدفع</th><th>الاستعمال</th></tr></thead>
<tbody><tr><td>Airtel Money</td><td>إيداع وسحب</td></tr><tr><td>Moov Money</td><td>إيداع وسحب</td></tr><tr><td>بطاقات / عملات رقمية (USDT)</td><td>حسب الموقع</td></tr></tbody></table></div>
<p style="margin-top:12px">اسحب دائمًا بنفس الطريقة التي أودعت بها. طرق الدفع قد تتغير: تحقق من صفحة الإيداع في موقعك قبل أن تودع.</p>
</section>
<section>
<h2><span class="num">05</span> نصائحي للمراهنة من تشاد</h2>
<ul class="steps">
<li>أودع واسحب <b>بنفس رقم Airtel أو Moov</b> المسجل في حسابك: السحب يعود إلى هذا الرقم.</li>
<li>ابدأ بمبالغ صغيرة، ولا تراهن أبدًا بمال تحتاجه.</li>
<li>من نوفمبر إلى مارس، مباراة دوري الأبطال الساعة 21:00 في باريس تبدأ الساعة 21:00 في انجامينا.</li>
</ul>
</section>
<section id="kick-off">
<h2><span class="num">06</span> في أي ساعة تُلعب المباريات الكبرى في تشاد؟</h2>
<p>التوقيت في انجامينا من نوفمبر إلى مارس:</p>
<div class="tablecard"><table>
<thead><tr><th>المباراة</th><th>توقيت أوروبا</th><th>توقيت تشاد</th></tr></thead>
<tbody>{kick}</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:10px">تنتقل أوروبا إلى التوقيت الصيفي في آخر أحد من مارس: تبدأ المباريات الأوروبية عندها قبل ساعة بالنسبة لك.</p>
<p>توقعاتي للمباريات الكبرى: <a href="pronostics-ar.html">صفحة التوقعات</a> · قسيمة اليوم المجانية: <a href="cote-2-ar.html">رهان بضعف 2</a>.</p>
</section>
<section>
<h2><span class="num">07</span> أسئلة شائعة: الرموز الترويجية في تشاد</h2>
{''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in qs)}
</section>
<div class="note">التوقع ليس مضمونًا أبدًا. لا تراهن إلا بما يمكنك تحمّل خسارته. +18</div>
</main>
{footer_html_ar()}
</body></html>"""

def buttons_ar(b):
    out = f'<a class="cta" href="{b["site"]}" rel="sponsored nofollow">🌐 {joinlab(b,"ar","التسجيل في الموقع")}</a>'
    for label, url in b["apps"]:
        icon = "🤖" if label in ("Android","Application") else "🍏"
        lab = "تطبيق" if label=="Application" else label
        out += f'<a class="cta alt" href="{url}" rel="sponsored nofollow">{icon} {lab}</a>'
    return out

def country_rows_ar(b):
    rows=""
    for c,v in b["countries"]:
        ve = v.replace("jusqu'à","حتى").replace("selon devise locale","حسب العملة المحلية")
        rows += f'<tr><td>{html.escape(c)}</td><td>{html.escape(ve)}</td><td>{b["code"]}</td></tr>'
    return rows

def faq_jsonld_ar(name, code):
    qs = [
        (f"ما هو الرمز الترويجي لـ {name} في 2026؟",
         f"الرمز الترويجي لـ {name} الصالح في 2026 هو {code}. أدخله عند التسجيل لتفعيل مكافأة الترحيب بنسبة {pct(name, 'ar', True)} على إيداعك الأول."),
        (f"كيف أستخدم الرمز الترويجي {name} {code}؟",
         f"أثناء التسجيل في {name}، الصق الرمز {code} في حقل «الرمز الترويجي». تُضاف المكافأة تلقائيًا بعد إيداعك الأول."),
        (f"هل الرمز الترويجي لـ {name} مجاني؟",
         f"نعم، الرمز {code} مجاني 100%. يُستخدم فقط لتفعيل مكافأة الترحيب."),
    ]
    data = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in qs]}
    return json.dumps(data, ensure_ascii=False, indent=2)

def related_block_ar(current):
    cards=""
    for b in BOOKMAKERS:
        if b["slug"]==current: continue
        cards += f'<a href="{ar_slug(b)}.html" style="border-right:3px solid {BRAND[b["slug"]]}"><div class="bk" translate="no">{bk_logo(b, "rlogo", 28)}{b["name"]}</div><div class="cd">الرمز: {b["code"]}</div></a>\n'
    return cards

def footer_html_ar():
    return livres_band("ar") + f"""<footer><div class="wrap">
<div class="cols">
<div><h4>التنقّل</h4>
<a href="promo-codes-ar.html">رموز ترويجية</a>
<a href="cote-2-ar.html">رهان بضعف 2</a>
<a href="total-pair-impair-ar.html">إجمالي زوجي/فردي</a>
<a href="pronostics-ar.html">توقعات</a>
<a href="resultats-ar.html">النتائج</a>
<a href="actualites-ar.html">أخبار</a>
<a href="a-propos-ar.html">من نحن</a>
<a href="promo-codes-tchad-ar.html">الرموز في تشاد</a>
<a href="jeu-responsable-ar.html">المراهنة المسؤولة</a>
<a href="mentions-legales-ar.html">الإشعار القانوني</a>
<a href="index.html">Français</a>
<a href="promo-codes.html">English</a>
</div>
<div><h4>المراهنات</h4>
{''.join(f'<a href="{ar_slug(b)}.html">{b["name"]}</a>' for b in BOOKMAKERS)}
</div>
<div><h4>الشبكات</h4>
<a href="https://t.me/marc_prono" rel="nofollow">Telegram</a>
<a href="https://youtube.com/@prossport" rel="nofollow">YouTube</a>
<a href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">WhatsApp</a>
</div>
</div>
<div class="warn">⚠️ للبالغين فقط (18 عامًا فأكثر). المراهنة تنطوي على مخاطر: ديون، إدمان، عزلة. العب بمسؤولية وراهن فقط بما يمكنك تحمّل خسارته. <a href="jeu-responsable-ar.html" style="color:var(--gold)">اعرف المزيد</a></div>
<p style="margin-top:18px">© 2026 كوزين مارك (Cousin Marc Pronostic) · الرمز الترويجي FFN · +18 · العب بمسؤولية</p>
</div></footer>
<script>function copyCode(btn,code){{cmCopy(code).then(function(){{var t=btn.textContent;btn.textContent="✅ تم النسخ!";setTimeout(function(){{btn.textContent=t;}},1500);}});}}</script>"""

def bookmaker_page_ar(b):
    name, code, slug = b["name"], b["code"], b["slug"]
    ars = ar_slug(b); canonical = f"{BASE}/{ars}.html"
    extra = f'<script type="application/ld+json">\n{faq_jsonld_ar(name, code)}\n</script>'
    alternates = (f"{BASE}/{slug}.html", f"{BASE}/{en_slug(b)}.html", f"{BASE}/{es_slug(b)}.html", canonical)
    appnote = " أو التطبيق" if b["apps"] else ""
    return head(
        f"الرمز الترويجي {name} 2026: {code} \u2190 {bk_bonus(b,'ar')} | Cousin Marc",
        f"الرمز الترويجي {name} 2026: استخدم {code} عند التسجيل وفعّل مكافأتك ({bk_bonus(b,'ar')}). دليل خطوة بخطوة من Cousin Marc.",
        canonical, extra, nav=nav_ar(fr=f"{slug}.html", en=f"{en_slug(b)}.html", es=f"{es_slug(b)}.html"), lang="ar", alternates=alternates) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Cousin Marc Pronostic · تحديث {MAJ_AR}</p>
<h1>الرمز الترويجي <span class="hl" translate="no">{name}</span> 2026</h1>
<p class="sub">فعّل <b>مكافأة الترحيب ({bk_bonus(b,'ar')})</b> بالرمز الرسمي أدناه. مُتحقَّق منه ومُجرَّب من Cousin Marc.</p>
<div class="codebox">{bk_logo(b, "cblogo", 64)}<div class="stamp"><span class="st-txt">موثّق من CM</span></div>
<div class="lab">الرمز الترويجي الرسمي</div>
<div class="code">{code}</div>
<small>الصقه في حقل «الرمز الترويجي» عند التسجيل</small>
<div><button class="copybtn" aria-label="نسخ الرمز الترويجي {code}" onclick="copyCode(this,'{code}')">📋 نسخ الرمز</button></div>
</div>
<div class="btnrow">{buttons_ar(b)}</div>
</div></header>
{affiche_img(b,'ar')}
<main class="wrap">
<section>
<h2><span class="num">01</span> ما هو الرمز الترويجي لـ {name}؟</h2>
<p>{bk_intro(b,'ar')}</p>
<p>الرمز الترويجي <b>{code}</b> هو رمز شريك رسمي: تُدخله مرة واحدة عند التسجيل لتفعيل مكافأة الترحيب من {name}.</p>
</section>
<section>
<h2><span class="num">02</span> كيفية التسجيل في {name}</h2>
<ol class="steps">
<li><b>افتح {name}</b> عبر زر «{joinlab(b, "ar", "التسجيل في الموقع")}»{appnote}.</li>
<li><b>اختر بلدك وعملتك</b> — تتكيّف المكافأة تلقائيًا.</li>
<li><b>الصق الرمز <span style="color:var(--gold)">{code}</span></b> في حقل «الرمز الترويجي» قبل التأكيد.</li>
<li><b>قم بإيداعك الأول</b>: تُضاف مكافأة {pct(b)} فورًا.</li>
<li><b>ضع رهاناتك</b> باتباع توقعات المجتمع.</li>
</ol>
</section>
<section>
<h2><span class="num">03</span> مكافأة {name} حسب البلد</h2>
<p>المكافأة تساوي <b>{pct(b)} من إيداعك الأول</b>، بحد أقصى حسب عملتك:</p>
<div class="tablecard"><table>
<thead><tr><th>البلد</th><th>الحد الأقصى للمكافأة</th><th>الرمز</th></tr></thead>
<tbody>{country_rows_ar(b)}</tbody></table></div>
</section>
<section>
<h2><span class="num">04</span> لماذا تثق بي؟</h2>
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">خبير توقعات كرة القدم · مجتمع من أكثر من 100,000</div></div></div>
<p style="margin-top:16px">أشارك تحليلات كرة القدم منذ سنوات. أستخدم {name} بنفسي: جرّبت التسجيل والإيداع والسحب بالرمز {code} قبل مشاركته.</p>
</section>
<section>
<h2><span class="num">05</span> الأسئلة الشائعة</h2>
<details open><summary>هل الرمز الترويجي {name} {code} مجاني؟</summary><p>نعم، تمامًا. الرمز {code} لا يكلّف شيئًا. يفعّل فقط أقصى مكافأة ترحيب عند التسجيل.</p></details>
<details><summary>أين أُدخل الرمز الترويجي في {name}؟</summary><p>أثناء إنشاء الحساب يظهر حقل «الرمز الترويجي» في النموذج. الصق {code} هناك قبل التأكيد. إذا نسيته، لا يمكنك إضافته لاحقًا.</p></details>
<details><summary>هل يعمل الرمز في بلدي؟</summary><p>نعم. يعمل {code} في كل البلدان التي يتوفر فيها {name}. يتغيّر فقط الحد الأقصى للمكافأة حسب عملتك.</p></details>
</section>
<section>
<h2><span class="num">06</span> مراهنات ورموز أخرى</h2>
{bk_extra(b,'ar')}
<div class="related">{related_block_ar(slug)}</div>
</section>
<section style="text-align:center;border-bottom:none">
<h2 style="justify-content:center">جاهز للحصول على مكافأتك؟</h2>
<p style="max-width:480px;margin:10px auto 0">سجّل الآن بالرمز <b style="color:var(--gold)">{code}</b>.</p>
<div class="btnrow">{buttons_ar(b)}</div>
</section>
</main>
{footer_html_ar()}
{sticky_bar(b,'ar')}
</body></html>"""

def index_page_ar():
    return home_page("ar",
        "رموز ترويجية للمراهنات 2026 (FFN) | Cousin Marc",
        "كل الرموز الترويجية للمراهنات الرياضية 2026: 1xBet، Melbet، Paripesa، Megapari والمزيد. مكافأة ترحيب 100% مع رموز Cousin Marc الرسمية.",
        f"{BASE}/promo-codes-ar.html", nav_ar(), (f"{BASE}/", f"{BASE}/promo-codes.html", f"{BASE}/codigos-promocionales.html", f"{BASE}/promo-codes-ar.html"), footer_html_ar)

def predictions_page_ar():
    return head(
        "توقعات كرة القدم اليوم: تحليل المباريات الكبرى | Cousin Marc",
        "توقعات كرة القدم المجانية من Cousin Marc: تحليل المباريات، الاحتمالات ونصائح المراهنة. انضم إلى المجتمع للحصول على التوقعات حصريًا.",
        f"{BASE}/pronostics-ar.html", nav=nav_ar(fr="pronostics.html", en="predictions.html", es="pronosticos.html"), lang="ar",
        alternates=(f"{BASE}/pronostics.html", f"{BASE}/predictions.html", f"{BASE}/pronosticos.html", f"{BASE}/pronostics-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">⚽ تحليلات وتوقعات</p>
<h1>توقعات <span class="hl">اليوم</span></h1>
<p class="sub">تحليلاتي المجانية لكرة القدم. للحصول على التوقعات حصريًا والمركّبات VIP، انضم إلى مجتمعي على Telegram وWhatsApp.</p>
<div class="btnrow"><a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a><a class="cta alt" href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">💬 WhatsApp</a></div>
</div></header>
<main class="wrap">
{analyses_block("ar")}
<section>
<h2><span class="num">●</span> توقعاتي على Telegram وWhatsApp</h2>
<p>أنشر توقعاتي اليومية مباشرةً، كل يوم، على قنواتي في Telegram وWhatsApp. هناك تجد تحليلاتي ومركّباتي ونصائحي حصريًا. انضم إلى المجتمع، إنه مجاني.</p>
<div class="btnrow" style="justify-content:flex-end">
<a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ الانضمام إلى Telegram</a>
<a class="cta alt" href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">💬 الانضمام إلى WhatsApp</a>
</div>
<div class="social" style="margin-top:22px">{social_html()}</div>
</section>
<section>
<h2><span class="num">●</span> راهن بالرموز الصحيحة</h2>
<p>قبل متابعة توقعاتي، افتح حسابك في إحدى مواقع المراهنة الشريكة واستفد من مكافأة الترحيب:</p>
<div class="related">{related_block_ar("")}</div>
</section>
</main>
{footer_html_ar()}
</body></html>"""

def about_page_ar():
    return head(
        "من نحن - Cousin Marc Pronostic",
        "من هو Cousin Marc؟ خبير توقعات كرة القدم، مجتمع من أكثر من 100,000 متابع. تحليلات، رموز ترويجية مُتحقَّق منها ومرافقة المراهنين.",
        f"{BASE}/a-propos-ar.html", nav=nav_ar(fr="a-propos.html", en="about.html", es="acerca-de.html"), lang="ar",
        alternates=(f"{BASE}/a-propos.html", f"{BASE}/about.html", f"{BASE}/acerca-de.html", f"{BASE}/a-propos-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">من أنا؟</p>
<h1>من نحن · <span class="hl">Cousin Marc</span></h1>
</div></header>
<main class="wrap legalbody">
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">خبير توقعات كرة القدم · مجتمع من أكثر من 100,000</div></div></div>
<p>أنا Cousin Marc، خبير توقعات شغوف بكرة القدم. منذ سنوات، أرافق مجتمعًا واسعًا من المراهنين بتحليلات المباريات والنصائح ومجموعة مختارة من عروض المراهنات.</p>
<h2>مهمتي</h2>
<p>مساعدتك على المراهنة بطريقة أكثر وعيًا: فهم الاحتمالات، اختيار المنصات المناسبة، الاستفادة من أفضل مكافآت الترحيب، والقيام بذلك بمسؤولية.</p>
<h2>لماذا رموزي الترويجية؟</h2>
<p>كل رمز ترويجي يُشارَك على هذا الموقع (FFN والرموز الخاصة بكل موقع) يُجرَّب شخصيًا قبل نشره. أتحقق من التسجيل والإيداع والسحب للتأكد من أن كل شيء يعمل.</p>
<h2>انضم إلى المجتمع</h2>
<p>للحصول على توقعاتي حصريًا وتحليلاتي المفصّلة:</p>
<div class="social">{social_html()}</div>
<div class="note">⚠️ المراهنات الرياضية تنطوي على مخاطر. أشارك تحليلات وعروضًا، لكن لا يوجد توقّع مضمون. العب بمسؤولية.</div>
</main>
{footer_html_ar()}
</body></html>"""

def responsible_gambling_page_ar():
    return head(
        "المراهنة المسؤولة | Cousin Marc Pronostic",
        "نصائح للمراهنة بمسؤولية. يجب أن يبقى اللعب متعة: الحدود، علامات التحذير وموارد المساعدة.",
        f"{BASE}/jeu-responsable-ar.html", nav=nav_ar(fr="jeu-responsable.html", en="responsible-gambling.html", es="juego-responsable.html"), lang="ar",
        alternates=(f"{BASE}/jeu-responsable.html", f"{BASE}/responsible-gambling.html", f"{BASE}/juego-responsable.html", f"{BASE}/jeu-responsable-ar.html")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">مهم</p>
<h1>المراهنة <span class="hl">المسؤولة</span></h1>
</div></header>
<main class="wrap legalbody">
<p>يجب أن تبقى المراهنات الرياضية ترفيهًا، لا مصدر دخل ولا حلًّا للصعوبات المالية. إليك بعض القواعد الأساسية.</p>
<h2>القواعد الأساسية</h2>
<ul>
<li>للبالغين فقط (18 عامًا فأكثر).</li>
<li>راهن فقط بما يمكنك تحمّل خسارته.</li>
<li>حدّد ميزانية وحدودًا زمنية، والتزم بها.</li>
<li>لا تراهن أبدًا لـ«تعويض» خسارة.</li>
<li>المراهنة ليست وسيلة لكسب المال بانتظام.</li>
</ul>
<h2>علامات التحذير</h2>
<ul>
<li>تراهن أكثر مما خطّطت، أو بمال تحتاجه.</li>
<li>تفكّر في المراهنة باستمرار.</li>
<li>تخفي رهاناتك عن المقرّبين منك.</li>
<li>تراهن للهروب من المشاكل أو التوتر.</li>
</ul>
<h2>تحتاج مساعدة؟</h2>
<p>إذا أصبحت المراهنة مشكلة لك أو لشخص قريب، تحدّث مع شخص تثق به وتواصل مع جهة محلية متخصصة في إدمان المقامرة. توفّر معظم مواقع المراهنة أيضًا أدوات للحد الذاتي والاستبعاد الذاتي في إعدادات حسابك.</p>
<div class="note">يجب أن يبقى اللعب متعة. إذا لم يعد كذلك، خذ استراحة.</div>
</main>
{footer_html_ar()}
</body></html>"""

def cote_de_2_page_ar():
    onex = next(b["site"] for b in BOOKMAKERS if b["slug"]=="code-promo-1xbet")
    return head(
        "رهان بضعف 2 لليوم: قسيمة Cousin Marc",
        "قسيمة «رهان بضعف 2» اليومية من Cousin Marc: رهان مركّب باحتمال قريب من 2، يظهر هنا عندما يكون متاحًا لهذا اليوم. الرمز الترويجي FFN.",
        f"{BASE}/cote-2-ar.html", nav=nav_ar(fr="cote-de-2.html", en="odds-of-2.html", es="cuota-de-2.html"), lang="ar",
        alternates=(f"{BASE}/cote-de-2.html", f"{BASE}/odds-of-2.html", f"{BASE}/cuota-de-2.html", f"{BASE}/cote-2-ar.html")) + f"""
<header class="hero" style="padding:30px 0 20px"><div class="wrap">
<p class="eyebrow">⚽ قسيمة اليوم</p>
<h1>رهان بضعف <span class="hl">2</span></h1>
</div></header>
<main class="wrap">
<section style="border-bottom:none;padding-top:20px">
{cote2_history_html("ar","قسيمة رهان بضعف 2 من Cousin Marc")}
<p style="text-align:center;color:var(--mist);font-size:14px;margin-top:12px">📅 تظهر القسيمة هنا عندما تكون متاحة لهذا اليوم.</p>
<div class="btnrow" style="margin-top:20px">
<a class="cta" href="{onex}" rel="sponsored nofollow" data-c2-jouer hidden>🌐 العب هذه القسيمة</a>
<a class="cta alt" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a>
</div>
</section>
<section>
<h2><span class="num">●</span> ما هو «رهان بضعف 2»؟</h2>
<p>«رهان بضعف 2» هو قسيمة مركّبة احتمالها الإجمالي قريب من 2. الفكرة بسيطة: استهداف ربح منتظم بمضاعفة رهانك، مع مخاطرة محسوبة. تظهر القسيمة هنا عندما تكون متاحة لهذا اليوم.</p>
</section>
<section>
<h2><span class="num">●</span> العب بالرمز الترويجي</h2>
<p>قبل لعب القسيمة، افتح حسابك بالرمز <b style="color:var(--gold)">FFN</b> للاستفادة من مكافأة الترحيب.</p>
<div class="related">{related_block_ar("")}</div>
</section>
<section style="border-bottom:none">
<div class="note">⚠️ للبالغين فقط (18 عامًا فأكثر). لا قسيمة مضمونة 100%. العب بمسؤولية وراهن فقط بما يمكنك تحمّل خسارته.</div>
</section>
</main>
{footer_html_ar()}
</body></html>"""

def article_jsonld_ar(a):
    canonical=f"{BASE}/{a['slug']}.html"
    data={"@context":"https://schema.org","@type":"Article","headline":a["title"],
          "datePublished":a["date_iso"],"dateModified":a["date_iso"],
          "author":{"@type":"Person","name":"Cousin Marc"},
          "publisher":{"@type":"Organization","name":"Cousin Marc Pronostic","logo":{"@type":"ImageObject","url":"https://cousinmarc-pronostic.com/logo-cousin-marc.png"}},
          "mainEntityOfPage":canonical}
    return json.dumps(data,ensure_ascii=False,indent=2)

def article_cta_ar(a):
    if a.get("cta_slug"):
        return f'<section style="text-align:center;border-bottom:none"><h2 style="justify-content:center">انتقل إلى الفعل</h2><div class="btnrow" style="margin-top:18px"><a class="cta" href="{a["cta_slug"]}.html">{a["cta_label"]}</a></div></section>'
    return '<section style="text-align:center;border-bottom:none"><h2 style="justify-content:center">توقعاتي لليوم</h2><p style="max-width:480px;margin:10px auto 0">تابع توقعاتي مباشرةً على Telegram وWhatsApp.</p><div class="btnrow" style="margin-top:18px"><a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a><a class="cta alt" href="https://whatsapp.com/channel/0029VbBBh2u9xVJnAVMu833h" rel="nofollow">💬 WhatsApp</a></div></section>'

def article_page_ar(a):
    canonical=f"{BASE}/{a['slug']}.html"
    extra=f'<script type="application/ld+json">\n{article_jsonld_ar(a)}\n</script>'
    en_eq=ARTICLE_FR2EN[a['fr_slug']]; es_eq=ARTICLE_FR2ES[a['fr_slug']]
    return head(f"{a['title']} | Cousin Marc Pronostic", a["desc"], canonical, extra,
        nav=nav_ar(fr=f"{a['fr_slug']}.html", en=f"{en_eq}.html", es=f"{es_eq}.html"), lang="ar",
        alternates=(f"{BASE}/{a['fr_slug']}.html", f"{BASE}/{en_eq}.html", f"{BASE}/{es_eq}.html", canonical))+f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">أخبار · {a['date_ar']}</p>
<h1>{a['title']}</h1>
</div></header>
<main class="wrap article">
{a['body']}
<section style="border-bottom:none">
<h3>عن الكاتب</h3>
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">خبير توقعات كرة القدم · مجتمع من أكثر من 100,000</div></div></div>
<div class="social" style="margin-top:16px">{social_html()}</div>
</section>
{article_cta_ar(a)}
</main>
{footer_html_ar()}
</body></html>"""

def news_page_ar():
    cards=""
    for a in sorted(ARTICLES_AR,key=lambda x:x["date_iso"],reverse=True):
        cards+=f'<a class="postcard" href="{a["slug"]}.html"><div class="date">{a["date_ar"]}</div><div class="pt">{a["title"]}</div><div class="ex">{a["excerpt"]}</div><span class="more">اقرأ المقال →</span></a>\n'
    return head("أخبار وأدلة المراهنات الرياضية | Cousin Marc Pronostic",
        "أدلة وأخبار المراهنات الرياضية: التسجيل، الإيداع والسحب، نصائح للمراهنة على كرة القدم. بقلم Cousin Marc.",
        f"{BASE}/actualites-ar.html", nav=nav_ar(fr="actualites.html", en="news.html", es="noticias.html"), lang="ar",
        alternates=(f"{BASE}/actualites.html", f"{BASE}/news.html", f"{BASE}/noticias.html", f"{BASE}/actualites-ar.html"))+f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">⚽ أدلة وأخبار</p>
<h1>أخبار <span class="hl">وأدلة</span></h1>
<p class="sub">أدلتي للمراهنة بذكاء: التسجيل، الإيداع، السحب ونصائح كرة القدم.</p>
</div></header>
<main class="wrap">
<section style="border-bottom:none">
<div class="postlist">
{cards}
</div>
</section>
</main>
{footer_html_ar()}
</body></html>"""

# === TOTAL PAIR/IMPAIR : coupons du jour (à modifier chaque jour) ===
TPI_SLUG = {"fr":"total-pair-impair.html","en":"total-odd-even.html","es":"total-par-impar.html","ar":"total-pair-impair-ar.html"}

TPI_COUPONS = [
 {"book":"1xBet","brand":"1xbet","img":"coupon-tpi-1xbet.jpg","site":"https://tinyurl.com/3vptk7a4","apk":"","tuto":"https://youtu.be/EnBk9p_Akvc"},
 {"book":"Melbet","brand":"melbet","img":"coupon-tpi-melbet.jpg","site":"https://tinyurl.com/48f3ukrb","apk":"https://tinyurl.com/4nsmfukc","tuto":""},
]

TPI_L = {
 "fr":{"eyebrow":"⚽ Coupons du jour","h1a":"Total ","h1b":"Pair / Impair",
   "sub":"Le coupon Total Pair/Impair du jour. Gratuit pour tous les comptes créés avec le code promo FFN.",
   "meta_desc":"Coupon Total Pair/Impair gratuit, mis à jour chaque matin par Cousin Marc. Crée ton compte 1xBet ou Melbet avec le code promo FFN pour le débloquer.",
   "cond_title":"Conditions pour télécharger ce coupon","cond_intro":"Ce coupon est 100% gratuit, mais réservé aux membres de la communauté. Pour pouvoir le jouer :",
   "steps":["Crée un compte avec le code promo <b>FFN</b> sur Melbet ou 1xBet. <a href='https://youtu.be/EnBk9p_Akvc' rel='nofollow' style='color:var(--gold);font-weight:700;white-space:nowrap'>▶️ Voir comment créer un compte</a>","Recharge ton compte d'au moins <b>3 000 FCFA (environ 5 $)</b> pour l'activation.","Copie le code du coupon ci-dessous et joue-le sur ton appli."],
   "coupons_title":"Coupons du jour","copy":"📋 Copier le code","register":"🌐 S'inscrire","apk":"📲 APK","tuto":"▶️ Voir le tuto",
   "cote_label":"Cote","code_word":"Code","min_note":"Dépôt minimum d'activation : 3 000 FCFA (environ 5 $).",
   "disc":"⚠️ 18+. Aucun coupon n'est garanti à 100%. Joue de façon responsable et mise seulement ce que tu peux te permettre de perdre.",
   "promo_title":"Inscris-toi avec le bon code","promo_p":"Pour télécharger les coupons, ton compte doit être créé avec le code <b>FFN</b> :"},
 "en":{"eyebrow":"⚽ Coupons of the day","h1a":"Total ","h1b":"Odd / Even",
   "sub":"The Total Odd/Even coupon of the day. Free for all accounts created with promo code FFN.",
   "meta_desc":"Free Total Odd/Even coupon, updated every morning by Cousin Marc. Create your 1xBet or Melbet account with promo code FFN to unlock it.",
   "cond_title":"Conditions to download this coupon","cond_intro":"This coupon is 100% free, but reserved for community members. To play it:",
   "steps":["Create an account with promo code <b>FFN</b> on Melbet or 1xBet. <a href='https://youtu.be/mb_spbpV_0s' rel='nofollow' style='color:var(--gold);font-weight:700;white-space:nowrap'>▶️ See how to create an account</a>","Top up your account with at least <b>3,000 FCFA (about $5)</b> for activation.","Copy the coupon code below and play it in your app."],
   "coupons_title":"Today's coupons","copy":"📋 Copy code","register":"🌐 Register","apk":"📲 APK","tuto":"▶️ Watch tutorial",
   "cote_label":"Odds","code_word":"Code","min_note":"Minimum activation deposit: 3,000 FCFA (about $5).",
   "disc":"⚠️ 18+. No coupon is 100% guaranteed. Play responsibly and only stake what you can afford to lose.",
   "promo_title":"Register with the right code","promo_p":"To download the coupons, your account must be created with code <b>FFN</b>:"},
 "es":{"eyebrow":"⚽ Cupones del día","h1a":"Total ","h1b":"Par / Impar",
   "sub":"El cupón Total Par/Impar del día. Gratis para todas las cuentas creadas con el código promocional FFN.",
   "meta_desc":"Cupón Total Par/Impar gratis, actualizado cada mañana por Cousin Marc. Crea tu cuenta 1xBet o Melbet con el código promocional FFN para desbloquearlo.",
   "cond_title":"Condiciones para descargar este cupón","cond_intro":"Este cupón es 100% gratis, pero reservado a los miembros de la comunidad. Para jugarlo:",
   "steps":["Crea una cuenta con el código promocional <b>FFN</b> en Melbet o 1xBet. <a href='https://youtu.be/EnBk9p_Akvc' rel='nofollow' style='color:var(--gold);font-weight:700;white-space:nowrap'>▶️ Ver cómo crear una cuenta</a>","Recarga tu cuenta con al menos <b>3 000 FCFA (unos 5 $)</b> para la activación.","Copia el código del cupón abajo y juégalo en tu app."],
   "coupons_title":"Cupones del día","copy":"📋 Copiar código","register":"🌐 Registrarse","apk":"📲 APK","tuto":"▶️ Ver tutorial",
   "cote_label":"Cuota","code_word":"Código","min_note":"Depósito mínimo de activación: 3 000 FCFA (unos 5 $).",
   "disc":"⚠️ Solo +18. Ningún cupón está garantizado al 100%. Juega con responsabilidad y apuesta solo lo que puedas permitirte perder.",
   "promo_title":"Regístrate con el código correcto","promo_p":"Para descargar los cupones, tu cuenta debe crearse con el código <b>FFN</b>:"},
 "ar":{"eyebrow":"⚽ قسائم اليوم","h1a":"إجمالي ","h1b":"زوجي / فردي",
   "sub":"قسيمة إجمالي زوجي/فردي لهذا اليوم. مجانية لكل الحسابات المُنشأة بالرمز الترويجي FFN.",
   "meta_desc":"قسيمة إجمالي زوجي/فردي مجانية، تُحدَّث كل صباح من طرف Cousin Marc. أنشئ حسابك على 1xBet أو Melbet بالرمز الترويجي FFN لفتحها.",
   "cond_title":"شروط تحميل هذه القسيمة","cond_intro":"هذه القسيمة مجانية 100%، لكنها مخصّصة لأعضاء المجتمع. لتتمكّن من لعبها:",
   "steps":["أنشئ حسابًا بالرمز الترويجي <b>FFN</b> على Melbet أو 1xBet. <a href='https://youtu.be/EnBk9p_Akvc' rel='nofollow' style='color:var(--gold);font-weight:700;white-space:nowrap'>▶️ شاهد كيفية إنشاء حساب</a>","اشحن حسابك بما لا يقل عن <b>3000 فرنك (حوالي 5$)</b> للتفعيل.","انسخ رمز القسيمة أدناه والعبها في تطبيقك."],
   "coupons_title":"قسائم اليوم","copy":"📋 نسخ الرمز","register":"🌐 التسجيل","apk":"📲 APK","tuto":"▶️ شاهد الشرح",
   "cote_label":"الاحتمال","code_word":"الرمز","min_note":"الحد الأدنى للإيداع للتفعيل: 3000 فرنك (حوالي 5$).",
   "disc":"⚠️ للبالغين فقط. لا قسيمة مضمونة 100%. العب بمسؤولية وراهن فقط بما يمكنك تحمّل خسارته.",
   "promo_title":"سجّل بالرمز الصحيح","promo_p":"لتحميل القسائم، يجب إنشاء حسابك بالرمز <b>FFN</b>:"},
}

GH_BASE = "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main"

def _tpi_coupon_cards(L, lang):
    imgmap={"1xbet":f"{GH_BASE}/tpi-1xbet.jpg","melbet":f"{GH_BASE}/tpi-melbet.jpg"}
    out=""
    for c in TPI_COUPONS:
        color=BRAND.get("code-promo-"+c["brand"],"#f2851f")
        img=imgmap.get(c["brand"]) or c["img"]
        btns=f'<a class="cta" href="{c["site"]}" rel="sponsored nofollow">{L["register"]}</a>'
        if c["apk"]: btns+=f'<a class="cta alt" href="{c["apk"]}" rel="sponsored nofollow">{L["apk"]}</a>'
        if c["tuto"]: btns+=f'<a class="cta alt" href="{c["tuto"]}" rel="nofollow">{L["tuto"]}</a>'
        out+=f'''<div style="margin-top:22px;border:1.5px solid {color};border-radius:16px;padding:16px;background:var(--pitch)">
<div translate="no" style="color:{color};font-size:18px;font-weight:800;text-align:center;margin-bottom:12px">{c["book"]}</div>
<img src="{img}" data-gh="{img}" alt="{c["book"]} {L["coupons_title"]}" class="couponimg" style="border-radius:10px">
<div class="btnrow" style="margin-top:14px">{btns}</div>
</div>'''
    return out

def tpi_page(lang):
    L=TPI_L[lang]
    slug=TPI_SLUG[lang]; canonical=f"{BASE}/{slug}"
    navmap={"fr":nav_fr(en=TPI_SLUG["en"],es=TPI_SLUG["es"],ar=TPI_SLUG["ar"]),
            "en":nav_en(fr=TPI_SLUG["fr"],es=TPI_SLUG["es"],ar=TPI_SLUG["ar"]),
            "es":nav_es(fr=TPI_SLUG["fr"],en=TPI_SLUG["en"],ar=TPI_SLUG["ar"]),
            "ar":nav_ar(fr=TPI_SLUG["fr"],en=TPI_SLUG["en"],es=TPI_SLUG["es"])}
    footmap={"fr":footer_html(),"en":footer_html_en(),"es":footer_html_es(),"ar":footer_html_ar()}
    relmap={"fr":related_block(""),"en":related_block_en(""),"es":related_block_es(""),"ar":related_block_ar("")}
    alternates=(f"{BASE}/{TPI_SLUG['fr']}",f"{BASE}/{TPI_SLUG['en']}",f"{BASE}/{TPI_SLUG['es']}",f"{BASE}/{TPI_SLUG['ar']}")
    steps="".join(f"<li>{x}</li>" for x in L["steps"])
    return head(
        f'Coupon {L["h1a"]}{L["h1b"]} Gratuit 2026 (Code promo FFN) | Cousin Marc' if lang=="fr" else f'{L["h1a"]}{L["h1b"]} Free Coupon 2026 (Promo Code FFN) | Cousin Marc' if lang=="en" else f'Cupón {L["h1a"]}{L["h1b"]} Gratis 2026 (Código FFN) | Cousin Marc' if lang=="es" else f'قسيمة {L["h1a"]}{L["h1b"]} مجانية 2026 (كود FFN) | Cousin Marc',
        L["meta_desc"], canonical, nav=navmap[lang], lang=lang, alternates=alternates) + f"""
<header class="hero" style="padding:30px 0 20px"><div class="wrap">
<p class="eyebrow">{L["eyebrow"]}</p>
<h1>{L["h1a"]}<span class="hl">{L["h1b"]}</span></h1>
<p class="sub">{L["sub"]}</p>
</div></header>
<main class="wrap">
<section style="border-bottom:none;padding-top:24px">
<div style="background:rgba(242,181,68,.12);border:1.5px solid #F2B544;border-radius:16px;padding:22px">
<h2 style="margin-bottom:4px"><span class="num">✅</span> {L["cond_title"]}</h2>
<p style="margin-top:8px">{L["cond_intro"]}</p>
<ol class="steps">{steps}</ol>
<p style="margin-top:10px;color:var(--gold);font-weight:700">{L["min_note"]}</p>
</div>
</section>
<section style="padding-top:10px">
<h2><span class="num">🎟️</span> {L["coupons_title"]}</h2>
{_tpi_coupon_cards(L, lang)}
</section>
<section>
<h2><span class="num">●</span> {L["promo_title"]}</h2>
<p>{L["promo_p"]}</p>
<div class="related">{relmap[lang]}</div>
</section>
<section style="border-bottom:none">
<div class="note">{L["disc"]}</div>
</section>
</main>
{footmap[lang]}
</body></html>"""

# === PAGE RÉSULTATS (preuves de gains) ===
RESULTS_SLUG = {"fr":"resultats.html","en":"results.html","es":"resultados.html","ar":"resultats-ar.html"}

# Liste des preuves (ajouter en HAUT pour que le plus récent soit affiché en premier).
# "type": "img" (jpg/png) ou "video" (mp4). "media": nom du fichier dans le dossier.
RESULTS = []  # anciennes preuves (photo + video de juin) retirees : la page montre maintenant tous les tickets gagnants

RESULTS_L = {
 "fr":{"menu":"Résultats","eyebrow":"🏆 Preuves de gains","h1a":"Nos ","h1b":"Résultats",
   "sub":"Les coupons gagnants partagés sur le site. Des preuves réelles, payées.",
   "date":"Date","cote":"Cote","gain":"Gain","status":"Payé","lost":"Perdu","empty":"Les preuves des prochains coupons gagnants apparaîtront ici.","proofalt":"Coupon gagnant Cousin Marc","proofcap":"Preuve filmée depuis l'application",
   "cta":"Pour jouer les coupons du jour, inscris-toi avec le code promo FFN :",
   "disc":"⚠️ Les gains passés ne garantissent pas les gains futurs. 18+. Joue de façon responsable et mise seulement ce que tu peux perdre."},
 "en":{"menu":"Results","eyebrow":"🏆 Winning proof","h1a":"Our ","h1b":"Results",
   "sub":"The winning coupons shared on the site. Real, paid proof.",
   "date":"Date","cote":"Odds","gain":"Win","status":"Paid","lost":"Lost","empty":"Proof of the next winning coupons will appear here.","proofalt":"Cousin Marc winning coupon","proofcap":"Proof filmed from the app",
   "cta":"To play today's coupons, register with promo code FFN:",
   "disc":"⚠️ Past wins do not guarantee future wins. 18+. Play responsibly and only stake what you can afford to lose."},
 "es":{"menu":"Resultados","eyebrow":"🏆 Pruebas de ganancias","h1a":"Nuestros ","h1b":"Resultados",
   "sub":"Los cupones ganadores compartidos en el sitio. Pruebas reales, pagadas.",
   "date":"Fecha","cote":"Cuota","gain":"Ganancia","status":"Pagado","lost":"Perdido","empty":"Las pruebas de los próximos cupones ganadores aparecerán aquí.","proofalt":"Cupón ganador Cousin Marc","proofcap":"Prueba grabada desde la app",
   "cta":"Para jugar los cupones del día, regístrate con el código promocional FFN:",
   "disc":"⚠️ Las ganancias pasadas no garantizan ganancias futuras. +18. Juega con responsabilidad y apuesta solo lo que puedas permitirte perder."},
 "ar":{"menu":"النتائج","eyebrow":"🏆 إثباتات الأرباح","h1a":"","h1b":"النتائج",
   "sub":"القسائم الرابحة المنشورة على الموقع. إثباتات حقيقية ومدفوعة.",
   "date":"التاريخ","cote":"الاحتمال","gain":"الربح","status":"مدفوع","lost":"خسارة","empty":"ستظهر هنا إثباتات القسائم الرابحة القادمة.","proofalt":"قسيمة رابحة Cousin Marc","proofcap":"إثبات مصوّر من التطبيق",
   "cta":"للعب قسائم اليوم، سجّل بالرمز الترويجي FFN:",
   "disc":"⚠️ الأرباح السابقة لا تضمن أرباحًا مستقبلية. للبالغين فقط. العب بمسؤولية وراهن فقط بما يمكنك تحمّل خسارته."},
}

def _result_cards(L, lang):
    if not RESULTS:
        return f'<p style="text-align:center;color:var(--mist)">{L["empty"]}</p>'
    out=""
    for r in RESULTS:
        u=f"{GH_BASE}/{r['media']}"
        if r.get("type")=="video":
            media=f'<video controls preload="metadata" playsinline style="width:100%;border-radius:10px;display:block;background:#000"><source data-gh="{u}" src="{u}" type="video/mp4"></video>'
        else:
            media=f'<img src="{u}" data-gh="{u}" alt="{L["proofalt"]}" class="couponimg" style="border-radius:10px">'
        out+=f'''<div style="margin-top:22px;border:1.5px solid var(--line);border-radius:16px;padding:16px;background:var(--pitch)">
{media}
<div style="display:flex;flex-wrap:wrap;gap:8px 14px;justify-content:center;margin-top:14px;font-size:15px">
<span class="cd" style="color:var(--green-ink);font-weight:800">✅ {L["status"]}</span>
<span class="cd">{L["proofcap"]}</span>
</div>
</div>'''
    return out


def _results_wall(lang):
    G = GAINS_L[lang]
    ok = [p for p in VIP_PROOFS if os.path.exists(os.path.join(OUT, p[0]))]
    n, nlive = len(ok), sum(1 for p in ok if p[3])
    lab = {"fr": (f"{n} tickets gagnants", f"dont {nlive} en live", "Du plus récent au plus ancien"),
           "en": (f"{n} winning tickets", f"{nlive} of them live", "Newest first"),
           "es": (f"{n} tickets ganadores", f"{nlive} en directo", "Del más reciente al más antiguo"),
           "ar": (f"{n} تذكرة رابحة", f"منها {nlive} مباشرة", "من الأحدث إلى الأقدم")}[lang]
    imgs = "".join(f'<figure class="gcard"><img src="{f}" alt="{html.escape(m)} : ticket gagnant {paid}" loading="lazy" decoding="async">'
                   f'<figcaption><b>{html.escape(m)}</b><span>{G["odds"]} {c}{" · LIVE" if live else ""}</span>{f"<strong>✅ {paid}</strong>" if paid else ""}</figcaption></figure>'
                   for f, m, c, live, paid in ok)
    js = ('<script>(function(){var R="https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/preuves/";var g=document.querySelector(".gwall");'
          'if(!g||!window.fetch)return;fetch(R+"preuves.json",{cache:"no-store"}).then(function(r){return r.json()}).then(function(l){'
          'l.filter(function(p){return /^tg-/.test(p.file)}).slice(0,60).reverse().forEach(function(p){var f=document.createElement("figure");f.className="gcard";'
          'var i=document.createElement("img");i.src=R+p.file;i.loading="lazy";i.alt=(p.titre||"")+" - Cousin Marc";var c=document.createElement("figcaption");'
          'var b=document.createElement("b");b.textContent=(p.titre||"").replace(/^[^\\w(]+/,"");c.appendChild(b);'
          'if(p.cote){var s=document.createElement("span");s.textContent="' + G["odds"] + ' "+p.cote;c.appendChild(s)}'
          'if(p.gain){var t=document.createElement("strong");t.textContent="\\u2705 "+p.gain;c.appendChild(t)}f.appendChild(i);f.appendChild(c);g.insertBefore(f,g.firstChild)})}).catch(function(){})})();</script>')
    return (f'<div class="reshead"><div><b>{lab[0]}</b><span>{lab[1]}</span></div><p>{lab[2]}</p></div>'
            f'<div class="gwall">{imgs}</div>{js}'
            f'<div class="gvip"><div><b>{G["vip"]}</b><span>{G["vipsub"]}</span></div><a class="cta" href="{VIP_SLUG[lang]}#paiement">VIP →</a></div>')

def results_page(lang):
    L=RESULTS_L[lang]; slug=RESULTS_SLUG[lang]; canonical=f"{BASE}/{slug}"
    navmap={"fr":nav_fr(en=RESULTS_SLUG["en"],es=RESULTS_SLUG["es"],ar=RESULTS_SLUG["ar"]),
            "en":nav_en(fr=RESULTS_SLUG["fr"],es=RESULTS_SLUG["es"],ar=RESULTS_SLUG["ar"]),
            "es":nav_es(fr=RESULTS_SLUG["fr"],en=RESULTS_SLUG["en"],ar=RESULTS_SLUG["ar"]),
            "ar":nav_ar(fr=RESULTS_SLUG["fr"],en=RESULTS_SLUG["en"],es=RESULTS_SLUG["es"])}
    footmap={"fr":footer_html(),"en":footer_html_en(),"es":footer_html_es(),"ar":footer_html_ar()}
    relmap={"fr":related_block(""),"en":related_block_en(""),"es":related_block_es(""),"ar":related_block_ar("")}
    alternates=(f"{BASE}/{RESULTS_SLUG['fr']}",f"{BASE}/{RESULTS_SLUG['en']}",f"{BASE}/{RESULTS_SLUG['es']}",f"{BASE}/{RESULTS_SLUG['ar']}")
    return head(
        f'{L["h1a"]}{L["h1b"]} | Cousin Marc Pronostic', L["sub"], canonical,
        nav=navmap[lang], lang=lang, alternates=alternates) + f"""
<header class="hero" style="padding:30px 0 20px"><div class="wrap">
<p class="eyebrow">{L["eyebrow"]}</p>
<h1>{L["h1a"]}<span class="hl">{L["h1b"]}</span></h1>
<p class="sub">{L["sub"]}</p>
</div></header>
<main class="wrap">
{_results_wall(lang)}
<section>
<h2><span class="num">●</span> {L["cta"]}</h2>
<div class="related">{relmap[lang]}</div>
</section>
<section style="border-bottom:none">
<div class="note">{L["disc"]}</div>
</section>
</main>
{footmap[lang]}
</body></html>"""

# ===== HISTORIQUE DES COUPONS (rolling 30 jours) =====
# Le plus RECENT en PREMIER. En fin de mois : vider les listes et supprimer les vieilles images.
HIST_L = {
 "fr":{"hist":"Historique (30 derniers jours)"},
 "en":{"hist":"History (last 30 days)"},
 "es":{"hist":"Historial (ultimos 30 dias)"},
 "ar":{"hist":"السجل (آخر 30 يومًا)"},
}

COTE2_HISTORY = [
 {"date":"27/06/2026","img":"coupon-cote2-2026-06-27.jpg"},
]

TPI_HISTORY = [
 {"date":"27/06/2026","x1bet":"coupon-tpi-1xbet-2026-06-27.jpg","melbet":"coupon-tpi-melbet-2026-06-27.jpg"},
]

# ---- Code de reservation du jour (Cote de 2) : le bot Telegram ecrit promo/code-du-jour.json
#      (message « code 1xbet ABC123 »), la page le lit en direct et ne l'affiche que le jour meme.
CDJ_L = {
 "fr": ("🎟️ Code de réservation du jour", "Copie le code, ouvre ton bookmaker, va dans le coupon → « Charger un code » : le ticket se remplit tout seul.", "Copier", "Copié ✓", "Pas encore de compte {bk} ? Inscris-toi avec le code promo", "Vérifie les matchs et ta mise avant de valider. Aucun gain n'est garanti."),
 "en": ("🎟️ Today's booking code", "Copy the code, open your bookmaker, go to the bet slip → \"Load booking code\": the slip fills itself.", "Copy", "Copied ✓", "No {bk} account yet? Sign up with promo code", "Check the matches and your stake before placing the bet. No win is guaranteed."),
 "es": ("🎟️ Código de reserva del día", "Copia el código, abre tu casa de apuestas, ve al cupón → «Cargar código»: el boleto se llena solo.", "Copiar", "Copiado ✓", "¿Aún sin cuenta {bk}? Regístrate con el código promocional", "Revisa los partidos y tu apuesta antes de validar. Ninguna ganancia está garantizada."),
 "ar": ("🎟️ كود الحجز لليوم", "انسخ الكود، افتح موقع المراهنة، اذهب إلى القسيمة ← «تحميل كود»: تمتلئ التذكرة تلقائيًا.", "نسخ", "تم النسخ ✓", "ليس لديك حساب {bk} بعد؟ سجّل بالرمز الترويجي", "تحقق من المباريات ومبلغ الرهان قبل التأكيد. لا يوجد ربح مضمون."),
}
def code_du_jour_html(lang):
    L = CDJ_L[lang]
    bks = {b["slug"].replace("code-promo-", ""): (b["name"], b["site"], b["code"]) for b in BOOKMAKERS}
    data = json.dumps({k: bks[k] for k in ("1xbet", "melbet", "paripesa", "winwin", "megapari") if k in bks}, ensure_ascii=False)
    js = ("(function(){var B=" + data + ",L=" + json.dumps(L, ensure_ascii=False) + ";var box=document.currentScript.previousElementSibling;if(!window.fetch||!box)return;"
          "var d=new Date(Date.now()+3600000).toISOString().slice(0,10);"
          "fetch('" + GH_BASE + "/promo/code-du-jour.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.ok?r.json():null}).then(function(j){"
          "if(!j||j.date!==d||!j.codes||!j.codes.length)return;var h='<p class=\"cdj-h\">'+L[0]+'</p><p class=\"cdj-sub\">'+L[1]+'</p>';"
          "j.codes.forEach(function(c){var k=String(c.bk||'').toLowerCase(),b=B[k]||[c.bk,'',''],code=String(c.code||'').replace(/[^A-Za-z0-9]/g,'');if(!code)return;"
          "h+='<div class=\"cdj-row\"><span class=\"cdj-bk\">'+b[0]+'</span><b class=\"cdj-code\" translate=\"no\">'+code+'</b><button type=\"button\" class=\"vcopy cdj-btn\" data-c=\"'+code+'\">'+L[2]+'</button></div>';"
          "if(b[1])h+='<p class=\"cdj-reg\">'+L[4].replace('{bk}',b[0])+' <a href=\"'+b[1]+'\" rel=\"sponsored nofollow\" target=\"_blank\"><b translate=\"no\">'+b[2]+'</b> →</a></p>';});"
          "h+='<p class=\"cdj-warn\">'+L[5]+'</p>';box.innerHTML=h;box.hidden=false;"
          "box.querySelectorAll('.cdj-btn').forEach(function(x){x.onclick=function(){try{cmCopy(x.getAttribute('data-c'));x.textContent=L[3];}catch(e){}}});"
          "}).catch(function(){})})();")
    return f'<div class="cdj" hidden></div><script>{js}</script>'

# Correctif 21/12/2026 : le coupon Cote de 2 (cote2.jpg, ecrit par le bot a chaque photo « cote2 ») n'a pas de date lisible
# par le site. On lit la date du dernier envoi (dernier commit de cote2.jpg, API publique GitHub) : l'image et le bouton
# « Jouer ce coupon » ne s'affichent que si ce coupon date d'aujourd'hui (heure du Cameroun). Sinon, ou si la date ne peut
# pas etre verifiee (hors ligne, limite de l'API, sans JavaScript), un etat d'attente honnete s'affiche, sans image ni lien de jeu.
C2_API = GH_BASE.replace("https://raw.githubusercontent.com/", "https://api.github.com/repos/").rsplit("/", 1)[0] + "/commits?path=cote2.jpg&per_page=1"
C2_RAW = GH_BASE.rsplit("/", 1)[0]   # depot sans branche : l'image est chargee a la revision exacte (SHA du dernier depot)
C2_L = {
    "fr": {"wait": "Pas de coupon Côte de 2 vérifié pour aujourd'hui.", "last": "Le dernier coupon a été mis en ligne le {d} : il n'est plus à jour, ne le joue pas.",
           "unk": "La date de mise en ligne du dernier coupon n'a pas pu être vérifiée : il n'est donc pas affiché.", "next": "Le prochain coupon s'affichera ici dès sa mise en ligne, et sur Telegram.",
           "ok": "Mis en ligne le {d} à {h} (heure du Cameroun). Vérifie la date des matchs sur le coupon avant de jouer.", "chk": "Vérification du coupon du jour…", "img": "Le coupon du jour n'a pas pu être chargé : il n'est donc pas affiché.",
           "nojs": "Active JavaScript pour vérifier la date du coupon. Sans cette vérification, aucun coupon ni lien n'est proposé."},
    "en": {"wait": "No verified Odds of 2 coupon for today.", "last": "The last coupon was posted on {d}: it is out of date, do not play it.",
           "unk": "The posting date of the last coupon could not be verified, so it is not shown.", "next": "The next coupon will appear here as soon as it is posted, and on Telegram.",
           "ok": "Posted on {d} at {h} (Cameroon time). Check the match dates on the coupon before playing.", "chk": "Checking today's coupon…", "img": "Today's coupon could not be loaded, so it is not shown.",
           "nojs": "Turn on JavaScript to check the coupon date. Without this check, no coupon or link is offered."},
    "es": {"wait": "No hay boleto Cuota de 2 verificado para hoy.", "last": "El último boleto se publicó el {d}: ya no está al día, no lo juegues.",
           "unk": "No se pudo verificar la fecha de publicación del último boleto, por eso no se muestra.", "next": "El próximo boleto aparecerá aquí en cuanto se publique, y en Telegram.",
           "ok": "Publicado el {d} a las {h} (hora de Camerún). Comprueba la fecha de los partidos en el boleto antes de jugar.", "chk": "Verificando el boleto del día…", "img": "No se pudo cargar el boleto del día, por eso no se muestra.",
           "nojs": "Activa JavaScript para verificar la fecha del boleto. Sin esta verificación no se ofrece ningún boleto ni enlace."},
    "ar": {"wait": "لا توجد قسيمة «ضعف 2» مؤكَّدة لليوم.", "last": "نُشرت آخر قسيمة في {d}: لم تعد محدَّثة، لا تلعبها.",
           "unk": "تعذّر التحقق من تاريخ نشر آخر قسيمة، لذلك لا تُعرض.", "next": "ستظهر القسيمة التالية هنا فور نشرها، وعلى تيليجرام.",
           "ok": "نُشرت في {d} الساعة {h} (بتوقيت الكاميرون). تحقّق من تاريخ المباريات على القسيمة قبل اللعب.", "chk": "جارٍ التحقق من قسيمة اليوم…", "img": "تعذّر تحميل قسيمة اليوم، لذلك لا تُعرض.",
           "nojs": "فعّل JavaScript للتحقق من تاريخ القسيمة. بدون هذا التحقق لا تُعرض أي قسيمة ولا أي رابط."},
}
# Correctif 21/12/2026 (v2) : l'image et le lien « Jouer » ne s'affichent qu'apres verification de la date ET du SHA du dernier
# depot de cote2.jpg, image chargee a cette revision exacte ; retour en attente sur erreur, delai, minuit (Douala) ou onglet perime.
C2_JS = r'''(function(){if(window.__cmC2)return;window.__cmC2=1;function go(){var bx=[].slice.call(document.querySelectorAll('.c2box'));if(!bx.length)return;var API=bx[0].getAttribute('data-api'),RAW=bx[0].getAttribute('data-raw'),K='cm_c2_v2',gen=0,cur=null,vu=0,tMin=null,tImg=null;function now(){return Date.now()}function j(t){return new Date(t+3600000).toISOString().slice(0,10)}function hm(t){return new Date(t+3600000).toISOString().slice(11,16)}function fd(t){var x=j(t);return x.slice(8,10)+'/'+x.slice(5,7)+'/'+x.slice(0,4)}function val(d,s){if(typeof d!=='string'||typeof s!=='string'||!/^[0-9a-f]{40}$/.test(s)||!/^\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d(\.\d+)?)?(Z|[+-]\d\d:\d\d)$/.test(d))return 0;var t=Date.parse(d);return (isFinite(t)&&t>0&&t<=now()+600000)?t:0}function liens(v){[].forEach.call(document.querySelectorAll('[data-c2-jouer]'),function(a){a.hidden=!v;if(v)a.removeAttribute('aria-disabled');else a.setAttribute('aria-disabled','true')})}function stop(){clearTimeout(tImg);clearTimeout(tMin);tImg=tMin=null}function attente(t,chk){cur=null;stop();liens(false);bx.forEach(function(b){var L=JSON.parse(b.getAttribute('data-l')),im=b.querySelector('img'),at=b.querySelector('.c2-attente'),dt=b.querySelector('.c2-date');im.onload=im.onerror=null;im.hidden=true;im.removeAttribute('data-sha');dt.hidden=true;dt.textContent='';at.textContent='';if(chk){at.textContent=L.chk}else{var e=document.createElement('b');e.textContent=L.wait;at.appendChild(e);at.appendChild(document.createTextNode(t===-1?L.img:t?L.last.replace('{d}',fd(t)):L.unk));at.appendChild(document.createElement('br'));at.appendChild(document.createTextNode(L.next))}at.hidden=false})}function echec(g,t){if(g!==gen)return;gen++;attente(t||0,false)}function minuit(){var n=now(),m=Date.parse(j(n+86400000)+'T00:00:00+01:00');clearTimeout(tMin);tMin=setTimeout(function(){garde(true)},Math.max(1000,m-n+500))}function montrer(t,s,g){var n=bx.length,faits=0;tImg=setTimeout(function(){echec(g,-1)},15000);bx.forEach(function(b){var im=b.querySelector('img');im.onload=function(){if(g!==gen)return;if(!im.naturalWidth||im.getAttribute('data-sha')!==s)return echec(g,-1);if(++faits<n)return;clearTimeout(tImg);if(j(t)!==j(now()))return echec(g,t);cur={t:t,s:s};bx.forEach(function(x){var L=JSON.parse(x.getAttribute('data-l')),dt=x.querySelector('.c2-date');dt.textContent=L.ok.replace('{d}',fd(t)).replace('{h}',hm(t));dt.hidden=false;x.querySelector('.c2-attente').hidden=true;x.querySelector('img').hidden=false});liens(true);minuit()};im.onerror=function(){echec(g,-1)};im.setAttribute('data-sha',s);im.src=RAW+'/'+s+'/cote2.jpg'})}function decider(t,s,g){if(g!==gen)return;if(j(t)!==j(now()))return echec(g,t);montrer(t,s,g)}function verifier(){var g=++gen;attente(0,true);vu=now();var c=null;try{c=JSON.parse(localStorage.getItem(K))}catch(e){}if(c&&typeof c.t==='number'&&now()-c.t<600000&&now()>=c.t){var tc=val(c.d,c.s);if(tc)return decider(tc,c.s,g)}if(!window.fetch||!API)return echec(g,0);var ac=window.AbortController?new AbortController():null,to=setTimeout(function(){if(ac)ac.abort();echec(g,0)},8000);fetch(API,ac?{cache:'no-store',signal:ac.signal}:{cache:'no-store'}).then(function(r){return r.ok?r.json():null}).then(function(a){clearTimeout(to);if(g!==gen)return;var x=a&&a[0],d=x&&x.commit&&x.commit.committer&&x.commit.committer.date,s=x&&x.sha,t=val(d,s);if(!t)return echec(g,0);try{localStorage.setItem(K,JSON.stringify({t:now(),d:d,s:s}))}catch(e){}decider(t,s,g)}).catch(function(){clearTimeout(to);echec(g,0)})}function garde(force){if(document.visibilityState==='hidden'&&!force)return;if(cur&&j(cur.t)!==j(now())){gen++;attente(cur.t,false);return verifier()}if(force||now()-vu>600000)verifier()}document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible')garde(false)});window.addEventListener('pageshow',function(e){if(e.persisted)garde(true)});window.addEventListener('focus',function(){garde(false)});document.addEventListener('click',function(e){var a=e.target&&e.target.closest&&e.target.closest('[data-c2-jouer]');if(a&&(!cur||j(cur.t)!==j(now()))){e.preventDefault();var t=cur?cur.t:0;gen++;attente(t,false);verifier()}},true);setInterval(function(){if(cur&&j(cur.t)!==j(now())){gen++;attente(cur.t,false);verifier()}},30000);verifier()}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',go);else go()})();'''

def cote2_history_html(lang, alt):
    L = C2_L[lang]
    data = html.escape(json.dumps(L, ensure_ascii=False), quote=True)
    # Pas d'attribut data-gh : le chargeur generique ne doit pas afficher l'image avant la verification de sa date.
    return (f'<div class="c2box" data-api="{C2_API}" data-raw="{C2_RAW}" data-l="{data}">'
            f'<p class="c2-date" hidden></p>'
            f'<img src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==" alt="{alt}" class="couponimg" width="768" height="1280" decoding="async" hidden>'
            f'<p class="c2-attente" role="status" aria-live="polite" hidden>{L["chk"]}</p>'
            f'<noscript><p class="c2-attente"><b>{L["wait"]}</b>{L["nojs"]}<br>{L["next"]}</p></noscript>'
            f'</div><script>{C2_JS}</script>') + code_du_jour_html(lang)

# ===== PAGES PAYS (SEO local) =====
# Chaque pays genere :
#   - 1 page hub  : paris-sportifs-<slug>.html
#   - N pages     : code-promo-<bookmaker>-<slug>.html  (mot-cle exact)
COUNTRIES = [
 {"slug":"cameroun","name":"Cameroun","adj":"camerounais","the":"au Cameroun","in":"au Cameroun",
  "cur":"franc CFA (XAF)","cur_short":"FCFA",
  "momo":["MTN Mobile Money","Orange Money"],
  "extra_pay":"cartes bancaires Visa/Mastercard et cryptomonnaies (USDT, BTC)",
  "cities":"Douala, Yaoundé, Bafoussam, Garoua et Bamenda",
  "foot":"les Lions Indomptables, le championnat Elite One, Coton Sport de Garoua et l'Union Sportive de Douala",
  "books":["code-promo-1xbet","code-promo-melbet","code-promo-paripesa","code-promo-winwin","code-promo-megapari"]},

 {"slug":"cote-divoire","name":"Côte d'Ivoire","adj":"ivoirien","the":"en Côte d'Ivoire","in":"en Côte d'Ivoire",
  "cur":"franc CFA (XOF)","cur_short":"FCFA",
  "momo":["Orange Money","MTN Mobile Money","Moov Money","Wave"],
  "extra_pay":"cartes bancaires et cryptomonnaies (USDT, BTC)",
  "cities":"Abidjan, Bouaké, Yamoussoukro, Daloa et San-Pédro",
  "foot":"les Éléphants, la Ligue 1 ivoirienne, l'ASEC Mimosas et l'Africa Sports",
  "books":["code-promo-1xbet","code-promo-melbet","code-promo-paripesa","code-promo-winwin","code-promo-megapari"]},

 {"slug":"senegal","name":"Sénégal","adj":"sénégalais","the":"au Sénégal","in":"au Sénégal",
  "cur":"franc CFA (XOF)","cur_short":"FCFA",
  "momo":["Orange Money","Wave","Free Money"],
  "extra_pay":"cartes bancaires et cryptomonnaies (USDT, BTC)",
  "cities":"Dakar, Thiès, Touba, Saint-Louis et Ziguinchor",
  "foot":"les Lions de la Teranga, la Ligue 1 sénégalaise, Génération Foot et le Casa Sports",
  "books":["code-promo-1xbet","code-promo-melbet","code-promo-paripesa","code-promo-winwin","code-promo-megapari"]},

 {"slug":"rdc","name":"RDC (Congo-Kinshasa)","adj":"congolais","the":"en RDC","in":"en RDC",
  "cur":"franc congolais (CDF)","cur_short":"CDF",
  "momo":["M-Pesa (Vodacom)","Orange Money","Airtel Money","Africell Money"],
  "extra_pay":"cartes bancaires et cryptomonnaies (USDT, BTC)",
  "cities":"Kinshasa, Lubumbashi, Goma, Bukavu et Kisangani",
  "foot":"les Léopards, la Linafoot, le TP Mazembe et l'AS Vita Club",
  "books":["code-promo-1xbet","code-promo-melbet","code-promo-paripesa","code-promo-winwin"]},

 {"slug":"benin","name":"Bénin","adj":"béninois","the":"au Bénin","in":"au Bénin",
  "cur":"franc CFA (XOF)","cur_short":"FCFA",
  "momo":["MTN Mobile Money","Moov Money","Celtiis Cash"],
  "extra_pay":"cartes bancaires et cryptomonnaies (USDT, BTC)",
  "cities":"Cotonou, Porto-Novo, Parakou et Abomey-Calavi",
  "foot":"les Guépards (ex-Écureuils), le championnat béninois et les clubs de Cotonou",
  "books":["code-promo-1xbet","code-promo-melbet","code-promo-paripesa","code-promo-winwin"]},

 {"slug":"mali","name":"Mali","adj":"malien","the":"au Mali","in":"au Mali",
  "cur":"franc CFA (XOF)","cur_short":"FCFA",
  "momo":["Orange Money","Moov Money (Malitel)"],
  "extra_pay":"cartes bancaires et cryptomonnaies (USDT, BTC)",
  "cities":"Bamako, Sikasso, Ségou, Mopti et Kayes",
  "foot":"les Aigles du Mali, le Stade Malien de Bamako et le Djoliba AC",
  "books":["code-promo-1xbet","code-promo-melbet","code-promo-paripesa","code-promo-winwin"]},

 {"slug":"togo","name":"Togo","adj":"togolais","the":"au Togo","in":"au Togo",
  "cur":"franc CFA (XOF)","cur_short":"FCFA",
  "momo":["T-Money (Togocom)","Flooz (Moov Africa)"],
  "extra_pay":"cartes bancaires et cryptomonnaies (USDT, BTC)",
  "cities":"Lomé, Sokodé, Kara et Atakpamé",
  "foot":"les Éperviers du Togo, le championnat national et l'ASKO de Kara",
  "books":["code-promo-1xbet","code-promo-melbet","code-promo-paripesa","code-promo-winwin"]},

 {"slug":"burkina-faso","name":"Burkina Faso","adj":"burkinabè","the":"au Burkina Faso","in":"au Burkina Faso",
  "cur":"franc CFA (XOF)","cur_short":"FCFA",
  "momo":["Orange Money","Moov Money"],
  "extra_pay":"cartes bancaires et cryptomonnaies (USDT, BTC)",
  "cities":"Ouagadougou, Bobo-Dioulasso, Koudougou et Banfora",
  "foot":"les Étalons du Burkina, l'ASFA Yennenga et le Rahimo FC",
  "books":["code-promo-1xbet","code-promo-melbet","code-promo-paripesa","code-promo-winwin"]},

 {"slug":"gabon","name":"Gabon","adj":"gabonais","the":"au Gabon","in":"au Gabon",
  "cur":"franc CFA (XAF)","cur_short":"FCFA",
  "momo":["Airtel Money","Moov Money"],
  "extra_pay":"cartes bancaires et cryptomonnaies (USDT, BTC)",
  "cities":"Libreville, Port-Gentil, Franceville, Oyem et Moanda",
  "foot":"les Panthères du Gabon, le championnat national et les grands championnats européens",
  "books":["code-promo-1xbet","code-promo-melbet","code-promo-paripesa","code-promo-winwin","code-promo-megapari"]},

 {"slug":"tchad","name":"Tchad","adj":"tchadien","the":"au Tchad","in":"au Tchad",
  "cur":"franc CFA (XAF)","cur_short":"FCFA",
  "momo":["Airtel Money","Moov Money"],
  "extra_pay":"cartes bancaires et cryptomonnaies (USDT, BTC)",
  "cities":"N'Djamena, Moundou, Abéché et Sarh",
  "foot":"les Sao du Tchad et les grands championnats européens",
  "books":["code-promo-1xbet","code-promo-melbet","code-promo-paripesa","code-promo-winwin","code-promo-megapari"]},
]

COUNTRY_ALIASES = {"rdc":["Congo (RDC)","RDC","Congo"],"cote-divoire":["Côte d'Ivoire"],
                   "cameroun":["Cameroun"],"senegal":["Sénégal"],"benin":["Bénin"],"mali":["Mali"],
                   "togo":["Togo"],"burkina-faso":["Burkina Faso"],"tchad":["Tchad"],"gabon":["Gabon"]}

# Pages pays x bookmaker a conserver en URL dediee (verifie sur 3 mois de Search Console,
# 2026-10-06 : 262 / 67 / 18 / 13 impressions respectivement, les 31 autres combos a 0-7
# impressions sur 3 mois sont >=97% identiques textuellement entre elles -> contenu fin/duplique
# qui dilue le positionnement de tout le site. Elles sont desormais redirigees (301) vers la
# page bookmaker generique au lieu d'avoir leur propre URL quasi-copiee-collee.
KEEP_COUNTRY_BK = {
    ("code-promo-melbet", "cameroun"),
    ("code-promo-1xbet", "senegal"),
    ("code-promo-melbet", "rdc"),
    ("code-promo-melbet", "burkina-faso"),
}

def _bk(slug):
    return next(b for b in BOOKMAKERS if b["slug"] == slug)

def _short(b):
    return b["slug"].replace("code-promo-", "")

def _cap(t):
    return t[0].upper() + t[1:]

def cty_bonus(b, c):
    """Montant du bonus pour ce bookmaker dans ce pays (exact si connu, sinon generique)."""
    names = COUNTRY_ALIASES.get(c["slug"], [c["name"]])
    for cname, val in b["countries"]:
        if cname in names:
            return val
    if c.get("cur_short") != "FCFA" and "FCFA" in b["bonus_max"]:
        return b["bonus_max"].split(" jusqu")[0] + " sur le 1er dépôt"
    return b["bonus_max"]

def cty_bk_slug(b, c):
    if (b["slug"], c["slug"]) not in KEEP_COUNTRY_BK:
        return b["slug"]
    return f'{b["slug"]}-{c["slug"]}'

def cty_hub_slug(c):
    return f'paris-sportifs-{c["slug"]}'

def cty_momo_list(c):
    return ", ".join(c["momo"][:-1]) + " et " + c["momo"][-1] if len(c["momo"]) > 1 else c["momo"][0]

def cty_momo_rows(c):
    return "\n".join(f'<tr><td>{html.escape(m)}</td><td>Dépôt &amp; retrait</td><td>Quelques minutes</td></tr>' for m in c["momo"])

def cty_table_rows(c):
    rows = ""
    for s in c["books"]:
        b = _bk(s)
        rows += (f'<tr><td><a href="{cty_bk_slug(b,c)}.html" style="color:{BRAND[s]};font-weight:800" translate="no">{b["name"]}</a></td>'
                 f'<td>{html.escape(cty_bonus(b,c))}</td><td style="color:var(--gold);font-weight:800">{b["code"]}</td></tr>\n')
    return rows

def cty_cards(c, current=""):
    out = ""
    for s in c["books"]:
        if s == current:
            continue
        b = _bk(s)
        out += (f'<a class="hubcard" href="{cty_bk_slug(b,c)}.html" style="border-top:3px solid {BRAND[s]}">'
                f'<div class="bk" translate="no">{bk_logo(b, "rlogo", 28)}{b["name"]}</div>'
                f'<div class="bn">{html.escape(cty_bonus(b,c))}</div>'
                f'<span class="cd">Code : {b["code"]}</span></a>\n')
    return out

def cty_other_countries(c):
    out = ""
    for o in COUNTRIES:
        if o["slug"] == c["slug"]:
            continue
        out += f'<a href="{cty_hub_slug(o)}.html"><div class="bk">{html.escape(o["name"])}</div><div class="cd">Codes promo</div></a>\n'
    return out

def cty_faq_jsonld(qs):
    data = {"@context":"https://schema.org","@type":"FAQPage",
            "mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q, a in qs]}
    return json.dumps(data, ensure_ascii=False, indent=2)

# ---------- Page bookmaker x pays ----------
def country_bk_page(b, c):
    name, code = b["name"], b["code"]
    slug = cty_bk_slug(b, c)
    bonus = cty_bonus(b, c)
    momo = cty_momo_list(c)
    qs = [
        (f"Quel est le code promo {name} {c['name']} en 2026 ?",
         f"Le code promo {name} valable {c['the']} en 2026 est {code}. Il se saisit une seule fois à l'inscription et débloque le bonus de bienvenue de {pct(b)} sur le premier dépôt ({bonus})."),
        (f"Comment déposer sur {name} {c['in']} ?",
         f"{c['name']} : les dépôts se font par Mobile Money ({momo}), ainsi que par {c['extra_pay']}. Le dépôt est crédité en quelques minutes."),
        (f"Le code promo {code} fonctionne-t-il {c['in']} ?",
         f"Oui. Le code promo {code} est valable {c['the']} tant que tu choisis ce pays et la devise {c['cur']} au moment de l'inscription sur {name}."),
        (f"Comment retirer ses gains {name} {c['in']} ?",
         f"Le retrait se fait vers le même moyen de paiement que le dépôt, généralement Mobile Money ({momo}). Le compte doit être vérifié et le bonus entièrement joué avant le retrait."),
    ]
    extra = f'<script type="application/ld+json">\n{cty_faq_jsonld(qs)}\n</script>'
    _t, _d = _cty_title_desc(b, c,
        f"Code Promo {name} {c['name']} 2026 : {code} → {bonus} | Cousin Marc",
        f"Code promo {name} {c['name']} 2026 : saisis {code} à l'inscription et récupère ton bonus de bienvenue ({bonus}). Dépôt Mobile Money {momo}. Guide par Cousin Marc.")
    return head(
        _t, _d,
        f"{BASE}/{slug}.html", extra, nav=nav_fr(), lang="fr",
        image=f"{BASE}/affiche-" + _short(b) + ".jpg") + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Cousin Marc Pronostic · {c['name']} · Mis à jour {MAJ_FR}</p>
<h1>Code Promo <span class="hl" translate="no">{name}</span> {c['name']} 2026</h1>
<p class="sub">Le code officiel pour les parieurs {c['adj'] if c['adj'].endswith(('s','x')) else c['adj']+'s'}. Bonus de bienvenue <b>{bonus}</b>, dépôt par {momo}.</p>
<div class="codebox">{bk_logo(b, "cblogo", 64)}<div class="stamp"><span class="st-txt">Vérifié par CM</span></div>
<div class="lab">Code promo officiel {c['name']}</div>
<div class="code">{code}</div>
<small>À coller dans le champ « Code promo » à l'inscription</small>
<div><button class="copybtn" aria-label="Copier le code promo {code}" onclick="copyCode(this,'{code}')">📋 Copier le code</button></div>
{reg_block(b)}
</div>
<div class="btnrow">{buttons(b)}</div>
</div></header>
<main class="wrap">
<section>
<h2><span class="num">01</span> Code promo {name} {c['name']} : ce que tu obtiens</h2>
<p>Si tu paries {c['the']}, le code <b style="color:var(--gold)">{code}</b> est le code partenaire à utiliser sur {name}. Il ne coûte rien : il sert uniquement à activer le bonus de bienvenue maximum au moment de l'inscription.</p>
<p>Pour un compte ouvert {c['the']} avec la devise <b>{c['cur']}</b>, le bonus est de <b>{bonus}</b> sur ton premier dépôt.</p>
<div class="note">⚠️ Le code se saisit <b>pendant</b> la création du compte. Une fois le compte créé sans code, il n'est plus possible de l'ajouter.</div>
</section>
<section>
<h2><span class="num">02</span> Inscription {name} {c['in']} : les étapes</h2>
<ol class="steps">
<li><b>Ouvre {name}</b> avec le bouton ci-dessus{" ou télécharge l'application" if b["apps"] else ""}.</li>
<li><b>Choisis « {c['name']} »</b> comme pays et <b>{c['cur_short']}</b> comme devise.</li>
<li><b>Renseigne ton numéro de téléphone {c['adj']}</b> (celui lié à ton compte Mobile Money).</li>
<li><b>Colle le code <span style="color:var(--gold)">{code}</span></b> dans le champ « Code promo ».</li>
<li><b>Dépose via {c['momo'][0]}</b> : le bonus de {pct(b)} est crédité immédiatement.</li>
</ol>
<div class="note" style="display:flex;flex-wrap:wrap;align-items:center;gap:14px;justify-content:space-between">
<span>🎥 Je montre l'inscription complète en vidéo, étape par étape.</span>
<a class="cta" href="https://youtu.be/EnBk9p_Akvc" rel="nofollow" style="background:#ff0000;color:#fff">▶️ Voir le tuto YouTube</a>
</div>
</section>
<section>
<h2><span class="num">03</span> Dépôt et retrait {c['in']}</h2>
<p>{c['name']} fonctionne principalement au Mobile Money. Sur {name}, les moyens disponibles sont :</p>
<div class="tablecard"><table>
<thead><tr><th>Moyen de paiement</th><th>Usage</th><th>Délai</th></tr></thead>
<tbody>
{cty_momo_rows(c)}
</tbody></table></div>
<p style="margin-top:14px">En complément, {name} accepte aussi les {c['extra_pay']}. Pour le retrait, utilise le <b>même moyen que le dépôt</b> : c'est la règle appliquée par presque tous les bookmakers, et elle évite les blocages de vérification.</p>
</section>
<section>
<h2><span class="num">04</span> Parier sur le foot {c['in']}</h2>
<p>{c['name']} est un pays de foot : {c['foot']} font partie des paris les plus suivis par la communauté, à {c['cities']}. Sur {name}, tu retrouves ces compétitions en plus des grands championnats européens (Premier League, Liga, Ligue 1), de la CAN et de la Ligue des Champions CAF.</p>
<p>Mes pronostics du jour sont publiés gratuitement sur Telegram et WhatsApp — beaucoup de membres de la communauté parient depuis {c['name']}.</p>
<div class="btnrow" style="justify-content:flex-start">
<a class="cta" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a>
<a class="cta alt" href="cote-de-2.html">⚽ Coupon Côte de 2</a>
</div>
</section>
{('<section id="calcul-bonus-pays"><h2>Combien tu reçois ' + c['in'] + ' avec le code promo ' + code + '</h2>'
   '<p>Le bonus ' + name + ' est de 3 fois ton premier dépôt (300%), plafonné à 300 000 FCFA. Exemples :</p>'
   '<div class="tablecard"><table><thead><tr><th>Ton 1er dépôt</th><th>Bonus</th><th>Total pour parier</th></tr></thead><tbody>' + _calc_rows() + '</tbody></table></div>'
   '<p style="margin-top:12px">Avec 100 000 FCFA déposés, tu atteins déjà le bonus maximum. Que tu sois à ' + c['cities'] + ', tout se fait en ligne depuis ton téléphone.</p></section>') if b['slug'] in FFN300 and c['cur_short'] == 'FCFA' else ''}
<section>
<h2>Code promo ou code coupon {name} ?</h2>
<p>Le <b>code promo {code}</b> s'utilise une seule fois, à l'inscription, pour activer ton bonus. Le <b>code coupon</b>, lui, sert à charger un ticket de paris déjà préparé : tu l'entres dans le coupon de {name} et les matchs s'ajoutent à ton ticket. Je partage mes coupons sur Telegram et dans la <a href="cote-de-2.html">côte de 2 du jour</a>.</p>
</section>
<section>
<h2><span class="num">05</span> Questions fréquentes — {name} {c['name']}</h2>
<details open><summary>Le code promo {name} {code} est-il gratuit {c['in']} ?</summary><p>Oui, 100% gratuit. Il ne fait qu'activer le bonus de bienvenue maximum pour un compte {c['adj']}.</p></details>
<details><summary>Quel est le montant du bonus {c['in']} ?</summary><p>Le bonus correspond à {bonus + ' sur ton premier dépôt' if b['slug'] in FFN300 else pct(b) + ' de ton premier dépôt (' + bonus + ')'}. Montant indicatif, il peut évoluer selon les promotions en cours.</p></details>
<details><summary>Puis-je déposer avec {c['momo'][0]} ?</summary><p>Oui. {c['momo'][0]} est l'un des moyens de dépôt les plus utilisés {c['the']} sur {name}. Le compte est crédité en quelques minutes.</p></details>
<details><summary>Faut-il vérifier son compte pour retirer ?</summary><p>Oui. Une pièce d'identité est demandée avant le premier retrait important. Utilise tes vraies informations à l'inscription : un nom qui ne correspond pas à ta pièce bloque le retrait.</p></details>
<details><summary>Je suis {c['adj']} mais je vis à l'étranger, que choisir ?</summary><p>Choisis le pays où tu résides réellement et où se trouve ton moyen de paiement. Le code promo {code} reste valable dans tous les cas.</p></details>
</section>
<section>
<h2><span class="num">06</span> Autres codes promo {c['in']}</h2>
<p>Compare les bonus des autres bookmakers disponibles {c['the']} :</p>
<div class="hubgrid">
{cty_cards(c, b["slug"])}
</div>
<p style="margin-top:16px"><a href="{cty_hub_slug(c)}.html" style="color:var(--gold);font-weight:700">→ Voir tous les codes promo {c['name']} 2026</a></p>
</section>
<section style="text-align:center;border-bottom:none">
<h2 style="justify-content:center">Prêt à activer ton bonus {c['in']} ?</h2>
<p style="max-width:480px;margin:10px auto 0">Inscris-toi avec le code <b style="color:var(--gold)">{code}</b> et dépose via {c['momo'][0]}.</p>
<div class="btnrow">{buttons(b)}</div>
</section>
</main>
{footer_html()}
{sticky_bar(b,'fr')}
</body></html>"""

# ---------- Page hub pays ----------

# ---------------------------------------------------------------- Contenu propre a chaque pays (pages pays)
# utc = decalage horaire du pays ; op = operateur national historique des jeux ; intro = texte propre au pays
CTY_EXTRA = {
 "cameroun": {"utc": 1, "op": "le PMUC (Pari Mutuel Urbain Camerounais)",
   "intro": "Au Cameroun, la grande majorité des parieurs de la communauté déposent avec MTN Mobile Money ou Orange Money, en francs CFA (XAF). Douala et Yaoundé concentrent l'essentiel des joueurs, qui suivent les Lions Indomptables autant que la Premier League et la Ligue des champions."},
 "cote-divoire": {"utc": 0, "op": "la LONACI (Loterie Nationale de Côte d'Ivoire)",
   "title": "Code Promo 1xBet Côte d'Ivoire 2026 : FFN, bonus 300% | Cousin Marc",
   "desc": "Code promo 1xBet et Melbet Côte d'Ivoire 2026 : FFN. Bonus 300% jusqu'à 300 000 FCFA, dépôt Wave, Orange Money, MTN et Moov pas à pas, heures des matchs à Abidjan. Guide de Cousin Marc.",
   "intro": "La Côte d'Ivoire est aujourd'hui le premier pays de la communauté Cousin Marc sur le site, avec Abidjan loin devant les autres villes. On y dépose surtout par Orange Money, MTN Mobile Money, Moov Money et Wave, en francs CFA (XOF)."},
 "senegal": {"utc": 0, "op": "la LONASE (Loterie Nationale Sénégalaise)",
   "intro": "Au Sénégal, Wave et Orange Money dominent les dépôts, en francs CFA (XOF). Les matchs des Lions de la Teranga et les grands championnats européens sont les plus joués par les parieurs de Dakar et de Thiès."},
 "rdc": {"utc": 1, "op": "la SONAL (Société Nationale de Loterie)",
   "title": "Code Promo 1xBet RDC 2026 : FFN, M-Pesa, dollars | Cousin Marc",
   "desc": "Code promo 1xBet et Melbet RDC 2026 : FFN. Parier en dollars ou en francs congolais, dépôt M-Pesa, Orange Money et Airtel Money pas à pas, heures de Kinshasa et Lubumbashi. Guide de Cousin Marc.",
   "intro": "En RDC, on parie en francs congolais (CDF) ou en dollars, avec M-Pesa, Orange Money et Airtel Money. Le TP Mazembe, l'AS Vita Club et les Léopards font partie des matchs les plus suivis, de Kinshasa à Lubumbashi.",
   "tz_note": "Heures de Kinshasa. À Lubumbashi, Goma et Bukavu (une heure de plus), ajoute 1 h."},
 "benin": {"utc": 1, "op": "la LNB (Loterie Nationale du Bénin)",
   "intro": "Au Bénin, MTN Mobile Money et Moov Money sont les moyens de dépôt les plus utilisés, en francs CFA (XOF). Cotonou est la première ville béninoise de la communauté, qui suit de près les Guépards et la Ligue des champions."},
 "mali": {"utc": 0, "op": "le PMU-Mali",
   "intro": "Au Mali, Orange Money et Moov Money permettent de déposer en quelques minutes, en francs CFA (XOF). Les Aigles, le Stade Malien et le Djoliba AC sont les équipes les plus suivies à Bamako."},
 "togo": {"utc": 0, "op": "la LONATO (Loterie Nationale Togolaise)",
   "intro": "Au Togo, on dépose surtout avec T-Money et Flooz, en francs CFA (XOF). Lomé rassemble la majorité des parieurs togolais de la communauté, qui suivent les Éperviers et les grands championnats européens."},
 "gabon": {"utc": 1, "op_text": "Au Gabon, les jeux d'argent sont encadrés par l'État.",
   "title": "Code Promo 1xBet Gabon 2026 : FFN, bonus 300% | Cousin Marc",
   "desc": "Code promo 1xBet et Melbet Gabon 2026 : FFN. Bonus 300% jusqu'à 300 000 FCFA, dépôt Airtel Money et Moov Money pas à pas, heures des matchs à Libreville. Guide de Cousin Marc.",
   "intro": "Au Gabon, on parie en francs CFA (XAF), la même monnaie qu'au Cameroun, et à la même heure que Douala : mes pronostics et mes coupons du jour sont donc exactement les mêmes pour toi. Les dépôts se font surtout par Airtel Money et Moov Money, de Libreville à Port-Gentil."},
 "tchad": {"utc": 1, "op_text": "Au Tchad, les jeux d'argent sont encadrés par l'État.",
   "intro": "Au Tchad, on parie en francs CFA (XAF), la même monnaie qu'au Cameroun : les bonus ont donc les mêmes plafonds. Les dépôts se font surtout par Airtel Money et Moov Money, de N'Djamena à Moundou."},
 "burkina-faso": {"utc": 0, "op": "la LONAB (Loterie Nationale Burkinabè)",
   "intro": "Le Burkina Faso est le deuxième pays de la communauté Cousin Marc sur le site, porté par Ouagadougou et Bobo-Dioulasso. Les dépôts se font surtout par Orange Money et Moov Money, en francs CFA (XOF)."},
}

# Grands matchs (heure de Paris) -> heure locale, en heure d'ete (jusqu'au dernier samedi d'octobre) et en heure d'hiver
KICKOFFS = [("Ligue des champions (match du soir)", 21, 0), ("Ligue des champions (début de soirée)", 18, 45),
            ("Ligue 1 (affiche du dimanche soir)", 20, 45), ("Premier League (samedi après-midi)", 16, 0)]

def cty_kickoff_rows(c):
    utc = CTY_EXTRA.get(c["slug"], {}).get("utc", 0)
    out = ""
    for lab, h, mi in KICKOFFS:
        # Premier League : heure de Londres (UTC+1 l'ete, UTC+0 l'hiver) ; autres : heure de Paris (UTC+2 / UTC+1)
        off_ete, off_hiver = (1, 0) if "Premier" in lab else (2, 1)
        ref = "Londres" if "Premier" in lab else "Paris"
        ete = (h - off_ete + utc) % 24; hiver = (h - off_hiver + utc) % 24
        out += f'<tr><td>{lab}<br><small style="color:var(--muted)">{h}h{mi:02d} à {ref}</small></td><td><b>{ete}h{mi:02d}</b></td><td><b>{hiver}h{mi:02d}</b></td></tr>'
    return out

# Contenu propre a chaque pays (evite les pages pays quasi identiques entre elles)
# team = nom de la selection dans matchs.txt (pour lister ses matchs)
CTY_GUIDE = {
 "cameroun": {"team": "Cameroun", "h2": "Le foot et les paris au Cameroun", "p": [
   "Le Cameroun est l'une des grandes nations du football africain. Les <b>Lions Indomptables</b> ont gagné <b>5 Coupes d'Afrique des Nations</b> (1984, 1988, 2000, 2002 et 2017) et ont marqué l'histoire en atteignant les quarts de finale de la Coupe du monde 1990. Chaque match des Lions fait vibrer Douala, Yaoundé et tout le pays : ce sont, de loin, les matchs les plus joués par les parieurs camerounais.",
   "Au niveau local, l'<b>Elite One</b> est dominée depuis des années par <b>Coton Sport de Garoua</b>, avec le Canon et le Tonnerre de Yaoundé ou l'Union de Douala comme clubs historiques. Mais la plupart des parieurs camerounais jouent surtout la Premier League, la Ligue des champions, la Liga et la Ligue 1, où les cotes et les statistiques sont plus fiables.",
   "Côté paiement, tout passe par <b>MTN Mobile Money</b> et <b>Orange Money</b> : ce sont eux qui font du pari en ligne un geste de tous les jours au Cameroun."],
  "tips": ["Au moment de l'inscription, choisis bien <b>Cameroun</b> et <b>XAF</b> : la devise ne se change pas facilement ensuite.",
           "Dépose avec le même numéro MTN ou Orange que celui de ton compte : les retraits iront vers ce numéro.",
           "Les matchs européens du soir se jouent à 21h à Douala de novembre à mars (heure de Paris = heure de Douala)."]},
 "cote-divoire": {"team": "Côte d'Ivoire", "h2": "Le foot et les paris en Côte d'Ivoire", "p": [
   "En Côte d'Ivoire, le football est une passion nationale. Les <b>Éléphants</b> ont remporté <b>3 Coupes d'Afrique des Nations</b> (1992, 2015 et 2023), la dernière à domicile, à Abidjan, dans une ambiance historique. Les matchs des Éléphants sont toujours parmi les plus pariés du pays.",
   "En Ligue 1 ivoirienne, l'<b>ASEC Mimosas</b> et l'<b>Africa Sports</b> d'Abidjan sont les deux grands clubs historiques, rivaux de toujours. Beaucoup de joueurs ivoiriens évoluent en Europe, ce qui explique pourquoi les parieurs d'Abidjan suivent autant la Ligue 1 française et la Premier League.",
   "La Côte d'Ivoire est aussi le pays où l'on a le plus de choix pour déposer : <b>Orange Money, MTN, Moov Money et Wave</b>. Wave, sans frais sur beaucoup d'opérations, est devenu très populaire chez les jeunes parieurs."],
  "tips": ["Choisis <b>Côte d'Ivoire</b> et <b>XOF</b> à l'inscription.",
           "Si tu as Wave, vérifie qu'il est proposé dans la caisse du bookmaker : c'est souvent le moyen le moins cher.",
           "De novembre à mars, un match de Ligue des champions à 21h à Paris se joue à 20h à Abidjan."]},
 "senegal": {"team": "Sénégal", "h2": "Le foot et les paris au Sénégal", "p": [
   "Le Sénégal a gagné sa première <b>Coupe d'Afrique des Nations</b> lors de l'édition 2021 (jouée en 2022), après une finale historique. Les <b>Lions de la Teranga</b> sont aussi restés dans les mémoires pour leur quart de finale de Coupe du monde en 2002. Aujourd'hui, ils font partie des meilleures sélections du continent.",
   "En championnat local, <b>Génération Foot</b>, le <b>Casa Sports</b> de Ziguinchor ou le Jaraaf de Dakar sont parmi les clubs les plus connus. Mais à Dakar comme à Thiès, les parieurs jouent surtout les grands championnats européens, où brillent de nombreux joueurs sénégalais.",
   "Le Sénégal est le pays de naissance de <b>Wave</b>, devenu un des moyens de dépôt préférés des parieurs, à côté d'<b>Orange Money</b> et de Free Money."],
  "tips": ["Choisis <b>Sénégal</b> et <b>XOF</b> à l'inscription.",
           "Wave et Orange Money sont les plus rapides pour déposer et retirer.",
           "De novembre à mars, un match de Ligue des champions à 21h à Paris se joue à 20h à Dakar."]},
 "rdc": {"team": "RDC", "h2": "Le foot et les paris en RDC", "p": [
   "La RDC a gagné la <b>Coupe d'Afrique des Nations</b> en 1968 et en 1974 (sous le nom de Zaïre). Les <b>Léopards</b> restent une équipe très suivie, et leurs matchs sont parmi les plus pariés de Kinshasa à Lubumbashi.",
   "La RDC a surtout des clubs parmi les plus titrés d'Afrique : le <b>TP Mazembe</b> de Lubumbashi a gagné la Ligue des champions africaine à 5 reprises, et l'<b>AS Vita Club</b> et le DCMP font vibrer Kinshasa. Le championnat national, la Linafoot, est suivi de près.",
   "Particularité congolaise : on peut parier en <b>francs congolais (CDF)</b> ou en <b>dollars</b>, et les dépôts passent par <b>M-Pesa</b>, Orange Money, Airtel Money ou Africell Money."],
  "tips": ["Choisis bien ta devise (CDF ou USD) à l'inscription : elle ne se change pas facilement après.",
           "À Lubumbashi, Goma et Bukavu, ajoute 1 heure aux horaires de Kinshasa.",
           "Dépose et retire avec le même numéro M-Pesa, Orange ou Airtel."]},
 "benin": {"team": "Bénin", "h2": "Le foot et les paris au Bénin", "p": [
   "La sélection du Bénin, longtemps appelée les Écureuils et rebaptisée les <b>Guépards</b>, a réussi son plus beau parcours à la CAN 2019, avec une qualification pour les quarts de finale. Ses matchs sont très suivis à Cotonou et Porto-Novo.",
   "Les parieurs béninois jouent surtout les grands championnats européens (Premier League, Ligue 1, Liga) et la Ligue des champions, en plus des matchs des Guépards et du championnat national.",
   "Pour déposer, <b>MTN Mobile Money</b> et <b>Moov Money</b> sont les plus utilisés, avec Celtiis Cash qui se développe."],
  "tips": ["Choisis <b>Bénin</b> et <b>XOF</b> à l'inscription.",
           "Utilise le même numéro MTN ou Moov pour tes dépôts et tes retraits.",
           "Heure de Cotonou = heure de Paris de novembre à mars : un match à 21h à Paris se joue à 21h à Cotonou."]},
 "mali": {"team": "Mali", "h2": "Le foot et les paris au Mali", "p": [
   "Les <b>Aigles du Mali</b> ont atteint la finale de la CAN en 1972 et sont régulièrement parmi les meilleures équipes du continent. Le Mali est aussi réputé pour former de très bons jeunes joueurs, souvent titrés dans les compétitions de jeunes.",
   "À Bamako, le grand derby oppose le <b>Stade Malien</b> au <b>Djoliba AC</b>, les deux clubs les plus titrés du pays. Les parieurs maliens suivent aussi de près la Ligue 1 française, la Premier League et la Ligue des champions.",
   "Les dépôts se font surtout avec <b>Orange Money</b>, très présent dans tout le pays, et <b>Moov Money</b>."],
  "tips": ["Choisis <b>Mali</b> et <b>XOF</b> à l'inscription.",
           "Orange Money est le moyen le plus simple pour déposer et retirer.",
           "De novembre à mars, un match à 21h à Paris se joue à 20h à Bamako."]},
 "togo": {"team": "Togo", "h2": "Le foot et les paris au Togo", "p": [
   "Les <b>Éperviers du Togo</b> ont vécu leur plus grand moment en 2006 avec leur seule participation à la Coupe du monde, portés notamment par Emmanuel Adebayor. Leurs matchs restent un grand rendez-vous à Lomé.",
   "En championnat, l'<b>ASKO de Kara</b> fait partie des clubs les plus connus. Mais la majorité des parieurs togolais jouent surtout la Premier League, la Ligue 1 et la Ligue des champions.",
   "Pour déposer, on utilise <b>T-Money</b> (Togocom) et <b>Flooz</b> (Moov Africa)."],
  "tips": ["Choisis <b>Togo</b> et <b>XOF</b> à l'inscription.",
           "T-Money et Flooz sont acceptés par la plupart des bookmakers partenaires : vérifie dans la caisse avant de déposer.",
           "De novembre à mars, un match à 21h à Paris se joue à 20h à Lomé."]},
 "burkina-faso": {"team": "Burkina Faso", "h2": "Le foot et les paris au Burkina Faso", "p": [
   "Les <b>Étalons du Burkina</b> ont atteint la finale de la CAN en 2013 et ont fini troisièmes en 2017. Depuis, ils sont une valeur sûre en Afrique de l'Ouest, et leurs matchs sont parmi les plus joués à Ouagadougou et Bobo-Dioulasso.",
   "En championnat national, l'<b>ASFA Yennenga</b>, l'EFO et le <b>Rahimo FC</b> de Bobo-Dioulasso sont parmi les clubs les plus suivis. Comme ailleurs, les parieurs burkinabè jouent surtout les grands championnats européens.",
   "Les dépôts passent par <b>Orange Money</b> et <b>Moov Money</b>, en francs CFA (XOF)."],
  "tips": ["Choisis <b>Burkina Faso</b> et <b>XOF</b> à l'inscription.",
           "Dépose et retire avec le même numéro Orange ou Moov.",
           "De novembre à mars, un match à 21h à Paris se joue à 20h à Ouagadougou."]},
 "gabon": {"team": "Gabon", "h2": "Le foot et les paris au Gabon", "p": [
   "Au Gabon, les supporters vibrent pour les <b>Panthères</b>. Le pays a coorganisé la <b>CAN 2012</b> avec la Guinée équatoriale puis organisé seul la <b>CAN 2017</b>, et il a vu grandir des joueurs connus dans toute l'Europe comme Pierre-Emerick <b>Aubameyang</b> ou Mario Lemina.",
   "Le championnat national compte des clubs comme l'<b>AS Mangasport</b> de Moanda ou le <b>CF Mounana</b>, mais à Libreville comme à Port-Gentil, les paris se font surtout sur la Ligue des champions, la Premier League, la Liga et la Ligue 1 française.",
   "Pour déposer et retirer, on utilise surtout <b>Airtel Money</b> et <b>Moov Money</b>, en francs CFA (XAF)."],
  "tips": ["Choisis <b>Gabon</b> et la devise <b>XAF</b> à l'inscription : elle est difficile à changer ensuite.",
           "Dépose et retire avec le même numéro Airtel Money ou Moov Money que celui de ton compte.",
           "Libreville est à la même heure que Douala : un match à 21h à Paris en hiver se joue aussi à 21h chez toi."]},
 "tchad": {"team": "Tchad", "h2": "Le foot et les paris au Tchad", "p": [
   "Au Tchad, on parle <b>français et arabe</b> : ce guide existe aussi <a href=\"promo-codes-tchad-ar.html\" hreflang=\"ar\">en arabe</a>. De N'Djamena à Abéché, de Moundou à Sarh, les supporters suivent les <b>Sao</b>, l'équipe nationale, mais les matchs les plus joués restent ceux de la Premier League, de la Ligue des champions, de la Liga et de la Ligue 1.",
   "Le Tchad utilise le <b>franc CFA (XAF)</b> comme le Cameroun et vit à la même heure que Douala : mes pronostics, mes coupons du jour et les plafonds de bonus sont donc exactement les mêmes pour toi.",
   "Pour déposer et retirer, on utilise surtout <b>Airtel Money</b> et <b>Moov Money</b>."],
  "tips": ["Choisis <b>Tchad</b> et <b>XAF</b> à l'inscription : la devise est difficile à changer ensuite.",
           "Dépose et retire avec le même numéro Airtel ou Moov que celui de ton compte.",
           "De novembre à mars, un match à 21h à Paris se joue aussi à 21h à N'Djamena."]},
}

def cty_guide_html(c):
    g = CTY_GUIDE.get(c["slug"])
    if not g:
        return ""
    out = f'<section id="foot-local"><h2><span class="num">●</span> {g["h2"]}</h2>' + "".join(f"<p>{p}</p>" for p in g["p"])
    out += f'<h3>Mes conseils pour parier {c["in"]}</h3><ul class="steps">' + "".join(f"<li>{t}</li>" for t in g["tips"]) + "</ul>"
    team = g["team"]
    ms = sorted([m for m in MATCHS if team in (m["equipe1"], m["equipe2"])], key=lambda m: m["dt"], reverse=True)[:4]
    if ms:
        out += f'<h3>Les matchs de la sélection : mes pronostics</h3><ul class="steps">' + "".join(
            f'<li><a href="{m["slug"]}.html">{html.escape(m["equipe1"])} – {html.escape(m["equipe2"])}</a> '
            f'({m["dt"].day} {_MOIS_FR[m["dt"].month-1]} {m["dt"].year}, {html.escape(m.get("competition", ""))}) : {html.escape(m["pronostic"])}</li>' for m in ms) + "</ul>"
    return out + "</section>"

def _ci_deep():
    chips = "".join(f'<a href="{s}.html">{l}</a>' for s, l in (
        (DAY_SLUGS["fr"][0], "📅 Pronostic foot aujourd'hui"), (DAY_SLUGS["fr"][1], "➡️ Demain"),
        ("pronostic-ligue-des-champions", "Ligue des champions"), ("pronostic-premier-league", "Premier League"),
        ("pronostic-ligue-1", "Ligue 1"), ("cote-de-2", "⚽ Coupon du jour")))
    return f"""<style>.cichips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}}.cichips a{{font-size:14px;font-weight:700;padding:8px 13px;border-radius:999px;border:1px solid var(--line);background:#fff;color:var(--ink)}}</style>
<section id="code-promo-1xbet-melbet-cote-divoire">
<h2><span class="num">●</span> Code promo 1xBet et Melbet Côte d'Ivoire : FFN</h2>
<p>À Abidjan, les deux bookmakers les plus demandés sont <b>1xBet</b> et <b>Melbet</b>. Sur les deux, le code promo est le même : <b>FFN</b>. Tu l'entres une seule fois, au moment de l'inscription, et ton premier dépôt est multiplié : <b>300 % de bonus, jusqu'à 300 000 FCFA</b>.</p>
<p>Voici ce que tu reçois en francs CFA (XOF) selon ton premier dépôt :</p>
<div class="tablecard"><table>
<thead><tr><th>Ton 1er dépôt</th><th>Bonus avec le code promo FFN</th><th>Total pour parier</th></tr></thead>
<tbody>{_calc_rows(3, 300000)}</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:10px">Le bonus se rejoue en paris combinés selon les conditions du bookmaker (indiquées dans ton compte, rubrique Bonus). Montants indicatifs, selon la promotion en cours.</p>
<div class="btnrow" style="justify-content:flex-start"><a class="cta" href="code-promo-1xbet.html">Code promo 1xBet : le guide</a><a class="cta alt" href="code-promo-melbet.html">Code promo Melbet : le guide</a></div>
</section>
<section id="depot-wave-orange-mtn-moov">
<h2><span class="num">●</span> Déposer avec Wave, Orange Money, MTN ou Moov : étape par étape</h2>
<ol class="steps">
<li>Connecte-toi à ton compte et appuie sur <b>Dépôt</b>.</li>
<li>Choisis ton moyen de paiement : <b>Wave</b>, <b>Orange Money</b>, <b>MTN MoMo</b> ou <b>Moov Money</b>.</li>
<li>Entre le montant (le minimum est affiché dans la caisse) et ton numéro à <b>10 chiffres</b>.</li>
<li>Valide sur ton téléphone : demande de confirmation avec ton <b>code secret</b> pour Orange, MTN et Moov, ou validation dans l'<b>application Wave</b>.</li>
<li>Ton compte est crédité en quelques minutes. Au premier dépôt, le bonus du code promo FFN s'ajoute tout seul.</li>
</ol>
<div class="tablecard"><table>
<thead><tr><th>Opérateur</th><th>Numéro qui commence par</th><th>Pour vérifier ton solde</th></tr></thead>
<tbody>
<tr><td><b>Orange Money</b></td><td>07</td><td>#144#</td></tr>
<tr><td><b>MTN MoMo</b></td><td>05</td><td>*133#</td></tr>
<tr><td><b>Moov Money</b></td><td>01</td><td>*155#</td></tr>
<tr><td><b>Wave</b></td><td>tous les numéros</td><td>dans l'application Wave</td></tr>
</tbody></table></div>
<div class="note">Pour retirer tes gains, utilise <b>le même numéro et le même opérateur</b> que pour ton dépôt : c'est la règle des bookmakers contre la fraude. Si Wave n'apparaît pas dans la caisse, passe par Orange Money ou MTN.</div>
</section>
<section id="pronostics-abidjan">
<h2><span class="num">●</span> Mes pronostics pour les parieurs d'Abidjan</h2>
<p>Les Ivoiriens jouent surtout la Ligue des champions, la Premier League, la Ligue 1 française et les matchs des Éléphants. Toutes mes analyses sont gratuites, avec l'heure du match à Abidjan (1 heure de moins qu'à Douala et qu'à Paris en hiver).</p>
<div class="cichips">{chips}</div>
</section>
<section id="faq-cote-divoire">
<h2><span class="num">?</span> Les questions des parieurs ivoiriens</h2>
<h3>Quel est le code promo 1xBet en Côte d'Ivoire ?</h3>
<p>C'est <b>FFN</b>. Il marche en Côte d'Ivoire comme dans toute l'Afrique de l'Ouest, et il donne jusqu'à 300 000 FCFA de bonus sur le premier dépôt.</p>
<h3>Quel est le code promo Melbet en Côte d'Ivoire ?</h3>
<p>Le même : <b>FFN</b>. Choisis bien <b>Côte d'Ivoire</b> et la devise <b>XOF</b> à l'inscription.</p>
<h3>Peut-on déposer avec Wave ?</h3>
<p>Oui, Wave fait partie des moyens de paiement proposés en Côte d'Ivoire sur la plupart des bookmakers partenaires. S'il n'apparaît pas pour toi, Orange Money, MTN MoMo et Moov Money marchent aussi.</p>
<h3>J'ai oublié le code promo à l'inscription, que faire ?</h3>
<p>Le code ne peut pas être ajouté après coup. Contacte vite le support du bookmaker par le chat avant ton premier dépôt : il arrive qu'il l'ajoute. Sinon, le bonus de bienvenue est perdu pour ce compte.</p>
</section>"""

def _chips(items):
    return ('<style>.cichips{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.cichips a{font-size:14px;font-weight:700;padding:8px 13px;border-radius:999px;border:1px solid var(--line);background:#fff;color:var(--ink)}</style>'
            '<div class="cichips">' + "".join(f'<a href="{s}.html">{l}</a>' for s, l in items) + "</div>")
def _chips_std(): return ((DAY_SLUGS["fr"][0], "📅 Pronostic foot aujourd'hui"), (DAY_SLUGS["fr"][1], "➡️ Demain"),
              ("pronostic-ligue-des-champions", "Ligue des champions"), ("pronostic-premier-league", "Premier League"),
              ("pronostic-liga", "Liga"), ("cote-de-2", "⚽ Coupon du jour"))

def _ga_deep():
    return f"""<section id="code-promo-1xbet-melbet-gabon">
<h2><span class="num">●</span> Code promo 1xBet et Melbet Gabon : FFN</h2>
<p>À Libreville, les bookmakers les plus utilisés sont <b>1xBet</b> et <b>Melbet</b>. Sur les deux, le code promo est le même : <b>FFN</b>. Tu l'entres une seule fois, à l'inscription, et ton premier dépôt est multiplié : <b>300 % de bonus, jusqu'à 300 000 FCFA</b>.</p>
<p>Voici ce que tu reçois en francs CFA (XAF) selon ton premier dépôt :</p>
<div class="tablecard"><table>
<thead><tr><th>Ton 1er dépôt</th><th>Bonus avec le code promo FFN</th><th>Total pour parier</th></tr></thead>
<tbody>{_calc_rows(3, 300000)}</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:10px">Le bonus se rejoue en paris combinés selon les conditions du bookmaker (indiquées dans ton compte, rubrique Bonus). Montants indicatifs, selon la promotion en cours.</p>
<div class="btnrow" style="justify-content:flex-start"><a class="cta" href="code-promo-1xbet.html">Code promo 1xBet : le guide</a><a class="cta alt" href="code-promo-melbet.html">Code promo Melbet : le guide</a></div>
</section>
<section id="depot-airtel-moov-gabon">
<h2><span class="num">●</span> Déposer avec Airtel Money ou Moov Money : étape par étape</h2>
<ol class="steps">
<li>Connecte-toi à ton compte et appuie sur <b>Dépôt</b>.</li>
<li>Choisis <b>Airtel Money</b> ou <b>Moov Money</b> dans la liste.</li>
<li>Entre le montant (le minimum est affiché dans la caisse) et ton numéro de téléphone.</li>
<li>Valide la demande qui arrive sur ton téléphone avec ton <b>code secret</b> Mobile Money.</li>
<li>Ton compte est crédité en quelques minutes. Au premier dépôt, le bonus du code promo FFN s'ajoute tout seul.</li>
</ol>
<div class="note">Pour retirer tes gains, utilise <b>le même numéro et le même opérateur</b> que pour ton dépôt : c'est la règle des bookmakers contre la fraude.</div>
</section>
<section id="pronostics-libreville">
<h2><span class="num">●</span> Mes pronostics pour les parieurs de Libreville</h2>
<p>Libreville vit à la même heure que Douala : les heures de mes analyses sont donc directement les tiennes. Toutes mes analyses sont gratuites.</p>
{_chips(_chips_std())}
</section>
<section id="faq-gabon">
<h2><span class="num">?</span> Les questions des parieurs gabonais</h2>
<h3>Quel est le code promo 1xBet au Gabon ?</h3>
<p>C'est <b>FFN</b>. Il donne jusqu'à 300 000 FCFA de bonus sur le premier dépôt, en francs CFA (XAF).</p>
<h3>Quel est le code promo Melbet au Gabon ?</h3>
<p>Le même : <b>FFN</b>. Choisis bien <b>Gabon</b> et la devise <b>XAF</b> à l'inscription.</p>
<h3>Mes pronostics du Cameroun sont-ils valables au Gabon ?</h3>
<p>Oui : même monnaie, même heure, mêmes matchs. Mes coupons et mes analyses marchent exactement pareil pour toi.</p>
<h3>J'ai oublié le code promo à l'inscription, que faire ?</h3>
<p>Le code ne peut pas être ajouté après coup. Contacte vite le support du bookmaker par le chat avant ton premier dépôt : il arrive qu'il l'ajoute. Sinon, le bonus de bienvenue est perdu pour ce compte.</p>
</section>"""

def _rdc_deep():
    return f"""<section id="code-promo-1xbet-melbet-rdc">
<h2><span class="num">●</span> Code promo 1xBet et Melbet RDC : FFN</h2>
<p>À Kinshasa comme à Lubumbashi, les bookmakers les plus demandés sont <b>1xBet</b> et <b>Melbet</b>. Sur les deux, le code promo est le même : <b>FFN</b>. Tu l'entres une seule fois, à l'inscription, pour activer le bonus de bienvenue sur ton premier dépôt.</p>
<h3>Dollars ou francs congolais : quelle devise choisir ?</h3>
<p>En RDC, tu peux ouvrir ton compte en <b>dollars (USD)</b> ou en <b>francs congolais (CDF)</b>. Mon conseil : choisis <b>la même devise que ton portefeuille Mobile Money</b>. Si ton M-Pesa est en dollars, ouvre ton compte en USD : tu évites les frais de conversion à chaque dépôt et à chaque retrait. Attention, la devise ne se change pas facilement après l'inscription.</p>
<div class="btnrow" style="justify-content:flex-start"><a class="cta" href="code-promo-1xbet.html">Code promo 1xBet : le guide</a><a class="cta alt" href="code-promo-melbet-rdc.html">Code promo Melbet RDC</a></div>
</section>
<section id="depot-mpesa-orange-airtel">
<h2><span class="num">●</span> Déposer avec M-Pesa, Orange Money ou Airtel Money : étape par étape</h2>
<ol class="steps">
<li>Connecte-toi à ton compte et appuie sur <b>Dépôt</b>.</li>
<li>Choisis ton moyen de paiement : <b>M-Pesa</b>, <b>Orange Money</b>, <b>Airtel Money</b> ou <b>Africell Money</b>.</li>
<li>Entre le montant (le minimum est affiché dans la caisse) et ton numéro.</li>
<li>Valide la demande qui arrive sur ton téléphone avec ton <b>code secret</b> (PIN).</li>
<li>Ton compte est crédité en quelques minutes. Au premier dépôt, le bonus du code promo FFN s'ajoute tout seul.</li>
</ol>
<div class="tablecard"><table>
<thead><tr><th>Opérateur</th><th>Numéro qui commence par</th></tr></thead>
<tbody>
<tr><td><b>M-Pesa</b> (Vodacom)</td><td>081, 082, 083</td></tr>
<tr><td><b>Orange Money</b></td><td>084, 085, 089</td></tr>
<tr><td><b>Airtel Money</b></td><td>097, 098, 099</td></tr>
<tr><td><b>Africell Money</b></td><td>090</td></tr>
</tbody></table></div>
<div class="note">Pour retirer tes gains, utilise <b>le même numéro, le même opérateur et la même devise</b> que pour ton dépôt : c'est la règle des bookmakers contre la fraude.</div>
</section>
<section id="pronostics-kinshasa">
<h2><span class="num">●</span> Mes pronostics pour les parieurs de Kinshasa et Lubumbashi</h2>
<p>Kinshasa vit à la même heure que Douala : les heures de mes analyses sont directement les tiennes. À <b>Lubumbashi, Goma et Bukavu</b>, ajoute 1 heure. Toutes mes analyses sont gratuites.</p>
{_chips(_chips_std())}
</section>
<section id="faq-rdc">
<h2><span class="num">?</span> Les questions des parieurs congolais</h2>
<h3>Quel est le code promo 1xBet en RDC ?</h3>
<p>C'est <b>FFN</b>. Il marche à Kinshasa, Lubumbashi, Goma et dans toute la RDC.</p>
<h3>Quel est le code promo Melbet en RDC ?</h3>
<p>Le même : <b>FFN</b>. Choisis bien <b>RDC</b> et ta devise (USD ou CDF) à l'inscription.</p>
<h3>Peut-on parier en dollars en RDC ?</h3>
<p>Oui. La plupart des bookmakers partenaires acceptent le dollar en RDC, et M-Pesa permet de déposer directement en USD.</p>
<h3>J'ai oublié le code promo à l'inscription, que faire ?</h3>
<p>Le code ne peut pas être ajouté après coup. Contacte vite le support du bookmaker par le chat avant ton premier dépôt : il arrive qu'il l'ajoute. Sinon, le bonus de bienvenue est perdu pour ce compte.</p>
</section>"""

CTY_DEEP = {"cote-divoire": _ci_deep, "gabon": _ga_deep, "rdc": _rdc_deep}

def country_hub_page(c):
    slug = cty_hub_slug(c)
    momo = cty_momo_list(c)
    first = _bk(c["books"][0])
    qs = [
        (f"Quel est le meilleur code promo paris sportifs {c['name']} en 2026 ?",
         f"Le code promo {first['code']} est le code partenaire de Cousin Marc, valable {c['the']} sur {first['name']} et sur la plupart des bookmakers partenaires. Il active le bonus de bienvenue (jusqu'à 300% avec le code promo FFN, soit jusqu'à 300 000 FCFA dans les pays FCFA) sur le premier dépôt."),
        (f"Comment parier {c['in']} avec Mobile Money ?",
         f"{c['name']} : après l'inscription, choisis la devise {c['cur']} puis dépose via {momo}. Le compte est crédité en quelques minutes et le bonus s'active automatiquement."),
        (f"À quelle heure sont les matchs de Ligue des champions {c['in']} ?",
         f"Un match de Ligue des champions à 21h à Paris se joue à {(19 + CTY_EXTRA.get(c['slug'], {}).get('utc', 0))}h {c['in']} jusqu'à fin octobre, puis à {(20 + CTY_EXTRA.get(c['slug'], {}).get('utc', 0))}h après le passage à l'heure d'hiver en Europe."),
        (f"Quel bookmaker choisir {c['in']} ?",
         f"Cela dépend de ton moyen de paiement et des cotes recherchées. {', '.join(_bk(s)['name'] for s in c['books'])} sont tous disponibles {c['the']} et acceptent le Mobile Money local."),
    ]
    extra = f'<script type="application/ld+json">\n{cty_faq_jsonld(qs)}\n</script>'
    return head(
        CTY_EXTRA.get(c['slug'], {}).get("title", "").replace("&", "&amp;") or f"Codes Promo Paris Sportifs {c['name']} 2026 : bonus &amp; Mobile Money | Cousin Marc",
        CTY_EXTRA.get(c['slug'], {}).get("desc") or f"Tous les codes promo paris sportifs {c['name']} 2026 : {', '.join(_bk(s)['name'] for s in c['books'])}. Bonus de bienvenue jusqu'à 300% avec le code promo FFN, dépôt {momo}. Guide de Cousin Marc.",
        f"{BASE}/{slug}.html", extra, nav=nav_fr(), lang="fr") + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">⚽ Paris sportifs {c['name']} · Mis à jour {MAJ_FR}</p>
<h1>Codes Promo <span class="hl">{c['name']}</span> 2026</h1>
<p class="sub">Les meilleurs bookmakers disponibles {c['the']}, leur bonus en {c['cur_short']} et le code promo à utiliser. Dépôt par {momo}.</p>
<div class="btnrow"><a class="cta" href="#bookmakers">Voir les codes</a><a class="cta alt" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a></div>
</div></header>
<main class="wrap">
<section id="bookmakers" style="padding-top:16px">
<h2><span class="num">01</span> Codes promo {c['in']} : le tableau</h2>
<div class="tablecard"><table>
<thead><tr><th>Bookmaker</th><th>Bonus {c['in']}</th><th>Code</th></tr></thead>
<tbody>
{cty_table_rows(c)}
</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:12px">Montants indicatifs en {c['cur']}, susceptibles d'évoluer selon les promotions en cours.</p>
<div class="hubgrid" style="margin-top:20px">
{cty_cards(c)}
</div>
</section>
<section>
<h2><span class="num">●</span> Les paris sportifs {c['in']} en bref</h2>
<p>{CTY_EXTRA.get(c['slug'], {}).get('intro', '')}</p>
<p>{CTY_EXTRA.get(c['slug'], {}).get('op_text') or _cap(CTY_EXTRA.get(c['slug'], {}).get('op', "l'opérateur national")) + " est l'opérateur national historique des jeux et paris " + c['the'] + "."} Les bookmakers en ligne de ce site sont internationaux : vérifie toujours la réglementation locale avant de jouer.</p>
</section>
{cty_guide_html(c)}
{CTY_DEEP[c['slug']]() if c['slug'] in CTY_DEEP else ""}
<section id="heure-des-matchs">
<h2><span class="num">●</span> À quelle heure sont les grands matchs {c['in']} ?</h2>
<p>Les horaires annoncés en Europe ne sont pas ceux {c['the']}. Voici la correspondance pour ne plus rater un coup d'envoi (et placer ton pari à temps) :</p>
<div class="tablecard"><table>
<thead><tr><th>Match</th><th>Heure {c['in']}<br><small>jusqu'à fin octobre</small></th><th>Heure {c['in']}<br><small>de novembre à mars</small></th></tr></thead>
<tbody>
{cty_kickoff_rows(c)}
</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:10px">{CTY_EXTRA.get(c['slug'], {}).get('tz_note', '')} L'Europe passe à l'heure d'hiver le dernier dimanche d'octobre et revient à l'heure d'été le dernier dimanche de mars.</p>
</section>
{('<section><h2><span class="num">●</span> Mes dernières analyses de match</h2><p>Les grands matchs que j&#x27;analyse cette semaine, avec mon pronostic et la cote :</p>' + matchs_list_html(4) + '<p style="margin-top:12px"><a href="pronostics.html" style="color:var(--gold);font-weight:700">→ Toutes mes analyses</a></p></section>') if MATCHS else ''}
<section>
<h2><span class="num">02</span> Comment ouvrir un compte {c['in']}</h2>
<ol class="steps">
<li><b>Choisis un bookmaker</b> dans le tableau ci-dessus.</li>
<li><b>Sélectionne « {c['name']} »</b> comme pays et <b>{c['cur_short']}</b> comme devise.</li>
<li><b>Entre le code promo</b> dans le champ prévu — sans lui, pas de bonus.</li>
<li><b>Dépose via {c['momo'][0]}</b> : le bonus (jusqu'à 300% avec le code promo FFN) est crédité immédiatement.</li>
</ol>
<div class="note">⚠️ Utilise tes vraies informations (nom, date de naissance, numéro). Un compte non conforme à ta pièce d'identité est bloqué au moment du retrait.</div>
</section>
<section>
<h2><span class="num">03</span> Dépôt et retrait {c['in']}</h2>
<p>Le Mobile Money reste le moyen le plus rapide {c['the']}. Les opérateurs acceptés par les bookmakers partenaires :</p>
<div class="tablecard"><table>
<thead><tr><th>Moyen de paiement</th><th>Usage</th><th>Délai</th></tr></thead>
<tbody>
{cty_momo_rows(c)}
</tbody></table></div>
<p style="margin-top:14px">Les {c['extra_pay']} sont également acceptés sur la plupart des plateformes. Retire toujours vers le <b>même moyen que ton dépôt</b>.</p>
<p><a href="deposer-retirer-paris-afrique.html" style="color:var(--gold);font-weight:700">→ Mon guide complet dépôt &amp; retrait en Afrique</a></p>
</section>
<section>
<h2><span class="num">04</span> Sur quoi parier {c['in']} ?</h2>
<p>{_cap(c['foot'])} : ce sont les paris les plus suivis par la communauté {c['the']}, {"d'" if c['cities'][:1] in "AEIOUÉ" else "de "}{c['cities']}. À cela s'ajoutent les grands championnats européens, la CAN et la Ligue des Champions CAF.</p>
<p>Je publie chaque jour un coupon gratuit et mes analyses sur Telegram et WhatsApp.</p>
<div class="btnrow" style="justify-content:flex-start">
<a class="cta" href="cote-de-2.html">⚽ Coupon Côte de 2</a>
<a class="cta alt" href="total-pair-impair.html">🎟️ Total Pair/Impair</a>
</div>
</section>
<section>
<h2><span class="num">05</span> Pourquoi me faire confiance ?</h2>
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">Pronostiqueur foot · communauté de 100 000+ abonnés</div></div></div>
<p style="margin-top:16px">Je teste personnellement chaque plateforme (inscription, dépôt Mobile Money, retrait) avant de la recommander. Une grande partie de ma communauté parie depuis {c['name']}.</p>
<div class="social">{social_html()}</div>
</section>
<section>
<h2><span class="num">06</span> Questions fréquentes — paris sportifs {c['name']}</h2>
<details open><summary>Les codes promo sont-ils gratuits {c['in']} ?</summary><p>Oui. Un code promo ne coûte rien : il active simplement le bonus de bienvenue maximum à l'inscription.</p></details>
<details><summary>À quelle heure sont les matchs de Ligue des champions {c['in']} ?</summary><p>Un match à 21h à Paris se joue à <b>{19 + CTY_EXTRA.get(c['slug'], {}).get('utc', 0)}h</b> {c['in']} jusqu'à fin octobre, puis à <b>{20 + CTY_EXTRA.get(c['slug'], {}).get('utc', 0)}h</b> de novembre à mars. Voir <a href="#heure-des-matchs">le tableau des horaires</a>.</p></details>
<details><summary>Quel bonus avec le code promo FFN {c['in']} ?</summary><p>Avec le code promo FFN, le bonus de bienvenue va jusqu'à 300% sur le premier dépôt chez les bookmakers partenaires{' (jusqu’à 300 000 FCFA)' if c['cur_short'] == 'FCFA' else ''}. Le montant exact dépend du bookmaker : voir le tableau en haut de page.</p></details>
<details><summary>Puis-je parier depuis mon téléphone {c['in']} ?</summary><p>Oui. Toutes les plateformes du tableau ont une application mobile ou un site optimisé, et acceptent le dépôt par {momo}.</p></details>
<details><summary>Quel est le montant minimum pour parier ?</summary><p>Le dépôt minimum est bas sur la plupart des plateformes. Pour activer certains coupons de la communauté, {"un dépôt de 3 000 FCFA (environ 5 $)" if c['cur_short'] == "FCFA" else "un dépôt d'environ 5 $"} est demandé.</p></details>
<details><summary>Les paris sportifs sont-ils autorisés {c['in']} ?</summary><p>Les paris sportifs en ligne sont pratiqués {c['the']} et réservés aux personnes majeures (18 ans et +). Renseigne-toi sur la réglementation locale en vigueur avant de jouer.</p></details>
</section>
<section>
<h2><span class="num">07</span> Codes promo dans les autres pays</h2>
<div class="related">
{cty_other_countries(c)}
</div>
</section>
<section style="border-bottom:none">
<div class="note">⚠️ Réservé aux 18 ans et +. Le jeu comporte des risques : endettement, dépendance, isolement. Ne mise que ce que tu peux te permettre de perdre. <a href="jeu-responsable.html" style="color:var(--gold)">En savoir plus</a></div>
</section>
</main>
{footer_html()}
</body></html>"""

def country_links_footer():
    return "".join(f'<a href="{cty_hub_slug(c)}.html">{html.escape(c["name"])}</a>' for c in COUNTRIES)

def country_block_for_bk(b):
    """Bloc 'par pays' insere sur la page FR d'un bookmaker.
    Pour un pays sans page dediee (hors KEEP_COUNTRY_BK), on renvoie vers le hub du pays
    plutot que vers cty_bk_slug (qui renverrait vers cette page-ci elle-meme)."""
    cs = [c for c in COUNTRIES if b["slug"] in c["books"]]
    if not cs:
        return ""
    cards = "".join(
        f'<a href="{(cty_bk_slug(b,c)+".html") if (b["slug"],c["slug"]) in KEEP_COUNTRY_BK else (cty_hub_slug(c)+".html")}"><div class="bk">{html.escape(c["name"])}</div>'
        f'<div class="cd">{html.escape(cty_bonus(b,c))}</div></a>' for c in cs)
    return (f'<section><h2><span class="num">●</span> Code promo {b["name"]} par pays</h2>'
            f'<p>Guide détaillé, bonus local et moyens de paiement Mobile Money pour ton pays :</p>'
            f'<div class="related">{cards}</div></section>')

def country_index_cards():
    out = ""
    FLAG = {"cameroun": ("🇨🇲", "#16a34a"), "cote-divoire": ("🇨🇮", "#f97316"), "senegal": ("🇸🇳", "#16a34a"), "rdc": ("🇨🇩", "#0ea5e9"),
            "benin": ("🇧🇯", "#facc15"), "mali": ("🇲🇱", "#facc15"), "togo": ("🇹🇬", "#16a34a"), "burkina-faso": ("🇧🇫", "#dc2626"), "tchad": ("🇹🇩", "#1d4ed8"), "gabon": ("🇬🇦", "#16a34a")}
    for c in COUNTRIES:
        n = len(c["books"])
        fl, fc = FLAG.get(c["slug"], ("🌍", "#2563eb"))
        out += (f'<a class="flagc" style="--fc:{fc}" href="{cty_hub_slug(c)}.html"><div class="bk" data-flag="{fl}">{html.escape(c["name"])}</div>'
                f'<div class="cd">{n} bookmakers · {c["cur_short"]}</div></a>\n')
    return out


# =====================================================================
#  1) COMPARATEUR « QUEL BOOKMAKER POUR MOI ? »  (FR)
# =====================================================================
COMPARE_SLUG = "quel-bookmaker-choisir.html"

def _compare_data():
    def card(b, bonus):
        return {"name": b["name"], "code": b["code"], "bonus": bonus, "site": b["site"],
                "guide": b["slug"] + ".html", "logo": "logos/" + _short(b) + ".png",
                "app": bool(b["apps"])}
    data = {"countries": [], "other": [], "crypto": card(_bk("code-promo-1xbit"), _bk("code-promo-1xbit")["bonus_max"])}
    for c in COUNTRIES:
        data["countries"].append({"slug": c["slug"], "name": c["name"], "in": c["in"],
            "pay": c["momo"] + ["Carte bancaire", "Crypto (USDT, BTC)"],
            "hub": cty_hub_slug(c) + ".html",
            "books": [card(_bk(sl), cty_bonus(_bk(sl), c)) for sl in c["books"]]})
    data["other"] = [card(_bk(sl), _bk(sl)["bonus_max"]) for sl in ["code-promo-1xbet", "code-promo-melbet", "code-promo-paripesa"]]
    return json.dumps(data, ensure_ascii=False)

COMPARE_JS = """<script>(function(){
var D=JSON.parse(document.getElementById('cmp-data').textContent),root=document.getElementById('cmp');if(!root)return;
var st={c:null,p:null};
function esc(t){return String(t).replace(/[&<>"]/g,function(m){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m];});}
function chips(el,items,sel,cb){el.innerHTML='';items.forEach(function(it){var b=document.createElement('button');b.type='button';b.className='chip'+(sel===it.v?' on':'');b.setAttribute('data-v',it.v);b.textContent=it.t;b.setAttribute('aria-pressed',sel===it.v?'true':'false');b.onclick=function(){cb(it.v);};el.appendChild(b);});}
function render(){
  var cs=D.countries.map(function(c){return{v:c.slug,t:c.name};}).concat([{v:'autre',t:'Autre pays'}]);
  chips(root.querySelector('.cmp-c'),cs,st.c,function(v){st.c=v;st.p=null;render();});
  var stepP=root.querySelector('.cmp-step-p'),out=root.querySelector('.cmp-out');
  if(!st.c){stepP.hidden=true;out.innerHTML='';return;}
  var C=D.countries.filter(function(x){return x.slug===st.c;})[0];
  var pays=C?C.pay:['Carte bancaire','Crypto (USDT, BTC)'];
  stepP.hidden=false;
  chips(root.querySelector('.cmp-p'),pays.map(function(p){return{v:p,t:p};}),st.p,function(v){st.p=v;render();});
  if(!st.p){out.innerHTML='';return;}
  var books=(C?C.books:D.other).slice(0,3);
  if(/Crypto/.test(st.p)&&!books.some(function(b){return b.name===D.crypto.name;})){books=books.slice(0,2).concat([D.crypto]);}
  var where=C?C['in']:'dans ton pays';
  var h='<p class="cmp-title">Ton top 3 '+esc(where)+' · dépôt '+esc(st.p)+'</p><div class="cmp-list">';
  books.forEach(function(b,i){
    h+='<article class="cmp-card'+(i===0?' best':'')+'">'+(i===0?'<span class="cmp-badge">⭐ Recommandé</span>':'')
     +'<div class="cmp-head"><img class="blogo" src="'+esc(b.logo)+'" alt="Logo '+esc(b.name)+'" width="40" height="40" loading="lazy"><div><b translate="no">'+esc(b.name)+'</b><span>Bonus : '+esc(b.bonus)+(b.app?' · appli mobile':'')+'</span></div></div>'
     +'<div class="tcode"><span translate="no">'+esc(b.code)+'</span><button class="copybtn-mini" onclick="copyCode(this,\\''+esc(b.code)+'\\')">Copier</button></div>'
     +'<div class="tactions"><a class="tgo" href="'+esc(b.site)+'" rel="sponsored nofollow">S\\'inscrire</a><a class="tmore" href="'+esc(b.guide)+'">Guide</a></div></article>';
  });
  h+='</div><p class="cmp-note">Les moyens de paiement proposés peuvent varier : vérifie la caisse du bookmaker avant ton dépôt.'+(C?' <a href="'+esc(C.hub)+'">Tout savoir sur les paris '+esc(C['in'])+' →</a>':'')+'</p>';
  out.innerHTML=h;
  if(window.gtag)gtag('event','comparator_result',{country:st.c,payment:st.p});
}
render();
})();</script>"""

def comparator_html():
    return (f'<div class="cmp" id="cmp">'
            f'<div class="cmp-step"><p class="cmp-q"><span>1</span> Tu es dans quel pays ?</p><div class="chips cmp-c"></div></div>'
            f'<div class="cmp-step cmp-step-p" hidden><p class="cmp-q"><span>2</span> Tu veux déposer comment ?</p><div class="chips cmp-p"></div></div>'
            f'<div class="cmp-out" aria-live="polite"></div>'
            f'<script type="application/json" id="cmp-data">{_compare_data()}</script>'
            f'</div>' + COMPARE_JS)

def compare_page():
    return head("Quel bookmaker choisir ? Comparateur par pays 2026 | Cousin Marc",
        "Trouve en 10 secondes le meilleur bookmaker pour ton pays et ton moyen de paiement (MTN, Orange Money, Wave, crypto), avec le bonus et le code promo.",
        f"{BASE}/{COMPARE_SLUG}", nav=nav_fr(en=COMPARE_SLUG_EN), alternates=(f"{BASE}/{COMPARE_SLUG}", f"{BASE}/{COMPARE_SLUG_EN}")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Comparateur · Mis à jour {MAJ_FR}</p>
<h1>Quel bookmaker <span class="hl">pour moi ?</span></h1>
<p class="sub">Choisis ton pays et ton moyen de paiement : je te montre les 3 bookmakers les plus adaptés, avec le bonus et le code promo à utiliser.</p>
</div></header>
<main class="wrap">
<section>{comparator_html()}</section>
<section>
<h2><span class="num">?</span> Comment je choisis</h2>
<p>Pour chaque pays, je ne garde que les bookmakers disponibles localement, qui acceptent la devise locale et que j'utilise moi-même. Le premier de la liste est celui que je recommande en priorité.</p>
<p>Un souci avec ton code ? Lis le guide <a href="code-promo-ne-marche-pas.html">« Mon code promo ne marche pas »</a>.</p>
</section>
</main>
{footer_html()}
</body></html>"""

COMPARE_SLUG_EN = "which-bookmaker.html"
_CTY_NAME_EN = {"cameroun": ("Cameroon", "in Cameroon"), "cote-divoire": ("Ivory Coast", "in Ivory Coast"), "senegal": ("Senegal", "in Senegal"),
                "rdc": ("DR Congo", "in DR Congo"), "benin": ("Benin", "in Benin"), "mali": ("Mali", "in Mali"), "togo": ("Togo", "in Togo"),
                "burkina-faso": ("Burkina Faso", "in Burkina Faso"), "gabon": ("Gabon", "in Gabon"), "tchad": ("Chad", "in Chad")}

def _bonus_en(txt):
    return (txt.replace("300% jusqu'à 300 000 FCFA", "300% up to 300,000 FCFA").replace("300% sur le 1er dépôt", "300% on your 1st deposit")
               .replace("jusqu'à", "up to").replace("Bonus de bienvenue en crypto", "Crypto welcome bonus"))

def _compare_data_en():
    def card(b, bonus):
        return {"name": b["name"], "code": b["code"], "bonus": _bonus_en(bonus), "site": b["site"],
                "guide": en_slug(b) + ".html", "logo": "logos/" + _short(b) + ".png", "app": bool(b["apps"])}
    pay_en = lambda lst: [p.replace("Carte bancaire", "Bank card") for p in lst]
    data = {"countries": [], "other": [], "crypto": card(_bk("code-promo-1xbit"), _bk("code-promo-1xbit")["bonus_max"])}
    en_hubs = {c["slug"]: c for c in COUNTRIES_EN}
    for c in COUNTRIES:
        if c["slug"] not in _CTY_NAME_EN: continue
        nm, inn = _CTY_NAME_EN[c["slug"]]
        hub = cty_en_slug(en_hubs["cameroon"]) if c["slug"] == "cameroun" else cty_hub_slug(c)
        data["countries"].append({"slug": c["slug"], "name": nm, "in": inn, "pay": pay_en(c["momo"] + ["Carte bancaire", "Crypto (USDT, BTC)"]),
            "hub": hub + ".html", "books": [card(_bk(sl), cty_bonus(_bk(sl), c)) for sl in c["books"]]})
    for c in COUNTRIES_EN:
        if c["slug"] == "cameroon": continue
        pays = [p for p, _ in c["pay"] if "/" not in p]
        if not any("card" in p.lower() for p in pays): pays.append("Bank card")
        if not any("crypto" in p.lower() for p in pays): pays.append("Crypto (USDT, BTC)")
        data["countries"].append({"slug": c["slug"], "name": c["name"], "in": "in " + c["name"], "pay": pays,
            "hub": cty_en_slug(c) + ".html",
            "books": [card(_bk(sl), "300% on your 1st deposit" if sl in FFN300 else bk_bonus(_bk(sl), "en")) for sl in CTY_EN_BOOKS]})
    data["other"] = [card(_bk(sl), _bk(sl)["bonus_max"]) for sl in ["code-promo-1xbet", "code-promo-melbet", "code-promo-paripesa"]]
    return json.dumps(data, ensure_ascii=False)

def _compare_js_en():
    js = COMPARE_JS
    for a, b in (("'Autre pays'", "'Other country'"), ("'Carte bancaire'", "'Bank card'"), ("'dans ton pays'", "'in your country'"),
                 ("Ton top 3 '", "Your top 3 '"), ("' · dépôt '", "' · deposit '"), ("⭐ Recommandé", "⭐ Recommended"),
                 ("Bonus : '", "Bonus: '"), ("' · appli mobile'", "' · mobile app'"), (">Copier<", ">Copy<"),
                 ("S\\'inscrire", "Sign up"), ("Les moyens de paiement proposés peuvent varier : vérifie la caisse du bookmaker avant ton dépôt.",
                  "Payment methods can vary: check the bookmaker’s cashier before you deposit."),
                 ("Tout savoir sur les paris '", "All about betting '")):
        assert js.count(a) >= 1, a
        js = js.replace(a, b)
    return js

def compare_page_en():
    cmp = (f'<div class="cmp" id="cmp">'
           f'<div class="cmp-step"><p class="cmp-q"><span>1</span> Which country are you in?</p><div class="chips cmp-c"></div></div>'
           f'<div class="cmp-step cmp-step-p" hidden><p class="cmp-q"><span>2</span> How do you want to deposit?</p><div class="chips cmp-p"></div></div>'
           f'<div class="cmp-out" aria-live="polite"></div>'
           f'<script type="application/json" id="cmp-data">{_compare_data_en()}</script>'
           f'</div>' + _compare_js_en())
    return head("Which Bookmaker Should I Choose? Comparison by Country 2026 | Cousin Marc",
        "Find the best bookmaker for your country and payment method in 10 seconds (MTN, Orange Money, M-Pesa, Airtel, crypto), with the bonus and the promo code to use.",
        f"{BASE}/{COMPARE_SLUG_EN}", nav=nav_en(fr=COMPARE_SLUG), lang="en",
        alternates=(f"{BASE}/{COMPARE_SLUG}", f"{BASE}/{COMPARE_SLUG_EN}")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Comparison · Updated {MAJ_EN}</p>
<h1>Which bookmaker <span class="hl">is right for me?</span></h1>
<p class="sub">Pick your country and your payment method: I show you the 3 best-suited bookmakers, with the bonus and the promo code to use.</p>
</div></header>
<main class="wrap">
<section>{cmp}</section>
<section>
<h2><span class="num">?</span> How I choose</h2>
<p>For each country, I only keep bookmakers that are available locally, accept the local currency and that I use myself. The first one on the list is the one I recommend first.</p>
<p>A problem with your code? Read my guide <a href="promo-code-not-working.html">"My promo code isn't working"</a>.</p>
</section>
</main>
{footer_html_en()}
</body></html>"""

# =====================================================================
#  2) « MON CODE PROMO NE MARCHE PAS ? »  (FR)
# =====================================================================
HELP_SLUG = "code-promo-ne-marche-pas.html"
HELP_QA = [
 ("J'ai oublié de mettre le code promo à l'inscription",
  "Chez la plupart des bookmakers, le code ne peut plus être ajouté une fois le compte créé. Contacte tout de suite le support du bookmaker (chat en direct) en expliquant que tu as oublié le code : certains acceptent de l'ajouter si tu n'as pas encore fait de dépôt. <b>Ne crée surtout pas un deuxième compte</b> : c'est interdit et ça peut bloquer tes gains."),
 ("Le site dit que le code est invalide",
  "Vérifie trois choses : le code est tapé <b>en majuscules et sans espace</b> ; tu l'écris dans le champ « Code promo » (pas « Code parrain » ni « Code ami ») ; et c'est le bon code pour ce bookmaker (voir le tableau plus bas). Si le message persiste, copie-colle le code depuis cette page."),
 ("Mon bonus n'apparaît pas après le dépôt",
  "Le bonus est souvent crédité seulement si : ton premier dépôt atteint le <b>minimum demandé</b> ; ton <b>profil est complet</b> (nom, date de naissance, téléphone confirmé) ; et le bonus de bienvenue sport est <b>activé dans ton profil</b> (rubrique « Bonus » ou « Paramètres du compte » selon le bookmaker). Attends quelques minutes puis contacte le support avec la preuve de dépôt."),
 ("Je n'arrive pas à retirer mon bonus",
  "Un bonus de bienvenue ne se retire pas directement : il faut d'abord le <b>miser un certain nombre de fois</b> sur des paris combinés avec une cote minimale (les « conditions de mise »). Elles sont indiquées dans la page Promotions du bookmaker. Ton argent réel, lui, reste retirable."),
 ("On me demande une vérification d'identité",
  "C'est normal et obligatoire avant un retrait : envoie une pièce d'identité lisible et, si demandé, un selfie. Utilise les mêmes nom et prénom que sur ton compte. Sans vérification, le retrait reste bloqué."),
 ("Mon retrait est bloqué ou refusé",
  "Les causes les plus fréquentes : conditions de mise du bonus non terminées, compte non vérifié, ou retrait demandé vers un moyen de paiement différent de celui du dépôt. Retire de préférence sur le même numéro Mobile Money que celui utilisé pour déposer."),
]

def help_page():
    jsonld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in HELP_QA]},
        ensure_ascii=False)
    rows = "".join(f'<tr><td><span translate="no">{bk_logo(b, "rlogo", 28)}{b["name"]}</span></td><td>{b["code"]}</td>'
                   f'<td><a href="{b["slug"]}.html">Guide</a></td></tr>' for b in BOOKMAKERS)
    qa = "".join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(HELP_QA))
    return head("Code promo qui ne marche pas ? Les solutions (1xBet, Melbet…) | Cousin Marc",
        "Code promo refusé, oublié à l'inscription, bonus non reçu ou retrait bloqué : toutes les solutions pas à pas pour 1xBet, Melbet, Paripesa et les autres.",
        f"{BASE}/{HELP_SLUG}", extra=f'<script type="application/ld+json">{jsonld}</script>', nav=nav_fr(en=HELP_SLUG_EN),
        alternates=(f"{BASE}/{HELP_SLUG}", f"{BASE}/{HELP_SLUG_EN}")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Aide · Mis à jour {MAJ_FR}</p>
<h1>Mon code promo <span class="hl">ne marche pas ?</span></h1>
<p class="sub">Code refusé, oublié, bonus absent ou retrait bloqué : voici les solutions qui marchent dans 9 cas sur 10.</p>
<div class="btnrow"><a class="cta" href="#solutions">Voir les solutions</a><a class="cta alt" href="https://t.me/marc_prono" rel="nofollow">Me poser la question</a></div>
</div></header>
<main class="wrap">
<section id="solutions">
<h2><span class="num">01</span> Les problèmes les plus fréquents</h2>
{qa}
</section>
<section>
<h2><span class="num">02</span> Le bon code pour chaque bookmaker</h2>
<p>Attention : tous les bookmakers n'utilisent pas le même code.</p>
<div class="tablecard"><table><thead><tr><th>Bookmaker</th><th>Code</th><th></th></tr></thead><tbody>{rows}</tbody></table></div>
</section>
<section>
<h2><span class="num">03</span> Toujours bloqué ?</h2>
<p>Rejoins mon canal Telegram et suis mes conseils pour t'inscrire avec le bon code et éviter les erreurs les plus fréquentes.</p>
<div class="btnrow" style="justify-content:flex-start"><a class="cta" href="https://t.me/marc_prono" rel="nofollow">Écrire sur Telegram</a><a class="cta alt" href="{COMPARE_SLUG}">Choisir un autre bookmaker</a></div>
</section>
</main>
{footer_html()}
</body></html>"""

HELP_SLUG_EN = "promo-code-not-working.html"
HELP_QA_EN = [
 ("I forgot to enter the promo code when I registered",
  "With most bookmakers, the code cannot be added once the account is created. Contact the bookmaker's support right away (live chat) and explain that you forgot the code: some will add it if you have not made a deposit yet. <b>Never open a second account</b>: it is forbidden and can get your winnings blocked."),
 ("The site says the code is invalid",
  "Check three things: the code is typed <b>in capital letters with no space</b>; you enter it in the \"Promo code\" field (not \"Referral code\" or \"Friend code\"); and it is the right code for that bookmaker (see the table below). If the message stays, copy and paste the code from this page."),
 ("My bonus did not show up after my deposit",
  "The bonus is often credited only if: your first deposit reaches the <b>required minimum</b>; your <b>profile is complete</b> (name, date of birth, confirmed phone number); and the sports welcome bonus is <b>activated in your profile</b> (\"Bonuses\" or \"Account settings\", depending on the bookmaker). Wait a few minutes, then contact support with your proof of deposit."),
 ("I can't withdraw my bonus",
  "A welcome bonus cannot be withdrawn straight away: you first have to <b>wager it a number of times</b> on accumulators with a minimum odds (the \"wagering requirements\"). They are shown on the bookmaker's Promotions page. Your real money, on the other hand, can always be withdrawn."),
 ("I'm asked for an identity check",
  "This is normal and required before a withdrawal: send a clear ID document and, if asked, a selfie. Use the same first and last name as on your account. Without verification, the withdrawal stays blocked."),
 ("My withdrawal is blocked or refused",
  "The most common causes: bonus wagering not finished, account not verified, or a withdrawal requested to a different payment method than the deposit. Withdraw to the same Mobile Money number you used to deposit."),
]

def help_page_en():
    jsonld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in HELP_QA_EN]},
        ensure_ascii=False)
    rows = "".join(f'<tr><td><span translate="no">{bk_logo(b, "rlogo", 28)}{b["name"]}</span></td><td>{b["code"]}</td>'
                   f'<td><a href="{en_slug(b)}.html">Guide</a></td></tr>' for b in BOOKMAKERS)
    qa = "".join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(HELP_QA_EN))
    return head("Promo Code Not Working? The Fixes (1xBet, Melbet…) | Cousin Marc",
        "Promo code refused, forgotten at sign-up, bonus not received or withdrawal blocked: step-by-step fixes for 1xBet, Melbet, Paripesa and the other bookmakers.",
        f"{BASE}/{HELP_SLUG_EN}", extra=f'<script type="application/ld+json">{jsonld}</script>', nav=nav_en(fr=HELP_SLUG), lang="en",
        alternates=(f"{BASE}/{HELP_SLUG}", f"{BASE}/{HELP_SLUG_EN}")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Help · Updated {MAJ_EN}</p>
<h1>My promo code <span class="hl">isn't working?</span></h1>
<p class="sub">Code refused, forgotten, bonus missing or withdrawal blocked: here are the fixes that work 9 times out of 10.</p>
<div class="btnrow"><a class="cta" href="#solutions">See the fixes</a><a class="cta alt" href="https://t.me/marc_prono" rel="nofollow">Ask me</a></div>
</div></header>
<main class="wrap">
<section id="solutions">
<h2><span class="num">01</span> The most common problems</h2>
{qa}
</section>
<section>
<h2><span class="num">02</span> The right code for each bookmaker</h2>
<p>Careful: not every bookmaker uses the same promo code.</p>
<div class="tablecard"><table><thead><tr><th>Bookmaker</th><th>Promo code</th><th></th></tr></thead><tbody>{rows}</tbody></table></div>
</section>
<section>
<h2><span class="num">03</span> Still stuck?</h2>
<p>Join my Telegram channel and follow my tips to sign up with the right code and avoid the most common mistakes.</p>
<div class="btnrow" style="justify-content:flex-start"><a class="cta" href="https://t.me/marc_prono" rel="nofollow">Message me on Telegram</a><a class="cta alt" href="promo-codes.html">All my promo codes</a></div>
</section>
</main>
{footer_html_en()}
</body></html>"""

# =====================================================================
#  3) PAGES « MATCH DU JOUR »  (FR) — remplies depuis matchs.txt
# =====================================================================
MATCHS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "matchs.txt")
MATCHS_TEMPLATE = """# =============================================================
#  PRONOSTICS « MATCH DU JOUR » — Cousin Marc
#  Ajoute un bloc par match, separe par une ligne ---
#  Les lignes qui commencent par # sont ignorees.
#  Puis relance :  python build2.py
#
#  Champs :
#    date        : AAAA-MM-JJ HH:MM   (heure du coup d'envoi)
#    competition : ex. Ligue des Champions
#    equipe1     : equipe a domicile
#    equipe2     : equipe a l'exterieur
#    pronostic   : ex. Les deux equipes marquent
#    cote        : ex. 1.75
#    bookmaker   : 1xbet, melbet, paripesa, megapari, winwin, betandyou,
#                  betwiner, linebet, 1xbit, fastparie, afroparie, 1win, goldpari
#    resultat    : (facultatif, apres le match) gagne / perdu / rembourse
#    analyse     : texte libre, sur une ou plusieurs lignes (toujours en dernier)
#
#  Exemple (enleve les # pour l'activer) :
# ---
# date: 2026-10-21 21:00
# competition: Ligue des Champions
# equipe1: PSG
# equipe2: Real Madrid
# pronostic: Les deux equipes marquent
# cote: 1.72
# bookmaker: 1xbet
# analyse: Le PSG marque a domicile depuis 12 matchs.
# Le Real a encaisse au moins un but lors de 4 de ses 5 derniers deplacements.
# =============================================================
"""
_JOURS_FR = ["lundi","mardi","mercredi","jeudi","vendredi","samedi","dimanche"]

def _slugify(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")

def load_matchs():
    if not os.path.exists(MATCHS_FILE):
        open(MATCHS_FILE, "w", encoding="utf-8").write(MATCHS_TEMPLATE)
        return []
    out = []
    for block in re.split(r"^\s*---\s*$", open(MATCHS_FILE, encoding="utf-8").read(), flags=re.M):
        lines = [l for l in block.splitlines() if l.strip() and not l.lstrip().startswith("#")]
        if not lines: continue
        m, key = {}, None
        for l in lines:
            mm = re.match(r"^\s*(date|competition|sport|equipe1|equipe2|pronostic_en|pronostic_es|pronostic_ar|pronostic|cote|bookmaker|resultat|combine|proba|score|images?|analyse_en|analyse_ar|analyse)\s*:\s*(.*)$", l, re.I)
            if mm and key != "analyse":
                key = mm.group(1).lower(); m[key] = mm.group(2).strip()
            elif key in ("analyse", "analyse_en", "analyse_ar"):
                m[key] += "\n" + l.strip()
        need = ["date", "equipe1", "equipe2", "pronostic"]
        if any(not m.get(k) for k in need):
            print("  ! match ignore (champ manquant) :", m.get("equipe1", "?"), "-", m.get("equipe2", "?")); continue
        try:
            m["dt"] = datetime.datetime.strptime(m["date"], "%Y-%m-%d %H:%M")
        except ValueError:
            print("  ! date invalide (format AAAA-MM-JJ HH:MM) :", m["date"]); continue
        bk = "code-promo-" + m.get("bookmaker", "1xbet").lower().replace(" ", "")
        m["bk"] = _bk(bk) if any(b["slug"] == bk for b in BOOKMAKERS) else BOOKMAKERS[0]
        m["slug"] = f'pronostic-{_slugify(m["equipe1"])}-{_slugify(m["equipe2"])}-{m["dt"]:%Y-%m-%d}'
        out.append(m)
    out.sort(key=lambda x: x["dt"], reverse=True)
    return out

MATCHS = load_matchs()
try:  # logos des equipes + id ESPN du match (score en direct) : voir team_logos.py
    import team_logos; team_logos.attach(MATCHS)
except Exception as _e:
    print("  ! logos ESPN ignores :", _e)

def mteams_html(m, n1, n2, vs="vs", big=False, lang="fr"):
    """Noms des deux equipes avec leur logo ; data-live = le site affiche le score en direct (app.js)."""
    E = m.get("espn") or {}
    sz = 56 if big else 30
    def side(n, g):
        img = f'<img class="tlogo" src="{g}" alt="" width="{sz}" height="{sz}" loading="lazy" decoding="async">' if g else ""
        return f'<b>{img}<i>{html.escape(n)}</i></b>'
    live = ""
    if E.get("e"):
        ko = int((m["dt"] - datetime.datetime(1970, 1, 1)).total_seconds() - 3600) * 1000  # Douala = UTC+1
        live = f' data-live="{E["l"]}|{E["e"]}|{E["d"]}|{E["t1"]}|{E["t2"]}" data-ko="{ko}"'
    cls = "mteams lg" if (E.get("g1") or E.get("g2")) else "mteams"
    mid = f'<span class="mvs">{vs}</span>'
    if E.get("f1") is not None and E.get("f2") is not None:  # match termine : score final ESPN
        lab = {"fr": "Score final", "en": "Full time", "es": "Final", "ar": "النتيجة النهائية"}.get(lang, "Score final")
        mid = f'<span class="mvs sc post">{html.escape(E["f1"])} - {html.escape(E["f2"])}<small>{lab}</small></span>'
        live = ""
    return f'<div class="{cls}" dir="ltr"{live}>{side(n1, E.get("g1"))}{mid}{side(n2, E.get("g2"))}</div>'

def _date_fr(dt):
    return f'{_JOURS_FR[dt.weekday()]} {dt.day} {_MOIS_FR[dt.month-1]} {dt.year} à {dt:%H:%M}'

_RES_FR = {"gagne": ("✅ Gagné", "win"), "gagné": ("✅ Gagné", "win"), "perdu": ("❌ Perdu", "lose"), "rembourse": ("↩️ Remboursé", "void"), "remboursé": ("↩️ Remboursé", "void")}

SPORT_EMO = {"foot": "⚽", "basket": "🏀", "tennis": "🎾", "hockey": "🏒"}
SPORT_LD = {"foot": "Football", "basket": "Basketball", "tennis": "Tennis", "hockey": "Ice hockey"}
def sport_of(m):
    s = (m.get("sport") or "foot").strip().lower()
    return {"football": "foot", "basketball": "basket", "nba": "basket", "nhl": "hockey", "hockey sur glace": "hockey"}.get(s, s) if s else "foot"
def is_foot(m): return sport_of(m) == "foot"
def has_draw(m): return sport_of(m) in ("foot", "hockey")
def emo(m): return SPORT_EMO.get(sport_of(m), "⚽")

def match_card(m, link=True):
    res = _RES_FR.get(m.get("resultat", "").lower())
    status = f'<span class="mstatus {res[1]}">{res[0]}</span>' if res else '<span class="mstatus soon">À venir</span>'
    cote = f'<b>@{html.escape(m["cote"])}</b>' if m.get("cote") else ""
    inner = (f'<div class="mmeta">{"" if is_foot(m) else emo(m) + " "}{html.escape(m.get("competition", "Football"))} · {m["dt"].day} {_MOIS_FR[m["dt"].month-1]} · {m["dt"]:%H:%M}</div>'
             + mteams_html(m, m["equipe1"], m["equipe2"], big=not link) +
             f'<div class="mpick"><span>{html.escape(m["pronostic"])}</span>{cote}</div>{status}')
    return f'<a class="mcard" href="{m["slug"]}.html">{inner}</a>' if link else f'<div class="mcard big">{inner}</div>'

def matchs_list_html(limit=6, exclude=None):
    items = [m for m in MATCHS if m["slug"] != exclude][:limit]
    return f'<div class="mgrid">{"".join(match_card(m) for m in items)}</div>' if items else ""


# ---------------------------------------------------------------- Fiche Google des matchs (SportsEvent)
# Stade de l'equipe qui recoit : (stade, ville, code pays). Ajoute une ligne pour chaque nouvelle equipe a domicile.
HOME_VENUE = {
    "Atalanta": ("Gewiss Stadium", "Bergame", "IT"),
    "Benfica": ("Estádio da Luz", "Lisbonne", "PT"),
    "Arsenal": ("Emirates Stadium", "Londres", "GB"),
    "Galatasaray": ("RAMS Park", "Istanbul", "TR"), "Atlético Madrid": ("Riyadh Air Metropolitano", "Madrid", "ES"),
    "Villarreal": ("Estadio de la Cerámica", "Villarreal", "ES"), "RC Lens": ("Stade Bollaert-Delelis", "Lens", "FR"),
    "RB Leipzig": ("Red Bull Arena", "Leipzig", "DE"), "Roma": ("Stadio Olimpico", "Rome", "IT"),
    "Manchester City": ("Etihad Stadium", "Manchester", "GB"), "Bodo Glimt": ("Aspmyra Stadion", "Bodø", "NO"),
    "Feyenoord": ("De Kuip", "Rotterdam", "NL"), "PSG": ("Parc des Princes", "Paris", "FR"),
    "Real Madrid": ("Santiago Bernabéu", "Madrid", "ES"), "Barcelone": ("Spotify Camp Nou", "Barcelone", "ES"),
    "Fenerbahçe": ("Stade Şükrü Saracoğlu", "Istanbul", "TR"), "Liverpool": ("Anfield", "Liverpool", "GB"),
    "Naples": ("Stadio Diego Armando Maradona", "Naples", "IT"), "Porto": ("Estádio do Dragão", "Porto", "PT"),
    "VfB Stuttgart": ("MHPArena", "Stuttgart", "DE"), "Como": ("Stadio Giuseppe Sinigaglia", "Côme", "IT"),
    "Lille": ("Stade Pierre-Mauroy", "Villeneuve-d'Ascq", "FR"), "Aston Villa": ("Villa Park", "Birmingham", "GB"),
    "Bayern Munich": ("Allianz Arena", "Munich", "DE"),
    "Everton": ("Hill Dickinson Stadium", "Liverpool", "GB"), "Strasbourg": ("Stade de la Meinau", "Strasbourg", "FR"),
    "Real Betis": ("Estadio Benito Villamarín", "Séville", "ES"), "Leeds United": ("Elland Road", "Leeds", "GB"),
    "Nottingham Forest": ("City Ground", "Nottingham", "GB"),
    "Le Havre": ("Stade Océane", "Le Havre", "FR"), "Chelsea": ("Stamford Bridge", "Londres", "GB"),
    "Marseille": ("Orange Vélodrome", "Marseille", "FR"), "Manchester United": ("Old Trafford", "Manchester", "GB"),
    "AEK Athènes": ("OPAP Arena", "Athènes", "GR"), "Borussia Dortmund": ("Signal Iduna Park", "Dortmund", "DE"),
    "Milan": ("San Siro", "Milan", "IT"), "Juventus": ("Allianz Stadium", "Turin", "IT"),
    "Udinese": ("Bluenergy Stadium", "Udine", "IT"), "Levante": ("Ciutat de València", "Valence", "ES"),
    "Racing Santander": ("El Sardinero", "Santander", "ES"),     "Slavia Prague": ("Fortuna Arena", "Prague", "CZ"),
    "Toulouse": ("Stadium de Toulouse", "Toulouse", "FR"), "Bayer Leverkusen": ("BayArena", "Leverkusen", "DE"),
    "Brentford": ("Gtech Community Stadium", "Londres", "GB"),
}
ORGANIZER = {"Ligue des Champions": ("UEFA", "https://www.uefa.com"), "Ligue Europa": ("UEFA", "https://www.uefa.com"), "Ligue Conférence": ("UEFA", "https://www.uefa.com"), "NBA": ("NBA", "https://www.nba.com"), "NHL": ("NHL", "https://www.nhl.com"), "Tennis": ("ATP Tour", "https://www.atptour.com"),
             "Ligue 1": ("Ligue de Football Professionnel", "https://www.lfp.fr"), "Premier League": ("Premier League", "https://www.premierleague.com"),
             "Liga": ("LaLiga", "https://www.laliga.com"), "Liga 2": ("LaLiga Hypermotion", "https://www.laliga.com"), "CAN": ("CAF", "https://www.cafonline.com")}

def sports_event_ld(m, desc):
    e1, e2 = m["equipe1"], m["equipe2"]
    _typ = "Person" if sport_of(m) == "tennis" else "SportsTeam"
    t1, t2 = {"@type": _typ, "name": e1}, {"@type": _typ, "name": e2}
    start = m["dt"]; end = start + datetime.timedelta(hours=2 if is_foot(m) else 3)
    # Lieu : uniquement si le stade de l'equipe a domicile est dans HOME_VENUE (verifie). Sinon on n'invente rien : pas de "location".
    _venue = HOME_VENUE.get(e1) if is_foot(m) else None
    _loc = None
    if _venue:
        stade, ville, pays = _venue
        addr = {"@type": "PostalAddress", "addressLocality": ville}
        if pays: addr["addressCountry"] = pays
        _loc = {"@type": "Place", "name": stade, "address": addr}
    org = ORGANIZER.get(m.get("competition", ""), (m.get("competition", "Football"), BASE))
    return {"@context": "https://schema.org", "@type": "SportsEvent", "name": f"{e1} vs {e2}",
            "description": desc, "sport": SPORT_LD.get(sport_of(m), "Football"),
            "startDate": start.strftime("%Y-%m-%dT%H:%M") + "+01:00",   # heures saisies en heure du Cameroun
            "endDate": end.strftime("%Y-%m-%dT%H:%M") + "+01:00",
            "eventStatus": "https://schema.org/EventScheduled",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "image": [f"{BASE}/og-cousinmarc-v3.jpg"],
            **({"homeTeam": t1, "awayTeam": t2} if _typ == "SportsTeam" else {}), "competitor": [t1, t2], "performer": [t1, t2],
            **({"location": _loc} if _loc else {}),
            "organizer": {"@type": "Organization", "name": org[0], "url": org[1]}}

# ---------------------------------------------------------------- Probabilites + score probable + FAQ (comme Forebet)
_PB_TXT = {
    "fr": {"a1two": "D'après mon estimation, {f} part favori avec {p} % de chances de gagner, contre {o} % pour l'adversaire.", "a4b": 'Le match commence le {w} (heure de Douala).', "h": "📈 Mes probabilités", "win": "Victoire {t}", "draw": "Match nul", "score": "Score probable", "note": "Mon estimation personnelle, d'après la forme des deux équipes et les cotes du marché.",
           "faq": "Questions fréquentes", "q1": "Qui va gagner {a} – {b} ?", "q2": "Quel est le score probable de {a} – {b} ?", "q3": "Quel est le pronostic de Cousin Marc pour {a} – {b} ?", "q4": "À quelle heure se joue {a} – {b} ?",
           "a1fav": "D'après mon estimation, {f} part favori avec {p} % de chances de gagner. Le match nul est à {d} % et l'autre équipe à {o} %.",
           "a1eq": "C'est un match très serré : {p1} % pour {a}, {d} % pour le nul et {p2} % pour {b}.",
           "a2": "Mon score probable est {s}. C'est le résultat le plus logique selon moi, pas une certitude.",
           "a3": "Mon pronostic : {p}.", "a3c": " Cote : {c}.", "a4": "Le coup d'envoi est le {w} (heure de Douala et de Paris en hiver).", "res": "Score final : voir l'analyse ci-dessus."},
    "en": {"a1two": 'By my estimate, {f} are the favourites with a {p}% chance of winning, against {o}% for the opponent.', "a4b": 'The game starts on {w} (Lagos and Douala time).', "h": "📈 My probabilities", "win": "{t} win", "draw": "Draw", "score": "Predicted score", "note": "My own estimate, based on both teams' form and market odds.",
           "faq": "Frequently asked questions", "q1": "Who will win {a} vs {b}?", "q2": "What is the predicted score for {a} vs {b}?", "q3": "What is Cousin Marc's prediction for {a} vs {b}?", "q4": "What time is {a} vs {b}?",
           "a1fav": "By my estimate, {f} are the favourites with a {p}% chance of winning. The draw is at {d}% and the other side at {o}%.",
           "a1eq": "It is a very tight game: {p1}% for {a}, {d}% for the draw and {p2}% for {b}.",
           "a2": "My predicted score is {s}. It is the most logical outcome in my view, not a certainty.",
           "a3": "My prediction: {p}.", "a3c": " Odds: {c}.", "a4": "Kick-off is on {w} (Lagos and Douala time).", "res": ""},
    "ar": {"a1two": 'حسب تقديري، {f} هو المرشح الأوفر حظًا بنسبة فوز {p}٪ مقابل {o}٪ للمنافس.', "a4b": 'تبدأ المباراة يوم {w}.', "h": "📈 احتمالاتي", "win": "فوز {t}", "draw": "تعادل", "score": "النتيجة المتوقعة", "note": "تقديري الشخصي بناءً على مستوى الفريقين واحتمالات السوق.",
           "faq": "أسئلة شائعة", "q1": "من سيفوز في مباراة {a} و{b}؟", "q2": "ما هي النتيجة المتوقعة لمباراة {a} و{b}؟", "q3": "ما هو توقع كوزين مارك لمباراة {a} و{b}؟", "q4": "متى تبدأ مباراة {a} و{b}؟",
           "a1fav": "حسب تقديري، {f} هو المرشح الأوفر حظًا بنسبة فوز {p}٪. التعادل {d}٪ والفريق الآخر {o}٪.",
           "a1eq": "مباراة متقاربة جدًا: {p1}٪ لـ{a} و{d}٪ للتعادل و{p2}٪ لـ{b}.",
           "a2": "النتيجة المتوقعة عندي هي {s}. هذه النتيجة الأكثر منطقية في رأيي، وليست مضمونة.",
           "a3": "توقعي: {p}.", "a3c": " الاحتمال: {c}.", "a4": "تنطلق المباراة يوم {w} (بتوقيت الجزائر وتونس والمغرب).", "res": ""},
}

def _proba(m):
    try:
        p = [int(x) for x in re.split(r"[-/ ]+", m.get("proba", "").strip()) if x]
        if len(p) == 2 and sum(p) in (99, 100, 101): return [p[0], 0, p[1]]
        return p if len(p) == 3 and sum(p) in (99, 100, 101) else None
    except ValueError:
        return None

# ---------------------------------------------------------------- Autres options de pari (3 niveaux : prudent / équilibré / audacieux)
_ALT_L = {
 "fr": {"h": "Autres options de pari", "lv": ("🟢 Prudent", "🟡 Équilibré", "🔴 Audacieux"),
        "note": "Ce sont des idées d'après mon analyse, pas des certitudes. Vérifie que la cote existe et compare-la avant de jouer.",
        "dc": "{f} ou nul (double chance) · {p} % de chances selon mon estimation", "o05": "Plus de 0,5 but dans le match",
        "fu35": "{f} gagne et moins de 3,5 buts", "u35": "Moins de 3,5 buts", "hcp": "{f} gagne avec 2 buts d'écart ou plus (handicap -1)",
        "draw": "Match nul · {p} % de chances selon mon estimation", "btts": "Les deux équipes marquent",
        "bm": "{f} gagne avec plus de {x} points d'écart", "tot": "Plus de {n} points au total (si la ligne existe)",
        "hot": "{f} gagne, prolongation et tirs au but inclus", "hu": "Moins de 6,5 buts dans le match", "hh": "{f} gagne avec 2 buts d'écart ou plus (handicap -1,5)",
        "s1": "{f} gagne au moins un set", "s20": "{f} gagne 2 sets à 0", "o25": "Plus de 2,5 sets dans le match", "g": "Moins de 22,5 jeux (si la ligne existe)"},
 "en": {"h": "Other betting options", "lv": ("🟢 Safe", "🟡 Balanced", "🔴 Bold"),
        "note": "These are ideas based on my analysis, not certainties. Check the odds exist and compare them before you bet.",
        "dc": "{f} or draw (double chance) · {p}% chance by my estimate", "o05": "Over 0.5 goals in the match",
        "fu35": "{f} win and under 3.5 goals", "u35": "Under 3.5 goals", "hcp": "{f} win by 2+ goals (handicap -1)",
        "draw": "Draw · {p}% chance by my estimate", "btts": "Both teams to score",
        "bm": "{f} win by more than {x} points", "tot": "Over {n} total points (if the line exists)",
        "hot": "{f} win, including overtime and shootout", "hu": "Under 6.5 goals in the game", "hh": "{f} win by 2+ goals (puck line -1.5)",
        "s1": "{f} win at least one set", "s20": "{f} win 2 sets to 0", "o25": "Over 2.5 sets in the match", "g": "Under 22.5 games (if the line exists)"},
 "ar": {"h": "خيارات رهان أخرى", "lv": ("🟢 حذر", "🟡 متوازن", "🔴 جريء"),
        "note": "هذه أفكار مبنية على تحليلي وليست مؤكدة. تأكد من وجود النسبة وقارنها قبل اللعب.",
        "dc": "{f} أو تعادل (فرصة مزدوجة) · {p}٪ حسب تقديري", "o05": "أكثر من 0.5 هدف في المباراة",
        "fu35": "فوز {f} وأقل من 3.5 أهداف", "u35": "أقل من 3.5 أهداف", "hcp": "فوز {f} بفارق هدفين أو أكثر",
        "draw": "تعادل · {p}٪ حسب تقديري", "btts": "كلا الفريقين يسجل",
        "bm": "فوز {f} بأكثر من {x} نقطة", "tot": "أكثر من {n} نقطة في المجموع (إن وُجد الخط)",
        "hot": "فوز {f} مع احتساب الوقت الإضافي وركلات الترجيح", "hu": "أقل من 6.5 أهداف في المباراة", "hh": "فوز {f} بفارق هدفين أو أكثر (-1.5)",
        "s1": "{f} يفوز بمجموعة واحدة على الأقل", "s20": "فوز {f} 2-0 في المجموعات", "o25": "أكثر من 2.5 مجموعة", "g": "أقل من 22.5 شوطًا (إن وُجد الخط)"},
}
def alt_bets_html(m, lang, e1, e2, pick, p):
    L = _ALT_L[lang]; es = html.escape
    sp = sport_of(m)
    items = []
    if sp == "foot":
        fav, pf = (e1, p[0]) if p[0] >= p[2] else (e2, p[2])
        main_dc = (" ou nul" in pick.lower()) or (" or draw" in pick.lower()) or ("أو تعادل" in pick)
        strong = pf >= 60
        items.append(L["o05"] if main_dc else L["dc"].format(f=fav, p=pf + p[1]))
        items.append(L["fu35"].format(f=fav) if strong else L["u35"])
        items.append(L["hcp"].format(f=fav) if strong else (L["draw"].format(p=p[1]) if p[1] >= 28 else L["btts"]))
    else:
        sc = re.match(r"\s*(\d+)\s*-\s*(\d+)", m.get("score", "") or "")
        fav, pf = (e1, p[0]) if p[0] >= p[2] else (e2, p[2])
        if sp == "basket" and sc:
            a, b = int(sc.group(1)), int(sc.group(2)); diff, tot = abs(a - b), a + b
            x1 = max(2.5, round(diff * 0.45) + 0.5); x2 = max(x1 + 3, round(diff * 0.85) + 0.5)
            items = [L["tot"].format(n=str(max(150, tot - 15) - 0.5).replace(".", ",") if lang == "fr" else str(max(150, tot - 15) - 0.5)),
                     L["bm"].format(f=fav, x=str(x1).replace(".", ",") if lang == "fr" else x1),
                     L["bm"].format(f=fav, x=str(x2).replace(".", ",") if lang == "fr" else x2)]
        elif sp == "hockey":
            items = [L["hot"].format(f=fav), L["hu"], L["hh"].format(f=fav)]
        elif sp == "tennis":
            items = [L["s1"].format(f=fav), L["s20"].format(f=fav) if pf >= 60 else L["o25"], L["g"]]
        else:
            return ""
    chips = "".join(f'<div style="display:flex;gap:10px;align-items:flex-start;margin:8px 0"><b style="flex:0 0 7.5em;font-size:.9em">{lv}</b><span>{es(txt)}</span></div>'
                    for lv, txt in zip(L["lv"], items))
    return (f'<div style="margin-top:16px;padding:16px 18px;border-radius:14px;border:1px solid #DDE4EE"><h3 style="margin:0 0 6px">{L["h"]}</h3>{chips}'
            f'<p style="margin:10px 0 0;font-size:.85em;opacity:.75">{L["note"]}</p></div>')

def proba_html(m, lang, e1, e2, pick, when):
    """Bloc probabilites + FAQ (html, json-ld FAQPage). Vide si pas de champ proba."""
    p = _proba(m)
    if not p: return "", ""
    T = _PB_TXT[lang]; es = html.escape
    two = not has_draw(m)
    rows = [(T["win"].format(t=e1), p[0], "#16A36A")] + ([] if two else [(T["draw"], p[1], "#9CA3AF")]) + [(T["win"].format(t=e2), p[2], "#14243A")]
    bars = "".join(f'<div style="display:flex;align-items:center;gap:10px;margin:8px 0"><span style="flex:0 0 42%;font-size:.95em">{es(lab)}</span>'
                   f'<span style="flex:1;background:#DDE4EE;border-radius:99px;height:12px;overflow:hidden"><span style="display:block;height:100%;width:{v}%;background:{c};border-radius:99px"></span></span>'
                   f'<b style="flex:0 0 3.2em;text-align:end">{v}%</b></div>' for lab, v, c in rows)
    sc = es(m.get("score", "").strip())
    block = (f'<div style="margin-top:20px;padding:16px 18px;border-radius:14px;border:1px solid #DDE4EE"><h3 style="margin:0 0 6px">{T["h"]}</h3>{bars}'
             + (f'<p style="margin:12px 0 4px;font-size:1.1em">{T["score"]}{" :" if lang == "fr" else ":"} <b>{es(e1)} {sc} {es(e2)}</b></p>' if sc else "")
             + f'<p style="margin:6px 0 0;font-size:.85em;opacity:.75">{T["note"]}</p></div>')
    if two:
        fav, pf, po = (e1, p[0], p[2]) if p[0] >= p[2] else (e2, p[2], p[0])
        a1 = T["a1two"].format(f=fav, p=pf, o=po)
    elif max(p[0], p[2]) - min(p[0], p[2]) <= 8:
        a1 = T["a1eq"].format(p1=p[0], d=p[1], p2=p[2], a=e1, b=e2)
    else:
        fav, pf, po = (e1, p[0], p[2]) if p[0] > p[2] else (e2, p[2], p[0])
        a1 = T["a1fav"].format(f=fav, p=pf, d=p[1], o=po)
    qa = [(T["q1"].format(a=e1, b=e2), a1)]
    if sc: qa.append((T["q2"].format(a=e1, b=e2), T["a2"].format(s=f"{e1} {m['score'].strip()} {e2}")))
    qa.append((T["q3"].format(a=e1, b=e2), T["a3"].format(p=pick) + (T["a3c"].format(c=m["cote"]) if m.get("cote") else "")))
    qa.append((T["q4"].format(a=e1, b=e2), (T["a4"] if not two else T["a4b"]).format(w=when)))
    faq = f'<section><h2>{T["faq"]}</h2>' + "".join(f'<h3>{es(q)}</h3><p>{es(a)}</p>' for q, a in qa) + "</section>"
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    return block + alt_bets_html(m, lang, e1, e2, pick, p), faq + f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'



# ---------------------------------------------------------------- Pages par equipe et par type de pari
TEAM_INTRO = {  # equipe (nom FR de matchs.txt) -> (intro FR, intro EN)
 "Real Madrid": ("Le Real Madrid est le club le plus titré de la Ligue des champions et l'un des plus suivis en Afrique. Quand il joue, tout le monde parie : voici toutes mes analyses du Real, avec mon pronostic avant le match et le résultat après.",
                 "Real Madrid are the most successful club in Champions League history and one of the most followed in Africa. When they play, everybody bets: here are all my Real Madrid analyses, with my pick before the game and the result after."),
 "PSG": ("Le PSG est le club le plus suivi d'Afrique francophone. Ligue 1 ou Ligue des champions, je publie une analyse pour chaque grand match des Parisiens, et je garde le résultat en ligne.",
         "PSG are the most followed club in French-speaking Africa. Ligue 1 or Champions League, I publish an analysis of every big Paris game, and the result stays online."),
 "Barcelone": ("Le FC Barcelone joue toujours pour marquer : ses matchs sont parfaits pour les paris sur les buts. Toutes mes analyses du Barça et leurs résultats.",
               "Barcelona always play to score, which makes their games perfect for goals markets. All my Barça analyses and their results."),
 "Manchester United": ("Manchester United reste l'un des clubs les plus populaires au monde, malgré des saisons irrégulières. Mes pronostics des grands matchs des Red Devils.",
                       "Manchester United remain one of the most popular clubs in the world, despite up-and-down seasons. My predictions for every big Red Devils game."),
 "Atlético Madrid": ("L'Atlético de Simeone est redoutable à domicile et souvent sous-coté par les bookmakers. Mes analyses de l'Atlético Madrid et leurs résultats.",
                     "Simeone's Atlético are tough at home and often underrated by bookmakers. My Atlético Madrid analyses and their results."),
 "Arsenal": ("Arsenal joue les premiers rôles en Premier League et en Ligue des champions. Voici tous mes pronostics des Gunners, avec le résultat de chacun.",
             "Arsenal are among the top sides in the Premier League and the Champions League. Here are all my Gunners predictions, with the result of each one."),
 "Villarreal": ("Le « Sous-marin jaune » est une équipe joueuse, dangereuse chez elle au stade de la Cerámica. Mes analyses de Villarreal et leurs résultats.",
                "The Yellow Submarine are an attacking side, dangerous at home at La Cerámica. My Villarreal analyses and their results."),
 "Roma": ("La Roma est une équipe solide, souvent impliquée dans des matchs serrés. Mes pronostics de la Roma en Serie A et en Europe.",
          "Roma are a solid side, often involved in tight games. My Roma predictions in Serie A and in Europe."),
 "RB Leipzig": ("Le RB Leipzig joue vite et haut : ses matchs donnent souvent des buts. Mes analyses de Leipzig et leurs résultats.",
                "RB Leipzig play fast and high up the pitch, so their games often bring goals. My Leipzig analyses and their results."),
 "Naples": ("Naples est l'une des meilleures équipes d'Italie, avec un stade Diego Maradona bouillant. Mes pronostics du Napoli et leurs résultats.",
            "Napoli are one of Italy's best teams, with a red-hot Diego Maradona stadium. My Napoli predictions and their results."),
 "Liverpool": ("Liverpool est l'un des clubs anglais les plus aimés en Afrique, de Lagos à Nairobi. Toutes mes analyses des Reds et leurs résultats.",
               "Liverpool are one of the most loved English clubs in Africa, from Lagos to Nairobi. All my Reds analyses and their results."),
 "Borussia Dortmund": ("Le Borussia Dortmund et son « Mur jaune » : des matchs souvent riches en buts. Mes pronostics de Dortmund et leurs résultats.",
                       "Borussia Dortmund and their Yellow Wall: games that often bring plenty of goals. My Dortmund predictions and their results."),
 "Bayern Munich": ("Le Bayern Munich domine la Bundesliga et marque énormément. Mes analyses du Bayern en Bundesliga et en Ligue des champions.",
                   "Bayern Munich dominate the Bundesliga and score a lot. My Bayern analyses in the Bundesliga and the Champions League."),
 "Cameroun": ("Les Lions indomptables du Cameroun : mes pronostics des matchs de la sélection, en éliminatoires et en compétition.",
              "Cameroon's Indomitable Lions: my predictions for the national team, in qualifiers and tournaments."),
}

def _team_ms(team): return [m for m in MATCHS if team in (m["equipe1"], m["equipe2"])]
def team_page_ok(team): return len(_team_ms(team)) >= 3
def _team_slugs(team):
    s = _slugify(team); se = _slugify(_team_l(team, "en"))
    return f"pronostic-{s}", f"{se}-predictions"
def team_link(team, lang="fr"):
    if not team_page_ok(team): return ""
    sl = _team_slugs(team)[0 if lang == "fr" else 1]
    nm = team if lang == "fr" else _team_l(team, "en")
    return f'<a href="{sl}.html">{"Tous mes pronostics " + html.escape(nm) if lang == "fr" else "All my " + html.escape(nm) + " predictions"}</a>'
def team_links_html(m, lang):
    ls = [x for x in (team_link(m["equipe1"], lang), team_link(m["equipe2"], lang)) if x]
    return '<p style="margin-top:16px;display:flex;flex-wrap:wrap;gap:8px">' + "".join(x.replace('<a ', '<a style="font-size:14px;font-weight:700;padding:7px 12px;border-radius:999px;border:1px solid var(--line)" ', 1) for x in ls) + '</p>' if ls else ""
def _team_chips(teams, lang, current=""):
    items = []
    for tm in teams:
        if team_page_ok(tm):
            sl = _team_slugs(tm)[0 if lang == "fr" else 1]
            if sl != current: items.append(f'<a href="{sl}.html">{html.escape(tm if lang == "fr" else _team_l(tm, "en"))}</a>')
    return f'<div class="linkchips">{"".join(items)}</div>' if items else ""
ALL_TEAMS = sorted({x for m in MATCHS for x in (m["equipe1"], m["equipe2"])}, key=lambda tm: -len(_team_ms(tm)))

# type de pari -> (regex sur le pronostic FR, page FR, page EN, titre FR, titre EN, intro FR, intro EN)
MARKET_PAGES = [
 (r"deux équipes marquent", "pronostic-les-deux-equipes-marquent", "btts-predictions",
  "Les deux équipes marquent", "Both Teams to Score (BTTS)",
  "« Les deux équipes marquent » (BTTS, ou « oui » dans le marché Les 2 équipes marquent) est l'un des paris les plus joués : peu importe qui gagne, il faut juste un but de chaque côté. Je le choisis quand deux équipes attaquent bien et défendent moyennement. Voici tous mes pronostics BTTS et leurs résultats.",
  "Both Teams to Score (BTTS \"Yes\") is one of the most popular bets: it doesn't matter who wins, you just need a goal at each end. I pick it when two teams attack well and defend so-so. Here are all my BTTS predictions and their results."),
 (r"plus de 2,5 buts", "pronostic-plus-de-2-5-buts", "over-2-5-goals-predictions",
  "Plus de 2,5 buts", "Over 2.5 Goals",
  "« Plus de 2,5 buts » veut dire au moins 3 buts dans le match (par exemple 2-1 ou 3-0). C'est le pari idéal pour les affiches entre deux équipes offensives. Voici tous mes pronostics plus de 2,5 buts et leurs résultats.",
  "Over 2.5 goals means at least 3 goals in the game (for example 2-1 or 3-0). It's the ideal bet for games between two attacking sides. Here are all my over 2.5 goals predictions and their results."),
]
MARKET_PAGES += [
 (r"plus de 1,5 but", "pronostic-plus-de-1-5-buts", "over-1-5-goals-predictions",
  "Plus de 1,5 but", "Over 1.5 Goals",
  "« Plus de 1,5 but » veut dire au moins 2 buts dans le match (1-1, 2-0, 3-1…). C'est un pari plus sûr que le plus de 2,5 buts, avec une cote plus petite : je le choisis quand au moins une des deux équipes marque presque à chaque match. Voici tous mes pronostics plus de 1,5 but et leurs résultats.",
  "Over 1.5 goals means at least 2 goals in the game (1-1, 2-0, 3-1…). It is safer than over 2.5 goals, with lower odds: I pick it when at least one of the two teams scores in almost every game. Here are all my over 1.5 goals predictions and their results."),
 (r"moins de 3,5 buts", "pronostic-moins-de-3-5-buts", "under-3-5-goals-predictions",
  "Moins de 3,5 buts", "Under 3.5 Goals",
  "« Moins de 3,5 buts » veut dire 3 buts au maximum dans le match (0-0, 2-1, 3-0…). Je le choisis pour les matchs fermés, entre deux équipes qui défendent bien ou quand un favori gère son avance. Voici tous mes pronostics moins de 3,5 buts et leurs résultats.",
  "Under 3.5 goals means 3 goals at most in the game (0-0, 2-1, 3-0…). I pick it for tight games between two good defences, or when a favourite manages its lead. Here are all my under 3.5 goals predictions and their results."),
 (r"\bou (match )?nul\b", "pronostic-double-chance", "double-chance-predictions",
  "Double chance", "Double Chance",
  "La double chance (« équipe ou match nul ») couvre deux résultats sur trois : ton pari est gagné si l'équipe choisie gagne OU fait match nul. La cote est plus petite, mais le risque aussi. Je la joue quand une équipe est solide mais que le match reste ouvert. Voici tous mes pronostics double chance et leurs résultats.",
  "Double chance (\"team or draw\") covers two of the three outcomes: your bet wins if the chosen team wins OR draws. The odds are lower, but so is the risk. I play it when a team is solid but the game is still open. Here are all my double chance predictions and their results."),
 (r"marque au moins", "pronostic-equipe-qui-marque", "team-to-score-predictions",
  "Équipe qui marque", "Team to Score",
  "« L'équipe marque au moins 1 ou 2 buts » : tu ne paries pas sur le vainqueur, seulement sur les buts d'une équipe. C'est le bon pari quand une attaque est en grande forme face à une défense fragile. Voici tous mes pronostics de ce type et leurs résultats.",
  "\"Team to score at least 1 or 2 goals\": you are not betting on the winner, only on one team's goals. It is the right bet when an attack is in great form against a weak defence. Here are all my predictions of this kind and their results."),
 (r"mi-temps", "pronostic-mi-temps", "half-time-predictions",
  "Mi-temps", "Half-Time",
  "Les paris à la mi-temps se jouent sur les 45 premières minutes seulement : résultat à la pause, buts en 1re période, mi-temps / fin de match. Voici tous mes pronostics mi-temps et leurs résultats.",
  "Half-time bets are settled on the first 45 minutes only: half-time result, first-half goals, half-time / full-time. Here are all my half-time predictions and their results."),
 (r"corner", "pronostic-corners", "corners-predictions", "Corners", "Corners",
  "Les paris corners : nombre total de corners, équipe qui obtient le plus de corners… Voici tous mes pronostics corners et leurs résultats.",
  "Corner bets: total number of corners, team with the most corners… Here are all my corner predictions and their results."),
 (r"carton", "pronostic-cartons", "cards-predictions", "Cartons", "Cards",
  "Les paris cartons : nombre de cartons jaunes et rouges dans le match. Voici tous mes pronostics cartons et leurs résultats.",
  "Card bets: number of yellow and red cards in the game. Here are all my card predictions and their results."),
 (r"buteur", "pronostic-buteur", "goalscorer-predictions", "Buteur", "Goalscorer",
  "Les paris buteur : un joueur précis marque pendant le match. Voici tous mes pronostics buteur et leurs résultats.",
  "Goalscorer bets: a given player scores during the game. Here are all my goalscorer predictions and their results."),
]
def _market_ms(rx): return [m for m in MATCHS if re.search(rx, m["pronostic"], re.I)]

def _fs_tuple(t):
    r = re.search(r"(\d+)\s*-\s*(\d+)", t or "")
    return (int(r.group(1)), int(r.group(2))) if r else None
def _final_sc(m):
    r = re.search(r"Score final\s*:\s*.*?(\d+)\s*-\s*(\d+)", m.get("analyse", ""))
    return (int(r.group(1)), int(r.group(2))) if r else None
def _mlink(m, lang):
    sl = m["slug"] if lang == "fr" else (m.get("slug_en") or m["slug"])
    e1, e2 = (m["equipe1"], m["equipe2"]) if lang == "fr" else (_team_l(m["equipe1"], "en"), _team_l(m["equipe2"], "en"))
    return f'<a href="{sl}.html">{html.escape(e1)} – {html.escape(e2)}</a>'
def _dshort(dt, lang):
    return f'{dt:%d/%m}' if lang == "fr" else f'{dt:%m/%d}'

def team_extra_html(team, lang):
    """Contenu propre a chaque page equipe (dec 2026) : chiffres reels + historique de mes analyses.
    Tout vient des donnees du site (scores finaux publies), rien n'est invente."""
    fr = lang == "fr"; es = html.escape
    nm = team if fr else _team_l(team, "en")
    past = sorted([m for m in _team_ms(team) if _final_sc(m)], key=lambda m: m["dt"], reverse=True)
    out = ""
    foot = [m for m in past if is_foot(m)]
    if len(foot) >= 3:
        n = len(foot); gf = ga = btts = o25 = cs = w = d = l = 0
        for m in foot:
            a, b = _final_sc(m)
            f_, c_ = (a, b) if m["equipe1"] == team else (b, a)
            gf += f_; ga += c_; btts += (a > 0 and b > 0); o25 += (a + b >= 3); cs += (c_ == 0)
            w += f_ > c_; d += f_ == c_; l += f_ < c_
        pc = lambda x: round(100 * x / n)
        avg = lambda x: (f"{x / n:.1f}".replace(".", ",") if fr else f"{x / n:.1f}")
        if fr:
            de = ("d'" if nm[:1].lower() in "aeiouyéèêàâîôûh" else "de ") + es(nm)
            bil = (f"a gagné {w} fois et perdu {l} fois, sans match nul" if d == 0 else
                   f"a gagné {w} fois, fait {d} nul{'s' if d > 1 else ''} et perdu {l} fois")
            txt = (f"Sur les {n} matchs {de} que j'ai analysés, l'équipe {bil}. "
                   f"Elle a marqué en moyenne {avg(gf)} but{'s' if gf / n >= 2 else ''} et en a encaissé {avg(ga)} par match. "
                   f"Les deux équipes ont marqué dans {pc(btts)} % de ces matchs et il y a eu au moins 3 buts dans {pc(o25)} % d'entre eux. "
                   + (f"{es(nm)} a encaissé au moins un but à chaque fois. " if cs == 0 else f"{es(nm)} n'a pas encaissé de but dans {pc(cs)} % des cas. "))
            txt += ("Ces chiffres m'aident à choisir le bon type de pari : "
                    + ("des matchs avec beaucoup de buts, donc plutôt « plus de 2,5 buts » ou « les deux équipes marquent »." if pc(o25) >= 60 else
                       "des matchs plutôt fermés, donc plutôt « moins de 3,5 buts » ou la double chance." if pc(o25) <= 40 else
                       "des matchs équilibrés, où je regarde surtout la forme du moment et l'adversaire."))
            rows_h = ("Date", "Match", "Compétition", "Score")
            h_st, h_hist = f"{es(nm)} en chiffres", f"Tous mes matchs {de} analysés"
        else:
            txt = (f"Across the {n} {es(nm)} games I have analysed, the team won {w}, drew {d} and lost {l}. "
                   f"They scored {avg(gf)} goals and conceded {avg(ga)} per game on average. "
                   f"Both teams scored in {pc(btts)}% of those games and {pc(o25)}% had 3 goals or more. "
                   + (f"{es(nm)} conceded in every one of them. " if cs == 0 else f"{es(nm)} kept a clean sheet in {pc(cs)}% of them. "))
            txt += ("These numbers help me pick the right market: "
                    + ("high-scoring games, so over 2.5 goals or both teams to score." if pc(o25) >= 60 else
                       "rather tight games, so under 3.5 goals or double chance." if pc(o25) <= 40 else
                       "balanced games, where I mostly look at current form and the opponent."))
            rows_h = ("Date", "Game", "Competition", "Score")
            h_st, h_hist = f"{es(nm)} in numbers", f"All my {es(nm)} games analysed"
        tiles = [(f"{avg(gf)}", "buts marqués / match" if fr else "goals scored / game"),
                 (f"{pc(btts)} %" if fr else f"{pc(btts)}%", "les 2 marquent" if fr else "both teams scored"),
                 (f"{pc(o25)} %" if fr else f"{pc(o25)}%", "+ de 2,5 buts" if fr else "over 2.5 goals")]
        out += (f'<section><h2><span class="num">📈</span> {h_st}</h2><div class="astats">'
                + "".join(f"<div><b>{v}</b>{k}</div>" for v, k in tiles) + f"</div><p>{txt}</p></section>")
    else:
        rows_h = ("Date", "Match", "Compétition", "Score") if fr else ("Date", "Game", "Competition", "Score")
        h_hist = f"Tous mes matchs {(chr(100)+chr(39)) if nm[:1].lower() in 'aeiouyéèêàâîôûh' else 'de '}{es(nm)} analysés" if fr else f"All my {es(nm)} games analysed"
    if past:
        trs = "".join(f'<tr><td>{_dshort(m["dt"], lang)}/{m["dt"]:%y}</td><td>{_mlink(m, lang)}</td><td>{comp_link(m.get("competition", "Football"), lang)}</td>'
                      f'<td class="sc">{"%d-%d" % _final_sc(m)}</td></tr>' for m in past[:30])
        out += (f'<section><h2><span class="num">🗂</span> {h_hist}</h2><div style="overflow-x:auto"><table class="tmtab" style="width:100%;border-collapse:collapse">'
                f'<thead><tr>{"".join(f"<th style=text-align:start>{x}</th>" for x in rows_h)}</tr></thead><tbody>{trs}</tbody></table></div>'
                '<style>.tmtab th,.tmtab td{padding:9px 8px;border-bottom:1px solid var(--line);font-size:15px;white-space:nowrap}.tmtab td.sc{font-weight:800}</style></section>')
    return out

def topic_page(lang, slug, alt_slugs, h1, title, desc, intro, ms, chips, extra=""):
    now = datetime.datetime.now()
    up = sorted([m for m in ms if not m.get("resultat") and m["dt"] >= now - datetime.timedelta(hours=3)], key=lambda m: m["dt"])
    done = sorted([m for m in ms if m not in up and _RES_FR.get(m.get("resultat", "").lower(), (0, ""))[1] == "win"], key=lambda m: m["dt"], reverse=True)[:12]
    fr = lang == "fr"
    uph = f'<section><h2><span class="num">⚽</span> {"Prochains matchs" if fr else "Next games"}</h2>{_grid(up, lang)}</section>' if up else ""
    doneh = f'<section><h2><span class="num">✓</span> {"Mes derniers pronostics gagnés" if fr else "My latest winning predictions"}</h2>{_grid(done, lang)}</section>' if done else ""
    note = ('Pour jouer mes pronostics, inscris-toi avec le code promo <b>FFN</b> sur <a href="code-promo-1xbet.html">1xBet</a>, <a href="code-promo-melbet.html">Melbet</a> ou <a href="code-promo-paripesa.html">Paripesa</a>. Un pronostic n\'est jamais sûr.' if fr else
            'To play my predictions, sign up with the promo code <b>FFN</b> on <a href="1xbet-promo-code.html">1xBet</a>, <a href="melbet-promo-code.html">Melbet</a> or <a href="paripesa-promo-code.html">Paripesa</a>. No prediction is ever certain.')
    body = f"""<header class="hero"><div class="wrap">
<p class="eyebrow"><a href="{"pronostics" if fr else "predictions"}.html" style="color:inherit">📊 {"Tous mes pronostics" if fr else "All my predictions"}</a></p>
<h1>{h1}</h1>
<p class="sub">{intro}</p>
{_stats_html(ms, lang)}
{nav_links_html(lang, slug)}
</div></header>
<main class="wrap">
{uph}{doneh}{extra}
{f'<section><h2><span class="num">+</span> {"Autres équipes" if fr else "Other teams"}</h2>{chips}</section>' if chips else ""}
<div class="note">{note}</div>
</main>
{footer_html() if fr else footer_html_en()}"""
    nav = nav_fr(en=f"{alt_slugs[1]}.html") if fr else nav_en(fr=f"{alt_slugs[0]}.html")
    return head(html.escape(title), html.escape(desc), f"{BASE}/{slug}.html", extra=_PG_CSS + f'<script type="application/ld+json">{_itemlist(up + done, lang, title)}</script>',
                nav=nav, lang=lang, alternates=(f"{BASE}/{alt_slugs[0]}.html", f"{BASE}/{alt_slugs[1]}.html")) + body + "\n</body></html>"

def team_page(team, lang):
    sls = _team_slugs(team); ms = _team_ms(team)
    intro = TEAM_INTRO.get(team, ("", ""))
    if lang == "fr":
        nm = team
        return topic_page("fr", sls[0], sls, f'Pronostic <span class="hl">{html.escape(nm)}</span>',
                          f"Pronostic {nm} : mes analyses et résultats | Cousin Marc",
                          f"Tous mes pronostics {nm} : analyse de chaque grand match, mon choix, le score probable et le résultat. Code promo FFN.",
                          intro[0] or f"Toutes mes analyses des matchs de {html.escape(nm)}, avec le résultat de chaque pronostic.", ms,
                          _team_chips(ALL_TEAMS, "fr", sls[0]), team_extra_html(team, "fr"))
    nm = _team_l(team, "en")
    return topic_page("en", sls[1], sls, f'<span class="hl">{html.escape(nm)}</span> predictions',
                      f"{nm} Predictions: Analysis & Results | Cousin Marc",
                      f"All my {nm} predictions: analysis of every big game, my pick, the predicted score and the result. Promo code FFN.",
                      intro[1] or f"All my analyses of {html.escape(nm)} games, with the result of every prediction.", ms,
                      _team_chips(ALL_TEAMS, "en", sls[1]), team_extra_html(team, "en"))

def market_page(mk, lang):
    rx, sfr, sen, tfr, ten, ifr, ien = mk
    ms = _market_ms(rx)
    if lang == "fr":
        return topic_page("fr", sfr, (sfr, sen), f'Pronostic <span class="hl">{tfr.lower()}</span>',
                          f"Pronostic {tfr.lower()} : mes analyses et résultats | Cousin Marc",
                          f"Mes pronostics « {tfr.lower()} » : les matchs choisis, l'analyse de chacun et le résultat. Code promo FFN.", ifr, ms, "")
    return topic_page("en", sen, (sfr, sen), f'<span class="hl">{ten}</span> predictions',
                      f"{ten} Predictions: Analysis & Results | Cousin Marc",
                      f"My {ten} predictions: the games I pick, the analysis of each one and the result. Promo code FFN.", ien, ms, "")



def share_html(url, text, lang="fr"):
    """Boutons de partage : le message contient le pronostic, le lien et le code promo FFN."""
    from urllib.parse import quote
    lab = {"fr": ("Partage ce pronostic à tes amis :", "WhatsApp", "Telegram"),
           "en": ("Share this prediction with your friends:", "WhatsApp", "Telegram"),
           "ar": ("شارك هذا التوقع مع أصدقائك:", "واتساب", "تيليغرام")}[lang]
    wa = "https://wa.me/?text=" + quote(text + "\n" + url)
    tg = "https://t.me/share/url?url=" + quote(url) + "&text=" + quote(text)
    btn = "display:inline-flex;align-items:center;gap:8px;padding:11px 18px;border-radius:999px;font-weight:800;font-size:15px;color:#fff;text-decoration:none"
    return (f'<div style="margin-top:18px"><p style="margin:0 0 8px;font-weight:700">{lab[0]}</p><div style="display:flex;flex-wrap:wrap;gap:10px">'
            f'<a href="{html.escape(wa)}" target="_blank" rel="noopener" style="{btn};background:#0F7A40">🟢 {lab[1]}</a>'
            f'<a href="{html.escape(tg)}" target="_blank" rel="noopener" style="{btn};background:#1A74A8">✈️ {lab[2]}</a></div></div>')


# Lot A (20/12/2026, audit ordinateur, constat 22) : sur un match TERMINÉ, le bandeau ne propose plus de « jouer » le pronostic ;
# il renvoie aux prochains pronostics. Match à venir : bouton strictement identique à avant.
_BTN_MATCH = {"fr": ("Jouer ce pronostic sur {name}", "Voir mes prochains pronostics", "pronostics.html"),
              "en": ("Play this prediction on {name}", "See my next predictions", "predictions.html"),
              "ar": ("العب هذا التوقع على {name}", "شاهد توقعاتي القادمة", "pronostics-ar.html")}
def match_termine(m):
    """Vrai si le match a un résultat, un score final, ou si son coup d'envoi (heure de Douala) date de plus de 2 heures."""
    E = m.get("espn") or {}
    if (m.get("resultat") or "").strip(): return True
    if E.get("f1") is not None and E.get("f2") is not None: return True
    return m["dt"] < datetime.datetime.utcnow() + datetime.timedelta(hours=1) - datetime.timedelta(hours=2)   # heure de Douala - 2 h
def bouton_match(m, b, lang):
    jouer, suite, page = _BTN_MATCH[lang]
    if match_termine(m):
        return f'<a class="cta" href="{page}">{suite}</a>'
    return f'<a class="cta" href="{b["site"]}" rel="sponsored nofollow">{jouer.format(name=b["name"])}</a>'

def match_page(m):
    b = m["bk"]; e1, e2 = m["equipe1"], m["equipe2"]
    title = f'Pronostic {e1} vs {e2} ({m["dt"]:%d/%m}) | Cousin Marc'   # court : Google coupe vers 60 caracteres
    desc = f'Pronostic {e1} - {e2} du {m["dt"].day} {_MOIS_FR[m["dt"].month-1]} {m["dt"].year} ({m.get("competition","football")}) : {m["pronostic"]}' + (f' à la cote {m["cote"]}' if m.get("cote") else "") + ". Analyse de Cousin Marc."
    paras = "".join(f"<p>{html.escape(p.strip())}</p>" for p in m.get("analyse", "").split("\n") if p.strip())
    # liens internes vers les pages code promo (ancre = la recherche Google visée)
    paras = paras.replace("sur 1xBet, Melbet, Paripesa ou WinWin",
        'sur <a href="code-promo-1xbet.html">1xBet</a>, <a href="code-promo-melbet.html">Melbet</a>, '
        '<a href="code-promo-paripesa.html">Paripesa</a> ou <a href="code-promo-winwin.html">WinWin</a>', 1)
    paras = paras.replace("avec le code promo FFN", 'avec le <a href="code-promo-1xbet.html">code promo FFN</a>', 1)
    imgs = [i.strip() for i in (m.get("images") or m.get("image") or "").split(",") if i.strip()]
    tickets = ("".join(f'<figure class="vproof-card"><img src="{html.escape(i)}" alt="Coupon Cousin Marc : {html.escape(e1)} vs {html.escape(e2)}" loading="lazy"></figure>' for i in imgs))
    tickets = f'<div class="vproofs" style="margin-top:16px">{tickets}</div>' if imgs else ""
    jsonld = json.dumps(sports_event_ld(m, desc), ensure_ascii=False)
    _pb = proba_html(m, "fr", e1, e2, m["pronostic"], _date_fr(m["dt"]).replace(":", "h", 1))
    others = matchs_list_html(4, exclude=m["slug"])
    alt = ((f'{BASE}/{m["slug"]}.html', f'{BASE}/{m["slug_en"]}.html') + ((None, f'{BASE}/{m["slug_ar"]}.html') if m.get("slug_ar") else ())) if m.get("slug_en") else None
    en_link = f' · <a href="{m["slug_en"]}.html" hreflang="en" style="color:inherit">🇬🇧 English</a>' if m.get("slug_en") else ""
    if m.get("slug_ar"): en_link += f' · <a href="{m["slug_ar"]}.html" hreflang="ar" style="color:inherit">العربية</a>'
    return head(html.escape(title), html.escape(desc), f'{BASE}/{m["slug"]}.html', extra=f'<script type="application/ld+json">{jsonld}</script>', alternates=alt, image=match_og_image(m)) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow"><a href="pronostics.html" style="color:inherit">📊 Toutes les analyses</a> · {comp_link(m.get("competition", "Football"))} · {_date_fr(m["dt"])}{en_link}</p>
<h1>Pronostic {html.escape(e1)} <span class="hl">vs</span> {html.escape(e2)}</h1>
{match_card(m, link=False)}
<div class="btnrow">{bouton_match(m, b, "fr")}<button class="cta alt" onclick="copyCode(this,'{b["code"]}')">📋 Code promo {b["code"]}</button></div>
</div></header>
<main class="wrap">
<section>
<h2><span class="num">01</span> Mon analyse</h2>
{paras or "<p>Analyse détaillée publiée sur Telegram.</p>"}
{_pb[0]}
{vote_html(m, "fr", e1, e2)}
{team_links_html(m, "fr")}
{f'<h3 style="margin-top:22px">🎫 Mes tickets avec ce match</h3>{tickets}' if tickets else ""}
{share_html(f'{BASE}/{m["slug"]}.html', f'{emo(m)} {e1} – {e2} : le pronostic de Cousin Marc → {m["pronostic"]}. Code promo FFN pour ton bonus.', "fr")}
<div class="note">Un pronostic n'est jamais une certitude. Ne mise que ce que tu peux te permettre de perdre. 18+</div>
</section>
<section>
<h2><span class="num">02</span> Où jouer ce match</h2>
<p>Pas encore de compte ? Inscris-toi sur <b>{b["name"]}</b> avec le code promo <b>{b["code"]}</b> pour activer le bonus de bienvenue ({bk_bonus(b, "fr")}).</p>
<div class="btnrow" style="justify-content:flex-start"><a class="cta" href="{b["site"]}" rel="sponsored nofollow">{joinlab(b,"fr","S'inscrire sur "+b["name"])}</a><a class="cta alt" href="{COMPARE_SLUG}">Quel bookmaker pour moi ?</a></div>
</section>
{f'<section><h2><span class="num">03</span> Autres pronostics</h2>{others}</section>' if others else ""}
{_pb[1]}
</main>
{footer_html()}
{sticky_bar(b, "fr")}
</body></html>"""


def match_page_en(m):
    b = m["bk"]
    e1, e2 = TEAM_L.get(m["equipe1"], {}).get("en", m["equipe1"]), TEAM_L.get(m["equipe2"], {}).get("en", m["equipe2"])
    comp = COMP_L.get(m.get("competition", ""), {}).get("en", m.get("competition") or "Football")
    pick = m.get("pronostic_en") or m["pronostic"]
    d = m["dt"]
    when = f'{d:%A} {_MOIS_EN[d.month-1]} {d.day}, {d.year}'
    title = f'{e1} vs {e2} Prediction ({d:%d/%m}) | Cousin Marc'
    desc = f'{e1} vs {e2} prediction, {when} ({comp}): {pick}' + (f' at odds {m["cote"]}' if m.get("cote") else "") + ". Analysis by Cousin Marc, promo code FFN."
    paras = "".join(f"<p>{html.escape(p.strip())}</p>" for p in m.get("analyse_en", "").split("\n") if p.strip())
    paras = paras.replace("on 1xBet, Melbet, Paripesa or WinWin",
        'on <a href="1xbet-promo-code.html">1xBet</a>, <a href="melbet-promo-code.html">Melbet</a>, '
        '<a href="paripesa-promo-code.html">Paripesa</a> or <a href="winwin-promo-code.html">WinWin</a>', 1)
    res = {"gagne": "✅ Won", "gagné": "✅ Won", "perdu": "❌ Lost", "rembourse": "↩️ Void", "remboursé": "↩️ Void"}.get(m.get("resultat", "").lower(), "")
    canon = f'{BASE}/{m["slug_en"]}.html'
    ev = sports_event_ld(m, desc)
    ev["name"] = f"{e1} vs {e2}"
    others = [x for x in MATCHS if x.get("slug_en") and x is not m][:4]
    _pb = proba_html(m, "en", e1, e2, pick, f'{when} at {d:%H:%M}')
    oth = "".join(f'<li><a href="{x["slug_en"]}.html">{html.escape(TEAM_L.get(x["equipe1"], {}).get("en", x["equipe1"]))} vs {html.escape(TEAM_L.get(x["equipe2"], {}).get("en", x["equipe2"]))}</a>: {html.escape(x.get("pronostic_en") or x["pronostic"])}</li>' for x in others)
    return head(html.escape(title), html.escape(desc), canon, extra=f'<script type="application/ld+json">{json.dumps(ev, ensure_ascii=False)}</script>',
                nav=nav_en(fr=f'{m["slug"]}.html', ar=f'{m.get("slug_ar") or "pronostics-ar"}.html'), lang="en", alternates=(f'{BASE}/{m["slug"]}.html', canon) + ((None, f'{BASE}/{m["slug_ar"]}.html') if m.get("slug_ar") else ()), image=match_og_image(m, "en")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow"><a href="predictions.html" style="color:inherit">📊 All predictions</a> · {comp_link(m.get("competition", ""), "en")} · {when} · <a href="{m["slug"]}.html" hreflang="fr" style="color:inherit">🇫🇷 Français</a>{f' · <a href="{m["slug_ar"]}.html" hreflang="ar" style="color:inherit">العربية</a>' if m.get("slug_ar") else ""}</p>
<h1>{html.escape(e1)} <span class="hl">vs</span> {html.escape(e2)} prediction</h1>
<div class="mcard big"><div class="mmeta">{html.escape(comp)} · {d:%H:%M} Lagos / Douala time</div>
{mteams_html(m, e1, e2, big=True, lang="en")}
<div class="mpick"><span>My prediction: {html.escape(pick)}</span>{f'<b>@{html.escape(m["cote"])}</b>' if m.get("cote") else ""}</div>{f'<span class="mstatus">{res}</span>' if res else ""}</div>
<div class="btnrow">{bouton_match(m, b, "en")}<button class="cta alt" onclick="copyCode(this,'{b["code"]}')">📋 Code promo {b["code"]}</button></div>
</div></header>
<main class="wrap">
<section>
<h2><span class="num">01</span> My analysis</h2>
{paras}
{_pb[0]}
{vote_html(m, "en", e1, e2)}
{team_links_html(m, "en")}
{share_html(canon, f'{emo(m)} {e1} vs {e2}: Cousin Marc\'s prediction → {pick}. Promo code FFN for your bonus.', "en")}
<div class="note">A prediction is never a certainty. Only stake what you can afford to lose. 18+</div>
</section>
<section>
<h2><span class="num">02</span> Where to bet on this match</h2>
<p>No account yet? Sign up on <b>{b["name"]}</b> with the promo code <b>{b["code"]}</b> to activate your welcome bonus ({bk_bonus(b, "en")}). Full guide: <a href="{en_slug(b)}.html">{b["name"]} promo code</a>.</p>
<div class="btnrow" style="justify-content:flex-start"><a class="cta" href="{b["site"]}" rel="sponsored nofollow">{joinlab(b,"en","Register on "+b["name"])}</a><a class="cta alt" href="odds-of-2.html">Free slip of the day</a></div>
</section>
{f'<section><h2><span class="num">03</span> Other predictions</h2><ul class="steps">{oth}</ul></section>' if oth else ""}
{_pb[1]}
</main>
{footer_html_en()}
{sticky_bar(b, "en")}
</body></html>"""


def match_page_ar(m):
    b = m["bk"]
    e1, e2 = _team_l(m["equipe1"], "ar"), _team_l(m["equipe2"], "ar")
    comp = COMP_L.get(m.get("competition", ""), {}).get("ar", m.get("competition") or "كرة القدم")
    pick = m.get("pronostic_ar") or m["pronostic"]
    d = m["dt"]
    when = f'{_JOURS_L["ar"][d.weekday()]} {d.day} {_MOIS_AR[d.month-1]} {d.year}'
    title = f'توقع مباراة {e1} و{e2} ({d:%d/%m}) | كوزين مارك'
    desc = f'توقع مباراة {e1} ضد {e2} يوم {when} ({comp}): {pick}. تحليل كوزين مارك (Cousin Marc) والرمز الترويجي FFN.'
    paras = "".join(f"<p>{html.escape(p.strip())}</p>" for p in m.get("analyse_ar", "").split("\n") if p.strip())
    paras = paras.replace("على 1xBet أو Melbet أو Paripesa أو WinWin",
        'على <a href="1xbet-promo-ar.html">1xBet</a> أو <a href="melbet-promo-ar.html">Melbet</a> أو '
        '<a href="paripesa-promo-ar.html">Paripesa</a> أو <a href="winwin-promo-ar.html">WinWin</a>', 1)
    res = {"gagne": "✅ ربح", "gagné": "✅ ربح", "perdu": "❌ خسارة", "rembourse": "↩️ استرداد", "remboursé": "↩️ استرداد"}.get(m.get("resultat", "").lower(), "")
    canon = f'{BASE}/{m["slug_ar"]}.html'
    ev = sports_event_ld(m, desc)
    ev["name"] = f"{e1} ضد {e2}"
    others = [x for x in MATCHS if x.get("slug_ar") and x is not m][:4]
    _pb = proba_html(m, "ar", e1, e2, pick, f'{when}، الساعة {d:%H:%M}')
    oth = "".join(f'<li><a href="{x["slug_ar"]}.html">{html.escape(_team_l(x["equipe1"], "ar"))} ضد {html.escape(_team_l(x["equipe2"], "ar"))}</a>: {html.escape(x.get("pronostic_ar") or x["pronostic"])}</li>' for x in others)
    return head(html.escape(title), html.escape(desc), canon, extra=f'<script type="application/ld+json">{json.dumps(ev, ensure_ascii=False)}</script>',
                nav=nav_ar(fr=f'{m["slug"]}.html', en=f'{m.get("slug_en") or "predictions"}.html', es="pronosticos.html"), lang="ar",
                alternates=(f'{BASE}/{m["slug"]}.html', f'{BASE}/{m["slug_en"]}.html', None, canon), image=match_og_image(m)) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow"><a href="pronostics-ar.html" style="color:inherit">📊 كل التوقعات</a> · {f'<a href="{COMP_AR_SLUG[m.get("competition")]}.html" style="color:inherit">{html.escape(comp)}</a>' if comp_ar_ok(m.get("competition", "")) else html.escape(comp)} · {when} · <a href="{m["slug"]}.html" hreflang="fr" style="color:inherit">Français</a> · <a href="{m["slug_en"]}.html" hreflang="en" style="color:inherit">English</a></p>
<h1>توقع مباراة {html.escape(e1)} <span class="hl">ضد</span> {html.escape(e2)}</h1>
<div class="mcard big"><div class="mmeta">{html.escape(comp)} · {d:%H:%M} بتوقيت الجزائر وتونس والمغرب</div>
{mteams_html(m, e1, e2, "ضد", big=True, lang="ar")}
<div class="mpick"><span>توقعي: {html.escape(pick)}</span>{f'<b>@{html.escape(m["cote"])}</b>' if m.get("cote") else ""}</div>{f'<span class="mstatus">{res}</span>' if res else ""}</div>
<div class="btnrow">{bouton_match(m, b, "ar")}<button class="cta alt" onclick="copyCode(this,'{b["code"]}')">📋 الرمز الترويجي {b["code"]}</button></div>
</div></header>
<main class="wrap">
<section>
<h2><span class="num">01</span> تحليلي للمباراة</h2>
{paras}
{_pb[0]}
{vote_html(m, "ar", e1, e2)}
{share_html(canon, f'{emo(m)} {e1} ضد {e2}: توقع كوزين مارك ← {pick}. الرمز الترويجي FFN للحصول على المكافأة.', "ar")}
<div class="note">التوقع ليس مضمونًا أبدًا. لا تراهن إلا بما يمكنك تحمّل خسارته. +18</div>
</section>
<section>
<h2><span class="num">02</span> أين تراهن على هذه المباراة</h2>
<p>ليس لديك حساب بعد؟ سجّل في <b>{b["name"]}</b> بالرمز الترويجي <b>{b["code"]}</b> لتفعيل مكافأة الترحيب ({bk_bonus(b, "ar")}). الدليل الكامل: <a href="{ar_slug(b)}.html">الرمز الترويجي {b["name"]}</a>.</p>
<div class="btnrow" style="justify-content:flex-start"><a class="cta" href="{b["site"]}" rel="sponsored nofollow">التسجيل في {b["name"]}</a><a class="cta alt" href="cote-2-ar.html">قسيمة اليوم المجانية</a></div>
</section>
{f'<section><h2><span class="num">03</span> توقعات أخرى</h2><ul class="steps">{oth}</ul></section>' if oth else ""}
{_pb[1]}
</main>
{footer_html_ar()}
{sticky_bar(b, "ar")}
</body></html>"""


# ============================================================
#  OUTIL « AFFICHE PERSONNALISEE » (affiche.html) : fabrique une image avec TON prenom et TON code
#  Le HTML de l'outil est dans promo-images/affiche_tool.html.txt
# ============================================================
AFFICHE_SLUG = "affiche.html"
AFFICHE_TPL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "promo-images", "affiche_tool.html.txt")

def affiche_page():
    ok = [b for b in BOOKMAKERS if os.path.exists(os.path.join(OUT, "logos", b["slug"].replace("code-promo-", "") + ".png"))]
    bks = json.dumps([{"n": b["name"], "c": b["code"], "s": b["slug"].replace("code-promo-", "")} for b in ok], ensure_ascii=False)
    tpl = open(AFFICHE_TPL_FILE, encoding="utf-8").read().replace("__BKS__", bks)
    return head("Fais ton affiche avec ton code promo (gratuit) | Cousin Marc",
                "Outil gratuit : crée une affiche avec ton prénom et ton code promo (FFN) pour la partager sur WhatsApp, Telegram ou Facebook.",
                f"{BASE}/{AFFICHE_SLUG}", show_youtube=True) + tpl + f"\n{footer_html()}\n</body></html>"


# ============================================================
#  ONGLET ANALYSES EN ANGLAIS / ESPAGNOL / ARABE (liste des matchs, analyse complete en francais)
# ============================================================
_JOURS_L = {"en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "es": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"],
            "ar": ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]}
_MOIS_L = {"en": _MOIS_EN, "es": _MOIS_ES, "ar": _MOIS_AR}
COMP_L = {"Ligue des Champions": {"en": "Champions League", "es": "Liga de Campeones", "ar": "دوري أبطال أوروبا"},
          "Ligue Europa": {"en": "Europa League", "es": "Europa League", "ar": "الدوري الأوروبي"},
          "Ligue Conférence": {"en": "Conference League", "es": "Conference League", "ar": "دوري المؤتمر الأوروبي"},
          "NBA": {"en": "NBA", "es": "NBA", "ar": "الدوري الأمريكي لكرة السلة"},
          "NHL": {"en": "NHL", "es": "NHL", "ar": "الدوري الأمريكي للهوكي على الجليد"},
          "Tennis": {"en": "Tennis", "es": "Tenis", "ar": "التنس"},
          "Ligue 1": {"en": "Ligue 1", "es": "Ligue 1", "ar": "الدوري الفرنسي"},
          "Premier League": {"en": "Premier League", "es": "Premier League", "ar": "الدوري الإنجليزي"},
          "Liga": {"en": "La Liga", "es": "LaLiga", "ar": "الدوري الإسباني"},
          "Liga 2": {"en": "Segunda División", "es": "Segunda División", "ar": "الدرجة الثانية الإسبانية"},
          "Serie A": {"en": "Serie A", "es": "Serie A", "ar": "الدوري الإيطالي"},
          "Bundesliga": {"en": "Bundesliga", "es": "Bundesliga", "ar": "الدوري الألماني"},
          "CAN": {"en": "AFCON", "es": "Copa Africana", "ar": "كأس أمم أفريقيا"},
          "Éliminatoires CAN 2027": {"en": "AFCON 2027 Qualifiers", "es": "Clasificación Copa Africana 2027", "ar": "تصفيات كأس أمم أفريقيا 2027"}}
TEAM_L = {"Cameroun": {"en": "Cameroon", "es": "Camerún"}, "Valence": {"en": "Valencia", "es": "Valencia"}, "Namibie": {"en": "Namibia", "es": "Namibia"}, "Milan": {"en": "AC Milan", "es": "AC Milan"}, "Inter": {"en": "Inter Milan", "es": "Inter de Milán"}, "Barcelone": {"en": "Barcelona", "es": "Barcelona"}, "Naples": {"en": "Napoli", "es": "Nápoles"},
          "Sporting Portugal": {"en": "Sporting CP", "es": "Sporting de Portugal"},
          "Séville": {"en": "Sevilla", "es": "Sevilla"},
          "Slavia Prague": {"en": "Slavia Prague", "es": "Slavia de Praga"}, "Bayern Munich": {"en": "Bayern Munich", "es": "Bayern de Múnich"},
          "Bodø/Glimt": {"en": "Bodø/Glimt", "es": "Bodø/Glimt"},
          "Lyon": {"en": "Lyon", "es": "Olympique de Lyon"}, "Marseille": {"en": "Marseille", "es": "Olympique de Marsella"},
          "AEK Athènes": {"en": "AEK Athens", "es": "AEK Atenas"}, "Alavés": {"en": "Alavés", "es": "Alavés"}}

# fiche anglaise d'un match (si « analyse_en » est rempli dans matchs.txt) : prediction-<equipes en anglais>-<date>.html
for _m in MATCHS:
    if _m.get("analyse_en"):
        _en = lambda t: TEAM_L.get(t, {}).get("en", t)
        _m["slug_en"] = f'prediction-{_slugify(_en(_m["equipe1"]))}-{_slugify(_en(_m["equipe2"]))}-{_m["dt"]:%Y-%m-%d}'
        if _m.get("analyse_ar"):
            _m["slug_ar"] = _m["slug"] + "-ar"

AN_L = {
 "en": {"h2": "Upcoming analysed matches", "done": "Finished matches", "all": "All", "soon": "Upcoming", "win": "✅ Won", "lose": "❌ Lost", "void": "↩️ Void",
        "stats": ("predictions published", "upcoming matches", "won", "lost", "success rate"),
        "note": "For each match: my pick and the odds. Tap a match to read my full analysis (in French).", "at": "at", "empty": "New predictions are coming soon. Join the Telegram to be notified."},
 "es": {"h2": "Próximos partidos analizados", "done": "Partidos terminados", "all": "Todo", "soon": "Próximo", "win": "✅ Ganado", "lose": "❌ Perdido", "void": "↩️ Anulado",
        "stats": ("pronósticos publicados", "próximos partidos", "ganados", "perdidos", "de acierto"),
        "note": "Para cada partido: mi pronóstico y la cuota. Toca un partido para leer mi análisis completo (en francés).", "at": "a las", "empty": "Pronto llegan nuevos pronósticos. Únete al Telegram para enterarte."},
 "ar": {"h2": "المباريات القادمة التي حللتها", "done": "المباريات المنتهية", "all": "الكل", "soon": "قادمة", "win": "✅ رابح", "lose": "❌ خاسر", "void": "↩️ ملغى",
        "stats": ("توقعات منشورة", "مباريات قادمة", "رابحة", "خاسرة", "نسبة النجاح"),
        "note": "لكل مباراة: توقعي والاحتمال. اضغط على المباراة لقراءة تحليلي الكامل (بالفرنسية).", "at": "الساعة", "empty": "توقعات جديدة قريبًا. انضم إلى تيليجرام ليصلك التنبيه."},
}

TEAM_AR = {"PSG": "باريس سان جيرمان", "Real Madrid": "ريال مدريد", "Barcelone": "برشلونة", "Atlético Madrid": "أتلتيكو مدريد",
  "Bayern Munich": "بايرن ميونخ", "Borussia Dortmund": "بوروسيا دورتموند", "RB Leipzig": "لايبزيغ", "Aston Villa": "أستون فيلا",
  "Manchester United": "مانشستر يونايتد", "Manchester City": "مانشستر سيتي", "Liverpool": "ليفربول", "Arsenal": "أرسنال",
  "Chelsea": "تشيلسي", "Tottenham": "توتنهام", "Newcastle": "نيوكاسل", "Roma": "روما", "Milan": "ميلان", "Inter": "إنتر ميلان",
  "Juventus": "يوفنتوس", "Naples": "نابولي", "Udinese": "أودينيزي", "Villarreal": "فياريال", "Real Betis": "ريال بيتيس",
  "Séville": "إشبيلية", "Alavés": "ألافيس", "Levante": "ليفانتي", "Racing Santander": "راسينغ سانتاندير",
  "Marseille": "مارسيليا", "Lyon": "ليون", "Monaco": "موناكو", "Lille": "ليل", "Toulouse": "تولوز", "Le Havre": "لوهافر",
  "Fenerbahçe": "فنربخشة", "Galatasaray": "غلطة سراي", "AEK Athènes": "أيك أثينا", "Slavia Prague": "سلافيا براغ",
  "Sporting Portugal": "سبورتينغ لشبونة", "Benfica": "بنفيكا", "Porto": "بورتو", "Bodø/Glimt": "بودو غليمت",
  "Cameroun": "الكاميرون", "Namibie": "ناميبيا", "Côte d'Ivoire": "كوت ديفوار", "Sénégal": "السنغال", "Maroc": "المغرب",
  "Algérie": "الجزائر", "Égypte": "مصر", "Tunisie": "تونس", "Nigeria": "نيجيريا", "Ghana": "غانا", "RD Congo": "الكونغو الديمقراطية"}
TEAM_L.update({"Soudan": {"en": "Sudan", "es": "Sudán"}, "Sénégal": {"en": "Senegal", "es": "Senegal"}, "Zimbabwe": {"en": "Zimbabwe", "es": "Zimbabue"}, "Guinée équatoriale": {"en": "Equatorial Guinea", "es": "Guinea Ecuatorial"}, "Somalie": {"en": "Somalia", "es": "Somalia"}, "Ghana": {"en": "Ghana", "es": "Ghana"}, "Centrafrique": {"en": "Central African Republic", "es": "República Centroafricana"}, "Bénin": {"en": "Benin", "es": "Benín"}, "Érythrée": {"en": "Eritrea", "es": "Eritrea"}, "Guinée": {"en": "Guinea", "es": "Guinea"}, "Burundi": {"en": "Burundi", "es": "Burundi"}, "Zambie": {"en": "Zambia", "es": "Zambia"}, "Éthiopie": {"en": "Ethiopia", "es": "Etiopía"}, "Mozambique": {"en": "Mozambique", "es": "Mozambique"}, "Lesotho": {"en": "Lesotho", "es": "Lesoto"}, "Gabon": {"en": "Gabon", "es": "Gabón"}, "Malawi": {"en": "Malawi", "es": "Malaui"}, "Égypte": {"en": "Egypt", "es": "Egipto"}, "Soudan du Sud": {"en": "South Sudan", "es": "Sudán del Sur"}, "Angola": {"en": "Angola", "es": "Angola"}, "Tanzanie": {"en": "Tanzania", "es": "Tanzania"}, "Nigeria": {"en": "Nigeria", "es": "Nigeria"}, "Gambie": {"en": "Gambia", "es": "Gambia"}, "Côte d'Ivoire": {"en": "Ivory Coast", "es": "Costa de Marfil"}, "Guinée-Bissau": {"en": "Guinea-Bissau", "es": "Guinea-Bisáu"}, "Madagascar": {"en": "Madagascar", "es": "Madagascar"}, "Kenya": {"en": "Kenya", "es": "Kenia"}, "Afrique du Sud": {"en": "South Africa", "es": "Sudáfrica"}, "Libye": {"en": "Libya", "es": "Libia"}, "Tunisie": {"en": "Tunisia", "es": "Túnez"}, "Sierra Leone": {"en": "Sierra Leone", "es": "Sierra Leona"}, "RD Congo": {"en": "DR Congo", "es": "RD Congo"}, "Togo": {"en": "Togo", "es": "Togo"}, "Algérie": {"en": "Algeria", "es": "Argelia"}, "Botswana": {"en": "Botswana", "es": "Botsuana"}, "Ouganda": {"en": "Uganda", "es": "Uganda"}, "Congo": {"en": "Congo", "es": "Congo"}, "Comores": {"en": "Comoros", "es": "Comoras"}, "Liberia": {"en": "Liberia", "es": "Liberia"}, "Cap-Vert": {"en": "Cape Verde", "es": "Cabo Verde"}, "Mauritanie": {"en": "Mauritania", "es": "Mauritania"}, "Burkina Faso": {"en": "Burkina Faso", "es": "Burkina Faso"}, "Rwanda": {"en": "Rwanda", "es": "Ruanda"}, "Mali": {"en": "Mali", "es": "Malí"}, "Niger": {"en": "Niger", "es": "Níger"}, "Maroc": {"en": "Morocco", "es": "Marruecos"}})

TEAM_L.update({"Chypre": {"en": "Cyprus", "es": "Chipre"}, "Monténégro": {"en": "Montenegro", "es": "Montenegro"}, "Lettonie": {"en": "Latvia", "es": "Letonia"}, "Arménie": {"en": "Armenia", "es": "Armenia"}, "Biélorussie": {"en": "Belarus", "es": "Bielorrusia"}, "Albanie": {"en": "Albania", "es": "Albania"}, "Finlande": {"en": "Finland", "es": "Finlandia"}, "Saint-Marin": {"en": "San Marino", "es": "San Marino"}, "Belgique": {"en": "Belgium", "es": "Bélgica"}, "Italie": {"en": "Italy", "es": "Italia"}, "Croatie": {"en": "Croatia", "es": "Croacia"}, "Tchéquie": {"en": "Czechia", "es": "Chequia"}, "Turquie": {"en": "Turkey", "es": "Turquía"}, "Espagne": {"en": "Spain", "es": "España"}, "Angleterre": {"en": "England", "es": "Inglaterra"}, "Îles Féroé": {"en": "Faroe Islands", "es": "Islas Feroe"}, "Moldavie": {"en": "Moldova", "es": "Moldavia"}, "Kazakhstan": {"en": "Kazakhstan", "es": "Kazajistán"}, "Slovaquie": {"en": "Slovakia", "es": "Eslovaquia"}, "Estonie": {"en": "Estonia", "es": "Estonia"}, "Bulgarie": {"en": "Bulgaria", "es": "Bulgaria"}, "Islande": {"en": "Iceland", "es": "Islandia"}, "Luxembourg": {"en": "Luxembourg", "es": "Luxemburgo"}, "Lituanie": {"en": "Lithuania", "es": "Lituania"}, "Liechtenstein": {"en": "Liechtenstein", "es": "Liechtenstein"}, "Allemagne": {"en": "Germany", "es": "Alemania"}, "Pays-Bas": {"en": "Netherlands", "es": "Países Bajos"}, "Gibraltar": {"en": "Gibraltar", "es": "Gibraltar"}, "Malte": {"en": "Malta", "es": "Malta"}, "Grèce": {"en": "Greece", "es": "Grecia"}, "Serbie": {"en": "Serbia", "es": "Serbia"}, "Macédoine du Nord": {"en": "North Macedonia", "es": "Macedonia del Norte"}, "Slovénie": {"en": "Slovenia", "es": "Eslovenia"}, "Suisse": {"en": "Switzerland", "es": "Suiza"}, "Écosse": {"en": "Scotland", "es": "Escocia"}, "Bosnie-Herzégovine": {"en": "Bosnia and Herzegovina", "es": "Bosnia y Herzegovina"}, "Roumanie": {"en": "Romania", "es": "Rumanía"}, "Danemark": {"en": "Denmark", "es": "Dinamarca"}, "Norvège": {"en": "Norway", "es": "Noruega"}, "Hongrie": {"en": "Hungary", "es": "Hungría"}, "Irlande du Nord": {"en": "Northern Ireland", "es": "Irlanda del Norte"}, "Israël": {"en": "Israel", "es": "Israel"}, "Autriche": {"en": "Austria", "es": "Austria"}, "Pologne": {"en": "Poland", "es": "Polonia"}, "Suède": {"en": "Sweden", "es": "Suecia"}, "Irlande": {"en": "Republic of Ireland", "es": "Irlanda"}, "Kosovo": {"en": "Kosovo", "es": "Kosovo"}, "Ukraine": {"en": "Ukraine", "es": "Ucrania"}, "Géorgie": {"en": "Georgia", "es": "Georgia"}, "Pays de Galles": {"en": "Wales", "es": "Gales"}, "Portugal": {"en": "Portugal", "es": "Portugal"}})

def _team_l(t, lang):
    if lang == "ar" and t in TEAM_AR: return TEAM_AR[t]
    return TEAM_L.get(t, {}).get(lang) or TEAM_L.get(t, {}).get("en", t)

def match_card_l(m, lang):
    L = AN_L[lang]
    res = {"gagne": "win", "gagné": "win", "perdu": "lose", "rembourse": "void", "remboursé": "void"}.get(m.get("resultat", "").lower())
    status = f'<span class="mstatus {res}">{L[res]}</span>' if res else f'<span class="mstatus soon">{L["soon"]}</span>'
    comp = COMP_L.get(m.get("competition", ""), {}).get(lang, m.get("competition", "Football"))
    pick = m.get("pronostic_" + lang) or m["pronostic"]
    cote = f'<b>@{html.escape(m["cote"])}</b>' if m.get("cote") else ""
    d = m["dt"]
    when = f'{d.day} {_MOIS_L[lang][d.month-1]} · {d:%H:%M}' if lang != "en" else f'{_MOIS_EN[d.month-1]} {d.day} · {d:%H:%M}'
    href = (f'{m["slug_en"]}.html"' if lang == "en" and m.get("slug_en") else
            f'{m["slug_ar"]}.html"' if lang == "ar" and m.get("slug_ar") else f'{m["slug"]}.html" hreflang="fr"')
    return (f'<a class="mcard" href="{href} data-c="{html.escape(comp)}">'
            f'<div class="mmeta">{html.escape(comp)} · {when}</div>'
            + mteams_html(m, _team_l(m["equipe1"], lang), _team_l(m["equipe2"], lang), lang=lang) +
            f'<div class="mpick"><span>{html.escape(pick)}</span>{cote}</div>{status}</a>')

def analyses_block(lang):
    L = AN_L[lang]
    now = datetime.datetime.now()
    upcoming = sorted([m for m in MATCHS if not m.get("resultat") and m["dt"] >= now - datetime.timedelta(hours=3)], key=lambda m: m["dt"])
    done = sorted([m for m in MATCHS if m not in upcoming], key=lambda m: m["dt"], reverse=True)
    res = [str(m.get("resultat", "")).lower() for m in MATCHS]
    w = sum(r in ("gagne", "gagné") for r in res); l = sum(r == "perdu" for r in res)
    st = L["stats"]
    stats = f'<div><b>{len(MATCHS)}</b>{st[0]}</div><div><b>{len(upcoming)}</b>{st[1]}</div>'
    if w + l:
        stats += f'<div><b>{w}</b>{st[2]}</div>' + (f'<div><b>{round(100 * w / (w + l))} %</b>{st[4]}</div>' if 100 * w / (w + l) >= 60 else "")
    comps = sorted({COMP_L.get(m.get("competition", ""), {}).get(lang, m.get("competition", "Football")) for m in MATCHS})
    chips = f'<button type="button" class="chip on" data-f="*">{L["all"]}</button>' + "".join(
        f'<button type="button" class="chip" data-f="{html.escape(c)}">{html.escape(c)}</button>' for c in comps)

    def by_day(lst):
        out, day = "", None
        for m in lst:
            if m["dt"].date() != day:
                if day is not None: out += "</div></div>"
                day = m["dt"].date(); d = m["dt"]
                lab = f'{_JOURS_L[lang][d.weekday()]}, {_MOIS_EN[d.month-1]} {d.day}' if lang == "en" else f'{_JOURS_L[lang][d.weekday()]} {d.day} {_MOIS_L[lang][d.month-1]}'
                out += f'<div class="daygroup"><h3>{lab}</h3><div class="mgrid">'
            out += match_card_l(m, lang)
        return out + ("</div></div>" if day is not None else "")

    up = by_day(upcoming) or f'<p class="muted">{L["empty"]}</p>'
    recent, old_by_month = split_done(done)
    fin = f'<section id="termines"><h2><span class="num">✓</span> {L["done"]}</h2>{by_day(recent)}{archive_links_html(lang, old_by_month)}</section>' if done else ""
    return f"""<style>
.astats{{display:flex;flex-wrap:wrap;gap:10px;margin:6px 0 14px}}
.astats div{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:10px 16px;font-size:13px;color:var(--muted);font-weight:600}}
.astats b{{display:block;font-family:var(--display);font-size:24px;color:var(--ink)}}
.afilter{{position:sticky;top:64px;z-index:5;background:var(--bg,#fff);padding:10px 0;margin-bottom:6px}}
.daygroup{{margin-top:22px}}
.daygroup h3{{font-size:15px;text-transform:uppercase;letter-spacing:.06em;color:var(--green-ink);margin-bottom:8px}}
</style>
<section id="a-venir">
<h2><span class="num">⚽</span> {L["h2"]}</h2>
<p>{L["note"]}</p>
<div class="astats">{stats}</div>
<div class="afilter chips" role="group">{chips}</div>
{up}
</section>
{fin}
<script>
(function(){{var bs=document.querySelectorAll('.afilter .chip');bs.forEach(function(b){{b.addEventListener('click',function(){{
bs.forEach(function(x){{x.classList.toggle('on',x===b);}});var f=b.getAttribute('data-f');
document.querySelectorAll('#a-venir .mcard,#termines .mcard').forEach(function(c){{c.style.display=(f==='*'||c.getAttribute('data-c')===f)?'':'none';}});
document.querySelectorAll('.daygroup').forEach(function(g){{var v=[].some.call(g.querySelectorAll('.mcard'),function(c){{return c.style.display!=='none';}});g.style.display=v?'':'none';}});
}});}});}})();
</script>"""

# ---------------------------------------------------------------- Archives des pronostics (refonte phase 1, 17/12/2026)
# La page Pronostics ne garde que les matchs a venir + ceux des RECENT_DAYS derniers jours. Les analyses plus anciennes
# (avec leur resultat, gagne OU perdu) restent en ligne, classees par mois : pronostics-archives-AAAA-MM.html (+ EN/ES/AR).
RECENT_DAYS = 7
ARCHIVE_PAGES = []     # remplie a l'ecriture ; lue par sitemap()
ARC_SLUG = {"fr": "pronostics-archives-{ym}", "en": "predictions-archives-{ym}", "es": "pronosticos-archivo-{ym}", "ar": "pronostics-archives-{ym}-ar"}
ARC_L = {
 "fr": {"h2": "Archives par mois", "p": "Mes analyses de plus de %d jours restent en ligne, avec le résultat de chaque pronostic (gagné, perdu ou remboursé).",
        "title": "Pronostics de {mois} {an} : archives et résultats | Cousin Marc", "desc": "Toutes mes analyses de {mois} {an} avec le résultat de chaque pronostic : {n} matchs, {w} gagnés, {l} perdus.",
        "h1": "Pronostics de {mois} {an}", "eyebrow": "Archives", "bilan": "{n} matchs · {w} gagnés · {l} perdus · {v} remboursés ou en attente", "back": "← Retour aux pronostics", "hub": "pronostics.html", "all": "Tous les matchs"},
 "en": {"h2": "Archives by month", "p": "My analyses older than %d days stay online, with the result of every pick (won, lost or void).",
        "title": "{mois} {an} Predictions: Archive and Results | Cousin Marc", "desc": "All my {mois} {an} analyses with the result of every pick: {n} matches, {w} won, {l} lost.",
        "h1": "{mois} {an} predictions", "eyebrow": "Archive", "bilan": "{n} matches · {w} won · {l} lost · {v} void or pending", "back": "← Back to predictions", "hub": "predictions.html", "all": "All matches"},
 "es": {"h2": "Archivo por mes", "p": "Mis análisis de más de %d días siguen en línea, con el resultado de cada pronóstico (ganado, perdido o anulado).",
        "title": "Pronósticos de {mois} de {an}: archivo y resultados | Cousin Marc", "desc": "Todos mis análisis de {mois} de {an} con el resultado de cada pronóstico: {n} partidos, {w} ganados, {l} perdidos.",
        "h1": "Pronósticos de {mois} de {an}", "eyebrow": "Archivo", "bilan": "{n} partidos · {w} ganados · {l} perdidos · {v} anulados o pendientes", "back": "← Volver a los pronósticos", "hub": "pronosticos.html", "all": "Todos los partidos"},
 "ar": {"h2": "الأرشيف حسب الشهر", "p": "تبقى تحليلاتي التي مضى عليها أكثر من %d يومًا متاحة، مع نتيجة كل توقع (رابح أو خاسر أو ملغى).",
        "title": "توقعات {mois} {an}: الأرشيف والنتائج | Cousin Marc", "desc": "كل تحليلاتي لشهر {mois} {an} مع نتيجة كل توقع: {n} مباراة، {w} رابحة، {l} خاسرة.",
        "h1": "توقعات {mois} {an}", "eyebrow": "الأرشيف", "bilan": "{n} مباراة · {w} رابحة · {l} خاسرة · {v} ملغاة أو قيد الانتظار", "back": "← العودة إلى التوقعات", "hub": "pronostics-ar.html", "all": "كل المباريات"},
}

def split_done(done):
    """(recents, anciens_par_mois) : recents = RECENT_DAYS derniers jours ; anciens = {'AAAA-MM': [matchs]}."""
    lim = datetime.datetime.now() - datetime.timedelta(days=RECENT_DAYS)
    old = {}
    for m in done:
        if m["dt"] < lim:
            old.setdefault(m["dt"].strftime("%Y-%m"), []).append(m)
    return [m for m in done if m["dt"] >= lim], old

def _mois_l(lang):
    return _MOIS_FR if lang == "fr" else _MOIS_L[lang]

def archive_label(lang, ym):
    return f"{_mois_l(lang)[int(ym[5:7]) - 1]} {ym[:4]}"

def archive_href(lang, ym):
    return ARC_SLUG[lang].format(ym=ym) + ".html"

def archive_links_html(lang, old):
    if not old: return ""
    L = ARC_L[lang]
    items = "".join(f'<a href="{archive_href(lang, ym)}">{archive_label(lang, ym)} <small>({len(old[ym])})</small></a>' for ym in sorted(old, reverse=True))
    return f'<div id="archives" class="arcbox"><h3>{L["h2"]}</h3><p>{L["p"] % RECENT_DAYS}</p><div class="arc">{items}</div></div>'

def _res_of(m):
    return {"gagne": "w", "gagné": "w", "perdu": "l"}.get(str(m.get("resultat", "")).lower(), "v")

def _arc_row(m, lang):
    """Ligne d'archive compacte (4 elements au lieu de 13 pour une carte) : date, equipes, pronostic, resultat."""
    d = m["dt"]
    if lang == "fr":
        res = _RES_FR.get(m.get("resultat", "").lower()); lab, cls = (res[0], res[1]) if res else ("—", "soon")
        teams = f'{html.escape(m["equipe1"])} – {html.escape(m["equipe2"])}'; pick = m["pronostic"]; href = f'{m["slug"]}.html'
    else:
        L = AN_L[lang]; r = {"gagne": "win", "gagné": "win", "perdu": "lose", "rembourse": "void", "remboursé": "void"}.get(m.get("resultat", "").lower())
        lab, cls = (L[r], r) if r else ("—", "soon")
        teams = f'{html.escape(_team_l(m["equipe1"], lang))} – {html.escape(_team_l(m["equipe2"], lang))}'
        pick = m.get("pronostic_" + lang) or m["pronostic"]
        href = (f'{m["slug_en"]}.html' if lang == "en" and m.get("slug_en") else f'{m["slug_ar"]}.html' if lang == "ar" and m.get("slug_ar") else f'{m["slug"]}.html')
    return f'<li><a href="{href}"><b>{teams}</b> <span>{html.escape(pick)}{(" @" + html.escape(m["cote"])) if m.get("cote") else ""} · <i class="mstatus {cls}">{lab}</i></span></a></li>'

def _arc_by_day(lst, lang):
    out, day = "", None
    for m in lst:
        d = m["dt"]
        if d.date() != day:
            if day is not None: out += "</ul></div>"
            day = d.date()
            if lang == "fr": lab = f'{_JOURS_FR[d.weekday()].capitalize()} {d.day} {_MOIS_FR[d.month-1]}'
            elif lang == "en": lab = f'{_JOURS_L[lang][d.weekday()]}, {_MOIS_EN[d.month-1]} {d.day}'
            else: lab = f'{_JOURS_L[lang][d.weekday()]} {d.day} {_MOIS_L[lang][d.month-1]}'
            out += f'<div class="daygroup"><h3>{lab}</h3><ul class="arows">'
        out += _arc_row(m, lang)
    return out + ("</ul></div>" if day is not None else "")

def archive_page(lang, ym, lst, all_months):
    L = ARC_L[lang]
    w = sum(_res_of(m) == "w" for m in lst); l = sum(_res_of(m) == "l" for m in lst); v = len(lst) - w - l
    mois, an = _mois_l(lang)[int(ym[5:7]) - 1], ym[:4]
    fmt = dict(mois=mois, an=an, n=len(lst), w=w, l=l, v=v)
    urls = [f"{BASE}/{archive_href(k, ym)}" for k in ("fr", "en", "es", "ar")]
    navs = {"fr": lambda: nav_fr(en=archive_href("en", ym), es=archive_href("es", ym), ar=archive_href("ar", ym)),
            "en": lambda: nav_en(fr=archive_href("fr", ym), es=archive_href("es", ym), ar=archive_href("ar", ym)),
            "es": lambda: nav_es(fr=archive_href("fr", ym), en=archive_href("en", ym), ar=archive_href("ar", ym)),
            "ar": lambda: nav_ar(fr=archive_href("fr", ym), en=archive_href("en", ym), es=archive_href("es", ym))}
    foot = {"fr": footer_html, "en": footer_html_en, "es": footer_html_es, "ar": footer_html_ar}[lang]()
    autres = "".join(f'<a href="{archive_href(lang, k)}">{archive_label(lang, k)}</a>' for k in sorted(all_months, reverse=True) if k != ym)
    return head(L["title"].format(**fmt), L["desc"].format(**fmt), urls[("fr", "en", "es", "ar").index(lang)], nav=navs[lang](), lang=lang, alternates=tuple(urls)) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">{L["eyebrow"]}</p>
<h1>{L["h1"].format(**fmt)}</h1>
<p class="sub">{L["bilan"].format(**fmt)}</p>
</div></header>
<main class="wrap">
<p><a href="{L["hub"]}#termines" style="font-weight:700">{L["back"]}</a></p>
<section>
{_arc_by_day(lst, lang)}
</section>
{('<section><div class="arc">' + autres + '</div></section>') if autres else ""}
</main>
{foot}
</body></html>"""

# --- Écriture ---
written=[]
open(os.path.join(OUT,"index.html"),"w",encoding="utf-8").write(index_page()); written.append("index.html")
open(os.path.join(OUT,"promo-codes.html"),"w",encoding="utf-8").write(index_page_en()); written.append("promo-codes.html")
for b in BOOKMAKERS:
    open(os.path.join(OUT,f"{en_slug(b)}.html"),"w",encoding="utf-8").write(bookmaker_page_en(b)); written.append(f"{en_slug(b)}.html")
open(os.path.join(OUT, TCHAD_AR_SLUG + ".html"), "w", encoding="utf-8").write(country_page_tchad_ar()); written.append(TCHAD_AR_SLUG + ".html")
for _c in COUNTRIES_EN:
    open(os.path.join(OUT, cty_en_slug(_c) + ".html"), "w", encoding="utf-8").write(country_page_en(_c)); written.append(cty_en_slug(_c) + ".html")
for b in BOOKMAKERS:
    open(os.path.join(OUT,f"{b['slug']}.html"),"w",encoding="utf-8").write(bookmaker_page(b)); written.append(f"{b['slug']}.html")

# ============================================================
#  PAGES « AUJOURD'HUI / DEMAIN » ET PAGES PAR COMPETITION (comme Forebet, PredictZ, Betensured)
#  Le bot reconstruit le site chaque matin a 6h (site-src/jour.txt) : la date du titre reste juste.
# ============================================================
NEW_PAGES = []
_DLA_NOW = datetime.datetime.utcnow() + datetime.timedelta(hours=1)   # heure de Douala
DAY_SLUGS = {"fr": ("pronostic-foot-aujourdhui", "pronostic-foot-demain"),
             "en": ("football-predictions-today", "football-predictions-tomorrow")}
# competition -> (page FR, page EN, intro FR, intro EN)
COMP_PAGES = {
 "Ligue des Champions": ("pronostic-ligue-des-champions", "champions-league-predictions",
   "La Ligue des champions est la compétition la plus jouée par les parieurs africains : les meilleurs clubs d'Europe, des matchs le mardi et le mercredi soir, et des cotes très suivies. Voici toutes mes analyses de la phase de ligue, avec mon pronostic avant le match et le résultat après.",
   "The Champions League is the most bet-on competition among African punters: Europe's best clubs, Tuesday and Wednesday night games and closely watched odds. Here are all my league-phase analyses, with my pick before the game and the result after."),
 "Ligue Europa": ("pronostic-ligue-europa", "europa-league-predictions",
   "La Ligue Europa se joue le jeudi soir : Milan, la Juventus, Leverkusen, Lyon, Marseille, Crystal Palace… Des affiches très suivies en Afrique et des matchs ouverts, parfaits pour les paris sur les buts. Mes analyses et mes résultats.",
   "The Europa League is played on Thursday nights: Milan, Juventus, Leverkusen, Lyon, Marseille, Crystal Palace… Big games followed all over Africa and open matches, ideal for goals markets. My analysis and results."),
 "Ligue Conférence": ("pronostic-ligue-conference", "conference-league-predictions",
   "La Ligue Conférence, troisième coupe d'Europe, se joue aussi le jeudi : Monaco, Brighton, l'Atalanta, Ajax… Souvent un gros favori face à un petit club, de quoi trouver des cotes intéressantes. Mes pronostics et leurs résultats.",
   "The Conference League, Europe's third cup, is also played on Thursdays: Monaco, Brighton, Atalanta, Ajax… Often a big favourite against a smaller club, a good place to find value. My predictions and their results."),
 "NBA": ("pronostic-nba", "nba-predictions",
   "Mes pronostics NBA : les Lakers, les Celtics, les Warriors, le Thunder… Les matchs se jouent la nuit en Afrique (entre 1h et 4h30 à Douala) : je publie mon analyse la veille, avec mes probabilités et le score probable, puis le résultat le lendemain.",
   "My NBA predictions: the Lakers, Celtics, Warriors, Thunder… Games are played overnight in Africa (between 1am and 4:30am in Douala and Lagos): I post my analysis the day before, with my probabilities and predicted score, then the result the next day."),
 "NHL": ("pronostic-nhl", "nhl-predictions",
   "Mes pronostics NHL (hockey sur glace) : Carolina, Colorado, Minnesota, Edmonton, les Rangers… Les matchs se jouent la nuit en Afrique (entre 1h et 4h à Douala). Attention : le 1X2 se joue sur le temps réglementaire, le match nul existe. Mon analyse, mes probabilités et le résultat de chaque match.",
   "My NHL (ice hockey) predictions: Carolina, Colorado, Minnesota, Edmonton, the Rangers… Games are played overnight in Africa (between 1am and 4am in Douala and Lagos). Note: 1X2 is settled on regulation time, so the draw exists. My analysis, probabilities and the result of every game."),
 "Tennis": ("pronostic-tennis", "tennis-predictions",
   "Mes pronostics tennis sur les grands tournois (Masters de Turin, Grand Chelem, Masters 1000) : pas de match nul, donc des paris simples sur le vainqueur, le nombre de sets ou de jeux. Mon analyse et le résultat de chaque match.",
   "My tennis predictions for the big tournaments (ATP Finals, Grand Slams, Masters 1000): no draws, so simple bets on the winner, the number of sets or games. My analysis and the result of every match."),
 "Premier League": ("pronostic-premier-league", "premier-league-predictions",
   "La Premier League est le championnat le plus regardé en Afrique. Arsenal, Manchester City, Liverpool, Chelsea et Manchester United : j'analyse les grosses affiches du week-end.",
   "The Premier League is the most watched league in Africa, from Lagos to Nairobi. Arsenal, Manchester City, Liverpool, Chelsea and Manchester United: I analyse the big weekend games."),
 "Liga 2": ("pronostic-liga-2", "segunda-division-predictions",
   "Mes pronostics de la Liga 2 (Segunda División espagnole) : Almería, Castellón, Girona, Mallorca, Eibar… Un championnat très disputé, avec le résultat de chaque pronostic.",
   "My Segunda División (Spanish second tier) predictions: Almería, Castellón, Girona, Mallorca, Eibar… A very tight league, with the result of every prediction."),
 "Liga": ("pronostic-liga", "la-liga-predictions",
   "Real Madrid, Barça, Atlético : la Liga espagnole reste une valeur sûre pour les paris. Mes analyses des grands matchs, avec le résultat de chaque pronostic.",
   "Real Madrid, Barcelona, Atlético: La Liga is a safe bet for football fans. My analysis of the big games, with the result of every prediction."),
 "Ligue 1": ("pronostic-ligue-1", "ligue-1-predictions",
   "Le PSG, l'OM, Lyon, Monaco, Lille : la Ligue 1 est le championnat de cœur de l'Afrique francophone. Mes pronostics des grosses affiches et leurs résultats.",
   "PSG, Marseille, Lyon, Monaco, Lille: Ligue 1 is followed all over French-speaking Africa. My predictions for the big games and their results."),
 "Serie A": ("pronostic-serie-a", "serie-a-predictions",
   "Inter, Milan, Juventus, Naples, Roma : la Serie A offre des matchs souvent serrés, parfaits pour les paris sur les buts. Mes analyses et mes résultats.",
   "Inter, Milan, Juventus, Napoli, Roma: Serie A often gives tight games, perfect for goals markets. My analysis and results."),
 "Bundesliga": ("pronostic-bundesliga", "bundesliga-predictions",
   "Le Bayern Munich et le Borussia Dortmund dominent une Bundesliga où l'on marque beaucoup. Mes pronostics des grands matchs allemands.",
   "Bayern Munich and Borussia Dortmund lead a Bundesliga full of goals. My predictions for the big German games."),
 "Éliminatoires CAN 2027": ("pronostic-eliminatoires-can-2027", "afcon-2027-qualifiers-predictions",
   "Les éliminatoires de la CAN 2027 : Cameroun, Côte d'Ivoire, Sénégal et les autres sélections africaines. Mes pronostics des matchs des Lions et des grandes équipes du continent.",
   "AFCON 2027 qualifiers: Cameroon, Ivory Coast, Senegal, Nigeria and Africa's other big teams. My predictions for the national team games."),
}

# ============================================================
#  CALENDRIER AUTOMATIQUE (07/12/2026) : scripts/calendrier.py recupere sur ESPN tous les matchs deja
#  programmes de chaque competition (foot, NBA, NHL, MLB, NFL) + un pronostic calcule pour chacun
#  -> site-src/calendrier.json. Affiche sur les pages competition, « Toutes les competitions » et aujourd'hui/demain.
# ============================================================
try:
    _CALD = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "calendrier.json"), encoding="utf-8"))
except Exception:
    _CALD = {}
CAL = _CALD.get("comps", {})
CAL_MAJ = _CALD.get("maj", "")
def _cal_dt(e): return datetime.datetime.strptime(e["t"], "%Y-%m-%d %H:%M")
def cal_up(comp):
    lim = _DLA_NOW - datetime.timedelta(hours=2)
    return [e for e in CAL.get(comp, {}).get("ev", []) if "fs" not in e and _cal_dt(e) >= lim and not _pub_shown(comp, e)]
def cal_won(comp): return [e for e in reversed(CAL.get(comp, {}).get("ev", [])) if e.get("ok") == 1][:12]
def _cal_tn(e, side, lang): return e.get(side + "f", e[side]) if lang == "fr" else e[side]
_CAL_SP = {"foot": "⚽", "basket": "🏀", "hockey": "🏒", "baseball": "⚾", "nfl": "🏈"}
_CAL_CSS = """<style>
.calsec{margin:28px 0}
.calmo{border:1px solid var(--line);border-radius:16px;margin:10px 0;background:var(--soft);overflow:hidden}
.calmo>summary{cursor:pointer;padding:13px 16px;font-weight:800;font-size:16px;list-style:none;display:flex;justify-content:space-between;gap:10px}
.calmo>summary::-webkit-details-marker{display:none}
.calmo>summary small{color:var(--muted);font-weight:600}
.calr{display:flex;gap:12px;align-items:center;padding:10px 16px;border-top:1px solid var(--line)}
.calt{flex:0 0 74px;font-size:12.5px;color:var(--muted);line-height:1.25}
.calt b{display:block;font-size:15px;color:var(--ink)}
.calm{flex:1;min-width:0}
.calm>b{display:block;font-size:15px;line-height:1.3}
.calm small{display:block;font-size:13px;color:var(--muted);margin-top:3px;line-height:1.35}
.calm em{font-style:normal;color:var(--gold);font-weight:700}
.calc{flex:0 0 auto;font-weight:800;font-size:14px;color:var(--gold);text-align:right}
.calc small{display:block;font-size:11px;color:var(--muted);font-weight:600}
.calr.ok .calc{color:#22c55e}
.caltab{border:1px solid var(--line);border-radius:16px;margin:14px 0;background:var(--soft)}
.caltab>summary{cursor:pointer;padding:13px 16px;font-weight:800}
.caltab .tw{overflow-x:auto;padding:0 10px 12px}
.caltab table{width:100%;border-collapse:collapse;font-size:13.5px}
.caltab th,.caltab td{padding:7px 6px;border-top:1px solid var(--line);text-align:right;white-space:nowrap}
.caltab th:nth-child(2),.caltab td:nth-child(2){text-align:left;white-space:normal}
.caltab h4{margin:12px 6px 4px;font-size:14px}
.calnote{font-size:13px;color:var(--muted);margin:8px 0 0}
.calday h3{margin:18px 0 6px;font-size:16px}
</style>"""
_CAL_T = {
 "fr": {"pick": "Pronostic", "soon": "Pronostic publié quelques jours avant le match", "score": "score probable", "conf": "confiance",
        "won": "Derniers pronostics gagnés", "tab": "Classement", "cal": "Calendrier et pronostics", "more": "Voir tous les matchs et pronostics",
        "n1": "match", "nn": "matchs", "day": "Tous les matchs du jour",
        "note": "Pronostics calculés à partir des statistiques de la saison (classement, buts ou points marqués et encaissés, avantage du terrain), revus chaque jour jusqu'à 48 h avant le match. Pour les grandes affiches, j'écris en plus une analyse complète. Heures de Douala. Un pronostic n'est jamais sûr."},
 "en": {"pick": "Prediction", "soon": "Prediction posted a few days before the game", "score": "predicted score", "conf": "confidence",
        "won": "Latest winning predictions", "tab": "Standings", "cal": "Fixtures and predictions", "more": "See every game and prediction",
        "n1": "game", "nn": "games", "day": "Every game of the day",
        "note": "Predictions calculated from this season's statistics (standings, goals or points scored and conceded, home advantage), reviewed every day until 48 hours before kick-off. For the big games I also write a full analysis. Times in Lagos and Douala (WAT). No prediction is ever certain."},
}
def _cal_when(e, lang):
    d = _cal_dt(e)
    if lang == "fr":
        return f'{_JOURS_FR[d.weekday()][:3]}. {d.day:02d}/{d.month:02d}<b>{"heure à fixer" if e.get("tb") else f"{d.hour}h{d.minute:02d}"}</b>'
    return f'{_JOURS_L["en"][d.weekday()][:3]} {d.day:02d}/{d.month:02d}<b>{"time TBC" if e.get("tb") else f"{d.hour:02d}:{d.minute:02d}"}</b>'
def cal_row(e, lang, comp=None):
    T = _CAL_T[lang]; es = html.escape
    teams = f'{es(_cal_tn(e, "h", lang))} – {es(_cal_tn(e, "a", lang))}'
    sub = ""
    if comp: sub += f'{es(comp if lang == "fr" else COMP_L.get(comp, {}).get("en", CAL.get(comp, {}).get("en", comp)))} · '
    if e.get("r"): sub += es(e["r"]) + " · "
    pm = None if e.get("fs") else (_PUB_EV.get(str(e.get("id", ""))) or _PUB_BY_ID.get(str(e.get("id", ""))))
    if pm and not e.get("fs"):
        pk = pm["pronostic"] if lang == "fr" else (pm.get("pronostic_en") or pm["pronostic"])
        sl = pm["slug"] if lang == "fr" else (pm.get("slug_en") or pm["slug"])
        sub += f'{T["pick"]} : <em>{es(pk)}</em> · <a href="{sl}.html">{"analyse complète" if lang == "fr" else "full analysis"} →</a>'
        right = ""
    elif e.get("k"):
        pick = e["pf"] if lang == "fr" else e["pe"]
        sub += f'{T["pick"]} : <em>{es(pick)}</em>' + (f' · {T["score"]} {es(e["sc"])}' if e.get("sc") else "")
        right = (f'✅ {es(e["fs"])}<small>{"gagné" if lang == "fr" else "won"}</small>' if e.get("ok") == 1
                 else f'{e.get("c", "")} %<small>{T["conf"]}</small>')
    else:
        sub += T["soon"]; right = ""
    return (f'<div class="calr{" ok" if e.get("ok") == 1 else ""}"><span class="calt">{_cal_when(e, lang)}</span>'
            f'<span class="calm"><b>{teams}</b><small>{sub}</small></span><span class="calc">{right}</span></div>')
def _cal_months(evs, lang, open_first=True):
    T = _CAL_T[lang]; out = ""; groups = {}
    for e in evs: groups.setdefault(e["t"][:7], []).append(e)
    for i, (k, g) in enumerate(groups.items()):
        y, m = int(k[:4]), int(k[5:7])
        lab = f"{_MOIS_FR[m-1].capitalize()} {y}" if lang == "fr" else f"{_MOIS_EN[m-1]} {y}"
        out += (f'<details class="calmo"{" open" if (i == 0 and open_first) else ""}><summary>{lab}<small>{len(g)} {T["n1"] if len(g) == 1 else T["nn"]}</small></summary>'
                + "".join(cal_row(e, lang) for e in g) + "</details>")
    return out
def cal_table(comp, lang):
    c = CAL.get(comp) or {}; tabs = c.get("tab") or []
    if not tabs or not any(t["rows"] for t in tabs): return ""
    sp = c.get("sport"); fr = lang == "fr"
    if sp == "foot": cols = ("#", "Équipe" if fr else "Team", "J" if fr else "P", "V" if fr else "W", "N" if fr else "D", "D" if fr else "L", "Pts", "+/-")
    elif sp == "hockey": cols = ("#", "Équipe" if fr else "Team", "J" if fr else "GP", "V" if fr else "W", "D" if fr else "L", "DP" if fr else "OTL", "Pts")
    else: cols = ("#", "Équipe" if fr else "Team", "V" if fr else "W", "D" if fr else "L", "%")
    body = ""
    for t in tabs:
        if not t["rows"]: continue
        trs = ""
        for i, r in enumerate(t["rows"]):
            rk, n, gp, w, d, l, pts, pf, pa, otl = r
            if sp == "foot": cells = (rk or i + 1, n, gp, w, d, l, pts, f"{pf - pa:+d}")
            elif sp == "hockey": cells = (rk or i + 1, n, gp, w, l, otl, pts)
            else: cells = (rk or i + 1, n, w, l, f"{(100 * w / (w + l)) if w + l else 0:.0f}")
            trs += "<tr>" + "".join(f"<td>{html.escape(str(x))}</td>" for x in cells) + "</tr>"
        head_ = "<tr>" + "".join(f"<th>{x}</th>" for x in cols) + "</tr>"
        body += (f'<h4>{html.escape(t["n"])}</h4>' if len(tabs) > 1 and t["n"] else "") + f"<table><thead>{head_}</thead><tbody>{trs}</tbody></table>"
    return f'<details class="caltab"><summary>📊 {_CAL_T[lang]["tab"]}</summary><div class="tw">{body}</div></details>'
def cal_section(comp, lang, limit=None, link=None):
    if comp not in CAL: return ""
    T = _CAL_T[lang]; up = cal_up(comp); won = cal_won(comp)
    past = [] if (up or won) else sorted([e for e in CAL[comp].get("ev", []) if e.get("fs")], key=lambda e: e["t"], reverse=True)[:12]
    if not up and not won and not (limit is None and (past or CAL[comp].get("tab"))): return ""
    nm = comp if lang == "fr" else COMP_L.get(comp, {}).get("en", CAL[comp].get("en", comp))
    sp = _CAL_SP.get(CAL[comp].get("sport"), "⚽")
    if limit:
        rows = "".join(cal_row(e, lang) for e in up[:limit])
        more = f'<p><a href="{link}" style="color:var(--gold);font-weight:700">{T["more"]} {html.escape(nm)} ({len(up)}) →</a></p>' if link and len(up) > limit else ""
        return f'<div class="calmo" style="padding-bottom:2px">{rows}</div>{more}' if rows else ""
    h = f'<section class="calsec" id="calendrier"><h2><span class="num">{sp}</span> {T["cal"]} {html.escape(nm)}</h2>'
    h += _cal_months(up, lang) if up else ""
    if won:
        h += f'<h3>{T["won"]}</h3><div class="calmo">' + "".join(cal_row(e, lang) for e in won) + "</div>"
    if past:
        h += (f'<h3>{"Derniers résultats" if lang == "fr" else "Latest results"}</h3><div class="calmo">'
              + "".join(f'<div class="calr"><span class="calt">{_cal_when(e, lang)}</span><span class="calm"><b>{html.escape(_cal_tn(e, "h", lang))} {html.escape(e["fs"])} {html.escape(_cal_tn(e, "a", lang))}</b></span><span class="calc"></span></div>' for e in past) + "</div>")
    h += cal_table(comp, lang) + f'<p class="calnote">{T["note"]}</p></section>'
    return h
def cal_day_html(d, lang, foot_only=True):
    """Tous les matchs du jour d (date), par competition."""
    T = _CAL_T[lang]; ds = d.strftime("%Y-%m-%d"); out = ""; n = 0
    for comp, c in CAL.items():
        if foot_only and c.get("sport") != "foot": continue
        evs = [e for e in c.get("ev", []) if e["t"].startswith(ds) and "fs" not in e and not cal_pub(comp, e)]
        if not evs: continue
        n += len(evs)
        nm = comp if lang == "fr" else COMP_L.get(comp, {}).get("en", c.get("en", comp))
        lk = (COMP_PAGES[comp][0 if lang == "fr" else 1] + ".html") if comp_page_ok(comp) else None
        out += (f'<h3>{c.get("fl", "")} ' + (f'<a href="{lk}" style="color:inherit">{html.escape(nm)}</a>' if lk else html.escape(nm)) + "</h3>"
                + '<div class="calmo">' + "".join(cal_row(e, lang) for e in evs) + "</div>")
    if not out: return ""
    return f'<section class="calsec calday"><h2><span class="num">📋</span> {T["day"]} ({n})</h2>{out}<p class="calnote">{T["note"]}</p></section>'
def _cal_slug(x): return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", x).encode("ascii", "ignore").decode().lower()).strip("-")
# ---- Correctif 21/12/2026 : une rencontre = une seule ligne. Une analyse publiee (matchs.txt) et l'evenement du calendrier
# ESPN sont relies par l'identifiant ESPN (espn_ids.json), sinon par equipes + competition + date, seulement sans ambiguite
# (deux matchs des memes equipes le meme jour ne sont jamais confondus). Le choix de l'analyse publiee passe devant le choix calcule.
try:
    _EIDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "espn_ids.json"), encoding="utf-8"))
except Exception:
    _EIDS = {}
_PUB_BY_ID = {}
for _m in MATCHS:
    _e = (_EIDS.get(_m.get("slug", "")) or {}).get("e")
    if _e: _PUB_BY_ID.setdefault(str(_e), _m)
_PUB_BY_DAY = {}
for _m in MATCHS:
    _PUB_BY_DAY.setdefault((_m.get("competition"), _m["dt"].strftime("%Y-%m-%d")), []).append(_m)
_PUB_CACHE = {}
_PUB_EV = {}
def _pub_same(m, e):
    t1, t2 = _cal_slug(m["equipe1"]), _cal_slug(m["equipe2"])
    h = {_cal_slug(x) for x in (e.get("h"), e.get("hf")) if x}; a = {_cal_slug(x) for x in (e.get("a"), e.get("af")) if x}
    return (t1 in h and t2 in a) or (t1 in a and t2 in h)
def cal_pub(comp, e):
    k = (comp, e.get("id") or (e["t"], e["h"], e["a"]))
    if k in _PUB_CACHE: return _PUB_CACHE[k]
    m = _PUB_BY_ID.get(str(e.get("id", "")))
    if not m:
        d = e["t"][:10]
        hits = [x for x in _PUB_BY_DAY.get((comp, d), []) if _pub_same(x, e)]
        twins = [x for x in CAL.get(comp, {}).get("ev", []) if x["t"][:10] == d and hits and _pub_same(hits[0], x)]
        m = hits[0] if len(hits) == 1 and len(twins) == 1 else None
    _PUB_CACHE[k] = m
    if m and e.get("id"): _PUB_EV[str(e["id"])] = m
    return m
def _pub_up(m): return not m.get("resultat") and m["dt"] >= datetime.datetime.now() - datetime.timedelta(hours=3)
def _pub_shown(comp, e):
    """Vrai si la rencontre est deja presentee par sa carte d'analyse (a venir) : on ne la repete pas dans le calendrier."""
    m = cal_pub(comp, e)
    return bool(m) and _pub_up(m)
def n_up(comp): return len(cal_up(comp)) + len([m for m in _comp_ms(comp) if _pub_up(m)])
_CAL_MK = {"foot": ("vainqueur, double chance, nombre de buts ou les deux équipes marquent", "winner, double chance, number of goals or both teams to score"),
           "basket": ("vainqueur du match et score probable", "winner and predicted score"),
           "hockey": ("vainqueur (prolongation incluse) ou nombre de buts", "winner (incl. overtime) or number of goals"),
           "baseball": ("vainqueur du match et score probable", "winner and predicted score"),
           "nfl": ("vainqueur du match et score probable", "winner and predicted score")}
def _cal_intro(comp, lang):
    c = CAL[comp]; sp = c.get("sport", "foot"); fr = lang == "fr"
    nm = comp if fr else COMP_L.get(comp, {}).get("en", c.get("en", comp))
    lead = [r[1] for t in (c.get("tab") or [])[:1] for r in t["rows"][:3]]
    up = cal_up(comp)
    if not n_up(comp):
        s = (f"Résultats et classement de {nm}. La ligue publie son programme journée par journée : les prochains matchs et mon pronostic pour chacun ({_CAL_MK[sp][0]}) apparaissent ici dès leur annonce." if fr
             else f"{nm} results and table. The league publishes its fixtures one matchday at a time: the next games and my prediction for each one ({_CAL_MK[sp][1]}) appear here as soon as they are announced.")
        if lead: s += (f" En tête du classement : {', '.join(lead)}." if fr else f" Top of the table: {', '.join(lead)}.")
        return s
    if fr:
        s = f"Tous les matchs de {nm} déjà programmés ({n_up(comp)} à venir), avec mon pronostic pour chacun : {_CAL_MK[sp][0]}. Le calendrier se met à jour chaque jour et les résultats sont ajoutés après chaque match."
        if lead: s += f" En tête du classement : {', '.join(lead[:-1])} et {lead[-1]}." if len(lead) > 1 else f" En tête du classement : {lead[0]}."
        if sp in ("basket", "hockey", "baseball", "nfl"): s += " Les matchs se jouent surtout la nuit en Afrique : toutes les heures sont à l'heure de Douala."
    else:
        s = f"Every scheduled {nm} game ({n_up(comp)} coming up), with my prediction for each one: {_CAL_MK[sp][1]}. The fixture list is updated every day and results are added after every game."
        if lead: s += f" Top of the table: {', '.join(lead[:-1])} and {lead[-1]}." if len(lead) > 1 else f" Top of the table: {lead[0]}."
        if sp in ("basket", "hockey", "baseball", "nfl"): s += " Most games are played overnight in Africa: all times are Lagos and Douala time (WAT)."
    return s
_used = {v[0] for v in COMP_PAGES.values()} | {v[1] for v in COMP_PAGES.values()}
for _c, _v in CAL.items():
    if _c in COMP_PAGES or not (cal_up(_c) or cal_won(_c) or _v.get("tab")): continue
    _en = re.sub(r"\s*\(.*?\)", "", _v.get("en", _c))
    _fs, _es = "pronostic-" + _cal_slug(_c), _cal_slug(_en) + "-predictions"
    if _fs in _used: _fs += "-calendrier"
    if _es in _used: _es = _cal_slug(_v.get("en", _c)) + "-predictions"
    _used |= {_fs, _es}
    COMP_PAGES[_c] = (_fs, _es, None, None)
    COMP_L.setdefault(_c, {}).setdefault("en", _v.get("en", _c))

def _comp_ms(comp): return [m for m in MATCHS if m.get("competition") == comp]
def comp_page_ok(comp): return comp in COMP_PAGES and (len(_comp_ms(comp)) >= 3 or bool(cal_up(comp)) or bool(cal_won(comp)) or bool((CAL.get(comp) or {}).get("tab")))
def comp_link(comp, lang="fr"):
    if not comp_page_ok(comp):
        return html.escape(COMP_L.get(comp, {}).get(lang, comp) if lang != "fr" else comp)
    sl = COMP_PAGES[comp][0 if lang == "fr" else 1]
    return f'<a href="{sl}.html" style="color:inherit">{html.escape(COMP_L.get(comp, {}).get(lang, comp) if lang != "fr" else comp)}</a>'

def _day_lab(d, lang):
    return (f"{_JOURS_FR[d.weekday()]} {d.day} {_MOIS_FR[d.month-1]} {d.year}" if lang == "fr"
            else f"{_JOURS_L['en'][d.weekday()]} {_MOIS_EN[d.month-1]} {d.day}, {d.year}")
def _cardl(m, lang): return match_card(m) if lang == "fr" else match_card_l(m, "en")
def _grid(ms, lang): return f'<div class="mgrid">{"".join(_cardl(m, lang) for m in ms)}</div>'
def _record(ms):
    r = [_RES_FR.get(m.get("resultat", "").lower(), (0, ""))[1] for m in ms]
    return r.count("win"), r.count("lose")

_PG_CSS = """<style>.astats{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 0}
.astats div{background:#fff;border:1px solid var(--line);border-radius:14px;padding:10px 16px;font-size:13px;color:var(--muted);font-weight:600}
.astats b{display:block;font-family:var(--display);font-size:24px;color:var(--ink)}
.linkchips{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.linkchips a{font-size:13px;font-weight:700;padding:7px 12px;border-radius:999px;border:1px solid var(--line);background:#fff;color:var(--ink)}</style>"""

def nav_links_html(lang, current=""):
    """Puces de liens : aujourd'hui, demain et chaque competition (maillage interne)."""
    t1, t2 = DAY_SLUGS[lang]
    items = ([(DIRECT_SLUG[lang], "🔴 En direct" if lang == "fr" else "🔴 Live scores")] if DIRECT_ACTIF else []) + [(t1, "📅 Aujourd'hui" if lang == "fr" else "📅 Today"), (t2, "➡️ Demain" if lang == "fr" else "➡️ Tomorrow")]
    for comp, v in COMP_PAGES.items():
        if comp_page_ok(comp) and len(_comp_ms(comp)) >= 3:
            items.append((v[0] if lang == "fr" else v[1], comp if lang == "fr" else COMP_L.get(comp, {}).get("en", comp)))
    for mk in MARKET_PAGES:
        if len(_market_ms(mk[0])) >= 3:
            items.append((mk[1] if lang == "fr" else mk[2], ("🎯 " + mk[3]) if lang == "fr" else ("🎯 " + mk[4])))
    items.append((SCORE_SLUG[lang], "🎯 Score exact" if lang == "fr" else "🎯 Correct score"))
    items.append((HIER_SLUG[lang], "⏪ Hier" if lang == "fr" else "⏪ Yesterday"))
    if CONCOURS_ACTIF: items.append((CONCOURS_SLUG[lang], "🏆 Concours" if lang == "fr" else "🏆 Contest"))
    return '<div class="linkchips">' + "".join(f'<a href="{s}.html">{html.escape(l)}</a>' for s, l in items if s != current) + "</div>"

def _stats_html(ms, lang):
    w, l = _record(ms)
    if not w + l: return ""
    lab = {"fr": ("pronostics gagnés", "de réussite"), "ar": ("توقعات رابحة", "نسبة النجاح")}.get(lang, ("predictions won", "success rate"))
    pc = round(100 * w / (w + l))
    if pc < 60: return ""
    return f'<div class="astats"><div><b>{w}</b>{lab[0]}</div><div><b>{pc} %</b>{lab[1]}</div></div>'

def _itemlist(ms, lang, name):
    key = {"fr": "slug", "ar": "slug_ar"}.get(lang, "slug_en")
    return json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": name, "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f'{BASE}/{m.get(key) or m["slug"]}.html'} for i, m in enumerate(ms)]}, ensure_ascii=False)

def day_page(lang, offset):
    d = (_DLA_NOW + datetime.timedelta(days=offset)).date()
    slug = DAY_SLUGS[lang][offset]
    ms = sorted([m for m in MATCHS if m["dt"].date() == d and is_foot(m)], key=lambda m: m["dt"])
    nxt = sorted([m for m in MATCHS if not m.get("resultat") and m["dt"].date() > d and is_foot(m)], key=lambda m: m["dt"])[:6]
    lab = _day_lab(d, lang)
    names = ", ".join(f'{_team_l(m["equipe1"], lang) if lang != "fr" else m["equipe1"]}–{_team_l(m["equipe2"], lang) if lang != "fr" else m["equipe2"]}' for m in ms[:3])
    alt = (f"{BASE}/{DAY_SLUGS['fr'][offset]}.html", f"{BASE}/{DAY_SLUGS['en'][offset]}.html", None, f"{BASE}/{DAY_SLUGS_AR[offset]}.html")
    if lang == "fr":
        word = "aujourd'hui" if offset == 0 else "demain"
        title = f"Pronostic foot {word} ({_JOURS_FR[d.weekday()]} {d.day} {_MOIS_FR[d.month-1]}) | Cousin Marc"
        desc = (f"Mes pronostics foot pour {word}, {lab} : {names}. Analyse gratuite de chaque match et code promo FFN." if ms
                else f"Pronostic foot {word}, {lab} : mes analyses gratuites des grands matchs, le coupon du jour et mes prochains pronostics.")
        found = (f'<h2><span class="num">⚽</span> Mes pronostics du {lab}</h2>{_grid(ms, lang)}' if ms else
                 f'<h2><span class="num">⚽</span> Mes pronostics du {lab}</h2><p>Pas de grand match analysé ce jour-là. Pour jouer quand même, prends mon <a href="cote-de-2.html">coupon gratuit du jour (côte de 2)</a>, ou regarde mes prochains matchs ci-dessous.</p>')
        nexth = f'<section><h2><span class="num">→</span> Mes prochains pronostics</h2>{_grid(nxt, lang)}</section>' if nxt else ""
        body = f"""<header class="hero"><div class="wrap">
<p class="eyebrow">📅 {lab} · <a href="pronostics.html" style="color:inherit">Tous mes pronostics</a></p>
<h1>Pronostic foot <span class="hl">{word}</span></h1>
<p class="sub">Les grands matchs du {lab}, avec mon pronostic et mon analyse pour chacun. Heures de Douala (heure de Paris en hiver).</p>
{nav_links_html("fr", slug)}
</div></header>
<main class="wrap">
<section id="matchs">{found}{share_html(f"{BASE}/{slug}.html", f"⚽ Les pronostics foot de Cousin Marc pour {word} ({lab}). Code promo FFN pour ton bonus.", "fr") if ms else ""}</section>
{combine_html()}
{cal_day_html(d, 'fr')}
{nexth}
<section><h2><span class="num">?</span> Comment je choisis mes pronostics</h2>
<p>Je ne publie pas 200 matchs par jour comme les robots de pronostics : je choisis seulement les grandes affiches que je connais (Ligue des champions, Premier League, Liga, Ligue 1, Serie A, sélections africaines), et j'écris une vraie analyse pour chacune. Après le match, j'ajoute le score final dans l'analyse.</p>
{_stats_html(MATCHS, "fr")}
<p style="margin-top:12px"><a href="{RESULTS_SLUG['fr']}">Voir tous mes résultats →</a></p>
<div class="note">Pour jouer ces pronostics, inscris-toi sur <a href="code-promo-1xbet.html">1xBet</a>, <a href="code-promo-melbet.html">Melbet</a> ou <a href="code-promo-paripesa.html">Paripesa</a> avec le code promo <b>FFN</b> : 300 % de bonus sur ton premier dépôt. Un pronostic n'est jamais sûr.</div>
</section>
</main>
{footer_html()}"""
        nav = nav_fr(en=f"{DAY_SLUGS['en'][offset]}.html")
    else:
        word = "today" if offset == 0 else "tomorrow"
        title = f"Football Predictions {word.capitalize()} ({_JOURS_L['en'][d.weekday()]} {_MOIS_EN[d.month-1]} {d.day}) | Cousin Marc"
        desc = (f"My football predictions for {word}, {lab}: {names}. Free analysis of every game, promo code FFN." if ms
                else f"Football predictions for {word}, {lab}: my free analysis of the big games, the free slip of the day and my next picks.")
        found = (f'<h2><span class="num">⚽</span> My predictions for {lab}</h2>{_grid(ms, lang)}' if ms else
                 f'<h2><span class="num">⚽</span> My predictions for {lab}</h2><p>No big game analysed on this day. You can still play my <a href="odds-of-2.html">free slip of the day (odds of 2)</a>, or check my next games below.</p>')
        nexth = f'<section><h2><span class="num">→</span> My next predictions</h2>{_grid(nxt, lang)}</section>' if nxt else ""
        body = f"""<header class="hero"><div class="wrap">
<p class="eyebrow">📅 {lab} · <a href="predictions.html" style="color:inherit">All my predictions</a></p>
<h1>Football predictions <span class="hl">{word}</span></h1>
<p class="sub">The big games of {lab}, with my pick and my analysis for each one. Times in Lagos and Douala (1 hour earlier in Accra, 2 hours later in Nairobi).</p>
{nav_links_html("en", slug)}
</div></header>
<main class="wrap">
<section id="matchs">{found}{share_html(f"{BASE}/{slug}.html", f"⚽ Cousin Marc's football predictions for {word} ({lab}). Promo code FFN for your bonus.", "en") if ms else ""}</section>
{cal_day_html(d, 'en')}
{nexth}
<section><h2><span class="num">?</span> How I choose my predictions</h2>
<p>I don't publish 200 games a day like prediction robots: I only pick the big games I know well (Champions League, Premier League, La Liga, Ligue 1, Serie A, African national teams) and I write a real analysis for each. After the game, I add the final score to the analysis.</p>
{_stats_html(MATCHS, "en")}
<p style="margin-top:12px"><a href="{RESULTS_SLUG['en']}">See all my results →</a></p>
<div class="note">To play these predictions, sign up on <a href="1xbet-promo-code.html">1xBet</a>, <a href="melbet-promo-code.html">Melbet</a> or <a href="paripesa-promo-code.html">Paripesa</a> with the promo code <b>FFN</b>: 300% bonus on your first deposit. No prediction is ever certain.</div>
</section>
</main>
{footer_html_en()}"""
        nav = nav_en(fr=f"{DAY_SLUGS['fr'][offset]}.html")
    return head(html.escape(title), html.escape(desc), f"{BASE}/{slug}.html", extra=_PG_CSS + _CAL_CSS + f'<script type="application/ld+json">{_itemlist(ms, lang, title)}</script>',
                nav=nav, lang=lang, alternates=alt) + body + "\n</body></html>"

def comp_page(comp, lang):
    fr_sl, en_sl, intro_fr, intro_en = COMP_PAGES[comp]
    if intro_fr is None: intro_fr, intro_en = _cal_intro(comp, "fr"), _cal_intro(comp, "en")
    _hascal = bool(cal_up(comp))
    slug = fr_sl if lang == "fr" else en_sl
    ms = _comp_ms(comp)
    now = datetime.datetime.now()
    up = sorted([m for m in ms if not m.get("resultat") and m["dt"] >= now - datetime.timedelta(hours=3)], key=lambda m: m["dt"])
    done = sorted([m for m in ms if m not in up and _RES_FR.get(m.get("resultat", "").lower(), (0, ""))[1] == "win"], key=lambda m: m["dt"], reverse=True)[:12]
    alt = (f"{BASE}/{fr_sl}.html", f"{BASE}/{en_sl}.html") + ((None, f"{BASE}/{COMP_AR_SLUG[comp]}.html") if comp_ar_ok(comp) else ())
    name = comp if lang == "fr" else COMP_L.get(comp, {}).get("en", comp)
    if lang == "fr":
        title = (f"Pronostic {comp} : calendrier et pronostics de tous les matchs | Cousin Marc" if _hascal else f"Pronostic {comp} : mes analyses et résultats | Cousin Marc")
        desc = (f"Pronostic {comp} : les {n_up(comp)} prochains matchs programmés avec mon pronostic pour chacun, score probable, classement et résultats. Code promo FFN pour ton bonus." if _hascal
                else f"Mes pronostics {comp} gratuits : analyse de chaque grand match, mon choix et le résultat. Code promo FFN pour ton bonus.")
        uph = f'<section><h2><span class="num">⚽</span> Prochains matchs de {comp}</h2>{_grid(up, lang)}</section>' if up else ""
        doneh = f'<section><h2><span class="num">✓</span> Mes derniers pronostics {comp} gagnés</h2>{_grid(done, lang)}</section>' if done else ""
        body = f"""<header class="hero"><div class="wrap">
<p class="eyebrow">🏆 {comp} · <a href="pronostics.html" style="color:inherit">Tous mes pronostics</a></p>
<h1>Pronostic <span class="hl">{comp}</span></h1>
<p class="sub">{intro_fr}</p>
{_stats_html(ms, "fr")}
{nav_links_html("fr", slug)}
</div></header>
<main class="wrap">
{uph}{cal_section(comp, lang)}{doneh}
{f'<section><h2><span class="num">+</span> Pronostics par équipe</h2>{_team_chips(sorted({x for m in ms for x in (m["equipe1"], m["equipe2"])}), "fr")}</section>' if _team_chips(sorted({x for m in ms for x in (m["equipe1"], m["equipe2"])}), "fr") else ""}
<div class="note">Pour jouer mes pronostics {comp}, inscris-toi avec le code promo <b>FFN</b> sur <a href="code-promo-1xbet.html">1xBet</a>, <a href="code-promo-melbet.html">Melbet</a> ou <a href="code-promo-paripesa.html">Paripesa</a>. Un pronostic n'est jamais sûr.</div>
</main>
{footer_html()}"""
        nav = nav_fr(en=f"{en_sl}.html")
    else:
        title = (f"{name} Predictions: Fixtures & Tips for Every Game | Cousin Marc" if _hascal else f"{name} Predictions: Analysis & Results | Cousin Marc")
        desc = (f"{name} predictions: the next {n_up(comp)} scheduled games with my pick for each, predicted score, standings and results. Promo code FFN for your bonus." if _hascal
                else f"Free {name} predictions: analysis of every big game, my pick and the result. Promo code FFN for your bonus.")
        uph = f'<section><h2><span class="num">⚽</span> Next {name} games</h2>{_grid(up, lang)}</section>' if up else ""
        doneh = f'<section><h2><span class="num">✓</span> My latest winning {name} predictions</h2>{_grid(done, lang)}</section>' if done else ""
        body = f"""<header class="hero"><div class="wrap">
<p class="eyebrow">🏆 {name} · <a href="predictions.html" style="color:inherit">All my predictions</a></p>
<h1><span class="hl">{name}</span> predictions</h1>
<p class="sub">{intro_en}</p>
{_stats_html(ms, "en")}
{nav_links_html("en", slug)}
</div></header>
<main class="wrap">
{uph}{cal_section(comp, lang)}{doneh}
{f'<section><h2><span class="num">+</span> Predictions by team</h2>{_team_chips(sorted({x for m in ms for x in (m["equipe1"], m["equipe2"])}), "en")}</section>' if _team_chips(sorted({x for m in ms for x in (m["equipe1"], m["equipe2"])}), "en") else ""}
<div class="note">To play my {name} predictions, sign up with the promo code <b>FFN</b> on <a href="1xbet-promo-code.html">1xBet</a>, <a href="melbet-promo-code.html">Melbet</a> or <a href="paripesa-promo-code.html">Paripesa</a>. No prediction is ever certain.</div>
</main>
{footer_html_en()}"""
        nav = nav_en(fr=f"{fr_sl}.html")
    return head(html.escape(title), html.escape(desc), f"{BASE}/{slug}.html", extra=_PG_CSS + _CAL_CSS + f'<script type="application/ld+json">{_itemlist(up + done, lang, title)}</script>',
                nav=nav, lang=lang, alternates=alt) + body + "\n</body></html>"


for _lang in ("fr", "en"):
    for _team in ALL_TEAMS:
        if team_page_ok(_team):
            _sl = _team_slugs(_team)[0 if _lang == "fr" else 1]
            open(os.path.join(OUT, _sl + ".html"), "w", encoding="utf-8").write(team_page(_team, _lang)); written.append(_sl + ".html"); NEW_PAGES.append(_sl + ".html"); TEAM_PAGES.add(_sl + ".html")
    for _mk in MARKET_PAGES:
        if len(_market_ms(_mk[0])) >= 3:
            _sl = _mk[1] if _lang == "fr" else _mk[2]
            open(os.path.join(OUT, _sl + ".html"), "w", encoding="utf-8").write(market_page(_mk, _lang)); written.append(_sl + ".html"); NEW_PAGES.append(_sl + ".html")

# ---------------------------------------------------------------- Pages arabes : aujourd'hui / demain / competition
DAY_SLUGS_AR = ("football-predictions-today-ar", "football-predictions-tomorrow-ar")
COMP_AR_SLUG = {c: v[1] + "-ar" for c, v in COMP_PAGES.items()}
COMP_AR_INTRO = {
 "Ligue des Champions": "دوري أبطال أوروبا هو المسابقة الأكثر متابعة ورهانًا في العالم العربي وإفريقيا: أفضل أندية أوروبا، ومباريات مساء الثلاثاء والأربعاء. هنا كل تحليلاتي لمرحلة الدوري، مع توقعي قبل المباراة والنتيجة بعدها.",
}
def _ar_ms(): return [m for m in MATCHS if m.get("slug_ar")]
def comp_ar_ok(comp): return comp in COMP_AR_INTRO and len([m for m in _ar_ms() if m.get("competition") == comp]) >= 3
def _day_lab_ar(d): return f"{_JOURS_L['ar'][d.weekday()]} {d.day} {_MOIS_AR[d.month-1]} {d.year}"

def nav_links_ar(current=""):
    items = [(DAY_SLUGS_AR[0], "📅 مباريات اليوم"), (DAY_SLUGS_AR[1], "➡️ مباريات الغد")]
    items += [(COMP_AR_SLUG[c], COMP_L.get(c, {}).get("ar", c)) for c in COMP_AR_INTRO if comp_ar_ok(c)]
    items.append(("pronostics-ar", "📊 كل التوقعات"))
    return '<div class="linkchips">' + "".join(f'<a href="{s}.html">{html.escape(l)}</a>' for s, l in items if s != current) + "</div>"

def _grid_ar(ms): return f'<div class="mgrid">{"".join(match_card_l(m, "ar") for m in ms)}</div>'

def day_page_ar(offset):
    d = (_DLA_NOW + datetime.timedelta(days=offset)).date()
    slug = DAY_SLUGS_AR[offset]
    ar = _ar_ms()
    ms = sorted([m for m in ar if m["dt"].date() == d and is_foot(m)], key=lambda m: m["dt"])
    nxt = sorted([m for m in ar if not m.get("resultat") and m["dt"].date() > d], key=lambda m: m["dt"])[:6]
    lab = _day_lab_ar(d)
    word = "اليوم" if offset == 0 else "الغد"
    names = "، ".join(f'{_team_l(m["equipe1"], "ar")} و{_team_l(m["equipe2"], "ar")}' for m in ms[:3])
    title = f"توقعات مباريات {word} ({_JOURS_L['ar'][d.weekday()]} {d.day} {_MOIS_AR[d.month-1]}) | كوزين مارك"
    desc = (f"توقعات مباريات {word}، {lab}: {names}. تحليل مجاني لكل مباراة من كوزين مارك (Cousin Marc) والرمز الترويجي FFN." if ms
            else f"توقعات مباريات {word}، {lab}: تحليلاتي المجانية لأكبر المباريات وتوقعاتي القادمة. كوزين مارك (Cousin Marc).")
    found = (f'<h2><span class="num">⚽</span> توقعاتي ليوم {lab}</h2>{_grid_ar(ms)}' if ms else
             f'<h2><span class="num">⚽</span> توقعاتي ليوم {lab}</h2><p>لا توجد مباراة كبيرة حللتها في هذا اليوم. يمكنك أخذ <a href="cote-2-ar.html">قسيمة اليوم المجانية</a>، أو مشاهدة مبارياتي القادمة في الأسفل.</p>')
    nexth = f'<section><h2><span class="num">←</span> توقعاتي القادمة</h2>{_grid_ar(nxt)}</section>' if nxt else ""
    body = f"""<header class="hero"><div class="wrap">
<p class="eyebrow">📅 {lab} · <a href="pronostics-ar.html" style="color:inherit">كل توقعاتي</a></p>
<h1>توقعات مباريات <span class="hl">{word}</span></h1>
<p class="sub">أكبر مباريات يوم {lab}، مع توقعي وتحليلي لكل مباراة. المواعيد بتوقيت الجزائر وتونس والمغرب (+1 ساعة في القاهرة، +2 في مكة).</p>
{_stats_html(MATCHS, "ar")}
{nav_links_ar(slug)}
</div></header>
<main class="wrap">
<section id="matchs">{found}</section>
{nexth}
<section><h2><span class="num">؟</span> كيف أختار توقعاتي</h2>
<p>لا أنشر 200 مباراة في اليوم مثل مواقع الروبوتات: أختار فقط المباريات الكبيرة التي أعرفها جيدًا (دوري أبطال أوروبا، الدوري الإنجليزي، الدوري الإسباني، المنتخبات الإفريقية)، وأكتب تحليلًا حقيقيًا لكل واحدة. بعد المباراة أضيف النتيجة النهائية إلى التحليل.</p>
<div class="note">للعب هذه التوقعات، سجّل في <a href="1xbet-promo-ar.html">1xBet</a> أو <a href="melbet-promo-ar.html">Melbet</a> أو <a href="paripesa-promo-ar.html">Paripesa</a> بالرمز الترويجي <b>FFN</b>. +18، التوقع ليس مضمونًا أبدًا.</div>
</section>
</main>
{footer_html_ar()}"""
    alt = (f"{BASE}/{DAY_SLUGS['fr'][offset]}.html", f"{BASE}/{DAY_SLUGS['en'][offset]}.html", None, f"{BASE}/{slug}.html")
    return head(html.escape(title), html.escape(desc), f"{BASE}/{slug}.html", extra=_PG_CSS + f'<script type="application/ld+json">{_itemlist(ms, "ar", title)}</script>',
                nav=nav_ar(fr=f"{DAY_SLUGS['fr'][offset]}.html", en=f"{DAY_SLUGS['en'][offset]}.html", es="pronosticos.html"), lang="ar", alternates=alt) + body + "\n</body></html>"

def comp_page_ar(comp):
    slug = COMP_AR_SLUG[comp]; fr_sl, en_sl = COMP_PAGES[comp][0], COMP_PAGES[comp][1]
    ms = [m for m in _ar_ms() if m.get("competition") == comp]
    now = datetime.datetime.now()
    up = sorted([m for m in ms if not m.get("resultat") and m["dt"] >= now - datetime.timedelta(hours=3)], key=lambda m: m["dt"])
    done = sorted([m for m in ms if m not in up and _RES_FR.get(m.get("resultat", "").lower(), (0, ""))[1] == "win"], key=lambda m: m["dt"], reverse=True)[:12]
    name = COMP_L.get(comp, {}).get("ar", comp)
    title = f"توقعات {name}: تحليلاتي ونتائجي | كوزين مارك"
    desc = f"توقعات {name} المجانية: تحليل كل مباراة كبيرة، اختياري، النتيجة المتوقعة ونسب الفوز. كوزين مارك (Cousin Marc)، الرمز الترويجي FFN."
    uph = f'<section><h2><span class="num">⚽</span> المباريات القادمة</h2>{_grid_ar(up)}</section>' if up else ""
    doneh = f'<section><h2><span class="num">✓</span> آخر توقعاتي الرابحة</h2>{_grid_ar(done)}</section>' if done else ""
    body = f"""<header class="hero"><div class="wrap">
<p class="eyebrow">🏆 {html.escape(name)} · <a href="pronostics-ar.html" style="color:inherit">كل توقعاتي</a></p>
<h1>توقعات <span class="hl">{html.escape(name)}</span></h1>
<p class="sub">{COMP_AR_INTRO[comp]}</p>
{_stats_html([m for m in MATCHS if m.get("competition") == comp], "ar")}
{nav_links_ar(slug)}
</div></header>
<main class="wrap">
{uph}{doneh}
<div class="note">للعب توقعاتي، سجّل بالرمز الترويجي <b>FFN</b> في <a href="1xbet-promo-ar.html">1xBet</a> أو <a href="melbet-promo-ar.html">Melbet</a> أو <a href="paripesa-promo-ar.html">Paripesa</a>. +18، التوقع ليس مضمونًا أبدًا.</div>
</main>
{footer_html_ar()}"""
    return head(html.escape(title), html.escape(desc), f"{BASE}/{slug}.html", extra=_PG_CSS + f'<script type="application/ld+json">{_itemlist(up + done, "ar", title)}</script>',
                nav=nav_ar(fr=f"{fr_sl}.html", en=f"{en_sl}.html", es="pronosticos.html"), lang="ar",
                alternates=(f"{BASE}/{fr_sl}.html", f"{BASE}/{en_sl}.html", None, f"{BASE}/{slug}.html")) + body + "\n</body></html>"

for _off in (0, 1):
    open(os.path.join(OUT, DAY_SLUGS_AR[_off] + ".html"), "w", encoding="utf-8").write(day_page_ar(_off)); written.append(DAY_SLUGS_AR[_off] + ".html"); NEW_PAGES.append(DAY_SLUGS_AR[_off] + ".html")
for _comp in COMP_AR_INTRO:
    if comp_ar_ok(_comp):
        open(os.path.join(OUT, COMP_AR_SLUG[_comp] + ".html"), "w", encoding="utf-8").write(comp_page_ar(_comp)); written.append(COMP_AR_SLUG[_comp] + ".html"); NEW_PAGES.append(COMP_AR_SLUG[_comp] + ".html")

for _lang in ("fr", "en"):
    for _off in (0, 1):
        _sl = DAY_SLUGS[_lang][_off]
        open(os.path.join(OUT, _sl + ".html"), "w", encoding="utf-8").write(day_page(_lang, _off)); written.append(_sl + ".html"); NEW_PAGES.append(_sl + ".html")
    for _comp in COMP_PAGES:
        if comp_page_ok(_comp):
            _sl = COMP_PAGES[_comp][0 if _lang == "fr" else 1]
            open(os.path.join(OUT, _sl + ".html"), "w", encoding="utf-8").write(comp_page(_comp, _lang)); written.append(_sl + ".html"); NEW_PAGES.append(_sl + ".html")
print(f"  {len(NEW_PAGES)} page(s) aujourd'hui/demain/competition")

# ============================================================
#  29/11/2026 : SCORE EXACT, HIER (archive par date), CONCOURS, VOTE « QUI VA GAGNER ? »,
#  bouton « Installer l'appli » et alertes OneSignal (site/app.js).
#  Le vote et le concours enregistrent les donnees avec les fonctions Netlify (netlify/functions/).
# ============================================================
_JEUX_CSS = """<style>
.stwrap{overflow-x:auto;margin-top:12px}.stbl{width:100%;border-collapse:collapse;font-size:13.5px}
.stbl th,.stbl td{padding:8px 5px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
.stbl th{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}
.stbl .sc{font-family:var(--display);font-weight:800;white-space:nowrap}.stbl a{color:inherit}
.hsum{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0}.hsum span{background:rgba(255,255,255,.05);border:1px solid var(--line);border-radius:12px;padding:8px 14px;font-weight:700}
details.hday{border:1px solid var(--line);border-radius:14px;padding:10px 14px;margin-top:10px;background:rgba(255,255,255,.03)}
details.hday summary{cursor:pointer;font-weight:700}
</style>"""

def _simple_page(lang, slug, alt_slugs, title, desc, h1, sub, inner, eyebrow):
    fr = lang == "fr"
    body = f"""<header class="hero"><div class="wrap">
<p class="eyebrow">{eyebrow} · <a href="{"pronostics" if fr else "predictions"}.html" style="color:inherit">{"Tous mes pronostics" if fr else "All my predictions"}</a></p>
<h1>{h1}</h1>
<p class="sub">{sub}</p>
{nav_links_html(lang, slug)}
</div></header>
<main class="wrap">
{inner}
</main>
{footer_html() if fr else footer_html_en()}"""
    nav = nav_fr(en=f"{alt_slugs[1]}.html") if fr else nav_en(fr=f"{alt_slugs[0]}.html")
    return head(html.escape(title), html.escape(desc), f"{BASE}/{slug}.html", extra=_PG_CSS + _JEUX_CSS,
                nav=nav, lang=lang, alternates=(f"{BASE}/{alt_slugs[0]}.html", f"{BASE}/{alt_slugs[1]}.html")) + body + "\n</body></html>"

# ---------------------------------------------------------------- Score exact
def score_page(lang):
    fr = lang == "fr"
    now = datetime.datetime.now()
    ms = [m for m in MATCHS if is_foot(m) and _fs_tuple(m.get("score"))]
    up = sorted([m for m in ms if not m.get("resultat") and m["dt"] >= now - datetime.timedelta(hours=3)], key=lambda m: m["dt"])
    past = sorted([m for m in ms if _final_sc(m)], key=lambda m: m["dt"], reverse=True)
    hits = [m for m in past if _fs_tuple(m["score"]) == _final_sc(m)]
    H = ("Date", "Match", "Prono", "Final", "") if fr else ("Date", "Game", "Pick", "Final", "")
    uprows = "".join(f'<tr><td>{_dshort(m["dt"], lang)} {m["dt"]:%H:%M}</td><td>{_mlink(m, lang)}</td><td class="sc">{html.escape(m["score"])}</td></tr>' for m in up)
    prows = "".join(f'<tr><td>{_dshort(m["dt"], lang)}</td><td>{_mlink(m, lang)}</td><td class="sc">{html.escape(m["score"])}</td>'
                    f'<td class="sc">{_final_sc(m)[0]}-{_final_sc(m)[1]}</td><td>{"✅" if m in hits else "❌"}</td></tr>' for m in past[:40])
    uph = (f'<section><h2><span class="num">⚽</span> {"Mes scores exacts pour les prochains matchs" if fr else "My correct score picks for the next games"}</h2>'
           f'<div class="stwrap"><table class="stbl"><thead><tr><th>{H[0]}</th><th>{H[1]}</th><th>{H[2]}</th></tr></thead><tbody>{uprows}</tbody></table></div></section>') if up else (
           f'<section><h2><span class="num">⚽</span> {"Prochains matchs" if fr else "Next games"}</h2><p>{"Pas encore de score exact pour les prochains matchs : je les ajoute avec chaque nouvelle analyse." if fr else "No correct score yet for the next games: I add them with every new analysis."}</p></section>')
    stat = (f'<div class="hsum"><span>🎯 {len(hits)} {"score(s) exact(s) trouvé(s)" if fr else "correct score(s) found"}</span><span>📋 {len(past)} {"matchs comptés" if fr else "games counted"}</span></div>') if past else ""
    ph = (f'<section><h2><span class="num">✓</span> {"Mon bilan score exact (tous les matchs, même ratés)" if fr else "My correct score record (every game, misses included)"}</h2>{stat}'
          f'<div class="stwrap"><table class="stbl"><thead><tr>{"".join(f"<th>{x}</th>" for x in H)}</tr></thead><tbody>{prows}</tbody></table></div>'
          f'<p class="muted" style="font-size:13px">{"Le score exact est le pari le plus difficile : même un bon pronostiqueur se trompe la plupart du temps. Joue-le avec une toute petite mise." if fr else "The correct score is the hardest bet: even a good tipster is wrong most of the time. Play it with a very small stake."}</p></section>') if past else ""
    note = ('<div class="note">Pour jouer un score exact, inscris-toi sur <a href="code-promo-1xbet.html">1xBet</a> ou <a href="code-promo-melbet.html">Melbet</a> avec le code promo <b>FFN</b>. Un pronostic n\'est jamais sûr.</div>' if fr else
            '<div class="note">To play a correct score, sign up on <a href="1xbet-promo-code.html">1xBet</a> or <a href="melbet-promo-code.html">Melbet</a> with promo code <b>FFN</b>. No prediction is ever certain.</div>')
    if fr:
        return _simple_page("fr", SCORE_SLUG["fr"], (SCORE_SLUG["fr"], SCORE_SLUG["en"]),
            "Pronostic score exact : mes scores du jour et mon bilan | Cousin Marc",
            "Mes pronostics score exact pour les grands matchs, et mon bilan complet : chaque score annoncé comparé au score final, même quand je me trompe. Code promo FFN.",
            'Pronostic <span class="hl">score exact</span>', "Pour chaque grand match que j'analyse, je donne aussi le score que j'imagine. Ici, tu les trouves tous, avec le vrai score après le match.",
            uph + ph + note, "🎯 Score exact")
    return _simple_page("en", SCORE_SLUG["en"], (SCORE_SLUG["fr"], SCORE_SLUG["en"]),
        "Correct Score Predictions Today & My Record | Cousin Marc",
        "My correct score predictions for the big games, and my full record: every predicted score compared with the final score, misses included. Promo code FFN.",
        '<span class="hl">Correct score</span> predictions', "For every big game I analyse, I also give the score I expect. Here they all are, with the real score after the game.",
        uph + ph + note, "🎯 Correct score")

# ---------------------------------------------------------------- Hier + archive des 7 derniers jours
def hier_page(lang):
    fr = lang == "fr"
    today = _DLA_NOW.date()
    def day_ms(d): return sorted([m for m in MATCHS if m["dt"].date() == d], key=lambda m: m["dt"])
    def summ(ms):
        w, l = _record(ms); p = len([m for m in ms if not m.get("resultat")])
        bits = [f'✅ {w} {"gagné(s)" if fr else "won"}', f'❌ {l} {"perdu(s)" if fr else "lost"}']
        if p: bits.append(f'⏳ {p} {"en attente" if fr else "pending"}')
        return bits
    y = today - datetime.timedelta(days=1)
    ms = day_ms(y)
    lab = _day_lab(y, lang)
    first = (f'<section><h2><span class="num">⏪</span> {"Mes pronostics du" if fr else "My predictions for"} {lab}</h2>'
             + (f'<div class="hsum">{"".join(f"<span>{b}</span>" for b in summ(ms))}</div>{_grid(ms, lang)}' if ms else
                f'<p>{"Pas de pronostic publié ce jour-là." if fr else "No prediction published that day."}</p>') + '</section>')
    arch = ""
    for i in range(2, 8):
        d = today - datetime.timedelta(days=i); dm = day_ms(d)
        if dm:
            arch += f'<details class="hday"><summary>{_day_lab(d, lang)} — {" · ".join(summ(dm))}</summary>{_grid(dm, lang)}</details>'
    arch = f'<section><h2><span class="num">📅</span> {"Les jours d’avant" if fr else "The days before"}</h2>{arch}</section>' if arch else ""
    more = (f'<p style="margin-top:14px"><a href="{RESULTS_SLUG["fr"]}" style="color:var(--gold);font-weight:700">Tous mes résultats →</a> · <a href="{DAY_SLUGS["fr"][0]}.html" style="color:var(--gold);font-weight:700">Les pronostics d\'aujourd\'hui →</a></p>' if fr else
            f'<p style="margin-top:14px"><a href="{DAY_SLUGS["en"][0]}.html" style="color:var(--gold);font-weight:700">Today\'s predictions →</a></p>')
    if fr:
        return _simple_page("fr", HIER_SLUG["fr"], (HIER_SLUG["fr"], HIER_SLUG["en"]),
            f"Pronostic foot d'hier ({y.day} {_MOIS_FR[y.month-1]}) : résultats | Cousin Marc",
            f"Mes pronostics d'hier, {lab}, avec le résultat de chacun (gagné ou perdu), et l'archive des 7 derniers jours. Rien n'est caché.",
            'Mes pronostics <span class="hl">d\'hier</span>', "Tous les pronostics publiés hier, gagnés comme perdus, puis ceux des jours d'avant. Mis à jour chaque matin.",
            first + arch + more, f"⏪ {lab}")
    return _simple_page("en", HIER_SLUG["en"], (HIER_SLUG["fr"], HIER_SLUG["en"]),
        f"Yesterday's Football Predictions ({_MOIS_EN[y.month-1]} {y.day}): Results | Cousin Marc",
        f"My predictions from yesterday, {lab}, with the result of each one (won or lost), plus the archive of the last 7 days. Nothing hidden.",
        'My predictions from <span class="hl">yesterday</span>', "Every prediction published yesterday, won or lost, then the days before. Updated every morning.",
        first + arch + more, f"⏪ {lab}")

# ---------------------------------------------------------------- Vote « Qui va gagner ? » (pages match)
def vote_html(m, lang, e1, e2):
    if not VOTE_ACTIF: return ""
    if m.get("resultat") or m["dt"] < datetime.datetime.now() - datetime.timedelta(hours=2): return ""
    T = {"fr": ("🗳️ Qui va gagner ?", "Vote, puis regarde ce que pensent les autres visiteurs.", "Nul"),
         "en": ("🗳️ Who will win?", "Vote, then see what other visitors think.", "Draw"),
         "ar": ("🗳️ من سيفوز؟", "صوّت، ثم شاهد رأي الزوار الآخرين.", "تعادل")}[lang]
    ko = int((m["dt"] - datetime.timedelta(hours=1) - datetime.datetime(1970, 1, 1)).total_seconds() * 1000)  # heure de Douala -> UTC
    opts = [("1", e1)] + ([("N", T[2])] if has_draw(m) else []) + [("2", e2)]
    btns = "".join(f'<button type="button" data-c="{c}"><span>{html.escape(n)}</span><i></i></button>' for c, n in opts)
    return f'<div class="vote" data-m="{m["slug"]}" data-ko="{ko}"><p class="vote-h">{T[0]}</p><p class="vote-sub">{T[1]}</p><div class="vote-btns">{btns}</div><p class="vote-n"></p></div>'

# ---------------------------------------------------------------- Concours de pronostics (gratuit, chaque semaine)
CQ_T = {
 "fr": {"title": "Concours de pronostics gratuit : gagne {lot} | Cousin Marc",
        "desc": "Concours de pronostics foot gratuit chaque semaine : donne le résultat (1, N ou 2) des matchs analysés par Cousin Marc, 1 point par bonne réponse. Le 1er gagne {lot}.",
        "h1": 'Concours de <span class="hl">pronostics</span>', "eyebrow": "🏆 Gratuit · chaque semaine",
        "sub": "Chaque semaine, devine le résultat des matchs que j'analyse : 1 (victoire à domicile), N (nul) ou 2 (victoire à l'extérieur). 1 point par bonne réponse. Le 1er du classement le dimanche soir gagne <b>{lot}</b>.",
        "me": "Ton pseudo", "pseudo": "Pseudo (3 à 20 lettres)", "pin": "Code secret (4 chiffres)", "go": "Jouer",
        "pinnote": "Choisis un code que tu retiens, jamais ton code bancaire ou Mobile Money. Il sert à reprendre ta partie sur un autre téléphone.",
        "hello": "Connecté :", "logout": "Changer de pseudo", "matches": "Les matchs de la semaine", "save": "Enregistrer mes pronostics",
        "saved": "✅ Pronostics enregistrés !", "nomatch": "Pas encore de match cette semaine : je publie mes analyses au fil des jours, reviens bientôt.",
        "closed": "Fermé", "board": "Classement de la semaine", "noboard": "Personne n'a encore de point cette semaine. Sois le premier !",
        "rank": "Rang", "pts": "Points", "played": "Joués", "prev": "Gagnant(s) de la semaine dernière", "draw": "Nul",
        "err_pin": "Code secret incorrect pour ce pseudo.", "err_pseudo": "Pseudo invalide : 3 à 20 lettres ou chiffres.", "err_pinfmt": "Le code secret doit faire 4 chiffres.",
        "err_lock": "Trop d'essais. Réessaie dans une heure.", "err": "Le concours ne répond pas. Réessaie dans un instant.", "login_first": "Entre d'abord ton pseudo et ton code secret.",
        "rules_h": "Le règlement", "week": "Semaine du",
        "rules": ["Gratuit : aucun achat, aucun dépôt, aucune inscription chez un bookmaker n'est demandé pour jouer.",
                  "Réservé aux 18 ans et plus. Un seul pseudo par personne.",
                  "Tu peux changer tes choix jusqu'au coup d'envoi de chaque match. Ensuite, le match est fermé.",
                  "1 point par bon résultat (1, N ou 2), d'après le score final à la fin du temps réglementaire.",
                  "Le classement s'arrête le dimanche à minuit (heure du Cameroun). En cas d'égalité à la 1re place, tous les ex æquo gagnent.",
                  "Le gagnant m'écrit sur Telegram avec son pseudo et son code secret, avant le mercredi suivant, pour recevoir {lot}.",
                  "Je peux retirer un pseudo insultant ou un joueur qui utilise plusieurs pseudos."]},
 "en": {"title": "Free Prediction Contest: win {lot} | Cousin Marc",
        "desc": "Free football prediction contest every week: pick the result (1, X or 2) of the games analysed by Cousin Marc, 1 point per right answer. The winner gets {lot}.",
        "h1": 'Prediction <span class="hl">contest</span>', "eyebrow": "🏆 Free · every week",
        "sub": "Every week, guess the result of the games I analyse: 1 (home win), X (draw) or 2 (away win). 1 point per right answer. The leader on Sunday night wins <b>{lot}</b>.",
        "me": "Your nickname", "pseudo": "Nickname (3 to 20 letters)", "pin": "Secret code (4 digits)", "go": "Play",
        "pinnote": "Pick a code you will remember, never your bank or Mobile Money PIN. It lets you continue on another phone.",
        "hello": "Logged in:", "logout": "Change nickname", "matches": "This week's games", "save": "Save my predictions",
        "saved": "✅ Predictions saved!", "nomatch": "No game yet this week: I publish my analyses day by day, come back soon.",
        "closed": "Closed", "board": "This week's leaderboard", "noboard": "Nobody has scored yet this week. Be the first!",
        "rank": "Rank", "pts": "Points", "played": "Played", "prev": "Last week's winner(s)", "draw": "Draw",
        "err_pin": "Wrong secret code for this nickname.", "err_pseudo": "Invalid nickname: 3 to 20 letters or digits.", "err_pinfmt": "The secret code must be 4 digits.",
        "err_lock": "Too many attempts. Try again in an hour.", "err": "The contest is not responding. Try again in a moment.", "login_first": "First enter your nickname and secret code.",
        "rules_h": "Rules", "week": "Week of",
        "rules": ["Free: no purchase, no deposit and no bookmaker account needed to play.",
                  "18+ only. One nickname per person.",
                  "You can change your picks until each game kicks off. Then the game is closed.",
                  "1 point per correct result (1, X or 2), based on the final score after normal time.",
                  "The leaderboard closes on Sunday at midnight (Cameroon time). If several players share 1st place, they all win.",
                  "The winner messages me on Telegram with their nickname and secret code, before the next Wednesday, to receive {lot}.",
                  "I may remove an offensive nickname or a player using several nicknames."]},
}

def concours_page(lang):
    fr = lang == "fr"
    T = {k: (v.replace("{lot}", CONCOURS_LOT[lang]) if isinstance(v, str) else [x.replace("{lot}", CONCOURS_LOT[lang]) for x in v]) for k, v in CQ_T[lang].items()}
    rules = "".join(f"<li>{x}</li>" for x in T["rules"])
    js_t = json.dumps({k: v for k, v in T.items() if k not in ("rules", "title", "desc", "h1", "sub")}, ensure_ascii=False)
    inner = f"""<section id="cq-login"><h2><span class="num">1</span> {T["me"]}</h2>
<div class="cq-box"><form id="cq-form" autocomplete="off"><input id="cq-p" maxlength="20" placeholder="{T["pseudo"]}" required><input id="cq-c" type="password" inputmode="numeric" pattern="[0-9]*" maxlength="4" placeholder="{T["pin"]}" required><button class="cta" type="submit">{T["go"]}</button></form>
<p class="muted" style="font-size:13px;margin:8px 0 0">{T["pinnote"]}</p><p id="cq-who" hidden></p><p id="cq-msg" class="cq-msg"></p></div></section>
<section><h2><span class="num">2</span> {T["matches"]}</h2><p id="cq-week" class="muted"></p><div id="cq-list"><p class="muted">…</p></div>
<div class="btnrow" style="justify-content:flex-start"><button id="cq-save" class="cta" type="button">{T["save"]}</button></div><p id="cq-msg2" class="cq-msg"></p></section>
<section><h2><span class="num">3</span> {T["board"]}</h2><div id="cq-board"><p class="muted">…</p></div><div id="cq-prev"></div></section>
<section><h2><span class="num">?</span> {T["rules_h"]}</h2><ul class="steps">{rules}</ul>
<p style="margin-top:12px"><a class="cta alt" href="{VIP_TG}" target="_blank" rel="nofollow">✈️ Telegram</a></p></section>
<script>(function(){{var T={js_t};
var $=function(i){{return document.getElementById(i)}};function ls(k,v){{try{{if(v===undefined)return localStorage.getItem(k);if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,v)}}catch(e){{return null}}}}
var me={{p:ls("cq_p")||"",c:ls("cq_c")||""}},picks={{}},M=[];
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return{{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]}})}}
function api(o){{return fetch("/api/concours",{{method:"POST",headers:{{"content-type":"application/json"}},body:JSON.stringify(o)}}).then(function(r){{return r.json()}})}}
function err(e){{return T["err_"+e]||T.err}}
function who(){{var w=$("cq-who");if(me.p&&me.ok){{w.hidden=false;w.innerHTML=T.hello+" <b>"+esc(me.p)+"</b> · <a href=\\"#\\" id=\\"cq-out\\">"+T.logout+"</a>";$("cq-form").hidden=true;$("cq-out").onclick=function(e){{e.preventDefault();me={{p:"",c:""}};ls("cq_p",null);ls("cq_c",null);picks={{}};$("cq-form").hidden=false;w.hidden=true;draw()}}}}}}
function draw(){{var L=$("cq-list");if(!M.length){{L.innerHTML="<p>"+T.nomatch+"</p>";return}}
L.innerHTML=M.map(function(m){{var lab=["1","N","2"].map(function(c){{var n=c==="1"?m.e1:c==="2"?m.e2:T.draw;var on=picks[m.slug]===c?" on":"";var ok=m.res&&picks[m.slug]===c&&m.res===c?" good":"";return "<button type=\\"button\\" data-s=\\""+m.slug+"\\" data-c=\\""+c+"\\" class=\\"cqb"+on+ok+"\\""+(m.open?"":" disabled")+">"+esc(n)+"</button>"}}).join("");
var st=m.open?"":(m.sc?" · "+esc(m.sc):" · "+T.closed);return "<div class=\\"cqm\\"><p class=\\"cqm-h\\">"+esc(m.d.slice(8,10)+"/"+m.d.slice(5,7))+" "+esc(m.h)+" · "+esc(m.comp||"")+st+"</p><div class=\\"cqm-b\\">"+lab+"</div></div>"}}).join("");
L.querySelectorAll(".cqb").forEach(function(b){{b.onclick=function(){{picks[b.getAttribute("data-s")]=b.getAttribute("data-c");draw()}}}})}}
function board(l,el,prev){{if(!l||!l.length){{el.innerHTML=prev?"":"<p>"+T.noboard+"</p>";return}}
el.innerHTML=(prev?"<h3>🥇 "+T.prev+"</h3>":"")+"<div class=\\"stwrap\\"><table class=\\"stbl\\"><thead><tr><th>"+T.rank+"</th><th>"+T.me+"</th><th>"+T.pts+"</th><th>"+T.played+"</th></tr></thead><tbody>"+l.map(function(x){{return "<tr"+(x.p===me.p?" class=\\"cq-mine\\"":"")+"><td>"+x.r+"</td><td>"+esc(x.p)+"</td><td><b>"+x.pts+"</b></td><td>"+x.n+"</td></tr>"}}).join("")+"</tbody></table></div>"}}
function load(){{fetch("/api/concours?t="+Math.floor(Date.now()/60000)).then(function(r){{return r.json()}}).then(function(d){{M=d.matches||[];$("cq-week").textContent=T.week+" "+d.week.split("-").reverse().join("/");draw();board(d.board,$("cq-board"));board(d.prev&&d.prev.top,$("cq-prev"),1)}}).catch(function(){{$("cq-list").innerHTML="<p>"+T.err+"</p>"}})}}
function login(p,c,silent){{return api({{a:"login",pseudo:p,pin:c}}).then(function(r){{if(r.error){{if(!silent)$("cq-msg").textContent=err(r.error);return}}me={{p:r.pseudo,c:c,ok:1}};ls("cq_p",r.pseudo);ls("cq_c",c);picks=r.picks||{{}};$("cq-msg").textContent="";who();draw()}}).catch(function(){{$("cq-msg").textContent=T.err}})}}
$("cq-form").onsubmit=function(e){{e.preventDefault();var p=$("cq-p").value.trim(),c=$("cq-c").value.trim();if(!/^[0-9]{{4}}$/.test(c)){{$("cq-msg").textContent=T.err_pinfmt;return}}login(p,c)}};
$("cq-save").onclick=function(){{if(!me.ok){{$("cq-msg2").textContent=T.login_first;$("cq-login").scrollIntoView();return}}api({{a:"save",pseudo:me.p,pin:me.c,picks:picks}}).then(function(r){{$("cq-msg2").textContent=r.error?err(r.error):T.saved;if(r.picks){{picks=r.picks;draw()}}}}).catch(function(){{$("cq-msg2").textContent=T.err}})}};
load();if(me.p&&me.c)login(me.p,me.c,1);}})();</script>"""
    css = """<style>.cq-box{background:rgba(255,255,255,.04);border:1px solid var(--line);border-radius:16px;padding:14px}
#cq-form{display:flex;flex-wrap:wrap;gap:8px}#cq-form[hidden]{display:none}#cq-form input{flex:1 1 160px;font:inherit;padding:11px 12px;border:1px solid var(--line);border-radius:12px;background:rgba(255,255,255,.06);color:var(--ink)}
#cq-form .cta{margin:0}.cq-msg{font-weight:700;margin:8px 0 0;min-height:1em}
.cqm{border-bottom:1px solid var(--line);padding:10px 0}.cqm-h{margin:0 0 6px;font-size:13px;color:var(--muted)}
.cqm-b{display:grid;grid-template-columns:1fr auto 1fr;gap:6px}.cqb{font:inherit;font-weight:700;font-size:14px;padding:10px 8px;border-radius:12px;border:1px solid var(--line);background:rgba(255,255,255,.05);color:var(--ink);cursor:pointer}
.cqb.on{background:var(--gold);border-color:var(--gold);color:#1a1205}.cqb.good{outline:3px solid #22a06b}.cqb:disabled{cursor:default;opacity:.65}.cqb.on:disabled{opacity:1}
.cq-mine td{background:rgba(245,179,1,.15)}</style>"""
    if fr:
        return _simple_page("fr", CONCOURS_SLUG["fr"], (CONCOURS_SLUG["fr"], CONCOURS_SLUG["en"]), T["title"], T["desc"], T["h1"], T["sub"], css + inner, T["eyebrow"])
    return _simple_page("en", CONCOURS_SLUG["en"], (CONCOURS_SLUG["fr"], CONCOURS_SLUG["en"]), T["title"], T["desc"], T["h1"], T["sub"], css + inner, T["eyebrow"])

for _lang in ("fr", "en"):
    for _sl, _fn in ((SCORE_SLUG[_lang], score_page), (HIER_SLUG[_lang], hier_page), (CONCOURS_SLUG[_lang], concours_page)):
        if _fn is concours_page and not CONCOURS_ACTIF: continue
        open(os.path.join(OUT, _sl + ".html"), "w", encoding="utf-8").write(_fn(_lang)); written.append(_sl + ".html"); NEW_PAGES.append(_sl + ".html")

# ---------------------------------------------------------------- Page « Matchs en direct » v2 (style appli de scores : /api/direct + /api/match)
_DIR_COMP = {  # code ESPN -> (nom FR, nom EN) ; ordre = ordre d'affichage
 "soccer/uefa.champions": ("Ligue des Champions", "Champions League"), "soccer/eng.1": ("Premier League", "Premier League"),
 "soccer/esp.1": ("Liga", "LaLiga"), "soccer/fra.1": ("Ligue 1", "Ligue 1"), "soccer/ita.1": ("Serie A", "Serie A"), "soccer/ger.1": ("Bundesliga", "Bundesliga"),
 "soccer/caf.nations": ("Coupe d'Afrique des Nations", "Africa Cup of Nations"), "soccer/caf.nations_qual": ("Éliminatoires CAN 2027", "AFCON 2027 qualifiers"),
 "soccer/fifa.world": ("Coupe du monde", "World Cup"), "soccer/fifa.worldq.caf": ("Qualifs Mondial (Afrique)", "World Cup qualifiers (Africa)"),
 "soccer/fifa.worldq.uefa": ("Qualifs Mondial (Europe)", "World Cup qualifiers (Europe)"), "soccer/uefa.nations": ("Ligue des nations UEFA", "UEFA Nations League"),
 "soccer/uefa.europa": ("Ligue Europa", "Europa League"), "soccer/uefa.europa.conf": ("Ligue Conférence", "Conference League"),
 "soccer/caf.champions": ("Ligue des champions CAF", "CAF Champions League"), "soccer/caf.confed": ("Coupe de la Confédération CAF", "CAF Confederation Cup"),
 "soccer/por.1": ("Liga Portugal", "Liga Portugal"), "soccer/ned.1": ("Eredivisie", "Eredivisie"), "soccer/tur.1": ("Süper Lig", "Süper Lig"),
 "soccer/bel.1": ("Pro League", "Pro League"), "soccer/sco.1": ("Scottish Premiership", "Scottish Premiership"), "soccer/ksa.1": ("Saudi Pro League", "Saudi Pro League"),
 "soccer/eng.2": ("Championship", "Championship"), "soccer/esp.2": ("Liga 2", "LaLiga 2"), "soccer/fra.2": ("Ligue 2", "Ligue 2"), "soccer/ita.2": ("Serie B", "Serie B"),
 "soccer/ger.2": ("2. Bundesliga", "2. Bundesliga"), "soccer/ned.2": ("Eerste Divisie", "Eerste Divisie"), "soccer/usa.1": ("MLS", "MLS"),
 "soccer/fifa.friendly": ("Matchs amicaux", "Friendlies"), "basketball/nba": ("NBA", "NBA"), "basketball/wnba": ("WNBA", "WNBA"),
 "hockey/nhl": ("NHL", "NHL"), "tennis/atp": ("ATP", "ATP"), "tennis/wta": ("WTA", "WTA")}
_DIR_T = {
 "fr": {"title": "Matchs en direct : scores foot, NBA, NHL et tennis en temps réel | Cousin Marc",
        "desc": "Tous les matchs du jour en direct : Ligue des Champions, Premier League, Liga, Ligue 1, CAN, NBA, NHL, tennis. Score en temps réel, buteurs, cartons, statistiques, compositions et alerte à chaque but.",
        "h1": 'Matchs <span class="hl">en direct</span>', "eyebrow": "🔴 Scores en temps réel · foot · basket · hockey · tennis",
        "js": {"y": "Hier", "t": "Aujourd'hui", "m": "Demain", "all": "Tous", "foot": "Football", "basket": "Basket", "hockey": "Hockey", "tennis": "Tennis",
               "fall": "Tous", "flive": "En direct", "fmine": "Mes pronos", "fend": "Terminés", "fup": "À venir",
               "ft": "Terminé", "ht": "Mi-temps", "goal": "BUT !", "prono": "Mon prono", "none": "Aucun match pour ce choix.", "load": "Chargement des matchs…",
               "err": "Impossible de charger les scores, nouvel essai dans 30 s.", "on": "Alertes but activées", "off": "Activer les alertes but",
               "upd": "Mis à jour à", "csc": "csc", "pen": "pén.", "search": "Rechercher une équipe…", "featured": "À la une", "matches": "matchs",
               "sum": "Résumé", "stats": "Stats", "line": "Compos", "loading": "Chargement…", "nodata": "Pas encore de détails pour ce match.",
               "subs": "Remplaçants", "bet": "Jouer ce match sur 1xBet", "betsub": "avec le code promo FFN", "tg": "Mes pronos gratuits sur Telegram", "tgsub": "Rejoindre le canal",
               "ko": "Coup d'envoi", "half": "Mi-temps", "end": "Fin du match", "sub": "Changement", "yc": "Carton jaune", "rc": "Carton rouge", "og": "But contre son camp", "pk": "Penalty",
               "q": "Q", "tot": "Total", "lead": "Meilleurs joueurs", "LD": {"Points": "Points", "Assists": "Passes déc.", "Rebounds": "Rebonds", "Goals": "Buts", "Assists ": "Passes", "Total Shots": "Tirs", "Accurate Passes": "Passes réussies", "Saves": "Arrêts"}, "venue": "Stade", "live": "EN DIRECT", "read": "Lire l'analyse",
               "S": {"possessionPct": "Possession", "totalShots": "Tirs", "shotsOnTarget": "Tirs cadrés", "wonCorners": "Corners", "foulsCommitted": "Fautes",
                     "offsides": "Hors-jeu", "yellowCards": "Cartons jaunes", "redCards": "Cartons rouges", "saves": "Arrêts", "accuratePasses": "Passes réussies",
                     "fieldGoalPct": "Réussite aux tirs %", "threePointFieldGoalPct": "Réussite à 3 pts %", "freeThrowPct": "Lancers francs %", "totalRebounds": "Rebonds",
                     "assists": "Passes décisives", "turnovers": "Balles perdues", "steals": "Interceptions", "blocks": "Contres",
                     "shotsTotal": "Tirs", "powerPlayGoals": "Buts en supériorité", "hits": "Mises en échec", "faceoffPercent": "Mises au jeu %", "blockedShots": "Tirs bloqués", "takeaways": "Récupérations"}},
        "note": "Scores mis à jour automatiquement (source : ESPN), parfois une minute après la télé. Heures affichées à l'heure de ton téléphone."},
 "en": {"title": "Live Scores: Football, NBA, NHL and Tennis in Real Time | Cousin Marc",
        "desc": "Every match of the day live: Champions League, Premier League, LaLiga, AFCON, NBA, NHL, tennis. Real-time scores, scorers, cards, stats, line-ups and an alert on every goal.",
        "h1": 'Live <span class="hl">scores</span>', "eyebrow": "🔴 Real-time scores · football · basketball · hockey · tennis",
        "js": {"y": "Yesterday", "t": "Today", "m": "Tomorrow", "all": "All", "foot": "Football", "basket": "Basketball", "hockey": "Hockey", "tennis": "Tennis",
               "fall": "All", "flive": "Live", "fmine": "My picks", "fend": "Finished", "fup": "Upcoming",
               "ft": "Full time", "ht": "Half time", "goal": "GOAL!", "prono": "My pick", "none": "No match for this choice.", "load": "Loading matches…",
               "err": "Could not load scores, retrying in 30 s.", "on": "Goal alerts on", "off": "Turn on goal alerts",
               "upd": "Updated at", "csc": "o.g.", "pen": "pen.", "search": "Search a team…", "featured": "Featured", "matches": "matches",
               "sum": "Summary", "stats": "Stats", "line": "Line-ups", "loading": "Loading…", "nodata": "No details yet for this match.",
               "subs": "Substitutes", "bet": "Bet on this match at 1xBet", "betsub": "with promo code FFN", "tg": "My free picks on Telegram", "tgsub": "Join the channel",
               "ko": "Kick-off", "half": "Half time", "end": "Full time", "sub": "Substitution", "yc": "Yellow card", "rc": "Red card", "og": "Own goal", "pk": "Penalty",
               "q": "Q", "tot": "Total", "lead": "Top players", "LD": {}, "venue": "Venue", "live": "LIVE", "read": "Read the analysis",
               "S": {"possessionPct": "Possession", "totalShots": "Shots", "shotsOnTarget": "Shots on target", "wonCorners": "Corners", "foulsCommitted": "Fouls",
                     "offsides": "Offsides", "yellowCards": "Yellow cards", "redCards": "Red cards", "saves": "Saves", "accuratePasses": "Accurate passes",
                     "fieldGoalPct": "Field goal %", "threePointFieldGoalPct": "3-point %", "freeThrowPct": "Free throw %", "totalRebounds": "Rebounds",
                     "assists": "Assists", "turnovers": "Turnovers", "steals": "Steals", "blocks": "Blocks",
                     "shotsTotal": "Shots", "powerPlayGoals": "Power-play goals", "hits": "Hits", "faceoffPercent": "Faceoff %", "blockedShots": "Blocked shots", "takeaways": "Takeaways"}},
        "note": "Scores update automatically (source: ESPN), sometimes a minute behind TV. Times shown in your phone's time zone."},
}
_DIR_CSS = """<style>
.lsh{padding-bottom:22px!important}.lsh h1{margin-bottom:6px}.lsh .eyebrow{margin-bottom:8px}
.ls{max-width:880px;margin:0 auto;padding:0 12px 40px}
.ls-top{position:sticky;top:64px;z-index:20;background:var(--bg1,#070d1a);padding:12px 0 10px;border-bottom:1px solid var(--bd)}
.ls-sp{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding-bottom:2px}.ls-sp::-webkit-scrollbar{display:none}
.ls-sp button{flex:none;display:flex;align-items:center;gap:7px;padding:9px 14px;border-radius:12px;border:1px solid var(--bd);background:var(--bg2);color:var(--muted);font:700 14px var(--sans);cursor:pointer}
.ls-sp button.on{background:var(--tx);color:var(--bg1,#070d1a);border-color:var(--tx)}.ls-sp button i{font-style:normal;font-size:12px;opacity:.7;font-variant-numeric:tabular-nums}
.ls-day{display:flex;align-items:center;justify-content:space-between;gap:6px;margin:10px 0 8px;background:var(--bg2);border:1px solid var(--bd);border-radius:12px;padding:4px}
.ls-day button{flex:1;padding:9px 6px;border-radius:9px;border:0;background:none;color:var(--muted);font:700 13px var(--sans);cursor:pointer}.ls-day button.on{background:var(--brand);color:var(--brand-ink)}
.ls-day button small{display:block;font-weight:600;font-size:11px;opacity:.8;margin-top:2px}
.ls-row2{display:flex;gap:6px;align-items:center;overflow-x:auto;scrollbar-width:none}.ls-row2::-webkit-scrollbar{display:none}
.ls-f{flex:none;padding:7px 12px;border-radius:999px;border:1px solid var(--bd);background:none;color:var(--tx);font:700 13px var(--sans);cursor:pointer}
.ls-f.on{background:var(--brand);border-color:var(--brand);color:var(--brand-ink)}.ls-f b{margin-left:5px;padding:1px 6px;border-radius:9px;background:#ef4444;color:#fff;font-size:11px}.ls-f b:empty{display:none}
.ls-bell{flex:none;margin-left:auto;width:38px;height:38px;border-radius:50%;border:1px solid var(--bd);background:var(--bg2);color:var(--muted);font-size:17px;cursor:pointer}.ls-bell.on{color:#22c55e;border-color:#22c55e;background:rgba(34,197,94,.12)}
.ls-q{width:100%;margin-top:8px;padding:10px 12px;border-radius:10px;border:1px solid var(--bd);background:var(--bg2);color:var(--tx);font:600 14px var(--sans)}
.ls-feat{margin:16px 0 4px}.ls-h{font:800 13px var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:0 2px 8px}
.ls-car{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:6px;scrollbar-width:thin}
.ls-fc{flex:none;width:236px;scroll-snap-align:start;border:1px solid var(--bd);border-radius:16px;padding:12px;background:linear-gradient(160deg,var(--bg2),rgba(249,115,22,.08));cursor:pointer;text-align:left;color:var(--tx);font-family:var(--sans)}
.ls-fc.in{border-color:rgba(239,68,68,.6);background:linear-gradient(160deg,var(--bg2),rgba(239,68,68,.12))}
.ls-fc .lg{font:700 11px var(--sans);color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ls-fc .tm{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:6px;margin:10px 0 8px;text-align:center}
.ls-fc .tm img{width:42px;height:42px;object-fit:contain;display:block;margin:0 auto 6px;background:#fff;border-radius:50%;padding:4px}
.ls-fc .tm span{display:block;font:700 12px/1.2 var(--sans);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ls-fc .sc{font:800 24px var(--display);font-variant-numeric:tabular-nums;white-space:nowrap}.ls-fc.pre .sc{font-size:15px;color:var(--muted)}
.ls-fc .st{text-align:center;font:800 12px var(--sans);color:var(--muted)}.ls-fc.in .st{color:#ef4444}
.ls-fc .pk{margin-top:8px;padding:6px 8px;border-radius:8px;background:rgba(249,115,22,.14);color:var(--brand);font:700 12px var(--sans);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ls-g{margin-top:14px;border:1px solid var(--bd);border-radius:16px;overflow:hidden;background:var(--bg2)}
.ls-gh{display:flex;align-items:center;gap:10px;padding:10px 12px;background:rgba(255,255,255,.03);border-bottom:1px solid var(--bd)}
.ls-gh img{width:26px;height:26px;padding:3px;border-radius:7px;background:#fff;object-fit:contain}.ls-gh b{font:800 14px var(--sans);color:var(--tx);flex:1}
.ls-gh span{font:700 12px var(--sans);color:var(--muted)}.ls-gh em{font-style:normal;padding:2px 7px;border-radius:9px;background:#ef4444;color:#fff;font:800 11px var(--sans)}
.ls-m{display:grid;grid-template-columns:54px 1fr auto 18px;align-items:center;gap:0 10px;width:100%;padding:9px 12px;border:0;border-top:1px solid var(--bd);background:none;cursor:pointer;text-align:left;color:var(--tx);font-family:var(--sans);transition:background .4s}
.ls-g .ls-m:first-of-type{border-top:0}.ls-m:hover{background:rgba(255,255,255,.04)}
.ls-st{text-align:center;font:700 12px/1.25 var(--sans);color:var(--muted)}.ls-m.in .ls-st{color:#ef4444;font-weight:800}
.ls-st .bar{display:block;height:3px;margin:5px 4px 0;border-radius:2px;background:rgba(239,68,68,.2);overflow:hidden}.ls-st .bar i{display:block;height:100%;background:#ef4444}
.ls-tt{min-width:0}.ls-t{display:flex;align-items:center;gap:8px;min-width:0;height:24px;font:600 14px var(--sans);color:var(--muted)}
.ls-t.w,.ls-m.in .ls-t,.ls-m.pre .ls-t{color:var(--tx)}.ls-t.w{font-weight:800}
.ls-t img{width:20px;height:20px;flex:none;object-fit:contain;background:#fff;border-radius:50%;padding:1px}.ls-t .nm{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ls-t .rc{flex:none;width:8px;height:11px;border-radius:2px;background:#ef4444}
.ls-s{display:flex;gap:10px;text-align:right}.ls-s div{display:flex;flex-direction:column}.ls-s span{height:24px;line-height:24px;font:800 15px var(--sans);font-variant-numeric:tabular-nums;color:var(--tx);min-width:16px}
.ls-s .set span{font-weight:600;color:var(--muted);font-size:13px}.ls-m.in .ls-s .tot span{color:#ef4444}.ls-m.pre .ls-s{display:none}
.ls-chev{color:var(--muted);font-size:18px;line-height:1}
.ls-tag{grid-column:2/4;justify-self:start;margin-top:4px;padding:2px 8px;border-radius:6px;background:rgba(249,115,22,.14);color:var(--brand);font:800 11px var(--sans)}
.ls-m.goal{background:rgba(34,197,94,.18)}.ls-m.goal .ls-s .tot span{color:#22c55e}
.ls-cta{display:flex;align-items:center;gap:12px;margin-top:14px;padding:14px;border-radius:16px;background:linear-gradient(135deg,#0e2a47,#123a63);border:1px solid #1d4f80;color:#fff;text-decoration:none}
.ls-cta b{display:block;font:800 15px var(--sans)}.ls-cta span{font:600 12px var(--sans);opacity:.8}.ls-cta i{margin-left:auto;font-style:normal;padding:8px 12px;border-radius:9px;background:#27a7e7;font:800 13px var(--sans)}
.ls-info{font:600 12px var(--sans);color:var(--muted);margin:12px 2px 0}.ls-empty{padding:28px 10px;text-align:center;color:var(--muted);font:600 14px var(--sans)}
.ls-sk{height:60px;margin-top:8px;border-radius:12px;background:linear-gradient(90deg,var(--bg2),rgba(255,255,255,.06),var(--bg2));background-size:200% 100%;animation:lssk 1.2s infinite}
@keyframes lssk{to{background-position:-200% 0}}
#ls-toast{position:fixed;left:50%;top:76px;transform:translateX(-50%);z-index:120;max-width:92vw;padding:12px 18px;border-radius:14px;background:#22c55e;color:#04210f;font:800 15px var(--sans);box-shadow:0 10px 30px rgba(0,0,0,.45)}
.ls-ov{position:fixed;inset:0;z-index:100;background:rgba(0,0,0,.6);display:flex;align-items:flex-end;justify-content:center}
.ls-sh{width:100%;max-width:600px;max-height:92vh;overflow-y:auto;background:var(--bg1,#070d1a);border:1px solid var(--bd);border-radius:20px 20px 0 0;padding:0 0 24px;animation:lsup .25s ease-out}
@media (min-width:760px){.ls-ov{align-items:center}.ls-sh{border-radius:20px;max-height:86vh}}
@keyframes lsup{from{transform:translateY(40px);opacity:0}}
.ls-shh{position:sticky;top:0;z-index:2;display:flex;align-items:center;gap:8px;padding:12px 14px;background:var(--bg1,#070d1a);border-bottom:1px solid var(--bd);font:700 13px var(--sans);color:var(--muted)}
.ls-shh img{width:22px;height:22px;padding:2px;border-radius:6px;background:#fff}.ls-shh span{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ls-x{width:34px;height:34px;border-radius:50%;border:0;background:var(--bg2);color:var(--tx);font-size:20px;cursor:pointer}
.ls-sb{display:grid;grid-template-columns:1fr auto 1fr;align-items:start;gap:8px;padding:20px 14px 14px;text-align:center}
.ls-sb img{width:68px;height:68px;object-fit:contain;background:#fff;border-radius:50%;padding:8px;display:block;margin:0 auto 8px;box-shadow:0 4px 14px rgba(0,0,0,.35)}
.ls-sb b{display:block;font:800 15px/1.2 var(--sans);color:var(--tx)}.ls-sb small{display:block;margin-top:3px;font:600 11px var(--sans);color:var(--muted)}
.ls-big{padding-top:18px}.ls-big .n{font:800 38px/1 var(--display);color:var(--tx);font-variant-numeric:tabular-nums;white-space:nowrap}
.ls-big .c{margin-top:8px;font:800 12px var(--sans);color:var(--muted)}.ls-big.in .c{color:#ef4444}.ls-big.in .c:before{content:"";display:inline-block;width:7px;height:7px;margin-right:5px;border-radius:50%;background:#ef4444;animation:cmlive 1.2s infinite}
.ls-scr{display:flex;justify-content:space-between;gap:10px;padding:0 14px 12px;font:600 12px/1.6 var(--sans);color:var(--muted)}.ls-scr div:last-child{text-align:right}
.ls-pk2{display:flex;align-items:center;gap:10px;margin:0 14px 12px;padding:12px;border-radius:12px;background:rgba(249,115,22,.12);border:1px solid rgba(249,115,22,.35);color:var(--tx);text-decoration:none;font:700 14px var(--sans)}
.ls-pk2 b{color:var(--brand)}.ls-pk2 span{margin-left:auto;font-size:12px;color:var(--brand);white-space:nowrap}
.ls-tabs{display:flex;gap:4px;margin:0 14px;padding:4px;border-radius:12px;background:var(--bg2)}.ls-tabs button{flex:1;padding:9px;border:0;border-radius:9px;background:none;color:var(--muted);font:800 13px var(--sans);cursor:pointer}.ls-tabs button.on{background:var(--tx);color:var(--bg1,#070d1a)}
.ls-pane{padding:14px}
.ls-tl{position:relative}.ls-tl:before{content:"";position:absolute;left:50%;top:0;bottom:0;width:2px;margin-left:-1px;background:var(--bd)}
.ls-e{position:relative;display:grid;grid-template-columns:1fr 46px 1fr;align-items:center;margin:6px 0;font:600 13px/1.3 var(--sans);color:var(--tx)}
.ls-e .mn{justify-self:center;z-index:1;padding:3px 7px;border-radius:8px;background:var(--bg2);border:1px solid var(--bd);font:800 11px var(--sans);color:var(--muted)}
.ls-e .l{text-align:right;padding-right:6px}.ls-e .r{padding-left:6px}.ls-e small{display:block;color:var(--muted);font-weight:600;font-size:11px}
.ls-e.sep{grid-template-columns:1fr}.ls-e.sep div{justify-self:center;z-index:1;padding:4px 12px;border-radius:999px;background:var(--bg2);border:1px solid var(--bd);font:800 11px var(--sans);color:var(--muted);text-transform:uppercase;letter-spacing:.05em}
.ls-e.g{font-weight:800}.ls-e .ic{font-size:14px}
.ls-sr{margin:12px 0}.ls-sr p{display:flex;justify-content:space-between;margin:0 0 6px;font:700 13px var(--sans);color:var(--tx)}.ls-sr p span{color:var(--muted);font-weight:600}
.ls-sr .b{display:flex;gap:4px;height:7px}.ls-sr .b i{display:block;border-radius:4px;background:var(--bd)}.ls-sr .b i.h{background:var(--brand)}.ls-sr .b i.a{background:#3b82f6}
.ls-sr .b .w{flex:1;display:flex}.ls-sr .b .w.l{justify-content:flex-end}
.ls-lu{display:grid;grid-template-columns:1fr 1fr;gap:12px}.ls-lu h4{margin:0 0 8px;font:800 13px var(--sans);color:var(--tx)}.ls-lu h4 small{color:var(--muted);font-weight:700}
.ls-lu p{margin:0;padding:5px 0;border-bottom:1px solid var(--bd);font:600 13px var(--sans);color:var(--tx);display:flex;gap:8px}.ls-lu p i{font-style:normal;min-width:20px;color:var(--muted);font-variant-numeric:tabular-nums}
.ls-lu .sb p{color:var(--muted)}
.ls-qt{width:100%;border-collapse:collapse;font:700 13px var(--sans);color:var(--tx);margin-bottom:14px}.ls-qt th,.ls-qt td{padding:8px 4px;text-align:center;border-bottom:1px solid var(--bd)}.ls-qt th{color:var(--muted);font-size:11px}.ls-qt td:first-child,.ls-qt th:first-child{text-align:left}
.ls-ld p{display:flex;justify-content:space-between;margin:0;padding:7px 0;border-bottom:1px solid var(--bd);font:600 13px var(--sans);color:var(--tx)}.ls-ld p span{color:var(--muted)}
.ls-bt{display:flex;flex-direction:column;gap:8px;padding:0 14px}.ls-bt a{display:flex;align-items:center;justify-content:space-between;padding:13px 14px;border-radius:12px;text-decoration:none;font:800 14px var(--sans)}
.ls-bt a small{font-weight:600;font-size:12px;opacity:.8}.ls-bt .o{background:var(--brand);color:var(--brand-ink)}.ls-bt .t{background:#1A74A8;color:#fff}
.ls-bt a small,.ls-day button.on small,.ls-bt a span{color:inherit!important}.ls-bt a small{opacity:.85}
@media (max-width:420px){.ls-fc{width:208px}.ls-sb img{width:56px;height:56px}.ls-big .n{font-size:32px}}
</style>"""
_DIR_JS = r"""<script>(function(){
var T=__T__,LG=__LG__,MINE=__MINE__,ORD=Object.keys(LG),SPORT={soccer:"foot",basketball:"basket",hockey:"hockey",tennis:"tennis"};
var $=function(i){return document.getElementById(i)},box=$("ls-list"),feat=$("ls-feat"),day=0,flt="all",sp="all",q="",prev={},timer=null,first=true,ALL=[],LGM={},open=null;
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
var alerts=ls("cm_dx_al")==="1";
function ymd(d){return d.toISOString().slice(0,10).replace(/-/g,"")}
function sm(u,s){var m=/^https:\/\/a\.espncdn\.com(\/i\/.+\.png)$/.exec(u||"");return m?"https://a.espncdn.com/combiner/i?img="+m[1]+"&h="+(s||48)+"&w="+(s||48):u}
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function img(src,s){var i=el("img");i.src=sm(src,s);i.alt="";i.loading="lazy";i.decoding="async";i.width=s;i.height=s;i.onerror=function(){i.style.visibility="hidden"};return i}
function lgName(l){return (LG[l]&&LG[l][0])||(LGM[l]&&LGM[l].n)||l}
function lgLogo(l){return (LGM[l]&&LGM[l].g)||(LG[l]&&LG[l][1])||""}
function hm(k){return new Date(k).toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"})}
function stTxt(m){if(m.s==="pre")return hm(m.k);if(m.s==="post")return T.ft;if(/^(HT|Halftime)$/i.test(m.c))return T.ht;return m.c}
function minute(m){var x=/^(\d+)'/.exec(m.c||"");return x?Math.min(+x[1],90):(/^HT|Halftime/i.test(m.c)?45:0)}
function beep(){try{var A=window.AudioContext||window.webkitAudioContext,a=new A(),o=a.createOscillator(),g=a.createGain();o.frequency.value=880;o.connect(g);g.connect(a.destination);g.gain.setValueAtTime(.2,a.currentTime);g.gain.exponentialRampToValueAtTime(.001,a.currentTime+.6);o.start();o.stop(a.currentTime+.6)}catch(e){}}
function toast(s){var t=$("ls-toast");if(t)t.remove();t=el("div","",s);t.id="ls-toast";document.body.appendChild(t);setTimeout(function(){t.remove()},7000)}
function goal(m,side){var tm=side==="h"?m.h:m.a,ev=m.ev.filter(function(e){return e.k==="g"&&e.tm===tm.id}).pop();
 var s=(m.sp==="soccer"?"⚽ ":"🏒 ")+T.goal+" "+tm.n+(ev&&ev.p?" ("+ev.p+" "+ev.m+")":"")+" · "+m.h.n+" "+m.h.sc+"-"+m.a.sc+" "+m.a.n;toast(s);
 if(alerts){beep();if(navigator.vibrate)navigator.vibrate([200,100,200]);if(document.hidden&&window.Notification&&Notification.permission==="granted"){try{new Notification(T.goal,{body:s,icon:"logo-cm-96.png"})}catch(e){}}}}
function load(){
 var base=new Date();base.setHours(0,0,0,0);base.setDate(base.getDate()+day);var end=new Date(base.getTime()+864e5-1);
 var ds=[ymd(new Date(base.getTime()-864e5)),ymd(base),ymd(end)].filter(function(x,i,a){return a.indexOf(x)===i});
 Promise.all(ds.map(function(d){return fetch("/api/direct?d="+d).then(function(r){return r.ok?r.json():{m:[]}})})).then(function(rs){
  var seen={},ms=[];rs.forEach(function(r){for(var k in (r.lg||{}))LGM[k]=r.lg[k];(r.m||[]).forEach(function(m){var k=Date.parse(m.k);if(seen[m.id]||k<base.getTime()||k>end.getTime())return;seen[m.id]=1;ms.push(m)})});
  ms.forEach(function(m){var p=prev[m.id];m._g=false;if(p&&!first&&(m.sp==="soccer"||m.sp==="hockey")){if(+m.h.sc>+p.h)goal(m,"h");if(+m.a.sc>+p.a)goal(m,"a");m._g=(+m.h.sc>+p.h||+m.a.sc>+p.a)}prev[m.id]={h:m.h.sc,a:m.a.sc}});
  first=false;ALL=ms;draw();if(open)refreshSheet();
  var live=ms.some(function(m){return m.s==="in"||(m.s==="pre"&&Date.parse(m.k)-Date.now()<36e5)});
  clearTimeout(timer);if(day===0)timer=setTimeout(load,live?30e3:120e3);
 }).catch(function(){box.textContent=T.err;clearTimeout(timer);timer=setTimeout(load,30e3)})}
function match(m){var s=SPORT[m.sp]||m.sp;if(sp!=="all"&&s!==sp)return false;
 if(flt==="live"&&m.s!=="in")return false;if(flt==="mine"&&!MINE[m.id])return false;if(flt==="end"&&m.s!=="post")return false;if(flt==="up"&&m.s!=="pre")return false;
 if(q&&(m.h.n+" "+m.a.n+" "+lgName(m.l)).toLowerCase().indexOf(q)<0)return false;return true}
function tabs(){var c={all:0,foot:0,basket:0,hockey:0,tennis:0},lv=0,mi=0;ALL.forEach(function(m){c.all++;c[SPORT[m.sp]]=(c[SPORT[m.sp]]||0)+1;if(m.s==="in"&&(sp==="all"||SPORT[m.sp]===sp))lv++;if(MINE[m.id])mi++});
 [].forEach.call($("ls-sp").children,function(b){b.querySelector("i").textContent=c[b.getAttribute("data-s")]||0});$("ls-nl").textContent=lv||"";$("ls-nm").textContent=mi||""}
function card(m){var b=el("button","ls-fc "+m.s);b.type="button";b.onclick=function(){sheet(m)};
 b.appendChild(el("div","lg",lgName(m.l)));var tm=el("div","tm");
 [m.h,"x",m.a].forEach(function(t){if(t==="x"){tm.appendChild(el("div","sc",m.s==="pre"?hm(m.k):m.h.sc+" - "+m.a.sc));return}var d=el("div");if(t.g)d.appendChild(img(t.g,48));d.appendChild(el("span","",t.n));tm.appendChild(d)});
 b.appendChild(tm);b.appendChild(el("div","st",m.s==="pre"?T.fup:stTxt(m)));if(MINE[m.id])b.appendChild(el("div","pk","📊 "+MINE[m.id].p));return b}
function row(m){var r=el("button","ls-m "+m.s+(m._g?" goal":""));r.type="button";r.onclick=function(){sheet(m)};
 var st=el("div","ls-st",stTxt(m));if(m.s==="in"&&m.sp==="soccer"){var bar=el("span","bar"),i=el("i");i.style.width=Math.round(100*minute(m)/90)+"%";bar.appendChild(i);st.appendChild(bar)}r.appendChild(st);
 var tt=el("div","ls-tt"),rc={};m.ev.forEach(function(e){if(e.k==="r")rc[e.tm]=(rc[e.tm]||0)+1});
 [m.h,m.a].forEach(function(t){var d=el("div","ls-t"+(t.w?" w":""));if(t.g)d.appendChild(img(t.g,40));d.appendChild(el("span","nm",t.n));for(var k=0;k<(rc[t.id]||0);k++)d.appendChild(el("span","rc"));tt.appendChild(d)});r.appendChild(tt);
 var s=el("div","ls-s");if(m.sp==="tennis"){var n=Math.max(m.h.ls.length,m.a.ls.length);for(var j=0;j<n;j++){var c=el("div","set");c.appendChild(el("span","",m.h.ls[j]||""));c.appendChild(el("span","",m.a.ls[j]||""));s.appendChild(c)}}
 else{var c2=el("div","tot");c2.appendChild(el("span","",m.h.sc));c2.appendChild(el("span","",m.a.sc));s.appendChild(c2)}r.appendChild(s);
 r.appendChild(el("span","ls-chev","›"));if(MINE[m.id])r.appendChild(el("span","ls-tag","📊 "+T.prono+" : "+MINE[m.id].p));return r}
function draw(){tabs();var list=ALL.filter(match);
 list.sort(function(a,b){var ia=ORD.indexOf(a.l),ib=ORD.indexOf(b.l);ia=ia<0?999:ia;ib=ib<0?999:ib;return ia-ib||(a.s==="in"?-1:0)-(b.s==="in"?-1:0)||Date.parse(a.k)-Date.parse(b.k)});
 var fs=ALL.filter(function(m){return (sp==="all"||SPORT[m.sp]===sp)&&m.s!=="post"&&(MINE[m.id]||(m.s==="in"&&ORD.indexOf(m.l)>-1&&ORD.indexOf(m.l)<8))}).sort(function(a,b){return (a.s==="in"?-1:0)-(b.s==="in"?-1:0)||(MINE[b.id]?1:0)-(MINE[a.id]?1:0)||Date.parse(a.k)-Date.parse(b.k)}).slice(0,10);
 feat.textContent="";if(fs.length&&flt==="all"&&!q){feat.appendChild(el("p","ls-h",T.featured));var car=el("div","ls-car");fs.forEach(function(m){car.appendChild(card(m))});feat.appendChild(car)}
 box.textContent="";if(!list.length){box.appendChild(el("div","ls-empty",T.none));return}
 var g=null,cur=null,n=0;list.forEach(function(m){
  if(m.l!==cur){cur=m.l;n++;if(n===3){var a=el("a","ls-cta");a.href="https://t.me/marc_prono";a.rel="nofollow";var d=el("div");d.appendChild(el("b","","🔔 "+T.tg));d.appendChild(el("span","","t.me/marc_prono"));a.appendChild(d);a.appendChild(el("i","",T.tgsub));box.appendChild(a)}
   g=el("section","ls-g");var h=el("div","ls-gh"),lo=lgLogo(m.l);if(lo)h.appendChild(img(lo,52));h.appendChild(el("b","",lgName(m.l)));
   var inL=list.filter(function(x){return x.l===m.l}),lv=inL.filter(function(x){return x.s==="in"}).length;if(lv)h.appendChild(el("em","",lv+" "+T.live));h.appendChild(el("span","",inL.length));g.appendChild(h);box.appendChild(g)}
  g.appendChild(row(m))});
 $("ls-up").textContent=T.upd+" "+new Date().toLocaleTimeString([], {hour:"2-digit",minute:"2-digit",second:"2-digit"})}
/* ---- fiche du match */
var SH=null;
function sheet(m){open={m:m,tab:"sum",d:null};var ov=el("div","ls-ov");ov.onclick=function(e){if(e.target===ov)close()};var sh=el("div","ls-sh");ov.appendChild(sh);document.body.appendChild(ov);document.body.style.overflow="hidden";SH=sh;paint();detail()}
function close(){var o=document.querySelector(".ls-ov");if(o)o.remove();document.body.style.overflow="";open=null;SH=null}
addEventListener("keydown",function(e){if(e.key==="Escape")close()});
function refreshSheet(){var m=ALL.filter(function(x){return x.id===open.m.id})[0];if(m){open.m=m;paint();if(m.s==="in")detail()}}
function detail(){var m=open.m;if(m.sp==="tennis"){paint();return}fetch("/api/match?l="+encodeURIComponent(m.l)+"&e="+m.id).then(function(r){return r.ok?r.json():null}).then(function(d){if(open&&open.m.id===m.id){open.d=d||{};paint()}}).catch(function(){})}
function paint(){if(!SH)return;var m=open.m,d=open.d,sc=SH.scrollTop;SH.textContent="";
 var h=el("div","ls-shh"),lo=lgLogo(m.l);if(lo)h.appendChild(img(lo,44));h.appendChild(el("span","",lgName(m.l)+(m.r?" · "+m.r:"")));var x=el("button","ls-x","×");x.type="button";x.setAttribute("aria-label","Fermer");x.onclick=close;h.appendChild(x);SH.appendChild(h);
 var sb=el("div","ls-sb");[m.h,null,m.a].forEach(function(t){if(!t){var c=el("div","ls-big "+m.s);c.appendChild(el("div","n",m.s==="pre"?hm(m.k):m.h.sc+" - "+m.a.sc));c.appendChild(el("div","c",m.s==="pre"?new Date(m.k).toLocaleDateString([], {weekday:"short",day:"numeric",month:"short"}):stTxt(m)));sb.appendChild(c);return}
  var dv=el("div");if(t.g)dv.appendChild(img(t.g,96));dv.appendChild(el("b","",t.n));var tf=d&&d.teams?d.teams.filter(function(z){return z.id===t.id})[0]:null;if(tf&&(tf.form||tf.rec))dv.appendChild(el("small","",tf.form||tf.rec));sb.appendChild(dv)});SH.appendChild(sb);
 if(m.sp==="soccer"&&m.ev.some(function(e){return e.k==="g"})){var scr=el("div","ls-scr");[m.h,m.a].forEach(function(t){var c=el("div");m.ev.filter(function(e){return e.k==="g"&&e.tm===t.id}).forEach(function(e){c.appendChild(el("div","","⚽ "+e.p+" "+e.m+(e.x?" ("+T[e.x]+")":"")))});scr.appendChild(c)});SH.appendChild(scr)}
 if(MINE[m.id]){var a=el("a","ls-pk2");a.href=MINE[m.id].u;a.appendChild(el("span","","📊"));var t=el("div");t.appendChild(document.createTextNode(T.prono+" : "));t.appendChild(el("b","",MINE[m.id].p+(MINE[m.id].c?" @"+MINE[m.id].c:"")));a.appendChild(t);a.appendChild(el("span","",T.read+" →"));SH.appendChild(a)}
 if(m.sp!=="tennis"){var tb=el("div","ls-tabs"),opts=[["sum",T.sum],["stats",T.stats]];if(m.sp==="soccer")opts.push(["line",T.line]);
  opts.forEach(function(o){var b=el("button",open.tab===o[0]?"on":"",o[1]);b.type="button";b.onclick=function(){open.tab=o[0];paint()};tb.appendChild(b)});SH.appendChild(tb);
  var p=el("div","ls-pane");if(!d)p.appendChild(el("div","ls-empty",T.loading));else if(open.tab==="sum")summary(p,m,d);else if(open.tab==="stats")stats(p,m,d);else lineups(p,m,d);SH.appendChild(p)}
 var bt=el("div","ls-bt"),b1=el("a","o");b1.href=__BK__;var s1=el("span");s1.appendChild(el("span","",T.bet));b1.appendChild(s1);b1.appendChild(el("small","",T.betsub+" →"));bt.appendChild(b1);
 var b2=el("a","t");b2.href="https://t.me/marc_prono";b2.rel="nofollow";b2.appendChild(el("span","",T.tg));b2.appendChild(el("small","",T.tgsub+" →"));bt.appendChild(b2);SH.appendChild(bt);SH.scrollTop=sc}
function summary(p,m,d){
 if(m.sp!=="soccer"){var hs=(d.teams||[]).filter(function(z){return z.ha==="home"})[0],as=(d.teams||[]).filter(function(z){return z.ha==="away"})[0];
  if(hs&&as&&(hs.ls.length||as.ls.length)){var tb=el("table","ls-qt"),tr=el("tr");tr.appendChild(el("th",""));hs.ls.forEach(function(_,i){tr.appendChild(el("th","",m.sp==="basketball"?(i<4?T.q+(i+1):"OT"):(i<3?"P"+(i+1):"OT")))});tr.appendChild(el("th","",T.tot));tb.appendChild(tr);
   [[m.h,hs],[m.a,as]].forEach(function(x){var r=el("tr");r.appendChild(el("td","",x[0].n));x[1].ls.forEach(function(v){r.appendChild(el("td","",v))});r.appendChild(el("td","",x[1].sc));tb.appendChild(r)});p.appendChild(tb)}
  if(d.leaders&&d.leaders.length){p.appendChild(el("p","ls-h",T.lead));var ld=el("div","ls-ld");d.leaders.forEach(function(x){var r=el("p");r.appendChild(el("span","",(T.LD[x.cat]||x.cat)+" · "+(x.tm===m.h.id?m.h.n:m.a.n)));r.appendChild(document.createTextNode(x.p+" · "+x.v));ld.appendChild(r)});p.appendChild(ld)}
  if(!p.children.length)p.appendChild(el("div","ls-empty",T.nodata));if(d.venue)p.appendChild(el("p","ls-info","📍 "+d.venue));return}
 var ev=(d.ev||[]).slice();if(!ev.length){p.appendChild(el("div","ls-empty",T.nodata));if(d.venue)p.appendChild(el("p","ls-info","📍 "+d.venue));return}
 var tl=el("div","ls-tl");ev.reverse().forEach(function(e){var t=e.t.toLowerCase(),sep=/kickoff|halftime|end regular|full time/.test(t);
  if(sep){var s=el("div","ls-e sep");s.appendChild(el("div","",/kickoff/.test(t)?T.ko:/halftime/.test(t)?T.half:T.end));tl.appendChild(s);return}
  var ic=/own goal/.test(t)?"⚽":/goal|penalty - scored/.test(t)?"⚽":/red/.test(t)?"🟥":/yellow/.test(t)?"🟨":/substitution/.test(t)?"🔁":/var/.test(t)?"📺":"•";
  var lab=/own goal/.test(t)?T.og:/penalty/.test(t)?T.pk:/goal/.test(t)?T.goal.replace("!","").trim():/red/.test(t)?T.rc:/yellow/.test(t)?T.yc:/substitution/.test(t)?T.sub:e.t;
  var row=el("div","ls-e"+(ic==="⚽"?" g":"")),home=e.tm===m.h.id,c=el("div",home?"l":"r");
  c.appendChild(el("span","ic",ic+" "));c.appendChild(document.createTextNode(e.p||lab));if(/substitution/.test(t)&&e.p2)c.appendChild(el("small","","↓ "+e.p2));else if(e.p2&&/goal/.test(t)&&!/own/.test(t))c.appendChild(el("small","","🅰️ "+e.p2));else c.appendChild(el("small","",lab));
  row.appendChild(home?c:el("div",""));row.appendChild(el("span","mn",e.m));row.appendChild(home?el("div",""):c);tl.appendChild(row)});p.appendChild(tl);if(d.venue)p.appendChild(el("p","ls-info","📍 "+d.venue))}
function num(v){var x=parseFloat(String(v).replace(",","."));return isNaN(x)?0:x}
function stats(p,m,d){var S=T.S,list=(d.stats||[]).filter(function(s){return S[s.k]});if(!list.length)list=(d.stats||[]).slice(0,10);
 if(!list.length){p.appendChild(el("div","ls-empty",T.nodata));return}
 var ord=Object.keys(S);list.sort(function(a,b){return ord.indexOf(a.k)-ord.indexOf(b.k)});
 list.forEach(function(s){var h=num(s.h),a=num(s.a),pc=/Pct|Percent/.test(s.k),hv=s.k==="possessionPct"?Math.round(h)+"%":s.h,av=s.k==="possessionPct"?Math.round(a)+"%":s.a;
  var r=el("div","ls-sr"),pp=el("p");pp.appendChild(el("b","",hv));pp.appendChild(el("span","",S[s.k]||s.lb));pp.appendChild(el("b","",av));r.appendChild(pp);
  var b=el("div","b"),t=h+a||1,w1=el("div","w l"),w2=el("div","w"),i1=el("i",h>=a?"h":""),i2=el("i",a>=h?"a":"");i1.style.width=Math.round(100*h/t)+"%";i2.style.width=Math.round(100*a/t)+"%";w1.appendChild(i1);w2.appendChild(i2);b.appendChild(w1);b.appendChild(w2);r.appendChild(b);p.appendChild(r)})}
function lineups(p,m,d){var L=d.lineups||[];if(!L.length||!L[0].xi.length){p.appendChild(el("div","ls-empty",T.nodata));return}
 var g=el("div","ls-lu");[m.h,m.a].forEach(function(t){var x=L.filter(function(z){return z.tm===t.id})[0];var c=el("div");if(!x){g.appendChild(c);return}
  var h4=el("h4","",t.n+" ");h4.appendChild(el("small","",x.f));c.appendChild(h4);x.xi.forEach(function(pl){var r=el("p");r.appendChild(el("i","",pl.j));r.appendChild(document.createTextNode(pl.n));c.appendChild(r)});
  if(x.sub.length){c.appendChild(el("p","ls-h",T.subs));var sb=el("div","sb");x.sub.forEach(function(pl){var r=el("p");r.appendChild(el("i","",pl.j));r.appendChild(document.createTextNode(pl.n));sb.appendChild(r)});c.appendChild(sb)}g.appendChild(c)});p.appendChild(g)}
/* ---- barre du haut */
var spb=$("ls-sp");[["all","⚡",T.all],["foot","⚽",T.foot],["basket","🏀",T.basket],["hockey","🏒",T.hockey],["tennis","🎾",T.tennis]].forEach(function(x){var b=el("button",x[0]==="all"?"on":"");b.type="button";b.setAttribute("data-s",x[0]);b.appendChild(document.createTextNode(x[1]+" "+x[2]+" "));b.appendChild(el("i","","0"));
 b.onclick=function(){sp=x[0];[].forEach.call(spb.children,function(c){c.classList.remove("on")});b.classList.add("on");draw()};spb.appendChild(b)});
var dyb=$("ls-day");[["y",-1],["t",0],["m",1]].forEach(function(x){var b=el("button",x[1]===0?"on":"",T[x[0]]),dd=new Date();dd.setDate(dd.getDate()+x[1]);b.appendChild(el("small","",dd.toLocaleDateString([], {weekday:"short",day:"numeric",month:"short"})));b.type="button";
 b.onclick=function(){day=x[1];prev={};first=true;[].forEach.call(dyb.children,function(c){c.classList.remove("on")});b.classList.add("on");box.innerHTML='<div class="ls-sk"></div><div class="ls-sk"></div><div class="ls-sk"></div>';feat.textContent="";load()};dyb.appendChild(b)});
var fb=$("ls-fl");[["all",T.fall],["live","● "+T.flive,"ls-nl"],["mine","📊 "+T.fmine,"ls-nm"],["up",T.fup],["end",T.fend]].forEach(function(x){var b=el("button","ls-f"+(x[0]==="all"?" on":""),x[1]);b.type="button";if(x[2]){var n=el("b","","");n.id=x[2];b.appendChild(n)}
 b.onclick=function(){flt=x[0];[].forEach.call(fb.querySelectorAll(".ls-f"),function(c){c.classList.remove("on")});b.classList.add("on");draw()};fb.appendChild(b)});
var al=el("button","ls-bell");al.type="button";function paintAl(){al.textContent=alerts?"🔔":"🔕";al.title=alerts?T.on:T.off;al.setAttribute("aria-label",al.title);al.classList.toggle("on",alerts)}paintAl();fb.appendChild(al);
al.onclick=function(){alerts=!alerts;ls("cm_dx_al",alerts?"1":"0");paintAl();toast(alerts?"🔔 "+T.on:"🔕 "+T.off);if(alerts){beep();if(window.Notification&&Notification.permission==="default")Notification.requestPermission()}};
var qi=$("ls-q");qi.placeholder=T.search;qi.oninput=function(){q=qi.value.trim().toLowerCase();draw()};
document.addEventListener("visibilitychange",function(){if(!document.hidden&&day===0){clearTimeout(timer);load()}});
box.innerHTML='<div class="ls-sk"></div><div class="ls-sk"></div><div class="ls-sk"></div><div class="ls-sk"></div>';load();
})();</script>"""

def direct_page(lang):
    T = _DIR_T[lang]; fr = lang == "fr"
    lg = {k: [v[0] if fr else v[1], COMP_LOGO.get(v[0], "")] for k, v in _DIR_COMP.items()}
    mine = {}
    for m in MATCHS:
        E = m.get("espn") or {}
        if E.get("e"):
            mine[E["e"]] = {"u": (m["slug"] if fr else m.get("slug_en") or m["slug"]) + ".html",
                            "p": (m["pronostic"] if fr else m.get("pronostic_en") or m["pronostic"]), "c": m.get("cote", "")}
    js = (_DIR_JS.replace("__T__", json.dumps(T["js"], ensure_ascii=False)).replace("__LG__", json.dumps(lg, ensure_ascii=False))
          .replace("__MINE__", json.dumps(mine, ensure_ascii=False)).replace("__BK__", json.dumps("code-promo-1xbet.html" if fr else "1xbet-promo-code.html")))
    slug = DIRECT_SLUG[lang]
    body = f"""<header class="hero lsh"><div class="wrap">
<p class="eyebrow">{T["eyebrow"]}</p>
<h1>{T["h1"]}</h1>
</div></header>
<main class="ls">
<div class="ls-top"><div class="ls-sp" id="ls-sp"></div><div class="ls-day" id="ls-day"></div><div class="ls-row2" id="ls-fl"></div><input class="ls-q" id="ls-q" type="search" autocomplete="off"></div>
<div class="ls-feat" id="ls-feat"></div>
<div id="ls-list" aria-live="polite"></div>
<p class="ls-info" id="ls-up"></p><p class="ls-info">{T["note"]}</p>
</main>
{footer_html() if fr else footer_html_en()}{_DIR_CSS}{js}"""
    nav = nav_fr(en=f"{DIRECT_SLUG['en']}.html") if fr else nav_en(fr=f"{DIRECT_SLUG['fr']}.html")
    return head(html.escape(T["title"]), html.escape(T["desc"]), f"{BASE}/{slug}.html", nav=nav, lang=lang,
                alternates=(f"{BASE}/{DIRECT_SLUG['fr']}.html", f"{BASE}/{DIRECT_SLUG['en']}.html")) + body + "\n</body></html>"

# ---------------------------------------------------------------- site/app.js : installer l'appli, alertes OneSignal, vote
_APP_T = {
 "fr": {"inst": "📲 Installer l'appli", "ios": "Sur iPhone : touche Partager ⬆️ puis « Sur l'écran d'accueil ».", "later": "Plus tard",
        "votes": "votes", "vote1": "vote", "closed": "Votes fermés : le match a commencé.", "err": "Réessaie dans un instant.",
        "push": "Reçois une alerte quand mes pronos du jour et le code du jour sont en ligne.", "yes": "Oui", "no": "Plus tard", "ft": "Terminé", "ht": "Mi-temps"},
 "en": {"inst": "📲 Install the app", "ios": "On iPhone: tap Share ⬆️ then \"Add to Home Screen\".", "later": "Later",
        "votes": "votes", "vote1": "vote", "closed": "Voting closed: the game has started.", "err": "Try again in a moment.",
        "push": "Get an alert when my daily picks and the booking code are online.", "yes": "Yes", "no": "Later", "ft": "Full time", "ht": "Half time"},
 "es": {"inst": "📲 Instalar la app", "ios": "En iPhone: toca Compartir ⬆️ y luego «Añadir a pantalla de inicio».", "later": "Más tarde",
        "votes": "votos", "vote1": "voto", "closed": "Votación cerrada: el partido empezó.", "err": "Inténtalo de nuevo.",
        "push": "Recibe un aviso cuando mis pronósticos del día estén en línea.", "yes": "Sí", "no": "Más tarde", "ft": "Final", "ht": "Descanso"},
 "ar": {"inst": "📲 ثبّت التطبيق", "ios": "على iPhone: اضغط مشاركة ⬆️ ثم «إضافة إلى الشاشة الرئيسية».", "later": "لاحقًا",
        "votes": "صوت", "vote1": "صوت", "closed": "التصويت مغلق: بدأت المباراة.", "err": "حاول مرة أخرى بعد قليل.",
        "push": "استلم تنبيهًا عند نشر توقعات اليوم.", "yes": "نعم", "no": "لاحقًا", "ft": "انتهت", "ht": "استراحة"},
}
APP_JS = r"""(function(){
var T=__T__,APP="__APP__";var L=(document.documentElement.lang||"fr").slice(0,2),t=T[L]||T.fr;
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
/* ---- Installer l'appli (PWA) */
var standalone=(window.matchMedia&&matchMedia("(display-mode: standalone)").matches)||navigator.standalone;
if(!standalone&&Date.now()>(+ls("cm_inst")||0)){
 var deferred=null,ios=/iphone|ipad|ipod/i.test(navigator.userAgent)&&!/crios|fxios/i.test(navigator.userAgent);
 var show=function(){if(document.getElementById("cm-inst")||document.getElementById("shcart")||/^\/(vip|vip-en|vip-es|vip-ar|livres|shop|tienda|boutique-ar)(\.html)?\/?$/.test(location.pathname)||Date.now()<=(+ls("cm_inst")||0))return;var d=document.createElement("div");d.id="cm-inst";d.setAttribute("role","region");d.setAttribute("aria-label",t.inst);
  var go=document.createElement("button");go.type="button";go.className="ci-go";go.textContent=t.inst;
  var x=document.createElement("button");x.type="button";x.className="ci-x";x.setAttribute("aria-label",t.later);x.textContent="×";
  var tip=document.createElement("p");tip.className="ci-tip";tip.textContent=t.ios;tip.hidden=true;
  var busy=false;
  go.onclick=function(){if(deferred){var p=deferred;deferred=null;busy=true;try{p.prompt()}catch(e){busy=false;deferred=p;return}(p.userChoice||Promise.resolve()).then(function(r){if(r&&r.outcome==="dismissed")ls("cm_inst",Date.now()+3*864e5);d.remove()})}else if(!busy&&ios){tip.hidden=!tip.hidden}};
  x.onclick=function(){ls("cm_inst",Date.now()+14*864e5);d.remove()};
  d.appendChild(go);d.appendChild(x);d.appendChild(tip);document.body.appendChild(d);
  /* pastille visible seulement en haut de page (<= 80 px) et en bas de page ; masquée pendant la lecture */
  var raf=0,upd=function(){raf=0;if(!d.isConnected)return;var y=window.pageYOffset||0,h=document.documentElement.scrollHeight;var off=!(y<=80||window.innerHeight+y>=h-24);d.classList.toggle("ci-off",off);if(off)tip.hidden=true};
  var sched=function(){if(!raf)raf=requestAnimationFrame(upd)};
  addEventListener("scroll",sched,{passive:true});addEventListener("resize",sched);upd()};
 addEventListener("beforeinstallprompt",function(e){e.preventDefault();deferred=e;setTimeout(show,6000)});
 if(ios)setTimeout(show,9000);
 addEventListener("appinstalled",function(){var d=document.getElementById("cm-inst");if(d)d.remove();ls("cm_inst",Date.now()+3650*864e5)});
}
/* ---- Alertes (OneSignal) : actif seulement si l'App ID est rempli dans build2.py */
if(APP){window.OneSignalDeferred=window.OneSignalDeferred||[];
 /* le SDK (47 Ko) n'est charge qu'apres la page : premiere interaction ou 6 s apres le chargement ; la file OneSignalDeferred garde l'init */
 var osDone=0,loadOS=function(){if(osDone)return;osDone=1;var s=document.createElement("script");s.src="https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js";s.defer=true;document.head.appendChild(s)};
 ["pointerdown","keydown","scroll","touchstart"].forEach(function(e){addEventListener(e,loadOS,{once:true,passive:true})});
 if(document.readyState==="complete")setTimeout(loadOS,6000);else addEventListener("load",function(){setTimeout(loadOS,6000)});
 OneSignalDeferred.push(function(OneSignal){return OneSignal.init({appId:APP,serviceWorkerPath:"sw.js",serviceWorkerParam:{scope:"/"},
  promptOptions:{slidedown:{prompts:[{type:"push",autoPrompt:true,text:{actionMessage:t.push,acceptButton:t.yes,cancelButton:t.no},delay:{pageViews:2,timeDelay:15}}]}}})});}
/* ---- Vote « Qui va gagner ? » */
var vid=ls("cm_vid");if(!vid){vid=(Math.random().toString(36).slice(2)+Date.now().toString(36)).replace(/[^a-z0-9]/g,"").slice(0,24);ls("cm_vid",vid)}
Array.prototype.forEach.call(document.querySelectorAll(".vote[data-m]"),function(box){
 var m=box.getAttribute("data-m"),ko=+box.getAttribute("data-ko")||0,mine=ls("cmv_"+m),closed=Date.now()>ko;
 var btns=box.querySelectorAll("button[data-c]"),info=box.querySelector(".vote-n");
 var paint=function(c){var tot=(c["1"]||0)+(c["N"]||0)+(c["2"]||0);if(!tot)return;
  Array.prototype.forEach.call(btns,function(b){var k=b.getAttribute("data-c"),p=Math.round(100*(c[k]||0)/tot);b.style.setProperty("--p",p+"%");b.querySelector("i").textContent=p+" %";b.classList.toggle("mine",k===mine)});
  box.classList.add("shown");info.textContent=tot+" "+(tot>1?t.votes:t.vote1)+(closed?" · "+t.closed:"")};
 var dis=function(v){Array.prototype.forEach.call(btns,function(b){b.disabled=v})};
 if(closed){dis(true);info.textContent=t.closed}
 fetch("/api/vote?m="+encodeURIComponent(m)).then(function(r){return r.ok?r.json():null}).then(function(c){if(c&&!c.error&&(mine||closed))paint(c)}).catch(function(){});
 Array.prototype.forEach.call(btns,function(b){b.onclick=function(){if(closed)return;var k=b.getAttribute("data-c");mine=k;ls("cmv_"+m,k);dis(true);
  fetch("/api/vote",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({m:m,c:k,v:vid})}).then(function(r){return r.json()}).then(function(c){
   if(c&&!c.error)paint(c);else{info.textContent=c&&c.error==="closed"?t.closed:t.err;if(c&&c.error==="closed"){closed=true;return}}dis(false)}).catch(function(){info.textContent=t.err;dis(false)})}});
});
/* ---- Score en direct (logos ESPN, /api/live) */
(function(){var els=[].slice.call(document.querySelectorAll(".mteams[data-live]"));if(!els.length||!window.fetch)return;
 var act=function(){var n=Date.now();return els.filter(function(e){var k=+e.getAttribute("data-ko");return n>k-6e5&&n<k+5*36e5&&!e.getAttribute("data-done")})};
 var tick=function(){var a=act();if(!a.length)return;if(document.hidden){setTimeout(tick,15e3);return}
  var q=a.map(function(e){return e.getAttribute("data-live").split("|").slice(0,3).join("|")});
  q=q.filter(function(x,i){return q.indexOf(x)===i}).slice(0,20).join(",");
  fetch("/api/live?q="+encodeURIComponent(q)).then(function(r){return r.ok?r.json():{}}).then(function(o){
   a.forEach(function(e){var p=e.getAttribute("data-live").split("|"),g=o[p[1]];if(!g||g.s==="pre")return;
    var v=e.querySelector(".mvs");if(!v)return;var h=g.sc[p[3]],w=g.sc[p[4]];if(h==null||w==null||h===""||w==="")return;
    var c=g.s==="post"?t.ft:(/^(HT|Halftime)$/i.test(g.c)?t.ht:g.c);
    v.className="mvs sc "+g.s;v.textContent=h+" - "+w;var sm=document.createElement("small");sm.textContent=c;v.appendChild(sm);
    if(g.s==="post")e.setAttribute("data-done","1")})}).catch(function(){}).then(function(){setTimeout(tick,45e3)})};
 tick()})();
})();"""
open(os.path.join(OUT, "app.js"), "w", encoding="utf-8").write(APP_JS.replace("__T__", json.dumps(_APP_T, ensure_ascii=False)).replace("__APP__", ONESIGNAL_APP_ID)); written.append("app.js")


open(os.path.join(OUT,"pronostics.html"),"w",encoding="utf-8").write(pronostics_page()); written.append("pronostics.html")
open(os.path.join(OUT,COMPARE_SLUG),"w",encoding="utf-8").write(compare_page()); written.append(COMPARE_SLUG)
open(os.path.join(OUT,COMPARE_SLUG_EN),"w",encoding="utf-8").write(compare_page_en()); written.append(COMPARE_SLUG_EN)
open(os.path.join(OUT,HELP_SLUG),"w",encoding="utf-8").write(help_page()); written.append(HELP_SLUG)

# ---------------------------------------------------------------- Guide : toutes les options de paris (dec 2026)
from guide_paris import GUIDE_SLUG, GUIDE_BASES, GUIDE_TICKETS, GUIDE_FOOT, GUIDE_SPORTS, GUIDE_OUTILS, GUIDE_ERREURS, GUIDE_FAQ
_GUIDE_CORE = {"cote-de-2.html", "total-pair-impair.html", "codes-promo.html"}
_GUIDE_CSS = """<style>
.gtoc{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.gtoc a{padding:8px 13px;border-radius:999px;border:1px solid var(--line);font-weight:700;font-size:14px;text-decoration:none}
.gopt{margin-top:16px;padding:18px 18px 14px;border:1px solid var(--line);border-radius:16px;scroll-margin-top:0}
.gopt h3{margin:0 0 4px;font-size:19px}.gopt .gal{margin:0 0 10px;font-size:13.5px;opacity:.75}
.gopt .gex{margin-top:10px;padding:12px 14px;border-radius:12px;background:#F1F4F8;font-size:15px}
.gopt .gwl{list-style:none;padding:0;margin:10px 0 0;display:grid;gap:6px;font-size:15px}
.gopt .gmore{display:inline-block;margin-top:10px;font-weight:700;font-size:14px}
.gcalc{margin-top:14px;padding:18px;border:1px solid var(--line);border-radius:16px;display:grid;gap:10px}
.gcalc label{font-weight:700;font-size:14px}.gcalc input{width:100%;padding:11px 12px;border-radius:10px;border:1px solid var(--line);font-size:16px;background:transparent;color:inherit}
.gcalc .gres{font-size:18px;font-weight:800}
.gerr{padding-left:20px}.gerr li{margin:8px 0}
</style>"""

def _guide_cards(items):
    out = ""
    for gid, titre, alias, expl, ex, win, lose, link in items:
        out += f'<article class="gopt" id="{gid}"><h3>{titre}</h3>'
        if alias: out += f'<p class="gal">Aussi appelé : {alias}</p>'
        out += f'<p>{expl}</p>'
        if ex: out += f'<div class="gex"><b>Exemple :</b> {ex}</div>'
        if win or lose:
            out += '<ul class="gwl">' + (f'<li>✅ <b>Gagné si</b> {win}</li>' if win else "") + (f'<li>❌ <b>Perdu si</b> {lose}</li>' if lose else "") + '</ul>'
        if link and (link in written or link in _GUIDE_CORE):
            lab = {"cote-de-2.html": "Voir mon coupon du jour →", "codes-promo.html": "Voir tous les codes promo →"}.get(link, "Voir mes pronostics de ce type →")
            out += f'<a class="gmore" href="{link}">{lab}</a>'
        out += '</article>'
    return out

def guide_page():
    secs = [("bases", "Les bases à connaître", GUIDE_BASES), ("tickets", "Les types de tickets", GUIDE_TICKETS),
            ("foot", "Tous les paris sur le football", GUIDE_FOOT), ("sports", "Les autres sports", GUIDE_SPORTS),
            ("outils", "Les outils du bookmaker", GUIDE_OUTILS)]
    toc = "".join(f'<a href="#{sid}">{t}</a>' for sid, t, _ in secs) + '<a href="#calcul">Calculer mon gain</a><a href="#erreurs">Erreurs à éviter</a><a href="#faq">Questions</a>'
    foot_toc = "".join(f'<a href="#{o[0]}">{re.sub("<[^>]+>", "", o[1])}</a>' for o in GUIDE_FOOT)
    body = ""
    for i, (sid, t, items) in enumerate(secs, 1):
        extra = f'<p>Clique sur une option pour aller directement à son explication :</p><div class="gtoc">{foot_toc}</div>' if sid == "foot" else ""
        body += f'<section id="{sid}"><h2><span class="num">{i:02d}</span> {t}</h2>{extra}{_guide_cards(items)}</section>'
    calc = """<section id="calcul"><h2><span class="num">06</span> Calcule ton gain</h2>
<p>Entre ta mise et les cotes de ton ticket (une seule cote pour un pari simple, plusieurs pour un combiné, séparées par un espace).</p>
<div class="gcalc"><label for="gm">Mise (F CFA)</label><input id="gm" type="number" inputmode="decimal" min="0" value="1000">
<label for="gc">Cote(s)</label><input id="gc" type="text" inputmode="decimal" value="1,5 2,1" placeholder="ex. 1,5 2,1 1,8">
<div class="gres" id="gr"></div></div>
<script>(function(){var m=document.getElementById("gm"),c=document.getElementById("gc"),r=document.getElementById("gr");
function f(n){return Math.round(n).toLocaleString("fr-FR")}
function go(){var s=parseFloat(m.value)||0,cs=(c.value.match(/\d+(?:[.,]\d+)?/g)||[]).map(function(x){return parseFloat(x.replace(",","."))}).filter(function(x){return x>=1});
if(!cs.length||!s){r.textContent="";return}var k=cs.reduce(function(a,b){return a*b},1);
r.innerHTML="Cote totale : "+k.toFixed(2).replace(".",",")+"<br>Gain possible : "+f(s*k)+" F <span style=\\"font-weight:600;opacity:.75\\">(bénéfice "+f(s*k-s)+" F)</span>"}
m.oninput=c.oninput=go;go()})();</script></section>"""
    errs = '<section id="erreurs"><h2><span class="num">07</span> Les erreurs de débutant à éviter</h2><ul class="gerr">' + "".join(f"<li>{e}</li>" for e in GUIDE_ERREURS) + "</ul></section>"
    faq = '<section id="faq"><h2><span class="num">08</span> Questions fréquentes</h2>' + "".join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(GUIDE_FAQ)) + "</section>"
    jsonld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in GUIDE_FAQ]}, ensure_ascii=False)
    cta = ('<div class="note">Prêt à essayer ? Crée ton compte avec le code promo <b>FFN</b> sur '
           '<a href="code-promo-1xbet.html">1xBet</a>, <a href="code-promo-melbet.html">Melbet</a> ou <a href="code-promo-paripesa.html">Paripesa</a> '
           'pour recevoir le bonus de bienvenue, puis commence petit avec mes <a href="pronostics.html">pronostics du jour</a>. '
           'Réservé aux 18 ans et plus. Ne mise que ce que tu peux te permettre de perdre : <a href="jeu-responsable.html">jeu responsable</a>.</div>')
    return head("Toutes les options de paris expliquées simplement | Cousin Marc",
        "1X2, double chance, handicap, plus/moins de buts, combiné, système, cash out… Toutes les options d'un bookmaker expliquées simplement, avec des exemples, pour débutants.",
        f"{BASE}/{GUIDE_SLUG}", extra=_GUIDE_CSS + f'<script type="application/ld+json">{jsonld}</script>', nav=nav_fr()) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">📖 Guide pour débutants · Mis à jour {MAJ_FR}</p>
<h1>Toutes les options de paris <span class="hl">expliquées simplement</span></h1>
<p class="sub">Tu ouvres 1xBet, Melbet ou Paripesa et tu ne comprends rien aux options ? Ici, chaque pari est expliqué avec des mots simples et un exemple de vrai match : ce que ça veut dire, quand tu gagnes, quand tu perds.</p>
<div class="gtoc">{toc}</div>
</div></header>
<main class="wrap">
{body}{calc}{errs}{faq}
{cta}
</main>
{footer_html()}
</body></html>"""

open(os.path.join(OUT, GUIDE_SLUG), "w", encoding="utf-8").write(guide_page()); written.append(GUIDE_SLUG); NEW_PAGES.append(GUIDE_SLUG)
open(os.path.join(OUT,HELP_SLUG_EN),"w",encoding="utf-8").write(help_page_en()); written.append(HELP_SLUG_EN)
open(os.path.join(OUT,AFFICHE_SLUG),"w",encoding="utf-8").write(affiche_page()); written.append(AFFICHE_SLUG)
for _m in MATCHS:
    open(os.path.join(OUT,_m["slug"]+".html"),"w",encoding="utf-8").write(match_page(_m)); written.append(_m["slug"]+".html")
    if _m.get("slug_en"):
        open(os.path.join(OUT,_m["slug_en"]+".html"),"w",encoding="utf-8").write(match_page_en(_m)); written.append(_m["slug_en"]+".html")
    if _m.get("slug_ar"):
        open(os.path.join(OUT,_m["slug_ar"]+".html"),"w",encoding="utf-8").write(match_page_ar(_m)); written.append(_m["slug_ar"]+".html")
# liste des matchs a venir pour le bot Telegram (message « Mes pronostics du jour » de 6h)
_now = datetime.datetime.now() - datetime.timedelta(days=1)
open(os.path.join(OUT, "matchs.json"), "w", encoding="utf-8").write(json.dumps(
    [{"d": f'{_m["dt"]:%Y-%m-%d}', "h": f'{_m["dt"]:%H:%M}', "comp": _m.get("competition", ""), "e1": _m["equipe1"], "e2": _m["equipe2"],
      "p": _m["pronostic"], "p_en": _m.get("pronostic_en") or "", "slug": _m["slug"], "slug_en": _m.get("slug_en", ""), "combine": bool(_m.get("combine")), "sp": sport_of(_m)}
     for _m in sorted(MATCHS, key=lambda x: x["dt"]) if not _m.get("resultat") and _m["dt"] > _now], ensure_ascii=False))
written.append("matchs.json")
# resultats des 7 derniers jours pour le bot (message « Résultats validés » dans le canal)
def _final_score(_m):
    _r = re.search(r"Score final\s*:\s*.*?(\d+)\s*-\s*(\d+)", _m.get("analyse", ""))
    return f"{_r.group(1)}-{_r.group(2)}" if _r else ""
_past = datetime.datetime.now() - datetime.timedelta(days=7)
open(os.path.join(OUT, "resultats.json"), "w", encoding="utf-8").write(json.dumps(
    [{"d": f'{_m["dt"]:%Y-%m-%d}', "h": f'{_m["dt"]:%H:%M}', "comp": _m.get("competition", ""), "e1": _m["equipe1"], "e2": _m["equipe2"],
      "p": _m["pronostic"], "p_en": _m.get("pronostic_en") or "", "res": _m["resultat"], "sc": _final_score(_m), "slug": _m["slug"], "slug_en": _m.get("slug_en", ""), "sp": sport_of(_m)}
     for _m in sorted(MATCHS, key=lambda x: x["dt"]) if _m.get("resultat") and _m["dt"] > _past], ensure_ascii=False))
written.append("resultats.json")
# ---------------------------------------------------------------- Page « Mon bilan en direct » (FR + EN), calculee depuis matchs.txt
BILAN_SLUG, BILAN_SLUG_EN = "bilan.html", "track-record.html"
_BILAN_CSS = """<style>
.bkpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:18px 0}
.bkpi div{background:var(--soft);border-radius:16px;padding:16px;text-align:center}
.bkpi b{display:block;font-size:30px;line-height:1.1;color:var(--gold)}
.bkpi span{font-size:14px;color:var(--ink2)}
.btab{width:100%;border-collapse:collapse;margin:10px 0 22px}
.btab th,.btab td{padding:10px 8px;border-bottom:1px solid rgba(128,128,128,.25);text-align:left;font-size:15px}
.btab td.n,.btab th.n{text-align:right;white-space:nowrap}
.bbar{height:8px;border-radius:6px;background:rgba(128,128,128,.25);overflow:hidden;min-width:70px}
.bbar i{display:block;height:100%;background:#16a34a}
.blast{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 20px}
.blast a{padding:6px 10px;border-radius:999px;background:var(--soft);font-size:14px;text-decoration:none;color:inherit}
@media(max-width:520px){.btab th,.btab td{padding:9px 4px;font-size:14px}.btab .bbar{display:none}.btab th:last-child{display:none}.bkpi b{font-size:26px}}
</style>"""

def _bilan_data():
    done = sorted([m for m in MATCHS if _RES_FR.get((m.get("resultat") or "").lower(), (0, ""))[1] in ("win", "lose")], key=lambda m: m["dt"])
    win = lambda m: _RES_FR[m["resultat"].lower()][1] == "win"
    def stat(ms):
        w = sum(1 for m in ms if win(m))
        return (w, len(ms), round(100 * w / len(ms)) if ms else 0)
    now = datetime.datetime.now()
    streak = 0
    for m in reversed(done):
        if win(m): streak += 1
        else: break
    best = cur = 0
    for m in done:
        cur = cur + 1 if win(m) else 0
        best = max(best, cur)
    def group(key):
        g = {}
        for m in done: g.setdefault(key(m), []).append(m)
        return sorted(((k, stat(v)) for k, v in g.items()), key=lambda x: -x[1][1])
    months = {}
    for m in done: months.setdefault((m["dt"].year, m["dt"].month), []).append(m)
    return {"all": stat(done), "d7": stat([m for m in done if m["dt"] >= now - datetime.timedelta(days=7)]),
            "d30": stat([m for m in done if m["dt"] >= now - datetime.timedelta(days=30)]), "streak": streak, "best": best,
            "sport": group(sport_of), "comp": group(lambda m: m.get("competition", "")),
            "month": [(k, stat(v)) for k, v in sorted(months.items(), reverse=True)],
            "last": [m for m in reversed(done) if win(m)][:12], "first": done[0]["dt"] if done else now}

def _bilan_rows(rows, label):
    return "".join(f'<tr><td>{html.escape(label(k))}</td><td class="n"><b>{s[0]}</b> / {s[1]}</td><td class="n">{s[2]} %</td>'
                   f'<td><div class="bbar"><i style="width:{s[2]}%"></i></div></td></tr>' for k, s in rows if s[1])

def bilan_page(lang="fr"):
    D = _bilan_data(); en = lang == "en"
    a, d7, d30 = D["all"], D["d7"], D["d30"]
    sp = {"foot": ("⚽ Football", "⚽ Football"), "basket": ("🏀 Basket (NBA)", "🏀 Basketball (NBA)"), "hockey": ("🏒 Hockey (NHL)", "🏒 Ice hockey (NHL)"), "tennis": ("🎾 Tennis", "🎾 Tennis")}
    first = f'{D["first"].day} {_MOIS_FR[D["first"].month-1]} {D["first"].year}' if not en else f'{_MOIS_EN[D["first"].month-1]} {D["first"].day}, {D["first"].year}'
    month_l = lambda k: (f"{_MOIS_EN[k[1]-1]} {k[0]}" if en else f"{_MOIS_FR[k[1]-1].capitalize()} {k[0]}")
    comp_l = lambda c: (COMP_L.get(c, {}).get("en", c) if en else c)
    tn = lambda t: (_team_l(t, "en") if en else t)
    last = "".join(f'<a href="{(m.get("slug_en") if en and m.get("slug_en") else m["slug"])}.html">✅ {html.escape(tn(m["equipe1"]))} – {html.escape(tn(m["equipe2"]))}</a>' for m in D["last"])
    T = {
      "title": "My Track Record: Every Prediction, Wins and Losses | Cousin Marc" if en else "Mon bilan en direct : tous mes pronostics, gagnés et perdus | Cousin Marc",
      "desc": (f"Cousin Marc's real track record: {a[0]} predictions won out of {a[1]} ({a[2]}%), by sport, competition and month. Updated automatically after every match."
               if en else f"Le vrai bilan de Cousin Marc : {a[0]} pronostics gagnés sur {a[1]} ({a[2]} %), par sport, par compétition et par mois. Mis à jour automatiquement après chaque match."),
      "eyebrow": "Transparency · updated after every match" if en else "Transparence · mis à jour après chaque match",
      "h1": 'My <span class="hl">track record</span>, live' if en else 'Mon <span class="hl">bilan</span> en direct',
      "intro": (f"Every prediction I post on this site is counted here, wins and losses, since {first}. Nothing is deleted: each prediction is published before kick-off, and its result is added after the match."
                if en else f"Tous les pronostics que je publie sur ce site sont comptés ici, les gagnés comme les perdus, depuis le {first}. Rien n'est effacé : chaque pronostic est publié avant le match, et son résultat est ajouté après."),
      "k": (("Won overall", "Last 7 days", "Last 30 days", "Current winning streak", "Best winning streak") if en
            else ("Gagnés au total", "7 derniers jours", "30 derniers jours", "Série de gagnés en cours", "Meilleure série de gagnés")),
      "hs": "By sport" if en else "Par sport", "hc": "By competition" if en else "Par compétition", "hm": "Month by month" if en else "Mois par mois",
      "th": (("", "Won", "Success rate", "") if en else ("", "Gagnés", "Réussite", "")),
      "hl": "Latest winning predictions" if en else "Derniers pronostics gagnés",
      "all": "See every finished match, wins and losses →" if en else "Voir tous les matchs terminés, gagnés et perdus →",
      "how_h": "How this record is calculated" if en else "Comment ce bilan est calculé",
      "how": (("Each prediction is posted on the site before the match, with my analysis.", "After the match, the official score and the result (won or lost) are added to the page.",
               "This page counts all of them automatically. Refunded bets are not counted.", "It covers my free predictions on this site, not the VIP tickets.")
              if en else ("Chaque pronostic est publié sur le site avant le match, avec mon analyse.", "Après le match, le score officiel et le résultat (gagné ou perdu) sont ajoutés sur la page.",
                          "Cette page les compte tous automatiquement. Les paris remboursés ne sont pas comptés.", "Elle concerne mes pronostics gratuits du site, pas les tickets VIP.")),
      "note": ("Past results do not guarantee future wins. Play responsibly." if en else "Les résultats passés ne garantissent pas les gains futurs. Joue de façon responsable."),
      "cta": "Today's predictions" if en else "Les pronostics du jour",
    }
    th = "".join(f'<th{" class=n" if i in (1, 2) else ""}>{x}</th>' for i, x in enumerate(T["th"]))
    tab = lambda rows, label: f'<table class="btab"><thead><tr>{th}</tr></thead><tbody>{_bilan_rows(rows, label)}</tbody></table>'
    kp = lambda s: f"{s[0]}/{s[1]}" if s[1] else "–"
    pron = "predictions.html" if en else "pronostics.html"
    return head(T["title"], T["desc"], f"{BASE}/{BILAN_SLUG_EN if en else BILAN_SLUG}", extra=_BILAN_CSS,
                nav=(nav_en(fr=BILAN_SLUG) if en else nav_fr(en=BILAN_SLUG_EN)), lang=lang,
                alternates=(f"{BASE}/{BILAN_SLUG}", f"{BASE}/{BILAN_SLUG_EN}")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">{T["eyebrow"]}</p>
<h1>{T["h1"]}</h1>
</div></header>
<main class="wrap legalbody">
<p>{T["intro"]}</p>
<div class="bkpi">
<div><b>{a[2]} %</b><span>{T["k"][0]} · {kp(a)}</span></div>
<div><b>{kp(d7)}</b><span>{T["k"][1]}{f" · {d7[2]} %" if d7[1] else ""}</span></div>
<div><b>{kp(d30)}</b><span>{T["k"][2]}{f" · {d30[2]} %" if d30[1] else ""}</span></div>
<div><b>{D["streak"]}</b><span>{T["k"][3]}</span></div>
<div><b>{D["best"]}</b><span>{T["k"][4]}</span></div>
</div>
<h2>{T["hs"]}</h2>
{tab(D["sport"], lambda k: sp.get(k, (k, k))[1 if en else 0])}
<h2>{T["hc"]}</h2>
{tab(D["comp"], comp_l)}
<h2>{T["hm"]}</h2>
{tab(D["month"], month_l)}
<h2>{T["hl"]}</h2>
<div class="blast">{last}</div>
<p><a href="{pron}#termines" style="color:var(--gold);font-weight:700">{T["all"]}</a></p>
<h2>{T["how_h"]}</h2>
<ul>{"".join(f"<li>{x}</li>" for x in T["how"])}</ul>
<p><a class="btn" href="{pron}">{T["cta"]}</a></p>
<div class="note">{T["note"]}</div>
</main>
{footer_html_en() if en else footer_html()}"""

open(os.path.join(OUT, BILAN_SLUG), "w", encoding="utf-8").write(bilan_page("fr")); written.append(BILAN_SLUG)
open(os.path.join(OUT, BILAN_SLUG_EN), "w", encoding="utf-8").write(bilan_page("en")); written.append(BILAN_SLUG_EN)
# ---------------------------------------------------------------- Page « Toutes les compétitions » : un onglet par compétition, même sans match
COMP_ALL_SLUG = {"fr": "competitions.html", "en": "all-competitions.html"}
# (groupe FR, groupe EN, [(nom FR = valeur du champ competition dans matchs.txt, nom EN, drapeau)])
COMP_CAT = [
 ("Sélections", "National teams", [("Éliminatoires CAN 2027", "AFCON 2027 qualifiers", "🌍"), ("Coupe d'Afrique des Nations 2027", "Africa Cup of Nations 2027", "🌍"), ("Ligue des nations UEFA", "UEFA Nations League", "🇪🇺"),
   ("Matchs amicaux", "International friendlies", "🤝"), ("Ligue des nations CONCACAF", "CONCACAF Nations League", "🌎")]),
 ("Coupes d'Europe", "European cups", [("Ligue des Champions", "Champions League", "⭐"), ("Ligue Europa", "Europa League", "🟠"), ("Ligue Conférence", "Conference League", "🟢")]),
 ("Grands championnats", "Top leagues", [("Premier League", "Premier League", "🇬🇧"), ("Liga", "La Liga", "🇪🇸"), ("Serie A", "Serie A", "🇮🇹"), ("Bundesliga", "Bundesliga", "🇩🇪"), ("Ligue 1", "Ligue 1", "🇫🇷")]),
 ("Deuxièmes divisions", "Second divisions", [("Championship", "Championship (England)", "🇬🇧"), ("Liga 2", "Segunda División (Spain)", "🇪🇸"), ("Serie B", "Serie B (Italy)", "🇮🇹"),
   ("2. Bundesliga", "2. Bundesliga (Germany)", "🇩🇪"), ("Ligue 2", "Ligue 2 (France)", "🇫🇷"), ("Liga Portugal 2", "Liga Portugal 2", "🇵🇹"), ("Eerste Divisie", "Eerste Divisie (Netherlands)", "🇳🇱")]),
 ("Autres championnats d'Europe", "Other European leagues", [("Eredivisie", "Eredivisie (Netherlands)", "🇳🇱"), ("Liga Portugal", "Liga Portugal", "🇵🇹"), ("Süper Lig", "Süper Lig (Turkey)", "🇹🇷"),
   ("Pro League", "Belgian Pro League", "🇧🇪"), ("Scottish Premiership", "Scottish Premiership", "🏴"), ("Super League Grèce", "Greek Super League", "🇬🇷"),
   ("Championnat d'Ukraine", "Ukrainian Premier League", "🇺🇦"), ("Championnat de Russie", "Russian Premier League", "🇷🇺"), ("Ekstraklasa", "Ekstraklasa (Poland)", "🇵🇱"),
   ("Bundesliga autrichienne", "Austrian Bundesliga", "🇦🇹"), ("Super League Suisse", "Swiss Super League", "🇨🇭"), ("Superliga Danemark", "Danish Superliga", "🇩🇰"),
   ("Allsvenskan", "Allsvenskan (Sweden)", "🇸🇪"), ("Eliteserien", "Eliteserien (Norway)", "🇳🇴")]),
 ("Afrique", "Africa", [("Ligue des champions CAF", "CAF Champions League", "🌍"), ("Coupe de la Confédération CAF", "CAF Confederation Cup", "🌍"),
   ("Elite One Cameroun", "Elite One (Cameroon)", "🇨🇲"), ("Ligue 1 Côte d'Ivoire", "Ivory Coast Ligue 1", "🇨🇮"), ("Ligue 1 Sénégal", "Senegal Ligue 1", "🇸🇳"),
   ("Championnat d'Égypte", "Egyptian Premier League", "🇪🇬"), ("Botola Pro Maroc", "Botola Pro (Morocco)", "🇲🇦"),
   ("Ligue 1 Algérie", "Algerian Ligue 1", "🇩🇿"), ("Ligue 1 Tunisie", "Tunisian Ligue 1", "🇹🇳"), ("Championnat d'Afrique du Sud", "South African Premiership", "🇿🇦"),
   ("NPFL Nigeria", "NPFL (Nigeria)", "🇳🇬"), ("Ghana Premier League", "Ghana Premier League", "🇬🇭"), ("Ligue 1 Bénin", "Benin Ligue 1", "🇧🇯"),
   ("Ligue 1 Burkina Faso", "Burkina Faso Ligue 1", "🇧🇫"), ("Championnat du Gabon", "Gabon National Championship", "🇬🇦"), ("Kenya Premier League", "Kenyan Premier League", "🇰🇪")]),
 ("Afrique : 2es divisions et coupes", "Africa: second divisions and cups", [("Ligue 2 Égypte", "Egyptian Second Division", "🇪🇬"), ("Ligue 2 Afrique du Sud", "South African Championship (2nd div.)", "🇿🇦"),
   ("Ligue 2 Algérie", "Algerian Ligue 2", "🇩🇿"), ("Botola 2 Maroc", "Botola 2 (Morocco)", "🇲🇦"), ("Ligue 2 Tunisie", "Tunisian Ligue 2", "🇹🇳"),
   ("Supercoupe CAF", "CAF Super Cup", "🌍"), ("CHAN", "African Nations Championship (CHAN)", "🌍"), ("Coupe d'Égypte", "Egypt Cup", "🇪🇬"),
   ("Coupe de la Ligue égyptienne", "Egyptian League Cup", "🇪🇬"), ("Coupe d'Algérie", "Algerian Cup", "🇩🇿"), ("Coupe du Trône", "Moroccan Throne Cup", "🇲🇦"),
   ("Coupe de Tunisie", "Tunisian Cup", "🇹🇳"), ("Nedbank Cup", "Nedbank Cup (South Africa)", "🇿🇦"), ("Carling Knockout", "Carling Knockout (South Africa)", "🇿🇦"),
   ("Coupe du Ghana", "Ghana FA Cup", "🇬🇭"), ("Coupe du Kenya", "Kenya FA Cup", "🇰🇪")]),
 ("Amériques", "Americas", [("MLS", "MLS (USA)", "🇺🇸"), ("Brasileirão", "Brasileirão (Brazil)", "🇧🇷"), ("Liga argentine", "Argentine Liga", "🇦🇷"), ("Liga MX", "Liga MX (Mexico)", "🇲🇽"),
   ("Copa Libertadores", "Copa Libertadores", "🌎"), ("Copa Sudamericana", "Copa Sudamericana", "🌎"), ("Ligue des champions CONCACAF", "CONCACAF Champions Cup", "🌎")]),
 ("Asie et Océanie", "Asia and Oceania", [("J1 League", "J1 League (Japan)", "🇯🇵"), ("K League 1", "K League 1 (South Korea)", "🇰🇷"), ("Saudi Pro League", "Saudi Pro League", "🇸🇦"),
   ("Ligue des champions AFC", "AFC Champions League Elite", "🌏"), ("Chinese Super League", "Chinese Super League", "🇨🇳"), ("Indian Super League", "Indian Super League", "🇮🇳"), ("A-League", "A-League (Australia)", "🇦🇺")]),
 ("Coupes nationales", "Domestic cups", [("FA Cup", "FA Cup", "🇬🇧"), ("Carabao Cup", "Carabao Cup (League Cup)", "🇬🇧"), ("Copa del Rey", "Copa del Rey", "🇪🇸"), ("Supercoupe d'Espagne", "Spanish Super Cup", "🇪🇸"),
   ("Coupe de France", "Coupe de France", "🇫🇷"), ("Coppa Italia", "Coppa Italia", "🇮🇹"), ("DFB-Pokal", "DFB-Pokal (German Cup)", "🇩🇪")]),
 ("Autres sports", "Other sports", [("NBA", "NBA", "🏀"), ("NHL", "NHL (ice hockey)", "🏒"), ("MLB", "MLB (baseball)", "⚾"), ("NFL", "NFL (American football)", "🏈"), ("Tennis", "Tennis", "🎾")]),
]
for _g in COMP_CAT:
    for _fr, _en, _fl in _g[2]:
        COMP_L.setdefault(_fr, {}).setdefault("en", _en)
        COMP_L[_fr].setdefault("es", _en)
COMP_LOGO = {"Éliminatoires CAN 2027": "logos/comp-caf-nations.webp", "Ligue des nations UEFA": "logos/comp-uefa-nations.webp", "Matchs amicaux": "logos/comp-fifa-friendly.webp", "Ligue des nations CONCACAF": "logos/comp-concacaf-nations-league.webp", "Ligue des Champions": "logos/comp-uefa-champions.webp", "Ligue Europa": "logos/comp-uefa-europa.webp", "Ligue Conférence": "logos/comp-uefa-europa-conf.webp", "Premier League": "logos/comp-eng-1.webp", "Liga": "logos/comp-esp-1.webp", "Serie A": "logos/comp-ita-1.webp", "Bundesliga": "logos/comp-ger-1.webp", "Ligue 1": "logos/comp-fra-1.webp", "Championship": "logos/comp-eng-2.webp", "Liga 2": "logos/comp-esp-2.webp", "Serie B": "logos/comp-ita-2.webp", "2. Bundesliga": "logos/comp-ger-2.webp", "Ligue 2": "logos/comp-fra-2.webp", "Liga Portugal 2": "logos/comp-por-2.webp", "Eerste Divisie": "logos/comp-ned-2.webp", "Eredivisie": "logos/comp-ned-1.webp", "Liga Portugal": "logos/comp-por-1.webp", "Süper Lig": "logos/comp-tur-1.webp", "Pro League": "logos/comp-bel-1.webp", "Scottish Premiership": "logos/comp-sco-1.webp", "Super League Grèce": "logos/comp-gre-1.webp", "Championnat d'Ukraine": "logos/comp-ukr-1.webp", "Championnat de Russie": "logos/comp-rus-1.webp", "Ekstraklasa": "logos/comp-pol-1.webp", "Bundesliga autrichienne": "logos/comp-aut-1.webp", "Super League Suisse": "logos/comp-sui-1.webp", "Superliga Danemark": "logos/comp-den-1.webp", "Allsvenskan": "logos/comp-swe-1.webp", "Eliteserien": "logos/comp-nor-1.webp", "Ligue des champions CAF": "logos/comp-caf-champions.webp", "Coupe de la Confédération CAF": "logos/comp-caf-confed.webp", "Championnat d'Égypte": "logos/comp-egy-1.webp", "Championnat d'Afrique du Sud": "logos/comp-rsa-1.webp", "MLS": "logos/comp-usa-1.webp", "Brasileirão": "logos/comp-bra-1.webp", "Liga argentine": "logos/comp-arg-1.webp", "Liga MX": "logos/comp-mex-1.webp", "J1 League": "logos/comp-jpn-1.webp", "K League 1": "logos/comp-kor-1.webp", "Saudi Pro League": "logos/comp-ksa-1.webp", "A-League": "logos/comp-aus-1.webp", "NBA": "logos/comp-nba.webp", "Tennis": "logos/comp-atp.webp"}
for _lang in (("fr", "en") if DIRECT_ACTIF else ()):
    open(os.path.join(OUT, DIRECT_SLUG[_lang] + ".html"), "w", encoding="utf-8").write(direct_page(_lang)); written.append(DIRECT_SLUG[_lang] + ".html"); NEW_PAGES.append(DIRECT_SLUG[_lang] + ".html")
def comp_logo(c, size=40):
    src = COMP_LOGO.get(c)
    if not src:
        return ""
    return f'<span class="clogo"><img src="{src}" alt="Logo {html.escape(c)}" width="{size}" height="{size}" loading="lazy" decoding="async"></span>'
_COMP_CSS = """<style>
.cgroup{margin:26px 0 8px;font-size:20px}
.cgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px}
.ccard{display:flex;align-items:center;gap:12px;text-decoration:none;color:var(--ink);background:var(--soft);border:1px solid var(--line);border-radius:16px;padding:12px 14px;cursor:pointer}
.ccard:hover,.ccard.on{border-color:#f59e0b;box-shadow:0 6px 18px rgba(245,158,11,.25)}
.ccard .fl{font-size:28px;line-height:1}
.ccard b{display:block;font-size:15px;line-height:1.2}
.ccard small{display:block;font-size:13px;color:var(--muted);margin-top:2px}
.ccard.has small{color:#16a34a;font-weight:700}
.cmpsec{margin:30px 0}
.js .cmpsec{display:none}.js .cmpsec.on{display:block}
.cmpempty{background:var(--soft);border-radius:16px;padding:20px;text-align:center;color:var(--ink2)}
.nextall{margin-top:8px}
</style>"""
_COMP_T = {
 "fr": {"title": "Toutes les compétitions : pronostics foot, NBA, tennis | Cousin Marc", "desc": "Toutes les compétitions suivies par Cousin Marc : sélections, coupes d'Europe, championnats, deuxièmes divisions. Clique sur une compétition pour voir ses matchs et ses résultats.",
        "eyebrow": "Pronostics", "h1": 'Toutes les <span class="hl">compétitions</span>', "sub": "Clique sur une compétition pour voir ses matchs.", "next": "Les prochains matchs", "none": "Pas de match programmé pour l'instant : la saison est en pause ou son calendrier n'est pas encore publié par la ligue. Les matchs et mes pronostics apparaîtront ici automatiquement dès leur publication.",
        "n1": "1 match à venir", "nn": "{n} matchs à venir", "q_lab": "Rechercher une compétition", "q_ph": "Ex. : Premier League, NBA, Cameroun", "q_reset": "Réinitialiser", "q_none": "Aucune compétition ne correspond à ta recherche.", "q_n1": "1 compétition", "q_nn": "{n} compétitions", "soon": "Bientôt", "up": "À venir", "last": "Derniers résultats", "all": "Tous mes pronostics", "allhref": "pronostics.html", "lang": "fr"},
 "en": {"title": "All competitions: football, NBA and tennis predictions | Cousin Marc", "desc": "Every competition followed by Cousin Marc: national teams, European cups, leagues and second divisions. Tap a competition to see its games and results.",
        "eyebrow": "Predictions", "h1": 'All <span class="hl">competitions</span>', "sub": "Tap a competition to see its games.", "next": "Next games", "none": "No game scheduled for now: the season is on a break or the league has not published its fixtures yet. Games and my predictions will appear here automatically as soon as they are published.",
        "n1": "1 game coming up", "nn": "{n} games coming up", "q_lab": "Search for a competition", "q_ph": "e.g. Premier League, NBA, Cameroon", "q_reset": "Reset", "q_none": "No competition matches your search.", "q_n1": "1 competition", "q_nn": "{n} competitions", "soon": "Coming soon", "up": "Coming up", "last": "Latest results", "all": "All my predictions", "allhref": "predictions.html", "lang": "en"},
}
def comps_page(lang):
    T = _COMP_T[lang]; es = html.escape
    now = datetime.datetime.now()
    seen = {c for g in COMP_CAT for c in (x[0] for x in g[2])}
    cat = [(g[0 if lang == "fr" else 1], g[2]) for g in COMP_CAT]
    extra = sorted({m.get("competition") for m in MATCHS if m.get("competition")} - seen)
    if extra: cat.append(("Autres" if lang == "fr" else "Others", [(c, COMP_L.get(c, {}).get("en", c), "🏆") for c in extra]))
    def ups(comp): return sorted([m for m in _comp_ms(comp) if not m.get("resultat") and m["dt"] >= now - datetime.timedelta(hours=3)], key=lambda m: m["dt"])
    def lastres(comp): return sorted([m for m in _comp_ms(comp) if m.get("resultat")], key=lambda m: m["dt"], reverse=True)[:6]
    slug_of = lambda c: "c-" + re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", COMP_L.get(c, {}).get("en", c)).encode("ascii", "ignore").decode().lower()).strip("-")
    grids, secs = "", ""
    for gname, items in cat:
        cards = ""
        for fr, en, fl in items:
            u = ups(fr); cu = cal_up(fr); n = len(u) + len(cu); nm = fr if lang == "fr" else en
            st = (T["n1"] if n == 1 else T["nn"].format(n=n)) if n else T["soon"]
            q = es(" ".join({_cal_slug(x).replace("-", " ") for x in (fr, en, COMP_L.get(fr, {}).get("en", en))}))
            cards += f'<a class="ccard{" has" if n else ""}" href="#{slug_of(fr)}" data-t="{slug_of(fr)}" data-q="{q}">{comp_logo(fr) or f'<span class="clogo clogo-fb" aria-hidden="true"><span class="fl">{fl}</span></span>'}<span><b>{es(nm)}</b><small>{st}</small></span></a>'
            body = ""
            if u: body += f'<h3>{T["up"]}</h3>{_grid(u, lang)}'
            if cu: body += (f'<h3>{_CAL_T[lang]["cal"]}</h3>' if u else "") + cal_section(fr, lang, limit=10)
            lr = lastres(fr)
            if lr: body += f'<h3>{T["last"]}</h3>{_grid(lr, lang)}'
            if not body: body = f'<div class="cmpempty">{T["none"]}</div>'
            link = ""
            if comp_page_ok(fr): link = f'<p><a href="{COMP_PAGES[fr][0 if lang == "fr" else 1]}.html" style="color:var(--gold);font-weight:700">{T["all"]} {es(nm)} →</a></p>'
            secs += f'<section class="cmpsec" id="{slug_of(fr)}"><h2>{comp_logo(fr, 48) or f'<span class="clogo clogo-fb" aria-hidden="true"><span class="fl">{fl}</span></span>'} {es(nm)}</h2>{body}{link}</section>'
        grids += f'<h2 class="cgroup">{es(gname)}</h2><div class="cgrid">{cards}</div>'
    nxt = sorted([m for m in MATCHS if not m.get("resultat") and m["dt"] >= now - datetime.timedelta(hours=3)], key=lambda m: m["dt"])[:12]
    nxth = f'<section class="nextall"><h2>{T["next"]}</h2>{_grid(nxt, lang)}</section>' if nxt else ""
    slug = COMP_ALL_SLUG[lang]
    nav = nav_fr(en=COMP_ALL_SLUG["en"]) if lang == "fr" else nav_en(fr=COMP_ALL_SLUG["fr"])
    foot = footer_html() if lang == "fr" else footer_html_en()
    js = ('<script>(function(){document.documentElement.classList.add("js");var cs=document.querySelectorAll(".cmpsec"),cc=document.querySelectorAll(".ccard");'
          'function show(id){cs.forEach(function(s){s.classList.toggle("on",s.id===id)});cc.forEach(function(c){c.classList.toggle("on",c.getAttribute("data-t")===id)});'
          'var e=document.getElementById(id);if(e)e.scrollIntoView({behavior:"smooth",block:"start"})}'
          'cc.forEach(function(c){c.addEventListener("click",function(ev){ev.preventDefault();var id=c.getAttribute("data-t");history.replaceState(null,"","#"+id);show(id)})});'
          'if(location.hash&&document.getElementById(location.hash.slice(1)))show(location.hash.slice(1))})();</script>')
    search = (f'<div class="csearch" role="search"><label for="cq">{T["q_lab"]}</label><div class="csrow">'
              f'<input id="cq" type="search" autocomplete="off" enterkeyhint="search" placeholder="{es(T["q_ph"])}" aria-describedby="cqn">'
              f'<button type="button" class="cqr" hidden>{T["q_reset"]}</button></div><p id="cqn" class="cqn" aria-live="polite"></p>'
              f'<div class="cmpempty" id="cqe" hidden>{T["q_none"]} <button type="button" class="cqr">{T["q_reset"]}</button></div></div>')
    js += ('<script>(function(){var q=document.getElementById("cq");if(!q)return;var cards=[].slice.call(document.querySelectorAll(".ccard")),grids=[].slice.call(document.querySelectorAll(".cgrid")),'
           'n=document.getElementById("cqn"),e=document.getElementById("cqe"),rs=[].slice.call(document.querySelectorAll(".cqr")),L=' + json.dumps({"n1": T["q_n1"], "nn": T["q_nn"]}, ensure_ascii=False) + ';'
           'function nz(x){return (x||"").normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]+/g," ").trim()}'
           'function go(){var v=nz(q.value),w=v?v.split(" "):[],k=0;cards.forEach(function(c){var t=(c.getAttribute("data-q")+" "+nz(c.querySelector("b").textContent)).split(" "),ok=w.every(function(x){return t.some(function(y){return y.indexOf(x)===0})});c.hidden=!ok;if(ok)k++});'
           'grids.forEach(function(g){var vis=g.querySelector(".ccard:not([hidden])");g.hidden=!vis;if(g.previousElementSibling)g.previousElementSibling.hidden=!vis});'
           'rs.forEach(function(b){if(!b.closest("#cqe"))b.hidden=!v});e.hidden=k>0;n.textContent=v?(k===1?L.n1:L.nn.replace("{n}",k)):""}'
           'function raz(){q.value="";go();q.focus()}'
           'q.addEventListener("input",go);q.addEventListener("keydown",function(ev){if(ev.key==="Escape"){raz()}});rs.forEach(function(b){b.addEventListener("click",raz)})})();</script>')
    return head(T["title"], T["desc"], f"{BASE}/{slug}", extra=_COMP_CSS + _CAL_CSS, nav=nav, lang=lang, show_youtube=False,
                alternates=(f"{BASE}/{COMP_ALL_SLUG['fr']}", f"{BASE}/{COMP_ALL_SLUG['en']}")) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">{T["eyebrow"]}</p>
<h1>{T["h1"]}</h1>
<p>{T["sub"]}</p>
</div></header>
<main class="wrap">
{search}
{grids}
{secs}
{nxth}
</main>
{video_block(lang)}
{foot}
{js}"""

for _lg in ("fr", "en"):
    open(os.path.join(OUT, COMP_ALL_SLUG[_lg]), "w", encoding="utf-8").write(comps_page(_lg)); written.append(COMP_ALL_SLUG[_lg])
def gains_page(lang):
    L = GAINS_L[lang]
    imgs = "".join(f'<figure class="gcard"><img src="{f}" alt="{html.escape(m)} : ticket gagnant {paid}" loading="lazy" decoding="async">'
                   f'<figcaption><b>{html.escape(m)}</b><span>{L["odds"]} {c}{" · LIVE" if live else ""}</span>{f"<strong>✅ {paid}</strong>" if paid else ""}</figcaption></figure>'
                   for f, m, c, live, paid in VIP_PROOFS if os.path.exists(os.path.join(OUT, f)))
    navs = {"fr": nav_fr(en=GAINS_SLUG["en"], es=GAINS_SLUG["es"], ar=GAINS_SLUG["ar"]), "en": nav_en(fr=GAINS_SLUG["fr"], es=GAINS_SLUG["es"], ar=GAINS_SLUG["ar"]),
            "es": nav_es(fr=GAINS_SLUG["fr"], en=GAINS_SLUG["en"], ar=GAINS_SLUG["ar"]), "ar": nav_ar(fr=GAINS_SLUG["fr"], en=GAINS_SLUG["en"], es=GAINS_SLUG["es"])}
    foot = {"fr": footer_html, "en": footer_html_en, "es": footer_html_es, "ar": footer_html_ar}[lang]
    return head(L["title"], L["desc"], f"{BASE}/{GAINS_SLUG[lang]}", nav=navs[lang], lang=lang,
                alternates=(f"{BASE}/{GAINS_SLUG['fr']}", f"{BASE}/{GAINS_SLUG['en']}", f"{BASE}/{GAINS_SLUG['es']}", f"{BASE}/{GAINS_SLUG['ar']}")) + f"""
<header class="hero hero-photo hero-gains"><div class="wrap">
<p class="eyebrow">{L["eyebrow"]}</p>
<h1>{L["h1"]}</h1>
</div></header>
<main class="wrap">
<div class="gwall">{imgs}</div>
<div class="gvip"><div><b>{L["vip"]}</b><span>{L["vipsub"]}</span></div><a class="cta" href="{VIP_SLUG[lang]}#paiement">⭐ VIP →</a></div>
</main>
{foot()}"""


# ---------------------------------------------------------------- Page « Codes promo » (4 langues) : seulement les bookmakers, leurs codes et les tutos vidéo
CODES_L = {
 "fr": {"title": "Codes promo bookmakers 2026 : FFN et tous mes codes | Cousin Marc", "desc": "Tous les codes promo de Cousin Marc pour 1xBet, Melbet, Paripesa, Linebet, Megapari et les autres : copie le code, inscris-toi et récupère ton bonus de bienvenue.",
        "eyebrow": "Codes promo 2026", "h1": 'Mes codes <span class="hl">promo</span>', "sub": "Copie le code, inscris-toi avec le bouton, ton bonus de bienvenue est activé au premier dépôt.",
        "vids": "Mes tutos vidéo", "vsub": "Regarde avant de t'inscrire : tout est expliqué pas à pas.", "v": [("EnBk9p_Akvc", "Comment s'inscrire avec le code promo"), ("ogsHWfjycBE", "Comment retirer ses gains"), ("_ZuV0yzf95g", "Télécharger WinWin et créer son compte")],
        "steps": ["Copie le code", "Clique sur « S'inscrire »", "Colle le code à l'inscription"]},
 "en": {"title": "Bookmaker promo codes 2026: FFN and all my codes | Cousin Marc", "desc": "All of Cousin Marc's promo codes for 1xBet, Melbet, Paripesa, Linebet, Megapari and more: copy the code, sign up and claim your welcome bonus.",
        "eyebrow": "Promo codes 2026", "h1": 'My promo <span class="hl">codes</span>', "sub": "Copy the code, sign up with the button, your welcome bonus is activated on your first deposit.",
        "vids": "My video tutorials", "vsub": "Watch before you sign up: everything step by step.", "v": [("mb_spbpV_0s", "How to register with the promo code"), ("ogsHWfjycBE", "How to withdraw your winnings")],
        "steps": ["Copy the code", "Tap “Sign up”", "Paste the code when registering"]},
 "es": {"title": "Códigos promocionales de casas de apuestas 2026: FFN | Cousin Marc", "desc": "Todos los códigos promocionales de Cousin Marc para 1xBet, Melbet, Paripesa, Linebet, Megapari y más: copia el código, regístrate y recibe tu bono de bienvenida.",
        "eyebrow": "Códigos 2026", "h1": 'Mis códigos <span class="hl">promocionales</span>', "sub": "Copia el código, regístrate con el botón y tu bono de bienvenida se activa con el primer depósito.",
        "vids": "Mis tutoriales en vídeo", "vsub": "Míralos antes de registrarte: todo paso a paso.", "v": [("EnBk9p_Akvc", "Cómo registrarse con el código promocional"), ("ogsHWfjycBE", "Cómo retirar tus ganancias")],
        "steps": ["Copia el código", "Pulsa «Registrarse»", "Pega el código al registrarte"]},
 "ar": {"title": "الرموز الترويجية لمواقع المراهنات 2026: FFN | Cousin Marc", "desc": "كل الرموز الترويجية من Cousin Marc لمواقع 1xBet وMelbet وParipesa وLinebet وMegapari وغيرها: انسخ الرمز وسجّل واحصل على مكافأة الترحيب.",
        "eyebrow": "الرموز الترويجية 2026", "h1": 'رموزي <span class="hl">الترويجية</span>', "sub": "انسخ الرمز، سجّل عبر الزر، وتتفعّل مكافأة الترحيب مع أول إيداع.",
        "vids": "شروحاتي بالفيديو", "vsub": "شاهدها قبل التسجيل: كل شيء خطوة بخطوة.", "v": [("EnBk9p_Akvc", "كيفية التسجيل بالرمز الترويجي"), ("ogsHWfjycBE", "كيفية سحب الأرباح")],
        "steps": ["انسخ الرمز", "اضغط «التسجيل»", "الصق الرمز عند التسجيل"]},
}

def codes_page(lang):
    C, T = CODES_L[lang], HOME_T[lang]
    day = {"fr": f"{_NOW.day} {_MOIS_FR[_NOW.month-1]} {_NOW.year}", "en": f"{_MOIS_EN[_NOW.month-1]} {_NOW.day}, {_NOW.year}",
           "es": f"{_NOW.day} de {_MOIS_ES[_NOW.month-1]} de {_NOW.year}", "ar": f"{_NOW.day} {_MOIS_AR[_NOW.month-1]} {_NOW.year}"}[lang]
    cards = ""
    for i, b in enumerate(BOOKMAKERS, 1):
        cards += (f'<article class="codecard"><span class="ccrank">#{i}</span>'
                  f'<div class="cchead">{bk_logo(b, size=48)}<div><b translate="no">{b["name"]}</b><span>{home_bonus(b, lang)}</span></div></div>'
                  f'<div class="cccode"><span translate="no">{b["code"]}</span><button class="copybtn-mini" aria-label="{T["copy_aria"]} {b["code"]}" onclick="copyCode(this,\'{b["code"]}\')">{T["copy"]}</button></div>'
                  f'<div class="ccact"><a class="cta" href="{b["site"]}" rel="sponsored nofollow">{joinlab(b,lang,T["join"])}</a>'
                  f'<a class="cta alt" href="{_home_slug(b, lang)}.html">{T["guide"]} <span translate="no">{b["name"]}</span></a></div></article>')
    steps = "".join(f'<li><b>{k}</b>{t}</li>' for k, t in enumerate(C["steps"], 1))
    vids = "".join(f'<figure class="cvid"><div class="video yt-facade" data-yt="{v}" data-yt-title="{html.escape(t)}" role="button" tabindex="0" aria-label="{html.escape(t)}">'
                   f'<img src="yt/{v}.webp" alt="{html.escape(t)} : tuto Cousin Marc" width="480" height="360" loading="lazy"><span class="ytf-play" aria-hidden="true">▶</span></div>'
                   f'<figcaption>{html.escape(t)}</figcaption></figure>' for v, t in C["v"])
    navs = {"fr": nav_fr(en=CODES_SLUG["en"], es=CODES_SLUG["es"], ar=CODES_SLUG["ar"]), "en": nav_en(fr=CODES_SLUG["fr"], es=CODES_SLUG["es"], ar=CODES_SLUG["ar"]),
            "es": nav_es(fr=CODES_SLUG["fr"], en=CODES_SLUG["en"], ar=CODES_SLUG["ar"]), "ar": nav_ar(fr=CODES_SLUG["fr"], en=CODES_SLUG["en"], es=CODES_SLUG["es"])}
    foot = {"fr": footer_html, "en": footer_html_en, "es": footer_html_es, "ar": footer_html_ar}[lang]
    return head(C["title"], C["desc"], f"{BASE}/{CODES_SLUG[lang]}", nav=navs[lang], lang=lang,
                alternates=tuple(f"{BASE}/{CODES_SLUG[k]}" for k in ("fr", "en", "es", "ar"))) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">{C["eyebrow"].replace("{d}", day)}</p>
<h1>{C["h1"]}</h1>
<p class="sub">{C["sub"]}</p>
<ol class="csteps">{steps}</ol>
</div></header>
<main class="wrap codesmain">
<div class="codegrid">{cards}</div>
<section class="cvids"><h2>{C["vids"]}</h2><p>{C["vsub"]}</p><div class="cvgrid">{vids}</div></section>
</main>
{foot()}"""

for _lg in ("fr", "en", "es", "ar"):
    open(os.path.join(OUT, CODES_SLUG[_lg]), "w", encoding="utf-8").write(codes_page(_lg)); written.append(CODES_SLUG[_lg])
for _lg in ("fr", "en", "es", "ar"):   # « Mes gains » est maintenant la page Résultats (redirection 301 plus bas)
    _gp = os.path.join(OUT, GAINS_SLUG[_lg])
    if os.path.exists(_gp): os.remove(_gp)
# ---------------------------------------------------------------- Page de vente du livre « Analyser un match comme Cousin Marc »
LIVRE_SLUG = "livre-analyse-match.html"
PROMO_FIN = "31 décembre 2027"
LIVRE_PRIX_FCFA, LIVRE_PRIX_USD = "80 000", "135"
_LIVRE_CSS = """<style>
.lvh{display:grid;grid-template-columns:1fr;gap:22px;align-items:center}
@media(min-width:760px){.lvh{grid-template-columns:230px 1fr}}
.lvcover{background:#0b1a3a;color:#fff;border-radius:14px;padding:22px 18px;box-shadow:0 14px 34px rgba(0,0,0,.28);max-width:230px;margin:0 auto}
.lvcover small{color:#e0a800;letter-spacing:1.5px;font-size:12px;font-weight:700;text-transform:uppercase}
.lvcover b{display:block;font-size:22px;line-height:1.15;margin:8px 0 10px;color:#fff!important}
.lvcover b span{color:#e0a800!important}
.lvcover i{font-style:normal;font-size:13px;color:#c9d3ea}
.lvprice{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 12px;margin:14px 0}
.lvprice b{font-size:36px;color:var(--gold);line-height:1}
.lvprice span{color:var(--ink2)}
.lvgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0}
.lvgrid div{background:var(--soft);border-radius:14px;padding:14px 16px}
.lvgrid b{display:block;margin-bottom:4px}
.lvpay{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:12px 0}
.lvpay div{background:var(--soft);border-radius:14px;padding:14px 16px}
.lvpay b{display:block}
.lvpay code{display:block;margin-top:6px;word-break:break-all;font-size:15px}
</style>"""

def livre_page():
    toc = ["Ce qu'est un pronostic (et ce qu'il n'est pas)", "Comprendre les cotes : probabilité, marge du bookmaker, « value »", "Mes 7 étapes d'analyse d'un match",
           "Choisir le bon type de pari (victoire, double chance, buts, handicap)", "Donner ta propre probabilité", "La gestion de la mise (bankroll) : 1 à 3 % par pari",
           "Les combinés : le piège de la grosse cote", "NBA et tennis : les mêmes idées, des détails différents",
           "Trois analyses complètes (deux gagnées, une perdue)", "Les 12 erreurs classiques", "Ton carnet de paris", "Jeu responsable",
           "Annexes : fiche d'analyse à imprimer, carnet de paris, mini-lexique"]
    toc_html = "".join(f"<li>{t}</li>" for t in toc)
    faq = [("Est-ce que ce livre garantit des gains ?", "Non, et aucun livre honnête ne peut le faire. Les paris comportent toujours un risque de perte. Ce guide t'apprend à analyser, à comprendre les cotes et à protéger ton argent."),
           ("Je suis débutant, est-ce pour moi ?", "Oui. Tout est expliqué simplement, avec des exemples chiffrés. Il n'y a besoin d'aucune connaissance en mathématiques au-delà de la division et de la multiplication."),
           ("Dans quel format est le livre ?", "Un fichier PDF, lisible sur téléphone, tablette ou ordinateur, avec une fiche d'analyse et un carnet de paris à imprimer."),
           ("Comment je reçois le livre ?", "Tu paies par Mobile Money ou en crypto, tu m'envoies la capture sur Telegram, et je t'envoie le PDF dès que j'ai vérifié le paiement."),
           ("Le livre est-il en anglais aussi ?", "Pas encore. Cette première édition est en français."),
           ("Quel est le prix du livre ?", f"Le prix promo est de {LIVRE_PRIX_FCFA} FCFA jusqu'au {PROMO_FIN} (≈ {LIVRE_PRIX_USD} $ en crypto). Il reflète plusieurs années d'expérience et des analyses détaillées."),
           ("Y a-t-il un remboursement ?", "C'est un produit numérique livré tout de suite : il n'est pas remboursable une fois envoyé. Lis bien l'extrait et le sommaire avant d'acheter.")]
    jsonld = json.dumps({"@context": "https://schema.org", "@type": "Book", "name": "Analyser un match comme Cousin Marc", "author": {"@type": "Person", "name": "Cousin Marc"},
                         "inLanguage": "fr", "bookFormat": "https://schema.org/EBook", "numberOfPages": 26,
                         "description": "Guide pratique : comprendre les cotes, analyser un match en 7 étapes, choisir son pari et gérer sa mise.",
                         "offers": {"@type": "Offer", "price": LIVRE_PRIX_FCFA.replace(" ", ""), "priceCurrency": "XAF", "availability": "https://schema.org/InStock", "url": f"{BASE}/{LIVRE_SLUG}"}},
                        ensure_ascii=False)
    jsonld_faq = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}, ensure_ascii=False)
    faq_html = "".join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(faq))
    momo = "".join(f'<div><b>{n}</b><span class="small">{ben}</span><code translate="no">{aff}</code></div>' for n, aff, _c, ben, _col, _l in MOMO)
    usdt = CRYPTOS[0]
    return head("Livre : Analyser un match comme Cousin Marc (guide PDF) | Cousin Marc",
        "Mon guide PDF : comprendre les cotes, analyser un match en 7 étapes, choisir ton pari et gérer ta mise. Exemples réels, fiche d'analyse et carnet de paris. 80 000 FCFA (prix promo).",
        f"{BASE}/{LIVRE_SLUG}", extra=_LIVRE_CSS + f'<script type="application/ld+json">{jsonld}</script><script type="application/ld+json">{jsonld_faq}</script>',
        nav=nav_fr(), lang="fr") + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Nouveau · guide PDF</p>
<div class="lvh">
<div class="lvcover"><img src="livre-cv-analyse.webp" alt="Livre : Analyser un match comme Cousin Marc" width="420" height="560" style="width:100%;height:auto;display:block;border-radius:10px"><small>Guide pratique · 2026</small><b>Analyser un match comme <span>Cousin Marc</span></b><i>Ma méthode en 7 étapes · exemples réels</i></div>
<div>
<h1>Analyser un match <span class="hl">comme Cousin Marc</span></h1>
<p>Ma méthode, étape par étape, pour choisir un pronostic, comprendre les cotes et gérer ta mise sans te faire plumer. Les mêmes étapes que j'utilise pour mes analyses publiées sur ce site.</p>
<div class="lvprice"><b>{LIVRE_PRIX_FCFA} FCFA</b><span>≈ {LIVRE_PRIX_USD} $ en crypto · PDF · paiement unique · prix promo jusqu'au {PROMO_FIN}</span></div>
<div class="btnrow" style="justify-content:flex-start;margin-top:14px"><a class="cta" href="#payer">Obtenir le livre</a><a class="cta alt" href="#sommaire">Voir le sommaire</a></div>
</div></div>
</div></header>
<main class="wrap legalbody">
<div class="note" style="margin-top:0"><b>Honnêteté d'abord :</b> ce livre ne promet aucun gain et ne contient pas de « méthode secrète ». Il t'apprend à réfléchir avant de parier et à protéger ton argent. Les paris comportent un risque de perte.</div>

<h2>Ce que tu vas apprendre</h2>
<div class="lvgrid">
<div><b>🔢 Lire une cote</b>Transformer une cote en probabilité, comprendre la marge du bookmaker et repérer un pari qui a de la valeur.</div>
<div><b>🧭 Analyser en 7 étapes</b>Contexte, forme à domicile et à l'extérieur, attaque et défense, absents, confrontations, marché, probabilité.</div>
<div><b>🎯 Bien choisir son pari</b>Victoire, double chance, les deux équipes marquent, plus ou moins de buts, handicap : quand utiliser lequel.</div>
<div><b>💰 Gérer sa mise</b>Ta bankroll, la règle des 1 à 3 %, pourquoi on perd sur une mauvaise série et comment l'éviter.</div>
<div><b>🧮 Comprendre les combinés</b>Pourquoi trois bons pronostics à 70 % ne passent qu'une fois sur trois, et comment jouer les combinés sans te ruiner.</div>
<div><b>📓 Tenir un carnet</b>La fiche d'analyse et le carnet de paris à imprimer, pour savoir si tu progresses vraiment.</div>
</div>

<h2 id="sommaire">Le sommaire</h2>
<ol>{toc_html}</ol>

<h2>Un extrait : la « value », le seul vrai secret</h2>
<div class="note"><p>Un pari a de la valeur quand <b>la probabilité que tu estimes est plus grande que celle de la cote</b>. La formule : <b>Valeur = (ta probabilité × la cote) − 1</b>.</p>
<p>Exemple : tu penses qu'une équipe gagne 6 fois sur 10 (60 %). À la cote 1,80 : 0,60 × 1,80 − 1 = <b>+0,08</b>, un pari intéressant. À la cote 1,50 : 0,60 × 1,50 − 1 = <b>−0,10</b>, un pari à éviter, même si ton pronostic est bon.</p>
<p style="margin-bottom:0"><b>Un bon pronostic à une mauvaise cote est un mauvais pari.</b></p></div>

<h2>Pour qui ?</h2>
<ul>
<li>Pour toi qui suis mes pronostics et qui veux comprendre <b>pourquoi</b> je choisis un match.</li>
<li>Pour le débutant qui veut des bases solides avant de miser de l'argent.</li>
<li>Pour celui qui perd souvent et veut comprendre où il se trompe.</li>
</ul>
<p class="small">Ce livre est un contenu éducatif, réservé aux personnes de 18 ans et plus.</p>

<h2 id="payer">Comment l'obtenir (2 minutes)</h2>
<ol>
<li>Envoie <b>{LIVRE_PRIX_FCFA} FCFA</b> par Mobile Money (ou <b>{LIVRE_PRIX_USD} $</b> en crypto) sur l'un des numéros ci-dessous.</li>
<li>Fais une capture d'écran de ton paiement.</li>
<li>Envoie-la-moi sur Telegram avec le message « <b>LIVRE</b> » : <a href="{VIP_TG}" style="color:var(--gold);font-weight:700">{VIP_TG.replace("https://", "")}</a>.</li>
<li>Je vérifie le paiement et je t'envoie le PDF.</li>
</ol>
<h3>📱 Mobile Money</h3>
<div class="lvpay">{momo}</div>
<p class="small">✅ Avant de valider, vérifie que le nom affiché correspond au bénéficiaire indiqué.</p>
<h3>💰 Crypto (tous pays)</h3>
<div class="lvpay"><div><b>{usdt[0]} · {usdt[1]}</b><code translate="no">{usdt[2]}</code><span class="small">⚠️ Envoie UNIQUEMENT via le réseau {usdt[1]}. Un autre réseau = fonds perdus.</span></div></div>
<div class="btnrow" style="justify-content:flex-start"><a class="cta" href="{VIP_TG}">Envoyer ma capture sur Telegram</a></div>

<h2>Questions fréquentes</h2>
{faq_html}

<p><a href="livres.html" style="color:var(--gold);font-weight:700">← Voir tous mes livres</a></p>
<div class="note">Les résultats passés ne garantissent pas les gains futurs. Ce guide ne constitue pas un conseil financier. Joue de façon responsable. Voir aussi : <a href="jeu-responsable.html">jeu responsable</a> · <a href="bilan.html">mon bilan public</a> · <a href="pronostics.html">pronostics du jour</a>.</div>
</main>
{footer_html()}"""

open(os.path.join(OUT, LIVRE_SLUG), "w", encoding="utf-8").write(livre_page()); written.append(LIVRE_SLUG)
# -*- coding: utf-8 -*-
"""Genere un ballon de football en SVG (pentagones noirs, coutures, ombre et reflet)."""
import math

def _ballpent(cx, cy, r, rot_deg):
    return [(cx + r * math.cos(math.radians(rot_deg + 72 * k)), cy + r * math.sin(math.radians(rot_deg + 72 * k))) for k in range(5)]

def _ballpts(p):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in p)

def _ball_svg(size=200, uid="b"):
    cx = cy = 100
    R = 94
    th = [-90 + 72 * k for k in range(5)]
    center = _ballpent(cx, cy, 27, -90)
    d_out = 87
    outers, seams = [], []
    for k, a in enumerate(th):
        ox, oy = cx + d_out * math.cos(math.radians(a)), cy + d_out * math.sin(math.radians(a))
        op = _ballpent(ox, oy, 25, a + 180)
        outers.append(op)
        # couture : sommet du pentagone central -> sommet interieur du pentagone externe
        seams.append((center[k], op[0]))
    # coutures laterales entre pentagones externes voisins
    lat = []
    for k in range(5):
        a = outers[k][1]
        b = outers[(k + 1) % 5][4]
        lat.append((a, b))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="{size}" height="{size}">',
         '<defs>',
         f'<radialGradient id="{uid}g" cx="36%" cy="30%" r="80%"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#eef1f6"/><stop offset="1" stop-color="#b9c2d3"/></radialGradient>',
         f'<radialGradient id="{uid}s" cx="50%" cy="50%" r="50%"><stop offset=".7" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#0b1a3a" stop-opacity=".45"/></radialGradient>',
         f'<clipPath id="{uid}c"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>',
         '</defs>',
         f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#{uid}g)"/>',
         f'<g clip-path="url(#{uid}c)" fill="#12182b" stroke="#12182b" stroke-linejoin="round" stroke-width="2">',
         f'<polygon points="{_ballpts(center)}"/>']
    for op in outers:
        s.append(f'<polygon points="{_ballpts(op)}"/>')
    s.append('</g>')
    s.append(f'<g clip-path="url(#{uid}c)" stroke="#12182b" stroke-width="2.2" stroke-linecap="round" fill="none">')
    for a, b in seams + lat:
        s.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>')
    s.append('</g>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#{uid}s)"/>')
    s.append(f'<ellipse cx="72" cy="58" rx="26" ry="14" fill="#fff" opacity=".55" transform="rotate(-30 72 58)"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#0b1a3a" stroke-opacity=".25" stroke-width="1.5"/>')
    s.append('</svg>')
    return "".join(s)


# ---------------------------------------------------------------- Icones dessinees (ballons, bouclier, cible, avion)
def _sport_svgs():
    def circ(fill, extra, uid):
        return (f'<svg viewBox="0 0 100 100"><defs><radialGradient id="{uid}" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></radialGradient></defs>'
                f'<circle cx="50" cy="50" r="46" fill="{fill}"/>{extra}<circle cx="50" cy="50" r="46" fill="url(#{uid})"/></svg>')
    return {
     "foot": _ball_svg(100, "sf"),
     "basket": circ("#e8791c", '<g fill="none" stroke="#3a1a06" stroke-width="2.6"><path d="M50 4v92M4 50h92"/><path d="M14 18c22 14 22 50 0 64M86 18c-22 14-22 50 0 64"/></g>', "sb"),
     "tennis": circ("#c6e03a", '<g fill="none" stroke="#fff" stroke-width="4"><path d="M10 28c26 6 40 26 38 62M90 72c-26-6-40-26-38-62"/></g>', "st"),
     "hockey": '<svg viewBox="0 0 100 100"><ellipse cx="50" cy="64" rx="40" ry="16" fill="#0c0f1a"/><rect x="10" y="40" width="80" height="24" fill="#1b2033"/><ellipse cx="50" cy="40" rx="40" ry="16" fill="#2a3150"/><ellipse cx="38" cy="36" rx="14" ry="4" fill="#fff" opacity=".35"/></svg>',
     "baseball": circ("#f6f3ea", '<g fill="none" stroke="#c62828" stroke-width="2.4"><path d="M24 14c14 18 14 54 0 72M76 14c-14 18-14 54 0 72"/></g><g stroke="#c62828" stroke-width="2"><path d="M20 26l9 2M20 38l10 1M20 50l10 0M20 62l10-1M20 74l9-2M80 26l-9 2M80 38l-10 1M80 50l-10 0M80 62l-10-1M80 74l-9-2"/></g>', "sbb"),
     "cricket": circ("#b3231f", '<g fill="none" stroke="#f3e3c3" stroke-width="2.4"><path d="M8 50c26-10 58-10 84 0M8 56c26-10 58-10 84 0"/></g>', "sc"),
     "tt": circ("#ff7a1a", '', "stt"),
    }
def _book_icons():
    return {
     "ball": _ball_svg(100, "bi"),
     "shield": '<svg viewBox="0 0 100 100"><path d="M50 6l36 12v28c0 24-16 40-36 48C30 86 14 70 14 46V18z" fill="#fff" opacity=".95"/><path d="M50 14l28 9v23c0 19-12 32-28 39-16-7-28-20-28-39V23z" fill="#c62828"/><rect x="45" y="30" width="10" height="28" rx="4" fill="#fff"/><circle cx="50" cy="68" r="6" fill="#fff"/></svg>',
     "target": '<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="#fff"/><circle cx="50" cy="50" r="34" fill="#16a34a"/><circle cx="50" cy="50" r="24" fill="#fff"/><circle cx="50" cy="50" r="14" fill="#16a34a"/><circle cx="50" cy="50" r="5" fill="#facc15"/><path d="M50 50L86 14" stroke="#facc15" stroke-width="4" stroke-linecap="round"/><path d="M86 14l-14 2 12 12z" fill="#facc15"/></svg>',
     "plane": '<svg viewBox="0 0 100 100"><path d="M6 86C34 84 58 66 80 24" fill="none" stroke="#e9d5ff" stroke-width="4" stroke-dasharray="2 7" stroke-linecap="round"/><g transform="translate(74 18) rotate(35)"><path d="M0-14L9 12 0 7-9 12z" fill="#fff"/><path d="M0-4L20 6 0 3-20 6z" fill="#facc15"/></g><text x="8" y="40" font-size="20" font-weight="800" fill="#fff" font-family="Arial">x2.4</text></svg>',
    }

# ---------------------------------------------------------------- Boutique : « Mes livres » (catalogue + panier -> commande Telegram)
LIVRES_SLUG = "livres.html"
LIVRES_NIV = [
 ("formation", "1", "Niveau 1 · Formation", "Apprendre à analyser un match, sport par sport. Pour bien commencer."),
 ("pratique", "2", "Niveau 2 · Pronostics par sport", "Passer à la pratique : ma méthode de pronostic pour chaque sport."),
 ("expert", "3", "Niveau 3 · Expert", "Cotes, live et décisions : pour ceux qui maîtrisent déjà les bases."),
 ("virtuel", "★", "Jeux virtuels et esports", "Comprendre comment ces jeux fonctionnent avant de miser."),
 ("collection", "∞", "Manuel universel", "Tous les sports réunis dans un seul manuel."),
 ("pro", "🎓", "Formation professionnelle", "Un suivi personnel avec Cousin Marc pendant un an."),
]
FORMATION_PRIX, FORMATION_USD = 150000, 250
LIVRES = [
 {"id": "debuter", "niv": "formation", "titre": "Débuter les paris sportifs", "sous": "Les bases en 10 leçons",
  "pts": ["Comprendre une cote", "Les types de paris", "Les erreurs du débutant"], "prix": 35000, "usd": 60, "status": "dispo"},
 {"id": "analyse", "niv": "formation", "titre": "Analyser un match comme Cousin Marc", "sous": "Ma méthode en 7 étapes", "img": "livre-cv-analyse.webp",
  "pts": ["Lire et comparer les cotes", "Ma grille d'analyse en 7 étapes", "Gérer sa mise"], "prix": 80000, "usd": 135, "status": "dispo", "lien": "livre-analyse-match.html"},
 {"id": "multi", "niv": "formation", "titre": "Manuel de pronostic : tous les sports", "sous": "Analyser, comparer les cotes, décider avec méthode",
  "pts": ["Transformer une cote en probabilité", "Le dossier complet d'un match", "Suivre ses paris pour progresser"], "prix": 60000, "usd": 100, "status": "dispo"},
 {"id": "f-foot", "niv": "formation", "titre": "Guide d'analyse du football", "sous": "Paris sportifs et analyse stratégique",
  "pts": ["Repérer les équipes en forme", "Lire les statistiques clés", "Les marchés : 1X2, buts, les deux marquent"], "prix": 65000, "usd": 110, "status": "dispo"},
 {"id": "f-tennis", "niv": "formation", "titre": "Guide d'analyse du tennis", "sous": "Spécial paris sportifs",
  "pts": ["Forme, surface et face-à-face", "Le service et le retour", "Repérer une cote qui a de la valeur"], "prix": 45000, "usd": 75, "status": "dispo"},
 {"id": "f-hockey", "niv": "formation", "titre": "Guide d'analyse du hockey sur glace", "sous": "Analyse, stratégie, paris sportifs",
  "pts": ["Équipes solides et équipes fragiles", "Le rôle du gardien", "Forme et tendances des matchs"], "prix": 35000, "usd": 60, "status": "dispo"},
 {"id": "f-baseball", "niv": "formation", "titre": "Guide d'analyse du baseball", "sous": "Analyse, stratégie, valeur",
  "pts": ["Lanceurs partants et releveurs", "Lire les alignements", "Les moments clés d'un match"], "prix": 38000, "usd": 65, "status": "dispo"},
 {"id": "p-foot", "niv": "pratique", "titre": "Manuel de pronostics : football", "sous": "Équipes et cotes",
  "pts": ["Profils offensifs et défensifs", "Absences, calendrier, motivation", "Choisir le bon marché"], "prix": 25000, "usd": 45, "status": "dispo"},
 {"id": "p-tennis", "niv": "pratique", "titre": "Manuel de pronostics : tennis", "sous": "Lire le match",
  "pts": ["Match-ups et surfaces", "Les signaux à suivre en live", "Ma fiche avant de parier"], "prix": 33000, "usd": 55, "status": "dispo"},
 {"id": "p-hockey", "niv": "pratique", "titre": "Manuel de pronostics : hockey sur glace", "sous": "Gardiens, unités spéciales, LNH",
  "pts": ["Favori médiatique ou vraie domination", "Supériorité numérique", "Paris sur la LNH"], "prix": 30000, "usd": 50, "status": "dispo"},
 {"id": "p-baseball", "niv": "pratique", "titre": "Manuel de pronostics : baseball", "sous": "Lanceurs, bullpen, alignements",
  "pts": ["Le duel des lanceurs", "La fatigue du bullpen", "Repérer les cotes mal placées"], "prix": 30000, "usd": 50, "status": "dispo"},
 {"id": "live", "niv": "expert", "titre": "Analyse des cotes et des failles", "sous": "Live, écarts de prix et cotes de 2",
  "pts": ["Repérer un écart de prix en direct", "Filtrer les paris trop risqués", "Limiter les pertes inutiles"], "prix": 65000, "usd": 110, "status": "dispo"},
 {"id": "art", "niv": "expert", "titre": "L'art de l'analyse sportive", "sous": "Penser comme un analyste, tous sports",
  "pts": ["Décider avec méthode", "Comparer plusieurs sports", "Garder la discipline"], "prix": 45000, "usd": 75, "status": "dispo"},
 {"id": "virtuels", "niv": "virtuel", "titre": "Jeux virtuels et esports : comprendre", "sous": "Crash, Aviator, simulations, esports",
  "pts": ["Comment le résultat est tiré (RNG)", "Esports : là où l'analyse compte", "Les erreurs qui coûtent cher"], "prix": 90000, "usd": 150, "status": "dispo"},
 {"id": "collection", "niv": "collection", "titre": "Manuel universel : tous les sports", "sous": "Tous les sports dans un seul manuel",
  "pts": ["Formation, pratique et expert", "Football, tennis, hockey, baseball", "Live, cotes et jeux virtuels"], "prix": 105000, "usd": 175, "status": "dispo"},
 {"id": "mise", "niv": "formation", "titre": "Gérer sa mise", "sous": "Budget, discipline, carnet de paris",
  "pts": ["Fixer son budget", "Mise fixe ou mise relative", "Tenir un carnet de paris"], "prix": 35000, "usd": 60, "status": "dispo"},
]
LIVRES_SPORTS = [("foot", "Football"), ("tennis", "Tennis"), ("basket", "Basket"), ("hockey", "Hockey"), ("baseball", "Baseball"), ("cricket", "Cricket"), ("tt", "Tennis de table")]
_SHOP_JS = """<script>
(function(){
var BOOKS=__BOOKS__, TG="__TG__", cart=[];
function fmt(n){return String(n).replace(/\\B(?=(\\d{3})+(?!\\d))/g,"\\u00a0")}
try{var s=sessionStorage.getItem("cm_cart");if(s)cart=JSON.parse(s).filter(function(id){return BOOKS.some(function(b){return b.id===id&&b.status==="dispo"})})}catch(e){}
function save(){try{sessionStorage.setItem("cm_cart",JSON.stringify(cart))}catch(e){}}
function render(){
  var box=document.getElementById("shcart");if(!box)return;
  var ul=box.querySelector("ul"),tot=0,usd=0;ul.innerHTML="";
  cart.forEach(function(id){var b=BOOKS.filter(function(x){return x.id===id})[0];if(!b)return;tot+=b.prix;usd+=b.usd;
    var li=document.createElement("li");li.textContent=b.titre+" : "+fmt(b.prix)+" FCFA ";
    var x=document.createElement("button");x.type="button";x.setAttribute("aria-label","Retirer");x.textContent="\\u2715";x.onclick=function(){cart=cart.filter(function(c){return c!==id});save();render()};li.appendChild(x);ul.appendChild(li)});
  box.classList.toggle("on",cart.length>0);
  box.querySelector(".tot").textContent="Total : "+fmt(tot)+" FCFA (\\u2248 "+usd+" $)";
  var f=document.querySelector("input[name=shfmt]:checked");f=f?f.value:"PDF";
  var lines=["LIVRE \\u2014 Ma commande :"];cart.forEach(function(id){var b=BOOKS.filter(function(x){return x.id===id})[0];if(b)lines.push("- "+b.titre+" ("+fmt(b.prix)+" FCFA)")});
  lines.push("Total : "+fmt(tot)+" FCFA","Format : "+f);
  box.querySelector("a.go").href=TG+"?text="+encodeURIComponent(lines.join("\\n"));
  document.querySelectorAll("[data-add]").forEach(function(btn){var id=btn.getAttribute("data-add"),on=cart.indexOf(id)>-1;btn.textContent=on?"\\u2713 Dans le panier":"Ajouter au panier";btn.classList.toggle("alt",on)});
  var tc=document.getElementById("topcart");if(tc){tc.hidden=cart.length===0;var sp=tc.querySelector("span");if(sp)sp.textContent=cart.length}
}
document.addEventListener("click",function(e){var t=e.target.closest("[data-add]");if(!t)return;var id=t.getAttribute("data-add"),i=cart.indexOf(id);if(i>-1)cart.splice(i,1);else cart.push(id);save();render()});
document.addEventListener("change",function(e){if(e.target.name==="shfmt")render()});
render();
})();
</script>"""


SHOP_T = {
 "fr": dict(title="Boutique Cousin Marc : livres et manuels de pronostics", desc="Les manuels de Cousin Marc en 3 niveaux : formation, pronostics par sport (football, tennis, hockey, baseball), expert (cotes et live), jeux virtuels. PDF, paiement Mobile Money ou crypto.",
   eyebrow="Boutique Cousin Marc", h1='Ma <span class="hl">boutique</span>', intro="Mes livres et manuels de pronostics, rangés en 3 niveaux. D'autres produits arrivent bientôt.", k=("livres", "niveaux", "sports"),
   see="Voir les livres", bilan="Mon bilan public", bilan_href="bilan.html", promo_b="🏷️ Prix promo", promo="Tous les prix sont en promotion jusqu'au {d}. Le prix barré est le prix normal, appliqué à partir de janvier 2028.",
   cat="📚 Livres, manuels et formation", prods="produits", all="Tout", avail="DISPONIBLE", pre="PRÉCOMMANDE", add="Ajouter au panier", incart="✓ Dans le panier", detail="Voir le détail", preorder="Précommander",
   premsg="LIVRE — Je veux précommander « {t} ».", cmdmsg="LIVRE — Je veux commander « {t} ».", promo_s="prix promo", later="livré dès la sortie", book1="livre", bookn="livres",
   steps=("Ajoute au panier", "Commande sur Telegram", "Paie et reçois ton livre"), note='Les livres marqués « Précommande » sont livrés dès leur sortie. Paiement : <a href="livre-analyse-match.html#payer">voir les numéros</a> · Aucun gain n\'est garanti · <a href="jeu-responsable.html">Jeu responsable</a>',
   order="Commander sur Telegram", paper="Papier (bientôt)", total="Total", ordermsg="LIVRE — Ma commande :", fmt="Format", remove="Retirer",
   f_h="Formation professionnelle", f_sub="Un suivi personnel avec Cousin Marc pendant un an.", f_tag="Formation · suivi 1 an", f_t="Formation professionnelle avec suivi",
   f_pts=("Ma méthode d'analyse expliquée pas à pas", "Un suivi personnel sur Telegram pendant 12 mois", "Tes analyses relues et corrigées", "Gestion de la mise et discipline"),
   f_note="Une formation apprend une méthode. Elle ne garantit aucun gain.", f_year="par an", f_btn="M'inscrire sur Telegram",
   f_msg="FORMATION — Bonjour Cousin Marc, je viens pour la formation professionnelle avec suivi (150 000 FCFA / an). Comment je m'inscris ?", alt="Livre de Cousin Marc"),
 "en": dict(title="Cousin Marc Shop: betting books and manuals", desc="Cousin Marc's manuals in 3 levels: training, predictions by sport (football, tennis, ice hockey, baseball), expert (odds and live), virtual games. PDF, Mobile Money or crypto payment.",
   eyebrow="Cousin Marc Shop", h1='My <span class="hl">shop</span>', intro="My betting books and manuals, in 3 levels. More products are coming soon.", k=("books", "levels", "sports"),
   see="See the books", bilan="My public record", bilan_href="track-record.html", promo_b="🏷️ Promo prices", promo="All prices are on promotion until 31 December 2027. The crossed-out price is the normal price, applied from January 2028.",
   cat="📚 Books, manuals and training", prods="products", all="All", avail="AVAILABLE", pre="PRE-ORDER", add="Add to cart", incart="✓ In the cart", detail="See details", preorder="Pre-order",
   premsg="BOOK — I want to pre-order “{t}”.", cmdmsg="BOOK — I want to order “{t}”.", promo_s="promo price", later="delivered on release", book1="book", bookn="books",
   steps=("Add to cart", "Order on Telegram", "Pay and receive your book"), note='Books marked “Pre-order” are delivered as soon as they are released. No win is guaranteed · <a href="responsible-gambling.html">Responsible gambling</a>',
   order="Order on Telegram", paper="Paper (soon)", total="Total", ordermsg="BOOK — My order:", fmt="Format", remove="Remove",
   f_h="Professional training", f_sub="Personal coaching with Cousin Marc for one year.", f_tag="Training · 1-year coaching", f_t="Professional training with coaching",
   f_pts=("My analysis method explained step by step", "Personal follow-up on Telegram for 12 months", "Your analyses reviewed and corrected", "Stake management and discipline"),
   f_note="Training teaches a method. It does not guarantee any win.", f_year="per year", f_btn="Sign up on Telegram",
   f_msg="TRAINING — Hello Cousin Marc, I am here for the professional training with coaching (150,000 FCFA / year). How do I sign up?", alt="Book by Cousin Marc"),
 "es": dict(title="Tienda Cousin Marc: libros y manuales de pronósticos", desc="Los manuales de Cousin Marc en 3 niveles: formación, pronósticos por deporte (fútbol, tenis, hockey, béisbol), experto (cuotas y directo), juegos virtuales. PDF, pago por Mobile Money o cripto.",
   eyebrow="Tienda Cousin Marc", h1='Mi <span class="hl">tienda</span>', intro="Mis libros y manuales de pronósticos, en 3 niveles. Pronto habrá más productos.", k=("libros", "niveles", "deportes"),
   see="Ver los libros", bilan="Mi balance público", bilan_href="track-record.html", promo_b="🏷️ Precios promo", promo="Todos los precios están en promoción hasta el 31 de diciembre de 2027. El precio tachado es el precio normal, aplicado desde enero de 2028.",
   cat="📚 Libros, manuales y formación", prods="productos", all="Todo", avail="DISPONIBLE", pre="RESERVA", add="Añadir al carrito", incart="✓ En el carrito", detail="Ver detalle", preorder="Reservar",
   premsg="LIBRO — Quiero reservar «{t}».", cmdmsg="LIBRO — Quiero pedir «{t}».", promo_s="precio promo", later="entrega al salir", book1="libro", bookn="libros",
   steps=("Añade al carrito", "Pide por Telegram", "Paga y recibe tu libro"), note='Los libros marcados «Reserva» se entregan en cuanto salen. Ninguna ganancia está garantizada · +18 · <a href="juego-responsable.html">Juego responsable</a>',
   order="Pedir por Telegram", paper="Papel (pronto)", total="Total", ordermsg="LIBRO — Mi pedido:", fmt="Formato", remove="Quitar",
   f_h="Formación profesional", f_sub="Un seguimiento personal con Cousin Marc durante un año.", f_tag="Formación · seguimiento 1 año", f_t="Formación profesional con seguimiento",
   f_pts=("Mi método de análisis explicado paso a paso", "Seguimiento personal por Telegram durante 12 meses", "Tus análisis revisados y corregidos", "Gestión de la apuesta y disciplina"),
   f_note="Una formación enseña un método. No garantiza ninguna ganancia.", f_year="al año", f_btn="Inscribirme por Telegram",
   f_msg="FORMACIÓN — Hola Cousin Marc, vengo por la formación profesional con seguimiento (150 000 FCFA / año). ¿Cómo me inscribo?", alt="Libro de Cousin Marc"),
 "ar": dict(title="متجر Cousin Marc: كتب وأدلة التوقعات", desc="أدلة Cousin Marc في 3 مستويات: التدريب، التوقعات حسب الرياضة (كرة القدم، التنس، الهوكي، البيسبول)، مستوى الخبراء، الألعاب الافتراضية. PDF والدفع عبر Mobile Money أو العملات الرقمية.",
   eyebrow="متجر Cousin Marc", h1='<span class="hl">متجري</span>', intro="كتبي وأدلتي في التوقعات، مرتبة في 3 مستويات. منتجات أخرى قريبًا.", k=("كتابًا", "مستويات", "رياضات"),
   see="عرض الكتب", bilan="حصيلتي العلنية", bilan_href="track-record.html", promo_b="🏷️ أسعار العرض", promo="كل الأسعار في عرض ترويجي حتى 31 ديسمبر 2027. السعر المشطوب هو السعر العادي ابتداءً من يناير 2028.",
   cat="📚 الكتب والأدلة والتدريب", prods="منتجًا", all="الكل", avail="متوفر", pre="طلب مسبق", add="أضف إلى السلة", incart="✓ في السلة", detail="التفاصيل", preorder="اطلب مسبقًا",
   premsg="كتاب — أريد طلب «{t}» مسبقًا.", cmdmsg="كتاب — أريد طلب «{t}».", promo_s="سعر العرض", later="يُسلَّم عند الصدور", book1="كتاب", bookn="كتب",
   steps=("أضف إلى السلة", "اطلب عبر تيليجرام", "ادفع واستلم كتابك"), note='الكتب المعلَّمة «طلب مسبق» تُسلَّم فور صدورها. لا ربح مضمون · +18 · <a href="jeu-responsable-ar.html">المراهنة المسؤولة</a>',
   order="اطلب عبر تيليجرام", paper="ورقي (قريبًا)", total="المجموع", ordermsg="كتاب — طلبي:", fmt="الصيغة", remove="حذف",
   f_h="تدريب احترافي", f_sub="متابعة شخصية مع Cousin Marc لمدة سنة.", f_tag="تدريب · متابعة سنة", f_t="تدريب احترافي مع متابعة",
   f_pts=("طريقتي في التحليل خطوة بخطوة", "متابعة شخصية عبر تيليجرام لمدة 12 شهرًا", "مراجعة وتصحيح تحليلاتك", "إدارة الرهان والانضباط"),
   f_note="التدريب يعلّم طريقة ولا يضمن أي ربح.", f_year="في السنة", f_btn="سجّل عبر تيليجرام",
   f_msg="تدريب — مرحبًا Cousin Marc، أريد التسجيل في التدريب الاحترافي مع المتابعة (150 000 فرنك / سنة). كيف أسجّل؟", alt="كتاب Cousin Marc"),
}
SHOP_NIV_T = {
 "en": {"formation": ("Level 1 · Training", "Learn to analyse a game, sport by sport."), "pratique": ("Level 2 · Predictions by sport", "My prediction method for each sport."),
        "expert": ("Level 3 · Expert", "Odds, live and decisions: for those who know the basics."), "virtuel": ("Virtual games and esports", "Understand how these games work before staking."),
        "collection": ("Universal manual", "All sports in a single manual."), "pro": ("Professional training", "")},
 "es": {"formation": ("Nivel 1 · Formación", "Aprende a analizar un partido, deporte por deporte."), "pratique": ("Nivel 2 · Pronósticos por deporte", "Mi método de pronóstico para cada deporte."),
        "expert": ("Nivel 3 · Experto", "Cuotas, directo y decisiones: para quien domina lo básico."), "virtuel": ("Juegos virtuales y esports", "Entiende cómo funcionan antes de apostar."),
        "collection": ("Manual universal", "Todos los deportes en un solo manual."), "pro": ("Formación profesional", "")},
 "ar": {"formation": ("المستوى 1 · التدريب", "تعلّم تحليل المباراة، رياضة برياضة."), "pratique": ("المستوى 2 · التوقعات حسب الرياضة", "طريقتي في التوقع لكل رياضة."),
        "expert": ("المستوى 3 · الخبراء", "الاحتمالات والمباشر والقرارات."), "virtuel": ("الألعاب الافتراضية والرياضات الإلكترونية", "افهم كيف تعمل هذه الألعاب قبل الرهان."),
        "collection": ("الدليل الشامل", "كل الرياضات في دليل واحد."), "pro": ("تدريب احترافي", "")},
}
SHOP_BOOK_T = {
 "en": {"debuter": ("Getting started with sports betting", "The basics in 10 lessons"), "mise": ("Managing your stake", "Budget, discipline, betting log"), "analyse": ("Analyse a match like Cousin Marc", "My 7-step method"), "multi": ("Prediction manual: all sports", "Analyse, compare odds, decide with method"),
        "f-foot": ("Football analysis guide", "Sports betting and strategic analysis"), "f-tennis": ("Tennis analysis guide", "Sports betting special"),
        "f-hockey": ("Ice hockey analysis guide", "Analysis, strategy, sports betting"), "f-baseball": ("Baseball analysis guide", "Analysis, strategy, value"),
        "p-foot": ("Predictions manual: football", "Teams and odds"), "p-tennis": ("Predictions manual: tennis", "Reading the match"),
        "p-hockey": ("Predictions manual: ice hockey", "Goalies, special teams, NHL"), "p-baseball": ("Predictions manual: baseball", "Pitchers, bullpen, line-ups"),
        "live": ("Odds analysis", "Live, price gaps and odds of 2"), "art": ("The art of sports analysis", "Think like an analyst, all sports"),
        "virtuels": ("Virtual games and esports: understand", "Crash, Aviator, simulations, esports"), "collection": ("Universal manual: all sports", "All sports in a single manual")},
 "es": {"debuter": ("Empezar con las apuestas deportivas", "Lo básico en 10 lecciones"), "mise": ("Gestionar la apuesta", "Presupuesto, disciplina, registro"), "analyse": ("Analizar un partido como Cousin Marc", "Mi método en 7 pasos"), "multi": ("Manual de pronósticos: todos los deportes", "Analizar, comparar cuotas, decidir con método"),
        "f-foot": ("Guía de análisis del fútbol", "Apuestas deportivas y análisis estratégico"), "f-tennis": ("Guía de análisis del tenis", "Especial apuestas deportivas"),
        "f-hockey": ("Guía de análisis del hockey sobre hielo", "Análisis, estrategia, apuestas"), "f-baseball": ("Guía de análisis del béisbol", "Análisis, estrategia, valor"),
        "p-foot": ("Manual de pronósticos: fútbol", "Equipos y cuotas"), "p-tennis": ("Manual de pronósticos: tenis", "Leer el partido"),
        "p-hockey": ("Manual de pronósticos: hockey sobre hielo", "Porteros, unidades especiales, NHL"), "p-baseball": ("Manual de pronósticos: béisbol", "Lanzadores, bullpen, alineaciones"),
        "live": ("Análisis de las cuotas", "Directo, diferencias de precio y cuotas de 2"), "art": ("El arte del análisis deportivo", "Pensar como un analista"),
        "virtuels": ("Juegos virtuales y esports: entender", "Crash, Aviator, simulaciones, esports"), "collection": ("Manual universal: todos los deportes", "Todos los deportes en un solo manual")},
 "ar": {"debuter": ("ابدأ في المراهنات الرياضية", "الأساسيات في 10 دروس"), "mise": ("إدارة الرهان", "الميزانية والانضباط وسجل الرهانات"), "analyse": ("حلّل المباراة مثل Cousin Marc", "طريقتي في 7 خطوات"), "multi": ("دليل التوقعات: كل الرياضات", "حلّل، قارن الاحتمالات، وقرّر بمنهج"),
        "f-foot": ("دليل تحليل كرة القدم", "المراهنات الرياضية والتحليل"), "f-tennis": ("دليل تحليل التنس", "خاص بالمراهنات الرياضية"),
        "f-hockey": ("دليل تحليل هوكي الجليد", "تحليل واستراتيجية"), "f-baseball": ("دليل تحليل البيسبول", "تحليل واستراتيجية وقيمة"),
        "p-foot": ("دليل التوقعات: كرة القدم", "الفرق والاحتمالات"), "p-tennis": ("دليل التوقعات: التنس", "قراءة المباراة"),
        "p-hockey": ("دليل التوقعات: هوكي الجليد", "الحراس والوحدات الخاصة"), "p-baseball": ("دليل التوقعات: البيسبول", "الرماة والتشكيلات"),
        "live": ("تحليل الاحتمالات", "المباشر وفروق الأسعار واحتمال 2"), "art": ("فن التحليل الرياضي", "فكّر مثل المحلل"),
        "virtuels": ("الألعاب الافتراضية والرياضات الإلكترونية", "Crash وAviator والمحاكاة"), "collection": ("الدليل الشامل: كل الرياضات", "كل الرياضات في دليل واحد")},
}

# Lot 5 (A5, 19/12/2026) : moyens de paiement des boutiques EN, ES, AR — memes donnees (MOMO, CRYPTOS) et memes libelles que les pages VIP.
# La boutique FR ne change pas (elle renvoie vers livre-analyse-match.html#payer).
SHOP_PAY_T = {
 "en": ("💳 How to pay", "Send the total of your order by Mobile Money (in FCFA) or in crypto (in $) to one of the accounts below. Then send me the payment screenshot on Telegram with your order: I check it and send you your book.", "Variable rate: send the $ equivalent of your order total."),
 "es": ("💳 Cómo pagar", "Envía el total de tu pedido por Mobile Money (en FCFA) o en cripto (en $) a una de las cuentas de abajo. Después envíame la captura del pago por Telegram con tu pedido: la verifico y te envío tu libro.", "Cotización variable: envía el equivalente en $ del total de tu pedido."),
 "ar": ("💳 طريقة الدفع", "أرسل مجموع طلبك عبر Mobile Money (بالفرنك) أو بالعملات الرقمية (بالدولار) إلى أحد الحسابات أدناه. ثم أرسل لي لقطة شاشة الدفع عبر تيليجرام مع طلبك: أتحقق منها وأرسل لك كتابك.", "السعر متغير: أرسل ما يعادل مجموع طلبك بالدولار."),
}
def shop_pay_html(lang):
    if lang not in SHOP_PAY_T:
        return ""
    L = VIP_L[lang]; h, intro, vol = SHOP_PAY_T[lang]
    momo = ""
    for op,disp,raw,holder,col,short in MOMO:
        momo+=(f'<div class="vmomo"><div class="vm-head"><span class="vm-logo" style="background:{col}">{short}</span><b>{op}</b></div>'
               f'<div class="vm-num" translate="no">{disp}</div>'
               f'<div class="vm-row"><span>{L["momo_name"]}</span><b translate="no">{holder}</b></div>'
               f'<button type="button" class="vcopy" onclick="try{{cmCopy(\'{raw}\');this.textContent=\'{L["copied"]}\';}}catch(e){{}}">{L["momo_copy"]}</button></div>')
    cards = ""
    for name,net,addr,qr,stable,reco in CRYPTOS:
        badge=f'<span class="vbadge">⭐ {L["reco"]}</span>' if reco else ''
        note=f'<p class="vvol">{vol}</p>' if not stable else ''
        cards+=(f'<div class="vcrypto{" reco" if reco else ""}"><div class="vc-head"><b>{name}</b><span>{net}</span>{badge}</div>{note}'
                f'<img src="{qr}" alt="QR {name} Cousin Marc" width="164" height="164" loading="lazy">'
                f'<div class="vaddr" translate="no">{addr}</div>'
                f'<button type="button" class="vcopy" onclick="try{{cmCopy(\'{addr}\');this.textContent=\'{L["copied"]}\';}}catch(e){{}}">{L["copy"]}</button>'
                f'<p class="vwarn">⚠️ {L["warn_net"]} <b>{net}</b>. {L["warn_lost"]}</p></div>')
    # même habillage que le bloc de paiement de la page VIP (bandeau sombre .vpaywrap, cartes blanches) : styles existants, déjà testés
    return (f'<div class="vpaywrap shpay"><section id="payer"><h2>{h}</h2><p class="muted" style="margin:6px 0 12px">{intro}</p>'
            f'<h3 class="vpay-h">📱 {L["momo_title"]}</h3><div class="vmomos">{momo}</div>'
            f'<p class="vwarn" style="margin-top:12px">✅ {L["momo_tip"]}</p>'
            f'<details class="vcbox"><summary>💰 {L["crypto_title"]}</summary><div class="vcryptos">{cards}</div></details>'
            f'<div class="vproof"><a class="cta" href="{VIP_TG}" target="_blank" rel="nofollow">{L["tg_btn"]}</a></div></section></div>\n')

def livres_page(lang="fr"):
    T = SHOP_T[lang]
    def bt(b): return SHOP_BOOK_T.get(lang, {}).get(b["id"], (b["titre"], b["sous"]))
    def nt(key, lab, sub): return SHOP_NIV_T.get(lang, {}).get(key, (lab, sub))
    import json as _j
    def card(b):
        dispo = b["status"] == "dispo"
        img = b.get("img") or f'livre-cv-{b["id"]}.webp'
        st = f'<span class="lbst">{T["avail"]}</span>' if dispo else f'<span class="lbst soon">{T["pre"]}</span>'
        vol = f'<span class="lbvol">{b["vol"]}</span>' if b.get("vol") else ""
        niv = next(nt(n[0], n[2], n[3])[0] for n in LIVRES_NIV if n[0] == b["niv"])
        titre, sous = bt(b)
        if dispo:
            btn = (f'<button type="button" class="shb" data-add="{b["id"]}">{T["add"]}</button>'
                   + (f'<a class="shb alt" href="{b["lien"]}">{T["detail"]}</a>' if b.get("lien") and lang == "fr" else ""))
        else:
            msg = urllib.parse.quote(T["premsg"].replace("{t}", titre))
            btn = f'<a class="shb alt" href="{VIP_TG}?text={msg}">{T["preorder"]}</a>'
        if b["prix"]:
            fcfa = f'{b["prix"]:,}'.replace(",", " ")
            _pct = 40 if b["id"] == "collection" else 30
            _norm = int(round(b["prix"] / (1 - _pct / 100) / 5000.0) * 5000)
            _old = f'<span class="lbold"><s>{_norm:,} FCFA</s><i>-{round(100 * (1 - b["prix"] / _norm))} %</i></span>'.replace(",", " ")
            price = _old + (f'{fcfa} FCFA<small>≈ {b["usd"]} $ · {T["promo_s"]}</small>' if dispo else f'{fcfa} FCFA<small>≈ {b["usd"]} $ · {T["promo_s"]} · {T["later"]}</small>')
        else:
            price = {'fr':'Prix bientôt','en':'Price soon','es':'Precio pronto','ar':'السعر قريبًا'}[lang]
        pts = "".join(f"<li>{html.escape(p)}</li>" for p in b["pts"]) if lang == "fr" else ""
        href = b["lien"] if b.get("lien") and lang == "fr" else f"{VIP_TG}?text=" + urllib.parse.quote(T["cmdmsg" if dispo else "premsg"].replace("{t}", titre))
        return (f'<article class="lb" data-niv="{b["niv"]}"><a class="lbimg" href="{href}">'
                f'<img src="{img}" alt="{T["alt"]} : {html.escape(titre)}" width="420" height="560" loading="lazy" decoding="async">{st}{vol}</a>'
                f'<div class="lbbody"><p class="lbniv">{niv}</p><h3>{html.escape(titre)}</h3><p class="lbsub">{html.escape(sous)}</p>'
                f'<ul>{pts}</ul><div class="lbprice">{price}</div>{btn}</div></article>')
    secs = ""
    for key, num, lab, sub in LIVRES_NIV:
        items = [b for b in LIVRES if b["niv"] == key]
        if not items:
            continue
        lab, sub = nt(key, lab, sub)
        secs += (f'<section class="lvsec" id="niv-{key}" data-niv="{key}"><div class="lvlh"><span class="n">{num}</span><div><h2>{lab}</h2><p>{sub}</p></div>'
                 f'<span class="cnt">{len(items)} {T["bookn"] if len(items) > 1 else T["book1"]}</span></div>'
                 f'<div class="lbgrid">{"".join(card(b) for b in items)}</div></section>')
    _fmsg = urllib.parse.quote(T["f_msg"])
    _ffc = f"{FORMATION_PRIX:,}".replace(",", " ")
    secs += (f'<section class="lvsec" id="niv-pro" data-niv="pro"><div class="lvlh"><span class="n">🎓</span><div><h2>{T["f_h"]}</h2><p>{T["f_sub"]}</p></div></div>'
             f'<div class="fpro"><img class="fproimg" src="formation-pro.webp" alt="{T["f_t"]}" width="840" height="630" loading="lazy" decoding="async"><div><p class="lbniv">{T["f_tag"]}</p><h3>{T["f_t"]}</h3>'
             f'<ul>{"".join(f"<li>{x}</li>" for x in T["f_pts"])}</ul>'
             f'<p class="fnote">{T["f_note"]}</p></div>'
             f'<div class="fbuy"><div class="lbprice"><span class="lbold"><s>215 000 FCFA</s><i>-30 %</i></span>{_ffc} FCFA<small>{T["f_year"]} · ≈ {FORMATION_USD} $</small></div>'
             f'<a class="shb" href="{VIP_TG}?text={_fmsg}">{T["f_btn"]}</a></div></div></section>')
    chips = f'<button type="button" class="lbc on" data-f="*">{T["all"]}</button>' + "".join(
        f'<button type="button" class="lbc" data-f="{k}">{nt(k, lab, sub)[0].split(" · ")[-1]}</button>' for k, n, lab, sub in LIVRES_NIV)
    fan = "".join(f'<img src="livre-cv-{k}.webp" alt="" width="420" height="560" decoding="async" class="f{i}">' for i, k in enumerate(("f-foot", "multi", "p-tennis")))
    books_json = _j.dumps([{"id": b["id"], "titre": bt(b)[0], "prix": b["prix"], "usd": b["usd"], "status": b["status"]} for b in LIVRES], ensure_ascii=False)
    js = (_SHOP_JS.replace("__BOOKS__", books_json).replace("__TG__", VIP_TG).replace("\\u2713 Dans le panier", T["incart"]).replace("Ajouter au panier", T["add"])
          .replace('"Total : "', _j.dumps(T["total"] + " : ", ensure_ascii=False)).replace('"LIVRE \\u2014 Ma commande :"', _j.dumps(T["ordermsg"], ensure_ascii=False))
          .replace('"Format : "', _j.dumps(T["fmt"] + " : ", ensure_ascii=False)).replace('"Retirer"', _j.dumps(T["remove"], ensure_ascii=False)))
    _sl = SHOP_SLUG
    navs = {"fr": lambda: nav_fr(en=_sl["en"], es=_sl["es"], ar=_sl["ar"]), "en": lambda: nav_en(fr=_sl["fr"], es=_sl["es"], ar=_sl["ar"]),
            "es": lambda: nav_es(fr=_sl["fr"], en=_sl["en"], ar=_sl["ar"]), "ar": lambda: nav_ar(fr=_sl["fr"], en=_sl["en"], es=_sl["es"])}
    foot = {"fr": footer_html, "en": footer_html_en, "es": footer_html_es, "ar": footer_html_ar}[lang]
    filt = """<script>(function(){var cs=document.querySelectorAll('.lbc');cs.forEach(function(c){c.addEventListener('click',function(){var f=c.getAttribute('data-f');
cs.forEach(function(x){x.classList.toggle('on',x===c)});document.querySelectorAll('.lvsec').forEach(function(s){s.style.display=(f==='*'||s.getAttribute('data-niv')===f)?'':'none'});
var g=document.getElementById('guides');if(g&&g.getBoundingClientRect().top<0)g.scrollIntoView({behavior:'smooth'});});});})();</script>"""
    nb = len(LIVRES)
    return head(T["title"], T["desc"], f"{BASE}/{_sl[lang]}", nav=navs[lang](), lang=lang, alternates=tuple(f"{BASE}/{_sl[k]}" for k in ("fr", "en", "es", "ar"))) + f"""
<header class="hero hero-shop"><div class="wrap"><div class="shhero">
<div>
<p class="eyebrow">{T["eyebrow"]}</p>
<h1>{T["h1"]}</h1>
<p>{T["intro"]}</p>
<div class="shkpi"><div><b>{nb}</b>{T["k"][0]}</div><div><b>3</b>{T["k"][1]}</div><div><b>5</b>{T["k"][2]}</div></div>
<div class="btnrow"><a class="cta" href="#guides">{T["see"]}</a><a class="cta alt" href="{T["bilan_href"]}">{T["bilan"]}</a></div>
</div>
<div class="shfan" aria-hidden="true">{fan}</div>
</div></div></header>
<section class="shopbg" id="guides"><div class="wrap">
<div class="promo"><b>{T["promo_b"]}</b><span>{T["promo"].replace("{d}", PROMO_FIN)}</span></div>
<div class="shcat"><h2>{T["cat"]}</h2><span>{nb + 1} {T["prods"]}</span></div>
<div class="lbchips" role="toolbar" aria-label="Filtrer par niveau">{chips}</div>
{secs}
<div class="shsteps"><div><b>1</b>{T["steps"][0]}</div><div><b>2</b>{T["steps"][1]}</div><div><b>3</b>{T["steps"][2]}</div></div>
{shop_pay_html(lang)}<p class="shnote">{T["note"]}</p>
</div></section>
<div id="shcart"><div class="wrap in">
<div><ul></ul><div class="tot"></div><div class="shfmt"><label><input type="radio" name="shfmt" value="PDF" checked> PDF</label><label><input type="radio" name="shfmt" value="Papier (retrait en agence)"> {T["paper"]}</label></div></div>
<a class="shb go" style="width:auto" href="{VIP_TG}">{T["order"]}</a>
</div></div>
{foot()}
{js}{filt}"""

# Boutique « Cousin Marc Premium » (21/12/2026) : pages generees par boutique_premium.py (memes donnees LIVRES, memes adresses ;
# livres_page() ci-dessus reste en place, non appelee).
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "boutique_premium.py"), encoding="utf-8").read(), "boutique_premium.py", "exec"))
print(f"  {len(MATCHS)} page(s) match du jour")
open(os.path.join(OUT,"a-propos.html"),"w",encoding="utf-8").write(apropos_page()); written.append("a-propos.html")
open(os.path.join(OUT,"jeu-responsable.html"),"w",encoding="utf-8").write(jeu_responsable_page()); written.append("jeu-responsable.html")
open(os.path.join(OUT,"mentions-legales.html"),"w",encoding="utf-8").write(mentions_page()); written.append("mentions-legales.html")
open(os.path.join(OUT,"legal-notice.html"),"w",encoding="utf-8").write(mentions_page_en()); written.append("legal-notice.html")
open(os.path.join(OUT,"aviso-legal.html"),"w",encoding="utf-8").write(mentions_page_es()); written.append("aviso-legal.html")
open(os.path.join(OUT,"mentions-legales-ar.html"),"w",encoding="utf-8").write(mentions_page_ar()); written.append("mentions-legales-ar.html")
open(os.path.join(OUT,"actualites.html"),"w",encoding="utf-8").write(actualites_page()); written.append("actualites.html")
open(os.path.join(OUT,"cote-de-2.html"),"w",encoding="utf-8").write(cote_de_2_page()); written.append("cote-de-2.html")
# Pages anglaises (versions complètes)
open(os.path.join(OUT,"predictions.html"),"w",encoding="utf-8").write(predictions_page_en()); written.append("predictions.html")
open(os.path.join(OUT, GUIDE_EN_SLUG + ".html"), "w", encoding="utf-8").write(promo_guide_en()); written.append(GUIDE_EN_SLUG + ".html")
open(os.path.join(OUT,"about.html"),"w",encoding="utf-8").write(about_page_en()); written.append("about.html")
open(os.path.join(OUT,"responsible-gambling.html"),"w",encoding="utf-8").write(responsible_gambling_page_en()); written.append("responsible-gambling.html")
open(os.path.join(OUT,"news.html"),"w",encoding="utf-8").write(news_page_en()); written.append("news.html")
open(os.path.join(OUT,"odds-of-2.html"),"w",encoding="utf-8").write(odds_of_2_page_en()); written.append("odds-of-2.html")
for a in ARTICLES_EN:
    open(os.path.join(OUT,f"{a['slug']}.html"),"w",encoding="utf-8").write(article_page_en(a)); written.append(f"{a['slug']}.html")
# Pages espagnoles (site complet)
open(os.path.join(OUT,"codigos-promocionales.html"),"w",encoding="utf-8").write(index_page_es()); written.append("codigos-promocionales.html")
for b in BOOKMAKERS:
    open(os.path.join(OUT,f"{es_slug(b)}.html"),"w",encoding="utf-8").write(bookmaker_page_es(b)); written.append(f"{es_slug(b)}.html")
open(os.path.join(OUT,"pronosticos.html"),"w",encoding="utf-8").write(predictions_page_es()); written.append("pronosticos.html")
open(os.path.join(OUT,"acerca-de.html"),"w",encoding="utf-8").write(about_page_es()); written.append("acerca-de.html")
open(os.path.join(OUT,"juego-responsable.html"),"w",encoding="utf-8").write(responsible_gambling_page_es()); written.append("juego-responsable.html")
open(os.path.join(OUT,"noticias.html"),"w",encoding="utf-8").write(news_page_es()); written.append("noticias.html")
open(os.path.join(OUT,"cuota-de-2.html"),"w",encoding="utf-8").write(cuota_de_2_page_es()); written.append("cuota-de-2.html")
for a in ARTICLES_ES:
    open(os.path.join(OUT,f"{a['slug']}.html"),"w",encoding="utf-8").write(article_page_es(a)); written.append(f"{a['slug']}.html")
# Pages arabes (site complet, RTL)
open(os.path.join(OUT,"promo-codes-ar.html"),"w",encoding="utf-8").write(index_page_ar()); written.append("promo-codes-ar.html")
for b in BOOKMAKERS:
    open(os.path.join(OUT,f"{ar_slug(b)}.html"),"w",encoding="utf-8").write(bookmaker_page_ar(b)); written.append(f"{ar_slug(b)}.html")
open(os.path.join(OUT,"pronostics-ar.html"),"w",encoding="utf-8").write(predictions_page_ar().replace("</h1>", "</h1>" + _PG_CSS + nav_links_ar("pronostics-ar"), 1)); written.append("pronostics-ar.html")
_now_arc = datetime.datetime.now()
_up_arc = [m for m in MATCHS if not m.get("resultat") and m["dt"] >= _now_arc - datetime.timedelta(hours=3)]
_done_arc = sorted([m for m in MATCHS if m not in _up_arc], key=lambda m: m["dt"], reverse=True)
_old_arc = split_done(_done_arc)[1]
for _lg in ("fr", "en", "es", "ar"):
    for _ym, _lst in _old_arc.items():
        _fn = archive_href(_lg, _ym)
        open(os.path.join(OUT, _fn), "w", encoding="utf-8").write(archive_page(_lg, _ym, _lst, _old_arc)); written.append(_fn); ARCHIVE_PAGES.append(_fn)
print(f"  archives des pronostics : {len(ARCHIVE_PAGES)} page(s) pour {len(_old_arc)} mois")

open(os.path.join(OUT,"a-propos-ar.html"),"w",encoding="utf-8").write(about_page_ar()); written.append("a-propos-ar.html")
open(os.path.join(OUT,"jeu-responsable-ar.html"),"w",encoding="utf-8").write(responsible_gambling_page_ar()); written.append("jeu-responsable-ar.html")
open(os.path.join(OUT,"actualites-ar.html"),"w",encoding="utf-8").write(news_page_ar()); written.append("actualites-ar.html")
open(os.path.join(OUT,"cote-2-ar.html"),"w",encoding="utf-8").write(cote_de_2_page_ar()); written.append("cote-2-ar.html")
for a in ARTICLES_AR:
    open(os.path.join(OUT,f"{a['slug']}.html"),"w",encoding="utf-8").write(article_page_ar(a)); written.append(f"{a['slug']}.html")
# Pages Total Pair/Impair (4 langues)
for _lang, _sl in TPI_SLUG.items():
    open(os.path.join(OUT,_sl),"w",encoding="utf-8").write(tpi_page(_lang)); written.append(_sl)
# (medias copies en bloc plus bas)
# Pages Résultats (4 langues) + médias des preuves
for _lang, _sl in RESULTS_SLUG.items():
    open(os.path.join(OUT,_sl),"w",encoding="utf-8").write(results_page(_lang)); written.append(_sl)
# Copie des medias si le dossier source existe (portable hors environnement Claude)
_MEDIA_SRC = "/home/claude/site"
if os.path.isdir(_MEDIA_SRC):
    for _f in sorted(os.listdir(_MEDIA_SRC)):
        if _f.lower().endswith((".jpg",".jpeg",".png",".webp",".mp4",".gif",".svg",".ico")):
            shutil.copy(os.path.join(_MEDIA_SRC,_f), os.path.join(OUT,_f)); written.append(_f)
for a in ARTICLES:
    open(os.path.join(OUT,f"{a['slug']}.html"),"w",encoding="utf-8").write(article_page(a)); written.append(f"{a['slug']}.html")
for _vlang in ("fr","en","es","ar"):
    _vs=VIP_SLUG[_vlang]
    open(os.path.join(OUT,_vs),"w",encoding="utf-8").write(vip_page(_vlang)); written.append(_vs)
# Pages PAYS (FR) : hub + bookmaker x pays (seuls les combos de KEEP_COUNTRY_BK ont une URL dediee)
for _c in COUNTRIES:
    _hs = f"{cty_hub_slug(_c)}.html"
    open(os.path.join(OUT,_hs),"w",encoding="utf-8").write(country_hub_page(_c)); written.append(_hs)
    for _s in _c["books"]:
        if (_s, _c["slug"]) not in KEEP_COUNTRY_BK:
            continue
        _b = _bk(_s); _bs = f"{cty_bk_slug(_b,_c)}.html"
        open(os.path.join(OUT,_bs),"w",encoding="utf-8").write(country_bk_page(_b,_c)); written.append(_bs)
open(os.path.join(OUT,"sitemap.xml"),"w",encoding="utf-8").write(sitemap()); written.append("sitemap.xml")
_redirects = ""
for _w in sorted(set(x for x in written if x.endswith(".html"))):
    if _w in ("index.html", "google5d6ef3eb30a3bfc3.html"):
        continue
    _redirects += f'\n[[redirects]]\n  from = "/{_w[:-5]}"\n  to = "/{_w}"\n  status = 301\n  force = true\n'
# Redirections des 31 pages pays x bookmaker retirees (contenu >=97% duplique) vers la page
# bookmaker generique correspondante, avec et sans .html (voir KEEP_COUNTRY_BK plus haut).
_retired_redirects = ""
for _c in COUNTRIES:
    for _s in _c["books"]:
        if (_s, _c["slug"]) in KEEP_COUNTRY_BK:
            continue
        _old = f'{_s}-{_c["slug"]}'
        _target = f'{_s}.html'
        _retired_redirects += f'\n[[redirects]]\n  from = "/{_old}"\n  to = "/{_target}"\n  status = 301\n  force = true\n'
        _retired_redirects += f'\n[[redirects]]\n  from = "/{_old}.html"\n  to = "/{_target}"\n  status = 301\n  force = true\n'
for _old, _new in (("pronostic-cameroun-namibie-2026-11-11", "pronostic-cameroun-namibie-2026-11-12.html"),
                   ("prediction-cameroon-namibia-2026-11-11", "prediction-cameroon-namibia-2026-11-12.html"),
                   ("pronostic-cameroun-namibie-2026-11-11-ar", "pronostic-cameroun-namibie-2026-11-12-ar.html")):
    for _f in (_old, _old + ".html"):
        _retired_redirects += f'\n[[redirects]]\n  from = "/{_f}"\n  to = "/{_new}"\n  status = 301\n  force = true\n'
# Page « Matchs en direct » retiree (06/12/2026) : anciennes adresses -> pronostics.
if not DIRECT_ACTIF:
    for _old, _new in ((DIRECT_SLUG["fr"], "pronostics.html"), (DIRECT_SLUG["en"], "predictions.html")):
        for _f in (_old, _old + ".html"):
            _retired_redirects += f'\n[[redirects]]\n  from = "/{_f}"\n  to = "/{_new}"\n  status = 301\n  force = true\n'
# Concours retire (02/12/2026) : ses anciennes adresses renvoient vers les pronostics.
if not CONCOURS_ACTIF:
    for _old, _new in ((CONCOURS_SLUG["fr"], "pronostics.html"), (CONCOURS_SLUG["en"], "predictions.html")):
        for _f in (_old, _old + ".html"):
            _retired_redirects += f'\n[[redirects]]\n  from = "/{_f}"\n  to = "/{_new}"\n  status = 301\n  force = true\n'
for _lg in ("fr", "en", "es", "ar"):
    for _f in (GAINS_SLUG[_lg], GAINS_SLUG[_lg][:-5]):
        _retired_redirects += f'\n[[redirects]]\n  from = "/{_f}"\n  to = "/{RESULTS_SLUG[_lg]}"\n  status = 301\n  force = true\n'
# Anciennes affiches PNG (2 Mo) -> JPG legers : garde valides les liens deja partages
_affiche_redirects = "\n# Affiches : anciens PNG remplaces par des JPG legers (< 300 Ko)\n"
for _fn in sorted(AFFICHE_DIMS):
    _affiche_redirects += f'\n[[redirects]]\n  from = "/affiche-{_fn}.png"\n  to = "/affiche-{_fn}.jpg"\n  status = 301\n  force = true\n'
open(os.path.join(OUT,"netlify.toml"),"w",encoding="utf-8").write(
"# Desactive la reecriture d'URL de Netlify (Pretty URLs)\n"
"# Sans ca, /page.html est redirige vers /page => conflit avec les balises canonical\n"
"[build.processing]\n  skip_processing = false\n\n"
"[build.processing.html]\n  pretty_urls = false\n\n"
"# Redirections 301 des anciennes URL sans .html (heritage Pretty URLs)\n"
"# Elles consolident le jus SEO vers l'URL canonique et vident les doublons.\n"
+ _redirects +
"\n# Redirections 301 des pages pays x bookmaker a faible volume, consolidees vers la page\n"
"# bookmaker generique (voir KEEP_COUNTRY_BK) pour reduire le contenu quasi-duplique.\n"
+ _retired_redirects + _affiche_redirects); written.append("netlify.toml")
# Construction automatique par Netlify (depot GitHub) : meme fichier + section [build], a cote du script
_toml_site = open(os.path.join(OUT, "netlify.toml"), encoding="utf-8").read()
_toml_build = ('[build]\n  command = "python build2.py"\n  publish = "site"\n'
               '  ignore = "git diff --quiet $CACHED_COMMIT_REF $COMMIT_REF -- ."\n\n'
               '[build.environment]\n  PYTHON_VERSION = "3.12"\n\n')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "netlify.toml"), "w", encoding="utf-8").write(_toml_build + _toml_site)

def page_404():
    return head("Page introuvable | Cousin Marc Pronostic", "Cette page n'existe plus. Retrouve les codes promo, le coupon du jour et les pronostics de Cousin Marc.",
        f"{BASE}/404.html", nav=nav_fr()) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">Erreur 404</p>
<h1>Page <span class="hl">introuvable</span></h1>
<p class="sub">Le lien est peut-être ancien. Voici où aller :</p>
<div class="btnrow"><a class="cta" href="index.html">Codes promo</a><a class="cta alt" href="cote-de-2.html">⚽ Coupon du jour</a><a class="cta alt" href="https://t.me/marc_prono" rel="nofollow">✈️ Telegram</a></div>
</div></header>
<main class="wrap"><section style="border-bottom:none"><div class="related">{related_block("")}</div></section></main>
{footer_html()}
</body></html>"""
open(os.path.join(OUT,"404.html"),"w",encoding="utf-8").write(page_404().replace('<meta name="robots" content="index, follow">','<meta name="robots" content="noindex, follow">')); written.append("404.html")
MANIFEST = {
  "name": "Cousin Marc Pronostic",
  "short_name": "Cousin Marc",
  "description": "Codes promo paris sportifs, pronostics et coupons du jour.",
  "start_url": "/index.html",
  "scope": "/",
  "display": "standalone",
  "orientation": "portrait",
  "background_color": "#070b12",
  "theme_color": "#070b12",
  "lang": "fr",
  "icons": [
    {"src": "favicon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
    {"src": "favicon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    {"src": "apple-touch-icon.png", "sizes": "180x180", "type": "image/png"}
  ]
}
SW_JS = ("importScripts('https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.sw.js');\n" if ONESIGNAL_APP_ID else "") + """const V='cm-v2';
self.addEventListener('install',e=>{self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;const u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin)return;
/* Donnees vivantes (scores, votes, JSON) : jamais mises en cache, le navigateur va directement sur le reseau. */
if(u.pathname.indexOf('/api/')===0||u.pathname.indexOf('/.netlify/')===0||/\\.json$/.test(u.pathname))return;
const html=r.mode==='navigate'||(r.headers.get('accept')||'').includes('text/html');
if(html){e.respondWith(fetch(r).then(x=>{const c=x.clone();caches.open(V).then(h=>h.put(r,c));return x}).catch(()=>caches.match(r).then(x=>x||caches.match('/404.html'))))}
else{/* Fichiers statiques : on repond avec la copie locale (rapide) mais on la rafraichit toujours en arriere-plan. */
e.respondWith(caches.open(V).then(c=>c.match(r).then(hit=>{const net=fetch(r).then(y=>{if(y.ok)c.put(r,y.clone());return y}).catch(()=>hit);return hit||net})))}});
"""
open(os.path.join(OUT,"sw.js"),"w",encoding="utf-8").write(SW_JS); written.append("sw.js")
open(os.path.join(OUT,"manifest.json"),"w",encoding="utf-8").write(json.dumps(MANIFEST, ensure_ascii=False, indent=2)); written.append("manifest.json")

CSS += r"""
/* ==========================================================
   HABILLAGE 2026 V2 — plus de couleur, meme contenu
   (CSS seulement : textes, titres et liens inchanges pour Google)
   ========================================================== */
:root{--blue1:#3b82f6;--blue2:#1d4ed8;--navy:#0b1d5c;--gold:#facc15;--tint:#f5f8ff;
  --shadow:0 1px 2px rgba(11,29,92,.05),0 10px 28px rgba(11,29,92,.08);
  --shadow-lg:0 2px 6px rgba(11,29,92,.06),0 28px 64px rgba(11,29,92,.14)}
::selection{background:rgba(250,204,21,.45)}

/* Barre du haut : logo plus vivant */
nav.top .logo .dot{background:linear-gradient(135deg,var(--gold),#f59e0b);box-shadow:0 0 0 4px rgba(250,204,21,.22)}
.topffn{background:linear-gradient(135deg,#fff7d1,#fde68a)!important;border-color:#f59e0b!important;color:var(--navy)!important}

/* Accueil : fond du haut avec halo bleu et lignes de terrain tres legeres */
.home-hero{background:
  radial-gradient(900px 420px at 92% -10%,rgba(59,130,246,.22),transparent 60%),
  radial-gradient(700px 360px at -10% 110%,rgba(250,204,21,.16),transparent 60%),
  url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='600' height='300' viewBox='0 0 600 300'%3E%3Cg fill='none' stroke='%231d4ed8' stroke-opacity='.06' stroke-width='2'%3E%3Cpath d='M300 0v300'/%3E%3Ccircle cx='300' cy='150' r='70'/%3E%3Crect x='0' y='75' width='90' height='150'/%3E%3Crect x='510' y='75' width='90' height='150'/%3E%3C/g%3E%3C/svg%3E") center top/900px auto no-repeat,
  linear-gradient(180deg,#f3f7ff,#fff 70%)!important}
.hero{background:radial-gradient(800px 360px at 95% -20%,rgba(59,130,246,.16),transparent 60%),linear-gradient(180deg,#f5f8ff,#fff)}
h1 .hl,.hl{background:linear-gradient(90deg,var(--blue2),var(--blue1));-webkit-background-clip:text;background-clip:text;color:transparent}

/* Sections : alternance de fonds et petit badge au-dessus des titres */
.hsec:nth-of-type(even){background:var(--tint)}
.kicker{display:inline-block;background:linear-gradient(90deg,#e0ebff,#eef4ff);color:var(--blue2);padding:6px 12px;border-radius:999px;font-size:13px}
.hsec-head h2::after,main section>h2::after{content:"";display:block;width:56px;height:4px;border-radius:4px;margin-top:10px;background:linear-gradient(90deg,var(--blue2),var(--blue1) 60%,var(--gold))}
main section>h2{flex-wrap:wrap}
main section>h2::after{flex-basis:100%;max-width:56px}
h2 .num{background:linear-gradient(135deg,var(--blue2),var(--blue1));color:#fff}
.vidtext .kicker,.vhero .kicker,.tgband .kicker{background:rgba(147,197,253,.16);color:#93c5fd}

/* Boutons */
.cta:not(.alt){background:linear-gradient(135deg,var(--blue1),var(--blue2));border-color:transparent;box-shadow:0 8px 22px rgba(29,78,216,.28)}
.cta{transition:transform .15s,box-shadow .15s,filter .15s}
@media(hover:hover){.cta:hover{transform:translateY(-1px)}.cta:not(.alt):hover{box-shadow:0 12px 28px rgba(29,78,216,.36)}}
.tgo{background:linear-gradient(135deg,var(--blue1),var(--blue2))!important;color:#fff!important}

/* Cartes */
.tcard,.mcard,.vproof-card,.hubcard,.related a,.tablecard,.coupon-card,.fact,.vplan,.vmode,.author{border-color:#e4eaf6!important;box-shadow:var(--shadow)}
.tcard{border-top:4px solid var(--blue1)!important}
.tcard:nth-child(2){border-top-color:var(--gold)!important}
.tcard:nth-child(3){border-top-color:#f97316!important}
@media(hover:hover){.related a:hover,.hubcard:hover,.vproof-card:hover{transform:translateY(-3px);box-shadow:var(--shadow-lg)}}
.vproof-card,.related a,.hubcard{transition:transform .18s,box-shadow .18s}
.mpick{background:linear-gradient(90deg,#eef4ff,#f8fbff)!important;border-color:#bcd2ff!important}
.mstatus.soon{background:#fff7d1;color:#92400e}
.mstatus.win{background:#dcfce7;color:#166534}
.mstatus.lose{background:#fee2e2;color:#991b1b}

/* Codes promo */
.tcode,.bkcodebox{background-color:#f3f7ff!important;border-color:var(--blue1)!important}
.copybtn-mini{background:linear-gradient(135deg,#111827,#0b1d5c)!important}

/* Liste des bookmakers : lignes plus aerees */
.bklist{border-radius:20px;overflow:hidden;box-shadow:var(--shadow);background:#fff}
@media(hover:hover){.bkrow:hover{background:#f8fbff}}

/* Tableaux */
table thead th{background:#eef4ff!important;color:var(--navy)!important}
table tbody tr:nth-child(even){background:#fafcff}

/* Pied de page bleu nuit */
footer{background:linear-gradient(180deg,#0b1d5c,#070f33)!important;border-top:4px solid var(--blue1)}
footer a:hover{color:var(--gold)!important}
footer .warn{border-color:rgba(147,197,253,.25)!important;background:rgba(255,255,255,.03)}

@media(prefers-reduced-motion:reduce){.cta,.vproof-card,.related a,.hubcard{transition:none}}
"""


CSS += r"""
/* ==========================================================
   VERRE LIQUIDE — boutons et cartes comme du plastique transparent rempli d'eau
   (decoratif seulement : textes, titres et liens inchanges)
   ========================================================== */
:root{--lq-rim:inset 0 2px 1px rgba(255,255,255,.7),inset 0 -3px 7px rgba(0,10,60,.22),inset 0 0 0 1px rgba(255,255,255,.16)}

/* 1. Boutons de couleur : goutte brillante (reflet en haut, profondeur en bas) */
.cta,.tgo,.bkjoin,.copybtn-mini,.toptg,.topffn,.chip,.social a,.tmore,.langlink{position:relative;overflow:hidden;isolation:isolate}
.cta::after,.tgo::after,.bkjoin::after,.copybtn-mini::after,.toptg::after,.topffn::after,.chip::after,.social a::after,.tmore::after{
  content:"";position:absolute;left:8%;right:8%;top:2px;height:42%;border-radius:999px;pointer-events:none;z-index:1;
  background:linear-gradient(180deg,rgba(255,255,255,.5),rgba(255,255,255,0));opacity:.6}
.cta:not(.alt),.tgo,.bkjoin,.copybtn-mini,.toptg,.social a{box-shadow:var(--lq-rim),0 8px 20px rgba(29,78,216,.26)!important}
.bkjoin,.tgo{background:linear-gradient(135deg,#3b82f6,#1d4ed8)!important}
.chip[data-v]{box-shadow:inset 0 0 0 999px rgba(0,0,0,.26),var(--lq-rim),0 6px 14px rgba(11,29,92,.18)}
.chip[data-v].on{box-shadow:inset 0 0 0 999px rgba(0,0,0,.1),var(--lq-rim),0 6px 14px rgba(11,29,92,.18)}

/* 2. Boutons clairs : plastique transparent teinte d'eau bleue */
.cta.alt,.tmore,.chip:not([data-v]):not(.on),.langlink,.topffn{
  background:linear-gradient(180deg,rgba(255,255,255,.96),rgba(226,236,255,.78))!important;
  border:1px solid rgba(147,197,253,.75)!important;
  box-shadow:inset 0 2px 1px #fff,inset 0 -7px 14px rgba(59,130,246,.14),0 6px 16px rgba(29,78,216,.10)!important}
.topffn{background:linear-gradient(180deg,#fffbe6,#fde68a)!important;border-color:#f5c542!important;box-shadow:inset 0 2px 1px #fff,inset 0 -6px 12px rgba(217,119,6,.22),0 6px 14px rgba(217,119,6,.18)!important}

/* 3. Logos des bookmakers dans une goutte d'eau */
img.blogo{border-radius:50%;padding:3px;background:radial-gradient(circle at 30% 25%,#fff,rgba(219,234,254,.9) 60%,rgba(147,197,253,.7));
  box-shadow:inset 0 2px 1px #fff,inset 0 -3px 6px rgba(29,78,216,.25),0 0 0 1px rgba(147,197,253,.7),0 6px 14px rgba(29,78,216,.18);object-fit:contain}

/* 4. Cartes : bloc de verre clair (reflet en haut, eau bleutee au fond) */
.tcard,.mcard,.coupon-card,.vproof-card,.hubcard,.fact,.wcard{
  background:linear-gradient(170deg,#fff 0%,#fff 55%,rgba(232,241,255,.95) 100%)!important;
  box-shadow:inset 0 1px 0 #fff,inset 0 -14px 28px rgba(59,130,246,.07),0 1px 2px rgba(11,29,92,.05),0 14px 34px rgba(11,29,92,.10)!important}
.bklist{background:linear-gradient(180deg,#fff,#f6f9ff)!important;box-shadow:inset 0 1px 0 #fff,0 14px 34px rgba(11,29,92,.10)!important}
.tcode,.bkcodebox{background:linear-gradient(180deg,rgba(255,255,255,.95),rgba(224,235,255,.85))!important;box-shadow:inset 0 2px 1px #fff,inset 0 -5px 10px rgba(59,130,246,.12)}

/* 5. Barre du haut et menu : verre depoli */
nav.top{background:linear-gradient(180deg,rgba(255,255,255,.78),rgba(255,255,255,.6))!important;
  -webkit-backdrop-filter:blur(18px) saturate(1.9);backdrop-filter:blur(18px) saturate(1.9);
  box-shadow:inset 0 -1px 0 rgba(255,255,255,.7),0 8px 24px rgba(11,29,92,.06)}
.navpanel{background:linear-gradient(170deg,rgba(255,255,255,.86),rgba(235,243,255,.80))!important;
  -webkit-backdrop-filter:blur(22px) saturate(1.8);backdrop-filter:blur(22px) saturate(1.8);
  border-left:1px solid rgba(255,255,255,.9);box-shadow:inset 2px 0 1px rgba(255,255,255,.9),-20px 0 60px rgba(11,29,92,.18)!important}
.navpanel-links a{border:1px solid transparent;transition:background .2s,border-color .2s}
.navpanel-links a.active,.navpanel-links a:hover{background:linear-gradient(180deg,rgba(255,255,255,.95),rgba(219,234,254,.8))!important;border-color:rgba(147,197,253,.7);box-shadow:inset 0 2px 1px #fff,inset 0 -5px 10px rgba(59,130,246,.12)}
.navpanel.open .navpanel-links a{animation:cm-wet .7s cubic-bezier(.2,.9,.25,1) both}
.navpanel.open .navpanel-links a:nth-child(2){animation-delay:.04s}.navpanel.open .navpanel-links a:nth-child(3){animation-delay:.08s}
.navpanel.open .navpanel-links a:nth-child(4){animation-delay:.12s}.navpanel.open .navpanel-links a:nth-child(5){animation-delay:.16s}
.navpanel.open .navpanel-links a:nth-child(6){animation-delay:.2s}.navpanel.open .navpanel-links a:nth-child(n+7){animation-delay:.24s}

/* 6. Zones bleu nuit (video, bandeau Telegram) : lumieres colorees + vrai verre liquide */
.vidhero,.tgband{background:radial-gradient(420px 260px at 12% 15%,rgba(37,99,235,.55),transparent 70%),radial-gradient(380px 260px at 92% 30%,rgba(124,58,237,.42),transparent 70%),radial-gradient(360px 240px at 60% 110%,rgba(6,182,212,.35),transparent 70%),#0b1033!important}
.vidhero .cta,.tgband .cta,.vhero .cta.alt,footer .cta.alt{background:linear-gradient(160deg,rgba(255,255,255,.22),rgba(255,255,255,.06) 50%,rgba(120,160,255,.12))!important;
  -webkit-backdrop-filter:blur(6px) saturate(1.8);backdrop-filter:blur(6px) saturate(1.8);color:#fff!important;
  border:1.5px solid rgba(255,255,255,.32)!important;
  box-shadow:inset 2px 3px 1px -1px rgba(255,255,255,.85),inset -2px -3px 2px -1px rgba(160,190,255,.35),inset 0 0 22px rgba(255,255,255,.1),0 16px 34px rgba(0,0,20,.45)!important}
.vidtext .kicker,.tgband .kicker{background:linear-gradient(160deg,rgba(255,255,255,.2),rgba(255,255,255,.05))!important;border:1px solid rgba(255,255,255,.28);box-shadow:inset 0 1px 1px rgba(255,255,255,.6)}
.vidhero .yt-facade{box-shadow:inset 0 0 0 1px rgba(255,255,255,.25),0 24px 60px rgba(0,0,20,.55)!important}

/* Choix du moyen de paiement (comparateur) : verre clair, et bleu nuit une fois choisi */
.cmp-c .chip[data-v*=" "]:not(.on),.chip[data-v*=" "]:not(.on){color:var(--ink)!important;text-shadow:none!important;
  background:linear-gradient(180deg,rgba(255,255,255,.96),rgba(226,236,255,.78))!important;border:1px solid rgba(147,197,253,.75)!important;
  box-shadow:inset 0 2px 1px #fff,inset 0 -7px 14px rgba(59,130,246,.14),0 6px 16px rgba(29,78,216,.10)!important}
.cmp-c .chip[data-v*=" "].on,.chip[data-v*=" "].on{color:#fff!important;background:linear-gradient(135deg,#1e3a8a,#0b1d5c)!important;outline:none!important;
  box-shadow:var(--lq-rim),0 8px 18px rgba(11,29,92,.28)!important}

/* 7. Animations : la goutte s'ecrase au toucher, onde d'eau, apparition « mouillee » */
.cm-sq{animation:cm-squish .5s cubic-bezier(.3,1.6,.4,1)!important}
@keyframes cm-squish{0%{transform:scale(1)}25%{transform:scale(1.08,.88)}50%{transform:scale(.95,1.06)}75%{transform:scale(1.02,.98)}100%{transform:scale(1)}}
.cm-rip{position:fixed;z-index:9998;pointer-events:none;border-radius:50%;width:150px;height:150px;margin:-75px 0 0 -75px;
  border:2px solid rgba(96,165,250,.8);box-shadow:0 0 14px rgba(147,197,253,.6),inset 0 0 12px rgba(147,197,253,.5);animation:cm-rip .7s ease-out forwards}
@keyframes cm-rip{from{transform:scale(0);opacity:1}to{transform:scale(1);opacity:0}}
.cm-wet{animation:cm-wet .9s cubic-bezier(.2,.9,.25,1) both}
@keyframes cm-wet{0%{transform:scale(.94,.94)}40%{transform:scale(1.025,.975)}65%{transform:scale(.99,1.012)}85%{transform:scale(1.004,.996)}100%{transform:none}}
@media(prefers-reduced-motion:reduce){.cm-sq,.cm-wet,.navpanel.open .navpanel-links a{animation:none!important}.cm-rip{display:none}}

/* 8. Petits telephones (html.cm-lite, pose par VT_HEAD) : pas de flou ni d'animation, le design reste le meme */
html.cm-lite *{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
html.cm-lite nav.top{background:#fff!important}
html.cm-lite .navpanel{background:linear-gradient(170deg,#fff,#eef4ff)!important}
html.cm-lite .vidhero .cta,html.cm-lite .tgband .cta,html.cm-lite .vhero .cta.alt,html.cm-lite footer .cta.alt{background:rgba(255,255,255,.14)!important}
html.cm-lite .navpanel.open .navpanel-links a,html.cm-lite .tcode,html.cm-lite .codebox .code,html.cm-lite .wtrack,html.cm-lite .ticker-track{animation:none!important}
html.cm-lite .winmarq,html.cm-lite .ticker{overflow-x:auto}
"""

CSS += r'''
/* ==========================================================
   STYLE V3 : hauts de page sombres et vivants (ballon anime), boutique livres
   CSS seulement : les textes et les liens ne changent pas (SEO)
   ========================================================== */
.hero{background:
  radial-gradient(520px 280px at 90% 8%,rgba(250,204,21,.25),transparent 62%),
  radial-gradient(680px 360px at 4% 115%,rgba(59,130,246,.40),transparent 62%),
  linear-gradient(135deg,#061024 0%,#0b1d5c 55%,#13338a 100%)!important;
  border-bottom:0!important;overflow:hidden;position:relative}
.hero::before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.08) 1px,transparent 1.2px);background-size:22px 22px;pointer-events:none}
.hero::after{content:"";position:absolute;right:-22px;bottom:-22px;width:118px;height:118px;opacity:.5;
  background:url("data:image/svg+xml;utf8,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20200%20200%22%20width=%22200%22%20height=%22200%22%3E%3Cdefs%3E%3CradialGradient%20id=%22hg%22%20cx=%2236%25%22%20cy=%2230%25%22%20r=%2280%25%22%3E%3Cstop%20offset=%220%22%20stop-color=%22%23ffffff%22/%3E%3Cstop%20offset=%22.55%22%20stop-color=%22%23eef1f6%22/%3E%3Cstop%20offset=%221%22%20stop-color=%22%23b9c2d3%22/%3E%3C/radialGradient%3E%3CradialGradient%20id=%22hs%22%20cx=%2250%25%22%20cy=%2250%25%22%20r=%2250%25%22%3E%3Cstop%20offset=%22.7%22%20stop-color=%22%23000%22%20stop-opacity=%220%22/%3E%3Cstop%20offset=%221%22%20stop-color=%22%230b1a3a%22%20stop-opacity=%22.45%22/%3E%3C/radialGradient%3E%3CclipPath%20id=%22hc%22%3E%3Ccircle%20cx=%22100%22%20cy=%22100%22%20r=%2294%22/%3E%3C/clipPath%3E%3C/defs%3E%3Ccircle%20cx=%22100%22%20cy=%22100%22%20r=%2294%22%20fill=%22url(%23hg)%22/%3E%3Cg%20clip-path=%22url(%23hc)%22%20fill=%22%2312182b%22%20stroke=%22%2312182b%22%20stroke-linejoin=%22round%22%20stroke-width=%222%22%3E%3Cpolygon%20points=%22100.0,73.0%20125.7,91.7%20115.9,121.8%2084.1,121.8%2074.3,91.7%22/%3E%3Cpolygon%20points=%22100.0,38.0%2076.2,20.7%2085.3,-7.2%20114.7,-7.2%20123.8,20.7%22/%3E%3Cpolygon%20points=%22159.0,80.8%20168.0,52.9%20197.4,52.9%20206.5,80.8%20182.7,98.1%22/%3E%3Cpolygon%20points=%22136.4,150.2%20165.8,150.2%20174.9,178.1%20151.1,195.4%20127.4,178.1%22/%3E%3Cpolygon%20points=%2263.6,150.2%2072.6,178.1%2048.9,195.4%2025.1,178.1%2034.2,150.2%22/%3E%3Cpolygon%20points=%2241.0,80.8%2017.3,98.1%20-6.5,80.8%202.6,52.9%2032.0,52.9%22/%3E%3C/g%3E%3Cg%20clip-path=%22url(%23hc)%22%20stroke=%22%2312182b%22%20stroke-width=%222.2%22%20stroke-linecap=%22round%22%20fill=%22none%22%3E%3Cline%20x1=%22100.0%22%20y1=%2273.0%22%20x2=%22100.0%22%20y2=%2238.0%22/%3E%3Cline%20x1=%22125.7%22%20y1=%2291.7%22%20x2=%22159.0%22%20y2=%2280.8%22/%3E%3Cline%20x1=%22115.9%22%20y1=%22121.8%22%20x2=%22136.4%22%20y2=%22150.2%22/%3E%3Cline%20x1=%2284.1%22%20y1=%22121.8%22%20x2=%2263.6%22%20y2=%22150.2%22/%3E%3Cline%20x1=%2274.3%22%20y1=%2291.7%22%20x2=%2241.0%22%20y2=%2280.8%22/%3E%3Cline%20x1=%2276.2%22%20y1=%2220.7%22%20x2=%22182.7%22%20y2=%2298.1%22/%3E%3Cline%20x1=%22168.0%22%20y1=%2252.9%22%20x2=%22127.4%22%20y2=%22178.1%22/%3E%3Cline%20x1=%22165.8%22%20y1=%22150.2%22%20x2=%2234.2%22%20y2=%22150.2%22/%3E%3Cline%20x1=%2272.6%22%20y1=%22178.1%22%20x2=%2232.0%22%20y2=%2252.9%22/%3E%3Cline%20x1=%2217.3%22%20y1=%2298.1%22%20x2=%22123.8%22%20y2=%2220.7%22/%3E%3C/g%3E%3Ccircle%20cx=%22100%22%20cy=%22100%22%20r=%2294%22%20fill=%22url(%23hs)%22/%3E%3Cellipse%20cx=%2272%22%20cy=%2258%22%20rx=%2226%22%20ry=%2214%22%20fill=%22%23fff%22%20opacity=%22.55%22%20transform=%22rotate(-30%2072%2058)%22/%3E%3Ccircle%20cx=%22100%22%20cy=%22100%22%20r=%2294%22%20fill=%22none%22%20stroke=%22%230b1a3a%22%20stroke-opacity=%22.25%22%20stroke-width=%221.5%22/%3E%3C/svg%3E") center/contain no-repeat;animation:cmfloat 6s ease-in-out infinite;pointer-events:none;filter:drop-shadow(0 14px 18px rgba(0,0,0,.45))}
@media(min-width:900px){.hero::after{right:7%;top:50%;bottom:auto;margin-top:-120px;width:240px;height:240px;opacity:1}}
@media(max-width:480px){.topcart{width:34px;height:34px;font-size:16px}.navright{gap:3px}.topffn{padding:0 9px!important;font-size:14px!important}.toptg,.burger{width:40px!important}nav.top .wrap{gap:8px}}
@keyframes cmfloat{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-14px) rotate(16deg)}}
@media(prefers-reduced-motion:reduce){.hero::after,.shlogo,.shlogo::before,.bk3 .bk{animation:none!important}}
.hero .wrap{position:relative;z-index:1}
.hero .wrap>h1,.hero .wrap>h2{color:#fff}
.hero .wrap>p,.hero .wrap>.sub{color:#d6def5}
.hero .wrap>p b,.hero .wrap>p strong,.hero .wrap>.sub b{color:#fff}
.hero .eyebrow a{color:#fde68a!important;text-decoration:underline;text-underline-offset:3px}
.hero .eyebrow{color:#f6d56a}.hero .eyebrow::before{background:#facc15;box-shadow:0 0 0 4px rgba(250,204,21,.25)}
.hero h1 .hl,.hero .hl{background:none!important;background-image:linear-gradient(90deg,#facc15,#fb923c)!important;-webkit-background-clip:text!important;background-clip:text!important;-webkit-text-fill-color:transparent;color:transparent!important}
.hero a.cta.alt{background:rgba(255,255,255,.1);color:#fff;border-color:rgba(255,255,255,.35)}

/* ---------- Boutique « Mes livres » ---------- */
.shopbg{background:radial-gradient(700px 320px at 50% 0%,rgba(59,130,246,.22),transparent 65%),linear-gradient(180deg,#071027,#0a1740 60%,#071027);color:#fff;padding:34px 0 46px}
.shopbg h2{color:#fff;border:0;text-align:center;margin:0 0 6px;font-size:26px}
.shopbg .shsub{text-align:center;color:#b9c6ea;margin:0 0 22px;font-size:15px}
.shgrid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px}
.shc{background:linear-gradient(160deg,rgba(255,255,255,.09),rgba(255,255,255,.03));border:1px solid rgba(255,255,255,.14);border-radius:22px;padding:20px 16px 18px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:9px;position:relative;backdrop-filter:blur(4px)}
.shc h3{color:#fff;font-size:18px;margin:2px 0 0;line-height:1.2}
.shc .tg{color:#c3cff0;font-size:14px;margin:0}
.chips{display:flex;flex-wrap:wrap;gap:6px;justify-content:center}
.chips span{font-size:13px;font-weight:600;padding:4px 10px;border-radius:99px;background:rgba(250,204,21,.14);color:#fde68a;border:1px solid rgba(250,204,21,.3)}
.shp{font-size:26px;font-weight:800;color:#facc15;line-height:1}
.shp small{display:block;font-size:13px;font-weight:500;color:#b9c6ea;margin-top:3px}
.shb{display:inline-flex;justify-content:center;align-items:center;text-decoration:none;font-weight:700;font-size:15px;border-radius:13px;padding:12px 18px;border:0;background:linear-gradient(90deg,#f59e0b,#f97316);color:#1a1205;cursor:pointer;font-family:inherit;width:100%;box-shadow:0 8px 22px rgba(249,115,22,.35)}
.shb.alt{background:rgba(255,255,255,.1);color:#fff;box-shadow:none;border:1px solid rgba(255,255,255,.25)}
.shc .st{position:absolute;top:14px;right:14px;font-size:12px;font-weight:800;letter-spacing:.5px;padding:4px 10px;border-radius:99px;background:#16a34a;color:#fff;z-index:3}
.shc .st.soon{background:#475569}
.bk3{perspective:900px;height:236px;display:flex;align-items:center;justify-content:center;margin-bottom:4px}
.bk3 .bk{width:150px;height:210px;position:relative;transform-style:preserve-3d;transform:rotateY(-26deg) rotateX(3deg);transition:transform .5s;animation:bkfloat 5s ease-in-out infinite}
.bk3:hover .bk{transform:rotateY(-8deg) rotateX(2deg)}
@keyframes bkfloat{0%,100%{margin-top:0}50%{margin-top:-9px}}
.bk3 .bk>div{position:absolute;top:0;left:0}
.bk3 .front{width:150px;height:210px;transform:translateZ(11px);border-radius:3px 9px 9px 3px;padding:14px 12px;display:flex;flex-direction:column;justify-content:space-between;color:#fff;box-shadow:inset 6px 0 10px rgba(0,0,0,.28),inset -2px 0 0 rgba(255,255,255,.12),0 18px 28px rgba(0,0,0,.55);overflow:hidden}
.bk3 .front::before{content:"";position:absolute;left:10px;top:0;bottom:0;width:2px;background:rgba(0,0,0,.25)}
.bk3 .front::after{content:"";position:absolute;inset:0;background:linear-gradient(115deg,rgba(255,255,255,.28),transparent 38%);pointer-events:none}
.bk3 .front small{font-size:8.5px;letter-spacing:1.5px;font-weight:700;text-transform:uppercase;color:#fde68a;position:relative}
.bk3 .front b{font-size:15px;line-height:1.15;color:#fff;position:relative;display:block;margin-top:3px}
.bk3 .front .ill{display:flex;justify-content:center;align-items:center;flex:1;position:relative}
.bk3 .front .ill svg{width:78px;height:78px;filter:drop-shadow(0 6px 8px rgba(0,0,0,.45))}
.bk3 .front i{font-style:normal;font-size:8.5px;color:#e6ecff;position:relative}
.bk3 .back{width:150px;height:210px;transform:translateZ(-11px);background:#10162b;border-radius:9px 3px 3px 9px}
.bk3 .spine{left:-11px;width:22px;height:210px;transform:rotateY(-90deg);background:linear-gradient(90deg,rgba(0,0,0,.55),rgba(255,255,255,.14))}
.bk3 .pgs{left:139px;width:22px;height:206px;top:2px;transform:rotateY(90deg);background:repeating-linear-gradient(90deg,#f4efe1 0 1px,#d8d1bd 1px 2px)}
.shsteps{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:26px 0 8px}
.shsteps div{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:14px;text-align:center;font-size:14.5px;color:#e6ecff}
.shsteps b{display:flex;margin:0 auto 6px;width:34px;height:34px;border-radius:50%;background:linear-gradient(135deg,#facc15,#f97316);color:#1a1205;align-items:center;justify-content:center;font-size:16px}
.spt{display:grid;grid-template-columns:repeat(auto-fit,minmax(92px,1fr));gap:12px;margin:14px 0 4px}
.spt div{text-align:center;color:#c3cff0;font-size:13px}
.spt svg{width:56px;height:56px;display:block;margin:0 auto 6px;filter:drop-shadow(0 6px 8px rgba(0,0,0,.45));animation:cmfloat 7s ease-in-out infinite}
.spt small{display:block;color:#7f8fba;font-size:12px}
.shlogo{position:relative;width:150px;height:150px;border-radius:50%;margin:0 auto;display:flex;align-items:center;justify-content:center}
.shlogo::before{content:"";position:absolute;inset:-14px;border-radius:50%;background:conic-gradient(from 0deg,#facc15,#f97316,#3b82f6,#facc15);filter:blur(14px);opacity:.75;animation:cmspin 8s linear infinite}
.shlogo img{position:relative;width:150px;height:150px;border-radius:50%;box-shadow:0 10px 30px rgba(0,0,0,.5)}
.shlogo .minibook{position:absolute;right:-18px;bottom:-6px;width:62px;height:62px;z-index:2;animation:cmfloat 5s ease-in-out infinite;filter:drop-shadow(0 8px 10px rgba(0,0,0,.5))}
@keyframes cmspin{to{transform:rotate(360deg)}}
.hero-shop::after{display:none!important}
.hero-shop h1{color:#fff}.hero-shop p{color:#d6def5}
.hero-shop .shhero{display:grid;grid-template-columns:1fr;gap:22px;align-items:center}
@media(min-width:800px){.hero-shop .shhero{grid-template-columns:1.2fr .8fr}}
.shnote{margin-top:22px;text-align:center;font-size:13px;color:#9fb0dd}
.shnote a{color:#fde68a}
#shcart{background:#0a1740!important;color:#fff;border-top:1px solid rgba(255,255,255,.2)!important}
#shcart li button{color:#fca5a5}
'''
CSS += r'''
/* ==========================================================
   RANGEMENT : en-tete sombre, menu colore, page gains, VIP (paiement d'abord)
   ========================================================== */
nav.top{background:linear-gradient(90deg,#061024,#0b1d5c)!important;border-bottom:1px solid rgba(255,255,255,.12)!important;backdrop-filter:none!important}
nav.top .logo{color:#fff!important}
nav.top .logo b{color:#facc15!important}
nav.top .logo img{box-shadow:0 0 0 2px rgba(250,204,21,.55),0 4px 14px rgba(0,0,0,.4)}
.toplinks a{color:#d6def5!important}
.toplinks a:hover{background:rgba(255,255,255,.12)!important;color:#fff!important}
.toplinks a.vip{background:linear-gradient(90deg,#facc15,#f97316)!important;color:#1a1205!important}
.toplang{border-left-color:rgba(255,255,255,.2)!important}
.toplang a{color:#9fb0dd!important}
.toplang a:hover{color:#fff!important;background:rgba(255,255,255,.12)!important}
.burger{background:rgba(255,255,255,.1)!important;border-color:rgba(255,255,255,.25)!important}
.burger span{background:#fff!important}
.topico{display:flex;align-items:center;justify-content:center;width:36px;height:36px;border-radius:50%;color:#fff;text-decoration:none;flex:none}
.topico svg{width:19px;height:19px}
.topico.wa{background:#25d366}.topico.tgi{background:#229ed9}.topico.ct{background:linear-gradient(135deg,#facc15,#f97316);color:#1a1205}
.topcart{background:rgba(255,255,255,.14)!important}
.navright{gap:6px!important}
@media(max-width:480px){.topico{width:32px;height:32px}.topico svg{width:17px;height:17px}.navright{gap:4px!important}nav.top .logo{font-size:17px!important;gap:6px!important}nav.top .logo img{width:36px!important;height:36px!important}.burger{width:38px!important;height:38px!important}}
/* menu : tuiles colorees */
.navpanel{background:linear-gradient(170deg,#061024,#0b1d5c 70%,#13338a)!important;border-left:1px solid rgba(255,255,255,.12)}
.navpanel-head{color:#fff!important;border-bottom-color:rgba(255,255,255,.15)!important}
.navpanel-links{gap:8px!important}
.navpanel-links a{color:#fff!important;background:rgba(255,255,255,.07)!important;border:1px solid rgba(255,255,255,.12)!important;box-shadow:none!important;animation:none!important}
.navpanel-links a:hover,.navpanel-links a.active{background:rgba(250,204,21,.16)!important;border-color:rgba(250,204,21,.55)!important;color:#fde68a!important;box-shadow:none!important}
.navpanel-links .ic{width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,rgba(250,204,21,.28),rgba(249,115,22,.28));display:flex;align-items:center;justify-content:center;font-size:18px}
.navpanel-lang{border-top-color:rgba(255,255,255,.15)!important}
.navpanel-lang a{color:#c9d6f5!important}
.navmask{background:rgba(3,8,22,.6)!important}
/* accueil : bandeau gains + lien resultats */
.gainsband{padding:20px 0}
.gainsband .gb{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between;background:linear-gradient(120deg,#0b1d5c,#13338a);border:1px solid rgba(250,204,21,.4);border-radius:20px;padding:20px 22px;color:#fff;box-shadow:0 12px 30px rgba(11,29,92,.25)}
.gainsband b{display:block;font-size:20px;color:#fde68a}
.gainsband span{color:#c9d6f5;font-size:14.5px}
.facts1{display:flex;flex-direction:column;gap:14px;justify-content:center}
.resbox{display:flex;align-items:center;gap:12px;text-decoration:none;background:var(--soft);border:1px solid var(--line);border-radius:16px;padding:16px 18px;color:var(--ink)}
.resbox span{font-size:24px}.resbox b{flex:1}.resbox i{font-style:normal;font-size:20px;color:var(--green-ink)}
/* page gains */
.gwall{columns:2 160px;column-gap:12px;margin:26px 0}
@media(min-width:760px){.gwall{columns:4 200px}}
.gcard{break-inside:avoid;margin:0 0 12px;background:#0b1d5c;border-radius:16px;overflow:hidden;box-shadow:0 8px 22px rgba(11,29,92,.2)}
.gcard img{display:block;width:100%;height:auto;background:#fff}
.gcard figcaption{padding:9px 11px 11px;color:#fff;font-size:13px;display:flex;flex-direction:column;gap:2px}
.gcard figcaption b{font-size:13px;line-height:1.25}
.gcard figcaption span{color:#c9d6f5}
.gcard figcaption strong{color:#4ade80;font-size:14px}
.gvip{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between;background:linear-gradient(120deg,#0b1d5c,#13338a);border-radius:20px;padding:22px;color:#fff;margin-bottom:36px}
.gvip b{display:block;font-size:20px;color:#fde68a}.gvip span{color:#c9d6f5}
/* VIP : formules + paiement en premier, sur fond fonce */
.vpaywrap{background:radial-gradient(520px 260px at 90% 0%,rgba(250,204,21,.18),transparent 62%),linear-gradient(160deg,#061024,#0b1d5c 60%,#13338a);border-radius:26px;padding:26px 16px 30px;margin:26px 0 8px;color:#fff}
.vpaywrap h2,.vpaywrap h3{color:#fff;border:0}
.vpaywrap .muted,.vpaywrap p.muted{color:#b9c6ea}
.vpaywrap ol.steps li{background:rgba(255,255,255,.08);color:#e6ecff}
.vpaywrap ol.steps li::before{background:linear-gradient(135deg,#facc15,#f97316);color:#1a1205}
.vpaywrap .vmomo,.vpaywrap .vcrypto{background:#fff;color:#0a0d0b;border-color:#facc15}
.vpaywrap .vplan{border-color:rgba(255,255,255,.2)}
.vpaywrap .vwarn{background:rgba(250,204,21,.12);color:#fde68a;border-color:rgba(250,204,21,.4)}
.vpaywrap .vproof p{color:#b9c6ea}
.vdown{display:flex;align-items:center;justify-content:center;gap:12px;text-decoration:none;font-weight:800;font-size:18px;color:var(--ink);padding:22px 0 8px}
.vdown i{font-style:normal;width:40px;height:40px;border-radius:50%;background:linear-gradient(135deg,#facc15,#f97316);color:#1a1205;display:flex;align-items:center;justify-content:center;animation:vbounce 1.6s ease-in-out infinite}
@keyframes vbounce{0%,100%{transform:translateY(0)}50%{transform:translateY(6px)}}
'''
CSS += r'''
/* ---------- accueil : haut de page sombre et vivant ---------- */
.home-hero{background:
  radial-gradient(520px 280px at 90% 8%,rgba(250,204,21,.25),transparent 62%),
  radial-gradient(680px 360px at 4% 115%,rgba(59,130,246,.40),transparent 62%),
  linear-gradient(135deg,#061024 0%,#0b1d5c 55%,#13338a 100%)!important;position:relative;overflow:hidden;border-bottom:0!important}
.home-hero::before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.08) 1px,transparent 1.2px);background-size:22px 22px;pointer-events:none}
.home-hero::after{content:"";position:absolute;right:-22px;top:18px;width:110px;height:110px;opacity:.45;background:url("data:image/svg+xml;utf8,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%20200%20200%22%20width=%22200%22%20height=%22200%22%3E%3Cdefs%3E%3CradialGradient%20id=%22h2g%22%20cx=%2236%25%22%20cy=%2230%25%22%20r=%2280%25%22%3E%3Cstop%20offset=%220%22%20stop-color=%22%23ffffff%22/%3E%3Cstop%20offset=%22.55%22%20stop-color=%22%23eef1f6%22/%3E%3Cstop%20offset=%221%22%20stop-color=%22%23b9c2d3%22/%3E%3C/radialGradient%3E%3CradialGradient%20id=%22h2s%22%20cx=%2250%25%22%20cy=%2250%25%22%20r=%2250%25%22%3E%3Cstop%20offset=%22.7%22%20stop-color=%22%23000%22%20stop-opacity=%220%22/%3E%3Cstop%20offset=%221%22%20stop-color=%22%230b1a3a%22%20stop-opacity=%22.45%22/%3E%3C/radialGradient%3E%3CclipPath%20id=%22h2c%22%3E%3Ccircle%20cx=%22100%22%20cy=%22100%22%20r=%2294%22/%3E%3C/clipPath%3E%3C/defs%3E%3Ccircle%20cx=%22100%22%20cy=%22100%22%20r=%2294%22%20fill=%22url(%23h2g)%22/%3E%3Cg%20clip-path=%22url(%23h2c)%22%20fill=%22%2312182b%22%20stroke=%22%2312182b%22%20stroke-linejoin=%22round%22%20stroke-width=%222%22%3E%3Cpolygon%20points=%22100.0,73.0%20125.7,91.7%20115.9,121.8%2084.1,121.8%2074.3,91.7%22/%3E%3Cpolygon%20points=%22100.0,38.0%2076.2,20.7%2085.3,-7.2%20114.7,-7.2%20123.8,20.7%22/%3E%3Cpolygon%20points=%22159.0,80.8%20168.0,52.9%20197.4,52.9%20206.5,80.8%20182.7,98.1%22/%3E%3Cpolygon%20points=%22136.4,150.2%20165.8,150.2%20174.9,178.1%20151.1,195.4%20127.4,178.1%22/%3E%3Cpolygon%20points=%2263.6,150.2%2072.6,178.1%2048.9,195.4%2025.1,178.1%2034.2,150.2%22/%3E%3Cpolygon%20points=%2241.0,80.8%2017.3,98.1%20-6.5,80.8%202.6,52.9%2032.0,52.9%22/%3E%3C/g%3E%3Cg%20clip-path=%22url(%23h2c)%22%20stroke=%22%2312182b%22%20stroke-width=%222.2%22%20stroke-linecap=%22round%22%20fill=%22none%22%3E%3Cline%20x1=%22100.0%22%20y1=%2273.0%22%20x2=%22100.0%22%20y2=%2238.0%22/%3E%3Cline%20x1=%22125.7%22%20y1=%2291.7%22%20x2=%22159.0%22%20y2=%2280.8%22/%3E%3Cline%20x1=%22115.9%22%20y1=%22121.8%22%20x2=%22136.4%22%20y2=%22150.2%22/%3E%3Cline%20x1=%2284.1%22%20y1=%22121.8%22%20x2=%2263.6%22%20y2=%22150.2%22/%3E%3Cline%20x1=%2274.3%22%20y1=%2291.7%22%20x2=%2241.0%22%20y2=%2280.8%22/%3E%3Cline%20x1=%2276.2%22%20y1=%2220.7%22%20x2=%22182.7%22%20y2=%2298.1%22/%3E%3Cline%20x1=%22168.0%22%20y1=%2252.9%22%20x2=%22127.4%22%20y2=%22178.1%22/%3E%3Cline%20x1=%22165.8%22%20y1=%22150.2%22%20x2=%2234.2%22%20y2=%22150.2%22/%3E%3Cline%20x1=%2272.6%22%20y1=%22178.1%22%20x2=%2232.0%22%20y2=%2252.9%22/%3E%3Cline%20x1=%2217.3%22%20y1=%2298.1%22%20x2=%22123.8%22%20y2=%2220.7%22/%3E%3C/g%3E%3Ccircle%20cx=%22100%22%20cy=%22100%22%20r=%2294%22%20fill=%22url(%23h2s)%22/%3E%3Cellipse%20cx=%2272%22%20cy=%2258%22%20rx=%2226%22%20ry=%2214%22%20fill=%22%23fff%22%20opacity=%22.55%22%20transform=%22rotate(-30%2072%2058)%22/%3E%3Ccircle%20cx=%22100%22%20cy=%22100%22%20r=%2294%22%20fill=%22none%22%20stroke=%22%230b1a3a%22%20stroke-opacity=%22.25%22%20stroke-width=%221.5%22/%3E%3C/svg%3E") center/contain no-repeat;animation:cmfloat 6s ease-in-out infinite;pointer-events:none;filter:drop-shadow(0 14px 18px rgba(0,0,0,.45))}
@media(min-width:900px){.home-hero::after{right:6%;top:50%;margin-top:-130px;width:260px;height:260px;opacity:1}}
.home-hero .wrap{position:relative;z-index:1}
.home-hero h1{color:#fff!important}
.home-hero h1 em,.home-hero h1 .hl{font-style:normal;background:none!important;background-image:linear-gradient(90deg,#facc15,#fb923c)!important;-webkit-background-clip:text!important;background-clip:text!important;-webkit-text-fill-color:transparent;color:transparent!important}
.home-hero .lead{color:#d6def5!important}
.home-hero .eyebrow{color:#f6d56a!important}
.home-hero .eyebrow::before{background:#facc15!important}
.home-hero .cta.alt{background:rgba(255,255,255,.1);color:#fff;border-color:rgba(255,255,255,.35)}
.reslink{display:inline-flex;align-items:center;gap:8px;margin-top:18px;padding:11px 16px;border-radius:14px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.25);color:#fff;text-decoration:none;font-size:15px}
#combine-week-end li a{display:inline-block;padding:8px 0}
.reslink b{color:#4ade80;font-size:18px;white-space:nowrap}.reslink i{font-style:normal;color:#facc15}
'''
CSS += r'''
/* ---------- fonds photo (vraies images, allégées) ---------- */
.hero-photo{background-size:cover!important;background-position:center!important;background-repeat:no-repeat!important;border-bottom:0!important}
.hero-photo h1,.hero-photo .lead,.hero-photo p{color:#fff}
.hero-photo .eyebrow{color:#fde68a}
.hero-photo .eyebrow::before{background:#facc15}
.home-hero.hero-accueil{background:linear-gradient(180deg,rgba(6,16,36,.55),rgba(6,16,36,.88)),url("fond-accueil.webp?v=3")!important;background-size:cover!important;background-position:center!important}
.hero.hero-analyse{background:linear-gradient(180deg,rgba(6,16,36,.6),rgba(6,16,36,.9)),url("fond-analyse.webp?v=3")!important;background-size:cover!important;background-position:center!important}
.vhero.hero-vip{background:linear-gradient(180deg,rgba(6,16,36,.6),rgba(6,16,36,.92)),url("fond-vip.webp?v=3")!important;background-size:cover!important;background-position:center!important}
.hero.hero-gains{background:linear-gradient(180deg,rgba(6,16,36,.6),rgba(6,16,36,.92)),url("fond-gains.webp?v=3")!important;background-size:cover!important;background-position:center!important}
'''

CSS += r'''
/* ==========================================================
   PRO (nov. 2026) : bleu nuit + orange (comme le logo or), boutons nets,
   cartes blanches simples. Dernier calque : remplace les reflets « verre liquide ».
   CSS seulement : textes et liens inchangés (SEO).
   ========================================================== */
:root{--green:#f97316;--green-d:#ea580c;--green-ink:#c2410c;--green-soft:#fff4ec;
  --blue1:#fb923c;--blue2:#ea580c;--navy:#0a1633;--tint:#f6f7fb;--line:#e6e9f2;
  --shadow:0 1px 2px rgba(10,22,51,.05),0 6px 18px rgba(10,22,51,.06);
  --shadow-lg:0 2px 6px rgba(10,22,51,.06),0 18px 40px rgba(10,22,51,.12)}
::selection{background:rgba(249,115,22,.3)}
:focus-visible{outline-color:#f97316}
/* boutons : orange plein (action), blanc bordé (secondaire), sans reflet */
.cta::after,.tgo::after,.bkjoin::after,.copybtn-mini::after,.toptg::after,.topffn::after,.chip::after,.social a::after,.tmore::after{display:none!important}
.cta:not(.alt),.tgo,.bkjoin,.sb-go{background:linear-gradient(180deg,#fb8a2e,#ea580c)!important;border-color:#ea580c!important;color:#fff!important;box-shadow:0 6px 16px rgba(234,88,12,.24)!important}
.cta:not(.alt):hover,.tgo:hover,.bkjoin:hover,.sb-go:hover{filter:brightness(1.06)}
.cta.alt,.tmore{background:#fff!important;color:#0a1633!important;border:1.5px solid #d5dbea!important;box-shadow:0 1px 2px rgba(10,22,51,.06)!important}
.cta.alt:hover,.tmore:hover{border-color:#0a1633!important}
.copybtn-mini{background:#0a1633!important;color:#fff!important;border-color:#0a1633!important;box-shadow:none!important}
.tgband .cta{background:linear-gradient(180deg,#fb8a2e,#ea580c)!important;border:0!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
/* cartes blanches, bord fin, ombre légère */
.tcard,.mcard,.coupon-card,.vproof-card,.hubcard,.fact,.wcard{background:#fff!important;border:1px solid var(--line)!important;box-shadow:var(--shadow)!important}
.bklist{background:#fff!important;box-shadow:var(--shadow)!important}
.tcode,.bkcodebox,.bkrow .bkcode,.hubcard .cd,.sb-code{background:#fff7f0!important;border:1.5px dashed #f5a35c!important;box-shadow:none!important}
img.blogo{background:#fff!important;padding:2px!important;box-shadow:0 0 0 1px var(--line)!important}
.mpick{background:#fff7f0!important;border:1px solid #fbd5b5!important}
.note{border-color:#fbd5b5!important}
.kicker{background:#fff1e6!important;color:#c2410c!important;border:0!important;box-shadow:none!important}
.vidtext .kicker,.tgband .kicker,.vhero .kicker{background:rgba(251,146,60,.16)!important;color:#fdba74!important;border:1px solid rgba(251,146,60,.35)!important}
/* date des cartes de match : plus cachée par le badge « À venir » */
.mcard .mmeta{padding-right:84px}
[dir="rtl"] .mcard .mmeta{padding-right:0;padding-left:84px}
/* zones sombres : bleu nuit + halo orange discret */
.vidhero,.tgband{background:radial-gradient(520px 260px at 88% 0%,rgba(249,115,22,.22),transparent 65%),linear-gradient(135deg,#071027,#0a1633 55%,#13235a)!important}
.gainsband .gb{background:linear-gradient(120deg,#0a1633,#13235a)!important;border-color:rgba(249,115,22,.45)!important}
.vidlow{margin-top:56px}
/* accueil : ballon du haut qui ne passe plus sur les cartes */
@media(min-width:900px){.home-hero::after{top:110px!important;margin-top:0!important;width:210px!important;height:210px!important}}
/* accueil : 6 bookmakers visibles, les autres au clic */
.bkfold .bkrow:nth-child(n+7){display:none}
.bkmorewrap{text-align:center;margin-top:16px}
/* coupon du jour plus compact */
@media(min-width:860px){.coupon-grid{grid-template-columns:minmax(0,400px) minmax(0,1fr)!important}}
.coupon-card img,.coupon-card .couponimg{max-height:560px;object-fit:contain;background:#fff}
/* animations sobres : léger appui au toucher, apparition en fondu */
.cm-sq{animation:cm-press .22s ease!important}
@keyframes cm-press{50%{transform:scale(.97)}}
.cm-rip{display:none!important}
.cm-wet{animation:cm-up .45s ease both!important}
@keyframes cm-up{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
@media(prefers-reduced-motion:reduce){.cm-sq,.cm-wet{animation:none!important}}
'''
CSS += r'''
/* téléphone : les 3 codes du haut défilent de côté, cartes de match et pays plus compactes */
@media(max-width:759px){
 .topcodes{display:flex!important;overflow-x:auto;scroll-snap-type:x mandatory;gap:12px;margin:28px -20px 0;padding:4px 20px 14px;scrollbar-width:none}
 .topcodes::-webkit-scrollbar{display:none}
 .topcodes .tcard{flex:0 0 86%;scroll-snap-align:center}
 .mcard{padding:14px 16px}
 .mteams{font-size:18px;margin:6px 0 10px}
 .mpick{padding:8px 12px}
 .related{grid-template-columns:1fr 1fr!important}
 .related a{padding:12px}
}
.bkrow .bkcode{border:0!important;background:none!important;padding:0 4px!important}
.lvband+footer{margin-top:0!important}
img.av{object-fit:cover;background:#0a1633;padding:0}
'''
CSS += r'''
/* liens rapides (Aujourd'hui, Demain, compétitions...) : pastilles lisibles, sur une ligne qui défile au téléphone */
.linkchips{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
.linkchips a{font-size:13px;font-weight:700;padding:7px 12px;border-radius:999px;border:1px solid var(--line);background:#fff;color:#0a1633;text-decoration:none;white-space:nowrap}
.linkchips a:hover{border-color:#f97316;color:#c2410c}
.hero .linkchips a,.home-hero .linkchips a,.vhero .linkchips a{background:rgba(255,255,255,.1);border-color:rgba(255,255,255,.28);color:#fff}
.hero .linkchips a:hover{background:rgba(249,115,22,.22);border-color:#fb923c;color:#fff}
/* filtres par compétition : blanc, choisi = bleu nuit */
.chip:not([data-v]){background:#fff!important;border:1px solid #d5dbea!important;box-shadow:none!important;color:#0a1633!important;text-shadow:none!important}
.chip:not([data-v]).on{background:#0a1633!important;border-color:#0a1633!important;color:#fff!important}
.chips:has(> .chip[data-f]){justify-content:flex-start}
@media(max-width:759px){
 .linkchips,.chips:has(> .chip[data-f]){flex-wrap:nowrap;overflow-x:auto;margin-right:-20px;padding:2px 20px 8px 0;scrollbar-width:none}
 .linkchips::-webkit-scrollbar,.chips::-webkit-scrollbar{display:none}
 .linkchips a,.chips .chip{flex:none;white-space:nowrap}
 .eyebrow{display:block!important}
 .eyebrow::before{display:inline-block!important;vertical-align:middle;margin-right:8px}
}
/* VIP : montants lisibles, avertissements crypto lisibles, titre or, crypto repliée */
.vpaywrap p.muted b{color:#fde68a!important}
.vpaywrap .vcrypto .vwarn,.vpaywrap .vmomo .vwarn{background:#fff7e0!important;color:#7a4b00!important;border:1px solid #f5d27a!important}
.vpaywrap .vcrypto .vwarn b{color:#4a2c00!important}
.vhero .hl,.vhero h1 .hl{background:none!important;background-image:linear-gradient(90deg,#facc15,#fb923c)!important;-webkit-background-clip:text!important;background-clip:text!important;-webkit-text-fill-color:transparent;color:transparent}
.vcbox{margin-top:26px;border:1px solid rgba(255,255,255,.2);border-radius:18px;padding:0 16px;background:rgba(255,255,255,.05)}
.vcbox[open]{padding-bottom:16px}
.vcbox>summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 0;font-family:var(--display);font-weight:800;font-size:20px;color:#fff}
.vcbox>summary::-webkit-details-marker{display:none}
.vcbox>summary::after{content:"+";flex:none;width:32px;height:32px;border-radius:50%;background:linear-gradient(135deg,#facc15,#f97316);color:#1a1205;display:flex;align-items:center;justify-content:center;font-size:22px;line-height:1}
.vcbox[open]>summary::after{content:"−"}
/* boutique : barre du panier fixée en bas, visible seulement avec un livre dedans */
#shcart{position:fixed;left:0;right:0;bottom:0;z-index:75;transform:translateY(115%);transition:transform .25s ease;padding:12px 0 calc(12px + env(safe-area-inset-bottom,0px));box-shadow:0 -12px 30px rgba(0,0,0,.35)}
#shcart.on{transform:none}
#shcart .in{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px 18px}
#shcart ul{list-style:none;margin:0 0 4px;padding:0;font-size:14px}
#shcart li{display:flex;align-items:center;gap:8px}
#shcart li button{background:none;border:0;cursor:pointer;font-size:15px}
#shcart .tot{font-weight:800;color:#facc15}
#shcart .shfmt{display:flex;gap:14px;font-size:13.5px;color:#c9d6f5;margin-top:4px}
@media(max-width:959px){#shcart{bottom:62px}}
/* vidéo du bas : pas de bande blanche autour sur les pages sombres */
.vidlow~footer{margin-top:0!important}
body:has(.shopbg) .vidlow{margin-top:0}
'''
CSS += r'''
.vhero h1 em{font-style:normal;background:none!important;background-image:linear-gradient(90deg,#facc15,#fb923c)!important;-webkit-background-clip:text!important;background-clip:text!important;-webkit-text-fill-color:transparent;color:transparent}
.chips .chip:not([data-v]):not(.on){background:#fff!important;border:1px solid #d5dbea!important;box-shadow:none!important;color:#0a1633!important}
.chips .chip:not([data-v]).on{background:#0a1633!important;border:1px solid #0a1633!important;box-shadow:none!important;color:#fff!important}
@media(max-width:759px){
 .astats{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px!important}
 .astats div{padding:9px 8px!important;font-size:11.5px!important;line-height:1.25}
 .astats b{font-size:20px!important}
}
'''
CSS += r'''
/* menu du haut (ordinateur) : chaque lien sur une seule ligne */
.toplinks a{white-space:nowrap;padding:8px 11px!important;font-size:14.5px}
'''
CSS += r'''
/* page gains : titre des tickets lisible sur fond bleu nuit */
.gcard figcaption b{color:#fff!important}
.gcard figcaption{font-size:13px!important}.gcard figcaption b{font-size:13px!important;line-height:1.25!important}.gcard figcaption strong{font-size:14px!important}
/* texte d'intro collé au haut de page : un peu d'air */
header.hero+main.wrap>p:first-child{margin-top:28px}
/* vidéos de preuve (filmées au téléphone) : hauteur limitée */
main video{max-height:560px;width:auto!important;max-width:100%;margin:0 auto}
'''
CSS += r'''
/* téléphone : photos de fond plus légères (820 px au lieu de 1440 px) */
@media(max-width:760px){
 .home-hero.hero-accueil{background-image:linear-gradient(180deg,rgba(6,16,36,.55),rgba(6,16,36,.88)),url("fond-accueil-m.webp?v=3")!important}
 .hero.hero-analyse{background-image:linear-gradient(180deg,rgba(6,16,36,.6),rgba(6,16,36,.9)),url("fond-analyse-m.webp?v=3")!important}
 .vhero.hero-vip{background-image:linear-gradient(180deg,rgba(6,16,36,.6),rgba(6,16,36,.92)),url("fond-vip-m.webp?v=3")!important}
 .hero.hero-gains{background-image:linear-gradient(180deg,rgba(6,16,36,.6),rgba(6,16,36,.92)),url("fond-gains-m.webp?v=3")!important}
}
'''

CSS += r'''
/* ---------- tablette : barre du bas visible (comme sur téléphone), menu du haut visible dès 760 px ---------- */
.tabbar{display:none!important}
@media (min-width:760px) and (max-width:959px){
 .toplinks{display:flex!important;gap:0}
 .toplinks a{font-size:13px!important;padding:7px 7px!important}
 .toplinks a.vip{padding:7px 12px!important}
}
/* ---------- bandeau « Mes livres » en bas des pages : vraies couvertures ---------- */
.lvband{background:radial-gradient(420px 200px at 10% 50%,rgba(250,204,21,.16),transparent 70%),linear-gradient(120deg,#0a1633,#13235a)!important;color:#fff;padding:20px 0!important}
.lvin{display:flex;flex-wrap:wrap;align-items:center;gap:14px 22px}
.lvcovers{display:flex;flex:none;text-decoration:none;padding-left:12px}
.lvcovers img{width:56px;height:75px;object-fit:cover;border-radius:4px;margin-left:-12px;box-shadow:0 8px 16px rgba(0,0,0,.5);border:1px solid rgba(255,255,255,.15);transition:transform .2s}
.lvcovers img:nth-child(odd){transform:rotate(-4deg)}.lvcovers img:nth-child(even){transform:rotate(3deg) translateY(-3px)}
.lvcovers:hover img{transform:none}
.lvtxt{flex:1 1 220px;display:flex;flex-direction:column;gap:2px}
.lvtxt b{font-size:18px;color:#fff}.lvtxt span{color:#d6def0;font-size:14.5px}
.lvgo{background:linear-gradient(90deg,#facc15,#f97316);color:#1a1205!important;font-weight:800;text-decoration:none;border-radius:12px;padding:12px 18px;white-space:nowrap}
/* ---------- boutique : livres par niveau ---------- */
.shkpi{display:flex;gap:10px;margin:18px 0 4px;flex-wrap:wrap}
.shkpi div{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);border-radius:14px;padding:8px 14px;color:#d6def5;font-size:13px;font-weight:600}
.shkpi b{display:block;font-size:22px;color:#facc15;line-height:1.1}
.shfan{position:relative;height:300px;max-width:380px;margin:0 auto;width:100%}
.shfan img{position:absolute;top:10px;width:170px;height:227px;object-fit:cover;border-radius:6px;box-shadow:0 22px 40px rgba(0,0,0,.6);border:1px solid rgba(255,255,255,.12)}
.shfan .f0{left:6%;transform:rotate(-10deg)}.shfan .f2{right:6%;transform:rotate(10deg)}
.shfan .f1{left:50%;margin-left:-90px;width:180px;height:240px;top:0;z-index:2}
@media(max-width:799px){.shfan{height:230px;max-width:320px}.shfan img{width:128px;height:171px}.shfan .f1{width:140px;height:187px;margin-left:-70px}}
.shopbg{background:radial-gradient(800px 340px at 50% 0%,rgba(250,204,21,.10),transparent 65%),linear-gradient(180deg,#0a1226,#0d1838 50%,#0a1226)!important;padding-top:26px!important}
.lbchips{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin:0 0 8px;position:sticky;top:64px;z-index:20;padding:10px 0;background:linear-gradient(180deg,#0a1226 70%,rgba(10,18,38,0))}
.lbc{font:inherit;font-size:14px;font-weight:700;cursor:pointer;background:rgba(255,255,255,.08);color:#fff;border:1px solid rgba(255,255,255,.22);border-radius:999px;padding:8px 15px;white-space:nowrap}
.lbc.on{background:linear-gradient(90deg,#facc15,#f97316);color:#1a1205;border-color:transparent}
@media(max-width:759px){.lbchips{flex-wrap:nowrap;overflow-x:auto;justify-content:flex-start;margin:0 -20px 6px;padding:10px 20px;scrollbar-width:none}.lbchips::-webkit-scrollbar{display:none}}
.lvsec{padding-top:26px}
.lvlh{display:flex;align-items:center;gap:14px;margin-bottom:16px}
.lvlh .n{flex:none;width:44px;height:44px;border-radius:50%;background:linear-gradient(135deg,#facc15,#f97316);color:#1a1205;font-weight:800;font-size:20px;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 16px rgba(249,115,22,.35)}
.lvlh h2{color:#fff!important;font-size:22px!important;margin:0!important;display:block!important}
.lvlh h2::after{display:none!important}
.lvlh h2,.lvlh p{text-align:left!important}
.lvlh>div{flex:1;min-width:0}
.lvlh p{color:#b9c6ea;font-size:14.5px;margin:2px 0 0}
.lvlh .cnt{margin-left:auto;flex:none;font-size:13px;font-weight:700;color:#fde68a;background:rgba(250,204,21,.12);border:1px solid rgba(250,204,21,.3);border-radius:999px;padding:4px 10px}
.lbgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:18px}
.lb{display:flex;flex-direction:column;background:linear-gradient(170deg,rgba(255,255,255,.08),rgba(255,255,255,.03));border:1px solid rgba(255,255,255,.12);border-radius:18px;overflow:hidden;transition:transform .2s,border-color .2s}
@media(hover:hover){.lb:hover{transform:translateY(-4px);border-color:rgba(250,204,21,.5)}}
.lbimg{position:relative;display:block;aspect-ratio:3/4;background:#1b140d;overflow:hidden}
.lbimg img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .4s}
@media(hover:hover){.lb:hover .lbimg img{transform:scale(1.05)}}
.lbst{position:absolute;bottom:10px;left:10px;font-size:10.5px;font-weight:800;letter-spacing:.5px;padding:4px 9px;border-radius:99px;background:#16a34a;color:#fff}
.lbst.soon{background:rgba(15,23,42,.85);color:#fde68a;border:1px solid rgba(250,204,21,.45)}
.lbvol{position:absolute;bottom:10px;right:10px;font-size:12px;font-weight:800;padding:4px 8px;border-radius:8px;background:rgba(0,0,0,.6);color:#fff}
.lbbody{display:flex;flex-direction:column;gap:6px;padding:14px 14px 16px;flex:1}
.lbniv{font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#fbbf24;margin:0}
.lb h3{color:#fff;font-size:16.5px;line-height:1.25;margin:0}
.lbsub{color:#b9c6ea;font-size:13.5px;margin:0}
.lb ul{list-style:none;margin:4px 0 2px;padding:0;display:flex;flex-direction:column;gap:3px}
.lb li{color:#dbe3f7;font-size:13px;padding-left:20px;position:relative;line-height:1.35}
.lb li::before{content:"✓";position:absolute;left:0;color:#facc15;font-weight:800}
.lbprice{font-size:19px;font-weight:800;color:#facc15;margin-top:auto;padding-top:6px}
.lbprice em{font-style:normal;font-size:13px;color:#fde68a;font-weight:600}
.lbprice small{display:block;font-size:13px;font-weight:500;color:#9fb0dd}
.lb .shb{width:100%;margin-top:6px}
@media(max-width:559px){
 .lbgrid{grid-template-columns:1fr 1fr;gap:12px}
 .lb ul{display:none}
 .lbniv{display:none}
 .lbbody{padding:11px 11px 13px}
 .lb h3{font-size:14.5px}.lbsub{font-size:13px}.lbprice{font-size:16px}
 .lb .shb{font-size:13.5px;padding:10px 8px}
 .lvlh h2{font-size:19px!important}.lvlh .cnt{display:none}
}
'''

CSS += r'''
/* ==========================================================
   THÈME SOMBRE 2026 (dernier calque) : bleu nuit en 4 tons + orange (action) + or (marque)
   Fond #070d1a · sections #0b1424 · cartes #101b31 · surélevé #18253f · bordures #233350
   Le texte et les liens ne changent pas (SEO) : seulement les couleurs et la mise en forme.
   ========================================================== */
:root{--bg0:#070d1a;--bg1:#0b1424;--bg2:#101b31;--bg3:#18253f;--bd:#233350;--tx:#eef2fa;--tx2:#c5cfe2;--mut:#8f9bb5;
  --or:#f97316;--or2:#fb923c;--ord:#ea580c;--gold:#fbbf24;--ok:#22c55e;--ko:#f87171;
  --bg:var(--bg0);--soft:var(--bg2);--soft2:var(--bg3);--tint:var(--bg1);--pitch:var(--bg2);--pitch-deep:var(--bg1);
  --ink:#eef2fa;--ink2:#c5cfe2;--muted:#8f9bb5;--mist:#8f9bb5;--floodlight:#eef2fa;--text2:#c5cfe2;--line:#233350;
  --green:#f97316;--green-d:#ea580c;--green-ink:#fdba74;--green-soft:rgba(249,115,22,.12);--turf:rgba(249,115,22,.12);--home-green:#fdba74;
  --blue1:#fb923c;--blue2:#f97316;--navy:#0b1424;
  --shadow:0 1px 2px rgba(0,0,0,.35),0 8px 24px rgba(0,0,0,.28);--shadow-lg:0 2px 6px rgba(0,0,0,.35),0 22px 48px rgba(0,0,0,.45);color-scheme:dark}
html,body{background:var(--bg0)!important;color:var(--tx)}
p,li,dd,td{color:var(--tx2)}
b,strong,h1,h2,h3,h4,dt,th{color:var(--tx)}
a{color:inherit}
main a:not([class]){color:#fdba74}
::selection{background:rgba(249,115,22,.4);color:#fff}
.muted,small{color:var(--mut)}
hr{border-color:var(--bd)}
main section{border-color:var(--bd)!important}
.hsec{background:var(--bg0)!important}
.hsec:nth-of-type(even){background:var(--bg1)!important}

/* ---------- en-tête : libre et net (logo, liens, VIP, rond de langue, menu) ---------- */
nav.top,html.cm-lite nav.top{background:rgba(8,14,28,.94)!important;border-bottom:1px solid var(--bd)!important;box-shadow:0 6px 20px rgba(0,0,0,.35)!important}
nav.top .logo,nav.top .logo b{text-shadow:none}
.toplinks a{color:#d7deec!important;font-weight:700!important}
.toplinks a:hover{background:var(--bg3)!important;color:#fff!important}
.toplinks a.vip{display:inline-flex!important;align-items:center;gap:6px;background:linear-gradient(135deg,#fde68a,#fbbf24 50%,#f59e0b)!important;color:#1a1205!important;padding:8px 14px!important;border-radius:999px;box-shadow:0 4px 14px rgba(251,191,36,.3)}
.toplinks a.vip .crown{color:#1a1205}
.toplang{display:none!important}
.navright{display:flex;align-items:center;gap:8px!important}
.langdd{position:relative;flex:none}
.langdd>summary{list-style:none;display:flex;align-items:center;gap:6px;height:40px;padding:0 12px 0 10px;border-radius:999px;background:var(--bg3);border:1px solid #34486e;color:#fff;cursor:pointer;font-weight:800;font-size:13px;letter-spacing:.04em;user-select:none}
.langdd>summary::-webkit-details-marker{display:none}
.langdd>summary svg{color:var(--gold)}
.langdd>summary:hover,.langdd[open]>summary{border-color:var(--or);background:#1d2c4b}
.langmenu{position:absolute;right:0;top:calc(100% + 8px);min-width:200px;background:var(--bg2);border:1px solid var(--bd);border-radius:14px;padding:6px;box-shadow:0 18px 44px rgba(0,0,0,.55);z-index:90;display:flex;flex-direction:column;gap:2px}
[dir="rtl"] .langmenu{right:auto;left:0}
.langmenu a,.langmenu .cur{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:10px;color:var(--tx)!important;text-decoration:none;font-size:14.5px;font-weight:600}
.langmenu b{display:inline-flex;justify-content:center;min-width:30px;font-size:11.5px;color:var(--gold);background:rgba(251,191,36,.12);border-radius:6px;padding:2px 4px}
.langmenu .cur{background:var(--bg3)}
.langmenu .cur i{margin-left:auto;color:var(--ok);font-style:normal}
.langmenu a:hover{background:var(--bg3)}
.burger,html.cm-lite .burger{background:var(--bg3)!important;border:1px solid #34486e!important}
.burger span{background:#fff!important}
.topcart{background:var(--bg3)!important}
@media(max-width:480px){.langdd>summary{height:38px;padding:0 10px}.langdd>summary b{font-size:12px}}

/* ---------- menu déroulant ---------- */
.navpanel,html.cm-lite .navpanel{background:var(--bg1)!important;border-left:1px solid var(--bd)!important;box-shadow:-24px 0 60px rgba(0,0,0,.6)!important}
.navpanel-head{color:#fff!important;border-bottom:1px solid var(--bd)!important}
.navpanel-links a{display:flex!important;align-items:center;gap:12px;color:var(--tx)!important;background:var(--bg2)!important;border:1px solid var(--bd)!important;border-radius:14px!important;font-weight:700}
.navpanel-links a:hover,.navpanel-links a.active{background:var(--bg3)!important;border-color:var(--or)!important;color:#fff!important}
.navpanel-links .ic{flex:none;width:40px!important;height:40px!important;border-radius:12px!important;background:#0a1222!important;border:1px solid var(--bd);display:flex;align-items:center;justify-content:center;overflow:hidden}
.navpanel-links .ic img{width:32px;height:32px;object-fit:contain;display:block}
.navpanel-links a[data-key="livres"] .ic img{width:40px;height:40px;object-fit:cover}
.navpanel-links a[data-key="accueil"] .ic img{width:34px;height:34px;border-radius:50%}
.icffn{font-family:var(--display);font-weight:800;font-size:12.5px;letter-spacing:.04em;color:#1a1205;background:linear-gradient(135deg,#fde68a,#fbbf24 55%,#f59e0b);border-radius:8px;padding:4px 5px;line-height:1}
.navpanel-lang a,.navpanel-lang .langlink{color:var(--tx2)!important;background:var(--bg2)!important;border:1px solid var(--bd)!important}
.navmask{background:rgba(2,6,16,.7)!important}

/* ---------- haut des pages ---------- */
.hero,.vhero{background:radial-gradient(560px 280px at 92% 0%,rgba(249,115,22,.18),transparent 62%),radial-gradient(640px 320px at 0% 120%,rgba(59,130,246,.16),transparent 62%),linear-gradient(160deg,#0b1424,#0f1d38 60%,#0b1424)!important}
.hero::after,.home-hero::after{background:url("ico/ballon-256.webp") center/contain no-repeat!important;filter:drop-shadow(0 18px 30px rgba(0,0,0,.55))}
.hero .wrap>p,.hero .wrap>.sub,.vhero p{color:#d3dbea!important}
.eyebrow{color:var(--gold)!important}
.kicker{background:rgba(249,115,22,.14)!important;color:#fdba74!important;border:1px solid rgba(249,115,22,.3)!important}
.hl,h1 .hl,.home-hero h1 em,.vhero h1 em{background:none!important;background-image:linear-gradient(90deg,#fde68a,#fbbf24 40%,#fb923c)!important;-webkit-background-clip:text!important;background-clip:text!important;-webkit-text-fill-color:transparent;color:transparent}

/* ---------- boutons ---------- */
.cta:not(.alt),.tgo,.bkjoin,.sb-go,.shb:not(.alt),.vproof .cta{background:linear-gradient(135deg,#fdba74,#fb923c 30%,#f97316 65%,#ea580c)!important;color:#1c0d02!important;border:0!important;box-shadow:0 8px 20px rgba(249,115,22,.28)!important;font-weight:800!important}
.cta:not(.alt):hover,.tgo:hover,.bkjoin:hover,.shb:not(.alt):hover{filter:brightness(1.07)}
.cta.alt,.tmore,.shb.alt{background:var(--bg3)!important;color:var(--tx)!important;border:1px solid #34486e!important;box-shadow:none!important}
.cta.alt:hover,.tmore:hover,.shb.alt:hover{border-color:var(--or)!important;color:#fff!important}
.copybtn-mini,.sb-copy,.vcopy{background:var(--gold)!important;color:#1a1205!important;border:0!important;font-weight:800!important}
.copybtn-mini{padding:8px 13px!important;border-radius:10px!important;font-size:13.5px!important;line-height:1.1!important;cursor:pointer;flex:none}
.bkrow .bkcode{border:0!important;background:none!important;padding:0 4px!important;color:#fde68a!important}
.langdd>summary{gap:7px!important}.langdd>summary svg{flex:none}
.ytsub{background:#e11d2a!important;color:#fff!important}

/* ---------- cartes et blocs : surfaces sombres ---------- */
.tcard,.mcard,.coupon-card,.vproof-card,.hubcard,.fact,.wcard,.related a,.postcard,.cmp,.cmp-card,.vplan,.vmode,.vprice,.vstep,.vincluded,.vrisk,.truststat,
.countrygrid a,.astats div,.lvgrid div,.lvpay div,.bklist,.bkrow,.codebox,.ytbar,.resbox,.tablecard,.author,.faq,details,.cmpempty,.ccard,.hub,.winsec,.vmomo,.vcrypto,.combadge,.vstep,.bigcard{
  background:var(--bg2)!important;border-color:var(--bd)!important;color:var(--tx)}
.related a:hover,.hubcard:hover,a.mcard:hover,.ccard:hover,.ccard.on{border-color:var(--or)!important;box-shadow:0 8px 24px rgba(0,0,0,.4)!important}
.related a .cd,.related a small,.hubcard p{color:var(--mut)!important}
.bkrow:hover{background:var(--bg3)!important}
.bklist .bkrow+.bkrow{border-top:1px solid var(--bd)!important}
.tcode,.bkcodebox,.hubcard .cd,.sb-code,.codebox .code,.cccode{background:rgba(251,191,36,.07)!important;border:1.5px dashed rgba(251,191,36,.55)!important;color:#fde68a!important}
.tcode span,.bkcode,.codebox .code{color:#fde68a!important}
img.blogo{background:#fff!important;box-shadow:0 0 0 2px rgba(255,255,255,.08)!important}
.mpick{background:rgba(249,115,22,.08)!important;border:1px solid rgba(249,115,22,.32)!important;color:var(--tx)!important}
.mpick b{color:var(--gold)!important}
.mstatus.soon{background:var(--bg3)!important;color:var(--tx2)!important}
.mstatus.win{background:rgba(34,197,94,.15)!important;color:#4ade80!important}
.mstatus.lose{background:rgba(248,113,113,.15)!important;color:#fca5a5!important}
.mstatus.void{background:rgba(251,191,36,.15)!important;color:#fde68a!important}
.note,.warn,p.vwarn,.vwarn{background:var(--bg2)!important;border:1px solid var(--bd)!important;border-left:3px solid var(--or)!important;color:var(--tx2)!important}
.num{background:rgba(249,115,22,.16)!important;color:#fdba74!important}
.stamp,.verified{background:rgba(34,197,94,.12)!important;color:#86efac!important}
.chip,.chips .chip:not([data-v]):not(.on),.linkchips a,.lbc{background:var(--bg3)!important;color:var(--tx)!important;border:1px solid #34486e!important;box-shadow:none!important}
.chip.on,.chips .chip:not([data-v]).on,.lbc.on{background:linear-gradient(135deg,#fbbf24,#f97316)!important;color:#1a1205!important;border-color:transparent!important}
.social a{background:var(--bg3)!important;color:var(--tx)!important;border:1px solid var(--bd)!important}
table{border-color:var(--bd)!important}
th{background:var(--bg3)!important;color:var(--tx)!important}
td{border-color:var(--bd)!important}
table tbody tr:nth-child(even){background:rgba(255,255,255,.025)!important}
input,select,textarea{background:var(--bg3)!important;color:var(--tx)!important;border:1px solid #34486e!important}
.vaddr{background:var(--bg3)!important;color:var(--tx)!important}
.vcrypto img,.coupon-card img,.gcard img,.vproof-card img{background:#fff}
.vprice li::before,.vincluded li::before{background:rgba(34,197,94,.18)!important;color:#4ade80!important}
.vcmp td:last-child,.vcmp th:last-child{background:rgba(249,115,22,.1)!important;color:#fdba74!important}
.vproof-period{background:rgba(251,191,36,.1)!important;color:#fde68a!important}
.vplan.best,.cmp-card.best,.vcrypto.reco{border:2px solid var(--or)!important}
ol.steps li{background:var(--bg2)!important;color:var(--tx2)!important;border:1px solid var(--bd)}
.fact .fi,.vmode-h .fi,.vstep .fi{background:var(--bg3)!important}
.yt-facade{border:1px solid var(--bd)}
.vidhero,.tgband{background:radial-gradient(520px 260px at 90% 0%,rgba(249,115,22,.2),transparent 65%),linear-gradient(160deg,#0b1424,#0f1d38)!important;border-bottom:1px solid var(--bd)}
.gainsband{background:transparent!important}
.gainsband .gb,.gvip{background:linear-gradient(120deg,#101b31,#18253f)!important;border:1px solid rgba(251,191,36,.35)!important}
.lvband{background:radial-gradient(420px 200px at 10% 50%,rgba(251,191,36,.12),transparent 70%),var(--bg1)!important;border-top:1px solid var(--bd);border-bottom:1px solid var(--bd)}
footer{background:#050a14!important;border-top:1px solid var(--bd)!important;color:var(--tx2)!important}
footer h4{color:#fff!important}
footer a{color:var(--tx2)!important}
footer a:hover{color:var(--gold)!important}
.mmeta{color:var(--mut)!important}
.mteams,.mteams b{color:var(--tx)!important}
.daygroup h3{color:var(--gold)!important}
.vpaywrap{background:radial-gradient(520px 260px at 90% 0%,rgba(251,191,36,.12),transparent 62%),linear-gradient(160deg,#0b1424,#101b31)!important;border:1px solid var(--bd)}
.vpaywrap .vplan{background:var(--bg2)!important}
.vdown{color:var(--tx)!important}
.shopbg{background:radial-gradient(800px 340px at 50% 0%,rgba(251,191,36,.08),transparent 65%),var(--bg0)!important}
.lbchips{background:linear-gradient(180deg,var(--bg0) 70%,rgba(7,13,26,0))!important}
.shcat{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:6px 0 8px;padding-bottom:10px;border-bottom:1px solid var(--bd)}
.shcat h2{color:#fff!important;font-size:24px!important;margin:0!important;display:block!important;text-align:left!important}
.shcat h2::after{display:none!important}
.shcat span{font-size:13px;font-weight:700;color:var(--mut)}

/* ---------- compétitions : vrais logos ---------- */
.clogo{flex:none;width:44px;height:44px;border-radius:12px;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 8px rgba(0,0,0,.35)}
.clogo img{width:36px;height:36px;object-fit:contain;display:block}
.cmpsec h2 .clogo{width:52px;height:52px;display:inline-flex;vertical-align:middle;margin-right:8px}
.cmpsec h2 .clogo img{width:44px;height:44px}
.ccard{color:var(--tx)!important}
.ccard small{color:var(--mut)!important}
.ccard.has small{color:#4ade80!important}
.cgroup{color:#fff}

/* ---------- page Codes promo ---------- */
.csteps{display:flex;flex-wrap:wrap;gap:8px;list-style:none;margin:18px 0 0;padding:0}
.csteps li{display:flex;align-items:center;gap:8px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.16);border-radius:999px;padding:6px 14px 6px 6px;color:#e6ecf7;font-size:14px;font-weight:600}
.csteps li b{width:24px;height:24px;border-radius:50%;background:var(--gold);color:#1a1205;display:inline-flex;align-items:center;justify-content:center;font-size:13px}
.codesmain{max-width:1120px!important;padding-top:28px}
.codegrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.codecard{position:relative;display:flex;flex-direction:column;gap:12px;background:var(--bg2);border:1px solid var(--bd);border-radius:18px;padding:18px;box-shadow:var(--shadow)}
.codecard:hover{border-color:rgba(249,115,22,.6)}
.ccrank{position:absolute;top:14px;right:14px;font-size:13px;font-weight:800;color:var(--mut)}
[dir="rtl"] .ccrank{right:auto;left:14px}
.cchead{display:flex;align-items:center;gap:12px}
.cchead b{display:block;font-size:19px;color:#fff;font-family:var(--display)}
.cchead span{display:block;color:var(--tx2);font-size:14px;margin-top:2px}
.cccode{display:flex;align-items:center;justify-content:space-between;gap:10px;border-radius:14px;padding:10px 12px 10px 16px}
.cccode span{font-family:var(--display);font-weight:800;font-size:24px;letter-spacing:.12em;color:#fde68a}
.ccact{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.ccact .cta{padding:12px 10px!important;font-size:15px}
.cvids{margin:40px 0 10px}
.cvids h2{color:#fff}
.cvgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px;margin-top:14px}
.cvid{margin:0;background:var(--bg2);border:1px solid var(--bd);border-radius:16px;overflow:hidden}
.cvid .video{margin:0!important;border-radius:0!important;aspect-ratio:16/9}
.cvid figcaption{padding:10px 14px 12px;color:var(--tx);font-weight:700;font-size:14.5px}

/* ---------- page Résultats : tous les tickets gagnants ---------- */
.reshead{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;margin:26px 0 4px}
.reshead b{display:block;font-size:24px;color:#fff;font-family:var(--display)}
.reshead span{color:#4ade80;font-weight:700}
.reshead p{color:var(--mut);margin:0}
.gcard{background:var(--bg2)!important;border:1px solid var(--bd)}
.gcard figcaption b{color:#fff!important}
.gcard figcaption span{color:var(--tx2)!important}
.gcard figcaption strong{color:#4ade80!important}
'''
CSS += r'''
/* ---------- corrections après contrôle ---------- */
details.langdd,.langdd{overflow:visible!important;border:0!important;border-radius:0!important;background:none!important;margin:0!important;box-shadow:none!important;padding:0!important}
.langdd>summary::after,.langdd[open]>summary::after{content:none!important;display:none!important}
.langdd>summary{padding:0 12px 0 10px!important}
[dir="rtl"] .langmenu .cur i{margin-left:0;margin-right:auto}
.copybtn{background:linear-gradient(135deg,#fbbf24,#f97316)!important;color:#1a1205!important;font-weight:800!important;border:0!important}
ol.steps li::before,.cmp-q span,.shsteps b{background:linear-gradient(135deg,#fbbf24,#f97316)!important;color:#1a1205!important}
.cmp-q{color:var(--tx)!important}
ol.steps{grid-template-columns:minmax(0,1fr)}ol.steps li{min-width:0}ol.steps li a[style*="nowrap"]{white-space:normal!important}
.cmp-c .chip[data-v*=" "]:not(.on),.chip[data-v*=" "]:not(.on),.chip[data-v]:not(.on){background:var(--bg3)!important;color:var(--tx)!important;border:1px solid #34486e!important;box-shadow:none!important;text-shadow:none!important}
.cmp-c .chip[data-v*=" "].on,.chip[data-v*=" "].on,.chip[data-v].on{background:linear-gradient(135deg,#fbbf24,#f97316)!important;color:#1a1205!important;border-color:transparent!important;box-shadow:none!important;outline:none!important}
table thead th{background:var(--bg3)!important;color:var(--tx)!important;border-bottom:1px solid var(--bd)!important}table thead th small{color:var(--mut)!important}
@media(min-width:900px){.hero .wrap>h1,.hero .wrap>p,.hero .wrap>.sub,.hero .wrap>.lead,.hero .wrap>.btnrow,.hero .linkchips,.hero .astats{max-width:calc(100% - 300px)}
 [dir="rtl"] .hero::after,[dir="rtl"] .home-hero::after{right:auto!important;left:7%!important}}
[dir="rtl"] .hero::after,[dir="rtl"] .home-hero::after{right:auto!important;left:-22px}
img.rlogo,img.cblogo{background:#fff!important;padding:2px;border-radius:8px;object-fit:contain!important}
.tgband{margin:56px auto!important}@media(max-width:640px){.tgband{margin:40px 0!important}}
a[href^="https://wa.me/?text"]{background:#128c4a!important;color:#fff!important}
.vfx{margin-top:18px}.vfxwrap{overflow-x:auto}.vfx table{width:100%;min-width:520px;border-collapse:collapse;font-size:14px}
.vfx td,.vfx th{padding:9px 10px;text-align:left;white-space:nowrap;border-bottom:1px solid var(--bd)}
[dir="rtl"] .vfx td,[dir="rtl"] .vfx th{text-align:right}
.vfx td b{color:var(--gold)}
'''
CSS += r'''
.crumb{font-size:13px;color:#aab6cf;margin-bottom:12px}.crumb a{color:#fdba74;text-decoration:none}.crumb a:hover{text-decoration:underline}.crumb span{color:#e6ecf7}
.toc{margin:22px 0 4px}.toc details{background:var(--bg2)!important;border:1px solid var(--bd)!important;border-radius:14px;padding:0 16px}
.toc summary{font-weight:800;color:#fff;padding:14px 0;cursor:pointer}
.toc ol{margin:0 0 14px;padding-left:20px;columns:2 260px;column-gap:28px}
.toc li{margin:5px 0;break-inside:avoid;color:var(--mut);font-size:14.5px}.toc a{color:#fdba74;text-decoration:none}.toc a:hover{text-decoration:underline}
.ccact .cta{font-size:14px!important;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tmore{font-size:13.5px!important}
main h2[id],main section[id]{scroll-margin-top:0}
'''
CSS += r'''
.promo{display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;background:rgba(239,68,68,.1);border:1px solid rgba(248,113,113,.45);border-radius:14px;padding:12px 16px;margin:0 0 18px}
.promo b{color:#fca5a5;font-size:16px;white-space:nowrap}.promo span{color:var(--tx2);font-size:14.5px}
.fpro{display:grid;gap:18px;background:linear-gradient(135deg,rgba(251,191,36,.1),rgba(249,115,22,.06)),var(--bg2);border:1px solid rgba(251,191,36,.45);border-radius:18px;padding:20px}
.fproimg{width:100%;height:auto;border-radius:14px;display:block}
@media(min-width:760px){.fpro{grid-template-columns:260px 1fr 260px;align-items:center}}
@media(min-width:760px) and (max-width:1000px){.fpro{grid-template-columns:200px 1fr}.fpro .fbuy{grid-column:1/-1}}
.fpro h3{color:#fff;font-size:21px;margin:4px 0 8px}
.fpro ul{list-style:none;margin:0;padding:0;display:grid;gap:5px}
.fpro li{color:#dbe3f7;padding-left:22px;position:relative}.fpro li::before{content:"✓";position:absolute;left:0;color:#facc15;font-weight:800}
.fpro .fnote{color:var(--mut);font-size:13px;margin:10px 0 0}
.fbuy{display:flex;flex-direction:column;gap:10px}.fbuy .lbprice{font-size:26px}.fbuy .shb{width:100%}
'''
CSS += r'''
.vmomo,.vcrypto,.vpaywrap .vmomo,.vpaywrap .vcrypto{color:var(--tx)!important}
.vm-num{color:#fde68a!important;font-size:clamp(24px,3.4vw,30px)!important;font-weight:800!important;letter-spacing:.03em}
.vm-row span,.vc-head span{color:var(--tx2)!important}.vm-row b,.vm-head b,.vc-head b{color:#fff!important}
.vaddr{color:#fde68a!important}
'''
CSS += r'''
.lbold{display:flex;align-items:center;gap:8px;margin-bottom:2px}
.lbold s{color:#8f9bb5;font-size:14px;font-weight:600;text-decoration-thickness:2px;text-decoration-color:#f87171}
.lbold i{font-style:normal;font-size:13px;font-weight:800;color:#fff;background:#dc2626;border-radius:6px;padding:2px 6px}
'''
CSS += r'''
/* ---------- menu identique partout : bouton menu visible aussi sur ordinateur et tablette ---------- */
.burger{display:flex!important}
/* ---------- corrections après la vérification complète ---------- */
.author{background:none!important;border:0!important;box-shadow:none!important}
.navpanel:not(.open){box-shadow:none!important}
.navpanel-links{padding-bottom:14px}
.social a,.langlink,.navpanel-lang a{box-shadow:none!important}
[dir="rtl"] .reslink i,[dir="rtl"] .resbox i{display:inline-block;transform:scaleX(-1)}
@media(max-width:759px){[dir="rtl"] .eyebrow::before{margin-right:0!important;margin-left:8px!important}}
img[src*="ico/trophee.webp"]{clip-path:inset(0 18% 0 0);transform:translateX(9%)}
section p+h3,section ul+h3,section ol+h3,section .tablecard+h3{margin-top:22px}section h3+p{margin-top:6px}
main section>h3{margin:18px 0 4px}main section>h2+h3{margin-top:4px}
.legalbody h3{margin-top:22px}
[dir="rtl"] .related .bk{direction:rtl}
@media(min-width:900px){.hero:has(.codebox)::after,.hero:has(.lvh)::after{display:none!important}}
@media(max-width:899px){.hero::after{width:96px!important;height:96px!important;right:-30px!important;bottom:-34px!important;opacity:.25!important}}
.clogo img[src*="comp-esp-2"],.clogo img[src*="comp-jpn-1"],.clogo img[src*="comp-mex-1"]{width:42px;height:42px}
@media(max-width:600px){main section>h2{display:block}main section>h2 .num{display:inline-flex;vertical-align:middle;margin-right:8px}[dir="rtl"] main section>h2 .num{margin-right:0;margin-left:8px}main section>h2::after{margin-top:10px}}
[dir="rtl"] .note,[dir="rtl"] .warn,[dir="rtl"] .vwarn{border-left:1px solid var(--bd)!important;border-right:3px solid var(--or)!important}
.mstatus{background:var(--bg3);color:var(--tx)}
.vcbox>summary::after{position:static!important;transform:none!important;inset:auto!important;margin-inline-start:auto}
.vproof-card figcaption strong,.vp-save{color:#4ade80!important}
.vc-head .vbadge{color:#1a1205!important}
.vvol{color:#fbbf24!important}
.vpaywrap .vcrypto .vwarn,.vpaywrap .vmomo .vwarn{background:#18253f!important;color:#fde68a!important;border:1px solid #233350!important;border-left:3px solid #f97316!important}.vpaywrap .vcrypto .vwarn b{color:#fff!important}
[dir="rtl"] .vp-price,[dir="rtl"] .vp-xaf,[dir="rtl"] .vm-row b,[dir="rtl"] .vpaywrap p.muted b,[dir="rtl"] .vproof-card figcaption strong,[dir="rtl"] .gcard figcaption strong,[dir="rtl"] .lbprice,[dir="rtl"] .vfx td{direction:ltr;unicode-bidi:isolate}
[dir="rtl"] .vproof-card figcaption strong,[dir="rtl"] .gcard figcaption strong,[dir="rtl"] .lbprice,[dir="rtl"] .vfx td{text-align:right}
[dir="rtl"] .vp-pm{unicode-bidi:plaintext;text-align:center}
#shcart{bottom:0!important}
.lbold{flex-wrap:wrap;gap:4px 6px}.lbold s,.lbold i{white-space:nowrap}@media(max-width:640px){.lbold s{font-size:13px}}
.legalbody ol,.legalbody ul{padding-left:1.6em}[dir="rtl"] .legalbody ol,[dir="rtl"] .legalbody ul{padding-left:0;padding-right:1.6em}
footer{padding-bottom:48px!important}
main.legalbody{padding-bottom:48px!important}
footer bdi{unicode-bidi:isolate}
[dir="rtl"] .lb li{padding-left:0;padding-right:20px}[dir="rtl"] .lb li::before,[dir="rtl"] .fpro li::before{left:auto;right:0}[dir="rtl"] .fpro li{padding-left:0;padding-right:22px}
[dir="rtl"] .lvlh h2,[dir="rtl"] .lvlh p,[dir="rtl"] .shcat h2{text-align:right!important}
'''
CSS += r'''
/* menu identique sur tous les écrans : tout est dans le menu déroulant ; la barre du haut garde le logo, VIP, la langue et le bouton menu */
.toplinks{display:flex!important}
.toplinks li:not(:last-child){display:none!important}
'''
CSS += r'''
/* boutons Copier assez grands pour le pouce (44 px) sur écran tactile ; contour visible au clavier */
@media (pointer:coarse){
  .copybtn-mini,.sb-copy,.tcode button,.bkcodebox button,.vcopy,.copybtn{min-height:44px;min-width:44px;display:inline-flex;align-items:center;justify-content:center;padding-top:0!important;padding-bottom:0!important}
}
.copybtn-mini:focus-visible,.sb-copy:focus-visible,.copybtn:focus-visible,.vcopy:focus-visible,.cta:focus-visible,.bkjoin:focus-visible{outline:2px solid #fbbf24;outline-offset:2px}
/* titres sans étiquette au-dessus : le titre parle seul */
.kicker{display:none!important}
'''
CSS += r'''
/* ==========================================================
   NUIT ET OR (nov. 2026, dernier calque) : le bleu nuit reste le fond,
   l'or = la marque Cousin Marc (logo, codes, VIP, titres, navigation),
   l'orange = un seul geste : S'inscrire. Couleurs pleines, pas de halo ni de texte en dégradé.
   ========================================================== */
:root{--brand:#fbbf24;--brand-h:#fcd34d;--brand-ink:#1a1205;--act:#f97316;--act-h:#fb923c;--act-ink:#1c0d02;
  --lift:0 2px 4px rgba(0,0,0,.25),0 8px 18px rgba(0,0,0,.28)}
.tgo,.bkjoin,.sb-go{background:var(--act)!important;background-image:none!important;color:var(--act-ink)!important;box-shadow:var(--lift)!important;filter:none!important}
.tgo:hover,.bkjoin:hover,.sb-go:hover{background:var(--act-h)!important}
.cta:not(.alt),.shb:not(.alt),.vproof .cta{background:var(--brand)!important;background-image:none!important;color:var(--brand-ink)!important;box-shadow:var(--lift)!important;filter:none!important}
.cta:not(.alt):hover,.shb:not(.alt):hover{background:var(--brand-h)!important}
.cta.alt:hover,.tmore:hover,.shb.alt:hover{border-color:var(--brand)!important}
.copybtn-mini,.sb-copy,.vcopy{background:transparent!important;color:var(--brand)!important;border:1.5px solid var(--brand)!important;box-shadow:none!important}
.copybtn-mini:hover,.sb-copy:hover,.vcopy:hover{background:rgba(251,191,36,.12)!important}
.copybtn-mini.ok,.sb-copy.ok{background:var(--brand)!important;color:var(--brand-ink)!important}
.ytsub{background:transparent!important;color:var(--tx)!important;border:1px solid #34486e!important}
.ytsub:hover{border-color:var(--brand)!important}
.toplinks a.vip{background:var(--brand)!important;background-image:none!important;box-shadow:none!important}
.cmp-c .chip[data-v*=" "].on,.chip[data-v*=" "].on,.chip[data-v].on{background:var(--brand)!important;background-image:none!important}
.gainsband .gb,.gvip{background:var(--bg2)!important;background-image:none!important}
.hsec-head h2::after,main section>h2::after{background:var(--brand)!important;background-image:none!important}
.hl,h1 .hl,.home-hero h1 em,.home-hero h1 .hl,.vhero h1 em{background:none!important;-webkit-background-clip:border-box!important;background-clip:border-box!important;-webkit-text-fill-color:currentColor!important;color:var(--brand)!important}
.related a:hover,.hubcard:hover,a.mcard:hover,.ccard:hover,.ccard.on{border-color:var(--brand)!important}
.reslink .ico,.resbox .ico{display:inline-flex;color:var(--brand)}
.reslink .ico svg,.resbox .ico svg{display:block}
.heromaj{margin-top:18px;font-size:13px;line-height:1.5;color:#c5cfe2}
.bkmore{background:var(--bg3)!important;color:var(--tx)!important;border:1px solid #34486e!important;border-radius:12px}
.bkmore:hover{border-color:var(--brand)!important}
.bkcode,.tcode span,.mpick b,.vamount,.vm-num{font-variant-numeric:tabular-nums}
.lvgo{background:var(--brand)!important;background-image:none!important;color:var(--brand-ink)!important;box-shadow:var(--lift)!important}
.lvgo:hover{background:var(--brand-h)!important}
.tgband{background:var(--bg2)!important;background-image:none!important;border:1px solid var(--bd)!important}
.cmp-q span{background:var(--brand)!important;background-image:none!important;color:var(--brand-ink)!important}
.gb .gbico{display:inline-flex;vertical-align:-3px;margin-right:6px;color:var(--brand)}
::selection{background:rgba(251,191,36,.35);color:#fff}
html{scrollbar-color:#34486e var(--bg1);accent-color:var(--brand);caret-color:var(--brand)}
a{text-underline-offset:3px}
/* ---- Logos des equipes + score en direct (dec. 2026) */
.mteams.lg{display:grid;grid-template-columns:1fr auto 1fr;align-items:start;gap:8px;flex-wrap:nowrap}
.mteams.lg b{display:flex;flex-direction:column;align-items:center;gap:6px;text-align:center;font-size:15px;line-height:1.2;min-width:0}
.mteams.lg b i{font-style:normal;overflow-wrap:anywhere}
.mcard.big .mteams.lg b{font-size:20px}
.tlogo{width:44px;height:44px;padding:6px;border-radius:50%;background:#fff;object-fit:contain;box-shadow:0 2px 8px rgba(0,0,0,.35);flex:none}
.mcard.big .tlogo{width:72px;height:72px;padding:9px}
.mteams .mvs{align-self:center;font-family:var(--sans);font-size:13px;font-weight:800;color:var(--muted);padding:0 4px;white-space:nowrap;text-align:center}
.mteams.lg .mvs{margin-top:14px}.mcard.big .mteams.lg .mvs{margin-top:24px}
.mvs.sc{font-family:var(--display);font-size:24px;color:var(--tx)!important;line-height:1}
.mcard.big .mvs.sc{font-size:34px}
.mvs small{display:block;margin-top:4px;font:800 11px/1 var(--sans);letter-spacing:.04em;text-transform:uppercase}
.mvs.in small{color:#ef4444}.mvs.in small:before{content:"";display:inline-block;width:7px;height:7px;margin-right:5px;border-radius:50%;background:#ef4444;vertical-align:1px;animation:cmlive 1.2s infinite}
.mvs.post small{color:var(--muted)}
@keyframes cmlive{50%{opacity:.25}}
@media (prefers-reduced-motion:reduce){.mvs.in small:before{animation:none}}
'''
# Refonte phase 1 (17/12/2026) : en-tete mobile sans debordement a 320-400 px, cibles tactiles >= 44 px
CSS += r"""
/* ---- Refonte phase 1 : en-tete mobile (aucun debordement horizontal a 320-400 px) */
@media(max-width:400px){
nav.top .wrap{padding-left:12px!important;padding-right:12px!important;gap:6px!important}
.navright{gap:4px!important}
.langdd>summary{padding:0 9px!important;height:44px!important}
.toplinks a.vip{padding:8px 11px!important;min-height:44px}
.burger{width:44px!important;height:44px!important}
}
@media(max-width:350px){
nav.top .logo{font-size:14px!important;gap:5px!important}
nav.top .logo img{width:30px!important;height:30px!important}
.toplinks a.vip{padding:8px 9px!important}
.langdd>summary{padding:0 7px!important}
}
/* ---- Correctif 21/12/2026 : en-tete des pages de match sur telephone, noms coupes entre deux mots et logos bien ronds */
.mteams.lg{grid-template-columns:minmax(0,1fr) auto minmax(0,1fr)}
.mteams.lg b i{overflow-wrap:break-word;word-break:normal;-webkit-hyphens:auto;hyphens:auto}
.tlogo{max-width:none;aspect-ratio:1/1;flex-shrink:0}
@media(max-width:400px){.mteams.lg{gap:6px}.mteams.lg b{font-size:14px}.mcard.big .tlogo{width:60px;height:60px;padding:8px}.mcard.big .mteams.lg b{font-size:17px}.mcard.big .mvs.sc{font-size:28px}}
/* ---- Correctif 21/12/2026 : page Competitions, recherche et repli homogene des logos */
.csearch{margin:18px 0 6px}
.csearch label{display:block;font-weight:800;font-size:15px;margin-bottom:6px}
.csrow{display:flex;gap:8px;flex-wrap:wrap}
.csrow input{flex:1 1 220px;min-height:46px;font:inherit;font-size:16px;padding:10px 14px;border:1px solid var(--line);border-radius:12px;background:#fff;color:#14243a}
.csearch button{min-height:46px;padding:0 16px;font:inherit;font-weight:800;border-radius:12px;border:1px solid var(--line);background:var(--soft);color:var(--ink);cursor:pointer}
.cqn{margin:6px 0 0;font-size:13px;color:var(--muted);min-height:1em}
.ccard[hidden],.cgroup[hidden],.cgrid[hidden],.csearch [hidden]{display:none!important}
.clogo-fb .fl{font-size:24px;line-height:1}
.cmpsec h2 .clogo-fb .fl{font-size:28px}
/* ---- Correctif 21/12/2026 : menu des langues, repli vers un accueil annonce */
.langmenu a small.repli{margin-left:auto;padding-left:8px;font-size:11px;font-weight:600;opacity:.75;white-space:nowrap}
/* ---- Correctif 21/12/2026 : coupon Cote de 2 en attente quand il ne date pas du jour */
.c2box{text-align:center}
.c2box [hidden],a[data-c2-jouer][hidden]{display:none!important}
.c2-date{margin:0 0 8px;font-weight:800;font-size:14px;color:var(--gold)}
.c2-attente{margin:0;padding:18px 16px;border:1px dashed rgba(128,128,128,.5);border-radius:14px;background:rgba(128,128,128,.08);font-size:15px;line-height:1.55;color:inherit}
.c2-attente b{display:block;margin-bottom:4px;font-size:16px}
/* ---- Boutique Premium (21/12/2026) : en-tete mobile quand le panier du haut est visible (panier non vide).
   Memes espacements que sur les pages boutique : l'icone panier fait deborder l'en-tete de 24/17/2 px a 320/360/375.
   Seuls espacements et largeurs changent, aucun bouton masque ; sans panier (ou sans :has), rien ne change. */
@media(max-width:400px){
html body nav.top:has(#topcart:not([hidden])) .wrap{padding-left:10px!important;padding-right:10px!important;gap:4px!important}
html body nav.top:has(#topcart:not([hidden])) .navright{gap:3px!important}
html body nav.top:has(#topcart:not([hidden])) .toplinks a.vip{padding:8px 8px!important;gap:4px!important}
html body nav.top:has(#topcart:not([hidden])) .langdd>summary{padding:0 6px!important;gap:4px!important}
html body nav.top:has(#topcart:not([hidden])) .logo{gap:4px!important}
html body nav.top:has(#topcart:not([hidden])) .topcart{margin-right:2px!important}
}
@media(max-width:370px){
html body nav.top:has(#topcart:not([hidden])) .wrap{padding-left:8px!important;padding-right:8px!important}
html body nav.top:has(#topcart:not([hidden])) .navright{gap:2px!important}
html body nav.top:has(#topcart:not([hidden])) .toplinks a.vip{padding:8px 6px!important}
html body nav.top:has(#topcart:not([hidden])) .langdd>summary{padding:0 5px!important}
}
@media(max-width:340px){
html body nav.top:has(#topcart:not([hidden])) .wrap{padding-left:6px!important;padding-right:6px!important}
html body nav.top:has(#topcart:not([hidden])) .logo{gap:3px!important}
html body nav.top:has(#topcart:not([hidden])) .burger{width:40px!important}
}
/* ---- Refonte phase 1 : archives mensuelles des pronostics (la page Pronostics ne garde que les 7 derniers jours) */
.arcbox{margin-top:26px;padding:16px;border:1px solid rgba(128,128,128,.35);border-radius:14px;background:rgba(128,128,128,.08);color:inherit}
.arcbox h3{font-size:16px;margin:0 0 6px;color:inherit}
.arcbox p{font-size:14px;opacity:.8;margin:0 0 10px;color:inherit}
.arc{display:flex;flex-wrap:wrap;gap:10px}
.arc a{display:inline-block;padding:10px 14px;min-height:44px;border:1px solid rgba(128,128,128,.45);border-radius:999px;font-weight:700;font-size:14px;text-decoration:none;color:inherit;background:rgba(128,128,128,.1)}
.arc a small{opacity:.7;font-weight:600}
.arows{list-style:none;margin:0;padding:0;border:1px solid rgba(128,128,128,.35);border-radius:12px;background:rgba(128,128,128,.08);overflow:hidden}
.arows li+li{border-top:1px solid rgba(128,128,128,.25)}
.arows a{display:flex;flex-direction:column;gap:2px;padding:10px 14px;min-height:44px;text-decoration:none;color:inherit}
.arows a b{font-size:15px}
.arows a span{font-size:13px;opacity:.85}
.arows .mstatus{position:static!important;display:inline-block;margin:0 0 0 2px;font-style:normal;transform:none!important}
@media(min-width:700px){.arows a{flex-direction:row;justify-content:space-between;align-items:center;gap:16px}}
"""
# Refonte phase 2 (18/12/2026) : thème clair (marine / blanc / vert / doré), dernier calque. Source : site-src/theme/clair.css
CSS += "\n/*==THEME-CLAIR==*/\n" + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "theme", "clair.css"), encoding="utf-8").read()
# Identité visuelle (étape A, 18/12/2026) : icônes 3D du menu, plaques de logos, couleurs hors palette. Source : site-src/theme/identite.css
CSS += "\n/*==IDENTITE==*/\n" + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "theme", "identite.css"), encoding="utf-8").read()

# Lot A (20/12/2026, audit ordinateur) : corrections d'affichage ajoutées en DERNIÈRE couche. Aucune règle existante n'est modifiée.
CSS += "\n/*==LOT-A==*/\n" + """
/* Constat 1 - la video est maintenant entre le bandeau du titre et le contenu : la regle existante
   header.hero+main.wrap>p:first-child (un peu de marge au-dessus du texte qui ouvre la page) garde le meme effet */
header.hero+.vidhero+main.wrap>p:first-child{margin-top:28px}
/* ... et son ombre portee ne deborde plus sur le contenu clair qui suit (le bandeau du titre la recouvrait auparavant) */
.vidhero{overflow:hidden}
/* Constat 28 - pages code promo et A propos : la reserve de 300 px du ballon est levee quand une carte de code occupe deja la droite du bandeau */
@media(min-width:900px){.hero .wrap:has(.codebox)>h1,.hero .wrap:has(.codebox)>p,.hero .wrap:has(.codebox)>.sub,.hero .wrap:has(.codebox)>.lead,.hero .wrap:has(.codebox)>.btnrow{max-width:none}}
/* Constat 23 - calendrier des championnats : place reservee au signe + / - a droite du nombre de matchs */
.calmo>summary{padding-right:48px}
[dir="rtl"] .calmo>summary{padding-right:16px;padding-left:48px}
/* Constat 30 - coupon de la page Cote de 2 : la hauteur ne vient plus de la balise, le coupon garde ses proportions ;
   la place est reservee des le depart (rapport 768/1280), la page ne saute donc pas quand le coupon du jour arrive */
section>img.couponimg[height]{height:auto;aspect-ratio:768/1280;object-fit:contain}
/* ... et sur ordinateur : coupon limite a 400 px de large (un ecran de haut), note et boutons a cote plutot que dessous */
@media(min-width:900px){
 section>img.couponimg[height]{max-width:400px}
 main>section:has(>img.couponimg[height]){display:grid;grid-template-columns:minmax(0,400px) minmax(0,420px);grid-template-rows:1fr auto auto auto 1fr;column-gap:48px;justify-content:center}
 main>section:has(>img.couponimg[height])>*{grid-column:2}
 main>section:has(>img.couponimg[height])>img.couponimg{grid-column:1;grid-row:1 / span 5;margin:0}
 main>section:has(>img.couponimg[height])>.cdj{grid-row:2}
 main>section:has(>img.couponimg[height])>p{grid-row:3}
 main>section:has(>img.couponimg[height])>.btnrow{grid-row:4}
}
/* Constat 27 - VIP : les trois prix tiennent sur une seule ligne quand les formules sont cote a cote (les montants ne changent pas) */
@media(min-width:760px){.vplans .vp-price{white-space:nowrap;font-size:clamp(24px,3.4vw,30px)}}
"""

def _mini_css(css):
    """Retire commentaires et espaces inutiles (hors chaines de caracteres) : -10 a -15 % de poids, aucun changement de rendu."""
    parts = re.split(r'("(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\')', css)
    out = []
    for i, seg in enumerate(parts):
        if i % 2:                      # chaine : on ne touche pas
            out.append(seg); continue
        seg = re.sub(r'/\*.*?\*/', '', seg, flags=re.S)
        seg = re.sub(r'\s+', ' ', seg)
        seg = re.sub(r' ?([{};,]) ?', r'\1', seg)
        seg = re.sub(r':\s+', ':', seg)
        out.append(seg)
    return re.sub(r';}', '}', ''.join(out)).strip()
_css_avant = len(CSS)
CSS = _mini_css(CSS)
print(f"  style.css : {_css_avant//1024} Ko -> {len(CSS)//1024} Ko apres minification")
open(os.path.join(OUT,"style.css"),"w",encoding="utf-8").write(CSS); written.append("style.css")
open(os.path.join(OUT,"robots.txt"),"w",encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n"); written.append("robots.txt")
open(os.path.join(OUT,"google5d6ef3eb30a3bfc3.html"),"w",encoding="utf-8").write("google-site-verification: google5d6ef3eb30a3bfc3.html\n"); written.append("google5d6ef3eb30a3bfc3.html")

print("Pages générées :")
for w in written: print(" -", w)

# ---------------------------------------------------------------- Logo Telegram
TG_ICON = ('<svg class="tgi" viewBox="0 0 240 240" aria-hidden="true"><circle cx="120" cy="120" r="114" fill="#229ED9" stroke="#fff" stroke-width="12"/>'
           '<path fill="#fff" d="M53 117.5l109.4-42.2c5.1-1.8 9.5 1.2 7.9 9l-18.6 87.7c-1.4 6.2-5.1 7.7-10.3 4.8l-28.4-20.9-13.7 13.2c-1.5 1.5-2.8 2.8-5.7 2.8l2-28.9 52.6-47.5c2.3-2-.5-3.1-3.5-1.1l-65 40.9-28-8.7c-6.1-1.9-6.2-6.1 1.3-9.1z"/></svg>')
WA_ICON = ('<svg class="tgi" viewBox="0 0 240 240" aria-hidden="true"><circle cx="120" cy="120" r="114" fill="#25D366" stroke="#fff" stroke-width="12"/>'
           '<path fill="#fff" d="M120 58a61 61 0 0 0-52.6 92.2L59 182l32.8-8.4A61 61 0 1 0 120 58zm0 111.5a50.4 50.4 0 0 1-25.7-7l-1.8-1.1-19.5 5 5.2-19-1.2-1.9A50.5 50.5 0 1 1 120 169.5zm27.7-37.8c-1.5-.8-9-4.4-10.4-4.9s-2.4-.8-3.4.8-3.9 4.9-4.8 5.9-1.8 1.1-3.3.4a41.4 41.4 0 0 1-20.6-18c-1.6-2.7 1.6-2.5 4.5-8.4.5-1 .3-1.9-.1-2.7l-4.6-11.2c-1.2-2.9-2.4-2.5-3.4-2.6h-2.9a5.6 5.6 0 0 0-4 1.9 17 17 0 0 0-5.3 12.6c0 7.4 5.4 14.6 6.2 15.6s10.6 16.2 25.7 22.7c9.5 4.1 13.3 4.5 18 3.8 2.9-.4 9-3.7 10.3-7.2s1.3-6.6.9-7.2-1.3-1-2.8-1.7z"/></svg>')
_n = 0
for _f in os.listdir(OUT):
    if _f.endswith(".html"):
        _p = os.path.join(OUT, _f)
        _t = _t0 = open(_p, encoding="utf-8").read()
        _t = _t.replace("✈️ ", TG_ICON).replace("✈️", TG_ICON)
        _t = re.sub(r'(<a[^>]*whatsapp[^>]*>)💬 ?', lambda m: m.group(1) + WA_ICON, _t)
        if _t != _t0:
            open(_p, "w", encoding="utf-8").write(_t); _n += 1
print(f"  logos Telegram/WhatsApp mis dans {_n} page(s)")


# ---------------------------------------------------------------- Allègement : le rappel « 18+ » n'est répété que dans le bas de page (pas dans chaque bloc)
_EXEMPT = ("jeu-responsable", "responsible-gambling", "juego-responsable")
_PAT = [re.compile(r'<div class="(?:note|warn)"[^>]*>(?:(?!</div>).){0,500}?18\+(?:(?!</div>).){0,500}</div>\s*', re.S),
        re.compile(r'<p class="note"[^>]*>(?:(?!</p>).){0,500}?18\+(?:(?!</p>).){0,500}</p>\s*', re.S),
        re.compile(r'<p style="[^"]*">(?:(?!</p>).){0,300}?18\+(?:(?!</p>).){0,300}</p>\s*', re.S)]
_n18 = 0
for _f in os.listdir(OUT):
    if not _f.endswith(".html") or any(x in _f for x in _EXEMPT):
        continue
    _p = os.path.join(OUT, _f)
    _t = _t0 = open(_p, encoding="utf-8").read()
    for _rx in _PAT:
        _t = _rx.sub(lambda m: m.group(0) if "©" in m.group(0) else "", _t)
    if _t != _t0:
        open(_p, "w", encoding="utf-8").write(_t); _n18 += 1
print(f"  rappels 18+ allégés dans {_n18} page(s)")


# ---------------------------------------------------------------- Phase 4 : bookmakers dont le code n'est pas FFN (FJM, CMF, ESS22) :
# 1) la ligne © du pied de page affiche le code de la page ; 2) une note sous la video generique (qui montre le code FFN) precise le bon code.
_VNOTE = {"fr": "Cette vidéo montre une inscription sur un autre bookmaker avec le code FFN. Sur {name}, utilise le code <b>{code}</b>.",
          "en": "This video shows a sign-up on another bookmaker with the code FFN. On {name}, use the code <b>{code}</b>.",
          "es": "Este vídeo muestra un registro en otra casa de apuestas con el código FFN. En {name}, usa el código <b>{code}</b>.",
          "ar": "يعرض هذا الفيديو التسجيل في موقع مراهنات آخر بالرمز FFN. في {name} استخدم الرمز <b>{code}</b>."}
_COPY = {"fr": "Code promo FFN ·", "en": "Promo code FFN ·", "es": "Código promocional FFN ·", "ar": "الرمز الترويجي FFN ·"}
_nvn = 0
for _b in BOOKMAKERS:
    if _b["code"] == "FFN":
        continue
    for _lg, _slug in (("fr", _b["slug"]), ("en", en_slug(_b)), ("es", es_slug(_b)), ("ar", ar_slug(_b))):
        _p = os.path.join(OUT, _slug + ".html")
        if not os.path.exists(_p):
            continue
        _t = _t0 = open(_p, encoding="utf-8").read()
        _t = _t.replace(_COPY[_lg], _COPY[_lg].replace("FFN", _b["code"]))
        _note = '<p class="vidnote" style="font-size:14px;opacity:.9">' + _VNOTE[_lg].format(name=_b["name"], code=_b["code"]) + '</p>'
        _t = re.sub(r'(<div class="vidtext">.*?</h2><p>.*?</p>)', lambda m: m.group(1) + _note, _t, count=1, flags=re.S)
        if _t != _t0:
            open(_p, "w", encoding="utf-8").write(_t); _nvn += 1
print(f"  code propre au bookmaker (pied de page + note video) : {_nvn} page(s)")


# ---------------------------------------------------------------- Lot A (20/12/2026, audit ordinateur, constat 1) : la vidéo passe SOUS le bandeau du titre
# Avant : menu + vidéo + bandeau (titre). Sur ordinateur, la vidéo occupait le premier écran et le titre de la page était hors de vue.
# Après : menu + bandeau (titre) + vidéo, comme sur les pages d'accueil. Le bloc est déplacé tel quel : même vidéo, même texte, même note de code.
_VH_RX = re.compile(r'(<section class="vidhero" id="video">(?:(?!</section>).)*</section>)((?:\s*<style>(?:(?!</style>).)*</style>)?\s*<header\b(?:(?!</header>).)*</header>)', re.S)
# Décision du 20/12/2026 (B) : pas de vidéo du tout sur six pages - VIP, Bilan, Résultats, Jeu responsable, Mentions légales, page d'erreur -
# dans toutes leurs langues (19 fichiers). Le bloc est retiré tel quel ; le reste de la page ne change pas.
_VH_SANS = {"vip.html", "vip-en.html", "vip-es.html", "vip-ar.html",
            "bilan.html", "track-record.html",
            "resultats.html", "results.html", "resultados.html", "resultats-ar.html",
            "jeu-responsable.html", "responsible-gambling.html", "juego-responsable.html", "jeu-responsable-ar.html",
            "mentions-legales.html", "legal-notice.html", "aviso-legal.html", "mentions-legales-ar.html",
            "404.html"}
_VH_BLOC = re.compile(r'<section class="vidhero" id="video">(?:(?!</section>).)*</section>', re.S)
_nvh = 0; _vh_reste = []; _vh_otee = set()
for _f in sorted(os.listdir(OUT)):
    if not _f.endswith(".html"):
        continue
    _p = os.path.join(OUT, _f)
    _t0 = open(_p, encoding="utf-8").read()
    if _f in _VH_SANS:
        _t = _VH_BLOC.sub("", _t0, count=1)
        if _t != _t0 and "vidhero" not in _t:
            _vh_otee.add(_f)
    else:
        _t = _VH_RX.sub(lambda m: m.group(2) + m.group(1), _t0, count=1)
        if _t != _t0:
            _nvh += 1
    if _t != _t0:
        open(_p, "w", encoding="utf-8").write(_t)
    _iv, _ih = _t.find('<section class="vidhero"'), _t.find("<h1")
    if -1 < _iv < _ih:
        _vh_reste.append(_f)
print(f"  video placee sous le bandeau du titre : {_nvh} page(s)")
print(f"  video retiree (six pages, toutes langues) : {len(_vh_otee)} page(s) sur {len(_VH_SANS)}")
if _vh_otee != _VH_SANS:      # garde-fou : une page de la liste absente, renommée, ou dont la vidéo n'a pas pu être retirée
    print(f"  ATTENTION : video non retiree sur : {', '.join(sorted(_VH_SANS - _vh_otee))}")
if _vh_reste:      # garde-fou : une page dont la structure a changé garderait la vidéo au-dessus du titre sans que rien ne le dise
    print(f"  ATTENTION : la video est restee avant le titre sur {len(_vh_reste)} page(s) : {', '.join(_vh_reste[:10])}")





# ---------------------------------------------------------------- Mini-app Telegram (09/12/2026) : appli.html
# Une seule page legere qui s'ouvre DANS Telegram (bouton menu du bot, reglé dans @BotFather) et aussi dans
# n'importe quel navigateur (lien partage sur WhatsApp). Onglets : Applis (tous les bookmakers + code), Pronos du jour, VIP.
# Ecrite APRES les retouches automatiques ci-dessus pour qu'elles ne la modifient pas. FR/EN selon la langue du telephone.
APPLI_SLUG = "appli.html"
# Fichiers APK deposes par Marc dans son canal Telegram d'applis : colle ici le lien du message de chaque appli
# (clic droit / appui long sur le message -> « Copier le lien », ex. https://t.me/cousinmarc_applis/5). Vide = bouton cache.
APK_TG = {"1xBet": "https://t.me/APPK_CM/11", "Melbet": "https://t.me/APPK_CM/9", "Paripesa": "https://t.me/APPK_CM/4", "Megapari": "https://t.me/APPK_CM/5", "WinWin": "https://t.me/APPK_CM/10", "BetAndYou": "https://t.me/APPK_CM/3", "Betwiner": "https://t.me/APPK_CM/7", "Linebet": "https://t.me/APPK_CM/8", "1xBit": "", "Fastparie": "", "Afroparie": "", "1win": "", "GoldPari": ""}
def appli_page():
    bks = []
    for b in BOOKMAKERS:
        fn = b["slug"].replace("code-promo-", "")
        logo = f"logos/{fn}.png" if os.path.exists(os.path.join(OUT, "logos", fn + ".png")) else ""
        bks.append({"n": b["name"], "c": b["code"], "s": b["site"], "a": [[l, u] for l, u in b["apps"]],
                    "bf": home_bonus(b, "fr"), "be": home_bonus(b, "en"), "l": logo, "col": BRAND.get(b["slug"], "#333"),
                    "gf": b["slug"] + ".html", "ge": en_slug(b) + ".html", "tg": APK_TG.get(b["name"], "")})
        if b["name"] in JOIN_APK:   # lot 5 : Afroparie = un seul bouton, celui de l'appli (libellé JOIN_APK ; le lien mène au fichier de l'appli)
            bks[-1]["j"] = [JOIN_APK[b["name"]]["fr"], JOIN_APK[b["name"]]["en"]]
    lo, hi = _DLA_NOW - datetime.timedelta(hours=3), _DLA_NOW + datetime.timedelta(hours=40)
    ms = sorted([m for m in MATCHS if lo <= m["dt"] <= hi], key=lambda x: x["dt"])[:14]
    if len(ms) < 3:   # rien a venir : on montre les derniers pronos (avec resultat)
        ms = MATCHS[:6]
    mj = []
    for m in ms:
        ko = int((m["dt"] - datetime.timedelta(hours=1) - datetime.datetime(1970, 1, 1)).total_seconds() * 1000)
        mj.append({"t": ko, "cf": m.get("competition", "Football"), "ce": COMP_L.get(m.get("competition", ""), {}).get("en", m.get("competition", "Football")),
                   "e1": m["equipe1"], "e2": m["equipe2"], "e1e": _team_l(m["equipe1"], "en"), "e2e": _team_l(m["equipe2"], "en"),
                   "pf": m["pronostic"], "pe": m.get("pronostic_en") or m["pronostic"], "o": m.get("cote", ""),
                   "r": (_RES_FR.get(m.get("resultat", "").lower()) or ("", ""))[1], "u": m["slug"] + ".html",
                   "sp": "" if is_foot(m) else emo(m), "bk": m["bk"]["name"]})
    plans = [{"k": k, "u": u, "x": x} for k, u, x, _p, _b in VIP_PLANS]
    data = json.dumps({"bk": bks, "m": mj, "vip": plans, "tg": VIP_TG, "vf": VIP_SLUG["fr"], "ve": VIP_SLUG["en"], "base": BASE},
                      ensure_ascii=False).replace("</", "<\\/")
    return """<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Cousin Marc · Applis de paris + pronos du jour</title>
<meta name="description" content="Toutes les applis de paris avec le code promo FFN, les pronostics du jour et le VIP Cousin Marc, dans une seule page.">
<meta name="robots" content="noindex,follow"><link rel="canonical" href="https://cousinmarc-pronostic.com/codes-promo.html">
<meta property="og:title" content="Cousin Marc · toutes les applis de paris + pronos du jour">
<meta property="og:description" content="Télécharge les applis avec le code promo FFN, vois les pronos du jour, rejoins le VIP.">
<meta property="og:image" content="https://cousinmarc-pronostic.com/logo-cm-96.png">
<meta name="theme-color" content="#F1F4F8"><link rel="icon" href="logo-cm-96.png">
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#F1F4F8;--card:#FFFFFF;--line:#DDE4EE;--tx:#14243A;--mu:#56667C;--gold:#8A5F0B;--brand:#F2B544;--act:#16A36A;--ok:#0D7A4E;--ko:#B53434;color-scheme:light}
html,body{background:var(--bg);color:var(--tx);font:15px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
body{padding:0 0 calc(76px + env(safe-area-inset-bottom))}
a{color:inherit;text-decoration:none}
.top{display:flex;align-items:center;gap:10px;padding:14px 16px 8px}
.top img{width:40px;height:40px;border-radius:50%}
.top b{display:block;font-size:16px}.top small{color:var(--mu);font-size:13px}
.share{margin-left:auto;border:1px solid var(--line);background:var(--card);color:var(--tx);border-radius:999px;padding:8px 12px;font-size:13px;cursor:pointer}
.pane{display:none;padding:6px 14px 10px}.pane.on{display:block}
h2{font-size:18px;margin:8px 2px 4px}.lead{color:var(--mu);font-size:13.5px;margin:0 2px 12px}
.ffn{display:flex;align-items:center;justify-content:space-between;gap:10px;background:linear-gradient(135deg,#FDF4DE,#FFFFFF);border:1px solid #F2B544;border-radius:14px;padding:12px 14px;margin-bottom:12px}
.ffn span{font-size:13px;color:var(--mu)}.ffn strong{display:block;color:var(--tx);font-size:26px;letter-spacing:2px}
.search{width:100%;background:var(--card);border:1px solid var(--line);color:var(--tx);border-radius:12px;padding:11px 13px;font-size:15px;margin-bottom:10px}
.bk{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;margin-bottom:10px}
.bkh{display:flex;align-items:center;gap:10px}
.lg{width:44px;height:44px;border-radius:11px;flex:none;display:grid;place-items:center;font-weight:800;font-size:15px;overflow:hidden;background:#fff!important;color:#14243A;border:1px solid #DDE4EE;box-shadow:0 1px 2px rgba(20,36,58,.10),0 6px 12px -8px rgba(20,36,58,.35)}
.lg img{width:100%;height:100%;object-fit:contain;padding:3px;display:block}
.bkh b{font-size:16px}.bkh p{color:var(--mu);font-size:13px}
.code{display:flex;align-items:center;gap:8px;margin:10px 0}
.code em{font-style:normal;color:var(--mu);font-size:13px}
.code strong{color:var(--tx);font-size:18px;letter-spacing:1px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:44px;border-radius:11px;padding:0 14px;font-weight:700;font-size:14.5px;border:0;cursor:pointer}
.cp{margin-left:auto;background:#FFFFFF;border:1.5px solid var(--brand);color:var(--tx);min-height:38px;padding:0 12px}
.row{display:flex;gap:8px;flex-wrap:wrap}.row .btn{flex:1 1 120px}
.go{background:var(--act);color:var(--tx)}.tga{flex:1 1 100%;background:#229ED9;color:var(--tx)}.dl{background:#FFFFFF;color:var(--tx);border:1px solid #C9D3E1}
.mini{display:block;text-align:center;color:var(--mu);font-size:12.5px;margin-top:8px;text-decoration:underline}
.m{display:block;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;margin-bottom:10px}
.mt{color:var(--mu);font-size:12.5px;display:flex;justify-content:space-between;gap:8px}
.mn{font-weight:700;font-size:15.5px;margin:5px 0}
.mp{display:flex;align-items:center;gap:8px;background:#F1F4F8;border-radius:10px;padding:8px 10px}
.mp span{flex:1}.mp b{color:var(--gold)}
.st{font-size:12px;font-weight:700;border-radius:999px;padding:2px 8px;background:#F1F4F8;color:var(--mu)}
.st.win{background:#E7F6EF;color:var(--ok)}.st.lose{background:#FBEBEB;color:var(--ko)}.st.live{background:#FDF4DE;color:var(--gold)}
.plan{display:flex;align-items:center;justify-content:space-between;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:13px 14px;margin-bottom:9px}
.plan b{font-size:15.5px}.plan span{color:var(--mu);font-size:13px;display:block}.plan strong{color:var(--gold);font-size:16px;text-align:right}
.plan.best{border:2px solid #16A36A}
.tabs{position:fixed;left:0;right:0;bottom:0;display:flex;background:#FFFFFF;border-top:1px solid var(--line);padding:6px 6px calc(6px + env(safe-area-inset-bottom));z-index:5}
.tabs button{flex:1;background:none;border:0;color:var(--mu);font-size:12px;font-weight:600;display:flex;flex-direction:column;align-items:center;gap:2px;padding:6px 0;border-radius:10px;cursor:pointer}
.tabs button i{font-style:normal;line-height:0}.tabs button svg{display:block;width:30px;height:30px}.tabs button.on{color:var(--tx);background:#F1F4F8}
.foot{color:var(--mu);font-size:12px;text-align:center;padding:14px 10px 4px}
.toast{position:fixed;left:50%;bottom:92px;transform:translateX(-50%);background:var(--brand);color:#14243A;font-weight:700;border-radius:999px;padding:9px 16px;opacity:0;transition:opacity .2s;pointer-events:none;z-index:9}
.toast.on{opacity:1}
.empty{color:var(--mu);text-align:center;padding:20px}
</style></head><body>
<header class="top"><img src="logo-cm-96.png" alt="" width="40" height="40"><div><b id="hi">Cousin Marc</b><small id="sub"></small></div>
<button class="share" id="share" type="button"></button></header>
<section class="pane on" id="p-apps"><div class="ffn"><div><span id="t-code"></span><strong>FFN</strong></div><button class="btn cp" type="button" data-copy="FFN" id="t-copyffn"></button></div>
<input class="search" id="q" type="search" autocomplete="off"><div id="bks"></div></section>
<section class="pane" id="p-pronos"><h2 id="t-ph"></h2><p class="lead" id="t-pl"></p><div id="ms"></div></section>
<section class="pane" id="p-vip"><h2 id="t-vh"></h2><p class="lead" id="t-vl"></p><div id="plans"></div>
<div class="row" style="margin-top:6px"><a class="btn go" id="vipgo" href="#"></a></div><a class="mini" id="vipmore" href="#"></a></section>
<p class="foot" id="t-foot"></p>
<nav class="tabs"><button type="button" class="on" data-p="apps"><i>""" + _svgi("codes", 30, "") + """</i><span id="t-ta"></span></button><button type="button" data-p="pronos"><i>""" + _svgi("prono", 30, "") + """</i><span id="t-tp"></span></button><button type="button" data-p="vip"><i>""" + _svgi("vip", 30, "") + """</i><span id="t-tv"></span></button></nav>
<div class="toast" id="toast"></div>
<script>var D=""" + data + """;
(function(){
var tg=window.Telegram&&Telegram.WebApp,inTg=!!(tg&&tg.initData);
var lc=((inTg&&tg.initDataUnsafe.user&&tg.initDataUnsafe.user.language_code)||navigator.language||"fr").slice(0,2);
var EN=lc!=="fr"&&!/^(ar|wo|ln|sw)$/.test(lc)?1:0;if(/[?&]lang=en/.test(location.search))EN=1;if(/[?&]lang=fr/.test(location.search))EN=0;
var T=EN?{sub:"Betting apps + today's picks",share:"📤 Share",code:"My promo code on every app",copy:"Copy",copied:"Code copied ✔",q:"Search a bookmaker…",
 join:"Sign up",app:"Download",tga:"📥 Get the app (Android) in Telegram",site:"Open site",guide:"How to sign up with the code",ph:"Today's picks",pl:"My predictions for today and tomorrow. Tap a match for the full analysis.",
 soon:"Upcoming",live:"In play",win:"✅ Won",lose:"❌ Lost",vh:"Cousin Marc VIP",vl:"Higher odds every day, sent privately on Telegram. Pay with Mobile Money or crypto.",
 plans:{m1:"1 month",m3:"3 months",y1:"1 year"},best:"Best price",vipgo:"Join the VIP on Telegram",vipmore:"See the VIP page (payment, proof)",
 foot:"Bet responsibly, only what you can afford to lose.",ta:"Apps",tp:"Picks",tv:"VIP",none:"No match found.",nom:"New picks are coming soon.",
 msg:"All betting apps with the FFN promo code + Cousin Marc's picks of the day. Open the bot and tap 📱 Applis & Pronos 👉 "}
:{sub:"Applis de paris + pronos du jour",share:"📤 Partager",code:"Mon code promo sur toutes les applis",copy:"Copier",copied:"Code copié ✔",q:"Chercher un bookmaker…",
 join:"S'inscrire",app:"Télécharger",tga:"📥 Avoir l'appli (Android) dans Telegram",site:"Ouvrir le site",guide:"Comment s'inscrire avec le code",ph:"Pronos du jour",pl:"Mes pronostics d'aujourd'hui et de demain. Touche un match pour l'analyse complète.",
 soon:"À venir",live:"En cours",win:"✅ Gagné",lose:"❌ Perdu",vh:"VIP Cousin Marc",vl:"Des cotes plus fortes chaque jour, envoyées en privé sur Telegram. Paiement Mobile Money ou crypto.",
 plans:{m1:"1 mois",m3:"3 mois",y1:"1 an"},best:"Meilleur prix",vipgo:"Rejoindre le VIP sur Telegram",vipmore:"Voir la page VIP (paiement, preuves)",
 foot:"Parie de façon responsable, seulement ce que tu peux te permettre de perdre.",ta:"Applis",tp:"Pronos",tv:"VIP",none:"Aucun bookmaker trouvé.",nom:"Les prochains pronos arrivent bientôt.",
 msg:"Toutes les applis de paris avec le code promo FFN + les pronos du jour de Cousin Marc. Ouvre le bot et touche 📱 Applis & Pronos 👉 "};
document.documentElement.lang=EN?"en":"fr";
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var name=inTg&&tg.initDataUnsafe.user&&tg.initDataUnsafe.user.first_name;
$("hi").textContent=name?(EN?"Hi ":"Salut ")+name+" 👋":"Cousin Marc";$("sub").textContent=T.sub;
["share","code","ph","pl","vh","vl","foot","ta","tp","tv"].forEach(function(k){var e=$(k==="share"?"share":"t-"+k);if(e)e.textContent=T[k]});
$("t-copyffn").textContent=T.copy;$("q").placeholder=T.q;
function abs(u){return /^https?:/.test(u)?u:D.base+"/"+u}
function open(u){u=abs(u);if(inTg){if(/^https:\\/\\/t\\.me\\//.test(u))tg.openTelegramLink(u);else tg.openLink(u)}else window.open(u,"_blank","noopener")}
function toast(t){var e=$("toast");e.textContent=t;e.classList.add("on");clearTimeout(e._t);e._t=setTimeout(function(){e.classList.remove("on")},1600)}
function copy(t){var ok=function(){toast(T.copied);if(inTg&&tg.HapticFeedback)tg.HapticFeedback.notificationOccurred("success")};
 var fb=function(){var a=document.createElement("textarea");a.value=t;a.setAttribute("readonly","");a.style.position="fixed";a.style.opacity="0";document.body.appendChild(a);a.select();try{document.execCommand("copy")}catch(e){}a.remove();ok()};
 if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(t).then(ok,fb);else fb()}
function bkHtml(b){var lg=b.l?'<img src="'+b.l+'" alt="" loading="lazy" width="44" height="44">':esc(b.n.slice(0,2).toUpperCase());
 var apps=b.a.map(function(a){var lab=b.a.length>1?a[0]:T.app;return '<a class="btn dl" data-u="'+esc(a[1])+'" href="'+esc(a[1])+'">⬇️ '+esc(lab)+'</a>'}).join("");
 if(!apps)apps='<a class="btn dl" data-u="'+esc(b.s)+'" href="'+esc(b.s)+'">🌐 '+T.site+'</a>';
 return '<article class="bk" data-n="'+esc(b.n.toLowerCase())+'"><div class="bkh"><span class="lg" style="background:'+b.col+'">'+lg+'</span><div><b translate="no">'+esc(b.n)+'</b><p>'+esc(EN?b.be:b.bf)+'</p></div></div>'
 +'<div class="code"><em>Code</em><strong translate="no">'+esc(b.c)+'</strong><button class="btn cp" type="button" data-copy="'+esc(b.c)+'">'+T.copy+'</button></div>'
 +(b.tg?'<div class="row" style="margin-bottom:8px"><a class="btn tga" data-u="'+esc(b.tg)+'" href="'+esc(b.tg)+'">'+T.tga+'</a></div>':'')
 +'<div class="row"><a class="btn go" data-u="'+esc(b.s)+'" href="'+esc(b.s)+'">'+(b.j?esc(EN?b.j[1]:b.j[0]):T.join)+'</a>'+(b.j?'':apps)+'</div>'
 +'<a class="mini" data-u="'+esc(EN?b.ge:b.gf)+'" href="'+esc(EN?b.ge:b.gf)+'">'+T.guide+'</a></article>'}
$("bks").innerHTML=D.bk.map(bkHtml).join("");
$("q").addEventListener("input",function(){var v=this.value.trim().toLowerCase(),n=0;document.querySelectorAll(".bk").forEach(function(e){var s=!v||e.dataset.n.indexOf(v)>-1;e.hidden=!s;if(s)n++});
 var em=$("bkempty");if(!n&&!em){em=document.createElement("p");em.id="bkempty";em.className="empty";em.textContent=T.none;$("bks").appendChild(em)}else if(n&&em)em.remove()});
var now=Date.now(),days=EN?["Sun","Mon","Tue","Wed","Thu","Fri","Sat"]:["dim.","lun.","mar.","mer.","jeu.","ven.","sam."];
function when(t){var d=new Date(t),td=new Date();var same=d.toDateString()===td.toDateString();var tm=new Date(td.getTime()+864e5).toDateString()===d.toDateString();
 var h=("0"+d.getHours()).slice(-2)+":"+("0"+d.getMinutes()).slice(-2);return (same?(EN?"Today":"Aujourd'hui"):tm?(EN?"Tomorrow":"Demain"):days[d.getDay()]+" "+d.getDate())+" · "+h}
var mh=D.m.map(function(m){var st=m.r==="win"?'<span class="st win">'+T.win+'</span>':m.r==="lose"?'<span class="st lose">'+T.lose+'</span>':now>m.t?'<span class="st live">'+T.live+'</span>':'<span class="st">'+T.soon+'</span>';
 return '<a class="m" href="'+esc(m.u)+'" data-u="'+esc(m.u)+'"><div class="mt"><span>'+(m.sp?m.sp+" ":"")+esc(EN?m.ce:m.cf)+'</span><span>'+when(m.t)+'</span></div>'
 +'<div class="mn">'+esc(EN?m.e1e:m.e1)+' – '+esc(EN?m.e2e:m.e2)+'</div><div class="mp"><span>'+esc(EN?m.pe:m.pf)+'</span>'+(m.o?'<b>@'+esc(m.o)+'</b>':'')+st+'</div></a>'}).join("");
$("ms").innerHTML=mh||'<p class="empty">'+T.nom+'</p>';
$("plans").innerHTML=D.vip.map(function(p){return '<div class="plan'+(p.k==="y1"?" best":"")+'"><div><b>'+T.plans[p.k]+'</b>'+(p.k==="y1"?'<span>⭐ '+T.best+'</span>':'')+'</div><strong>'+esc(p.x)+'<span>'+esc(p.u)+'</span></strong></div>'}).join("");
$("vipgo").textContent=T.vipgo;$("vipgo").dataset.u=D.tg;$("vipgo").href=D.tg;
$("vipmore").textContent=T.vipmore;$("vipmore").dataset.u=EN?D.ve:D.vf;$("vipmore").href=EN?D.ve:D.vf;
document.addEventListener("click",function(e){var c=e.target.closest("[data-copy]");if(c){e.preventDefault();copy(c.dataset.copy);return}
 var a=e.target.closest("[data-u]");if(a){e.preventDefault();open(a.dataset.u);return}
 var t=e.target.closest(".tabs button");if(t){show(t.dataset.p);return}});
function show(p){document.querySelectorAll(".tabs button").forEach(function(b){b.classList.toggle("on",b.dataset.p===p)});
 document.querySelectorAll(".pane").forEach(function(s){s.classList.toggle("on",s.id==="p-"+p)});scrollTo(0,0);
 if(inTg&&tg.HapticFeedback)tg.HapticFeedback.selectionChanged();try{history.replaceState(null,"","#"+p)}catch(e){}}
var h=(location.hash||"").slice(1)||(inTg&&tg.initDataUnsafe.start_param)||"";if(/^(apps|pronos|vip)$/.test(h))show(h);
$("share").addEventListener("click",function(){var url="https://t.me/CousinMarcProno_bot",txt=T.msg+url+" · 🌐 "+D.base+"/appli.html";
 if(inTg){open("https://t.me/share/url?url="+encodeURIComponent(url)+"&text="+encodeURIComponent(T.msg.trim()))}
 else if(navigator.share){navigator.share({title:"Cousin Marc",text:T.msg,url:url}).catch(function(){})}
 else open("https://wa.me/?text="+encodeURIComponent(txt))});
if(inTg){tg.ready();tg.expand();try{tg.setHeaderColor("#0b0f14");tg.setBackgroundColor("#0b0f14")}catch(e){}}
})();</script></body></html>"""

open(os.path.join(OUT, APPLI_SLUG), "w", encoding="utf-8").write(appli_page())
print("  mini-app Telegram :", APPLI_SLUG)


# ---------------------------------------------------------------- Annee : plus jamais en dur (refonte phase 1, 17/12/2026)
# Les libelles « 2026 » qui ne sont PAS des dates (titres, h1, meta, FAQ : « code promo 1xBet 2026 », « en 2026 », © 2026)
# suivent l'annee en cours. Les dates calendaires (« 26 novembre 2026 », « November 26, 2026 », « 2026-06-17 »), les liens et
# les identifiants (…-2026.html) ne sont jamais touches.
_MOIS = ("janvier|février|fevrier|mars|avril|mai|juin|juillet|août|aout|septembre|octobre|novembre|décembre|decembre|janv|févr|avr|juil|sept|oct|nov|déc|dec|"
         "january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|"
         "enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre|"
         "يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر")
_APRES_MOIS = re.compile(r"(?:%s)\.?\s+(?:de\s+)?$|\d,?\s+(?:de\s+)?$" % _MOIS, re.I)
_AN_RX = re.compile(r"(?<![\w/\-.])2026(?![\d/\-]|\.\d)")

def rouler_annee(texte, annee):
    """Remplace 2026 par `annee` dans les libelles d'annee ; renvoie (texte, nombre_de_remplacements)."""
    n = [0]
    def _r(m):
        if _APRES_MOIS.search(texte[max(0, m.start() - 30):m.start()]):
            return m.group(0)
        n[0] += 1
        return annee
    return _AN_RX.sub(_r, texte), n[0]

_AN = str(_NOW.year)
_nan = 0
if _AN != "2026":
    for _f in os.listdir(OUT):
        if _f.endswith(".html"):
            _p = os.path.join(OUT, _f)
            _t0 = open(_p, encoding="utf-8").read()
            _t, _k = rouler_annee(_t0, _AN)
            if _k:
                open(_p, "w", encoding="utf-8").write(_t); _nan += _k
print(f"  annee en cours ({_AN}) : {_nan} libelle(s) d'annee mis a jour")
