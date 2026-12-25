# -*- coding: utf-8 -*-
"""Contenu propre a la page code-promo-1xbet.html (lot 2 Google, dec. 2026).

Regle de cette page : n'ecrire que ce qui a ete vu. Source des faits : l'inscription de demonstration filmee par Cousin Marc
dans l'application iPhone le 30/10/2026 (compte camerounais, code FFN). Les images sont des decoupes sans donnee personnelle.
- vu : 4 facons de s'inscrire, champ « Code promo (si vous en avez un) », « Bonus pour le sport », code par e-mail (nouvelle
  demande possible apres 5 minutes), 5 types de pieces, depot Orange Money de 100 a 500 000 FCFA, etiquettes « +10 % »,
  Express Union grise, regles des codes du Magasin (100 points, 30 jours, une fois par jour) ;
- confirme par Cousin Marc : 300 % jusqu'a 300 000 FCFA ;
- PAS vu : les conditions chiffrees du bonus de 300 %, un depot recu, un retrait. Ne pas les ajouter sans capture officielle."""
import html, json, re

DEMO = "30 octobre 2026"

FAQ = [
    ("Quel est le code promo 1xBet valable aujourd'hui ?",
     f"C'est FFN. Je l'ai saisi dans le formulaire d'inscription 1xBet le {DEMO} et le compte a bien été créé. Le bonus annoncé est de 300% sur le premier dépôt, jusqu'à 300 000 FCFA."),
    ("Le code promo 1xBet est-il gratuit ?",
     "Oui, FFN ne te coûte rien. C'est un code partenaire : 1xBet peut me verser une commission quand tu t'inscris avec."),
    ("Pourquoi 1xBet écrit « Code promo (si vous en avez un) » ?",
     "Parce que le champ est facultatif : tu peux créer ton compte sans code. Mais dans ce cas, ton inscription n'est pas liée au bonus FFN. Remplis-le avant d'appuyer sur « S'inscrire »."),
    ("J'ai oublié le code promo 1xBet à l'inscription, que faire ?",
     "Contacte le support 1xBet depuis ton compte avant de faire ton premier dépôt et explique que tu voulais utiliser FFN. La décision leur appartient. Ne crée pas de deuxième compte : il risque d'être bloqué."),
    ("Combien de bonus pour 10 000 FCFA déposés sur 1xBet ?",
     "À 300%, un premier dépôt de 10 000 FCFA donne 30 000 FCFA de bonus. Le plafond de 300 000 FCFA est atteint avec un dépôt de 100 000 FCFA."),
    ("Quel est le code promo 1xBet au Mali, au Burkina Faso ou en Côte d'Ivoire ?",
     "FFN aussi. Le code ne change pas d'un pays à l'autre ; ce sont la devise du compte et les moyens de paiement qui changent."),
    ("Le code FFN marche-t-il dans l'application 1xBet ?",
     "Oui. Mon inscription de démonstration a été faite dans l'application iPhone, et le champ du code promo y est, juste après le mot de passe."),
    ("Quel est le meilleur code promo 1xBet ?",
     "Celui dont tu peux tenir les conditions. Compare trois choses : le pourcentage, le plafond dans ta devise et le nombre de fois où il faut rejouer le bonus. Avec FFN, le bonus annoncé est de 300% jusqu'à 300 000 FCFA."),
    ("Comment avoir son propre code promo 1xBet ?",
     "Ces codes sont donnés aux partenaires de 1xBet, dans leur programme d'affiliation. Pour parier, tu n'en as pas besoin : un code existant suffit à l'inscription."),
]


def faq_jsonld():
    """Exactement les questions visibles sur la page, ni plus ni moins."""
    return json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
                       "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
                      ensure_ascii=False, indent=2)


def _image(fichier, w, h, alt, legende):
    return (f'<figure style="margin:14px auto 0;width:100%;max-width:330px"><img src="{fichier}" alt="{html.escape(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async" '
            f'style="width:100%;height:auto;display:block;border:1px solid var(--line);border-radius:14px">'
            f'<figcaption style="font-size:13px;color:var(--mist);margin-top:8px;text-align:center">{legende}</figcaption></figure>')


def _insecables(page):
    """Empeche un « guillemet », un signe double ou un nombre d'etre coupe en fin de ligne ; les titres et les balises ne changent pas."""
    def un(m):
        if m[1]: return m[1]
        t = re.sub(r"« ", "«\u00a0", m[2])
        t = re.sub(r" ([»;:?!])", "\u00a0\\1", t)
        return re.sub(r"(?<=\d) (?=\d{3}\b|FCFA)", "\u00a0", t)
    return re.sub(r"(<h2\b.*?</h2>|<[^>]+>)|([^<]+)", un, page, flags=re.S)


def corps(calc_rows, social, pays):
    """Sections de la page, entre l'affiche et « Autres bookmakers ». pays = lignes (nom, page, devise, paiements)."""
    lignes = "".join(f'<tr><td><a href="{u}"><b>{html.escape(n)}</b></a><br><span style="font-size:13px;color:var(--mist)">{html.escape(d)}</span></td><td style="font-weight:500">{html.escape(m)}</td></tr>' for n, u, d, m in pays)
    faq = "".join(f'<details{" open" if i == 0 else ""}><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for i, (q, a) in enumerate(FAQ))
    return _insecables(f"""
<section id="fiche">
<h2>Code promo 1xBet FFN : la fiche en bref</h2>
<div class="tablecard"><table><tbody>
<tr><td>Code promo</td><td><b>FFN</b></td></tr>
<tr><td>Bonus annoncé</td><td><b>300% sur ton 1er dépôt</b>, jusqu'à 300 000 FCFA</td></tr>
<tr><td>Pour qui</td><td style="font-weight:500">Les nouveaux comptes : le code se met à l'inscription, pas après</td></tr>
<tr><td>Où le mettre</td><td style="font-weight:500">Champ « Code promo (si vous en avez un) »</td></tr>
<tr><td>Dépôt Orange Money au Cameroun</td><td style="font-weight:500">De 100 à 500 000 FCFA</td></tr>
<tr><td>Essai de l'inscription</td><td style="font-weight:500">{DEMO}, dans l'application iPhone</td></tr>
</tbody></table></div>
</section>
<section id="inscription">
<h2>S'inscrire sur 1xBet avec FFN : ce que tu vas voir à l'écran</h2>
<p>J'ai filmé une inscription complète pour te montrer les vrais écrans. Entre le formulaire et le message « Inscription réussie », il s'est passé environ <b>deux minutes</b>.</p>
<ol class="steps">
<li><b>Choisis ta façon de t'inscrire.</b> 1xBet en propose quatre : en un clic, par téléphone, par e-mail ou par les réseaux sociaux. J'ai pris l'e-mail.</li>
<li><b>Vérifie le pays avant tout le reste.</b> L'application peut en proposer un autre que le tien. Choisis ton pays, puis regarde la devise : « Franc CFA d'Afrique Centrale » pour le Cameroun.</li>
<li><b>Mets ton vrai nom et ta vraie date de naissance</b>, comme sur ta pièce d'identité. 1xBet te demandera ensuite les informations de ce document.</li>
<li><b>Écris FFN</b> dans « Code promo (si vous en avez un) ». Juste en dessous, dans « Bonus », choisis <b>« Bonus pour le sport »</b>.</li>
<li><b>Confirme avec le code reçu par e-mail.</b> Rien reçu ? Regarde dans les courriers indésirables. Tu peux redemander un code après cinq minutes.</li>
<li><b>Note ton identifiant et ton mot de passe.</b> 1xBet les affiche en clair à la fin. Garde cette image pour toi, ne l'envoie à personne.</li>
</ol>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px;margin-top:6px;align-items:start">
{_image("1xbet-inscription.webp", 660, 545, "Écran Inscription de l'application 1xBet : en un clic, par téléphone, par e-mail, par les réseaux sociaux", "Les quatre façons de s'inscrire")}
{_image("1xbet-code-ffn.webp", 660, 254, "Formulaire 1xBet : code promo FFN saisi et choix Bonus pour le sport", "Le code FFN et le choix du bonus")}
</div>
<div class="note" style="display:flex;flex-wrap:wrap;align-items:center;gap:14px;justify-content:space-between">
<span>Tu préfères regarder ? L'inscription est aussi en vidéo sur ma chaîne.</span>
<a class="cta" href="https://youtu.be/EnBk9p_Akvc" rel="nofollow" style="background:#ff0000;color:#fff">▶️ Voir le tuto YouTube</a>
</div>
</section>
<section id="profil">
<h2>Ton profil 1xBet : les pièces demandées</h2>
<p>Une fois le compte ouvert, va dans « Profil personnel » puis « Saisissez les informations ». 1xBet demande ton lieu de naissance, ton adresse et un document. Tu peux choisir entre cinq types :</p>
{_image("1xbet-pieces.webp", 660, 470, "Liste 1xBet des documents : permis de conduire, carte nationale d'identité, passeport citoyen, passeport étranger, carte d'enregistrement de citoyen étranger", "Les documents proposés par 1xBet")}
<p style="margin-top:14px">Fais-le <b>avant de déposer</b>. Si le nom du compte n'est pas celui de ta pièce, c'est au moment du retrait que tu risques d'être bloqué. Et reste à <b>un seul compte par personne</b>.</p>
</section>
<section id="calcul-bonus">
<h2>Combien tu reçois : calcul du bonus 1xBet</h2>
<p>À 300%, le bonus vaut trois fois ton premier dépôt. Il s'arrête à 300 000 FCFA : au-dessus de 100 000 FCFA déposés, tu ne gagnes pas de bonus en plus.</p>
<div class="tablecard"><table>
<thead><tr><th>Ton 1er dépôt</th><th>Bonus avec FFN</th><th>Total pour parier</th></tr></thead>
<tbody>@CALCUL@</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:10px">Calcul à partir du bonus annoncé. Le montant qui compte est celui affiché dans ton compte.</p>
</section>
<section id="conditions">
<h2>Conditions du bonus 1xBet : à lire avant de déposer</h2>
<p>Un bonus n'est pas de l'argent que tu peux retirer tout de suite : il faut d'abord le rejouer, selon les règles de 1xBet. Ces règles peuvent changer selon le pays et la période. Je ne te donne donc pas de chiffre que je n'ai pas vu écrit chez eux.</p>
<p>Pour les lire dans l'application : <b>Menu</b>, onglet <b>« Autre »</b>, puis <b>« Promotions »</b>. La rubrique <b>« Promo »</b>, juste à côté, contient aussi une case « Bonus ».</p>
{_image("1xbet-menu-promo.webp", 660, 322, "Menu Autre de l'application 1xBet : Promotions, Gestion du compte, Promo", "Menu « Autre » : Promotions et Promo")}
<p style="margin-top:16px">Cherche ces cinq réponses, et fais-en une capture avant de payer :</p>
<ul class="steps">
<li>le pourcentage et le plafond <b>dans ta devise</b> ;</li>
<li>combien de fois il faut <b>rejouer le bonus</b> ;</li>
<li>quels paris comptent : simples ou combinés, et à partir de <b>quelle cote</b> ;</li>
<li>le <b>délai</b> pour tout rejouer ;</li>
<li>ce que tu perds si tu <b>retires avant la fin</b>.</li>
</ul>
<p>Si une réponse ne te convient pas, ne dépose pas pour le bonus.</p>
</section>
<section id="depot-retrait">
<h2>Déposer sur 1xBet au Cameroun : ce que j'ai vu</h2>
<p>Voici l'écran de dépôt d'un compte en francs CFA (XAF), le {DEMO} :</p>
<div class="tablecard"><table>
<thead><tr><th>Moyen de paiement</th><th>Ce qui était affiché</th></tr></thead>
<tbody>
<tr><td>Orange Money</td><td style="font-weight:500">Disponible. Minimum 100 FCFA, maximum 500 000 FCFA. Étiquette « +10% »</td></tr>
<tr><td>MTN Mobile Money</td><td style="font-weight:500">Disponible. Étiquette « +10% »</td></tr>
<tr><td>Express Union</td><td style="font-weight:500">Grisé, donc pas utilisable ce jour-là</td></tr>
</tbody></table></div>
<ul class="steps" style="margin-top:16px">
<li><b>« La demande de dépôt a été créée avec succès »</b> ne veut pas dire que l'argent est arrivé. La demande est partie : il reste à la valider sur ton téléphone.</li>
<li><b>Utilise un numéro Mobile Money à ton nom</b>, que tu as avec toi : sans la validation sur ce téléphone, le dépôt ne se fait pas.</li>
<li><b>Je n'ai pas testé l'étiquette « +10% »</b>. Lis sa condition avant de compter dessus.</li>
</ul>
<p>Le retrait se trouve dans les paramètres, partie « Gestion du compte », ligne « Retirer du compte ». Les étapes sont dans mon guide <a href="deposer-retirer-paris-afrique.html">déposer et retirer</a>. Un blocage ? Voici <a href="code-promo-ne-marche-pas.html">les solutions</a>.</p>
</section>
<section id="coupon">
<h2>FFN, code du Magasin, code coupon : ne les confonds pas</h2>
<p>1xBet utilise les mots « code promo » pour des choses différentes. C'est facile de se tromper.</p>
<div class="tablecard"><table>
<thead><tr><th>Code</th><th>À quoi il sert</th></tr></thead>
<tbody>
<tr><td><b>FFN</b></td><td style="font-weight:500">Lier ton compte au bonus de bienvenue. Il se met une seule fois, à l'inscription.</td></tr>
<tr><td><b>Code du « Magasin »</b></td><td style="font-weight:500">Avoir un pari gratuit, payé avec tes points bonus. À partir de 30 jours après l'inscription, avec au moins 100 points.</td></tr>
<tr><td><b>Code coupon</b></td><td style="font-weight:500">Charger le ticket préparé par quelqu'un, avant de parier.</td></tr>
</tbody></table></div>
<p style="margin-top:14px">Dans « Promo », l'onglet « Mes codes promo » se trouve à côté du « Magasin ». Il était vide pendant mon essai : ne t'inquiète pas si tu n'y vois pas FFN, il a déjà servi à l'inscription.</p>
<p>Mes tickets du jour sont dans la <a href="cote-de-2.html">côte de 2</a> et mes analyses de match dans l'onglet <a href="pronostics.html">Analyses</a>.</p>
</section>
<section id="par-pays">
<h2>Code promo 1xBet par pays : la liste 2026</h2>
<p><b>Le code est le même partout : FFN.</b> Dans les pays en francs CFA, le bonus annoncé va jusqu'à 300 000 FCFA. Ailleurs (RDC, Maroc, Tunisie, zone euro), le plafond s'affiche dans ta devise : fie-toi à ce que montre ton compte. Touche ton pays pour ouvrir son guide.</p>
<div class="tablecard"><table>
<thead><tr><th>Pays et devise</th><th>Paiements mobiles courants</th></tr></thead>
<tbody>{lignes}</tbody></table></div>
<p style="font-size:13px;color:var(--mist);margin-top:10px">Je n'ai vu l'écran de dépôt que pour le Cameroun. Pour les autres pays, vérifie la liste dans ton compte avant de choisir.</p>
</section>
<section id="generateur">
<h2>« Générateur de code promo 1xBet » : attention aux arnaques</h2>
<p><b>Ça n'existe pas.</b> Un code comme FFN est attribué par 1xBet à un partenaire. Aucun site ni aucune application ne peut en fabriquer.</p>
<ul class="steps">
<li>Un « générateur » cherche ton argent ou tes identifiants. Ne donne jamais ton mot de passe, ton code Mobile Money ou un code reçu par SMS.</li>
<li>Un code au nom d'un artiste ou d'un influenceur est un code partenaire comme les autres. Regarde le bonus et ses conditions, pas le nom.</li>
<li>Personne ne peut te vendre un coupon « gagnant à coup sûr ».</li>
</ul>
</section>
<section id="application">
<h2>Application 1xBet : Android et iPhone</h2>
<p>Sur Android, l'application s'installe avec un fichier APK : le téléphone te demande d'autoriser cette source. Passe par le bouton « Application » de cette page, jamais par un fichier reçu dans un groupe. Sur iPhone, elle vient de l'App Store, mais elle peut ne pas apparaître selon le pays de ton compte Apple.</p>
</section>
<section id="verifie">
<h2>Ce que j'ai vérifié, et ce que je n'ai pas vérifié</h2>
<div class="author"><img class="av" src="logo-cm.png?v=3" alt="Cousin Marc" width="52" height="52" loading="lazy"><div><div class="nm">Cousin Marc</div><div class="ro">Pronostiqueur foot · communauté de 100 000+ abonnés</div></div></div>
<p style="margin-top:16px"><b>Vérifié à l'écran le {DEMO} :</b> l'inscription complète avec FFN, le choix du bonus sport, la confirmation par e-mail, les documents demandés, les moyens de paiement au Cameroun et les limites d'Orange Money.</p>
<p><b>Pas vérifié dans cette démonstration :</b> l'arrivée du bonus après un dépôt, un retrait, l'offre « +10% » et les conditions pour rejouer le bonus. C'est pour ça que je te demande de les lire chez 1xBet.</p>
<p>FFN est un code partenaire : je peux toucher une commission si tu t'inscris avec, sans que ça te coûte plus cher. Réservé aux 18 ans et plus : ne mise que ce que tu peux perdre.</p>
<div class="social">{social}</div>
</section>
<section id="faq">
<h2>Questions fréquentes</h2>
{faq}
<p style="margin-top:14px">Un souci avec le code ou le bonus ? <a href="code-promo-ne-marche-pas.html">Voir toutes les solutions →</a> Le guide pas à pas : <a href="comment-sinscrire-1xbet-2026.html">comment s'inscrire sur 1xBet</a>.</p>
</section>
""").replace("@CALCUL@", calc_rows)   # ce tableau a 3 colonnes : ses montants doivent pouvoir passer a la ligne
