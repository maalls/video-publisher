# Relecture des images clés avant animation

Pour Les 1001 Contes, dès le conte 31. La relecture des images et du texte ne vaut ni validation du montage final ni autorisation de publication.

1. Préparer le découpage et valider l'accroche. Produire les références et images uniquement : `PYTHONPATH=src python scripts/tales/launcher.py run DIR --only references,images`.
2. Examiner les images et leur correspondance avec le texte. Générer la fiche privée Shiro Kuro : `PYTHONPATH=src python scripts/feedback/review_stills.py DIR prepare --version 1`. La fiche utilise les indices de phrases de `conte.json` et présente l'image, le numéro de plan et le texte correspondant. Elle n'a pas de vidéo. Conserver son URL dans le suivi.
3. Après accord explicite de Malo sur cette version, l'enregistrer avec `PYTHONPATH=src python scripts/feedback/review_stills.py DIR approve --review-sha256 SHA --evidence 'date, accord et référence du message'`. Un projet sans accord ou dont les images ou le script ont changé est bloqué avant animation et montage. Pour une retouche, refaire seulement les images touchées puis créer une nouvelle version de review et recueillir un nouvel accord.
4. Poursuivre l'animation et le montage. Le choix de musique reste un accord séparé par épisode. Soumettre le master final à sa propre revue avant de publier. Pour garder la fiche d'images et ses retours, déposer le premier master dans la prochaine version de review, pas à la place de v1.

Le verrou du lanceur s'applique aux identifiants `conte31-…` et suivants, ou à tout conte dont `stills_review_required` est vrai. Il contrôle le SHA du scénario, du découpage, des références et de toutes les images sélectionnées. Les révisions d'épisodes antérieurs continuent de suivre leur état de validation existant.

## Fin du récit et rythme, pour les nouvelles productions

Au découpage, écrire l'accroche, les bascules de l'histoire, puis la chute et sa conséquence. Réserver une image à la résolution, avant une dernière image fixe pour la morale. La morale est un segment de voix distinct, bref et naturel, sans mot imposé ni titre incrusté. Le texte apparaît dans la fiche de revue pour que Malo puisse valider ce qui sera dit, pas dans la vidéo. La carte d'abonnement éventuelle est distincte de la morale.

- Marquer l'avant-dernier plan `story_role: resolution`. Marquer le dernier `story_role: moral`, `render: still` et `on_screen_text: false`. Réserver à ce dernier plan le dernier segment de narration (une ou deux phrases). Vérifier le texte contre la source et l'illustration contre la voix. Éviter d'inventer une résolution absente de la source.
- Pour cette série, à partir du conte 34, le contrôle refuse un dossier sans cette structure avant les références/images et avant la revue. La morale utilise le PNG approuvé sans appel à Wan ou à H3. Les sous-titres n'apparaissent plus dès que la diapo commence à entrer en fondu, y compris dans le projet éditable.
- Réécouter à vitesse normale l'accroche, la mise en place, la chute, la dernière image et le silence après la dernière phrase. La chute doit être comprise avant la morale ; la voix ne doit pas courir sur une coupe. Relire `story-pacing.json` (entrées des images, phrases, temps laissé après la voix), corriger les coupures qui mangent la chute ou l'air entre les phrases. Ne pas ramener les contes à une durée ou un débit identiques. Contrôler le master avec la voix et la dernière image, dont le début, le milieu et la fin, pour vérifier l'absence d'écrit.
