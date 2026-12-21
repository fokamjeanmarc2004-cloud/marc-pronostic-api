/* Boutique Cousin Marc Premium (21/12/2026) : panier « cm_cart » (même clé et même message Telegram que la boutique actuelle),
   fenêtres accessibles (panier, catégories), confirmation d'ajout dans le bouton Panier, bouton « retour » du téléphone qui ferme
   les fenêtres, barre d'achat des fiches. Les pages sont rendues par le générateur : ce script ne crée aucun contenu commercial. */
(function () {
  var el = document.getElementById("cmb-data"); if (!el) return;
  var D = JSON.parse(el.textContent), T = D.t, CLE = D.key;
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s).replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;"); };
  var livre = function (id) { return D.books.filter(function (b) { return b.id === id; })[0]; };
  var fmt = function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0"); };
  var fc = function (n) { return "<bdi>" + String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "\u202f") + "\u00a0FCFA</bdi>"; };   /* montant isolé (arabe) */
  var f = function (s, o) { return s.replace(/\{(\w)\}/g, function (_, k) { return o[k]; }); };
  var nL = function (n) { return n + " " + (n > 1 ? T.bookn : T.book1); };
  var I = { plus: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
    ok: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12.5 4.2 4.2L19 7"/></svg>',
    panier: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4h2.2l2.1 11.2a1.6 1.6 0 0 0 1.6 1.3h8.3a1.6 1.6 0 0 0 1.6-1.2L20.5 8H6.1"/><circle cx="9.5" cy="20" r="1.3"/><circle cx="17" cy="20" r="1.3"/></svg>' };

  function annoncer(txt) { var z = $(".tiroir.on .sr[role=status]") || $("#sr-annonce"); if (!z) return; z.textContent = ""; setTimeout(function () { z.textContent = txt; }, 60); }
  /* panier : seuls les livres « dispo » sont gardés, sans doublon (comme la boutique actuelle) */
  function lire() {
    try { return JSON.parse(sessionStorage.getItem(CLE) || "[]").filter(function (id, i, a) { var b = livre(id); return b && b.status === "dispo" && a.indexOf(id) === i; }); }
    catch (e) { return panier || []; }
  }
  var panier = lire();
  function garder() { try { sessionStorage.setItem(CLE, JSON.stringify(panier)); } catch (e) {} }
  /* message Telegram : même format que la boutique actuelle (titre dans la langue de la page) */
  function message() {
    var l = [D.msg], t = 0;
    panier.forEach(function (id) { var b = livre(id); t += b.prix; l.push("- " + b.titre + " (" + fmt(b.prix) + " FCFA)"); });
    l.push(D.tot + " : " + fmt(t) + " FCFA", D.fmtl + " : PDF");
    return l.join("\n");
  }
  function total() { return panier.reduce(function (s, id) { return s + livre(id).prix; }, 0); }
  function rendre() {
    var t = 0, u = 0, h = "";
    panier.forEach(function (id) {
      var b = livre(id); t += b.prix; u += b.usd;
      h += '<li class="ligne"><img src="boutique/m/livre-cv-' + b.id + '.webp" alt="" width="54" height="72" loading="lazy"><div><b>' + esc(b.titre) + '</b><span class="cmx-num">' + fc(b.prix) + '</span></div><button type="button" data-del="' + b.id + '" aria-label="' + esc(f(T.remove_a, { t: b.titre })) + '">' + T.remove + '</button></li>';
    });
    var vide = panier.length === 0, Lg = $("#t-lignes");
    if (Lg) Lg.innerHTML = vide ? '<div class="vide">' + I.panier + '<p>' + T.empty + '</p><p class="petit">' + T.empty2 + '</p><a class="b b-or" href="' + D.shop + '">' + T.see + '</a></div>' : '<ul class="liste">' + h + '</ul>';
    var Pf = $("#tiroir .t-pied"); if (Pf) Pf.hidden = vide;
    var To = $("#t-total"); if (To) To.innerHTML = '<span>' + T.total + '</span><span class="cmx-num">' + fc(t) + '<small>' + f(T.crypto, { u: u }) + '</small></span>';
    var G = $("#t-go"); if (G) { G.href = D.tg + "?text=" + encodeURIComponent(message()); G.toggleAttribute("aria-disabled", vide); }
    var hT = $("#t-titre"); if (hT) hT.innerHTML = T.ctitle + (vide ? "" : ' <span class="cmx-num">(' + panier.length + ')</span>');
    document.documentElement.setAttribute("data-panier-n", panier.length);
    $$("[data-n]").forEach(function (e) { e.textContent = panier.length; e.setAttribute("data-v", panier.length); });
    $$(".btn-panier,.barre-tel .pan,.mini-pan").forEach(function (e) { e.setAttribute("aria-label", T.cart + ", " + nL(panier.length)); });
    $$("[data-add]").forEach(function (btn) {
      var id = btn.getAttribute("data-add"), b = livre(id), on = panier.indexOf(id) > -1; if (!b) return;
      btn.classList.toggle("pris", on);
      btn.innerHTML = on ? I.ok + "<span>" + T.incart + "</span>" : I.plus + "<span>" + T.add + "</span>";
      btn.setAttribute("aria-label", f(on ? T.in_a : T.add_a, { t: b.titre }));
    });
    var tc = document.getElementById("topcart"); if (tc) { tc.hidden = vide; var sp = tc.querySelector("span"); if (sp) sp.textContent = panier.length; }
  }
  var minuteur;
  function confirmer(b, btn) {
    annoncer(f(T.ann_add, { t: b.titre, n: nL(panier.length) }));
    if (btn) { btn.classList.remove("vient-b"); void btn.offsetWidth; btn.classList.add("vient-b"); }
    var c = $$(".btn-panier,.barre-tel .pan,.mini-pan");
    c.forEach(function (p) { p.classList.remove("vient"); void p.offsetWidth; p.classList.add("vient"); });
    clearTimeout(minuteur); minuteur = setTimeout(function () { c.forEach(function (p) { p.classList.remove("vient"); }); }, 2600);
  }

  /* fenêtres */
  var retourFocus = null, JETON = String(Math.random()).slice(2);
  var aMoi = function () { return !!(history.state && history.state.cmFenetre === JETON); };
  if (history.state && history.state.cmFenetre) { try { history.replaceState(null, ""); } catch (e) {} }
  function focusables(t) { return $$('a[href],button:not([disabled]),input:not([disabled]),[tabindex]:not([tabindex="-1"])', t).filter(function (x) { return x.offsetParent !== null; }); }
  function visible(x) { return x && document.contains(x) && x.offsetParent !== null && getComputedStyle(x).visibility !== "hidden"; }
  function inerte(on) { $$("body > *").forEach(function (x) { if (!x.classList.contains("cmx-fen") || !x.querySelector(".tiroir")) x.inert = on; }); }
  function ouvrir(sel, depuis) {
    var t = $(sel), v = $(".voile"); if (!t) return;
    $$(".tiroir.on").forEach(function (x) { if (x !== t) { x.classList.remove("on"); x.setAttribute("aria-hidden", "true"); } });
    if (!$(".tiroir.on")) retourFocus = depuis || document.activeElement;
    t.classList.add("on"); t.removeAttribute("aria-hidden"); v.classList.add("on");
    document.documentElement.classList.add("bloque"); inerte(true);
    if (!aMoi()) { try { history.pushState({ cmFenetre: JETON }, ""); } catch (e) {} }
    var fe = t.querySelector(".fermer"); if (fe) setTimeout(function () { fe.focus(); }, 30);
  }
  function fermer(parHistorique) {
    if (!$(".tiroir.on")) return;
    $$(".tiroir.on").forEach(function (x) { x.classList.remove("on"); x.setAttribute("aria-hidden", "true"); });
    $(".voile").classList.remove("on"); document.documentElement.classList.remove("bloque"); inerte(false);
    var cible = visible(retourFocus) ? retourFocus : ($(".achat [data-add]") || $("main"));
    if (cible) cible.focus();
    retourFocus = null;
    if (!parHistorique && aMoi()) history.back();
  }
  addEventListener("popstate", function () { if ($(".tiroir.on")) fermer(true); });
  addEventListener("pageshow", function (e) { if (!e.persisted) return; panier = lire(); fermer(true); if (history.state && history.state.cmFenetre) { try { history.replaceState(null, ""); } catch (x) {} } rendre(); if (majBarre) majBarre(); });

  document.addEventListener("click", function (e) {
    var a = e.target.closest("[data-add]");
    if (a) {
      var id = a.getAttribute("data-add"); panier = lire();
      if (panier.indexOf(id) > -1) { rendre(); ouvrir("#tiroir", a); return; }   /* déjà dans le panier : on ouvre le panier, on ne retire rien */
      panier.push(id); garder(); rendre(); confirmer(livre(id), a); return;
    }
    var d = e.target.closest("[data-del]");
    if (d) {
      var liste = $$("[data-del]"), pos = liste.indexOf(d), b = livre(d.getAttribute("data-del"));
      panier = lire().filter(function (x) { return x !== b.id; }); garder(); rendre();
      annoncer(f(T.ann_del, { t: b.titre }) + " " + (panier.length ? f(T.ann_tot, { p: fc(total()).replace(/<\/?bdi>/g, "") }) : T.ann_empty));
      var reste = $$("[data-del]"); (reste[Math.min(pos, reste.length - 1)] || $("#tiroir .vide a") || $("#tiroir .fermer")).focus();
      return;
    }
    var tc = e.target.closest("#topcart");                     /* icône panier du site : ouvre le panier sur place */
    if (tc && !(e.ctrlKey || e.metaKey || e.shiftKey)) { e.preventDefault(); panier = lire(); rendre(); ouvrir("#tiroir", tc); return; }
    if (e.target.closest("[data-panier]")) { panier = lire(); rendre(); ouvrir("#tiroir", e.target.closest("[data-panier]")); return; }
    if (e.target.closest("[data-rubs]")) { ouvrir("#feuille", e.target.closest("[data-rubs]")); return; }
    if (e.target.closest(".fermer") || e.target.classList.contains("voile")) { fermer(); return; }
    var g = e.target.closest("#t-go"); if (g && !panier.length) { e.preventDefault(); return; }
    var v = e.target.closest("[data-vue]");
    if (v) { $$("[data-vue]").forEach(function (x) { x.setAttribute("aria-pressed", x === v); }); var l = $(".vitrine .livre3d"); if (l) l.style.transform = v.getAttribute("data-vue") === "plat" ? "none" : ""; return; }
    var lien = e.target.closest(".tiroir a[href]");
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    if (lien && !g && aMoi()) { e.preventDefault(); fermer(true); location.replace(lien.href); }
  });
  document.addEventListener("keydown", function (e) {
    var t = $(".tiroir.on");
    if (e.key === "Escape" && t) { fermer(); return; }
    if (e.key === "Tab" && t) { var fo = focusables(t); if (!fo.length) return;
      if (e.shiftKey && document.activeElement === fo[0]) { e.preventDefault(); fo[fo.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === fo[fo.length - 1]) { e.preventDefault(); fo[0].focus(); } }
  });

  /* pied : rubriques repliées sur téléphone, ouvertes ailleurs */
  var pr = $(".pied-rubs"), grand = matchMedia("(min-width:761px)"), sm = pr && pr.querySelector("summary");
  if (pr) {
    var majPied = function () {
      pr.open = grand.matches; pr.classList.toggle("fixe", grand.matches);
      if (grand.matches) { sm.setAttribute("tabindex", "-1"); sm.setAttribute("role", "heading"); sm.setAttribute("aria-level", "2"); }
      else { sm.removeAttribute("tabindex"); sm.removeAttribute("role"); sm.removeAttribute("aria-level"); }
    };
    majPied(); if (grand.addEventListener) grand.addEventListener("change", majPied);
    sm.addEventListener("click", function (e) { if (grand.matches) e.preventDefault(); });
  }
  /* barre d'achat (fiche, formation) : visible une fois le bloc prix sorti de l'écran */
  var achat = $(".achat") || $("#cta2"), barre = $(".barre-achat"), majBarre = null;
  if (achat && barre) {
    majBarre = function () { var on = achat.getBoundingClientRect().bottom < 0; barre.classList.toggle("on", on); document.documentElement.classList.toggle("barre-achat-on", on); };
    addEventListener("scroll", majBarre, { passive: true }); addEventListener("resize", majBarre); majBarre();
  }
  /* onglets des rubriques : l'onglet actif reste visible */
  var oa = $(".onglet[aria-current]"); if (oa) { var bar = oa.parentNode, ref = oa.previousElementSibling || oa; bar.scrollLeft += ref.getBoundingClientRect().left - bar.getBoundingClientRect().left - 16; }
  rendre();
})();
