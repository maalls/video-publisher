# Lanceur unique des contes animés

Un conte = un fichier `conte.json` (exemple réel et complet : `docs/conte.example.json`). Plus de scripts `conteNN-*.py` à réécrire.

## Utilisation
```
cd /home/instinct/video-publisher
python3 scripts/tales/launcher.py check var/project/tales/productions/<id>          # valide conte.json
python3 scripts/tales/launcher.py run   var/project/tales/productions/<id> --dry-run # workflows construits, rien lancé
python3 scripts/tales/launcher.py run   var/project/tales/productions/<id> --version v1
python3 scripts/tales/launcher.py run   ... --redo 05-ravi          # nouvelle variante d'un plan (image + animation)
python3 scripts/tales/launcher.py approve ... --evidence "Malo 19:40: 'ok on publie'"   # après sa relecture
python3 scripts/tales/publish_conte.py  ... --at 2026-11-24T19:00                        # plan seulement
python3 scripts/tales/publish_conte.py  ... --at ... --execute --go-evidence "..."       # après son go explicite
python3 scripts/tales/publish_conte.py  ... --cleanup                                    # serveur/tunnel temporaires
```
Les longues commandes se lancent en arrière-plan (`nohup ... < /dev/null &`), comme avant.

## Étapes (dans l'ordre) et scripts
| Étape | Ce qui se passe | Script |
|---|---|---|
| check | `conte.json` complet, plans qui couvrent toutes les phrases, références connues, musique présente | `launcher.py` |
| voix | écrit `narration.json`, vérifie `voix/voix-NN.wav`. La voix (Gemini TTS Sadaltager) n'est pas générée par le lanceur : il s'arrête proprement si elle manque | `launcher.py` |
| split | découpe en phrases | `split_narration.py` |
| references | une candidate par référence (ComfyUI, Qwen-Image-Edit), choix dans `references-chosen.json` (1re par défaut, modifiable avant `images`) | `launcher.py`, `comfy_client.py` |
| images | une image par plan, avec la référence | idem |
| animations | une animation par plan (Wan 2.2 TI2V 5B), modèle de workflow `templates/wan22_i2v.workflow.json` | idem |
| sous-titres | Whisper medium (CPU) + alignement, 2 lignes max | `align_subtitles.py` |
| montage | ffmpeg : segments, fondus, sous-titres incrustés, musique, carte de fin voix + CTA | `montage_generic.py` |
| qc | contrôles automatiques (voir plus bas), planche contact | `launcher.py` |
| validation | **arrêt**. Écrit `awaiting-validation.json` (master + sha256). Malo relit | `launcher.py` |
| publication | seulement après `approve` puis `--execute --go-evidence` | `publish_conte.py` |

## Attente ComfyUI et chrono
- Chaque élément ComfyUI a un journal `*.receipt.json` : soumis une seule fois, jamais de double soumission, reprise après coupure. Le reçu contient `seconds` (durée mesurée).
- Attente : interrogation de `/history` toutes les 2 s (avant : 15 s). Ce n'est pas un événement WebSocket : la librairie n'est pas installée sur hipo. La précision est de 2 s.
- Chaque étape est chronométrée automatiquement (`steptimer.py` : `timing.jsonl`, `timing-recap.md`).

## Contrôle qualité automatique
Résolution 704x832, codecs h264+aac, durée 45 à 180 s, taille, sous-titres 2 lignes max et sans trou de plus de 4 s, audio audible, crédit musique renseigné, planche contact `planche-contact.jpg`. Il ne remplace pas la relecture (visages, cohérence des personnages, prononciation).

## Publication (`publish_conte.py`)
- Refuse sans `approved.json` valide (sha256 du master), si l'heure est passée, ou sans `--go-evidence`.
- Textes générés depuis `conte.json` : crédit musique, mention IA et licence CC BY 4.0 ajoutés automatiquement.
- YouTube : envoi privé + `publishAt`. Instagram : conteneur créé avant, publication à l'heure exacte. TikTok : brouillon dans la boîte de réception, à finaliser par Malo dans l'app.
- Correction du bug du 23/11 : le dossier des URL privées TikTok est maintenant `state/tiktok-private-pending` (variable `TIKTOK_PENDING_DIR`).

## Ce qui est testé et ce qui ne l'est pas
Testé (`tests/test_launcher.py`) : validation, dry-run sans appel ComfyUI, arrêt propre sans voix, soumission ComfyUI unique avec un faux serveur, variantes, garde-fous de publication.
Non testé de bout en bout : montage ffmpeg générique et publication réelle. Le montage reprend à l'identique la logique de `conte06-montage.py` ; la publication reprend les commandes qui ont servi au conte 6. Premier vrai test : le conte 7.

## Voix : Gemini TTS (étape voix)
- Identifiants par défaut : `var/project/tales/private/tts-service-account.json` (compte de service Google), propriétaire `instinct`, 600, dossier 700, hors Git (`/var/` ignoré). Le lanceur refuse un fichier trop ouvert ou d'un autre propriétaire. Variante : un fichier `{"api_key": "..."}` indiqué par `GEMINI_TTS_KEY_FILE` (API Gemini, modèle `gemini-3.8-flash-tts`).
- Si `voix/voix-NN.wav` manque, le lanceur fait UNE prise : Cloud Text-to-Speech, modèle `gemini-2.5-flash-tts` (les modèles Gemini 3.8 ne sont pas disponibles via cette API, selon la doc Google), voix Sadaltager fr-FR, style = `narration.voice_instructions` (lent, pauses) dans le champ `prompt`. Puis `cut_take.py` (Whisper) la coupe en un fichier par segment. Texte limité à 4000 octets. Coût estimé ~0,03 $ par conte. Sans identifiants exploitables, arrêt propre.
- Les secrets ne sont jamais affichés ni écrits dans un log, un journal ou une URL.
- Non testé avec la vraie API : l'API Cloud Text-to-Speech doit être activée sur le projet et le compte de service autorisé. Appel construit d'après la doc Google, testé avec des doubles.

## Regle des plans courts et animations legeres (26/11, retour de Malo sur le conte 11)
- Un plan couvre 1 a 2 phrases au maximum (une phrase dure ~5 s). `check` refuse un plan plus long, sauf `"allow_long_plans": true` dans conte.json (anciens contes).
- Raison: l'animation Wan fait 5 s (121 images) et le montage l'etire a la duree de la narration. Un plan de 3 phrases (15 a 20 s) est etire 3 a 4 fois, d'ou les defauts. Avec 1 a 2 phrases l'etirement reste proche de 1.
- Mouvement `motion`: un seul petit geste lent (respiration, cligner, cheveux ou tissu, lumiere). Pas d'action large (lancer, tirer, courir). Le lanceur ajoute cette consigne et un negatif contre les mouvements rapides.
- Plans sans personnage (paysage, soleil) acceptes pour couper les scenes d'action. Un seul personnage par plan.

## Un seul sujet unique par image (26/11, conte 11: deux soleils)
- Quand un personnage/objet a une reference avec un visage (ex. le soleil), il ne doit pas apparaitre sous une autre forme dans les autres plans (sinon: un soleil a visage et un soleil normal, soit deux soleils).
- Dans `conte.json`, ajouter a la reference `"unique_subject": "sun"`. `check` refuse alors tout plan d'une AUTRE reference dont l'image ou le mouvement contient ce mot, sauf si le prompt image dit "the sun is not visible". Les plans de la reference elle-meme montrent le sujet, une seule fois ("no other sun").

## Accroche (regle du 28/11, retour de Malo sur le conte 12)
- La premiere phrase (`narration.opening_question`, plan 1) est une QUESTION GENERALE sur la morale du conte, de portee universelle (la vie, la force, l intelligence, la patience...). Elle doit exciter la curiosite et donner envie de connaitre la fin.
- Jamais une scene, un lieu, un objet ou un personnage du conte (pas de troll, pont, soleil...). Pas une replique. Exemples de forme : "Dans la vie, vaut-il mieux etre fort ou etre malin ?".
- Plan 1 (mis a jour le 29/11, retour de Malo sur le conte 13): c est une accroche tres soignee, avec un personnage du conte bien visible et en mouvement, qui pose la question philosophique. Remplace l ancienne consigne "image neutre sans personnage" (le controle de coherence exige d ailleurs un personnage au plan 1).
- Une seule phrase courte (le decoupage en phrases coupe apres ? ! . suivi d une espace). La morale est nommee dans la legende de publication et l accroche y repond.
- Regle documentaire : `check` ne peut pas la verifier automatiquement.

## Controle de coherence (avant la voix)
`scripts/tales/coherence.py` est appele par `check` et `run` (texte et plans seulement, aucun appel TTS). Il bloque si: une replique du troll n\x27a pas de menace; une reponse "Attends mon frere" n\x27est pas precedee d\x27une menace ni ne se presente; "Alors passe" n\x27est pas precede de l\x27annonce d\x27un plus gros; plan 1 sans personnage ou moins de 60 % de plans avec personnage; fin sans morale ou en "pif paf pouf"; plans qui ne couvrent pas les phrases. Desactiver: `"coherence": false` dans conte.json. Plans multi-personnages: champ `"refs": ["petit","moyen","gros"]` (1 a 3 references, une image 3 refs prend ~9 min au lieu de ~4).

## Mouvement minimum par plan, premier plan prioritaire (regle du 29/11, retour de Malo sur le conte 13)
- Constat mesure sur le conte 13: 8 clips sur 22 etaient quasi fixes (YDIF moyen 0,09 a 0,19), la cause etant la consigne "Camera still, very light motion only".
- Par defaut (`motion_level` "lively"): consigne de mouvement franc (un geste visible du personnage, mouvement secondaire, lent mouvement de camera). `"motion_level": "calm"` (conte ou plan) garde l ancienne consigne.
- Apres chaque clip, le lanceur mesure le mouvement (YDIF moyen, ffmpeg signalstats) et l ecrit dans `motion-report.json`. Minimum 0,5 par plan, 1,0 pour les 3 premiers plans. Sous le seuil: le clip est refait UNE fois (graine differente, mouvement renforce, +~3 min 14). Si c est encore insuffisant, le plan reste signale dans le rapport pour decision humaine.
- Premier plan prioritaire: generer 3 candidats d image (`--redo p01` par candidat) et choisir a l oeil avant de lancer les animations; verifier aussi le premier clip a l oeil.
- Limite honnete: plus de mouvement augmente le risque de deformations (Wan 2.2 5B, 5 s, 24 i/s). On obtient du mouvement, pas de l action large.

## Prompts litteraux, aucune metaphore (06/12, regle de Malo)

- Les prompts image/motion decrivent SEULEMENT ce qu'on doit voir, litteralement. Aucun mot ambigu ou metaphorique repris de la narration : le modele le dessine au pied de la lettre (ex. "queue comme un parachute" dans le texte -> un vrai parachute harnache a l'image si "parachute" reste dans le prompt).
- Controle automatique : `coherence.py` R10 bloque `check` et `run` si un prompt contient un mot de `scripts/tales/risky_words.json`. Ajouter un mot a la liste quand un nouveau cas apparait. Derogation si l'objet doit vraiment apparaitre : `"allow_risky": ["mot"]` dans le plan.
