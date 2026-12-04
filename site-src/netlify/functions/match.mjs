// Fiche d'un match pour la page « Matchs en direct » : deroule, statistiques, compositions, scores par periode.
//   GET /api/match?l=soccer/eng.1&e=401879229
// Source : ESPN (summary). Cache CDN 20 s pendant le match, 10 min une fois termine.
import { json } from "../lib.mjs";

export const config = { path: "/api/match" };
const LEAGUE = /^(soccer|basketball|hockey)\/[a-z0-9._]{2,30}$/, EV = /^\d{3,12}$/;
const KEEP = /goal|card|substitution|penalty|halftime|kickoff|end regular|var|own goal/i;

export function parseSummary(d) {
  const comp = ((d.header || {}).competitions || [])[0] || {};
  const st = (comp.status || {}).type || {};
  const teams = (comp.competitors || []).map((c) => ({ id: String((c.team || {}).id || ""), ha: c.homeAway, n: (c.team || {}).displayName || "",
    g: ((c.team || {}).logos || [])[0]?.href || (c.team || {}).logo || "", sc: String(c.score ?? ""),
    ls: (c.linescores || []).map((l) => String(l.displayValue ?? l.value ?? "")), rec: ((c.record || [])[0] || {}).summary || "", form: c.form || "" }));
  const stats = [];
  const bt = (d.boxscore || {}).teams || [];
  if (bt.length === 2) {
    const hIx = bt.findIndex((t) => t.homeAway === "home");
    const H = bt[hIx < 0 ? 0 : hIx], A = bt[hIx < 0 ? 1 : 1 - hIx];
    for (const s of H.statistics || []) {
      const o = (A.statistics || []).find((x) => x.name === s.name);
      if (o) stats.push({ k: s.name, lb: s.label || s.name, h: s.displayValue, a: o.displayValue });
    }
  }
  const ev = (d.keyEvents || []).filter((k) => KEEP.test((k.type || {}).text || "")).map((k) => ({
    t: (k.type || {}).text || "", m: (k.clock || {}).displayValue || "", tm: String((k.team || {}).id || ""),
    p: ((k.participants || [])[0] || {}).athlete?.displayName || "", p2: ((k.participants || [])[1] || {}).athlete?.displayName || "", txt: k.shortText || "" }));
  const lineups = (d.rosters || []).map((r) => ({ tm: String((r.team || {}).id || ""), f: r.formation || "",
    xi: (r.roster || []).filter((p) => p.starter).map((p) => ({ n: (p.athlete || {}).shortName || (p.athlete || {}).displayName || "", j: p.jersey || "", pos: (p.position || {}).abbreviation || "" })),
    sub: (r.roster || []).filter((p) => !p.starter).map((p) => ({ n: (p.athlete || {}).shortName || "", j: p.jersey || "" })) }));
  const leaders = [];
  for (const t of d.leaders || []) for (const c of (t.leaders || []).slice(0, 3)) {
    const x = (c.leaders || [])[0];
    if (x) leaders.push({ tm: String((t.team || {}).id || ""), cat: c.displayName || c.name, p: (x.athlete || {}).shortName || "", v: x.displayValue || "" });
  }
  const venue = ((d.gameInfo || {}).venue || {});
  return { s: st.state || "pre", c: st.shortDetail || "", teams, stats, ev, lineups, leaders,
    venue: [venue.fullName, (venue.address || {}).city].filter(Boolean).join(", ") };
}

export default async function handler(req) {
  const u = new URL(req.url), l = u.searchParams.get("l") || "", e = u.searchParams.get("e") || "";
  if (!LEAGUE.test(l) || !EV.test(e)) return json({ error: "q" }, 400);
  try {
    const r = await fetch(`https://site.api.espn.com/apis/site/v2/sports/${l}/summary?event=${e}`, { signal: AbortSignal.timeout(7000) });
    if (!r.ok) return json({ error: "espn" }, 502);
    const out = parseSummary(await r.json());
    const age = out.s === "post" ? 600 : 20;
    return json(out, 200, { "Netlify-CDN-Cache-Control": `public, s-maxage=${age}, stale-while-revalidate=${age}`, "Netlify-Vary": "query", "Cache-Control": "no-cache" });
  } catch (x) { return json({ error: "espn" }, 502); }
}
