<?php
/**
 * Contenu dynamique dans Elementor : balises « Rolling », widgets de liste, parties facultatives, fiches.
 *
 * Les fiches (réalisation, témoignage, article, 404) affichent un modèle de « Mes modèles », modifiable dans
 * Elementor : le thème n'a pas besoin du Theme Builder. Le modèle utilisé se choisit dans Apparence > Personnaliser.
 *
 * @package Rolling
 */

defined( 'ABSPATH' ) || exit;

/**
 * Contenu dynamique.
 */
class Rolling_Dynamique {

	/**
	 * Cartes d'une liste en cours d'affichage (widget Liste) : profondeur.
	 *
	 * @var int
	 */
	public static $carte_de_liste = 0;

	const GROUPE = 'rolling';

	/**
	 * Modèle de la fiche affichée (0 hors fiche).
	 *
	 * @var int
	 */
	private static $fiche = 0;

	/**
	 * Fiches : type de contenu => clé du modèle installé par le thème.
	 *
	 * @var array<string, string>
	 */
	const FICHES = array(
		'rolling_realisation' => 'f1-fiche-realisation',
		'rolling_temoignage'  => 'f2-fiche-temoignage',
		'post'                => 'f3-fiche-article',
		'404'                 => 'f4-page-404',
		'texte'               => 'f5-page-texte',
		'encart'              => 'c11-encart-article',
		'newsletter'          => 'c13-bandeau-newsletter',
	);

	/**
	 * Modèle de page « Page de texte » (mentions légales, CGV, confidentialité) : texte écrit dans l'éditeur WordPress,
	 * mis en page par le modèle Elementor « Rolling · Page de texte ».
	 */
	const MODELE_TEXTE = 'modeles/texte.php';

	/**
	 * Branche les crochets.
	 */
	public static function init() {
		add_action( 'elementor/dynamic_tags/register', array( __CLASS__, 'balises' ) );
		add_action( 'elementor/widgets/register', array( __CLASS__, 'widgets' ) );
		add_action( 'elementor/elements/categories_registered', array( __CLASS__, 'categorie' ) );
		add_filter( 'template_include', array( __CLASS__, 'gabarit_fiche' ), 20 );
		add_action( 'elementor/frontend/after_enqueue_styles', array( __CLASS__, 'styles_des_modeles' ) );
		add_filter( 'elementor/global_classes/extract_class_ids_from_post', array( __CLASS__, 'classes_des_widgets' ), 10, 2 );
		add_filter( 'elementor/document/related_posts', array( __CLASS__, 'documents_lies' ), 10, 2 );
		add_action( 'customize_register', array( __CLASS__, 'personnaliser' ) );
		foreach ( array( 'e-flexbox', 'e-div-block', 'widget' ) as $type ) {
			add_filter( 'elementor/frontend/' . $type . '/should_render', array( __CLASS__, 'partie_facultative' ), 10, 2 );
		}
		add_action( 'elementor/frontend/before_render', array( __CLASS__, 'contexte_debut' ) );
		add_action( 'elementor/preview/enqueue_styles', array( __CLASS__, 'apercu_contextes' ), 20 );
		add_action( 'elementor/preview/enqueue_styles', array( __CLASS__, 'styles_apercu' ), 5 );
		add_action( 'wp_footer', array( __CLASS__, 'renfort_apercu' ), 99 );
		add_action( 'elementor/frontend/after_render', array( __CLASS__, 'contexte_fin' ) );
	}

	/**
	 * Pile des contextes en cours (id du contenu, 0 si la rubrique est vide).
	 *
	 * @var int[]
	 */
	private static $contextes = array();

	/**
	 * Contextes reconnus : classe repère « contexte-… » posée sur un conteneur. Le temps de ce conteneur, les balises
	 * et les repères « si-… » lisent ce contenu au lieu de la page (ex. le bloc Ressources de l'accueil).
	 */
	const CONTEXTES = array( 'une', 'dernier-article', 'dernier-guide', 'prochain-webinar', 'dernier-replay', 'rex', 'webinar-ou-guide', 'replay-ou-realisation', 'document-suivant' );

	/**
	 * Guides et REX déjà montrés sur la page, par contenu (milieu de l'article) : la fin de l'article en montre un autre.
	 *
	 * @var array<int, int[]>
	 */
	private static $montres = array();

	/**
	 * Nom du contexte porté par un élément (classe « contexte-… »), sinon chaîne vide.
	 *
	 * @param \Elementor\Element_Base $element Élément.
	 * @return string
	 */
	private static function contexte_de( $element ) {
		static $libelles = null;

		if ( null === $libelles ) {
			$libelles = array();
			$depot    = '\\Elementor\\Modules\\GlobalClasses\\Global_Classes_Repository';
			if ( class_exists( $depot ) ) {
				foreach ( $depot::make()->all()->get_items()->all() as $id => $classe ) {
					$label = (string) ( $classe['label'] ?? '' );
					if ( 0 === strpos( $label, 'contexte-' ) && in_array( substr( $label, 9 ), self::CONTEXTES, true ) ) {
						$libelles[ $id ] = substr( $label, 9 );
					}
				}
			}
		}
		if ( ! $libelles ) {
			return '';
		}

		$reglages = $element->get_settings();
		$classes  = $reglages['classes']['value'] ?? ( $reglages['classes'] ?? array() );
		foreach ( is_array( $classes ) ? $classes : array() as $classe ) {
			if ( isset( $libelles[ $classe ] ) ) {
				return $libelles[ $classe ];
			}
		}

		return '';
	}

	/**
	 * Entrée dans un conteneur « contexte-… » : empile le contenu choisi.
	 *
	 * @param \Elementor\Element_Base $element Élément.
	 */
	public static function contexte_debut( $element ) {
		$nom = self::contexte_de( $element );
		if ( '' !== $nom ) {
			$page = self::contenu_courant();
			$id   = self::contenu_du_contexte( $nom );
			if ( $id && in_array( $nom, array( 'webinar-ou-guide', 'document-suivant' ), true ) ) {
				self::$montres[ $page ][] = $id;
			}
			self::$contextes[] = $id;
		}
	}

	/**
	 * Sortie du conteneur : dépile.
	 *
	 * @param \Elementor\Element_Base $element Élément.
	 */
	public static function contexte_fin( $element ) {
		if ( '' !== self::contexte_de( $element ) ) {
			array_pop( self::$contextes );
		}
	}

	/**
	 * Aperçu de l'éditeur : l'éditeur affiche toutes les parties facultatives. Dans les conteneurs « contexte-… », seul
	 * l'état réel reste visible (contenu publié, ou « Bientôt » si la rubrique est vide), comme sur le site.
	 */
	public static function apercu_contextes() {
		$css = '';
		foreach ( self::CONTEXTES as $nom ) {
			$id = self::contenu_du_contexte( $nom );
			$c  = 'html.elementor-html .contexte-' . $nom;
			if ( $id ) {
				$type = str_replace( 'rolling_', '', 'post' === get_post_type( $id ) ? 'article' : (string) get_post_type( $id ) );
				$css .= $c . ' .sans-contexte{display:none!important}';
				foreach ( array_diff( array( 'article', 'guide', 'webinar', 'realisation' ), array( $type ) ) as $autre ) {
					$css .= $c . ' .si-type--' . $autre . '{display:none!important}';
				}
			} else {
				$css .= $c . ' .si-contexte,' . $c . ' [class*="si-type--"]{display:none!important}'
					. $c . '.carte-rubrique{background:rgba(255,255,255,.45)!important;box-shadow:inset 0 0 0 1px rgba(15,15,18,.06)!important}'
					. $c . '.carte-rubrique::before{display:none!important}'
					. $c . '.carte-rubrique .picto-rubrique{opacity:.65}';
			}
		}
		// Nom du client facultatif (Avant → Après) : caché sur le site s'il est vide, rappel cliquable dans l'éditeur.
		$css .= 'html.elementor-html .elementor .client-exemple:empty{display:block!important;min-height:16px;outline:1px dashed rgba(91,59,234,.35);outline-offset:3px}'
			. 'html.elementor-html .elementor .client-exemple:empty::before{content:"Nom du client (facultatif)";opacity:.6;font-weight:600;letter-spacing:0;text-transform:none}'
			. 'html.elementor-html .elementor .pastille-client:empty{display:block!important;min-width:150px;min-height:22px;outline:1px dashed rgba(255,255,255,.8);outline-offset:2px}'
			. 'html.elementor-html .elementor .pastille-client:empty::before{content:"Nom du client (facultatif)";opacity:.85;letter-spacing:0;text-transform:none}'
			// Infos à côté d'une vidéo verticale ou carrée : masquées pour une vidéo 16:9, montrées sous le lecteur dans l'éditeur.
			. 'html.elementor-html .elementor .scene-video>.infos-video{display:flex;width:100%;outline:1px dashed rgba(91,59,234,.5);outline-offset:8px}'
			// Portraits de l'équipe : une ligne qui défile sur le site ; dans l'éditeur, une ligne qu'on fait défiler pour atteindre tout le monde.
			. 'html.elementor-html .elementor .grille-equipe,html.elementor-html .elementor .equipe-defilante{width:100%!important;overflow-x:auto;padding-bottom:14px}';
		wp_add_inline_style( 'rolling-editeur', $css );
	}

	/**
	 * Un conteneur « contexte-… » est-il en cours d'affichage ?
	 *
	 * @return bool
	 */
	public static function en_contexte() {
		return (bool) self::$contextes;
	}

	/**
	 * Contenu d'un contexte : « une » = prochain webinar, sinon dernier guide, sinon dernier article.
	 *
	 * @param string $nom Contexte.
	 * @return int 0 si rien n'est publié.
	 */
	public static function contenu_du_contexte( $nom ) {
		$dernier = function ( $type ) {
			$ids = get_posts(
				array(
					'post_type'      => $type,
					'post_status'    => 'publish',
					'posts_per_page' => 1,
					'fields'         => 'ids',
					'no_found_rows'  => true,
				)
			);
			return $ids ? (int) $ids[0] : 0;
		};

		switch ( $nom ) {
			case 'dernier-article':
				return $dernier( 'post' );
			case 'dernier-guide':
				return $dernier( 'rolling_guide' );
			case 'prochain-webinar':
				$ids = Rolling_Webinars::liste( 'a_venir', 1 );
				return $ids ? (int) $ids[0] : 0;
			case 'dernier-replay':
				$ids = Rolling_Webinars::liste( 'replay', 1 );
				return $ids ? (int) $ids[0] : 0;
			case 'webinar-ou-guide':
				// Encart au milieu des articles : le prochain webinar, sinon le guide ou le REX de l'article (le plus
				// proche du sujet, sinon le tour de rôle : voir Rolling_Contenus::documents_article()).
				$id = self::contenu_du_contexte( 'prochain-webinar' );
				if ( $id ) {
					return $id;
				}
				$docs = Rolling_Contenus::documents_article( self::contenu_courant() );
				return $docs ? $docs[0] : 0;
			case 'document-suivant':
				// Fin d'article : le premier guide ou REX de l'article qui n'est pas déjà sur la page.
				$page = self::contenu_courant();
				foreach ( Rolling_Contenus::documents_article( $page ) as $doc ) {
					if ( ! in_array( $doc, self::$montres[ $page ] ?? array(), true ) ) {
						return $doc;
					}
				}
				return 0;
			case 'replay-ou-realisation':
				// Fin d'article : le dernier replay, sinon la dernière réalisation (tant qu'il n'y a pas de replay).
				$id = self::contenu_du_contexte( 'dernier-replay' );
				return $id ? $id : $dernier( 'rolling_realisation' );
			case 'rex':
				// Retour d'expérience du témoignage affiché (ou du témoignage lié à la réalisation affichée).
				return Rolling_Contenus::rex( self::contenu_courant() );
			case 'une':
				foreach ( array( 'prochain-webinar', 'dernier-guide', 'dernier-article' ) as $suivant ) {
					$id = self::contenu_du_contexte( $suivant );
					if ( $id ) {
						return $id;
					}
				}
		}

		return 0;
	}

	/**
	 * Enregistre les balises dynamiques du thème.
	 *
	 * @param \Elementor\Core\DynamicTags\Manager $gestionnaire Gestionnaire.
	 */
	public static function balises( $gestionnaire ) {
		require_once ROLLING_DIR . '/inc/elementor/balises/trait-rolling-balise-socle.php';
		foreach ( glob( ROLLING_DIR . '/inc/elementor/balises/class-*.php' ) as $fichier ) {
			require_once $fichier;
		}
		$gestionnaire->register_group( self::GROUPE, array( 'title' => 'Rolling' ) );
		foreach ( array( 'Rolling_Balise_Titre', 'Rolling_Balise_Champ', 'Rolling_Balise_Article', 'Rolling_Balise_Terme', 'Rolling_Balise_Webinar', 'Rolling_Balise_Image', 'Rolling_Balise_Lien', 'Rolling_Balise_Partage', 'Rolling_Balise_Reseau' ) as $classe ) {
			$gestionnaire->register( new $classe() );
		}
	}

	/**
	 * Enregistre les widgets du thème.
	 *
	 * @param \Elementor\Widgets_Manager $gestionnaire Gestionnaire.
	 */
	public static function widgets( $gestionnaire ) {
		require_once ROLLING_DIR . '/inc/elementor/widgets/class-rolling-widget.php';
		foreach ( glob( ROLLING_DIR . '/inc/elementor/widgets/class-rolling-widget-*.php' ) as $fichier ) {
			require_once $fichier;
		}
		foreach ( array( 'Rolling_Widget_Liste', 'Rolling_Widget_Chiffres', 'Rolling_Widget_Coches', 'Rolling_Widget_Generique', 'Rolling_Widget_Compte_A_Rebours', 'Rolling_Widget_Video', 'Rolling_Widget_Transcription', 'Rolling_Widget_Logos', 'Rolling_Widget_Ariane', 'Rolling_Widget_Contenu', 'Rolling_Widget_Sommaire', 'Rolling_Widget_Partage', 'Rolling_Widget_Resumer', 'Rolling_Widget_Intervenants', 'Rolling_Widget_Newsletter' ) as $classe ) {
			$gestionnaire->register( new $classe() );
		}
	}

	/**
	 * Catégorie « Rolling » du panneau des éléments.
	 *
	 * @param \Elementor\Elements_Manager $gestionnaire Gestionnaire.
	 */
	public static function categorie( $gestionnaire ) {
		$gestionnaire->add_category(
			self::GROUPE,
			array(
				'title' => 'Rolling',
				'icon'  => 'eicon-video-camera',
			)
		);
	}

	/**
	 * Contenu dont les balises lisent les champs.
	 *
	 * Dans l'éditeur, le contenu courant est le modèle lui-même : on prend alors le dernier contenu du type que
	 * le modèle présente, pour voir de vrais textes pendant la mise en forme.
	 *
	 * @return int
	 */
	public static function contenu_courant() {
		if ( self::$contextes ) {
			return (int) end( self::$contextes );
		}

		$id = (int) get_the_ID();

		if ( $id && 'elementor_library' === get_post_type( $id ) ) {
			$type    = (string) get_post_meta( $id, '_rolling_apercu', true );
			$requete = array(
				'post_type'      => $type,
				'posts_per_page' => 1,
				'fields'         => 'ids',
				'no_found_rows'  => true,
			);
			// Témoignage : celui « à la une » d'abord, souvent le plus complet.
			$apercu = 'rolling_temoignage' === $type ? get_posts(
				$requete + array(
					'meta_key'   => Rolling_Contenus::PREFIXE . 'a_la_une', // phpcs:ignore WordPress.DB.SlowDBQuery.slow_db_query_meta_key
					'meta_value' => '1', // phpcs:ignore WordPress.DB.SlowDBQuery.slow_db_query_meta_value
				)
			) : array();
			$apercu = $apercu ? $apercu : ( $type ? get_posts( $requete ) : array() );

			return $apercu ? (int) $apercu[0] : $id;
		}

		return $id;
	}

	/**
	 * Le contenu affiché est-il un aperçu dans l'éditeur ?
	 *
	 * @return bool
	 */
	public static function dans_editeur() {
		$plugin = class_exists( '\Elementor\Plugin' ) ? \Elementor\Plugin::$instance : null;

		return $plugin && ( $plugin->editor->is_edit_mode() || $plugin->preview->is_preview_mode() );
	}

	/**
	 * Masque une partie facultative (classe repère « si-champ ») quand le champ est vide.
	 *
	 * Ex. : un bloc qui porte la classe « si-citation » n'est pas affiché si le témoignage n'a pas de citation.
	 * Dans l'éditeur, tout reste visible pour pouvoir le mettre en forme.
	 *
	 * @param bool                    $afficher Afficher.
	 * @param \Elementor\Element_Base $element  Élément.
	 * @return bool
	 */
	public static function partie_facultative( $afficher, $element ) {
		if ( ! $afficher || ( self::dans_editeur() && ! self::$carte_de_liste ) ) {
			return $afficher;
		}

		$reperes = self::reperes();
		if ( ! $reperes ) {
			return $afficher;
		}
		// Carte d'une liste dans l'éditeur : seules les versions d'un autre type sont retirées (article / guide / REX).
		$seulement_type = self::dans_editeur();

		$reglages = $element->get_settings();
		$classes  = $reglages['classes']['value'] ?? ( $reglages['classes'] ?? array() );
		if ( ! is_array( $classes ) ) {
			return $afficher;
		}

		foreach ( $classes as $classe ) {
			if ( ! isset( $reperes[ $classe ] ) || ( $seulement_type && ! preg_match( '/^(si|sans)-(type--|retour-experience$)/', $reperes[ $classe ] ) ) ) {
				continue;
			}
			if ( ! self::condition_remplie( $reperes[ $classe ] ) ) {
				return false;
			}
		}

		return $afficher;
	}

	/**
	 * Classes repères installées : id de la classe => champ.
	 *
	 * @return array<string, string>
	 */
	private static function reperes() {
		static $reperes = null;

		if ( null === $reperes ) {
			$reperes = array();
			$depot   = '\\Elementor\\Modules\\GlobalClasses\\Global_Classes_Repository';
			if ( class_exists( $depot ) ) {
				foreach ( $depot::make()->all()->get_items()->all() as $id => $classe ) {
					$label = (string) ( $classe['label'] ?? '' );
					if ( 0 === strpos( $label, 'si-' ) || 0 === strpos( $label, 'sans-' ) ) {
						$reperes[ $id ] = $label;
					}
				}
			}
		}

		return $reperes;
	}

	/**
	 * Condition d'une classe repère : « si-champ » (rempli), « sans-champ » (vide),
	 * « si-champ--valeur » (égal) ou « sans-champ--valeur » (différent).
	 *
	 * @param string $repere Libellé de la classe.
	 * @return bool
	 */
	private static function condition_remplie( $repere ) {
		$sans     = 0 === strpos( $repere, 'sans-' );
		$reste    = substr( $repere, $sans ? 5 : 3 );
		$morceaux = explode( '--', $reste, 2 );

		if ( isset( $morceaux[1] ) && 'reseau' === $morceaux[0] ) {
			// « si-reseau--youtube » : le lien du réseau est rempli dans le Personnalisateur.
			$rempli = '' !== (string) get_theme_mod( 'rolling_reseau_' . $morceaux[1], '' );
			return $sans ? ! $rempli : $rempli;
		}
		if ( 'reseaux' === $reste ) {
			// « si-reseaux » : au moins un réseau rempli.
			$rempli = (bool) Rolling_Entete_Pied::reseaux();
			return $sans ? ! $rempli : $rempli;
		}
		if ( isset( $morceaux[1] ) && 'type' === $morceaux[0] ) {
			// « si-type--webinar » : type du contenu courant (article, guide, webinar, realisation, temoignage).
			$type = (string) get_post_type( self::contenu_courant() );
			$egal = str_replace( 'rolling_', '', 'post' === $type ? 'article' : $type ) === $morceaux[1];
			return $sans ? ! $egal : $egal;
		}
		if ( isset( $morceaux[1] ) ) {
			$egal = (string) Rolling_Contenus::valeur( str_replace( '-', '_', $morceaux[0] ), self::contenu_courant() ) === $morceaux[1];
			return $sans ? ! $egal : $egal;
		}

		$vide = self::champ_vide( $morceaux[0] );

		return $sans ? $vide : ! $vide;
	}

	/**
	 * Code du formulaire de la newsletter : gardé tel quel pour un administrateur (scripts HubSpot), sinon filtré.
	 *
	 * @param string $code Code collé.
	 * @return string
	 */
	public static function code_newsletter( $code ) {
		return current_user_can( 'unfiltered_html' ) ? trim( (string) $code ) : wp_kses_post( (string) $code );
	}

	/**
	 * Un champ du contenu courant est-il vide ?
	 *
	 * @param string $cle Clé du champ (tirets acceptés).
	 * @return bool
	 */
	private static function champ_vide( $cle ) {
		$cle = str_replace( '-', '_', $cle );
		if ( 'newsletter' === $cle ) {
			// « si-newsletter » : le formulaire de la newsletter est réglé dans le Personnalisateur.
			return '' === trim( (string) get_theme_mod( 'rolling_newsletter_code', '' ) );
		}
		$id = self::contenu_courant();

		if ( 'contexte' === $cle && self::$contextes ) {
			// « si-contexte » : le conteneur « contexte-… » a trouvé un contenu publié.
			return ! $id;
		}
		if ( 'image' === $cle ) {
			// Une réalisation sans image à la une montre l'image de sa vidéo.
			return ! has_post_thumbnail( $id ) && ! Rolling_Contenus::valeur( 'video', $id );
		}
		if ( taxonomy_exists( 'rolling_' . $cle ) ) {
			// Filtre (métier, format, thème) : vide si aucun terme coché.
			return ! has_term( '', 'rolling_' . $cle, $id );
		}
		if ( 'videos' === $cle && 'rolling_temoignage' === get_post_type( $id ) ) {
			return ! Rolling_Contenus::realisations_liees( $id );
		}
		if ( 'video_liee' === $cle ) {
			// Témoignage : il a une interview, ou sa première réalisation liée a une vidéo.
			$cible = 'rolling_temoignage' === get_post_type( $id ) ? Rolling_Contenus::video_du_temoignage( $id ) : 0;
			return ! $cible || ! Rolling_Contenus::videos( $cible );
		}
		if ( 'video_cote' === $cle ) {
			// Témoignage : la vidéo en grand de la fiche est verticale, 4:5 ou carrée (la citation se met à côté).
			$cible  = 'rolling_temoignage' === get_post_type( $id ) ? Rolling_Contenus::video_du_temoignage( $id ) : 0;
			$videos = $cible ? Rolling_Contenus::videos( $cible ) : array();
			return ! $videos || ! in_array( $videos[0]['format'], array( '9-16', '4-5', '1-1' ), true );
		}
		if ( 'autres_videos' === $cle ) {
			// Témoignage : des réalisations liées en plus de la vidéo en grand (l'interview, sinon la 1re réalisation).
			$liees = count( Rolling_Contenus::realisations_liees( $id ) );
			return ( '' !== Rolling_Contenus::interview( $id ) ? $liees : $liees - 1 ) < 1;
		}
		if ( 'ressources' === $cle ) {
			// Fin d'article : au moins une ressource à montrer (guide, prochain webinar, replay ou réalisation).
			foreach ( array( 'document-suivant', 'prochain-webinar', 'replay-ou-realisation' ) as $nom ) {
				if ( self::contenu_du_contexte( $nom ) ) {
					return false;
				}
			}
			return true;
		}
		if ( 'rex' === $cle ) {
			// Témoignage ou réalisation : un retour d'expérience y est lié. Le repère se lit après le rendu du
			// conteneur, donc dans son contexte « contexte-rex » : le contenu courant est alors le guide lui-même.
			return 'rolling_guide' === get_post_type( $id ) ? false : ! Rolling_Contenus::rex( $id );
		}
		if ( 'retour_experience' === $cle ) {
			// Guide : c'est un retour d'expérience (case cochée, ou thème « Retours d'expérience »).
			return '' === Rolling_Contenus::valeur( 'retour_experience', $id );
		}
		if ( 'recit' === $cle ) {
			return ! Rolling_Contenus::a_recit( $id );
		}
		if ( 'temoignage_lie' === $cle ) {
			return ! Rolling_Contenus::temoignage_lie( $id );
		}
		if ( 'temoignage_recit' === $cle ) {
			// Le témoignage lié a un récit (sa fiche existe ; sinon elle renvoie vers la réalisation).
			$temoignage = Rolling_Contenus::temoignage_lie( $id );
			return ! $temoignage || ! Rolling_Contenus::a_recit( $temoignage );
		}
		if ( 0 === strpos( $cle, 'temoignage_' ) ) {
			// Champ du témoignage lié à la réalisation affichée (« si-temoignage-portrait »…).
			$temoignage = Rolling_Contenus::temoignage_lie( $id );
			$valeur     = $temoignage ? Rolling_Contenus::valeur( substr( $cle, 11 ), $temoignage ) : '';
			return '' === $valeur || array() === $valeur || null === $valeur;
		}
		if ( 'mise_a_jour' === $cle ) {
			// Vide tant que l'article n'a pas été modifié un autre jour que celui de sa publication.
			return get_the_modified_date( 'Y-m-d', $id ) <= get_the_date( 'Y-m-d', $id );
		}

		$valeur = Rolling_Contenus::valeur( $cle, $id );

		return '' === $valeur || array() === $valeur || null === $valeur;
	}

	/**
	 * Page du blog : la « page des articles » de WordPress si elle est réglée, sinon la page « blog » (page Elementor
	 * qui affiche la liste des articles avec le widget « Rolling · Liste »).
	 *
	 * @return int
	 */
	public static function page_blog() {
		$id = (int) get_option( 'page_for_posts' );
		if ( ! $id ) {
			$page = get_page_by_path( 'blog' );
			$id   = $page ? (int) $page->ID : 0;
		}

		return $id;
	}

	/**
	 * Modèle Elementor utilisé pour une fiche (réglage, sinon le modèle installé par le thème).
	 *
	 * @param string $type Type de contenu, ou « 404 ».
	 * @return int
	 */
	public static function modele_fiche( $type ) {
		if ( ! isset( self::FICHES[ $type ] ) ) {
			return 0;
		}

		$choisi = (int) get_theme_mod( 'rolling_modele_' . $type );
		if ( $choisi && 'elementor_library' === get_post_type( $choisi ) && 'publish' === get_post_status( $choisi ) ) {
			return $choisi;
		}

		$suivi = get_option( Rolling_Installateur::OPTION_MODELES, array() );
		$id    = (int) ( $suivi[ self::FICHES[ $type ] ]['post_id'] ?? 0 );

		return $id && get_post( $id ) ? $id : 0;
	}

	/**
	 * Fiche : gabarit du thème qui affiche le modèle Elementor, sauf si le Theme Builder de Pro en prévoit un.
	 *
	 * @param string $gabarit Gabarit choisi par WordPress.
	 * @return string
	 */
	public static function gabarit_fiche( $gabarit ) {
		if ( ! did_action( 'elementor/loaded' ) ) {
			return $gabarit;
		}

		if ( is_404() ) {
			$type = '404';
		} elseif ( is_page() && is_page_template( self::MODELE_TEXTE ) ) {
			$type = 'texte';
		} elseif ( is_singular( array_keys( self::FICHES ) ) ) {
			$type = get_post_type();
			// Un article construit avec Elementor garde sa propre mise en page.
			if ( 'post' === $type && \Elementor\Plugin::$instance->documents->get( get_the_ID() )?->is_built_with_elementor() ) {
				return $gabarit;
			}
		} else {
			return $gabarit;
		}

		if ( self::theme_builder_prevu( '404' === $type ? 'single' : 'single' ) || ! self::modele_fiche( $type ) ) {
			return $gabarit;
		}

		self::$fiche = self::modele_fiche( $type );
		// La fiche n'est pas une page Elementor : on demande à Elementor de charger ses styles et scripts.
		add_action( 'wp_enqueue_scripts', array( \Elementor\Plugin::$instance->frontend, 'enqueue_styles' ), \Elementor\Frontend::ENQUEUED_STYLES_PRIORITY );
		add_action( 'wp_enqueue_scripts', array( \Elementor\Plugin::$instance->frontend, 'enqueue_scripts' ) );

		return ROLLING_DIR . '/modeles/fiche.php';
	}

	/**
	 * Styles des modèles affichés dans la page : modèle de la fiche et modèles de cartes des listes.
	 *
	 * Elementor ne prépare que les styles des documents qu'il affiche lui-même ; on lui signale les autres.
	 */
	public static function styles_des_modeles() {
		$documents = array_filter( array( is_singular() ? (int) get_the_ID() : 0, self::$fiche ) );
		$modeles   = self::$fiche ? array( self::$fiche ) : array();

		foreach ( $documents as $document ) {
			$modeles = array_merge( $modeles, self::modeles_des_listes( $document ) );
		}
		foreach ( $modeles as $modele ) {
			$modeles = array_merge( $modeles, self::modeles_des_listes( $modele ) );
		}

		foreach ( array_unique( array_filter( $modeles ) ) as $modele ) {
			do_action( 'elementor/post/render', $modele ); // phpcs:ignore WordPress.NamingConventions.PrefixAllGlobals.NonPrefixedHooknameFound, WordPress.NamingConventions.ValidHookName.UseUnderscores -- crochet d'Elementor.
			\Elementor\Core\Files\CSS\Post::create( $modele )->enqueue();
		}
	}

	/**
	 * Aperçu de l'éditeur : styles de tous les modèles de cartes (et de l'encart des articles). Sans eux, les cartes
	 * d'une liste s'affichent dans l'éditeur sans leur mise en page interne (rangées au lieu de colonnes…).
	 */
	public static function styles_apercu() {
		$modeles = array( self::modele_fiche( 'encart' ) );
		foreach ( (array) get_option( Rolling_Installateur::OPTION_MODELES, array() ) as $cle => $info ) {
			if ( 0 === strpos( (string) $cle, 'c' ) && ! empty( $info['post_id'] ) ) {
				$modeles[] = (int) $info['post_id'];
			}
		}
		foreach ( array_unique( array_filter( $modeles ) ) as $modele ) {
			do_action( 'elementor/post/render', $modele ); // phpcs:ignore WordPress.NamingConventions.PrefixAllGlobals.NonPrefixedHooknameFound, WordPress.NamingConventions.ValidHookName.UseUnderscores -- crochet d'Elementor.
			\Elementor\Core\Files\CSS\Post::create( $modele )->enqueue();
		}
	}

	/**
	 * Aperçu de l'éditeur : styles locaux des modèles de cartes écrits directement dans la page, avec un sélecteur
	 * plus fort (« html body .elementor .e-… »). L'éditeur ajoute ses styles de base (`.elementor .e-flexbox-base`)
	 * après les feuilles des modèles ; selon l'ordre de chargement, les cartes perdaient leurs réglages (textes en
	 * ligne). Écrits ici, à partir des données des modèles, ils ne dépendent plus d'aucun fichier ni de l'ordre.
	 */
	public static function renfort_apercu() {
		$renderer = '\\Elementor\\Modules\\AtomicWidgets\\Styles\\Styles_Renderer';
		$outils   = '\\Elementor\\Modules\\AtomicWidgets\\Utils\\Utils';
		$filtre   = '\\Elementor\\Modules\\AtomicWidgets\\Styles\\Atomic_Widget_Styles';
		if ( ! class_exists( '\\Elementor\\Plugin' ) || ! class_exists( $renderer ) || ! class_exists( $outils ) || ! class_exists( $filtre ) ) {
			return;
		}
		$elementor = \Elementor\Plugin::$instance;
		if ( empty( $elementor->preview ) || ! $elementor->preview->is_preview_mode() ) {
			return;
		}
		$modifie = (int) $elementor->preview->get_post_id();
		$modeles = array( self::modele_fiche( 'encart' ) );
		foreach ( (array) get_option( Rolling_Installateur::OPTION_MODELES, array() ) as $cle => $info ) {
			if ( 0 === strpos( (string) $cle, 'c' ) && ! empty( $info['post_id'] ) ) {
				$modeles[] = (int) $info['post_id'];
			}
		}
		// Modèles choisis dans les réglages des listes de la page (ex. une carte « V2 » modifiée).
		$modeles = array_merge( $modeles, self::modeles_des_listes( $modifie ) );
		$styles  = array();
		foreach ( array_unique( array_filter( $modeles ) ) as $modele ) {
			if ( $modele === $modifie ) {
				continue; // La page modifiée : l'éditeur gère ses styles en direct.
			}
			$outils::traverse_post_elements(
				(string) $modele,
				function ( $element ) use ( &$styles ) {
					if ( ! empty( $element['styles'] ) && is_array( $element['styles'] ) ) {
						$styles = array_merge( $styles, $element['styles'] );
					}
				}
			);
		}
		if ( ! $styles ) {
			return;
		}
		try {
			$css = $renderer::make( $elementor->breakpoints->get_breakpoints_config(), 'html body .elementor' )
				->render( $filtre::get_license_based_filtered_styles( $styles ) );
		} catch ( \Throwable $e ) {
			return;
		}
		if ( $css ) {
			echo '<style id="rl-renfort-cartes">' . str_replace( '</', '<\/', $css ) . '</style>' . "\n"; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- CSS produit par Elementor à partir des modèles.
		}
	}

	/**
	 * Modèles de cartes affichés par un document : rattachés à lui, leurs classes vont dans la même feuille de
	 * style que la page (sinon l'ordre des classes entre plusieurs feuilles n'est plus respecté).
	 *
	 * @param array $lies    Documents liés.
	 * @param int   $post_id Document.
	 * @return array
	 */
	public static function documents_lies( $lies, $post_id ) {
		return array_merge( (array) $lies, self::modeles_des_listes( (int) $post_id ) );
	}

	/**
	 * Classes globales écrites par les widgets Rolling (leur HTML), à charger avec le document.
	 *
	 * Elementor ne charge que les classes portées par ses éléments ; les widgets écrivent les leurs dans le HTML.
	 *
	 * @param array $ids     Classes déjà trouvées.
	 * @param int   $post_id Document.
	 * @return array
	 */
	public static function classes_des_widgets( $ids, $post_id ) {
		$donnees = (string) get_post_meta( $post_id, '_elementor_data', true );
		if ( false === strpos( $donnees, '"widgetType":"rolling-' ) ) {
			return $ids;
		}

		$labels = array( 'filtres-liste', 'chip-filtre', 'rangee', 'liste-plus', 'bouton-verre', 'bouton-petit', 'plaque-libre', 'chiffre-verre', 'libelle-chiffre', 'texte-masque', 'liste-coches', 'ligne-coche', 'coche', 'texte', 'texte-petit', 'generique-liste', 'compte-rebours', 'cr-pilule', 'cr-point', 'cr-label', 'cr-temps', 'cr-direct', 'cr-fin', 'cadre-photo', 'video-fiche', 'image-couvrante', 'bandeau-video', 'duree', 'lecture-centre', 'transcription', 'masque-bords', 'logos-defilants', 'grille-6', 'carte-verre', 'tuile-logo', 'ariane', 'article-texte', 'sommaire', 'partage', 'partage-bouton', 'chip-neutre', 'resumer', 'label', 'label-violet', 'intervenants-webinar', 'avatars-initiales', 'carte-vide', 'titre-xs', 'plaque-large', 'temoins-courts', 'video-calque', 'video-calque-bouton', 'pastille-son', 'zone-newsletter', 'versions-video', 'chapitres-video', 'filtres-type' );
		if ( preg_match_all( '/"(?:titre_)?classe(?:_texte)?":"([^"]+)"/', $donnees, $trouves ) ) {
			foreach ( $trouves[1] as $liste ) {
				$labels = array_merge( $labels, preg_split( '/\s+/', $liste ) );
			}
		}

		$depot = '\\Elementor\\Modules\\GlobalClasses\\Global_Classes_Repository';
		if ( ! class_exists( $depot ) ) {
			return $ids;
		}
		$par_label = array_flip( $depot::make()->all_labels() );
		foreach ( array_unique( $labels ) as $label ) {
			if ( isset( $par_label[ $label ] ) ) {
				$ids[] = $par_label[ $label ];
			}
		}

		return $ids;
	}

	/**
	 * Modèles de cartes utilisés par les listes d'un document.
	 *
	 * @param int $document Document Elementor.
	 * @return int[]
	 */
	private static function modeles_des_listes( $document ) {
		$donnees = (string) get_post_meta( $document, '_elementor_data', true );
		// Texte de l'article : l'encart du milieu (modèle choisi dans Personnaliser) est affiché dedans.
		$ids = false !== strpos( $donnees, 'rolling-contenu' ) ? array( self::modele_fiche( 'encart' ) ) : array();
		if ( false !== strpos( $donnees, 'newsletter_apres' ) ) {
			$ids[] = self::modele_fiche( 'newsletter' );
		}
		if ( false === strpos( $donnees, 'rolling-liste' ) ) {
			return array_filter( $ids );
		}

		foreach ( (array) get_option( Rolling_Installateur::OPTION_MODELES, array() ) as $cle => $info ) {
			if ( 0 === strpos( (string) $cle, 'c' ) && ! empty( $info['post_id'] ) ) {
				$ids[] = (int) $info['post_id'];
			}
		}
		if ( preg_match_all( '/"modele(?:_une|_vide)?":"?(\d+)/', $donnees, $trouves ) ) {
			$ids = array_merge( $ids, array_map( 'intval', $trouves[1] ) );
		}

		return $ids;
	}

	/**
	 * Le Theme Builder d'Elementor Pro a-t-il un modèle pour cet emplacement ?
	 *
	 * @param string $emplacement Emplacement.
	 * @return bool
	 */
	private static function theme_builder_prevu( $emplacement ) {
		if ( ! class_exists( '\ElementorPro\Modules\ThemeBuilder\Module' ) ) {
			return false;
		}
		$conditions = \ElementorPro\Modules\ThemeBuilder\Module::instance()->get_conditions_manager();

		return (bool) $conditions->get_documents_for_location( $emplacement );
	}

	/**
	 * Affiche le modèle de la fiche courante.
	 */
	public static function afficher_fiche() {
		$modele = self::$fiche ? self::$fiche : self::modele_fiche( is_404() ? '404' : get_post_type() );

		if ( $modele ) {
			echo \Elementor\Plugin::$instance->frontend->get_builder_content_for_display( $modele, false ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- HTML produit par Elementor.
		}
	}

	/**
	 * Vitesse du défilement des équipes : un nombre entre 10 et 200 (pixels par seconde).
	 *
	 * @param mixed $valeur Valeur saisie.
	 * @return int
	 */
	public static function vitesse_defile( $valeur ) {
		return max( 10, min( 200, absint( $valeur ) ) );
	}

	/**
	 * Réglages : modèle de chaque fiche.
	 *
	 * @param WP_Customize_Manager $wp_customize Gestionnaire.
	 */
	public static function personnaliser( $wp_customize ) {
		$wp_customize->add_section(
			'rolling_newsletter',
			array(
				'title'       => __( 'Rolling : newsletter', 'rolling' ),
				'description' => __( 'Collez ici le code d’intégration de votre formulaire HubSpot (newsletter). Il est repris dans le blog, les pages Guides, Webinars, Replays et les articles. Vide : les encarts de la newsletter ne s’affichent pas.', 'rolling' ),
				'priority'    => 33,
			)
		);
		$wp_customize->add_setting(
			'rolling_newsletter_code',
			array(
				'sanitize_callback' => array( __CLASS__, 'code_newsletter' ),
				'transport'         => 'refresh',
			)
		);
		$wp_customize->add_control(
			'rolling_newsletter_code',
			array(
				'label'   => __( 'Code du formulaire HubSpot', 'rolling' ),
				'section' => 'rolling_newsletter',
				'type'    => 'textarea',
			)
		);
		$wp_customize->add_section(
			'rolling_defilement',
			array(
				'title'       => __( 'Rolling : défilement des équipes', 'rolling' ),
				'description' => __( 'Vitesse des bandes de portraits qui défilent (experts IA, créas, L’agence), en pixels par seconde. Plus le nombre est petit, plus elles vont lentement.', 'rolling' ),
				'priority'    => 34,
			)
		);
		foreach ( array(
			'rolling_defile_ordi'   => array( __( 'Vitesse sur ordinateur (conseil : 30 à 60)', 'rolling' ), 40 ),
			'rolling_defile_mobile' => array( __( 'Vitesse en mobile (conseil : 40 à 80)', 'rolling' ), 60 ),
		) as $cle => $reglage ) {
			$wp_customize->add_setting(
				$cle,
				array(
					'default'           => $reglage[1],
					'sanitize_callback' => array( __CLASS__, 'vitesse_defile' ),
					'transport'         => 'refresh',
				)
			);
			$wp_customize->add_control(
				$cle,
				array(
					'label'       => $reglage[0],
					'section'     => 'rolling_defilement',
					'type'        => 'number',
					'input_attrs' => array(
						'min'  => 10,
						'max'  => 200,
						'step' => 5,
					),
				)
			);
		}
		$wp_customize->add_section(
			'rolling_modeles',
			array(
				'title'       => __( 'Rolling : modèles des fiches', 'rolling' ),
				'description' => __( 'Modèle de « Mes modèles » utilisé pour chaque fiche. Laissez « Modèle du thème » pour suivre les mises à jour du thème.', 'rolling' ),
				'priority'    => 31,
			)
		);

		$choix   = array( 0 => __( 'Modèle du thème', 'rolling' ) );
		$modeles = get_posts(
			array(
				'post_type'      => 'elementor_library',
				'posts_per_page' => 300,
				'orderby'        => 'title',
				'order'          => 'ASC',
			)
		);
		foreach ( $modeles as $modele ) {
			$choix[ $modele->ID ] = get_the_title( $modele );
		}

		$libelles = array(
			'rolling_realisation' => __( 'Fiche réalisation', 'rolling' ),
			'rolling_temoignage'  => __( 'Fiche témoignage', 'rolling' ),
			'post'                => __( 'Article de blog', 'rolling' ),
			'404'                 => __( 'Page 404', 'rolling' ),
			'texte'               => __( 'Page de texte (mentions légales, CGV, confidentialité)', 'rolling' ),
			'encart'              => __( 'Encart au milieu des articles (à partir de 4 chapitres)', 'rolling' ),
		);
		foreach ( $libelles as $type => $libelle ) {
			$wp_customize->add_setting( 'rolling_modele_' . $type, array( 'sanitize_callback' => 'absint' ) );
			$wp_customize->add_control(
				'rolling_modele_' . $type,
				array(
					'label'   => $libelle,
					'section' => 'rolling_modeles',
					'type'    => 'select',
					'choices' => $choix,
				)
			);
		}
	}

	/**
	 * Chiffres en verre : images de la médiathèque pour chaque caractère (0-9, +, %, k, M).
	 *
	 * @param string $texte Valeur saisie (« 87 % », « +2 500 »).
	 * @return string HTML (images décoratives, espaces conservés).
	 */
	public static function chiffres_en_verre( $texte ) {
		$medias = (array) get_option( Rolling_Installateur::OPTION_MEDIAS, array() );
		$noms   = array(
			'+' => 'plus',
			'%' => 'pourcent',
			'k' => 'k',
			'K' => 'k',
			'M' => 'M',
		);
		$html   = '';
		$reste  = '';
		// Caractères sans image en verre (virgule, « / », « : », « < », lettres…) : écrits en texte, dans le dégradé des
		// chiffres. Les lettres seules (« mois », « min ») sont plus petites, comme une unité.
		$texte_libre = function () use ( &$reste, &$html ) {
			if ( '' === $reste ) {
				return;
			}
			$unite = (bool) preg_match( '/^\p{L}+$/u', $reste );
			$html .= '<span class="chiffre-texte' . ( $unite ? ' chiffre-unite' : '' ) . '" aria-hidden="true">' . esc_html( $reste ) . '</span>';
			$reste = '';
		};

		foreach ( preg_split( '//u', $texte, -1, PREG_SPLIT_NO_EMPTY ) as $caractere ) {
			$cle = ctype_digit( $caractere ) ? $caractere : ( $noms[ $caractere ] ?? '' );
			if ( '' !== $cle && ! empty( $medias[ 'chiffre-' . $cle ] ) ) {
				$texte_libre();
				$html .= wp_get_attachment_image(
					(int) $medias[ 'chiffre-' . $cle ],
					'medium',
					false,
					array(
						'alt'     => '',
						'loading' => 'lazy',
						'class'   => 'chiffre-image',
					)
				);
			} elseif ( preg_match( '/[\s\x{00A0}\x{202F}]/u', $caractere ) ) {
				$texte_libre();
				$html .= '<span class="espace-chiffre" aria-hidden="true"></span>';
			} else {
				$reste .= $caractere;
			}
		}
		$texte_libre();

		return $html;
	}

	/**
	 * Cartes : l'affiche d'attente d'une vidéo en fichier (balise Image, réalisation sans image à la une) devient la
	 * première image de la vidéo, écrite directement dans la page (sans dépendre du script).
	 *
	 * @param string $html  HTML d'une carte.
	 * @param string $titre Titre du contenu (nom de la vignette pour les lecteurs d'écran).
	 * @return string
	 */
	public static function affiches_video( $html, $titre = '' ) {
		$html = (string) preg_replace_callback(
			'~<img\b[^>]*\bsrc="[^"]*affiche-video\.webp\?rl-video=([^"&]+)[^"]*"[^>]*>~',
			function ( $m ) use ( $titre ) {
				$classe = preg_match( '~\bclass="([^"]*)"~', $m[0], $c ) ? $c[1] : 'image-couvrante';
				$video  = rawurldecode( html_entity_decode( $m[1] ) );
				$nom    = '' !== $titre ? '<span class="screen-reader-text">' . esc_html( $titre ) . '</span>' : '';

				return '<video class="' . esc_attr( $classe ) . '" src="' . esc_url( $video ) . '#t=2" muted playsinline preload="metadata" aria-hidden="true" tabindex="-1"></video>' . $nom;
			},
			(string) $html
		);
		if ( '' !== $titre ) {
			// Miniature YouTube sans texte de remplacement : elle porte le titre (sinon la vignette-lien n'a pas de nom).
			$html = (string) preg_replace( '~(<img\b[^>]*\bsrc="https://i\.ytimg\.com/[^"]*"[^>]*\balt=")"~', '$1' . esc_attr( $titre ) . '"', $html );
		}

		return $html;
	}

	/**
	 * Image d'un média installé par le thème (coche, bouton lecture…).
	 *
	 * @param string $cle    Clé du média.
	 * @param string $taille Taille.
	 * @param array  $attr   Attributs.
	 * @return string
	 */
	public static function image_du_theme( $cle, $taille = 'thumbnail', $attr = array() ) {
		$medias = (array) get_option( Rolling_Installateur::OPTION_MEDIAS, array() );

		return empty( $medias[ $cle ] ) ? '' : wp_get_attachment_image( (int) $medias[ $cle ], $taille, false, $attr + array( 'alt' => '' ) );
	}
}
