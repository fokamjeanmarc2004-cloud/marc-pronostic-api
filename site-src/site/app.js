(function(){
var T={"fr": {"inst": "📲 Installer l'appli", "ios": "Sur iPhone : touche Partager ⬆️ puis « Sur l'écran d'accueil ».", "later": "Plus tard", "votes": "votes", "vote1": "vote", "closed": "Votes fermés : le match a commencé.", "err": "Réessaie dans un instant.", "push": "Reçois une alerte quand mes pronos du jour et le code du jour sont en ligne.", "yes": "Oui", "no": "Plus tard", "ft": "Terminé", "ht": "Mi-temps"}, "en": {"inst": "📲 Install the app", "ios": "On iPhone: tap Share ⬆️ then \"Add to Home Screen\".", "later": "Later", "votes": "votes", "vote1": "vote", "closed": "Voting closed: the game has started.", "err": "Try again in a moment.", "push": "Get an alert when my daily picks and the booking code are online.", "yes": "Yes", "no": "Later", "ft": "Full time", "ht": "Half time"}, "es": {"inst": "📲 Instalar la app", "ios": "En iPhone: toca Compartir ⬆️ y luego «Añadir a pantalla de inicio».", "later": "Más tarde", "votes": "votos", "vote1": "voto", "closed": "Votación cerrada: el partido empezó.", "err": "Inténtalo de nuevo.", "push": "Recibe un aviso cuando mis pronósticos del día estén en línea.", "yes": "Sí", "no": "Más tarde", "ft": "Final", "ht": "Descanso"}, "ar": {"inst": "📲 ثبّت التطبيق", "ios": "على iPhone: اضغط مشاركة ⬆️ ثم «إضافة إلى الشاشة الرئيسية».", "later": "لاحقًا", "votes": "صوت", "vote1": "صوت", "closed": "التصويت مغلق: بدأت المباراة.", "err": "حاول مرة أخرى بعد قليل.", "push": "استلم تنبيهًا عند نشر توقعات اليوم.", "yes": "نعم", "no": "لاحقًا", "ft": "انتهت", "ht": "استراحة"}},APP="305653bb-3d42-470a-a673-57451d48f99d";var L=(document.documentElement.lang||"fr").slice(0,2),t=T[L]||T.fr;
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
})();