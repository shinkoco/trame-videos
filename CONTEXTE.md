# TRAME : dossier de contexte (état au lundi 14/12/2026, 11:30)

À lire en premier dans toute nouvelle conversation sur TRAME. Réponses en français, courtes et lisibles sur téléphone.

## 1. Concept
- Chaîne **TRAME** : histoires vraies de business et d'insolite, en français, **sans visage**, TikTok + YouTube Shorts.
- Slogan : « Des histoires bien réelles. »
- Chaque vidéo dure **61 à 90 s** (minimum 60 s pour la monétisation). Voix = la voix clonée de Mathieu. Images = Midjourney, faites par Mathieu (8 par histoire).
- Remplace l'ancienne chaîne RUSH. Objectif : revenu long terme, tout automatique, zéro dépense.

## 2. Qui fait quoi
- **Mathieu** : génère les 8 images Midjourney de chaque histoire et les dépose dans `histoires/<slug>/images/1 … 8` (.png, .jpg, .jpeg ou .webp). Gère les profils (noms, avatar, bannière, bio).
- **Claude** : écrit les scripts (sources vérifiées), produit la voix, monte la vidéo, publie. Tâche planifiée quotidienne, aucune intervention manuelle.

## 3. Identité visuelle (finale, validée)
- Fond bleu marine **#101C3A**, texte crème **#F4E8D0**, accent orange **#EE491D**.
- Avatar : mot « Trame » en grand, centré, le T entier en orange, « rame » en crème, sans courbe. Fichier : `assets/avatar_trame_final.png`.
- Bannière YouTube : fond marine, logo (T orange) dans la zone de sécurité, slogan dessous, ligne orange en angles vifs (style graphique de courbe) en bas, **pas de lignes verticales**. Fichier : `assets/banniere_youtube_FINAL.png`.
- Dans les vidéos : le **logo reste BLANC** (Inter Display SemiBold, barre du T étendue), toujours au même endroit et à la même taille (80, 150 ; 230 px), sur toutes les images y compris l'écran de fin.
- **Écran de fin (5 s)** : dernière image de l'histoire (image 8) assombrie + pastille d'abonnement couleur d'accent + « Tu veux / la suite ? » + slogan. **Pas de noir et blanc** (Mathieu l'a refusé explicitement).
- Préférences design de Mathieu : plusieurs options avant de choisir, éléments alignés à GAUCHE (jamais centrés), polices propres et graphiques, sans fioritures.

## 4. Pipeline technique (dépôt `shinkoco/trame-videos`)
- `tools/gen_voice.py <slug>` : voix Qwen3-TTS (modèle Qwen/Qwen3-TTS-12Hz-0.6B-Base), référence `assets/ref/ref10.wav` + `ref10.txt`, génération par morceaux, vérification faster-whisper. ≈ 12-15 min sur 2 CPU. Produit `build/<slug>/narration.wav`, `timing.json`, `words.json`.
- `tools/build_video.py <slug>` (≈ 4 min) : images PIL → ffmpeg 1080x1920 30 fps, Ken Burns, sous-titres Montserrat, barre de progression, logo blanc, écran de fin 5 s, loudnorm I = -16. Test rapide : `build_video.py <slug> test <début> <fin>`.
- `tools/stat_anim.py` : blocs de chiffres animés. Style **D** (compteur + courbe en angles) et **E** (compteur + anneau de progression) choisis automatiquement (E pour pourcentages, années à 4 chiffres, nombres à 1-2 chiffres ; D sinon ; tendance « baisse » si le libellé contient FAILLITE/PERTE/DÉFICIT/DETTE/ÉCHEC/FERMETURE…). Variable `STAT_STYLE` (défaut `auto`) ; styles A, B, C, F disponibles. Chaque entrée de stats : [chiffre, libellé, début, fin] avec 5e élément (tendance) et 6e (style) facultatifs.
- `tools/end_screen.py` : écran de fin. `tools/new_story.py` : crée une histoire (script.json + dossier images).
- Environnement d'une session neuve : `uv venv /tmp/qw && uv pip install --python /tmp/qw/bin/python qwen-tts faster-whisper soundfile`. Le shell n'a accès qu'à PyPI et GitHub.
- Hébergement des vidéos : branche orpheline `publish`, `AAAA-MM-JJ/<slug>.mp4`, URL raw GitHub (attendre un 200 avant de programmer).
- Contrôle qualité avant publication : durée 61-90 s, planche de 6 images (logo en haut à gauche, sous-titres complets, écran de fin).

## 4 bis. Structure d'un script.json
`slug, title, accent (couleur de la marque), recolor_orange_to_red, scenes[{spoken, display, stats}], sources[], caption, hashtags[3-5], yt_title (≤ 95 car.), status, midjourney{theme, prompts[8]}, hook_v2`.
- `spoken` = texte lu (chiffres écrits en toutes lettres), `display` = texte affiché (chiffres normaux).
- `status` : `images-a-faire` → `publie` (la tâche passe à `publie` après programmation).
- Règle éditoriale non négociable : chaque fait vient d'une source citée. Aucun chiffre inventé. Narration : événement déclencheur, enjeu, retournement, conclusion.
- **Accroches v2** : la 1re phrase de 17 histoires (toutes sauf Netflix et Quibi) commence par une accroche de curiosité (conseil d'un créateur : l'algorithme teste ~100 spectateurs, l'accroche prime). À comparer avec Netflix/Quibi dans les chiffres.

## 5. Midjourney (images)
- Suffixe de chaque prompt : « retro screenprint poster illustration, flat geometric vector shapes, mostly deep navy blue and cream palette, with only small touches of <nom de couleur> as an accent color (about 10% of the image), subtle paper grain, bold simple composition, no text, vertical 9:16 » + `--ar 9:16`.
- Prompts de scène **en anglais**, sans noms de personnes réelles. L'accent doit rester ~10 % (une version à accent dominant donnait des images presque toutes vertes).
- Chaque dossier d'histoire contient `prompts_midjourney.txt` : 8 prompts numérotés, prêts à coller. `STYLE.md` résume la règle.

## 6. Les 19 histoires (ordre de publication, `histoires/ordre.txt`)
Chaque histoire : 8 scènes. Couleur d'accent entre parenthèses.
1. netflix-blockbuster (#E50914) : **PUBLIÉE le 14/12** (script allongé à 64,7 s). Images : 8/8.
2. kodak-appareil-numerique (#F7B500) : images 0/8
3. new-coke (#E4002B) : 0/8
4. nokia-iphone (#00A6E5) : 0/8
5. xerox-apple-souris (#D12027) : 0/8
6. quibi (#FF3D7F) : 0/8
7. atari-et (#EE491D) : 0/8
8. pets-com (#FF8A00)
9. yahoo-microsoft (#8A3FFC)
10. lego-sauvetage-2004 (#00B140)
11. pepsi-flotte-sovietique (#2EC4B6)
12. apple-microsoft-1997 (#A3E635)
13. post-it (#FFE14D)
14. intel-pentium (#6C8CFF)
15. bitcoin-pizza (#F7931A)
16. ford-edsel (#FF5A5F)
17. juicero (#3DDC97)
18. myspace (#B5179E)
19. nintendo-cartes (#E60012)
Titres YouTube : voir `yt_title` dans chaque `script.json`. Mathieu peut ajouter d'autres histoires (Claude en prépare 10 à 20 d'avance à sa demande, avec sources vérifiées).

## 7. Publication automatique
- **Tâche planifiée** « TRAME : production et publication quotidienne » (id `trig_01VCzwhdXYWwwZNDhD9u5MBb`), tous les jours à **08:17 Europe/Paris**, session neuve, approbations automatiques. Réponse finale = UNE ligne « TRAME : OK » (ou 2-3 phrases en cas de blocage). Notification push active.
- **Choix de l'histoire** : première de `ordre.txt` avec `status` ≠ `publie` ET toutes les images présentes. **Aucune prête → « TRAME : pas d'images, rien à publier ».**
- **Comptes Zernio** (ne JAMAIS toucher aux autres) : TikTok `6b14370d9ce8f574021d1435`, YouTube `6b1437210b7554c960f39a5d`. Le renommage des profils ne change pas ces identifiants.
- TikTok : post programmé, `draft false`, PUBLIC_TO_EVERYONE, commentaires/duo/stitch autorisés, légende = `caption` + 3 à 5 hashtags spécifiques (jamais #fyp #pourtoi #viral #shorts). YouTube : Short à l'heure TikTok + 10 min, titre = `yt_title`, catégorie Éducation, public, non destiné aux enfants.
- **Tableau des heures (Paris, TikTok)** d'après l'analyse Zernio du 09/12 : Lun 11:00, Mar 18:00, Mer 18:00, Jeu 20:00, Ven 12:00, Sam 21:00, Dim 18:00. Après 14 jours de vidéos : relancer `analytics_get_best_time_to_post` et remplacer le tableau (garder un jour d'exploration par semaine).
- Après chaque publication : `status: "publie"` dans le script.json, ligne dans `published.json`, commit + push.

## 8. État au 14/12/2026
- **Première vidéo (Netflix / Blockbuster)** : produite ce matin (64,7 s), **programmée aujourd'hui** : TikTok 18:00 (post `6b1fa0a829c3f57a742645d2`), YouTube 18:10 (post `6b1fa0a9ac69496d4b717f78`). Légende TikTok : « Netflix a proposé de se vendre à Blockbuster pour 50 millions. La réponse a coûté un empire. »
- **Noms de profils** : TikTok = `@trame_offfiel` (faute de frappe de Mathieu ; TikTok bloque tout changement avant le **13/01/2027**, puis passer à `trame_officiel`, libre sur TikTok et YouTube). `trame_fr` est pris sur TikTok. YouTube = `@trame_fr`. Nom affiché partout : « TRAME | Histoires vraies ». Ne pas multiplier les changements de nom YouTube.
- La bio, la description de chaîne et les mots-clés ont été rédigés avec Mathieu avant le lancement (dans l'ancienne conversation, à redemander si besoin). Avatar et bannière envoyés à Mathieu.

## 9. À FAIRE / points d'attention
1. **URGENT : plus aucune histoire n'a d'images à part Netflix.** Sans images pour Kodak (ou la suivante dans l'ordre), la tâche de demain 08:17 répondra « pas d'images, rien à publier ». Mathieu doit déposer les images 1 à 8 d'au moins une histoire avant 08:17 pour avoir une vidéo chaque jour.
2. **Heures alignées (14/12 midi)** : le texte de la tâche planifiée suit maintenant le tableau des heures du RUNBOOK (TikTok à l'heure du jour de la semaine, YouTube +10 min ; si l'heure est passée, prochain créneau libre d'au moins 15 min). Aujourd'hui lundi, la vidéo reste à 18:00 car 11:00 était déjà passé.
3. Demain : regarder comment la 1re vidéo a démarré (vues, rétention).
4. Après 14 jours : analyse des chiffres (heures, accroches v2 contre Netflix/Quibi), nouvelle table d'heures.
5. Tester la génération complète de la voix sur d'autres histoires dès que des images existent (temps ~ 15 min, jamais testé que sur Netflix).
6. À faire plus tard : ajouter TRAME au hub studiomgi (dossier `hub/` vide) ; aligner d'autres éléments vidéo sur la palette finale seulement si Mathieu le demande (le logo reste blanc).
7. **L'API Zernio v1 (celle de ces outils) cessera d'être supportée le 07/03/2027** : prévoir la migration vers la v2 (`https://mcp.zernio.com/v2/mcp`) avant cette date.
8. Paramètres YouTube via Zernio : à vérifier sur la 1re vidéo publiée (titre, catégorie, playlist).

## 10. Règles permanentes
- Réponses en français. Tout en automatique, jamais de brouillon (Kess Quiz seul est en brouillons, hors TRAME).
- **Ne jamais toucher aux autres chaînes** : TELLR, Partners in Vice (PIV), REPLIK, LOOPR (@drmetrix), RUSH, Kess Quiz, ni à leurs comptes Zernio/Buffer ni à leurs dépôts. Le compte @drmetrix sert à un autre projet (TikTok Shop high-tech, autre conversation).
- Zéro dépense. Idée « chaîne de réaction avec visage cloné » écartée (coûts, droits, effet artificiel).
- Hors TRAME : un projet TikTok Shop high-tech sans visage est mené dans une autre conversation.


## 10. MISE À JOUR 14/12 (14 h) : PUBLICATION VIA BUFFER (remplace Zernio pour TRAME)
- TRAME est publiée par **Buffer** (plan gratuit, org 6afa0ec6b734c24f5af94d04), plus par Zernio. Les comptes Zernio TRAME sont déconnectés.
- Canaux Buffer : TikTok `trame_offfiel` = 6b1fcc15ce80d47a49ade756 ; YouTube TRAME = 6b1fe5d4ce80d47a49af3608 (peut encore s'afficher « RUSH | Reportages & Immersions » dans Buffer, ancien nom). Ne jamais utiliser le canal PIV (6afa0f34ece6dfde5fd78fb8).
- Méthode : upload_asset (URL raw GitHub de la branche publish) puis create_post customScheduled, schedulingType automatic, isAiGenerated true ; YouTube = Short, catégorie 27, public, madeForKids false.
- Limite du plan gratuit : 10 posts programmés par chaîne, donc ne programmer que la vidéo du jour.
- Vidéo Netflix du 14/12 reprogrammée sur Buffer : TikTok 18:00, YouTube 18:10 (post Buffer TikTok 6b1fe89f6e60705da4119436, YouTube 6b1fe8ab8c53657068300d50). Anciens posts Zernio annulés/supprimés.
- La tâche planifiée trig_01VCzwhdXYWwwZNDhD9u5MBb a été mise à jour : sa consigne Buffer prime sur le RUNBOOK (qui parle encore de Zernio).
- Bios, avatar et bannière mis à jour par Mathieu le 14/12 (TikTok : « Des histoires bien réelles. Business, échecs, coups de génie. »).
