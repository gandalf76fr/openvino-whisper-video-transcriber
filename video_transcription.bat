@echo off
setlocal

REM ============================================================
REM video_transcription.bat
REM ------------------------------------------------------------
REM Launcher Windows simple et robuste pour le projet.
REM
REM Objectif :
REM - trouver le dossier du projet ;
REM - utiliser le Python du venv local si disponible ;
REM - lancer le script Python principal.
REM
REM Cette version evite volontairement les caracteres speciaux,
REM les artifices complexes et les problemes d'encodage CMD.
REM ============================================================

REM Recupere le dossier du script batch.
set "BASE_DIR=%~dp0"

REM Supprime le "\" final si present.
if "%BASE_DIR:~-1%"=="\" set "BASE_DIR=%BASE_DIR:~0,-1%"

REM Chemin du script Python principal.
set "PY_SCRIPT=%BASE_DIR%\video_transcription.py"

REM Chemin du Python dans le venv local du projet.
set "VENV_PYTHON=%BASE_DIR%\.venv\Scripts\python.exe"

echo.
echo =========================================================
echo OpenVINO Whisper Video Transcriber
echo Base dir : %BASE_DIR%
echo =========================================================
echo.

REM Verifie que le script Python existe.
if not exist "%PY_SCRIPT%" (
    echo [ERREUR] Script Python introuvable :
    echo %PY_SCRIPT%
    pause
    exit /b 1
)

REM Si le venv local existe, on l'utilise.
if exist "%VENV_PYTHON%" (
    echo [INFO] Utilisation du Python du venv local.
    "%VENV_PYTHON%" "%PY_SCRIPT%"
    set "EXITCODE=%ERRORLEVEL%"
    echo.
    pause
    exit /b %EXITCODE%
)

REM Sinon on tente avec Python dans le PATH.
where python >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Aucun Python utilisable trouve.
    echo.
    echo Solutions possibles :
    echo - creer un venv local nomme .venv
    echo - ou rendre python disponible dans le PATH
    echo.
    pause
    exit /b 1
)

echo [INFO] Utilisation du Python du PATH.
python "%PY_SCRIPT%"
set "EXITCODE=%ERRORLEVEL%"

echo.
pause
exit /b %EXITCODE%