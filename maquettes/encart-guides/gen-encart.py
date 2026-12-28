"""Maquette « Guides et REX dans les articles » (look de l'encart + roulement des documents).
Lancer : python3 -I maquettes/encart-guides/gen-encart.py (écrit encart-guides.html à côté).
Images = liens vers le site en ligne (couvertures et photos de la cliente, rien dans git)."""
import html as H
import re
import unicodedata
from pathlib import Path

ICI = Path(__file__).parent
N = '&nbsp;'
UP = 'https://www.agence-rolling.fr/wp-content/uploads/'


def t(s):
    """Typo française : espace insécable avant ? ! : ; (hors balises)."""
    return re.sub(r' ([?!:;])', N + r'\1', s)


# ------------------------------------------------------------------ documents de la cliente (site en ligne, 28/12)
# clé : (titre, type, image medium_large, orientation, client)
DOCS = {
    'marketing': ('Le Calendrier Marketing 2027', 'guide', UP + '2026/12/Couverture@1x-1-768x544.webp', 'h', ''),
    'interne': ('Le Calendrier de la Com’ interne 2027', 'guide', UP + '2026/12/Couverture@1x-768x544.webp', 'h', ''),
    'freelance': ('Freelance ou agence vidéo : le comparatif en 1 tableau', 'guide', UP + '2026/11/Freelance-vs-agence-le-comparatif-en-1-tableau-2-768x1086.webp', 'v', ''),
    'sncf': ('Un module e-learning noté 4,2/5, livré en moins de 3 mois', 'rex', UP + '2026/11/capture_ecran_extraitSNCF-1-768x429.webp', 'h', 'SNCF'),
    'temoignages': ('3 vidéos témoignages produites en 3 semaines', 'rex', UP + '2026/11/Conversation-dans-un-salon-rustique-chaleureux-768x500.webp', 'h', ''),
    'loreal': ('4 capsules vidéo pour 4 marques, livrées en 2 semaines', 'rex', UP + '2026/11/capture-ecran-extrait-LOreal-IT-Cosmetics-768x430.webp', 'h', 'L’Oréal'),
    'veolia': ('Une vidéo pour présenter une nouvelle dirigeante, en 1 semaine', 'rex', UP + '2026/11/capture_ecran_extraitVEOLIA-768x429.webp', 'h', 'Veolia'),
    'brief': ('Brief motion design à compléter', 'guide', UP + '2026/11/Votre-brief-motion-design-a-completer-768x1089.webp', 'v', ''),
    'lexique': ('Le lexique vidéo', 'guide', UP + '2026/11/Le-lexique-de-la-video-Rolling-1-768x543.webp', 'h', ''),
    'entreprise': ('Le guide de la vidéo d’entreprise', 'guide', UP + '2026/11/Guide-pratique-Rolling-–-Video-dentreprise-768x1089.webp', 'v', ''),
    'aftermovie': ('La recette d’un aftermovie réussi', 'guide', UP + '2026/11/La-recette-dun-aftermovie-reussi-Rolling-768x1086.webp', 'v', ''),
}
GUIDES = [k for k, d in DOCS.items() if d[1] == 'guide']   # du plus récent au plus ancien
REX = [k for k, d in DOCS.items() if d[1] == 'rex']
# Roulement : un guide, un REX, un guide… puis les guides restants.
ROULEMENT = []
for i in range(max(len(GUIDES), len(REX))):
    ROULEMENT += ([GUIDES[i]] if i < len(GUIDES) else []) + ([REX[i]] if i < len(REX) else [])

# Articles publiés (du plus ancien au plus récent).
ARTICLES = [
    'Agence vidéo Lyon : comment trouver le bon partenaire vidéo pour votre entreprise ?',
    'Motion design Paris : comment choisir le bon studio pour votre entreprise ?',
    'Le comparatif des 5 meilleures agence vidéo Nantes pour vos projets vidéo professionnels',
    'Agence vidéo Lille : comment organiser son projet, du brief à la livraison ?',
    'Société de production vidéo : comment choisir la bonne pour votre entreprise ?',
    'Combien coûte une production audiovisuelle Bordeaux pour une entreprise ?',
    'Agence vidéo Marseille : quelles vidéos tourner dans la ville, et comment éviter les pièges ?',
    'Vidéo rétrospective : comment raconter une année en 3 minutes ?',
    'Comment réussir sa vidéo événementielle ? Les 7 étapes, de la préparation à la diffusion',
    'Quelles vidéos corporate créer en priorité ? Les 7 formats les plus utiles',
    'Agence vidéo Paris : quelles sont les 5 questions à poser avant de signer ?',
    'Agence motion design : comment faire passer votre message grâce à l’animation ?',
    'Comment la maîtrise du lexique audiovisuel peut-elle faire réussir vos projets en 3 étapes ?',
    'C’est quoi un aftermovie : 5 raisons d’en réaliser un pour votre événement ?',
    'Que faut-il prévoir dans un motion design brief pour gagner du temps en 5 points ?',
    'Freelance vidéo ou agence : lequel est le plus adapté ? Comparatif en 1 tableau',
    'Publicité campagne : quelles sont les 5 erreurs à éviter pour réussir sa campagne vidéo ?',
    'Film corporate : combien de vidéos votre entreprise devrait-elle produire par an ?',
    'Formation en entreprise : quelles sont les 7 clés d’un programme vidéo qui fonctionne ?',
    'Calendrier marketing 2027 : quelles sont les dates clés pour publier vos vidéos ? + 11 dates importantes',
    'Calendrier de communication interne 2027 : comment engager vos équipes toute l’année ?',
]

# Mots trop courants pour dire « même sujet ».
COURANTS = set('''comment quelles quels quelle quel sont faut pour votre vos dans avec plus entre bien faire avant moins leur
elles elle nous vous sans chaque tous toute toutes tout cest quoi raisons lequel adapte etapes etape points minutes questions
question meilleures meilleur programme fonctionne livre livree livrees produites semaines semaine mois cles importantes dates
entreprise entreprises video videos agence agences production audiovisuel audiovisuelle choisir bonne projet projets'''.split())


def mots(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return {re.sub(r'(s|x)$', '', m) for m in re.findall(r'[a-z0-9]+', s) if len(m) >= 4 and m not in COURANTS}


def proche(titre):
    """Document qui partage le plus de mots du titre (aucun = None)."""
    ma = mots(titre)
    meilleur = max(DOCS, key=lambda k: len(ma & mots(DOCS[k][0])))
    return meilleur if ma & mots(DOCS[meilleur][0]) else None


def places(i, titre):
    """Milieu, colonne, fin pour l'article n° i : le plus proche du sujet au milieu, puis le roulement."""
    milieu = proche(titre)
    trouve = milieu is not None
    suite = [ROULEMENT[(i + j) % len(ROULEMENT)] for j in range(len(ROULEMENT))]
    if not trouve:
        milieu = suite[0]
    reste = [k for k in suite if k != milieu]
    return milieu, trouve, reste[0], reste[1]


# ------------------------------------------------------------------ morceaux
TELECHARGER = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v12M6 11l6 6 6-6M5 20h14"/></svg>'
ROLLING = '<span class="rolling">rolling</span>'


def etiquette(k, sur_image=False):
    d = DOCS[k]
    cls = 'etiq etiq-rex' if d[1] == 'rex' else 'etiq etiq-guide'
    return f'<span class="{cls}{" sur-image" if sur_image else ""}">{"Retour d’expérience" if d[1] == "rex" else "Guide à télécharger"}</span>'


def visuel(k, cls='visuel'):
    d = DOCS[k]
    if d[1] == 'rex':
        return f'<div class="{cls} photo"><img src="{d[2]}" alt="" loading="lazy"></div>'
    return f'<div class="{cls} halo" style="--img:url(\'{d[2]}\')"><img class="couv {d[3]}" src="{d[2]}" alt="" loading="lazy"></div>'


def cobrand(k):
    client = DOCS[k][4]
    return f'<p class="cobrand">{ROLLING}<span aria-hidden="true">×</span><span class="client">{client}</span></p>' if client else ''


def bouton(k):
    rex = DOCS[k][1] == 'rex'
    return f'<a class="cta {"cta-rex" if rex else "cta-guide"}" href="#">{TELECHARGER}{"Télécharger le REX" if rex else "Télécharger le guide"}</a>'


def encart(option, k):
    d = DOCS[k]
    titre = f'<p class="enc-titre">{t(d[0])}</p>'
    if option == 'viseur':
        tc = '00:06:00' if d[1] == 'rex' else '00:12:00'
        return f'''<aside class="enc enc-viseur {d[1]}" aria-label="{H.escape(d[0])}">
  <div class="viseur">{visuel(k, "fond")}<span class="coins" aria-hidden="true"></span><span class="rec" aria-hidden="true">REC</span><span class="tc" aria-hidden="true">{tc}</span>{etiquette(k, True)}</div>
  <div class="enc-corps">{cobrand(k)}{titre}{bouton(k)}</div></aside>'''
    if option == 'affiche':
        return f'''<aside class="enc enc-affiche {d[1]}" aria-label="{H.escape(d[0])}">{visuel(k)}
  <div class="enc-corps">{etiquette(k)}{cobrand(k)}{titre}{bouton(k)}</div></aside>'''
    return f'''<aside class="enc enc-grande {d[1]}" aria-label="{H.escape(d[0])}">{visuel(k, "fond")}
  <div class="plaque">{etiquette(k)}{cobrand(k)}{titre}{bouton(k)}</div></aside>'''


def aujourdhui():
    return f'''<aside class="enc enc-avant" aria-label="L’encart aujourd’hui">
  <img class="mini" src="{DOCS["marketing"][2]}" alt="" loading="lazy">
  <div><p class="label label-violet">À télécharger</p><p class="avant-titre">Le Calendrier Marketing 2027</p>
  <p class="petit">Plus de 110 temps forts, les dates 2027 vérifiées et une vidéo à lancer chaque mois pour faire vivre votre marque toute l’année.</p>
  <p class="petit" style="margin-top:12px">BONUS{N}: Tous vos temps forts 2027 dans votre agenda (fichier .ics disponible au téléchargement).</p></div>
  <a class="bouton" href="#">Télécharger{N}→</a></aside>'''


def lignes(n):
    return '<div class="lignes" aria-hidden="true">' + ''.join('<span></span>' for _ in range(n)) + '</div>'


def article(contenu):
    return f'''<div class="art-page"><div class="art-principal">
  <p class="fil" aria-hidden="true">Blog › Formation en entreprise</p>
  {lignes(4)}<p class="faux-h2">2. Découpez en modules courts.</p>{lignes(3)}
  <div class="zone-enc">{contenu}</div>
  <p class="faux-h2">3. Faites parler vos experts.</p>{lignes(3)}</div>
  <div class="art-cote" aria-hidden="true"><span></span><span></span><span class="haut"></span></div></div>'''


def vues(option, ordi, mobile):
    return f'''<div class="vues">
  <div><p class="vue-nom">Ordinateur · un guide</p><div class="ordi"><div class="ecran">{article(encart(option, ordi))}</div></div></div>
  <div><p class="vue-nom">Mobile (390 px) · un REX</p><div class="telephone"><div class="ecran">{article(encart(option, mobile))}</div></div></div>
</div>'''


def tableau():
    lignes_t = []
    for i, titre in enumerate(ARTICLES):
        m, trouve, c, f = places(i, titre)
        badge = '<span class="badge-sujet">même sujet</span>' if trouve else '<span class="badge-roul">tour de rôle</span>'
        lignes_t.append(f'<tr><th scope="row">{t(titre)}</th><td>{t(DOCS[m][0])} {badge}</td><td>{t(DOCS[c][0])}</td><td>{t(DOCS[f][0])}</td></tr>')
    lignes_t.reverse()   # le plus récent en haut, comme le blog
    return f'''<div class="table-boite" tabindex="0" role="region" aria-label="Documents affichés sur chaque article"><table>
<caption>Tes {len(ARTICLES)} articles, avec R2 (le plus proche du sujet, sinon le tour de rôle)</caption>
<thead><tr><th scope="col">Article</th><th scope="col">Au milieu du texte</th><th scope="col">Dans la colonne</th><th scope="col">En fin d’article</th></tr></thead>
<tbody>{"".join(lignes_t)}</tbody></table></div>'''


def compte():
    vus = {}
    for i, titre in enumerate(ARTICLES):
        for k in places(i, titre)[0:1] + places(i, titre)[2:]:
            vus[k] = vus.get(k, 0) + 1
    return min(vus.values()), max(vus.values()), len(vus)


def compte_r1():
    vus = {}
    for i in range(len(ARTICLES)):
        for j in range(3):
            k = ROULEMENT[(i + j) % len(ROULEMENT)]
            vus[k] = vus.get(k, 0) + 1
    return min(vus.values()), max(vus.values())


def panneau_manuel():
    options = ['Automatique (le plus proche du sujet)', 'Le Calendrier Marketing 2027 (Guide)', 'Le lexique vidéo (Guide)',
               'Un module e-learning noté 4,2/5, livré en moins de 3 mois (REX)', 'Une vidéo pour présenter une nouvelle dirigeante, en 1 semaine (REX)']
    li = ''.join(f'<li class="opt{" choisie" if i == 3 else ""}">{t(o)}</li>' for i, o in enumerate(options))
    return f'''<div class="wp-panneau" aria-hidden="true"><p class="wp-onglets"><span class="actif">Article</span><span>Bloc</span></p>
  <p class="wp-boite">Rolling · Document mis en avant</p>
  <p class="wp-champ-nom">Au milieu de l’article</p>
  <div class="wp-select">{t(options[3])}<span>▾</span></div>
  <ul class="wp-liste">{li}</ul>
  <p class="wp-aide">Laissez «{N}Automatique{N}» pour laisser le thème choisir.</p></div>'''


def schema_places():
    m, _, c, f = 'sncf', None, 'marketing', 'lexique'
    def mini(k, lieu):
        return f'<div class="place"><p class="label">{lieu}</p><div class="place-doc">{visuel(k, "vignette")}<p>{t(DOCS[k][0])}</p></div></div>'
    return f'''<div class="schema"><div class="schema-page" aria-hidden="true">
  <div class="sp-principal"><span class="sp-titre"></span>{lignes(2)}<span class="sp-enc">Au milieu</span>{lignes(3)}<span class="sp-fin">En fin d’article</span></div>
  <div class="sp-cote"><span></span><span class="sp-guide">Colonne</span><span></span></div></div>
  <div class="places">{mini(m, "Au milieu du texte (choisi à la main)")}{mini(c, "Dans la colonne")}{mini(f, "En fin d’article")}</div></div>'''


# ------------------------------------------------------------------ styles
CSS = (ICI.parent / 'blog-conseils' / 'style.css').read_text() + r'''
.reponse { margin-top: 14px; max-width: 100ch; display: grid; gap: 10px; font-size: 15.5px; line-height: 1.55; color: #2E2C3A; }
.constats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin-top: 22px; }
@media (max-width: 900px) { .constats { grid-template-columns: 1fr; } }
.constat { padding: 20px 22px; }
.constat b { display: block; font-family: 'Bricolage Grotesque'; font-size: 19px; letter-spacing: -.02em; margin-bottom: 6px; }
.label-violet { color: #4A2BB8; }
.avant-boite { margin-top: 18px; max-width: 760px; }

/* Page d'article simulée */
.art-page { display: grid; grid-template-columns: minmax(0, 1fr) 210px; gap: 34px; padding: 34px 38px 40px; }
.art-principal { display: flex; flex-direction: column; gap: 16px; min-width: 0; }
.fil { font-size: 12.5px; color: #5F5C6C; }
.lignes { display: grid; gap: 9px; }
.lignes span { height: 9px; border-radius: 6px; background: #E6E2DD; }
.lignes span:last-child { width: 62%; }
.faux-h2 { margin-top: 6px; font-family: 'Bricolage Grotesque'; font-weight: 650; font-size: 24px; letter-spacing: -.03em; }
.art-cote { display: flex; flex-direction: column; gap: 14px; opacity: .55; }
.art-cote span { height: 110px; border-radius: 18px; background: linear-gradient(150deg, #fff, #F3EFEA); box-shadow: inset 0 0 0 1px rgba(15,15,18,.06); }
.art-cote span.haut { height: 170px; background: #1C1730; }
.zone-enc { container-type: inline-size; margin: 8px 0; }
@container (max-width: 560px) { .art-page { grid-template-columns: 1fr; padding: 22px 16px 28px; } .art-page .art-cote { display: none; } }

/* Encart : commun */
.enc { position: relative; isolation: isolate; overflow: hidden; border-radius: 24px; background: #fff; box-shadow: 0 30px 60px -36px rgba(76,48,170,.45), 0 0 0 1px rgba(15,15,18,.06); }
.enc-corps { display: flex; flex-direction: column; align-items: flex-start; justify-content: center; gap: 12px; min-width: 0; }
.enc-titre { font-family: 'Bricolage Grotesque'; font-weight: 650; font-size: 24px; line-height: 1.12; letter-spacing: -.035em; }
.etiq { display: inline-flex; align-items: center; gap: 7px; padding: 5px 11px; border-radius: 999px; font-size: 12px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; }
.etiq::before { content: ''; width: 7px; height: 7px; border-radius: 50%; background: currentColor; }
.etiq-guide { color: #4A2BB8; background: #EDE6FF; }
.etiq-rex { color: #9A3412; background: #FFE6D9; }
.cobrand { display: inline-flex; align-items: center; gap: 8px; font-size: 13px; color: #5F5C6C; }
.rolling { font-family: 'Bricolage Grotesque'; font-weight: 700; font-size: 16px; letter-spacing: -.04em; color: #0F0F12; }
.rolling::before { content: '«\00a0'; color: #5B3BEA; }
.client { font-weight: 800; letter-spacing: .06em; text-transform: uppercase; color: #0F0F12; }
.cta { display: inline-flex; align-items: center; gap: 9px; margin-top: 4px; padding: 13px 22px; border-radius: 999px; font-size: 15px; font-weight: 700; color: #fff; }
.cta .ico { width: 17px; height: 17px; }
.cta-guide { background: #5B3BEA; box-shadow: 0 14px 26px -14px rgba(91,59,234,.8); }
.cta-rex { background: #B8400F; box-shadow: 0 14px 26px -14px rgba(184,64,15,.75); }
.halo { position: relative; isolation: isolate; overflow: hidden; display: grid; place-items: center; background: #EDE6FF; }
.halo::before { content: ''; position: absolute; inset: -25%; z-index: -1; background: var(--img) center / cover; filter: blur(30px) saturate(1.5); opacity: .9; }
.couv { display: block; border-radius: 6px; box-shadow: 0 22px 40px -18px rgba(15,10,36,.6), 0 0 0 1px rgba(255,255,255,.5); }
.photo { position: relative; overflow: hidden; background: #2A2233; }
.photo img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }

/* Option 1 : viseur (comme la page Guides et REX) */
.enc-viseur { display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr); gap: 26px; padding: 12px 28px 12px 12px; align-items: center; }
.viseur { position: relative; isolation: isolate; overflow: hidden; aspect-ratio: 4 / 3; border-radius: 16px; }
.viseur .fond { position: absolute; inset: 0; }
.viseur .couv.h { width: 74%; } .viseur .couv.v { height: 80%; width: auto; }
.coins { position: absolute; inset: 14px; z-index: 2; pointer-events: none;
  background: linear-gradient(#fff, #fff) top left / 20px 2px, linear-gradient(#fff, #fff) top left / 2px 20px,
  linear-gradient(#fff, #fff) top right / 20px 2px, linear-gradient(#fff, #fff) top right / 2px 20px,
  linear-gradient(#fff, #fff) bottom left / 20px 2px, linear-gradient(#fff, #fff) bottom left / 2px 20px,
  linear-gradient(#fff, #fff) bottom right / 20px 2px, linear-gradient(#fff, #fff) bottom right / 2px 20px; background-repeat: no-repeat; opacity: .9; }
.rec, .tc { position: absolute; z-index: 3; top: 22px; display: inline-flex; align-items: center; gap: 6px; padding: 4px 8px; border-radius: 6px; background: rgba(15,10,36,.66); color: #fff; font: 700 11.5px/1 'Hanken Grotesk'; letter-spacing: .06em; font-variant-numeric: tabular-nums; }
.rec { left: 24px; } .tc { right: 24px; }
.rec::before { content: ''; width: 7px; height: 7px; border-radius: 50%; background: #FF3B30; }
.sur-image { position: absolute; z-index: 3; left: 24px; bottom: 22px; box-shadow: 0 8px 18px -10px rgba(15,10,36,.6); }
@container (max-width: 520px) { .enc-viseur { grid-template-columns: 1fr; padding: 10px 10px 22px; gap: 18px; } .enc-viseur .enc-corps { padding: 0 12px; } }

/* Option 2 : affiche */
.enc-affiche { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
.enc-affiche .visuel { min-height: 270px; }
.enc-affiche .couv.h { width: 78%; } .enc-affiche .couv.v { height: 230px; width: auto; }
.enc-affiche .enc-corps { padding: 28px 30px; }
@container (max-width: 520px) { .enc-affiche { grid-template-columns: 1fr; } .enc-affiche .visuel { min-height: 0; aspect-ratio: 16 / 10; } .enc-affiche .enc-corps { padding: 22px 22px 26px; } }

/* Option 3 : grande image + plaque */
.enc-grande { aspect-ratio: 16 / 8; }
.enc-grande .fond { position: absolute; inset: 0; z-index: -1; }
.enc-grande.guide .fond { justify-items: end; padding-right: 7%; }
.enc-grande .couv.h { width: 46%; } .enc-grande .couv.v { height: 84%; width: auto; }
.enc-grande .plaque { position: absolute; left: 18px; bottom: 18px; width: min(56%, 380px); display: flex; flex-direction: column; align-items: flex-start; gap: 11px; padding: 22px 24px; border-radius: 20px; color: #fff; background: rgba(22,14,52,.78); -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px); box-shadow: inset 0 1px 0 rgba(255,255,255,.14); }
.enc-grande .plaque .cobrand, .enc-grande .plaque .rolling, .enc-grande .plaque .client { color: #fff; }
.enc-grande .plaque .rolling::before { color: #C4B5FD; }
.enc-grande .enc-titre { font-size: 22px; }
@container (max-width: 520px) { .enc-grande { aspect-ratio: auto; display: flex; flex-direction: column; } .enc-grande .fond { position: relative; z-index: 0; aspect-ratio: 16 / 10; } .enc-grande.guide .fond { justify-items: center; padding: 0; } .enc-grande .plaque { position: relative; left: auto; bottom: auto; width: auto; margin: -38px 12px 12px; } }

/* Aujourd'hui */
.enc-avant { display: grid; grid-template-columns: 64px minmax(0, 1fr) auto; gap: 18px; align-items: center; padding: 22px 26px; }
@media (max-width: 600px) { .enc-avant { grid-template-columns: 1fr; justify-items: start; } }
.enc-avant .mini { width: 64px; height: 48px; object-fit: cover; border-radius: 10px; }
.avant-titre { margin: 4px 0 8px; font-family: 'Bricolage Grotesque'; font-weight: 650; font-size: 18px; letter-spacing: -.02em; }

/* Roulement */
.roulements { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin-top: 20px; }
@media (max-width: 1000px) { .roulements { grid-template-columns: 1fr; } }
.roul { padding: 24px 24px 22px; display: flex; flex-direction: column; gap: 10px; }
.roul h3 { font-family: 'Bricolage Grotesque'; font-size: 21px; letter-spacing: -.03em; }
.roul ul { display: grid; gap: 6px; font-size: 14.5px; line-height: 1.5; color: #2E2C3A; }
.roul li { padding-left: 20px; position: relative; }
.roul li::before { content: ''; position: absolute; left: 2px; top: .55em; width: 8px; height: 8px; border-radius: 50%; background: #5B3BEA; }
.roul li.moins::before { background: #B8400F; }
.roul.conseil { box-shadow: 0 0 0 2px #5B3BEA, 0 30px 60px -34px rgba(76,48,170,.38); }
.pastille-conseil { align-self: flex-start; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; color: #fff; background: #5B3BEA; }
.pastille-non { align-self: flex-start; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; color: #9A3412; background: #FFE6D9; }
.table-boite { margin-top: 18px; overflow-x: auto; border-radius: 20px; background: #fff; box-shadow: 0 0 0 1px rgba(15,15,18,.08); }
table { width: 100%; min-width: 860px; border-collapse: collapse; font-size: 14px; line-height: 1.4; }
caption { padding: 16px 18px 6px; text-align: left; font-weight: 800; font-size: 14px; color: #4A2BB8; }
th, td { padding: 10px 14px; text-align: left; vertical-align: top; border-top: 1px solid #EFEBE6; }
thead th { font-size: 12px; letter-spacing: .1em; text-transform: uppercase; color: #5F5C6C; }
tbody th { font-weight: 600; width: 34%; }
.badge-sujet, .badge-roul { display: inline-block; margin-left: 4px; padding: 2px 8px; border-radius: 999px; font-size: 11.5px; font-weight: 800; white-space: nowrap; }
.badge-sujet { color: #4A2BB8; background: #EDE6FF; }
.badge-roul { color: #5F5C6C; background: #F1EFEC; }
.manuel { display: grid; grid-template-columns: minmax(0, 1fr) 330px; gap: 28px; align-items: start; margin-top: 22px; }
@media (max-width: 900px) { .manuel { grid-template-columns: 1fr; } }
.wp-panneau { border-radius: 14px; background: #fff; box-shadow: 0 0 0 1px #DCDCDE, 0 20px 40px -30px rgba(0,0,0,.4); font: 13px/1.4 system-ui, sans-serif; color: #1E1E1E; overflow: hidden; }
.wp-onglets { display: flex; gap: 18px; padding: 12px 16px 0; border-bottom: 1px solid #E0E0E0; }
.wp-onglets span { padding-bottom: 10px; } .wp-onglets .actif { box-shadow: inset 0 -3px 0 #3858E9; font-weight: 600; }
.wp-boite { padding: 14px 16px 6px; font-weight: 600; }
.wp-champ-nom { padding: 4px 16px; font-size: 11px; font-weight: 600; text-transform: uppercase; color: #1E1E1E; }
.wp-select { margin: 4px 16px; display: flex; justify-content: space-between; gap: 8px; padding: 8px 10px; border: 1px solid #949494; border-radius: 4px; }
.wp-liste { margin: 0 16px; border: 1px solid #DCDCDE; border-radius: 4px; }
.opt { padding: 6px 10px; } .opt.choisie { background: #EDE6FF; font-weight: 600; }
.wp-aide { padding: 8px 16px 16px; color: #555; font-size: 12px; }

/* Schéma des 3 places */
.schema { display: grid; grid-template-columns: 300px minmax(0, 1fr); gap: 30px; align-items: center; margin-top: 22px; }
@media (max-width: 900px) { .schema { grid-template-columns: 1fr; } }
.schema-page { display: grid; grid-template-columns: 1fr 78px; gap: 14px; padding: 18px; border-radius: 20px; background: #fff; box-shadow: 0 0 0 1px rgba(15,15,18,.08); }
.sp-principal, .sp-cote { display: flex; flex-direction: column; gap: 10px; }
.sp-titre { height: 16px; width: 80%; border-radius: 6px; background: #CFC9C2; }
.sp-cote span { height: 54px; border-radius: 10px; background: #F1EFEC; }
.sp-enc, .sp-fin, .sp-guide { display: grid; place-items: center; height: 50px; border-radius: 12px; font-size: 12px; font-weight: 800; color: #4A2BB8; background: #EDE6FF; border: 1.5px dashed #5B3BEA; }
.sp-cote .sp-guide { height: 76px; background: #EDE6FF; text-align: center; }
.places { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }
@media (max-width: 700px) { .places { grid-template-columns: 1fr; } }
.place { display: flex; flex-direction: column; gap: 8px; }
.place-doc { padding: 8px 8px 14px; border-radius: 18px; background: #fff; box-shadow: 0 0 0 1px rgba(15,15,18,.08); display: flex; flex-direction: column; gap: 10px; }
.place-doc p { padding: 0 6px; font-weight: 700; font-size: 14.5px; line-height: 1.3; }
.vignette { aspect-ratio: 4 / 3; border-radius: 12px; }
.vignette .couv.h { width: 74%; } .vignette .couv.v { height: 82%; width: auto; }
.option-titre { margin-top: 44px; font-family: 'Bricolage Grotesque'; font-size: 22px; letter-spacing: -.03em; }
.option-titre .pastille-conseil { margin-left: 10px; vertical-align: middle; }
'''

TETE = '<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">'
POLICES = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Caveat:wght@500;700&family=Hanken+Grotesk:wght@400;500;600;700;800&display=swap" rel="stylesheet">'

mini, maxi, nb = compte()
sujets = sum(1 for i, a in enumerate(ARTICLES) if places(i, a)[1])
r1 = compte_r1()
html = f'''{TETE}<title>Rolling · Guides et REX dans les articles</title>{POLICES}<style>{CSS}</style></head><body><main class="page">
<header class="intro">
  <h1>Guides et REX dans les articles.</h1>
  <p>{t("Trois retours sur l’encart au milieu du texte : trop de texte, une image trop petite, et toujours le même document. Les documents et les images ci-dessous sont les tiens, tels qu’ils sont publiés aujourd’hui.")}</p>
</header>
<div class="constats">
  <div class="verre constat"><b>Trop de texte.</b><p class="petit">{t("Le résumé est affiché en entier, avec son « BONUS ». Au milieu d’un article, c’est un deuxième texte à lire.")}</p></div>
  <div class="verre constat"><b>Une image de 64 px.</b><p class="petit">{t("La couverture, ce qui donne envie, est réduite à une vignette. On ne voit pas ce qu’on va télécharger.")}</p></div>
  <div class="verre constat"><b>Toujours le même.</b><p class="petit">{t("Le thème prend le dernier guide publié. Aujourd’hui, c’est le Calendrier Marketing 2027, au milieu, dans la colonne et en fin d’article, sur tous les articles.")}</p></div>
</div>
<p class="vue-nom" style="margin-top:28px">Aujourd’hui</p>
<div class="avant-boite">{aujourdhui()}</div>

<h2 class="partie">1 · Le look de l’encart</h2>
<div class="reponse"><p>{t("Dans les trois options : plus de résumé, seulement le type de document, le titre et un bouton plein (violet pour un guide, orange pour un REX). L’image passe au premier plan : la couverture entière sur un fond flou de ses couleurs pour un guide, horizontale ou verticale, et la photo du projet pour un REX, avec « Rolling × » le client quand son logo est renseigné.")}</p>
<p>{t("Le résumé reste sur la page Guides et REX. En mobile, l’image passe au-dessus du texte.")}</p></div>

<h3 class="option-titre">A · Viseur, comme la page Guides et REX<span class="pastille-conseil">Conseil</span></h3>
<p class="desc">{t("La carte de la page Guides et REX, couchée : coins du viseur, REC et temps de lecture sur l’image. Le visiteur la reconnaît d’une page à l’autre, et l’encart reste compact.")}</p>
{vues('viseur', 'marketing', 'sncf')}

<h3 class="option-titre">B · Affiche</h3>
<p class="desc">{t("Une carte coupée en deux : l’image à gauche sur la moitié de la largeur, le texte à droite. La plus sobre des trois.")}</p>
{vues('affiche', 'freelance', 'loreal')}

<h3 class="option-titre">C · Grande image</h3>
<p class="desc">{t("L’image prend toute la largeur de l’article, le titre et le bouton sont posés dessus dans une plaque en verre fumé. La plus visible, mais elle coupe davantage la lecture.")}</p>
{vues('grande', 'lexique', 'veolia')}

<h2 class="partie">2 · Le roulement des documents</h2>
<div class="reponse"><p>{t("Un point à connaître : WP Fastest Cache garde chaque article tout prêt. Un tirage au sort fait par le site resterait donc figé jusqu’au prochain vidage du cache. R1 et R2 choisissent donc un document fixe par article ; R3 fait le tirage dans le navigateur.")}</p>
<p>{t("Dans les trois cas, un même article montre trois documents différents : un au milieu, un dans la colonne, un en fin d’article. Un webinar programmé garde sa place au milieu, comme aujourd’hui.")}</p></div>
<div class="roulements">
  <div class="verre roul"><h3>R1 · Chacun son tour.</h3><p class="petit">{t("Les documents passent à tour de rôle : un guide, un REX, un guide… Le 1er article prend le 1er document, le 2e article le 2e, et ainsi de suite.")}</p>
    <ul><li>{t(f"Tous tes documents sont montrés autant : avec {len(ARTICLES)} articles et {len(DOCS)} documents, chacun apparaît sur {r1[0]} à {r1[1]} articles.")}</li><li>{t("Rien à régler, marche avec le cache.")}</li><li class="moins">{t("Le document n’a pas forcément de lien avec le sujet de l’article.")}</li></ul></div>
  <div class="verre roul conseil"><span class="pastille-conseil">Conseil</span><h3>R2 · Le plus proche du sujet.</h3><p class="petit">{t("Le thème compare le titre de l’article avec le titre de tes documents. S’ils parlent de la même chose (aftermovie, lexique, brief motion design, calendrier…), ce document passe au milieu. Sinon, le tour de rôle de R1 prend le relais. La colonne et la fin d’article suivent toujours le tour de rôle.")}</p>
    <ul><li>{t(f"Le document du milieu parle du même sujet que l’article quand c’est possible : {sujets} articles sur {len(ARTICLES)} aujourd’hui.")}</li><li>{t("Tous les documents restent montrés, grâce au tour de rôle.")}</li><li>{t("Automatique, marche avec le cache.")}</li></ul></div>
  <div class="verre roul"><span class="pastille-non">Déconseillé</span><h3>R3 · Au hasard à chaque visite.</h3><p class="petit">{t("La page contient trois ou quatre documents, et le navigateur en montre un au hasard à chaque visite.")}</p>
    <ul><li>{t("Change à chaque visite, même avec le cache.")}</li><li class="moins">{t("Plus de code dans chaque article, alors que Semrush surveille déjà le rapport texte / HTML.")}</li><li class="moins">{t("Un document hors sujet peut tomber sur n’importe quel article.")}</li></ul></div>
</div>

<h3 class="option-titre">Avec tes articles, R2</h3>
<p class="desc">{t(f"Ce que montrerait chaque article publié aujourd’hui. « Même sujet » : document choisi par le titre. « Tour de rôle » : document suivant de la liste. Au total, chacun de tes {nb} documents apparaît sur {mini} à {maxi} articles.")}</p>
{tableau()}

<h3 class="option-titre">En plus : choisir à la main, article par article</h3>
<div class="manuel"><div class="reponse" style="margin-top:0"><p>{t("Dans l’éditeur WordPress de l’article, un encadré « Rolling · Document mis en avant » dans la colonne de droite. Il propose tes guides et tes REX, avec « (Guide) » ou « (REX) » derrière le titre.")}</p>
<p>{t("Il est réglé sur « Automatique » par défaut : rien à faire sur les articles déjà publiés. Choisis un document quand tu sais lequel va bien, par exemple le REX e-learning SNCF sur l’article « Formation en entreprise », que le titre seul ne relie à aucun document.")}</p>
<p>{t("Ça marche avec R1, R2 et R3 : ton choix passe toujours en premier.")}</p></div>{panneau_manuel()}</div>

<h2 class="partie">3 · Dans un même article : trois documents différents</h2>
<p class="desc">{t("Exemple avec l’article « Formation en entreprise » et le REX SNCF choisi à la main. La colonne garde sa petite carte (elle suit le défilement et doit rester courte), elle prend juste un autre document.")}</p>
{schema_places()}
</main></body></html>'''

(ICI / 'encart-guides.html').write_text(html)
print(ICI / 'encart-guides.html')
