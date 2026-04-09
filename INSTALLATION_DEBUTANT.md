# Installation débutant - OpenVINO Whisper Video Transcriber

Ce guide explique **pas à pas** comment installer l'environnement nécessaire sous **Windows** pour utiliser ce projet.

L'objectif est d'obtenir une installation **simple, propre et reproductible**, même si tu débutes avec Python, les environnements virtuels, `ffmpeg`, OpenVINO et Hugging Face.

***

## 1. Ce que tu vas installer

À la fin de ce guide, tu auras :

-   Python installé ;
-   `ffmpeg` installé et visible dans le `PATH` ;
-   un environnement virtuel Python dédié au projet ;
-   les bibliothèques Python nécessaires ;
-   un ou plusieurs modèles Whisper OpenVINO téléchargés localement ;
-   un projet prêt à lancer avec `video_transcription.bat`.

***

## 2. Prérequis matériels et logiciels

### Système d'exploitation

Le projet a été pensé pour **Windows 10 ou Windows 11**.

### Python

Il est recommandé d'utiliser **Python 3.10 ou plus récent**.

### Matériel compatible OpenVINO

OpenVINO peut exécuter des modèles sur **CPU**, **GPU** et **NPU** selon le matériel disponible. Cela vaut pour le paquet Python OpenVINO lui-même. Le projet peut donc fonctionner sur CPU, et tirer parti d'un GPU ou d'un NPU Intel si ta machine est compatible.

### Compatibilité des modèles Whisper OpenVINO utilisés ici

Les modèles Whisper OpenVINO utilisés dans ce projet, comme `whisper-base-fp16-ov`, sont annoncés comme compatibles avec **OpenVINO 2025.2.0 ou plus récent**.

***

## 3. Préparer un dossier propre pour le projet

Choisis un dossier simple, par exemple :

```text
C:\Users\TonNom\Documents\openvino-whisper-video-transcriber
```

Place dedans le contenu du dépôt GitHub.

Tu dois obtenir une structure proche de celle-ci :

```text
openvino-whisper-video-transcriber/
├── video_transcription.bat
├── video_transcription.py
├── requirements.txt
├── README.md
├── INSTALLATION_DEBUTANT.md
└── ov_models/
```

Le dossier `ov_models` peut être vide au départ.

***

## 4. Installer Python

### Méthode simple

Télécharge Python depuis le site officiel, puis lance l'installation.

### Important pendant l'installation

Coche l'option qui ajoute Python au `PATH` si elle est proposée.

### Vérification

Ouvre une nouvelle invite de commandes `cmd` et teste :

```bat
python --version
```

Tu peux aussi tester :

```bat
py --version
```

Si l'une de ces commandes répond correctement, Python est installé.

***

## 5. Créer un environnement virtuel Python

Un **environnement virtuel** permet d'installer les dépendances du projet sans mélanger tous tes projets Python entre eux.

### Se placer dans le dossier du projet

Dans `cmd` :

```bat
cd /d C:\Users\TonNom\Documents\openvino-whisper-video-transcriber
```

### Créer l'environnement virtuel

```bat
python -m venv ov_whisper_env
```

### Activer l'environnement virtuel

```bat
ov_whisper_env\Scripts\activate
```

Quand l'environnement est activé, tu vois généralement son nom apparaître au début de la ligne de commande, par exemple :

```text
(ov_whisper_env) C:\Users\TonNom\Documents\openvino-whisper-video-transcriber>
```

***

## 6. Mettre à jour pip

Toujours dans l'environnement virtuel activé :

```bat
python -m pip install -U pip setuptools wheel
```

Cette étape évite beaucoup de problèmes d'installation.

***

## 7. Installer ffmpeg

### À quoi sert ffmpeg ici ?

Le script utilise `ffmpeg` pour :

-   extraire l'audio d'une vidéo ;
-   convertir l'audio au format **WAV 16 kHz mono** ;
-   découper éventuellement l'audio en segments.

Sans `ffmpeg`, le script ne peut pas préparer correctement l'audio pour Whisper.

### Où installer ffmpeg ?

Peu importe le dossier, du moment que tu sais où se trouve `ffmpeg.exe`.

Exemple courant :

```text
C:\ffmpeg\bin\ffmpeg.exe
```

Dans ce cas, le dossier à ajouter au `PATH` est :

```text
C:\ffmpeg\bin
```

### Ajouter ffmpeg au PATH sous Windows

Le plus simple est de l'ajouter au **PATH utilisateur**, pas forcément au PATH système.

Pourquoi ?

-   c'est suffisant pour un usage personnel ;
-   c'est moins risqué que de modifier le PATH global de toute la machine ;
-   cela évite d'impacter d'autres comptes Windows.

### Étapes

1.  Ouvre les **Variables d'environnement** de Windows.
2.  Dans **Variables utilisateur**, sélectionne `Path`.
3.  Clique sur **Modifier**.
4.  Ajoute le dossier contenant `ffmpeg.exe`, par exemple :

```text
C:\ffmpeg\bin
```

5.  Valide toutes les fenêtres.
6.  Ferme et rouvre l'invite de commandes.

### Vérification

Dans une nouvelle fenêtre `cmd` :

```bat
where ffmpeg
ffmpeg -version
```

Si `where ffmpeg` renvoie bien le chemin vers `ffmpeg.exe`, c'est bon.

***

## 8. Installer les dépendances Python du projet

### Ce que le projet utilise

Le projet repose notamment sur :

-   `openvino`
-   `openvino-genai`
-   `openvino-tokenizers`
-   `soundfile`
-   `huggingface_hub`

`openvino-tokenizers` est une extension OpenVINO dédiée à la tokenisation et à la détokenisation. La documentation indique qu'elle s'installe séparément avec `pip install openvino-tokenizers`. citeturn376819search2

### Installation simple depuis requirements.txt

Toujours dans le dossier du projet et dans le venv activé :

```bat
python -m pip install -r requirements.txt
```

### Installation manuelle si tu préfères voir chaque paquet

```bat
python -m pip install openvino>=2025.2.0
python -m pip install openvino-genai
python -m pip install openvino-tokenizers
python -m pip install soundfile
python -m pip install huggingface_hub
```

### Remarque sur OpenVINO GenAI

La documentation OpenVINO met en avant une installation OpenVINO / GenAI via pip, et la page du modèle `whisper-base-fp16-ov` montre aussi un exemple d'installation de `openvino`, `openvino-tokenizers` et `openvino-genai` pour exécuter Whisper avec OpenVINO GenAI.

***

## 9. Vérifier que les bibliothèques Python sont bien installées

Toujours dans le venv activé :

```bat
python -c "import openvino as ov; print(ov.__version__)"
python -c "import openvino_genai; print('openvino_genai OK')"
python -c "import soundfile; print('soundfile OK')"
python -c "import huggingface_hub; print('huggingface_hub OK')"
```

Si toutes ces commandes passent, l'environnement Python est correct.

***

## 10. Vérifier les devices OpenVINO disponibles

Tu peux tester si OpenVINO voit bien les devices disponibles sur ta machine :

```bat
python -c "import openvino as ov; core = ov.Core(); print(core.available_devices)"
```

Selon ton matériel, tu peux obtenir par exemple :

```text
['CPU', 'GPU']
```

ou :

```text
['CPU', 'GPU', 'NPU']
```

OpenVINO documente bien l'usage des devices CPU, GPU et NPU selon la plateforme.

***

## 11. Télécharger les modèles Whisper OpenVINO

Le script ne télécharge pas automatiquement les modèles. Tu dois les récupérer une fois et les stocker localement dans `ov_models`.

### Dossier recommandé

Depuis la racine du projet :

```text
ov_models\whisper-base-int8-ov
ov_models\whisper-small-int8-ov
ov_models\whisper-base-fp16-ov
```

### Pourquoi utiliser `max_workers=1` ?

Sur certaines machines ou connexions, les téléchargements multi-fichiers de Hugging Face peuvent échouer avec des erreurs du type `WinError 10054`. Limiter le téléchargement à **un seul worker** rend souvent l'opération plus fiable.

### Pourquoi utiliser `HF_HUB_DISABLE_XET=1` ?

Selon le contexte réseau, désactiver XET peut aussi aider à stabiliser les téléchargements depuis Hugging Face.

### Commandes recommandées

Avant les téléchargements :

```bat
set HF_HUB_DISABLE_XET=1
```

#### Télécharger `whisper-base-int8-ov`

```bat
python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='OpenVINO/whisper-base-int8-ov', local_dir=r'ov_models\whisper-base-int8-ov', max_workers=1)"
```

#### Télécharger `whisper-small-int8-ov`

```bat
python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='OpenVINO/whisper-small-int8-ov', local_dir=r'ov_models\whisper-small-int8-ov', max_workers=1)"
```

#### Télécharger `whisper-base-fp16-ov`

```bat
python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='OpenVINO/whisper-base-fp16-ov', local_dir=r'ov_models\whisper-base-fp16-ov', max_workers=1)"
```

Les pages Hugging Face des modèles OpenVINO Whisper confirment leur disponibilité et, pour `whisper-base-fp16-ov`, sa compatibilité avec OpenVINO 2025.2.0+. citeturn376819search1turn376819search3

### Vérifier qu'un modèle est bien téléchargé

Exemple :

```bat
dir ov_models\whisper-base-int8-ov
```

Tu dois voir plusieurs fichiers, notamment des `.xml` et des `.bin`.

***

## 12. Premier lancement du projet

Quand Python, `ffmpeg`, les dépendances et au moins un modèle sont installés, tu peux lancer le projet.

### Lancement depuis l'explorateur Windows

Double-clique sur :

```text
video_transcription.bat
```

### Lancement depuis une invite de commandes

```bat
cd /d C:\Users\TonNom\Documents\openvino-whisper-video-transcriber
ov_whisper_env\Scripts\activate
video_transcription.bat
```

***

## 13. Ce que le script te demandera

Le script te demande successivement :

1.  le chemin du fichier source vidéo ou audio ;
2.  le dossier de sortie ;
3.  le nom du fichier final ;
4.  le modèle à utiliser ;
5.  le device OpenVINO ;
6.  si tu veux ou non découper l'audio en segments de 15 minutes.

***

## 14. Premier test conseillé

Pour un premier essai simple, prends :

-   un fichier vidéo ou audio assez court ;
-   le modèle `whisper-base-int8-ov` ;
-   le device `GPU` si disponible, sinon `CPU` ;
-   **sans découpage**.

Pourquoi ce choix ?

-   `whisper-base-int8-ov` est souvent le plus rapide ;
-   il permet de vérifier rapidement que toute la chaîne fonctionne ;
-   tu pourras comparer ensuite avec `whisper-small-int8-ov` ou `whisper-base-fp16-ov`.

***

## 15. Fichiers générés

Le script produit :

-   `nom_choisi.txt` : la transcription finale ;
-   `nom_choisi_log.txt` : un petit log avec les durées principales ;
-   un dossier temporaire `_ov_temp`, normalement supprimé automatiquement à la fin.

***

## 16. Dépannage rapide

### Problème : `ffmpeg est introuvable dans le PATH`

Cause probable :

-   `ffmpeg` n'est pas installé ;
-   le mauvais dossier a été ajouté au `PATH` ;
-   la fenêtre `cmd` n'a pas été rouverte après modification du `PATH`.

Vérifie avec :

```bat
where ffmpeg
ffmpeg -version
```

### Problème : erreur `WinError 10054` pendant le téléchargement d'un modèle

Essaie :

```bat
set HF_HUB_DISABLE_XET=1
```

et garde :

```bat
max_workers=1
```

### Problème : `Empty weights data in bin file or bin file cannot be found`

Cause probable :

-   modèle téléchargé partiellement ;
-   dossier incomplet ;
-   fichier `.bin` manquant.

Solution :

1.  supprimer le dossier du modèle ;
2.  le retélécharger proprement ;
3.  vérifier qu'il contient bien les fichiers attendus.

### Problème : `pip.exe` bloqué par Device Guard

Dans ce cas, préfère :

```bat
python -m pip install ...
```

au lieu de lancer directement `pip.exe`.

***

## 17. Bonnes pratiques

-   garde un **environnement virtuel dédié** au projet ;
-   ne versionne pas `ov_models/` ;
-   ne versionne pas `ov_whisper_env/` ;
-   ne publie pas de tokens Hugging Face ;
-   ne publie pas tes transcriptions privées ;
-   teste d'abord avec un petit fichier avant de lancer une longue transcription.

***

## 18. Mise à jour de l'environnement plus tard

Quand tu voudras mettre à jour les dépendances :

```bat
ov_whisper_env\Scripts\activate
python -m pip install -U pip setuptools wheel
python -m pip install -r requirements.txt
```

Selon les évolutions d'OpenVINO, il peut être utile de recréer l'environnement virtuel proprement plutôt que d'accumuler trop de mises à jour successives.

***

## 19. Résumé ultra-court

Si tu veux la version la plus courte possible :

```bat
cd /d C:\Users\TonNom\Documents\openvino-whisper-video-transcriber
python -m venv ov_whisper_env
ov_whisper_env\Scripts\activate
python -m pip install -U pip setuptools wheel
python -m pip install -r requirements.txt
```

Puis :

-   installer `ffmpeg` ;
-   ajouter son dossier `bin` au `PATH utilisateur` ;
-   télécharger au moins `whisper-base-int8-ov` dans `ov_models` ;
-   lancer `video_transcription.bat`.

***

## 20. Ce guide et le README

-   `README.md` : vue d'ensemble rapide du projet
-   `INSTALLATION_DEBUTANT.md` : guide pas à pas d'installation et de prise en main

Si tu partages le dépôt sur GitHub, garde les deux :

-   le README pour présenter vite le projet ;
-   ce guide pour aider vraiment les débutants.
