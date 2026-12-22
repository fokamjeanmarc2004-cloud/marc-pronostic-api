/* Cousin Marc - ux.js (22/12/2026) : heures dans le fuseau du navigateur, favoris sans inscription, barre basse mobile,
   proposition de langue (sans redirection) et alertes dans le site (reglages locaux).
   Sans dependance. Sans JavaScript, le site reste lisible : heures du Cameroun, boutons favoris masques. */
(function(){
"use strict";
var D=document,H=D.documentElement,LG=(H.getAttribute("lang")||"fr").slice(0,2);
var T={
fr:{today:"Aujourd'hui",tomorrow:"Demain",zl:"(heure locale)",barl:"Heures affichées à ton heure locale ({z}{o}).",barr:"Heures affichées à l'heure du Cameroun (UTC+1).",toref:"Voir l'heure du Cameroun",toloc:"Voir mon heure",refl:"Heure du Cameroun",
 add:"Ajouter aux favoris",on:"Dans mes favoris",rm:"Retirer des favoris",favs:"Mes favoris",manage:"Gérer",close:"Fermer",team:"Équipe",comp:"Compétition",added:"Ajouté à tes favoris",removed:"Retiré de tes favoris",
 empty:"Aucun favori pour l'instant. Touche l'étoile ☆ sur la page d'une équipe ou d'une compétition pour la retrouver ici, sur ce téléphone.",browse:"Voir les compétitions",comps:"competitions.html",
 nostore:"Ton navigateur ne permet pas d'enregistrer des favoris (navigation privée ou stockage désactivé).",rmx:"Retirer"},
en:{today:"Today",tomorrow:"Tomorrow",zl:"(your time)",barl:"Times shown in your local time ({z}{o}).",barr:"Times shown in Cameroon time (UTC+1).",toref:"Show Cameroon time",toloc:"Show my time",refl:"Cameroon time",
 add:"Add to favourites",on:"In my favourites",rm:"Remove from favourites",favs:"My favourites",manage:"Manage",close:"Close",team:"Team",comp:"Competition",added:"Added to your favourites",removed:"Removed from your favourites",
 empty:"No favourites yet. Tap the star ☆ on a team or competition page to find it here, on this phone.",browse:"Browse competitions",comps:"all-competitions.html",
 nostore:"Your browser cannot save favourites (private browsing or storage turned off).",rmx:"Remove"},
es:{today:"Hoy",tomorrow:"Mañana",zl:"(hora local)",barl:"Horas mostradas en tu hora local ({z}{o}).",barr:"Horas mostradas en hora de Camerún (UTC+1).",toref:"Ver hora de Camerún",toloc:"Ver mi hora",refl:"Hora de Camerún",
 add:"Añadir a favoritos",on:"En mis favoritos",rm:"Quitar de favoritos",favs:"Mis favoritos",manage:"Gestionar",close:"Cerrar",team:"Equipo",comp:"Competición",added:"Añadido a tus favoritos",removed:"Quitado de tus favoritos",
 empty:"Todavía no tienes favoritos. Toca la estrella ☆ en la página de un equipo o de una competición para encontrarla aquí, en este teléfono.",browse:"Ver las competiciones",comps:"calendario.html",
 nostore:"Tu navegador no permite guardar favoritos (navegación privada o almacenamiento desactivado).",rmx:"Quitar"},
ar:{today:"اليوم",tomorrow:"غدًا",zl:"(بتوقيتك المحلي)",barl:"الأوقات معروضة بتوقيتك المحلي ({z}{o}).",barr:"الأوقات معروضة بتوقيت الكاميرون (UTC+1).",toref:"عرض توقيت الكاميرون",toloc:"عرض توقيتي",refl:"توقيت الكاميرون",
 add:"أضف إلى المفضلة",on:"في المفضلة",rm:"إزالة من المفضلة",favs:"المفضلة",manage:"إدارة",close:"إغلاق",team:"فريق",comp:"مسابقة",added:"أُضيف إلى المفضلة",removed:"أُزيل من المفضلة",
 empty:"لا توجد عناصر مفضلة بعد. المس النجمة ☆ في صفحة فريق أو مسابقة لتجدها هنا على هذا الهاتف.",browse:"عرض المسابقات",comps:"calendar-ar.html",
 nostore:"متصفحك لا يسمح بحفظ المفضلة (تصفح خاص أو تخزين معطّل).",rmx:"إزالة"}
};
var N={
fr:{d:["lundi","mardi","mercredi","jeudi","vendredi","samedi","dimanche"],m:["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]},
en:{d:["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],m:["January","February","March","April","May","June","July","August","September","October","November","December"]},
es:{d:["lunes","martes","miércoles","jueves","viernes","sábado","domingo"],m:["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]},
ar:{d:["الاثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت","الأحد"],m:["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]}
};
var L=T[LG]||T.fr,NM=N[LG]||N.fr;
function all(s,r){return [].slice.call((r||D).querySelectorAll(s));}
function el(tag,cls,txt){var e=D.createElement(tag);if(cls)e.className=cls;if(txt!=null)e.textContent=txt;return e;}

/* ---------- stockage local (peut etre indisponible : navigation privee, WebView) ---------- */
var ST=null;
try{var k="__cm_t";localStorage.setItem(k,"1");localStorage.removeItem(k);ST=localStorage;}catch(e){ST=null;}
function get(k,d){try{var v=ST&&ST.getItem(k);return v?JSON.parse(v):d;}catch(e){return d;}}
function put(k,v){try{if(ST){ST.setItem(k,JSON.stringify(v));return true;}}catch(e){}return false;}

var toastT=null,TO=null;
function toast(msg){if(!TO){TO=el("div","cmtoast");TO.setAttribute("role","status");TO.setAttribute("aria-live","polite");D.body.appendChild(TO);}
 TO.textContent=msg;TO.classList.add("on");clearTimeout(toastT);toastT=setTimeout(function(){TO.classList.remove("on");},2200);}

/* ---------- 1. heures locales ---------- */
var REF="Africa/Douala",QTZ=null,FMT={},OK=!!(window.Intl&&Intl.DateTimeFormat&&Intl.DateTimeFormat.prototype.formatToParts);
(function(){var m=/[?&]tz=([^&#]+)/.exec(location.search);if(!m||!OK)return;try{var z=decodeURIComponent(m[1]);new Intl.DateTimeFormat("en",{timeZone:z});QTZ=z;}catch(e){}})();
var WD={Mon:0,Tue:1,Wed:2,Thu:3,Fri:4,Sat:5,Sun:6};
function parts(ts,tz){var key=tz||"_",f=FMT[key];
 if(!f){var o={hourCycle:"h23",hour12:false,year:"numeric",month:"numeric",day:"numeric",hour:"numeric",minute:"numeric",weekday:"short"};if(tz)o.timeZone=tz;f=FMT[key]=new Intl.DateTimeFormat("en-US",o);}
 var r={};f.formatToParts(new Date(ts)).forEach(function(p){r[p.type]=p.value;});
 return {y:+r.year,m:+r.month,d:+r.day,h:(+r.hour)%24,i:+r.minute,w:WD[r.weekday]};}
function p2(n){return (n<10?"0":"")+n;}
function cap(s){return s.charAt(0).toUpperCase()+s.slice(1);}
function dayn(p){return Date.UTC(p.y,p.m-1,p.d)/864e5;}
function fmt(tpl,ts,tz,loc){var p=parts(ts,tz),diff=dayn(p)-dayn(parts(Date.now(),tz));
 return tpl.replace(/%([AaWdDmBYHhMXZ])/g,function(_,c){switch(c){
  case "A":return NM.d[p.w];case "a":return NM.d[p.w].slice(0,3);case "W":return cap(NM.d[p.w]);
  case "d":return p.d;case "D":return p2(p.d);case "m":return p2(p.m);case "B":return NM.m[p.m-1];case "Y":return p.y;
  case "H":return p2(p.h);case "h":return p.h;case "M":return p2(p.i);
  case "X":return diff===0?L.today:diff===1?L.tomorrow:cap(NM.d[p.w])+" "+p.d+" "+NM.m[p.m-1];
  case "Z":return loc?L.zl:"";}return "";});}
function same(ts){var a=parts(ts,REF),b=parts(ts,QTZ);return a.y===b.y&&a.m===b.m&&a.d===b.d&&a.h===b.h&&a.i===b.i;}
function utcOff(){var t=Math.floor(Date.now()/6e4)*6e4,p=parts(t,QTZ),o=Math.round((Date.UTC(p.y,p.m-1,p.d,p.h,p.i)-t)/6e4),s=o<0?"-":"+";o=Math.abs(o);
 return "UTC"+s+Math.floor(o/60)+(o%60?":"+p2(o%60):"");}
function zname(){try{var z=QTZ||Intl.DateTimeFormat().resolvedOptions().timeZone||"";z=z.split("/").pop().replace(/_/g," ");return z&&z!=="UTC"?z+", ":"";}catch(e){return "";}}
var TPL={c:"%a. %D/%m<b>%hh%M</b>",ce:"%a %D/%m<b>%H:%M</b>",m:"%d %B · %H:%M",me:"%B %d · %H:%M",hz:"%H:%M %Z"};
function tsOf(t){var v=t.getAttribute("datetime")||"";if(!/(Z|[+-]\d\d:\d\d)$/.test(v))v+="+01:00";return Date.parse(v);}
var LT=[],MODE=get("cm_tz","loc")==="ref"?"ref":"loc",BAR=null,LASTDAY=null;
function bar(show){
 if(!show){if(BAR)BAR.hidden=true;return;}
 if(!BAR){var f=null;LT.some(function(t){if(t.offsetParent!==null){f=t;return true;}return false;});
  BAR=el("p","tzbar");BAR.setAttribute("role","note");
  if(f){var host=f.closest(".wrap")||f.closest("section")||D.querySelector("main")||D.body,blk=f;
   while(blk.parentNode&&blk.parentNode!==host)blk=blk.parentNode;host.insertBefore(BAR,blk.parentNode===host?blk:host.firstChild);}
  else{var m=D.querySelector("main")||D.body;m.insertBefore(BAR,m.firstChild);}}
 BAR.hidden=false;BAR.textContent="";var loc=MODE!=="ref";
 var sp=el("span"),tx=loc?L.barl:L.barr,i=tx.indexOf("{z}{o}");sp.appendChild(D.createTextNode("\uD83D\uDD52 "+(i>-1?tx.slice(0,i):tx)));
 if(i>-1){var z=el("bdi",null,zname()+utcOff());z.setAttribute("dir","ltr");sp.appendChild(z);sp.appendChild(D.createTextNode(tx.slice(i+6)));}
 BAR.appendChild(sp);
 var b=el("button",null,loc?L.toref:L.toloc);b.type="button";
 b.addEventListener("click",function(){MODE=loc?"ref":"loc";put("cm_tz",MODE);render();BAR.querySelector("button").focus();});
 BAR.appendChild(b);}
function render(){
 if(!OK||!LT.length)return;var diff=false;
 LT.forEach(function(t){if(t._o==null)t._o=t.innerHTML;var ts=tsOf(t);if(isNaN(ts))return;
  var tpl=t.getAttribute("data-f")||"";tpl=TPL[tpl]||tpl;var sm=same(ts);if(!sm)diff=true;
  try{if(!sm&&MODE!=="ref"){t.innerHTML=fmt(tpl,ts,QTZ,true);t.title=L.refl+" : "+fmt("%D/%m %H:%M",ts,REF,false);t.classList.add("lt-loc");}
  else{t.innerHTML=tpl.indexOf("%X")>-1?fmt(tpl,ts,REF,false):t._o;t.removeAttribute("title");t.classList.remove("lt-loc");}}catch(e){t.innerHTML=t._o;}});
 H.classList.toggle("tz-loc",diff&&MODE!=="ref");bar(diff);LASTDAY=dayn(parts(Date.now(),QTZ));}
function initTimes(){LT=all("time.lt[datetime]");if(!LT.length||!OK)return;render();
 setInterval(function(){if(dayn(parts(Date.now(),QTZ))!==LASTDAY)render();},60000);
 D.addEventListener("visibilitychange",function(){if(!D.hidden&&dayn(parts(Date.now(),QTZ))!==LASTDAY)render();});}

/* ---------- 2. favoris ---------- */
var FK="cm_favs_v1",SH=null,LASTF=null;
function favs(){var v=get(FK,[]);return Array.isArray(v)?v.filter(function(x){return x&&x.k&&x.n&&x.u;}):[];}
function pick(o){o=o||{};return o[LG]||o.en||o.fr||"";}
function isFav(k){return favs().some(function(x){return x.k===k;});}
function dat(b){if(b._d===undefined){try{b._d=JSON.parse(b.getAttribute("data-fav"));}catch(e){b._d=null;}}return b._d;}
function toggle(d){var a=favs(),i=-1;a.forEach(function(x,j){if(x.k===d.k)i=j;});
 if(!ST){toast(L.nostore);return;}
 if(i>-1)a.splice(i,1);else{a.unshift({k:d.k,t:d.t,n:d.n,u:d.u,i:d.i||""});a=a.slice(0,60);}
 if(!put(FK,a)){toast(L.nostore);return;}
 try{sessionStorage.removeItem("cm_al_ev");}catch(e){}refresh();toast(i>-1?L.removed:L.added);if(AEV!==undefined)alertStart();}
function refresh(){var a=favs();
 all(".favbtn").forEach(function(b){var d=dat(b);if(!d)return;b.hidden=false;var on=a.some(function(x){return x.k===d.k;});
  b.setAttribute("aria-pressed",on?"true":"false");b.classList.toggle("on",on);var s=b.querySelector("span");if(s)s.textContent=on?L.on:L.add;b.title=on?L.rm:L.add;});
 all(".bn-n").forEach(function(n){n.hidden=!a.length;n.textContent=a.length>9?"9+":String(a.length);});
 all("[data-favstrip]").forEach(function(s){strip(s,a);});
 if(SH&&SH.classList.contains("open"))fill();}
function icon(f){if(f.i){var im=el("img");im.src=f.i;im.alt="";im.width=28;im.height=28;im.loading="lazy";im.decoding="async";return im;}
 var s=el("span","fs-ph",f.t==="t"?"⚽":"★");s.setAttribute("aria-hidden","true");return s;}
function link(f){var a=el("a"),u=f.u||{},href=u[LG]||u.en||u.fr;a.href=href;var hl=u[LG]?"":(u.en?"en":"fr");if(hl&&hl!==LG)a.setAttribute("hreflang",hl);return a;}
function strip(s,a){s.textContent="";if(!a.length){s.hidden=true;return;}s.hidden=false;
 var h=el("h2",null,"\u2605 "+L.favs),b=el("button",null,L.manage);b.type="button";b.addEventListener("click",function(){openSheet(b);});h.appendChild(b);s.appendChild(h);
 var c=el("div","favchips");a.forEach(function(f){var l=link(f);l.appendChild(icon(f));l.appendChild(el("span",null,pick(f.n)));c.appendChild(l);});s.appendChild(c);}
function fill(){var body=SH.querySelector(".fs-body");body.textContent="";var a=favs();
 if(!ST){body.appendChild(el("p","fs-empty",L.nostore));}
 if(!a.length){var p=el("p","fs-empty",L.empty+" ");var g=el("a",null,L.browse);g.href=L.comps;p.appendChild(g);body.appendChild(p);if(ST)alertSettings(body);return;}
 var ul=el("ul","fs-list");a.forEach(function(f){var li=el("li"),l=link(f),tx=el("span");l.appendChild(icon(f));
  tx.appendChild(el("b",null,pick(f.n)));tx.appendChild(el("small",null,f.t==="t"?L.team:L.comp));l.appendChild(tx);li.appendChild(l);
  var x=el("button",null,"\u2715");x.type="button";x.setAttribute("aria-label",L.rmx+" : "+pick(f.n));
  x.addEventListener("click",function(){var idx=[].indexOf.call(ul.children,li);toggle(f);var bs=SH.querySelectorAll(".fs-list button");(bs[Math.min(idx,bs.length-1)]||SH.querySelector(".fs-x")).focus();});
  li.appendChild(x);ul.appendChild(li);});body.appendChild(ul);if(ST)alertSettings(body);}
function focusables(){return all("a[href],button:not([disabled])",SH).filter(function(e){return e.offsetParent!==null;});}
function openSheet(from){LASTF=from||D.activeElement;
 if(!SH){SH=el("div","favsheet");SH.innerHTML='<div class="fs-mask"></div><div class="fs-panel" role="dialog" aria-modal="true" aria-labelledby="fs-t"><div class="fs-head"><h2 id="fs-t"></h2><button type="button" class="fs-x">\u00d7</button></div><div class="fs-body"></div></div>';
  D.body.appendChild(SH);SH.querySelector(".fs-mask").addEventListener("click",closeSheet);SH.querySelector(".fs-x").addEventListener("click",closeSheet);
  SH.addEventListener("keydown",function(e){if(e.key==="Escape"){e.preventDefault();closeSheet();return;}
   if(e.key==="Tab"){var f=focusables();if(!f.length)return;var a=f[0],z=f[f.length-1];
    if(e.shiftKey&&D.activeElement===a){e.preventDefault();z.focus();}else if(!e.shiftKey&&D.activeElement===z){e.preventDefault();a.focus();}}});}
 SH.querySelector("#fs-t").textContent=L.favs;SH.querySelector(".fs-x").setAttribute("aria-label",L.close);
 fill();SH.classList.add("open");H.classList.add("fs-open");D.body.style.overflow="hidden";all(".bn-fav").forEach(function(b){b.classList.add("on");b.setAttribute("aria-expanded","true");});
 SH.querySelector(".fs-x").focus();}
function closeSheet(){if(!SH)return;SH.classList.remove("open");H.classList.remove("fs-open");D.body.style.overflow="";
 all(".bn-fav").forEach(function(b){b.classList.remove("on");b.setAttribute("aria-expanded","false");});
 if(LASTF&&LASTF.focus&&D.body.contains(LASTF))LASTF.focus();}
function initFavs(){
 D.addEventListener("click",function(e){var t=e.target.closest&&e.target.closest(".favbtn,.bn-fav");if(!t)return;
  e.preventDefault();if(t.classList.contains("bn-fav")){openSheet(t);return;}var d=dat(t);if(d)toggle(d);});
 window.addEventListener("storage",function(e){if(e.key===FK)refresh();});
 refresh();
 if(location.hash==="#favoris")openSheet();}

/* ---------- 3. barre basse : se retire quand le clavier est ouvert ou quand la barre panier est visible ---------- */
function initBar(){if(!D.querySelector(".bnav"))return;
 D.addEventListener("focusin",function(e){var t=e.target;if(t&&/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)&&!/^(button|checkbox|radio|submit)$/.test(t.type||""))H.classList.add("kb");});
 D.addEventListener("focusout",function(){setTimeout(function(){var a=D.activeElement;if(!a||!/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName))H.classList.remove("kb");},60);});
 var c=D.getElementById("shcart");
 if(c&&window.MutationObserver){var up=function(){H.classList.toggle("cart-on",c.classList.contains("on"));};up();new MutationObserver(up).observe(c,{attributes:true,attributeFilter:["class"]});}}

/* ---------- 4. langue : simple proposition, jamais de redirection automatique (chaque adresse reste indexable) ; le choix manuel est memorise ---------- */
var LK="cm_lang",LS={fr:{t:"Cette page existe en français.",go:"Lire en français",no:"Rester ici"},en:{t:"This page is available in English.",go:"Read in English",no:"Stay here"},
 es:{t:"Esta página está disponible en español.",go:"Leer en español",no:"Quedarme aquí"},ar:{t:"هذه الصفحة متوفرة بالعربية.",go:"اقرأ بالعربية",no:"البقاء هنا"}};
function altUrl(l){var e=D.querySelector('link[rel="alternate"][hreflang="'+l+'"]');if(!e)return "";var h=e.getAttribute("href")||"";
 if(/^https?:/.test(h)&&!/^(www\.)?cousinmarc-pronostic\.com$/.test(location.hostname))h=h.replace(/^https?:\/\/[^/]+\//,"/")||"/";return h;}
function browserLang(){var a=(navigator.languages&&navigator.languages.length?navigator.languages:[navigator.language||""]);
 for(var i=0;i<a.length;i++){var c=(a[i]||"").slice(0,2).toLowerCase();if(LS[c])return c;}return "";}
function initLang(){
 D.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest(".langmenu a,.langrow a.langlink");if(!a)return;
  var c=(a.getAttribute("lang")||a.textContent||"").trim().slice(0,2).toLowerCase();if(LS[c])put(LK,c);});
 var pref=get(LK,"")||browserLang();if(!pref||pref===LG||!LS[pref])return;var u=altUrl(pref);if(!u)return;
 var b=el("div","langsug");b.setAttribute("role","region");b.setAttribute("lang",pref);b.setAttribute("dir",pref==="ar"?"rtl":"ltr");b.setAttribute("aria-label",LS[pref].t);
 b.appendChild(el("span",null,LS[pref].t));var go=el("a",null,LS[pref].go);go.href=u;go.setAttribute("hreflang",pref);go.addEventListener("click",function(){put(LK,pref);});b.appendChild(go);
 var no=el("button",null,(LS[LG]||LS.fr).no);no.type="button";no.setAttribute("lang",LG);no.addEventListener("click",function(){put(LK,LG);b.remove();});b.appendChild(no);
 var nav=D.querySelector("nav.top");if(nav&&nav.parentNode)nav.parentNode.insertBefore(b,nav.nextSibling);else D.body.insertBefore(b,D.body.firstChild);}

/* ---------- 5. alertes dans le site : reglages locaux, favoris seulement, aucune inscription (ni push, ni SMS, ni e-mail) ---------- */
var AK="cm_alerts_v1",ASK="cm_al_seen",AT={
fr:{h:"Alertes dans le site",on:"Activer les alertes pour mes favoris",pre:"15 minutes avant le coup d'envoi",ko:"Au coup d'envoi",res:"Buts et score final, quand le direct existe",
 note:"Les alertes s'affichent ici, dans le site, tant qu'il est ouvert. Rien à installer, aucune inscription, aucun SMS, e-mail ni notification push. Les scores en direct n'existent que pour les compétitions marquées « Direct » dans le calendrier ; les autres résultats arrivent à la mise à jour de nuit.",
 need:"Ajoute d'abord une équipe ou une compétition à tes favoris.",tpre:"Dans {n} min",tko:"Coup d'envoi",tsc:"Score",tft:"Terminé",see:"Voir le calendrier",cal:"calendrier.html",x:"Fermer l'alerte"},
en:{h:"In-site alerts",on:"Turn on alerts for my favourites",pre:"15 minutes before kick-off",ko:"At kick-off",res:"Goals and final score, when live data exists",
 note:"Alerts show up here, on the site, while it is open. Nothing to install, no sign-up, no SMS, email or push notification. Live scores only exist for competitions marked \u201cLive\u201d in the calendar; other results arrive with the nightly update.",
 need:"First add a team or a competition to your favourites.",tpre:"In {n} min",tko:"Kick-off",tsc:"Score",tft:"Full time",see:"Open the calendar",cal:"fixtures.html",x:"Close alert"},
es:{h:"Alertas en el sitio",on:"Activar alertas para mis favoritos",pre:"15 minutos antes del inicio",ko:"Al inicio del partido",res:"Goles y resultado final, cuando hay directo",
 note:"Las alertas aparecen aquí, en el sitio, mientras está abierto. Nada que instalar, sin registro, sin SMS, correo ni notificaciones push. El marcador en directo solo existe para las competiciones marcadas «En directo» en el calendario; los demás resultados llegan con la actualización nocturna.",
 need:"Primero añade un equipo o una competición a tus favoritos.",tpre:"En {n} min",tko:"Empieza el partido",tsc:"Marcador",tft:"Final",see:"Ver el calendario",cal:"calendario.html",x:"Cerrar alerta"},
ar:{h:"تنبيهات داخل الموقع",on:"تفعيل التنبيهات لمفضلتي",pre:"قبل البداية بـ 15 دقيقة",ko:"عند صافرة البداية",res:"الأهداف والنتيجة النهائية عند توفر البث المباشر للنتائج",
 note:"تظهر التنبيهات هنا داخل الموقع ما دام مفتوحًا. لا تثبيت ولا تسجيل ولا رسائل نصية أو بريد أو إشعارات. النتائج المباشرة متوفرة فقط للمسابقات المعلّمة بـ «مباشر» في الجدول؛ بقية النتائج تصل في التحديث الليلي.",
 need:"أضف أولًا فريقًا أو مسابقة إلى المفضلة.",tpre:"بعد {n} دقيقة",tko:"انطلقت المباراة",tsc:"النتيجة",tft:"انتهت",see:"فتح الجدول",cal:"calendar-ar.html",x:"إغلاق التنبيه"}},A=AT[LG]||AT.fr;
function acfg(){var c=get(AK,null);if(!c||typeof c!=="object")c={on:false,pre:true,ko:true,res:true};return c;}
function nzs(s){return (s||"").toString().normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9\u0600-\u06ff]+/g," ").trim();}
function alertBox(){var b=D.querySelector(".cmalerts");if(!b){b=el("div","cmalerts");b.setAttribute("role","status");b.setAttribute("aria-live","polite");D.body.appendChild(b);}return b;}
function alertShow(kind,title,text){var b=alertBox(),c=el("div","cmalert "+kind),tx=el("div");tx.appendChild(el("b",null,title));tx.appendChild(el("span",null,text));c.appendChild(tx);
 var a=el("a",null,A.see);a.href=A.cal+"?fav=1";c.appendChild(a);var x=el("button",null,"\u00d7");x.type="button";x.setAttribute("aria-label",A.x);x.addEventListener("click",function(){c.remove();});c.appendChild(x);
 b.appendChild(c);while(b.children.length>3)b.removeChild(b.firstChild);setTimeout(function(){if(c.parentNode)c.remove();},20000);}
function alertSettings(body){var c=acfg(),n=favs().length,s=el("section","fs-al");s.appendChild(el("h3",null,"\uD83D\uDD14 "+A.h));
 function row(key,label,sub){var l=el("label","fs-ck"+(sub?" sub":"")),i=el("input");i.type="checkbox";i.checked=!!c[key];i.disabled=(sub&&!c.on)||(!n&&key==="on");
  i.addEventListener("change",function(){var k=acfg();k[key]=i.checked;if(!put(AK,k)){toast(L.nostore);i.checked=!i.checked;return;}fill();if(key==="on"&&i.checked)alertStart();});l.appendChild(i);l.appendChild(el("span",null,label));s.appendChild(l);}
 row("on",A.on);row("pre",A.pre,1);row("ko",A.ko,1);row("res",A.res,1);
 if(!n)s.appendChild(el("p","fs-note",A.need));s.appendChild(el("p","fs-note",A.note));body.appendChild(s);}
var AEV=null,ACP=null,ATM=null,ALV={};
function teamName(e,side){var n=e[side],f=e[side+"f"];return LG==="fr"?(f||n):n;}
function alertData(cb){var now=Date.now();
 try{var c=JSON.parse(sessionStorage.getItem("cm_al_ev")||"null");if(c&&now-c.t<18e5){cb(c.ev);return;}}catch(e){}
 fetch("cal-data.json").then(function(r){return r.ok?r.json():null;}).then(function(j){if(!j)return;var a=favs(),ck={},tk={};
  a.forEach(function(x){if(x.t==="t"){var n=x.n||{};[n.fr,n.en,n.es].forEach(function(v){if(v)tk[nzs(v)]=1;});}else ck[x.k]=1;});
  var ev=[];(j.ev||[]).forEach(function(r){var c=j.comps[r[0]],o=r[5]||{},ts=Date.parse(r[1]+":00+01:00");if(o.x||o.fs||ts<now-4*36e5||ts>now+30*36e5)return;
   if(!ck["c:"+c.k]&&!tk[nzs(r[2])]&&!tk[nzs(r[3])]&&!tk[nzs(o.hf)]&&!tk[nzs(o.af)])return;ev.push({id:r[4],ts:ts,h:r[2],a:r[3],hf:o.hf,af:o.af,l:(c.l&&/^\d+$/.test(r[4]))?c.l:""});});
  try{sessionStorage.setItem("cm_al_ev",JSON.stringify({t:now,ev:ev}));}catch(e){}cb(ev);}).catch(function(){});}
function etDay(ts){try{var p=parts(ts,"America/New_York");return ""+p.y+p2(p.m)+p2(p.d);}catch(e){var d=new Date(ts-5*36e5);return ""+d.getUTCFullYear()+p2(d.getUTCMonth()+1)+p2(d.getUTCDate());}}
function alertTick(){var c=acfg();if(!c.on||!AEV||D.hidden)return;var now=Date.now(),seen=get(ASK,{}),ch=false,live=[];
 AEV.forEach(function(e){var s=seen[e.id]||(seen[e.id]={t:e.ts}),nm=teamName(e,"h")+" \u2013 "+teamName(e,"a"),dm=Math.ceil((e.ts-now)/6e4);
  if(c.pre&&!s.p&&dm>0&&dm<=15){s.p=1;ch=true;alertShow("pre",A.tpre.replace("{n}",dm),nm);}
  if(c.ko&&!s.k&&now>=e.ts&&now-e.ts<10*6e4){s.k=1;s.p=1;ch=true;alertShow("ko",A.tko,nm);}
  if(c.res&&e.l&&!s.f&&now>=e.ts&&now-e.ts<5*36e5)live.push(e);});
 if(ch)put(ASK,seen);
 if(live.length){var q=live.slice(0,20).map(function(e){return e.l+"|"+e.id+"|"+etDay(e.ts);}).sort();
  fetch("/api/live?q="+encodeURIComponent(q.join(","))).then(function(r){return r.ok?r.json():{};}).then(function(j){var sn=get(ASK,{}),c2=false;
   live.forEach(function(e){var v=j&&j[e.id];if(!v||!v.o)return;var s=sn[e.id]||(sn[e.id]={t:e.ts}),sc=v.o[0]+"-"+v.o[1],nm=teamName(e,"h")+" "+sc+" "+teamName(e,"a");
    if((v.k||v.s==="post")&&!s.f){s.f=1;s.s=sc;c2=true;alertShow("ft",A.tft,nm);}
    else if(v.s==="in"&&s.s!==sc){var first=s.s===undefined;s.s=sc;c2=true;if(!first)alertShow("sc",A.tsc+(v.c?" ("+v.c+")":""),nm);}});
   if(c2)put(ASK,sn);}).catch(function(){});}}
function alertStart(){var c=acfg();clearInterval(ATM);if(!c.on||!favs().length||!window.fetch){AEV=null;return;}
 var seen=get(ASK,{}),now=Date.now(),k,n=0;for(k in seen){if(!seen[k]||now-(seen[k].t||0)>3*864e5){delete seen[k];n++;}}if(n)put(ASK,seen);
 alertData(function(ev){AEV=ev;if(!ev.length)return;alertTick();clearInterval(ATM);ATM=setInterval(alertTick,60000);});}
function initAlerts(){alertStart();D.addEventListener("visibilitychange",function(){if(!D.hidden)alertTick();});
 window.addEventListener("storage",function(e){if(e.key===FK){try{sessionStorage.removeItem("cm_al_ev");}catch(x){}}});}

function init(){try{initTimes();}catch(e){}try{initFavs();}catch(e){}try{initBar();}catch(e){}try{initLang();}catch(e){}try{initAlerts();}catch(e){}}
if(D.readyState==="loading")D.addEventListener("DOMContentLoaded",init);else init();
})();
