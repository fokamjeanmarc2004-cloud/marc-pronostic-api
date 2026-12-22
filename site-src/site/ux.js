/* Cousin Marc - ux.js (22/12/2026) : heures dans le fuseau du navigateur, favoris sans inscription, barre basse mobile.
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
 empty:"Todavía no tienes favoritos. Toca la estrella ☆ en la página de un equipo o de una competición para encontrarla aquí, en este teléfono.",browse:"Ver las competiciones",comps:"all-competitions.html",
 nostore:"Tu navegador no permite guardar favoritos (navegación privada o almacenamiento desactivado).",rmx:"Quitar"},
ar:{today:"اليوم",tomorrow:"غدًا",zl:"(بتوقيتك المحلي)",barl:"الأوقات معروضة بتوقيتك المحلي ({z}{o}).",barr:"الأوقات معروضة بتوقيت الكاميرون (UTC+1).",toref:"عرض توقيت الكاميرون",toloc:"عرض توقيتي",refl:"توقيت الكاميرون",
 add:"أضف إلى المفضلة",on:"في المفضلة",rm:"إزالة من المفضلة",favs:"المفضلة",manage:"إدارة",close:"إغلاق",team:"فريق",comp:"مسابقة",added:"أُضيف إلى المفضلة",removed:"أُزيل من المفضلة",
 empty:"لا توجد عناصر مفضلة بعد. المس النجمة ☆ في صفحة فريق أو مسابقة لتجدها هنا على هذا الهاتف.",browse:"عرض المسابقات",comps:"all-competitions.html",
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
 refresh();toast(i>-1?L.removed:L.added);}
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
 if(!a.length){var p=el("p","fs-empty",L.empty+" ");var g=el("a",null,L.browse);g.href=L.comps;p.appendChild(g);body.appendChild(p);return;}
 var ul=el("ul","fs-list");a.forEach(function(f){var li=el("li"),l=link(f),tx=el("span");l.appendChild(icon(f));
  tx.appendChild(el("b",null,pick(f.n)));tx.appendChild(el("small",null,f.t==="t"?L.team:L.comp));l.appendChild(tx);li.appendChild(l);
  var x=el("button",null,"\u2715");x.type="button";x.setAttribute("aria-label",L.rmx+" : "+pick(f.n));
  x.addEventListener("click",function(){var idx=[].indexOf.call(ul.children,li);toggle(f);var bs=SH.querySelectorAll(".fs-list button");(bs[Math.min(idx,bs.length-1)]||SH.querySelector(".fs-x")).focus();});
  li.appendChild(x);ul.appendChild(li);});body.appendChild(ul);}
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

function init(){try{initTimes();}catch(e){}try{initFavs();}catch(e){}try{initBar();}catch(e){}}
if(D.readyState==="loading")D.addEventListener("DOMContentLoaded",init);else init();
})();
