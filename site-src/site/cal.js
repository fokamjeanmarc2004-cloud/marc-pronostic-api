/* Cousin Marc - cal.js (22/12/2026) : calendrier interactif (recherche, vues jour / semaine / mois, filtres sport / pays / competition / statut).
   Donnees : cal-data.json (jours proches, charge tout de suite) + cal/AAAA-MM.json (un fichier par mois, charge seulement quand la periode est affichee)
   + cal/idx.json (equipes -> mois ou elles jouent, pour chercher sur tout l'horizon sans tout telecharger). Ecrits a chaque construction du site.
   Score en direct seulement pour les matchs dont la source le permet (ESPN, via /api/live) ; les autres sont annonces « mise a jour de nuit ». */
(function(){
"use strict";
var D=document,R=D.getElementById("cx");if(!R)return;
var LG=(D.documentElement.getAttribute("lang")||"fr").slice(0,2);
var TT={
fr:{tabt:"Voir le classement",cj:"J",cdf:"+/-",cpt:"Pts",ceq:"Équipe",cmp:"Comparer les deux équipes",tab:"Classement",rk:"Rang",pts:"Points",gp:"Matchs joués",rec:"V - N - D",recw:"V - D",gf:"Buts marqués",ga:"Buts encaissés",gd:"Différence",form:"Résultats connus depuis le {d}",home:"À domicile",away:"À l'extérieur",h2h:"Confrontations connues",noh2h:"Aucune confrontation dans les données du site depuis le {d}.",nof:"aucun résultat connu",notab:"Pas de classement disponible pour cette compétition.", cmpsrc:"Source : classement et résultats du calendrier du site (ESPN, LiveScore, 365scores), mis à jour chaque nuit. Le site ne conserve que les résultats récents : la forme et les confrontations affichées partent du {d}.",cmperr:"Comparaison indisponible pour l'instant.",fw:"V",fd:"N",fl:"D",today:"Aujourd'hui",tom:"Demain",yes:"Hier",all:"Tous les jours",days:["lun.","mar.","mer.","jeu.","ven.","sam.","dim."],sp:{all:"Tous les sports",foot:"Football",basket:"Basket",hockey:"Hockey",baseball:"Baseball",nfl:"Foot US"},
 st:{all:"Tous",up:"À venir",live:"En cours",end:"Terminés",tbc:"Horaire à confirmer",off:"Reportés / annulés"},comp:"Toutes les compétitions",fav:"Mes favoris",q:"Rechercher une équipe, un match, une compétition",ph:"Ex. : Cameroun, PSG, Lakers, Premier League",reset:"Effacer",
 none:"Aucun match ne correspond à ces filtres.",raz:"Réinitialiser les filtres",n1:"1 match",nn:"{n} matchs",more:"Afficher {n} matchs de plus",ft:"Terminé",ko:"Commencé",wait:"Résultat après la mise à jour de nuit",tbc:"heure à fixer",
 x:{ppd:"Reporté",can:"Annulé",ab:"Arrêté",sus:"Suspendu"},pick:"Prono",ana:"analyse complète",won:"gagné",live:"Direct",night:"Mise à jour de nuit",teams:"Équipes",comps:"Compétitions",page:"fiche",
 fresh:"Calendrier mis à jour le {d} (une fois par nuit).",leg:"● Direct = pendant le match, le site relit le score chez ESPN chaque minute et l'affiche dès qu'ESPN le publie (parfois avec retard sur les petits championnats). ☾ = résultat ajouté à la mise à jour de nuit.",err:"Le calendrier n'a pas pu être chargé. Vérifie ta connexion puis recharge la page.",
 view:"Affichage",vd:"Jour",vw:"Semaine",vm:"Mois",prev:"Période précédente",next:"Période suivante",goto:"Aller au",wk:"Semaine du {a} au {b}",ctry:"Tous les pays",zg:"Zones",cg:"Pays",intl:"Compétitions internationales",zn:{af:"Afrique",eu:"Europe",am:"Amériques",as:"Asie et Océanie",ww:"Monde"},rg:{"gb-eng":"Angleterre","gb-sct":"Écosse"},
 prov:"Horaire à confirmer",ann:"Annoncé par {s}",annd:"Date annoncée par {s}",src0:"la source",loading:"Chargement de la période…",lerr:"Une partie du calendrier n'a pas pu être chargée : les matchs affichés peuvent être incomplets.",retry:"Réessayer",nopub:"Aucun match annoncé après le {d} : les organisateurs n'ont pas encore publié la suite du calendrier.",nopubc:"{c} : dernier match annoncé le {d}. La suite n'est pas encore publiée par l'organisateur.",noc:"Aucun match annoncé pour l'instant dans cette compétition.",seeall:"Voir tous ses matchs annoncés",
 ci:"Source : {s} · {n} à venir · dernier match annoncé le {d}",ci0:"Source : {s} · aucun match à venir annoncé pour l'instant",ciw:" · {n} résultat(s) pas encore reçu(s) de la source",stale:"Attention : la dernière mise à jour date de plus de {n} heures. Les horaires affichés sont les derniers connus.",hor:"Matchs annoncés jusqu'au {d}.",legp:"« Annoncé par… » = date et heure publiées par la source citée ; les organisateurs peuvent encore les déplacer, surtout pour les matchs lointains. « Horaire à confirmer » = date publiée, heure pas encore fixée. « Reporté » ou « Annulé » = signalé par la source. Les pronostics ne s'affichent que pour les matchs des deux prochaines semaines dont l'horaire est fixé.",
 nofav:"Aucun favori pour l'instant : touche l'étoile ☆ sur la page d'une équipe ou d'une compétition.",loc:"heure locale",ref:"heure du Cameroun",alt:"Résultats dans la fenêtre du {a} au {b}."},
en:{tabt:"Show the standings",cj:"P",cdf:"+/-",cpt:"Pts",ceq:"Team",cmp:"Compare the two teams",tab:"Standings",rk:"Rank",pts:"Points",gp:"Games played",rec:"W - D - L",recw:"W - L",gf:"Goals for",ga:"Goals against",gd:"Difference",form:"Known results since {d}",home:"At home",away:"Away",h2h:"Known head-to-head",noh2h:"No head-to-head in the site's data since {d}.",nof:"no known result",notab:"No standings available for this competition.", cmpsrc:"Source: standings and results from the site's calendar (ESPN, LiveScore, 365scores), updated every night. The site only keeps recent results: form and head-to-head shown here start on {d}.",cmperr:"Comparison unavailable for now.",fw:"W",fd:"D",fl:"L",today:"Today",tom:"Tomorrow",yes:"Yesterday",all:"All days",days:["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],sp:{all:"All sports",foot:"Football",basket:"Basketball",hockey:"Hockey",baseball:"Baseball",nfl:"NFL"},
 st:{all:"All",up:"Upcoming",live:"In play",end:"Finished",tbc:"Time TBC",off:"Postponed / cancelled"},comp:"All competitions",fav:"My favourites",q:"Search for a team, a game or a competition",ph:"e.g. Cameroon, PSG, Lakers, Premier League",reset:"Clear",
 none:"No game matches these filters.",raz:"Reset filters",n1:"1 game",nn:"{n} games",more:"Show {n} more games",ft:"Full time",ko:"Started",wait:"Result after the nightly update",tbc:"time TBC",
 x:{ppd:"Postponed",can:"Cancelled",ab:"Abandoned",sus:"Suspended"},pick:"Pick",ana:"full analysis",won:"won",live:"Live",night:"Nightly update",teams:"Teams",comps:"Competitions",page:"page",
 fresh:"Fixtures updated on {d} (once a night).",leg:"● Live = during the game, the site re-reads the score from ESPN every minute and shows it as soon as ESPN publishes it (sometimes late for smaller leagues). ☾ = result added by the nightly update.",err:"The fixtures could not be loaded. Check your connection and reload the page.",
 view:"View",vd:"Day",vw:"Week",vm:"Month",prev:"Previous period",next:"Next period",goto:"Go to date",wk:"Week of {a} to {b}",ctry:"All countries",zg:"Regions",cg:"Countries",intl:"International competitions",zn:{af:"Africa",eu:"Europe",am:"Americas",as:"Asia and Oceania",ww:"World"},rg:{"gb-eng":"England","gb-sct":"Scotland"},
 prov:"Time TBC",ann:"Announced by {s}",annd:"Date announced by {s}",src0:"the source",loading:"Loading this period…",lerr:"Part of the calendar could not be loaded: the games shown may be incomplete.",retry:"Try again",nopub:"No game announced after {d}: the organisers have not published the rest of the calendar yet.",nopubc:"{c}: last announced game on {d}. The rest has not been published by the organiser yet.",noc:"No game announced yet in this competition.",seeall:"See all its announced games",
 ci:"Source: {s} · {n} upcoming · last announced game on {d}",ci0:"Source: {s} · no upcoming game announced yet",ciw:" · {n} result(s) not yet received from the source",stale:"Warning: the last update is more than {n} hours old. The times shown are the last known ones.",hor:"Games announced until {d}.",legp:"“Announced by…” = date and time published by the source named; organisers can still move them, especially for distant games. “Time TBC” = date published, time not set yet. “Postponed” or “Cancelled” = reported by the source. Picks are shown only for games in the next two weeks with a set time.",
 nofav:"No favourites yet: tap the star ☆ on a team or competition page.",loc:"your time",ref:"Cameroon time",alt:"Games from {a} to {b}."},
es:{tabt:"Ver la clasificación",cj:"PJ",cdf:"+/-",cpt:"Pts",ceq:"Equipo",cmp:"Comparar los dos equipos",tab:"Clasificación",rk:"Puesto",pts:"Puntos",gp:"Partidos jugados",rec:"G - E - P",recw:"G - P",gf:"Goles a favor",ga:"Goles en contra",gd:"Diferencia",form:"Resultados conocidos desde el {d}",home:"En casa",away:"Fuera",h2h:"Enfrentamientos conocidos",noh2h:"Ningún enfrentamiento en los datos del sitio desde el {d}.",nof:"ningún resultado conocido",notab:"No hay clasificación disponible para esta competición.", cmpsrc:"Fuente: clasificación y resultados del calendario del sitio (ESPN, LiveScore, 365scores), actualizados cada noche. El sitio solo conserva los resultados recientes: la forma y los enfrentamientos mostrados empiezan el {d}.",cmperr:"Comparación no disponible por ahora.",fw:"G",fd:"E",fl:"P",today:"Hoy",tom:"Mañana",yes:"Ayer",all:"Todos los días",days:["lun","mar","mié","jue","vie","sáb","dom"],sp:{all:"Todos los deportes",foot:"Fútbol",basket:"Baloncesto",hockey:"Hockey",baseball:"Béisbol",nfl:"NFL"},
 st:{all:"Todos",up:"Próximos",live:"En juego",end:"Terminados",tbc:"Hora por confirmar",off:"Aplazados / cancelados"},comp:"Todas las competiciones",fav:"Mis favoritos",q:"Buscar un equipo, un partido o una competición",ph:"Ej.: Camerún, PSG, Lakers, Premier League",reset:"Borrar",
 none:"Ningún partido coincide con estos filtros.",raz:"Restablecer filtros",n1:"1 partido",nn:"{n} partidos",more:"Mostrar {n} partidos más",ft:"Final",ko:"Empezado",wait:"Resultado tras la actualización nocturna",tbc:"hora por confirmar",
 x:{ppd:"Aplazado",can:"Cancelado",ab:"Suspendido definitivamente",sus:"Suspendido"},pick:"Pronóstico",ana:"análisis completo",won:"acertado",live:"En directo",night:"Actualización nocturna",teams:"Equipos",comps:"Competiciones",page:"ficha",
 fresh:"Calendario actualizado el {d} (una vez cada noche).",leg:"● En directo = durante el partido, el sitio vuelve a leer el marcador de ESPN cada minuto y lo muestra en cuanto ESPN lo publica (a veces con retraso en ligas pequeñas). ☾ = resultado añadido en la actualización nocturna.",err:"No se pudo cargar el calendario. Comprueba tu conexión y recarga la página.",
 view:"Vista",vd:"Día",vw:"Semana",vm:"Mes",prev:"Periodo anterior",next:"Periodo siguiente",goto:"Ir a la fecha",wk:"Semana del {a} al {b}",ctry:"Todos los países",zg:"Zonas",cg:"Países",intl:"Competiciones internacionales",zn:{af:"África",eu:"Europa",am:"Américas",as:"Asia y Oceanía",ww:"Mundo"},rg:{"gb-eng":"Inglaterra","gb-sct":"Escocia"},
 prov:"Hora por confirmar",ann:"Anunciado por {s}",annd:"Fecha anunciada por {s}",src0:"la fuente",loading:"Cargando el periodo…",lerr:"Una parte del calendario no se pudo cargar: los partidos mostrados pueden estar incompletos.",retry:"Reintentar",nopub:"Ningún partido anunciado después del {d}: los organizadores aún no han publicado el resto del calendario.",nopubc:"{c}: último partido anunciado el {d}. El organizador aún no ha publicado el resto.",noc:"Ningún partido anunciado por ahora en esta competición.",seeall:"Ver todos sus partidos anunciados",
 ci:"Fuente: {s} · {n} por jugar · último partido anunciado el {d}",ci0:"Fuente: {s} · ningún partido por jugar anunciado por ahora",ciw:" · {n} resultado(s) aún no recibido(s) de la fuente",stale:"Atención: la última actualización tiene más de {n} horas. Los horarios mostrados son los últimos conocidos.",hor:"Partidos anunciados hasta el {d}.",legp:"«Anunciado por…» = fecha y hora publicadas por la fuente citada; los organizadores aún pueden cambiarlas, sobre todo en los partidos lejanos. «Hora por confirmar» = fecha publicada, hora aún sin fijar. «Aplazado» o «Cancelado» = indicado por la fuente. Los pronósticos solo se muestran en los partidos de las dos próximas semanas con hora fijada.",
 nofav:"Todavía no tienes favoritos: toca la estrella ☆ en la página de un equipo o de una competición.",loc:"hora local",ref:"hora de Camerún",alt:"Partidos del {a} al {b}."},
ar:{tabt:"عرض الترتيب",cj:"لعب",cdf:"+/-",cpt:"نقاط",ceq:"الفريق",cmp:"مقارنة الفريقين",tab:"الترتيب",rk:"المركز",pts:"النقاط",gp:"المباريات",rec:"ف - ت - خ",recw:"ف - خ",gf:"الأهداف المسجلة",ga:"الأهداف المستقبلة",gd:"الفارق",form:"النتائج المعروفة منذ {d}",home:"على أرضه",away:"خارج أرضه",h2h:"المواجهات المعروفة",noh2h:"لا توجد مواجهة في بيانات الموقع منذ {d}.",nof:"لا نتيجة معروفة",notab:"لا يوجد ترتيب متاح لهذه المسابقة.", cmpsrc:"المصدر: ترتيب ونتائج جدول الموقع (ESPN وLiveScore و365scores)، تُحدَّث كل ليلة. يحتفظ الموقع بالنتائج الحديثة فقط: الأداء والمواجهات المعروضة تبدأ من {d}.",cmperr:"المقارنة غير متاحة حاليًا.",fw:"ف",fd:"ت",fl:"خ",today:"اليوم",tom:"غدًا",yes:"أمس",all:"كل الأيام",days:["الاثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت","الأحد"],sp:{all:"كل الرياضات",foot:"كرة القدم",basket:"كرة السلة",hockey:"الهوكي",baseball:"البيسبول",nfl:"كرة القدم الأمريكية"},
 st:{all:"الكل",up:"القادمة",live:"جارية",end:"انتهت",tbc:"التوقيت لم يُحدد",off:"مؤجلة / ملغاة"},comp:"كل المسابقات",fav:"المفضلة",q:"ابحث عن فريق أو مباراة أو مسابقة",ph:"مثال: الكاميرون، باريس، ليكرز",reset:"مسح",
 none:"لا توجد مباراة تطابق هذه الاختيارات.",raz:"إعادة ضبط الاختيارات",n1:"مباراة واحدة",nn:"{n} مباراة",more:"عرض {n} مباراة أخرى",ft:"انتهت",ko:"بدأت",wait:"النتيجة بعد التحديث الليلي",tbc:"التوقيت لم يُحدد",
 x:{ppd:"مؤجلة",can:"ملغاة",ab:"أُوقفت",sus:"معلّقة"},pick:"التوقع",ana:"التحليل الكامل",won:"صحيح",live:"مباشر",night:"تحديث ليلي",teams:"الفرق",comps:"المسابقات",page:"الصفحة",
 fresh:"آخر تحديث للجدول: {d} (مرة كل ليلة).",leg:"● مباشر = أثناء المباراة يقرأ الموقع النتيجة من ESPN كل دقيقة ويعرضها فور نشرها (قد تتأخر في الدوريات الصغيرة). ☾ = النتيجة تُضاف في التحديث الليلي.",err:"تعذّر تحميل الجدول. تحقق من الاتصال ثم أعد تحميل الصفحة.",
 view:"طريقة العرض",vd:"يوم",vw:"أسبوع",vm:"شهر",prev:"الفترة السابقة",next:"الفترة التالية",goto:"اذهب إلى تاريخ",wk:"الأسبوع من {a} إلى {b}",ctry:"كل البلدان",zg:"المناطق",cg:"البلدان",intl:"المسابقات الدولية",zn:{af:"أفريقيا",eu:"أوروبا",am:"الأمريكتان",as:"آسيا وأوقيانوسيا",ww:"العالم"},rg:{"gb-eng":"إنجلترا","gb-sct":"اسكتلندا"},
 prov:"التوقيت لم يُحدد",ann:"معلن من {s}",annd:"التاريخ معلن من {s}",src0:"المصدر",loading:"جارٍ تحميل الفترة…",lerr:"تعذّر تحميل جزء من الجدول: قد تكون المباريات المعروضة غير مكتملة.",retry:"إعادة المحاولة",nopub:"لا مباريات معلنة بعد {d}: لم ينشر المنظمون بقية الجدول بعد.",nopubc:"{c}: آخر مباراة معلنة يوم {d}. لم ينشر المنظم البقية بعد.",noc:"لا مباريات معلنة حتى الآن في هذه المسابقة.",seeall:"عرض كل مبارياتها المعلنة",
 ci:"المصدر: {s} · {n} قادمة · آخر مباراة معلنة يوم {d}",ci0:"المصدر: {s} · لا مباريات قادمة معلنة حتى الآن",ciw:" · {n} نتيجة لم تصل بعد من المصدر",stale:"تنبيه: آخر تحديث مضى عليه أكثر من {n} ساعة. المواعيد المعروضة هي آخر ما وصلنا.",hor:"المباريات معلنة حتى {d}.",legp:"«معلن من…» = التاريخ والتوقيت كما نشرهما المصدر المذكور؛ قد يغيّرهما المنظمون، خاصة في المباريات البعيدة. «التوقيت لم يُحدد» = التاريخ منشور والتوقيت لم يُحدد بعد. «مؤجلة» أو «ملغاة» = حسب المصدر. لا تُعرض التوقعات إلا لمباريات الأسبوعين القادمين التي حُدد توقيتها.",
 nofav:"لا توجد مفضلة بعد: المس النجمة ☆ في صفحة فريق أو مسابقة.",loc:"بتوقيتك المحلي",ref:"بتوقيت الكاميرون",alt:"مباريات من {a} إلى {b}."}
};
var T=TT[LG]||TT.fr;
function el(t,c,x){var e=D.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e;}
function nz(s){return (s||"").toString().normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9\u0600-\u06ff]+/g," ").trim();}
function p2(n){return (n<10?"0":"")+n;}
function get(k,d){try{var v=localStorage.getItem(k);return v?JSON.parse(v):d;}catch(e){return d;}}
/* ---- fuseau : meme reglage que le reste du site (cm_tz = "ref" -> heure du Cameroun ; sinon heure du navigateur ; ?tz= pour tester) */
var QTZ=null,OKI=!!(window.Intl&&Intl.DateTimeFormat&&Intl.DateTimeFormat.prototype.formatToParts),FM={};
(function(){var m=/[?&]tz=([^&#]+)/.exec(location.search);if(!m||!OKI)return;try{var z=decodeURIComponent(m[1]);new Intl.DateTimeFormat("en",{timeZone:z});QTZ=z;}catch(e){}})();
var TZ=(get("cm_tz","loc")==="ref"||!OKI)?"Africa/Douala":QTZ;
var WD={Mon:0,Tue:1,Wed:2,Thu:3,Fri:4,Sat:5,Sun:6};
function parts(ts,tz){if(!OKI){var d=new Date(ts+36e5);return {y:d.getUTCFullYear(),m:d.getUTCMonth()+1,d:d.getUTCDate(),h:d.getUTCHours(),i:d.getUTCMinutes(),w:(d.getUTCDay()+6)%7};}
 var k=tz||"_",f=FM[k];if(!f){var o={hourCycle:"h23",hour12:false,year:"numeric",month:"numeric",day:"numeric",hour:"numeric",minute:"numeric",weekday:"short"};if(tz)o.timeZone=tz;f=FM[k]=new Intl.DateTimeFormat("en-US",o);}
 var r={};f.formatToParts(new Date(ts)).forEach(function(p){r[p.type]=p.value;});return {y:+r.year,m:+r.month,d:+r.day,h:(+r.hour)%24,i:+r.minute,w:WD[r.weekday]};}
function dkey(p){return p.y+"-"+p2(p.m)+"-"+p2(p.d);}
function hm(p){return LG==="fr"?p.h+"h"+p2(p.i):p2(p.h)+":"+p2(p.i);}
function kts(k){var a=k.split("-");return Date.UTC(+a[0],+a[1]-1,+a[2],12);}
function tsk(ts){var d=new Date(ts);return d.getUTCFullYear()+"-"+p2(d.getUTCMonth()+1)+"-"+p2(d.getUTCDate());}
function addD(k,n){return tsk(kts(k)+n*864e5);}
function monday(k){return addD(k,-((new Date(kts(k)).getUTCDay()+6)%7));}
function mEnd(k){var a=k.split("-");return k.slice(0,8)+p2(new Date(Date.UTC(+a[0],+a[1],0)).getUTCDate());}
function addM(k,n){var a=k.split("-"),y=+a[0],m=+a[1]-1+n;y+=Math.floor(m/12);m=((m%12)+12)%12;return y+"-"+p2(m+1)+"-"+p2(Math.min(+a[2],new Date(Date.UTC(y,m+1,0)).getUTCDate()));}
function dmy(k){return k.slice(8)+"/"+k.slice(5,7)+"/"+k.slice(0,4);}
/* decalage du fuseau, calcule deux fois par jour UTC au plus (debut et fin) : identiques = valable pour toute la journee, sinon calcul exact par match (jour de changement d'heure) */
var OC={};
function offAt(ts){var p=parts(ts,TZ);return Date.UTC(p.y,p.m-1,p.d,p.h,p.i)-Math.floor(ts/6e4)*6e4;}
function dkOf(ts){var b=Math.floor(ts/864e5),o=OC[b];if(o===undefined){var a=offAt(b*864e5),z=offAt((b+1)*864e5-6e4);o=OC[b]=(a===z?a:null);}if(o===null)o=offAt(ts);return tsk(ts+o);}
var LOC=LG==="ar"?"ar-u-nu-latn":LG,DN=null;try{DN=new Intl.DisplayNames([LOC],{type:"region"});}catch(e){}
function fmt(k,o){o.timeZone="UTC";try{return new Intl.DateTimeFormat(LOC,o).format(new Date(kts(k)));}catch(e){return dmy(k);}}
/* ---- pronostics calcules : 9 modeles fixes, traduits ici pour l'espagnol et l'arabe (modele inconnu = texte anglais) */
var PK={es:[[/^Under ([\d.,]+) goals$/,"Menos de $1 goles"],[/^Over ([\d.,]+) goals$/,"Más de $1 goles"],[/^Both teams to score$/,"Ambos equipos marcan"],[/^Both teams to score: No$/,"No marcan los dos equipos"],
 [/^(.+) to win \(incl\. overtime\)$/,"Victoria de $1 (prórroga incluida)"],[/^(.+) to win$/,"Victoria de $1"],[/^(.+) or draw$/,"$1 o empate"],[/^(.+) to score$/,"$1 marca al menos un gol"]],
ar:[[/^Under ([\d.,]+) goals$/,"أقل من $1 أهداف"],[/^Over ([\d.,]+) goals$/,"أكثر من $1 أهداف"],[/^Both teams to score$/,"كلا الفريقين يسجل"],[/^Both teams to score: No$/,"لن يسجل الفريقان معًا"],
 [/^(.+) to win \(incl\. overtime\)$/,"فوز $1 (شاملًا الوقت الإضافي)"],[/^(.+) to win$/,"فوز $1"],[/^(.+) or draw$/,"$1 أو التعادل"],[/^(.+) to score$/,"$1 يسجل هدفًا على الأقل"]]};
function pickL(e){if(LG==="fr")return e.pf||e.pe;var s=e.pe||"",L=PK[LG];if(!s||!L)return s;
 for(var i=0;i<L.length;i++){var m=L[i][0].exec(s);if(m){var x=m[1]||"";if(LG==="ar"&&DATA.ar&&isNaN(parseFloat(x)))x=(x===e.h?tn(e,"h"):x===e.a?tn(e,"a"):x);return L[i][1].replace("$1",x);}}return s;}
/* ---- etat */
var OPEN={};
var DATA=null,EV=[],BASE=[],CP=[],S={day:"",v:"d",sp:"all",p:"",c:"",st:"all",q:"",fav:false},LIVE={},SHOWN=80,TODAY="",timer=null,AUTO="";
/* MON[mois] : absent = pas demande, 0 = en cours, tableau = charge, -1 = echec (jamais affiche comme un mois vide) */
var MON={},DIR=R.getAttribute("data-dir")||"cal/",VQ=R.getAttribute("data-v")||"",IDX=null,IDXS=0,ARS=LG==="ar"?0:2,ARW=[];
function wide(){if(S.day!=="all"){AUTO=S.day;S.day="all";}}
function narrow(){if(AUTO&&!S.q&&!S.c){S.day=AUTO;AUTO="";}}
function favKeys(){var a=get("cm_favs_v1",[]),o={n:0};if(Array.isArray(a))a.forEach(function(x){if(!x||!x.k)return;o.n++;if(x.t==="t"){var n=x.n||{};[n.fr,n.en,n.es].forEach(function(v){if(v)o["t:"+nz(v)]=1;});}else o[x.k]=1;});return o;}
function nm(o){return (o&&(o[LG]||o.en||o.fr))||"";}
var ARN={},FRT={};
function tn(e,side){var n=e[side],f=e[side+"f"];if(LG==="fr")return f||FRT[nz(n)]||n;if(LG==="ar")return ARN[nz(f||n)]||ARN[nz(n)]||n;return n;}
function status(e,now){
 if(e.x)return "off";if(e.fs)return "end";
 var lv=LIVE[e.id];if(lv){if(lv.k||lv.s==="post")return "end";if(lv.s==="in")return "live";}
 if(e.ts>now)return "up";return now-e.ts<3.5*36e5?"live":"wait";}
/* ---- recherche tolerante : sans accents, par debut de mot, une faute de frappe acceptee a partir de 5 lettres */
var AL={psg:"paris saint germain",om:"marseille",ol:"lyon",barca:"barcelona|barcelone",juve:"juventus",spurs:"tottenham|san antonio",atleti:"atletico madrid","man utd":"manchester united","man city":"manchester city",bayern:"bayern",lions:"cameroun|cameroon",can:"coupe d afrique|africa cup",ldc:"ligue des champions|champions league",ucl:"champions league",pl:"premier league",om1:"marseille",barcelone:"barcelona",munich:"munchen|munich",turin:"juventus|torino"};
function lev1(a,b){if(Math.abs(a.length-b.length)>1)return false;var i=0,j=0,d=0;while(i<a.length&&j<b.length){if(a[i]===b[j]){i++;j++;continue;}if(++d>1)return false;
  if(a.length>b.length)i++;else if(a.length<b.length)j++;else{if(a[i+1]===b[j]&&a[i]===b[j+1]){i+=2;j+=2;}else{i++;j++;}}}return d+(a.length-i)+(b.length-j)<=1;}
function wordOk(w,words){for(var i=0;i<words.length;i++){var x=words[i];if(x.indexOf(w)===0)return true;if(w.length>=5&&lev1(w,x.slice(0,Math.max(w.length,Math.min(x.length,w.length+1)))))return true;}return false;}
function matcher(q){var v=nz(q);if(!v)return null;var sets=[v.split(" ")];if(AL[v])AL[v].split("|").forEach(function(a){sets.push(a.split(" "));});
 return function(hay){var words=hay.split(" ");return sets.some(function(ws){return ws.every(function(w){return wordOk(w,words);});});};}
/* ---- direct (ESPN) : 20 matchs par appel au plus, liste triee pour partager le cache entre visiteurs */
function etDate(ts){var p=parts(ts,OKI?"America/New_York":null);return ""+p.y+p2(p.m)+p2(p.d);}
function poll(){if(D.hidden||!DATA)return;var now=Date.now(),it=[];
 EV.forEach(function(e){if(e.l&&!e.fs&&!e.x&&e.ts<=now+5*6e4&&now-e.ts<5*36e5&&!(LIVE[e.id]&&LIVE[e.id].k))it.push(e.l+"|"+e.id+"|"+etDate(e.ts));});
 if(!it.length)return;it.sort();var n=0;
 for(var i=0;i<it.length&&n<3;i+=20,n++){(function(chunk){fetch("/api/live?q="+encodeURIComponent(chunk.join(","))).then(function(r){return r.ok?r.json():{};}).then(function(j){var ch=false;
   Object.keys(j||{}).forEach(function(id){if(j[id]&&j[id].s){LIVE[id]=j[id];ch=true;}});if(ch)draw();}).catch(function(){});})(it.slice(i,i+20));}}
/* ---- comparaison de deux equipes : classement + resultats recents gardes par le calendrier nocturne, charges a la demande */
var CMP=null,CMPW=[];
function loadCmp(cb){if(CMP){cb(CMP);return;}CMPW.push(cb);if(CMPW.length>1)return;
 fetch(R.getAttribute("data-cmp")).then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(j){CMP=j;CMPW.forEach(function(f){f(j);});CMPW=[];}).catch(function(){CMPW.forEach(function(f){f(null);});CMPW=[];});}
function tabRow(c,name){var t=(CMP.tabs||{})[c.k]||[],k=nz(name);for(var i=0;i<t.length;i++){var rows=t[i].rows;for(var j=0;j<rows.length;j++){if(nz(rows[j][1])===k)return {r:rows[j],pos:rows[j][0]||j+1,n:t[i].n};}}return null;}
function known(name){var k=nz(name),out=[];(CMP.res||[]).forEach(function(r){var h=nz(r[2])===k,a=nz(r[3])===k;if(!h&&!a)return;var s=r[4].split("-"),f=+s[h?0:1],g=+s[h?1:0];
  out.push({d:r[1],home:h,opp:h?r[3]:r[2],f:f,g:g,res:f>g?"w":f<g?"l":"d",h:r[2],a:r[3],fs:r[4]});});return out.sort(function(x,y){return x.d<y.d?1:-1;});}
function dm(d){var a=d.split("-");return a[2]+"/"+a[1];}
function split(a,home){var w=0,d=0,l=0;a.forEach(function(x){if(x.home!==home)return;if(x.res==="w")w++;else if(x.res==="d")d++;else l++;});return w+d+l?T.fw+" "+w+" · "+T.fd+" "+d+" · "+T.fl+" "+l:"–";}
function cmpPanel(e,c){var box=el("div","cx-cmp"),hn=e.h,an=e.a;
 if(!CMP){box.appendChild(el("p",null,T.cmperr));return box;}
 var foot=c.s==="foot",th=tabRow(c,hn),ta=tabRow(c,an),since=CMP.since?dm(CMP.since):"";
 box.appendChild(el("h5",null,T.tab+((th&&th.n)?" · "+th.n:"")));
 if(th||ta){var tb=el("table","cx-ct"),hd=el("thead"),tr=el("tr");[tn(e,"h"),"",tn(e,"a")].forEach(function(x){tr.appendChild(el("th",null,x));});hd.appendChild(tr);tb.appendChild(hd);var bd=el("tbody");
  var v=function(o,f){return o?f(o.r,o):"–";};
  var rows=[[T.rk,function(r,o){return o.pos;}],[T.pts,function(r){return foot||c.s==="hockey"?r[6]:"–";}],[T.gp,function(r){return foot||c.s==="hockey"?r[2]:(r[3]+r[5]);}],
   [foot?T.rec:T.recw,function(r){return foot?r[3]+" - "+r[4]+" - "+r[5]:r[3]+" - "+r[5];}]];
  if(foot)rows.push([T.gf,function(r){return r[7];}],[T.ga,function(r){return r[8];}],[T.gd,function(r){var d=r[7]-r[8];return (d>0?"+":"")+d;}]);
  rows.forEach(function(x){if(x[0]===T.pts&&!(foot||c.s==="hockey"))return;var r=el("tr");r.appendChild(el("td",null,v(th,x[1])));r.appendChild(el("td",null,x[0]));r.appendChild(el("td",null,v(ta,x[1])));bd.appendChild(r);});
  tb.appendChild(bd);box.appendChild(tb);}else box.appendChild(el("p",null,T.notab));
 var kh=known(hn),ka=known(an);box.appendChild(el("h5",null,T.form.replace("{d}",since)));
 var t2=el("table","cx-ct"),b2=el("tbody");
 function fcell(a){var td=el("td");if(!a.length){td.textContent=T.nof;return td;}var f=el("span","cx-fm");a.slice(0,5).forEach(function(x){var i=el("i",x.res,x.res==="w"?T.fw:x.res==="d"?T.fd:T.fl);i.title=dm(x.d)+" · "+x.h+" "+x.fs+" "+x.a;f.appendChild(i);});td.appendChild(f);return td;}
 var r1=el("tr");r1.appendChild(fcell(kh));r1.appendChild(el("td",null,""));r1.appendChild(fcell(ka));b2.appendChild(r1);
 [[T.home,true],[T.away,false]].forEach(function(x){var r=el("tr");r.appendChild(el("td",null,split(kh,x[1])));r.appendChild(el("td",null,x[0]));r.appendChild(el("td",null,split(ka,x[1])));b2.appendChild(r);});
 t2.appendChild(b2);box.appendChild(t2);
 box.appendChild(el("h5",null,T.h2h));var k2=nz(an),hh=kh.filter(function(x){return nz(x.opp)===k2;});
 if(hh.length){var ul=el("ul","cx-h2h");hh.forEach(function(x){ul.appendChild(el("li",null,dm(x.d)+" · "+x.h+" "+x.fs+" "+x.a));});box.appendChild(ul);}else box.appendChild(el("p",null,T.noh2h.replace("{d}",since)));
 box.appendChild(el("p","cx-srcn",T.cmpsrc.replace("{d}",since)));return box;}
/* ---- classement complet de la competition choisie (memes donnees nocturnes que la comparaison) */
var TABOPEN=false,FRN={};
function tname(n){var f=FRN[nz(n)]||FRT[nz(n)];if(LG==="fr")return f||n;if(LG==="ar")return ARN[nz(f||n)]||ARN[nz(n)]||n;return n;}
function tabView(c){var d=el("details","cx-tab");d.open=TABOPEN;d.appendChild(el("summary",null,T.tabt));var body=el("div");d.appendChild(body);
 function fill(){body.textContent="";if(!CMP){body.appendChild(el("p",null,T.cmperr));return;}var t=(CMP.tabs||{})[c.k]||[];if(!t.length){body.appendChild(el("p",null,T.notab));return;}
  var foot=c.s==="foot",hk=c.s==="hockey",cols=foot?[T.cj,T.fw,T.fd,T.fl,T.cdf,T.cpt]:hk?[T.cj,T.fw,T.fl,T.cpt]:[T.fw,T.fl];
  t.forEach(function(g){if(g.n&&t.length>1)body.appendChild(el("h5",null,g.n));var w=el("div","cx-tw"),tb=el("table","cx-tt"),hd=el("thead"),tr=el("tr");
   ["#",T.ceq].concat(cols).forEach(function(x){var th=el("th",null,x);th.scope="col";tr.appendChild(th);});hd.appendChild(tr);tb.appendChild(hd);var bd=el("tbody");
   g.rows.forEach(function(r,i){var x=el("tr"),df=r[7]-r[8],v=foot?[r[2],r[3],r[4],r[5],(df>0?"+":"")+df,r[6]]:hk?[r[2],r[3],r[5],r[6]]:[r[3],r[5]];
    x.appendChild(el("td",null,r[0]||i+1));var th=el("th",null,tname(r[1]));th.scope="row";x.appendChild(th);v.forEach(function(y){x.appendChild(el("td",null,y));});bd.appendChild(x);});
   tb.appendChild(bd);w.appendChild(tb);body.appendChild(w);});
  body.appendChild(el("p","cx-srcn",T.cmpsrc.replace("{d}",CMP.since?dm(CMP.since):"")));}
 d.addEventListener("toggle",function(){TABOPEN=d.open;if(d.open)loadCmp(fill);});if(TABOPEN)loadCmp(fill);return d;}
/* ---- chargement par periode */
function withAr(cb){if(ARS===2){cb();return;}ARW.push(cb);if(ARS===1)return;ARS=1;
 fetch(DIR+"ar.json"+VQ).then(function(r){return r.ok?r.json():{};}).catch(function(){return {};}).then(function(j){for(var k in j)ARN[nz(k)]=j[k];ARS=2;var w=ARW;ARW=[];w.forEach(function(f){f();});});}
function mk(a){var e={ci:a[0],ts:Date.parse(a[1]+":00+01:00"),h:a[2],a:a[3],id:a[4]},o=a[5]||{};for(var k in o)e[k]=o[k];
 var c=CP[e.ci];e.l=(c.l&&/^\d+$/.test(e.id))?c.l:"";if(e.hf)FRN[nz(e.h)]=e.hf;if(e.af)FRN[nz(e.a)]=e.af;e.dk=dkOf(e.ts);e.hk=nz(e.hf||e.h);e.ak=nz(e.af||e.a);e.hk2=nz(e.h);e.ak2=nz(e.a);
 e.hay=nz([e.h,e.a,e.hf,e.af,ARN[e.hk]||ARN[e.hk2],ARN[e.ak]||ARN[e.ak2]].join(" "));return e;}
function rebuild(){var seen={},out=[];function add(e){var k=e.ci+"|"+(e.id||(e.ts+e.h));if(seen[k])return;seen[k]=1;out.push(e);}
 BASE.forEach(add);for(var m in MON){if(MON[m]&&MON[m].length)MON[m].forEach(add);}
 EV=out.sort(function(a,b){return a.ts-b.ts||a.ci-b.ci;});}
function loadM(k){MON[k]=0;withAr(function(){fetch(DIR+k+".json"+VQ).then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(j){MON[k]=(j.ev||[]).filter(function(a){return CP[a[0]];}).map(mk);},function(){MON[k]=-1;}).then(function(){rebuild();refresh();});});}
function loadIdx(){if(IDXS===1||IDXS===2)return;IDXS=1;withAr(function(){fetch(DIR+"idx.json"+VQ).then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(j){
  IDX=(j.t||[]).map(function(t){return {hay:nz(t[0]+" "+t[1]+" "+(ARN[nz(t[1]||t[0])]||ARN[nz(t[0])]||"")),k1:nz(t[0]),k2:nz(t[1]),b:t[2]};});IDXS=2;},function(){IDXS=-1;}).then(function(){refresh();});});}
function failed(){var n=IDXS===-1?1:0;for(var k in MON)if(MON[k]===-1)n++;return n;}
function retry(){for(var k in MON)if(MON[k]===-1)delete MON[k];if(IDXS===-1)IDXS=0;go();}
function compOf(k){for(var i=0;i<CP.length;i++)if(CP[i].k===k)return CP[i];return null;}
function inPlace(c){return S.p==="intl"?!c.cc:S.p.charAt(0)==="z"?c.z===S.p.slice(2):c.cc===S.p.slice(2);}
/* jours entierement couverts par cal-data.json quel que soit le fuseau du visiteur */
function safe(k){return !!(DATA.lo&&DATA.hi&&k>=addD(DATA.lo,1)&&k<=addD(DATA.hi,-2));}
function span(){if(S.day==="all")return null;if(S.v==="w"){var m=monday(S.day);return [m,addD(m,6)];}if(S.v==="m")return [S.day.slice(0,8)+"01",mEnd(S.day)];return [S.day,S.day];}
function lspan(){if(S.day==="all")return null;return S.v==="w"?span():[S.day,S.day];}
function strip(){if(S.day==="all"||(S.v==="d"&&safe(S.day)))return [DATA.lo,addD(DATA.hi,-1)];if(S.v==="w")return span();var m=monday(S.day);return [m,addD(m,6)];}
function loose(q){var v=nz(q);if(!v)return null;var ws=v.split(" ");if(AL[v])AL[v].split("|").forEach(function(a){ws=ws.concat(a.split(" "));});
 return function(hay){var words=hay.split(" ");return ws.some(function(w){return wordOk(w,words);});};}
/* mois a charger pour l'etat courant ; null = on attend l'index des equipes */
function need(){var M=DATA.mk||[];if(!M.length)return [];
 if(S.day!=="all"){if(S.v==="d"&&safe(S.day))return [];var r=S.v==="m"?span():strip();if(safe(r[0])&&safe(r[1]))return [];var a=r[0].slice(0,7),b=r[1].slice(0,7);return M.filter(function(k){return k>=a&&k<=b;});}
 var bits=0;CP.forEach(function(c){if(S.sp!=="all"&&c.s!==S.sp)return;if(S.p&&!inPlace(c))return;if(S.c&&c.k!==S.c)return;(c.mo||[]).forEach(function(i){bits|=1<<i;});});
 if(!S.c&&(S.q||S.fav)&&IDXS!==-1){if(IDXS!==2){loadIdx();return null;}
  var mt=matcher(S.q),lo=loose(S.q),fk=S.fav?favKeys():null,bq=0,bf=0;
  IDX.forEach(function(t){if(lo&&lo(t.hay))bq|=t.b;if(fk&&(fk["t:"+t.k1]||(t.k2&&fk["t:"+t.k2])))bf|=t.b;});
  CP.forEach(function(c){(c.mo||[]).forEach(function(i){if(mt&&mt(c.hl))bq|=1<<i;if(fk&&fk["c:"+c.k])bf|=1<<i;});});
  if(mt)bits&=bq;if(fk)bits&=bf;}
 return M.filter(function(k,i){return bits&(1<<i);});}
function ensure(){var n=need();if(n===null)return false;var miss=0;n.forEach(function(k){if(MON[k]===undefined){miss++;loadM(k);}else if(MON[k]===0)miss++;});return !miss;}
/* ---- rendu */
function chip(txt,on,fn,cls){var b=el("button","cx-chip"+(on?" on":"")+(cls?" "+cls:""),txt);b.type="button";b.setAttribute("aria-pressed",on?"true":"false");b.addEventListener("click",fn);return b;}
function dayLabel(k){var a=k.split("-"),ts=kts(k),d=Math.round((ts-kts(TODAY))/864e5);
 if(d===0)return T.today;if(d===1)return T.tom;if(d===-1)return T.yes;var w=(new Date(ts).getUTCDay()+6)%7;return T.days[w]+" "+p2(+a[2])+"/"+p2(+a[1])+(a[0]!==TODAY.slice(0,4)?"/"+a[0].slice(2):"");}
function perLabel(){if(S.day==="all")return T.all;if(S.v==="m")return fmt(S.day,{month:"long",year:"numeric"});
 if(S.v==="w"){var r=span();return T.wk.replace("{a}",fmt(r[0],{day:"numeric",month:"short"})).replace("{b}",fmt(r[1],{day:"numeric",month:"short",year:"numeric"}));}
 return fmt(S.day,{weekday:"long",day:"numeric",month:"long",year:"numeric"});}
function rname(cc){if(T.rg[cc])return T.rg[cc];try{if(DN)return DN.of(cc.toUpperCase())||cc.toUpperCase();}catch(e){}return cc.toUpperCase();}
function setUrl(){var q=[];if(S.q)q.push("q="+encodeURIComponent(S.q));if(S.c)q.push("c="+encodeURIComponent(S.c));if(S.day&&S.day!==TODAY)q.push("j="+S.day);if(S.v!=="d")q.push("v="+S.v);if(S.sp!=="all")q.push("s="+S.sp);if(S.p)q.push("p="+S.p);if(S.st!=="all")q.push("st="+S.st);if(S.fav)q.push("fav=1");
 var m=/[?&](tz=[^&#]+)/.exec(location.search);if(m)q.push(m[1]);try{history.replaceState(null,"",location.pathname+(q.length?"?"+q.join("&"):""));}catch(e){}}
function shift(n){if(S.day==="all")return;S.day=S.v==="m"?addM(S.day,n):addD(S.day,n*(S.v==="w"?7:1));AUTO="";go();}
function nav(){var N=R.querySelector(".cx-nav");if(!N)return;var foc=D.activeElement&&D.activeElement.type==="date"&&N.contains(D.activeElement);N.textContent="";var all=S.day==="all",r=span();
 var r1=el("div","cx-nav1"),seg=el("div","cx-seg");seg.setAttribute("role","group");seg.setAttribute("aria-label",T.view);
 [["d",T.vd],["w",T.vw],["m",T.vm]].forEach(function(x){var b=el("button",null,x[1]);b.type="button";b.setAttribute("aria-pressed",(!all&&S.v===x[0])?"true":"false");
  b.addEventListener("click",function(){S.v=x[0];if(S.day==="all")S.day=AUTO||TODAY;AUTO="";go();});seg.appendChild(b);});
 r1.appendChild(seg);
 var lab=el("label","cx-go");lab.appendChild(el("span",null,T.goto));var di=el("input");di.type="date";if(DATA.min)di.min=DATA.min;if(DATA.max)di.max=DATA.max;di.value=all?"":S.day;
 di.addEventListener("change",function(){var v=di.value;if(!/^\d{4}-\d\d-\d\d$/.test(v)||v===S.day)return;S.day=v;AUTO="";go();});lab.appendChild(di);r1.appendChild(lab);
 var td=el("button","cx-tod",T.today);td.type="button";td.addEventListener("click",function(){S.day=TODAY;AUTO="";go();});r1.appendChild(td);N.appendChild(r1);
 var r2=el("div","cx-nav2"),pv=el("button","cx-ar",LG==="ar"?"\u203a":"\u2039"),nx=el("button","cx-ar",LG==="ar"?"\u2039":"\u203a");pv.type=nx.type="button";pv.setAttribute("aria-label",T.prev);nx.setAttribute("aria-label",T.next);
 pv.disabled=all||!!(DATA.min&&r[0]<=DATA.min);nx.disabled=all||!!(DATA.max&&r[1]>=DATA.max);
 pv.addEventListener("click",function(){shift(-1);});nx.addEventListener("click",function(){shift(1);});
 var per=el("p","cx-per",perLabel());
 r2.appendChild(pv);r2.appendChild(per);r2.appendChild(nx);N.appendChild(r2);if(foc)di.focus();}
function grid(cnt){var f=S.day.slice(0,8)+"01",n=+mEnd(S.day).slice(8),off=(new Date(kts(f)).getUTCDay()+6)%7,g=el("div","cx-grid"),i;
 for(i=0;i<7;i++){var h=el("div","cx-gh",LG==="ar"?fmt(addD("2026-12-21",i),{weekday:"narrow"}):T.days[i]);h.setAttribute("aria-hidden","true");g.appendChild(h);}
 for(i=0;i<off;i++)g.appendChild(el("span"));
 for(i=1;i<=n;i++){(function(k){var c=cnt[k]||0,b=el("button","cx-gc"+(c?"":" z")+(k===TODAY?" today":"")+(k===S.day?" on":""));b.type="button";b.appendChild(el("b",null,+k.slice(8)));if(c)b.appendChild(el("i",null,c));
   b.setAttribute("aria-label",fmt(k,{weekday:"long",day:"numeric",month:"long"})+" : "+(c===1?T.n1:T.nn.replace("{n}",c)));b.setAttribute("aria-pressed",k===S.day?"true":"false");b.addEventListener("click",function(){S.day=k;go();});g.appendChild(b);})(f.slice(0,8)+p2(i));}
 return g;}
function filters(cnt){var F=R.querySelector(".cx-f");F.textContent="";cnt=cnt||{};var dr=null;
 if(S.v==="m"&&S.day!=="all")F.appendChild(grid(cnt));
 else{dr=el("div","cx-days");dr.setAttribute("role","group");dr.setAttribute("aria-label",T.all);
  dr.appendChild(chip(T.all,S.day==="all",function(){S.day="all";AUTO="";go();}));
  var rg=strip(),g=0;for(var k=rg[0];k<=rg[1]&&g<45;k=addD(k,1),g++){(function(k){var b=chip(dayLabel(k),S.v==="d"&&S.day===k,function(){S.day=k;S.v="d";AUTO="";go();});if(k===TODAY)b.classList.add("today");if(cnt[k])b.appendChild(el("i",null,cnt[k]));dr.appendChild(b);})(k);}
  F.appendChild(scroller(dr));}
 var r2=el("div","cx-row"),sps={};CP.forEach(function(c){sps[c.s]=1;});
 ["all","foot","basket","hockey","baseball","nfl"].forEach(function(k){if(k!=="all"&&!sps[k])return;r2.appendChild(chip(T.sp[k],S.sp===k,function(){S.sp=k;if(S.c&&k!=="all"){var c=compOf(S.c);if(c&&c.s!==k)S.c="";}go();}));});
 F.appendChild(scroller(r2));
 var r3=el("div","cx-row cx-sels"),ps=el("select","cx-sel");ps.setAttribute("aria-label",T.ctry);var p0=el("option",null,T.ctry);p0.value="";ps.appendChild(p0);
 var zs={},cs={},intl=false;CP.forEach(function(c){if(S.sp!=="all"&&c.s!==S.sp)return;if(c.z)zs[c.z]=1;if(c.cc)cs[c.cc]=1;else intl=true;});
 function opt(par,v,t){var o=el("option",null,t);o.value=v;if(v===S.p)o.selected=true;par.appendChild(o);}
 var gz=el("optgroup");gz.label=T.zg;["af","eu","am","as","ww"].forEach(function(z){if(zs[z])opt(gz,"z-"+z,T.zn[z]);});if(intl)opt(gz,"intl",T.intl);if(gz.childNodes.length)ps.appendChild(gz);
 var gc=el("optgroup");gc.label=T.cg;Object.keys(cs).map(function(cc){return [cc,rname(cc)];}).sort(function(a,b){return a[1].localeCompare(b[1],LOC);}).forEach(function(x){opt(gc,"c-"+x[0],x[1]);});if(gc.childNodes.length)ps.appendChild(gc);
 ps.addEventListener("change",function(){S.p=ps.value;if(S.c){var c=compOf(S.c);if(c&&S.p&&!inPlace(c))S.c="";}go();});r3.appendChild(ps);
 var sel=el("select","cx-sel");sel.setAttribute("aria-label",T.comp);var o0=el("option",null,T.comp);o0.value="";sel.appendChild(o0);
 CP.filter(function(c){return (S.sp==="all"||c.s===S.sp)&&(!S.p||inPlace(c));}).sort(function(a,b){return nm(a.n).localeCompare(nm(b.n));}).forEach(function(c){var o=el("option",null,nm(c.n)+" ("+(c.nu||0)+")");o.value=c.k;if(c.k===S.c)o.selected=true;sel.appendChild(o);});
 sel.addEventListener("change",function(){S.c=sel.value;if(S.c)wide();else narrow();go();});r3.appendChild(sel);F.appendChild(r3);
 var r4=el("div","cx-row");r4.setAttribute("role","group");r4.appendChild(chip("\u2605 "+T.fav,S.fav,function(){S.fav=!S.fav;go();},"fav"));
 ["all","up","live","end","tbc","off"].forEach(function(k){r4.appendChild(chip(T.st[k],S.st===k,function(){S.st=k;go();}));});F.appendChild(scroller(r4));
 [dr,r2,r4].forEach(function(b){if(b)reveal(b);});}
function edges(box){var mx=box.scrollWidth-box.clientWidth,x=Math.abs(box.scrollLeft),a=mx>4&&x>4,b=mx>4&&x<mx-4,rtl=LG==="ar",w=box.parentNode;if(!w)return;
 w.classList.toggle("ov-l",rtl?b:a);w.classList.toggle("ov-r",rtl?a:b);}
function scroller(box){var w=el("div","cx-sc");w.appendChild(box);
 [["l",-1,"\u2039"],["r",1,"\u203a"]].forEach(function(x){var b=el("button","cx-scb "+x[0],x[2]);b.type="button";b.tabIndex=-1;b.setAttribute("aria-hidden","true");
  b.addEventListener("click",function(){var d=x[1]*Math.max(120,box.clientWidth*.7);if(box.scrollBy)box.scrollBy({left:d,behavior:"smooth"});else box.scrollLeft+=d;});w.appendChild(b);});
 box.addEventListener("scroll",function(){edges(box);},{passive:true});return w;}
function reveal(box){var on=box.querySelectorAll(".cx-chip.on");on=on[on.length-1];
 if(on&&box.scrollWidth>box.clientWidth+4){var b=box.getBoundingClientRect(),o=on.getBoundingClientRect();box.scrollLeft+=(o.left+o.width/2)-(b.left+b.width/2);}edges(box);}
function mark(c){var s=el("span","cx-lg");if(c.i){var im=el("img");im.src=c.i;im.alt="";im.width=24;im.height=24;im.loading="lazy";im.decoding="async";im.onerror=function(){s.textContent="";};s.appendChild(im);}return s;}
function row(e,c,now){var st=status(e,now),lv=LIVE[e.id],p=parts(e.ts,TZ),r=el("div","cx-r "+st+(e.ok?" ok":""));
 var t=el("span","cx-t");t.appendChild(el("b",null,e.tb?"–":hm(p)));if(S.day==="all"||S.q)t.appendChild(el("small",null,p2(p.d)+"/"+p2(p.m)));if(e.tb)t.title=T.tbc;r.appendChild(t);
 var m=el("span","cx-m"),b=el("b");b.appendChild(el("bdi",null,tn(e,"h")));b.appendChild(D.createTextNode(" – "));b.appendChild(el("bdi",null,tn(e,"a")));m.appendChild(b);
 var sub=el("small");if(e.r)sub.appendChild(D.createTextNode(e.r+" · "));
 if(e.x){sub.appendChild(D.createTextNode(T.x[e.x]||e.x));}
 else if(e.u&&(e.u[LG]||e.u.en||e.u.fr)){var a=el("a",null,T.ana+" →");a.href=e.u[LG]||e.u.en||e.u.fr;if(!e.u[LG])a.setAttribute("hreflang",e.u.en?"en":"fr");sub.appendChild(a);}
 else{var pk=e.tb?"":pickL(e);if(pk){sub.appendChild(D.createTextNode(T.pick+" : "));sub.appendChild(el("em",null,pk));if(e.c&&!e.fs)sub.appendChild(D.createTextNode(" · "+e.c+" %"));}
  else if(st==="up")sub.appendChild(el("span","cx-an",(e.tb?T.annd:T.ann).replace("{s}",c.src||T.src0)));}
 if(!e.x&&!e.fs&&(st==="wait"||(st==="live"&&!(lv&&lv.o)&&!e.l))){if(sub.childNodes.length)sub.appendChild(D.createTextNode(" · "));sub.appendChild(el("i",null,T.wait));}
 if(sub.childNodes.length)m.appendChild(sub);r.appendChild(m);
 var s=el("span","cx-s");
 if(st==="off")s.appendChild(el("span","cx-b off",T.x[e.x]||e.x));
 else if(e.fs){s.appendChild(el("b",null,e.fs));s.appendChild(el("small",null,e.ok?"✓ "+T.won:T.ft));}
 else if(lv&&lv.o&&(lv.s==="in"||lv.s==="post"||lv.k)){s.appendChild(el("b",null,lv.o[0]+"-"+lv.o[1]));s.appendChild(el("span","cx-b "+(st==="live"?"live":"ft"),st==="live"?(lv.c||T.live):T.ft));}
 else if(st==="live")s.appendChild(el("span","cx-b ko",T.ko));
 else if(st==="wait")s.appendChild(el("span","cx-b wt","☾"));
 else if(e.tb){var pb=el("span","cx-b tbc",T.prov);pb.title=T.tbc;s.appendChild(pb);}
 else if(e.l)s.appendChild(el("span","cx-src lv","●"));else s.appendChild(el("span","cx-src","☾"));
 if(st==="up"&&!e.tb)s.title=e.l?T.live:T.night;
 r.appendChild(s);
 if(!e.x){var cb=el("button","cx-cb","\u21c4");cb.type="button";cb.title=T.cmp;cb.setAttribute("aria-label",T.cmp+" : "+tn(e,"h")+" – "+tn(e,"a"));cb.setAttribute("aria-expanded",OPEN[e.id]?"true":"false");
  cb.addEventListener("click",function(){if(OPEN[e.id]){delete OPEN[e.id];draw();return;}OPEN[e.id]=1;loadCmp(function(){draw();});});r.appendChild(cb);}
 if(OPEN[e.id]&&(CMP||CMPW.length===0)){var w=el("div","cx-rw");w.appendChild(r);w.appendChild(cmpPanel(e,c));return w;}
 return r;}
function hits(mt){var H=R.querySelector(".cx-hits");H.textContent="";if(!mt){H.hidden=true;return;}var n=0;
 function group(lbl,arr,mk){if(!arr.length)return;var g=el("div","cx-hg");g.appendChild(el("b",null,lbl));arr.slice(0,8).forEach(function(x){g.appendChild(mk(x));n++;});H.appendChild(g);}
 group(T.comps,CP.filter(function(c){return mt(c.hay);}),function(c){var b=el("button","cx-hit");b.type="button";b.appendChild(mark(c));b.appendChild(el("span",null,nm(c.n)));b.addEventListener("click",function(){S.c=c.k;S.q="";wide();R.querySelector(".cx-q").value="";R.querySelector(".cx-qr").hidden=true;go();});return b;});
 group(T.teams,(DATA.teams||[]).filter(function(t){return mt(t.hay);}),function(t){var a=el("a","cx-hit");a.href=t.u[LG]||t.u.en||t.u.fr;if(!t.u[LG])a.setAttribute("hreflang","en");var c={i:t.i};a.appendChild(mark(c));a.appendChild(el("span",null,nm(t.n)+" · "+T.page));return a;});
 H.hidden=!n;}
/* un seul passage sur les matchs charges : filtres (hors date) -> compte par jour pour la bande et la grille, puis liste de la periode */
function pass(e,now,mt,fk){var c=CP[e.ci];
 if(S.sp!=="all"&&c.s!==S.sp)return false;if(S.p&&!inPlace(c))return false;if(S.c&&c.k!==S.c)return false;
 if(S.st!=="all"){var st=status(e,now);if(S.st==="tbc"){if(!e.tb||st!=="up")return false;}else if(S.st==="end"?(st!=="end"&&st!=="wait"):st!==S.st)return false;}
 if(fk&&!fk["c:"+c.k]&&!fk["t:"+e.hk]&&!fk["t:"+e.ak]&&!fk["t:"+e.hk2]&&!fk["t:"+e.ak2])return false;
 if(mt&&!mt(e.hay)&&!mt(c.hl))return false;return true;}
function scan(now){var mt=matcher(S.q),fk=S.fav?favKeys():null,ls=lspan(),out=[],cnt={};
 EV.forEach(function(e){if(!pass(e,now,mt,fk))return;cnt[e.dk]=(cnt[e.dk]||0)+1;if(ls&&(e.dk<ls[0]||e.dk>ls[1]))return;out.push(e);});
 return {out:out,cnt:cnt,mt:mt,fk:fk,ls:ls};}
function reset(){S={day:TODAY,v:"d",sp:"all",p:"",c:"",st:"all",q:"",fav:false};AUTO="";R.querySelector(".cx-q").value="";R.querySelector(".cx-qr").hidden=true;go();}
function draw(r){var L=R.querySelector(".cx-list"),now=Date.now();r=r||scan(now);var out=r.out,mt=r.mt,fk=r.fk,ready=ensure();
 if(S.day==="all")out.sort(function(a,b){var pa=a.dk<TODAY?1:0,pb=b.dk<TODAY?1:0;return pa-pb||(pa?b.ts-a.ts:a.ts-b.ts)||a.ci-b.ci;});
 L.textContent="";hits(mt);
 if(failed()){var w=el("div","cx-warn",T.lerr+" "),rb=el("button",null,T.retry);rb.type="button";rb.addEventListener("click",retry);w.appendChild(rb);L.appendChild(w);}
 var cc=S.c?compOf(S.c):null;
 if(cc){L.appendChild(tabView(cc));var ci=el("p","cx-ci",(cc.nu?T.ci.replace("{n}",cc.nu).replace("{d}",dmy(cc.d1)):T.ci0).replace("{s}",cc.src||"")+(cc.w?T.ciw.replace("{n}",cc.w):""));L.appendChild(ci);}
 var cnt=R.querySelector(".cx-n");cnt.textContent=(out.length===1?T.n1:T.nn.replace("{n}",out.length))+(ready?"":" · "+T.loading);
 if(!out.length){if(!ready){L.appendChild(el("div","cx-empty",T.loading));return;}if(failed())return;
  var a0=r.ls?r.ls[0]:"",msg=T.none;
  if(S.fav&&!fk.n)msg=T.nofav;
  else if(a0&&DATA.max&&a0>DATA.max)msg=T.nopub.replace("{d}",dmy(DATA.max));
  else if(cc&&a0&&cc.d1&&a0>cc.d1)msg=T.nopubc.replace("{c}",nm(cc.n)).replace("{d}",dmy(cc.d1));
  else if(cc&&!cc.nu&&(S.st==="all"||S.st==="up"))msg=T.noc;
  var p=el("div","cx-empty",msg+" ");
  if(cc&&cc.nu&&S.day!=="all"){var sb=el("button",null,T.seeall);sb.type="button";sb.addEventListener("click",function(){S.st="all";wide();go();});p.appendChild(sb);p.appendChild(D.createTextNode(" "));}
  var b=el("button",null,T.raz);b.type="button";b.addEventListener("click",reset);p.appendChild(b);L.appendChild(p);return;}
 var multi=!r.ls||r.ls[0]!==r.ls[1],shown=out.slice(0,SHOWN),last="",box=null,lastDay="";
 shown.forEach(function(e){var c=CP[e.ci];
  if(multi&&e.dk!==lastDay){lastDay=e.dk;last="";L.appendChild(el("h3","cx-day",dayLabel(e.dk)));}
  if(c.k!==last){last=c.k;var h=el("h4","cx-c");h.appendChild(mark(c));var u=c.u&&(c.u[LG]||c.u.en||c.u.fr),t;if(u){t=el("a",null,nm(c.n));t.href=u;if(!c.u[LG])t.setAttribute("hreflang",c.u.en?"en":"fr");}else t=el("span",null,nm(c.n));h.appendChild(t);
   var hs=c.lv||0;if(hs!==2)h.appendChild(el("span","cx-src"+(hs?" lv":""),hs?"● "+T.live:"☾ "+T.night));L.appendChild(h);box=el("div","cx-box");L.appendChild(box);}
  box.appendChild(row(e,c,now));});
 if(out.length>SHOWN){var mb=el("button","cx-more",T.more.replace("{n}",Math.min(80,out.length-SHOWN)));mb.type="button";mb.addEventListener("click",function(){SHOWN+=80;draw();});L.appendChild(mb);}}
function refresh(){var r=scan(Date.now());nav();filters(r.cnt);draw(r);}
function go(){SHOWN=80;refresh();setUrl();}
function init(j){DATA=j;CP=j.comps||[];var now=Date.now();TODAY=dkey(parts(now,TZ));
 CP.forEach(function(c){c.hay=nz([c.n.fr,c.n.en,c.n.es,c.n.ar,c.k.replace(/-/g," ")].join(" "));c.hl=nz(nm(c.n)+" "+c.k.replace(/-/g," "));});
 (j.teams||[]).forEach(function(t){t.hay=nz([t.n.fr,t.n.en,t.n.ar].join(" "));if(t.n.ar){if(t.n.fr)ARN[nz(t.n.fr)]=t.n.ar;if(t.n.en)ARN[nz(t.n.en)]=t.n.ar;}if(t.n.fr&&t.n.en)FRT[nz(t.n.en)]=t.n.fr;});
 for(var ak in (j.ar||{}))ARN[nz(ak)]=j.ar[ak];
 BASE=(j.ev||[]).map(mk).sort(function(a,b){return a.ts-b.ts||a.ci-b.ci;});EV=BASE;
 var q=location.search,m;S.day=TODAY;
 if((m=/[?&]q=([^&#]*)/.exec(q)))S.q=decodeURIComponent(m[1].replace(/\+/g," "));if((m=/[?&]c=([^&#]*)/.exec(q)))S.c=decodeURIComponent(m[1]);
 if((m=/[?&]j=(\d{4}-\d\d-\d\d|all)/.exec(q)))S.day=m[1];if((m=/[?&]v=([dwm])(&|#|$)/.exec(q)))S.v=m[1];if((m=/[?&]s=([a-z]+)/.exec(q))&&T.sp[m[1]])S.sp=m[1];if((m=/[?&]st=([a-z]+)/.exec(q))&&T.st[m[1]])S.st=m[1];if(/[?&]fav=1/.test(q))S.fav=true;
 if((m=/[?&]p=(z-(?:af|eu|am|as|ww)|c-[a-z-]{2,6}|intl)(&|#|$)/.exec(q)))S.p=m[1];
 if(nz(S.q).length<2)S.q="";
 if(S.c&&!compOf(S.c))S.c="";
 if((S.q||S.c)&&!/[?&]j=/.test(q))wide();
 var qi=R.querySelector(".cx-q"),rz=R.querySelector(".cx-qr");qi.value=S.q;rz.hidden=!S.q;var tq=null;
 function setQ(v){rz.hidden=!v;if(nz(v).length<2)v="";S.q=v;if(v)wide();else narrow();go();}
 qi.addEventListener("input",function(){clearTimeout(tq);tq=setTimeout(function(){setQ(qi.value.trim());},160);});
 qi.addEventListener("keydown",function(ev){if(ev.key==="Escape"){qi.value="";setQ("");}});
 rz.addEventListener("click",function(){qi.value="";setQ("");qi.focus();});
 var f=R.querySelector(".cx-fresh"),mj=(j.maj||"").split(/[- :]/);if(f&&mj.length>=5){var ts=Date.parse(mj[0]+"-"+mj[1]+"-"+mj[2]+"T"+mj[3]+":"+mj[4]+":00+01:00"),p=parts(ts,TZ),age=(now-ts)/36e5;
  f.textContent=T.fresh.replace("{d}",p2(p.d)+"/"+p2(p.m)+" "+hm(p)+" ("+(TZ==="Africa/Douala"?T.ref:T.loc)+")")+(j.max?" "+T.hor.replace("{d}",dmy(j.max)):"")+" "+T.leg+" "+T.legp;
  if(age>36){var sw=el("p","cx-warn",T.stale.replace("{n}",Math.floor(age)));f.parentNode.insertBefore(sw,f);}}
 R.classList.add("ready");refresh();poll();timer=setInterval(function(){poll();if(dkey(parts(Date.now(),TZ))!==TODAY){TODAY=dkey(parts(Date.now(),TZ));refresh();}else draw();},60000);
 D.addEventListener("visibilitychange",function(){if(!D.hidden)poll();});
 window.addEventListener("resize",function(){[].forEach.call(R.querySelectorAll(".cx-sc>div"),edges);});
 D.addEventListener("click",function(ev){var a=ev.target.closest&&ev.target.closest("a[data-cx-c]");if(!a)return;ev.preventDefault();S.c=a.getAttribute("data-cx-c");S.q="";S.p="";S.sp="all";S.st="all";qi.value="";rz.hidden=true;wide();go();R.scrollIntoView({behavior:"smooth",block:"start"});});}
fetch(R.getAttribute("data-src")).then(function(r){if(!r.ok)throw 0;return r.json();}).then(init).catch(function(){var L=R.querySelector(".cx-list");L.textContent="";L.appendChild(el("div","cx-empty",T.err));});
})();
