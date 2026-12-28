"""Source des blocs Elementor du thème Rolling.

Chaque bloc est un arbre d'éléments atomiques. Ce script écrit outils/source/blocs/<clé>.json
au format attendu par l'outil officiel « elementor/build-composition » (XML + config + classes + style).
Les images de départ sont désignées par https://media.rolling.invalid/<clé du média>.<ext> :
le thème les remplace à l'installation par les images copiées dans la médiathèque.

Usage : python3 -I outils/blocs.py
"""
import json
import os

ICI = os.path.dirname(os.path.abspath(__file__))
MEDIA = 'https://media.rolling.invalid/'


class E:
    """Un élément : type atomique, nom (visible dans le Navigateur d'Elementor), réglages, classes, style local."""

    def __init__(self, type_, nom, cfg=None, cls=None, style=None, enfants=None):
        self.type, self.nom, self.cfg, self.cls, self.style = type_, nom, cfg or {}, cls or [], style or ''
        self.enfants = enfants or []


def F(nom, cls=None, style=None, enfants=None, tag=None, lien=None, ancre=None, onglet=False):
    cfg = {}
    if ancre:
        cfg['_cssid'] = ancre
    if tag:
        cfg['tag'] = tag
    if lien:
        cfg['link'] = {'destination': lien, 'isTargetBlank': True} if onglet else {'destination': lien}
    return E('e-flexbox', nom, cfg, cls, style, enfants)


def D(nom, cls=None, style=None, enfants=None, tag=None):
    return E('e-div-block', nom, {'tag': tag} if tag else {}, cls, style, enfants)


def H(nom, texte, tag='h2', cls=None, style=None, lien=None):
    cfg = {'tag': tag, 'title': texte}
    if lien:
        cfg['link'] = {'destination': lien}
    return E('e-heading', nom, cfg, cls, style)


def DYN(balise, **reglages):
    """Balise dynamique « Rolling » : convertie par construire-blocs.php en valeur dynamique d'Elementor."""
    return '⟦%s%s⟧' % (balise, ''.join('|%s=%s' % (k, v) for k, v in reglages.items()))


def W(nom, widget, **reglages):
    """Widget « Rolling » : un paragraphe repère, remplacé par le widget par construire-blocs.php."""
    return E('e-paragraph', nom, {'paragraph': '⟦widget:%s%s⟧' % (widget, ''.join('|%s=%s' % (k, v) for k, v in reglages.items()))})


def P(nom, texte, cls=None, style=None):
    return E('e-paragraph', nom, {'paragraph': texte}, cls, style)


def B(nom, texte, lien, cls=None, style=None, onglet=False):
    lien = {'destination': lien, 'isTargetBlank': True} if onglet else {'destination': lien}
    return E('e-button', nom, {'text': texte, 'link': lien}, cls, style)


def I(nom, media, alt='', cls=None, style=None, taille='full'):
    if media.startswith('⟦'):
        # Image dynamique : adresse valide pendant la construction, convertie ensuite par construire-blocs.php.
        nom_balise, *reglages = media.strip('⟦⟧').split('|')
        media = 'dynamique/%s/%s.png' % (nom_balise, '&'.join(reglages))
    src = {'url': MEDIA + media}
    if alt:
        src['alt'] = alt
    return E('e-image', nom, {'image': {'src': src, 'size': taille}}, cls, style)


def separer_imbrique(css):
    """Sépare les règles imbriquées « & … { … } » (hors @media) : l'outil de composition les ignore
    dans les styles locaux, le script de construction les pose ensuite dans le CSS personnalisé."""
    garde, brut, i, n = [], [], 0, len(css)
    while i < n:
        if css.startswith('&', i) or css.startswith('@media', i):
            debut = i
            j = css.index('{', i)
            profondeur, k = 1, j + 1
            while profondeur:
                profondeur += {'{': 1, '}': -1}.get(css[k], 0)
                k += 1
            (brut if css.startswith('&', debut) else garde).append(css[debut:k])
            i = k
        else:
            garde.append(css[i])
            i += 1
    return ''.join(garde).strip(), ' '.join(brut).strip()


def composer(racine):
    """Transforme l'arbre en entrée pour build-composition."""
    vus, config, classes, style, brut = set(), {}, {}, {}, {}

    def xml(e):
        if e.nom in vus:
            raise ValueError('Nom en double : ' + e.nom)
        vus.add(e.nom)
        if e.cfg:
            config[e.nom] = e.cfg
        if e.cls:
            classes[e.nom] = e.cls
        if e.style:
            natif, imbrique = separer_imbrique(e.style)
            if natif:
                style[e.nom] = natif
            if imbrique:
                brut[e.nom] = imbrique
        nom = e.nom.replace('&', '&amp;').replace('"', '&quot;')
        if not e.enfants:
            return '<%s configuration-id="%s"></%s>' % (e.type, nom, e.type)
        return '<%s configuration-id="%s">%s</%s>' % (e.type, nom, ''.join(xml(x) for x in e.enfants), e.type)

    x = xml(racine)
    return {'xml_structure': x, 'element_config': config, 'classes': classes, 'style': style}, brut


# --------------------------------------------------------------------------------------------
# Morceaux réutilisés. Règle : aucun conteneur vide (l'éditeur y glisse sa zone de dépôt) :
# les décors (points, halos, barres) sont des pseudo-éléments des classes.
# --------------------------------------------------------------------------------------------

def bandeau(nom, texte, cls=None, style=None):
    return F(nom, ['bandeau-video'] + (cls or []), style, [P(nom + ' · texte', texte)])


def lecture(nom, verre=False, style=None):
    if verre:
        return I(nom, 'bouton-lecture-verre.png', cls=['bouton-lecture', 'bouton-lecture-verre'], style=style, taille='thumbnail')
    return I(nom, 'bouton-lecture.png', cls=['bouton-lecture'], style=style, taille='thumbnail')


# --------------------------------------------------------------------------------------------
# Hero
# --------------------------------------------------------------------------------------------

TABLETTE_VISUELS = '@media(--tablet) { max-width: 100%; height: auto; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; } @media(--mobile) { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }'
POSITIONS_HERO = {
    # Collage aéré (0.4.5) : 4 vignettes inclinées qui flottent.
    'collage': {
        'visuels_cls': ['lueur-peche', 'hero-montage', 'hero-collage'],
        'visuels': 'position: relative; flex: 1 1 460px; min-width: 0; max-width: 560px; height: 630px; margin: 0 auto; padding: 0; ' + TABLETTE_VISUELS,
        'tournage': 'position: absolute; left: 60px; top: 50px; width: 380px; @media(--tablet) { position: relative; left: auto; top: auto; width: auto; grid-column: 1 / -1; }',
        'tournage_photo': 'aspect-ratio: 16 / 10; @media(--tablet) { height: 420px; } @media(--mobile) { height: 280px; }',
        'interview': 'position: absolute; right: 0; top: 110px; width: 190px; z-index: 2; @media(--tablet) { position: relative; right: auto; top: auto; width: auto; }',
        'demo': 'position: absolute; left: 10px; top: 340px; width: 270px; z-index: 2; @media(--tablet) { position: relative; left: auto; top: auto; width: auto; align-self: start; } @media(--mobile) { grid-column: 1 / -1; order: 3; }',
        'motion': 'position: absolute; left: 255px; top: 440px; width: 190px; z-index: 2; @media(--tablet) { position: relative; left: auto; top: auto; width: auto; align-self: start; }',
    },
    # Maquette d'origine : une grande photo de tournage, 3 vignettes posées dessus.
    'maquette': {
        'visuels_cls': ['lueur-peche', 'hero-montage'],
        'visuels': 'position: relative; flex: 1 1 460px; min-width: 0; height: 680px; padding: 0; ' + TABLETTE_VISUELS.replace('max-width: 100%; ', ''),
        'tournage': 'position: absolute; left: 0; right: 0; top: 0; @media(--tablet) { position: relative; grid-column: 1 / -1; }',
        'tournage_photo': 'height: 652px; @media(--tablet) { height: 420px; } @media(--mobile) { height: 280px; }',
        'interview': 'position: absolute; left: 28px; top: 252px; width: 208px; z-index: 2; @media(--tablet) { position: relative; left: auto; top: auto; width: auto; }',
        'demo': 'position: absolute; right: 28px; top: 24px; width: 294px; z-index: 2; @media(--tablet) { position: relative; right: auto; top: auto; width: auto; align-self: start; } @media(--mobile) { grid-column: 1 / -1; order: 3; }',
        'motion': 'position: absolute; right: 28px; top: 432px; width: 208px; z-index: 2; @media(--tablet) { position: relative; right: auto; top: auto; width: auto; align-self: start; }',
    },
}


def bloc_hero(maquette=False):
    """Hero de l'accueil. maquette=True : grand visuel de la maquette sur ordinateur (une grande photo et 3 vignettes
    posées dessus) ; sinon collage aéré (hero-collage). Tablette et mobile identiques."""
    P_ = POSITIONS_HERO['maquette' if maquette else 'collage']
    return F('Hero', ['section', 'section-entete', 'halos-haut'], tag='section', enfants=[
        F('Hero · contenu', ['conteneur'], 'display: flex; flex-direction: row; flex-wrap: wrap; align-items: center; gap: 48px;', enfants=[
            F('Promesse', None, 'display: flex; flex-direction: column; flex: 1 1 560px; min-width: 0; gap: 0; padding: 40px 0 0; @media(--tablet) { padding: 0; }', enfants=[
                F('Pastille', ['pastille'], enfants=[H('Titre H1', 'Votre agence vidéo illimitée', 'h1', ['texte-herite'])]),
                P('Accroche', "Le meilleur <u>de l'humain.</u><br>Le meilleur <b>de l'IA.</b>", ['titre-lg'], 'margin-top: 26px;'),
                P('Chapô', "Vos clients, vos candidats, vos collaborateurs s'informent tous en vidéo. Mais vos équipes n'ont pas le temps d'en faire ? Notre <strong>agence vidéo</strong> s'en charge, à prix fixe, <u>en illimité.</u>", ['chapo'], 'margin-top: 26px; max-width: 620px;'),
                F('Boutons', ['rangee'], 'margin-top: 40px;', enfants=[
                    B('Bouton principal', 'Réserver un échange', '/contact/', ['bouton-principal']),
                    B('Bouton secondaire', 'Voir les offres', '/#offres', ['bouton-verre']),
                ]),
                F('Preuve', ['rangee'], 'margin-top: 24px;', enfants=[
                    F('Visages', ['visages'], enfants=[
                        I('Visage 1', 'visage-1.jpg', taille='thumbnail'), I('Visage 2', 'visage-2.jpg', taille='thumbnail'),
                        I('Visage 3', 'visage-3.jpg', taille='thumbnail'), I('Visage 4', 'visage-4.jpg', taille='thumbnail'),
                    ]),
                    P('Preuve · texte', 'Par les équipes de <strong>Pitchy</strong> - 13 ans de vidéo, +500 grandes entreprises.', ['texte-petit', 'texte-legende']),
                ]),
            ]),
            D('Visuels', P_['visuels_cls'], P_['visuels'], enfants=[
                D('Tournage', ['cadre-verre', 'cadre-verre-grand'], P_['tournage'], enfants=[
                    D('Tournage · photo', ['cadre-photo'], P_['tournage_photo'], enfants=[
                        I('Tournage · image', 'hero-tournage.jpg', 'Une caméra sur trépied, en plein tournage dans des bureaux', ['image-couvrante'], 'object-position: 56% 50%;'),
                        bandeau('Tournage · bandeau', 'Tournage', ['bandeau-rec']),
                    ]),
                ]),
                D('Interview', ['cadre-verre'], P_['interview'], enfants=[
                    D('Interview · vidéo', ['cadre-photo'], 'aspect-ratio: 9 / 16;', enfants=[
                        I('Interview · image', 'hero-interview.jpg', 'Une experte filmée en interview', ['image-couvrante'], 'object-position: 53% 28%;'),
                        bandeau('Interview · bandeau', 'Interview'),
                        F('Interview · plaque', ['plaque-verre', 'plaque-bas'], enfants=[
                            P('Interview · titre', '3 gestes<br><span>qui sauvent</span>', ['titre-vignette']),
                            lecture('Interview · lecture', verre=True),
                        ]),
                    ]),
                ]),
                D('Démo produit', ['cadre-verre'], P_['demo'], enfants=[
                    D('Démo produit · vidéo', ['cadre-photo'], 'aspect-ratio: 16 / 9;', enfants=[
                        I('Démo produit · image', 'hero-demo-produit.jpg', "Un pot de crème ouvert flotte au-dessus d'une pierre", ['image-couvrante'], 'object-position: 50% 40%;'),
                        bandeau('Démo produit · bandeau', 'Démo produit'),
                        F('Démo produit · lecteur', ['plaque-verre', 'plaque-bas', 'plaque-lecteur'], enfants=[
                            lecture('Démo produit · lecture', verre=True),
                        ]),
                    ]),
                ]),
                D('Motion design', ['cadre-verre'], P_['motion'], enfants=[
                    D('Motion design · vidéo', ['fond-video-orange', 'illus-motion', 'motion-formes'], 'aspect-ratio: 1 / 1; overflow: hidden; padding: 0; border-radius: 19px;', enfants=[
                        bandeau('Motion design · bandeau', 'Motion design', ['bandeau-clair']),
                        P('Motion design · mot', 'Résultats 2026', ['mot-motion']),
                        F('Motion design · plaque', ['plaque-verre', 'plaque-bas', 'plaque-claire'], enfants=[
                            P('Motion design · titre', 'Résultats<br><span>2026</span>', ['titre-vignette', 'titre-vignette-sombre']),
                            lecture('Motion design · lecture', verre=True),
                        ]),
                    ]),
                ]),
            ]),
        ]),
    ])


hero = bloc_hero()
hero_maquette = bloc_hero(maquette=True)

# --------------------------------------------------------------------------------------------
# Ils nous font confiance (logos qui défilent)
# --------------------------------------------------------------------------------------------

LOGOS = [
    ('logo-groupement-mousquetaires.png', 'Groupement Mousquetaires', 46),
    ('logo-club-med.png', 'Club Med', 26),
    ('logo-sncf.png', 'SNCF', 40),
    ('logo-loccitane.png', 'L’Occitane en Provence', 30),
    ('logo-air-france.png', 'Air France', 14),
    ('logo-bnp-paribas.png', 'BNP Paribas', 30),
    ('logo-fnac-darty.png', 'Fnac Darty', 30),
    ('logo-groupama.png', 'Groupama', 28),
    ('logo-veolia.png', 'Veolia', 32),
]

logos = F('Ils nous font confiance', ['section', 'section-suite'], tag='section', enfants=[
    F('Logos · titre', ['conteneur'], 'justify-content: center;', enfants=[
        P('Logos · libellé', 'Ils nous font confiance', ['label'], 'text-align: center; width: 100%;'),
    ]),
    # Les logos viennent de la liste « Logos clients » : une modification met à jour toutes les bandes du site.
    F('Logos · bande', None, 'margin-top: 22px; width: 100%; padding: 0;', enfants=[
        W('Logos · liste', 'rolling-logos'),
    ]),
])

# --------------------------------------------------------------------------------------------
# Showreel
# --------------------------------------------------------------------------------------------

def bloc_showreel(fichier=False):
    """Showreel de l'accueil : par lien (Vimeo, YouTube ou .mp4, widget Rolling · Vidéo) ou, en variante, fichier de la médiathèque."""
    if fichier:
        ecran = D('Showreel · écran', None, 'position: relative; overflow: hidden; padding: 0; border-radius: 30px; background: #2A2233; @media(--mobile) { border-radius: 22px; }', enfants=[
            E('e-self-hosted-video', 'Showreel · vidéo', {'autoplay': True, 'mute': True, 'loop': True, 'playsinline': True, 'controls': True, 'preload': 'none', 'poster_enabled': True, 'poster': {'src': {'url': MEDIA + 'showreel-affiche.jpg'}, 'size': 'full'}}, None, 'display: block; width: 100%; aspect-ratio: 16 / 9;'),
            B('Bouton son', 'Activer le son', '#rl-son', ['bouton-son']),
        ])
    else:
        ecran = D('Showreel · écran', ['cadre-photo', 'cadre-16-9', 'cadre-showreel'], enfants=[
            I('Showreel · affiche', 'showreel-affiche.jpg', '', ['image-couvrante'], taille='large'),
            W('Showreel · vidéo', 'rolling-video', source='lien', mode='boucle', titre='Showreel Rolling', libelle='Lire avec le son : %s'),
            P('Showreel · bandeau', 'Showreel', ['bandeau-video']),
            I('Showreel · lecture', 'bouton-lecture.png', cls=['lecture-centre'], taille='thumbnail'),
        ])
    return F('Showreel', ['section', 'section-suite'], tag='section', enfants=[
        F('Showreel · contenu', ['conteneur'], 'display: flex; flex-direction: column; gap: 0;', enfants=[
            F('Annotation', None, 'display: flex; flex-direction: row; justify-content: flex-end; align-items: flex-start; gap: 6px; margin-bottom: 6px; padding: 0 30px 0 0; @media(--tablet) { display: none; }', enfants=[
                P('Annotation · texte', 'ce que nous faisons, en vrai', ['note-main']),
                I('Annotation · flèche', 'fleche-annotation.png', style='width: 34px; margin-top: 14px;'),
            ]),
            D('Showreel · cadre', ['carte-verre', 'carte-ecran', 'showreel-grandit'], enfants=[ecran]),
            F('Showreel · boutons', ['rangee', 'apparait-defile'], 'justify-content: center; margin-top: 28px;', enfants=[
                B('Showreel · bouton principal', 'Réserver un échange', '/contact/', ['bouton-principal']),
                B('Showreel · bouton secondaire', 'Voir les offres', '/#offres', ['bouton-verre']),
            ]),
        ]),
    ])


showreel = bloc_showreel()
showreel_fichier = bloc_showreel(True)

# --------------------------------------------------------------------------------------------
# Morceaux des sections
# --------------------------------------------------------------------------------------------

COLONNE = 'display: flex; flex-direction: column; gap: 0;'


NL_TITRE = 'La lettre <em>Rolling.</em>'
NL_TEXTE = 'Une fois par mois : une idée de vidéo à reprendre, des exemples de nos clients et nos prochains webinars en avant-première.'
NL_MENTION = 'Une fois par mois. Désinscription en un clic.'


def bandeau_newsletter(prefixe, titre=NL_TITRE, texte=NL_TEXTE, cls=None, balise='h2'):
    """Encart newsletter : masqué tant que le formulaire n'est pas réglé (Personnaliser > Rolling : newsletter)."""
    return F(prefixe, ['carte-verre', 'bandeau-newsletter', 'si-newsletter'] + (cls or []), enfants=[
        F(prefixe + ' · textes', None, COLONNE + ' padding: 0;', enfants=[
            H(prefixe + ' · titre', titre, balise, ['titre-sm']),
            P(prefixe + ' · texte', texte, ['texte'], 'margin-top: 8px;'),
        ]),
        F(prefixe + ' · inscription', ['inscription-newsletter'], enfants=[
            W(prefixe + ' · formulaire', 'rolling-newsletter'),
            P(prefixe + ' · mention', NL_MENTION, ['texte-petit']),
        ]),
    ])


def section_newsletter(prefixe):
    return F(prefixe, ['section', 'section-suite'], tag='section', enfants=[
        F(prefixe + ' · contenu', ['conteneur'], COLONNE, enfants=[bandeau_newsletter(prefixe + ' · encart')]),
    ])


encart_newsletter = bandeau_newsletter('Encart newsletter')

# Bandeau newsletter seul, à placer où l'on veut (Mes modèles) : section aérée, masquée tant que le formulaire n'est pas réglé.
newsletter_seule = F('Newsletter', ['section', 'section-aeree', 'si-newsletter'], tag='section', enfants=[
    F('Newsletter · contenu', ['conteneur'], COLONNE, enfants=[bandeau_newsletter('Newsletter · encart')]),
])




def entete(prefixe, timecode, surtitre, titres, intro=None, style=None):
    """Haut de section : timecode + sur-titre, titre(s), introduction. titres = [(texte, balise, classes)]."""
    enfants = [F(prefixe + ' · repère', ['sur-titre'], enfants=[
        P(prefixe + ' · timecode', timecode, ['timecode']),
        P(prefixe + ' · sur-titre', surtitre),
    ])]
    lignes = []
    for i, (texte, balise, cls) in enumerate(titres):
        lignes.append((H if balise.startswith('h') else P)(prefixe + ' · titre' + (' %d' % (i + 1) if len(titres) > 1 else ''), texte, *((balise, cls) if balise.startswith('h') else (cls,))))
    if len(lignes) > 1:
        enfants.append(F(prefixe + ' · titres', None, 'display: flex; flex-direction: column; gap: 0; padding: 0;', lignes))
    else:
        enfants += lignes
    if intro:
        enfants.append(P(prefixe + ' · introduction', intro, ['texte-intro'], 'max-width: 820px;'))
    return F(prefixe + ' · en-tête', ['entete-section'], style, enfants)


# --------------------------------------------------------------------------------------------
# 00:01 Pourquoi la vidéo
# --------------------------------------------------------------------------------------------

def constat(nom, etiquette, rec, image, question, mot, couleur, halo):
    return F('Carte · ' + nom, ['carte-verre', 'carte-constat'] + ([halo] if halo else []), enfants=[
        P(nom + ' · étiquette', etiquette, ['etiquette-carte'] + (['etiquette-rec'] if rec else [])),
        I(nom + ' · illustration', image, cls=['illustration-ui'], taille='full'),
        F(nom + ' · texte', None, 'display: flex; flex-direction: column; gap: 0; margin-top: auto;', enfants=[
            P(nom + ' · question', question, ['question-carte']),
            P(nom + ' · réponse', mot, ['mot-choc'], 'color: %s;' % couleur),
        ]),
    ])


pourquoi = F('Pourquoi la vidéo', ['section', 'section-sombre', 'halos-nuit'], tag='section', ancre='vague', enfants=[
    F('Pourquoi · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Pourquoi', '00:01', 'Pourquoi la vidéo', [
            ("Hier, une entreprise sans site web n'existait pas.", 'p', ['titre-lg', 'titre-eteint']),
            ('Demain, sans vidéo, <em>elle sera ignorée.</em>', 'h2', ['titre-lg']),
        ]),
        F('Pourquoi · cartes', ['grille-4'], enfants=[
            constat('Emails', 'Déjà écrit', False, 'constat-email.webp', 'Vos emails internes&nbsp;?', 'Ignorés.', '#FFD1BF', None),
            constat('Blog', 'Déjà écrit', False, 'constat-blog.webp', 'Vos articles de blog&nbsp;?', 'Survolés.', '#D9CFFF', 'halo-lilas'),
            constat('Modules', 'Déjà écrit', False, 'constat-module.webp', 'Vos modules PowerPoint&nbsp;?', 'Subis.', '#C8CBFF', 'halo-bleu'),
            constat('Événements', 'À tourner', True, 'constat-evenement.webp', 'Vos événements&nbsp;?', 'Oubliés.', '#FFB48C', 'halo-orange'),
        ]),
        P('Pourquoi · chute', "Vous n'avez pas le temps&nbsp;? <strong>C'est notre métier&nbsp;: nous nous en occupons, sans limite.</strong>", ['phrase-chute'], 'margin-top: 52px;'),
    ]),
])

# --------------------------------------------------------------------------------------------
# 00:02 Pour qui
# --------------------------------------------------------------------------------------------

def liste_coches(prefixe, lignes):
    return F(prefixe, ['liste-coches'], enfants=[
        F(prefixe + ' · ligne %d' % (i + 1), ['ligne-coche'], enfants=[
            I(prefixe + ' · coche %d' % (i + 1), 'coche-verre.png', cls=['coche'], taille='thumbnail'),
            P(prefixe + ' · texte %d' % (i + 1), texte, ['texte-petit']),
        ]) for i, texte in enumerate(lignes)
    ])


def chapitre(nom, cls, photo, texte, photo_gauche=True, style=None):
    return F('Chapitre · ' + nom, ['chapitre'] + cls, style, enfants=photo + texte if photo_gauche else texte + photo, tag='article')


def colonne_chapitre(nom, etiquette, picto, titre, couleur_label, constat, contenus, projets, chips, chip_cls, bouton, lien='#contact'):
    return [F(nom + ' · texte', ['colonne-chapitre'], enfants=[
        F(nom + ' · haut', None, 'display: flex; flex-direction: row; align-items: center; justify-content: space-between; gap: 16px; padding: 0;', enfants=[
            P(nom + ' · étiquette', etiquette, [etiquette_cls(couleur_label)]),
            I(nom + ' · picto', picto, cls=['picto-verre'], style='height: 60px; margin: -8px -6px -8px 0;', taille='thumbnail'),
        ]),
        H(nom + ' · titre', titre, 'h3', ['titre-md']),
        F(nom + ' · constat', ['panneau'], enfants=[
            P(nom + ' · constat · label', 'Le constat', ['label', 'label-violet' if couleur_label == 'bleu' else 'label-orange']),
            P(nom + ' · constat · texte', constat, ['texte-fort']),
        ]),
        F(nom + ' · listes', None, 'display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr); gap: 18px; padding: 0; @media(--mobile) { grid-template-columns: minmax(0, 1fr); }', enfants=[
            F(nom + ' · contenus', ['pile'], enfants=[P(nom + ' · contenus · titre', 'À partir de vos contenus', ['label']), liste_coches(nom + ' · contenus · liste', contenus)]),
            F(nom + ' · projets', ['pile'], enfants=[P(nom + ' · projets · titre', 'Pour vos nouveaux projets', ['label']), liste_coches(nom + ' · projets · liste', projets)]),
        ]),
        F(nom + ' · canaux', ['rangee'], enfants=[P(nom + ' · canal · ' + c, c, [chip_cls]) for c in chips]),
        B(nom + ' · bouton', bouton, lien, ['bouton-principal', 'bouton-petit']),
    ])]


def etiquette_cls(couleur):
    return 'etiquette-metier-bleu' if couleur == 'bleu' else 'etiquette-metier-orange'


TEXTES_MARKETING = ('Marketing &amp; communication', 'picto-megaphone.png', 'Soyez vus là où vos clients vous <b>cherchent.</b>', 'bleu',
    'Google et les IA privilégient, dans leurs réponses, les marques qui ont des vidéos. Et YouTube ou TikTok sont devenus des moteurs de recherche à part entière.',
    ['Vos pages produit, en démos vidéo', 'Vos articles, en vidéos de 90&nbsp;s', 'Votre étude annuelle, en série'],
    ['Lancements produit', 'Salons &amp; événements', 'Campagnes LinkedIn'],
    ['SEO', 'GEO / IA', 'YouTube', 'TikTok', 'LinkedIn'], 'chip-bleu', 'Parlons de vos vidéos marketing')
TEXTES_INTERNE_LANDING = ('Com interne · RH · Formation', 'picto-equipe.png', 'Soyez enfin <u>regardés.</u>', 'orange',
    "Livrets d'accueil, procédures, formations, notes internes&nbsp;: vous avez des centaines de pages que personne ne lit. Le fond est déjà là, il ne lui manque que la vidéo.",
    ["Votre livret d'accueil, en série d'onboarding", 'Vos procédures, en tutoriels courts', 'Vos formations, en microlearning de 60&nbsp;s', 'Vos notes internes, en rendez-vous vidéo'],
    ['Séminaires &amp; conventions', 'Témoignages collaborateurs', 'Projets de transformation'],
    ['Onboarding', 'Microlearning', 'Marque employeur', 'Actu interne'], 'chip-orange', 'Parlons de vos contenus internes')
# Accueil : textes revus par la cliente (la landing garde les siens).
TEXTES_INTERNE = TEXTES_INTERNE_LANDING[:5] + (["Votre livret d'accueil, en série d'onboarding", 'Vos procédures, en tutoriels courts', 'Toutes vos formations, en microlearning de 60&nbsp;s', 'Et vos notes internes, en rendez-vous vidéo'],) + TEXTES_INTERNE_LANDING[6:]

pour_qui = F('Pour qui', ['section', 'halos-cotes'], tag='section', enfants=[
    F('Pour qui · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Pour qui', '00:02', 'Pour qui', [('Ce que la vidéo <em>va vous apporter.</em>', 'h2', ['titre-lg'])]),
        chapitre('Marketing', ['chapitre-colle'], [
            D('Marketing · photo', ['cadre-photo', 'photo-chapitre'], enfants=[
                I('Marketing · image', 'pourqui-marketing.jpg', "Des mains tapent sur le clavier d'un ordinateur portable", ['image-couvrante'], 'object-position: 42% 55%;'),
                I('Marketing · illustration', 'pourqui-recherche.webp', cls=['illustration-photo']),
            ]),
        ], colonne_chapitre('Marketing', *TEXTES_MARKETING)),
        chapitre('Interne', ['chapitre-peche'], style='margin-top: 28px; z-index: 2;', photo_gauche=False, photo=[
            D('Interne · photo', ['cadre-photo', 'photo-chapitre', 'viseur'], enfants=[
                I('Interne · image', 'pourqui-interne.jpg', 'Une collaboratrice, souriante, filmée pour une vidéo interne', ['image-couvrante'], 'object-position: 56% 30%;'),
                P('Interne · rec', 'REC', ['rec-libelle']),
                P('Interne · durée', '00:00:58', ['rec-libelle', 'rec-droite']),
                I('Interne · illustration', 'pourqui-intranet.webp', cls=['illustration-photo']),
            ]),
        ], texte=colonne_chapitre('Interne', *TEXTES_INTERNE)),
    ]),
])

# --------------------------------------------------------------------------------------------
# 00:03 La méthode
# --------------------------------------------------------------------------------------------

def etape(n, titre, texte):
    return F('Étape %d' % n, ['carte-verre', 'carte-etape'], enfants=[
        I('Étape %d · chiffre' % n, 'chiffre-%d.webp' % n, cls=['picto-verre'], style='height: 80px; align-self: flex-start;', taille='medium'),
        H('Étape %d · titre' % n, titre, 'h3', ['titre-xs']),
        P('Étape %d · texte' % n, texte, ['texte']),
    ])


methode = F('La méthode', ['section', 'section-lilas'], tag='section', ancre='methode', enfants=[
    F('Méthode · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Méthode', '00:03', 'La méthode', [('Vous avez le fond. <em>Nous produisons la forme.</em>', 'h2', ['titre-lg'])]),
        F('Méthode · étapes', ['grille-etapes'], enfants=[
            etape(1, 'Partagez vos contenus et vos projets.', "Articles, présentations, modules de formation, vos propres rushs, mais aussi lancements ou événements à tourner&nbsp;: nous priorisons ensemble ce qui part en vidéo en premier."),
            etape(2, 'Nous produisons, un projet à la fois.', "Nous lançons du motion, habillage ou tournage, selon le projet et votre formule, à votre charte, sous l'œil d'un directeur artistique dédié. Traité à fond, livré, nous enchaînons."),
            etape(3, 'Vous diffusez. Partout.', "Des vidéos prêtes à l'emploi, déclinées dans tous les formats&nbsp;: horizontal, vertical, carré. Pour vos réseaux, vos sites, votre intranet et vos formations."),
        ]),
    ]),
])

# --------------------------------------------------------------------------------------------
# 00:04 Avant → Après
# --------------------------------------------------------------------------------------------

def exemple(n, image, alt, depart, tag, resultat, client='', prefixe='Exemple', video=False):
    """Exemple Avant → Après : toute la carte mène à la réalisation (lien à régler dans Elementor). Le nom du client
    (pastille sur l'image) est facultatif : laissé vide, il ne s'affiche pas."""
    nom = '%s %d' % (prefixe, n)
    return F(nom, ['carte-verre', 'carte-exemple'], lien='/realisations/', enfants=[
        D(nom + ' · image', ['cadre-exemple'] + (['cadre-video-muette'] if video else []), enfants=[
            I(nom + ' · vignette', image, alt, ['image-vignette'], taille='medium_large'),
        ] + ([video_muette(nom)] if video else []) + [
            P(nom + ' · client', client, ['pastille-client']),
        ]),
        F(nom + ' · bas', ['bas-exemple'], enfants=[
            F(nom + ' · légende', ['rangee'], enfants=[
                P(nom + ' · avant', depart, [tag]),
                P(nom + ' · après', resultat, ['fleche-resultat']),
            ]),
            P(nom + ' · voir', 'Voir la réalisation', ['fleche-ronde']),
        ]),
    ])


def video_muette(nom):
    """Vidéo muette en boucle posée sur l'image du cadre (facultative : sans lien, l'image reste)."""
    return W(nom + ' · vidéo muette', 'rolling-video', source='lien', mode='muet', titre='')


# Textes et noms de clients repris du site (accueil) ; image, avant, couleur, après, client.
EXEMPLES = [
    ('exemple-motion.webp', 'Exemple de vidéo en motion 2D : « 5 idées reçues sur le télétravail »', 'Article de blog', 'tag-bleu', 'vidéo de 90&nbsp;s'),
    ('exemple-demo-produit.webp', 'Exemple de démo produit : « Composition naturelle. »', 'Page web produit', 'tag-bleu', 'démo vidéo', "L'Oréal"),
    ('exemple-microlearning.webp', 'Exemple de microlearning vertical : « Le réflexe sécurité n°3 »', 'Formation', 'tag-orange', 'e-learning SCORM', 'SNCF'),
    ('exemple-linkedin.webp', "Exemple d'annonce LinkedIn : « Nous ouvrons à Lisbonne. »", 'Événement', 'tag-bleu', 'Aftermovie', 'FNAC/Darty'),
    ('exemple-serie.webp', 'Exemple de série vidéo : « Rapport RSE, épisode par épisode »', 'Rapport PPT', 'tag-bleu', 'série de 6 épisodes'),
    ('exemple-interview.webp', "Exemple d'interview métier : « 3 questions à Julien »", 'Équipes', 'tag-orange', 'interviews &amp; rétrospectives', 'Veolia'),
]
# Page content repurposing : ses trois exemples (textes du site).
EXEMPLES_CONTENU = [
    ('exemple-motion.webp', 'Exemple de vidéo en motion 2D : « 5 idées reçues sur le télétravail »', 'Interview', 'tag-bleu', 'Présentation manager', 'VEOLIA'),
    ('exemple-demo-produit.webp', 'Exemple de démo produit : « Composition naturelle. »', 'Page web produit', 'tag-bleu', 'démo vidéo', "L'Oréal"),
    ('exemple-microlearning.webp', 'Exemple de microlearning vertical : « Le réflexe sécurité n°3 »', 'Formation', 'tag-orange', 'E-learning SCORM', 'SNCF'),
]


exemples = F('Avant Après', ['section', 'halo-doux'], tag='section', ancre='exemples', enfants=[
    F('Exemples · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Exemples', '00:04', 'Avant → Après', [('Ce que ça donne, <em>concrètement.</em>', 'h2', ['titre-lg'])]),
        F('Exemples · grille', ['grille-3'], enfants=[exemple(n, *e) for n, e in enumerate(EXEMPLES, 1)]),
        F('Exemples · appel', ['rangee'], 'justify-content: center; margin-top: 64px; text-align: center;', enfants=[
            P('Exemples · question', 'Et avec vos contenus, <em>ça donnerait quoi&nbsp;?</em>', ['accroche']),
            B('Exemples · bouton', 'Réserver un échange', '/contact/', ['bouton-principal']),
        ]),
    ]),
])

# --------------------------------------------------------------------------------------------
# 00:05 Le meilleur de l'IA
# --------------------------------------------------------------------------------------------

LIGNE = 'display: flex; flex-direction: row; align-items: center; gap: 14px; padding: 0;'


def liste_icones(prefixe, lignes):
    return F(prefixe, ['liste-icones'], enfants=[
        F(prefixe + ' · ' + texte, ['ligne-icone'], enfants=[
            I(prefixe + ' · icône · ' + texte, 'ia-icone-' + icone + '.webp', cls=['icone-liste'], taille='thumbnail'),
            P(prefixe + ' · texte · ' + texte, texte, ['texte']),
        ]) for icone, texte in lignes
    ])


astuce_ecran = P('Écran · astuce', 'Essayez un autre format&nbsp;!', ['annotation-ecran'])
astuce_ecran.cfg['_cssid'] = 'rl-ecran-astuce'


def version_ecran(langue, haut, titre, sous, cachee):
    return F('Écran · version ' + langue.upper(), ['version-langue'] + (['version-cachee'] if cachee else []), ancre='rl-version-' + langue, enfants=[
        P('Écran · ' + langue.upper() + ' · haut', haut, ['ecran-haut']),
        P('Écran · ' + langue.upper() + ' · titre', titre, ['ecran-titre']),
        P('Écran · ' + langue.upper() + ' · sous-titre', sous, ['ecran-sous-titre']),
    ])


def membre(prefixe, cle, nom, poste, sombre=False):
    return F(prefixe + ' · ' + nom, ['membre-equipe'], enfants=[
        I(prefixe + ' · ' + nom + ' · photo', 'equipe-' + cle + '.jpg', nom + ', ' + poste, ['portrait'] + (['portrait-sombre'] if sombre else []), taille='medium'),
        P(prefixe + ' · ' + nom + ' · prénom', nom, ['nom-membre']),
        P(prefixe + ' · ' + nom + ' · poste', poste, ['poste-membre']),
    ])


entete_ia = entete('IA', '00:05', 'Sous le capot', [("Le meilleur <em>de l'IA.</em>", 'h2', ['titre-xl'])],
                   intro='Nous orchestrons les meilleures IA du marché au sein de notre <strong>IA Factory</strong>. Pilotée par notre équipe tech, notre plateforme agence vidéo génère des pistes de scénarios, des storyboards et des premières versions. <strong>Nos créas choisissent, corrigent, adaptent… et perfectionnent chaque vidéo.</strong>')
def badges(prefixe, style, clair=False):
    return F(prefixe + ' · badges', ['rangee'] + (['badges-clairs'] if clair else []), style, enfants=[
        F(prefixe + ' · badge · ' + texte, ['badge-securite'], enfants=[
            I(prefixe + ' · badge · ' + texte + ' · icône', 'badge-' + icone + '.webp', cls=['icone-badge'], taille='thumbnail'),
            P(prefixe + ' · badge · ' + texte + ' · texte', texte),
        ]) for icone, texte in (('securite', 'IA sécurisée'), ('europe', 'Données hébergées en Europe'), ('rgpd', 'Conforme RGPD'))
    ])


entete_ia.enfants.append(badges('IA', 'margin-top: 8px;'))

ia = F("Le meilleur de l'IA", ['section', 'section-sombre', 'fond-grille', 'halos-ia'], tag='section', ancre='ia', enfants=[
    F('IA · contenu', ['conteneur'], COLONNE, enfants=[
        entete_ia,
        F('IA · schéma', ['grille-schema'], enfants=[
            F('IA · factory', ['carte-verre', 'carte-ia'], enfants=[
                F('Factory · tête', None, LIGNE + ' min-height: 84px;', enfants=[
                    I('Factory · icône', 'ia-icone-factory.webp', cls=['icone-carte'], taille='thumbnail'),
                    F('Factory · titres', None, COLONNE, enfants=[
                        P('Factory · rôle', 'Propose · génère · décline', ['label', 'label-violet']),
                        H('Factory · titre', 'Notre IA Factory', 'h3', ['titre-xs']),
                    ]),
                ]),
                liste_icones('Factory · liste', [('scenario', 'Pistes de scénario'), ('storyboards', 'Storyboards'), ('da', 'Pistes de DA'), ('images', 'Images et illustrations'), ('motion', 'Habillage et motion'), ('voix', 'Voix off'), ('son', 'Sound design'), ('sous-titres', 'Sous-titres et traductions'), ('formats', 'Déclinaisons de formats'), ('versions', 'Premières versions')]),
            ]),
            F('IA · centre', ['colonne-flux'], enfants=[
                P('Centre · vos contenus', 'Vos contenus &amp; vos briefs', ['pilule-flux']),
                I('Centre · espace projet', 'ia-espace-projet.webp', 'Votre espace projet : notre IA propose, nos créas corrigent. Vous suivez, échangez et validez.', ['illustration-hub']),
            ]),
            F('IA · créas', ['carte-verre', 'carte-humain'], enfants=[
                F('Créas · tête', None, LIGNE + ' min-height: 84px;', enfants=[
                    F('Créas · visages', ['visages'], enfants=[I('Créas · visage %d' % i, 'direction-%d.jpg' % i, taille='thumbnail') for i in (1, 2, 3)]),
                    F('Créas · titres', None, COLONNE + ' min-width: 0;', enfants=[
                        P('Créas · rôle', 'Choisit · corrige · adapte', ['label', 'label-peche']),
                        H('Créas · titre', 'Directeur artistique,<br>chef de projet<br>&amp; motion designer', 'h3', ['titre-xs']),
                    ]),
                ]),
                liste_icones('Créas · liste', [('intention', "Note d'intention"), ('planning', 'Planning et suivi de production'), ('piste', 'Choix de la piste'), ('direction', 'Direction artistique'), ('charte', 'Respect de votre charte'), ('main', 'Animation à la main'), ('montage', 'Rythme et montage'), ('corrections', 'Corrections et finitions'), ('cible', 'Adaptation à votre cible'), ('validation', 'Validation finale')]),
            ]),
        ]),
        F('IA · votre vidéo', ['suite-fleche'], 'display: flex; flex-direction: column; align-items: center; gap: 0; width: 100%; max-width: 620px; margin: 72px auto 0; padding: 0;', enfants=[
            astuce_ecran,
            F('Écran · boutons', ['rangee'], 'justify-content: center; margin-bottom: 18px;', enfants=[
                F('Écran · formats', ['groupe-choix'], enfants=[P('Écran · formats · nom', 'Format', ['nom-groupe'])] + [
                    B('Écran · format ' + f, f, '#rl-format-' + f.replace(':', '-'), ['choix-ecran']) for f in ('16:9', '9:16', '1:1')]),
                F('Écran · langues', ['groupe-choix'], enfants=[P('Écran · langues · nom', 'Langue', ['nom-groupe'])] + [
                    B('Écran · langue ' + l, l, '#rl-langue-' + l.lower(), ['choix-ecran']) for l in ('FR', 'EN', 'ES')]),
            ]),
            F('Écran · scène', ['scene-ecran'], 'width: 100%;', enfants=[
                F('Écran · cadre', ['ecran-cadre'], ancre='rl-ecran', enfants=[
                    F('Écran · vidéo', ['ecran-video'], enfants=[
                        D('Écran · fond', ['ecran-fond'], enfants=[I('Écran · image de fond', 'pourqui-interne.jpg', cls=['image-couvrante'], taille='large')]),
                        version_ecran('fr', 'Votre vidéo · 1:28', 'Bienvenue<br><em>chez nous.</em>', '«&nbsp;Votre premier jour commence ici.&nbsp;»', False),
                        version_ecran('en', 'Your video · 1:28', 'Welcome<br><em>aboard.</em>', '“Your first day starts here.”', True),
                        version_ecran('es', 'Tu vídeo · 1:28', 'Bienvenido<br><em>a bordo.</em>', '«&nbsp;Tu primer día empieza aquí.&nbsp;»', True),
                        I('Écran · lecture', 'bouton-lecture.png', cls=['bouton-lecture', 'lecture-ecran'], taille='thumbnail'),
                    ]),
                ]),
            ]),
            P('Écran · légende', 'Votre vidéo, <em>prête à publier.</em>', ['legende-ecran'], 'margin-top: 20px;'),
            P('Écran · sous-légende', 'Tous les formats, toutes les langues, à votre charte.', ['texte-petit'], 'margin-top: 4px; text-align: center;'),
        ]),
        F('IA · experts', None, COLONNE + ' margin-top: 104px;', enfants=[
            H('Experts · titre', 'Nos experts <em>IA.</em>', 'h3', ['titre-sm']),
            F('Experts · portraits', ['grille-equipe', 'defile-partout'], 'margin-top: 36px;', enfants=[
                membre('Experts', 'ronan', 'Ronan', 'Directeur Technique', True),
                membre('Experts', 'marion-l', 'Marion', 'Développeuse Full-Stack', True),
                membre('Experts', 'ines', 'Inès', 'DevOps', True),
                membre('Experts', 'hakim', 'Hakim', 'Développeur Back-End', True),
                membre('Experts', 'maxime', 'Maxime', 'Product Manager Senior', True),
                membre('Experts', 'james', 'James', 'Senior Developer and Audio Engineer', True),
                membre('Experts', 'nathaniel', 'Nathaniel', 'Fullstack Javascript developer', True),
            ]),
        ]),
    ]),
])

# --------------------------------------------------------------------------------------------
# 00:06 Le meilleur de l'humain
# --------------------------------------------------------------------------------------------

def portraits_equipe(defile=False):
    """Portraits de « Le réseau de talents » : en grille centrée, ou en bande qui défile (comme les logos)."""
    membres = [
        membre('Équipe', 'tomasz', 'Tomasz', 'Motion Designer'),
        membre('Équipe', 'thomas', 'Thomas', 'Directeur Artistique'),
        membre('Équipe', 'alex', 'Alex', 'Responsable Équipe Motion Design'),
        membre('Équipe', 'victor', 'Victor', 'Motion Designer'),
        membre('Équipe', 'vincent', 'Vincent', 'Cadreur'),
        membre('Équipe', 'sophie', 'Sophie', 'Cheffe de Projet'),
        membre('Équipe', 'marion-t', 'Marion', 'Responsable Agence vidéo'),
        membre('Équipe', 'angie', 'Angie', 'Motion Designer'),
    ]
    if not defile:
        return F('Équipe · portraits', ['grille-equipe', 'defile-partout'], 'margin-top: 36px;', enfants=membres)
    return F('Équipe · bande', ['masque-bords'], 'margin-top: 36px;', enfants=[
        F('Équipe · portraits', ['equipe-defilante'], enfants=membres),
    ])


def bloc_humain(defile=False):
    return F("Le meilleur de l'humain", ['section', 'section-chaude', 'halos-chauds'], tag='section', ancre='humain', enfants=[
    F('Humain · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Humain', '00:06', 'Derrière chaque vidéo', [("Le meilleur <em>de l'humain.</em>", 'h2', ['titre-xl'])],
               intro="<strong>L'IA va vite. Les créatifs de notre agence vidéo font la différence.</strong> Une équipe créa derrière chaque vidéo pour un résultat qui accroche et respecte votre charte."),
        F('Humain · direction artistique', ['colonnes-media'], 'margin-top: 14px;', enfants=[
            D('DA · visuel', None, 'position: relative; padding: 50px 0 60px; @media(--tablet) { padding: 0; }', enfants=[
                P('DA · note accroche', 'accroche dès la 1<sup>re</sup> seconde', ['note-main'], 'position: absolute; left: 6px; top: 0; z-index: 2;'),
                I('DA · flèche', 'fleche-annotation.png', style='position: absolute; left: 300px; top: 14px; z-index: 2; width: 46px; @media(--tablet) { display: none; }', taille='medium'),
                I('DA · vidéo annotée', 'humain-direction.webp', "Une vidéo en motion 2D, « La semaine de 4 jours », annotée par le directeur artistique : titre et logo entourés.", ['illustration-cadre']),
                P('DA · note rythme', 'plus de rythme ici', ['note-main'], 'position: absolute; left: 30px; bottom: 6px; z-index: 2;'),
                P('DA · note charte', 'charte respectée', ['note-main'], 'position: absolute; right: 4px; bottom: 6px; z-index: 2;'),
            ]),
            F('DA · colonne texte', None, COLONNE, enfants=[
                P('DA · étiquette', 'Direction artistique', ['pilule-label']),
                H('DA · titre', 'Votre directeur artistique <b>dédié.</b>', 'h3', ['titre-sm'], 'margin-top: 18px;'),
                P('DA · texte', "Il connaît votre charte par cœur et la fait vivre&nbsp;: chaque vidéo accroche dès la première seconde, garde le rythme et reste fidèle à votre marque.", ['texte'], 'margin-top: 14px;'),
                F('DA · liste wrap', None, 'padding: 0; margin-top: 20px;', enfants=[liste_coches('DA · liste', ['Votre directeur artistique dédié à votre compte', 'Avec une direction créative exigeante sur chaque livrable', 'Un interlocuteur qui connaît vos enjeux et votre charte', 'Le regard final, toujours humain'])]),
                F('DA · contact', ['carte-contact'], 'margin-top: 26px;', enfants=[
                    I('DA · contact · photo', 'equipe-thomas.jpg', 'Thomas, votre directeur artistique', ['portrait', 'portrait-petit'], taille='thumbnail'),
                    P('DA · contact · texte', '<strong>Thomas</strong><br>votre directeur artistique', ['texte-petit']),
                ]),
            ]),
        ]),
        F('Humain · équipe', None, COLONNE + ' margin-top: 110px;', enfants=[
            H('Équipe · titre', 'Le réseau de talents qui <em>sublime vos vidéos.</em>', 'h3', ['titre-sm']),
            portraits_equipe(defile),
        ]),
    ]),
])


humain = bloc_humain()
humain_defile = bloc_humain(True)

# --------------------------------------------------------------------------------------------
# 00:07 L'offre (version courte de l'accueil)
# --------------------------------------------------------------------------------------------

def formule(nom, cls, prix, prix_cls, annuel, resume, resume_cls, lignes, badge=None):
    enfants = [P(nom + ' · badge', badge, ['badge-offre'])] if badge else []
    enfants += [
        H(nom + ' · nom', nom, 'h3', ['titre-xs']),
        P(nom + ' · prix', prix, ['prix'] + prix_cls),
        P(nom + ' · annuel', annuel, ['texte-petit'], 'margin-top: -10px;'),
        P(nom + ' · résumé', resume, ['resume-offre'] + resume_cls),
        F(nom + ' · coches wrap', None, 'padding: 0;', enfants=[liste_coches(nom + ' · coches', lignes)]),
    ]
    return F('Formule · ' + nom, ['carte-pleine', 'carte-prix'] + cls, enfants=enfants, tag='article')


offre = F("L'offre", ['section', 'halos-offre'], tag='section', ancre='offres', enfants=[
    F('Offre · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Offre', '00:07', "L'offre", [('Un prix fixe. <em>Des vidéos sans fin.</em>', 'h2', ['titre-lg'])],
               intro='Deux formules, un abonnement annuel, une qualité garantie. <strong>Et comme le prix est fixe, plus vous faites de vidéos, moins chacune vous coûte avec notre agence vidéo.</strong>'),
        F('Offre · formules', ['grille-2'], 'align-items: stretch;', enfants=[
            formule('Création illimitée', [], '1&nbsp;250&nbsp;€<span> / mois</span>', [], 'Soit 15&nbsp;000&nbsp;€ / an', 'Tous vos contenus et vos projets, en vidéo', [],
                    ['Vos écrits, vos vidéos et vos nouveaux projets', 'Motion design 2D et 3D, montage, voix off', 'Sous-titres, langues et tous les formats', 'Un directeur artistique et un chef de projet dédiés']),
            formule('Création + Tournage', ['section-sombre', 'carte-prix-sombre'], '2&nbsp;080&nbsp;€<span> / mois</span>', ['prix-degrade'], 'Soit 25&nbsp;000&nbsp;€ / an', 'Tout Création, plus le tournage et le motion fait main', ['resume-offre-sombre'],
                    ['Captation offerte, partout en France', 'Interviews, témoignages et événements', 'Avatars et vidéos produit', 'Motion 100&nbsp;% fait main, sans IA'], badge='Le plus complet'),
        ]),
        F('Offre · promesses', None, COLONNE + ' margin-top: 44px; padding: 0;', enfants=[
            H('Promesses · titre', "L'illimité qui tient <em>ses promesses.</em>", 'h3', ['titre-xs'], 'text-align: center;'),
            F('Promesses · cartes', ['cartes-mini'], enfants=[
                F('Promesse %d' % n, ['carte-verre', 'carte-mini'], enfants=[
                    I('Promesse %d · chiffre' % n, 'chiffre-%d.webp' % n, cls=['chiffre-mini'], taille='medium'),
                    H('Promesse %d · titre' % n, t, 'h4', ['titre-mini']),
                    P('Promesse %d · note' % n, m, ['note-jeu']),
                ]) for n, (t, m) in enumerate([
                    ('Un projet traité à fond, à la fois.', 'focus total'),
                    ('1 projet = 1 vidéo livrée.', 'prête à poster'),
                    ('Des allers-retours cadrés.', 'sans ping-pong'),
                    ('1 abonnement par équipe.', "com', market', RH"),
                ], 1)
            ]),
        ]),
        F('Offre · boutons', ['rangee'], 'justify-content: center; margin-top: 36px;', enfants=[
            B('Offre · bouton principal', 'Réserver un échange', '/contact/', ['bouton-principal']),
            B('Offre · bouton secondaire', 'Voir les offres', '/#offres', ['bouton-verre']),
        ]),
    ]),
])

# --------------------------------------------------------------------------------------------
# 00:08 L'équipe (Née chez Pitchy)
# --------------------------------------------------------------------------------------------

def chiffre(nom, chiffres, lu, libelle):
    nombre = [I(nom + ' · chiffre %d' % (i + 1), 'chiffre-' + c + '.webp', taille='medium') for i, c in enumerate(chiffres)]
    nombre.append(P(nom + ' · valeur lue', lu, ['texte-masque']))
    return F('Chiffre · ' + nom, None, enfants=[
        F(nom + ' · nombre', ['chiffre-verre'], enfants=nombre),
        P(nom + ' · libellé', libelle, ['libelle-chiffre']),
    ])


entete_equipe = entete('Équipe', '00:08', "L'équipe", [('Née chez <em>Pitchy.</em>', 'h2', ['titre-lg'])])
entete_equipe.enfants += [
    P('Équipe · texte 1', "<a href=\"/agence/\">L'agence vidéo Rolling</a> est lancée par les <a href=\"https://www.pitchy.fr/?utm_source=Pitchy&amp;utm_medium=site&amp;utm_campaign=backlink_rolling\" target=\"_blank\">équipes de Pitchy</a>, la plateforme française de création vidéo qui équipe les grandes entreprises depuis 13&nbsp;ans. Même exigence, nouvelle promesse&nbsp;: <strong>cette fois, c'est nous, l'agence vidéo, qui produisons.</strong>", ['texte']),
    P('Équipe · texte 2', 'Un studio motion intégré, une équipe tech qui industrialise la production, et treize ans passés à comprendre comment les grands comptes font et regardent de la vidéo.', ['texte']),
]

equipe = F('Née chez Pitchy', ['section'], tag='section', enfants=[
    F('Équipe · contenu', ['conteneur'], COLONNE, enfants=[
        F('Équipe · présentation', None, 'max-width: 820px; padding: 0;', enfants=[entete_equipe]),
        D('Équipe · chiffres', ['lueur-peche'], 'padding: 0;', enfants=[
            F('Chiffres · plaque', ['plaque-chiffres'], enfants=[
                chiffre('Ans', ['1', '3'], '13', 'ans de vidéo pour les entreprises'),
                chiffre('Entreprises', ['plus', '5', '0', '0'], '+500', 'grandes entreprises équipées'),
                chiffre('Studio', ['1'], '1', 'studio motion &amp; tournage intégré'),
                chiffre('Plateforme', ['1'], '1', 'plateforme de production propriétaire'),
            ]),
        ]),
        F('Équipe · témoignage', ['carte-verre', 'citation', 'carte-citation'], 'margin-top: 64px;', enfants=[
            I('Témoignage · photo', 'temoin-julie-charlemagne.jpg', 'Julie Charlemagne', ['portrait', 'portrait-moyen'], taille='thumbnail'),
            F('Témoignage · texte', None, COLONNE, enfants=[
                P('Témoignage · citation', "«&nbsp;On n'avait pas la bande passante, et on n'avait pas l'expertise. Donc on devait absolument faire appel à quelqu'un qui avait le savoir-faire et qui était professionnel et l'équipe Rolling (ex Pitchy Studio) nous a tout de suite rassuré sur leur accompagnement sur mesure si bien de l'expression des besoins jusqu'à la livraison des vidéos.&nbsp;»", ['texte-citation']),
                P('Témoignage · auteur', '<strong>Julie Charlemagne</strong> - Responsable Fonctionnel SIRH, Groupement Mousquetaires', ['texte-petit'], 'margin-top: 16px;'),
            ]),
            B('Témoignage · bouton', 'Voir le cas client', '/temoignages/', ['bouton-principal', 'bouton-petit']),
        ]),
    ]),
])

# --------------------------------------------------------------------------------------------
# 00:09 FAQ
# --------------------------------------------------------------------------------------------

QUESTIONS = [
    ('«&nbsp;Illimité&nbsp;», vraiment&nbsp;?', "Oui&nbsp;: nous ne comptons pas les vidéos. L'agence vidéo Rolling traite un projet à fond à la fois, puis nous enchaînons sur le suivant. C'est ce qui rend l'illimité possible, avec une qualité garantie sur chaque vidéo dans notre agence vidéo."),
    ('La captation, vraiment offerte&nbsp;?', 'Et oui, avec la <a href="/#offres">formule Création&nbsp;+&nbsp;Tournage</a>&nbsp;! Nos équipes se déplacent partout en France pour filmer vos collaborateurs, vos événements et vos produits, un projet à la fois.'),
    ("Le meilleur de l'humain et de l'IA, concrètement&nbsp;?", "Nos IA accélèrent tout ce qui peut l'être&nbsp;: pistes créatives, voix off, sous-titres, traductions, déclinaisons. Nos créas gardent la direction artistique, l'animation à la main et la validation finale. C'est ce qui permet l'illimité, sans rien lâcher sur la qualité."),
    ('Et nos nouveaux projets&nbsp;?', 'Bien sûr. Lancements, événements, campagnes&nbsp;: tout nouveau projet entre dans le même flux, avec la même équipe et la même charte.'),
    ('Et si nous avons déjà nos propres images&nbsp;?', "Envoyez-nous vos rushs&nbsp;: leur montage entre dans l'illimité, dès la formule Création."),
    ('Que devons-nous fournir&nbsp;?', "Vos contenus, vos idées de projets et votre charte graphique. Ensuite, nous nous occupons de tout le reste, de la stratégie vidéo annuelle jusqu'à la livraison."),
]

faq = F('FAQ', ['section', 'halo-lilas-doux'], tag='section', enfants=[
    F('FAQ · contenu', ['conteneur', 'conteneur-etroit'], COLONNE, enfants=[
        entete('FAQ', '00:09', 'Les questions que vous nous posez', [('Avant de dire <em>«&nbsp;trop beau pour être vrai&nbsp;»</em>', 'h2', ['titre-md'])], style=None),
        F('FAQ · questions', ['liste-questions'], enfants=[
            F('Question %d' % n, ['carte-verre', 'carte-question'], enfants=[
                H('Question %d · titre' % n, q, 'h3', ['titre-question']),
                P('Question %d · réponse' % n, r, ['texte']),
            ]) for n, (q, r) in enumerate(QUESTIONS, 1)
        ]),
        F('FAQ · appel', ['carte-verre', 'carte-appel'], 'margin-top: 26px;', enfants=[
            P('FAQ · appel · texte', 'Une autre question&nbsp;? <em>Nous y répondons en 30&nbsp;minutes.</em>', ['texte-appel']),
            B('FAQ · appel · bouton', 'Réserver un échange', '/contact/', ['bouton-principal', 'bouton-petit']),
        ]),
    ]),
])

# --------------------------------------------------------------------------------------------
# Appel final (#contact)
# --------------------------------------------------------------------------------------------

final = F('Appel final', ['section', 'section-sombre', 'section-finale', 'halo-centre', 'decors-final'], tag='section', ancre='contact', enfants=[
    I('Final · verre cannelé', 'final-verre-cannele.webp', cls=['decor-flottant'], taille='medium_large'),
    F('Final · contenu', ['conteneur'], COLONNE + ' align-items: center; z-index: 1;', enfants=[
        H('Final · titre', 'Vos vidéos&nbsp;? Nous nous en occupons.<br><em>Sans limite.</em>', 'h2', ['titre-lg', 'titre-souligne']),
        P('Final · texte', '30 minutes pour passer en revue vos contenus et vos projets. Vous repartez avec votre stratégie vidéo et vos 3&nbsp;premières vidéos à produire.', ['texte-intro'], 'margin-top: 34px; max-width: 600px;'),
        F('Final · bouton', None, 'display: flex; justify-content: center; margin-top: 38px; padding: 0;', enfants=[
            B('Final · réserver', 'Réserver un échange', '/contact/', ['bouton-soleil']),
        ]),
        badges('Final', 'justify-content: center; margin-top: 34px;'),
    ]),
])

# --------------------------------------------------------------------------------------------
# 00:10 Ressources (à placer où vous voulez) : vignette à la une + 4 rubriques. Les conteneurs « contexte-… »
# font lire aux balises le prochain webinar, le dernier guide… ; « si-contexte » / « sans-contexte » choisissent
# entre le contenu et l'état « Bientôt ».
# --------------------------------------------------------------------------------------------

def rubrique(nom, contexte, picto, titre, description, dernier, lien_texte, lien):
    """Carte d'une rubrique : « Bientôt » si elle est vide. dernier=None : la description reste affichée (blog, dont le
    dernier article est déjà dans la grande case)."""
    textes = [P('Rubrique %s · description' % nom, description, ['texte-petit'])] if dernier is None else [
        P('Rubrique %s · description' % nom, description, ['texte-petit', 'sans-contexte']),
        P('Rubrique %s · dernier' % nom, dernier, ['texte-petit', 'si-contexte'])]
    return F('Rubrique ' + nom, ['carte-verre', 'carte-rubrique', 'contexte-' + contexte], enfants=[
        I('Rubrique %s · picto' % nom, picto, cls=['picto-rubrique'], taille='medium'),
        H('Rubrique %s · titre' % nom, titre, 'h3', ['titre-xs']),
        *textes,
        P('Rubrique %s · bientôt' % nom, 'Bientôt', ['etiquette-bientot', 'sans-contexte']),
        B('Rubrique %s · lien' % nom, lien_texte, lien, ['temoin-lien', 'si-contexte'], 'margin-top: auto;'),
    ])


ressources = F('Ressources', ['section', 'halos-cotes'], tag='section', ancre='ressources', enfants=[
    F('Ressources · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Ressources', '00:10', 'Ressources', [('Pour aller plus loin <em>en vidéo.</em>', 'h2', ['titre-lg'])],
               intro='Conseils, guides à télécharger, webinars en direct&nbsp;: nos ressources gratuites pour lancer la vidéo dans vos équipes.'),
        F('Ressources · grille', ['ressources-grille'], 'margin-top: 56px;', enfants=[
            F('À la une', ['ressource-une', 'contexte-dernier-article'], enfants=[
                D('À la une · vignette', ['cadre-verre', 'si-contexte'], enfants=[
                    D('À la une · photo', ['cadre-photo', 'une-photo', 'une-sans-photo'], enfants=[
                        I('À la une · image', DYN('rolling-image', image='une', source='dernier-article'), cls=['image-couvrante', 'si-image'], taille='large'),
                        P('À la une · étiquette', 'Dernier article', ['bandeau-video']),
                        F('À la une · plaque', ['plaque-une'], enfants=[
                            H('À la une · titre', DYN('rolling-article', info='titre', source='dernier-article'), 'h3', ['titre-une']),
                            P('À la une · lecture', DYN('rolling-article', info='lecture_c', source='dernier-article'), ['texte-une']),
                            B('À la une · lire', "Lire l'article", DYN('rolling-lien', lien='fiche', source='dernier-article'), ['bouton-soleil', 'bouton-petit']),
                        ]),
                    ]),
                ]),
                D('À la une · invitation', ['cadre-verre', 'sans-contexte'], enfants=[
                    D('Invitation · fond', ['cadre-photo', 'une-photo', 'une-sans-photo'], enfants=[
                        P('Invitation · étiquette', 'Bientôt', ['bandeau-video']),
                        F('Invitation · plaque', ['plaque-une'], enfants=[
                            H('Invitation · titre', 'Nos premiers articles arrivent.', 'h3', ['titre-une']),
                            P('Invitation · texte', 'Laissez votre e-mail, nous vous prévenons dès leur sortie.', ['texte-une']),
                            W('Invitation · formulaire HubSpot', 'html', html='Collez ici le code du formulaire HubSpot (cet élément est un bloc HTML).'),
                        ]),
                    ]),
                ]),
            ]),
            F('Ressources · rubriques', ['grille-rubriques'], enfants=[
                rubrique('blog', 'dernier-article', 'picto-blog.webp', 'Le blog', 'Des conseils concrets pour vos vidéos.', None, 'Lire le blog', '/blog/'),
                rubrique('guides', 'dernier-guide', 'picto-guides.webp', 'Guides et REX', 'Guides pratiques et retours d’expérience clients, à télécharger.', DYN('rolling-article', info='titre', source='dernier-guide'), 'Voir les guides et REX', '/guides/'),
                rubrique('webinars', 'prochain-webinar', 'picto-webinars.webp', 'Les webinars', 'En direct avec nos équipes.', DYN('rolling-webinar', info='complete', source='prochain-webinar'), 'Voir les webinars', '/webinars/'),
                rubrique('replays', 'dernier-replay', 'picto-replays.webp', 'Les replays', 'Les webinars, à revoir.', DYN('rolling-article', info='titre', source='dernier-replay'), 'Voir les replays', '/replays/'),
            ]),
        ]),
    ]),
])

BLOCS = [
    ('01-hero', 'Rolling · 01 Hero', hero),
    ('02-logos', 'Rolling · 02 Ils nous font confiance', logos),
    ('03-showreel', 'Rolling · 03 Showreel', showreel),
    ('04-pourquoi', 'Rolling · 04 Pourquoi la vidéo', pourquoi),
    ('05-pour-qui', 'Rolling · 05 Pour qui', pour_qui),
    ('06-methode', 'Rolling · 06 La méthode', methode),
    ('07-exemples', 'Rolling · 07 Avant Après', exemples),
    ('08-ia', "Rolling · 08 Le meilleur de l'IA", ia),
    ('09-humain', "Rolling · 09 Le meilleur de l'humain", humain),
    ('10-offre', "Rolling · 10 L'offre", offre),
    ('11-equipe', 'Rolling · 11 Née chez Pitchy', equipe),
    ('12-faq', 'Rolling · 12 FAQ', faq),
    ('14-ressources', 'Rolling · Ressources (blog, guides, webinars, replays)', ressources),
    ('13-final', 'Rolling · 13 Appel final', final),
]

# Blocs en plus, hors « Page complète (accueil) » : variantes au choix.
BLOCS_VARIANTES = [
    ('01-hero-maquette', 'Rolling · 01 Hero (version maquette : grande photo)', hero_maquette),
    ('09-humain-defile', "Rolling · 09 Le meilleur de l'humain (version équipe qui défile)", humain_defile),
    ('03-showreel-fichier', 'Rolling · 03 Showreel (version fichier vidéo de la médiathèque)', showreel_fichier),
    ('15-newsletter', 'Rolling · Newsletter (bandeau à placer où vous voulez)', newsletter_seule),
]

# --------------------------------------------------------------------------------------------
# Modèles du site (livraison 3) : cartes des listes et fiches. Les textes viennent des contenus de
# l'administration par les balises « Rolling » ; les parties facultatives portent une classe repère si-…
# --------------------------------------------------------------------------------------------

FICHE = DYN('rolling-lien', lien='fiche')


def avant_apres(prefixe):
    return F(prefixe + ' · avant après', ['avant-apres', 'si-avant'], enfants=[
        P(prefixe + ' · avant (orange)', DYN('rolling-champ', champ='avant'), ['tag-orange', 'sans-tonalite--bleu']),
        P(prefixe + ' · avant (bleu)', DYN('rolling-champ', champ='avant'), ['tag-bleu', 'si-tonalite--bleu']),
        P(prefixe + ' · après', DYN('rolling-champ', champ='apres'), ['si-apres']),
    ])


carte_realisation = F('Carte réalisation', ['carte-liste'], tag='article', enfants=[
    F('Réalisation · vignette', ['vignette-video', 'vignette-lien', 'si-image'], lien=FICHE, enfants=[
        D('Réalisation · cadre', ['cadre-photo', 'cadre-16-9'], enfants=[
            I('Réalisation · image', DYN('rolling-image', image='une'), cls=['image-couvrante'], taille='large'),
            P('Réalisation · format', DYN('rolling-terme', taxonomie='rolling_format'), ['bandeau-video', 'si-format']),
            P('Réalisation · durée', DYN('rolling-champ', champ='duree'), ['duree', 'si-duree']),
            P('Réalisation · sans son', 'Extrait · sans son', ['pastille-sans-son', 'si-sans-son']),
            lecture('Réalisation · lecture'),
        ]),
    ]),
    F('Réalisation · textes', ['pile-serree'], enfants=[
        P('Réalisation · client', DYN('rolling-champ', champ='client'), ['label', 'si-client']),
        H('Réalisation · titre', DYN('rolling-titre', forme='titre'), 'h3', ['titre-xs', 'lien-titre'], lien=FICHE),
        B('Réalisation · lien', 'Voir la réalisation', FICHE, ['temoin-lien']),
    ]),
    avant_apres('Réalisation'),
])


# 0.7.4 : carte réalisation au format des Avant → Après de l'accueil (nom du client sur l'image, flèche vers la fiche).
carte_exemple = F('Carte réalisation (Avant → Après)', ['carte-verre', 'carte-exemple'], lien=FICHE, enfants=[
    D('Réalisation exemple · image', ['cadre-exemple'], enfants=[
        I('Réalisation exemple · vignette', DYN('rolling-image', image='une'), cls=['image-vignette', 'si-image'], taille='medium_large'),
        P('Réalisation exemple · client', DYN('rolling-champ', champ='client'), ['pastille-client', 'si-client']),
        P('Réalisation exemple · sans son', 'Extrait · sans son', ['pastille-sans-son', 'si-sans-son']),
    ]),
    F('Réalisation exemple · bas', ['bas-exemple'], enfants=[
        F('Réalisation exemple · légende', ['rangee', 'si-avant'], enfants=[
            P('Réalisation exemple · avant (orange)', DYN('rolling-champ', champ='avant'), ['tag-orange', 'sans-tonalite--bleu']),
            P('Réalisation exemple · avant (bleu)', DYN('rolling-champ', champ='avant'), ['tag-bleu', 'si-tonalite--bleu']),
            P('Réalisation exemple · après', DYN('rolling-champ', champ='apres'), ['fleche-resultat', 'si-apres']),
        ]),
        H('Réalisation exemple · titre', DYN('rolling-titre', forme='titre'), 'h3', ['titre-xs', 'sans-avant']),
        P('Réalisation exemple · voir', 'Voir la réalisation', ['fleche-ronde']),
    ]),
])


def carte_temoignage(une=False):
    p = 'Témoin à la une' if une else 'Témoin'
    return F('Carte témoignage' + (' à la une' if une else ''), ['carte-verre', 'temoin'] + (['temoin-une'] if une else []), tag='article', enfants=[
        D(p + ' · vidéo', ['vignette-video', 'vignette-lecteur', 'si-video-liee'], 'margin-bottom: 6px;', enfants=[
            W(p + ' · vidéo · lecteur', 'rolling-video', source='realisation', apercu='image', priorite='bas'),
        ]),
        F(p + ' · haut', ['temoin-haut'], enfants=[
            I(p + ' · logo', DYN('rolling-image', image='logo'), cls=['temoin-logo', 'si-logo'], taille='medium'),
            P(p + ' · métier', DYN('rolling-terme', taxonomie='rolling_metier'), ['tag-orange', 'si-metier']),
        ]),
        P(p + ' · citation', DYN('rolling-champ', champ='citation'), ['temoin-citation', 'si-citation']),
        P(p + ' · chapô', DYN('rolling-champ', champ='chapo'), ['texte', 'sans-citation']),
        F(p + ' · auteur', ['temoin-auteur', 'si-auteur'], enfants=[
            I(p + ' · portrait', DYN('rolling-image', image='portrait'), cls=['portrait', 'portrait-petit', 'si-portrait'], taille='thumbnail'),
            F(p + ' · personne', ['pile-serree'], enfants=[
                P(p + ' · nom', DYN('rolling-champ', champ='auteur'), ['cas-info-valeur']),
                P(p + ' · poste', DYN('rolling-champ', champ='poste'), ['texte-petit', 'si-poste']),
            ]),
        ]),
        B(p + ' · lien cas client', 'Lire le cas client', FICHE, ['temoin-lien', 'si-recit']),
        B(p + ' · lien réalisation', 'Voir la réalisation', DYN('rolling-lien', lien='realisation'), ['temoin-lien', 'sans-recit', 'si-videos']),
    ])


carte_bulle = F('Bulle de citation', ['bulle-citation'], enfants=[
    P('Bulle · citation', DYN('rolling-champ', champ='citation'), ['bulle-texte']),
    P('Bulle · auteur', DYN('rolling-champ', champ='auteur'), ['bulle-auteur', 'si-auteur']),
    P('Bulle · poste', DYN('rolling-champ', champ='poste'), ['texte-petit', 'si-poste']),
])


carte_article = F('Carte article', ['carte-liste'], tag='article', enfants=[
    F('Article · vignette', ['vignette-lien', 'si-image'], 'padding: 0; border-radius: 22px;', enfants=[
        D('Article · cadre', ['cadre-photo', 'cadre-16-10'], enfants=[
            I('Article · image', DYN('rolling-image', image='une'), cls=['image-couvrante'], taille='medium_large'),
        ]),
    ]),
    F('Article · infos', ['rangee'], enfants=[
        P('Article · catégorie', DYN('rolling-terme', taxonomie='category'), ['tag-orange']),
        P('Article · lecture', DYN('rolling-article', info='lecture_c'), ['texte-petit']),
        P('Article · date', DYN('rolling-article', info='date'), ['texte-petit']),
    ]),
    H('Article · titre', DYN('rolling-article', info='titre'), 'h3', ['titre-xs', 'lien-titre'], lien=FICHE),
])

carte_article_une = F('Carte article à la une', ['carte-verre', 'carte-webinar-une'], tag='article', enfants=[
    F('Article à la une · vignette', ['vignette-lien', 'si-image'], 'padding: 0; border-radius: 20px;', enfants=[
        D('Article à la une · cadre', ['cadre-photo', 'cadre-16-10'], enfants=[
            I('Article à la une · image', DYN('rolling-image', image='une'), cls=['image-couvrante'], taille='large'),
        ]),
    ]),
    F('Article à la une · textes', None, COLONNE + ' gap: 14px; padding: 20px 0;', enfants=[
        F('Article à la une · infos', ['rangee'], enfants=[
            P('Article à la une · catégorie', DYN('rolling-terme', taxonomie='category'), ['tag-orange']),
            P('Article à la une · lecture', DYN('rolling-article', info='lecture_c'), ['texte-petit']),
            P('Article à la une · date', DYN('rolling-article', info='date'), ['texte-petit']),
        ]),
        H('Article à la une · titre', DYN('rolling-article', info='titre'), 'h2', ['titre-sm', 'lien-titre'], lien=FICHE),
        P('Article à la une · extrait', DYN('rolling-article', info='extrait'), ['texte']),
        B('Article à la une · bouton', "Lire l'article", FICHE, ['bouton-principal', 'bouton-petit']),
    ]),
])

aucun_webinar = F('Aucun webinar', ['carte-verre', 'carte-vide'], enfants=[
    P('Aucun webinar · titre', 'Pas de webinar programmé pour le moment.', ['titre-xs']),
    P('Aucun webinar · texte', 'Nos prochains rendez-vous arrivent bientôt. En attendant, nos webinars passés sont à revoir en replay.', ['texte'], 'max-width: 560px;'),
    F('Aucun webinar · boutons', ['rangee'], 'justify-content: center;', enfants=[
        B('Aucun webinar · replays', 'Voir les replays', '/replays/', ['bouton-principal', 'bouton-petit']),
        B('Aucun webinar · échange', 'Réserver un échange', '/contact/', ['bouton-verre', 'bouton-petit']),
    ]),
])

HUBSPOT = DYN('rolling-lien', lien='lien')
TIMECODE_DOC = DYN('rolling-champ', champ='timecode')
def ligne_pdf(p, cls=None):
    """Ligne « PDF · 4 pages · 5 min de lecture » sous le bouton."""
    return F(p + ' · infos du PDF', ['sous-doc'] + (cls or []), enfants=[
        P(p + ' · PDF', 'PDF', ['info-doc']),
        P(p + ' · pages', DYN('rolling-champ', champ='pages', avant='· ', apres=' pages'), ['info-doc', 'si-pages']),
        P(p + ' · lecture', DYN('rolling-champ', champ='lecture', avant='· ', apres=' min de lecture'), ['info-doc', 'si-lecture']),
    ])


# Carte guide / REX « viseur » (0.7.29) : une seule carte pour les deux ; le thème garde la version qui convient
# (repères « sans-retour-experience » / « si-retour-experience »). Boutons à la même hauteur : bouton en bas + une ligne dessous.
carte_guide = F('Carte guide ou REX', ['enveloppe-doc'], enfants=[
    F('Guide', ['carte-doc', 'sans-retour-experience'], tag='article', enfants=[
        D('Guide · viseur', ['viseur-doc'], enfants=[
            I('Guide · halo', DYN('rolling-image', image='une'), cls=['halo-doc', 'si-image'], taille='medium'),
            I('Guide · couverture', DYN('rolling-image', image='une'), cls=['couverture-doc', 'si-image'], taille='medium_large'),
            I('Guide · picto (sans image)', 'picto-guides.webp', cls=['picto-doc', 'sans-image'], taille='medium'),
            P('Guide · timecode', TIMECODE_DOC, ['timecode-doc', 'si-lecture']),
            P('Guide · étiquette', DYN('rolling-champ', champ='type_doc'), ['etiquette-doc', 'si-type-doc']),
            P('Guide · étiquette par défaut', 'Guide', ['etiquette-doc', 'sans-type-doc']),
        ]),
        F('Guide · textes', ['corps-doc'], enfants=[
            H('Guide · titre', DYN('rolling-article', info='titre'), 'h3', ['titre-doc'], lien=HUBSPOT),
            P('Guide · résumé', DYN('rolling-champ', champ='resume'), ['resume-doc', 'si-resume']),
            B('Guide · bouton', 'Télécharger le guide', HUBSPOT, ['bouton-doc']),
            ligne_pdf('Guide'),
        ]),
    ]),
    F('REX', ['carte-doc', 'carte-doc-rex', 'si-retour-experience'], tag='article', enfants=[
        D('REX · viseur', ['viseur-doc', 'viseur-rex'], enfants=[
            I('REX · photo du projet', DYN('rolling-image', image='une'), cls=['photo-doc', 'si-image'], taille='medium_large'),
            I('REX · logo (sans photo)', DYN('rolling-image', image='logo'), cls=['logo-doc', 'sans-image', 'si-logo'], taille='medium'),
            P('REX · timecode', TIMECODE_DOC, ['timecode-doc', 'si-lecture']),
            P('REX · étiquette', 'Retour d’expérience', ['etiquette-doc', 'etiquette-doc-rex']),
        ]),
        F('REX · textes', ['corps-doc'], enfants=[
            F('REX · Rolling × client', ['cobrand-doc'], enfants=[
                I('REX · logo Rolling', 'logo-rolling.png', 'Rolling', cls=['logo-rolling-doc'], taille='medium'),
                P('REX · croix', '×', ['croix-doc']),
                I('REX · logo du client', DYN('rolling-image', image='logo'), cls=['logo-client-doc', 'si-logo'], taille='medium'),
                P('REX · nom du client', DYN('rolling-champ', champ='client'), ['client-doc', 'sans-logo', 'si-client']),
            ]),
            H('REX · titre', DYN('rolling-article', info='titre'), 'h3', ['titre-doc'], lien=HUBSPOT),
            P('REX · résumé', DYN('rolling-champ', champ='resume'), ['resume-doc', 'si-resume']),
            B('REX · bouton', 'Télécharger le REX', HUBSPOT, ['bouton-doc', 'bouton-doc-rex']),
            B('REX · lien témoignage', 'Lire le témoignage', DYN('rolling-lien', lien='fiche', source='temoignage'), ['lien-doc', 'si-temoignage-recit']),
            ligne_pdf('REX', ['sans-temoignage-recit']),
        ]),
    ]),
])

def couvertures_rex(p, taille):
    """Couverture du retour d'expérience lu (image à la une, sinon logo du client du témoignage lié)."""
    return [
        D(p + ' · couverture', ['cadre-photo', 'cadre-4-3', 'si-image'], enfants=[
            I(p + ' · image', DYN('rolling-image', image='une'), cls=['image-couvrante'], taille=taille),
            P(p + ' · type', DYN('rolling-champ', champ='type_doc'), ['bandeau-video', 'si-type-doc']),
        ]),
        D(p + ' · couverture logo', ['couverture-logo', 'sans-image', 'si-temoignage-logo'], enfants=[
            I(p + ' · logo du client', DYN('rolling-image', image='logo', source='temoignage'), cls=['logo-couverture'], taille='medium'),
            P(p + ' · type (couverture logo)', DYN('rolling-champ', champ='type_doc'), ['bandeau-video', 'si-type-doc']),
        ]),
    ]


def couvertures_guide(p, taille):
    """Couverture du guide lu : image à la une, sinon logo du client (REX), sinon dégradé avec picto."""
    return couvertures_rex(p, taille) + [
        D(p + ' · couverture dégradé', ['couverture-degrade', 'sans-image', 'sans-temoignage-logo'], enfants=[
            I(p + ' · picto du guide', 'picto-guides.webp', cls=['picto-couverture'], taille='medium'),
        ]),
    ]


INSCRIPTION = DYN('rolling-lien', lien='inscription')
carte_webinar = F('Carte webinar', ['carte-verre', 'carte-webinar'], tag='article', enfants=[
    F('Webinar · date', ['webinar-date'], enfants=[
        P('Webinar · jour', DYN('rolling-webinar', info='jour'), ['webinar-jour']),
        P('Webinar · mois', DYN('rolling-webinar', info='mois'), ['webinar-mois']),
        P('Webinar · heure', DYN('rolling-webinar', info='heure'), ['webinar-heure']),
    ]),
    F('Webinar · textes', ['pile-serree'], enfants=[
        F('Webinar · infos', ['rangee'], enfants=[
            P('Webinar · thème', DYN('rolling-terme', taxonomie='rolling_theme'), ['tag-bleu', 'si-theme']),
            P('Webinar · durée', DYN('rolling-webinar', info='duree'), ['texte-petit']),
        ]),
        H('Webinar · titre', DYN('rolling-article', info='titre'), 'h3', ['titre-xs']),
        P('Webinar · intervenants', DYN('rolling-webinar', info='intervenants'), ['texte-petit', 'si-intervenants']),
    ]),
    B('Webinar · bouton', "S'inscrire", INSCRIPTION, ['bouton-principal', 'bouton-petit']),
])

carte_webinar_une = F('Prochain webinar', ['carte-verre', 'carte-webinar-une', 'webinar-une'], tag='article', enfants=[
    F('Prochain · visuel', ['webinar-visuel'], enfants=[
        D('Prochain · cadre', ['cadre-photo', 'cadre-remplir', 'si-image'], enfants=[
            I('Prochain · image', DYN('rolling-image', image='une'), cls=['image-couvrante'], taille='large'),
        ]),
        F('Prochain · affiche', ['webinar-affiche', 'sans-image'], enfants=[
            F('Prochain · grande date', ['grande-date'], enfants=[
                P('Prochain · jour', DYN('rolling-webinar', info='jour'), ['affiche-jour']),
                F('Prochain · mois et heure', ['affiche-mois'], enfants=[
                    P('Prochain · mois', DYN('rolling-webinar', info='mois'), ['affiche-mois-nom']),
                    P('Prochain · heure', DYN('rolling-webinar', info='heure'), ['affiche-heure']),
                    P('Prochain · durée', DYN('rolling-webinar', info='duree'), ['affiche-heure']),
                ]),
            ]),
        ]),
        P('Prochain · bandeau', 'Prochain webinar', ['bandeau-video', 'bandeau-rec']),
        F('Prochain · compte', ['compte-visuel'], enfants=[W('Prochain · compte à rebours', 'rolling-compte-a-rebours')]),
    ]),
    F('Prochain · textes', ['webinar-textes'], enfants=[
        F('Prochain · infos', ['rangee'], enfants=[
            P('Prochain · thème', DYN('rolling-terme', taxonomie='rolling_theme'), ['tag-orange', 'si-theme']),
            P('Prochain · date', DYN('rolling-webinar', info='complete'), ['texte-petit']),
        ]),
        H('Prochain · titre', DYN('rolling-article', info='titre'), 'h3', ['titre-sm']),
        P('Prochain · résumé', DYN('rolling-champ', champ='resume'), ['texte', 'si-resume']),
        F('Prochain · programme', ['programme-webinar', 'si-programme'], enfants=[
            P('Prochain · programme · titre', 'Au programme', ['label', 'label-violet']),
            W('Prochain · programme · liste', 'rolling-coches', champ='programme'),
        ]),
        F('Prochain · bas', ['webinar-bas'], enfants=[
            W('Prochain · intervenants', 'rolling-intervenants'),
            B('Prochain · bouton', "S'inscrire au webinar", INSCRIPTION, ['bouton-principal']),
        ]),
    ]),
])

REPLAY = DYN('rolling-lien', lien='replay')
# Carte replay (0.7.35, option A) : carte blanche, bouton violet plein « Voir le replay » en bas, durée sur l'image,
# « 45 min · avec … » sous le bouton ; plus d'étiquette « Replay » sur l'image (inutile sur la page Replays).
carte_replay = F('Carte replay', ['carte-replay'], tag='article', enfants=[
    F('Replay · vignette', ['vignette-video', 'vignette-lien', 'si-image'], lien=REPLAY, enfants=[
        D('Replay · cadre', ['cadre-photo', 'cadre-16-9'], enfants=[
            I('Replay · image', DYN('rolling-image', image='une'), cls=['image-couvrante'], taille='medium_large'),
            lecture('Replay · lecture'),
            P('Replay · durée', DYN('rolling-webinar', info='timecode'), ['duree']),
        ]),
    ]),
    F('Replay · affiche (sans image)', ['webinar-affiche', 'affiche-replay', 'sans-image'], enfants=[
        P('Replay · affiche · jour', DYN('rolling-webinar', info='jour'), ['affiche-jour']),
        P('Replay · affiche · mois', DYN('rolling-webinar', info='mois'), ['affiche-mois-nom']),
        P('Replay · affiche · durée', DYN('rolling-webinar', info='timecode'), ['duree']),
    ]),
    F('Replay · textes', ['corps-replay'], enfants=[
        F('Replay · infos', ['rangee'], enfants=[
            P('Replay · thème', DYN('rolling-terme', taxonomie='rolling_theme'), ['tag-orange', 'si-theme']),
            P('Replay · date', DYN('rolling-webinar', info='date'), ['texte-petit']),
        ]),
        H('Replay · titre', DYN('rolling-article', info='titre'), 'h3', ['titre-xs', 'lien-titre'], lien=REPLAY),
        B('Replay · bouton', 'Voir le replay', REPLAY, ['bouton-replay']),
        F('Replay · sous le bouton', ['sous-doc'], enfants=[
            P('Replay · minutes', DYN('rolling-webinar', info='minutes'), ['info-doc']),
            P('Replay · point', '·', ['info-doc', 'si-intervenants']),
            P('Replay · avec', DYN('rolling-webinar', info='avec'), ['info-doc', 'si-intervenants']),
        ]),
    ]),
])

# 0.8.0 : dernier replay en grand (première carte de la liste Replays, réglage « Première carte à la une »).
carte_replay_une = F('Replay en grand', ['replay-une'], tag='article', enfants=[
    F('Replay en grand · vignette', ['vignette-video', 'vignette-lien', 'si-image'], lien=REPLAY, enfants=[
        D('Replay en grand · cadre', ['cadre-photo', 'cadre-16-9'], enfants=[
            I('Replay en grand · image', DYN('rolling-image', image='une'), cls=['image-couvrante'], taille='large'),
            lecture('Replay en grand · lecture'),
            P('Replay en grand · durée', DYN('rolling-webinar', info='timecode'), ['duree']),
        ]),
    ]),
    F('Replay en grand · affiche (sans image)', ['webinar-affiche', 'affiche-replay', 'sans-image'], enfants=[
        P('Replay en grand · affiche · jour', DYN('rolling-webinar', info='jour'), ['affiche-jour']),
        P('Replay en grand · affiche · mois', DYN('rolling-webinar', info='mois'), ['affiche-mois-nom']),
        P('Replay en grand · affiche · durée', DYN('rolling-webinar', info='timecode'), ['duree']),
    ]),
    F('Replay en grand · textes', ['corps-replay-une'], enfants=[
        P('Replay en grand · étiquette', 'Dernier replay', ['etiquette-une']),
        F('Replay en grand · infos', ['rangee'], enfants=[
            P('Replay en grand · thème', DYN('rolling-terme', taxonomie='rolling_theme'), ['tag-orange', 'si-theme']),
            P('Replay en grand · date', DYN('rolling-webinar', info='date'), ['texte-petit']),
        ]),
        H('Replay en grand · titre', DYN('rolling-article', info='titre'), 'h3', ['titre-xs', 'lien-titre'], lien=REPLAY),
        P('Replay en grand · résumé', DYN('rolling-champ', champ='resume'), ['texte-petit', 'si-resume']),
        F('Replay en grand · programme', ['programme-webinar', 'si-programme'], enfants=[
            P('Replay en grand · programme · titre', 'Au programme', ['label', 'label-violet']),
            W('Replay en grand · programme · liste', 'rolling-coches', champ='programme'),
        ]),
        B('Replay en grand · bouton', 'Voir le replay', REPLAY, ['bouton-replay']),
        F('Replay en grand · sous le bouton', ['sous-doc'], enfants=[
            P('Replay en grand · minutes', DYN('rolling-webinar', info='minutes'), ['info-doc']),
            P('Replay en grand · point', '·', ['info-doc', 'si-intervenants']),
            P('Replay en grand · avec', DYN('rolling-webinar', info='avec'), ['info-doc', 'si-intervenants']),
        ]),
    ]),
])

# 0.8.0 : ligne d'un guide ou d'un REX (documents choisis dans les situations de la page Guides).
carte_guide_ligne = F('Ligne de document', ['doc-ligne'], lien=HUBSPOT, enfants=[
    D('Ligne · vignette du guide', ['vignette-doc', 'sans-retour-experience'], enfants=[
        I('Ligne · halo', DYN('rolling-image', image='une'), cls=['halo-doc', 'si-image'], taille='medium'),
        I('Ligne · couverture', DYN('rolling-image', image='une'), cls=['couverture-doc', 'si-image'], taille='medium'),
        I('Ligne · picto (sans image)', 'picto-guides.webp', cls=['picto-doc', 'sans-image'], taille='medium'),
    ]),
    D('Ligne · vignette du REX', ['vignette-doc', 'vignette-doc-rex', 'si-retour-experience'], enfants=[
        I('Ligne · photo du projet', DYN('rolling-image', image='une'), cls=['photo-doc', 'si-image'], taille='medium'),
        I('Ligne · logo du client', DYN('rolling-image', image='logo'), cls=['logo-doc', 'sans-image', 'si-logo'], taille='medium'),
    ]),
    F('Ligne · textes', ['textes-doc-ligne'], enfants=[
        P('Ligne · titre', DYN('rolling-article', info='titre'), ['titre-doc-ligne']),
        P('Ligne · type du guide', 'Guide · PDF', ['type-doc-ligne', 'sans-retour-experience']),
        P('Ligne · type du REX', 'Retour d’expérience', ['type-doc-ligne', 'type-doc-rex', 'si-retour-experience']),
    ]),
])

# 0.8.0 : article choisi pour un format (cartes « Les vidéos que nous produisons » de la page Réalisations).
# 0.8.2 : ou un guide (couverture sur son halo, lien HubSpot), ou un REX (photo du projet, étiquette pêche).
carte_article_format = F('Article d’un format', ['article-format'], enfants=[
    D('Format · image', ['image-format', 'si-type--article', 'si-image'], enfants=[
        I('Format · image de l’article', DYN('rolling-image', image='une'), cls=['image-couvrante'], taille='medium_large'),
        P('Format · lecture', DYN('rolling-article', info='lecture_c'), ['duree-format']),
    ]),
    D('Format · couverture du guide', ['image-format', 'image-format-guide', 'si-type--guide', 'sans-retour-experience'], enfants=[
        I('Format · halo du guide', DYN('rolling-image', image='une'), cls=['halo-doc', 'si-image'], taille='medium'),
        I('Format · couverture', DYN('rolling-image', image='une'), cls=['couverture-doc', 'si-image'], taille='medium_large'),
        I('Format · picto du guide (sans image)', 'picto-guides.webp', cls=['picto-doc', 'sans-image'], taille='medium'),
        P('Format · PDF', 'PDF', ['duree-format']),
    ]),
    D('Format · photo du REX', ['image-format', 'image-format-rex', 'si-type--guide', 'si-retour-experience'], enfants=[
        I('Format · photo du projet', DYN('rolling-image', image='une'), cls=['image-couvrante', 'si-image'], taille='medium_large'),
        I('Format · logo du client (sans photo)', DYN('rolling-image', image='logo'), cls=['logo-doc', 'sans-image', 'si-logo'], taille='medium'),
        P('Format · étiquette REX', 'REX', ['etiquette-format-rex']),
    ]),
    F('Format · lien', ['lien-format', 'si-type--article'], lien=FICHE, enfants=[
        P('Format · label', 'Notre article', ['label', 'label-violet']),
        P('Format · titre de l’article', DYN('rolling-article', info='titre'), ['titre-lien-format']),
    ]),
    F('Format · lien du guide', ['lien-format', 'si-type--guide', 'sans-retour-experience'], lien=HUBSPOT, enfants=[
        P('Format · label du guide', 'Notre guide à télécharger', ['label', 'label-violet']),
        P('Format · titre du guide', DYN('rolling-article', info='titre'), ['titre-lien-format']),
    ]),
    F('Format · lien du REX', ['lien-format', 'si-type--guide', 'si-retour-experience'], lien=HUBSPOT, enfants=[
        P('Format · label du REX', 'Retour d’expérience', ['label', 'label-orange']),
        P('Format · titre du REX', DYN('rolling-article', info='titre'), ['titre-lien-format']),
    ]),
])


def bandeau_chaine(p, style=None):
    """Bandeau « Voir la chaîne YouTube » (lien rempli dans Personnaliser ; masqué tant qu'il est vide)."""
    return F(p + ' · bandeau', ['carte-verre', 'bandeau-chaine', 'si-reseau--youtube'], style, enfants=[
        D(p + ' · image', ['cadre-chaine'], enfants=[
            I(p + ' · image · fichier', 'hero-tournage.jpg', cls=['image-couvrante'], taille='medium_large'),
        ]),
        F(p + ' · textes', ['pile-serree'], enfants=[
            H(p + ' · titre', 'Encore plus de vidéos <em>sur notre chaîne.</em>', 'h2', ['titre-sm']),
            P(p + ' · texte', 'Making-of, extraits et nouvelles réalisations, sur YouTube.', ['texte-petit']),
        ]),
        B(p + ' · bouton', 'Voir la chaîne YouTube', DYN('rolling-reseau', reseau='youtube'), ['bouton-principal', 'bouton-youtube'], onglet=True),
    ])


# Fiche réalisation : haut, vidéo, récit, générique (facultatif), autres réalisations, appel final.
fiche_realisation = F('Fiche réalisation', None, COLONNE + ' align-items: stretch; padding: 0; width: 100%;', tag='article', enfants=[
    F('Fiche réalisation · haut', ['section', 'section-entete'], tag='section', enfants=[
        F('Fiche réalisation · haut · contenu', ['conteneur'], COLONNE, enfants=[
            W('Fiche réalisation · fil d’Ariane', 'rolling-ariane'),
            F('Fiche réalisation · étiquettes', ['rangee'], 'margin-top: 28px;', enfants=[
                P('Fiche réalisation · métier', DYN('rolling-terme', taxonomie='rolling_metier'), ['etiquette-metier-orange', 'si-metier']),
                P('Fiche réalisation · format', DYN('rolling-terme', taxonomie='rolling_format'), ['chip-neutre', 'si-format']),
                P('Fiche réalisation · cas d’usage', DYN('rolling-terme', taxonomie='rolling_usage'), ['chip-neutre', 'si-usage']),
            ]),
            H('Fiche réalisation · titre', DYN('rolling-titre', forme='client'), 'h1', ['titre-lg'], 'margin-top: 22px; max-width: 960px;'),
            F('Fiche réalisation · transformation', None, 'margin-top: 20px; padding: 0;', enfants=[avant_apres('Fiche réalisation')]),
        ]),
    ]),
    F('Fiche réalisation · vidéo', ['section', 'section-suite'], tag='section', enfants=[
        F('Fiche réalisation · vidéo · contenu', ['conteneur'], COLONNE, enfants=[
            W('Fiche réalisation · versions', 'rolling-video', partie='versions', adapter='oui'),
            F('Fiche réalisation · scène vidéo', ['scene-video'], enfants=[
                D('Fiche réalisation · cadre vidéo', ['vignette-video', 'cadre-scene'], enfants=[
                    W('Fiche réalisation · lecteur', 'rolling-video', adapter='oui'),
                ]),
                F('Fiche réalisation · infos vidéo', ['infos-video'], enfants=[
                    P('Fiche réalisation · infos · chapô', DYN('rolling-champ', champ='chapo'), ['texte-intro', 'si-chapo']),
                    F('Fiche réalisation · infos · lignes', None, COLONNE + ' gap: 0; padding: 0;', enfants=[
                        F('Fiche réalisation · infos · format', ['ligne-info'], enfants=[
                            P('Fiche réalisation · infos · format · libellé', 'Format', ['libelle-info']),
                            P('Fiche réalisation · infos · format · valeur', DYN('rolling-champ', champ='formats_videos'), ['valeur-info']),
                        ]),
                        F('Fiche réalisation · infos · durée', ['ligne-info', 'si-duree'], enfants=[
                            P('Fiche réalisation · infos · durée · libellé', 'Durée', ['libelle-info']),
                            P('Fiche réalisation · infos · durée · valeur', DYN('rolling-champ', champ='duree'), ['valeur-info']),
                        ]),
                        F('Fiche réalisation · infos · cas d’usage', ['ligne-info', 'si-usage'], enfants=[
                            P('Fiche réalisation · infos · cas d’usage · libellé', 'Cas d’usage', ['libelle-info']),
                            P('Fiche réalisation · infos · cas d’usage · valeur', DYN('rolling-terme', taxonomie='rolling_usage'), ['valeur-info']),
                        ]),
                    ]),
                    F('Fiche réalisation · infos · action', ['rangee'], enfants=[
                        B('Fiche réalisation · infos · bouton', 'Réserver un échange', '/contact/', ['bouton-principal']),
                    ]),
                ]),
            ]),
        ]),
    ]),
    F('Fiche réalisation · récit', ['section', 'section-suite'], tag='section', enfants=[
        F('Fiche réalisation · récit · contenu', ['conteneur', 'conteneur-etroit'], COLONNE + ' gap: 40px;', enfants=[
            F('Fiche réalisation · besoin', ['pile', 'si-besoin'], enfants=[
                H('Fiche réalisation · besoin · titre', 'La problématique.', 'h2', ['titre-sm']),
                P('Fiche réalisation · besoin · texte', DYN('rolling-champ', champ='besoin'), ['texte']),
            ]),
            F('Fiche réalisation · produit', ['pile', 'si-produit'], enfants=[
                H('Fiche réalisation · produit · titre', 'Ce que nous avons produit.', 'h2', ['titre-sm']),
                W('Fiche réalisation · produit · liste', 'rolling-coches', champ='produit'),
            ]),
            F('Fiche réalisation · résultat', ['pile', 'si-resultat'], enfants=[
                H('Fiche réalisation · résultat · titre', 'Le résultat.', 'h2', ['titre-sm']),
                P('Fiche réalisation · résultat · texte', DYN('rolling-champ', champ='resultat'), ['texte']),
            ]),
            F('Fiche réalisation · citation du client', ['carte-verre', 'temoin', 'temoin-une', 'citation-avec-interview', 'si-temoignage-lie', 'si-temoignage-citation'], enfants=[
                P('Fiche réalisation · citation · texte', DYN('rolling-champ', champ='citation', source='temoignage'), ['temoin-citation']),
                F('Fiche réalisation · citation · auteur', ['temoin-auteur'], enfants=[
                    I('Fiche réalisation · citation · portrait', DYN('rolling-image', image='portrait', source='temoignage'), cls=['portrait', 'portrait-petit', 'si-temoignage-portrait'], taille='thumbnail'),
                    F('Fiche réalisation · citation · personne', ['pile-serree'], enfants=[
                        P('Fiche réalisation · citation · nom', DYN('rolling-champ', champ='auteur', source='temoignage'), ['cas-info-valeur']),
                        P('Fiche réalisation · citation · poste', DYN('rolling-champ', champ='poste', source='temoignage'), ['texte-petit', 'si-temoignage-poste']),
                    ]),
                ]),
                B('Fiche réalisation · citation · lien', 'Lire le cas client', DYN('rolling-lien', lien='fiche', source='temoignage'), ['temoin-lien', 'si-temoignage-recit']),
                D('Fiche réalisation · citation · interview', ['vignette-video', 'vignette-lecteur', 'vignette-interview', 'si-temoignage-interview'], enfants=[
                    W('Fiche réalisation · citation · interview · lecteur', 'rolling-video', source='interview', apercu='image', priorite='bas'),
                ]),
            ]),
            F('Fiche réalisation · REX', ['carte-verre', 'rex-ligne', 'contexte-rex', 'si-rex'], enfants=couvertures_rex('Fiche réalisation · REX', 'medium') + [
                F('Fiche réalisation · REX · textes', ['pile-serree'], enfants=[
                    P('Fiche réalisation · REX · titre', DYN('rolling-article', info='titre'), ['cas-info-valeur']),
                    P('Fiche réalisation · REX · pages', DYN('rolling-champ', champ='pages', apres=' pages'), ['texte-petit', 'si-pages']),
                ]),
                B('Fiche réalisation · REX · bouton', 'Télécharger', HUBSPOT, ['bouton-verre', 'bouton-petit']),
            ]),
            W('Fiche réalisation · transcription', 'rolling-transcription'),
        ]),
    ]),
    F('Fiche réalisation · générique', ['section', 'section-suite', 'si-generique'], tag='section', enfants=[
        F('Fiche réalisation · générique · contenu', ['conteneur', 'conteneur-etroit'], COLONNE + ' align-items: center; text-align: center;', enfants=[
            F('Fiche réalisation · générique · filet', ['generique-filet'], 'width: 100%;', enfants=[
                P('Fiche réalisation · générique · timecode', DYN('rolling-champ', champ='duree'), ['timecode', 'si-duree']),
                P('Fiche réalisation · générique · fin', 'Fin', ['label']),
            ]),
            H('Fiche réalisation · générique · titre', 'Le générique.', 'h2', ['titre-sm'], 'margin-top: 20px;'),
            W('Fiche réalisation · générique · lignes', 'rolling-generique'),
            F('Fiche réalisation · générique · signature', ['generique-fin'], 'margin-top: 56px;', enfants=[
                P('Fiche réalisation · générique · production', 'Une production', ['label']),
                I('Fiche réalisation · générique · logo', 'logo-rolling.png', 'Rolling', taille='medium'),
            ]),
            B('Fiche réalisation · générique · bouton', 'Réserver un échange', '/contact/', ['bouton-principal', 'bouton-petit'], 'margin-top: 30px;'),
        ]),
    ]),
    F('Fiche réalisation · autres', ['section', 'section-lilas'], tag='section', enfants=[
        F('Fiche réalisation · autres · contenu', ['conteneur'], COLONNE, enfants=[
            H('Fiche réalisation · autres · titre', "D'autres <em>réalisations.</em>", 'h2', ['titre-sm'], 'margin-bottom: 36px;'),
            W('Fiche réalisation · autres · liste', 'rolling-liste', contenu='autres', nombre='3', classe='grille-3', carte_theme='exemple'),
            bandeau_chaine('Fiche réalisation · YouTube', 'margin-top: 44px;'),
        ]),
    ]),
    final,
])

INFOS_PROJET = [('secteur', 'Secteur'), ('equipes', 'Équipes'), ('formats', 'Formats'), ('duree', 'Durée')]
fiche_temoignage = F('Fiche témoignage', None, COLONNE + ' align-items: stretch; padding: 0; width: 100%;', tag='article', enfants=[
    F('Fiche témoignage · haut', ['section', 'section-entete'], tag='section', enfants=[
        F('Fiche témoignage · haut · contenu', ['conteneur'], COLONNE, enfants=[
            W('Fiche témoignage · fil d’Ariane', 'rolling-ariane'),
            F('Fiche témoignage · étiquettes', ['rangee'], 'margin-top: 28px;', enfants=[
                D('Fiche témoignage · logo', ['cas-logo', 'si-logo'], enfants=[
                    I('Fiche témoignage · logo · image', DYN('rolling-image', image='logo'), taille='medium'),
                ]),
                P('Fiche témoignage · métier', DYN('rolling-terme', taxonomie='rolling_metier'), ['etiquette-metier-orange', 'si-metier']),
            ]),
            H('Fiche témoignage · titre', DYN('rolling-titre', forme='client'), 'h1', ['titre-lg'], 'margin-top: 22px; max-width: 980px;'),
            P('Fiche témoignage · chapô', DYN('rolling-champ', champ='chapo'), ['texte-intro', 'si-chapo'], 'margin-top: 20px; max-width: 760px;'),
            F('Fiche témoignage · bandeau', ['cas-bandeau'], 'margin-top: 30px;', enfants=[
                F('Fiche témoignage · infos', ['cas-bandeau-infos'], enfants=[
                    F('Fiche témoignage · ' + nom, ['si-' + cle], enfants=[
                        P('Fiche témoignage · ' + nom + ' · libellé', nom, ['label']),
                        P('Fiche témoignage · ' + nom + ' · valeur', DYN('rolling-champ', champ=cle), ['cas-info-valeur']),
                    ]) for cle, nom in INFOS_PROJET
                ]),
                F('Fiche témoignage · appel', ['cas-bandeau-appel'], enfants=[
                    P('Fiche témoignage · appel · texte', '<strong>Un projet similaire&nbsp;?</strong>', ['texte-petit']),
                    B('Fiche témoignage · appel · bouton', 'Réserver un échange', '/contact/', ['bouton-principal', 'bouton-petit']),
                ]),
            ]),
            F('Fiche témoignage · scène vidéo', ['scene-video', 'si-video-liee'], 'margin-top: 48px;', enfants=[
                D('Fiche témoignage · cadre vidéo', ['vignette-video', 'cadre-scene'], enfants=[
                    W('Fiche témoignage · lecteur', 'rolling-video', source='realisation', adapter='oui'),
                ]),
                F('Fiche témoignage · à côté de la vidéo', ['infos-video', 'si-video-cote', 'si-citation'], enfants=[
                    P('Fiche témoignage · à côté · citation', DYN('rolling-champ', champ='citation'), ['temoin-citation', 'citation-cote', 'si-citation']),
                    F('Fiche témoignage · à côté · auteur', ['temoin-auteur', 'si-auteur'], enfants=[
                        I('Fiche témoignage · à côté · portrait', DYN('rolling-image', image='portrait'), cls=['portrait', 'portrait-petit', 'si-portrait'], taille='thumbnail'),
                        F('Fiche témoignage · à côté · personne', ['pile-serree'], enfants=[
                            P('Fiche témoignage · à côté · nom', DYN('rolling-champ', champ='auteur'), ['cas-info-valeur']),
                            P('Fiche témoignage · à côté · poste', DYN('rolling-champ', champ='poste'), ['texte-petit', 'si-poste']),
                        ]),
                    ]),
                ]),
            ]),
        ]),
    ]),
    F('Fiche témoignage · chiffres', ['section', 'section-suite', 'si-chiffres'], tag='section', enfants=[
        F('Fiche témoignage · chiffres · contenu', ['conteneur'], COLONNE, enfants=[
            H('Fiche témoignage · chiffres · titre', 'En chiffres', 'h2', ['label', 'label-violet'], 'margin-bottom: 18px;'),
            W('Fiche témoignage · chiffres · plaque', 'rolling-chiffres'),
        ]),
    ]),
    F('Fiche témoignage · cas', ['section', 'section-suite'], tag='section', enfants=[
        F('Fiche témoignage · cas · grille', ['conteneur', 'cas-grille'], enfants=[
            F('Fiche témoignage · citation', ['carte-verre', 'temoin', 'cas-citation', 'si-citation', 'sans-video-cote'], enfants=[
                P('Fiche témoignage · citation · texte', DYN('rolling-champ', champ='citation'), ['temoin-citation']),
                F('Fiche témoignage · citation · auteur', ['temoin-auteur', 'si-auteur'], enfants=[
                    I('Fiche témoignage · citation · portrait', DYN('rolling-image', image='portrait'), cls=['portrait', 'portrait-petit', 'si-portrait'], taille='thumbnail'),
                    F('Fiche témoignage · citation · personne', ['pile-serree'], enfants=[
                        P('Fiche témoignage · citation · nom', DYN('rolling-champ', champ='auteur'), ['cas-info-valeur']),
                        P('Fiche témoignage · citation · poste', DYN('rolling-champ', champ='poste'), ['texte-petit', 'si-poste']),
                    ]),
                ]),
            ]),
            F('Fiche témoignage · récit', ['cas-recit'], enfants=[
                F('Fiche témoignage · contexte', ['pile', 'si-contexte'], enfants=[
                    H('Fiche témoignage · contexte · titre', 'Le contexte.', 'h2', ['titre-sm']),
                    P('Fiche témoignage · contexte · texte', DYN('rolling-champ', champ='contexte'), ['texte']),
                ]),
                F('Fiche témoignage · besoin', ['pile', 'si-besoin'], enfants=[
                    H('Fiche témoignage · besoin · titre', 'Leur besoin.', 'h2', ['titre-sm']),
                    P('Fiche témoignage · besoin · texte', DYN('rolling-champ', champ='besoin'), ['texte']),
                ]),
                F('Fiche témoignage · accompagnement', ['pile', 'si-accompagnement'], enfants=[
                    H('Fiche témoignage · accompagnement · titre', 'Notre accompagnement.', 'h2', ['titre-sm']),
                    W('Fiche témoignage · accompagnement · liste', 'rolling-coches', champ='accompagnement'),
                ]),
                F('Fiche témoignage · REX', ['carte-verre', 'encart-rex', 'contexte-rex', 'si-rex'], enfants=couvertures_rex('Fiche témoignage · REX', 'medium_large') + [
                    F('Fiche témoignage · REX · textes', None, enfants=[
                        F('Fiche témoignage · REX · repère', ['rangee'], enfants=[
                            P('Fiche témoignage · REX · label', 'Pour aller plus loin', ['label', 'label-violet']),
                            P('Fiche témoignage · REX · pages', DYN('rolling-champ', champ='pages', apres=' pages'), ['texte-petit', 'si-pages']),
                        ]),
                        H('Fiche témoignage · REX · titre', DYN('rolling-article', info='titre'), 'h2', ['titre-xs']),
                        P('Fiche témoignage · REX · résumé', DYN('rolling-champ', champ='resume'), ['texte', 'si-resume']),
                        B('Fiche témoignage · REX · bouton', 'Télécharger le retour d’expérience', HUBSPOT, ['bouton-principal', 'bouton-petit']),
                    ]),
                ]),
                F('Fiche témoignage · vidéos', ['pile', 'si-autres-videos'], enfants=[
                    H('Fiche témoignage · vidéos · titre', 'Les autres vidéos.', 'h2', ['titre-sm', 'sans-interview']),
                    H('Fiche témoignage · vidéos · titre (interview)', 'Les vidéos <em>réalisées ensemble.</em>', 'h2', ['titre-sm', 'si-interview']),
                    W('Fiche témoignage · vidéos · liste', 'rolling-liste', contenu='liees_suite', nombre='6', classe='grille-2', carte_theme='exemple'),
                ]),
            ]),
        ]),
    ]),
    final,
])

# Encart au milieu des articles (0.8.5, look A « viseur ») : la carte de la page Guides et REX, couchée (image à gauche,
# titre et bouton à droite ; empilée quand l'encart est étroit). Le thème garde la version qui convient : prochain
# webinar, sinon le guide ou le REX de l'article (le plus proche du sujet, sinon le tour de rôle).
encart_article = F('Encart au milieu des articles', ['encart-viseur', 'contexte-webinar-ou-guide', 'si-contexte'], enfants=[
    F('Encart · webinar', ['carte-doc', 'encart-doc', 'si-type--webinar'], enfants=[
        D('Encart · webinar · viseur', ['viseur-doc'], enfants=[
            I('Encart · webinar · image', DYN('rolling-image', image='une'), cls=['photo-doc', 'si-image'], taille='medium_large'),
            F('Encart · webinar · date', ['webinar-affiche', 'affiche-petite', 'sans-image'], enfants=[
                P('Encart · webinar · jour', DYN('rolling-webinar', info='jour'), ['affiche-jour']),
                P('Encart · webinar · mois', DYN('rolling-webinar', info='mois'), ['affiche-mois-nom']),
                P('Encart · webinar · heure', DYN('rolling-webinar', info='heure'), ['affiche-heure']),
            ]),
            P('Encart · webinar · étiquette', 'Prochain webinar', ['etiquette-doc']),
        ]),
        F('Encart · webinar · textes', ['corps-doc'], enfants=[
            P('Encart · webinar · titre', DYN('rolling-article', info='titre'), ['titre-doc']),
            P('Encart · webinar · date complète', DYN('rolling-webinar', info='complete'), ['info-doc']),
            B('Encart · webinar · inscription', 'S’inscrire', INSCRIPTION, ['bouton-principal', 'bouton-petit']),
        ]),
    ]),
    F('Encart · guide', ['carte-doc', 'encart-doc', 'si-type--guide', 'sans-retour-experience'], enfants=[
        D('Encart · guide · viseur', ['viseur-doc'], enfants=[
            I('Encart · guide · halo', DYN('rolling-image', image='une'), cls=['halo-doc', 'si-image'], taille='medium'),
            I('Encart · guide · couverture', DYN('rolling-image', image='une'), cls=['couverture-doc', 'si-image'], taille='medium_large'),
            I('Encart · guide · picto (sans image)', 'picto-guides.webp', cls=['picto-doc', 'sans-image'], taille='medium'),
            P('Encart · guide · timecode', TIMECODE_DOC, ['timecode-doc', 'si-lecture']),
            P('Encart · guide · étiquette', 'Guide à télécharger', ['etiquette-doc']),
        ]),
        F('Encart · guide · textes', ['corps-doc'], enfants=[
            P('Encart · guide · titre', DYN('rolling-article', info='titre'), ['titre-doc']),
            B('Encart · guide · bouton', 'Télécharger le guide', HUBSPOT, ['bouton-doc']),
        ]),
    ]),
    F('Encart · REX', ['carte-doc', 'carte-doc-rex', 'encart-doc', 'si-type--guide', 'si-retour-experience'], enfants=[
        D('Encart · REX · viseur', ['viseur-doc', 'viseur-rex'], enfants=[
            I('Encart · REX · photo du projet', DYN('rolling-image', image='une'), cls=['photo-doc', 'si-image'], taille='medium_large'),
            I('Encart · REX · logo (sans photo)', DYN('rolling-image', image='logo'), cls=['logo-doc', 'sans-image', 'si-logo'], taille='medium'),
            P('Encart · REX · timecode', TIMECODE_DOC, ['timecode-doc', 'si-lecture']),
            P('Encart · REX · étiquette', 'Retour d’expérience', ['etiquette-doc', 'etiquette-doc-rex']),
        ]),
        F('Encart · REX · textes', ['corps-doc'], enfants=[
            F('Encart · REX · Rolling × client', ['cobrand-doc'], enfants=[
                I('Encart · REX · logo Rolling', 'logo-rolling.png', 'Rolling', cls=['logo-rolling-doc'], taille='medium'),
                P('Encart · REX · croix', '×', ['croix-doc']),
                I('Encart · REX · logo du client', DYN('rolling-image', image='logo'), cls=['logo-client-doc', 'si-logo'], taille='medium'),
                P('Encart · REX · nom du client', DYN('rolling-champ', champ='client'), ['client-doc', 'sans-logo', 'si-client']),
            ]),
            P('Encart · REX · titre', DYN('rolling-article', info='titre'), ['titre-doc']),
            B('Encart · REX · bouton', 'Télécharger le REX', HUBSPOT, ['bouton-doc', 'bouton-doc-rex']),
        ]),
    ]),
])

fiche_article = F('Fiche article', None, COLONNE + ' align-items: stretch; padding: 0; width: 100%;', tag='article', enfants=[
    F('Article · haut', ['section', 'section-entete'], tag='section', enfants=[
        F('Article · grille', ['conteneur', 'article-grille'], enfants=[
            F('Article · principal', ['article-principal'], enfants=[
                W('Article · fil d’Ariane', 'rolling-ariane'),
                H('Article · titre', DYN('rolling-article', info='titre'), 'h1', ['titre-lg'], 'margin-top: 24px;'),
                F('Article · infos', ['rangee'], 'margin-top: 20px;', enfants=[
                    P('Article · catégorie', DYN('rolling-terme', taxonomie='category'), ['tag-orange']),
                    P('Article · publié', DYN('rolling-article', info='publie'), ['texte-petit']),
                    P('Article · mis à jour', DYN('rolling-article', info='modifie'), ['texte-petit', 'si-mise-a-jour']),
                ]),
                D('Article · image', ['cadre-photo', 'cadre-16-9', 'si-image'], 'margin-top: 28px;', enfants=[
                    I('Article · image · fichier', DYN('rolling-image', image='une'), cls=['image-couvrante'], taille='large'),
                ]),
                W('Article · texte', 'rolling-contenu'),
                bandeau_newsletter('Article · newsletter', 'Cet article vous a été <em>utile&nbsp;?</em>',
                                   'Recevez le prochain dans votre boîte, avec une idée de vidéo à reprendre. Une fois par mois.', ['newsletter-article']),
                F('Article · ressources', ['carte-verre', 'bloc-ressources-article', 'si-ressources'], enfants=[
                    P('Article · ressources · label', 'Pour aller plus loin', ['label', 'label-violet']),
                    H('Article · ressources · titre', 'Nos autres <em>ressources.</em>', 'h2', ['titre-xs']),
                    F('Article · ressources · cartes', ['ressources-article'], enfants=[
                        F('Ressource guide', ['carte-verre', 'carte-ressource', 'contexte-document-suivant', 'si-contexte'], enfants=couvertures_guide('Ressource guide', 'medium_large') + [
                            P('Ressource guide · rubrique', 'Guides et REX', ['label', 'label-violet']),
                            P('Ressource guide · titre', DYN('rolling-article', info='titre'), ['titre-benefice']),
                            B('Ressource guide · lien', 'Télécharger', HUBSPOT, ['temoin-lien']),
                        ]),
                        F('Ressource webinar', ['carte-verre', 'carte-ressource', 'contexte-prochain-webinar', 'si-contexte'], enfants=[
                            D('Ressource webinar · image', ['cadre-photo', 'cadre-4-3', 'si-image'], enfants=[
                                I('Ressource webinar · image · fichier', DYN('rolling-image', image='une'), cls=['image-couvrante'], taille='medium_large'),
                            ]),
                            F('Ressource webinar · date', ['webinar-affiche', 'affiche-petite', 'sans-image'], enfants=[
                                P('Ressource webinar · jour', DYN('rolling-webinar', info='jour'), ['affiche-jour']),
                                P('Ressource webinar · mois', DYN('rolling-webinar', info='mois'), ['affiche-mois-nom']),
                                P('Ressource webinar · heure', DYN('rolling-webinar', info='heure'), ['affiche-heure']),
                            ]),
                            P('Ressource webinar · rubrique', 'Prochain webinar', ['label', 'label-violet']),
                            P('Ressource webinar · titre', DYN('rolling-article', info='titre'), ['titre-benefice']),
                            B('Ressource webinar · lien', 'Je m’inscris', INSCRIPTION, ['temoin-lien']),
                        ]),
                        F('Ressource replay ou réalisation', ['carte-verre', 'carte-ressource', 'contexte-replay-ou-realisation', 'si-contexte'], enfants=[
                            D('Ressource replay · image', ['cadre-photo', 'cadre-4-3', 'si-image'], enfants=[
                                I('Ressource replay · image · fichier', DYN('rolling-image', image='une'), cls=['image-couvrante'], taille='medium_large'),
                            ]),
                            F('Ressource replay · date', ['webinar-affiche', 'affiche-petite', 'sans-image', 'si-type--webinar'], enfants=[
                                P('Ressource replay · jour', DYN('rolling-webinar', info='jour'), ['affiche-jour']),
                                P('Ressource replay · mois', DYN('rolling-webinar', info='mois'), ['affiche-mois-nom']),
                            ]),
                            P('Ressource replay · rubrique replay', 'Replays', ['label', 'label-violet', 'si-type--webinar']),
                            P('Ressource replay · rubrique réalisation', 'Nos réalisations', ['label', 'label-violet', 'si-type--realisation']),
                            P('Ressource replay · titre', DYN('rolling-article', info='titre'), ['titre-benefice']),
                            B('Ressource replay · lien replay', 'Voir le replay', DYN('rolling-lien', lien='replay'), ['temoin-lien', 'si-type--webinar']),
                            B('Ressource replay · lien réalisation', 'Voir la vidéo', FICHE, ['temoin-lien', 'si-type--realisation']),
                        ]),
                    ]),
                ]),
            ]),
            F('Article · outils', ['article-cote'], enfants=[
                F('Article · outils · colle', ['article-cote-colle'], enfants=[
                    F('Article · lecture et sommaire', ['carte-verre', 'carte-outils'], enfants=[
                        P('Article · lecture · libellé', 'Temps de lecture', ['label']),
                        P('Article · lecture · durée', DYN('rolling-article', info='lecture'), ['titre-xs']),
                        P('Article · sommaire · libellé', 'Sommaire', ['label'], 'margin-top: 14px;'),
                        W('Article · sommaire', 'rolling-sommaire'),
                    ]),
                    F('Article · newsletter colonne', ['carte-verre', 'carte-outils', 'si-newsletter'], enfants=[
                        P('Article · newsletter colonne · libellé', 'La lettre Rolling', ['label']),
                        P('Article · newsletter colonne · titre', 'Une idée vidéo par mois.', ['titre-xs']),
                        W('Article · newsletter colonne · formulaire', 'rolling-newsletter', classe='zone-newsletter newsletter-colonne'),
                    ]),
                    F('Article · partage et IA', ['carte-verre', 'carte-outils'], enfants=[
                        P('Article · partage · libellé', 'Partager l’article', ['label']),
                        F('Article · partage', ['partage'], enfants=[
                            F('Article · partage · %s' % nom, ['partage-bouton'], lien=lien, onglet=cle not in ('email', 'copier'), enfants=[
                                I('Article · partage · %s · icône' % nom, 'partage-%s.png' % cle),
                                P('Article · partage · %s · texte' % nom, texte, ['texte-masque']),
                            ]) for cle, nom, texte, lien in [
                                ('linkedin', 'LinkedIn', 'Partager sur LinkedIn', DYN('rolling-partage', vers='linkedin')),
                                ('facebook', 'Facebook', 'Partager sur Facebook', DYN('rolling-partage', vers='facebook')),
                                ('x', 'X', 'Partager sur X', DYN('rolling-partage', vers='x')),
                                ('whatsapp', 'WhatsApp', 'Partager sur WhatsApp', DYN('rolling-partage', vers='whatsapp')),
                                ('email', 'E-mail', 'Envoyer par e-mail', DYN('rolling-partage', vers='email')),
                                ('copier', 'Copier', 'Copier le lien', '#rl-copier'),
                            ]
                        ]),
                        P('Article · résumer · libellé', 'Résumer avec', ['label'], 'margin-top: 14px;'),
                        F('Article · résumer', ['rangee', 'resumer'], enfants=[
                            B('Article · résumer · %s' % nom, nom, DYN('rolling-partage', vers=cle), ['bouton-ia'], onglet=True)
                            for cle, nom in [('chatgpt', 'ChatGPT'), ('claude', 'Claude'), ('perplexity', 'Perplexity'), ('lechat', 'Le Chat')]
                        ]),
                    ]),
                    F('Article · suivre', ['carte-verre', 'carte-outils', 'carte-suivre', 'si-reseaux'], enfants=[
                        P('Article · suivre · titre', 'Suivez Rolling.', ['titre-xs']),
                        P('Article · suivre · texte', 'Nos coulisses et nos conseils vidéo.', ['texte-petit']),
                        B('Article · suivre · LinkedIn', 'Suivre sur LinkedIn', DYN('rolling-reseau', reseau='linkedin'), ['lien-reseau', 'reseau-linkedin', 'si-reseau--linkedin'], onglet=True),
                        B('Article · suivre · YouTube', 'S’abonner sur YouTube', DYN('rolling-reseau', reseau='youtube'), ['lien-reseau', 'reseau-youtube', 'si-reseau--youtube'], onglet=True),
                    ]),
                    F('Article · appel', ['carte-verre', 'section-sombre', 'carte-sombre'], enfants=[
                        P('Article · appel · titre', 'Et si ce contenu devenait <em>une vidéo&nbsp;?</em>', ['titre-xs']),
                        P('Article · appel · texte', '30 minutes pour passer en revue vos contenus. Vous repartez avec vos 3 premières vidéos à produire.', ['texte-petit']),
                        B('Article · appel · bouton', 'Réserver un échange', '/contact/', ['bouton-principal', 'bouton-petit']),
                    ]),
                ]),
            ]),
        ]),
    ]),
    F('Article · à lire aussi', ['section', 'section-lilas'], tag='section', enfants=[
        F('Article · à lire aussi · contenu', ['conteneur'], COLONNE, enfants=[
            H('Article · à lire aussi · titre', 'À lire <em>aussi.</em>', 'h2', ['titre-sm'], 'margin-bottom: 36px;'),
            W('Article · à lire aussi · liste', 'rolling-liste', contenu='lire_aussi', nombre='3', classe='grille-3'),
        ]),
    ]),
    final,
])

page_404 = F('Page 404', ['section', 'section-sombre', 'fond-grille', 'halo-centre'], 'min-height: 72vh;', tag='section', enfants=[
    F('404 · contenu', ['conteneur'], COLONNE + ' align-items: center; text-align: center;', enfants=[
        D('404 · mire', ['mire'], enfants=[
            P('404 · signal', 'Signal perdu · 04:04', ['mire-signal']),
        ]),
        H('404 · titre', 'Cette page a été <em>coupée au montage.</em>', 'h1', ['titre-lg'], 'margin-top: 44px;'),
        P('404 · texte', 'Elle n’existe plus, ou elle a changé d’adresse. Reprenons depuis le début.', ['texte-intro'], 'margin-top: 22px; max-width: 560px;'),
        F('404 · boutons', ['rangee'], 'justify-content: center; margin-top: 34px;', enfants=[
            B('404 · accueil', 'Revenir à l’accueil', '/', ['bouton-principal']),
            B('404 · offres', 'Voir les offres', '/#offres', ['bouton-verre']),
        ]),
        P('404 · liens', '<a href="/realisations/">Nos réalisations</a> <a href="/temoignages/">Les témoignages</a> <a href="/blog/">Le blog</a> <a href="/contact/">Contact</a>', ['liens-utiles'], 'margin-top: 40px;'),
    ]),
])

# --------------------------------------------------------------------------------------------
# Pages (livraison 4) : un bloc par section de la maquette + « Page complète » par page.
# --------------------------------------------------------------------------------------------

def haut_page(nom, pastille, pastille_cls, titre, intro, note=None, largeur='900px'):
    """Haut d'une page : pastille, H1 (italique = mots en dégradé), introduction, annotation manuscrite facultative."""
    enfants = []
    if note:
        enfants.append(P(nom + ' · annotation', note, ['note-main'], 'position: absolute; top: 10px; right: 60px;'))
    enfants += [
        F(nom + ' · pastille', ['pastille'] + pastille_cls, enfants=[P(nom + ' · pastille · texte', pastille)]),
        H(nom + ' · titre', titre, 'h1', ['titre-lg'], 'margin-top: 26px; max-width: %s;' % largeur),
        P(nom + ' · introduction', intro, ['texte-intro'], 'margin-top: 22px; max-width: 680px;'),
    ]
    return F(nom, ['section', 'section-entete', 'entete-page', 'halos-haut'], tag='section', enfants=[
        F(nom + ' · contenu', ['conteneur'], COLONNE, enfants=enfants),
    ])


def section_liste(nom, listes, apres=None):
    """Section d'une liste : un ou plusieurs widgets « Rolling · Liste », puis des éléments facultatifs."""
    return F(nom, ['section', 'section-suite'], tag='section', enfants=[
        F(nom + ' · contenu', ['conteneur'], COLONNE + ' gap: 48px;', enfants=listes + (apres or [])),
    ])


def appel_milieu(nom, titre, style=None):
    """Encart « Et avec vos contenus ? » + bouton, au milieu d'une page."""
    return F(nom, ['carte-verre', 'carte-appel', 'appel-centre'], style, enfants=[
        P(nom + ' · texte', titre, ['titre-xs', 'titre-encart']),
        B(nom + ' · bouton', 'Réserver un échange', '/contact/', ['bouton-principal']),
    ])


rea_haut = haut_page('Réalisations · haut', 'Réalisations', [], 'Nos réalisations, <em>du contenu à la vidéo.</em>',
                     "Articles, modules de formation, événements, lancements&nbsp;: voici ce que nos clients nous ont confié, et les réalisations que notre agence vidéo a produites.",
                     note='ce que nous faisons, en vrai', largeur='880px')
rea_liste = section_liste('Réalisations · liste', [
    H('Réalisations · liste · titre masqué', 'Toutes nos réalisations vidéo', 'h2', ['texte-masque']),
    W('Réalisations · cartes', 'rolling-liste', contenu='realisations', classe='mur-montage', extraits='2', filtres='trois', tous='Tous', texte_aucun='Encore en salle de montage.', texte_aucun_detail='Les vidéos de cette catégorie arrivent bientôt en ligne.', texte_tout_voir='Voir toutes les réalisations', plus='yes', plus_texte='Réalisations suivantes'),
], [appel_milieu('Réalisations · appel', 'Et avec vos contenus, <em>ça donnerait quoi&nbsp;?</em>', 'margin-top: 24px;')])

rea_youtube = F('Réalisations · YouTube', ['section', 'section-suite', 'si-reseau--youtube'], tag='section', enfants=[
    F('Réalisations · YouTube · contenu', ['conteneur'], COLONNE, enfants=[bandeau_chaine('Réalisations · YouTube')]),
])

tem_haut = haut_page('Témoignages · haut', 'Témoignages', ['pastille-orange'], 'Ce que nos clients disent <u>de notre accompagnement.</u>',
                     'Responsables RH, formation, communication interne ou marketing : ils nous ont confié leurs contenus. Voici nos témoignages.')
tem_liste = section_liste('Témoignages · liste', [
    W('Témoignages · cartes', 'rolling-liste', contenu='temoignages', classe='mur-temoins', filtres='rolling_metier', tous='Tous', texte_aucun='Aucun témoignage pour ce métier.', nombre='12', plus='yes', plus_texte='Voir plus de témoignages'),
])

blog_haut = haut_page('Blog · haut', 'Le blog', ['pastille-bleue'], 'Des conseils vidéo <em>pour vos équipes.</em>',
                      'Communication interne, RH, formation, marketing&nbsp;: nos conseils vidéo et méthodes pour que vos contenus soient enfin regardés dans notre blog.')
blog_liste = section_liste('Blog · liste', [
    W('Blog · cartes', 'rolling-liste', contenu='articles', classe='grille-3', filtres='category', tous='Tous les articles', texte_aucun='Aucun article dans cette catégorie.', nombre='10', premiere_une='yes', plus='yes', plus_texte='Articles suivants'),
])

guides_haut = haut_page('Guides · haut', 'Ressources · Guides et REX', ['pastille-bleue'], 'Guides et Retours d’expérience, <em>à télécharger.</em>',
                        'Méthodes, check-lists, guides vidéo et retours d’expérience (REX) de nos clients, pour faire de la vidéo votre meilleur canal. Gratuits, prêts à partager avec vos équipes.')
guides_liste = section_liste('Guides · liste', [
    H('Guides · liste · titre masqué', 'Tous nos guides et REX', 'h2', ['texte-masque']),
    W('Guides · cartes', 'rolling-liste', contenu='guides', classe='grille-3', filtres='rolling_theme', texte_aucun='Aucun document sur ce thème.', tous='Tout voir', nombre='12', plus='yes', plus_texte='Voir plus'),
])

webinars_haut = haut_page('Webinars · haut', 'Ressources · Webinars', ['pastille-bleue'], 'Nos webinars, <em>en direct avec nos équipes.</em>',
                          '30 minutes pour voir des cas concrets, poser vos questions et repartir avec des idées de vidéos pour vos équipes.')
webinars_liste = section_liste('Webinars · liste', [
    W('Webinars · prochain', 'rolling-liste', contenu='webinars', nombre='1', classe='pile', carte_theme='une', titre='Le prochain webinar'),
    W('Webinars · suivants', 'rolling-liste', contenu='webinars', decalage='1', nombre='12', classe='pile', titre='Les suivants'),
])

replays_haut = haut_page('Replays · haut', 'Ressources · Replays', ['pastille-bleue'], 'Nos webinars, <em>à revoir quand vous voulez.</em>',
                         'Tous nos rendez-vous en direct, disponibles en replay. Choisissez un thème, regardez nos replays à votre rythme.')
replays_liste = section_liste('Replays · liste', [
    H('Replays · liste · titre masqué', 'Tous nos replays', 'h2', ['texte-masque']),
    W('Replays · cartes', 'rolling-liste', contenu='replays', classe='grille-3', premiere_une='yes', filtres='rolling_theme', texte_aucun='Aucun replay sur ce thème.', tous='Tous les replays', nombre='12', plus='yes', plus_texte='Voir plus de replays'),
])


# --------------------------------------------------------------------------------------------
# 0.8.0 : blocs de texte des pages (maquette « Pages à compléter », validée). Un bloc entre la liste et la FAQ.
# Textes propres à chaque page (vérifiés contre les autres blocs et le site en ligne : aucun doublon).
# --------------------------------------------------------------------------------------------

def section_texte(nom, timecode, surtitre, titre, intro, enfants):
    """Section d'un bloc de texte : en-tête (timecode, sur-titre, H2, introduction), puis le contenu."""
    return F(nom, ['section', 'section-suite'], tag='section', enfants=[
        F(nom + ' · contenu', ['conteneur'], COLONNE, enfants=[
            entete(nom, timecode, surtitre, [(titre, 'h2', ['titre-md'])], intro=intro),
        ] + enfants),
    ])


def pied_section(nom, texte):
    return F(nom + ' · bas', ['pied-section'], enfants=[
        P(nom + ' · bas · texte', texte, ['texte-petit']),
        B(nom + ' · bas · réserver', 'Réserver un échange', '/contact/', ['bouton-principal']),
    ])


# Blog : « Nos conseils vidéo, en 6 règles. » (mot-clé « conseils vidéo »). Le lien d'une règle est facultatif.
REGLES_BLOG = [
    ('Un message par vidéo.', 'Une idée claire vaut mieux que trois idées survolées. Trois messages&nbsp;? Faites trois vidéos courtes.',
     'Simplifier vos messages', '/agence-motion-design-comment-simplifier-vos-messages/'),
    ('Un brief d’une page.', 'Objectif, public, message, durée, date de diffusion. Si tout tient sur une page, la vidéo sera claire.',
     'Les 5 points d’un bon brief', '/motion-design-brief/'),
    ('Tout se joue au début.', 'Les premières secondes décident si l’on regarde la suite. Montrez le résultat d’abord, le logo à la fin.', None, None),
    ('Pensez sans le son.', 'Sur les réseaux comme en open space, beaucoup de vidéos démarrent en muet. Sous-titrez toujours.', None, None),
    ('Un format par canal.', '16:9 pour le site, 9:16 pour les stories, 1:1 ou 4:5 pour LinkedIn. Prévoyez-les dès le tournage.',
     'Les 7 formats les plus utiles', '/quelle-video-corporate-creer-en-priorite/'),
    ('Partez de ce que vous avez.', 'Un article, un PowerPoint ou un webinar contient déjà votre prochaine vidéo. Rien à réécrire.',
     'Vos contenus en vidéo', '/vos-contenus-en-video-content-repurposing/'),
]


def carte_regle(n, titre, texte, lien_texte, lien):
    p = 'Conseils · règle %d' % n
    enfants = [
        F(p + ' · haut', ['tete-regle'], enfants=[
            I(p + ' · coche', 'coche-verre.png', cls=['coche'], taille='thumbnail'),
            P(p + ' · numéro', 'Règle %02d' % n, ['label', 'label-violet']),
        ]),
        H(p + ' · titre', titre, 'h3', ['titre-xs']),
        P(p + ' · texte', texte, ['texte-petit']),
    ]
    if lien:
        enfants.append(B(p + ' · lien', lien_texte, lien, ['temoin-lien']))
    return F(p, ['carte-verre', 'carte-regle'], enfants=enfants)


blog_conseils = section_texte('Blog · conseils', '00:01', 'Nos règles de base', 'Nos conseils vidéo, <em>en 6 règles.</em>',
                              'Ce que nous rappelons à chaque équipe avant un projet. Six règles simples, valables pour une vidéo comme pour cent.', [
    F('Blog · conseils · règles', ['grille-3'], enfants=[carte_regle(n, *r) for n, r in enumerate(REGLES_BLOG, 1)]),
    pied_section('Blog · conseils', 'Un doute sur un mot&nbsp;? <a href="/lexique-audiovisuel-les-mots-cles/">Notre lexique audiovisuel</a>'),
])

# Guides et REX : « Quel guide vidéo choisir en premier ? » : 4 situations, documents choisis dans Elementor
# (widget Liste, « Documents choisis » ; rien d'affiché tant qu'aucun document n'est choisi).
SITUATIONS_GUIDES = [
    ('Vous préparez votre année.', 'Repérez les temps forts où une vidéo aura le plus d’effet, puis calez vos sujets mois par mois.'),
    ('Vous lancez un projet.', 'Fixez l’objectif, le public et le message avant le premier rendez-vous&nbsp;: vous éviterez bien des allers-retours.'),
    ('Vous choisissez un prestataire.', 'Freelance ou agence&nbsp;: comparez budget, délais et suivi selon la taille de votre projet.'),
    ('Vous devez convaincre en interne.', 'Montrez à votre direction ce que d’autres grandes entreprises ont obtenu, chiffres à l’appui.'),
]


def carte_situation(n, titre, texte):
    p = 'Guides · situation %d' % n
    return F(p, ['carte-verre', 'carte-situation'], enfants=[
        P(p + ' · numéro', 'Situation %02d' % n, ['label', 'label-violet']),
        H(p + ' · titre', titre, 'h3', ['titre-xs']),
        P(p + ' · texte', texte, ['texte-petit']),
        F(p + ' · documents', ['pied-carte'], enfants=[
            W(p + ' · documents choisis', 'rolling-liste', contenu='guides', carte_theme='ligne', classe='liste-docs', nombre='4', choisis_seuls='yes'),
        ]),
    ])


guides_situations = section_texte('Guides · situations', '00:01', 'Par où commencer', 'Quel guide vidéo <em>choisir en premier&nbsp;?</em>',
                                  'Chaque document répond à un moment précis d’un projet vidéo. Trouvez le vôtre en dix secondes.', [
    F('Guides · situations · cartes', ['grille-4'], enfants=[carte_situation(n, *s) for n, s in enumerate(SITUATIONS_GUIDES, 1)]),
    pied_section('Guides · situations', 'Votre cas n’est pas dans la liste&nbsp;? Posons-le à plat ensemble.'),
])

# Témoignages : « Des témoignages vidéo dans chaque secteur. » (rangées ; liens écrits à la main vers les cas).
SECTEURS_TEMOIGNAGES = [
    ('Transport', 'SNCF', 'Former des milliers de managers avec un module e-learning, sans s’écarter d’une charte très stricte.', 'Lire le cas SNCF', '/temoignages/module-e-learning-scorm-pour-sncf/'),
    ('Distribution', 'Groupement Mousquetaires, Fnac Darty', 'Donner la parole aux équipes de terrain et faire revivre les grands rendez-vous internes.', 'Lire le cas Mousquetaires', '/temoignages/3-videos-temoignages-produites-en-3-semaines/'),
    ('Beauté', 'L’Oréal', 'Respecter l’univers de chaque marque du groupe, même quand le délai se compte en jours.', 'Lire le cas L’Oréal', '/temoignages/4-capsules-de-marque-livrees-en-deux-semaines-pour-un-live-interne/'),
    ('Environnement', 'Veolia', 'Présenter une nouvelle dirigeante à des équipes réparties dans le monde entier.', 'Lire le cas Veolia', '/temoignages/une-video-corporate-de-prise-de-poste-livree-en-une-semaine/'),
    ('Assurance', 'Groupama', 'Rendre une expertise lisible par tous&nbsp;: économie, marchés, conseils, en quelques minutes.', 'Voir la vidéo Groupama', '/realisations/groupama-interview-dexpert-economie/'),
    ('Sport', '[Nom du client]', 'Faire vivre une compétition sur les réseaux sociaux, match après match.', 'Voir la réalisation', '/realisations/promouvoir-les-matchs-et-valoriser-les-competitions-en-video/'),
]


def rang_secteur(n, secteur, clients, texte, lien_texte, lien):
    p = 'Témoignages · secteur %d' % n
    return F(p, ['rang-secteur'], enfants=[
        F(p + ' · nom', None, COLONNE + ' padding: 0;', enfants=[
            H(p + ' · titre', secteur, 'h3', ['nom-secteur']),
            P(p + ' · clients', clients, ['clients-secteur']),
        ]),
        P(p + ' · texte', texte, ['texte-petit']),
        B(p + ' · lien', lien_texte, lien, ['temoin-lien']),
    ])


tem_secteurs = section_texte('Témoignages · secteurs', '00:01', 'Leurs secteurs', 'Des témoignages vidéo <em>dans chaque secteur.</em>',
                             'Grands groupes et ETI nous confient des projets très différents. Voici ce que nous faisons pour chacun.', [
    F('Témoignages · secteurs · rangées', ['carte-verre', 'rangs-secteurs'], enfants=[rang_secteur(n, *s) for n, s in enumerate(SECTEURS_TEMOIGNAGES, 1)]),
])

# Webinars : le déroulé (4 moments, minutage à confirmer par la cliente) et les thèmes en rangées (option C).
MOMENTS_WEBINAR = [
    ('00:00', 'Intro.', 'Le sujet du jour, les intervenants et ce que vous allez retenir.'),
    ('03:00', 'Inspirations &amp; bonnes pratiques.', 'Des vidéos qui ont marché chez d’autres entreprises, et ce que vos équipes peuvent en reprendre.'),
    ('20:00', 'Rolling.', 'Quelques minutes pour voir comment notre agence vidéo produit ce type de vidéos pour ses clients.'),
    ('24:00', 'Q&amp;A.', 'Vos questions, au micro ou par écrit. Nos intervenants répondent en direct.'),
]
THEMES_WEBINAR = [
    ('IA &amp; vidéo', 'Ce que l’IA change dans la production et dans la visibilité de vos vidéos.'),
    ('Communication interne', 'Faire passer les messages de la direction, des RH et des projets.'),
    ('Formation', 'Des modules courts que vos équipes suivent jusqu’au bout.'),
    ('Marketing', 'Lancements, réseaux sociaux, salons&nbsp;: plus de vidéos, plus souvent.'),
]

webinars_deroule = section_texte('Webinars · déroulé', '00:01', 'Le déroulé', 'Comment se passe <em>un webinar Rolling.</em>',
                                 'Trente minutes construites comme un épisode&nbsp;: peu de théorie, beaucoup d’exemples.', [
    F('Webinars · moments', ['grille-4'], enfants=[
        F('Webinars · moment %d' % n, ['carte-verre', 'carte-moment'], enfants=[
            P('Webinars · moment %d · timecode' % n, tc, ['tc-moment']),
            H('Webinars · moment %d · titre' % n, titre, 'h3', ['titre-xs']),
            P('Webinars · moment %d · texte' % n, texte, ['texte-petit']),
        ]) for n, (tc, titre, texte) in enumerate(MOMENTS_WEBINAR, 1)
    ]),
    H('Webinars · thèmes · titre', 'Nos thèmes de webinars.', 'h3', ['sous-titre-section']),
    F('Webinars · thèmes', ['carte-verre', 'rangs-themes'], enfants=[
        F('Webinars · thème %d' % n, ['rang-theme'], enfants=[
            P('Webinars · thème %d · numéro' % n, '%02d' % n, ['num-theme']),
            H('Webinars · thème %d · nom' % n, '<em>%s</em>' % nom, 'h4', ['nom-theme']),
            P('Webinars · thème %d · texte' % n, texte, ['texte-petit']),
        ]) for n, (nom, texte) in enumerate(THEMES_WEBINAR, 1)
    ]),
])

# Réalisations : « Les vidéos que nous produisons. » : 6 formats ; l'article de chaque format est choisi dans
# Elementor (widget Liste, « Contenu choisi » : article, guide ou REX ; sans choix, la carte garde son texte et un visuel en dégradé).
FORMATS_REALISATIONS = [
    ('Vidéo corporate', 'Présenter votre entreprise, un dirigeant ou un projet, en interne comme en externe.'),
    ('Aftermovie', 'Prolonger un événement et donner envie d’y revenir l’année suivante.'),
    ('Vidéo événementielle', 'Annoncer, couvrir puis résumer vos temps forts, du teaser au bilan.'),
    ('Motion design', 'Expliquer une idée complexe en une minute, sans tournage.'),
    ('Vidéo rétrospective', 'Raconter une année entière en trois minutes.'),
    ('Module e-learning', 'Former vos équipes avec des modules courts, suivis jusqu’au bout.'),
]


def carte_format(n, nom, texte):
    p = 'Réalisations · format %d' % n
    return F(p, ['carte-verre', 'carte-format'], enfants=[
        W(p + ' · contenu choisi', 'rolling-liste', contenu='articles', carte_theme='format', classe='liste-format', nombre='1', choisis_seuls='yes'),
        F(p + ' · textes', ['corps-format'], enfants=[
            P(p + ' · label', 'Format', ['label', 'label-violet']),
            H(p + ' · nom', nom, 'h3', ['titre-xs']),
            P(p + ' · texte', texte, ['texte-petit']),
        ]),
    ])


rea_formats = section_texte('Réalisations · formats', '00:01', 'Nos formats', 'Les vidéos <em>que nous produisons.</em>',
                            'Six formats qui reviennent dans nos projets. Pour chacun, un article, un guide ou un retour d’expérience pour aller plus loin.', [
    F('Réalisations · formats · cartes', ['grille-3'], enfants=[carte_format(n, *f) for n, f in enumerate(FORMATS_REALISATIONS, 1)]),
])


def haut_page_boutons(nom, pastille, pastille_cls, titre, intro, boutons, largeur='900px'):
    """Haut de page avec boutons (Offres, Contact…)."""
    racine = haut_page(nom, pastille, pastille_cls, titre, intro, largeur=largeur)
    racine.enfants[0].enfants.append(F(nom + ' · boutons', ['rangee'], 'margin-top: 32px;', enfants=[
        B(nom + ' · bouton %d' % (i + 1), t, l, c) for i, (t, l, c) in enumerate(boutons)
    ]))
    return racine


def entete_simple(prefixe, timecode, surtitre, titre=None, balise='h2', cls=None):
    return entete(prefixe, timecode, surtitre, [(titre, balise, cls or ['titre-md'])] if titre else [])


OFFRES_LIGNES = [
    ('Ce que vous nous confiez', None),
    ('Vos écrits', 'PPT, PDF, articles, pages web, modules de formation', True),
    ('Vos vidéos', 'Rushs, vidéos existantes, motion à mettre à jour', True),
    ('Vos nouveaux projets', 'Un simple brief suffit', True),
    ('Ce que nous produisons, en illimité', None),
    ('Motion design 2D et 3D', None, True), ('Montage et habillage', None, True), ('Voix off et sound design', None, True),
    ('Sous-titres et versions multilingues', None, True), ('Déclinaisons tous formats', '16:9, 9:16, 1:1', True),
    ("L'accompagnement", None),
    ('Un directeur artistique dédié', None, True), ('Un chef de projet dédié', None, True), ('Une stratégie vidéo annuelle', None, True),
    ('Des données sécurisées', 'Même pour vos contenus confidentiels', True),
    ('En plus avec Création + Tournage', None),
    ('Captation offerte', 'Partout en France, un projet à la fois', False),
    ('Interviews et témoignages', 'Collaborateurs, dirigeants, clients', False),
    ("Génération d'avatars", 'Présentateurs et porte-parole virtuels', False),
    ('Vidéos produit', 'Démos et mises en situation', False),
    ('Événements et séminaires', 'Rétrospectives et aftermovies', False),
    ('Motion 100&nbsp;% fait main, sans IA', 'Chaque plan dessiné à la main', False),
]


def case(nom, inclus):
    if inclus:
        return F(nom, None, None, enfants=[I(nom + ' · coche', 'coche-verre.png', 'Inclus', ['case-oui'], taille='thumbnail')])
    return F(nom, None, None, enfants=[P(nom + ' · non', 'Non inclus', ['case-non'])])


def ligne_offre(n, ligne):
    nom = 'Offres · ligne %02d' % n
    if ligne[1] is None and len(ligne) == 2:
        return F(nom, ['offres-ligne', 'offres-groupe'], enfants=[
            F(nom + ' · groupe', None, None, enfants=[P(nom + ' · titre', ligne[0], ['label', 'label-violet'])]),
        ])
    libelle, detail, creation = ligne
    cellule = [P(nom + ' · libellé', libelle)] + ([P(nom + ' · détail', detail, ['offres-detail'])] if detail else [])
    return F(nom, ['offres-ligne'], enfants=[
        F(nom + ' · critère', None, None, enfants=cellule),
        case(nom + ' · création', creation),
        case(nom + ' · complet', True),
    ])


offres_haut = haut_page_boutons('Offres · haut', 'Deux formules, un abonnement annuel', [], "Nos formules d'agence vidéo, <em>à prix fixe.</em>",
                                'Tous vos contenus et vos projets en vidéo, ou le tournage en plus. Un abonnement annuel, une équipe dédiée, <strong>des vidéos en illimité</strong>.',
                                [('Réserver un échange', '/contact/', ['bouton-principal']), ('Comparer les formules', '#comparer', ['bouton-verre'])])

offres_tableau = F('Offres · formules', ['section', 'section-suite', 'halo-doux'], tag='section', ancre='comparer', enfants=[
    F('Offres · formules · contenu', ['conteneur'], COLONNE, enfants=[
        entete_simple('Offres · formules', '00:01', 'Les formules'),
        F('Offres · tableau', ['carte-pleine', 'offres-tableau'], enfants=[
            P('Offres · badge', 'Le plus complet', ['offres-badge']),
            F('Offres · en-tête', ['offres-ligne', 'offres-entete'], enfants=[
                F('Offres · en-tête · titre', None, None, enfants=[H('Offres · titre', 'Comparez <em>les formules</em>', 'h2', ['titre-xs', 'titre-encart'])]),
                F('Offres · Création', None, None, enfants=[
                    H('Offres · Création · nom', 'Création illimitée', 'h3', ['titre-xs', 'titre-formule']),
                    P('Offres · Création · prix', '1&nbsp;250&nbsp;€<span> / mois</span>', ['offres-prix', 'offres-masquer']),
                    P('Offres · Création · annuel', 'Soit 15&nbsp;000&nbsp;€ / an', ['offres-detail', 'offres-masquer']),
                    P('Offres · Création · résumé', 'Tous vos contenus et vos projets, en vidéo', ['offres-resume', 'offres-masquer']),
                    B('Offres · Création · bouton', 'Choisir Création', '/contact/', ['bouton-verre', 'bouton-petit', 'offres-masquer']),
                ]),
                F('Offres · Complet', None, None, enfants=[
                    H('Offres · Complet · nom', 'Création + Tournage', 'h3', ['titre-xs', 'titre-formule']),
                    P('Offres · Complet · prix', '2&nbsp;080&nbsp;€<span> / mois</span>', ['offres-prix', 'prix-degrade', 'offres-masquer']),
                    P('Offres · Complet · annuel', 'Soit 25&nbsp;000&nbsp;€ / an', ['offres-detail', 'offres-masquer']),
                    P('Offres · Complet · résumé', 'Tout Création, plus le tournage et le motion fait main', ['offres-resume', 'offres-resume-sombre', 'offres-masquer']),
                    B('Offres · Complet · bouton', 'Choisir Complet', '/contact/', ['bouton-soleil', 'bouton-petit', 'offres-masquer']),
                ]),
            ]),
        ] + [ligne_offre(n, l) for n, l in enumerate(OFFRES_LIGNES, 1)]),
        F('Offres · prix mobile', ['grille-2', 'offres-mobile'], 'margin-top: 20px;', enfants=[
            F('Offres · mobile · Création', ['carte-pleine'], enfants=[
                P('Offres · mobile · Création · nom', 'Création illimitée', ['titre-xs']),
                P('Offres · mobile · Création · prix', '1&nbsp;250&nbsp;€<span> / mois</span>', ['offres-prix']),
                P('Offres · mobile · Création · annuel', 'Soit 15&nbsp;000&nbsp;€ / an', ['texte-petit']),
                B('Offres · mobile · Création · bouton', 'Choisir Création', '/contact/', ['bouton-verre', 'bouton-petit']),
            ]),
            F('Offres · mobile · Complet', ['carte-pleine', 'section-sombre', 'carte-prix-sombre'], enfants=[
                P('Offres · mobile · Complet · nom', 'Création + Tournage', ['titre-xs']),
                P('Offres · mobile · Complet · prix', '2&nbsp;080&nbsp;€<span> / mois</span>', ['offres-prix']),
                P('Offres · mobile · Complet · annuel', 'Soit 25&nbsp;000&nbsp;€ / an', ['texte-petit']),
                B('Offres · mobile · Complet · bouton', 'Choisir Complet', '/contact/', ['bouton-soleil', 'bouton-petit']),
            ]),
        ]),
    ]),
])


def carte_ajout(nom, visuel, label, label_cls, titre, texte, chips, chip_cls):
    return F(nom, ['carte-verre', 'carte-ajout'], tag='article', enfants=[
        visuel,
        F(nom + ' · textes', ['carte-ajout-texte'], enfants=[
            P(nom + ' · label', label, ['label'] + label_cls),
            H(nom + ' · titre', titre, 'h3', ['titre-sm', 'titre-carte']),
            P(nom + ' · texte', texte, ['texte']),
            F(nom + ' · étiquettes', ['rangee'], 'margin-top: 6px;', enfants=[P(nom + ' · étiquette %d' % (i + 1), c, [chip_cls]) for i, c in enumerate(chips)]),
        ]),
    ])


offres_ajout = F('Offres · Création + Tournage', ['section', 'section-suite'], tag='section', enfants=[
    F('Offres · ajout · contenu', ['conteneur'], COLONNE, enfants=[
        entete_simple('Offres · ajout', '00:02', 'Création + Tournage', 'Ce que <em>Création + Tournage</em> ajoute.'),
        F('Offres · ajout · cartes', ['grille-2'], enfants=[
            carte_ajout('Offres · captation', D('Offres · captation · cadre', ['cadre-photo', 'cadre-16-10'], enfants=[
                I('Offres · captation · photo', 'hero-tournage.jpg', "Tournage d'une interview dans des bureaux lumineux, caméra et lumières en place", ['image-couvrante'], taille='large'),
                P('Offres · captation · rec', 'Rec', ['bandeau-video', 'bandeau-rec']),
                P('Offres · captation · durée', '00:14:32', ['duree']),
            ]), 'Captation offerte', ['label-orange'], 'Nous venons tourner chez vous. <u>Partout en France.</u>',
                "Nos équipes se déplacent, un projet à la fois : vos collaborateurs, vos produits, vos événements passent à l'image.",
                ['Interviews', 'Vidéos produit', "Rétrospectives d'événements", 'Témoignages'], 'chip-orange'),
            carte_ajout('Offres · fait main', D('Offres · fait main · visuel', ['cadre-storyboard'], enfants=[
                I('Offres · fait main · dessin', 'storyboard-fait-main.webp', '', ['image-couvrante'], taille='large'),
            ]), 'Sans IA', ['label-violet'], 'Le motion sur-mesure, <em>100&nbsp;% fait main.</em>',
                'Sans IA : nos motion designers dessinent chaque plan à la main, pour vos sujets les plus sensibles.',
                ['Sans IA', 'Sur mesure', '100&nbsp;% fait main'], 'chip-neutre'),
        ]),
        F('Offres · promesses', ['promesses-jeu'], 'margin-top: 96px;', enfants=[
            P('Offres · promesses · sur-titre', 'Nos règles du jeu', ['label', 'label-violet']),
            H('Offres · promesses · titre', "L'illimité qui tient <em>ses promesses.</em>", 'h3', ['titre-md'], 'margin-top: 14px;'),
            F('Offres · promesses · cartes', ['cartes-jeu'], enfants=[
                F('Offres · promesse %d' % n, ['carte-verre', 'carte-jeu'], enfants=[
                    I('Offres · promesse %d · chiffre' % n, 'chiffre-%d.webp' % n, cls=['chiffre-jeu'], taille='medium'),
                    F('Offres · promesse %d · textes' % n, ['pile-serree'], enfants=[
                        H('Offres · promesse %d · titre' % n, t, 'h4', ['titre-xs']),
                        P('Offres · promesse %d · texte' % n, x, ['texte-petit']),
                    ]),
                    P('Offres · promesse %d · note' % n, m, ['note-jeu']),
                ]) for n, (t, x, m) in enumerate([
                    ('Un projet traité à fond, à la fois.', "Toute l'équipe sur votre vidéo en cours.", 'focus total'),
                    ('1 projet = 1 vidéo livrée.', 'Prête à publier, à votre charte.', 'prête à poster'),
                    ('Des allers-retours cadrés.', 'Des retours groupés, pour livrer vite.', 'sans ping-pong'),
                    ('1 abonnement = 1 équipe métier.', 'Une équipe qui connaît vos sujets.', 'vos experts'),
                ], 1)
            ]),
            P('Offres · promesses · note', "C'est notre façon de garantir la même qualité et la même vitesse, à tous nos abonnés.", ['texte'], 'margin-top: 8px; text-align: center;'),
        ]),
    ]),
])



def trouver(element, nom):
    """Élément d'un arbre par son nom (Navigateur d'Elementor)."""
    if element.nom == nom:
        return element
    for enfant in element.enfants:
        trouve = trouver(enfant, nom)
        if trouve:
            return trouve
    return None


def bloc_offre_complete():
    """00:07 de l'accueil avec les offres complètes (la page Offres est mise de côté) : tableau des 2 formules,
    « Ce que Création + Tournage ajoute », promesses en petites cartes et appel."""
    import copy
    tableau = copy.deepcopy(trouver(offres_tableau, 'Offres · tableau'))
    prix_mobile = copy.deepcopy(trouver(offres_tableau, 'Offres · prix mobile'))
    ajouts = copy.deepcopy(trouver(offres_ajout, 'Offres · ajout · cartes'))
    promesses = copy.deepcopy(trouver(offre, 'Offre · promesses'))
    return F("L'offre", ['section', 'halos-offre'], tag='section', ancre='offres', enfants=[
        F('Offre · contenu', ['conteneur'], COLONNE, enfants=[
            entete('Offre', '00:07', "L'offre", [('Un prix fixe. <em>Des vidéos sans fin.</em>', 'h2', ['titre-lg'])],
                   intro='Deux formules, un abonnement annuel, une qualité garantie. <strong>Et comme le prix est fixe, plus vous faites de vidéos, moins chacune vous coûte avec notre agence vidéo.</strong>'),
            tableau,
            prix_mobile,
            H('Offre · ajout · titre', 'Ce que <em>Création + Tournage</em> ajoute.', 'h3', ['titre-md'], 'margin-top: 96px; margin-bottom: 32px;'),
            ajouts,
            promesses,
            F('Offre · boutons', ['rangee'], 'justify-content: center; margin-top: 36px;', enfants=[
                B('Offre · bouton principal', 'Réserver un échange', '/contact/', ['bouton-principal']),
            ]),
        ]),
    ])


offre_complete = bloc_offre_complete()
BLOCS[[c for c, _, _ in BLOCS].index('10-offre')] = ('10-offre', "Rolling · 10 L'offre", offre_complete)
BLOCS_VARIANTES.append(('10-offre-courte', "Rolling · 10 L'offre (version courte : 2 formules et promesses)", offre))

def montage(prefixe, debut, fin, clips, quatre=False):
    """Frise de montage : clips = [(classe de couleur, nom du clip, titre, texte, pastille rouge ou None)]."""
    return F(prefixe + ' · frise', ['carte-verre', 'montage'], enfants=[
        F(prefixe + ' · règle', ['montage-regle'], enfants=[P(prefixe + ' · règle · début', debut), P(prefixe + ' · règle · fin', fin)]),
        F(prefixe + ' · piste', ['montage-piste'] + (['montage-4'] if quatre else []), enfants=[
            F(prefixe + ' · clip %d' % n, ['clip'] + ([cls] if cls else []), enfants=[
                F(prefixe + ' · clip %d · barre' % n, ['clip-barre'], enfants=[
                    P(prefixe + ' · clip %d · numéro' % n, 'Clip %02d' % n, ['clip-numero']),
                    P(prefixe + ' · clip %d · nom' % n, nom, ['clip-nom']),
                ] + ([P(prefixe + ' · clip %d · en cours' % n, rec, ['clip-rec'])] if rec else [])),
                H(prefixe + ' · clip %d · titre' % n, titre, 'h3', ['titre-xs']),
                P(prefixe + ' · clip %d · texte' % n, texte, ['texte']),
            ]) for n, (cls, nom, titre, texte, rec) in enumerate(clips, 1)
        ]),
    ])


offres_ensuite = F('Offres · et ensuite', ['section', 'section-suite'], tag='section', enfants=[
    F('Offres · ensuite · contenu', ['conteneur'], COLONNE, enfants=[
        entete_simple('Offres · ensuite', '00:03', 'Et ensuite', 'Ce qui se passe <em>après votre échange.</em>'),
        montage('Offres · ensuite', '00:00:00', '∞', [
            (None, 'Jour J · 30 min', "L'échange.", "Nous passons en revue vos contenus et vos projets. Vous connaissez le prix dès la fin de l'échange.", None),
            ('clip-demande', '[Semaine 1]', 'Votre stratégie vidéo.', "Votre plan vidéo de l'année et vos 3&nbsp;premières vidéos, choisies ensemble. [Délai à confirmer]", None),
            ('clip-mauve', '[Semaine 2]', 'Votre première vidéo.', 'Votre chef de projet et votre directeur artistique lancent la production. Vous validez, nous ajustons. [Délai à confirmer]', None),
            ('clip-final', 'Ensuite', "Une vidéo après l'autre.", 'Vous ajoutez vos projets quand vous voulez. Nous les traitons un à la fois, sans compter.', 'En continu'),
        ], quatre=True),
    ]),
])

QUESTIONS_OFFRES = [
    ('Combien de projets pouvons-nous lancer&nbsp;?', 'Autant que vous voulez, en illimité. Nous traitons un projet à fond à la fois : nous le livrons, puis nous enchaînons sur le suivant.'),
    ('Quel délai pour une vidéo&nbsp;?', '[Réponse à fournir : délai moyen entre le brief et la livraison.]'),
    ("L'abonnement nous engage-t-il pour un an&nbsp;?", "[Réponse à fournir : durée d'engagement, reconduction, résiliation.]"),
    ('Comment se passe le paiement&nbsp;?', '[Réponse à fournir : paiement mensuel ou annuel, facturation.]'),
    ("Pouvons-nous changer de formule en cours d'année&nbsp;?", '[Réponse à fournir.]'),
]


def bloc_faq(prefixe, timecode, surtitre, titre, questions, section_cls=None):
    tete = entete_simple(prefixe, timecode, surtitre, titre) if timecode else F(prefixe + ' · en-tête', ['entete-section'], enfants=[H(prefixe + ' · titre', titre, 'h2', ['titre-md'])])
    return F(prefixe, ['section', 'section-suite'] + (section_cls or []), tag='section', enfants=[
        F(prefixe + ' · contenu', ['conteneur', 'conteneur-etroit'], COLONNE, enfants=[
            tete,
            F(prefixe + ' · questions', ['liste-questions'], enfants=[
                F(prefixe + ' · question %d' % n, ['carte-verre', 'carte-question'], enfants=[
                    H(prefixe + ' · question %d · titre' % n, q, 'h3', ['titre-question']),
                    P(prefixe + ' · question %d · réponse' % n, r, ['texte']),
                ]) for n, (q, r) in enumerate(questions, 1)
            ]),
        ]),
    ])


offres_faq = bloc_faq('Offres · FAQ', '00:04', "L'abonnement", 'Vos questions <em>sur l’abonnement.</em>', QUESTIONS_OFFRES)


QUESTIONS_CONTACT = [
    ('Faut-il préparer quelque chose avant de prendre contact&nbsp;?', 'Non. Si vous le pouvez, gardez sous la main 2 ou 3 contenus que vous aimeriez voir en vidéo&nbsp;: un article, un module de formation, une présentation.'),
    ("L'échange est-il payant ou engageant&nbsp;?", "Non, l'échange est gratuit et sans engagement."),
    ('Qui sera présent de votre côté&nbsp;?', 'Un membre de notre équipe, chef de projet ou directeur artistique.'),
    ("Et après l'échange&nbsp;?", 'Vous serez recontacté et recevrez votre stratégie vidéo et le prix de la formule adaptée.'),
]

contact_haut = F('Contact · échange', ['section', 'section-entete', 'entete-page', 'halos-haut'], tag='section', enfants=[
    F('Contact · contenu', ['conteneur', 'contact-grille'], enfants=[
        F('Contact · textes', None, COLONNE, enfants=[
            F('Contact · pastille', ['pastille'], enfants=[P('Contact · pastille · texte', '30 minutes, sans engagement')]),
            H('Contact · titre', 'Parlons de <em>vos vidéos.</em>', 'h1', ['titre-lg'], 'margin-top: 26px;'),
            P('Contact · introduction', 'Un premier contact pour faire le point sur vos contenus et vos projets. Vous repartez avec votre stratégie vidéo et vos 3&nbsp;premières vidéos à produire.', ['texte-intro'], 'margin-top: 22px;'),
            H('Contact · pendant', "Pendant l'échange", 'h2', ['label'], 'margin-top: 36px;'),
            F('Contact · coches', None, 'margin-top: 14px; padding: 0;', enfants=[liste_coches('Contact', [
                'Ensemble, nous passons en revue vos contenus et vos projets', 'Puis nous choisissons ensemble vos 3 premières vidéos',
                "Nous vous montrerons des cas d'usages de votre métier", 'Enfin, nous choisirons la formule qui vous conviendrait le mieux'])]),
            F('Contact · preuve', ['rangee'], 'margin-top: 32px;', enfants=[
                F('Contact · visages', ['visages'], enfants=[I('Contact · visage %d' % n, 'visage-%d.jpg' % n, taille='thumbnail') for n in (1, 2, 3)]),
                P('Contact · preuve · texte', 'Par les <a href="https://www.pitchy.fr" target="_blank">équipes de <strong>Pitchy</strong></a> - 13 ans de vidéo, +500 grandes entreprises.', ['texte-petit']),
            ]),
            F('Contact · écrire', ['carte-pleine'], 'margin-top: 36px;', enfants=[
                H('Contact · écrire · titre', 'Vous préférez écrire&nbsp;?', 'h2', ['titre-xs']),
                P('Contact · écrire · texte', 'Écrivez-nous à <a href="mailto:contact@agence-rolling.fr">contact@agence-rolling.fr</a>. Nous répondons sous 24 heures ouvrées.', ['texte']),
            ]),
        ]),
        F('Contact · calendrier', ['contact-cote'], enfants=[
            F('Contact · emplacement', ['carte-verre', 'zone-calendrier'], enfants=[
                P('Contact · timecode', '00:30:00', ['timecode', 'timecode-rec', 'timecode-coin']),
                W('Contact · calendrier HubSpot', 'html', html='Collez ici le code du calendrier HubSpot (cet élément est un bloc HTML).'),
            ]),
        ]),
    ]),
])

contact_offres = F('Contact · formules', ['section', 'section-suite'], tag='section', enfants=[
    F('Contact · formules · contenu', ['conteneur', 'conteneur-etroit'], COLONNE, enfants=[
        F('Contact · formules · en-tête', ['entete-section'], enfants=[
            H('Contact · formules · titre', 'Deux formules, <em>à prix fixe, en illimité.</em>', 'h2', ['titre-md']),
            P('Contact · formules · introduction', "Un abonnement annuel, une équipe dédiée. Nous vous aidons à choisir pendant l'échange.", ['texte-intro']),
        ]),
        F('Contact · formules · cartes', ['grille-2'], enfants=[
            F('Contact · formule Création', ['carte-pleine'], enfants=[
                H('Contact · formule Création · nom', 'Création illimitée', 'h3', ['titre-xs']),
                P('Contact · formule Création · prix', '1&nbsp;250&nbsp;€<span> / mois</span>', ['offres-prix']),
                P('Contact · formule Création · texte', 'Tous vos contenus et vos projets, en vidéo.', ['texte-petit']),
            ]),
            F('Contact · formule Complet', ['carte-pleine', 'section-sombre', 'carte-prix-sombre'], enfants=[
                H('Contact · formule Complet · nom', 'Création + Tournage', 'h3', ['titre-xs']),
                P('Contact · formule Complet · prix', '2&nbsp;080&nbsp;€<span> / mois</span>', ['offres-prix']),
                P('Contact · formule Complet · texte', 'Tout Création, plus le tournage et le motion fait main.', ['texte-petit']),
            ]),
        ]),
        F('Contact · formules · bouton', ['rangee'], 'justify-content: center; margin-top: 28px;', enfants=[
            B('Contact · formules · comparer', 'Comparer les formules', '/#offres', ['bouton-verre']),
        ]),
    ]),
])

contact_showreel = F('Contact · showreel', ['section', 'section-suite'], tag='section', enfants=[
    F('Contact · showreel · contenu', ['conteneur'], COLONNE, enfants=[
        entete_simple('Contact · showreel', '00:01', 'Le showreel', 'Ce que nous faisons, <em>en une minute.</em>'),
        F('Contact · showreel · scène', ['scene-bulles'], 'margin-top: 48px;', enfants=[
            D('Contact · showreel · cadre', ['cadre-photo', 'cadre-cinema', 'cadre-showreel'], enfants=[
                I('Contact · showreel · affiche', 'showreel-affiche.jpg', '', ['image-couvrante'], taille='large'),
                W('Contact · showreel · vidéo', 'rolling-video', source='lien', mode='boucle', titre='Showreel Rolling', libelle='Lire avec le son : %s'),
                P('Contact · showreel · bandeau', 'Showreel', ['bandeau-video']),
                P('Contact · showreel · durée', '0:59', ['duree']),
                I('Contact · showreel · lecture', 'bouton-lecture.png', cls=['lecture-centre'], taille='thumbnail'),
            ]),
            W('Contact · showreel · citations', 'rolling-liste', contenu='temoignages', nombre='3', classe='bulles-showreel', carte_theme='bulle', citations_courtes='yes', une_auto=''),
        ]),
    ]),
])

contact_realisations = F('Contact · réalisations', ['section', 'section-suite'], tag='section', enfants=[
    F('Contact · réalisations · contenu', ['conteneur'], COLONNE, enfants=[
        entete_simple('Contact · réalisations', '00:02', 'Déjà à l’œuvre', 'Née chez Pitchy, <em>déjà à l’œuvre.</em>'),
        F('Contact · chiffres', ['plaque-libre', 'plaque-large'], 'margin-top: 48px;', enfants=[
            chiffre('Contact · ans', ['1', '3'], '13', 'ans de vidéo pour les entreprises'),
            chiffre('Contact · entreprises', ['plus', '5', '0', '0'], '+500', 'grandes entreprises équipées'),
            chiffre('Contact · studio', ['1'], '1', 'studio motion &amp; tournage intégré'),
            chiffre('Contact · plateforme', ['1'], '1', 'plateforme de production propriétaire'),
        ]),
        H('Contact · réalisations · titre masqué', 'Nos dernières réalisations', 'h3', ['texte-masque']),
        W('Contact · réalisations · liste', 'rolling-liste', contenu='realisations', nombre='3', classe='grille-3', carte_theme='exemple', extraits='0'),
        F('Contact · réalisations · bouton', ['rangee'], 'justify-content: center; margin-top: 36px;', enfants=[
            B('Contact · réalisations · toutes', 'Voir toutes les réalisations', '/realisations/', ['bouton-principal']),
        ]),
    ]),
])

contact_faq = F('Contact · FAQ', ['section', 'section-lilas'], tag='section', enfants=[
    F('Contact · FAQ · contenu', ['conteneur', 'conteneur-etroit'], COLONNE, enfants=[
        F('Contact · FAQ · en-tête', ['entete-section'], enfants=[H('Contact · FAQ · titre', "Vos questions <em>sur l'échange.</em>", 'h2', ['titre-md'])]),
        F('Contact · FAQ · questions', ['liste-questions'], enfants=[
            F('Contact · question %d' % n, ['carte-verre', 'carte-question'], enfants=[
                H('Contact · question %d · titre' % n, q, 'h3', ['titre-question']),
                P('Contact · question %d · réponse' % n, r, ['texte']),
            ]) for n, (q, r) in enumerate(QUESTIONS_CONTACT, 1)
        ]),
    ]),
])


agence_haut = F("L'agence · haut", ['section', 'section-entete', 'entete-page', 'halos-haut'], tag='section', enfants=[
    F("L'agence · haut · contenu", ['conteneur'], COLONNE, enfants=[
        W("L'agence · fil d’Ariane", 'rolling-ariane'),
        F("L'agence · présentation", ['agence-hero'], enfants=[
            F("L'agence · textes", None, COLONNE, enfants=[
                F("L'agence · pastille", ['pastille'], enfants=[P("L'agence · pastille · texte", 'Lancée en novembre 2026')]),
                H("L'agence · titre", "Rolling, l'agence vidéo<br><em>née chez Pitchy.</em>", 'h1', ['titre-lg'], 'margin-top: 22px;'),
                P("L'agence · introduction", "Depuis treize ans, nous accompagnons les grandes entreprises en vidéo. Certaines équipes veulent créer elles-mêmes&nbsp;: c'est Pitchy. D'autres veulent déléguer&nbsp;: c'est Rolling, une équipe qui produit pour vous, à prix fixe, en illimité.", ['texte-intro'], 'margin-top: 22px; max-width: 600px;'),
                F("L'agence · boutons", ['rangee'], 'margin-top: 34px;', enfants=[
                    B("L'agence · réserver", 'Réserver un échange', '/contact/', ['bouton-principal']),
                    B("L'agence · offres", 'Voir les offres', '/#offres', ['bouton-verre']),
                ]),
            ]),
            F("L'agence · photo", ['carte-verre', 'agence-photo', 'flotte'], enfants=[
                D("L'agence · photo · cadre", ['cadre-photo'], 'aspect-ratio: 1 / 1;', enfants=[
                    I("L'agence · photo · image", 'hero-tournage.jpg', "L'équipe Rolling en tournage, derrière la caméra", ['image-couvrante'], taille='large'),
                    P("L'agence · photo · bandeau", 'Backstage', ['bandeau-video']),
                ]),
            ]),
        ]),
    ]),
])

agence_video = F("L'agence · vidéo", ['section', 'section-suite'], tag='section', enfants=[
    F("L'agence · vidéo · contenu", ['conteneur'], COLONNE, enfants=[
        entete("L'agence · vidéo", '00:00', 'En 54 secondes', [('Rolling, <em>en 54 secondes.</em>', 'h2', ['titre-md'])],
               intro='Qui nous sommes, comment nous travaillons, qui va produire vos vidéos.'),
        F("L'agence · vidéo · scène", None, 'display: flex; flex-direction: column; align-items: stretch; gap: 0; width: 100%; padding: 0;', enfants=[
            D("L'agence · vidéo · cadre", ['carte-verre', 'carte-ecran'], enfants=[
                D("L'agence · vidéo · écran", ['cadre-photo', 'cadre-16-9', 'cadre-showreel'], enfants=[
                    I("L'agence · vidéo · affiche", 'hero-interview.jpg', '', ['image-couvrante'], taille='large'),
                    W("L'agence · vidéo · lecteur", 'rolling-video', source='lien', mode='boucle', titre='Rolling en 54 secondes', libelle='Lire avec le son : %s'),
                    I("L'agence · vidéo · lecture", 'bouton-lecture.png', cls=['lecture-centre'], taille='thumbnail'),
                ]),
            ]),
            # Chapitres facultatifs : vide = rien sur le site (rappel dans l'éditeur seulement).
            W("L'agence · vidéo · chapitres", 'rolling-video', partie='chapitres', chapitres=''),
        ]),
    ]),
])

agence_histoire = F("L'agence · histoire", ['section', 'section-suite'], tag='section', enfants=[
    F("L'agence · histoire · contenu", ['conteneur'], COLONNE, enfants=[
        entete_simple("L'agence · histoire", '00:01', 'Notre histoire', "Cette fois, <em>c'est nous qui produisons.</em>"),
        montage("L'agence · histoire", '00:00:00', '13:00:00', [
            (None, 'Pitchy · depuis 13 ans', 'Pitchy équipe les entreprises.', 'Pitchy, la <a href="https://www.pitchy.fr/?utm_source=Pitchy&amp;utm_medium=site&amp;utm_campaign=backlink_rolling" target="_blank">plateforme française de création vidéo</a>, donne aux équipes com, RH et formation de +500 grandes entreprises les outils pour faire leurs vidéos.', None),
            ('clip-demande', 'Vos demandes', '«&nbsp;Et si vous le faisiez pour nous&nbsp;?&nbsp;»', "Beaucoup de nos clients créent leurs vidéos avec Pitchy Solutions. Puis d'autres nous demandaient de les produire pour eux, de l'idée à la livraison.", None),
            ('clip-final', 'Rolling · novembre 2026', 'Rolling est lancée.', "Les équipes de Pitchy lancent leur agence vidéo en abonnement&nbsp;: nos créas, notre studio et notre IA Factory produisent pour vous. Pitchy continue, à côté.", 'En cours'),
        ]),
        F("L'agence · citation des fondateurs", ['carte-verre', 'temoin', 'temoin-une', 'citation-fondateurs'], enfants=[
            D("L'agence · fondateurs · cadre", ['cadre-photo', 'fondateurs-photo'], enfants=[
                I("L'agence · fondateurs · photo", 'hero-interview.jpg', 'Lionel Chouraqui et Benjamin Chouraqui, fondateurs de Rolling', ['image-couvrante'], taille='large'),
            ]),
            F("L'agence · fondateurs · texte", None, COLONNE + ' gap: 18px;', enfants=[
                P("L'agence · fondateurs · citation", "Treize ans aux côtés de milliers d’entreprises sur leurs enjeux vidéo nous ont appris une chose&nbsp;: tout le monde a compris que c’était devenu vital, mais trop nombreux sont ceux encore qui manquent de temps. <a href=\"/\">Rolling</a>, c’est notre réponse&nbsp;: une équipe qui produit pour vous, à prix fixe, en illimité.", ['temoin-citation']),
                F("L'agence · fondateurs · auteurs", ['temoin-auteur'], enfants=[
                    P("L'agence · fondateurs · noms", '<strong>Lionel Chouraqui et Benjamin Chouraqui</strong><br>Fondateurs et dirigeants de Pitchy et de Rolling', ['texte-petit']),
                ]),
            ]),
        ]),
    ]),
])

agence_convictions = F("L'agence · convictions", ['section', 'section-chaude'], tag='section', enfants=[
    F("L'agence · convictions · contenu", ['conteneur'], COLONNE, enfants=[
        entete_simple("L'agence · convictions", '00:02', 'Nos convictions', 'Ce qui ne change pas chez Rolling, <u>vidéo après vidéo.</u>'),
        F("L'agence · convictions · cartes", ['grille-2'], enfants=[
            F("L'agence · conviction %d" % n, ['carte-verre', 'conviction'], tag='article', enfants=[
                H("L'agence · conviction %d · titre" % n, titre, 'h3', ['titre-xs', 'titre-point'] + ([point] if point else [])),
                P("L'agence · conviction %d · texte" % n, texte, ['texte']),
            ]) for n, (point, titre, texte) in enumerate([
                ('titre-point-bleu', "Le meilleur de l'humain et de l'IA.", "Notre IA Factory accélère tout ce qui peut l'être : pistes créatives, voix off, sous-titres, traductions, déclinaisons. Nos créas gardent la direction artistique, l'animation à la main et la validation finale."),
                (None, 'Un prix fixe, en illimité.', "Pas de devis à chaque vidéo. <a href=\"/#offres\">Un abonnement</a>, et vos contenus deviennent des vidéos, un projet après l'autre, sans compter."),
                (None, 'Une équipe dédiée.', 'Un directeur artistique et un chef de projet qui connaissent vos enjeux, votre charte et vos équipes. Et toujours les mêmes interlocuteurs chez Rolling&nbsp;!'),
                ('titre-point-bleu', 'Le regard final, toujours humain.', 'Chaque vidéo est relue et validée par nos équipes avant de vous être livrée. La qualité est garantie sur chaque vidéo.'),
            ], 1)
        ]),
        F("L'agence · chiffres", ['plaque-chiffres'], 'margin-top: 56px;', enfants=[
            chiffre("L'agence · ans", ['1', '3'], '13', 'ans de vidéo pour les entreprises'),
            chiffre("L'agence · entreprises", ['plus', '5', '0', '0'], '+500', 'grandes entreprises équipées'),
            chiffre("L'agence · studio", ['1'], '1', 'studio motion &amp; tournage intégré'),
            chiffre("L'agence · plateforme", ['1'], '1', 'plateforme de production propriétaire'),
        ]),
    ]),
])

def grille_ou_bande(nom, membres, style, defile):
    """Portraits en grille centrée, ou en bande qui défile (masque-bords > equipe-defilante, comme les logos)."""
    if not defile:
        return F(nom, ['grille-equipe', 'defile-partout'], style, enfants=membres)
    return F(nom + ' · bande', ['masque-bords'], style, enfants=[F(nom, ['equipe-defilante'], enfants=membres)])


def bloc_agence_equipe(defile=False):
    cr = [membre("L'agence créas", c, n, p) for c, n, p in [('alex', 'Alex', 'Responsable Équipe Motion Design'), ('thomas', 'Thomas', 'Directeur Artistique'), ('victor', 'Victor', 'Motion Designer'),
                                                           ('vincent', 'Vincent', 'Cadreur'), ('sophie', 'Sophie', 'Cheffe de Projet'), ('marion-t', 'Marion', 'Responsable Agence vidéo'),
                                                           ('angie', 'Angie', 'Motion Designer')]]
    ex = [membre("L'agence experts", c, n, p, sombre=True) for c, n, p in [('ronan', 'Ronan', 'Directeur Technique'), ('marion-l', 'Marion', 'Développeuse Full-Stack'), ('ines', 'Inès', 'DevOps'),
                                                                          ('hakim', 'Hakim', 'Développeur Back-End'), ('maxime', 'Maxime', 'Product Manager Senior'),
                                                                          ('nathaniel', 'Nathaniel', 'Fullstack Javascript developer'), ('james', 'James', 'Senior developer and Audio Engineer')]]
    # Créas sur le fond pêche, fondu, experts IA sur le fond foncé (comme l'accueil : l'humain en couleur, l'IA en foncé).
    return F("L'agence · équipe", ['equipe-bandes'], tag='section', enfants=[
        F("L'agence · bande créas", ['bande-creas'], enfants=[
            F("L'agence · bande créas · contenu", ['conteneur'], COLONNE, enfants=[
                entete_simple("L'agence · équipe", '00:03', "L'équipe", 'Les visages <em>derrière vos vidéos.</em>'),
                H("L'agence · créas · titre", 'Notre réseau de <strong>créas.</strong>', 'h3', ['titre-sm']),
                grille_ou_bande("L'agence · créas", cr, 'margin-top: 36px;', defile),
            ]),
        ]),
        F("L'agence · ensemble", ['bande-fondu'], enfants=[
            P("L'agence · ensemble · pastille", 'Ensemble sur chaque projet', ['pastille-ensemble']),
        ]),
        F("L'agence · bande experts", ['section-sombre', 'bande-ia'], enfants=[
            F("L'agence · bande experts · contenu", ['conteneur'], COLONNE, enfants=[
                H("L'agence · experts · titre", 'Nos experts <em>IA.</em>', 'h3', ['titre-sm']),
                grille_ou_bande("L'agence · experts", ex, 'margin-top: 36px;', defile),
            ]),
        ]),
    ])


agence_equipe = bloc_agence_equipe()
agence_equipe_defile = bloc_agence_equipe(True)
BLOCS_VARIANTES.append(('p-agence-4-equipe-defile', "Rolling · L'agence · 00:03 L'équipe (version qui défile)", agence_equipe_defile))

agence_lieu = F("L'agence · où nous trouver", ['section', 'section-lilas'], tag='section', enfants=[
    F("L'agence · lieu · contenu", ['conteneur', 'agence-lieu'], enfants=[
        F("L'agence · lieu · textes", None, COLONNE, enfants=[
            F("L'agence · lieu · repère", ['sur-titre'], enfants=[P("L'agence · lieu · timecode", '00:04', ['timecode']), P("L'agence · lieu · sur-titre", 'Où nous trouver')]),
            H("L'agence · lieu · titre", 'Basés à Paris. Rolling est <u>Partout en France.</u>', 'h2', ['titre-md'], 'margin-top: 22px;'),
            P("L'agence · lieu · texte", 'Notre studio Rolling est à Paris. Et nos équipes de tournage se déplacent dans toute la France pour filmer vos collaborateurs, vos événements et vos produits.', ['texte-intro'], 'margin-top: 20px; max-width: 560px;'),
        ]),
        F("L'agence · confiance", ['carte-verre', 'agence-confiance'], enfants=[
            P("L'agence · confiance · label", 'Vos données, protégées', ['label', 'label-violet']),
            badges("L'agence", None, clair=True),
        ]),
    ]),
    F("L'agence · réseaux · conteneur", ['conteneur', 'si-reseaux'], COLONNE, enfants=[
        F("L'agence · réseaux", ['cartes-reseaux'], enfants=[
            F("L'agence · LinkedIn", ['carte-verre', 'carte-reseau', 'reseau-linkedin', 'si-reseau--linkedin'], enfants=[
                H("L'agence · LinkedIn · titre", 'Les coulisses sur LinkedIn.', 'h3', ['titre-xs', 'titre-reseau']),
                P("L'agence · LinkedIn · texte", 'Nos projets en cours, l’équipe et nos conseils vidéo.', ['texte-petit']),
                B("L'agence · LinkedIn · lien", 'Suivre Rolling sur LinkedIn', DYN('rolling-reseau', reseau='linkedin'), ['temoin-lien'], onglet=True),
            ]),
            F("L'agence · YouTube", ['carte-verre', 'carte-reseau', 'reseau-youtube', 'si-reseau--youtube'], enfants=[
                H("L'agence · YouTube · titre", 'Nos vidéos sur YouTube.', 'h3', ['titre-xs', 'titre-reseau']),
                P("L'agence · YouTube · texte", 'Toutes nos réalisations publiques et nos making-of, au même endroit.', ['texte-petit']),
                B("L'agence · YouTube · lien", 'Voir la chaîne YouTube', DYN('rolling-reseau', reseau='youtube'), ['temoin-lien'], onglet=True),
            ]),
        ]),
    ]),
])


landing_hero = F('Landing · hero', ['section', 'section-entete', 'entete-page', 'halos-haut'], tag='section', enfants=[
    F('Landing · hero · contenu', ['conteneur', 'landing-hero'], enfants=[
        F('Landing · textes', None, COLONNE, enfants=[
            F('Landing · pastille', ['pastille'], enfants=[P('Landing · pastille · texte', 'Agence de production vidéo à Paris')]),
            H('Landing · titre', "L'agence vidéo par abonnement<em>, en illimité.</em>", 'h1', ['titre-lg'], 'margin-top: 24px;'),
            P('Landing · chapô', "Rolling est l'agence de production vidéo en abonnement des équipes com, marketing, RH et formation à prix fixe, <u>en illimité.</u>", ['chapo'], 'margin-top: 22px;'),
            F('Landing · boutons', ['rangee'], 'margin-top: 32px;', enfants=[
                B('Landing · réserver', 'Réserver un échange', '#landing-rdv', ['bouton-principal']),
                B('Landing · offres', 'Voir les offres', '#landing-offres', ['bouton-verre']),
            ]),
            P('Landing · précision', '30 minutes, en visio. Vous repartez avec vos 3 premières vidéos à produire.', ['texte-petit'], 'margin-top: 14px;'),
            F('Landing · preuve', ['rangee'], 'margin-top: 28px;', enfants=[
                F('Landing · visages', ['visages'], enfants=[I('Landing · visage %d' % n, 'visage-%d.jpg' % n, taille='thumbnail') for n in (1, 2, 3, 4)]),
                P('Landing · preuve · texte', 'Par les équipes de <strong>Pitchy</strong> - 13 ans de vidéo, +500 grandes entreprises.', ['texte-petit']),
            ]),
        ]),
        F('Landing · visuel', ['vignette-video', 'flotte'], enfants=[
            D('Landing · visuel · cadre', ['cadre-photo', 'cadre-4-3', 'cadre-showreel'], enfants=[
                I('Landing · visuel · image', 'hero-tournage.jpg', "Caméra en plein tournage, l'écran de contrôle montre une interview", ['image-couvrante'], taille='large'),
                W('Landing · visuel · vidéo', 'rolling-video', source='lien', mode='boucle', titre='Showreel Rolling', libelle='Lire avec le son : %s'),
                P('Landing · visuel · bandeau', 'Showreel', ['bandeau-video']),
                P('Landing · visuel · durée', '0:59', ['duree']),
                I('Landing · visuel · lecture', 'bouton-lecture.png', cls=['lecture-centre'], taille='thumbnail'),
            ]),
        ]),
    ]),
    F('Landing · logos', None, COLONNE + ' margin-top: 56px; width: 100%; padding: 0;', enfants=[
        F('Landing · logos · titre', ['conteneur'], 'justify-content: center;', enfants=[
            P('Landing · logos · libellé', 'Ils nous font confiance', ['label'], 'text-align: center; width: 100%;'),
        ]),
        F('Landing · logos · bande', None, 'margin-top: 22px; width: 100%; padding: 0;', enfants=[W('Landing · logos · liste', 'rolling-logos')]),
    ]),
])

landing_douleur = F('Landing · constat', ['section', 'section-sombre', 'halos-nuit'], tag='section', enfants=[
    F('Landing · constat · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Landing · constat', '00:01', 'Le constat', [
            ('Vos concurrents passent à la vidéo.', 'p', ['titre-lg', 'titre-eteint']),
            ('<em>Et vous&nbsp;?</em>', 'h2', ['titre-lg']),
        ]),
        F('Landing · constat · cartes', ['grille-4'], enfants=[
            F('Landing · constat · %s' % nom, ['carte-verre', 'carte-douleur'], enfants=[
                P('Landing · constat · %s · question' % nom, question, ['texte-petit']),
                P('Landing · constat · %s · mot' % nom, mot, ['titre-sm']),
            ]) for nom, question, mot in [('emails', 'Vos emails internes&nbsp;?', '<em>Ignorés.</em>'), ('articles', 'Vos articles de blog&nbsp;?', '<em>Survolés.</em>'),
                                           ('modules', 'Vos modules PowerPoint&nbsp;?', '<em>Subis.</em>'), ('événements', 'Vos événements&nbsp;?', '<u>Oubliés.</u>')]
        ]),
        P('Landing · constat · conclusion', "Vous n'avez pas le temps&nbsp;? C'est notre métier d'agence de communication vidéo : nous nous en occupons, sans limite.", ['titre-xs'], 'margin-top: 44px;'),
    ]),
])

COMPARATIF = [
    ("Prix connu à l'avance", ['Au devis', 'Salaires et outils', 'Oui', 'Au devis'], 'Prix fixe'),
    ('Volume de vidéos', ['Selon disponibilité', "Selon l'équipe", 'Limité', 'Par projet'], 'Illimité'),
    ('Motion, tournage, interviews, avatars', ['Une spécialité', "Selon l'équipe", 'Modèles', 'Oui'], "Tout, à l'année"),
    ('Tous les formats et les langues', ['En option', "Selon l'équipe", 'Limité', 'En option'], 'Inclus'),
    ('Directeur artistique dédié', ['Non', "Selon l'équipe", 'Non', 'Oui'], 'Inclus'),
    ('Expertise com interne, RH, formation', ['Variable', 'Oui', 'Non', 'Rare'], '13 ans, +500 clients'),
]
SOLUTIONS = ['Freelance', 'Studio interne', 'En interne avec Canva', 'Agence de pub']


def ligne_comparatif(n, critere, valeurs, nous):
    nom = 'Comparatif · ligne %d' % n
    return F(nom, ['comparatif-ligne'], enfants=[F(nom + ' · critère', None, None, enfants=[P(nom + ' · critère · texte', critere)])] + [
        F(nom + ' · %s' % sol, None, None, enfants=[P(nom + ' · %s · solution' % sol, sol, ['comparatif-solution']), P(nom + ' · %s · valeur' % sol, v)])
        for sol, v in zip(SOLUTIONS, valeurs)
    ] + [F(nom + ' · Rolling', None, None, enfants=[
        P(nom + ' · Rolling · solution', 'Rolling', ['comparatif-solution']),
        I(nom + ' · Rolling · coche', 'coche-verre.png', cls=['coche'], taille='thumbnail'),
        P(nom + ' · Rolling · valeur', nous),
    ])])


landing_produit = F('Landing · pourquoi Rolling', ['section', 'halo-doux'], tag='section', enfants=[
    F('Landing · produit · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Landing · produit', '00:05', 'Pourquoi Rolling', [("Pourquoi Rolling, plutôt <em>qu'une autre solution&nbsp;?</em>", 'h2', ['titre-lg'])]),
        F('Landing · bénéfices', ['promesses-jeu'], 'margin-top: 48px;', enfants=[
            H('Landing · bénéfices · titre', 'Ce que ça change <em>pour nos clients.</em>', 'h3', ['titre-md']),
            F('Landing · bénéfices · cartes', ['cartes-jeu'], enfants=[
                F('Landing · bénéfice %d' % n, ['carte-verre', 'carte-jeu', 'carte-jeu-note'], enfants=[
                    P('Landing · bénéfice %d · note' % n, note, ['note-tete']),
                    F('Landing · bénéfice %d · textes' % n, ['pile-serree'], enfants=[
                        H('Landing · bénéfice %d · titre' % n, titre, 'h4', ['titre-xs']),
                        P('Landing · bénéfice %d · texte' % n, texte, ['texte-petit']),
                    ]),
                ]) for n, (titre, texte, note) in enumerate([
                    ('Vos contenus enfin regardés', 'Vos emails, modules et événements deviennent des vidéos que vos équipes ont envie de voir.', 'enfin vus'),
                    ('Zéro devis', 'Une demande, une vidéo&nbsp;: pas de négociation à chaque projet.', 'sans négo'),
                    ('Toujours une vidéo en cours', 'Nous enchaînons les projets, sans attente entre deux commandes.', 'non-stop'),
                    ('Tous vos formats', '16:9, 9:16, carré, sous-titres et langues, sans surcoût.', 'tout inclus'),
                ], 1)
            ]),
        ]),
        P('Landing · produit · intro', "Un freelance, votre studio interne, une production en interne avec Canva ou une agence de pub&nbsp;: chacun a ses forces. Voici ce qui change avec une agence de vidéo à l'année.", ['texte-intro'], 'margin-top: 64px; max-width: 780px;'),
        F('Landing · comparatif', ['carte-pleine', 'comparatif'], 'margin-top: 28px;', enfants=[
            F('Comparatif · en-tête', ['comparatif-ligne', 'comparatif-entete'], enfants=[
                F('Comparatif · en-tête · critère', None, None, enfants=[P('Comparatif · en-tête · critère · texte', 'Critère')]),
            ] + [F('Comparatif · en-tête · %s' % sol, None, None, enfants=[P('Comparatif · en-tête · %s · texte' % sol, sol)]) for sol in SOLUTIONS]
              + [F('Comparatif · en-tête · Rolling', None, None, enfants=[P('Comparatif · en-tête · Rolling · texte', 'Rolling')])]),
        ] + [ligne_comparatif(n, c, v, r) for n, (c, v, r) in enumerate(COMPARATIF, 1)]),
        F('Landing · atouts', ['grille-3'], 'margin-top: 56px;', enfants=[
            F('Landing · atout %d' % n, ['carte-verre'], enfants=[
                I('Landing · atout %d · chiffre' % n, 'chiffre-%d.webp' % n, cls=['picto-verre'], style='height: 56px; align-self: flex-start;', taille='medium'),
                H('Landing · atout %d · titre' % n, titre, 'h3', ['titre-xs']),
                P('Landing · atout %d · texte' % n, texte, ['texte']),
            ]) for n, (titre, texte) in enumerate([
                ("Une équipe vidéo à l'année.", 'Notre agence vidéo motion design et tournage réunit directeur artistique, chef de projet, motion designers et cadreurs : une seule équipe, qui connaît votre charte.'),
                ('Notre IA Factory, pour aller vite.', 'Pistes de scénario, voix off, sous-titres, déclinaisons : notre IA Factory accélère, nos créas décident.'),
                ('Un prix fixe, en illimité.', 'Plus vous faites de vidéos, moins chacune vous coûte. Pas de devis à chaque projet.'),
            ], 1)
        ]),
        F('Landing · appel', ['carte-verre', 'carte-appel'], 'margin-top: 28px;', enfants=[
            P('Landing · appel · texte', 'Et avec vos contenus/projets, <em>ça donnerait quoi&nbsp;?</em>', ['titre-xs']),
            B('Landing · appel · bouton', 'Réserver un échange', '#landing-rdv', ['bouton-principal', 'bouton-petit']),
        ]),
    ]),
])

def visages_equipe(prefixe, membres, plus):
    return F(prefixe + ' · visages', ['visages-equipe'], enfants=[
        I(prefixe + ' · ' + nom, 'equipe-' + cle + '.jpg', nom + ', ' + poste, None, taille='thumbnail') for cle, nom, poste in membres
    ] + [P(prefixe + ' · autres', plus, ['plus-visage'])])


def zone_realisations(nom, metier):
    """Landing, « Pour qui » : réalisations à côté du texte (widget Liste : réalisations choisies, sinon les dernières du métier).
    La première en grand, les suivantes en petites vignettes dessous."""
    return D(nom + ' · réalisations', ['zone-realisations'], enfants=[
        W(nom + ' · liste', 'rolling-liste', contenu='realisations', nombre='3', classe='realisations-chapitre', carte_theme='exemple',
          metier=metier, extraits='0', une_auto=''),
    ])


landing_pour_qui = F('Landing · pour qui', ['section', 'halos-cotes'], tag='section', enfants=[
    F('Landing · pour qui · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Landing · pour qui', '00:02', 'Pour qui', [('Ce que la vidéo <em>va vous apporter.</em>', 'h2', ['titre-md'])]),
        chapitre('Landing · Marketing', [], photo_gauche=False, photo=[zone_realisations('Landing · Marketing', 'marketing-communication')],
                 texte=colonne_chapitre('Landing · Marketing', *TEXTES_MARKETING, lien='#landing-rdv')),
        chapitre('Landing · Interne', ['chapitre-peche'], style='margin-top: 28px;', photo=[zone_realisations('Landing · Interne', 'com-interne-rh-formation')],
                 texte=colonne_chapitre('Landing · Interne', *TEXTES_INTERNE_LANDING, lien='#landing-rdv')),
    ]),
])

landing_equipe = F('Landing · équipe', ['section', 'section-suite'], tag='section', enfants=[
    F('Landing · équipe · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Landing · équipe', '00:03', 'Notre équipe', [('Notre IA va vite. <em>Nos créas décident.</em>', 'h2', ['titre-md'])]),
        F('Landing · équipe · cartes', ['duo-equipe'], enfants=[
            F('Landing · équipe · IA', ['carte-verre', 'carte-equipe-ia'], enfants=[
                visages_equipe('Landing · équipe · IA', [('ronan', 'Ronan', 'Directeur Technique'), ('marion-l', 'Marion', 'Développeuse Full-Stack'), ('ines', 'Inès', 'DevOps'), ('hakim', 'Hakim', 'Développeur Back-End')], '+3'),
                P('Landing · équipe · IA · sur-titre', 'Nos experts IA', ['label']),
                H('Landing · équipe · IA · titre', 'Notre IA Factory accélère.', 'h3', ['titre-xs']),
                liste_coches('Landing · équipe · IA · liste', ['Pistes de scénario et storyboards', 'Voix off, sous-titres, traductions', 'Déclinaisons de formats']),
            ]),
            F('Landing · équipe · créas', ['carte-verre'], enfants=[
                visages_equipe('Landing · équipe · créas', [('thomas', 'Thomas', 'Directeur Artistique'), ('sophie', 'Sophie', 'Cheffe de Projet'), ('victor', 'Victor', 'Motion Designer'), ('vincent', 'Vincent', 'Cadreur')], '+5'),
                P('Landing · équipe · créas · sur-titre', 'Notre réseau de créas', ['label', 'label-orange']),
                H('Landing · équipe · créas · titre', 'Nos créas perfectionnent.', 'h3', ['titre-xs']),
                liste_coches('Landing · équipe · créas · liste', ['Un directeur artistique dédié', 'Motion designers, monteurs, cadreurs', 'Chaque vidéo validée à votre charte']),
            ]),
        ]),
        P('Landing · équipe · note', "l'IA pour la vitesse, l'humain pour l'authenticité", ['note-equipe']),
    ]),
])

def tableau_depliable():
    """Landing : le tableau complet des formules (copie de la page Offres), replié derrière un bouton « + »."""
    import copy
    tableau = copy.deepcopy(trouver(offres_tableau, 'Offres · tableau'))

    def liens(e):
        if e.cfg.get('link', {}).get('destination') == '/contact/':
            e.cfg['link'] = {'destination': '#landing-rdv'}
        for enfant in e.enfants:
            liens(enfant)
    liens(tableau)
    return F('Landing · formules · détail', ['tableau-depliable'], enfants=[
        B('Landing · formules · comparer', 'Comparer les formules en détail', '#rl-comparer', ['bouton-verre', 'bouton-deplier']),
        tableau,
    ])


landing_formules = F('Landing · formules', ['section', 'section-suite'], tag='section', ancre='landing-offres', enfants=[
    F('Landing · formules · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Landing · formules', '00:04', 'Nos formules', [('Un prix fixe, <em>en illimité.</em>', 'h2', ['titre-md'])]),
        F('Landing · formules · cartes', ['grille-2'], 'align-items: stretch;', enfants=[
            formule('Création illimitée', [], '1&nbsp;250&nbsp;€<span> / mois</span>', [], 'Soit 15&nbsp;000&nbsp;€ / an', 'Tous vos contenus et vos projets, en vidéo', [],
                    ['Vos écrits, vos vidéos et vos nouveaux projets', 'Motion design 2D et 3D, montage, voix off', 'Sous-titres, langues et tous les formats', 'Un directeur artistique et un chef de projet dédiés']),
            formule('Création + Tournage', ['section-sombre', 'carte-prix-sombre'], '2&nbsp;080&nbsp;€<span> / mois</span>', ['prix-degrade'], 'Soit 25&nbsp;000&nbsp;€ / an', 'Tout Création, plus le tournage et le motion fait main', ['resume-offre-sombre'],
                    ['Captation offerte, partout en France', 'Interviews, témoignages et événements', 'Avatars et vidéos produit', 'Motion 100&nbsp;% fait main, sans IA'], badge='Le plus complet'),
        ]),
        tableau_depliable(),
        F('Landing · formules · boutons', ['rangee'], 'justify-content: center; margin-top: 36px;', enfants=[
            B('Landing · formules · réserver', 'Réserver un échange', '#landing-rdv', ['bouton-principal']),
        ]),
    ]),
])

landing_preuve = F('Landing · preuve sociale', ['section', 'section-chaude'], tag='section', enfants=[
    F('Landing · preuve · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Landing · preuve', '00:07', 'Ils nous font confiance', [('Née chez <em>Pitchy.</em>', 'h2', ['titre-md'])]),
        F('Landing · chiffres', ['plaque-libre', 'plaque-large'], 'margin-bottom: 28px;', enfants=[
            chiffre('Landing · ans', ['1', '3'], '13', 'ans de vidéo pour les entreprises'),
            chiffre('Landing · entreprises', ['plus', '5', '0', '0'], '+500', 'grandes entreprises équipées'),
            chiffre('Landing · studio', ['1'], '1', 'studio motion &amp; tournage intégré'),
            chiffre('Landing · plateforme', ['1'], '1', 'plateforme de production propriétaire'),
        ]),
        W('Landing · témoignages', 'rolling-liste', contenu='temoignages', nombre='3', classe='grille-3 temoins-courts', une_auto='', avec_citation='yes'),
    ]),
])

landing_action = F('Landing · action', ['section', 'section-suite'], tag='section', ancre='landing-rdv', enfants=[
    F('Landing · action · contenu', ['conteneur'], COLONNE, enfants=[
        F('Landing · action · bloc', ['carte-verre', 'grand-bloc', 'landing-action'], enfants=[
            F('Landing · action · textes', None, COLONNE + ' padding: 0;', enfants=[
                F('Landing · action · repère', ['sur-titre'], enfants=[P('Landing · action · timecode', '00:06', ['timecode']), P('Landing · action · sur-titre', 'Votre échange')]),
                H('Landing · action · titre', 'Réservez 30 minutes. <em>Repartez avec 3 vidéos à produire.</em>', 'h2', ['titre-sm'], 'margin-top: 18px;'),
                P('Landing · action · texte', 'Choisissez votre créneau : nous regardons ensemble vos contenus et vos projets, puis nous vous proposons vos 3 premières vidéos.', ['texte'], 'margin-top: 10px;'),
            ]),
            F('Landing · calendrier', ['carte-verre', 'zone-calendrier', 'zone-calendrier-court'], enfants=[
                P('Landing · timecode du formulaire', '00:30:00', ['timecode', 'timecode-rec', 'timecode-coin']),
                W('Landing · calendrier HubSpot', 'html', html='Collez ici le code du calendrier HubSpot (cet élément est un bloc HTML).'),
            ]),
        ]),
    ]),
])

QUESTIONS_LANDING = [
    ('«&nbsp;Illimité&nbsp;», vraiment&nbsp;?', "Oui : nous ne comptons pas les vidéos. Nous traitons un projet à fond à la fois, puis nous enchaînons sur le suivant. C'est ce qui rend l'illimité possible, avec une qualité garantie sur chaque vidéo."),
    ("Faut-il s'engager pour un an&nbsp;?", 'Tout à fait, nos offres sont annuelles.'),
    ('En combien de temps recevons-nous une vidéo&nbsp;?', "Cela dépend du projet en question, d'une interview d'expert à une formation e-learning tout en motion design 2D il peut se passer 1 à 5/6 semaines tout compris&nbsp;: direction artistique, tournage, montage, motion design, livraison des projets, allers et retours, etc."),
    ('Et si le résultat ne nous plaît pas&nbsp;?', "Grâce à nos directeurs artistiques, nous évitons un maximum d'allers et retours, pour que vos projets se passent de la manière la plus fluide."),
    ('À qui appartiennent les vidéos&nbsp;?', 'Les vidéos sont les vôtres.'),
    ('Où se passent les tournages&nbsp;?', 'Dans notre studio de tournage à Paris, ou chez vous. Agence audiovisuelle à Paris, nous nous déplaçons partout en France pour filmer vos collaborateurs, vos événements et vos produits.'),
    ('Que devons-nous fournir&nbsp;?', "Vos contenus, vos idées de projets et votre charte graphique. Nous nous occupons de tout le reste, de la stratégie vidéo annuelle jusqu'à la livraison."),
]

landing_objections = F('Landing · objections', ['section'], tag='section', enfants=[
    F('Landing · objections · contenu', ['conteneur', 'conteneur-etroit'], COLONNE, enfants=[
        entete('Landing · objections', '00:08', 'Vos questions', [('Avant de dire <em>«&nbsp;trop beau pour être vrai&nbsp;»</em>', 'h2', ['titre-md'])]),
        F('Landing · questions', ['liste-questions'], enfants=[
            F('Landing · question %d' % n, ['carte-verre', 'carte-question'], enfants=[
                H('Landing · question %d · titre' % n, q, 'h3', ['titre-question']),
                P('Landing · question %d · réponse' % n, r, ['texte']),
            ]) for n, (q, r) in enumerate(QUESTIONS_LANDING, 1)
        ]),
        badges('Landing', 'margin-top: 40px;', clair=True),
    ]),
])

landing_final = F('Landing · appel final', ['section', 'section-sombre', 'section-finale', 'halo-centre', 'decors-final'], tag='section', enfants=[
    I('Landing · final · verre cannelé', 'final-verre-cannele.webp', cls=['decor-flottant'], taille='medium_large'),
    F('Landing · final · contenu', ['conteneur'], COLONNE + ' align-items: center; z-index: 1;', enfants=[
        H('Landing · final · titre', 'Vos vidéos&nbsp;? Nous nous en occupons.<br><em>Sans limite.</em>', 'h2', ['titre-lg', 'titre-souligne']),
        P('Landing · final · texte', '30 minutes pour passer en revue vos contenus et vos projets. Vous repartez avec votre stratégie vidéo et vos 3&nbsp;premières vidéos à produire.', ['texte-intro'], 'margin-top: 34px; max-width: 600px;'),
        F('Landing · final · bouton', None, 'display: flex; justify-content: center; margin-top: 38px; padding: 0;', enfants=[
            B('Landing · final · réserver', 'Réserver un échange', '#landing-rdv', ['bouton-soleil']),
        ]),
        badges('Landing · final', 'justify-content: center; margin-top: 34px;'),
    ]),
])


def typo(t):
    """Espaces insécables de la typographie française avant ? ! : ;"""
    import re as _re
    return _re.sub(r' ([?!:;])', r'&nbsp;\1', t)


FAQ_PAGES = {
    'rea': ('Vos questions <em>sur nos réalisations.</em>', [
        ('Quels types de vidéos réalisez-vous&nbsp;?', 'Motion design, tournages, interviews, démos produit, avatars IA et voix off, formats courts pour les réseaux. Toutes nos réalisations vidéo indiquent leur contenu de départ et le format livré.'),
        ('Pouvez-vous partir de nos contenus existants pour vos réalisations&nbsp;?', "Oui, c'est notre point de départ le plus fréquent&nbsp;: articles, modules de formation, présentations, notes internes. Nous en tirons des vidéos courtes, prêtes à diffuser."),
        ('Combien de temps faut-il pour produire une vidéo&nbsp;?', "Le temps moyen dépend de l'ampleur du projet en question, pour 1 vidéo interview avec des inserts motion cela peut prendre 1 semaine, et 1 module de formation full motion peut prendre quelques semaines. Notre expérience de +13 ans avec <a href=\"https://www.pitchy.fr\" target=\"_blank\">Pitchy Solutions</a> nous permet aujourd'hui d'être très efficaces."),
        ('Vos réalisations vidéo respectent-elles notre charte graphique&nbsp;?', "Bien sûr&nbsp;! Votre directeur artistique s'appuie sur votre charte (couleurs, typographies, logo) pour chaque vidéo."),
        ('Pouvons-nous voir des vidéos de notre secteur&nbsp;?', "Tout à fait, filtrez les réalisations par métier ou par format, ou demandez-nous des exemples pendant l'<a href=\"/contact/\">échange</a>."),
    ]),
    'tem': ('Vos questions <em>sur nos témoignages clients.</em>', [
        ('Qui sont vos clients ?', "Des équipes communication interne, RH, formation et marketing de grandes entreprises et d'ETI. Beaucoup nous connaissent depuis Pitchy."),
        ('Travaillez-vous avec des entreprises de toutes tailles&nbsp;?', 'Nous travaillons principalement avec des ETI et grands groupes.'),
        ("Comment commence une collaboration&nbsp;?", "Par un <a href=\"/contact/\">échange de 30 minutes</a>. Nous définissons ensemble votre stratégie vidéo de l'année et vos 3 premières vidéos."),
    ]),
    'blog': ('Vos questions <em>sur le blog et nos conseils vidéo.</em>', [
        ('Par où commencer quand vous débutez en vidéo&nbsp;?', 'Choisissez un seul message et un seul public, écrivez un brief d’une page, puis partez d’un contenu que vous avez déjà. Nos 6 règles résument l’essentiel&nbsp;: chaque article du blog en détaille une.'),
        ("À qui s'adressent vos articles ?", "Aux équipes communication interne, RH, formation et marketing qui veulent faire plus de vidéos, sans y passer leurs journées."),
        ('Pouvons-nous reprendre vos conseils vidéo dans nos équipes&nbsp;?', "C'est fait pour&nbsp;! Citez simplement la source."),
        ('À quel rythme publiez-vous&nbsp;?', 'Nous publions environ chaque semaine.'),
        ('Pouvons-nous vous proposer un sujet&nbsp;?', 'Oui&nbsp;: écrivez-nous depuis la page <a href="/contact/">Contact</a> ou écrivez-nous à cet e-mail&nbsp;: <a href="mailto:contact@agence-rolling.fr">contact@agence-rolling.fr</a>.'),
    ]),
    'guides': ('Vos questions <em>sur nos guides vidéo et REX.</em>', [
        ('Les guides vidéo et les REX sont-ils gratuits&nbsp;?', 'Tout à fait&nbsp;! Laissez simplement votre adresse e-mail pour recevoir le guide.'),
        ('Pouvons-nous partager un guide avec nos équipes ?', 'Oui, partagez-le librement en interne.'),
        ('Publiez-vous souvent de nouveaux guides&nbsp;?', 'Environ tous les mois ou deux mois.'),
        ('Qu’est-ce qu’un REX&nbsp;?', 'Un retour d’expérience&nbsp;: un client raconte son projet vidéo avec nous, du besoin de départ aux résultats. Vous y trouvez la méthode, les vidéos produites et ce que ça a changé pour ses équipes.'),
    ]),
    'webinars': ('Vos questions <em>sur nos webinars.</em>', [
        ('Les webinars sont-ils gratuits ?', "Oui, il suffit de s'inscrire."),
        ('Combien de temps durent-ils&nbsp;?', '30 minutes en général, questions comprises.'),
        ('Et si nous ne sommes pas disponibles le jour J&nbsp;?', 'Inscrivez-vous quand même&nbsp;: le replay est publié sur la page Replays après le direct et est envoyé directement aux inscrits.'),
        ('Faut-il installer un logiciel&nbsp;?', 'Non, le webinar se suit depuis votre navigateur via <a href="https://livestorm.co/fr" target="_blank">Livestorm</a>.'),
    ]),
    'replays': ('Vos questions <em>sur nos replays.</em>', [
        ('Les replays sont-ils gratuits ?', 'Oui.'),
        ('Combien de temps restent-ils en ligne&nbsp;?', 'Pas de date de fin&nbsp;!'),
        ('Pouvons-nous poser une question sur un replay&nbsp;?', 'Oui&nbsp;: <a href="/contact/">réservez un échange</a>, nous y répondons avec plaisir.'),
        ('Comment être prévenus des prochains webinars&nbsp;?', 'Soyez abonnés à notre newsletter La lettre Rolling ou rendez-vous sur notre page <a href="/webinars/">Webinars</a>.'),
    ]),
    'agence': ('Vos questions <em>sur Rolling.</em>', [
        ('Quel est le lien entre Rolling et Pitchy ?', 'Rolling est née chez Pitchy, avec les mêmes fondateurs. <a href="https://www.pitchy.fr/?utm_source=Pitchy&amp;utm_medium=site&amp;utm_campaign=backlink_rolling" target="_blank">Pitchy équipe les équipes</a> qui créent leurs vidéos elles-mêmes ; Rolling produit pour celles qui veulent déléguer.'),
        ('Où êtes-vous basés ?', 'À Paris. Nos équipes de tournage se déplacent dans toute la France.'),
        ('Qui travaillera sur nos vidéos ?', 'Une équipe dédiée : un directeur artistique et un chef de projet, avec nos motion designers, nos cadreurs et notre IA Factory.'),
        ("Comment utilisez-vous l'IA ?", 'Notre IA Factory accélère : pistes de scénario, voix off, sous-titres, traductions, déclinaisons. Nos créas gardent la direction artistique et la validation finale.'),
        ('Nos données sont-elles protégées ?', 'Vos données sont protégées, nous nous efforçons à sélectionner les meilleurs outils et prestataires, sécurisés et hébergés en Europe.'),
    ]),
}
NOMS_FAQ = {'rea': 'Réalisations', 'tem': 'Témoignages', 'blog': 'Blog', 'guides': 'Guides', 'webinars': 'Webinars', 'replays': 'Replays', 'agence': "L'agence"}
FAQ_BLOCS = {cle: bloc_faq(NOMS_FAQ[cle] + ' · FAQ', '00:05' if cle == 'agence' else None, 'Vos questions', titre, [(typo(q), typo(r)) for q, r in qs])
             for cle, (titre, qs) in FAQ_PAGES.items()}

# --------------------------------------------------------------------------------------------
# Page « Du contenu à la vidéo » (0.7.0) : comment un contenu devient une vidéo. Textes propres à cette page
# (aucune phrase reprise de l'accueil, de la landing ni de Contact).
# --------------------------------------------------------------------------------------------

def ligne_reassurance(prefixe, texte):
    return F(prefixe + ' · ' + texte, ['ligne-coche'], enfants=[
        I(prefixe + ' · ' + texte + ' · coche', 'coche-verre.png', cls=['coche'], taille='thumbnail'),
        P(prefixe + ' · ' + texte + ' · texte', '<strong>%s</strong>' % texte, ['texte-petit']),
    ])


contenu_haut = F('Contenu · haut', ['section', 'section-entete', 'entete-page', 'halos-haut'], tag='section', enfants=[
    F('Contenu · haut · contenu', ['conteneur'], COLONNE, enfants=[
        W('Contenu · fil d’Ariane', 'rolling-ariane'),
        F('Contenu · présentation', ['agence-hero'], enfants=[
            F('Contenu · textes', None, COLONNE, enfants=[
                F('Contenu · pastille', ['pastille'], enfants=[P('Contenu · pastille · texte', 'Vos contenus en vidéo')]),
                H('Contenu · titre', 'Content repurposing&nbsp;: transformez vos contenus écrits <em>en vidéos.</em>', 'h1', ['titre-lg'], 'margin-top: 22px;'),
                P('Contenu · introduction', "Vos articles, présentations et modules de formation sont déjà écrits, mais de moins en moins lus. En vidéo, les mêmes messages sont enfin vus, par vos clients comme par vos équipes. C'est le principe du <strong>content repurposing</strong>&nbsp;: partir de ce que vous avez déjà, sans repartir de zéro.", ['texte-intro'], 'margin-top: 22px; max-width: 600px;'),
                F('Contenu · boutons', ['rangee'], 'margin-top: 34px;', enfants=[
                    B('Contenu · réserver', 'Réserver un échange', '/contact/', ['bouton-principal']),
                    B('Contenu · formules', 'Voir les formules', '/#offres', ['bouton-verre']),
                ]),
            ]),
            F('Contenu · visuel', ['carte-verre', 'agence-photo', 'flotte'], enfants=[
                D('Contenu · visuel · cadre', ['cadre-photo', 'cadre-video-muette'], 'aspect-ratio: 4 / 3;', enfants=[
                    I('Contenu · visuel · image', 'exemple-serie.webp', "Un rapport devenu une série de vidéos courtes", ['image-couvrante'], taille='large'),
                    video_muette('Contenu · visuel'),
                    P('Contenu · visuel · bandeau', 'Showreel', ['bandeau-video']),
                ]),
            ]),
        ]),
        F('Contenu · réassurance', ['carte-verre', 'bande-reassurance'], enfants=[
            ligne_reassurance('Contenu · réassurance', t) for t in
            ('Validé par un directeur artistique', 'Contenus confidentiels protégés', 'Données hébergées en Europe', "Inclus dans l'abonnement, sans devis")
        ]),
    ]),
])

TYPES_CONTENUS = [
    ('Un PowerPoint', '<strong>Une série de capsules</strong> de 60&nbsp;s, une idée par vidéo, ce en quoi le content repurposing consiste.'),
    ('Un article', '<strong>Une vidéo de 90&nbsp;s</strong> et 3 formats courts pour les réseaux.'),
    ('Une page produit', '<strong>Une démo vidéo</strong> de 60&nbsp;s, pour votre site et vos salons.'),
    ('Un rapport annuel', '<strong>Des épisodes</strong> : un chiffre clé, une histoire.'),
    ('Un webinar', '<strong>Les meilleurs extraits</strong>, sous-titrés, prêts à partager.'),
    ('Un module de formation', '<strong>Du microlearning</strong> vertical, à suivre sur téléphone.'),
]

contenu_types = F('Contenu · types', ['section', 'section-suite'], tag='section', enfants=[
    F('Contenu · types · contenu', ['conteneur'], COLONNE, enfants=[
        entete_simple('Contenu · types', '00:01', 'Ce que nous transformons', 'Tout ce que vous avez déjà écrit <em>peut devenir vidéo.</em>'),
        F('Contenu · types · grille', ['grille-types'], enfants=[
            F('Type %d' % n, ['carte-verre', 'carte-type'], enfants=[
                P('Type %d · au départ' % n, 'Au départ', ['label']),
                H('Type %d · contenu' % n, t, 'h3', ['titre-xs']),
                P('Type %d · devient' % n, typo(v), ['texte-petit', 'vers-type']),
            ]) for n, (t, v) in enumerate(TYPES_CONTENUS, 1)
        ]),
    ]),
])


def sortie(n, titre, usage, forme=None):
    return F('Schéma · vidéo %d' % n, ['sortie-schema'], enfants=[
        P('Schéma · vidéo %d · texte' % n, '<strong>%s</strong><br>%s' % (titre, usage), ['texte-sortie'] + ([forme] if forme else [])),
    ])


contenu_schema = F('Contenu · schéma', ['section', 'section-sombre', 'halos-nuit'], tag='section', enfants=[
    F('Contenu · schéma · contenu', ['conteneur'], COLONNE, enfants=[
        entete('Contenu · schéma', '00:02', 'Un contenu, plusieurs vidéos', [("Partez d'un seul document. <em>Repartez avec une série.</em>", 'h2', ['titre-md'])],
               intro="Un document suffit&nbsp;: nous en tirons plusieurs vidéos, chacune pensée pour son canal. C'est le Content Repurposing. De quoi faire vivre vos réseaux, votre site et votre intranet toute l'année."),
        F('Contenu · schéma · éventail', ['schema-eventail'], enfants=[
            F('Schéma · vidéos à gauche', ['branches-schema', 'branches-gauche'], enfants=[
                sortie(1, 'Une vidéo de 90&nbsp;s', 'pour votre site et LinkedIn'),
                sortie(2, '3 formats courts 9:16', 'stories, Reels, Shorts', 'forme-verticale'),
                sortie(3, 'Un carré animé', 'pour vos newsletters', 'forme-carree'),
            ]),
            F('Schéma · document', ['source-schema'], enfants=[
                I('Schéma · document · picto', 'picto-guides.webp', cls=None, taille='medium'),
                P('Schéma · document · titre', '<strong>1 document</strong>', ['titre-xs']),
                P('Schéma · document · exemples', 'un PPT, un article, un rapport, un webinar', ['texte-petit']),
            ]),
            F('Schéma · vidéos à droite', ['branches-schema', 'branches-droite'], enfants=[
                sortie(4, 'Une version anglaise', 'sous-titres ou voix off'),
                sortie(5, 'Un microlearning', 'pour votre LMS', 'forme-verticale'),
                sortie(6, 'Un extrait pour vos salons', 'en boucle, sans le son'),
            ]),
        ]),
    ]),
])

ETAPES_CONTENU = [
    ('Vous partagez vos contenus', "Les fichiers tels qu'ils sont : PPT, PDF, liens d'articles, enregistrements. Ensemble, nous choisissons ce qui passe en vidéo en premier.", 'Vous · 5 minutes'),
    ('Nous trouvons les messages', 'Votre directeur artistique repère ce qui mérite une vidéo, et pour quel public.', 'Notre équipe'),
    ('Nous écrivons et produisons', 'Script, voix, motion, sous-titres : notre IA Factory accélère, nos créas décident.', 'Notre équipe'),
    ('Vous validez, nous déclinons', 'Un tour de retours groupés, puis toutes les versions utiles : 16:9, 9:16, 1:1, sous-titres, autres langues.', 'Vous · un tour de retours'),
]

contenu_methode = F('Contenu · méthode', ['section', 'section-suite'], tag='section', enfants=[
    F('Contenu · méthode · contenu', ['conteneur'], COLONNE, enfants=[
        entete_simple('Contenu · méthode', '00:03', 'La méthode de content repurposing', 'Du fichier à la vidéo, <em>en quatre temps.</em>'),
        F('Contenu · méthode · étapes', ['grille-4'], 'margin-top: 40px;', enfants=[
            F('Temps %d' % n, ['carte-verre', 'carte-temps'], enfants=[
                P('Temps %d · numéro' % n, '%02d' % n, ['numero-temps']),
                H('Temps %d · titre' % n, t, 'h3', ['titre-xs']),
                P('Temps %d · texte' % n, typo(x), ['texte-petit']),
                P('Temps %d · qui' % n, q, ['etiquette-qui']),
            ]) for n, (t, x, q) in enumerate(ETAPES_CONTENU, 1)
        ]),
    ]),
])

contenu_cas = F('Contenu · cas client', ['section', 'section-suite'], tag='section', enfants=[
    F('Contenu · cas · contenu', ['conteneur'], COLONNE, enfants=[
        entete_simple('Contenu · cas', '00:04', 'Un cas client'),
        F('Contenu · cas · carte', ['carte-verre', 'cas-client'], 'margin-top: 32px;', enfants=[
            D('Contenu · cas · document', ['cadre-photo'], 'aspect-ratio: 4 / 3;', enfants=[
                I('Contenu · cas · document · image', 'exemple-serie.webp', "Le document d'origine", ['image-couvrante'], taille='large'),
                P('Contenu · cas · document · bandeau', 'Au départ&nbsp;: étude', ['bandeau-video']),
            ]),
            F('Contenu · cas · textes', None, COLONNE, enfants=[
                P('Contenu · cas · étiquette', 'Un exemple réel, de A à Z', ['label', 'label-violet']),
                H('Contenu · cas · titre', 'Pitchy&nbsp;: un PPT de 40 pages, devenu <em>6 vidéos.</em>', 'h2', ['titre-sm'], 'margin-top: 8px;'),
                F('Contenu · cas · vidéos', ['apercu-cas'], enfants=[
                    D('Contenu · cas · vidéo %d' % n, ['cadre-photo', 'cadre-video-muette'], 'aspect-ratio: 16 / 9;', enfants=[
                        I('Contenu · cas · vidéo %d · image' % n, img, '', ['image-couvrante'], taille='medium_large'),
                        video_muette('Contenu · cas · vidéo %d' % n),
                    ]) for n, img in enumerate(('exemple-motion.webp', 'exemple-linkedin.webp', 'exemple-interview.webp'), 1)
                ]),
                F('Contenu · cas · chiffres', ['chiffres-cas'], enfants=[
                    P('Contenu · cas · chiffre %d' % n, '<strong>%s</strong>%s' % (v, l), ['chiffre-cas'])
                    for n, (v, l) in enumerate((('6 ', 'vidéos livrées'), ('80%', 'taux de visionnage'), ('1 jour ', 'du document à la 1re vidéo')), 1)
                ]),
            ]),
        ]),
    ]),
])

contenu_exemples = F('Contenu · exemples', ['section', 'section-suite'], tag='section', enfants=[
    F('Contenu · exemples · contenu', ['conteneur'], COLONNE, enfants=[
        entete_simple('Contenu · exemples', '00:05', 'Avant → Après', "D'autres contenus, <em>déjà en vidéo.</em>"),
        F('Contenu · exemples · grille', ['grille-3'], 'margin-top: 40px;', enfants=[exemple(n, *e, prefixe='Contenu · exemple', video=True) for n, e in enumerate(EXEMPLES_CONTENU, 1)]),
        F('Contenu · exemples · bouton', ['rangee'], 'justify-content: center; margin-top: 36px;', enfants=[
            B('Contenu · exemples · toutes', 'Toutes nos réalisations', '/realisations/', ['bouton-verre']),
        ]),
        F('Contenu · prix', ['carte-verre', 'encart-prix'], 'margin-top: 64px;', enfants=[
            F('Contenu · prix · textes', None, COLONNE + ' padding: 0; max-width: 640px;', enfants=[
                H('Contenu · prix · titre', 'Combien ça coûte&nbsp;?', 'h3', ['titre-xs']),
                P('Contenu · prix · texte', "Rien de plus. Transformer vos contenus (content repurposing) en vidéos est le cœur de l'abonnement : à prix fixe, en illimité, sans devis à chaque projet. Et vos nouveaux projets suivent le même chemin.", ['texte'], 'margin-top: 6px;'),
            ]),
            B('Contenu · prix · bouton', 'Voir les formules', '/#offres', ['bouton-verre']),
        ]),
    ]),
])

QUESTIONS_CONTENU = [
    ('Qu’est-ce que le content repurposing ?', "C'est réutiliser un contenu existant sous d'autres formes. Ici, nous transformons vos documents en vidéos courtes, adaptées à chaque canal, sans repartir de zéro."),
    ('Faut-il réécrire nos textes avant de vous les envoyer ?', "Non. Envoyez le contenu tel qu'il est : nous repérons les messages et écrivons les scripts."),
    ('Combien de vidéos peut-on tirer d’un seul contenu ?', 'Souvent plusieurs : une par message clé, déclinée dans les formats de vos canaux. Par exemple, vos formations au format PPT de 50 pages, transformés en plusieurs chapitres de vidéos e-learning de 60 secondes.'),
    ('Gardez-vous notre charte et notre ton ?', 'Oui : chaque vidéo suit votre charte graphique et le ton de vos contenus. Votre directeur artistique y veille du script à la livraison.'),
    ('Peut-on partir d’un contenu en anglais ?', 'Tout à fait, aucun problème, nous gérons avec beaucoup de langues différentes (allemand, anglais, espagnol, etc.).'),
]
contenu_faq = bloc_faq('Contenu · FAQ', '00:07', 'Vos questions', 'Transformer un contenu, <em>en pratique.</em>', [(typo(q), typo(r)) for q, r in QUESTIONS_CONTENU])


def contenu_ressources():
    import copy
    bloc = copy.deepcopy(ressources)
    trouver(bloc, 'Ressources · timecode').cfg['paragraph'] = '00:06'
    return bloc


def agence_ressources():
    """L'agence : le bloc Ressources (00:06) avec l'introduction de la cliente."""
    import copy
    bloc = copy.deepcopy(ressources)
    trouver(bloc, 'Ressources · timecode').cfg['paragraph'] = '00:06'
    trouver(bloc, 'Ressources · introduction').cfg['paragraph'] = 'Conseils, guides à télécharger, webinars en direct&nbsp;: nos ressources gratuites made in Rolling pour lancer la vidéo dans vos équipes.'
    return bloc


contenu_final = F('Contenu · appel final', ['section', 'section-sombre', 'section-finale', 'halo-centre', 'decors-final'], tag='section', ancre='contact', enfants=[
    I('Contenu · final · verre cannelé', 'final-verre-cannele.webp', cls=['decor-flottant'], taille='medium_large'),
    F('Contenu · final · contenu', ['conteneur'], COLONNE + ' align-items: center; z-index: 1;', enfants=[
        H('Contenu · final · titre', 'Vos contenus existent déjà.<br><em>Faites-les voir.</em>', 'h2', ['titre-lg', 'titre-souligne']),
        P('Contenu · final · texte', "En 30 minutes, nous passons vos contenus en revue et choisissons avec vous les trois premiers à transformer. Envoyez-nous un fichier avant : nous arrivons avec des idées.", ['texte-intro'], 'margin-top: 34px; max-width: 600px;'),
        F('Contenu · final · bouton', None, 'display: flex; justify-content: center; margin-top: 38px; padding: 0;', enfants=[
            B('Contenu · final · réserver', 'Réserver un échange', '/contact/', ['bouton-soleil']),
        ]),
        badges('Contenu · final', 'justify-content: center; margin-top: 34px;'),
    ]),
])

# Contact : « Une autre demande ? » (option A) : à qui écrire pour tout ce qui n'est pas un nouveau projet.
DEMANDES_CONTACT = [
    ('Vous êtes motion designer, cadreur ou monteur&nbsp;?', 'Notre réseau de talents s’agrandit. Envoyez-nous votre bande démo et vos disponibilités.',
     'Envoyer ma candidature', 'mailto:rh-admin@agence-rolling.fr', 'rh-admin@agence-rolling.fr', False),
    ('Vous utilisez déjà Pitchy&nbsp;?', 'Pour une question sur la plateforme, votre compte ou votre abonnement, l’équipe Pitchy vous répond directement.',
     'Contacter Pitchy', 'https://www.pitchy.fr', 'pitchy.fr', True),
    ('Un projet en cours avec nous&nbsp;?', 'Votre chef de projet reste votre contact direct. Écrivez-lui, ou à l’équipe si vous ne savez pas à qui vous adresser.',
     'Écrire à l’équipe', 'mailto:contact@agence-rolling.fr', 'contact@agence-rolling.fr', False),
    ('Presse, partenariat, événement&nbsp;?', 'Une interview, une intervention, un projet commun&nbsp;: écrivez-nous, nous revenons vers vous rapidement.',
     'Nous écrire', 'mailto:contact@agence-rolling.fr', 'contact@agence-rolling.fr', False),
]


def carte_demande(n, titre, texte, lien_texte, lien, adresse, onglet):
    p = 'Contact · demande %d' % n
    return F(p, ['carte-verre', 'carte-situation'], enfants=[
        H(p + ' · titre', titre, 'h3', ['titre-xs']),
        P(p + ' · texte', texte, ['texte-petit']),
        F(p + ' · contact', ['pied-carte'], enfants=[
            B(p + ' · lien', lien_texte, lien, ['temoin-lien'], onglet=onglet),
            P(p + ' · adresse', adresse, ['info-doc']),
        ]),
    ])


contact_demandes = section_texte('Contact · demandes', '00:03', 'Autres demandes', 'Une autre demande&nbsp;? <em>Le bon contact, directement.</em>',
                                 'Le calendrier sert aux nouveaux projets. Pour tout le reste, voici à qui écrire.', [
    F('Contact · demandes · cartes', ['grille-4'], enfants=[carte_demande(n, *d) for n, d in enumerate(DEMANDES_CONTACT, 1)]),
])


PAGES = [
    ('Réalisations', [('p-rea-1-haut', 'Haut de page', rea_haut), ('p-rea-2-liste', 'Liste', rea_liste), ('p-rea-25-youtube', 'Bandeau YouTube', rea_youtube), ('p-rea-26-formats', '00:01 Les vidéos que nous produisons', rea_formats), ('p-rea-3-faq', 'FAQ', FAQ_BLOCS['rea'])]),
    ('Témoignages', [('p-tem-1-haut', 'Haut de page', tem_haut), ('p-tem-2-liste', 'Liste', tem_liste), ('p-tem-25-secteurs', '00:01 Des témoignages vidéo dans chaque secteur', tem_secteurs), ('p-tem-3-faq', 'FAQ', FAQ_BLOCS['tem'])]),
    ('Blog', [('p-blog-1-haut', 'Haut de page', blog_haut), ('p-blog-2-liste', 'Liste', blog_liste), ('p-blog-25-conseils', '00:01 Nos conseils vidéo, en 6 règles', blog_conseils), ('p-blog-3-faq', 'FAQ', FAQ_BLOCS['blog'])]),
    ('Guides', [('p-guides-1-haut', 'Haut de page', guides_haut), ('p-guides-2-liste', 'Liste', guides_liste), ('p-guides-22-situations', '00:01 Quel guide vidéo choisir en premier', guides_situations), ('p-guides-25-newsletter', 'Newsletter', section_newsletter('Guides · newsletter')), ('p-guides-3-faq', 'FAQ', FAQ_BLOCS['guides'])]),
    ('Webinars', [('p-webinars-1-haut', 'Haut de page', webinars_haut), ('p-webinars-2-liste', 'Liste', webinars_liste), ('p-webinars-22-deroule', '00:01 Le déroulé et les thèmes', webinars_deroule), ('p-webinars-25-newsletter', 'Newsletter', section_newsletter('Webinars · newsletter')), ('p-webinars-3-faq', 'FAQ', FAQ_BLOCS['webinars'])]),
    ('Replays', [('p-replays-1-haut', 'Haut de page', replays_haut), ('p-replays-2-liste', 'Liste', replays_liste), ('p-replays-25-newsletter', 'Newsletter', section_newsletter('Replays · newsletter')), ('p-replays-3-faq', 'FAQ', FAQ_BLOCS['replays'])]),
    ('Offres', [('p-offres-1-haut', 'Haut de page', offres_haut), ('p-offres-2-formules', '00:01 Les formules', offres_tableau),
                ('p-offres-3-tournage', '00:02 Création + Tournage', offres_ajout), ('p-offres-4-ensuite', '00:03 Et ensuite', offres_ensuite),
                ('p-offres-5-faq', "00:04 FAQ de l'abonnement", offres_faq)]),
    ("L'agence", [('p-agence-1-haut', 'Haut de page', agence_haut), ('p-agence-15-video', '00:00 La vidéo de présentation (chapitres facultatifs)', agence_video), ('p-agence-2-histoire', '00:01 Notre histoire', agence_histoire),
                  ('p-agence-3-convictions', '00:02 Nos convictions', agence_convictions), ('p-agence-4-equipe', "00:03 L'équipe", agence_equipe),
                  ('p-agence-5-lieu', '00:04 Où nous trouver', agence_lieu), ('p-agence-6-faq', '00:05 FAQ', FAQ_BLOCS['agence']),
                  ('p-agence-7-ressources', '00:06 Ressources', agence_ressources())]),
    ('Landing', [('p-landing-1-hero', 'Hero et logos', landing_hero), ('p-landing-2-constat', '00:01 Le constat', landing_douleur),
                 ('p-landing-2a-pour-qui', '00:02 Pour qui (avec vos réalisations)', landing_pour_qui),
                 ('p-landing-2b-equipe', '00:03 Notre équipe (experts IA et créas)', landing_equipe), ('p-landing-2c-formules', '00:04 Nos formules', landing_formules),
                 ('p-landing-3-pourquoi', '00:05 Pourquoi Rolling', landing_produit), ('p-landing-5-action', '00:06 Votre échange', landing_action),
                 ('p-landing-4-preuve', '00:07 Née chez Pitchy (preuve sociale)', landing_preuve), ('p-landing-6-objections', '00:08 Vos questions', landing_objections),
                 ('p-landing-7-final', 'Appel final', landing_final)]),
    ('Contact', [('p-contact-1-echange', "L'échange et le calendrier", contact_haut), ('p-contact-2-formules', 'Rappel des formules', contact_offres), ('p-contact-3-faq', "FAQ de l'échange", contact_faq),
                 ('p-contact-4-showreel', '00:01 Le showreel et les citations', contact_showreel), ('p-contact-5-realisations', '00:02 Chiffres et dernières réalisations', contact_realisations),
                 ('p-contact-6-demandes', '00:03 Une autre demande', contact_demandes)]),
    ('Du contenu à la vidéo', [('p-contenu-01-haut', 'Haut de page', contenu_haut), ('p-contenu-02-types', '00:01 Ce que nous transformons', contenu_types),
                               ('p-contenu-03-schema', '00:02 Un document, plusieurs vidéos', contenu_schema), ('p-contenu-04-methode', '00:03 La méthode', contenu_methode),
                               ('p-contenu-05-cas', '00:04 Un cas client', contenu_cas), ('p-contenu-06-exemples', '00:05 Avant → Après et prix', contenu_exemples),
                               ('p-contenu-08-ressources', '00:06 Ressources', contenu_ressources()), ('p-contenu-07-faq', '00:07 FAQ', contenu_faq)]),
]
# Appel final propre à la page content repurposing : gardé dans Mes modèles, hors de la Page complète (la cliente a mis l'appel final commun).
BLOCS_VARIANTES.append(('p-contenu-09-final', 'Rolling · Du contenu à la vidéo · Appel final', contenu_final))


page_texte = F('Page de texte', None, COLONNE + ' align-items: stretch; padding: 0; width: 100%;', tag='article', enfants=[
    F('Page de texte · haut', ['section', 'section-entete', 'entete-page', 'halos-haut'], tag='section', enfants=[
        F('Page de texte · contenu', ['conteneur', 'conteneur-etroit'], COLONNE, enfants=[
            W('Page de texte · fil d’Ariane', 'rolling-ariane'),
            H('Page de texte · titre', DYN('rolling-article', info='titre'), 'h1', ['titre-lg'], 'margin-top: 24px;'),
            P('Page de texte · mise à jour', DYN('rolling-article', info='modifie'), ['texte-petit'], 'margin-top: 14px;'),
        ]),
    ]),
    F('Page de texte · suite', ['section', 'section-suite'], tag='section', enfants=[
        F('Page de texte · colonne', ['conteneur', 'conteneur-etroit'], COLONNE, enfants=[
            W('Page de texte · texte', 'rolling-contenu'),
        ]),
    ]),
])


MODELES_SITE = [
    ('c1-carte-realisation', 'Rolling · Carte réalisation', carte_realisation, 'rolling_realisation'),
    ('c2-carte-temoignage', 'Rolling · Carte témoignage', carte_temoignage(), 'rolling_temoignage'),
    ('c3-carte-temoignage-une', 'Rolling · Carte témoignage à la une', carte_temoignage(True), 'rolling_temoignage'),
    ('c4-carte-article', 'Rolling · Carte article', carte_article, 'post'),
    ('c5-carte-guide', 'Rolling · Carte guide et REX', carte_guide, 'rolling_guide'),
    ('c6-carte-webinar', 'Rolling · Carte webinar', carte_webinar, 'rolling_webinar'),
    ('c7-carte-webinar-une', 'Rolling · Carte prochain webinar', carte_webinar_une, 'rolling_webinar'),
    ('c8-carte-replay', 'Rolling · Carte replay', carte_replay, 'rolling_webinar'),
    ('c9-carte-article-une', 'Rolling · Carte article à la une', carte_article_une, 'post'),
    ('c10-aucun-webinar', 'Rolling · Aucun webinar programmé', aucun_webinar, ''),
    ('c11-encart-article', 'Rolling · Encart au milieu des articles', encart_article, 'post'),
    ('c12-carte-bulle', 'Rolling · Bulle de citation (autour du showreel)', carte_bulle, 'rolling_temoignage'),
    ('c14-carte-exemple', 'Rolling · Carte réalisation façon Avant → Après (page Contact)', carte_exemple, 'rolling_realisation'),
    ('c15-carte-guide-ligne', 'Rolling · Carte guide et REX en ligne (documents choisis)', carte_guide_ligne, 'rolling_guide'),
    ('c16-carte-article-format', 'Rolling · Contenu d’un format : article, guide ou REX (page Réalisations)', carte_article_format, 'post'),
    ('c17-carte-replay-une', 'Rolling · Dernier replay en grand', carte_replay_une, 'rolling_webinar'),
    ('c13-bandeau-newsletter', 'Rolling · Encart newsletter (glissé dans la liste du blog)', encart_newsletter, ''),
    ('f1-fiche-realisation', 'Rolling · Fiche réalisation', fiche_realisation, 'rolling_realisation'),
    ('f2-fiche-temoignage', 'Rolling · Fiche témoignage', fiche_temoignage, 'rolling_temoignage'),
    ('f3-fiche-article', 'Rolling · Article de blog', fiche_article, 'post'),
    ('f4-page-404', 'Rolling · Page 404', page_404, ''),
    ('f5-page-texte', 'Rolling · Page de texte (mentions légales, CGV, confidentialité)', page_texte, 'page'),
]

if __name__ == '__main__':
    dossier = os.path.join(ICI, 'source', 'blocs')
    os.makedirs(dossier, exist_ok=True)
    cles = []
    for cle, titre, racine in BLOCS:
        composition, brut = composer(racine)
        donnees = {'cle': cle, 'titre': titre, 'type': 'e-flexbox', 'composition': composition, 'brut': brut}
        cles.append(cle)
        with open(os.path.join(dossier, cle + '.json'), 'w', encoding='utf8') as f:
            json.dump(donnees, f, ensure_ascii=False, indent=1)
        print(cle, len(donnees['composition']['xml_structure']), 'caractères de XML')
    for cle, titre, racine in BLOCS_VARIANTES:
        composition, brut = composer(racine)
        with open(os.path.join(dossier, cle + '.json'), 'w', encoding='utf8') as f:
            json.dump({'cle': cle, 'titre': titre, 'type': 'e-flexbox', 'composition': composition, 'brut': brut}, f, ensure_ascii=False, indent=1)
        print(cle, len(composition['xml_structure']), 'caractères de XML')
    for cle, titre, racine, apercu in MODELES_SITE:
        composition, brut = composer(racine)
        donnees = {'cle': cle, 'titre': titre, 'type': 'e-flexbox', 'apercu': apercu, 'composition': composition, 'brut': brut}
        with open(os.path.join(dossier, cle + '.json'), 'w', encoding='utf8') as f:
            json.dump(donnees, f, ensure_ascii=False, indent=1)
        print(cle, len(donnees['composition']['xml_structure']), 'caractères de XML')
    for page, sections in PAGES:
        cles_page = []
        for cle, titre, racine in sections:
            composition, brut = composer(racine)
            with open(os.path.join(dossier, cle + '.json'), 'w', encoding='utf8') as f:
                json.dump({'cle': cle, 'titre': 'Rolling · %s · %s' % (page, titre), 'type': 'e-flexbox', 'composition': composition, 'brut': brut}, f, ensure_ascii=False, indent=1)
            cles_page.append(cle)
            print(cle, len(composition['xml_structure']), 'caractères de XML')
        cle_pc = 'pc-' + cles_page[0].split('-')[1]
        with open(os.path.join(dossier, cle_pc + '.json'), 'w', encoding='utf8') as f:
            json.dump({'cle': cle_pc, 'titre': 'Rolling · Page complète (%s)' % page, 'type': 'page', 'assemble': cles_page + ([] if page == 'Landing' else ['13-final'])}, f, ensure_ascii=False, indent=1)
        print(cle_pc, ':', len(cles_page) + 1, 'blocs')
    # « Page complète » : tous les blocs de l'accueil à la suite, dans un modèle de type page.
    with open(os.path.join(dossier, '99-page-complete.json'), 'w', encoding='utf8') as f:
        json.dump({'cle': '99-page-complete', 'titre': 'Rolling · Page complète (accueil)', 'type': 'page', 'assemble': cles}, f, ensure_ascii=False, indent=1)
    print('99-page-complete :', len(cles), 'blocs')
    # Landing B (A/B test Google Ads) : l'accueil à l'identique, sur une page « Landing : logo seul » ; les liens vers
    # les offres de l'accueil restent sur la page.
    with open(os.path.join(dossier, '98-landing-accueil.json'), 'w', encoding='utf8') as f:
        json.dump({'cle': '98-landing-accueil', 'titre': "Rolling · Page complète (landing B : l'accueil)", 'type': 'page',
                   'assemble': ['01-hero-maquette' if c == '01-hero' else c for c in cles],
                   'remplacer': {'/#offres': '#offres'}}, f, ensure_ascii=False, indent=1)
    # Blocs retirés de ce script : leurs fichiers (sources et thème) sont supprimés, l'installateur les retire du site.
    produits = set(cles) | {m[0] for m in MODELES_SITE} | {m[0] for m in BLOCS_VARIANTES} | {'99-page-complete', '98-landing-accueil'}
    for page, sections in PAGES:
        produits |= {c for c, _, _ in sections} | {'pc-' + sections[0][0].split('-')[1]}
    for d in (dossier, os.path.join(ICI, '..', 'theme', 'rolling', 'data', 'blocs')):
        for nom in sorted(os.listdir(d)):
            if nom.endswith('.json') and nom[:-5] not in produits:
                os.remove(os.path.join(d, nom))
                print('Bloc retiré :', nom[:-5])
