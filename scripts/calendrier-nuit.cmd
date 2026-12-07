@echo off
rem Mise a jour nocturne du calendrier du site (tache planifiee Windows "Cousin Marc - Calendrier", 4h40 Douala).
rem Recupere les matchs programmes + pronostics + resultats, puis publie site-src/calendrier.json (Netlify reconstruit).
set PY=C:\Users\GLC\AppData\Local\Programs\Python\Python312\python.exe
set GIT="C:\Program Files\Git\cmd\git.exe"
cd /d C:\Users\GLC\Documents\marc-pronostic-api
set LOGF=%TEMP%\cousinmarc-calendrier.log
echo ==== %DATE% %TIME% > "%LOGF%"
%GIT% pull --rebase -q >> "%LOGF%" 2>&1
"%PY%" -I scripts\calendrier.py >> "%LOGF%" 2>&1
if errorlevel 1 goto fin
%GIT% add site-src/calendrier.json donnees/calendrier-log.txt >> "%LOGF%" 2>&1
%GIT% diff --cached --quiet && goto fin
%GIT% commit -q -m "Calendrier des competitions (mise a jour de la nuit)" >> "%LOGF%" 2>&1
%GIT% pull --rebase -q >> "%LOGF%" 2>&1
%GIT% push -q >> "%LOGF%" 2>&1
:fin
echo fin %TIME% >> "%LOGF%"
