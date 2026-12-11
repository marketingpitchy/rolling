"""Maquette « Pages à compléter » (tour 2) (Guides et REX, Témoignages, Webinars, Replays, Contact, Réalisations).
Lancer : python3 -I maquettes/pages-texte/gen-pages.py (écrit pages-texte.html à côté).
Textes vérifiés contre outils/blocs.py et le site en ligne : aucune phrase reprise d'une autre page."""
import re
from pathlib import Path

ICI = Path(__file__).parent
N = '&nbsp;'
SITE = 'https://www.agence-rolling.fr'


def t(s):
    """Typo française : espace insécable avant ? ! : ; (hors balises)."""
    return re.sub(r' ([?!:;])', N + r'\1', s)


def a(txt, url, cls='lien'):
    return f'<a class="{cls}" href="{SITE}{url}">{t(txt)}</a>'


def entete(tc, titre, chapo):
    return f'''<div class="entete"><span class="timecode">{tc}</span>
  <h2 class="titre t-md">{t(titre)}</h2><p class="chapo-court">{t(chapo)}</p></div>'''


def amorce(nom):
    return f'<div class="amorce" aria-hidden="true"><p>{nom} (existant)</p><div class="barres"><span></span><span></span><span></span></div></div>'


def vues(nom_avant, bloc):
    contenu = amorce(nom_avant) + '<div class="nouveau"><span class="annot annot-bloc">Nouveau bloc</span>' + bloc + '</div>'
    return f'''<div class="vues">
  <div><p class="vue-nom">Ordinateur</p><div class="ordi"><div class="ecran">{contenu}</div></div></div>
  <div><p class="vue-nom">Mobile (390 px)</p><div class="telephone"><div class="ecran">{contenu}</div></div></div>
</div>'''


# ------------------------------------------------------------------ Guides et REX
UP = SITE + '/wp-content/uploads/'
# (titre, type, image) : image = couverture du guide (image à la une), photo du projet pour un REX
DOCS = {
    'cal-marketing': ('Le Calendrier Marketing 2027', 'guide', UP + '2026/12/Couverture@1x-1-300x212.webp'),
    'cal-interne': ('Le Calendrier de la Com’ interne 2027', 'guide', UP + '2026/12/Couverture@1x-300x212.webp'),
    'brief': ('Brief motion design à compléter', 'guide', UP + '2026/11/Votre-brief-motion-design-a-completer-212x300.webp'),
    'lexique': ('Le lexique vidéo', 'guide', UP + '2026/11/Le-lexique-de-la-video-Rolling-1-300x212.webp'),
    'freelance': ('Freelance ou agence vidéo : le comparatif en 1 tableau', 'guide', UP + '2026/11/Freelance-vs-agence-le-comparatif-en-1-tableau-2-212x300.webp'),
    'rex-sncf': ('Un module e-learning noté 4,2/5, livré en moins de 3 mois', 'rex', UP + '2026/11/capture_ecran_extraitSNCF-1-768x429.webp'),
    'rex-mousquetaires': ('3 vidéos témoignages produites en 3 semaines', 'rex', UP + '2026/11/Conversation-dans-un-salon-rustique-chaleureux-768x500.webp'),
}
SITUATIONS = [
    ('Vous préparez votre année.', 'Repérez les temps forts où une vidéo aura le plus d’effet, puis calez vos sujets mois par mois.',
     ['cal-marketing', 'cal-interne'], 'Planifier'),
    ('Vous lancez un projet.', 'Fixez l’objectif, le public et le message avant le premier rendez-vous : vous éviterez bien des allers-retours.',
     ['brief', 'lexique'], 'Cadrer'),
    ('Vous choisissez un prestataire.', 'Freelance ou agence : comparez budget, délais et suivi selon la taille de votre projet.',
     ['freelance'], 'Choisir'),
    ('Vous devez convaincre en interne.', 'Montrez à votre direction ce que d’autres grandes entreprises ont obtenu, chiffres à l’appui.',
     ['rex-sncf', 'rex-mousquetaires'], 'Convaincre'),
]


def docs(cles):
    lignes = []
    for c in cles:
        titre, genre, img = DOCS[c]
        sous = 'Retour d’expérience' if genre == 'rex' else 'Guide · PDF'
        lignes.append(f'''<a class="doc-ligne doc-{genre}" href="{SITE}/guides-video/"><span class="vignette-doc" style="--img:url('{img}')" aria-hidden="true"><img src="{img}" alt="" loading="lazy"></span>
  <span class="doc-texte"><span class="doc-titre">{t(titre)}</span><span class="doc-sous">{sous}</span></span></a>''')
    return '<div class="docs">' + ''.join(lignes) + '</div>'


def guides(variante):
    tete = entete('Par où commencer', 'Quel guide vidéo <em>choisir en premier ?</em>',
                  'Chaque document répond à un moment précis d’un projet vidéo. Trouvez le vôtre en dix secondes.')
    if variante == 'A':
        corps = '<ul class="grille-4">' + ''.join(f'''<li class="verre situation"><span class="label">Situation 0{i}</span>
  <h3 class="titre t-xs">{t(h)}</h3><p class="petit">{t(p)}</p>{docs(d)}</li>''' for i, (h, p, d, _) in enumerate(SITUATIONS, 1)) + '</ul>'
    else:
        corps = '<ol class="frise">' + ''.join(f'''<li class="etape"><span class="clip" aria-hidden="true">{c}</span><span class="tc">0{i}:00</span>
  <h3 class="titre t-xs">{t(h)}</h3><p class="petit">{t(p)}</p>{docs(d)}</li>''' for i, (h, p, d, c) in enumerate(SITUATIONS, 1)) + '</ol>'
    pied = f'<div class="pied-regles"><p class="petit">Votre cas n’est pas dans la liste{N}? Posons-le à plat ensemble.</p>{a("Réserver un échange", "/contact/", "bouton")}</div>'
    return f'<section class="bloc">{tete}{corps}{pied}</section>'


# ------------------------------------------------------------------ Témoignages
SECTEURS = [
    ('Transport', 'SNCF', 'Former des milliers de managers avec un module e-learning, sans s’écarter d’une charte très stricte.', 'Lire le cas SNCF', '/temoignages/module-e-learning-scorm-pour-sncf/'),
    ('Distribution', 'Groupement Mousquetaires, Fnac Darty', 'Donner la parole aux équipes de terrain et faire revivre les grands rendez-vous internes.', 'Lire le cas Mousquetaires', '/temoignages/3-videos-temoignages-produites-en-3-semaines/'),
    ('Beauté', 'L’Oréal', 'Respecter l’univers de chaque marque du groupe, même quand le délai se compte en jours.', 'Lire le cas L’Oréal', '/temoignages/4-capsules-de-marque-livrees-en-deux-semaines-pour-un-live-interne/'),
    ('Environnement', 'Veolia', 'Présenter une nouvelle dirigeante à des équipes réparties dans le monde entier.', 'Lire le cas Veolia', '/temoignages/une-video-corporate-de-prise-de-poste-livree-en-une-semaine/'),
    ('Assurance', 'Groupama', 'Rendre une expertise lisible par tous : économie, marchés, conseils, en quelques minutes.', 'Voir la vidéo Groupama', '/realisations/groupama-interview-dexpert-economie/'),
    ('Sport', '[Nom du client]', 'Faire vivre une compétition sur les réseaux sociaux, match après match.', 'Voir la réalisation', '/realisations/promouvoir-les-matchs-et-valoriser-les-competitions-en-video/'),
]


def temoignages(variante):
    tete = entete('Leurs secteurs', 'Des projets vidéo <em>dans chaque secteur.</em>',
                  'Grands groupes et ETI nous confient des projets très différents. Voici ce que nous faisons pour chacun.')
    if variante == 'A':
        corps = '<ul class="grille-3">' + ''.join(f'''<li class="verre secteur"><span class="pastille-secteur">{s}</span>
  <h3 class="titre t-xs">{t(c)}</h3><p class="petit">{t(p)}</p>{a(l, u)}</li>''' for s, c, p, l, u in SECTEURS) + '</ul>'
    else:
        corps = '<ul class="verre rangs">' + ''.join(f'''<li class="rang"><h3 class="titre">{s}<span class="clients">{t(c)}</span></h3>
  <p class="petit">{t(p)}</p>{a(l, u)}</li>''' for s, c, p, l, u in SECTEURS) + '</ul>'
    return f'<section class="bloc">{tete}{corps}</section>'


# ------------------------------------------------------------------ Webinars
MOMENTS = [
    ('00:00', 'Intro.', 'Le sujet du jour, les intervenants et ce que vous allez retenir.'),
    ('03:00', 'Inspirations &amp; bonnes pratiques.', 'Des vidéos qui ont marché chez d’autres entreprises, et ce que vos équipes peuvent en reprendre.'),
    ('20:00', 'Rolling.', 'Quelques minutes pour voir comment notre agence vidéo produit ce type de vidéos pour ses clients.'),
    ('24:00', 'Q&amp;A.', 'Vos questions, au micro ou par écrit. Nos intervenants répondent en direct.'),
]
THEMES = [
    ('IA & vidéo', 'Ce que l’IA change dans la production et dans la visibilité de vos vidéos.'),
    ('Communication interne', 'Faire passer les messages de la direction, des RH et des projets.'),
    ('Formation', 'Des modules courts que vos équipes suivent jusqu’au bout.'),
    ('Marketing', 'Lancements, réseaux sociaux, salons : plus de vidéos, plus souvent.'),
]


def webinars():
    tete = entete('Le déroulé', 'Comment se passe <em>un webinar Rolling.</em>',
                  'Trente minutes construites comme un épisode : peu de théorie, beaucoup d’exemples. [Minutage à confirmer]')
    corps = '<ol class="deroule">' + ''.join(f'''<li class="verre moment"><span class="tc-pilule">{tc}</span>
  <h3 class="titre t-xs">{t(h)}</h3><p class="petit">{t(p)}</p></li>''' for tc, h, p in MOMENTS) + '</ol>'
    themes = '<h3 class="sous-titre">Nos thèmes de webinars.</h3><ul class="themes">' + ''.join(
        f'<li class="theme"><span class="label">{x}</span><p class="petit">{t(p)}</p></li>' for x, p in THEMES) + '</ul>'
    return f'<section class="bloc">{tete}{corps}{themes}</section>'


# ------------------------------------------------------------------ Replays
PROGRAMME = ['Pourquoi les IA citent de plus en plus de vidéos',
             'Ce qu’elles lisent : titre, transcription, chapitres',
             'Trois actions à lancer cette semaine']


def replay_actuel():
    return f'''<div><p class="vue-nom">Aujourd’hui</p><div class="carte-replay"><div class="vignette"><span class="duree">30:00</span></div>
  <div class="corps-replay"><span class="label">3 décembre 2026</span><h3 class="titre t-xs">Multipliez par 4 votre visibilité sur les IA grâce à la vidéo</h3>
  <a class="bouton-violet" href="#">Voir le replay</a><p class="sous">30 min · avec Constance et Valentin</p></div></div></div>'''


def replay_une():
    coches = ''.join(f'<li>{t(x)}</li>' for x in PROGRAMME)
    carte = f'''<article class="replay-une"><div class="vignette"><span class="duree">30:00</span></div>
  <div class="corps-replay"><span class="etiquette-une">Dernier replay</span><span class="label">IA &amp; vidéo · 3 décembre 2026</span>
  <h3 class="titre t-sm">Multipliez par 4 votre visibilité sur les IA grâce à la vidéo</h3>
  <p class="petit">{t('<span class="ex">[Exemple]</span> Les moteurs de réponse citent les marques qui publient des vidéos bien décrites. Ce replay montre comment en profiter, avec des exemples concrets.')}</p>
  <p class="label">Au programme <span class="ex">[exemple]</span></p><ul class="coches">{coches}</ul>
  <a class="bouton-violet" href="#">Voir le replay</a><p class="sous">30 min · avec Constance et Valentin</p></div></article>'''
    return f'<div><p class="vue-nom">Proposé : le dernier replay en grand, avec son programme (ordinateur)</p><div class="ecran" style="padding:28px">{carte}</div></div>'


def replay_mobile():
    coches = ''.join(f'<li>{t(x)}</li>' for x in PROGRAMME)
    return f'''<div class="telephone" style="margin-top:24px"><div class="ecran" style="padding:24px 16px"><article class="replay-une"><div class="vignette"><span class="duree">30:00</span></div>
  <div class="corps-replay"><span class="etiquette-une">Dernier replay</span><span class="label">IA &amp; vidéo · 3 décembre 2026</span>
  <h3 class="titre t-sm">Multipliez par 4 votre visibilité sur les IA grâce à la vidéo</h3>
  <p class="label">Au programme <span class="ex">[exemple]</span></p><ul class="coches">{coches}</ul>
  <a class="bouton-violet" href="#">Voir le replay</a><p class="sous">30 min · avec Constance et Valentin</p></div></article></div></div>'''


# ------------------------------------------------------------------ Contact
DEMANDES = [
    ('Vous êtes motion designer, cadreur ou monteur ?', 'Notre réseau de talents s’agrandit. Envoyez-nous votre bande démo et vos disponibilités.', 'Envoyer ma candidature', '[adresse à confirmer]'),
    ('Vous utilisez déjà Pitchy ?', 'Pour une question sur la plateforme, votre compte ou votre abonnement, l’équipe Pitchy vous répond directement.', 'Contacter Pitchy', '[lien à confirmer]'),
    ('Un projet en cours avec nous ?', 'Votre chef de projet reste votre contact direct. Écrivez-lui, ou à l’équipe si vous ne savez pas à qui vous adresser.', 'Écrire à l’équipe', 'contact@agence-rolling.fr'),
    ('Presse, partenariat, événement ?', 'Une interview, une intervention, un projet commun : écrivez-nous, nous revenons vers vous rapidement.', 'Nous écrire', '[adresse à confirmer]'),
]
PERSONNES = [
    ('M', 'Marion', 'Responsable Agence vidéo', 'Je fais le point avec vous sur vos contenus et vos priorités, puis je reste votre contact toute l’année.'),
    ('T', 'Thomas', 'Directeur Artistique', 'Je vous montre des vidéos de votre métier et je vous propose les premiers sujets à produire.'),
]


def contact(variante):
    if variante == 'A':
        tete = entete('Autres demandes', 'Une autre demande ? <em>Le bon contact, directement.</em>',
                      'Le calendrier sert aux nouveaux projets. Pour tout le reste, voici à qui écrire.')
        corps = '<ul class="grille-4">' + ''.join(f'''<li class="verre situation demande"><h3 class="titre t-xs">{t(h)}</h3><p class="petit">{t(p)}</p>
  <p class="contact-demande"><a class="lien" href="#">{t(l)}</a><span class="adresse">{a_}</span></p></li>''' for h, p, l, a_ in DEMANDES) + '</ul>'
    else:
        tete = entete('Qui vous répond', 'Les personnes <em>que vous allez rencontrer.</em>',
                      'Vous échangez avec l’équipe qui suivra vos vidéos, pas avec un intermédiaire. [Noms et phrases à confirmer]')
        corps = '<ul class="personnes">' + ''.join(f'''<li class="verre personne"><span class="initiale" aria-hidden="true">{i}</span>
  <div><h3 class="titre t-xs">{n}</h3><p class="label">{p}</p><p class="citation-perso">«{N}{t(c)}{N}»</p></div></li>''' for i, n, p, c in PERSONNES) + '</ul>'
    return f'<section class="bloc">{tete}{corps}</section>'


# ------------------------------------------------------------------ Réalisations
# (format, texte du format, article choisi : titre, minutes, image) ; None = aucun article choisi
TYPES = [
    ('Vidéo corporate', 'Présenter votre entreprise, un dirigeant ou un projet, en interne comme en externe.',
     ('Quelles vidéos corporate créer en priorité ? Les 7 formats les plus utiles', 12, UP + '2026/11/Video-corporate-300x195.webp')),
    ('Aftermovie', 'Prolonger un événement et donner envie d’y revenir l’année suivante.',
     ('C’est quoi un aftermovie : 5 raisons d’en réaliser un pour votre événement ?', 9, UP + '2026/12/video-5-768x576.webp')),
    ('Vidéo événementielle', 'Annoncer, couvrir puis résumer vos temps forts, du teaser au bilan.',
     ('Comment réussir sa vidéo événementielle ? Les 7 étapes, de la préparation à la diffusion', 12, UP + '2026/11/close-up-man-holding-camera-768x512.webp')),
    ('Motion design', 'Expliquer une idée complexe en une minute, sans tournage.',
     ('Agence motion design : comment faire passer votre message grâce à l’animation ?', 9, UP + '2026/11/unnamed-300x224.webp')),
    ('Vidéo rétrospective', 'Raconter une année entière en trois minutes.',
     ('Vidéo rétrospective : comment raconter une année en 3 minutes ?', 12, UP + '2026/11/colleagues-celebrating-christmas-party-office-smiling-giving-presents-768x512.webp')),
    ('Module e-learning', 'Former vos équipes avec des modules courts, suivis jusqu’au bout.', None),
]


def realisations():
    tete = entete('Nos formats', 'Les vidéos <em>que nous produisons.</em>',
                  'Six formats qui reviennent dans nos projets. Pour chacun, un article du blog explique quand l’utiliser.')
    cartes = []
    for h, p, art in TYPES:
        if art:
            titre, minutes, img = art
            haut = f'<div class="image-article"><img src="{img}" alt="" loading="lazy"><span class="duree-article">{minutes} min</span></div>'
            bas = f'<a class="article-lie" href="#"><span class="label">Notre article</span><span class="titre-article">{t(titre)}</span></a>'
        else:
            haut = '<div class="image-article sans-article" aria-hidden="true"></div>'
            bas = '<p class="annot annot-carte">Aucun article choisi : pas de lien, le texte reste</p>'
        cartes.append(f'''<li class="verre format">{haut}<div class="corps-format"><span class="label">Format</span>
  <h3 class="titre t-xs">{h}</h3><p class="petit">{t(p)}</p>{bas}</div></li>''')
    return f'<section class="bloc">{tete}<ul class="grille-3 grille-formats">{"".join(cartes)}</ul></section>'


# ------------------------------------------------------------------ Tour 3 : thèmes des webinars
CLES_THEMES = ['ia', 'interne', 'formation', 'marketing']
ICONES = {
    'ia': '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M18.5 15.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z"/>',
    'interne': '<path d="M4 5h11a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H10l-4 3.5V15H4a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z"/><path d="M20 9a1.5 1.5 0 0 1 2 1.5V16a1.5 1.5 0 0 1-1.5 1.5H20V20l-3-2.5"/>',
    'formation': '<path d="M2 6c3.3-1.2 6.7-1.2 10 1 3.3-2.2 6.7-2.2 10-1v12.5c-3.3-1.2-6.7-1.2-10 1-3.3-2.2-6.7-2.2-10-1z"/><path d="M12 7v12.5"/>',
    'marketing': '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
}


def icone(c):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONES[c]}</svg>'


def themes(v):
    titre = '<h3 class="sous-titre">Nos thèmes de webinars.</h3>'
    elems = list(zip(CLES_THEMES, THEMES))
    if v == 'A':
        corps = '<ul class="themes-v v-a">' + ''.join(f'''<li class="verre theme-a"><span class="picto-theme{' picto-peche' if i % 2 else ''}">{icone(c)}</span>
  <div class="texte-theme"><h4 class="titre t-xs">{t(x.replace('&', '&amp;'))}</h4><p class="petit">{t(p)}</p></div></li>'''
                                                     for i, (c, (x, p)) in enumerate(elems)) + '</ul>'
    elif v == 'B':
        corps = '<ul class="themes-v v-b">' + ''.join(f'''<li class="verre theme-b"><div class="ecran-theme ecran-{c}">
  <div class="haut-ecran"><span class="ch">CH 0{i}</span>{icone(c)}</div><h4 class="nom-ecran">{t(x.replace('&', '&amp;'))}</h4></div>
  <p class="petit">{t(p)}</p></li>''' for i, (c, (x, p)) in enumerate(elems, 1)) + '</ul>'
    else:
        corps = '<ol class="verre rangs-themes">' + ''.join(f'''<li class="rang-theme"><span class="num-theme" aria-hidden="true">0{i}</span>
  <h4 class="titre nom-rang"><em>{t(x.replace('&', '&amp;'))}</em></h4><p class="petit">{t(p)}</p></li>''' for i, (c, (x, p)) in enumerate(elems, 1)) + '</ol>'
    return f'<section class="bloc bloc-themes">{titre}{corps}</section>'


# ------------------------------------------------------------------ Tour 3 : choix des guides dans Elementor
def panneau_guides():
    choisis = ['cal-marketing', 'cal-interne']
    lignes = []
    for n, c in enumerate(choisis):
        ouvert = n == 0
        lignes.append(f'''<li class="ligne-rep{' ouverte' if ouvert else ''}"><span class="poignee" aria-hidden="true"></span><span class="nom-ligne">{t(DOCS[c][0])}</span><span class="chevron" aria-hidden="true"></span></li>''')
        if ouvert:
            options = ''.join(f'''<li class="option{' choisie' if k == c else ''}">{t(DOCS[k][0])}{'<span class="tag-rex">REX</span>' if DOCS[k][1] == 'rex' else ''}</li>''' for k in DOCS)
            lignes.append(f'''<li class="champ-ligne"><span class="libelle-el">Document</span><span class="select-el">{t(DOCS[c][0])}</span>
  <div class="liste-el"><span class="recherche-el">Rechercher un guide ou un REX…</span><ul>{options}</ul></div></li>''')
    return f'''<figure class="panneau-el">
  <div class="tete-el"><b>Modifier Rolling · Liste</b></div>
  <div class="onglets-el"><span class="actif">Contenu</span><span>Style</span><span>Avancé</span></div>
  <div class="corps-el">
    <p class="section-el">Contenus</p>
    <div class="champ-el"><span class="libelle-el">Type de contenu</span><span class="select-el">Guides et REX</span></div>
    <div class="champ-el"><span class="libelle-el">Documents choisis</span><ul class="rep-el">{"".join(lignes)}</ul>
    <span class="ajout-el">+ Ajouter un document</span></div>
    <div class="champ-el"><span class="libelle-el">Carte</span><span class="select-el">Ligne (petite couverture)</span></div>
  </div>
  <figcaption>Illustration du panneau d’Elementor (situation 01).</figcaption>
</figure>'''


def demo_choix():
    h, p, d, _ = SITUATIONS[0]
    carte = f'''<div class="verre situation carte-demo"><span class="label">Situation 01</span>
  <h3 class="titre t-xs">{t(h)}</h3><p class="petit">{t(p)}</p>{docs(d)}</div>'''
    return f'''<div class="demo-choix">{panneau_guides()}<p class="fleche-demo" aria-hidden="true">sur la page</p>{carte}</div>'''


CSS = (ICI.parent / 'blog-conseils' / 'style.css').read_text() + (ICI / 'style-pages.css').read_text()

html = f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rolling · Pages à compléter (tour 2)</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Caveat:wght@500;700&family=Hanken+Grotesk:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><main class="page">
<header class="intro">
  <h1>Pages à compléter, tour 2</h1>
  <p>Tes retours appliqués{N}: couvertures des guides, version dynamique des formats (Réalisations), ton déroulé des webinars, deux nouvelles idées pour Contact. Témoignages (B) et Replays sont rappelés tels quels. Les images viennent de ton site en ligne.</p>
</header>

<h2 class="partie">1 · Guides et REX{N}: les vraies couvertures</h2>
<div class="reponse"><p><b>Image d’aperçu = la couverture du guide</b> (son image à la une), comme sur les cartes de la page. Pour un REX{N}: la photo du projet, avec «{N}Retour d’expérience{N}» en pêche.</p>
<p>C’est dynamique{N}: dans Elementor, chaque situation a une liste déroulante de tes guides. Couverture, titre et lien HubSpot sont lus dans le guide. Un guide dépublié disparaît tout seul de la carte{N}; le texte de la situation reste.</p></div>
<h3 class="vue-nom" style="margin-top:22px">A · Quatre cartes en verre (conseil)</h3>
{vues('Liste des guides et REX', guides('A'))}
<h3 class="vue-nom" style="margin-top:40px">B · Frise de montage</h3>
{vues('Liste des guides et REX', guides('B'))}

<h2 class="partie">2 · Réalisations{N}: version dynamique</h2>
<div class="reponse"><p><b>Oui{N}: chaque format est relié à un article choisi dans Elementor</b> (liste déroulante de tes articles). L’image, le titre, le temps de lecture et le lien sont lus dans l’article{N}: s’il change, la carte suit{N}; s’il est dépublié, la partie article disparaît et le texte du format reste. L’image de l’article remplace le bouton lecture répété.</p>
<p>Tout automatique (le dernier article d’une catégorie){N}: pas possible proprement aujourd’hui, ton blog n’a que 2 catégories («{N}Production vidéo{N}», «{N}Vidéo pour entreprise{N}»). Possible plus tard avec une étiquette par format (Aftermovie, Motion design…){N}: le dernier article de l’étiquette s’afficherait seul.</p></div>
{vues('Mur des réalisations', realisations())}

<h2 class="partie">3 · Webinars{N}: ton déroulé</h2>
<p class="desc">Intro, Inspirations &amp; bonnes pratiques, Rolling, Q&amp;A. Les phrases sont nouvelles (rien de repris de la FAQ). Minutage à confirmer.</p>
{vues('Prochain webinar', webinars())}

<h2 class="partie">4 · Contact{N}: deux autres idées</h2>
<div class="reponse"><p><b>A · «{N}Une autre demande{N}?{N}» (conseil)</b>{N}: sous la FAQ de l’échange, les demandes qui ne sont pas un nouveau projet (candidatures, clients Pitchy, projet en cours, presse). Utile aux visiteurs, et le calendrier reste réservé aux vrais projets. Aucun texte repris ailleurs. Adresses à confirmer.</p>
<p><b>B · «{N}Les personnes que vous allez rencontrer{N}»</b>{N}: 2 personnes de l’équipe, en une phrase chacune. Plus chaleureux, mais la question de FAQ «{N}Qui sera présent de votre côté{N}?{N}» ferait doublon (à retirer si B).</p>
<p>Au passage{N}: l’intro de ta page Contact dit encore «{N}Vous repartez avec une feuille de route vidéo et les 3 premières vidéos à produire{N}». À changer{N}?</p></div>
<h3 class="vue-nom" style="margin-top:22px">A · Une autre demande ? (conseil)</h3>
{vues('FAQ de l’échange', contact('A'))}
<h3 class="vue-nom" style="margin-top:40px">B · Qui vous répond</h3>
{vues('Échange et calendrier', contact('B'))}

<h2 class="partie">Rappel · Témoignages (B validé) et Replays (validé)</h2>
{vues('Mur des témoignages', temoignages('B'))}
<div class="duo" style="margin-top:28px">{replay_actuel()}{replay_une()}</div>
</main></body></html>'''

(ICI / 'pages-texte.html').write_text(html)
print(ICI / 'pages-texte.html')

# ------------------------------------------------------------------ Tour 3
TETE = html.split('<title>')[0]
POLICES = html.split('</title>')[1].split('<style>')[0]
html3 = f'''{TETE}<title>Rolling · Pages à compléter (tour 3)</title>{POLICES}<style>{CSS}</style></head><body><main class="page">
<header class="intro">
  <h1>Pages à compléter, tour 3</h1>
  <p>Validé{N}: Réalisations (formats reliés à un article), Webinars (ton déroulé), Contact A («{N}Une autre demande{N}?{N}»), Témoignages B, Replays. Reste ici{N}: les thèmes des webinars, et le choix des guides.</p>
</header>

<h2 class="partie">1 · Webinars{N}: des thèmes mieux présentés</h2>
<p class="desc">Mêmes 4 thèmes et mêmes phrases, sous le déroulé validé. Rien à saisir de plus{N}: ce sont des éléments Elementor (texte modifiable, thème ajouté ou retiré à la main). Aucune image{N}: pictos et écrans dessinés en CSS.</p>
<h3 class="vue-nom" style="margin-top:22px">A · Pictos en verre (violet et pêche, comme le bloc Ressources)</h3>
{vues('Le déroulé (validé)', themes('A'))}
<h3 class="vue-nom" style="margin-top:40px">B · Petits écrans, un par thème (conseil)</h3>
{vues('Le déroulé (validé)', themes('B'))}
<h3 class="vue-nom" style="margin-top:40px">C · Rangées, nom du thème en grand</h3>
{vues('Le déroulé (validé)', themes('C'))}

<h2 class="partie">2 · Guides et REX{N}: c’est vous qui choisissez</h2>
<div class="reponse"><p><b>Oui, document par document.</b> Chaque situation contient une liste réglée sur «{N}Guides et REX{N}». Dans «{N}Documents choisis{N}», une ligne = un document{N}: vous l’ajoutez, le retirez ou le glissez (l’ordre des lignes = l’ordre sur la page).</p>
<p>La liste déroulante propose tous vos guides et REX publiés, avec recherche. Autant de documents que vous voulez (1 à 3 conseillé). Un document dépublié disparaît de la carte, le texte de la situation reste.</p></div>
{demo_choix()}
</main></body></html>'''

(ICI / 'pages-texte-3.html').write_text(html3)
print(ICI / 'pages-texte-3.html')

# ------------------------------------------------------------------ Tour 4 : situations rééquilibrées + formats liés à un guide / REX
from urllib.parse import quote as _q
U2 = SITE + '/wp-content/uploads/2026/'
# clé : (titre, genre, petite image, grande image)
DOCS4 = {
    'cal-interne': ('Le Calendrier de la Com’ interne 2027', 'guide', U2 + '12/Couverture@1x-300x212.webp', U2 + '12/Couverture@1x-768x544.webp'),
    'cal-marketing': ('Le Calendrier Marketing 2027', 'guide', U2 + '12/Couverture@1x-1-300x212.webp', U2 + '12/Couverture@1x-1-768x544.webp'),
    'brief': ('Brief motion design à compléter', 'guide', U2 + '11/Votre-brief-motion-design-a-completer-212x300.webp', U2 + '11/Votre-brief-motion-design-a-completer-768x1089.webp'),
    'aftermovie': ('La recette d’un aftermovie réussi', 'guide', U2 + '11/La-recette-dun-aftermovie-reussi-Rolling-212x300.webp', U2 + '11/La-recette-dun-aftermovie-reussi-Rolling-768x1086.webp'),
    'entreprise': ('Le guide de la vidéo d’entreprise', 'guide', U2 + '11/' + _q('Guide-pratique-Rolling-–-Video-dentreprise-212x300.webp'), U2 + '11/' + _q('Guide-pratique-Rolling-–-Video-dentreprise-768x1089.webp')),
    'freelance': ('Freelance ou agence vidéo : le comparatif en 1 tableau', 'guide', U2 + '11/Freelance-vs-agence-le-comparatif-en-1-tableau-2-212x300.webp', U2 + '11/Freelance-vs-agence-le-comparatif-en-1-tableau-2-768x1086.webp'),
    'rex-mousquetaires': ('3 vidéos témoignages produites en 3 semaines', 'rex', U2 + '11/Conversation-dans-un-salon-rustique-chaleureux-300x195.webp', U2 + '11/Conversation-dans-un-salon-rustique-chaleureux-768x500.webp'),
    'rex-loreal': ('4 capsules vidéo pour 4 marques, livrées en 2 semaines', 'rex', U2 + '11/capture-ecran-extrait-LOreal-IT-Cosmetics-300x168.webp', U2 + '11/capture-ecran-extrait-LOreal-IT-Cosmetics-768x430.webp'),
    'rex-sncf': ('Un module e-learning noté 4,2/5, livré en moins de 3 mois', 'rex', U2 + '11/capture_ecran_extraitSNCF-1-300x168.webp', U2 + '11/capture_ecran_extraitSNCF-1-768x429.webp'),
    'rex-veolia': ('Une vidéo pour présenter une nouvelle dirigeante, en 1 semaine', 'rex', U2 + '11/capture_ecran_extraitVEOLIA-300x168.webp', U2 + '11/capture_ecran_extraitVEOLIA-768x429.webp'),
}
# Ta page telle qu'elle est remplie aujourd'hui (2, 3, 1 et 4 documents)
SITUATIONS4 = [(h, p, d) for (h, p, _, _), d in zip(SITUATIONS, [
    ['cal-interne', 'cal-marketing'], ['brief', 'aftermovie', 'entreprise'], ['freelance'],
    ['rex-mousquetaires', 'rex-loreal', 'rex-sncf', 'rex-veolia']])]


def sous_doc(genre):
    return 'Retour d’expérience' if genre == 'rex' else 'Guide · PDF'


def lignes4(cles):
    out = []
    for c in cles:
        titre, genre, img, _ = DOCS4[c]
        out.append(f'''<a class="doc-ligne doc-{genre}" href="#"><span class="vignette-doc" style="--img:url('{img}')" aria-hidden="true"><img src="{img}" alt="" loading="lazy"></span>
  <span class="doc-texte"><span class="doc-titre">{t(titre)}</span><span class="doc-sous">{sous_doc(genre)}</span></span></a>''')
    return ''.join(out)


def nb_docs(cles):
    n = len(cles)
    rex = all(DOCS4[c][1] == 'rex' for c in cles)
    nom = ('REX' if rex else 'document') + ('s' if n > 1 and not rex else '')
    return f'{n} {nom}'


def tete_guides():
    return entete('Par où commencer', 'Quel guide vidéo <em>choisir en premier ?</em>',
                  'Chaque document répond à un moment précis d’un projet vidéo. Trouvez le vôtre en dix secondes.')


def pied_guides():
    return f'<div class="pied-regles"><p class="petit">Votre cas n’est pas dans la liste{N}? Posons-le à plat ensemble.</p>{a("Réserver un échange", "/contact/", "bouton")}</div>'


def guides4(v):
    if v == 'A':
        corps = '<div class="verre rangs-situations">' + ''.join(f'''<div class="rang-situation"><div class="tete-situation"><span class="label">Situation 0{i}</span>
  <h3 class="titre t-xs">{t(h)}</h3><p class="petit">{t(p)}</p></div><div class="docs-plats">{lignes4(d)}</div></div>''' for i, (h, p, d) in enumerate(SITUATIONS4, 1)) + '</div>'
    elif v == 'B':
        onglets = ''.join(f'''<button type="button" role="tab" class="onglet-situation" aria-selected="{'true' if i == 1 else 'false'}" tabindex="{0 if i == 1 else -1}"><span class="num">0{i}</span><span class="nom">{t(h)}</span><span class="nb">{nb_docs(d)}</span></button>''' for i, (h, p, d) in enumerate(SITUATIONS4, 1))
        panneaux = ''
        for i, (h, p, d) in enumerate(SITUATIONS4, 1):
            tuiles = ''
            for c in d:
                titre, genre, petit, grand = DOCS4[c]
                img = grand if genre == 'rex' else petit
                tuiles += f'''<li><a class="tuile-doc doc-{genre}" href="#"><span class="couv-tuile" style="--img:url('{petit}')" aria-hidden="true"><img src="{img}" alt="" loading="lazy"></span>
  <span class="doc-titre">{t(titre)}</span><span class="doc-sous">{sous_doc(genre)}</span></a></li>'''
            panneaux += f'''<div class="verre panneau-situation" role="tabpanel"{'' if i == 1 else ' hidden'}><p class="phrase">{t(p)}</p><ul class="tuiles-docs">{tuiles}</ul></div>'''
        corps = f'<div class="onglets-situations"><div class="liste-situations" role="tablist" aria-label="Votre situation">{onglets}</div>{panneaux}</div>'
    else:
        cartes = ''
        for i, (h, p, d) in enumerate(SITUATIONS4, 1):
            visibles, autres = d[:2], d[2:]
            plus = ''
            if autres:
                rex = all(DOCS4[c][1] == 'rex' for c in autres)
                nom = ('autre REX' if rex else 'autre document') if len(autres) == 1 else ('autres REX' if rex else 'autres documents')
                plus = f'<details class="plus-docs"><summary>+ {len(autres)} {nom}</summary><div class="docs docs-plats">{lignes4(autres)}</div></details>'
            cartes += f'''<li class="verre situation"><span class="label">Situation 0{i}</span>
  <h3 class="titre t-xs">{t(h)}</h3><p class="petit">{t(p)}</p><div class="docs docs-plats">{lignes4(visibles)}{plus}</div></li>'''
        corps = f'<ul class="grille-4 cartes-alignees">{cartes}</ul>'
    return f'<section class="bloc">{tete_guides()}{corps}{pied_guides()}</section>'


# Formats de la page Réalisations : un article, un guide ou un REX
FORMATS4 = [
    (TYPES[0][0], TYPES[0][1], ('article', TYPES[0][2])),
    ('Aftermovie', 'Prolonger un événement et donner envie d’y revenir l’année suivante.', ('guide', 'aftermovie')),
    ('Vidéo événementielle', 'Annoncer, couvrir puis résumer vos temps forts, du teaser au bilan.', ('article', TYPES[2][2])),
    ('Motion design', 'Expliquer une idée complexe en une minute, sans tournage.', ('guide', 'brief')),
    ('Vidéo rétrospective', 'Raconter une année entière en trois minutes.', ('article', TYPES[4][2])),
    ('Module e-learning', 'Former vos équipes avec des modules courts, suivis jusqu’au bout.', ('rex', 'rex-sncf')),
]


def carte_format4(h, p, lien):
    genre, val = lien
    if genre == 'article':
        titre, minutes, img = val
        haut = f'<div class="image-article"><img src="{img}" alt="" loading="lazy"><span class="duree-article">{minutes} min</span></div>'
        bas = f'<a class="article-lie" href="#"><span class="label">Notre article</span><span class="titre-article">{t(titre)}</span></a>'
        cls = 'format-article'
    elif genre == 'guide':
        titre, _, petit, grand = DOCS4[val]
        haut = f'''<div class="image-article image-guide" style="--img:url('{petit}')"><img src="{grand}" alt="" loading="lazy"><span class="duree-article">PDF</span></div>'''
        bas = f'<a class="article-lie lie-guide" href="#"><span class="label">Notre guide à télécharger</span><span class="titre-article">{t(titre)}</span></a>'
        cls = 'format-guide'
    else:
        titre, _, petit, grand = DOCS4[val]
        haut = f'<div class="image-article"><img src="{grand}" alt="" loading="lazy"><span class="etiquette-rex">REX</span></div>'
        bas = f'<a class="article-lie lie-rex" href="#"><span class="label">Retour d’expérience</span><span class="titre-article">{t(titre)}</span></a>'
        cls = 'format-rex'
    return f'''<li class="verre format {cls}">{haut}<div class="corps-format"><span class="label">Format</span>
  <h3 class="titre t-xs">{t(h)}</h3><p class="petit">{t(p)}</p>{bas}</div></li>'''


def formats4():
    tete = entete('Nos formats', 'Les vidéos <em>que nous produisons.</em>',
                  'Six formats qui reviennent dans nos projets. Pour chacun, un article, un guide ou un retour d’expérience pour aller plus loin.')
    return f'<section class="bloc">{tete}<ul class="grille-3 grille-formats">{"".join(carte_format4(*f) for f in FORMATS4)}</ul></section>'


def panneau_formats():
    groupes = [
        ('Articles', [TYPES[1][2][0], TYPES[3][2][0]], ''),
        ('Guides', [DOCS4['aftermovie'][0], DOCS4['brief'][0], DOCS4['entreprise'][0]], '<span class="tag-guide">Guide</span>'),
        ('REX', [DOCS4['rex-sncf'][0], DOCS4['rex-loreal'][0]], '<span class="tag-rex">REX</span>'),
    ]
    liste = ''
    for nom, titres, tag in groupes:
        liste += f'<li class="groupe-el">{nom}</li>' + ''.join(
            f'''<li class="option{' choisie' if x == DOCS4['aftermovie'][0] else ''}">{t(x)}{tag}</li>''' for x in titres)
    return f'''<figure class="panneau-el">
  <div class="tete-el"><b>Modifier Rolling · Liste</b></div>
  <div class="onglets-el"><span class="actif">Contenu</span><span>Style</span><span>Avancé</span></div>
  <div class="corps-el">
    <p class="section-el">Contenus</p>
    <div class="champ-el"><span class="libelle-el">Contenu choisi</span><ul class="rep-el">
      <li class="ligne-rep ouverte"><span class="poignee" aria-hidden="true"></span><span class="nom-ligne">{t(DOCS4['aftermovie'][0])}</span><span class="chevron" aria-hidden="true"></span></li>
      <li class="champ-ligne"><span class="libelle-el">Article, guide ou REX</span><span class="select-el">{t(DOCS4['aftermovie'][0])} (Guide)</span>
  <div class="liste-el"><span class="recherche-el">Rechercher un article, un guide ou un REX…</span><ul>{liste}</ul></div></li></ul></div>
  </div>
  <figcaption>Illustration du panneau d’Elementor (format Aftermovie).</figcaption>
</figure>'''


SCRIPT4 = '''<script>
document.querySelectorAll('.onglets-situations').forEach(function (bloc, n) {
  var onglets = [].slice.call(bloc.querySelectorAll('[role=tab]'));
  var panneaux = [].slice.call(bloc.querySelectorAll('[role=tabpanel]'));
  onglets.forEach(function (o, i) {
    o.id = 'sit-' + n + '-' + i; panneaux[i].id = 'pan-' + n + '-' + i;
    o.setAttribute('aria-controls', panneaux[i].id); panneaux[i].setAttribute('aria-labelledby', o.id);
    o.addEventListener('click', function () { choisir(i, false); });
    o.addEventListener('keydown', function (e) {
      var k = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
      if (k) { e.preventDefault(); choisir((i + k + onglets.length) % onglets.length, true); }
    });
  });
  function choisir(i, focus) {
    onglets.forEach(function (o, j) { o.setAttribute('aria-selected', j === i ? 'true' : 'false'); o.tabIndex = j === i ? 0 : -1; panneaux[j].hidden = j !== i; });
    if (focus) onglets[i].focus();
  }
});
</script>'''

html4 = f'''{TETE}<title>Rolling · Guides et formats (tour 4)</title>{POLICES}<style>{CSS}</style></head><body><main class="page">
<header class="intro">
  <h1>Guides et formats, tour 4</h1>
  <p>Deux retours{N}: les situations de la page Guides et REX paraissent déséquilibrées (2, 3, 1 et 4 documents), et les formats de la page Réalisations ne proposent que des articles. Les documents et images ci-dessous sont les tiens, tels qu’ils sont rangés aujourd’hui.</p>
</header>

<h2 class="partie">1 · Guides et REX{N}: rééquilibrer les situations</h2>
<div class="reponse"><p><b>Pourquoi ça déséquilibre</b>{N}: les 4 cartes prennent la hauteur de la plus remplie (4 REX), et les documents sont calés en bas. Une carte à 1 document garde donc un grand vide au milieu.</p>
<p>Trois façons de régler ça, sans rien changer à tes choix de documents (toujours dans «{N}Documents choisis{N}»).</p></div>
<h3 class="vue-nom" style="margin-top:22px">A · Une situation par ligne (conseil)</h3>
<p class="desc">Le texte à gauche, les documents à droite sur 2 colonnes. Chaque ligne prend sa propre hauteur{N}: plus de vide, quel que soit le nombre de documents. Tout reste visible, sans script.</p>
{vues('Liste des guides et REX', guides4('A'))}
<h3 class="vue-nom" style="margin-top:40px">B · Onglets «{N}Votre situation{N}»</h3>
<p class="desc">On choisit sa situation à gauche, ses documents s’affichent à droite avec leur couverture en grand. Le cadre garde toujours la même taille. Clique sur les situations pour essayer (clavier{N}: flèches).</p>
{vues('Liste des guides et REX', guides4('B'))}
<h3 class="vue-nom" style="margin-top:40px">C · Les 4 cartes, 2 documents visibles</h3>
<p class="desc">On garde les cartes. Les documents commencent tous à la même hauteur, sous le texte{N}; au-delà de 2, un bouton «{N}+ 2 autres REX{N}» déplie la suite.</p>
{vues('Liste des guides et REX', guides4('C'))}

<h2 class="partie">2 · Réalisations{N}: un article, un guide ou un REX par format</h2>
<div class="reponse"><p><b>Oui.</b> La liste de chaque format devient «{N}Contenu choisi{N}»{N}: la liste déroulante propose tes articles, tes guides et tes REX (rangés par type, avec recherche). Un seul contenu par format.</p>
<p>La carte s’adapte au type{N}: un <b>article</b> garde sa photo et son temps de lecture{N}; un <b>guide</b> montre sa couverture entière sur un fond flou de ses couleurs (horizontale ou verticale) et mène à sa page de téléchargement{N}; un <b>REX</b> montre la photo du projet, avec l’étiquette pêche. Le libellé au-dessus du titre suit aussi («{N}Notre article{N}», «{N}Notre guide à télécharger{N}», «{N}Retour d’expérience{N}»).</p>
<p>Les formats déjà reliés à un article ne bougent pas.</p></div>
{vues('Mur des réalisations', formats4())}
<div class="demo-formats">{panneau_formats()}<p class="fleche-demo" aria-hidden="true">sur la page</p><ul class="grille-formats" style="list-style:none;max-width:380px;container-type:inline-size">{carte_format4(*FORMATS4[1])}</ul></div>
</main>{SCRIPT4}</body></html>'''

(ICI / 'pages-texte-4.html').write_text(html4)
print(ICI / 'pages-texte-4.html')
