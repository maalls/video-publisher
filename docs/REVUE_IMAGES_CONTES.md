# Relecture des images clés avant animation

Pour Les 1001 Contes, dès le conte 31. La relecture des images et du texte ne vaut ni validation du montage final ni autorisation de publication.

1. Préparer le découpage et valider l'accroche. Produire les références et images uniquement : `PYTHONPATH=src python scripts/tales/launcher.py run DIR --only references,images`.
2. Examiner les images et leur correspondance avec le texte. Générer la fiche privée Shiro Kuro : `PYTHONPATH=src python scripts/feedback/review_stills.py DIR prepare --version 1`. La fiche utilise les indices de phrases de `conte.json` et présente l'image, le numéro de plan et le texte correspondant. Elle n'a pas de vidéo. Conserver son URL dans le suivi.
3. Après accord explicite de Malo sur cette version, l'enregistrer avec `PYTHONPATH=src python scripts/feedback/review_stills.py DIR approve --review-sha256 SHA --evidence 'date, accord et référence du message'`. Un projet sans accord ou dont les images ou le script ont changé est bloqué avant animation et montage. Pour une retouche, refaire seulement les images touchées puis créer une nouvelle version de review et recueillir un nouvel accord.
4. Poursuivre l'animation et le montage. Le choix de musique reste un accord séparé par épisode. Soumettre le master final à sa propre revue avant de publier. Pour garder la fiche d'images et ses retours, déposer le premier master dans la prochaine version de review, pas à la place de v1.

Le verrou du lanceur s'applique aux identifiants `conte31-…` et suivants, ou à tout conte dont `stills_review_required` est vrai. Il contrôle le SHA du scénario, du découpage, des références et de toutes les images sélectionnées. Les révisions d'épisodes antérieurs continuent de suivre leur état de validation existant.
