// Score en direct des matchs du site (source : tableau des scores ESPN, comme le worker).
//   GET /api/live?q=soccer/eng.1|401879229|20261129,basketball/nba|401810000|20261203
//   -> {"401879229":{"s":"in","c":"67'","sc":{"368":"1","364":"2"}}, ...}
// s = pre (pas commence) / in (en cours) / post (termine) ; c = minute ou quart-temps ; sc = score par id d'equipe.
// o = [score domicile, score exterieur] (ajout du 22/12/2026, pour le calendrier interactif).
// n = statut ESPN (ex. STATUS_POSTPONED, STATUS_CANCELED) ; k = vrai si le match est reellement termine.
// Reponse mise en cache 30 s par le CDN Netlify : 1 000 visiteurs = 1 appel ESPN toutes les 30 s.
import { json } from "../lib.mjs";

export const config = { path: "/api/live" };
const ITEM = /^(soccer|basketball|hockey|baseball|football)\/[a-z0-9._]{2,30}\|\d{3,12}\|\d{8}$/;
const LIVE_CACHE = { "Netlify-CDN-Cache-Control": "public, s-maxage=30, stale-while-revalidate=30", "Netlify-Vary": "query", "Cache-Control": "no-cache" };

export function parseBoard(events, wanted) {
  const out = {};
  for (const e of events || []) {
    if (!wanted.has(String(e.id))) continue;
    const st = e.status || {}, ty = st.type || {};
    const comp = (e.competitions || [])[0] || {};
    const sc = {};
    for (const c of comp.competitors || []) sc[String((c.team || {}).id || c.id)] = String(c.score ?? "");
    const row = { s: ty.state || "pre", c: ty.state === "in" ? (ty.shortDetail || st.displayClock || "") : "", n: ty.name || "", k: ty.completed === true, sc };
    // o = [score domicile, score exterieur] : pour le calendrier interactif, qui ne connait pas les identifiants d'equipe
    const hc = (comp.competitors || []).find((c) => c.homeAway === "home"), ac = (comp.competitors || []).find((c) => c.homeAway === "away");
    if (hc && ac) row.o = [String(hc.score ?? ""), String(ac.score ?? "")];
    out[String(e.id)] = row;
  }
  return out;
}

export default async function handler(req) {
  const q = (new URL(req.url).searchParams.get("q") || "").split(",").filter((x) => ITEM.test(x)).slice(0, 20);
  if (!q.length) return json({ error: "q" }, 400);
  const groups = new Map(); // "ligue|jour" -> ids voulus
  for (const it of q) {
    const [l, id, d] = it.split("|");
    const k = `${l}|${d}`;
    if (!groups.has(k)) groups.set(k, new Set());
    groups.get(k).add(id);
  }
  const out = {};
  await Promise.all([...groups].map(async ([k, ids]) => {
    const [l, d] = k.split("|");
    try {
      const r = await fetch(`https://site.api.espn.com/apis/site/v2/sports/${l}/scoreboard?dates=${d}`, { signal: AbortSignal.timeout(6000) });
      if (r.ok) Object.assign(out, parseBoard((await r.json()).events, ids));
    } catch (e) { /* ESPN indisponible : on renvoie ce qu'on a */ }
  }));
  return json(out, 200, LIVE_CACHE);
}
