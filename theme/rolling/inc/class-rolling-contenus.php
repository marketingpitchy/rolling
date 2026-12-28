<?php
/**
 * Contenus gérés dans l'administration : réalisations, témoignages, logos clients, guides et webinars.
 *
 * Les champs sont ceux du thème (pas d'extension nécessaire). Une seule description par champ sert à la fois
 * au formulaire d'administration, à l'enregistrement et aux balises dynamiques d'Elementor.
 *
 * @package Rolling
 */

defined( 'ABSPATH' ) || exit;

/**
 * Types de contenus et champs.
 */
class Rolling_Contenus {

	const PREFIXE = '_rolling_';

	/**
	 * Branche les crochets.
	 */
	public static function init() {
		add_action( 'init', array( __CLASS__, 'enregistrer' ) );
		add_action( 'add_meta_boxes', array( __CLASS__, 'boites' ) );
		add_action( 'save_post', array( __CLASS__, 'sauver' ), 10, 2 );
		add_action( 'add_meta_boxes_post', array( __CLASS__, 'boite_document' ) );
		add_action( 'save_post_post', array( __CLASS__, 'sauver_document' ), 10, 2 );
		add_action( 'transition_post_status', array( __CLASS__, 'contenu_change' ), 10, 3 );
		add_action( 'before_delete_post', array( __CLASS__, 'contenu_supprime' ), 10, 2 );
		add_action( 'elementor/atomic-widgets/styles/clear', array( __CLASS__, 'styles_changes' ) );
		add_action( 'elementor/core/files/clear_cache', array( __CLASS__, 'styles_changes' ) );
		add_action( 'admin_enqueue_scripts', array( __CLASS__, 'scripts_admin' ) );
		add_filter( 'enter_title_here', array( __CLASS__, 'aide_titre' ), 10, 2 );
		add_action( 'template_redirect', array( __CLASS__, 'temoignage_sans_recit' ) );
		add_filter( 'wp_sitemaps_posts_query_args', array( __CLASS__, 'sitemap_sans_citations_seules' ), 10, 2 );
		foreach ( array_keys( self::types() ) as $type ) {
			add_filter( 'manage_' . $type . '_posts_columns', array( __CLASS__, 'colonnes' ) );
			add_action( 'manage_' . $type . '_posts_custom_column', array( __CLASS__, 'colonne' ), 10, 2 );
		}
	}

	/**
	 * Suppression définitive d'un contenu publié : comme contenu_change().
	 *
	 * @param int     $id   Identifiant.
	 * @param WP_Post $post Contenu.
	 */
	public static function contenu_supprime( $id, $post ) { // phpcs:ignore Generic.CodeAnalysis.UnusedFunctionParameter.FoundBeforeLastUsed -- Signature du crochet.
		if ( $post instanceof WP_Post ) {
			self::contenu_change( 'trash', $post->post_status, $post );
		}
	}

	/**
	 * Un contenu publié change (ajout, modification, mise à la corbeille) : les pages qui le listent (Guides, Blog,
	 * Réalisations, accueil…) sont dans le cache de pages (WP Super Cache, WP Fastest Cache…), qui ne vide que la page du contenu et l'accueil.
	 * Le cache des pages est donc vidé, une seule fois, en fin de requête (après l'enregistrement des champs).
	 *
	 * @param string  $nouveau Nouveau statut.
	 * @param string  $ancien  Ancien statut.
	 * @param WP_Post $post    Contenu.
	 */
	public static function contenu_change( $nouveau, $ancien, $post ) {
		if ( ( 'publish' !== $nouveau && 'publish' !== $ancien ) || wp_is_post_revision( $post ) || wp_is_post_autosave( $post ) ) {
			return;
		}
		// Contenus des listes, articles, et modèles Elementor (cartes, fiches) qui s'affichent dans les listes.
		if ( ! in_array( $post->post_type, array_merge( array_keys( self::types() ), array( 'post', 'elementor_library' ) ), true ) ) {
			return;
		}
		self::prevoir_vidage();
	}

	/**
	 * Les styles d'Elementor du site changent (page ou modèle publié, classe modifiée, « Régénérer les fichiers et les
	 * données », mise à jour du thème). Les extensions qui combinent le CSS (WP Fastest Cache « Combiner le CSS »,
	 * WP Rocket…) nomment leur fichier d'après l'adresse des feuilles, sans leur version : les feuilles d'Elementor 4
	 * (local-<id>, global-<id>) gardent la même adresse, l'ancien fichier combiné resservait donc les anciens styles
	 * (bloc ajouté sans ses styles locaux : conteneurs en ligne). Les fichiers minifiés sont donc vidés aussi.
	 * Le brouillon (contexte « preview ») ne change rien sur le site.
	 *
	 * @param array $chemin Clé des styles vidés par Elementor (vide pour « Régénérer les fichiers »).
	 */
	public static function styles_changes( $chemin = array() ) {
		if ( is_array( $chemin ) && in_array( 'preview', $chemin, true ) ) {
			return;
		}
		self::prevoir_vidage( true );
	}

	/**
	 * Vidage prévu en fin de requête (une seule fois) : false = pages, true = pages et CSS / JS minifiés.
	 *
	 * @var bool|null
	 */
	private static $vidage = null;

	/**
	 * Prévoit le vidage du cache des pages en fin de requête, une seule fois (après l'enregistrement des champs et des styles).
	 *
	 * @param bool $minifies Vider aussi les CSS / JS minifiés et combinés.
	 */
	public static function prevoir_vidage( $minifies = false ) {
		if ( null === self::$vidage ) {
			self::$vidage = false;
			add_action( 'shutdown', array( __CLASS__, 'vider_prevu' ) );
		}
		self::$vidage = self::$vidage || $minifies;
	}

	/**
	 * Vidage prévu par prevoir_vidage().
	 */
	public static function vider_prevu() {
		self::vider_cache_pages( (bool) self::$vidage );
	}

	/**
	 * Vide le cache des pages des extensions de cache courantes (celle qui est installée) : WP Super Cache,
	 * WP Fastest Cache, WP Rocket, W3 Total Cache, LiteSpeed Cache.
	 *
	 * @param bool $minifies Vider aussi les CSS / JS minifiés et combinés (WP Fastest Cache, WP Rocket).
	 */
	public static function vider_cache_pages( $minifies = false ) {
		if ( function_exists( 'wp_cache_clear_cache' ) ) {
			wp_cache_clear_cache();
		}
		if ( function_exists( 'wpfc_clear_all_cache' ) ) {
			wpfc_clear_all_cache( (bool) $minifies );
		}
		if ( function_exists( 'rocket_clean_domain' ) ) {
			rocket_clean_domain();
		}
		if ( $minifies && function_exists( 'rocket_clean_minify' ) ) {
			rocket_clean_minify();
		}
		if ( function_exists( 'w3tc_flush_all' ) ) {
			w3tc_flush_all();
		}
		do_action( 'litespeed_purge_all' ); // phpcs:ignore WordPress.NamingConventions.PrefixAllGlobals.NonPrefixedHooknameFound -- Crochet de LiteSpeed Cache.
	}

	/**
	 * Témoignage sans récit (citation seule) : pas de page, redirection vers sa réalisation, sinon la page Témoignages.
	 */
	public static function temoignage_sans_recit() {
		if ( ! is_singular( 'rolling_temoignage' ) || self::a_recit( (int) get_queried_object_id() ) ) {
			return;
		}

		$videos = self::realisations_liees( (int) get_queried_object_id() );
		$page   = get_page_by_path( 'temoignages' );
		$cible  = $videos ? get_permalink( (int) $videos[0] ) : ( $page ? get_permalink( $page ) : home_url( '/' ) );

		wp_safe_redirect( $cible, 301, 'Rolling' );
		exit;
	}

	/**
	 * Témoignages sans récit (citation seule : pas de page, redirigés vers la réalisation).
	 *
	 * @return int[]
	 */
	public static function citations_seules() {
		return array_values(
			array_filter(
				get_posts(
					array(
						'post_type'      => 'rolling_temoignage',
						'posts_per_page' => 500,
						'fields'         => 'ids',
						'no_found_rows'  => true,
					)
				),
				function ( $id ) {
					return ! self::a_recit( $id );
				}
			)
		);
	}

	/**
	 * Sitemap : seulement les témoignages qui ont une page (récit rempli).
	 *
	 * @param array  $args Requête.
	 * @param string $type Type de contenu.
	 * @return array
	 */
	public static function sitemap_sans_citations_seules( $args, $type ) {
		if ( 'rolling_temoignage' !== $type ) {
			return $args;
		}

		$seules = self::citations_seules();
		if ( $seules ) {
			$args['post__not_in'] = array_merge( $args['post__not_in'] ?? array(), array_values( $seules ) ); // phpcs:ignore WordPressVIPMinimum.Performance.WPQueryParams.PostNotIn_post__not_in
		}

		return $args;
	}

	/**
	 * Types de contenus.
	 *
	 * @return array
	 */
	public static function types() {
		return array(
			'rolling_realisation' => array(
				'pluriel'   => __( 'Réalisations', 'rolling' ),
				'singulier' => __( 'Réalisation', 'rolling' ),
				'feminin'   => true,
				'slug'      => 'realisations',
				'public'    => true,
				'icone'     => 'dashicons-video-alt3',
				'position'  => 21,
				'supports'  => array( 'title', 'thumbnail', 'revisions' ),
				'titre'     => __( 'Titre de la réalisation (ex. : 13 jours de formation, une seule vidéo.)', 'rolling' ),
			),
			'rolling_temoignage'  => array(
				'pluriel'   => __( 'Témoignages', 'rolling' ),
				'singulier' => __( 'Témoignage', 'rolling' ),
				'feminin'   => false,
				'slug'      => 'temoignages',
				'public'    => true,
				'icone'     => 'dashicons-format-quote',
				'position'  => 22,
				'supports'  => array( 'title', 'thumbnail', 'revisions' ),
				'titre'     => __( 'Titre du cas (ex. : l’expertise vidéo qui manquait à l’équipe SIRH.)', 'rolling' ),
			),
			'rolling_extrait'     => array(
				'pluriel'   => __( 'Extraits vidéo', 'rolling' ),
				'singulier' => __( 'Extrait vidéo', 'rolling' ),
				'feminin'   => false,
				'slug'      => '',
				'public'    => false,
				'icone'     => 'dashicons-controls-repeat',
				'position'  => 21,
				'menu'      => 'edit.php?post_type=rolling_realisation',
				'supports'  => array( 'title', 'thumbnail', 'page-attributes' ),
				'titre'     => __( 'Nom de l’extrait (pour vous, non affiché)', 'rolling' ),
			),
			'rolling_logo'        => array(
				'pluriel'   => __( 'Logos clients', 'rolling' ),
				'singulier' => __( 'Logo client', 'rolling' ),
				'feminin'   => false,
				'slug'      => '',
				'public'    => false,
				'icone'     => 'dashicons-awards',
				'position'  => 23,
				'supports'  => array( 'title', 'thumbnail', 'page-attributes' ),
				'titre'     => __( 'Nom du client (lu par Google et les lecteurs d’écran)', 'rolling' ),
			),
			'rolling_guide'       => array(
				'pluriel'   => __( 'Guides', 'rolling' ),
				'singulier' => __( 'Guide', 'rolling' ),
				'feminin'   => false,
				'slug'      => '',
				'public'    => false,
				'icone'     => 'dashicons-media-document',
				'position'  => 24,
				'supports'  => array( 'title', 'thumbnail' ),
				'titre'     => __( 'Titre du guide', 'rolling' ),
			),
			'rolling_webinar'     => array(
				'pluriel'   => __( 'Webinars', 'rolling' ),
				'singulier' => __( 'Webinar', 'rolling' ),
				'feminin'   => false,
				'slug'      => '',
				'public'    => false,
				'icone'     => 'dashicons-microphone',
				'position'  => 25,
				'supports'  => array( 'title', 'thumbnail' ),
				'titre'     => __( 'Titre du webinar', 'rolling' ),
			),
		);
	}

	/**
	 * Taxonomies (filtres des listes).
	 *
	 * @return array
	 */
	public static function taxonomies() {
		return array(
			'rolling_metier' => array(
				'nom'    => __( 'Métiers', 'rolling' ),
				'un'     => __( 'Métier', 'rolling' ),
				'types'  => array( 'rolling_realisation', 'rolling_temoignage' ),
				'termes' => array(
					'com-interne-rh-formation' => 'Com interne · RH · Formation',
					'marketing-communication'  => 'Marketing & communication',
				),
			),
			'rolling_format' => array(
				'nom'    => __( 'Formats vidéo', 'rolling' ),
				'un'     => __( 'Format vidéo', 'rolling' ),
				'types'  => array( 'rolling_realisation' ),
				'termes' => array(
					'motion-design'      => 'Motion design',
					'tournage'           => 'Tournage',
					'interview'          => 'Interview',
					'demo-produit'       => 'Démo produit',
					'evenement'          => 'Événement',
					'format-9-16'        => 'Format 9:16',
					'avatar-et-voix-off' => 'Avatar et voix off',
				),
			),
			'rolling_usage'  => array(
				'nom'    => __( 'Cas d’usage', 'rolling' ),
				'un'     => __( 'Cas d’usage', 'rolling' ),
				'types'  => array( 'rolling_realisation' ),
				'termes' => array(
					'evenement'                => 'Événement',
					'onboarding'               => 'Onboarding',
					'formation'                => 'Formation',
					'lancement-produit'        => 'Lancement produit',
					'marque-employeur'         => 'Marque employeur',
					'communication-dirigeants' => 'Prise de parole des dirigeants',
				),
			),
			'rolling_theme'  => array(
				'nom'    => __( 'Thèmes', 'rolling' ),
				'un'     => __( 'Thème', 'rolling' ),
				'types'  => array( 'rolling_guide', 'rolling_webinar' ),
				'termes' => array(
					'communication-interne' => 'Communication interne',
					'rh-formation'          => 'RH & formation',
					'marketing-video'       => 'Marketing vidéo',
					'ia-video'              => 'IA & vidéo',
				),
				// Termes ajoutés après la première installation : créés une seule fois chacun.
				'ajouts' => array(
					'retours-experience' => 'Retours d’expérience',
				),
			),
		);
	}

	/**
	 * Champs de chaque type, rangés par boîte.
	 *
	 * Types : texte, zone (plusieurs lignes), lien, nombre, date, heure, image, case, lignes (liste répétable), choix, relation.
	 *
	 * @return array
	 */
	public static function champs() {
		$tonalite = array(
			'orange' => __( 'Orange (com interne, RH, formation)', 'rolling' ),
			'bleu'   => __( 'Bleu (marketing, IA)', 'rolling' ),
		);

		return array(
			'rolling_realisation' => array(
				__( 'La carte et le haut de la fiche', 'rolling' ) => array(
					'client'        => array( 'texte', __( 'Client', 'rolling' ), __( 'Ex. : Fnac Darty. Affiché au-dessus du titre.', 'rolling' ) ),
					'titre_couleur' => array( 'texte', __( 'Fin du titre en couleur', 'rolling' ), __( 'Recopiez la fin du titre à mettre en dégradé. Ex. : une seule vidéo.', 'rolling' ) ),
					'chapo'         => array( 'zone', __( 'Chapô (facultatif)', 'rolling' ), __( 'Une ou deux phrases sous le titre de la fiche.', 'rolling' ) ),
					'avant'         => array( 'texte', __( 'Contenu de départ', 'rolling' ), __( 'Ex. : Programme du séminaire.', 'rolling' ) ),
					'apres'         => array( 'texte', __( 'Vidéo produite', 'rolling' ), __( 'Ex. : aftermovie de 2 min.', 'rolling' ) ),
					'tonalite'      => array( 'choix', __( 'Couleur de l’étiquette', 'rolling' ), '', $tonalite ),
					'duree'         => array( 'texte', __( 'Durée de la vidéo', 'rolling' ), __( 'Ex. : 2:04', 'rolling' ) ),
				),
				__( 'La vidéo', 'rolling' ) => array(
					'videos'        => array(
						'lignes',
						__( 'Les vidéos', 'rolling' ),
						__( 'Une ligne par vidéo (YouTube, Vimeo ou fichier de la médiathèque). La 1re est la vidéo principale : elle sert sur les cartes et dans le mur des réalisations ; l’image à la une est son affiche. Format automatique : lu sur la vidéo (choisissez-le seulement s’il est faux). Avec plusieurs vidéos, des boutons de versions s’affichent au-dessus du lecteur (ex. « 9:16 · Stories »).', 'rolling' ),
						array(
							'lien'   => __( 'Lien de la vidéo', 'rolling' ),
							'format' => array(
								__( 'Format', 'rolling' ),
								array(
									'auto' => __( 'Format automatique', 'rolling' ),
									'16-9' => __( '16:9 (horizontal)', 'rolling' ),
									'9-16' => __( '9:16 (vertical)', 'rolling' ),
									'1-1'  => __( '1:1 (carré)', 'rolling' ),
									'4-5'  => __( '4:5', 'rolling' ),
								),
							),
							'nom'    => __( 'Nom de la version (facultatif, ex. Stories)', 'rolling' ),
						),
					),
					'sans_son'      => array( 'case', __( 'Extrait présenté sans son', 'rolling' ), __( 'Cochée : la mention « Extrait · sans son » s’affiche sur les cartes, et « Extrait de réalisation · Présenté sans son » sur la fiche (textes modifiables dans les modèles de cartes et dans le widget Vidéo). Elle disparaît quand la vidéo démarre.', 'rolling' ) ),
					'transcription' => array( 'zone', __( 'Transcription (facultatif)', 'rolling' ), __( 'Laissez vide : la ligne « Lire la transcription » n’apparaît pas.', 'rolling' ) ),
				),
				__( 'Le récit', 'rolling' ) => array(
					'besoin'   => array( 'zone', __( 'La problématique', 'rolling' ), __( 'Le défi du client, en deux ou trois phrases. (Le besoin détaillé se raconte dans le témoignage.)', 'rolling' ) ),
					'produit'  => array( 'lignes', __( 'Ce que nous avons produit', 'rolling' ), __( 'Une ligne par point (liste à coches).', 'rolling' ), array( 'texte' => __( 'Point', 'rolling' ) ) ),
					'resultat' => array( 'zone', __( 'Le résultat', 'rolling' ), '' ),
				),
				__( 'Le témoignage du client (facultatif)', 'rolling' ) => array(
					'temoignage' => array( 'relation', __( 'Témoignage lié', 'rolling' ), __( 'Cochez le témoignage de ce client : sa citation s’affiche sur cette fiche, et sa carte mène à cette vidéo. Vous pouvez aussi faire le lien depuis le témoignage (« Réalisations liées »).', 'rolling' ), 'rolling_temoignage' ),
				),
				__( 'Le générique (facultatif)', 'rolling' ) => array(
					'generique' => array(
						'lignes',
						__( 'Lignes du générique', 'rolling' ),
						__( 'Ex. : Client, Fnac Darty ; Direction artistique, Thomas. Laissez vide : pas de générique.', 'rolling' ),
						array(
							'role'   => __( 'Intitulé', 'rolling' ),
							'valeur' => __( 'Valeur', 'rolling' ),
						),
					),
				),
			),
			'rolling_temoignage'  => array(
				__( 'La citation (toujours)', 'rolling' ) => array(
					'client'   => array( 'texte', __( 'Client', 'rolling' ), __( 'Ex. : Groupement Mousquetaires.', 'rolling' ) ),
					'logo'     => array( 'image', __( 'Logo du client', 'rolling' ), '' ),
					'citation' => array( 'zone', __( 'Citation, mot pour mot', 'rolling' ), __( 'Deux phrases, avec un résultat précis si possible.', 'rolling' ) ),
					'auteur'   => array( 'texte', __( 'Prénom Nom', 'rolling' ), '' ),
					'poste'    => array( 'texte', __( 'Poste', 'rolling' ), '' ),
					'portrait' => array( 'image', __( 'Portrait (carré)', 'rolling' ), '' ),
					'videos'   => array( 'relation', __( 'Réalisations liées', 'rolling' ), __( 'La carte « Voir la vidéo » mène à la première cochée, et la citation s’affiche sur sa fiche. Aucune : pas de lien vidéo.', 'rolling' ), 'rolling_realisation' ),
					'a_la_une' => array( 'case', __( 'À la une sur la page Témoignages', 'rolling' ), __( 'Un seul témoignage à la une : le plus récent coché.', 'rolling' ) ),
				),
				__( 'L’interview du client (facultatif)', 'rolling' ) => array(
					'interview'        => array( 'lien', __( 'Lien de l’interview', 'rolling' ), __( 'Vidéo où le client raconte le projet (YouTube, Vimeo ou fichier de la médiathèque). Elle passe avant la vidéo de la réalisation liée : sur la carte (avec la pastille « Interview ») et en grand sur la fiche. L’image à la une du témoignage sert d’affiche (sinon l’image de la vidéo). Vide : la carte montre la vidéo de la réalisation liée, comme avant.', 'rolling' ) ),
					'interview_format' => array(
						'choix',
						__( 'Format de l’interview', 'rolling' ),
						__( 'Automatique : lu sur la vidéo. Choisissez-le seulement s’il est faux. Verticale (9:16 ou 4:5) : la carte passe en 4:5 et, sur la fiche, la citation se met à côté du lecteur.', 'rolling' ),
						array(
							'auto' => __( 'Format automatique', 'rolling' ),
							'16-9' => __( '16:9 (horizontal)', 'rolling' ),
							'9-16' => __( '9:16 (vertical)', 'rolling' ),
							'1-1'  => __( '1:1 (carré)', 'rolling' ),
							'4-5'  => __( '4:5', 'rolling' ),
						),
					),
					'interview_duree'  => array( 'texte', __( 'Durée de l’interview', 'rolling' ), __( 'Ex. : 1:42. Affichée sur la vignette et lue par Google.', 'rolling' ) ),
				),
				__( 'Le récit (facultatif) : rempli, il crée une page « cas client »', 'rolling' ) => array(
					'titre_couleur'  => array( 'texte', __( 'Fin du titre en couleur', 'rolling' ), __( 'Recopiez la fin du titre à mettre en dégradé.', 'rolling' ) ),
					'chapo'          => array( 'zone', __( 'Chapô', 'rolling' ), __( 'En deux phrases : qui ils sont, ce que nous avons fait ensemble.', 'rolling' ) ),
					'secteur'        => array( 'texte', __( 'Secteur', 'rolling' ), '' ),
					'equipes'        => array( 'texte', __( 'Équipes', 'rolling' ), '' ),
					'formats'        => array( 'texte', __( 'Formats', 'rolling' ), '' ),
					'duree'          => array( 'texte', __( 'Durée', 'rolling' ), __( 'Ex. : 3 mois. Un champ vide n’est pas affiché.', 'rolling' ) ),
					'chiffres'       => array(
						'lignes',
						__( 'Chiffres clés', 'rolling' ),
						__( 'Valeur, ex. « 87 % », « +2 500 », « 4,2/5 », « 35:00 » ou « <3 mois » : les chiffres, +, %, k et M en verre, les autres signes et les mots courts dans le même dégradé. La phrase va dans le libellé. Aucun chiffre : la plaque n’apparaît pas.', 'rolling' ),
						array(
							'valeur'  => __( 'Valeur', 'rolling' ),
							'libelle' => __( 'Libellé', 'rolling' ),
						),
					),
					'contexte'       => array( 'zone', __( 'Le contexte', 'rolling' ), __( 'Contexte, besoin, accompagnement ou chiffres remplis : la page « cas client » existe et la carte mène à « Lire le cas client ».', 'rolling' ) ),
					'besoin'         => array( 'zone', __( 'Leur besoin', 'rolling' ), '' ),
					'accompagnement' => array( 'lignes', __( 'Notre accompagnement', 'rolling' ), __( 'Une ligne par étape (liste à coches).', 'rolling' ), array( 'texte' => __( 'Étape', 'rolling' ) ) ),
				),
			),
			'rolling_extrait'     => array(
				__( 'L’extrait', 'rolling' ) => array(
					'video'       => array( 'lien', __( 'Fichier vidéo', 'rolling' ), __( 'Lien d’un fichier de la médiathèque (.mp4 court, quelques secondes, sans son : il tourne en boucle, muet). Il se glisse entre les réalisations de la page Réalisations, sans titre ni lien. L’image (facultative) s’affiche avec « réduire les animations ».', 'rolling' ) ),
					'format'      => array(
						'choix',
						__( 'Format', 'rolling' ),
						__( 'Un 9:16 prend une case haute dans le mur.', 'rolling' ),
						array(
							'16-9' => '16:9',
							'9-16' => '9:16',
							'1-1'  => '1:1',
						),
					),
					'description' => array( 'texte', __( 'Description (lue par les lecteurs d’écran)', 'rolling' ), __( 'Ex. : tournage d’une interview en studio. Ordre d’apparition dans la page : encadré « Attributs », champ « Ordre » (0 = premier, puis 1, 2…).', 'rolling' ) ),
				),
			),
			'rolling_logo'        => array(
				__( 'Le logo', 'rolling' ) => array(
					'hauteur' => array( 'nombre', __( 'Hauteur d’affichage (px)', 'rolling' ), __( 'Pour équilibrer les logos entre eux. Par défaut : 32.', 'rolling' ) ),
				),
			),
			'rolling_guide'       => array(
				__( 'Le guide', 'rolling' ) => array(
					'resume'   => array( 'zone', __( 'Résumé', 'rolling' ), __( 'Une ou deux phrases sous le titre.', 'rolling' ) ),
					'type_doc' => array( 'texte', __( 'Type de document', 'rolling' ), __( 'Ex. : Lexique, Comparatif, Guide pratique, Check-list. Affiché en étiquette violette sur l’image de la carte (vide : « Guide »).', 'rolling' ) ),
					'pages'    => array( 'nombre', __( 'Nombre de pages', 'rolling' ), '' ),
					'lecture'  => array( 'nombre', __( 'Temps de lecture (minutes)', 'rolling' ), __( 'Facultatif : calculé d’après le nombre de pages s’il est vide. Affiché sous le bouton et dans le timecode de la carte (ex. : 5 ⇒ 00:05:00:00).', 'rolling' ) ),
					'lien'     => array( 'lien', __( 'Lien de la page HubSpot', 'rolling' ), __( 'Le bouton « Télécharger » ouvre ce lien.', 'rolling' ) ),
				),
				__( 'Retour d’expérience (REX)', 'rolling' ) => array(
					'rex'        => array( 'case', __( 'C’est un retour d’expérience', 'rolling' ), __( 'Cochée : la carte passe en version REX (pêche) : photo du projet en image à la une, « Rolling × logo du client » au-dessus du titre, bouton « Télécharger le REX ». Le thème « Retours d’expérience » est aussi coché pour le filtre de la page.', 'rolling' ) ),
					'logo'       => array( 'image', __( 'Logo du client', 'rolling' ), __( 'Vide : le logo du témoignage lié.', 'rolling' ) ),
					'client'     => array( 'texte', __( 'Nom du client', 'rolling' ), __( 'Ex. : L’Oréal. Affiché à la place du logo s’il n’y en a pas. Vide : le client du témoignage lié.', 'rolling' ) ),
					'temoignage' => array( 'relation', __( 'Témoignage lié (facultatif)', 'rolling' ), __( 'Cochez le témoignage du client : le lien « Lire le témoignage » s’affiche sous le bouton (si le témoignage a un récit), et un encart « Télécharger le retour d’expérience » apparaît sur sa fiche et sur celle de la réalisation liée.', 'rolling' ), 'rolling_temoignage' ),
				),
			),
			'rolling_webinar'     => array(
				__( 'Le webinar', 'rolling' )       => array(
					'resume'    => array( 'zone', __( 'Résumé', 'rolling' ), __( 'Une ou deux phrases sous le titre. Le détail va dans « Programme ».', 'rolling' ) ),
					'programme' => array( 'lignes', __( 'Programme (facultatif)', 'rolling' ), __( 'Une ligne par point : affiché en liste à coches sous « Au programme ».', 'rolling' ), array( 'texte' => __( 'Point', 'rolling' ) ) ),
					'date'      => array( 'date', __( 'Date', 'rolling' ), __( 'L’image à la une est facultative : sans elle, la carte affiche un grand visuel de date.', 'rolling' ) ),
					'heure'     => array( 'heure', __( 'Heure de début (heure de Paris)', 'rolling' ), '' ),
					'duree'     => array( 'nombre', __( 'Durée (minutes)', 'rolling' ), __( 'Par défaut : 45. À la fin, le webinar quitte la page Webinars.', 'rolling' ) ),
				),
				__( 'Les intervenants', 'rolling' ) => array(
					'intervenants' => array(
						'lignes',
						__( 'Intervenants', 'rolling' ),
						'',
						array(
							'nom'   => __( 'Prénom', 'rolling' ),
							'poste' => __( 'Poste', 'rolling' ),
						),
					),
				),
				__( 'Les liens', 'rolling' )        => array(
					'inscription' => array( 'lien', __( 'Lien d’inscription (Livestorm ou HubSpot)', 'rolling' ), '' ),
					'replay'      => array( 'lien', __( 'Lien du replay (page HubSpot)', 'rolling' ), __( 'Une fois le webinar passé, il apparaît sur la page Replays dès que ce lien est rempli.', 'rolling' ) ),
				),
			),
		);
	}

	/**
	 * Description d'un champ.
	 *
	 * @param string $type Type de contenu.
	 * @param string $cle  Clé du champ.
	 * @return array|null
	 */
	public static function champ( $type, $cle ) {
		foreach ( self::champs()[ $type ] ?? array() as $boite ) {
			if ( isset( $boite[ $cle ] ) ) {
				return $boite[ $cle ];
			}
		}

		return null;
	}

	/**
	 * Le témoignage a-t-il un récit (page « cas client ») ? Contexte, besoin, accompagnement ou chiffres remplis.
	 *
	 * @param int $id Témoignage.
	 * @return bool
	 */
	public static function a_recit( $id ) {
		foreach ( array( 'contexte', 'besoin', 'accompagnement', 'chiffres' ) as $cle ) {
			$valeur = self::valeur( $cle, $id );
			if ( '' !== $valeur && array() !== $valeur && null !== $valeur ) {
				return true;
			}
		}

		return false;
	}

	/**
	 * Témoignage qui cite cette réalisation dans « Réalisations liées » (le plus récent), ou 0.
	 *
	 * @param int $realisation Réalisation.
	 * @return int
	 */
	public static function temoignage_lie( $realisation ) {
		$propre = array_values( array_filter( (array) self::valeur( 'temoignage', $realisation ), 'get_post' ) );
		if ( $propre ) {
			return (int) $propre[0];
		}

		static $liens = null;
		if ( null === $liens ) {
			$liens = array();
			foreach ( get_posts(
				array(
					'post_type'      => 'rolling_temoignage',
					'posts_per_page' => 200,
					'fields'         => 'ids',
					'no_found_rows'  => true,
				)
			) as $temoignage ) {
				foreach ( (array) self::valeur( 'videos', $temoignage ) as $video ) {
					if ( ! isset( $liens[ (int) $video ] ) ) {
						$liens[ (int) $video ] = (int) $temoignage;
					}
				}
			}
		}

		return $liens[ (int) $realisation ] ?? 0;
	}

	/**
	 * Réalisations liées à un témoignage : cochées dans le témoignage, puis celles qui le citent (« Témoignage lié »).
	 *
	 * @param int $temoignage Témoignage.
	 * @return int[]
	 */
	public static function realisations_liees( $temoignage ) {
		static $inverse = null;
		if ( null === $inverse ) {
			$inverse = array();
			foreach ( get_posts(
				array(
					'post_type'      => 'rolling_realisation',
					'posts_per_page' => 300,
					'fields'         => 'ids',
					'no_found_rows'  => true,
				)
			) as $realisation ) {
				foreach ( (array) self::valeur( 'temoignage', $realisation ) as $cible ) {
					$inverse[ (int) $cible ][] = (int) $realisation;
				}
			}
		}

		$ids = array_merge( array_map( 'intval', (array) self::valeur( 'videos', $temoignage ) ), $inverse[ (int) $temoignage ] ?? array() );

		return array_values( array_unique( array_filter( $ids, 'get_post' ) ) );
	}

	/**
	 * Mots trop courants pour dire que deux titres parlent du même sujet.
	 */
	const MOTS_COURANTS = 'comment quelles quels quelle quel sont faut pour votre vos dans avec plus entre bien faire avant moins leur elles elle nous vous sans chaque tous toute toutes tout cest quoi raisons lequel adapte etapes etape points minutes questions question meilleures meilleur programme fonctionne livre livree livrees produites semaines semaine mois cles importantes dates entreprise entreprises video videos agence agences production audiovisuel audiovisuelle choisir bonne projet projets';

	/**
	 * Guides et REX publiés, du plus récent au plus ancien.
	 *
	 * @return array{guides: int[], rex: int[], tous: int[]}
	 */
	public static function documents_publies() {
		static $docs = null;

		if ( null === $docs ) {
			$docs  = array(
				'guides' => array(),
				'rex'    => array(),
				'tous'   => array(),
			);
			$liste = get_posts(
				array(
					'post_type'      => 'rolling_guide',
					'post_status'    => 'publish',
					'posts_per_page' => 200,
					'orderby'        => 'date',
					'order'          => 'DESC',
					'no_found_rows'  => true,
				)
			);
			foreach ( $liste as $guide ) {
				$groupe            = '' !== self::valeur( 'retour_experience', $guide->ID ) ? 'rex' : 'guides';
				$docs[ $groupe ][] = (int) $guide->ID;
				$docs['tous'][]    = (int) $guide->ID;
			}
		}

		return $docs;
	}

	/**
	 * Tour de rôle des documents : un guide, un REX, un guide… du plus récent au plus ancien, puis ceux qui restent.
	 *
	 * @return int[]
	 */
	public static function roulement_documents() {
		$docs      = self::documents_publies();
		$roulement = array();
		$nombre    = max( count( $docs['guides'] ), count( $docs['rex'] ) );
		for ( $i = 0; $i < $nombre; $i++ ) {
			if ( isset( $docs['guides'][ $i ] ) ) {
				$roulement[] = $docs['guides'][ $i ];
			}
			if ( isset( $docs['rex'][ $i ] ) ) {
				$roulement[] = $docs['rex'][ $i ];
			}
		}

		return $roulement;
	}

	/**
	 * Mots d'un titre qui disent son sujet : sans accents, en minuscules, 4 lettres et plus, hors mots courants,
	 * sans le « s » ou le « x » final.
	 *
	 * @param string $titre Titre.
	 * @return array<string, true>
	 */
	public static function mots_titre( $titre ) {
		static $courants = null;

		if ( null === $courants ) {
			$courants = array_fill_keys( explode( ' ', self::MOTS_COURANTS ), true );
		}
		$texte = strtolower( remove_accents( html_entity_decode( wp_strip_all_tags( (string) $titre ), ENT_QUOTES, 'UTF-8' ) ) );
		preg_match_all( '/[a-z0-9]+/', $texte, $trouves );
		$mots = array();
		foreach ( $trouves[0] as $mot ) {
			if ( strlen( $mot ) >= 4 && ! isset( $courants[ $mot ] ) ) {
				$mots[ preg_replace( '/[sx]$/', '', $mot ) ] = true;
			}
		}

		return $mots;
	}

	/**
	 * Document dont le titre partage le plus de mots avec celui de l'article (à égalité : le plus récent).
	 *
	 * @param int $article Article.
	 * @return int 0 si aucun mot en commun.
	 */
	private static function document_proche( $article ) {
		$mots     = self::mots_titre( get_post_field( 'post_title', $article ) );
		$meilleur = 0;
		$score    = 0;
		foreach ( self::documents_publies()['tous'] as $doc ) {
			$commun = count( array_intersect_key( $mots, self::mots_titre( get_post_field( 'post_title', $doc ) ) ) );
			if ( $commun > $score ) {
				$score    = $commun;
				$meilleur = $doc;
			}
		}

		return $meilleur;
	}

	/**
	 * Rang d'un article publié, du plus ancien (0) au plus récent.
	 *
	 * @param int $article Article.
	 * @return int
	 */
	private static function rang_article( $article ) {
		static $rangs = null;

		if ( null === $rangs ) {
			$ids   = get_posts(
				array(
					'post_type'      => 'post',
					'post_status'    => 'publish',
					'posts_per_page' => 1000,
					'fields'         => 'ids',
					'orderby'        => 'date',
					'order'          => 'ASC',
					'no_found_rows'  => true,
				)
			);
			$rangs = array_flip( array_map( 'intval', $ids ) );
		}

		return (int) ( $rangs[ (int) $article ] ?? 0 );
	}

	/**
	 * Guides et REX à montrer dans un article, dans l'ordre. D'abord le document de l'article : celui choisi dans
	 * l'encadré « Rolling · Document mis en avant », sinon celui dont le titre est le plus proche, sinon le tour de rôle.
	 * Puis le tour de rôle, à partir du rang de l'article : d'un article à l'autre, les documents changent. Toujours le
	 * même ordre pour un article donné (le cache des pages garde la page telle quelle).
	 *
	 * @param int $article Article (autre contenu : le tour de rôle seul).
	 * @return int[]
	 */
	public static function documents_article( $article ) {
		static $cache = array();

		$article = (int) $article;
		if ( ! isset( $cache[ $article ] ) ) {
			$roulement = self::roulement_documents();
			$nombre    = count( $roulement );
			$est_post  = 'post' === get_post_type( $article );
			$rang      = $est_post ? self::rang_article( $article ) : 0;
			$suite     = array();
			for ( $j = 0; $j < $nombre; $j++ ) {
				$suite[] = $roulement[ ( $rang + $j ) % $nombre ];
			}
			$choisi  = $est_post ? (int) get_post_meta( $article, self::PREFIXE . 'document', true ) : 0;
			$premier = in_array( $choisi, $roulement, true ) ? $choisi : ( $est_post ? self::document_proche( $article ) : 0 );
			if ( $premier ) {
				$suite = array_values( array_unique( array_merge( array( $premier ), $suite ) ) );
			}
			$cache[ $article ] = $suite;
		}

		return $cache[ $article ];
	}

	/**
	 * Encadré « Rolling · Document mis en avant » dans la colonne de l'article.
	 */
	public static function boite_document() {
		add_meta_box( 'rolling-document', __( 'Rolling · Document mis en avant', 'rolling' ), array( __CLASS__, 'afficher_document' ), 'post', 'side', 'default' );
	}

	/**
	 * Liste des guides et REX publiés (Automatique par défaut).
	 *
	 * @param WP_Post $post Article.
	 */
	public static function afficher_document( $post ) {
		wp_nonce_field( 'rolling_document', 'rolling_document_nonce' );
		$choisi = (int) get_post_meta( $post->ID, self::PREFIXE . 'document', true );
		$docs   = self::documents_publies();

		echo '<label class="screen-reader-text" for="rolling-document-choix">' . esc_html__( 'Guide ou REX mis en avant', 'rolling' ) . '</label>';
		echo '<select id="rolling-document-choix" name="rolling_document" style="width:100%;max-width:100%">';
		echo '<option value="">' . esc_html__( 'Automatique (le plus proche du sujet)', 'rolling' ) . '</option>';
		foreach ( array(
			'guides' => __( 'Guides', 'rolling' ),
			'rex'    => __( 'Retours d’expérience (REX)', 'rolling' ),
		) as $groupe => $nom ) {
			if ( ! $docs[ $groupe ] ) {
				continue;
			}
			echo '<optgroup label="' . esc_attr( $nom ) . '">';
			foreach ( $docs[ $groupe ] as $doc ) {
				echo '<option value="' . esc_attr( $doc ) . '"' . selected( $choisi, $doc, false ) . '>' . esc_html( get_the_title( $doc ) ) . '</option>';
			}
			echo '</optgroup>';
		}
		echo '</select>';
		echo '<p class="description">' . esc_html__( 'Affiché au milieu de l’article (à partir de 4 intertitres), sauf si un webinar est programmé. Automatique : le guide ou le REX dont le titre est le plus proche de celui de l’article, sinon chacun son tour. En fin d’article, un autre document.', 'rolling' ) . '</p>';
	}

	/**
	 * Enregistre le document mis en avant.
	 *
	 * @param int     $post_id Article.
	 * @param WP_Post $post    Article.
	 */
	public static function sauver_document( $post_id, $post ) { // phpcs:ignore Generic.CodeAnalysis.UnusedFunctionParameter.FoundAfterLastUsed -- Signature du crochet.
		if ( wp_is_post_revision( $post_id ) || ( defined( 'DOING_AUTOSAVE' ) && DOING_AUTOSAVE ) ) {
			return;
		}
		if ( ! isset( $_POST['rolling_document_nonce'] ) || ! wp_verify_nonce( sanitize_text_field( wp_unslash( $_POST['rolling_document_nonce'] ) ), 'rolling_document' ) ) {
			return;
		}
		if ( ! current_user_can( 'edit_post', $post_id ) ) {
			return;
		}
		$doc = isset( $_POST['rolling_document'] ) ? absint( wp_unslash( $_POST['rolling_document'] ) ) : 0;
		if ( $doc && 'rolling_guide' === get_post_type( $doc ) ) {
			update_post_meta( $post_id, self::PREFIXE . 'document', $doc );
		} else {
			delete_post_meta( $post_id, self::PREFIXE . 'document' );
		}
	}

	/**
	 * Retour d'expérience (guide) lié à un témoignage, ou au témoignage lié d'une réalisation.
	 *
	 * @param int $id Témoignage ou réalisation.
	 * @return int 0 si aucun.
	 */
	public static function rex( $id ) {
		$type = get_post_type( $id );
		if ( 'rolling_realisation' === $type ) {
			$id = self::temoignage_lie( $id );
		} elseif ( 'rolling_temoignage' !== $type ) {
			return 0;
		}

		static $guides = null;
		if ( null === $guides ) {
			$guides = array();
			foreach ( get_posts(
				array(
					'post_type'      => 'rolling_guide',
					'posts_per_page' => 200,
					'fields'         => 'ids',
					'no_found_rows'  => true,
				)
			) as $guide ) {
				foreach ( (array) self::valeur( 'temoignage', $guide ) as $temoignage ) {
					if ( ! isset( $guides[ (int) $temoignage ] ) ) {
						$guides[ (int) $temoignage ] = (int) $guide;
					}
				}
			}
		}

		return $id ? ( $guides[ (int) $id ] ?? 0 ) : 0;
	}

	/**
	 * Valeurs calculées d'un guide (null : valeur enregistrée telle quelle).
	 *
	 * Retour d'expérience : case cochée ou thème « Retours d'expérience » (REX créés avant 0.7.29). Logo et nom du
	 * client : ceux du guide, sinon ceux du témoignage lié. Temps de lecture : saisi, sinon calculé d'après les pages.
	 *
	 * @param string $cle   Clé du champ.
	 * @param int    $guide Guide.
	 * @return mixed|null
	 */
	private static function valeur_guide( $cle, $guide ) {
		switch ( $cle ) {
			case 'retour_experience':
				return ( get_post_meta( $guide, self::PREFIXE . 'rex', true ) || has_term( 'retours-experience', 'rolling_theme', $guide ) ) ? '1' : '';
			case 'logo':
			case 'client':
				$propre = get_post_meta( $guide, self::PREFIXE . $cle, true );
				if ( '' !== (string) $propre ) {
					return $propre;
				}
				$temoignage = self::temoignage_lie( $guide );
				return $temoignage ? get_post_meta( $temoignage, self::PREFIXE . $cle, true ) : '';
			case 'lecture':
				$minutes = (int) get_post_meta( $guide, self::PREFIXE . 'lecture', true );
				$pages   = (int) get_post_meta( $guide, self::PREFIXE . 'pages', true );
				if ( ! $minutes && $pages ) {
					$minutes = max( 2, (int) round( $pages * 0.8 + 2 ) );
				}
				return $minutes ? (string) $minutes : '';
			case 'timecode':
				// Timecode figé du viseur de la carte : le temps de lecture (« 00:05:00:00 »).
				$minutes = (int) self::valeur_guide( 'lecture', $guide );
				return sprintf( '%02d:%02d:00:00', intdiv( $minutes, 60 ), $minutes % 60 );
		}

		return null;
	}

	/**
	 * Valeur d'un champ (lignes : tableau de lignes).
	 *
	 * @param string   $cle     Clé du champ.
	 * @param int|null $post_id Contenu (par défaut, le contenu courant).
	 * @return mixed
	 */
	public static function valeur( $cle, $post_id = null ) {
		$post_id = $post_id ? $post_id : get_the_ID();
		if ( 'rolling_guide' === get_post_type( $post_id ) ) {
			$guide = self::valeur_guide( $cle, $post_id );
			if ( null !== $guide ) {
				return $guide;
			}
		}
		if ( 'formats_videos' === $cle ) {
			// Champ calculé : les formats des vidéos de la réalisation (« 9:16, 1:1 »).
			return implode( ', ', array_unique( array_map( array( __CLASS__, 'libelle_format' ), array_column( self::videos( $post_id ), 'format' ) ) ) );
		}
		$valeur = get_post_meta( $post_id, self::PREFIXE . $cle, true );
		$def    = self::champ( get_post_type( $post_id ), $cle );

		if ( 'videos' === $cle && ( ! is_array( $valeur ) || ! $valeur ) ) {
			// Réalisation enregistrée avant 0.7.8 : son lien unique devient la 1re ligne.
			$ancien = (string) get_post_meta( $post_id, self::PREFIXE . 'video', true );
			return '' !== $ancien ? array(
				array(
					'lien'   => $ancien,
					'format' => 'auto',
					'nom'    => '',
				),
			) : array();
		}

		if ( $def && in_array( $def[0], array( 'lignes', 'relation' ), true ) ) {
			return is_array( $valeur ) ? $valeur : array();
		}

		return $valeur;
	}

	/**
	 * Vidéos d'une réalisation, format résolu (la 1re = la principale).
	 *
	 * @param int $id Réalisation.
	 * @return array<int, array{lien: string, format: string, nom: string}>
	 */
	public static function videos( $id ) {
		$liste = array();
		if ( 'rolling_temoignage' === get_post_type( $id ) ) {
			// Témoignage : son interview (une seule vidéo) ; « videos » y désigne les réalisations liées.
			$lien = self::interview( $id );
			if ( '' === $lien ) {
				return array();
			}
			$force = (string) self::valeur( 'interview_format', $id );
			$fixe  = in_array( $force, array( '16-9', '9-16', '1-1', '4-5' ), true );
			return array(
				array(
					'lien'   => $lien,
					'format' => $fixe ? $force : self::format_lien( $lien ),
					'nom'    => '',
					'auto'   => ! $fixe,
				),
			);
		}
		foreach ( (array) self::valeur( 'videos', $id ) as $ligne ) {
			$lien = trim( (string) ( $ligne['lien'] ?? '' ) );
			if ( '' === $lien ) {
				continue;
			}
			$force   = (string) ( $ligne['format'] ?? 'auto' );
			$liste[] = array(
				'lien'   => $lien,
				'format' => in_array( $force, array( '16-9', '9-16', '1-1', '4-5' ), true ) ? $force : self::format_lien( $lien ),
				'nom'    => trim( (string) ( $ligne['nom'] ?? '' ) ),
				'auto'   => ! in_array( $force, array( '16-9', '9-16', '1-1', '4-5' ), true ),
			);
		}
		return $liste;
	}

	/**
	 * Lien de l'interview d'un témoignage (vidéo où le client raconte le projet), ou chaîne vide.
	 *
	 * @param int $id Témoignage.
	 * @return string
	 */
	public static function interview( $id ) {
		return 'rolling_temoignage' === get_post_type( $id ) ? trim( (string) self::valeur( 'interview', $id ) ) : '';
	}

	/**
	 * Contenu dont la vidéo s'affiche en grand pour un témoignage : lui-même s'il a une interview, sinon sa 1re
	 * réalisation liée (0 si aucune).
	 *
	 * @param int $id Témoignage.
	 * @return int
	 */
	public static function video_du_temoignage( $id ) {
		if ( '' !== self::interview( $id ) ) {
			return (int) $id;
		}
		$liees = 'rolling_temoignage' === get_post_type( $id ) ? self::realisations_liees( $id ) : array();
		return $liees ? (int) $liees[0] : 0;
	}

	/**
	 * Format d'une vidéo lu sur la vidéo elle-même : dimensions d'un fichier de la médiathèque, lien YouTube « shorts »,
	 * dimensions données par Vimeo. 16:9 si rien n'est connu (rolling.js corrige alors un fichier une fois chargé).
	 *
	 * @param string $lien Lien de la vidéo.
	 * @return string 16-9, 9-16, 1-1 ou 4-5.
	 */
	public static function format_lien( $lien ) {
		if ( false !== strpos( $lien, '/shorts/' ) ) {
			return '9-16';
		}
		if ( preg_match( '~youtu\.?be~', $lien ) ) {
			return '16-9';
		}
		$cle    = 'rl_format_' . md5( $lien );
		$format = get_transient( $cle );
		if ( false !== $format ) {
			return (string) $format;
		}
		$largeur = 0;
		$hauteur = 0;
		if ( self::est_vimeo( $lien ) ) {
			$donnees = _wp_oembed_get_object()->get_data( $lien );
			if ( $donnees ) {
				$largeur = (int) ( $donnees->width ?? 0 );
				$hauteur = (int) ( $donnees->height ?? 0 );
			}
		} else {
			$piece   = attachment_url_to_postid( strtok( $lien, '?#' ) );
			$meta    = $piece ? wp_get_attachment_metadata( $piece ) : array();
			$largeur = (int) ( $meta['width'] ?? 0 );
			$hauteur = (int) ( $meta['height'] ?? 0 );
		}
		$format = $largeur && $hauteur ? self::format_rapport( $largeur / $hauteur ) : '16-9';
		set_transient( $cle, $format, $largeur ? MONTH_IN_SECONDS : DAY_IN_SECONDS );
		return $format;
	}

	/**
	 * Lien vers un fichier vidéo (.mp4, .webm, .mov…), y compris un fichier servi par Vimeo
	 * (« player.vimeo.com/progressive_redirect/…/file.mp4 ») : lu comme un fichier, pas comme une page Vimeo.
	 *
	 * @param string $lien Lien.
	 * @return bool
	 */
	public static function est_fichier_video( $lien ) {
		return (bool) preg_match( '~\.(?:mp4|m4v|webm|mov|ogv)(?:[?#]|$)|/progressive_redirect/~i', (string) $lien );
	}

	/**
	 * Lien vers une page ou un lecteur Vimeo (pas vers un fichier servi par Vimeo).
	 *
	 * @param string $lien Lien.
	 * @return bool
	 */
	public static function est_vimeo( $lien ) {
		return false !== strpos( (string) $lien, 'vimeo.com' ) && ! self::est_fichier_video( $lien );
	}

	/**
	 * Format le plus proche d'un rapport largeur / hauteur.
	 *
	 * @param float $rapport Largeur / hauteur.
	 * @return string
	 */
	public static function format_rapport( $rapport ) {
		if ( $rapport < 0.7 ) {
			return '9-16';
		}
		if ( $rapport < 0.9 ) {
			return '4-5';
		}
		return $rapport <= 1.15 ? '1-1' : '16-9';
	}

	/**
	 * Libellé d'un format (« 9:16 »).
	 *
	 * @param string $format Format.
	 * @return string
	 */
	public static function libelle_format( $format ) {
		return str_replace( '-', ':', (string) $format );
	}

	/**
	 * Enregistre types, taxonomies et champs.
	 */
	public static function enregistrer() {
		foreach ( self::types() as $type => $t ) {
			register_post_type(
				$type,
				array(
					'labels'              => self::libelles( $t ),
					'public'              => $t['public'],
					'publicly_queryable'  => $t['public'],
					'exclude_from_search' => ! $t['public'],
					'show_ui'             => true,
					'show_in_menu'        => $t['menu'] ?? true,
					'show_in_rest'        => true,
					'menu_icon'           => $t['icone'],
					'menu_position'       => $t['position'],
					'supports'            => $t['supports'],
					'has_archive'         => false,
					'rewrite'             => $t['slug'] ? array(
						'slug'       => $t['slug'],
						'with_front' => false,
					) : false,
					'hierarchical'        => false,
				)
			);
		}

		foreach ( self::taxonomies() as $tax => $t ) {
			register_taxonomy(
				$tax,
				$t['types'],
				array(
					'labels'            => array(
						'name'          => $t['nom'],
						'singular_name' => $t['un'],
						'menu_name'     => $t['nom'],
						'add_new_item'  => __( 'Ajouter', 'rolling' ),
					),
					'public'            => false,
					'show_ui'           => true,
					'show_in_rest'      => true,
					'show_admin_column' => true,
					'hierarchical'      => true,
					'rewrite'           => false,
				)
			);
		}

		foreach ( self::champs() as $type => $boites ) {
			foreach ( $boites as $champs ) {
				foreach ( $champs as $cle => $def ) {
					$liste = in_array( $def[0], array( 'lignes', 'relation' ), true );
					register_post_meta(
						$type,
						self::PREFIXE . $cle,
						array(
							'single'            => true,
							'type'              => $liste ? 'array' : 'string',
							'show_in_rest'      => $liste ? array(
								'schema' => array(
									'type'  => 'array',
									'items' => array( 'type' => array( 'object', 'integer' ) ),
								),
							) : true,
							'auth_callback'     => function () {
								return current_user_can( 'edit_posts' );
							},
							'sanitize_callback' => function ( $valeur ) use ( $def ) {
								return self::nettoyer( $def, $valeur );
							},
						)
					);
				}
			}
		}
	}

	/**
	 * Libellés d'un type de contenu.
	 *
	 * @param array $t Type.
	 * @return array
	 */
	private static function libelles( $t ) {
		return array(
			'name'               => $t['pluriel'],
			'singular_name'      => $t['singulier'],
			'menu_name'          => $t['pluriel'],
			'all_items'          => $t['pluriel'],
			/* translators: %s : nom du contenu au singulier. */
			'add_new_item'       => sprintf( $t['feminin'] ? __( 'Ajouter une %s', 'rolling' ) : __( 'Ajouter un %s', 'rolling' ), mb_strtolower( $t['singulier'] ) ),
			'add_new'            => __( 'Ajouter', 'rolling' ),
			/* translators: %s : nom du contenu au singulier. */
			'edit_item'          => sprintf( __( 'Modifier : %s', 'rolling' ), mb_strtolower( $t['singulier'] ) ),
			'search_items'       => __( 'Rechercher', 'rolling' ),
			'not_found'          => __( 'Aucun contenu pour le moment.', 'rolling' ),
			'not_found_in_trash' => __( 'Rien dans la corbeille.', 'rolling' ),
			'featured_image'     => __( 'Image (vignette et affiche)', 'rolling' ),
			'set_featured_image' => __( 'Choisir l’image', 'rolling' ),
		);
	}

	/**
	 * Nettoie une valeur selon son type.
	 *
	 * @param array $def    Champ.
	 * @param mixed $valeur Valeur reçue.
	 * @return mixed
	 */
	public static function nettoyer( $def, $valeur ) {
		switch ( $def[0] ) {
			case 'zone':
				return sanitize_textarea_field( (string) $valeur );
			case 'lien':
				return esc_url_raw( (string) $valeur );
			case 'nombre':
				return '' === $valeur || null === $valeur ? '' : (string) absint( $valeur );
			case 'image':
				return $valeur ? (string) absint( $valeur ) : '';
			case 'case':
				return $valeur ? '1' : '';
			case 'date':
				return preg_match( '/^\d{4}-\d{2}-\d{2}$/', (string) $valeur ) ? (string) $valeur : '';
			case 'heure':
				return preg_match( '/^\d{2}:\d{2}$/', (string) $valeur ) ? (string) $valeur : '';
			case 'choix':
				return isset( $def[3][ $valeur ] ) ? (string) $valeur : '';
			case 'relation':
				return array_values( array_filter( array_map( 'absint', (array) $valeur ) ) );
			case 'lignes':
				$lignes = array();
				foreach ( (array) $valeur as $ligne ) {
					$propre = array();
					$texte  = '';
					foreach ( $def[3] as $colonne => $titre ) {
						$brut = (string) ( $ligne[ $colonne ] ?? '' );
						if ( is_array( $titre ) ) {
							// Colonne à choix : une valeur de la liste, sinon la première.
							$propre[ $colonne ] = isset( $titre[1][ $brut ] ) ? $brut : (string) array_key_first( $titre[1] );
							continue;
						}
						$propre[ $colonne ] = 'lien' === $colonne ? esc_url_raw( $brut ) : sanitize_text_field( $brut );
						$texte             .= $propre[ $colonne ];
					}
					if ( '' !== $texte ) {
						$lignes[] = $propre;
					}
				}
				return $lignes;
			default:
				return sanitize_text_field( (string) $valeur );
		}
	}

	/**
	 * Boîtes de champs dans l'écran de modification.
	 */
	public static function boites() {
		foreach ( self::champs() as $type => $boites ) {
			$rang = 0;
			foreach ( $boites as $titre => $champs ) {
				add_meta_box(
					'rolling-' . $type . '-' . ( ++$rang ),
					$titre,
					array( __CLASS__, 'afficher_boite' ),
					$type,
					'normal',
					'high',
					array( 'champs' => $champs )
				);
			}
		}
	}

	/**
	 * Affiche une boîte de champs.
	 *
	 * @param WP_Post $post  Contenu.
	 * @param array   $boite Boîte (args.champs).
	 */
	public static function afficher_boite( $post, $boite ) {
		wp_nonce_field( 'rolling_champs', 'rolling_champs_nonce' );
		echo '<div class="rolling-champs">';
		foreach ( $boite['args']['champs'] as $cle => $def ) {
			self::afficher_champ( $post, $cle, $def );
		}
		echo '</div>';
	}

	/**
	 * Affiche un champ.
	 *
	 * @param WP_Post $post Contenu.
	 * @param string  $cle  Clé.
	 * @param array   $def  Champ.
	 */
	private static function afficher_champ( $post, $cle, $def ) {
		$nom                           = 'rolling[' . $cle . ']';
		$id                            = 'rolling-' . $cle;
		$valeur                        = self::valeur( $cle, $post->ID );
		list( $type, $libelle, $aide ) = $def;

		echo '<div class="rolling-champ rolling-champ-' . esc_attr( $type ) . '">';
		if ( 'case' !== $type ) {
			echo '<label class="rolling-libelle" for="' . esc_attr( $id ) . '">' . esc_html( $libelle ) . '</label>';
		}

		switch ( $type ) {
			case 'zone':
				echo '<textarea id="' . esc_attr( $id ) . '" name="' . esc_attr( $nom ) . '" rows="4" class="large-text">' . esc_textarea( $valeur ) . '</textarea>';
				break;
			case 'lien':
				echo '<input type="url" id="' . esc_attr( $id ) . '" name="' . esc_attr( $nom ) . '" value="' . esc_attr( $valeur ) . '" class="large-text" placeholder="https://">';
				break;
			case 'nombre':
				echo '<input type="number" min="0" id="' . esc_attr( $id ) . '" name="' . esc_attr( $nom ) . '" value="' . esc_attr( $valeur ) . '" class="small-text">';
				break;
			case 'date':
			case 'heure':
				echo '<input type="' . ( 'date' === $type ? 'date' : 'time' ) . '" id="' . esc_attr( $id ) . '" name="' . esc_attr( $nom ) . '" value="' . esc_attr( $valeur ) . '">';
				break;
			case 'case':
				echo '<label for="' . esc_attr( $id ) . '"><input type="checkbox" id="' . esc_attr( $id ) . '" name="' . esc_attr( $nom ) . '" value="1"' . checked( $valeur, '1', false ) . '> ' . esc_html( $libelle ) . '</label>';
				break;
			case 'choix':
				echo '<select id="' . esc_attr( $id ) . '" name="' . esc_attr( $nom ) . '">';
				foreach ( $def[3] as $option => $texte ) {
					echo '<option value="' . esc_attr( $option ) . '"' . selected( $valeur, $option, false ) . '>' . esc_html( $texte ) . '</option>';
				}
				echo '</select>';
				break;
			case 'image':
				$apercu = $valeur ? wp_get_attachment_image( (int) $valeur, 'thumbnail' ) : '';
				echo '<div class="rolling-image" data-rolling-image>';
				echo '<input type="hidden" id="' . esc_attr( $id ) . '" name="' . esc_attr( $nom ) . '" value="' . esc_attr( $valeur ) . '">';
				echo '<span class="rolling-apercu">' . wp_kses_post( $apercu ) . '</span>';
				echo '<button type="button" class="button" data-choisir>' . esc_html__( 'Choisir une image', 'rolling' ) . '</button> ';
				echo '<button type="button" class="button-link" data-retirer' . ( $valeur ? '' : ' hidden' ) . '>' . esc_html__( 'Retirer', 'rolling' ) . '</button>';
				echo '</div>';
				break;
			case 'relation':
				$choix = get_posts(
					array(
						'post_type'      => $def[3],
						'posts_per_page' => 200,
						'orderby'        => 'title',
						'order'          => 'ASC',
						'post_status'    => array( 'publish', 'draft' ),
					)
				);
				echo '<div class="rolling-relation" id="' . esc_attr( $id ) . '">';
				if ( ! $choix ) {
					echo '<p class="description">' . esc_html__( 'Aucune réalisation pour le moment.', 'rolling' ) . '</p>';
				}
				foreach ( $choix as $c ) {
					echo '<label><input type="checkbox" name="' . esc_attr( $nom ) . '[]" value="' . esc_attr( $c->ID ) . '"' . checked( in_array( $c->ID, $valeur, true ), true, false ) . '> ' . esc_html( get_the_title( $c ) ) . '</label>';
				}
				echo '</div>';
				break;
			case 'lignes':
				$colonnes = $def[3];
				$lignes   = $valeur ? $valeur : array( array() );
				echo '<div class="rolling-lignes" data-rolling-lignes data-nom="' . esc_attr( $nom ) . '">';
				echo '<ol class="rolling-liste">';
				foreach ( $lignes as $i => $ligne ) {
					echo '<li class="rolling-ligne">';
					foreach ( $colonnes as $colonne => $titre ) {
						if ( is_array( $titre ) ) {
							echo '<select name="' . esc_attr( $nom . '[' . $i . '][' . $colonne . ']' ) . '" aria-label="' . esc_attr( $titre[0] ) . '" data-colonne="' . esc_attr( $colonne ) . '">';
							foreach ( $titre[1] as $option => $texte ) {
								echo '<option value="' . esc_attr( $option ) . '"' . selected( $ligne[ $colonne ] ?? '', $option, false ) . '>' . esc_html( $texte ) . '</option>';
							}
							echo '</select>';
							continue;
						}
						echo '<input type="text" name="' . esc_attr( $nom . '[' . $i . '][' . $colonne . ']' ) . '" value="' . esc_attr( $ligne[ $colonne ] ?? '' ) . '" placeholder="' . esc_attr( $titre ) . '" aria-label="' . esc_attr( $titre ) . '" data-colonne="' . esc_attr( $colonne ) . '">';
					}
					echo '<button type="button" class="button-link rolling-monter" data-monter aria-label="' . esc_attr__( 'Monter', 'rolling' ) . '">↑</button>';
					echo '<button type="button" class="button-link rolling-retirer" data-retirer-ligne aria-label="' . esc_attr__( 'Retirer cette ligne', 'rolling' ) . '">×</button>';
					echo '</li>';
				}
				echo '</ol>';
				echo '<button type="button" class="button" data-ajouter>' . esc_html__( 'Ajouter une ligne', 'rolling' ) . '</button>';
				echo '</div>';
				break;
			default:
				echo '<input type="text" id="' . esc_attr( $id ) . '" name="' . esc_attr( $nom ) . '" value="' . esc_attr( $valeur ) . '" class="large-text">';
		}

		if ( $aide ) {
			echo '<p class="description">' . esc_html( $aide ) . '</p>';
		}
		echo '</div>';
	}

	/**
	 * Enregistre les champs.
	 *
	 * @param int     $post_id Contenu.
	 * @param WP_Post $post    Contenu.
	 */
	public static function sauver( $post_id, $post ) {
		if ( ! isset( self::champs()[ $post->post_type ] ) || wp_is_post_revision( $post_id ) || ( defined( 'DOING_AUTOSAVE' ) && DOING_AUTOSAVE ) ) {
			return;
		}
		if ( ! isset( $_POST['rolling_champs_nonce'] ) || ! wp_verify_nonce( sanitize_text_field( wp_unslash( $_POST['rolling_champs_nonce'] ) ), 'rolling_champs' ) ) {
			return;
		}
		if ( ! current_user_can( 'edit_post', $post_id ) ) {
			return;
		}

		// Chaque valeur est nettoyée champ par champ par self::nettoyer().
		$recu = isset( $_POST['rolling'] ) && is_array( $_POST['rolling'] ) ? wp_unslash( $_POST['rolling'] ) : array(); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized
		foreach ( self::champs()[ $post->post_type ] as $champs ) {
			foreach ( $champs as $cle => $def ) {
				$valeur = self::nettoyer( $def, $recu[ $cle ] ?? '' );
				if ( '' === $valeur || array() === $valeur ) {
					delete_post_meta( $post_id, self::PREFIXE . $cle );
				} else {
					update_post_meta( $post_id, self::PREFIXE . $cle, $valeur );
				}
			}
		}
		if ( 'rolling_guide' === $post->post_type && get_post_meta( $post_id, self::PREFIXE . 'rex', true ) && term_exists( 'retours-experience', 'rolling_theme' ) ) {
			// Un REX coché apparaît aussi dans le filtre « Retours d'expérience » de la page Guides.
			wp_set_object_terms( $post_id, 'retours-experience', 'rolling_theme', true );
		}
		if ( 'rolling_realisation' === $post->post_type ) {
			// La vidéo principale reste dans l'ancien champ « video », lu par les cartes, le mur, le schéma et les témoignages.
			$lignes = (array) get_post_meta( $post_id, self::PREFIXE . 'videos', true );
			$lien   = (string) ( $lignes[0]['lien'] ?? '' );
			if ( '' === $lien ) {
				delete_post_meta( $post_id, self::PREFIXE . 'video' );
			} else {
				update_post_meta( $post_id, self::PREFIXE . 'video', $lien );
			}
		}
	}

	/**
	 * Script et style des formulaires (choix d'image, lignes répétables).
	 *
	 * @param string $ecran Écran courant.
	 */
	public static function scripts_admin( $ecran ) {
		if ( ! in_array( $ecran, array( 'post.php', 'post-new.php' ), true ) || ! isset( self::champs()[ get_post_type() ] ) ) {
			return;
		}
		wp_enqueue_media();
		wp_enqueue_script( 'rolling-admin', ROLLING_URL . '/assets/js/rolling-admin.js', array(), ROLLING_VERSION, true );
		wp_enqueue_style( 'rolling-admin', ROLLING_URL . '/assets/css/rolling-admin.css', array(), ROLLING_VERSION );
	}

	/**
	 * Texte d'aide dans le champ titre.
	 *
	 * @param string  $texte Texte.
	 * @param WP_Post $post  Contenu.
	 * @return string
	 */
	public static function aide_titre( $texte, $post ) {
		$types = self::types();

		return isset( $types[ $post->post_type ] ) ? $types[ $post->post_type ]['titre'] : $texte;
	}

	/**
	 * Colonnes utiles dans les listes de l'administration.
	 *
	 * @param array $colonnes Colonnes.
	 * @return array
	 */
	public static function colonnes( $colonnes ) {
		$type  = get_current_screen() ? get_current_screen()->post_type : '';
		$ajout = array(
			'rolling_webinar'     => array( 'rolling_quand' => __( 'Date', 'rolling' ) ),
			'rolling_temoignage'  => array( 'rolling_client' => __( 'Client', 'rolling' ) ),
			'rolling_realisation' => array( 'rolling_client' => __( 'Client', 'rolling' ) ),
		);
		if ( isset( $ajout[ $type ] ) ) {
			$colonnes = array_slice( $colonnes, 0, 2, true ) + $ajout[ $type ] + array_slice( $colonnes, 2, null, true );
		}

		return $colonnes;
	}

	/**
	 * Contenu d'une colonne.
	 *
	 * @param string $colonne Colonne.
	 * @param int    $post_id Contenu.
	 */
	public static function colonne( $colonne, $post_id ) {
		if ( 'rolling_client' === $colonne ) {
			echo esc_html( self::valeur( 'client', $post_id ) );
		}
		if ( 'rolling_quand' === $colonne ) {
			$debut = Rolling_Webinars::debut( $post_id );
			echo $debut ? esc_html( wp_date( 'j F Y · H\hi', $debut ) ) . '<br><em>' . esc_html( Rolling_Webinars::etat_libelle( $post_id ) ) . '</em>' : '—';
		}
	}
}
