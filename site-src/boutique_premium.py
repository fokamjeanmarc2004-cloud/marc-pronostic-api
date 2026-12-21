# -*- coding: utf-8 -*-
# Boutique « Cousin Marc Premium » (intégration du design phase 1.1, 21/12/2026).
# Ce fichier est exécuté par build2.py dans son propre espace de noms, juste après la définition de la boutique :
# il réutilise LIVRES, LIVRES_NIV, FORMATION_PRIX, SHOP_T, SHOP_BOOK_T, SHOP_NIV_T, SHOP_SLUG, VIP_TG, MOMO, shop_pay_html,
# head(), nav_*(), footer_html*() SANS les recopier. Aucun prix, numéro, code ou lien n'est défini ici.
# Seules données propres : le classement en rubriques (déduit de LIVRES), les libellés d'interface en 4 langues
# et les traductions des 3 points de chaque livre (boutique_pts.json, fournies et relues le 21/12/2026).

BP_LANGS = ("fr", "en", "es", "ar")
_BP_DIR = os.path.dirname(os.path.abspath(__file__))
BP_PTS = json.load(open(os.path.join(_BP_DIR, "boutique_pts.json"), encoding="utf-8"))
assert set(BP_PTS) == {b["id"] for b in LIVRES}, "boutique_pts.json : identifiants différents de LIVRES"
assert all(len(v) == 3 and all(len(x) == len(b["pts"]) for x in v) for b in LIVRES for v in [BP_PTS[b["id"]]]), "boutique_pts.json : 3 points par langue attendus"
BP_F_ANCIEN = 215000            # prix barré de la formation, identique à la boutique actuelle (« 215 000 FCFA », -30 %)
BP_V = "1"                      # version des fichiers boutique.css / boutique.js (cache)

def _bp_slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def bp_titre(b, lang):
    return SHOP_BOOK_T[lang][b["id"]] if lang != "fr" else (b["titre"], b["sous"])

def bp_pts(b, lang):
    return b["pts"] if lang == "fr" else BP_PTS[b["id"]][BP_LANGS.index(lang) - 1]

# ---------- adresses ----------
BP_RUB_SLUG = {
 "formations": {"fr": "livres-formations.html", "en": "shop-training-books.html", "es": "tienda-libros-formacion.html", "ar": "livres-formations-ar.html"},
 "sport": {"fr": "livres-pronostics-par-sport.html", "en": "shop-books-by-sport.html", "es": "tienda-libros-por-deporte.html", "ar": "livres-pronostics-par-sport-ar.html"},
 "expertise": {"fr": "livres-expertise.html", "en": "shop-expert-books.html", "es": "tienda-libros-experto.html", "ar": "livres-expertise-ar.html"},
}
BP_PRO_SLUG = {"fr": "formation-professionnelle.html", "en": "professional-training.html", "es": "formacion-profesional.html", "ar": "formation-professionnelle-ar.html"}
def bp_fiche(b, lang):
    if b["id"] == "analyse" and lang == "fr":
        return LIVRE_SLUG                                   # adresse historique conservée
    fr = "livre-" + _bp_slug(b["titre"])
    return {"fr": fr + ".html", "en": "book-" + _bp_slug(bp_titre(b, "en")[0]) + ".html",
            "es": "libro-" + _bp_slug(bp_titre(b, "es")[0]) + ".html", "ar": fr + "-ar.html"}[lang]

# ---------- rubriques (déduites de LIVRES) ----------
def bp_rub(b):
    if b["niv"] == "expert": return "expertise"
    if b["niv"] == "virtuel": return "virtuels"
    if b["niv"] == "collection": return "universel"
    if b["id"][:2] in ("f-", "p-"): return "sport"
    return "formations"
BP_SPORTS = ("foot", "tennis", "hockey", "baseball")
def bp_sport(b):
    return b["id"][2:] if bp_rub(b) == "sport" else None
BP_ORDRE_FORM = ("debuter", "analyse", "mise", "multi")     # ordre d'affichage des maquettes
def bp_livre(i): return next(b for b in LIVRES if b["id"] == i)
def bp_livres_rub(r):
    ls = [b for b in LIVRES if bp_rub(b) == r]
    if r == "formations": ls.sort(key=lambda b: BP_ORDRE_FORM.index(b["id"]) if b["id"] in BP_ORDRE_FORM else 99)
    if r == "sport": ls.sort(key=lambda b: (BP_SPORTS.index(bp_sport(b)), 0 if b["id"][0] == "f" else 1))
    return ls
BP_RUBS = ("formations", "sport", "expertise", "virtuels", "universel", "pro")
def bp_rub_href(r, lang):
    if r == "pro": return BP_PRO_SLUG[lang]
    if r == "virtuels": return bp_fiche(bp_livre("virtuels"), lang)
    if r == "universel": return bp_fiche(bp_livre("collection"), lang)
    return BP_RUB_SLUG[r][lang]
BP_VITRINE = {"formations": "analyse", "sport": "p-foot", "expertise": "live", "virtuels": "virtuels", "universel": "collection"}

# ---------- textes d'interface (4 langues) ----------
_BP_DELIV = {"fr": "Après vérification de ton paiement, je t'envoie ton PDF sur Telegram.",
             "en": "Once I have checked your payment, I send you your PDF on Telegram.",
             "es": "Después de verificar tu pago, te envío tu PDF por Telegram.",
             "ar": "بعد التحقق من دفعك، أرسل لك ملف PDF عبر تيليجرام."}
BPT = {
 "fr": dict(skip="Aller au contenu", home="Boutique", brand="Cousin Marc Premium, accueil de la boutique", cats="Catégories", cart="Panier", added="Ajouté",
   pron="Pronostics", add="Ajouter", incart="Dans le panier", add_a="Ajouter « {t} » au panier", in_a="« {t} » est dans le panier : ouvrir le panier",
   ctitle="Ton panier", close_c="Fermer le panier", close_f="Fermer les catégories", remove="Retirer", remove_a="Retirer « {t} » du panier",
   empty="Ton panier est vide.", empty2="Ajoute un livre pour préparer ta commande.", see="Voir les livres", total="Total", crypto="≈ {u} $ en crypto",
   fmt="Format", soon="Papier · bientôt", after="Ensuite : tu paies (Mobile Money ou crypto) et tu m'envoies la capture.",
   ann_add="« {t} » ajouté au panier. {n} dans le panier.", ann_del="« {t} » retiré.", ann_tot="Total : {p}.", ann_empty="Le panier est vide.",
   book1="livre", bookn="livres", cover="Couverture : {t}", form1="formation", nav_rubs="Rubriques de la boutique", nav_tel="Navigation de la boutique",
   pied="Livres PDF et formation avec suivi. Commande sur Telegram.", pay="Paiement", info="Informations", resp="Jeu responsable", legal="Mentions légales",
   nogain="Aucun gain n'est garanti.", crypto_l="Crypto (USDT et autres)",
   h1='La méthode derrière <em>mes pronostics</em>, en livres.', chapo="{n} livres et une formation avec suivi pour apprendre à lire une cote, analyser un match et protéger ton budget. Tu choisis, tu commandes sur Telegram, tu reçois ton PDF.",
   p_pdf="PDF lisible sur téléphone", p_pay="Mobile Money ou crypto", p_tg="Commande sur Telegram", p_promo="Prix promo jusqu'au {d}",
   f_h2="Pour bien commencer", f_p="Les quatre livres de base : les premiers pas, ma méthode en 7 étapes, la gestion de la mise et le manuel tous sports.", all_rub="Toute la rubrique",
   r_h2="Six façons d'apprendre", r_p="Tous les produits de la boutique, rangés par ce que tu veux apprendre.", suivi="Suivi d'un an",
   s_h2="Pronostics par sport", s_p="Pour chaque sport, un guide pour comprendre le jeu et un manuel pour passer à la pratique.", s_all="Voir les {n} livres", g1="Guide · niv. 1", m2="Manuel · niv. 2",
   pro_sub="Un an de travail avec moi, sur Telegram.", d12="12 mois", dtg="Sur Telegram", dcor="Analyses corrigées", pro_go="Découvrir la formation",
   a_h2="Comment acheter", a_p="Pas de compte à créer. Tout se fait avec Cousin Marc, sur Telegram.",
   st=(("1. Choisis tes livres", "Ajoute un ou plusieurs livres au panier. Le total s'affiche en FCFA et en dollars."),
       ("2. Commande sur Telegram", "Le bouton ouvre Telegram avec ta commande déjà écrite. Tu n'as qu'à l'envoyer."),
       ("3. Paie et reçois ton PDF", "Tu paies par Mobile Money ou en crypto et tu m'envoies la capture. ")),
   faq_h="Questions fréquentes",
   faq=(("Est-ce qu'un livre garantit des gains ?", "Non, et aucun livre honnête ne peut le faire. Les paris comportent toujours un risque de perte. Ces livres t'apprennent à analyser, à comprendre les cotes et à protéger ton argent."),
        ("Dans quel format sont les livres ?", "Un fichier PDF, lisible sur téléphone, tablette ou ordinateur."),
        ("Comment je reçois mon livre ?", "Tu paies par Mobile Money ou en crypto et tu m'envoies la capture sur Telegram. ")),
   fil="Fil d'Ariane", count="{n} livres · à partir de {p}", start_h="Par où commencer", start_p="Si tu débutes, prends « Débuter les paris sportifs ». Si tu connais déjà les bases, va directement à ma méthode en 7 étapes.",
   sport_p="Commence par le guide d'analyse, puis passe au manuel de pronostics.", conseil="Les deux livres d'un même sport se complètent : le guide (niveau 1) explique comment analyser, le manuel (niveau 2) montre comment passer au pronostic.",
   exp_h="Pour aller plus loin", exp_p="Ces livres supposent d'avoir lu un livre de formation ou de connaître déjà les bases.", cont="Continuer dans la boutique", more="Lire la suite",
   learn="Ce que tu vas apprendre", honnete="Ce livre ne promet aucun gain. Il t'apprend à réfléchir avant de parier et à protéger ton argent. Les paris comportent un risque de perte.",
   fa1="Livre numérique au format PDF", fa2="Paiement Mobile Money ou crypto", fa3="Commande et livraison sur Telegram", seecart="Voir le panier",
   v3d="Vue 3D", vplat="Couverture à plat", vgrp="Affichage de la couverture", same_sport="Du même sport", same_rub="Dans la même rubrique", also="Tu aimeras aussi", buy_a="Acheter ce livre",
   pro_h1='Un an pour apprendre <em>à analyser</em> avec moi.', pro_chapo="La formation professionnelle, c'est ma méthode expliquée pas à pas et un suivi personnel sur Telegram pendant douze mois : tu analyses, je relis, je corrige.",
   pro_inc="Ce que comprend la formation", pro_q=("La méthode", "Douze mois", "Tes analyses", "La discipline"), pro_books="Pour commencer avant la formation", pro_books_p="Les livres qui posent les bases de la méthode.",
   pro_sign="S'inscrire à la formation", pro_more="Ce que comprend la formation", pdf_lbl="PDF", rubrique="Rubrique"),
 "en": dict(skip="Skip to content", home="Shop", brand="Cousin Marc Premium, shop home", cats="Categories", cart="Cart", added="Added",
   pron="Predictions", add="Add", incart="In the cart", add_a="Add “{t}” to the cart", in_a="“{t}” is in the cart: open the cart",
   ctitle="Your cart", close_c="Close the cart", close_f="Close the categories", remove="Remove", remove_a="Remove “{t}” from the cart",
   empty="Your cart is empty.", empty2="Add a book to prepare your order.", see="See the books", total="Total", crypto="≈ {u} $ in crypto",
   fmt="Format", soon="Paper · soon", after="Next: you pay (Mobile Money or crypto) and send me the screenshot.",
   ann_add="“{t}” added to the cart. {n} in the cart.", ann_del="“{t}” removed.", ann_tot="Total: {p}.", ann_empty="The cart is empty.",
   book1="book", bookn="books", cover="Cover: {t}", form1="training", nav_rubs="Shop sections", nav_tel="Shop navigation",
   pied="PDF books and coached training. Order on Telegram.", pay="Payment", info="Information", resp="Responsible gambling", legal="Legal notice",
   nogain="No win is guaranteed.", crypto_l="Crypto (USDT and others)",
   h1='The method behind <em>my predictions</em>, in books.', chapo="{n} books and a coached training to learn how to read odds, analyse a match and protect your budget. You choose, you order on Telegram, you receive your PDF.",
   p_pdf="PDF readable on your phone", p_pay="Mobile Money or crypto", p_tg="Order on Telegram", p_promo="Promo prices until {d}",
   f_h2="To get started", f_p="The four core books: first steps, my 7-step method, stake management and the all-sports manual.", all_rub="Whole section",
   r_h2="Six ways to learn", r_p="Every product in the shop, sorted by what you want to learn.", suivi="One-year coaching",
   s_h2="Predictions by sport", s_p="For each sport, a guide to understand the game and a manual to put it into practice.", s_all="See the {n} books", g1="Guide · level 1", m2="Manual · level 2",
   pro_sub="One year of work with me, on Telegram.", d12="12 months", dtg="On Telegram", dcor="Analyses corrected", pro_go="Discover the training",
   a_h2="How to buy", a_p="No account to create. Everything is done with Cousin Marc, on Telegram.",
   st=(("1. Choose your books", "Add one or more books to the cart. The total is shown in FCFA and in dollars."),
       ("2. Order on Telegram", "The button opens Telegram with your order already written. You just send it."),
       ("3. Pay and receive your PDF", "You pay by Mobile Money or in crypto and send me the screenshot. ")),
   faq_h="Frequently asked questions",
   faq=(("Does a book guarantee winnings?", "No, and no honest book can. Betting always carries a risk of loss. These books teach you to analyse, understand odds and protect your money."),
        ("What format are the books in?", "A PDF file, readable on a phone, tablet or computer."),
        ("How do I receive my book?", "You pay by Mobile Money or in crypto and send me the screenshot on Telegram. ")),
   fil="Breadcrumb", count="{n} books · from {p}", start_h="Where to start", start_p="If you are a beginner, take “Getting started with sports betting”. If you already know the basics, go straight to my 7-step method.",
   sport_p="Start with the analysis guide, then move on to the predictions manual.", conseil="The two books for the same sport go together: the guide (level 1) explains how to analyse, the manual (level 2) shows how to turn it into a prediction.",
   exp_h="Going further", exp_p="These books assume you have read a training book or already know the basics.", cont="Keep browsing the shop", more="Read more",
   learn="What you’ll learn", honnete="This book promises no winnings. It teaches you to think before betting and to protect your money. Betting carries a risk of loss.",
   fa1="Digital book in PDF format", fa2="Mobile Money or crypto payment", fa3="Order and delivery on Telegram", seecart="See the cart",
   v3d="3D view", vplat="Flat cover", vgrp="Cover display", same_sport="Same sport", same_rub="In the same section", also="You may also like", buy_a="Buy this book",
   pro_h1='One year to learn <em>how to analyse</em> with me.', pro_chapo="The professional training is my method explained step by step and personal follow-up on Telegram for twelve months: you analyse, I review, I correct.",
   pro_inc="What the training includes", pro_q=("The method", "Twelve months", "Your analyses", "Discipline"), pro_books="To start before the training", pro_books_p="The books that lay the foundations of the method.",
   pro_sign="Sign up for the training", pro_more="What the training includes", pdf_lbl="PDF", rubrique="Section"),
 "es": dict(skip="Ir al contenido", home="Tienda", brand="Cousin Marc Premium, inicio de la tienda", cats="Categorías", cart="Carrito", added="Añadido",
   pron="Pronósticos", add="Añadir", incart="En el carrito", add_a="Añadir «{t}» al carrito", in_a="«{t}» está en el carrito: abrir el carrito",
   ctitle="Tu carrito", close_c="Cerrar el carrito", close_f="Cerrar las categorías", remove="Quitar", remove_a="Quitar «{t}» del carrito",
   empty="Tu carrito está vacío.", empty2="Añade un libro para preparar tu pedido.", see="Ver los libros", total="Total", crypto="≈ {u} $ en cripto",
   fmt="Formato", soon="Papel · pronto", after="Después: pagas (Mobile Money o cripto) y me envías la captura.",
   ann_add="«{t}» añadido al carrito. {n} en el carrito.", ann_del="«{t}» quitado.", ann_tot="Total: {p}.", ann_empty="El carrito está vacío.",
   book1="libro", bookn="libros", cover="Portada: {t}", form1="formación", nav_rubs="Secciones de la tienda", nav_tel="Navegación de la tienda",
   pied="Libros PDF y formación con seguimiento. Pedido por Telegram.", pay="Pago", info="Información", resp="Juego responsable", legal="Aviso legal",
   nogain="Ninguna ganancia está garantizada.", crypto_l="Cripto (USDT y otras)",
   h1='El método detrás de <em>mis pronósticos</em>, en libros.', chapo="{n} libros y una formación con seguimiento para aprender a leer una cuota, analizar un partido y proteger tu presupuesto. Eliges, pides por Telegram y recibes tu PDF.",
   p_pdf="PDF legible en el móvil", p_pay="Mobile Money o cripto", p_tg="Pedido por Telegram", p_promo="Precios promo hasta el {d}",
   f_h2="Para empezar bien", f_p="Los cuatro libros básicos: los primeros pasos, mi método en 7 pasos, la gestión de la apuesta y el manual de todos los deportes.", all_rub="Toda la sección",
   r_h2="Seis maneras de aprender", r_p="Todos los productos de la tienda, ordenados según lo que quieres aprender.", suivi="Seguimiento de un año",
   s_h2="Pronósticos por deporte", s_p="Para cada deporte, una guía para entender el juego y un manual para pasar a la práctica.", s_all="Ver los {n} libros", g1="Guía · nivel 1", m2="Manual · nivel 2",
   pro_sub="Un año de trabajo conmigo, por Telegram.", d12="12 meses", dtg="Por Telegram", dcor="Análisis corregidos", pro_go="Descubrir la formación",
   a_h2="Cómo comprar", a_p="No hay que crear ninguna cuenta. Todo se hace con Cousin Marc, por Telegram.",
   st=(("1. Elige tus libros", "Añade uno o varios libros al carrito. El total aparece en FCFA y en dólares."),
       ("2. Pide por Telegram", "El botón abre Telegram con tu pedido ya escrito. Solo tienes que enviarlo."),
       ("3. Paga y recibe tu PDF", "Pagas por Mobile Money o en cripto y me envías la captura. ")),
   faq_h="Preguntas frecuentes",
   faq=(("¿Un libro garantiza ganancias?", "No, y ningún libro honesto puede hacerlo. Las apuestas siempre conllevan un riesgo de pérdida. Estos libros te enseñan a analizar, a entender las cuotas y a proteger tu dinero."),
        ("¿En qué formato están los libros?", "Un archivo PDF, legible en móvil, tableta u ordenador."),
        ("¿Cómo recibo mi libro?", "Pagas por Mobile Money o en cripto y me envías la captura por Telegram. ")),
   fil="Ruta de navegación", count="{n} libros · desde {p}", start_h="Por dónde empezar", start_p="Si eres principiante, elige «Empezar con las apuestas deportivas». Si ya conoces lo básico, ve directamente a mi método en 7 pasos.",
   sport_p="Empieza por la guía de análisis y luego pasa al manual de pronósticos.", conseil="Los dos libros de un mismo deporte se complementan: la guía (nivel 1) explica cómo analizar, el manual (nivel 2) muestra cómo pasar al pronóstico.",
   exp_h="Para ir más lejos", exp_p="Estos libros suponen haber leído un libro de formación o conocer ya lo básico.", cont="Seguir en la tienda", more="Leer más",
   learn="Qué aprenderás", honnete="Este libro no promete ninguna ganancia. Te enseña a pensar antes de apostar y a proteger tu dinero. Las apuestas conllevan un riesgo de pérdida.",
   fa1="Libro digital en formato PDF", fa2="Pago por Mobile Money o cripto", fa3="Pedido y entrega por Telegram", seecart="Ver el carrito",
   v3d="Vista 3D", vplat="Portada plana", vgrp="Vista de la portada", same_sport="Del mismo deporte", same_rub="En la misma sección", also="También te gustará", buy_a="Comprar este libro",
   pro_h1='Un año para aprender <em>a analizar</em> conmigo.', pro_chapo="La formación profesional es mi método explicado paso a paso y un seguimiento personal por Telegram durante doce meses: tú analizas, yo reviso y corrijo.",
   pro_inc="Qué incluye la formación", pro_q=("El método", "Doce meses", "Tus análisis", "La disciplina"), pro_books="Para empezar antes de la formación", pro_books_p="Los libros que sientan las bases del método.",
   pro_sign="Inscribirse en la formación", pro_more="Qué incluye la formación", pdf_lbl="PDF", rubrique="Sección"),
 "ar": dict(skip="انتقل إلى المحتوى", home="المتجر", brand="Cousin Marc Premium، الصفحة الرئيسية للمتجر", cats="الأقسام", cart="السلة", added="أُضيف",
   pron="التوقعات", add="أضف", incart="في السلة", add_a="أضف «{t}» إلى السلة", in_a="«{t}» في السلة: افتح السلة",
   ctitle="سلتك", close_c="أغلق السلة", close_f="أغلق الأقسام", remove="حذف", remove_a="احذف «{t}» من السلة",
   empty="سلتك فارغة.", empty2="أضف كتابًا لتحضير طلبك.", see="عرض الكتب", total="المجموع", crypto="≈ {u} $ بالعملات الرقمية",
   fmt="الصيغة", soon="ورقي · قريبًا", after="بعد ذلك: تدفع (Mobile Money أو عملات رقمية) وترسل لي لقطة الشاشة.",
   ann_add="أُضيف «{t}» إلى السلة. {n} في السلة.", ann_del="حُذف «{t}».", ann_tot="المجموع: {p}.", ann_empty="السلة فارغة.",
   book1="كتاب", bookn="كتب", cover="الغلاف: {t}", form1="تدريب", nav_rubs="أقسام المتجر", nav_tel="تصفح المتجر",
   pied="كتب PDF وتدريب مع متابعة. الطلب عبر تيليجرام.", pay="الدفع", info="معلومات", resp="المراهنة المسؤولة", legal="الإشعار القانوني",
   nogain="لا ربح مضمون.", crypto_l="العملات الرقمية (USDT وغيرها)",
   h1='الطريقة وراء <em>توقعاتي</em>، في كتب.', chapo="{n} كتابًا وتدريب مع متابعة لتتعلم قراءة سعر الرهان وتحليل المباراة وحماية ميزانيتك. تختار، تطلب عبر تيليجرام، وتستلم ملف PDF.",
   p_pdf="ملف PDF يُقرأ على الهاتف", p_pay="Mobile Money أو عملات رقمية", p_tg="الطلب عبر تيليجرام", p_promo="أسعار العرض حتى {d}",
   f_h2="للبداية الصحيحة", f_p="الكتب الأساسية الأربعة: الخطوات الأولى، طريقتي في 7 خطوات، إدارة الرهان، ودليل كل الرياضات.", all_rub="القسم كاملًا",
   r_h2="ست طرق للتعلّم", r_p="كل منتجات المتجر، مرتبة حسب ما تريد تعلّمه.", suivi="متابعة لمدة سنة",
   s_h2="التوقعات حسب الرياضة", s_p="لكل رياضة، دليل لفهم اللعبة ودليل للانتقال إلى التطبيق.", s_all="عرض الكتب {n}", g1="دليل · المستوى 1", m2="دليل · المستوى 2",
   pro_sub="سنة من العمل معي عبر تيليجرام.", d12="12 شهرًا", dtg="عبر تيليجرام", dcor="تحليلات مصحَّحة", pro_go="اكتشف التدريب",
   a_h2="طريقة الشراء", a_p="لا حاجة لإنشاء حساب. كل شيء يتم مع Cousin Marc عبر تيليجرام.",
   st=(("1. اختر كتبك", "أضف كتابًا أو أكثر إلى السلة. يظهر المجموع بالفرنك وبالدولار."),
       ("2. اطلب عبر تيليجرام", "يفتح الزر تيليجرام وطلبك مكتوب مسبقًا. ما عليك إلا إرساله."),
       ("3. ادفع واستلم ملف PDF", "تدفع عبر Mobile Money أو بالعملات الرقمية وترسل لي لقطة الشاشة. ")),
   faq_h="الأسئلة الشائعة",
   faq=(("هل يضمن الكتاب الأرباح؟", "لا، ولا يمكن لأي كتاب صادق أن يضمنها. المراهنات تنطوي دائمًا على خطر الخسارة. هذه الكتب تعلّمك التحليل وفهم الاحتمالات وحماية أموالك."),
        ("ما صيغة الكتب؟", "ملف PDF يُقرأ على الهاتف أو الجهاز اللوحي أو الحاسوب."),
        ("كيف أستلم كتابي؟", "تدفع عبر Mobile Money أو بالعملات الرقمية وترسل لي لقطة الشاشة عبر تيليجرام. ")),
   fil="مسار التصفح", count="{n} كتب · ابتداءً من {p}", start_h="من أين تبدأ", start_p="إذا كنت مبتدئًا، اختر «ابدأ في المراهنات الرياضية». وإذا كنت تعرف الأساسيات، انتقل مباشرة إلى طريقتي في 7 خطوات.",
   sport_p="ابدأ بدليل التحليل، ثم انتقل إلى دليل التوقعات.", conseil="كتابا الرياضة الواحدة يكمّلان بعضهما: دليل التحليل (المستوى 1) يشرح كيف تحلّل، ودليل التوقعات (المستوى 2) يبيّن كيف تنتقل إلى التوقع.",
   exp_h="للتعمق أكثر", exp_p="تفترض هذه الكتب أنك قرأت كتاب تدريب أو تعرف الأساسيات.", cont="تابع التصفح في المتجر", more="اقرأ المزيد",
   learn="ما ستتعلّمه", honnete="هذا الكتاب لا يعد بأي ربح. يعلّمك التفكير قبل الرهان وحماية أموالك. المراهنات تنطوي على خطر الخسارة.",
   fa1="كتاب رقمي بصيغة PDF", fa2="الدفع عبر Mobile Money أو العملات الرقمية", fa3="الطلب والتسليم عبر تيليجرام", seecart="عرض السلة",
   v3d="عرض ثلاثي الأبعاد", vplat="الغلاف مسطحًا", vgrp="طريقة عرض الغلاف", same_sport="من الرياضة نفسها", same_rub="في القسم نفسه", also="قد يعجبك أيضًا", buy_a="اشترِ هذا الكتاب",
   pro_h1='سنة لتتعلّم <em>التحليل</em> معي.', pro_chapo="التدريب الاحترافي هو طريقتي مشروحة خطوة بخطوة مع متابعة شخصية عبر تيليجرام لمدة اثني عشر شهرًا: أنت تحلّل، وأنا أراجع وأصحّح.",
   pro_inc="ما يشمله التدريب", pro_q=("الطريقة", "اثنا عشر شهرًا", "تحليلاتك", "الانضباط"), pro_books="للبدء قبل التدريب", pro_books_p="الكتب التي تضع أسس الطريقة.",
   pro_sign="التسجيل في التدريب", pro_more="ما يشمله التدريب", pdf_lbl="PDF", rubrique="القسم"),
}
for _l in BP_LANGS:      # phrase de livraison harmonisée (consigne du 21/12/2026), partout la même
    _t = BPT[_l]; _t["deliv"] = _BP_DELIV[_l]
    _t["st"] = _t["st"][:2] + ((_t["st"][2][0], _t["st"][2][1] + _BP_DELIV[_l]),)
    _t["faq"] = _t["faq"][:2] + ((_t["faq"][2][0], _t["faq"][2][1] + _BP_DELIV[_l]),)
    _t["after"] = _t["after"] + " " + _BP_DELIV[_l]

BP_RUB_T = {
 "fr": {"formations": ("Formations", "Formations", "Les bases solides : comprendre une cote, analyser un match, gérer sa mise.", "Le point de départ. Quatre livres pour apprendre à lire une cote, analyser un match avec méthode et protéger son budget. C'est par ici que je conseille de commencer."),
        "sport": ("Pronostics par sport", "Par sport", "Football, tennis, hockey sur glace et baseball : un guide et un manuel par sport.", "Pour chaque sport, deux livres qui se complètent : le guide d'analyse (niveau 1) pour comprendre le jeu, puis le manuel de pronostics (niveau 2) pour passer à la pratique."),
        "expertise": ("Expertise et méthodes", "Expertise", "Cotes, live et discipline : pour ceux qui maîtrisent déjà les bases.", "Le niveau 3. Repérer un écart de prix en direct, filtrer les paris trop risqués, décider comme un analyste. Ces livres supposent d'avoir déjà les bases."),
        "virtuels": ("Jeux virtuels", "Jeux virtuels", "Crash, Aviator, simulations, esports : comprendre avant de miser.", "Un hors-série pour comprendre ce qui se passe vraiment derrière les jeux virtuels : comment le résultat est tiré, où l'analyse compte encore (esports) et les erreurs qui coûtent cher."),
        "universel": ("Manuel universel", "Manuel universel", "Tous les sports réunis dans un seul manuel.", "Tous les sports dans un seul manuel : formation, pratique et expert ; football, tennis, hockey, baseball ; live, cotes et jeux virtuels."),
        "pro": ("Formation professionnelle", "Formation pro", "Un suivi personnel avec Cousin Marc pendant un an.", "Un accompagnement personnel pendant douze mois, sur Telegram.")},
 "en": {"formations": ("Training", "Training", "Solid basics: understanding odds, analysing a match, managing your stake.", "The starting point. Four books to learn how to read odds, analyse a match methodically and protect your budget. This is where I recommend starting."),
        "sport": ("Predictions by sport", "By sport", "Football, tennis, ice hockey and baseball: a guide and a manual for each sport.", "For each sport, two books that go together: the analysis guide (level 1) to understand the game, then the predictions manual (level 2) to put it into practice."),
        "expertise": ("Expertise and methods", "Expertise", "Odds, live betting and discipline: for those who already know the basics.", "Level 3. Spotting a price gap live, filtering out bets that are too risky, deciding like an analyst. These books assume you already have the basics."),
        "virtuels": ("Virtual games", "Virtual games", "Crash, Aviator, simulations, esports: understand before you stake.", "A special edition to understand what really happens behind virtual games: how the result is drawn, where analysis still matters (esports) and the costly mistakes."),
        "universel": ("Universal manual", "Universal manual", "All sports in a single manual.", "All sports in a single manual: training, practice and expert; football, tennis, hockey, baseball; live, odds and virtual games."),
        "pro": ("Professional training", "Pro training", "Personal coaching with Cousin Marc for one year.", "Personal coaching for twelve months, on Telegram.")},
 "es": {"formations": ("Formación", "Formación", "Bases sólidas: entender una cuota, analizar un partido, gestionar la apuesta.", "El punto de partida. Cuatro libros para aprender a leer una cuota, analizar un partido con método y proteger tu presupuesto. Es por aquí por donde aconsejo empezar."),
        "sport": ("Pronósticos por deporte", "Por deporte", "Fútbol, tenis, hockey sobre hielo y béisbol: una guía y un manual por deporte.", "Para cada deporte, dos libros que se complementan: la guía de análisis (nivel 1) para entender el juego y el manual de pronósticos (nivel 2) para pasar a la práctica."),
        "expertise": ("Experto y métodos", "Experto", "Cuotas, directo y disciplina: para quien ya domina lo básico.", "El nivel 3. Detectar una diferencia de precio en directo, descartar las apuestas demasiado arriesgadas, decidir como un analista. Estos libros suponen tener ya las bases."),
        "virtuels": ("Juegos virtuales", "Juegos virtuales", "Crash, Aviator, simulaciones, esports: entender antes de apostar.", "Una edición especial para entender lo que pasa realmente detrás de los juegos virtuales: cómo se genera el resultado, dónde el análisis aún cuenta (esports) y los errores que salen caros."),
        "universel": ("Manual universal", "Manual universal", "Todos los deportes en un solo manual.", "Todos los deportes en un solo manual: formación, práctica y experto; fútbol, tenis, hockey, béisbol; directo, cuotas y juegos virtuales."),
        "pro": ("Formación profesional", "Formación pro", "Un seguimiento personal con Cousin Marc durante un año.", "Un acompañamiento personal durante doce meses, por Telegram.")},
 "ar": {"formations": ("التدريب", "التدريب", "أسس متينة: فهم سعر الرهان، تحليل المباراة، إدارة الرهان.", "نقطة الانطلاق. أربعة كتب لتتعلّم قراءة سعر الرهان وتحليل المباراة بمنهج وحماية ميزانيتك. من هنا أنصح بالبدء."),
        "sport": ("التوقعات حسب الرياضة", "حسب الرياضة", "كرة القدم والتنس وهوكي الجليد والبيسبول: دليلان لكل رياضة.", "لكل رياضة كتابان يكمّلان بعضهما: دليل التحليل (المستوى 1) لفهم اللعبة، ثم دليل التوقعات (المستوى 2) للانتقال إلى التطبيق."),
        "expertise": ("الخبرة والمناهج", "الخبرة", "الأسعار والمباشر والانضباط: لمن يتقن الأساسيات.", "المستوى 3. رصد فروق الأسعار أثناء المباراة، واستبعاد الرهانات شديدة المخاطر، واتخاذ القرار مثل المحلل. تفترض هذه الكتب أنك تملك الأساسيات."),
        "virtuels": ("الألعاب الافتراضية", "الألعاب الافتراضية", "Crash وAviator والمحاكاة والرياضات الإلكترونية: افهم قبل أن تراهن.", "إصدار خاص لفهم ما يحدث فعلًا وراء الألعاب الافتراضية: كيف تُحدَّد النتيجة، وأين يبقى للتحليل دور (الرياضات الإلكترونية)، والأخطاء المكلفة."),
        "universel": ("الدليل الشامل", "الدليل الشامل", "كل الرياضات في دليل واحد.", "كل الرياضات في دليل واحد: التدريب والتطبيق والخبرة؛ كرة القدم والتنس والهوكي والبيسبول؛ المباشر والأسعار والألعاب الافتراضية."),
        "pro": ("تدريب احترافي", "تدريب احترافي", "متابعة شخصية مع Cousin Marc لمدة سنة.", "مرافقة شخصية لمدة اثني عشر شهرًا عبر تيليجرام.")},
}
# date de fin de promotion dans chaque langue : reprise des textes actuels de la boutique (SHOP_T[...]["promo"]), pas recopiée
BP_PROMO_D = {"fr": PROMO_FIN}
for _l in ("en", "es", "ar"):
    _m = re.search(r"\d{1,2}\s(?:de\s)?\S+\s(?:de\s)?\d{4}", SHOP_T[_l]["promo"])
    assert _m, "date de promotion introuvable dans SHOP_T[" + _l + "]"
    BP_PROMO_D[_l] = _m.group(0)
BP_SPORT_T = {"fr": ("Football", "Tennis", "Hockey sur glace", "Baseball"), "en": ("Football", "Tennis", "Ice hockey", "Baseball"),
              "es": ("Fútbol", "Tenis", "Hockey sobre hielo", "Béisbol"), "ar": ("كرة القدم", "التنس", "هوكي الجليد", "البيسبول")}
BP_PRON = {"fr": "pronostics.html", "en": "predictions.html", "es": "pronosticos.html", "ar": "pronostics-ar.html"}
BP_RESP = {"fr": "jeu-responsable.html", "en": "responsible-gambling.html", "es": "juego-responsable.html", "ar": "jeu-responsable-ar.html"}
BP_LEGAL = {"fr": "mentions-legales.html", "en": "legal-notice.html", "es": "aviso-legal.html", "ar": "mentions-legales-ar.html"}

def bp_niv(b, lang):
    if lang == "fr":
        return {"formation": "Niveau 1 · Formation", "pratique": "Niveau 2 · Pratique", "expert": "Niveau 3 · Expert",
                "virtuel": "Jeux virtuels et esports", "collection": "Manuel universel"}[b["niv"]]
    return SHOP_NIV_T[lang][b["niv"]][0]

# ---------- petites aides ----------
_E = html.escape
def _fr_typo(s, lang):     # espace insécable avant « : ; ! ? » en français (affichage seulement)
    return re.sub(r" ([:;!?])", "\u00a0\\1", s) if lang == "fr" else s
def bp_fc(n): return f"{n:,}".replace(",", "\u202f") + "\u00a0FCFA"
def bp_fh(n): return "<bdi>" + bp_fc(n) + "</bdi>"   # montant isolé : reste « 105 000 FCFA » en arabe
def bp_norm(b):            # même calcul que la boutique actuelle (prix barré)
    pct = 40 if b["id"] == "collection" else 30
    return int(round(b["prix"] / (1 - pct / 100) / 5000.0) * 5000)
def bp_rem(b): return round(100 * (1 - b["prix"] / bp_norm(b)))
def _bp_n(n, lang): return f'{n} {BPT[lang]["book1"] if n == 1 else BPT[lang]["bookn"]}'

_SV = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'
BPI = {
 "panier": f'<svg {_SV}><path d="M3 4h2.2l2.1 11.2a1.6 1.6 0 0 0 1.6 1.3h8.3a1.6 1.6 0 0 0 1.6-1.2L20.5 8H6.1"/><circle cx="9.5" cy="20" r="1.3"/><circle cx="17" cy="20" r="1.3"/></svg>',
 "plus": f'<svg {_SV}><path d="M12 5v14M5 12h14"/></svg>',
 "ok": f'<svg {_SV}><path d="m5 12.5 4.2 4.2L19 7"/></svg>',
 "fleche": f'<svg class="fl" {_SV}><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 "fermer": f'<svg {_SV}><path d="M6 6l12 12M18 6 6 18"/></svg>',
 "pdf": f'<svg {_SV}><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/></svg>',
 "envoi": f'<svg {_SV}><path d="M21 3 3 10.5l7 2.5 2.5 7z"/><path d="m10 13 4.5-4.5"/></svg>',
 "paie": f'<svg {_SV}><rect x="2.5" y="5.5" width="19" height="13" rx="2.5"/><path d="M2.5 10h19M6.5 15h4"/></svg>',
 "grille": f'<svg {_SV}><rect x="3.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.5"/></svg>',
 "maison": f'<svg {_SV}><path d="M4 10.5 12 4l8 6.5V20a1 1 0 0 1-1 1h-4.5v-6h-5v6H5a1 1 0 0 1-1-1z"/></svg>',
 "info": f'<svg {_SV}><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.01"/></svg>',
 "bouclier": f'<svg {_SV}><path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.2 7.5 9.5 4.3-1.3 7.5-4.9 7.5-9.5V6z"/><path d="m9 12 2.2 2.2L15.5 10"/></svg>',
 "horloge": f'<svg {_SV}><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
}
def _dos(b): return "dos-pratique" if b["niv"] == "pratique" else "dos-expert" if b["niv"] == "expert" else "dos-formation" if (b["niv"] == "formation" and b["id"] != "debuter") else "dos-noir"
def _charge(p): return 'loading="eager" fetchpriority="high"' if p is True else 'loading="eager"' if p == "tot" else 'loading="lazy"'
def _img(b): return b.get("img") or f'livre-cv-{b["id"]}.webp'
def bp_cv(b, sizes): return f'src="{_img(b)}" srcset="boutique/m/livre-cv-{b["id"]}.webp 210w, {_img(b)} 420w" sizes="{sizes}" width="420" height="560"'
def bp_3d(b, lang, cls="", prio=False):
    t = bp_titre(b, lang)[0]
    return (f'<div class="scene"><div class="livre3d {_dos(b)} {cls}"><img src="{_img(b)}" alt="{_E(BPT[lang]["cover"].format(t=t))}" width="420" height="560" {_charge(prio)} decoding="async">'
            f'<span class="reflet"></span><span class="ombre"></span></div></div>')
def bp_prix(b, lang, cls=""):
    return (f'<div class="prix cmx-num{cls}"><span class="px">{bp_fh(b["prix"])}</span><s>{bp_fh(bp_norm(b))}</s><span class="rem"><bdi dir="ltr">−{bp_rem(b)} %</bdi></span>'
            f'<span class="usd"><bdi dir="ltr">≈ {b["usd"]} $</bdi> · {SHOP_T[lang]["promo_s"]}{(" · " + SHOP_T[lang]["later"]) if b["status"] != "dispo" else ""}</span></div>')
def bp_btn(b, lang, cls="ajout"):
    T = BPT[lang]; t = bp_titre(b, lang)[0]
    if b["status"] != "dispo":          # précommande : même message Telegram que la boutique actuelle
        msg = urllib.parse.quote(SHOP_T[lang]["premsg"].replace("{t}", t))
        return f'<a class="{cls} pre" href="{VIP_TG}?text={msg}" rel="nofollow">{BPI["envoi"]}<span>{SHOP_T[lang]["preorder"]}</span></a>'
    return f'<button type="button" class="{cls}" data-add="{b["id"]}" aria-label="{_E(T["add_a"].format(t=t))}">{BPI["plus"]}<span>{T["add"]}</span></button>'
def bp_carte(b, lang, prio=False):
    t, s = bp_titre(b, lang); h = bp_fiche(b, lang)
    return (f'<article class="carte"><a class="porte" href="{h}" tabindex="-1" aria-hidden="true">{bp_3d(b, lang, "", prio if prio in (True, "tot") else False)}</a>'
            f'<p class="niv">{bp_niv(b, lang)}</p><h3><a href="{h}">{_E(_fr_typo(t, lang))}</a></h3><p class="sous">{_E(_fr_typo(s, lang))}</p>'
            f'<div class="bas">{bp_prix(b, lang)}{bp_btn(b, lang)}</div></article>')
def bp_fil(lang, *items):
    T = BPT[lang]; sep = '<span aria-hidden="true">/</span>'
    # fiche rangée dans une rubrique : sur téléphone, le titre du livre (répété dans le h1 juste dessous) n'est plus affiché
    # dans le fil (classe fil-fin, comme la maquette 1.1) ; il reste lisible par les lecteurs d'écran
    fin = len(items) > 1
    h = f'<a href="{SHOP_SLUG[lang]}">{T["home"]}</a>'
    for i, (lab, href) in enumerate(items):
        if i == len(items) - 1:
            cls = ' class="fil-fin"' if fin else ""
            h += ('<span class="fil-fin" aria-hidden="true">/</span>' if fin else sep) + f'<span{cls} aria-current="page">{_E(lab)}</span>'
        else:
            h += sep + f'<a href="{href}">{_E(lab)}</a>'
    return f'<nav class="fil" aria-label="{T["fil"]}">{h}</nav>'

# ---------- gabarit commun ----------
def _bp_nav(lang, alts):
    fr, en, es, ar = alts
    return {"fr": lambda: nav_fr(en=en, es=es, ar=ar), "en": lambda: nav_en(fr=fr, es=es, ar=ar),
            "es": lambda: nav_es(fr=fr, en=en, ar=ar), "ar": lambda: nav_ar(fr=fr, en=en, es=es)}[lang]()

def bp_page(lang, cle, titre, desc, alts, corps, extra="", page="", barre="", video=False):
    """alts = (fr, en, es, ar) : adresses de la même page dans les 4 langues ; cle = adresse dans la langue de la page."""
    T = BPT[lang]
    rubs = [r for r in BP_RUBS]
    def act(k): return ' aria-current="page"' if page == k else ""
    menu = f'<a href="{SHOP_SLUG[lang]}"{act("accueil")}>{T["home"]}</a>' + "".join(
        f'<a href="{bp_rub_href(r, lang)}"{act(r)}>{BP_RUB_T[lang][r][1]}</a>' for r in rubs)
    def nrub(r): return 1 if r == "pro" else len(bp_livres_rub(r))
    feuille = "".join(f'<a href="{bp_rub_href(r, lang)}"{act(r)}>{BP_RUB_T[lang][r][0]}<span>{nrub(r)} {T["form1"] if r == "pro" else (T["book1"] if nrub(r) == 1 else T["bookn"])}</span></a>' for r in rubs)
    lib = f'<span class="lib">{T["cart"]}</span><span class="ok-ajout" aria-hidden="true">{BPI["ok"]}{T["added"]}</span>'
    logo = lambda t: f'<img src="logo-cm-96.png" alt="" width="{t}" height="{t}"{" loading=" + chr(34) + "lazy" + chr(34) if t > 44 else ""}>'
    haut = (f'<a class="evitement" href="#contenu-principal">{T["skip"]}</a>'
            f'<header class="cmx-top"><div class="w"><a class="marque" href="{SHOP_SLUG[lang]}" aria-label="{T["brand"]}">{logo(42)}<span><b>cousin marc</b><i>Premium</i></span></a>'
            f'<nav class="menu" aria-label="{T["nav_rubs"]}">{menu}</nav>'
            f'<button type="button" class="btn-rubs" data-rubs>{BPI["grille"]}{T["cats"]}</button>'
            f'<a class="retour" href="{BP_PRON[lang]}"><span aria-hidden="true">{"→" if lang == "ar" else "←"}</span> {T["pron"]}</a>'
            f'<button type="button" class="btn-panier" data-panier>{BPI["panier"]}{lib} <span class="cmx-n" data-n>0</span></button></div></header>')
    pay = "".join(f"<li>{m[0]}</li>" for m in MOMO) + f'<li>{T["crypto_l"]}</li>'
    pied = (f'<div class="pied"><div class="w"><div class="pied-marque">{logo(48)}<p><b>Cousin Marc Premium</b>{T["pied"]}</p></div>'
            f'<details class="pied-col pied-rubs" open><summary><b>{T["home"]}</b></summary><nav aria-label="{T["nav_rubs"]}">'
            + "".join(f'<a href="{bp_rub_href(r, lang)}">{BP_RUB_T[lang][r][0]}</a>' for r in rubs) + '</nav></details>'
            f'<div class="pied-col pied-paie"><b>{T["pay"]}</b><ul class="paie-liste">{pay}</ul></div>'
            f'<div class="pied-col pied-info"><b>{T["info"]}</b><a href="{BP_RESP[lang]}">{T["resp"]}</a><a href="{BP_LEGAL[lang]}">{T["legal"]}</a>'
            f'<a href="{BP_PRON[lang]}"><span aria-hidden="true">{"→" if lang == "ar" else "←"}</span> {T["pron"]}</a><span class="petit">{T["nogain"]}</span></div></div></div>'
            f'<nav class="barre-tel" aria-label="{T["nav_tel"]}"><a href="{SHOP_SLUG[lang]}"{act("accueil")}>{BPI["maison"]}{T["home"]}</a>'
            f'<button type="button" data-rubs>{BPI["grille"]}{T["cats"]}</button><button type="button" class="pan" data-panier>{BPI["panier"]}{lib} <span class="cmx-n" data-n>0</span></button></nav>')
    fen = (f'<div class="cmx cmx-fen"><p class="sr" id="sr-annonce" role="status" aria-live="polite"></p><div class="voile"></div>'
           f'<aside class="tiroir" id="tiroir" role="dialog" aria-modal="true" aria-labelledby="t-titre" aria-hidden="true"><header><h2 id="t-titre">{T["ctitle"]}</h2>'
           f'<button type="button" class="fermer" aria-label="{T["close_c"]}">{BPI["fermer"]}</button></header><p class="sr" role="status" aria-live="polite"></p><div class="lignes" id="t-lignes"></div>'
           f'<div class="t-pied"><div class="total" id="t-total"></div><div class="format" role="radiogroup" aria-label="{T["fmt"]}">{T["fmt"]} : <label><input type="radio" name="fmt" checked> PDF</label>'
           f'<label class="off"><input type="radio" name="fmt" disabled> {T["soon"]}</label></div>'
           f'<a class="b b-or" id="t-go" href="{VIP_TG}" target="_blank" rel="nofollow noopener">{BPI["envoi"]}{SHOP_T[lang]["order"]}</a>'
           f'<p class="apres">{T["after"]}</p></div></aside>'
           f'<aside class="tiroir feuille" id="feuille" role="dialog" aria-modal="true" aria-labelledby="f-titre" aria-hidden="true"><header><h2 id="f-titre">{T["cats"]}</h2>'
           f'<button type="button" class="fermer" aria-label="{T["close_f"]}">{BPI["fermer"]}</button></header><nav class="lignes" aria-label="{T["cats"]}">{feuille}</nav></aside></div>')
    data = {"lang": lang, "key": "cm_cart", "tg": VIP_TG, "msg": SHOP_T[lang]["ordermsg"], "tot": SHOP_T[lang]["total"], "fmtl": SHOP_T[lang]["fmt"],
            "books": [{"id": b["id"], "titre": bp_titre(b, lang)[0], "prix": b["prix"], "usd": b["usd"], "status": b["status"], "img": _img(b)} for b in LIVRES],
            "t": {k: BPT[lang][k] for k in ("add", "incart", "add_a", "in_a", "remove", "remove_a", "empty", "empty2", "see", "total", "crypto", "ann_add", "ann_del", "ann_tot", "ann_empty", "book1", "bookn", "cart", "ctitle")},
            "shop": SHOP_SLUG[lang] + "#livres"}
    # la feuille boutique est chargée APRÈS celle du site (dans le corps), pour l'emporter à force égale ; préchargée dès l'en-tête
    css = (f'<link rel="preload" href="boutique/fonts/Marcellus-latin.woff2" as="font" type="font/woff2" crossorigin>'
           f'<link rel="preload" href="boutique/boutique.css?v={BP_V}" as="style">')
    hreflang = tuple(f"{BASE}/{a}" for a in alts)
    return (head(titre, desc, f"{BASE}/{cle}", extra=css + extra, nav=_bp_nav(lang, alts), lang=lang, alternates=hreflang, show_youtube=False)
            + f'<link rel="stylesheet" href="boutique/boutique.css?v={BP_V}"><div class="cmx" data-page="{page}">{haut}<main id="contenu-principal" tabindex="-1">{corps}</main>{pied}</div>{video_block(lang) if video else ""}{barre}{fen}'
            + '<script type="application/json" id="cmb-data">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + '</script>'
            + f'<script src="boutique/boutique.js?v={BP_V}" defer></script>'
            + {"fr": footer_html, "en": footer_html_en, "es": footer_html_es, "ar": footer_html_ar}[lang]())

def _bp_alts(fn):
    return tuple(fn(l) for l in BP_LANGS)

# ---------- page d'accueil de la boutique (adresses actuelles) ----------
def bp_accueil(lang):
    T, S = BPT[lang], SHOP_T[lang]; R = BP_RUB_T[lang]
    c, a, lv = bp_livre("collection"), bp_livre("analyse"), bp_livre("live")
    fl = BPI["fleche"]
    etag = (f'<a class="porte p1" href="{bp_fiche(a, lang)}" aria-label="{_E(bp_titre(a, lang)[0])}">{bp_3d(a, lang, "", "tot")}</a>'
            f'<a class="porte p2" href="{bp_fiche(c, lang)}" aria-label="{_E(bp_titre(c, lang)[0])}">{bp_3d(c, lang, "vise", True)}</a>'
            f'<a class="porte p3" href="{bp_fiche(lv, lang)}" aria-label="{_E(bp_titre(lv, lang)[0])}">{bp_3d(lv, lang, "", "tot")}</a><div class="socle"></div>'
            f'<a class="etiquette" href="{bp_fiche(c, lang)}"><small>{R["universel"][0]}</small><b>{_E(_fr_typo(bp_titre(c, lang)[0], lang))}</b>'
            f'<span class="et-prix"><span class="px cmx-num">{bp_fh(c["prix"])}</span><s class="cmx-num">{bp_fh(bp_norm(c))}</s></span><span class="et-voir" aria-hidden="true">{fl}</span></a>')
    preuves = (f'<span>{BPI["pdf"]}{T["p_pdf"]}</span><span>{BPI["paie"]}{T["p_pay"]}</span><span>{BPI["envoi"]}{T["p_tg"]}</span>'
               f'<span>{BPI["horloge"]}{T["p_promo"].format(d=BP_PROMO_D[lang])}</span>')
    def tile(r):
        ls = bp_livres_rub(r) if r != "pro" else []
        vis = ('<img src="formation-pro.webp" alt="" width="840" height="630" loading="lazy">' if r == "pro"
               else f'<img src="{_img(bp_livre(BP_VITRINE[r]))}" alt="" width="420" height="560" loading="lazy">')
        n = T["suivi"] if r == "pro" else _bp_n(len(ls), lang)
        return (f'<a class="rub{" rub-pro" if r == "pro" else ""}" href="{bp_rub_href(r, lang)}"><div class="vis">{vis}</div><div class="tx"><h3>{R[r][0]}</h3>'
                f'<p class="rub-p">{_fr_typo(R[r][2], lang)}</p><span class="c">{n}</span></div></a>')
    une = (f'<a class="porte" href="{bp_fiche(c, lang)}" tabindex="-1" aria-hidden="true">{bp_3d(c, lang)}</a><div><h2>{_E(_fr_typo(bp_titre(c, lang)[0], lang))}</h2>'
           f'<p class="sous">{_E(_fr_typo(bp_titre(c, lang)[1], lang))}</p><ul>' + "".join(f"<li>{BPI['ok']}{_E(p)}</li>" for p in bp_pts(c, lang)) + '</ul>'
           f'{bp_prix(c, lang)}<p class="cmx-note-prix note-prix">{S["promo"].replace("{d}", PROMO_FIN)}</p>'
           f'<div class="actions">{bp_btn(c, lang, "b b-or")}<a class="b b-ligne" href="{bp_fiche(c, lang)}">{S["detail"]}</a></div></div>')
    sp = ""
    sports = bp_livres_rub("sport")
    for i, s in enumerate(BP_SPORTS):
        ls = [b for b in sports if bp_sport(b) == s]
        sp += (f'<div class="sport"><h3><a href="{BP_RUB_SLUG["sport"][lang]}#{s}">{BP_SPORT_T[lang][i]}</a></h3><div class="paire">' + "".join(
            f'<a href="{bp_fiche(b, lang)}"><span class="paire-cv"><img {bp_cv(b, "(max-width:760px) 56px, 140px")} alt="" loading="lazy" decoding="async"></span>'
            f'<small>{T["g1"] if b["niv"] == "formation" else T["m2"]}</small><b>{_E(_fr_typo(bp_titre(b, lang)[0], lang))}</b>'
            f'<span class="px cmx-num">{bp_fh(b["prix"])} <s>{bp_fh(bp_norm(b))}</s></span></a>' for b in ls) + '</div></div>')
    pro = (f'<div class="cmx-in"><div class="gauche"><h2>{S["f_t"]}</h2><p class="sous">{T["pro_sub"]}</p><ol>' + "".join(f"<li>{p}</li>" for p in S["f_pts"]) + '</ol>'
           f'<p class="cmx-note">{S["f_note"]}</p></div><div class="droite"><img src="formation-pro.webp" alt="" width="840" height="630" loading="lazy">'
           f'<div class="prix cmx-num"><span class="px">{bp_fh(FORMATION_PRIX)}</span><s>{bp_fh(BP_F_ANCIEN)}</s><span class="rem"><bdi dir="ltr">−30 %</bdi></span><span class="usd">{S["f_year"]} · <bdi dir="ltr">≈ {FORMATION_USD} $</bdi></span></div>'
           f'<div class="duree"><span>{T["d12"]}</span><span>{T["dtg"]}</span><span>{T["dcor"]}</span></div><a class="b b-or" href="{BP_PRO_SLUG[lang]}">{T["pro_go"]} {fl}</a>'
           f'<a class="b b-ligne pro-tg" href="{VIP_TG}?text={urllib.parse.quote(S["f_msg"])}" target="_blank" rel="nofollow noopener">{BPI["envoi"]}{S["f_btn"]}</a></div></div>')
    etapes = "".join(f'<div class="etape"><div class="cmx-ic">{ic}</div><h3>{h}</h3><p>{p}</p></div>' for ic, (h, p) in zip((BPI["panier"], BPI["envoi"], BPI["pdf"]), T["st"]))
    paie = "".join(f"<span>{m[0]}</span>" for m in MOMO) + f'<span>{T["crypto_l"]}</span>'
    faq = "".join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{r}</p></details>' for i, (q, r) in enumerate(T["faq"]))
    # moyens de paiement détaillés : EN/ES/AR = bloc actuel (décision A5) ; FR = renvoi actuel vers livre-analyse-match.html#payer
    corps = f"""<section class="ouv"><div class="w"><div class="ouv-tx"><h1>{T["h1"]}</h1><p class="chapo">{T["chapo"].format(n=len(LIVRES))}</p>
<div class="actions"><a class="b b-or" href="#livres">{T["see"]} {fl}</a><a class="b b-ligne lien-pro" href="{BP_PRO_SLUG[lang]}">{R["pro"][0]}</a></div>
<div class="preuves">{preuves}</div></div><div class="etagere">{etag}</div></div></section>
<section class="sec sec-livres" id="livres"><span id="guides" class="ancre"></span><div class="w"><div class="sec-tete"><div><h2>{T["f_h2"]}</h2><p>{T["f_p"]}</p></div><a class="lien-fleche" href="{BP_RUB_SLUG["formations"][lang]}">{T["all_rub"]} {fl}</a></div>
<div class="grille n4 rail-m">{"".join(bp_carte(b, lang) for b in bp_livres_rub("formations"))}</div></div></section>
<section class="sec" id="rubriques" style="padding-top:20px"><div class="w"><div class="sec-tete"><div><h2>{T["r_h2"]}</h2><p>{T["r_p"]}</p></div></div><div class="rubs">{"".join(tile(r) for r in BP_RUBS)}</div></div></section>
<section class="sec" style="padding-top:0"><div class="w"><div class="une">{une}</div></div></section>
<div class="filet"></div>
<section class="sec"><div class="w"><div class="sec-tete"><div><h2>{T["s_h2"]}</h2><p>{T["s_p"]}</p></div><a class="lien-fleche" href="{BP_RUB_SLUG["sport"][lang]}">{T["s_all"].format(n=len(sports))} {fl}</a></div><div class="sports">{sp}</div></div></section>
<section class="sec" style="padding-top:20px"><div class="w"><div class="sec-tete"><div><h2>{T["exp_h"]}</h2><p>{T["exp_p"]}</p></div><a class="lien-fleche" href="{BP_RUB_SLUG["expertise"][lang]}">{R["expertise"][0]} {fl}</a></div>
<div class="grille n3 rail-m">{"".join(bp_carte(b, lang) for b in bp_livres_rub("expertise") + bp_livres_rub("virtuels"))}</div></div></section>
<section class="sec" style="padding-top:20px"><div class="w"><div class="pro">{pro}</div></div></section>
<section class="sec" id="acheter"><div class="w"><div class="sec-tete"><div><h2>{T["a_h2"]}</h2><p>{T["a_p"]}</p></div></div><div class="etapes">{etapes}</div>
<div class="paie" role="group" aria-label="{T["pay"]}">{paie}</div>
<p class="cmx-note-prix note-prix">{S["promo"].replace("{d}", PROMO_FIN)}</p>
{('<div class="legacy legacy-pay">' + bp_pay(lang) + '</div>') if lang != "fr" else ''}<p class="shnote">{S["note"]}</p></div></section>
<section class="sec" style="padding-top:20px"><div class="w cmx-faq"><div><h2 class="faq-t">{T["faq_h"]}</h2></div><div>{faq}</div></div></section>"""
    alts = tuple(SHOP_SLUG[l] for l in BP_LANGS)
    return bp_page(lang, SHOP_SLUG[lang], S["title"], S["desc"], alts, corps, page="accueil", video=True)   # vidéo « Commence ici » gardée (élément commercial existant)

_BP_PAY_FIN = {"en": (": I check it and send you your book.", ". " + _BP_DELIV["en"]),
               "es": (": la verifico y te envío tu libro.", ". " + _BP_DELIV["es"]),
               "ar": (": أتحقق منها وأرسل لك كتابك.", ". " + _BP_DELIV["ar"])}
def bp_pay(lang):
    """Bloc de paiement actuel de la boutique EN/ES/AR (shop_pay_html), avec la phrase de livraison harmonisée."""
    h = shop_pay_html(lang); a, b = _BP_PAY_FIN[lang]
    assert a in h, "bloc paiement " + lang + " : phrase de livraison d'origine introuvable"
    return h.replace(a, b)

# (accueil) <span id="guides"> : garde l'ancien lien livres.html#guides de la boutique actuelle, qui menait à la grille des livres
# ---------- pages rubriques ----------
def bp_rubrique(r, lang):
    T, R = BPT[lang], BP_RUB_T[lang]; ls = bp_livres_rub(r)
    vit = bp_livre(BP_VITRINE[r]); pile = [b for b in ls if b["id"] != vit["id"]][:2]; pile.insert(1, vit)
    tete = (f'<div><h1>{R[r][0]}</h1><p>{_fr_typo(R[r][3], lang)}</p><p class="chiffres cmx-num">{T["count"].format(n=len(ls), p=bp_fh(min(b["prix"] for b in ls)))}</p></div>'
            f'<div class="pile" aria-hidden="true">' + "".join(f'<a class="porte" href="{bp_fiche(b, lang)}" tabindex="-1" style="z-index:{3 if i == 1 else 1}">{bp_3d(b, lang, "vise" if i == 1 else "")}</a>' for i, b in enumerate(pile)) + '</div>')
    ong = "".join(f'<a class="onglet" href="{bp_rub_href(x, lang)}"{" aria-current=" + chr(34) + "page" + chr(34) if x == r else ""}>{R[x][1]} <span class="c">{1 if x == "pro" else len(bp_livres_rub(x))}</span></a>' for x in BP_RUBS)
    if r == "sport":
        h = '<div class="sports-rub">'
        for i, s in enumerate(BP_SPORTS):
            p = [b for b in ls if bp_sport(b) == s]
            h += (f'<section class="groupe" id="{s}"><h2>{BP_SPORT_T[lang][i]}</h2><p>{T["sport_p"]}</p><div class="grille n2 liste-m">'
                  + "".join(bp_carte(b, lang, "tot" if i == 0 else False) for b in p) + '</div></section>')
        h += f'</div><div class="conseil">{BPI["info"]}<p>{T["conseil"]}</p></div>'
    elif r == "formations":
        h = f'<section class="groupe"><h2>{T["start_h"]}</h2><p>{T["start_p"]}</p><div class="grille n4 liste-m">' + "".join(bp_carte(b, lang, "tot" if i < 2 else False) for i, b in enumerate(ls)) + '</div></section>'
    else:
        h = f'<section class="groupe"><h2>{T["exp_h"]}</h2><p>{T["exp_p"]}</p><div class="grille large liste-m n{len(ls)}">' + "".join(bp_carte(b, lang, "tot" if i < 2 else False) for i, b in enumerate(ls)) + '</div></section>'
    fin = (f'<h2>{T["cont"]}</h2><div class="suite-rubs">' + "".join(f'<a class="onglet" href="{bp_rub_href(x, lang)}">{R[x][0]}</a>' for x in BP_RUBS if x not in (r, "pro"))
           + f'<a class="onglet" href="{BP_PRO_SLUG[lang]}">{R["pro"][0]}</a></div>')
    corps = (f'<section class="rtete"><div class="w">{bp_fil(lang, (R[r][0], ""))}<div class="grid">{tete}</div></div></section>'
             f'<nav class="onglets" aria-label="{T["nav_rubs"]}"><div class="w">{ong}</div></nav><div class="w">{h}</div><div class="w fin-rub">{fin}</div>')
    titres = {"fr": f"{R[r][0]} : livres PDF de Cousin Marc | Boutique", "en": f"{R[r][0]}: PDF books by Cousin Marc | Shop",
              "es": f"{R[r][0]}: libros PDF de Cousin Marc | Tienda", "ar": f"{R[r][0]}: كتب PDF من Cousin Marc | المتجر"}
    desc = f"{R[r][3]} {T['count'].format(n=len(ls), p=bp_fc(min(b['prix'] for b in ls)))}."
    return bp_page(lang, BP_RUB_SLUG[r][lang], titres[lang], _E(desc), _bp_alts(lambda l: BP_RUB_SLUG[r][l]), corps, page=r)

# ---------- fiches livres ----------
def _bp_legacy_analyse():
    """Contenu propre de la fiche historique (sommaire, extrait, pour qui, paiement #payer, FAQ, note), repris tel quel de livre_page()."""
    old = livre_page()
    main = re.search(r'<main class="wrap legalbody">(.*?)</main>', old, re.S).group(1)
    learn = re.search(r'<div class="lvgrid">(.*?)</div>\s*\n\s*<h2 id="sommaire">', main, re.S).group(1)
    reste = main[main.index('<h2 id="sommaire">'):]
    ld = "".join(re.findall(r'<script type="application/ld\+json">.*?</script>', old, re.S))
    t = re.search(r"<title>(.*?)</title>", old).group(1); d = re.search(r'<meta name="description" content="(.*?)">', old).group(1)
    # consignes du 21/12/2026 : pas de promesse de livraison immédiate, même phrase de livraison partout
    R = (("C'est un produit numérique livré tout de suite : il n'est pas remboursable une fois envoyé.", "C'est un produit numérique : il n'est pas remboursable une fois envoyé."),
         ("Tu paies par Mobile Money ou en crypto, tu m'envoies la capture sur Telegram, et je t'envoie le PDF dès que j'ai vérifié le paiement.",
          "Tu paies par Mobile Money ou en crypto et tu m'envoies la capture sur Telegram. " + _BP_DELIV["fr"]),
         ("<li>Je vérifie le paiement et je t'envoie le PDF.</li>", "<li>" + _BP_DELIV["fr"] + "</li>"),
         ('<h2 id="payer">Comment l\'obtenir (2 minutes)</h2>', '<h2 id="payer">Comment l\'obtenir</h2>'))
    def fix(s):
        for a, b in R:
            assert a in s or (a.startswith("<") and "ld+json" in s), "fiche historique : texte d'origine introuvable : " + a[:50]
            s = s.replace(a, b)
        return s
    items = re.findall(r"<div><b>(.*?)</b>(.*?)</div>", learn, re.S)
    hero = re.search(r'<header class="hero">(.*?)</header>', old, re.S).group(1)
    intro = re.search(r"</h1>\s*<p>(.*?)</p>", hero, re.S).group(1)
    liens = re.findall(r'<a class="cta(?: alt)?" href="(#payer|#sommaire)">(.*?)</a>', hero)
    assert len(liens) == 2, "fiche historique : liens #payer/#sommaire introuvables"
    return fix(reste), fix(ld), html.unescape(t), d, items, intro, liens

def bp_fiche_page(b, lang):
    T, S, R = BPT[lang], SHOP_T[lang], BP_RUB_T[lang]
    t, s = bp_titre(b, lang); r = bp_rub(b); sp = bp_sport(b)
    seul = len(bp_livres_rub(r)) == 1
    fil = bp_fil(lang, *(((R[r][0], BP_RUB_SLUG[r][lang]),) if not seul else ()), (_fr_typo(t, lang), ""))
    histo = b["id"] == "analyse" and lang == "fr"
    extra = ""; chapo = liens_h = ""
    if histo:
        reste, ld, titre, desc, items, intro, liens = _bp_legacy_analyse()
        apprendre = f'<div class="lecture"><h2>{T["learn"]}</h2><ul class="apprendre6">' + "".join(f"<li><b>{x}</b>{y}</li>" for x, y in items) + '</ul>'
        extra = _LIVRE_CSS + ld
        chapo = f'<p class="chapo-fiche">{intro}</p>'
        liens_h = '<p class="liens-fiche">' + "".join(f'<a href="{h}">{l} {BPI["fleche"]}</a>' for h, l in liens) + '</p>'
    else:
        apprendre = f'<div class="lecture"><h2>{T["learn"]}</h2><ul>' + "".join(f"<li>{BPI['ok']}<span>{_E(p)}</span></li>" for p in bp_pts(b, lang)) + '</ul>'
        titre = {"fr": f"{t} (livre PDF)", "en": f"{t} (PDF book)", "es": f"{t} (libro PDF)", "ar": f"{t} (كتاب PDF)"}[lang] + " | Cousin Marc"
        desc = _E(f'{s}. {", ".join(bp_pts(b, lang))}. {bp_fc(b["prix"])} (≈ {b["usd"]} $), {S["promo_s"]}.')
        ld = json.dumps({"@context": "https://schema.org", "@type": "Book", "name": t, "author": {"@type": "Person", "name": "Cousin Marc"}, "inLanguage": "fr",
                         "bookFormat": "https://schema.org/EBook", "description": s,
                         "offers": {"@type": "Offer", "price": str(b["prix"]), "priceCurrency": "XAF", "availability": "https://schema.org/InStock" if b["status"] == "dispo" else "https://schema.org/PreOrder", "url": f"{BASE}/{bp_fiche(b, lang)}"}}, ensure_ascii=False)
        extra = f'<script type="application/ld+json">{ld}</script>'
    apprendre += f'<p class="honnete">{T["honnete"]}</p></div>'
    paire = next((x for x in LIVRES if sp and bp_sport(x) == sp and x["id"] != b["id"]), None)
    comp = ""
    if paire:
        pt, ps = bp_titre(paire, lang); ph = bp_fiche(paire, lang)
        comp = (f'<section class="compagnon" aria-labelledby="comp-t"><h2 id="comp-t">{T["same_sport"]}</h2><div class="comp-in"><a href="{ph}" class="comp-cv" tabindex="-1" aria-hidden="true">'
                f'<img {bp_cv(paire, "(max-width:760px) 84px, 110px")} alt="" loading="lazy" decoding="async"></a><div><p class="niv-t">{bp_niv(paire, lang)}</p>'
                f'<h3><a href="{ph}">{_E(_fr_typo(pt, lang))}</a></h3><p class="sous-t">{_E(_fr_typo(ps, lang))}</p>{bp_prix(paire, lang)}{bp_btn(paire, lang)}</div></div></section>')
    faits = (f'<div class="faits"><span>{BPI["pdf"]}{T["fa1"]}</span><span>{BPI["paie"]}{T["fa2"]}</span><span>{BPI["envoi"]}{T["fa3"]}</span>'
             f'<span>{BPI["horloge"]}{T["p_promo"].format(d=BP_PROMO_D[lang])}</span></div><p class="cmx-note-prix note-prix">{T["deliv"]} {S["promo"].replace("{d}", PROMO_FIN)}</p>')
    fiche = (f'<div class="vitrine porte">{bp_3d(b, lang, "vise", True)}<div class="vignettes" role="group" aria-label="{T["vgrp"]}">'
             f'<button type="button" aria-pressed="true" data-vue="3d">{T["v3d"]}</button><button type="button" aria-pressed="false" data-vue="plat">{T["vplat"]}</button></div></div>'
             f'<div class="fiche-tx"><span class="niv">{bp_niv(b, lang)}{" · " + BP_SPORT_T[lang][BP_SPORTS.index(sp)] if sp else ""}</span><h1>{_E(_fr_typo(t, lang))}</h1><p class="sous">{_E(_fr_typo(s, lang))}</p>{chapo}'
             f'<div class="achat">{bp_prix(b, lang)}<div class="actions">{bp_btn(b, lang, "b b-or")}<button type="button" class="b b-ligne" data-panier>{T["seecart"]}</button></div>{liens_h}{faits}</div>'
             f'{apprendre}{comp}</div>')
    memes = [x for x in LIVRES if bp_rub(x) == r and x["id"] != b["id"] and (not paire or x["id"] != paire["id"])]
    titre_suite = T["same_rub"]
    if len(memes) < 2:
        titre_suite = T["also"]
        memes += [bp_livre(i) for i in ("collection", "analyse", "live", "virtuels") if i != b["id"] and bp_livre(i) not in memes]
    memes = memes[:4 if len(memes) >= 4 else 3]
    legacy = f'<div class="legacy legalbody">{reste}</div>' if histo else ""
    corps = (f'<div class="w">{fil}<div class="fiche">{fiche}</div>{legacy}</div>'
             f'<section class="suite"><div class="w"><div class="sec-tete"><div><h2>{titre_suite}</h2></div></div><div class="grille rail-m n{len(memes)}">{"".join(bp_carte(x, lang) for x in memes)}</div></div></section>')
    barre = ""
    if b["status"] == "dispo":
        barre = (f'<div class="cmx cmx-fen"><div class="barre-achat" role="region" aria-label="{T["buy_a"]}"><div class="cmx-num"><b>{bp_fh(b["prix"])}</b><s>{bp_fh(bp_norm(b))}</s></div>'
                 f'{bp_btn(b, lang)}<button type="button" class="mini-pan" data-panier>{BPI["panier"]}<span class="cmx-n" data-n>0</span></button></div></div>')
    return bp_page(lang, bp_fiche(b, lang), titre, desc, _bp_alts(lambda l: bp_fiche(b, l)), corps, extra=extra, page=r if r in BP_RUB_SLUG else ("virtuels" if r == "virtuels" else "universel"), barre=barre, video=histo)

# ---------- formation professionnelle ----------
def bp_formation(lang):
    T, S, R = BPT[lang], SHOP_T[lang], BP_RUB_T[lang]
    tg = f'{VIP_TG}?text={urllib.parse.quote(S["f_msg"])}'
    btn = lambda i: f'<a class="b b-or" href="{tg}" target="_blank" rel="nofollow noopener"{" id=" + chr(34) + i + chr(34) if i else ""}>{BPI["envoi"]}{S["f_btn"]}</a>'
    prix = (f'<div class="prix cmx-num" style="margin-top:14px"><span class="px">{bp_fh(FORMATION_PRIX)}</span><s>{bp_fh(BP_F_ANCIEN)}</s><span class="rem"><bdi dir="ltr">−30 %</bdi></span>'
            f'<span class="usd">{S["f_year"]} · ≈ {FORMATION_USD} $</span></div>')
    cprix = (f'<img class="visu" src="formation-pro.webp" alt="" width="840" height="630" fetchpriority="high"><h2>{S["f_t"]}</h2>{prix}'
             f'<ul><li>{BPI["horloge"]}<span>{S["f_pts"][1]}</span></li><li>{BPI["ok"]}<span>{S["f_pts"][2]}</span></li></ul>{btn("cta2")}<p class="petit">{S["f_note"]}</p>')
    q = "".join(f'<div><b class="ico">{ic}</b><h3>{h}</h3><p>{p}.</p></div>' for ic, h, p in zip((BPI["pdf"], BPI["horloge"], BPI["ok"], BPI["bouclier"]), T["pro_q"], S["f_pts"]))
    corps = (f'<section class="fhero"><div class="w">{bp_fil(lang, (R["pro"][0], ""))}<div class="grid"><div><h1>{T["pro_h1"]}</h1><p class="chapo">{T["pro_chapo"]}</p>'
             f'<div class="f-actions">{btn("cta1")}<a class="b b-ligne" href="#annee">{T["pro_more"]}</a></div></div><div class="carte-prix" id="cprix">{cprix}</div></div></div></section>'
             f'<section class="sec" id="annee"><div class="w"><div class="sec-tete"><div><h2>{T["pro_inc"]}</h2></div></div><div class="annee">{q}</div></div></section>'
             f'<section class="sec" style="padding-top:10px"><div class="w"><div class="sec-tete"><div><h2>{T["pro_books"]}</h2><p>{T["pro_books_p"]}</p></div></div>'
             f'<div class="grille n4">{"".join(bp_carte(b, lang) for b in bp_livres_rub("formations"))}</div></div></section>')
    barre = (f'<div class="cmx cmx-fen"><div class="barre-achat barre-pro" role="region" aria-label="{T["pro_sign"]}"><div class="cmx-num"><b>{bp_fh(FORMATION_PRIX)}</b><span class="pa">{S["f_year"]}</span></div>'
             f'<a class="ajout" href="{tg}" target="_blank" rel="nofollow noopener">{BPI["envoi"]}{S["f_btn"]}</a><button type="button" class="mini-pan" data-panier>{BPI["panier"]}<span class="cmx-n" data-n>0</span></button></div></div>')
    titres = {"fr": "Formation professionnelle avec suivi (1 an) | Cousin Marc", "en": "Professional training with coaching (1 year) | Cousin Marc",
              "es": "Formación profesional con seguimiento (1 año) | Cousin Marc", "ar": "تدريب احترافي مع متابعة (سنة) | Cousin Marc"}
    desc = _E(f'{S["f_sub"]} {", ".join(S["f_pts"])}. {bp_fc(FORMATION_PRIX)} {S["f_year"]}. {S["f_note"]}')
    return bp_page(lang, BP_PRO_SLUG[lang], titres[lang], desc, _bp_alts(lambda l: BP_PRO_SLUG[l]), corps, page="pro", barre=barre)

# ---------- écriture ----------
_BP_PAGES = []
def _bp_ecrire(fn, contenu):
    p = os.path.join(OUT, fn)
    if fn not in tuple(SHOP_SLUG.values()) + (LIVRE_SLUG,) and os.path.exists(p) and 'id="cmb-data"' not in open(p, encoding="utf-8").read():
        raise SystemExit(f"boutique : {fn} existe déjà et n'est pas une page de la boutique (rien écrasé)")
    open(p, "w", encoding="utf-8").write(contenu); written.append(fn); _BP_PAGES.append(fn)

for _lg in BP_LANGS:
    _bp_ecrire(SHOP_SLUG[_lg], bp_accueil(_lg))
    for _r in BP_RUB_SLUG:
        _bp_ecrire(BP_RUB_SLUG[_r][_lg], bp_rubrique(_r, _lg))
    _bp_ecrire(BP_PRO_SLUG[_lg], bp_formation(_lg))
    for _b in LIVRES:
        _bp_ecrire(bp_fiche(_b, _lg), bp_fiche_page(_b, _lg))
assert len(set(_BP_PAGES)) == len(_BP_PAGES), "boutique : deux pages ont la même adresse"
NEW_PAGES.extend(p for p in _BP_PAGES if p not in tuple(SHOP_SLUG.values()) + (LIVRE_SLUG,))
print(f"  boutique Premium : {len(_BP_PAGES)} page(s) (4 accueils, {len(BP_RUB_SLUG) * 4} rubriques, 4 formations, {len(LIVRES) * 4} fiches)")
