# -*- coding: utf-8 -*-
"""Page « Matchs etudies sans pari conseille » (4 langues).

Les chiffres viennent de site-src/analyses.json, ecrit par l'atelier « Analyse quotidienne » (analyse/production.py).
Rien n'est calcule ni invente ici : la page met en forme, dans chaque langue, les chiffres deja releves.
Fichier absent ou illisible : pas de page et pas de lien (le site se construit quand meme).
"""
import os, json, html, datetime

SLUG = {"fr": "analyses-sans-pari.html", "en": "match-analyses.html", "es": "analisis-sin-apuesta.html", "ar": "match-analyses-ar.html"}
PRONOS = {"fr": "pronostics.html", "en": "predictions.html", "es": "pronosticos.html", "ar": "pronostics-ar.html"}
SPORTS = ("foot", "basket", "hockey")


def charger(dossier):
    try:
        with open(os.path.join(dossier, "analyses.json"), encoding="utf-8") as h: d = json.load(h)
        if isinstance(d.get("analyses"), list) and len(d.get("journee") or []) == 2: return d
    except (OSError, ValueError, AttributeError):
        pass
    return None


T = {
 "fr": {
  "title": "Matchs étudiés sans pari conseillé : analyses automatiques du jour | Cousin Marc",
  "desc": "Football, basket et hockey : les matchs du jour étudiés par l'analyse automatique de Cousin Marc quand aucun pari n'atteint le seuil. Statistiques, cotes relevées et raison.",
  "eyebrow": "Analyses automatiques", "h1": 'Matchs étudiés, <span class="hl">sans pari conseillé</span>',
  "sub": "Chaque jour, l'analyse automatique étudie le football, le basket et le hockey. Quand aucun pari n'atteint le seuil, le match est présenté ici avec ses chiffres, sans conseil de pari.",
  "back": "Retour aux pronostics", "link": "Matchs étudiés sans pari conseillé",
  "k1": "matchs étudiés sans pari conseillé", "k2": "paris conseillés ce jour", "k3": "matchs trouvés dans les sources", "k4": "dernière mise à jour (heure de Douala)",
  "day": "Journée du {a} à 6 h au {b} à 6 h, heure de Douala.",
  "stale": "Ces analyses datent d'une journée passée : la mise à jour automatique n'a pas eu lieu depuis. Ne t'en sers pas pour un match d'aujourd'hui.",
  "how_h": "Comment lire cette page",
  "how": ["Ces analyses sont calculées automatiquement à partir des résultats de la saison. Elles sont distinctes du coupon Côte de 2, que Cousin Marc choisit lui-même.",
          "« Pas de pari conseillé » veut dire qu'aucun pari n'atteint le seuil de probabilité fixé. Ce n'est pas un conseil de parier dans l'autre sens.",
          "Aucune cote n'est inventée. Une cote n'apparaît que si la source la fournit ; sinon, la page l'indique."],
  "st_h": "Ce que les sources ont donné", "sp": {"foot": "Football", "basket": "Basket", "hockey": "Hockey sur glace"},
  "st": "{n} matchs trouvés", "st1": "1 match trouvé", "st0": "aucun match trouvé", "ppd": "{n} reportés ou annulés", "ppd1": "1 reporté ou annulé",
  "diag": {"selection": "Des paris conseillés ont été publiés.", "aucune_selection": "Aucune sélection : des matchs ont été étudiés, aucun pari n'atteint le seuil.",
           "aucune_rencontre": "Aucune rencontre : les sources ont répondu, il n'y a pas de match dans la journée.",
           "rien_a_etudier": "Aucune rencontre à étudier : matchs déjà commencés, reportés ou hors des compétitions suivies.",
           "panne": "Panne de source : aucune source n'a répondu. On ne sait pas s'il y a des matchs.",
           "panne_partielle": "Panne partielle : une source n'a pas répondu, le résultat est incertain."},
  "srcst": {"ok": "lue", "partiel": "lue en partie", "panne": "en panne"},
  "list_h": "Les matchs étudiés", "all": "Tous", "cnt0": "Aucun match pour ce sport.", "cnt1": "1 match", "cntn": "{n} matchs",
  "none": "Aucun match étudié sans pari pour l'instant. La page se remplit au prochain passage de l'analyse automatique.",
  "lead": "Meilleure piste écartée", "th": "Chiffres de la saison", "played": "Matchs joués", "rec": "Bilan",
  "gf": "Buts marqués par match", "ga": "Buts encaissés par match", "pf": "Points marqués par match", "pa": "Points encaissés par match",
  "venue": "Victoires à domicile / à l'extérieur", "of": "{a} sur {b}", "last5": "5 derniers matchs (du plus ancien au plus récent)",
  "o2": "10 derniers : matchs à 2 buts ou plus", "btts": "10 derniers : les deux équipes ont marqué", "blank": "10 derniers : matchs sans marquer",
  "w10": "10 derniers : victoires", "ot10": "10 derniers : allés en prolongation",
  "W": "V", "D": "N", "L": "D", "Wl": "victoire", "Dl": "nul", "Ll": "défaite",
  "mod_f": "Modèle : {a} buts attendus pour {e1}, {b} pour {e2}. Probabilités : {p1} % {e1}, {px} % nul, {p2} % {e2}.",
  "mod_b": "Modèle : score attendu {a}-{b}, total {t} points.",
  "mod_h": "Modèle : {a} buts attendus pour {e1}, {b} pour {e2}. Égalité après 60 minutes : {n} %.",
  "odds": "Cotes relevées ({m}, via ESPN)", "draw": "nul", "ou": "plus / moins de {l}",
  "noodds": "Cotes : la source n'en fournit pas pour ce match. Aucune cote n'est donnée ici.",
  "mk": "Paris comparés", "seen": "10 derniers matchs : {n} %",
  "why": "Pas de pari conseillé.",
  "r": {"sous_seuil": "Probabilité sous le seuil de {a} % exigé pour ce pari.", "cote_basse": "Cote trop basse pour avoir un intérêt (probabilité implicite {a} %).",
        "desaccord": "Le modèle ({a} %) et les cotes ({b} %) ne sont pas d'accord.", "ligues_diff": "Équipes de ligues différentes : leurs chiffres ne se comparent pas directement.",
        "ligues_diff_cotes": "Équipes de ligues différentes et cotes insuffisantes ({a} %).", "sans_valeur": "Cote sans valeur : les cotes annoncent {a} %, le modèle seulement {b} %.",
        "dix_derniers": "Les 10 derniers matchs ne confirment pas ({a} %).", "ecart_ligne": "Écart trop faible avec la ligne du marché.",
        "u35_sans_cote": "Pari à cote habituellement très basse, et la source ne donne pas de cote pour le vérifier.", "max_atteint": "Le maximum de {a} paris conseillés pour la journée est déjà atteint."},
  "src": "Source : {s}", "cross": "horaire recoupé avec 365scores", "gap": "écart de {n} min entre les deux sources", "asof": "Chiffres relevés le {d}.",
  "pk_h": "Paris conseillés ce jour par l'analyse automatique", "pk_none": "Aucun pari conseillé pour cette journée.", "pk_see": "Lire l'analyse",
  "lim_h": "Limites", "lim": ["Les blessures, les suspensions et les compositions ne sont pas prises en compte, sauf la liste des absents en NBA et en NHL.",
                              "Pour le basket et le hockey européens et pour le football africain, la source ne fournit aucune cote.",
                              "Les heures sont lues dans les sources le jour même. Un match peut encore être déplacé ou reporté.",
                              "Au football, les paris portent sur le temps réglementaire. Au hockey, la prolongation est comprise."],
  "mk_l": {"1": "Victoire de {h}{o}", "2": "Victoire de {a}{o}", "1X": "{h} ou match nul", "X2": "{a} ou match nul", "O15": "Plus de 1,5 but", "O25": "Plus de 2,5 buts", "U35": "Moins de 3,5 buts",
           "BTTS": "Les deux équipes marquent", "TOT+": "Plus de {l} {u}{o}", "TOT-": "Moins de {l} {u}{o}"}, "u": {"basket": "points", "x": "buts"}, "ot": " (prolongation incluse)"},
 "en": {
  "title": "Games studied with no bet advised: today's automatic analyses | Cousin Marc",
  "desc": "Football, basketball and ice hockey: today's games studied by Cousin Marc's automatic analysis when no bet reaches the threshold. Stats, recorded odds and the reason.",
  "eyebrow": "Automatic analyses", "h1": 'Games studied, <span class="hl">no bet advised</span>',
  "sub": "Every day the automatic analysis studies football, basketball and ice hockey. When no bet reaches the threshold, the game is shown here with its numbers and no betting advice.",
  "back": "Back to predictions", "link": "Games studied with no bet advised",
  "k1": "games studied with no bet advised", "k2": "bets advised today", "k3": "games found in the sources", "k4": "last update (Douala time)",
  "day": "Day from {a} at 6:00 to {b} at 6:00, Douala time.",
  "stale": "These analyses are from a past day: the automatic update has not run since. Do not use them for a game played today.",
  "how_h": "How to read this page",
  "how": ["These analyses are computed automatically from this season's results. They are separate from the Côte de 2 coupon, which Cousin Marc picks himself.",
          "\"No bet advised\" means no bet reaches the probability threshold. It is not advice to bet the other way.",
          "No odds are made up. Odds only appear when the source supplies them; otherwise the page says so."],
  "st_h": "What the sources returned", "sp": {"foot": "Football", "basket": "Basketball", "hockey": "Ice hockey"},
  "st": "{n} games found", "st1": "1 game found", "st0": "no game found", "ppd": "{n} postponed or cancelled", "ppd1": "1 postponed or cancelled",
  "diag": {"selection": "Advised bets were published.", "aucune_selection": "No selection: games were studied, no bet reaches the threshold.",
           "aucune_rencontre": "No game: the sources answered, there is no game in the day.",
           "rien_a_etudier": "No game to study: games already started, postponed or outside the competitions followed.",
           "panne": "Source outage: no source answered. We do not know whether there are games.",
           "panne_partielle": "Partial outage: one source did not answer, the result is uncertain."},
  "srcst": {"ok": "read", "partiel": "partly read", "panne": "down"},
  "list_h": "Games studied", "all": "All", "cnt0": "No game for this sport.", "cnt1": "1 game", "cntn": "{n} games",
  "none": "No game studied without a bet for now. The page fills up at the next run of the automatic analysis.",
  "lead": "Best lead, set aside", "th": "Season numbers", "played": "Games played", "rec": "Record",
  "gf": "Goals scored per game", "ga": "Goals conceded per game", "pf": "Points scored per game", "pa": "Points conceded per game",
  "venue": "Home wins / away wins", "of": "{a} of {b}", "last5": "Last 5 games (oldest to latest)",
  "o2": "Last 10: games with 2+ goals", "btts": "Last 10: both teams scored", "blank": "Last 10: games without scoring",
  "w10": "Last 10: wins", "ot10": "Last 10: went to overtime",
  "W": "W", "D": "D", "L": "L", "Wl": "win", "Dl": "draw", "Ll": "loss",
  "mod_f": "Model: {a} expected goals for {e1}, {b} for {e2}. Probabilities: {p1}% {e1}, {px}% draw, {p2}% {e2}.",
  "mod_b": "Model: expected score {a}-{b}, total {t} points.",
  "mod_h": "Model: {a} expected goals for {e1}, {b} for {e2}. Level after 60 minutes: {n}%.",
  "odds": "Recorded odds ({m}, via ESPN)", "draw": "draw", "ou": "over / under {l}",
  "noodds": "Odds: the source supplies none for this game. No odds are given here.",
  "mk": "Bets compared", "seen": "last 10 games: {n}%",
  "why": "No bet advised.",
  "r": {"sous_seuil": "Probability below the {a}% threshold required for this bet.", "cote_basse": "Odds too short to be worth it (implied probability {a}%).",
        "desaccord": "The model ({a}%) and the odds ({b}%) disagree.", "ligues_diff": "Teams from different leagues: their numbers cannot be compared directly.",
        "ligues_diff_cotes": "Teams from different leagues and odds not strong enough ({a}%).", "sans_valeur": "No value in the odds: they imply {a}%, the model only {b}%.",
        "dix_derniers": "The last 10 games do not back it up ({a}%).", "ecart_ligne": "Too close to the market line.",
        "u35_sans_cote": "A bet whose odds are usually very short, and the source gives no odds to check it.", "max_atteint": "The maximum of {a} advised bets for the day is already reached."},
  "src": "Source: {s}", "cross": "kick-off time cross-checked with 365scores", "gap": "{n} min gap between the two sources", "asof": "Numbers recorded on {d}.",
  "pk_h": "Bets advised today by the automatic analysis", "pk_none": "No bet advised for this day.", "pk_see": "Read the analysis",
  "lim_h": "Limits", "lim": ["Injuries, suspensions and line-ups are not taken into account, except the list of absentees in the NBA and the NHL.",
                             "For European basketball and ice hockey and for African football, the source supplies no odds.",
                             "Times are read from the sources on the day. A game can still be moved or postponed.",
                             "In football, bets cover regular time. In ice hockey, overtime is included."],
  "mk_l": {"1": "{h} to win{o}", "2": "{a} to win{o}", "1X": "{h} or draw", "X2": "{a} or draw", "O15": "Over 1.5 goals", "O25": "Over 2.5 goals", "U35": "Under 3.5 goals",
           "BTTS": "Both teams to score", "TOT+": "Over {l} {u}{o}", "TOT-": "Under {l} {u}{o}"}, "u": {"basket": "points", "x": "goals"}, "ot": " (incl. overtime)"},
 "es": {
  "title": "Partidos analizados sin apuesta recomendada: análisis automáticos del día | Cousin Marc",
  "desc": "Fútbol, baloncesto y hockey sobre hielo: los partidos del día estudiados por el análisis automático de Cousin Marc cuando ninguna apuesta alcanza el umbral. Estadísticas, cuotas registradas y motivo.",
  "eyebrow": "Análisis automáticos", "h1": 'Partidos analizados, <span class="hl">sin apuesta recomendada</span>',
  "sub": "Cada día, el análisis automático estudia el fútbol, el baloncesto y el hockey. Cuando ninguna apuesta alcanza el umbral, el partido aparece aquí con sus cifras, sin consejo de apuesta.",
  "back": "Volver a los pronósticos", "link": "Partidos analizados sin apuesta recomendada",
  "k1": "partidos analizados sin apuesta recomendada", "k2": "apuestas recomendadas hoy", "k3": "partidos encontrados en las fuentes", "k4": "última actualización (hora de Duala)",
  "day": "Jornada del {a} a las 6:00 al {b} a las 6:00, hora de Duala.",
  "stale": "Estos análisis son de una jornada pasada: la actualización automática no se ha ejecutado desde entonces. No los uses para un partido de hoy.",
  "how_h": "Cómo leer esta página",
  "how": ["Estos análisis se calculan automáticamente a partir de los resultados de la temporada. Son distintos del cupón Côte de 2, que Cousin Marc elige él mismo.",
          "«Sin apuesta recomendada» significa que ninguna apuesta alcanza el umbral de probabilidad fijado. No es un consejo para apostar en el sentido contrario.",
          "No se inventa ninguna cuota. Una cuota solo aparece si la fuente la proporciona; si no, la página lo indica."],
  "st_h": "Lo que dieron las fuentes", "sp": {"foot": "Fútbol", "basket": "Baloncesto", "hockey": "Hockey sobre hielo"},
  "st": "{n} partidos encontrados", "st1": "1 partido encontrado", "st0": "ningún partido encontrado", "ppd": "{n} aplazados o cancelados", "ppd1": "1 aplazado o cancelado",
  "diag": {"selection": "Se han publicado apuestas recomendadas.", "aucune_selection": "Sin selección: se estudiaron partidos, ninguna apuesta alcanza el umbral.",
           "aucune_rencontre": "Sin partidos: las fuentes respondieron, no hay partidos en la jornada.",
           "rien_a_etudier": "Sin partidos que estudiar: ya empezados, aplazados o fuera de las competiciones seguidas.",
           "panne": "Fallo de las fuentes: ninguna respondió. No se sabe si hay partidos.",
           "panne_partielle": "Fallo parcial: una fuente no respondió, el resultado es incierto."},
  "srcst": {"ok": "leída", "partiel": "leída en parte", "panne": "caída"},
  "list_h": "Partidos analizados", "all": "Todos", "cnt0": "Ningún partido para este deporte.", "cnt1": "1 partido", "cntn": "{n} partidos",
  "none": "Ningún partido analizado sin apuesta por ahora. La página se completa en la próxima pasada del análisis automático.",
  "lead": "Mejor pista, descartada", "th": "Cifras de la temporada", "played": "Partidos jugados", "rec": "Balance",
  "gf": "Goles marcados por partido", "ga": "Goles encajados por partido", "pf": "Puntos anotados por partido", "pa": "Puntos recibidos por partido",
  "venue": "Victorias en casa / fuera", "of": "{a} de {b}", "last5": "Últimos 5 partidos (del más antiguo al más reciente)",
  "o2": "Últimos 10: partidos con 2 goles o más", "btts": "Últimos 10: marcaron ambos equipos", "blank": "Últimos 10: partidos sin marcar",
  "w10": "Últimos 10: victorias", "ot10": "Últimos 10: con prórroga",
  "W": "G", "D": "E", "L": "P", "Wl": "victoria", "Dl": "empate", "Ll": "derrota",
  "mod_f": "Modelo: {a} goles esperados para {e1}, {b} para {e2}. Probabilidades: {p1} % {e1}, {px} % empate, {p2} % {e2}.",
  "mod_b": "Modelo: marcador esperado {a}-{b}, total {t} puntos.",
  "mod_h": "Modelo: {a} goles esperados para {e1}, {b} para {e2}. Empate tras 60 minutos: {n} %.",
  "odds": "Cuotas registradas ({m}, vía ESPN)", "draw": "empate", "ou": "más / menos de {l}",
  "noodds": "Cuotas: la fuente no proporciona ninguna para este partido. Aquí no se da ninguna cuota.",
  "mk": "Apuestas comparadas", "seen": "últimos 10 partidos: {n} %",
  "why": "Sin apuesta recomendada.",
  "r": {"sous_seuil": "Probabilidad por debajo del umbral del {a} % exigido para esta apuesta.", "cote_basse": "Cuota demasiado baja para tener interés (probabilidad implícita {a} %).",
        "desaccord": "El modelo ({a} %) y las cuotas ({b} %) no coinciden.", "ligues_diff": "Equipos de ligas distintas: sus cifras no se comparan directamente.",
        "ligues_diff_cotes": "Equipos de ligas distintas y cuotas insuficientes ({a} %).", "sans_valeur": "Cuota sin valor: las cuotas indican {a} %, el modelo solo {b} %.",
        "dix_derniers": "Los últimos 10 partidos no lo confirman ({a} %).", "ecart_ligne": "Margen demasiado pequeño respecto a la línea del mercado.",
        "u35_sans_cote": "Apuesta de cuota normalmente muy baja, y la fuente no da cuota para comprobarlo.", "max_atteint": "Ya se alcanzó el máximo de {a} apuestas recomendadas del día."},
  "src": "Fuente: {s}", "cross": "horario contrastado con 365scores", "gap": "diferencia de {n} min entre las dos fuentes", "asof": "Cifras registradas el {d}.",
  "pk_h": "Apuestas recomendadas hoy por el análisis automático", "pk_none": "Ninguna apuesta recomendada para esta jornada.", "pk_see": "Leer el análisis",
  "lim_h": "Límites", "lim": ["No se tienen en cuenta lesiones, sanciones ni alineaciones, salvo la lista de ausentes en la NBA y la NHL.",
                              "Para el baloncesto y el hockey europeos y para el fútbol africano, la fuente no proporciona cuotas.",
                              "Los horarios se leen en las fuentes el mismo día. Un partido aún puede moverse o aplazarse.",
                              "En fútbol, las apuestas cubren el tiempo reglamentario. En hockey, la prórroga está incluida."],
  "mk_l": {"1": "Gana {h}{o}", "2": "Gana {a}{o}", "1X": "{h} o empate", "X2": "{a} o empate", "O15": "Más de 1,5 goles", "O25": "Más de 2,5 goles", "U35": "Menos de 3,5 goles",
           "BTTS": "Ambos equipos marcan", "TOT+": "Más de {l} {u}{o}", "TOT-": "Menos de {l} {u}{o}"}, "u": {"basket": "puntos", "x": "goles"}, "ot": " (prórroga incluida)"},
 "ar": {
  "title": "مباريات مدروسة دون رهان موصى به: التحليلات الآلية لليوم | Cousin Marc",
  "desc": "كرة القدم وكرة السلة وهوكي الجليد: مباريات اليوم التي درسها التحليل الآلي لـ Cousin Marc حين لا يبلغ أي رهان الحد المطلوب. إحصاءات واحتمالات مسجلة والسبب.",
  "eyebrow": "تحليلات آلية", "h1": 'مباريات مدروسة <span class="hl">دون رهان موصى به</span>',
  "sub": "كل يوم يدرس التحليل الآلي كرة القدم وكرة السلة وهوكي الجليد. حين لا يبلغ أي رهان الحد المطلوب، تُعرض المباراة هنا بأرقامها ودون نصيحة رهان.",
  "back": "العودة إلى التوقعات", "link": "مباريات مدروسة دون رهان موصى به",
  "k1": "مباراة مدروسة دون رهان موصى به", "k2": "رهانات موصى بها اليوم", "k3": "مباراة وُجدت في المصادر", "k4": "آخر تحديث (بتوقيت دوالا)",
  "day": "يوم {a} من الساعة 6:00 إلى {b} الساعة 6:00 بتوقيت دوالا.",
  "stale": "هذه التحليلات تعود إلى يوم سابق: التحديث الآلي لم يعمل منذ ذلك الحين. لا تعتمد عليها لمباراة تُلعب اليوم.",
  "how_h": "كيف تقرأ هذه الصفحة",
  "how": ["تُحسب هذه التحليلات آلياً من نتائج الموسم. وهي مستقلة عن كوبون Côte de 2 الذي يختاره Cousin Marc بنفسه.",
          "«دون رهان موصى به» تعني أن لا رهان يبلغ حد الاحتمال المحدد. وليست نصيحة بالمراهنة في الاتجاه المعاكس.",
          "لا تُختلق أي احتمالات. لا تظهر الاحتمالات إلا إذا وفّرها المصدر، وإلا فالصفحة تذكر ذلك."],
  "st_h": "ما أعطته المصادر", "sp": {"foot": "كرة القدم", "basket": "كرة السلة", "hockey": "هوكي الجليد"},
  "st": "{n} مباراة وُجدت", "st1": "مباراة واحدة وُجدت", "st0": "لم توجد أي مباراة", "ppd": "{n} مؤجلة أو ملغاة", "ppd1": "واحدة مؤجلة أو ملغاة",
  "diag": {"selection": "نُشرت رهانات موصى بها.", "aucune_selection": "لا اختيار: دُرست مباريات ولم يبلغ أي رهان الحد المطلوب.",
           "aucune_rencontre": "لا مباريات: المصادر أجابت ولا توجد مباريات في هذا اليوم.",
           "rien_a_etudier": "لا مباريات للدراسة: بدأت أو تأجلت أو خارج البطولات المتابَعة.",
           "panne": "عطل في المصادر: لم يُجب أي مصدر. لا نعرف إن كانت هناك مباريات.",
           "panne_partielle": "عطل جزئي: أحد المصادر لم يُجب والنتيجة غير مؤكدة."},
  "srcst": {"ok": "قُرئ", "partiel": "قُرئ جزئياً", "panne": "معطّل"},
  "list_h": "المباريات المدروسة", "all": "الكل", "cnt0": "لا مباراة لهذه الرياضة.", "cnt1": "مباراة واحدة", "cntn": "{n} مباراة",
  "none": "لا توجد حالياً مباراة مدروسة دون رهان. تمتلئ الصفحة عند المرور القادم للتحليل الآلي.",
  "lead": "أفضل خيار، مستبعَد", "th": "أرقام الموسم", "played": "المباريات الملعوبة", "rec": "الحصيلة",
  "gf": "الأهداف المسجلة في المباراة", "ga": "الأهداف المستقبَلة في المباراة", "pf": "النقاط المسجلة في المباراة", "pa": "النقاط المستقبَلة في المباراة",
  "venue": "انتصارات على أرضه / خارج أرضه", "of": "{a} من {b}", "last5": "آخر 5 مباريات (من الأقدم إلى الأحدث)",
  "o2": "آخر 10: مباريات بهدفين أو أكثر", "btts": "آخر 10: سجّل الفريقان", "blank": "آخر 10: مباريات دون تسجيل",
  "w10": "آخر 10: انتصارات", "ot10": "آخر 10: وصلت إلى وقت إضافي",
  "W": "ف", "D": "ت", "L": "خ", "Wl": "فوز", "Dl": "تعادل", "Ll": "خسارة",
  "mod_f": "النموذج: {a} هدف متوقع لـ {e1} و{b} لـ {e2}. الاحتمالات: {p1}٪ {e1}، {px}٪ تعادل، {p2}٪ {e2}.",
  "mod_b": "النموذج: النتيجة المتوقعة {a}-{b}، المجموع {t} نقطة.",
  "mod_h": "النموذج: {a} هدف متوقع لـ {e1} و{b} لـ {e2}. التعادل بعد 60 دقيقة: {n}٪.",
  "odds": "احتمالات مسجلة ({m}، عبر ESPN)", "draw": "تعادل", "ou": "أكثر / أقل من {l}",
  "noodds": "الاحتمالات: المصدر لا يوفّر أي احتمالات لهذه المباراة. لا تُذكر هنا أي احتمالات.",
  "mk": "الرهانات المقارَنة", "seen": "آخر 10 مباريات: {n}٪",
  "why": "لا رهان موصى به.",
  "r": {"sous_seuil": "الاحتمال أقل من الحد المطلوب لهذا الرهان ({a}٪).", "cote_basse": "الاحتمالات منخفضة جداً ولا تستحق (الاحتمال الضمني {a}٪).",
        "desaccord": "النموذج ({a}٪) والاحتمالات المسجلة ({b}٪) غير متفقين.", "ligues_diff": "الفريقان من دوريين مختلفين: أرقامهما لا تُقارن مباشرة.",
        "ligues_diff_cotes": "الفريقان من دوريين مختلفين والاحتمالات غير كافية ({a}٪).", "sans_valeur": "لا قيمة في الاحتمالات: تشير إلى {a}٪ والنموذج {b}٪ فقط.",
        "dix_derniers": "آخر 10 مباريات لا تؤكد ذلك ({a}٪).", "ecart_ligne": "الفارق صغير جداً عن خط السوق.",
        "u35_sans_cote": "رهان احتمالاته منخفضة جداً عادةً، والمصدر لا يعطي احتمالات للتحقق منه.", "max_atteint": "تم بلوغ الحد الأقصى ({a}) من الرهانات الموصى بها لليوم."},
  "src": "المصدر: {s}", "cross": "الموعد مُطابَق مع 365scores", "gap": "فارق {n} دقيقة بين المصدرين", "asof": "أرقام مسجلة في {d}.",
  "pk_h": "الرهانات الموصى بها اليوم من التحليل الآلي", "pk_none": "لا رهان موصى به لهذا اليوم.", "pk_see": "اقرأ التحليل",
  "lim_h": "الحدود", "lim": ["لا تُؤخذ الإصابات والإيقافات والتشكيلات في الحسبان، ما عدا قائمة الغائبين في NBA و NHL.",
                             "في كرة السلة والهوكي الأوروبيين وفي كرة القدم الأفريقية، المصدر لا يوفّر أي احتمالات.",
                             "تُقرأ المواعيد من المصادر في اليوم نفسه. قد تُنقل المباراة أو تُؤجَّل.",
                             "في كرة القدم تخص الرهانات الوقت الأصلي. في الهوكي يُحتسب الوقت الإضافي."],
  "mk_l": {"1": "فوز {h}{o}", "2": "فوز {a}{o}", "1X": "{h} أو تعادل", "X2": "{a} أو تعادل", "O15": "أكثر من 1.5 هدف", "O25": "أكثر من 2.5 هدف", "U35": "أقل من 3.5 هدف",
           "BTTS": "كلا الفريقين يسجل", "TOT+": "أكثر من {l} {u}{o}", "TOT-": "أقل من {l} {u}{o}"}, "u": {"basket": "نقطة", "x": "هدف"}, "ot": " (شاملاً الوقت الإضافي)"},
}

CSS = """<style>
.an-lk{margin:2px 0 10px;font-size:14px}
.an-lk a{display:inline-flex;align-items:center;min-height:44px;color:#8A5F0B!important;font-weight:700}
.an-lk a:focus-visible,.an-f button:focus-visible,.an-c summary:focus-visible,.an-pk a:focus-visible{outline:3px solid #F2B544;outline-offset:2px;border-radius:8px}
.an-day{font-size:14.5px;color:#4A5B70;margin:10px 0 0}
.an-old{background:#FDECEC;border-inline-start:4px solid #B4232A;border-radius:10px;padding:10px 12px;margin:12px 0 0;font-weight:700;color:#7A1419}
.an-st,.an-pk{list-style:none;padding:0;margin:8px 0 0;display:grid;gap:8px}
.an-st li{background:#F7F9FC;border:1px solid #E6ECF5;border-radius:12px;padding:10px 12px;font-size:14.5px;line-height:1.45;color:#14243A}
.an-st small{display:block;color:#4A5B70;font-size:13px;margin-top:2px}
.an-f{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 6px}
.an-f button{min-height:44px;padding:8px 16px;border-radius:999px;border:1px solid #C9D3E0;background:#fff;color:#14243A;font:inherit;font-weight:700;font-size:14.5px;cursor:pointer}
.an-f[hidden],.an-n[hidden]{display:none}
.an-f button.on{background:#14243A;color:#fff;border-color:#14243A}
.an-n{font-size:14px;color:#4A5B70;margin:0 0 10px}
.an-c{border:1px solid #D9E0EA;border-radius:16px;background:#fff;margin:0 0 10px;overflow:hidden}
.an-c summary{list-style:none;cursor:pointer;padding:12px 14px;padding-inline-end:44px;display:grid;gap:4px}
.an-c summary::-webkit-details-marker{display:none}
.an-c[open] summary{border-bottom:1px solid #E6ECF5;background:#F7F9FC}
.an-m{font-size:13px;color:#4A5B70}
.an-t{font-size:16.5px;font-weight:800;color:#14243A;line-height:1.3;display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px}
.an-e{display:inline-flex;align-items:center;gap:6px;min-width:0}
.an-lg{width:24px;height:24px;object-fit:contain;flex:none}
.an-vs{color:#4A5B70;font-weight:400}
.an-b{font-size:14px;color:#14243A}
.an-b b{color:#8A5F0B}
.an-d{padding:12px 14px 14px;font-size:14.5px;line-height:1.5;color:#14243A}
.an-tb{width:100%;table-layout:fixed;border-collapse:collapse;margin:0 0 10px;font-variant-numeric:tabular-nums;border:0}
.an-tb th,.an-tb td{padding:7px 6px;border:0;border-bottom:1px solid #E6ECF5;text-align:start;vertical-align:top;font-size:13.5px;line-height:1.35;text-transform:none!important;letter-spacing:0!important;background:transparent!important;font-weight:600!important;color:#14243A;overflow-wrap:anywhere;white-space:normal}
.an-tb thead th{font-weight:800!important}
.an-tb thead th:first-child,.an-tb tbody th{width:42%;font-weight:400!important;color:#4A5B70}
.an-fo{display:inline-flex;flex-wrap:wrap;gap:2px;direction:ltr}
.an-fo i{font-style:normal;display:inline-flex;align-items:center;justify-content:center;width:15px;height:20px;border-radius:5px;font-size:11px;font-weight:800;color:#fff}
.an-fo .w{background:#1E7F4F}.an-fo .n{background:#5B6B7F}.an-fo .l{background:#B4232A}
.an-p{margin:0 0 8px}
.an-why{background:#FFF7E6;border-inline-start:4px solid #F2B544;border-radius:10px;padding:10px 12px;margin:10px 0}
.an-src{font-size:13px;color:#4A5B70;margin:8px 0 0}
.an-pk a{display:block;text-decoration:none!important;color:#14243A!important;background:#fff;border:1px solid #D9E0EA;border-radius:12px;padding:10px 12px;min-height:44px}
.an-pk small{display:block;color:#4A5B70;font-size:13px}
.an-pk b{color:#14243A}
.an-pk a>span{display:block;margin-top:3px;color:#8A5F0B;font-weight:700;font-size:13.5px}
.an-pk .an-t{font-size:16px;margin:2px 0}
.an-empty{background:#F7F9FC;border-radius:16px;padding:18px;color:#14243A}
</style>"""

LINK_CSS = '<style>.an-lk{margin:2px 0 10px;font-size:14px}.an-lk a{display:inline-flex;align-items:center;min-height:44px;color:#8A5F0B!important;font-weight:700}.an-lk a:focus-visible{outline:3px solid #F2B544;outline-offset:2px;border-radius:8px}</style>'


def lien(ana, lang):
    """Lien discret vers la page, pose sur la page des pronostics. Vide si la page n'existe pas."""
    if not ana: return ""
    n = len(ana["analyses"])
    arrow = "←" if lang == "ar" else "→"
    return f'{LINK_CSS}<p class="an-lk"><a href="{SLUG[lang]}">{html.escape(T[lang]["link"])} ({n})&nbsp;<span aria-hidden="true">{arrow}</span></a></p>'


def _num(x, lang, n=2):
    s = f"{x:.{n}f}"
    return s.replace(".", ",") if lang in ("fr", "es") else s


def _odd(x, lang): return _num(float(x), lang, 2)


def marche(code, a, lang):
    L = T[lang]; sp = a["sp"]
    l = a.get("ligne")
    ls = "" if l is None else (f"{l:g}".replace(".", ",") if lang in ("fr", "es") else f"{l:g}")
    return L["mk_l"][code].format(h=a["e1"], a=a["e2"], l=ls, u=L["u"].get(sp, L["u"]["x"]), o=L["ot"] if sp == "hockey" else "")


def _dt(s): return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M")


def _duo(n1, n2, g1, g2):
    """Les deux equipes, chacune avec son logo quand il existe (jamais de logo de remplacement)."""
    es = html.escape
    def e(n, g): return '<span class="an-e">' + (f'<img class="an-lg" src="{es(g)}" alt="" width="24" height="24" loading="lazy" decoding="async">' if g else "") + f'{es(n)}</span>'
    return f'{e(n1, g1)}<span class="an-vs">–</span>{e(n2, g2)}'


def _carte(a, lang, lt_card, logo=None):
    L = T[lang]; es = html.escape; sp = a["sp"]; q1, q2 = a["eq"]
    lg = [(logo(sp, g) if (logo and g) else "") for g in (list(a.get("lg") or []) + [None, None])[:2]]
    pct = lambda n: f"{n} %" if lang in ("fr", "es") else f"{n}٪" if lang == "ar" else f"{n}%"
    top = a["marches"][0] if a.get("marches") else None
    lead = f'<span class="an-b">{es(L["lead"])} : <b>{es(marche(top["code"], a, lang))}</b> ({pct(top["p"])})</span>' if top else ""
    def forme(q):
        k = {"V": ("w", "W"), "N": ("n", "D"), "D": ("l", "L")}
        return '<span class="an-fo">' + "".join(f'<i class="{k[c][0]}" title="{es(L[k[c][1] + "l"])}">{es(L[k[c][1]])}</i>' for c in q.get("forme", "") if c in k) + "</span>"
    def rec(q):
        if sp == "foot": return f'{L["W"]} {q["v"]} · {L["D"]} {q.get("nul", 0)} · {L["L"]} {q["d"]}'
        return f'{L["W"]} {q["v"]} · {L["L"]} {q["d"]}'
    of = lambda x, y: L["of"].format(a=x, b=y)
    rows = [(L["played"], str(q1["n"]), str(q2["n"])), (L["rec"], rec(q1), rec(q2)),
            (L["pf" if sp == "basket" else "gf"], _num(q1["p"], lang, 1 if sp == "basket" else 2), _num(q2["p"], lang, 1 if sp == "basket" else 2)),
            (L["pa" if sp == "basket" else "ga"], _num(q1["c"], lang, 1 if sp == "basket" else 2), _num(q2["c"], lang, 1 if sp == "basket" else 2)),
            (L["venue"], of(*q1["lieu"]), of(*q2["lieu"])), (L["last5"], forme(q1), forme(q2))]
    if sp == "foot":
        rows += [(L["o2"], of(q1["o2"], q1["n10"]), of(q2["o2"], q2["n10"])), (L["btts"], of(q1["btts"], q1["n10"]), of(q2["btts"], q2["n10"])), (L["blank"], of(q1["muet"], q1["n10"]), of(q2["muet"], q2["n10"]))]
    else:
        rows += [(L["w10"], of(q1["v10"], q1["n10"]), of(q2["v10"], q2["n10"]))]
        if sp == "hockey": rows += [(L["ot10"], of(q1.get("prol10", 0), q1["n10"]), of(q2.get("prol10", 0), q2["n10"]))]
    tb = "".join(f'<tr><th scope="row">{es(r[0])}</th><td>{r[1] if r[1].startswith("<span") else es(r[1])}</td><td>{r[2] if r[2].startswith("<span") else es(r[2])}</td></tr>' for r in rows)
    m = a["mod"]
    if sp == "foot": mod = L["mod_f"].format(a=_num(m["a"], lang), b=_num(m["b"], lang), e1=a["e1"], e2=a["e2"], p1=m["p1"], px=m["px"], p2=m["p2"])
    elif sp == "basket": mod = L["mod_b"].format(a=m["a"], b=m["b"], t=m["total"])
    else: mod = L["mod_h"].format(a=_num(m["a"], lang), b=_num(m["b"], lang), e1=a["e1"], e2=a["e2"], n=m["nul60"])
    c = a.get("cotes")
    if c:
        bouts = [f'{a["e1"]} {_odd(c["c1"], lang)}' if c.get("c1") else "", f'{L["draw"]} {_odd(c["cx"], lang)}' if c.get("cx") else "", f'{a["e2"]} {_odd(c["c2"], lang)}' if c.get("c2") else ""]
        if c.get("ligne") and c.get("plus") and c.get("moins"):
            lig = f'{c["ligne"]:g}'.replace(".", ",") if lang in ("fr", "es") else f'{c["ligne"]:g}'
            bouts.append(f'{L["ou"].format(l=lig)} : {_odd(c["plus"], lang)} / {_odd(c["moins"], lang)}')
        odds = f'{L["odds"].format(m=c.get("maison", "DraftKings"))} : ' + " · ".join(b for b in bouts if b) + "."
    else: odds = L["noodds"]
    mk = " ; ".join(f'{marche(x["code"], a, lang)} {pct(x["p"])}' + (f' ({L["seen"].format(n=x["constat"])})' if x.get("constat") is not None else "") for x in a.get("marches", []))
    r = a.get("raison") or {}
    why = L["r"].get(r.get("k"), "").format(a=r.get("a", ""), b=r.get("b", ""))
    src = L["src"].format(s="ESPN" if a["src"] == "espn" else "365scores")
    if a.get("recoupe"): src += ", " + (L["gap"].format(n=abs(a["ecart_min"])) if abs(a.get("ecart_min", 0)) >= 10 else L["cross"])
    d = _dt(a["dh"]); maj = _dt(a["maj"])
    return (f'<details class="an-c" data-s="{sp}"><summary><span class="an-m">{es(L["sp"][sp])} · {es(a["comp"])} · {lt_card(d, lang)}</span>'
            f'<span class="an-t" dir="ltr">{_duo(a["e1"], a["e2"], lg[0], lg[1])}</span>{lead}</summary>'
            f'<div class="an-d"><div><table class="an-tb"><thead><tr><th scope="col">{es(L["th"])}</th><th scope="col" dir="ltr">{es(a["e1"])}</th><th scope="col" dir="ltr">{es(a["e2"])}</th></tr></thead><tbody>{tb}</tbody></table></div>'
            f'<p class="an-p">{es(mod)}</p><p class="an-p">{es(odds)}</p><p class="an-p">{es(L["mk"])} : {es(mk)}.</p>'
            f'<p class="an-why"><b>{es(L["why"])}</b> {es(why)}</p>'
            f'<p class="an-src">{es(src)}. {es(L["asof"].format(d=f"{maj:%d/%m} {maj:%H:%M}"))}</p></div></details>')


def page(ana, lang, C):
    """C : head, nav, foot, lt_card, matchs (liste du site), pick (fonction libelle), base, css (styles communs), now (heure de Douala)."""
    L = T[lang]; es = html.escape
    A = ana["analyses"]; j0, j1 = _dt(ana["journee"][0]), _dt(ana["journee"][1])
    maj = _dt(ana.get("maj") or ana["journee"][0])
    tot = sum((ana["sports"].get(s) or {}).get("trouves", 0) for s in SPORTS)
    num = lambda n: f"{n:,}".replace(",", "\u202f" if lang == "fr" else "\u00a0" if lang == "es" else ",")
    summ = "".join(f'<li class="cv-k"><b>{v}</b><span>{es(L[k])}</span></li>' for k, v in
                   (("k1", num(len(A))), ("k2", num(len(ana.get("paris") or []))), ("k3", num(tot)), ("k4", f"{maj:%d/%m} {maj:%H:%M}")))
    old = f'<p class="an-old" role="status">{es(L["stale"])}</p>' if C["now"] > j1 + datetime.timedelta(hours=12) else ""
    st = ""
    for s in SPORTS:
        d = ana["sports"].get(s)
        if not d: continue
        n = d.get("trouves", 0); txt = L["st0"] if not n else L["st1"] if n == 1 else L["st"].format(n=num(n))
        p = d.get("reportes", 0)
        if p: txt += ", " + (L["ppd1"] if p == 1 else L["ppd"].format(n=p))
        srcs = " · ".join(f'{"ESPN" if k == "espn" else "365scores"} : {L["srcst"].get(v, v)}' for k, v in sorted((d.get("sources") or {}).items()) if v)
        st += f'<li><b>{es(L["sp"][s])}</b> : {es(txt)}. {es(L["diag"].get(d.get("diag"), ""))}<small>{es(srcs)}</small></li>'
    cnt = {s: sum(1 for a in A if a["sp"] == s) for s in SPORTS}
    filt = (f'<div class="an-f" role="group" aria-label="{es(L["list_h"])}" hidden><button type="button" class="on" data-sp="all" aria-pressed="true">{es(L["all"])} ({len(A)})</button>'
            + "".join(f'<button type="button" data-sp="{s}" aria-pressed="false">{es(L["sp"][s])} ({cnt[s]})</button>' for s in SPORTS if cnt[s]) + "</div>")
    cards = "".join(_carte(a, lang, C["lt_card"], C.get("logo")) for a in A) or f'<p class="an-empty">{es(L["none"])}</p>'
    # paris conseilles du jour : lien vers la fiche du site quand elle existe
    idx = {(m["equipe1"], m["equipe2"], f'{m["dt"]:%Y-%m-%d}'): m for m in C["matchs"]}
    pk = ""
    for p in ana.get("paris") or []:
        m = idx.get((p["e1"], p["e2"], p["dh"][:10]))
        if not m: continue
        href = (m["slug"] if lang == "fr" else m.get("slug_" + lang) or m.get("slug_en") or m["slug"]) + ".html"
        if not os.path.exists(os.path.join(C["out"], href)): href = m["slug"] + ".html"
        pk += (f'<li><a href="{href}"><small>{es(L["sp"].get(p["sp"], ""))} · {es(p["comp"])} · {C["lt_card"](m["dt"], lang)}</small>'
               f'<b class="an-t" dir="ltr">{_duo(m["equipe1"], m["equipe2"], (m.get("espn") or {}).get("g1"), (m.get("espn") or {}).get("g2"))}</b>{es(C["pick"](m, lang))} <span>{es(L["pk_see"])}&nbsp;{"←" if lang == "ar" else "→"}</span></a></li>')
    pk = f'<ul class="an-pk">{pk}</ul>' if pk else f'<p class="cv-p">{es(L["pk_none"])}</p>'
    day = L["day"].format(a=f"{j0:%d/%m}", b=f"{j1:%d/%m}")
    arrow = "→" if lang == "ar" else "←"
    return C["head"](L["title"], L["desc"], f'{C["base"]}/{SLUG[lang]}', extra=C["css"] + CSS, nav=C["nav"], lang=lang, show_youtube=False,
                     alternates=tuple(f'{C["base"]}/{SLUG[k]}' for k in ("fr", "en", "es", "ar"))) + f"""
<header class="hero"><div class="wrap">
<p class="eyebrow">{es(L["eyebrow"])}</p>
<h1>{L["h1"]}</h1>
<p>{es(L["sub"])}</p>
</div></header>
<main class="wrap">
<a class="cv-back" href="{PRONOS[lang]}"><span aria-hidden="true">{arrow}</span>&nbsp;{es(L["back"])}</a>
<ul class="cv-sum">{summ}</ul>
<p class="an-day">{es(day)}</p>{old}
<section class="cv-sec"><h2>{es(L["how_h"])}</h2>{"".join(f'<p class="cv-p">{es(x)}</p>' for x in L["how"])}</section>
<section class="cv-sec"><h2>{es(L["pk_h"])}</h2>{pk}</section>
<section class="cv-sec" id="an"><h2>{es(L["list_h"])}</h2>
{filt}
<p class="an-n" aria-live="polite"{"" if A else " hidden"} data-0="{es(L["cnt0"])}" data-1="{es(L["cnt1"])}" data-n="{es(L["cntn"])}">{es(L["cnt1"] if len(A) == 1 else L["cntn"].format(n=len(A)))}</p>
{cards}</section>
<section class="cv-sec"><h2>{es(L["st_h"])}</h2><ul class="an-st">{st}</ul></section>
<section class="cv-sec"><h2>{es(L["lim_h"])}</h2><ul class="cv-lim">{"".join(f"<li>{es(x)}</li>" for x in L["lim"])}</ul></section>
</main>
{C["foot"]}
<script>(function(){{var R=document.getElementById("an");if(!R)return;var F=R.querySelector(".an-f"),N=R.querySelector(".an-n"),C=[].slice.call(R.querySelectorAll(".an-c"));if(!F||!C.length)return;
F.hidden=false;F.addEventListener("click",function(e){{var b=e.target.closest&&e.target.closest("[data-sp]");if(!b)return;var s=b.getAttribute("data-sp"),n=0;
C.forEach(function(c){{var ok=s==="all"||c.getAttribute("data-s")===s;c.hidden=!ok;if(ok)n++;}});
[].forEach.call(F.querySelectorAll("[data-sp]"),function(x){{var on=x===b;x.classList.toggle("on",on);x.setAttribute("aria-pressed",on?"true":"false");}});
N.textContent=!n?N.getAttribute("data-0"):n===1?N.getAttribute("data-1"):N.getAttribute("data-n").replace("{{n}}",n);}});}})();</script>"""
