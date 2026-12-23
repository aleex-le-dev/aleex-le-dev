"""Génère les images SVG du profil dans assets/.

  python scripts/build.py          tout reconstruire
  python scripts/build.py --maj    récupérer d'abord les contributions (GITHUB_TOKEN requis)
"""
import base64, io, json, os, random, re, sys, urllib.request
from datetime import date
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

from contenu import A_PROPOS, HERO, LOGIN, PROJETS, STACK, VEDETTE

ICI = Path(__file__).parent
SORTIE = ICI.parent / "assets"

# ---------- Palette ----------
NUIT, NUIT2, NUIT3 = "#161a24", "#222836", "#343c4e"
PAPIER, ORANGE, BLANC = "#f3efe7", "#ff7a45", "#ffffff"
THEMES = {
    "nuit":   dict(fond=NUIT, texte=BLANC, doux="#9aa3b5", trait="#343c4e", on=ORANGE, off=NUIT3, badge=ORANGE, fleche=NUIT),
    "papier": dict(fond=PAPIER, texte=NUIT, doux="#666b78", trait="#cfcabf", on=NUIT, off="#d3cec3", badge=ORANGE, fleche=NUIT),
    "orange": dict(fond=ORANGE, texte=NUIT, doux="#4d2413", trait="#c75a2e", on=NUIT, off="#d9622f", badge=NUIT, fleche=ORANGE),
}
W, MARGE, BAS = 1000, 16, 14          # largeur totale, espace entre tuiles, espace sous une rangée
DOUX = "cubic-bezier(.2,.9,.3,1)"

# ---------- Polices : seuls les caractères utilisés sont embarqués ----------
FONTS = {"t": ("space-grotesk-latin-700-normal", 700), "s": ("space-grotesk-latin-500-normal", 500),
         "m": ("jetbrains-mono-latin-500-normal", 500)}
CHEMINS = {k: ICI / "fonts" / f"{n}.woff2" for k, (n, _) in FONTS.items()}
_tt = {k: TTFont(p) for k, p in CHEMINS.items()}
_av = {k: (f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm) for k, f in _tt.items()}


def largeur(txt, f, taille, esp=0):
    cmap, hmtx, upm = _av[f]
    manquants = [c for c in txt if ord(c) not in cmap]
    if manquants:
        raise ValueError(f"Caractères absents de la police : {manquants} dans « {txt} »")
    return sum(hmtx[cmap[ord(c)]][0] for c in txt) * taille / upm + esp * len(txt)


def police(f, chars):
    opt = subset.Options(flavor="woff2", layout_features=["kern"], notdef_outline=False)
    font = TTFont(CHEMINS[f], recalcTimestamp=False)
    s = subset.Subsetter(opt)
    s.populate(text="".join(sorted(chars)))
    s.subset(font)
    b = io.BytesIO()
    font.flavor = "woff2"
    font.save(b)
    return (f"@font-face{{font-family:F{f};font-weight:{FONTS[f][1]};"
            f"src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()})}}")


CSS = f"""
.t{{font-family:Ft,sans-serif;font-weight:700}}.s{{font-family:Fs,sans-serif;font-weight:500}}.m{{font-family:Fm,monospace;font-weight:500}}
.b{{transform-box:fill-box;transform-origin:center}}
@keyframes monte{{from{{opacity:0;transform:translateY(16px)}}}}
@keyframes zoom{{from{{opacity:0;transform:scale(.2)}}}}
@keyframes bat{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
@keyframes clig{{0%,55%{{opacity:1}}56%,100%{{opacity:0}}}}
"""
FIN_CSS = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def ecrire(nom, w, h, corps, titre, css="", defs=""):
    usage = {}
    for f, contenu in re.findall(r'<text class="(\w)"[^>]*>([^<]*)</text>', corps):
        usage.setdefault(f, set()).update(contenu.replace("&amp;", "&").replace("&#x27;", "'"))
    faces = "".join(police(f, c) for f, c in sorted(usage.items()))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" fill="none" role="img">'
           f"<title>{escape(titre)}</title><defs><style>{faces}{CSS}{css}{FIN_CSS}</style>{defs}</defs>{corps}</svg>\n")
    (SORTIE / nom).write_text(svg, encoding="utf-8")
    print(f"{nom:28}{len(svg) / 1024:7.1f} Ko")


# ---------- Briques ----------
def anim(nom, duree=.8, delai=0.0):
    return f' style="animation:{nom} {duree}s {DOUX} {delai:.2f}s backwards"'


def texte(s, x, y, taille, coul, f="s", ancre="start", esp=0, delai=None):
    a = f' text-anchor="{ancre}"' if ancre != "start" else ""
    e = f' letter-spacing="{esp:g}"' if esp else ""
    st = anim("monte", .8, delai) if delai is not None else ""
    return f'<text class="{f}" x="{x:.1f}" y="{y:.1f}" font-size="{taille}" fill="{coul}"{a}{e}{st}>{escape(s)}</text>'


def label(s, x, y, coul, taille=11.5, ancre="start", delai=.1):
    return texte(s.upper(), x, y, taille, coul, "m", ancre, .8, delai)


def couper(s, f, taille, maxi):
    lignes, cur = [], ""
    for mot in s.split():
        essai = f"{cur} {mot}".strip()
        if cur and largeur(essai, f, taille) > maxi:
            lignes.append(cur)
            cur = mot
        else:
            cur = essai
    return lignes + [cur]


def carte(x, w, h, t):
    return f'<rect x="{x + .5:.2f}" y=".5" width="{w - 1:.2f}" height="{h - 1:g}" rx="24" fill="{t["fond"]}" stroke="{t["trait"]}"/>'


def fleche(cx, cy, t, r=17):
    return (f'<g class="b"{anim("zoom", .6, .5)}><circle cx="{cx:.1f}" cy="{cy}" r="{r}" fill="{t["badge"]}"/>'
            f'<path d="M{cx - 5:.1f} {cy + 5}L{cx + 5:.1f} {cy - 5}M{cx - 4:.1f} {cy - 5}H{cx + 5:.1f}V{cy + 4}" stroke="{t["fleche"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g>')


def pastille(s, x, y, t, delai):
    w = largeur(s.upper(), "m", 11, .6) + 24
    return w, (f'<g{anim("monte", .7, delai)}><rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="28" rx="14" stroke="{t["trait"]}"/>'
               + texte(s.upper(), x + 12, y + 18, 11, t["texte"], "m", esp=.6) + "</g>")


def picto(lignes, cx, y, t, graine, pas=14):
    rnd, x0, out = random.Random(graine), cx - (len(lignes[0]) - 1) * pas / 2, []
    for r, ligne in enumerate(lignes):
        for c, v in enumerate(ligne):
            x, yy = x0 + c * pas, y + r * pas
            if v == "#":
                boucle = f",bat {rnd.uniform(1.8, 3.2):.1f}s ease-in-out {rnd.uniform(1, 3):.1f}s infinite" if rnd.random() < .16 else ""
                out.append(f'<circle class="b" cx="{x:.1f}" cy="{yy}" r="5" fill="{t["on"]}" style="animation:zoom .5s {DOUX} {.2 + (r + c) * .035:.2f}s backwards{boucle}"/>')
            else:
                out.append(f'<circle cx="{x:.1f}" cy="{yy}" r="1.7" fill="{t["off"]}"/>')
    return "".join(out)


# Une rangée de n tuiles : la gouttière est dans l'image, donc les bords s'alignent sur 100 %.
def place(n, i):
    toile, w = W / n, (W - MARGE * (n - 1)) / n
    return toile, i * (w + MARGE) - i * toile, w


# ---------- Statistiques ----------
def charger(maj):
    f = ICI / "stats.json"
    if maj:
        q = "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}}}"
        req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"l": LOGIN}}).encode(),
                                     {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": LOGIN})
        rep = json.load(urllib.request.urlopen(req, timeout=30))
        if rep.get("errors"):
            sys.exit(f"Erreur GitHub : {rep['errors']}")
        niv = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
        sem = rep["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        jours = {d["date"]: [d["contributionCount"], niv[d["contributionLevel"]]] for s in sem for d in s["contributionDays"]}
        f.write_text(json.dumps(jours, separators=(",", ":")))
    jours = dict(sorted(json.loads(f.read_text()).items()))
    serie = record = 0
    for n, _ in jours.values():
        serie = serie + 1 if n else 0
        record = max(record, serie)
    return dict(jours=jours, total=sum(n for n, _ in jours.values()), actifs=sum(n > 0 for n, _ in jours.values()), record=record)


# ---------- Tuiles ----------
LETTRES = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "E": "11111 10000 10000 11110 10000 10000 11111",
    "L": "10000 10000 10000 10000 10000 10000 11111", "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100", "U": "10001 10001 10001 10001 10001 10001 01110",
    "X": "10001 10001 01010 00100 01010 10001 10001",
}


def hero(st):
    h, t, pas = 500, THEMES["nuit"], 15.4
    colonnes = []
    for ch in HERO["mot"]:
        g = [] if ch == " " else LETTRES[ch].split()
        colonnes += [[r[c] == "1" for r in g] for c in range(5)] + [[]] if g else [[], [], []]
    colonnes.pop()
    x0, y0 = W / 2 - (len(colonnes) - 1) * pas / 2, 146
    fin_salut = len(HERO["mot"].split()[0]) * 6
    pts = []
    for c in range(-2, len(colonnes) + 2):
        for r in range(-2, 9):
            allume = 0 <= c < len(colonnes) and 0 <= r < 7 and colonnes[c] and colonnes[c][r]
            x, y = x0 + c * pas, y0 + r * pas
            if allume:
                coul = BLANC if c < fin_salut else ORANGE
                pts.append(f'<circle class="b" cx="{x:.1f}" cy="{y:.1f}" r="6.6" fill="{coul}" style="animation:zoom .5s {DOUX} {.2 + c * .025 + r * .03:.2f}s backwards,onde 5s ease-in-out {2.5 + c * .035:.2f}s infinite"/>')
            else:
                pts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.6" fill="{NUIT3}"/>')
    l1, l2 = HERO["phrase"]
    fin = W / 2 + largeur(l2, "t", 38) / 2
    phrase = texte(l1, W / 2, 338, 38, BLANC, "t", "middle", delai=1.3) + texte(l2, W / 2, 384, 38, ORANGE, "t", "middle", delai=1.5)
    curseur = f'<rect x="{fin + 8:.1f}" y="354" width="16" height="33" fill="{BLANC}" style="animation:clig 1.1s linear infinite"/>'
    unite = "".join(f"{m.upper()}  +  " for m in HERO["bandeau"]).replace("  ", "\u00a0\u00a0")
    lw = largeur(unite, "m", 14, 1)
    defile = "".join(texte(unite, k * lw, 29, 14, NUIT, "m", esp=1) for k in range(3))
    corps = (f'<g clip-path="url(#c)"><rect width="{W}" height="{h}" fill="{NUIT}"/>'
             + label("~/salutalex.fr", 44, 54, BLANC) + label(f"{st['total']} contributions / an", W - 44, 54, ORANGE, ancre="end")
             + "".join(pts) + phrase + curseur
             + f'<g transform="translate(0 {h - 48})"><rect width="{W}" height="48" fill="{ORANGE}"/><g style="animation:def {lw / 55:.1f}s linear infinite">{defile}</g></g></g>'
             + f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="24" stroke="{t["trait"]}"/>')
    ecrire("hero.svg", W, h + BAS, corps, "Salut, Alex", defs=f'<clipPath id="c"><rect width="{W}" height="{h}" rx="24"/></clipPath>',
           css=f"@keyframes def{{to{{transform:translateX(-{lw:.1f}px)}}}}@keyframes onde{{0%,14%,100%{{transform:none}}7%{{transform:scale(.45)}}}}")


def a_propos():
    toile, x, w = place(2, 0)
    h, t, p = 330, THEMES["papier"], x + 30
    corps = carte(x, w, h, t) + label("À propos", p, 48, t["texte"])
    corps += "".join(texte(l, p, 114 + i * 48, 44, t["texte"], "t", delai=.2 + i * .12, esp=-1) for i, l in enumerate(A_PROPOS["titre"]))
    corps += "".join(texte(l, p, 200 + i * 24, 17, t["doux"], delai=.45 + i * .08) for i, l in enumerate(couper(A_PROPOS["texte"], "s", 17, w - 60)))
    px = p
    for i, tag in enumerate(A_PROPOS["tags"]):
        lw, g = pastille(tag, px, h - 56, t, .8 + i * .1)
        px += lw + 8
        corps += g
    ecrire("a-propos.svg", toile, h + BAS, corps, "Bonjour, moi c'est Alex")


def vedette():
    toile, x, w = place(2, 1)
    h, t, p = 330, THEMES["nuit"], x + 24
    iw, ih = w - 48, 168
    img = base64.b64encode((ICI / "images" / VEDETTE["image"]).read_bytes()).decode()
    corps = (carte(x, w, h, t)
             + f'<g clip-path="url(#v)"><image href="data:image/png;base64,{img}" x="{p}" y="24" width="{iw}" height="{ih}" preserveAspectRatio="xMidYMid slice" class="b" style="animation:respire 14s ease-in-out infinite"/></g>'
             + f'<rect x="{p}" y="24" width="{iw}" height="{ih}" rx="14" stroke="{NUIT3}"/>'
             + label("Projet phare", p, 226, ORANGE) + texte(VEDETTE["nom"], p, 268, 40, BLANC, "t", delai=.3, esp=-1)
             + texte(VEDETTE["texte"], p, 300, 16, t["doux"], delai=.45) + fleche(x + w - 44, 244, t, 20))
    ecrire("envers.svg", toile, h + BAS, corps, f"{VEDETTE['nom']} : {VEDETTE['texte']}",
           css="@keyframes respire{0%,100%{transform:none}50%{transform:scale(1.05)}}",
           defs=f'<clipPath id="v"><rect x="{p}" y="24" width="{iw}" height="{ih}" rx="14"/></clipPath>')


def stat(i, nom, valeur, intitule, theme):
    toile, x, w = place(3, i)
    h, t, p = 180, THEMES[theme], x + 26
    corps = carte(x, w, h, t) + label(intitule, p, 46, t["doux"])
    cx, taille, defs = p, 74, ""
    for k, ch in enumerate(str(valeur)):          # compteur à rouleaux
        lw, pas = largeur("0", "t", taille), 80
        rouleau = "".join(texte(str(n), cx + lw / 2, 138 + n * pas, taille, t["texte"], "t", "middle") for n in range(10))
        defs += f'<clipPath id="r{k}"><rect x="{cx - 3:.1f}" y="78" width="{lw + 6:.1f}" height="66"/></clipPath>'
        corps += f'<g clip-path="url(#r{k})"><g style="transform:translateY(-{int(ch) * pas}px);animation:roule 1.6s {DOUX} {.3 + k * .15:.2f}s backwards">{rouleau}</g></g>'
        cx += lw
    ecrire(nom, toile, h + BAS, corps, f"{valeur} {intitule.lower()}", css="@keyframes roule{from{transform:none}}", defs=defs)


def projet(i, pr):
    toile, x, w = place(3, i % 3)
    theme = ["nuit", "papier", "orange"][(i % 3 + i // 3) % 3]
    h, t, p = 324, THEMES[theme], x + 26
    corps = (carte(x, w, h, t) + label(pr["genre"], p, 46, t["doux"]) + fleche(x + w - 42, 42, t)
             + picto(pr["picto"], x + w / 2, 84, t, i + 3)
             + texte(pr["nom"], p, 272, 29, t["texte"], "t", delai=.4, esp=-.5) + label(pr["techno"], p, 298, t["doux"], 11, delai=.6))
    ecrire(f"projet-{pr['slug']}.svg", toile, h + BAS, corps, pr["nom"])


def stack():
    h, t, x, items = 104, THEMES["nuit"], 0, ""
    for nom, ic in STACK:
        if ic:
            d = re.search(r'<path d="([^"]+)"', (ICI / "icons" / f"{ic}.svg").read_text())[1]
            items += f'<path transform="translate({x:.1f} 35) scale(1.417)" d="{d}" fill="{ORANGE}"/>'
        else:
            items += f'<rect x="{x:.1f}" y="35" width="34" height="34" rx="6" fill="{ORANGE}"/>' + texte("#", x + 17, 60, 24, NUIT, "t", "middle")
        items += texte(nom, x + 48, 60, 23, BLANC, "s")
        x += 48 + largeur(nom, "s", 23) + 54
    corps = (f'<g clip-path="url(#c)"><rect width="{W}" height="{h}" fill="{t["fond"]}"/><g style="animation:def {x / 50:.1f}s linear infinite">'
             f'{items}<g transform="translate({x:.1f})">{items}</g></g></g><rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="24" stroke="{t["trait"]}"/>')
    ecrire("technologies.svg", W, h + BAS, corps, "Technologies : " + ", ".join(n for n, _ in STACK),
           css=f"@keyframes def{{to{{transform:translateX(-{x:.1f}px)}}}}", defs=f'<clipPath id="c"><rect width="{W}" height="{h}" rx="24"/></clipPath>')


def activite(st):
    h, t, pas = 236, THEMES["nuit"], 17.6
    niveaux = [NUIT2, "#6b3a2a", "#a34f30", "#d9653a", ORANGE]
    jours = [(date.fromisoformat(k), v) for k, v in st["jours"].items()]
    debut = jours[0][0].toordinal() - jours[0][0].isoweekday() % 7
    nb = (jours[-1][0].toordinal() - debut) // 7 + 1
    x0, pts = W / 2 - (nb - 1) * pas / 2, []
    for d, (_, niv) in jours:
        s, j = divmod(d.toordinal() - debut, 7)
        pts.append(f'<circle class="b" cx="{x0 + s * pas:.1f}" cy="{92 + j * pas:.1f}" r="6.6" fill="{niveaux[niv]}"{anim("zoom", .4, .2 + s * .02 + j * .02)}/>')
    pts.append(f'<circle cx="{x0 + s * pas:.1f}" cy="{92 + j * pas:.1f}" r="8.6" stroke="{BLANC}" stroke-width="1.5" style="animation:bat 1.6s infinite"/>')
    corps = (carte(0, W, h, t) + label("365 jours de code", 32, 48, BLANC)
             + label(f"Mis à jour le {jours[-1][0]:%d/%m/%Y}", W - 32, 48, t["doux"], ancre="end") + "".join(pts))
    ecrire("activite.svg", W, h + BAS, corps, f"{st['total']} contributions sur un an")


def lien(i, nom, theme, intitule, lignes, pied):
    toile, x, w = place(2, i)
    h, t, p = 230, THEMES[theme], x + 30
    corps = carte(x, w, h, t) + label(intitule, p, 48, t["doux"]) + fleche(x + w - 50, 50, t, 22)
    corps += "".join(texte(l, p, 112 + k * 46, 42, t["texte"], "t", delai=.2 + k * .12, esp=-1) for k, l in enumerate(lignes))
    corps += texte(pied, p, h - 26, 15, t["texte"], "m", delai=.6)
    ecrire(nom, toile, h + BAS, corps, f"{' '.join(lignes)} {pied}")


if __name__ == "__main__":
    SORTIE.mkdir(exist_ok=True)
    st = charger("--maj" in sys.argv)
    hero(st)
    a_propos()
    vedette()
    stat(0, "stat-contributions.svg", st["total"], "Contributions / an", "orange")
    stat(1, "stat-jours.svg", st["actifs"], "Jours actifs / an", "nuit")
    stat(2, "stat-serie.svg", st["record"], "Série record (jours)", "papier")
    for i, pr in enumerate(PROJETS):
        projet(i, pr)
    stack()
    activite(st)
    lien(0, "site.svg", "orange", "Mon site", ["Envie d'en", "voir plus ?"], "salutalex.fr")
    lien(1, "linkedin.svg", "papier", "LinkedIn", ["On garde", "contact ?"], "in/alexandrejanacek")
