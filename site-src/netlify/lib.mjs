// Outils communs du vote et du concours (fonctions Netlify du site cousinmarc-pronostic.com)
export const SITE = "https://cousinmarc-pronostic.com";
export const json = (o, status = 200, extra = {}) =>
  new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json; charset=utf-8", ...extra } });
// reponses GET mises en cache 60 s par le CDN de Netlify (moins d'appels, gratuit)
export const CACHE = { "Netlify-CDN-Cache-Control": "public, s-maxage=60, stale-while-revalidate=120", "Netlify-Vary": "query", "Cache-Control": "no-cache" };

// matchs a venir (matchs.json) et resultats des 7 derniers jours (resultats.json), generes par build2.py
let DATA = { t: 0, up: [], res: [] };
export async function siteData(now = Date.now()) {
  if (DATA.t && now - DATA.t < 120000) return DATA;
  const get = (f) => fetch(`${SITE}/${f}?t=${Math.floor(now / 120000)}`).then((r) => (r.ok ? r.json() : [])).catch(() => []);
  const [up, res] = await Promise.all([get("matchs.json"), get("resultats.json")]);
  DATA = { t: now, up: Array.isArray(up) ? up : [], res: Array.isArray(res) ? res : [] };
  return DATA;
}
export const kickoff = (d, h) => Date.parse(`${d}T${h || "00:00"}:00+01:00`); // heure de Douala
export function outcome(sc) {
  const m = /^(\d+)-(\d+)$/.exec(String(sc || "").trim());
  if (!m) return null;
  const a = +m[1], b = +m[2];
  return a > b ? "1" : a < b ? "2" : "N";
}
export async function readBody(req) {
  try { return await req.json(); } catch (e) { return {}; }
}
