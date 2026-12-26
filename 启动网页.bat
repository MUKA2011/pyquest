@echo off
setlocal
cd /d "%~dp0"
title PyQuest local server
set "PORT=8765"
set "PY_EXE="
set "NODE_EXE="

py -3 -c "import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)" >nul 2>nul
if not errorlevel 1 (
  py -3 "tools\serve.py" --port %PORT%
  goto :end
)

python -c "import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)" >nul 2>nul
if not errorlevel 1 (
  python "tools\serve.py" --port %PORT%
  goto :end
)

if exist "%USERPROFILE%\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe" set "PY_EXE=%USERPROFILE%\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
if not defined PY_EXE if defined DSH_HOME if exist "%DSH_HOME%\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe" set "PY_EXE=%DSH_HOME%\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
if defined PY_EXE (
  "%PY_EXE%" "tools\serve.py" --port %PORT%
  goto :end
)

where node >nul 2>nul
if not errorlevel 1 (
  node "tools\serve.mjs" --port %PORT%
  goto :end
)

if exist "%USERPROFILE%\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe" set "NODE_EXE=%USERPROFILE%\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe"
if not defined NODE_EXE if defined DSH_HOME if exist "%DSH_HOME%\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe" set "NODE_EXE=%DSH_HOME%\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe"
if defined NODE_EXE (
  "%NODE_EXE%" "tools\serve.mjs" --port %PORT%
  goto :end
)

where powershell >nul 2>nul
if not errorlevel 1 (
  powershell -NoProfile -ExecutionPolicy Bypass -File "tools\serve.ps1" -Port %PORT%
  goto :end
)

echo.
echo [PyQuest] No usable Python 3, Node.js, or PowerShell was found.
echo Install Python 3 from https://www.python.org/downloads/ or Node.js,
echo then run this file again.
echo You can also serve this folder with any local static HTTP server.
echo.
pause

:end
endlocal
