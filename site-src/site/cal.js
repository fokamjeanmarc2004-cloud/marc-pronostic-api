/* Cousin Marc - cal.js (22/12/2026) : calendrier interactif (recherche, filtres date / sport / competition / statut).
   Donnees : cal-data.json, ecrit a chaque construction du site (calendrier mis a jour chaque nuit).
   Score en direct seulement pour les matchs dont la source le permet (ESPN, via /api/live) ; les autres sont annonces « mise a jour de nuit ». */
(function(){
"use strict";
var D=document,R=D.getElementById("cx");if(!R)return;
var LG=(D.documentElement.getAttribute("lang")||"fr").slice(0,2);
var TT={
fr:{tabt:"Voir le classement",cj:"J",cdf:"+/-",cpt:"Pts",ceq:"Équipe",cmp:"Comparer les deux équipes",tab:"Classement",rk:"Rang",pts:"Points",gp:"Matchs joués",rec:"V - N - D",recw:"V - D",gf:"Buts marqués",ga:"Buts encaissés",gd:"Différence",form:"Résultats connus depuis le {d}",home:"À domicile",away:"À l'extérieur",h2h:"Confrontations connues",noh2h:"Aucune confrontation dans les données du site depuis le {d}.",nof:"aucun résultat connu",notab:"Pas de classement disponible pour cette compétition.", cmpsrc:"Source : classement et résultats du calendrier du site (ESPN, 365scores), mis à jour chaque nuit. Le site ne conserve que les résultats récents : la forme et les confrontations affichées partent du {d}.",cmperr:"Comparaison indisponible pour l'instant.",fw:"V",fd:"N",fl:"D",today:"Aujourd'hui",tom:"Demain",yes:"Hier",all:"Tous les jours",days:["lun.","mar.","mer.","jeu.","ven.","sam.","dim."],sp:{all:"Tous les sports",foot:"Football",basket:"Basket",hockey:"Hockey",baseball:"Baseball",nfl:"Foot US"},
 st:{all:"Tous",up:"À venir",live:"En cours",end:"Terminés",off:"Reportés / annulés"},comp:"Toutes les compétitions",fav:"Mes favoris",q:"Rechercher une équipe, un match, une compétition",ph:"Ex. : Cameroun, PSG, Lakers, Premier League",reset:"Effacer",
 none:"Aucun match ne correspond à ces filtres.",raz:"Réinitialiser les filtres",n1:"1 match",nn:"{n} matchs",more:"Afficher {n} matchs de plus",ft:"Terminé",ko:"Commencé",wait:"Résultat après la mise à jour de nuit",tbc:"heure à fixer",
 x:{ppd:"Reporté",can:"Annulé",ab:"Arrêté",sus:"Suspendu"},pick:"Prono",ana:"analyse complète",won:"gagné",live:"Direct",night:"Mise à jour de nuit",teams:"Équipes",comps:"Compétitions",page:"fiche",
 fresh:"Calendrier mis à jour le {d} (une fois par nuit).",leg:"● Direct = pendant le match, le site relit le score chez ESPN chaque minute et l'affiche dès qu'ESPN le publie (parfois avec retard sur les petits championnats). ☾ = résultat ajouté à la mise à jour de nuit.",err:"Le calendrier n'a pas pu être chargé. Vérifie ta connexion puis recharge la page.",
 nofav:"Aucun favori pour l'instant : touche l'étoile ☆ sur la page d'une équipe ou d'une compétition.",loc:"heure locale",ref:"heure du Cameroun",alt:"Résultats dans la fenêtre du {a} au {b}."},
en:{tabt:"Show the standings",cj:"P",cdf:"+/-",cpt:"Pts",ceq:"Team",cmp:"Compare the two teams",tab:"Standings",rk:"Rank",pts:"Points",gp:"Games played",rec:"W - D - L",recw:"W - L",gf:"Goals for",ga:"Goals against",gd:"Difference",form:"Known results since {d}",home:"At home",away:"Away",h2h:"Known head-to-head",noh2h:"No head-to-head in the site's data since {d}.",nof:"no known result",notab:"No standings available for this competition.", cmpsrc:"Source: standings and results from the site's calendar (ESPN, 365scores), updated every night. The site only keeps recent results: form and head-to-head shown here start on {d}.",cmperr:"Comparison unavailable for now.",fw:"W",fd:"D",fl:"L",today:"Today",tom:"Tomorrow",yes:"Yesterday",all:"All days",days:["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],sp:{all:"All sports",foot:"Football",basket:"Basketball",hockey:"Hockey",baseball:"Baseball",nfl:"NFL"},
 st:{all:"All",up:"Upcoming",live:"In play",end:"Finished",off:"Postponed / cancelled"},comp:"All competitions",fav:"My favourites",q:"Search for a team, a game or a competition",ph:"e.g. Cameroon, PSG, Lakers, Premier League",reset:"Clear",
 none:"No game matches these filters.",raz:"Reset filters",n1:"1 game",nn:"{n} games",more:"Show {n} more games",ft:"Full time",ko:"Started",wait:"Result after the nightly update",tbc:"time TBC",
 x:{ppd:"Postponed",can:"Cancelled",ab:"Abandoned",sus:"Suspended"},pick:"Pick",ana:"full analysis",won:"won",live:"Live",night:"Nightly update",teams:"Teams",comps:"Competitions",page:"page",
 fresh:"Fixtures updated on {d} (once a night).",leg:"● Live = during the game, the site re-reads the score from ESPN every minute and shows it as soon as ESPN publishes it (sometimes late for smaller leagues). ☾ = result added by the nightly update.",err:"The fixtures could not be loaded. Check your connection and reload the page.",
 nofav:"No favourites yet: tap the star ☆ on a team or competition page.",loc:"your time",ref:"Cameroon time",alt:"Games from {a} to {b}."},
es:{tabt:"Ver la clasificación",cj:"PJ",cdf:"+/-",cpt:"Pts",ceq:"Equipo",cmp:"Comparar los dos equipos",tab:"Clasificación",rk:"Puesto",pts:"Puntos",gp:"Partidos jugados",rec:"G - E - P",recw:"G - P",gf:"Goles a favor",ga:"Goles en contra",gd:"Diferencia",form:"Resultados conocidos desde el {d}",home:"En casa",away:"Fuera",h2h:"Enfrentamientos conocidos",noh2h:"Ningún enfrentamiento en los datos del sitio desde el {d}.",nof:"ningún resultado conocido",notab:"No hay clasificación disponible para esta competición.", cmpsrc:"Fuente: clasificación y resultados del calendario del sitio (ESPN, 365scores), actualizados cada noche. El sitio solo conserva los resultados recientes: la forma y los enfrentamientos mostrados empiezan el {d}.",cmperr:"Comparación no disponible por ahora.",fw:"G",fd:"E",fl:"P",today:"Hoy",tom:"Mañana",yes:"Ayer",all:"Todos los días",days:["lun","mar","mié","jue","vie","sáb","dom"],sp:{all:"Todos los deportes",foot:"Fútbol",basket:"Baloncesto",hockey:"Hockey",baseball:"Béisbol",nfl:"NFL"},
 st:{all:"Todos",up:"Próximos",live:"En juego",end:"Terminados",off:"Aplazados / cancelados"},comp:"Todas las competiciones",fav:"Mis favoritos",q:"Buscar un equipo, un partido o una competición",ph:"Ej.: Camerún, PSG, Lakers, Premier League",reset:"Borrar",
 none:"Ningún partido coincide con estos filtros.",raz:"Restablecer filtros",n1:"1 partido",nn:"{n} partidos",more:"Mostrar {n} partidos más",ft:"Final",ko:"Empezado",wait:"Resultado tras la actualización nocturna",tbc:"hora por confirmar",
 x:{ppd:"Aplazado",can:"Cancelado",ab:"Suspendido definitivamente",sus:"Suspendido"},pick:"Pronóstico",ana:"análisis completo",won:"acertado",live:"En directo",night:"Actualización nocturna",teams:"Equipos",comps:"Competiciones",page:"ficha",
 fresh:"Calendario actualizado el {d} (una vez cada noche).",leg:"● En directo = durante el partido, el sitio vuelve a leer el marcador de ESPN cada minuto y lo muestra en cuanto ESPN lo publica (a veces con retraso en ligas pequeñas). ☾ = resultado añadido en la actualización nocturna.",err:"No se pudo cargar el calendario. Comprueba tu conexión y recarga la página.",
 nofav:"Todavía no tienes favoritos: toca la estrella ☆ en la página de un equipo o de una competición.",loc:"hora local",ref:"hora de Camerún",alt:"Partidos del {a} al {b}."},
ar:{tabt:"عرض الترتيب",cj:"لعب",cdf:"+/-",cpt:"نقاط",ceq:"الفريق",cmp:"مقارنة الفريقين",tab:"الترتيب",rk:"المركز",pts:"النقاط",gp:"المباريات",rec:"ف - ت - خ",recw:"ف - خ",gf:"الأهداف المسجلة",ga:"الأهداف المستقبلة",gd:"الفارق",form:"النتائج المعروفة منذ {d}",home:"على أرضه",away:"خارج أرضه",h2h:"المواجهات المعروفة",noh2h:"لا توجد مواجهة في بيانات الموقع منذ {d}.",nof:"لا نتيجة معروفة",notab:"لا يوجد ترتيب متاح لهذه المسابقة.", cmpsrc:"المصدر: ترتيب ونتائج جدول الموقع (ESPN و365scores)، تُحدَّث كل ليلة. يحتفظ الموقع بالنتائج الحديثة فقط: الأداء والمواجهات المعروضة تبدأ من {d}.",cmperr:"المقارنة غير متاحة حاليًا.",fw:"ف",fd:"ت",fl:"خ",today:"اليوم",tom:"غدًا",yes:"أمس",all:"كل الأيام",days:["الاثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت","الأحد"],sp:{all:"كل الرياضات",foot:"كرة القدم",basket:"كرة السلة",hockey:"الهوكي",baseball:"البيسبول",nfl:"كرة القدم الأمريكية"},
 st:{all:"الكل",up:"القادمة",live:"جارية",end:"انتهت",off:"مؤجلة / ملغاة"},comp:"كل المسابقات",fav:"المفضلة",q:"ابحث عن فريق أو مباراة أو مسابقة",ph:"مثال: الكاميرون، باريس، ليكرز",reset:"مسح",
 none:"لا توجد مباراة تطابق هذه الاختيارات.",raz:"إعادة ضبط الاختيارات",n1:"مباراة واحدة",nn:"{n} مباراة",more:"عرض {n} مباراة أخرى",ft:"انتهت",ko:"بدأت",wait:"النتيجة بعد التحديث الليلي",tbc:"التوقيت لم يُحدد",
 x:{ppd:"مؤجلة",can:"ملغاة",ab:"أُوقفت",sus:"معلّقة"},pick:"التوقع",ana:"التحليل الكامل",won:"صحيح",live:"مباشر",night:"تحديث ليلي",teams:"الفرق",comps:"المسابقات",page:"الصفحة",
 fresh:"آخر تحديث للجدول: {d} (مرة كل ليلة).",leg:"● مباشر = أثناء المباراة يقرأ الموقع النتيجة من ESPN كل دقيقة ويعرضها فور نشرها (قد تتأخر في الدوريات الصغيرة). ☾ = النتيجة تُضاف في التحديث الليلي.",err:"تعذّر تحميل الجدول. تحقق من الاتصال ثم أعد تحميل الصفحة.",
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
/* ---- pronostics calcules : 9 modeles fixes, traduits ici pour l'espagnol et l'arabe (modele inconnu = texte anglais) */
var PK={es:[[/^Under ([\d.,]+) goals$/,"Menos de $1 goles"],[/^Over ([\d.,]+) goals$/,"Más de $1 goles"],[/^Both teams to score$/,"Ambos equipos marcan"],[/^Both teams to score: No$/,"No marcan los dos equipos"],
 [/^(.+) to win \(incl\. overtime\)$/,"Victoria de $1 (prórroga incluida)"],[/^(.+) to win$/,"Victoria de $1"],[/^(.+) or draw$/,"$1 o empate"],[/^(.+) to score$/,"$1 marca al menos un gol"]],
ar:[[/^Under ([\d.,]+) goals$/,"أقل من $1 أهداف"],[/^Over ([\d.,]+) goals$/,"أكثر من $1 أهداف"],[/^Both teams to score$/,"كلا الفريقين يسجل"],[/^Both teams to score: No$/,"لن يسجل الفريقان معًا"],
 [/^(.+) to win \(incl\. overtime\)$/,"فوز $1 (شاملًا الوقت الإضافي)"],[/^(.+) to win$/,"فوز $1"],[/^(.+) or draw$/,"$1 أو التعادل"],[/^(.+) to score$/,"$1 يسجل هدفًا على الأقل"]]};
function pickL(e){if(LG==="fr")return e.pf||e.pe;var s=e.pe||"",L=PK[LG];if(!s||!L)return s;
 for(var i=0;i<L.length;i++){var m=L[i][0].exec(s);if(m){var x=m[1]||"";if(LG==="ar"&&DATA.ar&&isNaN(parseFloat(x)))x=(x===e.h?tn(e,"h"):x===e.a?tn(e,"a"):x);return L[i][1].replace("$1",x);}}return s;}
/* ---- etat */
var OPEN={};
var DATA=null,EV=[],CP=[],S={day:"",sp:"all",c:"",st:"all",q:"",fav:false},LIVE={},SHOWN=80,TODAY="",timer=null,AUTO="";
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
/* ---- rendu */
function chip(txt,on,fn,cls){var b=el("button","cx-chip"+(on?" on":"")+(cls?" "+cls:""),txt);b.type="button";b.setAttribute("aria-pressed",on?"true":"false");b.addEventListener("click",fn);return b;}
function dayLabel(k){var a=k.split("-"),ts=Date.UTC(+a[0],+a[1]-1,+a[2],12),t0=TODAY.split("-"),d=Math.round((ts-Date.UTC(+t0[0],+t0[1]-1,+t0[2],12))/864e5);
 if(d===0)return T.today;if(d===1)return T.tom;if(d===-1)return T.yes;var w=(new Date(ts).getUTCDay()+6)%7;return T.days[w]+" "+p2(+a[2])+"/"+p2(+a[1]);}
function setUrl(){var q=[];if(S.q)q.push("q="+encodeURIComponent(S.q));if(S.c)q.push("c="+encodeURIComponent(S.c));if(S.day&&S.day!==TODAY)q.push("j="+S.day);if(S.sp!=="all")q.push("s="+S.sp);if(S.st!=="all")q.push("st="+S.st);if(S.fav)q.push("fav=1");
 var m=/[?&](tz=[^&#]+)/.exec(location.search);if(m)q.push(m[1]);try{history.replaceState(null,"",location.pathname+(q.length?"?"+q.join("&"):""));}catch(e){}}
function filters(){var F=R.querySelector(".cx-f");F.textContent="";
 var days={},now=Date.now();EV.forEach(function(e){days[e.dk]=(days[e.dk]||0)+1;});
 var dr=el("div","cx-days");dr.setAttribute("role","group");dr.setAttribute("aria-label",T.all);
 dr.appendChild(chip(T.all,S.day==="all",function(){S.day="all";AUTO="";go();}));
 Object.keys(days).sort().forEach(function(k){var b=chip(dayLabel(k),S.day===k,function(){S.day=k;AUTO="";go();});if(k===TODAY)b.classList.add("today");b.appendChild(el("i",null,days[k]));dr.appendChild(b);});
 F.appendChild(dr);
 var r2=el("div","cx-row"),sps={};CP.forEach(function(c){sps[c.s]=1;});
 ["all","foot","basket","hockey","baseball","nfl"].forEach(function(k){if(k!=="all"&&!sps[k])return;r2.appendChild(chip(T.sp[k],S.sp===k,function(){S.sp=k;if(S.c&&k!=="all"){var c=CP.filter(function(x){return x.k===S.c;})[0];if(c&&c.s!==k)S.c="";}go();}));});
 F.appendChild(r2);
 var r3=el("div","cx-row"),sel=el("select","cx-sel");sel.setAttribute("aria-label",T.comp);var o0=el("option",null,T.comp);o0.value="";sel.appendChild(o0);
 CP.filter(function(c){return c.n_ev&&(S.sp==="all"||c.s===S.sp);}).sort(function(a,b){return nm(a.n).localeCompare(nm(b.n));}).forEach(function(c){var o=el("option",null,nm(c.n)+" ("+c.n_ev+")");o.value=c.k;if(c.k===S.c)o.selected=true;sel.appendChild(o);});
 sel.addEventListener("change",function(){S.c=sel.value;if(S.c)wide();else narrow();go();});r3.appendChild(sel);
 r3.appendChild(chip("★ "+T.fav,S.fav,function(){S.fav=!S.fav;go();},"fav"));F.appendChild(r3);
 var r4=el("div","cx-row");r4.setAttribute("role","group");["all","up","live","end","off"].forEach(function(k){r4.appendChild(chip(T.st[k],S.st===k,function(){S.st=k;go();}));});F.appendChild(r4);
 var on=dr.querySelector(".on");if(on&&dr.scrollTo){var x=on.offsetLeft-dr.clientWidth/2+on.clientWidth/2;dr.scrollLeft=Math.max(0,LG==="ar"?-Math.abs(x):x);if(on.scrollIntoView&&LG==="ar")on.scrollIntoView({block:"nearest",inline:"center"});}}
function mark(c){var s=el("span","cx-lg");if(c.i){var im=el("img");im.src=c.i;im.alt="";im.width=24;im.height=24;im.loading="lazy";im.decoding="async";im.onerror=function(){s.textContent="";};s.appendChild(im);}return s;}
function row(e,c,now){var st=status(e,now),lv=LIVE[e.id],p=parts(e.ts,TZ),r=el("div","cx-r "+st+(e.ok?" ok":""));
 var t=el("span","cx-t");t.appendChild(el("b",null,e.tb?"–":hm(p)));if(S.day==="all"||S.q)t.appendChild(el("small",null,p2(p.d)+"/"+p2(p.m)));if(e.tb)t.title=T.tbc;r.appendChild(t);
 var m=el("span","cx-m"),b=el("b");b.appendChild(el("bdi",null,tn(e,"h")));b.appendChild(D.createTextNode(" – "));b.appendChild(el("bdi",null,tn(e,"a")));m.appendChild(b);
 var sub=el("small");if(e.r)sub.appendChild(D.createTextNode(e.r+" · "));
 if(e.x){sub.appendChild(D.createTextNode(T.x[e.x]||e.x));}
 else if(e.u&&(e.u[LG]||e.u.en||e.u.fr)){var a=el("a",null,T.ana+" →");a.href=e.u[LG]||e.u.en||e.u.fr;if(!e.u[LG])a.setAttribute("hreflang",e.u.en?"en":"fr");sub.appendChild(a);}
 else{var pk=pickL(e);if(pk){sub.appendChild(D.createTextNode(T.pick+" : "));sub.appendChild(el("em",null,pk));if(e.c&&!e.fs)sub.appendChild(D.createTextNode(" · "+e.c+" %"));}
  else if(e.tb)sub.appendChild(D.createTextNode(T.tbc));}
 if(!e.x&&!e.fs&&(st==="wait"||(st==="live"&&!(lv&&lv.o)&&!e.l))){if(sub.childNodes.length)sub.appendChild(D.createTextNode(" · "));sub.appendChild(el("i",null,T.wait));}
 if(sub.childNodes.length)m.appendChild(sub);r.appendChild(m);
 var s=el("span","cx-s");
 if(st==="off")s.appendChild(el("span","cx-b off",T.x[e.x]||e.x));
 else if(e.fs){s.appendChild(el("b",null,e.fs));s.appendChild(el("small",null,e.ok?"✓ "+T.won:T.ft));}
 else if(lv&&lv.o&&(lv.s==="in"||lv.s==="post"||lv.k)){s.appendChild(el("b",null,lv.o[0]+"-"+lv.o[1]));s.appendChild(el("span","cx-b "+(st==="live"?"live":"ft"),st==="live"?(lv.c||T.live):T.ft));}
 else if(st==="live")s.appendChild(el("span","cx-b ko",T.ko));
 else if(st==="wait")s.appendChild(el("span","cx-b wt","☾"));
 else if(e.l)s.appendChild(el("span","cx-src lv","●"));else s.appendChild(el("span","cx-src","☾"));
 if(st==="up")s.title=e.l?T.live:T.night;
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
function draw(){var L=R.querySelector(".cx-list"),now=Date.now(),mt=matcher(S.q),fk=S.fav?favKeys():null,out=[],byc={};
 EV.forEach(function(e){var c=CP[e.ci];
  if(S.sp!=="all"&&c.s!==S.sp)return;if(S.c&&c.k!==S.c)return;
  if(S.day!=="all"&&e.dk!==S.day)return;
  if(S.st!=="all"){var st=status(e,now);if(S.st==="end"?(st!=="end"&&st!=="wait"):st!==S.st)return;}
  if(fk&&!fk["c:"+c.k]&&!fk["t:"+e.hk]&&!fk["t:"+e.ak]&&!fk["t:"+e.hk2]&&!fk["t:"+e.ak2])return;
  if(mt&&!mt(e.hay)&&!mt(c.hl))return;out.push(e);});
 if(S.day==="all")out.sort(function(a,b){var pa=a.dk<TODAY?1:0,pb=b.dk<TODAY?1:0;return pa-pb||(pa?b.ts-a.ts:a.ts-b.ts)||a.ci-b.ci;});
 L.textContent="";hits(mt);
 if(S.c){for(var ti=0;ti<CP.length;ti++)if(CP[ti].k===S.c){L.appendChild(tabView(CP[ti]));break;}}
 var cnt=R.querySelector(".cx-n");cnt.textContent=out.length===1?T.n1:T.nn.replace("{n}",out.length);
 if(!out.length){var p=el("div","cx-empty",(S.fav&&!fk.n)?T.nofav:T.none+" ");var b=el("button",null,T.raz);b.type="button";b.addEventListener("click",function(){S={day:TODAY,sp:"all",c:"",st:"all",q:"",fav:false};AUTO="";R.querySelector(".cx-q").value="";R.querySelector(".cx-qr").hidden=true;go();});p.appendChild(b);L.appendChild(p);return;}
 var multi=S.day==="all",shown=out.slice(0,SHOWN),last="",box=null,lastDay="";
 shown.forEach(function(e){var c=CP[e.ci];
  if(multi&&e.dk!==lastDay){lastDay=e.dk;last="";L.appendChild(el("h3","cx-day",dayLabel(e.dk)));}
  if(c.k!==last){last=c.k;var h=el("h4","cx-c");h.appendChild(mark(c));var u=c.u&&(c.u[LG]||c.u.en||c.u.fr),t;if(u){t=el("a",null,nm(c.n));t.href=u;if(!c.u[LG])t.setAttribute("hreflang",c.u.en?"en":"fr");}else t=el("span",null,nm(c.n));h.appendChild(t);
   var hs=c.n_lv?(c.n_lv===c.n_ev?1:2):0;if(hs!==2)h.appendChild(el("span","cx-src"+(hs?" lv":""),hs?"● "+T.live:"☾ "+T.night));L.appendChild(h);box=el("div","cx-box");L.appendChild(box);}
  box.appendChild(row(e,c,now));});
 if(out.length>SHOWN){var mb=el("button","cx-more",T.more.replace("{n}",Math.min(80,out.length-SHOWN)));mb.type="button";mb.addEventListener("click",function(){SHOWN+=80;draw();});L.appendChild(mb);}}
function go(){SHOWN=80;filters();draw();setUrl();}
function init(j){DATA=j;CP=j.comps||[];var now=Date.now();TODAY=dkey(parts(now,TZ));
 CP.forEach(function(c){c.hay=nz([c.n.fr,c.n.en,c.n.es,c.n.ar,c.k.replace(/-/g," ")].join(" "));c.hl=nz(nm(c.n)+" "+c.k.replace(/-/g," "));c.n_ev=0;c.n_lv=0;});
 (j.teams||[]).forEach(function(t){t.hay=nz([t.n.fr,t.n.en,t.n.ar].join(" "));if(t.n.ar){if(t.n.fr)ARN[nz(t.n.fr)]=t.n.ar;if(t.n.en)ARN[nz(t.n.en)]=t.n.ar;}if(t.n.fr&&t.n.en)FRT[nz(t.n.en)]=t.n.fr;});
 for(var ak in (j.ar||{}))ARN[nz(ak)]=j.ar[ak];
 EV=(j.ev||[]).map(function(a){var e={ci:a[0],ts:Date.parse(a[1]+":00+01:00"),h:a[2],a:a[3],id:a[4]};var o=a[5]||{};for(var k in o)e[k]=o[k];
  var c=CP[e.ci];e.l=(c.l&&/^\d+$/.test(e.id))?c.l:"";c.n_ev++;if(e.l)c.n_lv++;if(e.hf)FRN[nz(e.h)]=e.hf;if(e.af)FRN[nz(e.a)]=e.af;e.dk=dkey(parts(e.ts,TZ));e.hk=nz(e.hf||e.h);e.ak=nz(e.af||e.a);e.hk2=nz(e.h);e.ak2=nz(e.a);
  e.hay=nz([e.h,e.a,e.hf,e.af,j.ar&&j.ar[e.hf||e.h],j.ar&&j.ar[e.af||e.a]].join(" "));return e;}).sort(function(a,b){return a.ts-b.ts||a.ci-b.ci;});
 var q=location.search,m;S.day=TODAY;
 if((m=/[?&]q=([^&#]*)/.exec(q)))S.q=decodeURIComponent(m[1].replace(/\+/g," "));if((m=/[?&]c=([^&#]*)/.exec(q)))S.c=decodeURIComponent(m[1]);
 if((m=/[?&]j=(\d{4}-\d\d-\d\d|all)/.exec(q)))S.day=m[1];if((m=/[?&]s=([a-z]+)/.exec(q))&&T.sp[m[1]])S.sp=m[1];if((m=/[?&]st=([a-z]+)/.exec(q))&&T.st[m[1]])S.st=m[1];if(/[?&]fav=1/.test(q))S.fav=true;
 if(S.c&&!CP.some(function(c){return c.k===S.c;}))S.c="";
 if((S.q||S.c)&&!/[?&]j=/.test(q))wide();
 var qi=R.querySelector(".cx-q"),rz=R.querySelector(".cx-qr");qi.value=S.q;rz.hidden=!S.q;var tq=null;
 function setQ(v){S.q=v;rz.hidden=!v;if(v)wide();else narrow();go();}
 qi.addEventListener("input",function(){clearTimeout(tq);tq=setTimeout(function(){setQ(qi.value.trim());},160);});
 qi.addEventListener("keydown",function(ev){if(ev.key==="Escape"){qi.value="";setQ("");}});
 rz.addEventListener("click",function(){qi.value="";setQ("");qi.focus();});
 var f=R.querySelector(".cx-fresh"),mj=(j.maj||"").split(/[- :]/);if(f&&mj.length>=5){var ts=Date.parse(mj[0]+"-"+mj[1]+"-"+mj[2]+"T"+mj[3]+":"+mj[4]+":00+01:00"),p=parts(ts,TZ);
  f.textContent=T.fresh.replace("{d}",p2(p.d)+"/"+p2(p.m)+" "+hm(p)+" ("+(TZ==="Africa/Douala"?T.ref:T.loc)+")")+" "+T.leg;}
 R.classList.add("ready");filters();draw();poll();timer=setInterval(function(){poll();if(dkey(parts(Date.now(),TZ))!==TODAY){TODAY=dkey(parts(Date.now(),TZ));filters();}draw();},60000);
 D.addEventListener("visibilitychange",function(){if(!D.hidden)poll();});
 D.addEventListener("click",function(ev){var a=ev.target.closest&&ev.target.closest("a[data-cx-c]");if(!a)return;ev.preventDefault();S.c=a.getAttribute("data-cx-c");S.q="";qi.value="";rz.hidden=true;wide();go();R.scrollIntoView({behavior:"smooth",block:"start"});});}
fetch(R.getAttribute("data-src")).then(function(r){if(!r.ok)throw 0;return r.json();}).then(init).catch(function(){var L=R.querySelector(".cx-list");L.textContent="";L.appendChild(el("div","cx-empty",T.err));});
})();
