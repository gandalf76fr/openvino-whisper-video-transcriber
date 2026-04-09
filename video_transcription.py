#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
video_transcription.py

Script local de transcription video/audio pour Windows.

Fonctions principales :
- demander un fichier source ;
- extraire l'audio en WAV 16 kHz mono avec ffmpeg ;
- detecter les modeles OpenVINO disponibles localement ;
- laisser choisir un modele et un device (GPU / NPU / CPU) ;
- transcrire l'audio avec Whisper via OpenVINO GenAI ;
- decouper ou non en segments de 15 minutes ;
- produire :
    - un fichier texte de transcription ;
    - un fichier log ;
- nettoyer automatiquement les fichiers temporaires.

Le script est volontairement tres commente pour rester lisible
et modifiable facilement par une personne debutante.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Tuple

try:
    import soundfile as sf
except Exception as exc:
    print("[ERREUR] Impossible d'importer soundfile :", exc)
    print("Installe les dependances avec :")
    print("python -m pip install -r requirements.txt")
    sys.exit(1)

try:
    import openvino_genai as ov_genai
except Exception as exc:
    print("[ERREUR] Impossible d'importer openvino_genai :", exc)
    print("Installe les dependances avec :")
    print("python -m pip install -r requirements.txt")
    sys.exit(1)


# ---------------------------------------------------------------------------
# Configuration generale
# ---------------------------------------------------------------------------

# Dossier racine du projet : dossier contenant ce script Python.
PROJECT_DIR = Path(__file__).resolve().parent

# Dossier ou les modeles OpenVINO Whisper sont attendus.
MODEL_ROOT = PROJECT_DIR / "ov_models"

# Liste des modeles officiellement geres par ce projet.
KNOWN_MODELS = [
    "whisper-base-int8-ov",
    "whisper-small-int8-ov",
    "whisper-base-fp16-ov",
]

# Devices proposes a l'utilisateur.
KNOWN_DEVICES = ["GPU", "NPU", "CPU"]


# ---------------------------------------------------------------------------
# Fonctions utilitaires simples
# ---------------------------------------------------------------------------

def print_header(title: str) -> None:
    """Affiche un titre visuellement separateur."""
    print()
    print("=" * 72)
    print(title)
    print("=" * 72)


def format_duration(seconds: float) -> str:
    """
    Convertit une duree en secondes vers HH:MM:SS.

    Exemple :
    192.4 -> 00:03:12
    """
    total = int(round(seconds))
    hours = total // 3600
    minutes = (total % 3600) // 60
    secs = total % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def ask_non_empty(prompt: str) -> str:
    """
    Demande une saisie non vide.

    Si l'utilisateur colle un chemin avec guillemets,
    on retire les guillemets externes.
    """
    while True:
        value = input(prompt).strip()
        value = value.strip('"').strip("'")
        if value:
            return value
        print("[ERREUR] Valeur vide. Merci de recommencer.")


def ask_existing_file(prompt: str) -> Path:
    """Demande un chemin de fichier existant."""
    while True:
        raw = ask_non_empty(prompt)
        path = Path(raw)
        if path.exists() and path.is_file():
            return path
        print("[ERREUR] Fichier introuvable :", path)


def ask_output_dir(prompt: str) -> Path:
    """
    Demande un dossier de sortie.

    Si le dossier n'existe pas, on tente de le creer.
    """
    while True:
        raw = ask_non_empty(prompt)
        path = Path(raw)
        try:
            path.mkdir(parents=True, exist_ok=True)
            return path
        except Exception as exc:
            print("[ERREUR] Impossible de creer/utiliser ce dossier :", exc)


def ask_choice(title: str, choices: List[str]) -> str:
    """
    Affiche une liste numerotee et retourne le choix selectionne.

    Exemple :
    1 - GPU
    2 - NPU
    3 - CPU
    """
    print()
    print(title)
    for index, value in enumerate(choices, start=1):
        print(f"  {index} - {value}")

    while True:
        raw = ask_non_empty("> ")
        if raw.isdigit():
            idx = int(raw)
            if 1 <= idx <= len(choices):
                return choices[idx - 1]
        print("[ERREUR] Choix invalide.")


def ask_yes_no(prompt: str, default_no: bool = True) -> bool:
    """
    Demande une reponse oui/non.

    Retourne True pour oui, False pour non.
    """
    while True:
        raw = input(prompt).strip().lower()
        if not raw:
            return not default_no
        if raw in ("o", "oui", "y", "yes"):
            return True
        if raw in ("n", "non", "no"):
            return False
        print("[ERREUR] Reponse attendue : O ou N.")


def ensure_ffmpeg_available() -> None:
    """
    Verifie que ffmpeg est disponible dans le PATH.

    Si ffmpeg est absent, on stoppe avec un message explicite.
    """
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    except FileNotFoundError:
        print("[ERREUR] ffmpeg est introuvable dans le PATH.")
        print("Ajoute le dossier contenant ffmpeg.exe dans le PATH utilisateur.")
        sys.exit(1)

    if result.returncode != 0:
        print("[ERREUR] ffmpeg semble present mais ne repond pas correctement.")
        sys.exit(1)


def detect_installed_models(model_root: Path) -> List[Tuple[str, Path]]:
    """
    Detecte les modeles disponibles localement.

    Retour :
    liste de tuples (nom_modele, chemin_du_modele)
    """
    found: List[Tuple[str, Path]] = []
    for model_name in KNOWN_MODELS:
        model_dir = model_root / model_name
        if model_dir.exists() and model_dir.is_dir():
            found.append((model_name, model_dir))
    return found


def write_log(log_path: Path, items: List[Tuple[str, str]]) -> None:
    """
    Ecrit un petit fichier log texte simple.

    Chaque ligne est au format :
    cle: valeur
    """
    with log_path.open("w", encoding="utf-8") as handle:
        for key, value in items:
            handle.write(f"{key}: {value}\n")


# ---------------------------------------------------------------------------
# Traitement ffmpeg
# ---------------------------------------------------------------------------

def extract_audio_to_wav(source_file: Path, wav_output: Path) -> float:
    """
    Extrait l'audio du fichier source vers un WAV 16 kHz mono.

    Retourne la duree de l'extraction en secondes.

    Pourquoi 16 kHz mono ?
    - c'est un format simple et adapte a Whisper ;
    - cela evite de traiter inutilement une piste stereo plus lourde ;
    - cela homogenise les entrees.
    """
    start = time.perf_counter()

    cmd = [
        "ffmpeg",
        "-y",                 # remplace le fichier de sortie si deja present
        "-i", str(source_file),
        "-vn",                # ignore la video
        "-ar", "16000",       # 16 kHz
        "-ac", "1",           # mono
        str(wav_output),
    ]

    subprocess.run(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )

    return time.perf_counter() - start


def split_wav_into_segments(wav_input: Path, temp_dir: Path, segment_seconds: int = 900) -> List[Path]:
    """
    Decoupe un WAV en segments.

    Par defaut :
    900 secondes = 15 minutes

    Retourne la liste triee des segments crees.
    """
    segment_pattern = temp_dir / "segment_%03d.wav"

    cmd = [
        "ffmpeg",
        "-y",
        "-i", str(wav_input),
        "-f", "segment",
        "-segment_time", str(segment_seconds),
        "-c", "copy",
        str(segment_pattern),
    ]

    subprocess.run(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )

    segments = sorted(temp_dir.glob("segment_*.wav"))
    return segments


# ---------------------------------------------------------------------------
# Traitement Whisper / OpenVINO
# ---------------------------------------------------------------------------

def load_pipeline(model_dir: Path, device: str):
    """
    Charge le pipeline Whisper OpenVINO.

    Ce chargement peut prendre un peu de temps selon :
    - le modele choisi ;
    - le device ;
    - la machine.
    """
    return ov_genai.WhisperPipeline(str(model_dir), device)


def transcribe_wav_file(pipe, wav_path: Path) -> str:
    """
    Transcrit un fichier WAV.

    Etapes :
    1. lecture du WAV avec soundfile ;
    2. conversion en float32 ;
    3. si stereo, conservation d'un seul canal ;
    4. envoi des echantillons audio a WhisperPipeline.generate().

    Retourne le texte brut.
    """
    audio, sample_rate = sf.read(str(wav_path), dtype="float32")

    if getattr(audio, "ndim", 1) > 1:
        audio = audio[:, 0]

    # Le pipeline attend une sequence de floats.
    result = pipe.generate(audio.tolist())

    texts = getattr(result, "texts", None)
    if texts and len(texts) > 0:
        return texts[0].strip()

    return str(result).strip()


# ---------------------------------------------------------------------------
# Fonction principale
# ---------------------------------------------------------------------------

def main() -> int:
    """Point d'entree principal du script."""
    print_header("OpenVINO Whisper Video Transcriber")

    print("Dossier du projet :", PROJECT_DIR)
    print("Dossier des modeles :", MODEL_ROOT)

    # 1. Verifications de base
    ensure_ffmpeg_available()

    installed_models = detect_installed_models(MODEL_ROOT)
    if not installed_models:
        print("[ERREUR] Aucun modele Whisper OpenVINO detecte dans :", MODEL_ROOT)
        print("Cree le dossier 'ov_models' et telecharge au moins un modele.")
        return 1

    # 2. Saisie utilisateur
    source_file = ask_existing_file(
        '\nChemin complet du fichier source video/audio\n'
        '(tu peux faire un glisser-deposer dans la console) :\n> '
    )

    outdir = ask_output_dir(
        "\nDossier de sortie des transcriptions :\n> "
    )

    outname = ask_non_empty(
        "\nNom du fichier final de transcription (sans .txt) :\n> "
    )

    model_names = [name for name, _path in installed_models]
    chosen_model_name = ask_choice("Choisis le modele :", model_names)

    chosen_model_dir = None
    for model_name, model_dir in installed_models:
        if model_name == chosen_model_name:
            chosen_model_dir = model_dir
            break

    if chosen_model_dir is None:
        print("[ERREUR] Modele selectionne introuvable.")
        return 1

    chosen_device = ask_choice("Choisis le device OpenVINO :", KNOWN_DEVICES)

    split_audio = ask_yes_no(
        "\nDecouper l'audio en segments de 15 minutes ? (O/N) : ",
        default_no=True,
    )

    # 3. Resume de lancement
    print_header("Resume")
    print("Source     :", source_file)
    print("Sortie     :", outdir / f"{outname}.txt")
    print("Modele     :", chosen_model_name)
    print("Device     :", chosen_device)
    print("Decoupage  :", "Oui (15 min)" if split_audio else "Non")

    # 4. Preparation des chemins de travail
    temp_dir = outdir / "_ov_temp"
    temp_dir.mkdir(parents=True, exist_ok=True)

    extracted_wav = temp_dir / f"{source_file.stem}_16k_mono.wav"
    final_txt = outdir / f"{outname}.txt"
    log_txt = outdir / f"{outname}_log.txt"

    # Variables de mesure
    total_start = time.perf_counter()
    pipeline_load_duration = 0.0
    extract_duration = 0.0
    transcribe_duration = 0.0
    cleanup_status = "NON EXECUTE"
    segment_count = 0

    try:
        # 5. Chargement du pipeline
        print_header("Chargement du pipeline Whisper OpenVINO")
        print("Modele :", chosen_model_name)
        print("Device :", chosen_device)

        pipeline_start = time.perf_counter()
        pipe = load_pipeline(chosen_model_dir, chosen_device)
        pipeline_load_duration = time.perf_counter() - pipeline_start

        # 6. Extraction audio
        print()
        print("Extraction audio en WAV 16 kHz mono...")
        extract_duration = extract_audio_to_wav(source_file, extracted_wav)
        print("[OK] Audio extrait :", extracted_wav.name)
        print("[DUREE EXTRACTION]", format_duration(extract_duration))

        # 7. Transcription
        print()
        transcribe_start = time.perf_counter()
        all_texts: List[str] = []

        if split_audio:
            print("Decoupage en segments de 15 minutes...")
            segments = split_wav_into_segments(extracted_wav, temp_dir, 900)

            if not segments:
                raise RuntimeError("Aucun segment n'a ete cree.")

            segment_count = len(segments)
            print(f"[OK] {segment_count} segment(s) cree(s)")

            for idx, segment in enumerate(segments, start=1):
                print()
                print("-" * 72)
                print(f"Segment {idx}/{segment_count} : {segment.name}")
                print("-" * 72)

                text = transcribe_wav_file(pipe, segment)
                all_texts.append(text)
        else:
            print("Transcription sans decoupage...")
            text = transcribe_wav_file(pipe, extracted_wav)
            all_texts.append(text)
            segment_count = 1

        transcribe_duration = time.perf_counter() - transcribe_start

        # 8. Ecriture des fichiers de sortie
        final_text = "\n\n".join(text for text in all_texts if text).strip() + "\n"
        final_txt.write_text(final_text, encoding="utf-8")

        total_duration = time.perf_counter() - total_start

        write_log(
            log_txt,
            [
                ("source", str(source_file)),
                ("sortie", str(final_txt)),
                ("modele", chosen_model_name),
                ("device", chosen_device),
                ("decoupage", "oui" if split_audio else "non"),
                ("segments", str(segment_count)),
                ("temps_chargement_pipeline", format_duration(pipeline_load_duration)),
                ("temps_extraction", format_duration(extract_duration)),
                ("temps_transcription", format_duration(transcribe_duration)),
                ("temps_total", format_duration(total_duration)),
            ],
        )

        # 9. Nettoyage des fichiers temporaires
        try:
            shutil.rmtree(temp_dir)
            cleanup_status = "OK"
        except Exception as exc:
            cleanup_status = f"ERREUR: {exc}"

        # 10. Affichage final
        print_header("Transcription terminee")
        print("Fichier final             :", final_txt)
        print("Fichier log               :", log_txt)
        print("Temps chargement pipeline :", format_duration(pipeline_load_duration))
        print("Temps extraction          :", format_duration(extract_duration))
        print("Temps transcription       :", format_duration(transcribe_duration))
        print("Temps total               :", format_duration(total_duration))
        print("Nettoyage temp            :", cleanup_status)

        return 0

    except KeyboardInterrupt:
        print("\n[INFO] Operation interrompue par l'utilisateur.")
        return 130

    except subprocess.CalledProcessError:
        print("[ERREUR] Une commande externe a echoue.")
        print("Verifie notamment ffmpeg et les chemins de fichiers.")
        return 1

    except Exception as exc:
        print("[ERREUR] Echec pendant la transcription :", exc)
        return 1

    finally:
        # En cas d'echec avant la phase normale de nettoyage,
        # on tente quand meme de supprimer le dossier temporaire.
        if temp_dir.exists():
            try:
                shutil.rmtree(temp_dir)
            except Exception:
                pass


if __name__ == "__main__":
    raise SystemExit(main())