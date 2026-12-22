(function(){
var T={"fr": {"inst": "📲 Installer l'appli", "ios": "Sur iPhone : touche Partager ⬆️ puis « Sur l'écran d'accueil ».", "later": "Plus tard", "votes": "votes", "vote1": "vote", "closed": "Votes fermés : le match a commencé.", "err": "Réessaie dans un instant.", "push": "Reçois une alerte quand mes pronos du jour et le code du jour sont en ligne.", "yes": "Oui", "no": "Plus tard", "ft": "Terminé", "ht": "Mi-temps", "qe": "Fin {o} QT", "qr": "{o} QT · {c}", "pe": "Fin {o} période", "pr": "{o} période · {c}", "ot": "Prol.", "so": "Tirs au but", "st": {"soon": "À venir", "go": "Commencé", "live": "En cours", "done": "Terminé", "ppd": "Reporté", "can": "Annulé", "sus": "Suspendu", "del": "Retardé", "tbc": "Score à confirmer"}, "pend": "⏳ Prono en attente de validation"}, "en": {"inst": "📲 Install the app", "ios": "On iPhone: tap Share ⬆️ then \"Add to Home Screen\".", "later": "Later", "votes": "votes", "vote1": "vote", "closed": "Voting closed: the game has started.", "err": "Try again in a moment.", "push": "Get an alert when my daily picks and the booking code are online.", "yes": "Yes", "no": "Later", "ft": "Full time", "ht": "Half time", "qe": "End Q{o}", "qr": "Q{o} · {c}", "pe": "End P{o}", "pr": "P{o} · {c}", "ot": "OT", "so": "Shootout", "st": {"soon": "Upcoming", "go": "Started", "live": "Live", "done": "Finished", "ppd": "Postponed", "can": "Cancelled", "sus": "Suspended", "del": "Delayed", "tbc": "Score to be confirmed"}, "pend": "⏳ Pick awaiting validation"}, "es": {"inst": "📲 Instalar la app", "ios": "En iPhone: toca Compartir ⬆️ y luego «Añadir a pantalla de inicio».", "later": "Más tarde", "votes": "votos", "vote1": "voto", "closed": "Votación cerrada: el partido empezó.", "err": "Inténtalo de nuevo.", "push": "Recibe un aviso cuando mis pronósticos del día estén en línea.", "yes": "Sí", "no": "Más tarde", "ft": "Final", "ht": "Descanso", "qe": "Fin {o} cuarto", "qr": "{o} cuarto · {c}", "pe": "Fin {o} periodo", "pr": "{o} periodo · {c}", "ot": "Prórroga", "so": "Penales", "st": {"soon": "Próximo", "go": "Comenzado", "live": "En juego", "done": "Finalizado", "ppd": "Aplazado", "can": "Cancelado", "sus": "Suspendido", "del": "Retrasado", "tbc": "Marcador por confirmar"}, "pend": "⏳ Pronóstico pendiente de validación"}, "ar": {"inst": "📲 ثبّت التطبيق", "ios": "على iPhone: اضغط مشاركة ⬆️ ثم «إضافة إلى الشاشة الرئيسية».", "later": "لاحقًا", "votes": "صوت", "vote1": "صوت", "closed": "التصويت مغلق: بدأت المباراة.", "err": "حاول مرة أخرى بعد قليل.", "push": "استلم تنبيهًا عند نشر توقعات اليوم.", "yes": "نعم", "no": "لاحقًا", "ft": "انتهت", "ht": "استراحة", "qe": "نهاية الربع {o}", "qr": "الربع {o} · {c}", "pe": "نهاية الفترة {o}", "pr": "الفترة {o} · {c}", "ot": "وقت إضافي", "so": "ركلات الترجيح", "st": {"soon": "قادمة", "go": "بدأت", "live": "جارية", "done": "انتهت", "ppd": "مؤجلة", "can": "ملغاة", "sus": "معلّقة", "del": "متأخرة", "tbc": "النتيجة قيد التأكيد"}, "pend": "⏳ التوقع بانتظار التحقق"}},APP="305653bb-3d42-470a-a673-57451d48f99d";var L=(document.documentElement.lang||"fr").slice(0,2),t=T[L]||T.fr;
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
/* ---- Score et statut en direct (ESPN via /api/live) : le badge suit le score, jamais de verdict de pari invente */
(function(){
 var KN={STATUS_POSTPONED:"ppd",STATUS_CANCELED:"can",STATUS_CANCELLED:"can",STATUS_FORFEIT:"can",STATUS_SUSPENDED:"sus",STATUS_ABANDONED:"sus",STATUS_DELAYED:"del",STATUS_RAIN_DELAY:"del"};
 var card=function(e){return e&&e.closest?e.closest(".mcard"):null};
 var setSt=function(c,k){if(!c||!t.st)return;var b=c.querySelector(".mstatus[data-st]");if(!b)return;
  if(b.getAttribute("data-st")!==k){b.setAttribute("data-st",k);b.className="mstatus "+k;b.textContent=t.st[k]||""}
  var p=c.querySelector(".mpend");if(k==="done"){if(!p){p=document.createElement("p");p.className="mpend";p.textContent=t.pend;var mp=c.querySelector(".mpick");if(mp)mp.parentNode.insertBefore(p,mp.nextSibling);else c.appendChild(p)}}else if(p)p.remove()};
 var regroup=function(){var up=document.querySelector("[data-hup]"),rc=document.querySelector("[data-hrec]");if(!up||!rc)return;
  [].slice.call(up.children).forEach(function(c){var b=c.querySelector(".mstatus[data-st]");if(b&&b.getAttribute("data-st")!=="soon")rc.insertBefore(c,rc.firstChild)});
  rc.parentNode.hidden=!rc.children.length};
 var loc=function(c,sp){c=String(c||"").trim();if(!c)return"";if(/^(HT|Halftime)$/i.test(c))return t.ht;if(sp==="soccer"||!t.qe)return c;
  var fem=sp==="hockey",E=fem?t.pe:t.qe,R=fem?t.pr:t.qr,o=function(n){n=+n;return L==="fr"?(n===1?(fem?"1re":"1er"):n+"e"):L==="es"?n+".º":String(n)},m;
  if(/^SO$|shoot/i.test(c))return t.so;
  m=c.match(/^End of (?:the )?(\d)(?:st|nd|rd|th)(?: (?:Quarter|Qtr|Period))?$/i);if(m)return E.replace("{o}",o(m[1]));
  m=c.match(/^(\d{1,2}:\d{2}|\d{1,2}\.\d)\s*-\s*(\d)(?:st|nd|rd|th)(?: (?:Quarter|Qtr|Period))?$/i);if(m)return R.replace("{o}",o(m[2])).replace("{c}",m[1]);
  m=c.match(/^(\d)(?:st|nd|rd|th)(?: (?:Quarter|Qtr|Period))?$/i);if(m)return R.replace("{o}",o(m[1])).replace(" · {c}","");
  m=c.match(/^(?:(\d{1,2}:\d{2}|\d{1,2}\.\d)\s*-\s*)?(?:End of )?\d?OT$/i);if(m)return t.ot+(m[1]?" · "+m[1]:"");
  return c};
 var clock=function(){var n=Date.now();[].forEach.call(document.querySelectorAll(".mcard[data-ko]"),function(c){if(c.getAttribute("data-lv"))return;
  var b=c.querySelector(".mstatus[data-st]");if(!b)return;var s=b.getAttribute("data-st");if(s!=="soon"&&s!=="go"&&s!=="tbc")return;
  var k=+c.getAttribute("data-ko");if(k)setSt(c,n<k?"soon":(n<k+5*36e5?"go":"tbc"))});regroup()};
 clock();setInterval(clock,6e4);
 var els=[].slice.call(document.querySelectorAll(".mteams[data-live]"));if(!els.length||!window.fetch)return;
 var act=function(){var n=Date.now();return els.filter(function(e){var k=+e.getAttribute("data-ko");return n>k-6e5&&n<k+36*36e5&&!e.getAttribute("data-done")})};
 var tick=function(){var a=act();if(!a.length)return;if(document.hidden){setTimeout(tick,15e3);return}
  var q=a.map(function(e){return e.getAttribute("data-live").split("|").slice(0,3).join("|")});
  q=q.filter(function(x,i){return q.indexOf(x)===i}).slice(0,20).join(",");
  fetch("/api/live?q="+encodeURIComponent(q)).then(function(r){return r.ok?r.json():{}}).then(function(o){
   a.forEach(function(e){var p=e.getAttribute("data-live").split("|"),g=o[p[1]],c=card(e),x;if(!g)return;
    x=KN[g.n];var v=e.querySelector(".mvs"),ko=+e.getAttribute("data-ko");
    if(x){if(c)c.setAttribute("data-lv","1");setSt(c,x);if(x==="ppd"||x==="can")e.setAttribute("data-done","1");return}
    if(g.s==="pre"){if(Date.now()>ko+9e5&&c){c.setAttribute("data-lv","1");setSt(c,"del")}return}
    var fin=g.s==="post";if(c)c.setAttribute("data-lv","1");
    if(fin&&g.k===false){setSt(c,"tbc");return}
    setSt(c,fin?"done":"live");
    var h=g.sc[p[3]],w=g.sc[p[4]];
    if(v&&h!=null&&w!=null&&h!==""&&w!==""){v.className="mvs sc "+g.s;v.textContent=h+" - "+w;var sm=document.createElement("small");sm.textContent=fin?t.ft:loc(g.c,p[0].split("/")[0]);v.appendChild(sm)}
    if(fin)e.setAttribute("data-done","1")});regroup()}).catch(function(){}).then(function(){setTimeout(tick,45e3)})};
 tick()})();
})();