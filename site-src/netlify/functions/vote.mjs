// Vote « Qui va gagner ? » sur les pages match.
//   GET  /api/vote?m=<slug>            -> {"1":12,"N":4,"2":7}
//   POST /api/vote {m, c:"1"|"N"|"2", v} -> les nouveaux totaux
// Un vote = une cle « <slug>/<choix>/<visiteur> » : pas de conflit quand deux personnes votent en meme temps.
import { getStore } from "@netlify/blobs";
import { json, CACHE, siteData, kickoff, readBody } from "../lib.mjs";

export const config = { path: "/api/vote" };
const SLUG = /^[a-z0-9-]{5,140}$/, VOTER = /^[a-z0-9]{8,40}$/, CH = ["1", "N", "2"];

export async function counts(store, slug) {
  const out = { "1": 0, N: 0, "2": 0 };
  const { blobs } = await store.list({ prefix: `${slug}/` });
  for (const b of blobs) { const c = b.key.split("/")[1]; if (c in out) out[c]++; }
  return out;
}

export async function handle(req, store, now = Date.now(), data = siteData) {
  const url = new URL(req.url);
  if (req.method === "GET") {
    const m = url.searchParams.get("m") || "";
    if (!SLUG.test(m)) return json({ error: "match" }, 400);
    return json(await counts(store, m), 200, CACHE);
  }
  if (req.method !== "POST") return json({ error: "method" }, 405);
  const { m, c, v } = await readBody(req);
  if (!SLUG.test(m || "") || !CH.includes(c) || !VOTER.test(v || "")) return json({ error: "data" }, 400);
  const { up } = await data(now);
  const match = up.find((x) => x.slug === m);
  if (!match || kickoff(match.d, match.h) <= now) return json({ error: "closed" }, 400);
  await Promise.all(CH.filter((x) => x !== c).map((x) => store.delete(`${m}/${x}/${v}`)));
  await store.set(`${m}/${c}/${v}`, "1");
  return json(await counts(store, m));
}

export default async (req) => {
  try { return await handle(req, getStore({ name: "votes", consistency: "strong" })); }
  catch (e) { console.log("vote", e.message); return json({ error: "server" }, 500); }
};
