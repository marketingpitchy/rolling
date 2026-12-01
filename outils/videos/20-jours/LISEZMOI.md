# Vidéo « 20 jours pour sortir un site »

Vidéo LinkedIn 1080 × 1350, 30 i/s, 18 s. Rendue image par image depuis `video.html`
(fonction `rendre(t)`, déterministe), puis encodée par ffmpeg.

## Scènes (video.html)

- 0 à 1,8 s : ouverture cinéma (bandes noires, logo négatif, règle + tête de lecture rouge).
- S1 0 à 5 s : 00:01 « Lancement », chiffres en verre jusqu'à 20, frise 3 clips, note « le 24, c'est en ligne ! ».
- S2 5 à 9,6 s : 00:02 « La méthode », écran en verre avec les captures du site, 3 pastilles.
- S3 9,6 à 14,3 s (sombre) : 00:03 « Depuis octobre », 5 lignes (articles, guides, REX, témoignages, réalisations).
- S4 14,3 à 18 s : pastille, logo, « Le meilleur de l'humain. Le meilleur de l'IA. », souligné, bouton agence-rolling.fr.

## Fichiers nécessaires (hors git)

Le kit de la charte, décompressé ici, un dossier par zip (même nom que le zip) :

- `charte/logos-rolling/` (logos-rolling.zip)
- `charte/chiffres-verre/` (chiffres-verre.zip)
- `charte/fonds/` (fonds.zip)
- `charte/annotations-fleches/` (annotations-fleches.zip)

Captures du site : `node capture-site.js` (agence-rolling.fr, bandeau cookies refusé, icône Ally masquée)
⇒ `site-hero.png`, `site-realisations.png`, `site-guides.png`, `site-agence.png`.
Polices : `theme/rolling/assets/fonts/` (dans git).

## Rendu

```bash
node rendu.js apercu
```

```bash
node rendu.js video
```

```bash
ffmpeg -y -framerate 30 -i images/f%04d.png -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart rolling-20-jours.mp4
```

Logo animé de la charte (« Mouvement et accessibilité ») : le » de fermeture devient ▶▶, puis un coup d'avance
rapide. Les fichiers d'animation du kit ne sont pas fournis ici : à recréer à partir de `rolling-logo-couleur.svg`
(logos-rolling.zip).
