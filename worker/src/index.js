/**
 * Bot Telegram Cousin Marc — version Cloudflare Workers (instantanee).
 *
 * 1) Tu envoies une photo a ton bot avec une legende (cote2, tpi 1xbet, tpi melbet, resultat,
 *    + "site" / "canal", ou "canal" seul). Telegram previent le Worker immediatement :
 *      - la photo est enregistree dans le depot GitHub (le site l'affiche),
 *      - elle est publiee dans le canal,
 *      - le bot te repond + t'envoie le texte pour WhatsApp.
 * 2) Messages promo automatiques a 6h00 et 21h00 (heure du Cameroun) via les Cron Triggers.
 *
 * Secrets a definir dans Cloudflare (Settings > Variables and Secrets) :
 *   TELEGRAM_BOT_TOKEN   jeton du bot (@BotFather)
 *   TELEGRAM_ALLOWED_ID  ton identifiant Telegram (834076281)
 *   GITHUB_TOKEN         cle GitHub "fine-grained" : depot marc-pronostic-api, Contents = Read and write
 *   WEBHOOK_SECRET       un mot de passe que tu inventes (lettres et chiffres, sans espace)
 * Variable facultative :
 *   TELEGRAM_CHANNEL_ID  ton canal (par defaut @marc_prono)
 */
import { RESP, FOOTER, HELP as HELP_TXT, COUPON_DU_JOUR, TARGETS, PROMOS, VIP_RAPPELS, VIP_IMAGE, MIDI, MIDI_BK, EN, withEn } from "./messages.js";

const REPO = "fokamjeanmarc2004-cloud/marc-pronostic-api";
const SITE = "https://cousinmarc-pronostic.com";
const EMOJI_PACK = "https://t.me/addemoji/FFN_emojis";
const COMMANDS = "\n\n🎨 Commandes :\n/emojis → ton pack d'emojis FFN\n/stickers → ton pack de stickers (le crée la 1re fois)\n/affiche → l'outil pour fabriquer une affiche avec ton code";
const HELP = HELP_TXT.replace("mis à jour en 5 à 15 minutes", "mis à jour en quelques secondes") + COMMANDS;

// ---------------------------------------------------------------- Stickers
// Un emoji associe a chaque image du dossier stickers/ du depot (meme ordre alphabetique).
const STICKER_EMOJIS = ["🔥", "🔥", "⚠️", "✅", "🎯", "⭐", "👇", "🎁", "🔥", "🔥", "🔥", "🔥", "💰", "🎯", "🙏"];

async function stickerSetName(env) {
  const me = await tg(env, "getMe", {});
  return { name: `cousinmarc_ffn_by_${me.username}`, bot: me.username };
}

async function stickerSetLink(env) {
  const { name } = await stickerSetName(env);
  try { await tg(env, "getStickerSet", { name }); return `https://t.me/addstickers/${name}`; } catch (e) { return null; }
}

// Cree le pack la premiere fois (images lues dans le depot GitHub) et renvoie le lien.
async function ensureStickers(env, userId) {
  const existing = await stickerSetLink(env);
  if (existing) return { link: existing, created: false };
  const { name } = await stickerSetName(env);
  const list = await (await gh(env, "contents/stickers?ref=main")).json();
  if (!Array.isArray(list)) throw new Error("dossier stickers/ introuvable dans le depot GitHub");
  const files = list.filter((f) => /\.png$/i.test(f.name)).sort((a, b) => a.name.localeCompare(b.name)).slice(0, 50);
  if (!files.length) throw new Error("aucune image dans stickers/");
  const form = new FormData();
  form.append("user_id", String(userId));
  form.append("name", name);
  form.append("title", "Cousin Marc · Code promo FFN");
  const stickers = [];
  for (let i = 0; i < files.length; i++) {
    const img = await fetch(files[i].download_url);
    form.append(`s${i}`, new Blob([await img.arrayBuffer()], { type: "image/png" }), files[i].name);
    stickers.push({ sticker: `attach://s${i}`, format: "static", emoji_list: [STICKER_EMOJIS[i] || "🔥"] });
  }
  form.append("stickers", JSON.stringify(stickers));
  const r = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/createNewStickerSet`, { method: "POST", body: form });
  const out = await r.json();
  if (!out.ok) throw new Error(`createNewStickerSet: ${out.description || r.status}`);
  return { link: `https://t.me/addstickers/${name}`, created: true, count: files.length };
}

async function handleCommand(env, chatId, userId, text) {
  const cmd = text.trim().split(/[\s@]/)[0].toLowerCase();
  if (cmd === "/emojis") {
    await reply(env, chatId, `😎 Ton pack d'emojis animés FFN :\n${EMOJI_PACK}\n\n(Les emojis personnalisés s'écrivent à la main dans Telegram : le bot ne peut pas les envoyer à ta place.)`);
  } else if (cmd === "/stickers") {
    try {
      const s = await ensureStickers(env, userId);
      await reply(env, chatId, `${s.created ? `✅ Pack créé (${s.count} stickers) !` : "✅ Ton pack de stickers :"}\n${s.link}\n\nPartage ce lien dans ton canal et tes groupes.`);
    } catch (e) {
      console.log("stickers", e.message);
      await reply(env, chatId, `⚠️ Impossible de créer le pack : ${e.message}`);
    }
  } else if (cmd === "/affiche" || cmd === "/moncode") {
    await reply(env, chatId, `🖼️ Fabrique une affiche avec ton prénom et ton code promo :\n${SITE}/affiche.html\n\nChoisis le bookmaker, télécharge l'image, partage-la.`);
  } else {
    await reply(env, chatId, HELP);
  }
}

// ---------------------------------------------------------------- Telegram
async function tg(env, method, params) {
  const r = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/${method}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(params),
  }).catch((e) => { throw new Error(e.message.replace(/https?:\/\/\S+/g, "…")); });
  const out = await r.json();
  if (!out.ok) throw new Error(`${method}: ${out.description || r.status}`);
  return out.result;
}

async function reply(env, chatId, text) {
  try {
    // jamais d'adresse technique dans un message : celle de Telegram contient la clé du bot
    await tg(env, "sendMessage", { chat_id: chatId, text: text.replace(/https?:\/\/api\.\S+/g, "…"), disable_web_page_preview: true });
  } catch (e) {
    console.log("reponse impossible", e.message);
  }
}

const channelOf = (env) => (env.TELEGRAM_CHANNEL_ID || "").trim() || "@marc_prono";

// ---------------------------------------------------------------- Legendes
function norm(t) {
  return (t || "").normalize("NFKC").trim().toLowerCase().replace(/\s+/g, " ");
}

export function parseCaption(caption) {
  const lines = (caption || "").trim().split(/\r?\n/);
  let first = norm(lines[0] || "");
  const comment = lines.slice(1).join("\n").trim();
  let toChannel = true, toSite = true;
  const jour = (first.match(/^(?:tpi|pair) ?.* (\d{1,2}[/.-]\d{1,2}(?:[/.-](?:20)?\d\d)?)(?= site$| canal$|$)/) || [])[1];   // jour des matchs du coupon Total Pair/Impair
  if (jour) first = first.replace(" " + jour, "");
  if (first === "canal") return { label: "Canal", file: null, text: "", comment, toChannel: true, toSite: false };
  if (first.endsWith(" site")) { first = first.slice(0, -5).trim(); toChannel = false; }
  else if (first.endsWith(" canal")) { first = first.slice(0, -6).trim(); toSite = false; }
  for (const t of TARGETS) {
    if (new RegExp(t.pattern).test(first)) return { label: t.label, file: t.file, text: t.text, comment, toChannel, toSite, jour };
  }
  return { label: null, file: null, text: null, comment, toChannel, toSite };
}

export function channelText(text, comment, en) {
  const body = [comment, text].filter(Boolean).join("\n\n");
  return withEn(body || "⚽ Cousin Marc", en);
}

// ---------------------------------------------------------------- GitHub
function toBase64(bytes) {
  const u8 = new Uint8Array(bytes);
  let bin = "";
  for (let i = 0; i < u8.length; i += 0x8000) bin += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
  return btoa(bin);
}

async function gh(env, path, init = {}) {
  return fetch(`https://api.github.com/repos/${REPO}/${path}`, {
    ...init,
    headers: {
      "Authorization": `Bearer ${env.GITHUB_TOKEN}`,
      "Accept": "application/vnd.github+json",
      "User-Agent": "cousinmarc-bot",
      "X-GitHub-Api-Version": "2022-11-28",
      ...(init.headers || {}),
    },
  });
}

// ---- Lecture et ecriture protegees (phase 1, 25/12/2026)
// De 1 a 100 Mo, la reponse habituelle de GitHub a un contenu VIDE (statut 200, encoding « none ») : le prendre pour un fichier vide
// effacait tous les pronostics. On demande donc le fichier brut (possible jusqu'a 100 Mo), et on calcule l'empreinte Git de ce qui a
// vraiment ete recu : elle part avec l'ecriture, et GitHub la refuse (409) si ce n'est pas exactement le fichier en place.
export async function ghLire(env, path) {
  const r = await gh(env, `contents/${path}?ref=main`, { headers: { "Accept": "application/vnd.github.raw+json" } });
  if (!r.ok) throw new Error(`GitHub ${r.status} (${path})`);
  const octets = new Uint8Array(await r.arrayBuffer()), tete = new TextEncoder().encode(`blob ${octets.length}\0`), tout = new Uint8Array(tete.length + octets.length);
  tout.set(tete); tout.set(octets, tete.length);
  const sha = [...new Uint8Array(await crypto.subtle.digest("SHA-1", tout))].map((o) => o.toString(16).padStart(2, "0")).join("");
  const annonce = /^(?:W\/)?"([0-9a-f]{40})"$/.exec(r.headers.get("etag") || "");   // GitHub annonce ici l'empreinte du fichier (constate le 25/12/2026)
  if (annonce && annonce[1] !== sha && (await (await gh(env, `contents/${path}?ref=main`)).json()).sha !== sha) throw new Error(`protection : ${path} mal lu (${octets.length} octets reçus). Rien n'est écrit`);   // deuxieme avis avant de refuser
  try { return { sha, text: new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(octets) }; }
  catch (e) { throw new Error(`protection : ${path} contient un caractère illisible. Rien n'est écrit. Ouvre Claude et copie ce message`); }
}

// Pronostics (matchs.txt) : le bot ajoute, il ne retire jamais. Sinon rien n'est ecrit et Marc est prevenu.
const MATCHS = "site-src/matchs.txt", MATCHS_MIN = 400; // en dessous, le fichier est abime (438 matchs le 25/12/2026)
export const compter = (t) => ({ matchs: (t.match(/^date:[ \t]*\d{4}-\d\d-\d\d \d\d:\d\d/gm) || []).length, resultats: (t.match(/^resultat:[ \t]*\S/gm) || []).length });
// Toutes les lignes d'avant doivent encore etre la, dans le meme ordre. Seuls le resultat et le score final d'un match peuvent etre corriges.
const fixes = (t) => t.split("\n").map((l) => l.trimEnd()).filter((l) => l && !/^(resultat:|Score final :)/.test(l));
export const rienPerdu = (avant, apres) => { const b = fixes(apres); let i = 0; return fixes(avant).every((l) => { while (i < b.length && b[i] !== l) i++; return i++ < b.length; }); };
export async function lireMatchs(env) {
  const cur = await ghLire(env, MATCHS);
  cur.n = compter(cur.text);
  if (cur.text.includes("\r")) throw new Error("protection : le fichier des matchs a des fins de ligne Windows. Rien n'est écrit. Ouvre Claude et copie ce message");   // sinon aucun resultat ne serait pose, sans un mot
  if (cur.n.matchs < MATCHS_MIN) throw new Error(`protection : ${cur.n.matchs} matchs lus, il en faut au moins ${MATCHS_MIN}. Rien n'est écrit. Ouvre Claude et écris : « matchs.txt est abîmé »`);
  return cur;
}
export async function ecrireMatchs(env, cur, out, message) {
  const n = compter(out);
  if (n.matchs < cur.n.matchs || n.resultats < cur.n.resultats || !rienPerdu(cur.text, out)) throw new Error(`protection : des lignes disparaîtraient (matchs ${cur.n.matchs} → ${n.matchs}, résultats ${cur.n.resultats} → ${n.resultats}). Rien n'est écrit. Ouvre Claude et copie ce message`);
  const put = await gh(env, `contents/${MATCHS}`, {
    method: "PUT", headers: { "content-type": "application/json" },
    // la version d'avant reste dans l'historique GitHub : son numero est note pour la retrouver tout de suite
    body: JSON.stringify({ message: `${message}\n\n${n.matchs} matchs, ${n.resultats} resultats. Version d'avant : ${cur.sha}`, content: toBase64(new TextEncoder().encode(out)), branch: "main", sha: cur.sha,
      committer: { name: "cousinmarc-bot", email: "cousinmarc-bot@users.noreply.github.com" } }),
  });
  if (!put.ok) throw new Error(`GitHub ${put.status}: ${(await put.text()).slice(0, 150)}`);
}

// Chaque fabrication reussie du site ecrit temoin.json : son jour, son nombre de matchs et de resultats. Si le site n'est pas du jour (la reconstruction
// est demandee a 6h) ou ne montre pas les memes nombres que le fichier, il est bloque sur une ancienne version : Marc est prevenu en prive (par « safe »).
export async function siteAJour(when, env = null) {
  const n = env && await lireMatchs(env).then((x) => x.n, () => null);   // fichier illisible : l'etape suivante le dit deja a Marc
  let d;
  try {
    const r = await fetch("https://cousinmarc-pronostic.com/temoin.json?t=" + when.getTime(), { headers: { "User-Agent": "cousinmarc-bot" }, signal: AbortSignal.timeout(8000) });   // un site muet ne bloque pas les resultats
    if (!r.ok) throw new Error("statut " + r.status);
    d = await r.json();
  } catch (e) { console.log("temoin.json", e.message); throw new Error("le site n'a pas bien répondu. Si ce message revient au prochain passage, ouvre Claude et écris : « le site ne répond pas »"); }
  const jour = new Date(when.getTime() + 3600000).toISOString().slice(0, 10), suite = "Ouvre Claude et écris : « le site ne se met plus à jour »";
  if (d.jour !== jour) throw new Error(`le site est daté du ${String(d.jour || "?").split("-").reverse().slice(0, 2).join("/")}. ${suite}`);
  if (n && (d.matchs !== n.matchs || d.resultats !== n.resultats)) throw new Error(`le site montre ${d.matchs} matchs et ${d.resultats} résultats, le fichier ${n.matchs} et ${n.resultats}. Si rien n'a été ajouté depuis 30 minutes, ouvre Claude et écris : « le site ne se met plus à jour »`);
  return `site à jour : ${d.matchs} matchs, ${d.resultats} résultats, ${d.pages} pages`;
}

// ---- Donnees ESPN du jour pour la tache cloud « Pronostics du jour » (le cloud de Claude ne peut pas joindre ESPN).
// Une fois par jour (13h Cameroun) : foot aujourd'hui + demain, NBA hier a demain (dates UTC) + classements -> donnees/espn-du-jour.json (hors site-src : pas de reconstruction).
// ~30 appels ESPN (un par ligue et par jour) + 2 GitHub : reste sous la limite gratuite de 50 appels par reveil.
const SNAP_FOOT = ["eng.1", "esp.1", "fra.1", "ita.1", "ger.1", "uefa.champions", "uefa.europa", "uefa.europa.conf", "uefa.nations", "caf.nations_qual"];
const SNAP_TABLE = ["eng.1", "esp.1", "fra.1", "ita.1", "ger.1", "uefa.champions"];
function snapGame(e) {
  const c = (e.competitions || [])[0] || {}, st = (e.status || {}).type || {};
  const side = (x) => ({ n: (x.team || {}).displayName, id: (x.team || {}).id, ab: (x.team || {}).abbreviation, sc: x.score, rec: ((x.records || [])[0] || {}).summary || "",
    form: x.form || "" });
  const h = (c.competitors || []).find((x) => x.homeAway === "home"), a = (c.competitors || []).find((x) => x.homeAway === "away");
  const od = (c.odds || [])[0] || {};
  return { id: e.id, utc: e.date, etat: st.state, detail: st.shortDetail, dom: h ? side(h) : null, ext: a ? side(a) : null,
    cotes: od.details ? { details: od.details, total: od.overUnder } : undefined };
}
function snapTable(j) {
  const out = [];
  const walk = (n) => { for (const ch of n.children || []) walk(ch); for (const en of ((n.standings || {}).entries || [])) {
    const v = {}; for (const s of en.stats || []) v[s.name] = s.displayValue ?? s.value;
    out.push({ n: (en.team || {}).displayName, rang: v.rank, j: v.gamesPlayed, v: v.wins, nul: v.ties, d: v.losses, bp: v.pointsFor, bc: v.pointsAgainst,
      pts: v.points, moyPour: v.avgPointsFor, moyContre: v.avgPointsAgainst, serie: v.streak, dom: v.Home || v.home, ext: v.Road || v.away || v.road, bilan: v.overall });
  } };
  walk(j);
  return out;
}
export async function espnSnapshot(env, when) {
  const d = (k) => new Date(when.getTime() + k * 864e5).toISOString().slice(0, 10).replace(/-/g, "");
  const get = (u) => fetch(u, { headers: { "User-Agent": "Mozilla/5.0" } }).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  const out = { cree: when.toISOString(), note: "Heures en UTC (Douala = UTC+1). dom = equipe a domicile.", foot: {}, classements: {}, nba: null, nbaClassement: null };
  await Promise.all([
    ...SNAP_FOOT.flatMap((l) => [0, 1].map(async (k) => { const j = await get(`https://site.api.espn.com/apis/site/v2/sports/soccer/${l}/scoreboard?dates=${d(k)}`);
      if (j && (j.events || []).length) out.foot[l] = (out.foot[l] || []).concat(j.events.map(snapGame)); })),
    ...SNAP_TABLE.map(async (l) => { const j = await get(`https://site.api.espn.com/apis/v2/sports/soccer/${l}/standings`); if (j) out.classements[l] = snapTable(j); }),
    ...[-1, 0, 1].map(async (k) => { const j = await get(`https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=${d(k)}`);
      if (j) out.nba = (out.nba || []).concat((j.events || []).map(snapGame)); }),
    (async () => { const j = await get("https://site.api.espn.com/apis/v2/sports/basketball/nba/standings"); if (j) out.nbaClassement = snapTable(j); })(),
  ]);
  const n = Object.values(out.foot).reduce((t, x) => t + x.length, 0) + (out.nba || []).length;
  if (!n) throw new Error("ESPN n'a renvoyé aucun match");
  await saveToGithub(env, "donnees/espn-du-jour.json", new TextEncoder().encode(JSON.stringify(out)), "donnees ESPN du jour");
  return `${n} matchs enregistrés`;
}

// GitHub refuse (409 ou 422) si le fichier a change entre la lecture et l'ecriture : on relit et on recommence
const reessayer = async (f) => { for (let i = 1; ; i++) { try { return await f(); } catch (e) { if (i > 4 || !/^GitHub (409|422)/.test(e.message)) throw e; await new Promise((x) => setTimeout(x, 1000 * i)); } } };
async function saveToGithub(env, file, bytes, label, lu) {   // lu : empreinte de la version qui vient d'etre lue (null = fichier absent)
  const current = lu === undefined && await gh(env, `contents/${file}?ref=main`);
  const sha = current ? (current.ok ? (await current.json()).sha : undefined) : lu;
  const r = await gh(env, `contents/${file}`, {
    method: "PUT",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({
      message: `Coupon mis a jour depuis Telegram (${label})`,
      content: toBase64(bytes),
      branch: "main",
      ...(sha ? { sha } : {}),
      committer: { name: "cousinmarc-bot", email: "cousinmarc-bot@users.noreply.github.com" },
    }),
  });
  if (!r.ok) throw new Error(`GitHub ${r.status}: ${(await r.text()).slice(0, 200)}`);
  const { commit, content } = await r.json(); return { commit: (commit || {}).sha, meme: !!sha && (content || {}).sha === sha };   // meme : exactement le fichier deja en place
}

// Cote de 2 (pas de fiche des dates) : le numero du message de Marc est note dans l'envoi. Une photo plus ancienne, retardee par un refus de GitHub, ne
// repasse jamais apres une plus recente. Apres dix minutes, toute photo est acceptee (les numeros repartent de zero si Marc change de compte ou de bot).
const poserCote2 = (env, c, bytes, n) => { let vu = null; return reessayer(async () => {
  const cur = await gh(env, `contents/${c.file}?ref=main`), sha = cur.ok ? (await cur.json()).sha : null;
  const der = await gh(env, `commits?path=${c.file}&per_page=1`, { signal: AbortSignal.timeout(4000) }).then(async (r) => (r.ok && (await r.json())[0]) || {}).catch(() => ({}));   // simple verification : sa panne n'empeche rien
  const k = der.commit || {}, m = Date.now() - Date.parse((k.committer || {}).date) < 600000 && /message (\d+)\)/.exec(k.message);
  const retard = sha && vu && vu.sha !== sha && vu.id === der.sha; if (sha) vu = { sha, id: der.sha };
  if (retard) throw new Error("GitHub 409");   // la photo a change, mais la liste des envois ne le montre pas encore : on attend un tour
  return m && +m[1] > n ? { vieux: true } : saveToGithub(env, c.file, bytes, `${c.label}, message ${n}`, sha);
}); };

// Total Pair/Impair (phase 1, 25/12/2026) : la page n'affiche une photo que le jour ecrit dans la legende (« tpi 1xbet 25/12 »).
// promo/coupons-du-jour.json : { "tpi-1xbet.jpg": { "2026-12-25": "<version exacte de la photo>" } }
const COUPONS_DATES = ["tpi-1xbet.jpg", "tpi-melbet.jpg"];
const jourCameroun = (n = 0) => new Date(Date.now() + 3600000 + n * 86400000).toISOString().slice(0, 10);
export function jourCoupon(jm) { // « 25/12 » ou « 25/12/2026 » -> « 2026-12-25 » si c'est aujourd'hui ou demain au Cameroun, sinon rien
  const [j, m, a] = (jm || "").split(/[/.-]/).map(Number);
  return [jourCameroun(), jourCameroun(1)].find((d) => +d.slice(8) === j && +d.slice(5, 7) === m && (!a || a % 100 === +d.slice(2, 4)));
}
const aideDate = (t) => { const mot = (/ (site|canal)\s*$/i.exec((t || "").trim().split("\n")[0]) || [""])[0].toLowerCase(), j = jourCameroun(/demain/i.test((t || "").trim().split("\n")[0]) ? 1 : 0);   // garder « site » ou « canal » dans l'exemple
  return `❓ Rien n'a été publié. Renvoie la photo (changer la légende de l'ancienne ne suffit pas) avec le jour des matchs, aujourd'hui ou demain :\n${/melbet/i.test(t) ? "tpi melbet" : "tpi 1xbet"} ${j.slice(8)}/${j.slice(5, 7)}${mot}`; };
// Sans jour : le coupon est retire du site. Rend les jours encore programmes, ou null si un message plus recent de Marc (n) est deja passe
const daterCoupon = (env, file, jour, commit, n = 0) => reessayer(async () => {
  const path = "promo/coupons-du-jour.json";
  let d = {}, lu = null, refaite = false;
  try { const cur = await ghLire(env, path); lu = cur.sha; d = { ...JSON.parse(cur.text.replace(/^\uFEFF/, "")) }; }
  catch (e) { if (/illisible/.test(e.message)) lu = undefined; else if (!(e instanceof SyntaxError || e.message.startsWith("GitHub 404"))) throw e; refaite = !e.message.startsWith("GitHub 404"); }   // 404 = premier envoi ; fichier abime = on repart de zero, et la reponse le dit
  const cles = (jour ? [jour] : [jourCameroun(), jourCameroun(1)]).map((k) => file + " " + k), ordre = d.ordre || {};
  if (cles.some((k) => ordre[k] > n && ordre[k] - n < 1000)) return null;
  d.ordre = { ...Object.fromEntries(Object.entries(ordre).filter(([k]) => k.slice(-10) >= jourCameroun())), ...Object.fromEntries(cles.map((k) => [k, n])) };
  d[file] = jour ? Object.fromEntries(Object.entries({ ...d[file], [jour]: commit }).filter(([k]) => k >= jourCameroun())) : {};
  await saveToGithub(env, path, new TextEncoder().encode(JSON.stringify(d, null, 1)), "date du coupon " + file, lu);
  return Object.assign(Object.keys(d[file]).sort().map((k) => k.slice(8) + "/" + k.slice(5, 7)), { refaite });
});
const aRenvoyer = (jours) => (jours && jours.refaite ? "\n⚠️ La liste des coupons était abîmée, je l'ai refaite. Si un autre coupon Total Pair/Impair était en ligne, renvoie-le." : "");

// Cause lisible d'une panne, sans jamais recopier une adresse (elle peut contenir une cle)
const cause = (e) => { const m = /^(GitHub \d{3}|protection : .*|photo .*)/.exec(e.message); return !m ? "réseau ou service en panne" : /^GitHub 40[13]/.test(m[0]) ? m[0] + ", vérifie la clé GITHUB_TOKEN dans Cloudflare" : m[0]; };


// ---------------------------------------------------------------- Preuves VIP (legende « vip »)
// Ligne 1 : vip (ou « vip canal » pour publier aussi dans le canal)
// Ligne 2 (facultatif) : le match, la cote et le gain, ex : Rennes – OFI Crète · cote 11 · 3 850 000 F
export function parseVip(caption) {
  const lines = (caption || "").trim().split(/\r?\n/);
  const first = norm(lines[0] || "");
  if (!/^vip( canal)?$/.test(first)) return null;
  const rest = lines.slice(1).join(" ").trim();
  let cote = "", gain = "";
  // le gain : un grand nombre suivi de F / FCFA (ex : 3 850 000 F, 2.675.000 FCFA, 2515000F)
  const mg = rest.match(/(?:gains?\s*:?\s*)?(\d{1,3}(?:[\s.]\d{3})+|\d{5,})\s*(?:f|fcfa|xaf|xof)\b/i);
  if (mg) gain = mg[1].replace(/[\s.]/g, "").replace(/\B(?=(\d{3})+(?!\d))/g, " ") + " F";
  const restA = mg ? rest.replace(mg[0], " · ") : rest;
  // la cote : « cote 11 », « @12.9 » ou un nombre a virgule seul (ex : 5.03)
  const mc = restA.match(/cote\s*:?\s*@?\s*(\d+(?:[.,]\d+)?)/i) || restA.match(/@\s*(\d+(?:[.,]\d+)?)/) || restA.match(/(?:^|\s)(\d{1,3}[.,]\d{1,2})(?=\s|$|·)/);
  if (mc) cote = mc[1].replace(",", ".");
  let titre = restA.replace(mc ? mc[0] : "", " ").replace(/[·|,;-]\s*$/g, "").replace(/\s*[·|]\s*[·|]\s*/g, " · ").replace(/^[\s·|,;-]+|[\s·|,;-]+$/g, "").trim();
  if (!titre) titre = "Ticket gagnant VIP";
  return { toChannel: first.endsWith("canal"), titre: "⚽ " + titre, cote, gain };
}

async function addVipProof(env, bytes, info) {
  const d = new Date().toISOString().replace(/\D/g, "").slice(0, 14);
  const file = `tg-${d}.jpg`;
  await saveToGithub(env, `promo/preuves/${file}`, bytes, "preuve VIP");
  // liste des preuves (lue par la page VIP du site et par les images du rappel de 13h)
  const path = "promo/preuves/preuves.json";
  for (let essai = 0; essai < 3; essai++) {
    const cur = await gh(env, `contents/${path}?ref=main`);
    if (!cur.ok) throw new Error(`GitHub ${cur.status}`);
    const meta = await cur.json();
    const bin = atob(meta.content.replace(/\n/g, ""));
    const list = JSON.parse(new TextDecoder().decode(Uint8Array.from(bin, (ch) => ch.charCodeAt(0))));
    list.unshift({ file, titre: info.titre, cote: info.cote, gain: info.gain, date: new Date().toISOString().slice(0, 10) });
    const body = new TextEncoder().encode(JSON.stringify(list, null, 1));
    const r = await gh(env, `contents/${path}`, {
      method: "PUT",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ message: "Nouvelle preuve VIP depuis Telegram", content: toBase64(body), branch: "main", sha: meta.sha,
        committer: { name: "cousinmarc-bot", email: "cousinmarc-bot@users.noreply.github.com" } }),
    });
    if (r.ok) return file;
    if (r.status !== 409) throw new Error(`GitHub ${r.status}: ${(await r.text()).slice(0, 200)}`);
  }
  throw new Error("GitHub : conflit, réessaie");
}

const VIP_POST = "━━━━━━━━━━━━━━━━━━━━━━━━━━\n⭐ ENCORE UN TICKET GAGNANT DANS LE VIP\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n🏆 Mes tickets gagnants : https://cousinmarc-pronostic.com/vip.html#preuves\n💳 Dès 25 000 FCFA par mois · Orange Money, MTN, Wave ou crypto\n👉 https://cousinmarc-pronostic.com/vip.html\n━━━━━━━━━━━━━━━━━━━━━━━━━━\nAucun gain n'est garanti.";



// ---------------------------------------------------------------- Code de reservation du jour (message « code 1xbet ABC123 »)
// Ecrit promo/code-du-jour.json : la page d'accueil et les pages Cote de 2 l'affichent sous le coupon, le jour meme seulement.
const CDJ_BK = ["1xbet", "melbet", "paripesa", "winwin", "megapari"];
export function parseCodes(text) {
  const out = []; let clear = false;
  for (const raw of (text || "").split(/\r?\n/)) {
    const w = raw.trim().split(/\s+/).filter(Boolean);
    if (!w.length || !/^codes?$/i.test(w[0])) continue;
    if (w[1] && /^(effacer|supprimer|stop|aucun)$/i.test(w[1])) { clear = true; continue; }
    let bk = "1xbet", code = w[1] || "";
    if (w[2] && CDJ_BK.includes(w[1].toLowerCase())) { bk = w[1].toLowerCase(); code = w[2]; }
    code = code.replace(/[^A-Za-z0-9]/g, "").toUpperCase();
    if (code.length >= 4 && code.length <= 20) out.push({ bk, code });
  }
  return { clear, codes: out };
}
async function handleCodes(env, chatId, msgText) {
  const p = parseCodes(msgText);
  if (!p.clear && !p.codes.length) { await reply(env, chatId, "❓ Écris par exemple :\ncode 1xbet ABC123\ncode melbet XYZ789"); return; }
  const today = new Date(Date.now() + 3600000).toISOString().slice(0, 10); // date de Douala
  const path = "promo/code-du-jour.json";
  try {
    const cur = await gh(env, `contents/${path}?ref=main`);
    let sha, old = { date: "", codes: [] };
    if (cur.ok) {
      const meta = await cur.json(); sha = meta.sha;
      try { old = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(meta.content.replace(/\n/g, "")), (ch) => ch.charCodeAt(0)))); } catch (e) {}
    }
    let codes = p.clear ? [] : (old.date === today ? (old.codes || []) : []);
    for (const c of p.codes) { codes = codes.filter((x) => x.bk !== c.bk); codes.push(c); }
    const body = new TextEncoder().encode(JSON.stringify({ date: today, codes }, null, 1));
    const r = await gh(env, `contents/${path}`, {
      method: "PUT", headers: { "content-type": "application/json" },
      body: JSON.stringify({ message: "Code de reservation du jour depuis Telegram", content: toBase64(body), branch: "main", ...(sha ? { sha } : {}),
        committer: { name: "cousinmarc-bot", email: "cousinmarc-bot@users.noreply.github.com" } }),
    });
    if (!r.ok) throw new Error(`GitHub ${r.status}`);
    await reply(env, chatId, codes.length
      ? `✅ Code du jour sur le site (accueil + Côte de 2), visible dans 1 à 5 minutes :\n${codes.map((c) => `• ${c.bk} : ${c.code}`).join("\n")}\nDemain il disparaît tout seul.`
      : "✅ Code du jour enlevé du site.");
  } catch (e) {
    console.log("code", e.message);
    await reply(env, chatId, "⚠️ Impossible de mettre le code sur le site (vérifie la clé GITHUB_TOKEN dans Cloudflare).");
  }
}

// ---------------------------------------------------------------- Resultats des matchs (message « score »)
// Une ligne par match :  score Roma Real 2-1 gagné   (ou perdu / remboursé ; le score est facultatif)
function plain(t) {
  return (t || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
}
const RES_WORDS = { gagne: "gagne", gagner: "gagne", win: "gagne", perdu: "perdu", perd: "perdu", rembourse: "rembourse", annule: "rembourse" };

export function parseScoreLine(line) {
  let t = plain(line).replace(/^(score|scores|resultat|resultats)\s+/, "");
  const words = t.split(" ");
  const res = RES_WORDS[words[words.length - 1]];
  if (!res) return null;
  t = words.slice(0, -1).join(" ");
  let score = "";
  const ms = line.match(/(\d+)\s*[-:–]\s*(\d+)/);
  if (ms) { score = `${ms[1]}-${ms[2]}`; t = t.replace(new RegExp(`\\b${ms[1]}\\s+${ms[2]}\\b`), " "); }
  const teams = t.split(" ").filter((w) => w.length >= 3 && !/^\d+$/.test(w));
  return teams.length ? { teams, res, score } : null;
}

export function applyScores(text, lines, now = new Date()) {
  const blocks = text.split("\n---\n");
  const done = [], missing = [];
  for (const L of lines) {
    let best = -1, bestDate = "";
    blocks.forEach((b, i) => {
      const d = (b.match(/^date:\s*(.+)$/m) || [])[1];
      const e1 = (b.match(/^equipe1:\s*(.+)$/m) || [])[1], e2 = (b.match(/^equipe2:\s*(.+)$/m) || [])[1];
      if (!d || !e1 || !e2) return;
      if (new Date(d.trim().replace(" ", "T") + ":00+01:00") > now) return;
      const names = plain(e1 + " " + e2);
      if (!L.teams.every((w) => names.includes(w))) return;
      if (d > bestDate) { bestDate = d; best = i; }
    });
    if (best < 0) { missing.push(L.teams.join(" ")); continue; }
    const avant = (blocks[best].match(/^resultat:\s*(\S+)/m) || [])[1], fin = blocks[best].match(/\s*$/)[0];
    let b = blocks[best].replace(/^resultat:.*\n?/m, "");
    b = b.replace(/^(bookmaker:.*)$/m, `$1\nresultat: ${L.res}`);
    if (!/^resultat:/m.test(b)) b = b.replace(/^(cote:.*)$/m, `$1\nresultat: ${L.res}`);
    const e1 = b.match(/^equipe1:\s*(.+)$/m)[1].trim(), e2 = b.match(/^equipe2:\s*(.+)$/m)[1].trim();
    if (L.score) {
      b = b.replace(/\nScore final : .*$/m, "");
      const [a, c] = L.score.split("-");
      b = b.replace(/\s*$/, "") + `\nScore final : ${e1} ${a}-${c} ${e2}.` + fin;
    }
    blocks[best] = b;
    done.push(`${bestDate.slice(8, 10)}/${bestDate.slice(5, 7)} ${e1} – ${e2}${L.score ? " " + L.score : ""}${avant && avant !== L.res ? ` (attention, ce match était noté « ${avant.replace(/e$/, "é")} »)` : ""} : ${L.res === "gagne" ? "✅ gagné" : L.res === "perdu" ? "❌ perdu" : "↩️ remboursé"}`);
  }
  return { text: blocks.join("\n---\n"), done, missing };
}

async function handleScores(env, chatId, msgText) {
  const lines = msgText.split(/\r?\n/).map(parseScoreLine).filter(Boolean);
  if (!lines.length) {
    await reply(env, chatId, "✍️ Pour mettre un résultat, écris une ligne par match :\nscore Roma Real 2-1 gagné\nscore Betis Barcelone 1-3 perdu\n\n(gagné, perdu ou remboursé à la fin ; le score est facultatif)");
    return;
  }
  try {
    const r = await reessayer(async () => {
      const cur = await lireMatchs(env), x = applyScores(cur.text, lines);
      if (x.done.length) await ecrireMatchs(env, cur, x.text, "Resultats depuis Telegram");
      return x;
    });
    let msg = r.done.length ? "✅ Résultats mis sur le site (visibles dans 2 à 3 minutes) :\n" + r.done.join("\n") : "";
    if (r.missing.length) msg += (msg ? "\n\n" : "") + "❓ Match introuvable (déjà joué ?) : " + r.missing.join(", ") + "\nÉcris les noms comme sur le site, ex : score Real Madrid Seville 2-0 gagné";
    await reply(env, chatId, msg);
  } catch (e) {
    console.log("score", e.message);
    await reply(env, chatId, `🛑 Le résultat n'est pas mis sur le site (${cause(e)}).` + (/^(protection(?!.* mal lu)|GitHub 40[13])/.test(e.message) ? "" : " Réessaie dans 5 minutes."));
  }
}

// ---------------------------------------------------------------- Resultats NBA automatiques (scores ESPN, sans intervention)
// Chaque matin a 6h et chaque soir a 21h (Douala) : pour chaque match NBA du site deja termine et sans resultat,
// le bot lit le score officiel sur ESPN, decide gagne / perdu d'apres le pronostic « X to win », et ecrit le resultat dans matchs.txt.
const AR_RES = { gagne: "التوقع ناجح ✅", perdu: "التوقع خاسر ❌" };

function etDateOf(douala) { // "2026-11-11 01:30" (heure de Douala, UTC+1) -> "20261110" (date du match aux Etats-Unis, heure de New York)
  const utc = Date.parse(douala.trim().replace(" ", "T") + ":00+01:00");
  return new Date(utc - 5 * 3600000).toISOString().slice(0, 10).replace(/-/g, "");
}

const US_LG = { NBA: "basketball/nba", NHL: "hockey/nhl" };

// Verdict NBA / NHL : victoire, plus/moins (total), handicap, total d'une equipe. Autre pari -> null (laisse a la main)
export function usVerdict(pen, e1, e2, s1, s2) {
  const p = (pen || "").trim();
  let m;
  const side = (x) => { const k = plain(x); if (!k) return null; const a = plain(e1).includes(k), b = plain(e2).includes(k); return a === b ? null : a ? 1 : 2; };
  const ok = (b) => (b ? "gagne" : "perdu");
  const mine = (t) => (t === 1 ? s1 : s2), opp = (t) => (t === 1 ? s2 : s1);
  if (/quarter|half|period|1st|first|overtime|regulation|60 min|and|&|,/i.test(p.replace(/ to win$/i, ""))) return null;
  if ((m = p.match(/^(over|under) (\d+(?:\.\d+)?) (?:total )?(?:points|goals)$/i))) { const t = s1 + s2, l = +m[2]; return t === l ? null : ok(/over/i.test(m[1]) ? t > l : t < l); }
  if ((m = p.match(/^(.+?) to win$/i))) { const t = side(m[1]); return t && s1 !== s2 ? ok(mine(t) > opp(t)) : null; }
  if ((m = p.match(/^(.+?) (over|under) (\d+(?:\.\d+)?) (?:points|goals)$/i))) { const t = side(m[1]), l = +m[3]; return !t || mine(t) === l ? null : ok(/over/i.test(m[2]) ? mine(t) > l : mine(t) < l); }
  if ((m = p.match(/^(.+?) \(?([+-]\d+(?:\.\d+)?)\)?(?: points| goals)?(?: \(?handicap\)?)?$/i))) { const t = side(m[1]); if (!t) return null; const v = mine(t) + +m[2] - opp(t); return v === 0 ? null : ok(v > 0); }
  return null;
}

export function nbaPending(text, now = new Date()) {
  const out = [];
  text.split("\n---\n").forEach((b, i) => {
    const lg = US_LG[((b.match(/^competition:\s*(.+)$/m) || [])[1] || "").trim()];
    if (!lg || /^resultat:/m.test(b)) return;
    const d = (b.match(/^date:\s*(.+)$/m) || [])[1];
    if (!d) return;
    const start = Date.parse(d.trim().replace(" ", "T") + ":00+01:00");
    // termine (au moins 3h apres le debut) et pas plus vieux que 5 jours
    if (start + 3 * 3600000 > now.getTime() || start < now.getTime() - 8 * 86400000) return;
    out.push({ i, et: etDateOf(d), lg });
  });
  return out;
}

export function nbaApply(block, game) {
  // game = { home, away, hs, as } (noms ESPN « displayName » et points / buts)
  const get = (k) => ((block.match(new RegExp(`^${k}:\\s*(.+)$`, "m")) || [])[1] || "").trim();
  const e1 = get("equipe1"), e2 = get("equipe2"), p = get("pronostic"), pen = get("pronostic_en");
  const e1home = plain(e1) === plain(game.home) || footSame(e1, game.home);
  const s1 = e1home ? game.hs : game.as, s2 = e1home ? game.as : game.hs;
  const res = usVerdict(pen, e1, e2, s1, s2);
  if (!res) return null; // pari non reconnu : on laisse le resultat a la main
  const sc = `${s1}-${s2}`, pl = p;
  const fr = `Score final : ${e1} ${sc} ${e2}. ` + (res === "gagne" ? `Pronostic gagné ✅ : ${pl}.` : `Pronostic perdu ❌ (${pl}).`);
  const en = `Final score: ${e1} ${sc} ${e2}. ` + (res === "gagne" ? `Prediction won ✅: ${pen}.` : `Prediction lost ❌ (${pen}).`);
  const ar = `النتيجة النهائية: ${sc}. ${AR_RES[res]}`;
  const icon = /^competition:\s*NHL/m.test(block) ? "🏒" : "🏀";
  const lines = block.split("\n");
  const k = lines.findIndex((l) => l.startsWith("bookmaker:"));
  lines.splice(k + 1, 0, `resultat: ${res}`);
  const starts = lines.map((l, j) => (/^(analyse_en|analyse_ar|analyse)\s*:/.test(l) ? j : -1)).filter((j) => j >= 0);
  let last = lines.length - 1;
  while (last > 0 && !lines[last].trim()) last--;
  const ins = starts.map((s, n) => {
    const end = n + 1 < starts.length ? starts[n + 1] - 1 : last;
    const key = lines[s].split(":")[0].trim();
    return [end, key === "analyse" ? fr : key === "analyse_en" ? en : ar];
  }).sort((a, b) => b[0] - a[0]);
  for (const [end, txt] of ins) lines.splice(end + 1, 0, txt);
  return { block: lines.join("\n"), line: `${icon} ${e1} ${sc} ${e2} : ${res === "gagne" ? "✅ gagné" : "❌ perdu"}` };
}

export async function nbaResults(env, now = new Date(), dryText = null, dry = false) {
  let last = "";
  for (let essai = 0; essai < 4; essai++) {
    try { return await nbaResultsOnce(env, now, dryText, dry); }
    catch (e) { last = e.message; console.log("nba essai", essai + 1, last); if (dryText !== null || !/^GitHub (409|422)/.test(last)) break; await new Promise((r) => setTimeout(r, 4000)); }
  }
  throw new Error(last);
}

let NBA_DBG = [];
let FOOT_FORCE = false; // tests seulement
export function setFootForce(v) { FOOT_FORCE = v; }
async function nbaResultsOnce(env, now, dryText, dry) {
  NBA_DBG = [];
  let text = dryText, cur = null;
  if (text === null) { cur = await lireMatchs(env); text = cur.text; }
  const pending = nbaPending(text, now);
  const games = {};
  for (const key of [...new Set(pending.map((x) => `${x.lg}|${x.et}`))]) {
    const [lg, et] = key.split("|");
    let data = null;
    for (const host of ["https://site.api.espn.com", "https://site.web.api.espn.com", "https://cdn.espn.com/core"]) {
      if (host.includes("core") && lg !== "basketball/nba") continue;
      const u = host.includes("core") ? `${host}/nba/scoreboard?xhr=1&dates=${et}` : `${host}/apis/site/v2/sports/${lg}/scoreboard?dates=${et}`;
      try {
        const r = await fetch(u, { headers: { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Accept": "application/json" } });
        NBA_DBG.push(`${u} -> ${r.status}`);
        if (!r.ok) continue;
        const j = await r.json();
        data = j.events ? j : (j.content?.sbData || null);
        NBA_DBG.push(`events: ${data?.events?.length ?? "?"}`);
        if (data?.events?.length) break;
      } catch (e) { NBA_DBG.push(`${u} -> ${e.message}`); }
    }
    if (!data) continue;
    for (const ev of data.events || []) {
      if (!ev.status?.type?.completed) continue;
      const c = ev.competitions[0].competitors;
      const h = c.find((t) => t.homeAway === "home"), a = c.find((t) => t.homeAway === "away");
      (games[key] = games[key] || []).push({ home: h.team.displayName, away: a.team.displayName, hs: +h.score, as: +a.score });
    }
  }
  const blocks = text.split("\n---\n");
  const done = [];
  for (const { i, et, lg } of pending) {
    const e1 = ((blocks[i].match(/^equipe1:\s*(.+)$/m) || [])[1] || "").trim(), e2 = ((blocks[i].match(/^equipe2:\s*(.+)$/m) || [])[1] || "").trim();
    const same = (a, b) => plain(a) === plain(b) || footSame(a, b);
    const g = (games[`${lg}|${et}`] || []).find((x) => (same(e1, x.home) && same(e2, x.away)) || (same(e1, x.away) && same(e2, x.home)));
    if (!g) continue;
    const r = nbaApply(blocks[i], g);
    if (!r) continue;
    blocks[i] = r.block;
    done.push(r.line);
  }
  try { done.push(...(await footPass(blocks, now, FOOT_FORCE))); } catch (e) { console.log("foot", e.message); }
  try { done.push(...(await tennisPass(blocks, now))); } catch (e) { console.log("tennis", e.message); }
  if (!done.length) return "Résultats : rien à mettre pour l'instant";
  const out = blocks.join("\n---\n");
  if (dryText !== null) return { text: out, done };
  if (dry) return "TEST (rien écrit) :\n" + done.join("\n");
  await ecrireMatchs(env, cur, out, "Resultats NBA automatiques (ESPN)");
  return "NBA : résultats mis sur le site\n" + done.join("\n");
}

// ---------------------------------------------------------------- Resultats FOOT automatiques (scores ESPN)
// Meme principe que la NBA. Le bot ne tranche que les pronostics simples (victoire, double chance, les deux marquent,
// plus/moins de buts, buts d'une equipe). Tout le reste (mi-temps, combinés...) est laissé à la main.
const FOOT_LEAGUE = { "Ligue des nations UEFA": "uefa.nations", "Liga 2": "esp.2", "Éliminatoires CAN 2027": "caf.nations_qual", "Ligue des Champions": "uefa.champions", "Ligue Europa": "uefa.europa", "Ligue Conférence": "uefa.europa.conf",
  "Premier League": "eng.1", "Liga": "esp.1", "Ligue 1": "fra.1", "Serie A": "ita.1", "Bundesliga": "ger.1" };
const FOOT_ALIAS = { "chypre": "cyprus", "lettonie": "latvia", "armenie": "armenia", "bielorussie": "belarus", "albanie": "albania", "finlande": "finland", "saint marin": "san marino", "belgique": "belgium", "italie": "italy", "croatie": "croatia", "tchequie": "czechia", "turquie": "turkiye", "espagne": "spain", "angleterre": "england", "iles feroe": "faroe islands", "moldavie": "moldova", "slovaquie": "slovakia", "estonie": "estonia", "bulgarie": "bulgaria", "islande": "iceland", "lituanie": "lithuania", "allemagne": "germany", "pays bas": "netherlands", "malte": "malta", "grece": "greece", "serbie": "serbia", "macedoine du nord": "north macedonia", "slovenie": "slovenia", "suisse": "switzerland", "ecosse": "scotland", "bosnie herzegovine": "bosnia herzegovina", "roumanie": "romania", "danemark": "denmark", "norvege": "norway", "hongrie": "hungary", "irlande du nord": "northern ireland", "autriche": "austria", "pologne": "poland", "suede": "sweden", "irlande": "republic of ireland", "georgie": "georgia", "pays de galles": "wales", cameroun: "cameroon", namibie: "namibia", soudan: "sudan", zimbabwe: "zimbabwe", "guinee equatoriale": "equatorial guinea", somalie: "somalia", centrafrique: "central african republic", erythree: "eritrea", guinee: "guinea", zambie: "zambia", ethiopie: "ethiopia", egypte: "egypt", "soudan du sud": "south sudan", tanzanie: "tanzania", gambie: "gambia", "cote d ivoire": "ivory coast", "guinee bissau": "guinea bissau", libye: "libya", tunisie: "tunisia", "rd congo": "congo dr", algerie: "algeria", ouganda: "uganda", comores: "comoros", "cap vert": "cape verde", mauritanie: "mauritania", maroc: "morocco", "afrique du sud": "south africa", benin: "benin", barcelone: "barcelona", seville: "sevilla", naples: "napoli", valence: "valencia", inter: "internazionale", psg: "paris saint germain",
  "aek athenes": "aek athens", "sporting portugal": "sporting cp", rennes: "stade rennais", "kairat almaty": "kairat", atletico: "atletico madrid",
  dortmund: "borussia dortmund", leverkusen: "bayer leverkusen", "inter milan": "internazionale", "man city": "manchester city", "man united": "manchester united" };
const FOOT_STOP = new Set(["fc", "afc", "ac", "as", "sc", "cf", "rc", "ssc", "tsg", "vfb", "1"]);
function footTokens(name) {
  let p = plain(name);
  p = FOOT_ALIAS[p] || p;
  return p.split(" ").filter((w) => w && !FOOT_STOP.has(w));
}
export function footSame(a, b) { // tous les mots du nom le plus court sont dans le plus long
  const A = footTokens(a), B = footTokens(b);
  if (!A.length || !B.length) return false;
  const [s, l] = A.length <= B.length ? [A, B] : [B, A];
  return s.every((w) => l.includes(w));
}

// g = { home, away, hs, as } ; renvoie "gagne" / "perdu" / null (pronostic non reconnu)
export function footVerdict(pen, g) {
  const p = (pen || "").trim(), tot = g.hs + g.as;
  const side = (name) => { const h = footSame(name, g.home), a = footSame(name, g.away); return h === a ? null : h ? "h" : "a"; };
  const gf = (s) => (s === "h" ? g.hs : g.as), ga = (s) => (s === "h" ? g.as : g.hs);
  const ok = (b) => (b ? "gagne" : "perdu");
  let m;
  if (/half[- ]?time|first half|second half|corner|card/i.test(p)) return null;
  if (/^both teams to score$/i.test(p)) return ok(g.hs > 0 && g.as > 0);
  if ((m = p.match(/^over (\d+(?:\.\d)?) goals$/i))) return ok(tot > +m[1]);
  if ((m = p.match(/^under (\d+(?:\.\d)?) goals$/i))) return ok(tot < +m[1]);
  if ((m = p.match(/^(.+?) (?:to )?win and over (\d+(?:\.\d)?) goals$/i))) { const s = side(m[1]); return s ? ok(gf(s) > ga(s) && tot > +m[2]) : null; }
  if ((m = p.match(/^(.+?) to win$/i))) { const s = side(m[1]); return s ? ok(gf(s) > ga(s)) : null; }
  if ((m = p.match(/^(.+?) or draw$/i))) { const s = side(m[1]); return s ? ok(gf(s) >= ga(s)) : null; }
  if ((m = p.match(/^(.+?) to score (\d)\+ goals$/i))) { const s = side(m[1]); return s ? ok(gf(s) >= +m[2]) : null; }
  if ((m = p.match(/^(.+?) to score$/i))) { const s = side(m[1]); return s ? ok(gf(s) >= 1) : null; }
  if ((m = p.match(/^(.+?) over (\d+(?:\.\d)?) goals$/i))) { const s = side(m[1]); return s ? ok(gf(s) > +m[2]) : null; }
  return null;
}

function insertResult(block, res, fr, en, ar) {
  const lines = block.split("\n");
  const k = lines.findIndex((l) => l.startsWith("bookmaker:"));
  lines.splice(k + 1, 0, `resultat: ${res}`);
  const starts = lines.map((l, j) => (/^(analyse_en|analyse_ar|analyse)\s*:/.test(l) ? j : -1)).filter((j) => j >= 0);
  let last = lines.length - 1;
  while (last > 0 && !lines[last].trim()) last--;
  const ins = starts.map((s, n) => {
    const end = n + 1 < starts.length ? starts[n + 1] - 1 : last;
    const key = lines[s].split(":")[0].trim();
    return [end, key === "analyse" ? fr : key === "analyse_en" ? en : ar];
  }).sort((a, b) => b[0] - a[0]);
  for (const [end, txt] of ins) lines.splice(end + 1, 0, txt);
  return lines.join("\n");
}

const ESPN_UA = { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Accept": "application/json" };

// Modifie blocks (tableau) sur place ; renvoie les lignes « fait ». force = ignorer le filtre de date (tests)
export async function footPass(blocks, now = new Date(), force = false) {
  const todo = [];
  blocks.forEach((b, i) => {
    if (/^resultat:/m.test(b) || /^sport:\s*(basket|tennis|hockey)/m.test(b)) return;
    const comp = ((b.match(/^competition:\s*(.+)$/m) || [])[1] || "").trim(), d = (b.match(/^date:\s*(.+)$/m) || [])[1];
    if (!FOOT_LEAGUE[comp] || !d) return;
    const start = Date.parse(d.trim().replace(" ", "T") + ":00+01:00");
    if (isNaN(start)) return;
    // termine (2h15 apres le coup d'envoi) et pas plus vieux que 5 jours
    if (!force && (start + 135 * 60000 > now.getTime() || start < now.getTime() - 8 * 86400000)) return;
    todo.push({ i, start, lg: FOOT_LEAGUE[comp], day: new Date(start).toISOString().slice(0, 10).replace(/-/g, "") });
  });
  const cache = {}, done = [];
  for (const t of todo) {
    const key = `${t.lg}|${t.day}`;
    if (!(key in cache)) {
      cache[key] = [];
      for (const host of ["https://site.api.espn.com", "https://site.web.api.espn.com"]) {
        try {
          const r = await fetch(`${host}/apis/site/v2/sports/soccer/${t.lg}/scoreboard?dates=${t.day}`, { headers: ESPN_UA });
          if (!r.ok) continue;
          cache[key] = ((await r.json()).events || []).filter((ev) => ev.status?.type?.completed && /FULL_TIME|FINAL/.test(ev.status.type.name || "")).map((ev) => {
            const c = ev.competitions[0].competitors, h = c.find((x) => x.homeAway === "home"), a = c.find((x) => x.homeAway === "away");
            return { t: Date.parse(ev.date), home: h.team.displayName, away: a.team.displayName, hs: +h.score, as: +a.score };
          });
          break;
        } catch (e) { console.log("espn foot", e.message); }
      }
    }
    const b = blocks[t.i];
    const get = (k) => ((b.match(new RegExp("^" + k + ":\\s*(.+)$", "m")) || [])[1] || "").trim();
    const e1 = get("equipe1"), e2 = get("equipe2"), pen = get("pronostic_en");
    const g = cache[key].find((x) => Math.abs(x.t - t.start) <= 100 * 60000 && footSame(e1, x.home) && footSame(e2, x.away));
    if (!g || !pen) continue;
    const res = footVerdict(pen, g);
    if (!res) continue;
    const sc = `${g.hs}-${g.as}`;
    const fr = `Score final : ${e1} ${sc} ${e2}. ` + (res === "gagne" ? "Pronostic gagné ✅." : "Pronostic perdu ❌.");
    const en = `Final score: ${g.home} ${sc} ${g.away}. ` + (res === "gagne" ? "Prediction won ✅." : "Prediction lost ❌.");
    blocks[t.i] = insertResult(b, res, fr, en, `النتيجة النهائية: ${sc}. ${AR_RES[res]}`);
    done.push(`⚽ ${e1} ${sc} ${e2} : ${res === "gagne" ? "✅ gagné" : "❌ perdu"}`);
  }
  return done;
}

// ---- SECOURS : si la tache cloud Claude n'a rien publie aujourd'hui (limite atteinte, panne), le bot publie lui-meme
// 3 a 6 pronostics simples a 16h (Cameroun), a partir des cotes ESPN du fichier donnees/espn-du-jour.json.
// Seulement des paris que le bot sait corriger tout seul ensuite (victoire, double chance, X marque 2+ buts, plus de 1,5 but).
const SEC_COMP = { "eng.1": "Premier League", "esp.1": "Liga", "fra.1": "Ligue 1", "ita.1": "Serie A", "ger.1": "Bundesliga",
  "uefa.champions": "Ligue des Champions", "uefa.europa": "Ligue Europa", "uefa.europa.conf": "Ligue Conférence",
  "uefa.nations": "Ligue des nations UEFA", "caf.nations_qual": "Éliminatoires CAN 2027" };
const J_FR = ["dimanche", "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"], M_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"];
const J_EN = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], M_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const BK_FR = "La cote exacte dépend du bookmaker : compare avant de jouer. Tu peux jouer ce pronostic sur 1xBet, Melbet, Paripesa ou WinWin : inscris-toi avec le code promo FFN pour avoir ton bonus.";
const BK_EN = "Odds vary from one bookmaker to another, so compare before you bet. You can play this prediction on 1xBet, Melbet, Paripesa or WinWin: sign up with the promo code FFN to get your welcome bonus.";

function secOrd(n) { n = +n; return n + ((n % 100 >= 11 && n % 100 <= 13) ? "th" : ["th", "st", "nd", "rd"][n % 10] || "th"); }
function secProb(o) { return o < 0 ? -o / (-o + 100) : 100 / (o + 100); }
// « PSG -250 » -> { s: "dom" | "ext", v: -250 } (equipe nommee = favorite des bookmakers)
function secFav(g) {
  const m = (((g.cotes || {}).details) || "").match(/^(\S+)\s+([+-]?\d+(?:\.\d+)?)$/);
  if (!m || !g.dom || !g.ext) return null;
  const ab = m[1].toUpperCase();
  const s = (g.dom.ab || "").toUpperCase() === ab ? "dom" : (g.ext.ab || "").toUpperCase() === ab ? "ext" : null;
  return s ? { s, v: +m[2] } : null;
}
const secNum = (x, fr) => (fr ? String(x).replace(".", ",") : String(x));
function secForme(f, fr) { return (f || "").slice(-5).split("").map((c) => (fr ? { W: "V", D: "N", L: "D" }[c] || c : c)).join("-"); }
function secRank(tab, n) { return (tab || []).find((t) => plain(t.n) === plain(n)); }
function secWhen(utc, fr, nba) {
  const t = new Date(Date.parse(utc) + 3600000); // heure de Douala
  const hh = String(t.getUTCHours()).padStart(2, "0"), mm = String(t.getUTCMinutes()).padStart(2, "0");
  const u = new Date(Date.parse(utc)), uh = String(u.getUTCHours()).padStart(2, "0");
  const d = fr ? `${J_FR[t.getUTCDay()]} ${t.getUTCDate()} ${M_FR[t.getUTCMonth()]}` : `${J_EN[t.getUTCDay()]} ${t.getUTCDate()} ${M_EN[t.getUTCMonth()]}`;
  if (fr) return `${nba ? "Début du match" : "Coup d'envoi"} ${d} à ${+hh}h${mm} à Douala, ${+uh}h${mm} à Abidjan et Dakar.`;
  return `${nba ? "Tip-off" : "Kick-off"} ${d} at ${hh}:${mm} in Douala and Lagos, ${uh}:${mm} in Accra and Dakar.`;
}
function secDeja(text, utc, a, b) { // ce match est-il deja dans matchs.txt (meme jour, memes equipes) ?
  const day = new Date(Date.parse(utc) + 3600000).toISOString().slice(0, 10);
  return text.replace(/\r/g, "").split("\n---\n").some((bl) => {
    const g = (k) => ((bl.match(new RegExp("^" + k + ":\\s*(.+)$", "m")) || [])[1] || "").trim();
    return g("date").startsWith(day) && ((footSame(g("equipe1"), a) && footSame(g("equipe2"), b)) || (footSame(g("equipe1"), b) && footSame(g("equipe2"), a)));
  });
}

// Choisit les pronostics de secours. snap = donnees/espn-du-jour.json, text = matchs.txt. Renvoie [{bloc, ligne}]
export function secoursPicks(snap, text, now = new Date()) {
  const from = now.getTime() + 45 * 60000;
  const to = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate() + 1, 12, 0); // demain 13h Cameroun (prochaine tache cloud)
  const inWin = (g) => { const t = Date.parse(g.utc); return g.etat === "pre" && t >= from && t <= to; };
  const foot = [];
  for (const [lg, games] of Object.entries(snap.foot || {})) {
    if (!SEC_COMP[lg]) continue;
    for (const g of games) {
      if (!inWin(g) || secDeja(text, g.utc, g.dom.n, g.ext.n)) continue;
      const f = secFav(g), tot = +((g.cotes || {}).total) || 0;
      const fav = f ? g[f.s] : null, p = f ? secProb(f.v) : 0;
      let k = null, conf = 0;
      if (fav && p >= 0.8 && tot >= 3.5) { k = "2buts"; conf = p; }
      else if (fav && p >= 0.72) { k = "victoire"; conf = p; }
      else if (fav && p >= 0.55) { k = "double"; conf = Math.min(0.9, p + 0.17); }
      else if (tot >= 3.5) { k = "over15"; conf = 0.74; }
      if (k) foot.push({ lg, g, f, fav, p, tot, k, conf });
    }
  }
  foot.sort((x, y) => y.conf - x.conf);
  const nba = [];
  for (const g of snap.nba || []) {
    if (!inWin(g) || secDeja(text, g.utc, g.dom.n, g.ext.n)) continue;
    const f = secFav(g);
    if (f && Math.abs(f.v) >= 6) nba.push({ g, f, fav: g[f.s], spread: Math.abs(f.v), tot: +((g.cotes || {}).total) || 0 });
  }
  nba.sort((x, y) => y.spread - x.spread);
  const out = [];
  for (const c of foot.slice(0, 4)) out.push(secFootBloc(c, snap));
  for (const c of nba.slice(0, 2)) out.push(secNbaBloc(c, snap));
  return out;
}

function secFootBloc(c, snap) {
  const { lg, g, fav, p, tot, k } = c, F = fav ? fav.n : "", pc = Math.round(p * 100);
  const P = { "2buts": [`${F} marque au moins 2 buts`, `${F} to score 2+ goals`, `${F} marca al menos 2 goles`],
    victoire: [`${F} gagne`, `${F} to win`, `Gana ${F}`],
    double: [`${F} ou match nul`, `${F} or draw`, `${F} o empate`],
    over15: ["Plus de 1,5 but dans le match", "Over 1.5 goals", "Más de 1,5 goles"] }[k];
  const tab = (snap.classements || {})[lg];
  const desc = (t, fr) => {
    const r = secRank(tab, t.n), fo = secForme(t.form, fr);
    if (fr) return `${t.n}${r ? ` est ${+r.rang === 1 ? "1er" : r.rang + "e"} avec ${r.pts} points (${r.bp} buts marqués, ${r.bc} encaissés)` : ` a un bilan de ${t.rec} (V-N-D)`}${fo ? `, forme récente ${fo}` : ""}.`;
    return `${t.n}${r ? ` are ${secOrd(r.rang)} with ${r.pts} points (${r.bp} scored, ${r.bc} conceded)` : ` have a ${t.rec} record (W-D-L)`}${fo ? `, recent form ${fo}` : ""}.`;
  };
  const why = {
    "2buts": [`Les bookmakers donnent ${F} très largement favori (environ ${pc} % de chances de gagner) et le match est annoncé avec beaucoup de buts (ligne à ${secNum(tot, 1)}).`,
      `Bookmakers make ${F} clear favourites (about ${pc}% to win) and expect plenty of goals (line at ${tot}).`],
    victoire: [`Les bookmakers donnent ${F} nettement favori : environ ${pc} % de chances de gagner.`, `Bookmakers make ${F} clear favourites: about ${pc}% to win.`],
    double: [`${F} part favori (environ ${pc} % de victoire) : avec le match nul en plus, ce pari couvre deux résultats sur trois.`,
      `${F} start as favourites (about ${pc}% to win): adding the draw covers two results out of three.`],
    over15: [`Le match est annoncé ouvert (ligne de buts à ${secNum(tot, 1)}) : 2 buts ou plus, c'est le scénario le plus probable.`,
      `This one is expected to be open (goal line at ${tot}): two goals or more is the most likely scenario.`] }[k];
  const fr = [secWhen(g.utc, 1), desc(g.dom, 1) + " " + desc(g.ext, 1), why[0], `Mon choix : ${P[0]}.`, BK_FR].join("\n");
  const en = [secWhen(g.utc, 0), desc(g.dom, 0) + " " + desc(g.ext, 0), why[1], `My pick: ${P[1]}.`, BK_EN].join("\n");
  const date = new Date(Date.parse(g.utc) + 3600000).toISOString().slice(0, 16).replace("T", " ");
  return { ligne: `⚽ ${g.dom.n} – ${g.ext.n} : ${P[0]}`, bloc: [`date: ${date}`, `competition: ${SEC_COMP[lg]}`, `equipe1: ${g.dom.n}`, `equipe2: ${g.ext.n}`,
    `pronostic: ${P[0]}`, `pronostic_en: ${P[1]}`, `pronostic_es: ${P[2]}`, "cote:", "bookmaker: 1xbet", `analyse_en: ${en}`, `analyse: ${fr}`].join("\n") };
}

function secNbaBloc(c, snap) {
  const { g, fav, spread, tot } = c, F = fav.n;
  const st = (t) => secRank(snap.nbaClassement, t.n);
  const line = (t, fr) => { const s = st(t); const m = s && s.moyPour ? (fr ? ` marque ${secNum(s.moyPour, 1)} points par match et en encaisse ${secNum(s.moyContre, 1)}` : ` score ${s.moyPour} points per game and allow ${s.moyContre}`) : "";
    return fr ? `${t.n} (${t.rec})${m}.` : `${t.n} (${t.rec})${m}.`; };
  const fr = [secWhen(g.utc, 1, 1), line(g.dom, 1) + " " + line(g.ext, 1),
    `Les bookmakers donnent ${F} favori de ${secNum(spread, 1)} points${tot ? ` (total attendu : ${secNum(tot, 1)} points)` : ""} : un écart assez grand pour jouer la victoire simple.`,
    `Mon choix : Victoire des ${F}.`, BK_FR].join("\n");
  const en = [secWhen(g.utc, 0, 1), line(g.dom, 0) + " " + line(g.ext, 0),
    `Bookmakers make ${F} ${spread}-point favourites${tot ? ` (expected total: ${tot})` : ""}: a big enough gap to back the straight win.`,
    `My pick: ${F} to win.`, BK_EN].join("\n");
  const date = new Date(Date.parse(g.utc) + 3600000).toISOString().slice(0, 16).replace("T", " ");
  return { ligne: `🏀 ${g.ext.n} @ ${g.dom.n} : Victoire des ${F}`, bloc: ["date: " + date, "competition: NBA", "sport: basket", `equipe1: ${g.dom.n}`, `equipe2: ${g.ext.n}`,
    `pronostic: Victoire des ${F}`, `pronostic_en: ${F} to win`, `pronostic_es: Gana ${F}`, "cote:", "bookmaker: 1xbet", `analyse_en: ${en}`, `analyse: ${fr}`].join("\n") };
}

// Reveille l'atelier GitHub « Analyse quotidienne » (analyse/production.py). Aucune ecriture dans le depot, aucun message.
export async function lancerAnalyse(env, when = new Date()) {
  const r = await gh(env, "dispatches", { method: "POST", body: JSON.stringify({ event_type: "analyse-quotidienne", client_payload: { heure: when.toISOString() } }) });
  if (r.status !== 204) throw new Error(`GitHub ${r.status} (réveil de l'analyse)`);
  return "analyse quotidienne : atelier GitHub réveillé";
}

// Pronostics deja publies dont le match n'a pas encore commence, d'ici demain 13h (Cameroun).
// C'est eux qui decident du rattrapage : une mise a jour qui n'ajoute qu'un resultat ne compte pas.
export function pronosAVenir(text, now = new Date()) {
  const from = now.getTime(), to = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate() + 1, 12, 0);
  return text.replace(/\r/g, "").split("\n---\n").filter((bl) => {
    const d = bl.match(/^date:\s*(\d{4}-\d\d-\d\d) (\d\d:\d\d)/m);
    if (!d || /^resultat:/m.test(bl)) return false;
    const t = Date.parse(`${d[1]}T${d[2]}:00+01:00`);
    return t > from && t <= to;
  }).length;
}

export async function secours(env, now = new Date(), dry = false) {
  const cur = await lireMatchs(env);
  const avenir = pronosAVenir(cur.text, now);
  if (avenir && !dry) return `secours inutile : ${avenir} pronostic(s) à venir déjà sur le site`;
  const snap = JSON.parse((await ghLire(env, "donnees/espn-du-jour.json")).text);
  if (now.getTime() - Date.parse(snap.cree) > 8 * 3600000) throw new Error("données ESPN du jour trop vieilles : pas de pronostic de secours");
  const picks = secoursPicks(snap, cur.text, now);
  if (!picks.length) return "secours : aucun match assez sûr dans les cotes du jour";
  if (dry) return "TEST (rien écrit) :\n" + picks.map((p) => p.bloc).join("\n---\n");
  const out = cur.text.replace(/\s*$/, "") + "\n---\n" + picks.map((p) => p.bloc).join("\n---\n") + "\n";
  await ecrireMatchs(env, cur, out, `Pronostics de secours (bot) : ${picks.length} match(s)`);
  return `pronostics de secours publiés (${picks.length})\n` + picks.map((p) => p.ligne).join("\n") + `\nLe fichier passe de ${cur.n.matchs} à ${compter(out).matchs} matchs.`;
}

// ---------------------------------------------------------------- Resultats TENNIS automatiques (ATP, scores ESPN)
// Seulement les pronostics « X to win » et les matchs vraiment termines (STATUS_FINAL) : abandon, forfait... = laisse a la main.
export function tennisVerdict(pen, comp) {
  // comp = [{ n: nom, w: gagnant (bool), ls: [jeux par set] }, ...]
  const pick = plain((((pen || "").match(/^(.+?)\s+to win$/i) || [])[1]) || "");
  if (!pick || comp.length !== 2) return null;
  const mine = comp.filter((c) => plain(c.n).split(" ").includes(pick.split(" ").pop()));
  if (mine.length !== 1) return null;
  return mine[0].w ? "gagne" : "perdu";
}

export async function tennisPass(blocks, now = new Date()) {
  const todo = [];
  blocks.forEach((b, i) => {
    if (/^resultat:/m.test(b) || !/^sport:\s*tennis/m.test(b)) return;
    const d = (b.match(/^date:\s*(.+)$/m) || [])[1];
    if (!d) return;
    const start = Date.parse(d.trim().replace(" ", "T") + ":00+01:00");
    // au moins 1h apres le debut prevu, pas plus vieux que 5 jours
    if (isNaN(start) || start + 3600000 > now.getTime() || start < now.getTime() - 5 * 86400000) return;
    todo.push({ i, day: new Date(start).toISOString().slice(0, 10).replace(/-/g, "") });
  });
  const cache = {}, done = [];
  for (const t of todo) {
    if (!(t.day in cache)) {
      cache[t.day] = [];
      for (const host of ["https://site.api.espn.com", "https://site.web.api.espn.com"]) {
        try {
          const r = await fetch(`${host}/apis/site/v2/sports/tennis/atp/scoreboard?dates=${t.day}`, { headers: ESPN_UA });
          if (!r.ok) continue;
          for (const ev of (await r.json()).events || []) {
            for (const g of ev.groupings || []) {
              if (!/singles/i.test(g.grouping?.displayName || "")) continue;
              for (const c of g.competitions || []) {
                const st = c.status?.type || {};
                if (!st.completed || st.name !== "STATUS_FINAL") continue;
                cache[t.day].push((c.competitors || []).map((x) => ({ n: x.athlete?.displayName || "", w: !!x.winner, ls: (x.linescores || []).map((l) => Math.round(l.value)) })));
              }
            }
          }
          break;
        } catch (e) { console.log("espn tennis", e.message); }
      }
    }
    const b = blocks[t.i];
    const get = (k) => ((b.match(new RegExp("^" + k + ":\\s*(.+)$", "m")) || [])[1] || "").trim();
    const e1 = get("equipe1"), e2 = get("equipe2"), pen = get("pronostic_en");
    const same = (a, x) => { const A = plain(a).split(" "), X = plain(x).split(" "); return A[A.length - 1] === X[X.length - 1]; };
    const comp = cache[t.day].find((c) => c.length === 2 && ((same(e1, c[0].n) && same(e2, c[1].n)) || (same(e1, c[1].n) && same(e2, c[0].n))));
    if (!comp) continue;
    const res = tennisVerdict(pen, comp);
    if (!res) continue;
    const p1 = same(e1, comp[0].n) ? comp[0] : comp[1], p2 = p1 === comp[0] ? comp[1] : comp[0];
    const sets1 = p1.ls.filter((v, k) => v > (p2.ls[k] ?? 0)).length, sets2 = p2.ls.filter((v, k) => v > (p1.ls[k] ?? 0)).length;
    const detail = p1.ls.map((v, k) => `${v}-${p2.ls[k] ?? 0}`).join(", ");
    const sc = `${sets1}-${sets2}`;
    const fr = `Score final : ${e1} ${sc} ${e2} (${detail}). ` + (res === "gagne" ? "Pronostic gagné ✅." : "Pronostic perdu ❌.");
    const en = `Final score: ${e1} ${sc} ${e2} (${detail}). ` + (res === "gagne" ? "Prediction won ✅." : "Prediction lost ❌.");
    blocks[t.i] = insertResult(b, res, fr, en, `النتيجة النهائية: ${sc} (${detail}). ${AR_RES[res]}`);
    done.push(`🎾 ${e1} ${sc} ${e2} : ${res === "gagne" ? "✅ gagné" : "❌ perdu"}`);
  }
  return done;
}

// ---------------------------------------------------------------- Résultats validés (message « bilan » ou 21h chaque jour)
async function sendBilan(env, date = new Date(), hours = 26) {
  let list = [];
  try { list = await (await fetch(`${SITE}/resultats.json?t=${Date.now()}`)).json(); } catch (e) { return "bilan : resultats.json illisible (" + e.message + ")"; }
  const t = date.getTime();
  const res = list.filter((m) => { const s = Date.parse(`${m.d}T${m.h}:00+01:00`); return s <= t && s >= t - hours * 3600000 && (m.res === "gagne" || m.res === "perdu"); });
  if (!res.length) return "bilan : aucun résultat récent";
  const won = res.filter((m) => m.res === "gagne").length;
  let s = "✅ RÉSULTATS VALIDÉS\n🇬🇧 CONFIRMED RESULTS\n";
  for (const m of res) {
    const sc = m.sc ? ` ${m.sc} ` : " – ";
    s += `\n${m.res === "gagne" ? "✅" : "❌"} ${m.e1}${sc}${m.e2}\n   ${m.p}${m.p_en && m.p_en !== m.p ? " · " + m.p_en : ""}\n`;
  }
  s += `\n📊 ${won}/${res.length} pronostics gagnés · ${won}/${res.length} predictions won\n`;
  const week = list.filter((m) => { const x = Date.parse(`${m.d}T${m.h}:00+01:00`); return x <= t && x >= t - 7 * 86400000 && (m.res === "gagne" || m.res === "perdu"); });
  const wWon = week.filter((m) => m.res === "gagne").length;
  if (week.length > res.length) s += `📈 7 derniers jours : ${wWon}/${week.length} gagnés (${Math.round(100 * wWon / week.length)} %) · Last 7 days: ${wWon}/${week.length} won\n`;
  s += `🔎 Vérifie toi-même sur le site, tout est publié AVANT les matchs :\n🇬🇧 Check it yourself, everything is posted BEFORE kick-off:\n👉 ${SITE}/pronostics.html#termines\n\n` + EN.resp;
  if (s.length > 4000) s = s.slice(0, 3990) + "…";
  await tg(env, "sendMessage", { chat_id: channelOf(env), text: s, disable_web_page_preview: true });
  return `bilan publié (${won}/${res.length})`;
}

// ---------------------------------------------------------------- Message recu
async function handleUpdate(update, env) {
  const msg = update.message;
  if (!msg || !msg.chat) return;
  const chatId = msg.chat.id;
  const userId = String((msg.from || {}).id || "");
  const allowed = (env.TELEGRAM_ALLOWED_ID || "").split(",").map((s) => s.trim()).filter(Boolean);
  if (!allowed.includes(userId)) {
    await reply(env, chatId, `⛔ Bot privé. Ton identifiant Telegram est : ${userId}`);
    return;
  }

  if (msg.text && msg.text.trim().startsWith("/")) { await handleCommand(env, chatId, userId, msg.text); return; }
  if (msg.text && /^\s*\/?(bilan|resultats|résultats)\s*$/i.test(msg.text)) {
    let out;
    try { out = await sendBilan(env, new Date(), 36); } catch (e) { out = "erreur : " + e.message; }
    await reply(env, chatId, out.startsWith("bilan publié") ? `✅ Résultats publiés dans le canal ${channelOf(env)} ${out.slice(13)}` : "ℹ️ " + out);
    return;
  }
  if (msg.text && /^\s*(score|scores)\b/i.test(msg.text)) { await handleScores(env, chatId, msg.text); return; }
  if (msg.text && /^\s*codes?\s+\S/i.test(msg.text)) { await handleCodes(env, chatId, msg.text); return; }

  const ef = (msg.text || msg.caption || "").trim().match(/^(?:tpi|pair)[ /]*(?:impair )?\s*(1\s*x\s*bet|melbet)(?:\s+\d{1,2}[/.-]\d{1,2}\S*)?\s+(?:[eé]ffacer|supprimer|retirer|enlever)(?:\s+\d{1,2}[/.-]\d{1,2}\S*)?\s*\.?$/i);
  if (ef) {
    try { const r = await daterCoupon(env, COUPONS_DATES[/melbet/i.test(ef[1]) ? 1 : 0], null, null, msg.message_id); const bk = /melbet/i.test(ef[1]) ? "Melbet" : "1xBet"; await reply(env, chatId, r ? `✅ Coupon ${bk} retiré du site, aujourd'hui et demain. Une page déjà ouverte, ou ouverte dans les cinq minutes, peut encore le montrer jusqu'à minuit. S'il est dans le canal, supprime-le aussi là-bas.` + aRenvoyer(r) : `ℹ️ Rien n'a été retiré : tu as envoyé une photo ${bk} après ce message. Pour tout retirer, écris de nouveau : tpi ${bk.toLowerCase()} effacer`); }
    catch (e) { console.log("effacer", e.message); await reply(env, chatId, `⚠️ Le coupon n'est pas retiré du site (${cause(e)}).` + (/ouvre claude|GitHub 40[13]/i.test(e.message) ? "" : " Réessaie dans 5 minutes.")); }
    return;
  }

  let fileId = null, asPhoto = true;
  if (msg.photo && msg.photo.length) fileId = msg.photo[msg.photo.length - 1].file_id;
  else if (msg.document && String(msg.document.mime_type || "").startsWith("image/")) { fileId = msg.document.file_id; asPhoto = false; }
  if (!fileId) { await reply(env, chatId, HELP); return; }

  const v = parseVip(msg.caption);
  if (v) {
    let st;
    try {
      const info = await tg(env, "getFile", { file_id: fileId });
      const img = await fetch(`https://api.telegram.org/file/bot${env.TELEGRAM_BOT_TOKEN}/${info.file_path}`);
      const bytes = await img.arrayBuffer();
      await addVipProof(env, bytes, v);
      st = `✅ Ticket ajouté à la galerie VIP du site (visible dans 5 minutes environ).\n${v.titre}${v.cote ? " · cote " + v.cote : ""}${v.gain ? " · " + v.gain : ""}\nIl sera aussi utilisé dans les rappels VIP de 13h.`;
      if (!v.cote) st += "\nℹ️ Astuce : ajoute la cote et le gain sur la 2e ligne, ex : Rennes – OFI · cote 11 · 3 850 000 F";
    } catch (e) {
      console.log("vip", e.message);
      st = "⚠️ Impossible d'ajouter le ticket au site (vérifie la clé GITHUB_TOKEN dans Cloudflare).";
    }
    if (v.toChannel) {
      try {
        await tg(env, asPhoto ? "sendPhoto" : "sendDocument", { chat_id: channelOf(env), caption: withEn(VIP_POST, EN.vip_post), [asPhoto ? "photo" : "document"]: fileId });
        st += `\n📢 Publié dans le canal ${channelOf(env)}.`;
      } catch (e) { st += "\n⚠️ Impossible de publier dans le canal."; }
    }
    await reply(env, chatId, st);
    return;
  }

  const c = parseCaption(msg.caption);
  if (!c.label) { await reply(env, chatId, /^(tpi|pair)/.test(norm((msg.caption || "").split("\n")[0])) ? aideDate(msg.caption) : "❓ Légende non reconnue.\n\n" + HELP); return; }
  const date = COUPONS_DATES.includes(c.file) && jourCoupon(c.jour), jm = date && date.slice(8) + "/" + date.slice(5, 7);
  if (COUPONS_DATES.includes(c.file) && !date) {
    await reply(env, chatId, aideDate(msg.caption)); return;
  }
  const dater = (t) => (jm && t ? t.replaceAll("{jour}", jm) : t);
  const post = channelText(dater(c.text), c.comment, dater(c.file ? EN.targets[c.file] : null));
  let status, rate = false, publie = false, depasse = false;

  if (c.toSite && c.file) {
    try {
      // pour le site : version 1280 px de Telegram (3 fois plus legere, toujours lisible sur telephone)
      let siteId = fileId;
      if (msg.photo && msg.photo.length) {
        const okSizes = msg.photo.filter((s) => Math.max(s.width || 0, s.height || 0) <= 1280);
        if (okSizes.length) siteId = okSizes[okSizes.length - 1].file_id;
      }
      const info = await tg(env, "getFile", { file_id: siteId });
      const img = await fetch(`https://api.telegram.org/file/bot${env.TELEGRAM_BOT_TOKEN}/${info.file_path}`);
      const bytes = await img.arrayBuffer(), o = new Uint8Array(bytes);
      // JPEG, PNG ou WebP ? Sinon c'est un message d'erreur qui serait enregistre a la place de la photo
      if (!img.ok || !((o[0] === 0xff && o[1] === 0xd8) || (o[0] === 0x89 && o[1] === 0x50) || (o[0] === 0x52 && o[8] === 0x57))) throw new Error(`photo illisible (Telegram ${img.status}, ${o.length} octets)`);
      const { commit, meme, vieux } = await (c.file === "cote2.jpg" ? poserCote2(env, c, bytes, msg.message_id) : reessayer(() => saveToGithub(env, c.file, bytes, c.label)));
      const jours = vieux ? null : date ? await daterCoupon(env, c.file, date, commit, msg.message_id) : [];
      depasse = !jours;
      status = depasse ? `ℹ️ Photo reçue, mais tu as envoyé un message plus récent pour ${c.label} : c'est lui qui compte. Cette photo n'est ni sur le site ni dans le canal.` : `✅ Reçu ! ${c.label} (${c.file}, ${Math.round(bytes.byteLength / 1024)} Ko).` + (date && meme ? "\n⚠️ C'est exactement la même photo que la dernière fois : est-ce bien le coupon du jour ?" : "") + (date ? `\nSur le site, il s'affiche seulement le ${jm}, de minuit à minuit (heure du Cameroun).${date === jourCameroun() ? " Il peut mettre dix minutes à apparaître : ne renvoie pas la photo." : ""} Vérifie que ses matchs sont bien ceux du ${jm} et que ses paris sont bien pair ou impair.` + (jours.length > 1 ? `\nJours programmés : ${jours.join(" et ")}.` : "") + aRenvoyer(jours) + `\nErreur ? Pour le retirer du site, écris : ${c.file === "tpi-melbet.jpg" ? "tpi melbet" : "tpi 1xbet"} effacer` : "\nSur le site dans quelques minutes.");
      if (c.file === "result-photo.jpg") {
        // « resultat » : la photo s'ajoute aussi au mur des tickets de la page Résultats (elle s'y accumule)
        const pv = parseVip("vip\n" + (c.comment || ""));
        const info = pv && (pv.cote || pv.gain) ? pv : { titre: "⚽ Ticket gagnant", cote: "", gain: "" };
        await addVipProof(env, bytes, info);
        status += "\n🏆 Ajouté aussi à la page Résultats du site (mur des tickets gagnants).";
      }
    } catch (e) {
      console.log("site", e.message);
      status = `⚠️ Le coupon n'est pas à jour sur le site (${cause(e)}).`; rate = !/ouvre claude/i.test(e.message);
    }
  } else {
    status = "✅ Reçu ! Publication dans le canal seulement (le site ne change pas).";
  }

  if (depasse) { await reply(env, chatId, status); return; }
  if (c.toChannel) {
    try {
      const key = asPhoto ? "photo" : "document";
      await tg(env, asPhoto ? "sendPhoto" : "sendDocument", { chat_id: channelOf(env), caption: post, [key]: fileId });
      status += `\n📢 Publié dans le canal ${channelOf(env)}.`; publie = true;
    } catch (e) {
      console.log("canal", e.message);
      status += "\n⚠️ Impossible de publier dans le canal : vérifie que le bot est administrateur du canal.";
    }
  }
  if (rate) status += "\nDans 5 minutes, renvoie la photo " + (asPhoto ? "" : "(comme photo, pas comme fichier) ") + (publie ? "avec le mot « site » à la fin de la première ligne de la légende : sans ce mot, elle partirait deux fois dans le canal." : "avec la même légende.");
  await reply(env, chatId, status);
  await reply(env, chatId, "📋 Texte pour ta chaîne WhatsApp (appui long → Copier) :\n\n" + post);
}

// ---------------------------------------------------------------- Promo 6h / 21h
export function pickIndex(date) {
  const days = Math.floor((Date.UTC(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate()) - Date.UTC(2026, 0, 1)) / 86400000);
  const slot = date.getUTCHours() < 12 ? 0 : 1;
  return (days * 2 + slot) % PROMOS.length;
}

// Image neuve du jour (fabriquee chaque mois par scripts/visuels.py) : promo/visuels/AAAA-MM/JJ-matin.jpg ou JJ-soir.jpg
const VISUELS = "https://raw.githubusercontent.com/fokamjeanmarc2004-cloud/marc-pronostic-api/main/promo/visuels";
function visuelDuJour(date) {
  const d = date.toISOString();
  return `${VISUELS}/${d.slice(0, 7)}/${d.slice(8, 10)}-${date.getUTCHours() < 12 ? "matin" : "soir"}.jpg`;
}

async function sendPromo(env, index, date = new Date()) {
  const p = PROMOS[index];
  const hour = new Date().toISOString().slice(0, 13).replace(/\D/g, "");
  const image = p.image === "COUPON_DU_JOUR" ? `${COUPON_DU_JOUR}?t=${hour}` : p.image;
  // le coupon du jour garde la vraie photo ; les autres messages prennent l'image neuve du jour si elle existe
  let fresh = null;
  if (p.image !== "COUPON_DU_JOUR" && index === pickIndex(date)) {
    const url = visuelDuJour(date);
    try { if ((await fetch(url, { method: "HEAD" })).ok) fresh = url; } catch (e) { console.log("visuel", e.message); }
  }
  let body = p.text;
  if (body.includes("__STICKERS__")) {
    let link = null;
    try { link = await stickerSetLink(env); } catch (e) { console.log("stickers", e.message); }
    body = link ? body.replace("__STICKERS__", link) : body.replace(/🔥 Stickers[^\n]*\n__STICKERS__\n\n/, "");
  }
  const text = withEn(body, EN.promos[index]);
  for (const img of [fresh, image]) {
    if (!img) continue;
    try {
      await tg(env, "sendPhoto", { chat_id: channelOf(env), photo: img, caption: text });
      return `message ${index + 1} publié (${img === fresh ? "image neuve du jour" : "image"})`;
    } catch (e) {
      console.log("image", e.message);
    }
  }
  await tg(env, "sendMessage", { chat_id: channelOf(env), text });
  return `message ${index + 1} publié (texte)`;
}

// ---------------------------------------------------------------- 13h (Cameroun) : VIP le dimanche seulement, un sujet par jour sinon
function weekOf(date) {
  return Math.floor((Date.UTC(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate()) - Date.UTC(2026, 0, 1)) / 86400000 / 7);
}

async function sendMidi(env, date = new Date()) {
  const wd = date.getUTCDay();
  if (wd === 0) return sendVip(env, date);
  const m = wd === 4 ? MIDI_BK[weekOf(date) % MIDI_BK.length] : MIDI[wd];
  const text = withEn(m.text, wd === 4 ? EN.midibk[weekOf(date) % MIDI_BK.length] : EN.midi[wd]);
  const d = date.toISOString();
  const fresh = `${VISUELS}/${d.slice(0, 7)}/${d.slice(8, 10)}-midi.jpg`;
  let ok = false;
  try { ok = (await fetch(fresh, { method: "HEAD" })).ok; } catch (e) { console.log("visuel midi", e.message); }
  for (const img of [ok ? fresh : null, m.image]) {
    if (!img) continue;
    try {
      await tg(env, "sendPhoto", { chat_id: channelOf(env), photo: img, caption: text });
      return `message de 13h publié (${img === fresh ? "image neuve du jour" : "image"})`;
    } catch (e) { console.log("image midi", e.message); }
  }
  await tg(env, "sendMessage", { chat_id: channelOf(env), text });
  return "message de 13h publié (texte)";
}

async function sendVip(env, date = new Date()) {
  const vi = weekOf(date) % VIP_RAPPELS.length;
  const text = withEn(VIP_RAPPELS[vi], EN.vip[vi]);
  const d = date.toISOString();
  const fresh = `${VISUELS}/${d.slice(0, 7)}/${d.slice(8, 10)}-vip.jpg`;
  let ok = false;
  try { ok = (await fetch(fresh, { method: "HEAD" })).ok; } catch (e) { console.log("visuel vip", e.message); }
  for (const img of [ok ? fresh : null, VIP_IMAGE]) {
    if (!img) continue;
    try {
      await tg(env, "sendPhoto", { chat_id: channelOf(env), photo: img, caption: text });
      return `rappel VIP publié (${img === fresh ? "image neuve du jour" : "image VIP"})`;
    } catch (e) { console.log("image vip", e.message); }
  }
  await tg(env, "sendMessage", { chat_id: channelOf(env), text });
  return "rappel VIP publié (texte)";
}

// ---------------------------------------------------------------- 6h : mes pronostics du jour (liens vers les analyses du site)
// Treve internationale : jusqu'a cette date (heure de Douala), le canal ne recoit QUE les pronostics (minuit et 6h), pas de promo
const PAUSE_PROMO_JUSQUA = "2026-11-20";
function enPause(date) { return new Date(date.getTime() + 3600000).toISOString().slice(0, 10) < PAUSE_PROMO_JUSQUA; }

// moment = "nuit" (envoi de minuit : matchs avant 6h, NBA) ou "jour" (envoi de 6h : matchs a partir de 6h)
// Pages de pronostics deja annoncees dans le canal : on lit l'apercu public du canal (lecture seule, rien n'est ecrit).
// Renvoie null si l'apercu est illisible (dans le doute, on n'ajoute alors aucune annonce « nouveaux »).
export async function dejaAnnonces(env, depuis) {
  const canal = channelOf(env).replace(/^@/, "");
  if (!/^[A-Za-z][A-Za-z0-9_]{3,}$/.test(canal)) return null;
  const vus = new Set();
  let before = "";
  for (let page = 0; page < 3; page++) {
    let html;
    try {
      const r = await fetch(`https://t.me/s/${canal}${before}`, { headers: { "User-Agent": ESPN_UA["User-Agent"] } });
      if (!r.ok) return null;
      html = await r.text();
    } catch (e) { return null; }
    const blocs = html.split('<div class="tgme_widget_message_wrap').slice(1);
    if (!blocs.length) return page ? vus : null;
    let plusVieux = Infinity, minId = Infinity;
    for (const b of blocs) {
      const t = Date.parse((b.match(/<time[^>]*datetime="([^"]+)"/) || [])[1] || "");
      const id = +((b.match(/data-post="[^"\/]+\/(\d+)"/) || [])[1] || 0);
      if (id) minId = Math.min(minId, id);
      if (isNaN(t)) continue;
      plusVieux = Math.min(plusVieux, t);
      if (t < depuis) continue;
      for (const m of b.matchAll(/cousinmarc-pronostic\.com\/([a-z0-9-]+)\.html/g)) vus.add(m[1]);
    }
    if (plusVieux < depuis || !isFinite(minId)) break;
    before = `?before=${minId}`;
  }
  return vus;
}

const AUTO_TXT = "ℹ️ Analyses automatiques, distinctes du coupon Côte de 2 de Cousin Marc.\n🇬🇧 Automatic analyses, separate from Cousin Marc's Côte de 2 coupon.\n";

// moment : « jour » (6h : matchs de la journee), « nuit » (21h : matchs avant 6h), « nouveaux » (13h, 13h40, 16h, 21h :
// pronostics du jour meme pas encore annonces, dont le match commence dans plus de 10 minutes).
// reel = l'heure vraie (pour « nuit », date est decalee vers le lendemain) : un match deja commence n'est jamais annonce.
export async function sendAnalyses(env, date = new Date(), moment = "jour", reel = date) {
  const day = new Date(date.getTime() + 3600000).toISOString().slice(0, 10); // date du jour a Douala (UTC+1)
  let list = [];
  try { list = await (await fetch(`${SITE}/matchs.json?t=${Date.now()}`)).json(); } catch (e) { return "analyses : matchs.json illisible (" + e.message + ")"; }
  const nuit = moment === "nuit", neuf = moment === "nouveaux";
  const limite = reel.getTime() + (neuf ? 10 * 60000 : 0); // « nouveaux » : le match commence dans plus de 10 minutes
  let today = list.filter((m) => m.d === day && (nuit ? m.h < "06:00" : m.h >= "06:00") && Date.parse(`${m.d}T${m.h}:00+01:00`) > limite).sort((a, b) => (a.h < b.h ? -1 : a.h > b.h ? 1 : 0));
  if (!today.length) return `analyses (${moment}) : aucun match`;
  const vus = await dejaAnnonces(env, date.getTime() - 30 * 3600000);
  if (vus) today = today.filter((m) => !vus.has(m.slug));
  else if (neuf) return "analyses (nouveaux) : aperçu du canal illisible, rien envoyé pour ne pas risquer un doublon";
  if (!today.length) return `analyses (${moment}) : tout est déjà annoncé`;
  const pause = enPause(date);
  const CHUNK = 8; // 8 matchs par message (limite Telegram : 4096 caracteres)
  const parts = [];
  for (let i = 0; i < today.length; i += CHUNK) parts.push(today.slice(i, i + CHUNK));
  // bilingue : chaque match en francais puis en anglais
  const build = (items, k, withLinksEn) => {
    let s = k > 0 ? "⚽ SUITE DE MES PRONOSTICS\n🇬🇧 MORE PREDICTIONS\n"
      : nuit ? "🌙 MES PRONOSTICS DE LA NUIT\n🇬🇧 TONIGHT'S PREDICTIONS\n" : neuf ? "🆕 NOUVEAUX PRONOSTICS DU JOUR\n🇬🇧 NEW PREDICTIONS TODAY\n" : "⚽ MES PRONOSTICS DU JOUR\n🇬🇧 TODAY'S PREDICTIONS\n";
    if (k === 0) s += AUTO_TXT;
    for (const m of items) {
      s += `\n🕘 ${m.h} · ${m.e1} – ${m.e2}\n✅ ${m.p}\n`;
      if (m.p_en && m.p_en !== m.p) s += `🇬🇧 ${m.p_en}\n`;
      s += `👉 ${SITE}/${m.slug}.html\n`;
      if (withLinksEn && m.slug_en) s += `🇬🇧 ${SITE}/${m.slug_en}.html\n`;
    }
    if (k < parts.length - 1) return s;
    if (pause) return s + "\n" + EN.resp;
    return s + "\n🎁 Pas encore de compte ? Inscris-toi avec le code promo FFN pour ton bonus.\n🇬🇧 No account yet? Register with promo code FFN for your bonus.\n\n" + EN.resp;
  };
  let sent = 0;
  for (let k = 0; k < parts.length; k++) {
    let text = build(parts[k], k, true);
    if (text.length > 4000) text = build(parts[k], k, false);
    const photo = `${SITE}/og/${parts[k][0].slug}.jpg`;
    let done = false;
    if (k === 0 && parts.length === 1) {
      let cap = text;
      if (cap.length > 1000) cap = build(parts[k], k, false);
      if (cap.length <= 1000) {
        try { await tg(env, "sendPhoto", { chat_id: channelOf(env), photo, caption: cap }); done = true; } catch (e) { console.log("image analyses", e.message); }
      }
    }
    if (!done) await tg(env, "sendMessage", { chat_id: channelOf(env), text, disable_web_page_preview: true });
    sent++;
    if (k < parts.length - 1) await new Promise((r) => setTimeout(r, 1500));
  }
  return `analyses (${moment}) publiées (${today.length} match(s), ${sent} message(s))`;
}

// comparaison en temps constant (ne laisse pas deviner un secret caractere par caractere)
function sameText(a, b) {
  const x = new TextEncoder().encode(String(a)), y = new TextEncoder().encode(String(b));
  if (x.length !== y.length) return false;
  return crypto.subtle.timingSafeEqual(x, y);
}

// ---------------------------------------------------------------- Entrees du Worker
export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const given = (url.searchParams.get("key") || "").trim();
    const keyOk = !!env.WEBHOOK_SECRET && sameText(given, env.WEBHOOK_SECRET.trim());
    // le depot est public : le message d'erreur ne donne aucun indice sur le mot de passe
    const keyHelp = () => !env.WEBHOOK_SECRET
      ? "❌ Le secret WEBHOOK_SECRET est absent dans Cloudflare (Settings > Variables and Secrets)."
      : "❌ Clé incorrecte. Attention aux majuscules/minuscules.";

    // Messages envoyes par Telegram
    if (url.pathname === "/telegram" && request.method === "POST") {
      if (!env.WEBHOOK_SECRET || !sameText(request.headers.get("X-Telegram-Bot-Api-Secret-Token") || "", env.WEBHOOK_SECRET)) {
        return new Response("interdit", { status: 403 });
      }
      const update = await request.json();
      ctx.waitUntil(handleUpdate(update, env).catch((e) => console.log("erreur", e.message)));
      return new Response("ok");
    }

    // A ouvrir UNE fois : branche Telegram sur ce Worker
    if (url.pathname === "/setup") {
      if (!keyOk) return new Response(keyHelp(), { status: 403, headers: { "content-type": "text/plain; charset=utf-8" } });
      const res = await tg(env, "setWebhook", {
        url: `${url.origin}/telegram`,
        secret_token: env.WEBHOOK_SECRET,
        allowed_updates: ["message"],
      });
      const me = await tg(env, "getMe", {});
      return new Response(`✅ Bot @${me.username} branché sur Cloudflare (${res}).`, { headers: { "content-type": "text/plain; charset=utf-8" } });
    }

    // Test d'un message promo : /promo?key=...&n=1
    if (url.pathname === "/promo") {
      if (!keyOk) return new Response(keyHelp(), { status: 403, headers: { "content-type": "text/plain; charset=utf-8" } });
      const n = parseInt(url.searchParams.get("n") || "", 10);
      const i = n >= 1 && n <= PROMOS.length ? n - 1 : pickIndex(new Date());
      const out = await sendPromo(env, i);
      return new Response(`✅ ${out} dans ${channelOf(env)}`, { headers: { "content-type": "text/plain; charset=utf-8" } });
    }

    if (url.pathname === "/midi") {
      if (!keyOk) return new Response(keyHelp(), { status: 403, headers: { "content-type": "text/plain; charset=utf-8" } });
      const out = await sendMidi(env);
      return new Response(`✅ ${out} dans ${channelOf(env)}`, { headers: { "content-type": "text/plain; charset=utf-8" } });
    }

    if (url.pathname === "/analyses") {
      if (!keyOk) return new Response(keyHelp(), { status: 403, headers: { "content-type": "text/plain; charset=utf-8" } });
      const out = await sendAnalyses(env);
      return new Response(`✅ ${out} dans ${channelOf(env)}`, { headers: { "content-type": "text/plain; charset=utf-8" } });
    }

    // (les envois uniques /bilan-13nov et /rattrapage-14nov, deja faits, sont retires : ils etaient ouverts a tous)

    // Messages du soir declenches par GitHub (bot-soir.yml). Cle = empreinte SHA-256 du jeton Telegram.
    if (url.pathname === "/tick") {
      const hash = [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(env.TELEGRAM_BOT_TOKEN || "")))].map((b) => b.toString(16).padStart(2, "0")).join("");
      if (!env.TELEGRAM_BOT_TOKEN || !sameText(request.headers.get("X-Tick-Key") || "", hash)) return new Response("interdit", { status: 403 });
      const slot = url.searchParams.get("slot");
      let out;
      try {
        if (slot === "nba") out = await nbaResults(env, new Date());
        else if (slot === "bilan") out = await sendBilan(env, new Date(), 26);
        else if (slot === "midi") out = enPause(new Date()) ? "trêve : pas de promo" : await sendMidi(env, new Date());
        else if (slot === "jour") out = await sendAnalyses(env, new Date(), "jour");
        else if (slot === "nuit") out = await sendAnalyses(env, new Date(Date.now() + 2 * 3600000), "nuit", new Date());
        else if (slot === "nouveaux") out = await sendAnalyses(env, new Date(), "nouveaux");
        else out = "slot inconnu";
      } catch (e) { out = "erreur : " + e.message; }
      return new Response(String(out), { headers: { "content-type": "text/plain; charset=utf-8" } });
    }

    // Test des resultats NBA automatiques (lecture seule, n ecrit rien) : /nba-test?key=...
    // protege : chaque appel interroge GitHub avec la cle du bot (appels en boucle = quota GitHub epuise)
    if (url.pathname === "/nba-test") {
      if (!keyOk) return new Response(keyHelp(), { status: 403, headers: { "content-type": "text/plain; charset=utf-8" } });
      let out;
      try { out = await nbaResults(env, new Date(), null, true); } catch (e) { out = "erreur : " + e.message; }
      return new Response(typeof out === "string" ? out : JSON.stringify(out), { headers: { "content-type": "text/plain; charset=utf-8" } });
    }

    // Test du secours (lecture seule) : /secours-test?key=...
    if (url.pathname === "/secours-test") {
      if (!keyOk) return new Response(keyHelp(), { status: 403, headers: { "content-type": "text/plain; charset=utf-8" } });
      let out;
      try { out = await secours(env, new Date(), true); } catch (e) { out = "erreur : " + e.message; }
      return new Response(out, { headers: { "content-type": "text/plain; charset=utf-8" } });
    }

    if (url.pathname === "/vip") {
      if (!keyOk) return new Response(keyHelp(), { status: 403, headers: { "content-type": "text/plain; charset=utf-8" } });
      const out = await sendVip(env);
      return new Response(`✅ ${out} dans ${channelOf(env)}`, { headers: { "content-type": "text/plain; charset=utf-8" } });
    }

    return new Response("Bot Cousin Marc : en ligne ✅", { headers: { "content-type": "text/plain; charset=utf-8" } });
  },

  // Réveils Cloudflare réellement actifs : 5h, 12h, 15h et 20h UTC = 6h, 13h, 16h et 21h au Cameroun.
  async scheduled(event, env, ctx) {
    const when = new Date(event.scheduledTime), h = when.getUTCHours();
    const admin = (env.TELEGRAM_ALLOWED_ID || "").split(",")[0].trim();
    // en cas d'erreur, le bot previent Cousin Marc en prive
    const safe = (label, fn) => fn().then((r) => { console.log(label, r); return r; }).catch(async (e) => {
      console.log(label, "ERREUR", e.message);
      if (admin) { try { await reply(env, admin, `⚠️ Bot : « ${label} » n'a pas marché (${e.message.replace(/^(GitHub \d{3}): [\s\S]*/, "$1").replace(/: [{<][\s\S]*/, "").slice(0, 250)})` + (/ouvre claude/i.test(e.message) ? "" : "\nSi ce message revient demain, ouvre Claude et copie-le.")); } catch (x) { /* rien */ } }
      return "";
    });
    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    // Le compte Cloudflare gratuit n'accepte que 5 horaires en tout : le 2e horaire du bot (« 30,40 4,11,12,14,19 ») sert a deux choses,
    // et sonne aussi a des moments ou il n'y a rien a faire (13h30, 5h40, 12h40, 15h40, 20h40 au Cameroun) : le bot ne fait alors rien.
    if (when.getUTCMinutes() === 30) {
      // 5h30, 12h30, 15h30, 20h30 : reveille l'atelier GitHub « Analyse quotidienne » (foot, basket, hockey). Le bot n'envoie rien ici.
      // En cas d'echec, rien n'est envoye non plus : l'horaire de secours de l'atelier prend le relais.
      if ([4, 11, 14, 19].includes(h)) ctx.waitUntil(lancerAnalyse(env, when).then((r) => console.log(r), (e) => console.log("analyse quotidienne", e.message)));
      return;
    }
    if (when.getUTCMinutes() > 30) {
      // 13h40 : la tache cloud publie vers 13h25 ; ses pronostics du jour meme sont annonces ici, avant les matchs
      if (h === 12) { ctx.waitUntil(safe("nouvelles analyses 13h40", () => sendAnalyses(env, when, "nouveaux"))); ctx.waitUntil(safe("site à jour", () => siteAJour(when))); }
      return;
    }
    if (h === 5) {
      // 6h : resultats (NBA + foot), puis reconstruction du jour, et les pronostics du jour
      ctx.waitUntil(safe("résultats 6h", () => nbaResults(env, when)).then(() => safe("reconstruction du jour", () => reessayer(() => saveToGithub(env, "site-src/jour.txt", new TextEncoder().encode(when.toISOString().slice(0, 10) + "\n"), "reconstruction du jour")))));
      ctx.waitUntil(safe("pronostics du jour", () => sendAnalyses(env, when, "jour")));
    } else if (h === 12) {
      // 13h : la seule promo du jour (rien pendant la trêve)
      if (!enPause(when)) ctx.waitUntil(safe("promo 13h", () => sendMidi(env, when)));
      // 13h : donnees ESPN pour la tache cloud « Pronostics du jour » (lancee a 13h20 Cameroun)
      ctx.waitUntil(safe("données ESPN du jour", () => espnSnapshot(env, when)));
      // 13h : pronostics du jour meme publies depuis 6h et pas encore annonces
      ctx.waitUntil(safe("nouvelles analyses 13h", () => sendAnalyses(env, when, "nouveaux")));
    } else if (h === 15) {
      // 16h : secours. Si la tache cloud Claude n'a rien publie aujourd'hui, le bot publie quelques pronostics simples
      ctx.waitUntil(safe("site à jour", () => siteAJour(when, env)).then(() => safe("résultats 16h", () => nbaResults(env, when))).then(() => safe("pronostics de secours", () => reessayer(() => secours(env, when)))).then(async (r) => {
        if (admin && String(r).startsWith("pronostics de secours")) { try { await reply(env, admin, "ℹ️ Aucun pronostic à venir sur le site : " + r); } catch (x) { /* rien */ } }
        if (String(r).startsWith("pronostics de secours")) { await wait(170000); await safe("nouvelles analyses 16h", () => sendAnalyses(env, new Date(when.getTime() + 180000), "nouveaux")); } // le temps que le site se reconstruise
        else await safe("nouvelles analyses 16h", () => sendAnalyses(env, when, "nouveaux"));
      }));
    } else if (h === 20) {
      // 21h : resultats, puis « Résultats validés », puis les pronostics de la nuit (NBA)
      ctx.waitUntil((async () => {
        await safe("site à jour", () => siteAJour(when, env));
        const r = await safe("résultats 21h", () => nbaResults(env, when));
        if (String(r).includes("mis sur le site")) await wait(170000); // le temps que le site se reconstruise
        await safe("résultats validés", () => sendBilan(env, when, 26));
        await wait(3000);
        await safe("nouvelles analyses 21h", () => sendAnalyses(env, when, "nouveaux"));
        await wait(3000);
        await safe("pronostics de la nuit", () => sendAnalyses(env, new Date(when.getTime() + 4 * 3600000), "nuit", when));
      })());
    }
  },
};
