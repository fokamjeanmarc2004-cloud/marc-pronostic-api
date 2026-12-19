@echo off
rem Mise a jour nocturne du calendrier du site (tache planifiee Windows "Cousin Marc - Calendrier",
rem 22h40 heure du PC = 4h40 a Douala, ou 3h40 pendant l'heure d'ete americaine).
rem Recupere GitHub, calcule le calendrier, l'enregistre (commit) puis l'envoie sur GitHub (Netlify reconstruit).
rem Depuis le 19/12/2026 : arret a la premiere erreur, code de sortie non nul pour Windows, jamais de faux succes.
rem   0 = termine sans erreur
rem   1 = recuperation GitHub impossible (modifications non enregistrees, conflit, reseau, mauvaise branche)
rem   2 = calcul du calendrier en echec, ou aucun nouveau calendrier produit (sources injoignables)
rem   3 = enregistrement local impossible (git add / git commit)
rem   4 = envoi GitHub impossible : le calendrier reste enregistre sur le PC, la nuit suivante retente l'envoi
rem Journaux dates gardes 14 jours + dernier-resultat.txt dans C:\Users\GLC\Documents\journaux-calendrier
rem Test sur une copie : calendrier-nuit.cmd "dossier-de-la-copie" "dossier-des-journaux-de-test"
rem Ce fichier est range dans le depot que git met a jour : il se recopie d'abord dans le dossier temporaire
rem et s'execute depuis cette copie, pour qu'une nouvelle version recuperee pendant la nuit ne le perturbe pas.
if /i "%~3"=="--copie" goto debut
copy /y "%~f0" "%TEMP%\%~n0-copie-en-cours.cmd" >nul 2>&1 || goto debut
"%TEMP%\%~n0-copie-en-cours.cmd" "%~1" "%~2" --copie
:debut
setlocal EnableExtensions
set "GIT_TERMINAL_PROMPT=0"
set "GCM_INTERACTIVE=never"
set "PY=C:\Users\GLC\AppData\Local\Programs\Python\Python312\python.exe"
set GIT="C:\Program Files\Git\cmd\git.exe"
set "REPO=C:\Users\GLC\Documents\marc-pronostic-api"
set "JOURNAUX=C:\Users\GLC\Documents\journaux-calendrier"
if not "%~1"=="" set "REPO=%~1"
if not "%~2"=="" set "JOURNAUX=%~2"
set CODE=0
if not exist "%JOURNAUX%\" mkdir "%JOURNAUX%"
set STAMP=
for /f %%d in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HH-mm"') do set "STAMP=%%d"
if "%STAMP%"=="" set "STAMP=sans-date"
set "LOGF=%JOURNAUX%\calendrier-%STAMP%.log"
forfiles /p "%JOURNAUX%" /m calendrier-*.log /d -14 /c "cmd /c del @path" >nul 2>&1
>"%JOURNAUX%\dernier-resultat.txt" echo %STAMP% EN COURS ou interrompu - voir calendrier-%STAMP%.log
>>"%LOGF%" echo ==== Calendrier de nuit - debut %DATE% %TIME%
>>"%LOGF%" echo      depot : %REPO%
if /i not "%~3"=="--copie" (>>"%LOGF%" echo      attention : copie de securite du script impossible, execution sur place)

rem ---- Etape 1 : recuperation de GitHub
>>"%LOGF%" echo [1/4] Recuperation des nouveautes de GitHub - git pull --rebase
cd /d "%REPO%" 2>>"%LOGF%" || (
  >>"%LOGF%" echo ECHEC etape 1 : dossier du depot introuvable.
  set CODE=1
  goto fin
)
%GIT% rev-parse --git-dir >nul 2>>"%LOGF%"
if not "%ERRORLEVEL%"=="0" (
  >>"%LOGF%" echo ECHEC etape 1 : ce dossier n'est pas un depot git.
  set CODE=1
  goto fin
)
set BRANCHE=
for /f "delims=" %%b in ('call %GIT% symbolic-ref --short -q HEAD 2^>nul') do set "BRANCHE=%%b"
if not "%BRANCHE%"=="main" (
  >>"%LOGF%" echo ECHEC etape 1 : le depot n'est pas sur la branche main, ou un rattrapage precedent est reste en cours.
  %GIT% status --short --branch --untracked-files=no >>"%LOGF%" 2>&1
  set CODE=1
  goto fin
)
%GIT% update-index -q --refresh >nul 2>&1
%GIT% diff --quiet HEAD --
if not "%ERRORLEVEL%"=="0" (
  >>"%LOGF%" echo ECHEC etape 1 : le dossier contient des modifications non enregistrees.
  >>"%LOGF%" echo   Git refuse de recuperer GitHub tant qu'elles sont la. Fichiers concernes :
  %GIT% status --short --untracked-files=no >>"%LOGF%" 2>&1
  >>"%LOGF%" echo   A faire : sauvegarder ces fichiers, puis les enregistrer ou les remettre comme sur GitHub.
  set CODE=1
  goto fin
)
%GIT% pull --rebase -q >>"%LOGF%" 2>&1
if not "%ERRORLEVEL%"=="0" (
  >>"%LOGF%" echo ECHEC etape 1 : git pull --rebase a echoue - voir le message de git juste au-dessus.
  call :annuler_rebase
  set CODE=1
  goto fin
)
>>"%LOGF%" echo   OK

rem ---- Etape 2 : calcul du calendrier
>>"%LOGF%" echo [2/4] Calcul du calendrier - scripts\calendrier.py
"%PY%" -I scripts\calendrier.py >>"%LOGF%" 2>&1
if not "%ERRORLEVEL%"=="0" (
  >>"%LOGF%" echo ECHEC etape 2 : le calcul du calendrier a echoue, code %ERRORLEVEL% - le calendrier en ligne reste celui de la veille.
  call :remettre_calendrier
  set CODE=2
  goto fin
)
rem Le calcul a-t-il produit un nouveau calendrier ? 1 = oui ; 0 = non ; autre = git n'a pas pu le dire - echec dans les deux derniers cas.
%GIT% diff --quiet -- site-src/calendrier.json >>"%LOGF%" 2>&1
set "CHG=%ERRORLEVEL%"
if "%CHG%"=="1" goto calendrier_nouveau
if "%CHG%"=="0" >>"%LOGF%" echo ECHEC etape 2 : le calcul n'a produit aucun nouveau calendrier - sources injoignables ? Le calendrier en ligne reste celui de la veille.
if not "%CHG%"=="0" >>"%LOGF%" echo ECHEC etape 2 : impossible de verifier que le calendrier a change - erreur git, code %CHG%. Rien n'est enregistre ni envoye.
call :remettre_calendrier
set CODE=2
goto fin
:calendrier_nouveau
>>"%LOGF%" echo   OK

rem ---- Etape 3 : enregistrement local
>>"%LOGF%" echo [3/4] Enregistrement local - git commit
%GIT% add site-src/calendrier.json donnees/calendrier-log.txt >>"%LOGF%" 2>&1
if not "%ERRORLEVEL%"=="0" goto echec_enregistrement
%GIT% diff --cached --quiet
if "%ERRORLEVEL%"=="0" goto rien_a_enregistrer
if not "%ERRORLEVEL%"=="1" goto echec_enregistrement
%GIT% commit -q -m "Calendrier des competitions (mise a jour de la nuit)" >>"%LOGF%" 2>&1
if not "%ERRORLEVEL%"=="0" goto echec_enregistrement
>>"%LOGF%" echo   OK
goto envoi
:rien_a_enregistrer
>>"%LOGF%" echo   Aucun changement dans le calendrier : rien a enregistrer.

rem ---- Etape 4 : envoi sur GitHub
:envoi
>>"%LOGF%" echo [4/4] Envoi sur GitHub - git pull --rebase puis git push
%GIT% pull --rebase -q >>"%LOGF%" 2>&1
if not "%ERRORLEVEL%"=="0" (
  >>"%LOGF%" echo ECHEC etape 4 : impossible de recuperer GitHub juste avant l'envoi - voir le message de git au-dessus.
  call :annuler_rebase
  >>"%LOGF%" echo   Le calendrier reste enregistre sur le PC. La nuit suivante retentera l'envoi ; si l'echec se repete, une intervention est necessaire.
  set CODE=4
  goto fin
)
%GIT% push -q origin main >>"%LOGF%" 2>&1
if not "%ERRORLEVEL%"=="0" (
  >>"%LOGF%" echo ECHEC etape 4 : GitHub a refuse l'envoi - voir le message de git au-dessus. Rien n'a ete force.
  >>"%LOGF%" echo   Le calendrier reste enregistre sur le PC. La nuit suivante retentera l'envoi ; si l'echec se repete, une intervention est necessaire.
  set CODE=4
  goto fin
)
>>"%LOGF%" echo   OK - GitHub est a jour.
goto fin

:echec_enregistrement
>>"%LOGF%" echo ECHEC etape 3 : git add ou git commit a echoue - voir le message de git au-dessus.
call :remettre_calendrier
set CODE=3
goto fin

:fin
if "%CODE%"=="0" (
  >>"%LOGF%" echo ==== Termine sans erreur - fin %TIME%
  >"%JOURNAUX%\dernier-resultat.txt" echo %STAMP% OK - calendrier a jour sur GitHub
) else (
  >>"%LOGF%" echo ==== ECHEC code %CODE% - fin %TIME% - rien n'a ete force sur GitHub.
  >"%JOURNAUX%\dernier-resultat.txt" echo %STAMP% ECHEC code %CODE% - voir calendrier-%STAMP%.log
)
endlocal & exit /b %CODE%

rem ---- Sous-programmes
:annuler_rebase
if exist ".git\rebase-merge\" goto annuler_rebase_oui
if exist ".git\rebase-apply\" goto annuler_rebase_oui
goto :eof
:annuler_rebase_oui
>>"%LOGF%" echo   Rattrapage interrompu : git rebase --abort remet le depot exactement comme avant.
%GIT% rebase --abort >>"%LOGF%" 2>&1
if not "%ERRORLEVEL%"=="0" (>>"%LOGF%" echo   ATTENTION : l'annulation a echoue - le depot reste bloque, une intervention est necessaire.)
goto :eof

:remettre_calendrier
>>"%LOGF%" echo   Les 2 fichiers du calendrier sont remis comme sur GitHub, pour que la nuit suivante reparte proprement.
%GIT% restore --staged --worktree -- site-src/calendrier.json donnees/calendrier-log.txt >>"%LOGF%" 2>&1
if not "%ERRORLEVEL%"=="0" (>>"%LOGF%" echo   ATTENTION : la remise en etat a echoue - une intervention est necessaire.)
goto :eof
