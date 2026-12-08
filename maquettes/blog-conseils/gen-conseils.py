"""Maquette « Blog : nos conseils vidéo en 6 règles » + pistes ratio texte / HTML.
Lancer : python3 -I maquettes/blog-conseils/gen-conseils.py (écrit conseils.html à côté)."""
from pathlib import Path

ICI = Path(__file__).parent
N = '&nbsp;'

REGLES = [
    ('Un message par vidéo.',
     'Une idée claire vaut mieux que trois idées survolées. Trois messages{n}? Faites trois vidéos courtes.',
     'Simplifier vos messages', '/agence-motion-design-comment-simplifier-vos-messages/'),
    ('Un brief d’une page.',
     'Objectif, public, message, durée, date de diffusion. Si tout tient sur une page, la vidéo sera claire.',
     'Les 5 points d’un bon brief', '/motion-design-brief/'),
    ('Tout se joue au début.',
     'Les premières secondes décident si l’on regarde la suite. Montrez le résultat d’abord, le logo à la fin.',
     None, None),
    ('Pensez sans le son.',
     'Sur les réseaux comme en open space, beaucoup de vidéos démarrent en muet. Sous-titrez toujours.',
     None, None),
    ('Un format par canal.',
     '16:9 pour le site, 9:16 pour les stories, 1:1 ou 4:5 pour LinkedIn. Prévoyez-les dès le tournage.',
     'Les 7 formats les plus utiles', '/quelle-video-corporate-creer-en-priorite/'),
    ('Partez de ce que vous avez.',
     'Un article, un PowerPoint ou un webinar contient déjà votre prochaine vidéo. Rien à réécrire.',
     'Vos contenus en vidéo', '/vos-contenus-en-video-content-repurposing/'),
]

ARTICLES = [
    ('Motion design', 'Que faut-il prévoir dans un motion design brief{n}?'),
    ('Événementiel', 'C’est quoi un aftermovie{n}: 5 raisons d’en réaliser un'),
    ('Lexique', 'Le lexique audiovisuel en 3 étapes'),
]

FAQ = [
    ('Par où commencer quand on débute en vidéo{n}?', True,
     'Choisissez un seul message et un seul public, écrivez un brief d’une page, puis partez d’un contenu que vous avez déjà. '
     'Nos 6 règles résument l’essentiel{n}: chaque article du blog en détaille une.'),
    ('À qui s’adressent vos articles{n}?', False, ''),
    ('Pouvons-nous reprendre vos conseils dans nos équipes{n}?', False, ''),
]


def t(s):
    return s.replace('{n}', N)


def lien(txt, url):
    return f'<a class="lien" href="https://www.agence-rolling.fr{url}">{t(txt)}</a>' if txt else ''


def regles_a():
    cartes = []
    for i, (titre, texte, l, u) in enumerate(REGLES, 1):
        cartes.append(f'''<li class="verre regle">
  <div class="regle-tete"><span class="coche" aria-hidden="true"></span><span class="label">Règle 0{i}</span></div>
  <h3 class="titre t-xs">{t(titre)}</h3>
  <p class="petit">{t(texte)}</p>
  {lien(l, u)}
</li>''')
    return '<ul class="grille-regles">' + ''.join(cartes) + '</ul>'


def regles_b():
    lignes = []
    for i, (titre, texte, l, u) in enumerate(REGLES, 1):
        lignes.append(f'''<li class="ligne-regle">
  <span class="num" aria-hidden="true">0{i}</span>
  <div><h3 class="titre t-xs">{t(titre)}</h3><p class="petit">{t(texte)}</p>{lien(l, u)}</div>
</li>''')
    return '<ol class="verre panneau-regles">' + ''.join(lignes) + '</ol>'


def section(variante):
    corps = regles_a() if variante == 'A' else regles_b()
    return f'''<section class="bloc bloc-regles">
  <div class="entete">
    <span class="timecode">Nos règles de base</span>
    <h2 class="titre t-md">Nos conseils vidéo, <em>en 6 règles.</em></h2>
    <p class="chapo-court">Ce que nous rappelons à chaque équipe avant un projet. Six règles simples, valables pour une vidéo comme pour cent.</p>
  </div>
  {corps}
  <div class="pied-regles">
    <p class="petit">Un doute sur un mot{N}? <a class="lien" href="https://www.agence-rolling.fr/lexique-audiovisuel-les-mots-cles/">Notre lexique audiovisuel</a></p>
    <a class="bouton" href="https://www.agence-rolling.fr/contact/">Réserver un échange</a>
  </div>
</section>'''


def avant():
    cartes = ''.join(f'<li class="verre art"><div class="art-img"></div><span class="label">{c}</span><p class="art-titre">{t(x)}</p></li>' for c, x in ARTICLES)
    return f'''<div class="bloc contexte"><p class="vue-nom">Fin de la liste des articles (existant)</p><ul class="grille-art">{cartes}</ul></div>'''


def apres():
    q = ''
    for question, nouveau, rep in FAQ:
        badge = ' <span class="annot">Nouvelle question</span>' if nouveau else ''
        ouvert = ' open' if nouveau else ''
        r = f'<p class="petit">{t(rep)}</p>' if rep else ''
        q += f'<details class="verre faq"{ouvert}><summary>{t(question)}{badge}</summary>{r}</details>'
    return f'''<div class="bloc contexte"><p class="vue-nom">FAQ du blog (existante)</p>
  <h2 class="titre t-sm">Vos questions <em>sur le blog.</em></h2><div class="liste-faq">{q}</div></div>'''


def vues(variante):
    contenu = avant() + '<div class="nouveau"><span class="annot annot-bloc">Nouveau bloc</span>' + section(variante) + '</div>' + apres()
    return f'''<div class="vues">
  <div><p class="vue-nom">Ordinateur</p><div class="ordi"><div class="ecran">{contenu}</div></div></div>
  <div><p class="vue-nom">Mobile (390 px)</p><div class="telephone"><div class="ecran">{contenu}</div></div></div>
</div>'''


PAGES = [
    ('Blog', '913 mots · 3,6 %', 'Le bloc « Nos conseils vidéo, en 6 règles » ci-dessus + 1 question de FAQ.', 'Maquette ci-dessus', 'fort'),
    ('Réalisations', '756 mots · 3,5 %', '« Les vidéos que nous produisons. » : 6 types (vidéo corporate, aftermovie, motion design, formation, interview, rétrospective), 2 phrases chacun + lien vers l’article du blog qui en parle (ils existent déjà).', 'Nouveau bloc', 'fort'),
    ('Fiches réalisation', '430 à 700 mots · 2,3 à 3,4 %', 'Remplir « La problématique », « Notre accompagnement » et « Le résultat » (80 à 120 mots chacun). Coller la transcription de la vidéo (champ déjà prévu, ligne « + Lire la transcription ») : le texte de la vidéo devient lisible par Google. Groupama en premier (427 mots).', 'Saisie, rien à coder', 'fort'),
    ('Guides et REX', '1 017 mots · 3,7 %', '« Par où commencer{n}? » : 3 situations, chacune vers le bon document (je lance ma 1re vidéo ⇒ lexique ; je choisis un prestataire ⇒ Freelance ou agence ; je veux convaincre en interne ⇒ un REX). Mot-clé « guide vidéo ».', 'Nouveau bloc', 'moyen'),
    ('Fiches témoignage', '590 à 750 mots · 3,3 à 3,8 %', 'Remplir le récit (« Le contexte. », « Leur besoin. », « Notre accompagnement. ») et, s’il y a une interview, sa transcription.', 'Saisie, rien à coder', 'moyen'),
    ('Témoignages', '752 mots · 3,5 %', '« Nos clients, par secteur. » : énergie, assurance, distribution, beauté, transport, sport ; une phrase par secteur + lien vers le cas.', 'Nouveau bloc', 'moyen'),
    ('Contact', '795 mots · 3,5 %', 'Ajouter sous le calendrier le bloc existant « Rolling · Offres · 00:03 Et ensuite » (« Ce qui se passe après votre échange », frise à 4 clips de l’ancienne page Offres).', 'Bloc existant (Mes modèles)', 'faible effort'),
    ('Webinars, Replays', '≈ 530 mots · 2,7 %', '« Comment se passe un webinar Rolling » (durée, cas réels, questions en direct, replay envoyé aux inscrits) + les thèmes. Pour Replays, plus simple : « noindex » dans Yoast tant qu’il y a moins de 3 replays.', 'Nouveau bloc ou réglage Yoast', 'moyen'),
    ('Accueil, landing, L’agence, Vos contenus en vidéo', '1 000 à 2 000 mots · 3,8 à 4,1 %', 'Rien à ajouter : ces pages ont déjà beaucoup de texte. Le ratio est bas à cause du poids du code (voir plus bas).', '-', 'aucun'),
    ('Articles sous 10 %', '2 000 mots et plus · 7,8 à 10 %', 'Rien à faire (lexique, aftermovie, brief, motion design Paris, Lyon).', '-', 'aucun'),
    ('Mentions légales', '349 mots · 2,3 %', 'Rien à faire : c’est normal pour cette page.', '-', 'aucun'),
]


def tableau():
    lignes = ''.join(f'<tr><th scope="row">{p}</th><td>{m}</td><td>{t(x)}</td><td>{e}</td></tr>' for p, m, x, e, _ in PAGES)
    return f'''<div class="table-zone" tabindex="0" role="region" aria-label="Pistes page par page"><table class="pistes">
<thead><tr><th scope="col">Page</th><th scope="col">Aujourd’hui</th><th scope="col">Piste</th><th scope="col">Comment</th></tr></thead>
<tbody>{lignes}</tbody></table></div>'''


CSS = (ICI / 'style.css').read_text()

html = f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rolling · Blog : nos conseils vidéo</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Caveat:wght@500;700&family=Hanken+Grotesk:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><main class="page">
<header class="intro">
  <h1>Blog{N}: «{N}Nos conseils vidéo, en 6 règles{N}»</h1>
  <p>Un bloc de texte entre la liste des articles et la FAQ, sur le mot-clé «{N}conseils vidéo{N}» (H2 + intro + 6 règles ≈ 250 mots). Il reste utile quel que soit le nombre d’articles publiés. 4 règles sur 6 renvoient vers un article ou une page qui existe déjà (liens internes). Dans le thème : un bloc dans Mes modèles, fait d’éléments Elementor et de classes existantes, tous les textes modifiables, le lien d’une règle supprimable.</p>
</header>

<h2 class="partie">A · Six cartes en verre (conseil)</h2>
<p class="desc">Grille 3 × 2 sur ordinateur, 2 colonnes sur tablette, une carte par ligne en mobile. Coche en verre, «{N}Règle 01{N}», titre, 2 phrases, lien facultatif.</p>
{vues('A')}

<h2 class="partie">B · Un seul panneau, liste numérotée</h2>
<p class="desc">Plus léger visuellement : une carte en verre, grands numéros en dégradé, 2 colonnes sur ordinateur, une colonne en mobile.</p>
{vues('B')}

<h2 class="partie">Ratio texte / HTML : pistes pour les autres pages</h2>
<p class="desc">Ton fichier liste 29 pages à 10{N}% ou moins. J’ai remesuré les 40 pages du site en ligne (texte visible ÷ poids du HTML) : mêmes résultats, mêmes 29 pages. Seuls les articles longs et la politique de confidentialité passent au-dessus.</p>
<div class="verre encart">
  <h3 class="titre t-xs">Pourquoi presque tout est sous 10{N}%</h3>
  <p class="petit">Chaque page porte environ 50{N}Ko de code identique, avant tout texte : réglages de la bannière cookies (30{N}Ko, dont la liste de 41 cookies détectés par son scan, certains venant de elementor.com et pas des visiteurs), styles de blocs de WordPress (11{N}Ko), réglages du kit Elementor (10{N}Ko). Exemple : les mentions légales font 349 mots pour 103{N}Ko de HTML, soit 2,3{N}%. Pour atteindre 10{N}% sur une page de 130{N}Ko, il faudrait environ 2{N}000 mots : ni réaliste ni utile sur une page de liste.</p>
  <p class="petit">Ce ratio est un simple «{N}avis{N}» dans les outils d’audit ; Google ne s’en sert pas pour classer les pages. Ce qui compte : du texte utile sur le mot-clé de la page, et des pages légères (vitesse). Objectif réaliste : 5 à 7{N}% sur les pages importantes.</p>
  <p class="petit"><b>Gain sans texte, sur toutes les pages :</b> faire le ménage dans la liste des cookies de la bannière (Elementor › Cookie Consent, cookies qui ne concernent pas les visiteurs) ; le thème peut aussi ne plus charger les styles de blocs WordPress sur les pages faites avec Elementor (à faire dans une prochaine version si tu valides). Environ 20 à 40{N}Ko de moins par page.</p>
</div>
{tableau()}
</main></body></html>'''

(ICI / 'conseils.html').write_text(html)
print(ICI / 'conseils.html')
