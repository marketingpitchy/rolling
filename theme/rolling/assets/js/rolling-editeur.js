/**
 * Rolling : aide pour l'éditeur Elementor.
 * Elementor 4.3.6 ne charge pas les styles des classes globales d'un modèle inséré depuis « Mes modèles »
 * tant que la page n'a pas été enregistrée puis rechargée. On lui demande de charger les classes du thème
 * à l'ouverture de l'éditeur et après chaque insertion, pour que le bloc s'affiche tout de suite comme sur le site.
 */
( function () {
	'use strict';

	var ids = ( window.rollingEditeur && window.rollingEditeur.classes ) || [];

	function charger( essais ) {
		var paquet = window.elementorV2 && window.elementorV2.editorGlobalClasses;

		if ( paquet && typeof paquet.loadExistingClasses === 'function' ) {
			paquet.loadExistingClasses( ids );
			return;
		}

		if ( essais > 0 ) {
			window.setTimeout( function () {
				charger( essais - 1 );
			}, 500 );
		}
	}

	/*
	 * Ouverture plus rapide des grandes pages (accueil, landing) dans l'éditeur.
	 * Elementor 4.4 (editor-canvas, useElementsDom) relit tout l'arbre des éléments à chaque élément affiché et,
	 * pour chacun, appelle elementor.getContainer( id ), qui parcourt toute la page : environ 1 million de
	 * recherches pour l'accueil (892 éléments), 30 s sur 50 s d'ouverture. On garde le conteneur trouvé pour
	 * chaque id ; il resert tant que sa vue existe et que la page affichée est la même, sinon Elementor cherche
	 * comme d'habitude. Vérifié : mêmes conteneurs qu'Elementor après duplication, suppression, déplacement,
	 * copier-coller, annulation, réglages, enregistrement.
	 */
	function memoriserConteneurs() {
		var ed = window.elementor;
		var original, memoire, apercu = null;

		if ( ! ed || typeof ed.getContainer !== 'function' || typeof window.Map !== 'function' ) {
			return false;
		}
		if ( ed.rlConteneurs ) {
			return true;
		}

		original = ed.getContainer;
		memoire  = new window.Map();

		ed.getContainer = function ( id ) {
			var vue, c, v, detruite, r;

			if ( typeof id !== 'string' || 'document' === id || typeof ed.getPreviewView !== 'function' ) {
				return original.apply( ed, arguments );
			}
			vue = ed.getPreviewView();
			if ( vue !== apercu ) {
				memoire.clear();
				apercu = vue;
			}
			c = memoire.get( id );
			v = c && c.view;
			if ( v && c.id === id ) {
				detruite = typeof v.isDestroyed === 'function' ? v.isDestroyed() : v.isDestroyed;
				if ( ! detruite ) {
					return c;
				}
			}
			r = original.apply( ed, arguments );
			if ( r ) {
				memoire.set( id, r );
			} else {
				memoire.delete( id );
			}
			return r;
		};
		ed.rlConteneurs = true;
		return true;
	}

	( function attendre( essais ) {
		if ( ! memoriserConteneurs() && essais > 0 ) {
			window.setTimeout( function () {
				attendre( essais - 1 );
			}, 10 );
		}
	}( 6000 ) );

	window.addEventListener( 'elementor/global-styles/imported', function () {
		// Elementor réinitialise sa liste de classes juste après l'insertion : on recharge ensuite.
		window.setTimeout( function () {
			charger( 10 );
		}, 800 );
		window.setTimeout( function () {
			charger( 10 );
		}, 2500 );
	} );

	window.addEventListener( 'elementor/init', function () {
		window.setTimeout( function () {
			charger( 20 );
		}, 1500 );
	} );

	charger( 40 );
}() );
