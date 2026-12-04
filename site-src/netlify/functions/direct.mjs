// Page « Matchs en direct » : tous les matchs du jour des grands championnats, score en temps reel.
//   GET /api/direct?d=20261204  (jour UTC, optionnel : aujourd'hui par defaut)
//   -> {t, m:[{id, l, k, s, c, h:{id,n,g,sc}, a:{...}, ev:[{k:"g"|"r", m:"23'", tm, p, x}]}]}
// Source : tableaux des scores ESPN (gratuits, sans cle). Reponse en cache 20 s sur le CDN Netlify :
// quel que soit le nombre de visiteurs, ESPN n'est appele qu'une fois toutes les 20 s par jour demande.
import { json } from "../lib.mjs";

export const config = { path: "/api/direct" };
// code ESPN -> cle courte de la competition (les noms et logos sont dans la page, cote site)
export const LEAGUES = ["uefa.champions", "uefa.europa", "uefa.europa.conf", "eng.1", "esp.1", "fra.1", "ita.1", "ger.1",
  "eng.2", "esp.2", "fra.2", "ita.2", "ger.2", "por.1", "ned.1", "ned.2", "tur.1", "bel.1", "sco.1", "ksa.1", "usa.1",
  "uefa.nations", "caf.nations_qual", "caf.nations", "caf.champions", "caf.confed", "fifa.friendly", "fifa.world", "fifa.worldq.uefa", "fifa.worldq.caf"]
  .map((x) => "soccer/" + x).concat(["basketball/nba", "hockey/nhl"]);
const DAY = /^\d{8}$/;
const C20 = { "Netlify-CDN-Cache-Control": "public, s-maxage=20, stale-while-revalidate=20", "Netlify-Vary": "query", "Cache-Control": "no-cache" };

function team(c) {
  const t = c.team || {};
  return { id: String(t.id || ""), n: t.shortDisplayName || t.displayName || "", g: t.logo || "", sc: String(c.score ?? "") };
}

export function parseEvents(league, events) {
  const out = [];
  for (const e of events || []) {
    const comp = (e.competitions || [])[0] || {};
    const cs = comp.competitors || [];
    if (cs.length !== 2) continue;
    const h = cs.find((c) => c.homeAway === "home") || cs[0], a = cs.find((c) => c !== h);
    const ty = (e.status || {}).type || {};
    const ev = [];
    for (const d of comp.details || []) {
      const k = d.scoringPlay ? "g" : d.redCard ? "r" : "";
      if (!k) continue;
      const p = ((d.athletesInvolved || [])[0] || {}).shortName || "";
      ev.push({ k, m: (d.clock || {}).displayValue || "", tm: String((d.team || {}).id || ""), p, x: d.ownGoal ? "csc" : d.penaltyKick ? "pen" : "" });
    }
    out.push({ id: String(e.id), l: league, k: e.date, s: ty.state || "pre", c: ty.state === "in" ? (ty.shortDetail || "") : ty.state === "post" ? (ty.shortDetail || "FT") : "",
      h: team(h), a: team(a), ev });
  }
  return out;
}

export default async function handler(req) {
  let d = new URL(req.url).searchParams.get("d") || "";
  if (!DAY.test(d)) d = new Date().toISOString().slice(0, 10).replace(/-/g, "");
  const lists = await Promise.all(LEAGUES.map(async (l) => {
    try {
      const r = await fetch(`https://site.api.espn.com/apis/site/v2/sports/${l}/scoreboard?dates=${d}`, { signal: AbortSignal.timeout(6000) });
      return r.ok ? parseEvents(l, (await r.json()).events) : [];
    } catch (e) { return []; }
  }));
  return json({ t: Date.now(), d, m: lists.flat() }, 200, C20);
}
