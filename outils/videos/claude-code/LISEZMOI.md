# Vidéo « Vous avez déjà testé Claude Code pour un site ? » (9:16)

1080 × 1920, 30 i/s, ~16,7 s. `modele.html` + `logo-chemins.json` (chemins de rolling-logo-couleur.svg) ⇒ `python3 -I gen.py` ⇒ `video.html`.

- Fond lavande, question en noir, centrée (66 px), tapée lettre par lettre avec un curseur fin (style validé par la cliente), puis fondu.
- Réponse tapée en violet : « Nous, oui. / Pour notre propre site. », puis 3 pastilles en verre : « Claude Code pour créer le site. »,
  « WordPress pour un SEO béton. » (point violet = IA), « Notre équipe pour tout orchestrer. » (point pêche = humain).
- Logo animé comme la vidéo de la charte « Récit logo » : curseur qui clignote, « rolling tapé lettre par lettre,
  » qui arrive (gris puis noir), recul, » devient ▶▶ en dégradé, coup d'avance (+16) puis retour en place.
- Puis pastille, « Le meilleur de l'humain. Le meilleur de l'IA. », souligné manuscrit, bouton agence-rolling.fr.

Fichiers hors git : `../20-jours/charte/` (fonds, annotations-fleches), polices du thème (dans git).

```bash
python3 -I gen.py && node rendu.js video
```

```bash
ffmpeg -y -framerate 30 -i images/f%04d.png -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart rolling-claude-code-9x16.mp4
```
