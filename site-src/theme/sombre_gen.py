# -*- coding: utf-8 -*-
"""Mode sombre : couche generee a la construction.

Principe : le mode clair n'est PAS modifie. Chaque declaration de couleur de la feuille de style (et des blocs
<style> des pages) est reprise, dans le meme ordre, sous html[data-theme=dark], avec ses couleurs converties pour
un fond sombre. Toutes les regles recoivent le meme supplement de specificite et gardent leur ordre : la cascade
se resout donc comme en mode clair, avec d'autres couleurs.

Identite gardee : bleu nuit (fonds), or et vert (accents). Fonds : page, carte, creux. Texte : blanc bleute.
Les aplats de marque (vert, or, rouge), les bandeaux marine et les plaques blanches des logos ne changent pas.

Mise en place : build2.py appelle construire(site) une fois toutes les pages ecrites. Le fichier produit, sombre.css, n'est
demande par le navigateur que si le mode sombre est actif (script TETE, pose dans <head>). Les pages VIP et boutique sont
laissees en clair, identiques a l'octet pres.

Lancement a la main sur un site deja construit (mise au point) :
    python sombre_gen.py <dossier du site construit> [pages a laisser en clair...]
"""
import re, math, os, sys, hashlib, collections

PREFIXE = "html[data-theme=dark]"
# reperes de la palette sombre
PAGE, CARTE, CREUX = "#0A1322", "#121E33", "#070D19"
ENCRE_SUR_APLAT = "#14243A"

# surfaces marine du theme clair (en-tete, hauts de page, bandeaux, pied de page) : deja sombres, gardees telles quelles
MARINE = re.compile(r"(?:^|[\s>+~,(])(?:nav\.top|footer)\b|\.(?:hero|vhero|home-hero|vidhero|tgband|lvband|gainsband|gvip|vpaywrap|langdd|navmask|bnav|stickybar)\b")
# plaques blanches des logos : les couleurs d'origine des logos ne sont jamais modifiees
PLAQUE = re.compile(r"\.(?:blogo|cblogo|rlogo|clogo|tlogo)\b")

# ------------------------------------------------------------------ couleurs
NOMS = {"white": (255, 255, 255), "black": (0, 0, 0), "red": (255, 0, 0), "gray": (128, 128, 128), "grey": (128, 128, 128),
        "silver": (192, 192, 192), "gold": (255, 215, 0), "orange": (255, 165, 0), "green": (0, 128, 0), "blue": (0, 0, 255),
        "navy": (0, 0, 128), "yellow": (255, 255, 0), "whitesmoke": (245, 245, 245), "gainsboro": (220, 220, 220),
        "lightgray": (211, 211, 211), "lightgrey": (211, 211, 211), "darkgray": (169, 169, 169), "dimgray": (105, 105, 105)}
COULEUR = re.compile(r"#[0-9a-fA-F]{3,8}(?![\w-])|\b(?:rgba?|hsla?)\([^()]*\)|(?<![\w#.-])(?:" + "|".join(NOMS) + r")(?![\w-])", re.I)
VAR = re.compile(r"var\(\s*(--[\w-]+)\s*(?:,((?:[^()]|\([^()]*\))*))?\)")

def _num(x, base=255.0):
    x = x.strip()
    return float(x[:-1]) / 100 * base if x.endswith("%") else float(x)

def lire(c):
    """(r, g, b, alpha) avec r, g, b sur 0-255 ; None si ce n'est pas une couleur."""
    c = c.strip(); k = c.lower()
    if k in NOMS: return NOMS[k] + (1.0,)
    try:
        if k.startswith("#"):
            h = k[1:]
            if len(h) in (3, 4): h = "".join(x * 2 for x in h)
            if len(h) not in (6, 8): return None
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16) / 255 if len(h) == 8 else 1.0)
        m = re.match(r"(rgba?|hsla?)\((.*)\)$", k)
        if not m: return None
        p = [x for x in re.split(r"[,\s/]+", m.group(2).strip()) if x]
        a = _num(p[3], 1.0) if len(p) > 3 else 1.0
        if m.group(1).startswith("rgb"): return (_num(p[0]), _num(p[1]), _num(p[2]), a)
        h = float(re.sub(r"deg$", "", p[0])) % 360 / 360; s = _num(p[1], 1.0); l = _num(p[2], 1.0)
        q = l * (1 + s) if l < .5 else l + s - l * s; pp = 2 * l - q
        def f(t):
            t %= 1
            return pp + (q - pp) * 6 * t if t < 1 / 6 else q if t < .5 else pp + (q - pp) * (2 / 3 - t) * 6 if t < 2 / 3 else pp
        return (f(h + 1 / 3) * 255, f(h) * 255, f(h - 1 / 3) * 255, a)
    except (ValueError, IndexError):
        return None

def _lin(u): u /= 255; return u / 12.92 if u <= .04045 else ((u + .055) / 1.055) ** 2.4
def _gam(u): u = max(0.0, min(1.0, u)); return 255 * (12.92 * u if u <= .0031308 else 1.055 * u ** (1 / 2.4) - .055)

def oklch(r, g, b):
    r, g, b = _lin(r), _lin(g), _lin(b)
    l = (.4122214708 * r + .5363325363 * g + .0514459929 * b) ** (1 / 3); m = (.2119034982 * r + .6806995451 * g + .1073969566 * b) ** (1 / 3)
    s = (.0883024619 * r + .2817188376 * g + .6299787005 * b) ** (1 / 3)
    L = .2104542553 * l + .7936177850 * m - .0040720468 * s; A = 1.9779984951 * l - 2.4285922050 * m + .4505937099 * s; B = .0259040371 * l + .7827717662 * m - .8086757660 * s
    return L, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360

def rgb(L, C, h):
    """OKLCH -> sRGB ; la saturation est reduite jusqu'a entrer dans les couleurs affichables."""
    for _ in range(40):
        A, B = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
        l = (L + .3963377774 * A + .2158037573 * B) ** 3; m = (L - .1055613458 * A - .0638541728 * B) ** 3; s = (L - .0894841775 * A - 1.2914855480 * B) ** 3
        v = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.7076147010 * s)
        if all(-.0005 <= x <= 1.0005 for x in v) or C < .002: break
        C *= .93
    return tuple(_gam(x) for x in v)

def ecrire(r, g, b, a=1.0):
    r, g, b = (int(round(max(0, min(255, x)))) for x in (r, g, b))
    if a >= .999: return "#%02X%02X%02X" % (r, g, b)
    return "rgba(%d,%d,%d,%s)" % (r, g, b, ("%.3f" % a).rstrip("0").rstrip(".").replace("0.", ".", 1) or "0")

def lum(r, g, b): return .2126 * _lin(r) + .7152 * _lin(g) + .0722 * _lin(b)
def contraste(c1, c2):
    a, b = sorted((lum(*c1[:3]), lum(*c2[:3])), reverse=True)
    return (a + .05) / (b + .05)

_P, _C, _G = (oklch(*lire(x)[:3]) for x in (PAGE, CARTE, CREUX))
def _entre(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def est_clair(L, C): return L >= .80 and (C < .08 or L >= .90)
def est_encre(L, C): return L <= .55
def est_aplat(L, C): return C >= .08 and .45 <= L < .90

# ------------------------------------------------------------------ conversions (une par usage de la couleur)
def surface(c, marine=False):
    """Couleur de fond. Clair neutre -> carte / page / creux ; teinte claire -> teinte sombre ; marine hors bandeau -> un peu releve."""
    r, g, b, a = c; L, C, h = oklch(r, g, b)
    if a < .5:
        if L <= .55 and C <= .09 and a < .3: return ecrire(255, 255, 255, min(.1, a * 1.5))     # voile sombre leger -> voile clair leger
        return ecrire(r, g, b, a)                                                          # voiles blancs sur marine, masques, teintes : gardes
    if L >= .80 and C < .03:                                                               # blanc et gris tres clairs
        t = _entre(_P, _C, (L - .965) / .035) if L >= .965 else _entre(_G, _P, max(0.0, (L - .90) / .065))
        return ecrire(*rgb(*t), a)
    if est_clair(L, C): return ecrire(*rgb(.30, min(max(C * 1.5, .035), .07), h), a)        # teintes claires (vert, or, rouge pales)
    if L <= .42 and C <= .09 and L >= .12 and not marine: return ecrire(*rgb(min(.42, L + .12), C + .015, h), a)   # marine en aplat sur une carte
    return ecrire(r, g, b, a)

def texte(c):
    """Couleur de texte ou d'icone : les encres sombres deviennent claires, les couleurs moyennes sont relevees, le clair reste."""
    r, g, b, a = c; L, C, h = oklch(r, g, b)
    if L >= .74: return ecrire(r, g, b, a)
    if L <= .55:
        L2 = min(.96, 1.13 - .72 * L)
        if C >= .05: return ecrire(*rgb(max(.78, L2), C, h), a)
        return ecrire(*rgb(L2, C * .5, h), a)
    return ecrire(*rgb(.76, C, h), a)

def bordure(c):
    r, g, b, a = c; L, C, h = oklch(r, g, b)
    if a < .999:
        if L <= .55 and C <= .09: return ecrire(255, 255, 255, min(.32, a * 1.8 + .04))
        return ecrire(r, g, b, a)
    if L >= .80 and C < .03:
        if L >= .985: return CARTE
        return ecrire(255, 255, 255, max(.10, min(.30, .14 + (.915 - L) * 1.5)))
    if L >= .80 and C < .08: return ecrire(r, g, b, .4)
    if L <= .55: return texte(c)
    return ecrire(r, g, b, a)

def ombre(c):
    r, g, b, a = c; L, C, h = oklch(r, g, b)
    if L <= .55 and C <= .16: return ecrire(0, 0, 0, min(1.0, a * 2.0))
    if L >= .90 and C < .04: return ecrire(255, 255, 255, a * .12)
    return ecrire(r, g, b, a)

CARTES = {"S": surface, "T": texte, "B": bordure, "H": ombre}

# ------------------------------------------------------------------ lecture du CSS
def _fin(css, i, ouv="(", fer=")"):
    """Indice de la parenthese fermante qui correspond a css[i] == ouv."""
    p = 0; n = len(css)
    while i < n:
        c = css[i]
        if c in "\"'":
            j = i + 1
            while j < n and css[j] != c: j += 2 if css[j] == "\\" else 1
            i = j
        elif c == ouv: p += 1
        elif c == fer:
            p -= 1
            if p == 0: return i
        i += 1
    return n - 1

def decoupe(s, sep):
    """Coupe s sur sep, hors parentheses, crochets et chaines."""
    out = []; p = 0; d = 0; i = 0; n = len(s)
    while i < n:
        c = s[i]
        if c in "\"'":
            j = i + 1
            while j < n and s[j] != c: j += 2 if s[j] == "\\" else 1
            i = j
        elif c in "([": p += 1
        elif c in ")]": p -= 1
        elif c == sep and p == 0: out.append(s[d:i]); d = i + 1
        i += 1
    out.append(s[d:]); return out

def blocs(css):
    """[(prelude, corps)] du niveau courant."""
    out = []; i = 0; n = len(css); d = 0
    while i < n:
        c = css[i]
        if c in "\"'":
            j = i + 1
            while j < n and css[j] != c: j += 2 if css[j] == "\\" else 1
            i = j
        elif c == ";": d = i + 1
        elif c == "{":
            j = _fin(css, i, "{", "}"); out.append((css[d:i].strip(), css[i + 1:j])); i = j; d = j + 1
        i += 1
    return out

def declarations(corps):
    out = []
    for x in decoupe(corps, ";"):
        if ":" not in x: continue
        p, v = x.split(":", 1); p = p.strip().lower() if not p.strip().startswith("--") else p.strip(); v = v.strip()
        imp = bool(re.search(r"!\s*important\s*$", v, re.I)); v = re.sub(r"\s*!\s*important\s*$", "", v, flags=re.I)
        if p and v: out.append((p, v, imp))
    return out

def famille(p):
    """S fond, T texte, B bordure, H ombre, V variable, C color-scheme, = recopie telle quelle (pour garder l'ordre de la cascade), None : hors sujet."""
    if p.startswith("--"): return "V"
    if p in ("color", "-webkit-text-fill-color", "fill", "stroke", "caret-color", "-webkit-text-stroke", "-webkit-text-stroke-color") or p.startswith("text-decoration"): return "T"
    if p.startswith("background") or p == "-webkit-background-clip": return "S"
    if p.startswith("border"):
        return None if re.match(r"border-(?:radius|collapse|spacing|(?:top|bottom|start|end)-(?:left|right|start|end)-radius)", p) else "B"
    if (p.startswith("outline") and p != "outline-offset") or p.startswith("column-rule"): return "B"
    if p in ("box-shadow", "text-shadow", "filter", "-webkit-filter"): return "H"
    if p == "color-scheme": return "C"
    if p == "accent-color": return "="
    return None

# ------------------------------------------------------------------ conversion d'une valeur
class Contexte:
    def __init__(self, racine, couleurs=()): self.racine = racine; self.vus = set(); self.couleurs = set(couleurs)
    def resoudre(self, v, n=0):
        """Couleur (r,g,b,a) d'une valeur simple, en suivant les variables de :root ; None sinon."""
        v = v.strip(); m = VAR.fullmatch(v)
        if m and n < 8:
            x = self.racine.get(m.group(1))
            return self.resoudre(x, n + 1) if x else (self.resoudre(m.group(2), n + 1) if m.group(2) else None)
        return lire(v)

def _hors_url(v, f):
    """Applique f aux morceaux de v qui ne sont ni une url(...) ni une chaine."""
    out = []; i = 0
    for m in re.finditer(r"url\((?:\"[^\"]*\"|'[^']*'|[^)]*)\)|\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'", v):
        out.append(f(v[i:m.start()])); out.append(m.group(0)); i = m.end()
    out.append(f(v[i:])); return "".join(out)

def _var(nom, suf, ctx, repli=None):
    """var(--x-S, var(--x)) : la version sombre de la variable, et la variable d'origine si cette version n'existe pas la ou elle est lue."""
    ctx.vus.add((nom, suf))
    return "var(%s-%s,var(%s%s))" % (nom, suf, nom, "," + repli if repli else "")

def _vars(v, suf, ctx, carte=None):
    def r(m):
        if m.group(1) not in ctx.couleurs: return m.group(0)                 # taille, police, rayon : on ne touche pas
        return _var(m.group(1), suf, ctx, convertir(m.group(2), carte, ctx) if m.group(2) and carte else m.group(2))
    return VAR.sub(r, v)

def _couleurs(v, f):
    def r(m):
        c = lire(m.group(0))
        return f(c) if c else m.group(0)
    return COULEUR.sub(r, v)

def _degrades(v, ctx, f_autre):
    """Traite les degrades de v (tous clairs -> convertis en fonds sombres ; sinon gardes) et applique f_autre au reste."""
    out = []; i = 0
    for m in re.finditer(r"(?:repeating-)?(?:linear|radial|conic)-gradient\(", v):
        if m.start() < i: continue
        j = _fin(v, m.end() - 1); dedans = v[m.end():j]
        cs = [lire(x.group(0)) for x in COULEUR.finditer(dedans)] + [ctx.resoudre(x.group(0)) for x in VAR.finditer(dedans)]
        cs = [c for c in cs if c]
        clair = bool(cs) and all(c[3] < .05 or est_clair(*oklch(*c[:3])[:2]) for c in cs)
        d = _couleurs(_vars(dedans, "S", ctx), surface) if clair else _vars(dedans, "O", ctx)
        out.append(f_autre(v[i:m.start()])); out.append(m.group(0) + d + ")"); i = j + 1
    out.append(f_autre(v[i:])); return "".join(out)

def convertir(v, fam, ctx, marine=False, garder=False, plaque=False):
    """Valeur de la declaration en mode sombre."""
    if fam == "T":
        if garder: return _hors_url(v, lambda s: _vars(s, "O", ctx))
        return _hors_url(v, lambda s: _couleurs(_vars(s, "T", ctx, "T"), texte))
    if fam == "S":
        if plaque: return _hors_url(v, lambda s: _vars(s, "O", ctx))
        def autre(s):
            def rv(m):                                       # variable en fond : marine dans un bandeau -> gardee ; sinon version « fond »
                if m.group(1) not in ctx.couleurs: return m.group(0)
                c = ctx.resoudre(m.group(0)); L, C, h = oklch(*c[:3]) if c else (1, 0, 0)
                suf = "O" if (marine and c and L <= .42 and C <= .09) else "S"
                return _var(m.group(1), suf, ctx, convertir(m.group(2), "S", ctx, marine) if m.group(2) else None)
            return _couleurs(VAR.sub(rv, s), lambda c: surface(c, marine))
        return _hors_url(v, lambda s: _degrades(s, ctx, autre))
    if fam == "B":
        return _hors_url(v, lambda s: _couleurs(_vars(s, "B", ctx, "B"), bordure))
    if fam == "H":
        def item(s):
            anneau = re.match(r"\s*(?:inset\s+)?0(?:px)?\s+0(?:px)?\s+0(?:px)?\s+[\d.]", s) is not None
            return _couleurs(_vars(s, "B", ctx, "B"), bordure) if anneau else _couleurs(_vars(s, "S", ctx), ombre)
        return _hors_url(v, lambda s: ",".join(item(x) for x in decoupe(s, ",")))
    return v

TEXTE_NOM = re.compile(r"^--(?:tx\d?|ink\d?|mut|muted|mist|text\d?|floodlight|ok|ko|mu|green-d|green-ink|gold-d|gold-deep|red-d|home-green)$")
BORD_NOM = re.compile(r"^--(?:bd\d?|line|plate-line)$")

def variantes(nom, v, ctx):
    """{suffixe: valeur} d'une variable de couleur en mode sombre ('' = le nom tel quel) ; None si ce n'est pas une couleur."""
    if nom not in ctx.couleurs: return None
    m = VAR.fullmatch(v.strip())
    if m and not m.group(2):
        return dict({s: "var(%s-%s,var(%s))" % (m.group(1), s, m.group(1)) for s in "STBO"}, **{"": v})
    c = lire(v)
    if c:
        d = {"S": surface(c), "T": texte(c), "B": bordure(c), "O": v}
        L, C, h = oklch(*c[:3])
        d[""] = d["B"] if BORD_NOM.match(nom) else d["T"] if (TEXTE_NOM.match(nom) or L <= .55) else d["S"]
        return d
    if re.search(r"gradient\(", v): x = convertir(v, "S", ctx)
    elif re.search(r"\d(?:px)?\s", v): x = convertir(v, "H", ctx)
    else: x = convertir(v, "S", ctx)
    return {"S": x, "T": x, "B": x, "O": v, "": x}

# ------------------------------------------------------------------ regles
def prefixer(sel):
    s = sel.strip()
    m = re.match(r"(html|:root)(?![\w-])", s)
    if m: return ["%s[data-theme=dark]:is(html)%s" % (m.group(1), s[m.end():])]
    m = re.match(r"\[(?:dir|lang)[^\]]*\]", s)
    if m: return ["%s %s" % (PREFIXE, s), "%s[data-theme=dark]:is(html)%s" % (m.group(0), s[m.end():])]
    return ["%s %s" % (PREFIXE, s)]

def _fond_propre(decls, ctx):
    """Couleur de fond posee par la regle elle-meme (aplat simple), ou None."""
    for p, v, _ in reversed(decls):
        if p in ("background", "background-color"):
            if "gradient(" in v:
                cs = [c for c in [lire(x.group(0)) for x in COULEUR.finditer(v)] + [ctx.resoudre(x.group(0)) for x in VAR.finditer(v)] if c and c[3] > .5]
                return cs[0] if cs else None
            for t in re.split(r"\s+(?![^()]*\))", v):
                c = ctx.resoudre(t)
                if c: return c
            return None
    return None

def racine_claire(css):
    """Valeurs des variables posees sur :root / html en mode clair (la derniere gagne)."""
    r = {}
    def marche(css):
        for prel, corps in blocs(css):
            if prel.startswith("@"):
                if re.match(r"@(?:media|supports)", prel) and "print" not in prel and "max-width" not in prel and "min-width" not in prel: marche(corps)
                continue
            if any(re.fullmatch(r"(?::root|html)", s.strip()) for s in decoupe(prel, ",")):
                for p, v, _ in declarations(corps):
                    if p.startswith("--"): r[p] = v
    marche(css); return r

def miroir(css, ctx):
    """Liste de (prelude sombre, [(prop, valeur, important)], regle d'origine) ; les @media sont rendus par ('@...', sous-liste)."""
    out = []
    for prel, corps in blocs(css):
        if prel.startswith("@"):
            if re.match(r"@(?:media|supports|layer)\b", prel) and not re.search(r"\bprint\b", prel):
                sous = miroir(corps, ctx)
                if sous: out.append((prel, sous))
            continue
        decls = declarations(corps)
        if not any(famille(p) for p, _, _ in decls): continue
        marine = bool(MARINE.search(prel)); plaque = bool(PLAQUE.search(prel))
        f = _fond_propre(decls, ctx); garder = plaque
        if f and f[3] > .5:
            L, C, h = oklch(*f[:3]); garder = garder or est_aplat(L, C) or (L >= .80 and C >= .08)
        res = []
        for p, v, imp in decls:
            fam = famille(p)
            if not fam: continue
            if fam == "V": res.append((p, v, imp, "V"))
            elif fam == "C": res.append((p, "dark" if v.strip() == "light" else v, imp, "C"))
            elif fam == "=": res.append((p, v, imp, "="))
            else: res.append((p, convertir(v, fam, ctx, marine, garder, plaque), imp, fam))
        sels = [x for s in decoupe(prel, ",") for x in prefixer(s) if s.strip()]
        out.append((",".join(sels), res))
    return out

def variables_couleur(feuilles):
    """Noms des variables qui portent une couleur : une couleur ecrite dans une de leurs definitions, ou une autre variable de couleur."""
    defs = collections.defaultdict(list)
    def marche(css):
        for prel, corps in blocs(css):
            if prel.startswith("@"):
                if re.match(r"@(?:media|supports|layer)\b", prel): marche(corps)
                continue
            for p, v, _ in declarations(corps):
                if p.startswith("--"): defs[p].append(v)
    for f in feuilles: marche(f)
    sans_chaine = lambda v: re.sub(r"url\([^)]*\)|\"[^\"]*\"|'[^']*'", "", v)
    ok = {n for n, vs in defs.items() if any(COULEUR.search(sans_chaine(v)) for v in vs)}
    change = True
    while change:
        change = False
        for n, vs in defs.items():
            if n not in ok and any(x.group(1) in ok for v in vs for x in VAR.finditer(v)): ok.add(n); change = True
    return ok

def _fermeture(arbres, ctx):
    """Une variable definie par une autre a besoin des memes versions de celle-ci (fermeture sur tous les arbres)."""
    liens = []
    def marche(a):
        for prel, x in a:
            if prel.startswith("@"): marche(x); continue
            for p, v, imp, fam in x:
                if fam != "V" or p not in ctx.couleurs: continue
                m = VAR.fullmatch(v.strip())
                if m and not m.group(2): liens.append((p, m.group(1)))
                else:
                    for y in VAR.finditer(v):
                        if y.group(1) in ctx.couleurs:
                            for suf in "SOB": ctx.vus.add((y.group(1), suf))
    for a in arbres: marche(a)
    change = True
    while change:
        change = False
        for a, b in liens:
            for suf in "STBO":
                if (a, suf) in ctx.vus and (b, suf) not in ctx.vus: ctx.vus.add((b, suf)); change = True

def rendre(arbre, ctx):
    out = []
    for prel, x in arbre:
        if prel.startswith("@"):
            d = rendre(x, ctx)
            if d: out.append("%s{%s}" % (prel, d))
            continue
        ds = []
        for p, v, imp, fam in x:
            if fam == "V":
                d = variantes(p, v, ctx)
                if not d: continue
                ds.append("%s:%s%s" % (p, d[""], "!important" if imp else ""))
                for s in "STBO":
                    if (p, s) in ctx.vus: ds.append("%s-%s:%s%s" % (p, s, d[s], "!important" if imp else ""))
            else: ds.append("%s:%s%s" % (p, v, "!important" if imp else ""))
        if ds: out.append("%s{%s}" % (prel, ";".join(ds)))
    return "".join(out)

# ------------------------------------------------------------------ styles ecrits dans les pages (attribut style)
def regles_en_ligne(styles, ctx):
    """styles : valeurs distinctes de l'attribut style rencontrees dans les pages. Regles sombres par selecteur d'attribut."""
    par = collections.OrderedDict()
    for st in sorted(styles):
        pos = 0
        for brut in decoupe(st, ";"):
            deb = pos; pos += len(brut) + 1
            if ":" not in brut: continue
            p, v = brut.split(":", 1); pn = p.strip().lower(); v2 = re.sub(r"\s*!\s*important\s*$", "", v.strip())
            fam = famille(pn)
            if fam not in ("S", "T", "B", "H") or not (COULEUR.search(v2) or VAR.search(v2)): continue
            if VAR.search(v2) and not COULEUR.search(v2): continue          # variable seule : la version sombre de la variable suffit
            neuf = convertir(v2, fam, ctx)
            if neuf.replace(" ", "").lower() == v2.replace(" ", "").lower(): continue
            if fam == "B" and not pn.endswith("color"):
                c = COULEUR.search(v2); cible = (pn + "-color", convertir(c.group(0), "B", ctx)) if c else None
            elif fam == "S" and pn == "background" and "gradient(" not in v2 and "url(" not in v2: cible = ("background-color", neuf)
            else: cible = (pn, neuf)
            if not cible: continue
            motif = brut.strip().replace("\\", "\\\\").replace('"', '\\"')
            avant = st[:deb]
            if pn == "color" and avant.strip():                              # « color: » ne doit pas attraper « background-color: »
                sel = '[style*=";%s"],[style*="; %s"]' % (motif, motif)
            elif pn == "color": sel = '[style^="%s"]' % motif
            else: sel = '[style*="%s"]' % motif
            par.setdefault(cible, []).append(sel)
    out = []
    for (p, v), sels in par.items():
        u = []
        for s in sels:
            for x in s.split(","):
                if x not in u: u.append(x)
        out.append("%s{%s:%s!important}" % (",".join("%s %s" % (PREFIXE, x) for x in u), p, v))
    return "".join(out)

# ------------------------------------------------------------------ interface : choix Systeme / Clair / Sombre
REPERE = "sombre.css?v=0"          # remplace en fin de construction par l'empreinte du fichier (cache du navigateur et du service worker)
MARQUE = "/*sombre*/"              # debut de la partie ajoutee dans un bloc <style> propre a une page

# Dans <head>, juste apres style.css : pose le theme AVANT le premier affichage (pas d'eclair blanc).
# Le fichier sombre n'est demande que si le mode sombre est actif ; les navigateurs trop anciens restent en clair.
TETE = ('<script>(function(){try{var c=null;try{c=localStorage.getItem("cm-theme")}catch(e){}'
        'if((c==="dark"||(c!=="light"&&window.matchMedia&&matchMedia("(prefers-color-scheme: dark)").matches))'
        '&&window.CSS&&CSS.supports&&CSS.supports("selector(:is(a))")){document.documentElement.setAttribute("data-theme","dark");'
        'document.write(\'<link rel="stylesheet" id="cm-sombre" media="screen" href="' + REPERE + '">\')}}catch(e){}})()</script>')

_ICO = {
 "system": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4.5" width="18" height="12" rx="2"/><path d="M9 20h6M12 16.5V20"/></svg>',
 "light": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg>',
 "dark": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.2A8 8 0 0 1 9.8 4a8 8 0 1 0 10.2 10.2z"/></svg>',
}
LIBELLES = {
 "fr": ("Apparence", "Système", "Clair", "Sombre"),
 "en": ("Appearance", "System", "Light", "Dark"),
 "es": ("Apariencia", "Sistema", "Claro", "Oscuro"),
 "ar": ("المظهر", "النظام", "فاتح", "داكن"),
}

JS_CHOIX = ('<script>(function(){var K="cm-theme",d=document.documentElement,b=document.querySelector(".navpanel-theme"),'
            'q=window.matchMedia?matchMedia("(prefers-color-scheme: dark)"):null;'
            'if(!b||!(window.CSS&&CSS.supports&&CSS.supports("selector(:is(a))")))return;'
            'function lire(){try{var c=localStorage.getItem(K);return c==="dark"||c==="light"?c:"system"}catch(e){return"system"}}'
            'function poser(){var c=lire(),s=c==="dark"||(c==="system"&&!!q&&q.matches);'
            'if(s){if(!document.getElementById("cm-sombre")){var l=document.createElement("link"),a=document.querySelector(\'link[rel="stylesheet"][href^="style.css"]\');'
            'l.id="cm-sombre";l.rel="stylesheet";l.media="screen";l.href="' + REPERE + '";if(a&&a.parentNode)a.parentNode.insertBefore(l,a.nextSibling);else document.head.appendChild(l)}'
            'd.setAttribute("data-theme","dark")}else d.removeAttribute("data-theme");'
            '[].forEach.call(b.querySelectorAll("button[data-th]"),function(x){var o=x.getAttribute("data-th")===c;x.setAttribute("aria-pressed",o?"true":"false");'
            'if(o&&b.querySelector(".thv"))b.querySelector(".thv").textContent=x.title})}'
            'if(window.getComputedStyle&&getComputedStyle(b).getPropertyValue("--cm-th"))b.hidden=false;poser();'
            'b.addEventListener("click",function(e){var x=e.target.closest("button[data-th]");if(!x)return;var v=x.getAttribute("data-th");'
            'try{if(v==="system")localStorage.removeItem(K);else localStorage.setItem(K,v)}catch(err){}poser()});'
            'if(q){if(q.addEventListener)q.addEventListener("change",poser);else if(q.addListener)q.addListener(poser)}'
            'addEventListener("storage",function(e){if(!e.key||e.key===K)poser()});addEventListener("pageshow",function(e){if(e.persisted)poser()})})()</script>')

def choix(lang="fr"):
    """Le choix d'apparence du menu : titre et choix en cours a gauche, trois boutons a droite (leur nom est lu par les lecteurs
    d'ecran et s'affiche au survol). Cache tant que le script n'a pas verifie que le navigateur sait afficher le mode sombre."""
    t, s, c, n = LIBELLES.get(lang, LIBELLES["fr"])
    b = "".join('<button type="button" data-th="%s" aria-pressed="false" title="%s">%s<span>%s</span></button>' % (k, x, _ICO[k], x) for k, x in (("system", s), ("light", c), ("dark", n)))
    return ('<div class="navpanel-theme" hidden><span class="thl"><b id="cm-thl">%s</b><small class="thv" aria-hidden="true"></small></span>'
            '<div class="thseg" role="group" aria-labelledby="cm-thl">%s</div></div>\n' % (t, b))

# ------------------------------------------------------------------ assemblage en fin de construction
_RX_STYLE = re.compile(r"(<style[^>]*>)(.*?)(</style>)", re.S)
_RX_ATTR = re.compile(r'\bstyle="([^"]*)"')

def _propre(b):
    """Partie d'origine d'un bloc <style> (sans la partie sombre deja ajoutee)."""
    return b.split(MARQUE)[0]

_RX_CHOIX = re.compile(r'<div class="navpanel-theme" hidden>.*?</div></div>\n', re.S)
_RX_EMPREINTE = re.compile(r"sombre\.css\?v=[0-9a-f]{8}")

def retirer(h):
    """Page laissee en clair : on enleve le script d'en-tete et le choix d'apparence. La page redevient celle d'avant, a l'octet pres."""
    return _RX_CHOIX.sub("", _RX_EMPREINTE.sub(REPERE, h).replace(TETE, "")).replace(JS_CHOIX, "")

def _lire(p):
    with open(p, encoding="utf-8") as f: return f.read()       # memes conventions que build2.py (fins de ligne de la plateforme)

def _ecrire(p, t):
    with open(p, "w", encoding="utf-8") as f: f.write(t)

def _bloc_net(b):
    return re.sub(r"/\*.*?\*/", "", _propre(b), flags=re.S)

def collecte(site, claires=(), marque_claire='href="boutique/boutique.css'):
    """Lit les pages : {page: html} a traiter, blocs <style> porteurs de couleurs, styles en ligne, pages a laisser en clair."""
    pages = {}; blocs_vus = collections.OrderedDict(); styles = set(); en_clair = {}
    for f in sorted(os.listdir(site)):
        if not f.endswith(".html"): continue
        h = _lire(os.path.join(site, f))
        if "cm-sombre" not in h and MARQUE not in h: continue                # page sans l'en-tete commun, ou deja laissee en clair
        if f in claires or (marque_claire and marque_claire in h): en_clair[f] = h; continue
        pages[f] = h
        for m in _RX_STYLE.finditer(h):
            b = _bloc_net(m.group(2))
            if COULEUR.search(b) or "var(--" in b: blocs_vus.setdefault(b, []).append(f)
        for x in _RX_ATTR.findall(h):
            if COULEUR.search(x): styles.add(x.replace("&quot;", '"').replace("&#39;", "'").replace("&amp;", "&"))
    return pages, blocs_vus, styles, en_clair

def feuille(css, blocs, styles, reglages=""):
    """Calcul pur : (texte de sombre.css, {bloc de page: regles sombres a lui ajouter}, nombre de regles pour les styles en ligne)."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S); blocs = list(blocs)
    ctx = Contexte(racine_claire(css), variables_couleur([css] + blocs))
    commun = miroir(css, ctx)
    arbres = [miroir(b, ctx) for b in blocs]
    en_ligne = regles_en_ligne(styles, ctx)
    _fermeture([commun] + arbres, ctx)
    sombre = rendre(commun, ctx) + en_ligne + re.sub(r"\s+", " ", re.sub(r"/\*.*?\*/", "", reglages, flags=re.S)).strip()
    return sombre, {b: rendre(a, ctx) for b, a in zip(blocs, arbres)}, en_ligne.count("{")

def construire(site, reglages="", journal=print, claires=(), marque_claire='href="boutique/boutique.css'):
    """Ecrit <site>/sombre.css, complete les blocs <style> propres a certaines pages et pose l'empreinte du fichier dans les pages.
    A appeler une fois toutes les pages et style.css ecrits. Ne modifie aucune regle du mode clair.
    claires : pages laissees en clair (VIP) ; marque_claire : texte qui signale une page laissee en clair (boutique)."""
    pages, blocs_vus, styles, en_clair = collecte(site, claires, marque_claire)
    for f, h in en_clair.items(): _ecrire(os.path.join(site, f), retirer(h))
    sombre, ajouts, nligne = feuille(_lire(os.path.join(site, "style.css")), blocs_vus, styles, reglages)
    _ecrire(os.path.join(site, "sombre.css"), sombre)
    empreinte = hashlib.md5(sombre.encode("utf-8")).hexdigest()[:8]
    n = 0
    for f, h in pages.items():
        def bloc(m):
            a = ajouts.get(_bloc_net(m.group(2)))
            return m.group(1) + _propre(m.group(2)) + (MARQUE + "@media screen{" + a + "}" if a else "") + m.group(3)
        t = _RX_EMPREINTE.sub(REPERE, _RX_STYLE.sub(bloc, h)).replace(REPERE, "sombre.css?v=" + empreinte)
        if t != h: _ecrire(os.path.join(site, f), t); n += 1
    journal("  mode sombre : sombre.css %d Ko (%d regles de styles en ligne), %d blocs de page completes, %d pages mises a jour, %d pages laissees en clair, empreinte %s"
            % (len(sombre) // 1024, nligne, sum(1 for a in ajouts.values() if a), n, len(en_clair), empreinte))
    return {"octets": len(sombre), "empreinte": empreinte, "pages": n, "claires": len(en_clair), "blocs": {fs[0]: (len(fs), len(ajouts[b])) for b, fs in blocs_vus.items()},
            "donnees": (list(blocs_vus), sorted(styles))}

if __name__ == "__main__":
    ici = os.path.dirname(os.path.abspath(__file__))
    res = construire(sys.argv[1], _lire(os.path.join(ici, "sombre-reglages.css")), claires=tuple(sys.argv[2:]))
    for f, (n, o) in sorted(res["blocs"].items(), key=lambda x: -x[1][0]): print("   bloc de %-46s %4d page(s) -> +%d octets" % (f, n, o))
