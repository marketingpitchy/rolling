"""Maquette « Pages à compléter : textes utiles » (Guides et REX, Témoignages, Webinars, Replays, Contact, Réalisations).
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
SITUATIONS = [
    ('Vous préparez votre année.', 'Repérez les temps forts où une vidéo aura le plus d’effet, puis calez vos sujets mois par mois.',
     [('Le Calendrier Marketing 2027', '/guides-video/', ''), ('Le Calendrier de la Com’ interne 2027', '/guides-video/', '')], 'Planifier'),
    ('Vous lancez un projet.', 'Fixez l’objectif, le public et le message avant le premier rendez-vous : vous éviterez bien des allers-retours.',
     [('Brief motion design à compléter', '/guides-video/', ''), ('Le lexique vidéo', '/guides-video/', '')], 'Cadrer'),
    ('Vous choisissez un prestataire.', 'Freelance ou agence : comparez budget, délais et suivi selon la taille de votre projet.',
     [('Freelance ou agence vidéo : le comparatif', '/guides-video/', '')], 'Choisir'),
    ('Vous devez convaincre en interne.', 'Montrez à votre direction ce que d’autres grandes entreprises ont obtenu, chiffres à l’appui.',
     [('REX SNCF : un e-learning noté 4,2/5', '/guides-video/', 'rex'), ('REX Groupement Mousquetaires', '/guides-video/', 'rex')], 'Convaincre'),
]


def docs(liste):
    return ''.join(f'<a class="doc {c}" href="{SITE}{u}">{t(x)}</a>' for x, u, c in liste)


def guides(variante):
    tete = entete('Par où commencer', 'Quel guide vidéo <em>choisir en premier ?</em>',
                  'Chaque document répond à un moment précis d’un projet vidéo. Trouvez le vôtre en dix secondes.')
    if variante == 'A':
        corps = '<ul class="grille-4">' + ''.join(f'''<li class="verre situation"><span class="label">Situation 0{i}</span>
  <h3 class="titre t-xs">{t(h)}</h3><p class="petit">{t(p)}</p><div class="docs">{docs(d)}</div></li>''' for i, (h, p, d, _) in enumerate(SITUATIONS, 1)) + '</ul>'
    else:
        corps = '<ol class="frise">' + ''.join(f'''<li class="etape"><span class="clip" aria-hidden="true">{c}</span><span class="tc">0{i}:00</span>
  <h3 class="titre t-xs">{t(h)}</h3><p class="petit">{t(p)}</p><div class="docs">{docs(d)}</div></li>''' for i, (h, p, d, c) in enumerate(SITUATIONS, 1)) + '</ol>'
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
    ('00:00', 'Le sujet du jour.', 'Un constat, un chiffre, une question à laquelle le webinar répond.'),
    ('05:00', 'Des cas réels, écran partagé.', 'Le contenu de départ d’un client, puis les vidéos que nous en avons tirées.'),
    ('20:00', 'Vos questions.', 'Au micro ou par écrit. Nos intervenants répondent en direct, sans filtre.'),
    ('28:00', 'Une idée à appliquer.', 'Une action simple à lancer dès le lendemain dans vos équipes.'),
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
PARTIES = [
    ('Vos contenus à fort potentiel', 'Ceux que vous avez déjà et qui feront les meilleures vidéos, classés par priorité.'),
    ('Vos 3 premières vidéos', 'Pour chacune : le sujet, le public visé, le format et la durée.'),
    ('Votre calendrier', 'Les dates de diffusion des trois premiers mois, calées sur vos temps forts.'),
    ('Votre équipe Rolling', 'Les personnes qui travailleront sur vos vidéos et la façon de les joindre.'),
]


def contact():
    tete = entete('Après l’échange', 'Votre feuille de route vidéo, <em>en détail.</em>',
                  'Un document court, que vous pouvez partager tel quel avec vos équipes et votre direction. [Délai d’envoi à confirmer]')
    parties = '<ol class="parties">' + ''.join(f'''<li class="partie-route"><span class="num" aria-hidden="true">0{i}</span>
  <div><h3 class="titre t-xs">{t(h)}</h3><p class="petit">{t(p)}</p></div></li>''' for i, (h, p) in enumerate(PARTIES, 1)) + '</ol>'
    cal = ''.join('<span class="on"></span>' if i in (1, 4, 7) else '<span class="o2"></span>' if i in (10,) else '<span></span>' for i in range(12))
    feuille = f'''<div class="feuille" aria-hidden="true"><div class="ligne-tete"><span class="logo-f">rolling<b>.</b></span><span class="label">Feuille de route</span></div>
  <div class="barre v"></div><div class="barre"></div><div class="barre m"></div><div class="barre c"></div>
  <div class="barre v"></div><div class="mini-videos"><span></span><span></span><span></span></div>
  <div class="barre v"></div><div class="cal">{cal}</div><div class="barre v"></div><div class="barre m"></div><div class="barre c"></div></div>'''
    return f'<section class="bloc">{tete}<div class="route">{parties}{feuille}</div></section>'


# ------------------------------------------------------------------ Réalisations
TYPES = [
    ('Vidéo corporate', 'Présenter votre entreprise, un dirigeant ou un projet, en interne comme en externe.', 'Quelle vidéo corporate créer en priorité', '/quelle-video-corporate-creer-en-priorite/'),
    ('Aftermovie', 'Prolonger un événement et donner envie d’y revenir l’année suivante.', 'C’est quoi un aftermovie', '/cest-quoi-un-aftermovie/'),
    ('Vidéo événementielle', 'Annoncer, couvrir puis résumer vos temps forts, du teaser au bilan.', 'Réussir sa vidéo événementielle', '/comment-reussir-sa-video-evenementielle/'),
    ('Motion design', 'Expliquer une idée complexe en une minute, sans tournage.', 'Simplifier vos messages', '/agence-motion-design-comment-simplifier-vos-messages/'),
    ('Vidéo rétrospective', 'Raconter une année entière en trois minutes.', 'Le guide de la rétrospective', '/video-retrospective-le-guide/'),
    ('Module e-learning', 'Former vos équipes avec des modules courts, suivis jusqu’au bout.', 'Le cas SNCF', '/temoignages/module-e-learning-scorm-pour-sncf/'),
]


def realisations():
    tete = entete('Nos formats', 'Les vidéos <em>que nous produisons.</em>',
                  'Six formats qui reviennent dans nos projets. Pour chacun, un article du blog explique quand l’utiliser.')
    corps = '<ul class="grille-regles">' + ''.join(f'''<li class="verre regle"><div class="regle-tete"><span class="icone-format" aria-hidden="true"></span><span class="label">Format</span></div>
  <h3 class="titre t-xs">{h}</h3><p class="petit">{t(p)}</p>{a(l, u)}</li>''' for h, p, l, u in TYPES) + '</ul>'
    return f'<section class="bloc">{tete}{corps}</section>'


CSS = (ICI.parent / 'blog-conseils' / 'style.css').read_text() + (ICI / 'style-pages.css').read_text()

html = f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rolling · Pages à compléter</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Caveat:wght@500;700&family=Hanken+Grotesk:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><main class="page">
<header class="intro">
  <h1>Pages à compléter{N}: des textes utiles, sans doublon</h1>
  <p>Un bloc par page, placé entre la liste et la FAQ. Chaque texte est nouveau{N}: j’ai vérifié qu’aucune phrase ne reprend une autre page du site (accueil, landing, Contact, FAQ, fiches). Les liens pointent vers des pages qui existent déjà. Tout sera modifiable dans Elementor, chaque carte supprimable.</p>
</header>

<h2 class="partie">1 · Guides et REX{N}: «{N}Quel guide vidéo choisir en premier{N}?{N}»</h2>
<p class="desc">4 situations, chacune vers le bon document. Mot-clé «{N}guide vidéo{N}». Environ 170 mots. Les noms des documents seront de simples liens (modifiables), pas une liste automatique.</p>
<h3 class="vue-nom" style="margin-top:22px">A · Quatre cartes en verre (conseil)</h3>
{vues('Liste des guides et REX', guides('A'))}
<h3 class="vue-nom" style="margin-top:40px">B · Frise de montage (un clip par étape)</h3>
{vues('Liste des guides et REX', guides('B'))}

<h2 class="partie">2 · Témoignages{N}: «{N}Des projets vidéo dans chaque secteur{N}»</h2>
<p class="desc">6 secteurs, une phrase chacun et le lien vers le cas. Environ 160 mots. Les phrases décrivent le projet, elles ne reprennent ni les citations ni les titres des fiches.</p>
<h3 class="vue-nom" style="margin-top:22px">A · Six cartes (conseil)</h3>
{vues('Mur des témoignages', temoignages('A'))}
<h3 class="vue-nom" style="margin-top:40px">B · Un panneau en rangées, plus sobre</h3>
{vues('Mur des témoignages', temoignages('B'))}

<h2 class="partie">3 · Webinars{N}: le déroulé + les thèmes</h2>
<p class="desc">Ce que la FAQ ne dit pas{N}: comment les 30 minutes sont construites, puis vos 4 thèmes. Environ 150 mots. Le bloc reste utile quand aucun webinar n’est programmé (page jamais vide).</p>
{vues('Prochain webinar', webinars())}

<h2 class="partie">4 · Replays{N}: indexée, et plus de texte dans la carte</h2>
<div class="reponse"><p><b>Pas de noindex, c’est noté</b>{N}: la page reste indexée telle quelle, rien à régler dans Yoast.</p>
<p>Pour lui donner du texte sans doublon, le plus utile est le contenu de chaque replay lui-même{N}: le dernier replay s’affiche en grand avec un résumé et «{N}Au programme{N}» (le champ «{N}Programme{N}» existe déjà dans la fiche du webinar, une ligne par point). Chaque nouveau replay apporte ainsi son propre texte, automatiquement. Les suivants gardent la carte actuelle.</p></div>
<div class="duo">{replay_actuel()}{replay_une()}</div>
{replay_mobile()}

<h2 class="partie">5 · Contact{N}: «{N}Votre feuille de route vidéo, en détail{N}»</h2>
<div class="reponse"><p>Plus de frise des offres. À la place, un texte propre à Contact{N}: ce que contient la feuille de route reçue après l’échange. La page l’annonce déjà en une phrase, sans la détailler. Environ 110 mots, sous le calendrier.</p>
<p>Autre gain sans nouveau bloc{N}: une 5e question de FAQ si vous voulez, ex. «{N}Pouvons-nous venir à plusieurs{N}?{N}».</p></div>
{vues('Échange et calendrier', contact())}

<h2 class="partie">6 · Réalisations{N}: «{N}Les vidéos que nous produisons{N}»</h2>
<div class="reponse"><p><b>Oui, des articles qui ne bougent pas.</b> Les liens sont écrits à la main dans le bloc (pas une liste automatique){N}: chacun vise un article «{N}de fond{N}» (c’est quoi un aftermovie, quelle vidéo corporate…) qui reste vrai dans le temps. Si un article change d’adresse ou disparaît, vous modifiez ou supprimez le lien dans Elementor.</p>
<p>Le texte du bloc reste sur la page, donc il compte pour Google même si vous retirez un lien.</p></div>
{vues('Mur des réalisations', realisations())}
</main></body></html>'''

(ICI / 'pages-texte.html').write_text(html)
print(ICI / 'pages-texte.html')
