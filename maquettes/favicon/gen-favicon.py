"""Maquette « Favicon sans avance rapide » : python3 -I maquettes/favicon/gen-favicon.py
Formes tirées du logo (outils/videos/claude-code/logo-chemins.json : « r » et guillemets)."""
import json, os, re
ICI = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(ICI, '..', '..', 'outils', 'videos', 'claude-code', 'logo-chemins.json')))
R = re.split(r'(?=M)', L['mot'])[1]                      # « r » de rolling
RB = (418.4, 282.8, 88.0, 134.3)                          # boîte du r
GB = (216.7, 295.9, 156.2, 117.4)                         # boîte des deux guillemets

def place(boite, hauteur, cx=256, cy=256, dx=0):
    x, y, w, h = boite
    s = hauteur / h
    return f'translate({cx - w * s / 2 + dx:.1f} {cy - hauteur / 2:.1f}) scale({s:.4f}) translate({-x} {-y})'

DEG = {
    'logo': [('0', '#6A3FE8'), ('.55', '#B05FC9'), ('1', '#F58A62')],
    'violet': [('0', '#6B48F0'), ('1', '#4A2BB8')],
    'mot': [('0', '#5B3BEA'), ('.45', '#6F3FD6'), ('1', '#C94A1E')],
}
def degrade(id_, nom, x2='512', y2='512'):
    st = ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in DEG[nom])
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}" gradientUnits="userSpaceOnUse">{st}</linearGradient>'

def icone(var, uid):
    g = f'g{uid}'
    if var == 'A':     # guillemets du logo, blancs, sur le dégradé actuel
        defs, fond = degrade(g, 'logo'), f'url(#{g})'
        mark = f'<g transform="{place(GB, 236)}" fill="#fff"><path d="{L["c1"]}"/><path d="{L["c2"]}"/></g>'
    elif var == 'B':   # r blanc sur le dégradé actuel
        defs, fond = degrade(g, 'logo'), f'url(#{g})'
        mark = f'<path transform="{place(RB, 300, dx=6)}" fill="#fff" d="{R}"/>'
    elif var == 'C':   # r. : r blanc + point orange, fond violet
        defs, fond = degrade(g, 'violet'), f'url(#{g})'
        mark = (f'<path transform="{place(RB, 290, dx=-34)}" fill="#fff" d="{R}"/>'
                f'<circle cx="352" cy="368" r="40" fill="#FF8A5B"/>')
    else:              # D : r. sur fond encre
        defs, fond = '', '#0F0F12'
        mark = (f'<path transform="{place(RB, 290, dx=-34)}" fill="#fff" d="{R}"/>'
                f'<circle cx="352" cy="368" r="40" fill="#FF8A5B"/>')
    return defs, fond, mark

N = [0]
def svg(var, taille, forme='carre'):
    N[0] += 1
    defs, fond, mark = icone(var, N[0])
    clip = f'<clipPath id="k{N[0]}"><circle cx="256" cy="256" r="256"/></clipPath>' if forme == 'rond' else ''
    rx = '0' if forme == 'rond' else '112'
    att = f' clip-path="url(#k{N[0]})"' if forme == 'rond' else ''
    return (f'<svg width="{taille}" height="{taille}" viewBox="0 0 512 512" aria-hidden="true">'
            f'<defs>{defs}{clip}</defs><g{att}><rect width="512" height="512" rx="{rx}" fill="{fond}"/>{mark}</g></svg>')

def actuel(taille, forme='carre'):
    r = '50%' if forme == 'rond' else '22%'
    return f'<img src="__ACTUEL__" width="{taille}" height="{taille}" alt="" style="border-radius:{r};display:block">'

PISTES = [
    ('A', 'Les guillemets « du logo', "Le début du logo au lieu de la fin. Aucune forme de bouton, même dégradé qu'aujourd'hui. À 16 px, les guillemets restent lisibles mais peuvent faire penser à « retour » (navigation).", False),
    ('B', 'Le « r » de rolling', "La lettre du logo (Bricolage), blanche sur le dégradé actuel. La plus sûre pour Google : une lettre ne ressemble à aucun bouton. Change le moins la DA.", False),
    ('C', '« r. » : le r et son point', "Le r blanc + un point orange, comme le point final de tous nos titres (et le point REC du site). Fond violet du logo, l'orange garde le rappel des triangles. Le plus reconnaissable en petit.", True),
    ('D', '« r. » sur fond encre', "Même idée que C sur fond très sombre (#0F0F12), comme le pied de page. Ressort bien sur un onglet clair, moins sur un onglet sombre.", False),
]

def ligne_tailles(f):
    cases = ''.join(f'<figure><div class="ic">{f(t)}</div><figcaption>{t} px</figcaption></figure>' for t in (16, 32, 48, 96))
    return cases + f'<figure><div class="ic">{f(32, "rond")}</div><figcaption>rond 32 px</figcaption></figure>'

def contextes(f, nom):
    onglet = lambda theme: (f'<div class="onglets {theme}"><div class="onglet">{f(16)}<span>Agence vidéo illimitée · Rolling</span><b>×</b></div>'
                            f'<div class="onglet off"><span class="pt"></span><span>Nouvel onglet</span></div></div>')
    annonce = (f'<div class="annonce"><p class="spons">Sponsorisé</p><div class="site">{f(26, "rond")}'
               f'<div><b>Rolling</b><span>https://www.agence-rolling.fr › agence-video</span></div></div>'
               f'<p class="titre-annonce">Agence vidéo illimitée · Prix fixe, sans devis</p>'
               f'<p class="desc">Vos vidéos produites par une équipe dédiée, à prix fixe. Réservez un échange de 30 minutes.</p></div>')
    tel = f'<div class="tel"><div class="appli">{f(60)}<span>Rolling</span></div></div>'
    return f'<div class="contextes">{onglet("clair")}{onglet("sombre")}{annonce}{tel}</div>'

def carte(lettre, titre, texte, conseil):
    f = lambda t, forme='carre': svg(lettre, t, forme)
    badge = '<span class="conseil">Conseil</span>' if conseil else ''
    return (f'<section class="piste"><header><span class="lettre">{lettre}</span><h2>{titre}</h2>{badge}</header>'
            f'<p class="texte">{texte}</p><div class="tailles">{ligne_tailles(f)}</div>{contextes(f, lettre)}</section>')

CSS = """
:root{--encre:#0F0F12;--gris:#4A4858;--legende:#5F5C6C;--violet:#5B3BEA;--fond:#FAF9F7}
*{box-sizing:border-box}body{margin:0;background:var(--fond);color:var(--encre);font:17px/1.55 'Hanken Grotesk',Arial,sans-serif}
main{max-width:1180px;margin:0 auto;padding:56px 24px 96px}
h1,h2{font-family:'Bricolage Grotesque',Arial,sans-serif;letter-spacing:-.04em;font-weight:650;margin:0}
h1{font-size:44px;line-height:1.1}.chapo{font-size:19px;color:var(--gris);max-width:760px;margin:16px 0 0}
.regle{margin:28px 0 40px;padding:20px 24px;border-radius:18px;background:#fff;box-shadow:0 1px 2px rgba(15,15,18,.06),0 20px 40px -30px rgba(76,48,170,.4);display:grid;grid-template-columns:auto 1fr;gap:22px;align-items:center}
.regle p{margin:0;color:var(--gris)}.regle strong{color:var(--encre)}
.piste{margin-top:28px;padding:28px;border-radius:26px;background:#fff;box-shadow:0 1px 2px rgba(15,15,18,.06),0 26px 50px -36px rgba(76,48,170,.45)}
.piste header{display:flex;align-items:center;gap:14px}.lettre{display:grid;place-items:center;width:38px;height:38px;border-radius:999px;background:#EDE6FF;color:#4A2BB8;font-weight:700}
.piste h2{font-size:28px}.conseil{margin-left:auto;padding:5px 12px;border-radius:999px;background:#FFF1E7;color:#A63C14;font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.06em}
.texte{color:var(--gris);margin:10px 0 22px;max-width:820px}
.tailles{display:flex;flex-wrap:wrap;align-items:flex-end;gap:26px;padding:20px;border-radius:18px;background:#F4F2EE}
figure{margin:0;display:grid;justify-items:center;gap:8px}figcaption{font-size:13px;color:var(--legende)}
.ic svg,.ic img{display:block}
.contextes{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px;margin-top:16px}
.onglets{display:flex;gap:2px;padding:8px 10px 0;border-radius:14px;align-items:flex-end;min-height:56px}
.onglets.clair{background:#DEE1E6}.onglets.sombre{background:#202124}
.onglet{display:flex;align-items:center;gap:8px;padding:9px 12px;border-radius:10px 10px 0 0;font:13px Arial,sans-serif;min-width:0;flex:0 1 250px}
.onglet span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1}.onglet b{font-weight:400;opacity:.6}
.clair .onglet{background:#fff;color:#202124}.sombre .onglet{background:#35363A;color:#E8EAED}
.onglet.off{background:transparent!important;opacity:.75;flex-basis:150px}.pt{flex:none!important;width:16px;height:16px;border-radius:50%;background:currentColor;opacity:.35}
.annonce{grid-column:1;padding:18px 20px;border-radius:14px;background:#fff;border:1px solid #E3E1EA;font-family:Arial,sans-serif}
.spons{margin:0 0 8px;font-size:12px;font-weight:700;color:#202124}
.site{display:flex;gap:10px;align-items:center}.site b{display:block;font-size:14px;font-weight:400;color:#202124}.site span{font-size:12px;color:#4D5156}
.site svg,.site img{flex:none;border:1px solid #ECEDEF;border-radius:50%}
.titre-annonce{margin:8px 0 4px;font-size:20px;color:#1A0DAB;line-height:1.3}.desc{margin:0;font-size:14px;color:#4D5156}
.tel{display:grid;place-items:center;border-radius:14px;background:linear-gradient(160deg,#2A2140,#0F0F12);min-height:150px}
.appli{display:grid;justify-items:center;gap:6px;color:#fff;font:12px Arial,sans-serif}.appli svg,.appli img{border-radius:22%;box-shadow:0 6px 16px rgba(0,0,0,.35)}
.avant{display:flex;gap:18px;align-items:flex-end}.avant img{display:block}
.suite{margin-top:40px;padding:24px 28px;border-radius:22px;background:#17112C;color:#FAF9F7}.suite h2{font-size:24px;color:#fff}.suite p,.suite li{color:#C9C3DE}.suite ol{margin:10px 0 0;padding-left:22px}
@media (max-width:760px){h1{font-size:32px}.contextes{grid-template-columns:minmax(0,1fr)}.regle{grid-template-columns:1fr}.piste{padding:20px}.tailles{gap:18px}.conseil{margin-left:0}.piste header{flex-wrap:wrap}}
"""

html = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Favicon Rolling · propositions</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,650;12..96,700&family=Hanken+Grotesk:wght@400;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><main>
<h1>Une favicon sans « avance rapide ».</h1>
<p class="chapo">La favicon actuelle reprend les deux triangles ▶▶ du logo. En petit, Google y voit un bouton de lecteur vidéo, ce que ses règles refusent dans une annonce (une image ne doit pas imiter un bouton). Quatre pistes qui gardent la DA du logo, sans aucun triangle.</p>
<div class="regle"><div class="avant"><figure>{actuel(32)}<figcaption>actuelle 32 px</figcaption></figure><figure>{actuel(26, 'rond')}<figcaption>dans l'annonce</figcaption></figure></div>
<p><strong>Ce qu'il faut éviter :</strong> triangle de lecture, avance rapide, croix, flèche de téléchargement, case à cocher, tout ce qui ressemble à un bouton ou à une commande. <strong>Ce qui passe :</strong> une lettre, un monogramme, une forme de la marque.</p></div>
{''.join(carte(*p) for p in PISTES)}
<section class="suite"><h2>Après votre choix.</h2><ol>
<li>Je vous envoie l'image en 512 × 512 px (PNG) et la version SVG.</li>
<li>Vous la mettez dans <strong>Apparence &gt; Personnaliser &gt; Identité du site &gt; Icône du site</strong>, puis vous videz le cache (WP Fastest Cache).</li>
<li>Google met souvent quelques jours à afficher la nouvelle favicon dans les résultats et les annonces.</li></ol></section>
</main></body></html>"""

sortie = os.path.join(ICI, 'favicon.html')
open(sortie, 'w').write(html)
print(sortie)
