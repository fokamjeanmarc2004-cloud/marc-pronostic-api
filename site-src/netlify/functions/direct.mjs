// Page « Matchs en direct » : tous les matchs du jour (foot, basket, hockey, tennis), score en temps reel.
//   GET /api/direct?d=20261204  (jour, optionnel : aujourd'hui par defaut)
//   -> {t, d, lg:{code:{n,g}}, m:[{id, l, sp, k, s, c, p, h:{id,n,g,sc,ls,w}, a:{...}, ev:[{k:"g"|"r", m, tm, p, x}]}]}
// Source : tableaux des scores ESPN (gratuits, sans cle). Reponse en cache 20 s sur le CDN Netlify :
// quel que soit le nombre de visiteurs, ESPN n'est appele qu'une fois toutes les 20 s par jour demande.
import { json } from "../lib.mjs";

export const config = { path: "/api/direct" };
export const LEAGUES = ["uefa.champions", "uefa.europa", "uefa.europa.conf", "eng.1", "esp.1", "fra.1", "ita.1", "ger.1",
  "eng.2", "esp.2", "fra.2", "ita.2", "ger.2", "por.1", "ned.1", "ned.2", "tur.1", "bel.1", "sco.1", "ksa.1", "usa.1",
  "uefa.nations", "caf.nations_qual", "caf.nations", "caf.champions", "caf.confed", "fifa.friendly", "fifa.world", "fifa.worldq.uefa", "fifa.worldq.caf"]
  .map((x) => "soccer/" + x).concat(["basketball/nba", "basketball/wnba", "hockey/nhl", "tennis/atp", "tennis/wta"]);
const DAY = /^\d{8}$/;
const C20 = { "Netlify-CDN-Cache-Control": "public, s-maxage=20, stale-while-revalidate=20", "Netlify-Vary": "query", "Cache-Control": "no-cache" };

function side(c) {
  const t = c.team || {}, at = c.athlete || {};
  return { id: String(t.id || at.id || c.id || ""), n: t.shortDisplayName || t.displayName || at.shortName || at.displayName || "",
    g: t.logo || (at.flag || {}).href || "", sc: String(c.score ?? ""), w: c.winner ? 1 : 0,
    ls: (c.linescores || []).map((l) => (l.value == null ? "" : String(l.value).replace(/\.0$/, ""))) };
}

function one(league, e, comp) {
  const cs = comp.competitors || [];
  if (cs.length !== 2) return null;
  const h = cs.find((c) => c.homeAway === "home") || cs[0], a = cs.find((c) => c !== h);
  const st = comp.status || e.status || {}, ty = st.type || {};
  const ev = [];
  for (const d of comp.details || []) {
    const k = d.scoringPlay ? "g" : d.redCard ? "r" : "";
    if (!k) continue;
    ev.push({ k, m: (d.clock || {}).displayValue || "", tm: String((d.team || {}).id || ""), p: ((d.athletesInvolved || [])[0] || {}).shortName || "",
      x: d.ownGoal ? "csc" : d.penaltyKick ? "pen" : "" });
  }
  return { id: String(comp.id || e.id), l: league, sp: league.split("/")[0], k: comp.date || e.date, s: ty.state || "pre",
    c: ty.state === "pre" ? "" : (ty.shortDetail || ""), p: st.period || 0, clk: st.clock || 0,
    r: ((comp.round || {}).displayName) || ((comp.type || {}).text) || "",
    h: side(h), a: side(a), ev };
}

export function parseEvents(league, events) {
  const out = [];
  for (const e of events || []) {
    if (league.startsWith("tennis/")) {
      for (const g of e.groupings || []) {
        if (!/singles/i.test((g.grouping || {}).displayName || "")) continue;
        for (const c of g.competitions || []) { const x = one(league, e, c); if (x) { x.r = (e.shortName || e.name || "") + (x.r ? " · " + x.r : ""); out.push(x); } }
      }
      continue;
    }
    const x = one(league, e, (e.competitions || [])[0] || {});
    if (x) out.push(x);
  }
  return out;
}

export default async function handler(req) {
  let d = new URL(req.url).searchParams.get("d") || "";
  if (!DAY.test(d)) d = new Date().toISOString().slice(0, 10).replace(/-/g, "");
  const lg = {};
  const lists = await Promise.all(LEAGUES.map(async (l) => {
    try {
      const r = await fetch(`https://site.api.espn.com/apis/site/v2/sports/${l}/scoreboard?dates=${d}`, { signal: AbortSignal.timeout(6000) });
      if (!r.ok) return [];
      const j = await r.json();
      const L = (j.leagues || [])[0] || {};
      const ms = parseEvents(l, j.events);
      if (ms.length) lg[l] = { n: L.name || L.abbreviation || l, g: ((L.logos || [])[0] || {}).href || "" };
      return ms;
    } catch (e) { return []; }
  }));
  return json({ t: Date.now(), d, lg, m: lists.flat() }, 200, C20);
}
