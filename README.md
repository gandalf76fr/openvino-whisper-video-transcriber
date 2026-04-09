# OpenVINO Whisper Video Transcriber

Script local de transcription vidéo/audio pour Windows, basé sur **OpenVINO GenAI** et des modèles **Whisper exportés pour OpenVINO**.

Le projet a été conçu pour rester simple à utiliser, mais suffisamment propre pour être publié sur GitHub, relu, modifié et compris facilement.

## Ce que fait le projet

Le script permet de :

- choisir un fichier source vidéo ou audio ;
- extraire automatiquement l'audio avec `ffmpeg` ;
- convertir l'audio en **WAV 16 kHz mono** ;
- choisir un modèle Whisper OpenVINO déjà présent localement ;
- choisir le device OpenVINO : **GPU**, **NPU** ou **CPU** ;
- découper ou non l'audio en segments de 15 minutes ;
- générer un fichier texte de transcription ;
- générer un fichier log avec les durées principales ;
- nettoyer automatiquement les fichiers temporaires.

## Objectif du dépôt

Ce dépôt vise à fournir un **outil local simple et pédagogique**, et non une application industrielle complète.

Le code est abondamment commenté pour qu'une personne débutante ou intermédiaire puisse :

- comprendre la logique générale ;
- modifier le comportement ;
- l'adapter à sa propre machine ;
- s'en servir comme base d'apprentissage autour de Python, Windows batch, OpenVINO et Whisper.

## Confidentialité et sécurité

Le dépôt a été préparé pour **ne contenir aucune information privée ou sensible** :

- aucun chemin personnel codé en dur ;
- aucun identifiant Hugging Face ;
- aucun modèle binaire ;
- aucun environnement virtuel ;
- aucun fichier audio/vidéo de test ;
- aucune transcription privée ;
- aucun log de machine personnelle.

## Arborescence recommandée

```text
openvino-whisper-video-transcriber/
├── video_transcription.bat
├── video_transcription.py
├── requirements.txt
├── .gitignore
├── LICENSE
├── README.md
├── INSTALLATION_DEBUTANT.md
└── ov_models/
    ├── whisper-base-int8-ov/
    ├── whisper-small-int8-ov/
    └── whisper-base-fp16-ov/
```

Le dossier `ov_models` n'est **pas versionné**. Il doit être créé localement.

## Installation

Pour une installation détaillée, progressive et pensée pour un débutant Windows, lis d'abord :

- **`INSTALLATION_DEBUTANT.md`**

Ce guide explique pas à pas :

- l'installation de Python ;
- la création d'un environnement virtuel ;
- l'installation de `ffmpeg` et son ajout au `PATH` ;
- l'installation des dépendances Python ;
- le téléchargement des modèles Whisper OpenVINO ;
- les vérifications à faire avant le premier lancement.

## Prérequis

- Windows 10 ou 11
- Python 3.10+ recommandé
- `ffmpeg` disponible dans le `PATH`
- dépendances Python installées
- un ou plusieurs modèles Whisper OpenVINO téléchargés localement

## Utilisation

### Lancement simple

Double-cliquer sur :

```text
video_transcription.bat
```

ou lancer depuis une invite de commandes :

```bat
video_transcription.bat
```

### Comportement

Le script demande successivement :

- le chemin du fichier source ;
- le dossier de sortie ;
- le nom du fichier final ;
- le modèle à utiliser ;
- le device OpenVINO ;
- le découpage ou non en segments de 15 minutes.

## Fichiers générés

Le script produit :

- `nom_choisi.txt` : la transcription finale ;
- `nom_choisi_log.txt` : un log texte simple ;
- un dossier temporaire `_ov_temp`, supprimé automatiquement en fin de traitement.

## À propos des modèles

### `whisper-base-int8-ov`

- généralement le plus rapide ;
- bon choix pour des traitements en masse ;
- qualité correcte mais plus brute.

### `whisper-small-int8-ov`

- souvent un meilleur compromis qualité / vitesse ;
- utile pour des cours ou contenus techniques à relire ensuite.

### `whisper-base-fp16-ov`

- même famille que `base`, mais avec une précision numérique différente ;
- peut être intéressant à comparer selon la machine et le type d'audio.

## Limitations connues

- pas de barre de progression réelle sur une transcription monobloc ;
- pas de téléchargement automatique des modèles ;
- pas d'interface graphique ;
- dépend de `ffmpeg` installé séparément ;
- dépend d'OpenVINO GenAI et de la compatibilité matérielle locale.

## Publication GitHub : recommandations

Ce dépôt est prévu pour être partagé publiquement, mais il est recommandé de **ne pas publier** :

- `ov_models/`
- `ov_whisper_env/`
- tes fichiers vidéo/audio
- tes transcriptions générées
- tes logs de test personnels
- tes tokens Hugging Face

Le fichier `.gitignore` fourni aide à éviter ces erreurs.

## Licence

Licence MIT.
