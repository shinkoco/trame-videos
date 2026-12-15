# TRAME : runbook de la tâche quotidienne

Chaîne : Trame (histoires vraies, ≥ 60 s, voix clonée de Mathieu, images Midjourney de Mathieu). Réponse finale = UNE ligne « TRAME : OK ». En cas de blocage seulement : 2-3 phrases en français (quoi + ce que Mathieu doit faire).
Comptes Zernio (ne JAMAIS toucher aux autres) : TikTok `6b14370d9ce8f574021d1435` (@tamkoplay → @trame_fr), YouTube `6b1437210b7554c960f39a5d` (rushdocs → Trame).
**Garde-fou : ne rien publier avant le lundi 14/12/2026** (profils pas encore renommés). Avant, produire et préparer seulement (voix + vidéo), sans programmer.

## Choisir l'histoire du jour
1. `git pull`. Lire `histoires/ordre.txt` (un slug par ligne, ordre de publication).
2. Pour chaque slug, dans l'ordre : `histoires/<slug>/script.json` avec `status` ≠ `publie` ET `histoires/<slug>/images/1 … N` présents, OU directement dans `histoires/<slug>/` (racine, sans sous-dossier ; Mathieu les dépose parfois là : accepter les deux) (extension .png, .jpg, .jpeg ou .webp, mêmes numéros) (N = nombre de scènes). Prendre les 1 (puis 2 plus tard) premières histoires prêtes. Aucune prête → « TRAME : pas d'images, rien à publier ».

## Production
1. Environnement (session neuve) : `uv venv /tmp/qw && uv pip install --python /tmp/qw/bin/python qwen-tts faster-whisper soundfile` (le modèle Qwen/Qwen3-TTS-12Hz-0.6B-Base se télécharge seul ; pytorch.org est bloqué mais PyPI marche).
2. Voix : `/tmp/qw/bin/python tools/gen_voice.py <slug>` (≈ 12-15 min sur 2 CPU). Génère `build/<slug>/narration.wav`, `timing.json`, `words.json`.
3. Vidéo : `/tmp/qw/bin/python tools/build_video.py <slug>` (≈ 4 min) → `build/<slug>/video.mp4`.
4. Contrôle : `ffprobe` durée **entre 61 et 90 s** (sinon : ne pas publier, allonger le script), une planche de 6 images regardée (logo en haut à gauche, sous-titres complets, écran de fin).
5. Hébergement : branche orpheline `publish` (voir REPLIK RUNBOOK) avec `AAAA-MM-JJ/<slug>.mp4`, URL `https://raw.githubusercontent.com/shinkoco/trame-videos/publish/AAAA-MM-JJ/<slug>.mp4` (attendre 200).

## Publication (tout en automatique, jamais de brouillon)
- TikTok : 1 post programmé à l'**heure du jour** (table ci-dessous, Europe/Paris) (`call_tool posts_create_post`, scheduled_for + timezone ; `tiktok_settings` : draft false, privacyLevel PUBLIC_TO_EVERYONE, allowComment/Duet/Stitch true, contentPreviewConfirmed true, expressConsentGiven true). Légende = `caption` + hashtags du script.json. Jamais #fyp #pourtoi #viral #shorts. 3 à 5 hashtags spécifiques au sujet par vidéo.
- YouTube (Zernio) : 1 Short à l'heure TikTok **+10 min**, titre = `yt_title` (≤ 95 car.), description = caption + « Trame : des histoires bien réelles. Abonne-toi. » + hashtags, catégorie Éducation (27), public, non destiné aux enfants. En cas d'erreur de paramètres, `search_tools` « create post » pour les noms exacts.
- Avant d'envoyer : lister les posts du compte, jamais deux posts sur le même créneau. Vérifier le statut « scheduled ».
- Après : `status: "publie"` dans le script.json, ajouter la ligne dans `published.json` (date, slug, ids des posts), commit + push.

## Règles éditoriales (non négociables)
- Véracité : chaque fait vient d'une source citée dans `sources`. Aucun chiffre inventé.
- Narration : événement déclencheur, enjeu, retournement, conclusion.
- Originalité : pas d'anecdote déjà racontée partout sans angle neuf.
- La production automatique ne valide JAMAIS les faits à la place de la recherche : tout nouveau script est écrit avec des sources vérifiées.


## Heures de publication (tournantes, basées sur l'analyse Zernio du 09/12/2026)
Heure Europe/Paris, TikTok ; YouTube = +10 min. Une heure différente selon le jour pour capter plusieurs moments d'audience.

| Jour | TikTok |
|---|---|
| Lundi | 11:00 |
| Mardi | 18:00 |
| Mercredi | 18:00 |
| Jeudi | 20:00 |
| Vendredi | 12:00 |
| Samedi | 21:00 |
| Dimanche | 18:00 |

Si l'heure du jour est déjà passée au moment de programmer, publier au prochain créneau libre du jour (min. 15 min plus tard). Ne jamais programmer dans le passé.
Après 14 jours de vidéos Trame : relancer `analytics_get_best_time_to_post` sur tiktok trame_fr et youtube trame_fr (comptes Zernio), puis remplacer cette table par les créneaux qui marchent vraiment pour Trame, en gardant un jour d'exploration par semaine.

## Mise à jour du 14/12/2026 (soir) : zone sûre + voix
- `build_video.py` : logo, chiffres, sous-titres et écran de fin sont dessinés sur un calque réduit à 82 % depuis le centre (`SAFE_SCALE`, défaut 0.82) pour ne plus être coupés par l'interface TikTok / Shorts. Ne pas revenir à 1.0.
- Voix : égaliseur appliqué au montage (`VOICE_EQ` : coupe des graves sous 90 Hz, -4 dB vers 220 Hz, +4 dB vers 3,5 kHz, +2,5 dB vers 7,5 kHz), sortie audio 48 kHz stéréo (avant : 96 kHz mono créé par loudnorm, mal recompressé par TikTok = voix « synthétique »).

## Mémoire de la voix (15/12/2026)
`gen_voice.py` charge maintenant Qwen3-TTS en **bfloat16** par défaut (pic ≈ 4 Go au lieu de ≈ 6 Go : le float32 faisait tuer le processus sur 8 Go). Plus rapide (≈ 8 min). Toutes les phrases restent vérifiées par whisper (≥ 0,93). `TTS_DTYPE=fp32` pour revenir à l'ancien chargement. Lancer avec `setsid nohup`, pas en premier plan.
