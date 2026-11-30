// Concours de pronostics gratuit de la semaine (lundi -> dimanche, heure de Douala).
//   GET  /api/concours                         -> {week, matches, board, prev}
//   POST /api/concours {a:"login", pseudo, pin} -> {pseudo, picks}   (cree le pseudo s'il n'existe pas)
//   POST /api/concours {a:"save", pseudo, pin, picks:{slug:"1"|"N"|"2"}} -> {picks}
// 1 point par bon resultat 1/N/2 (score final ecrit dans l'analyse du match par le bot).
import { getStore } from "@netlify/blobs";
import { json, CACHE, siteData, kickoff, outcome, readBody } from "../lib.mjs";

export const config = { path: "/api/concours" };
const DAY = 864e5;
const PSEUDO = /^[0-9A-Za-zÀ-ÖØ-öø-ÿ_. -]{3,20}$/, PIN = /^\d{4}$/, CH = ["1", "N", "2"];

export function weekOf(ms) {                       // lundi de la semaine (date de Douala), ex : "2026-11-30"
  const d = new Date(ms + 3600000);
  const wd = (d.getUTCDay() + 6) % 7;
  return new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate() - wd)).toISOString().slice(0, 10);
}
const addDays = (iso, n) => new Date(Date.parse(iso + "T00:00:00Z") + n * DAY).toISOString().slice(0, 10);
export const keyOf = (p) => p.trim().toLowerCase().replace(/\s+/g, "_");

export function weekMatches(week, up, res, now) {
  const end = addDays(week, 6);
  const inW = (x) => (x.sp || "foot") === "foot" && x.d >= week && x.d <= end;
  const map = new Map();
  for (const x of res.filter(inW))
    map.set(x.slug, { slug: x.slug, e1: x.e1, e2: x.e2, d: x.d, h: x.h, comp: x.comp || "", ko: kickoff(x.d, x.h), open: false, res: outcome(x.sc), sc: x.sc || "" });
  for (const x of up.filter(inW)) {
    if (map.has(x.slug)) continue;
    const ko = kickoff(x.d, x.h);
    map.set(x.slug, { slug: x.slug, e1: x.e1, e2: x.e2, d: x.d, h: x.h, comp: x.comp || "", ko, open: ko > now, res: null, sc: "" });
  }
  return [...map.values()].sort((a, b) => a.ko - b.ko);
}

async function sha(txt) {
  const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(txt));
  return [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
}

export async function leaderboard(store, week, matches) {
  const results = new Map(matches.filter((m) => m.res).map((m) => [m.slug, m.res]));
  const { blobs } = await store.list({ prefix: `p/${week}/` });
  const rows = [];
  for (const b of blobs) {
    const e = await store.get(b.key, { type: "json" });
    if (!e || !e.picks) continue;
    let pts = 0, n = 0;
    for (const [slug, c] of Object.entries(e.picks)) if (results.has(slug)) { n++; if (results.get(slug) === c) pts++; }
    rows.push({ p: e.p, pts, n });
  }
  rows.sort((a, b) => b.pts - a.pts || a.n - b.n || a.p.localeCompare(b.p));
  let r = 0, last = null;
  rows.forEach((x, i) => { if (x.pts !== last) { r = i + 1; last = x.pts; } x.r = r; });
  return rows.filter((x) => x.n > 0);
}

async function auth(store, pseudo, pin, create, now) {
  const p = String(pseudo || "").trim().replace(/\s+/g, " ");
  if (!PSEUDO.test(p)) return { error: "pseudo" };
  if (!PIN.test(String(pin || ""))) return { error: "pinfmt" };
  const k = keyOf(p);
  const lock = (await store.get(`f/${k}`, { type: "json" })) || { n: 0, t: 0 };
  if (lock.n >= 8 && now - lock.t < 3600000) return { error: "lock" };
  const h = await sha(`cm|${k}|${pin}`);
  const u = await store.get(`u/${k}`, { type: "json" });
  if (!u) {
    if (!create) return { error: "pin" };
    await store.setJSON(`u/${k}`, { p, h, t: now });
    return { k, p };
  }
  if (u.h !== h) {
    await store.setJSON(`f/${k}`, { n: (now - lock.t < 3600000 ? lock.n : 0) + 1, t: now });
    return { error: "pin" };
  }
  if (lock.n) await store.delete(`f/${k}`);
  return { k, p: u.p };
}

let BOARD = { t: 0, v: null };
export async function handle(req, store, now = Date.now(), data = siteData) {
  const { up, res } = await data(now);
  const week = weekOf(now);
  const matches = weekMatches(week, up, res, now);
  if (req.method === "GET") {
    if (BOARD.v && BOARD.v.week === week && now - BOARD.t < 60000) return json(BOARD.v, 200, CACHE);
    const board = (await leaderboard(store, week, matches)).slice(0, 50);
    // semaine precedente : recalculee tant que ses resultats sont encore dans resultats.json, sinon derniere photo enregistree
    const pw = addDays(week, -7);
    const pm = weekMatches(pw, [], res, now);
    let prev = (await store.get(`b/${pw}`, { type: "json" })) || null;
    if (pm.some((m) => m.res)) {
      const top = (await leaderboard(store, pw, pm)).filter((x) => x.r === 1);
      const scored = pm.filter((m) => m.res).length;
      if (!prev || scored >= (prev.scored || 0)) { prev = { week: pw, scored, top }; await store.setJSON(`b/${pw}`, prev); }
    }
    const out = { week, matches, board, prev: prev && prev.top && prev.top.length ? prev : null };
    BOARD = { t: now, v: out };
    return json(out, 200, CACHE);
  }
  if (req.method !== "POST") return json({ error: "method" }, 405);
  const body = await readBody(req);
  const a = await auth(store, body.pseudo, body.pin, body.a === "login", now);
  if (a.error) return json({ error: a.error }, 400);
  const key = `p/${week}/${a.k}`;
  const cur = (await store.get(key, { type: "json" })) || { p: a.p, picks: {} };
  if (body.a === "save") {
    const open = new Set(matches.filter((m) => m.open).map((m) => m.slug));
    for (const [slug, c] of Object.entries(body.picks || {})) if (open.has(slug) && CH.includes(c)) cur.picks[slug] = c;
    cur.p = a.p;
    await store.setJSON(key, cur);
    BOARD.t = 0;
  }
  return json({ pseudo: a.p, picks: cur.picks });
}

export default async (req) => {
  try { return await handle(req, getStore({ name: "concours", consistency: "strong" })); }
  catch (e) { console.log("concours", e.message); return json({ error: "server" }, 500); }
};
