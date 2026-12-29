@echo off
setlocal EnableDelayedExpansion

REM 1. Verify Python is available
echo Verifying Python
python --version
if %ERRORLEVEL% EQU 0 goto has_python
echo ERROR: Missing Python
echo Please install Python 3.11 or newer.
echo Make sure python.exe is on PATH.
goto failed
:has_python

REM 2. Verify command line git is available (required for cloning plugin sources)
echo Verifying git
git --version
if %ERRORLEVEL% EQU 0 goto has_git
echo ERROR: Missing git
echo Please install git for Windows from https://git-scm.com/download/win
echo Make sure git.exe is on PATH.
goto failed
:has_git

REM 3. Install uv if missing
uv -V 2>NUL
if %ERRORLEVEL% EQU 0 goto skip_uv
echo Installing uv
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
uv -V
if %ERRORLEVEL% NEQ 0 goto failed
:skip_uv

REM 4. Set up Python venv
if exist .venv goto skip_venv
echo Setting up Python .venv (uv sync)
uv sync
:skip_venv

REM 5. Download busybox if missing
if exist busybox.exe goto skip_busybox
echo Downloading busybox
powershell -Command "$ProgressPreference = 'SilentlyContinue'; Invoke-WebRequest -Uri https://frippery.org/files/busybox/busybox64u.exe -OutFile busybox.exe"
if %ERRORLEVEL% NEQ 0 goto failed
:skip_busybox

REM 6. Set up the Data folder under %USERPROFILE% and create a Data junction.
REM Using %USERPROFILE% rather than %LOCALAPPDATA% keeps the data outside the
REM UWP filesystem virtualization layer (Claude Code is a packaged app whose
REM writes under %LOCALAPPDATA% would be silently redirected into its
REM per-package LocalCache, hiding the data from regular tools).
set "DATA_ROOT=%USERPROFILE%\.se-dev\plugin"
echo Data Root: %DATA_ROOT%
if not exist "%DATA_ROOT%" (
    echo Creating Data Root folder
    mkdir "%DATA_ROOT%"
    if !ERRORLEVEL! NEQ 0 goto failed
)

if exist Data goto skip_data_junction
echo Linking the Data folder
mklink /J Data "%DATA_ROOT%"
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Could not create Data junction.
    goto failed
)
:skip_data_junction

REM 7. Create the Sources subfolder for plugin clones
if not exist Data\Sources mkdir Data\Sources

REM 8. Clone or update the Pulsar Hub registry under the Data folder
echo Updating Pulsar Hub registry
uv run python -u download_pluginhub.py
if %ERRORLEVEL% NEQ 0 goto failed

REM 8b. Clone or update the Magnetar Hub registry (optional; continue on failure)
echo Updating Magnetar Hub registry
uv run python -u download_magnetarhub.py
if %ERRORLEVEL% NEQ 0 echo WARNING: Magnetar Hub registry update failed; continuing without it

REM 9. Index plugin code (skipped quickly if no sources cloned yet)
echo Indexing plugin code (skipped if no sources cloned yet)
uv run python -u index_plugins.py
if %ERRORLEVEL% NEQ 0 goto failed

if defined SE_DEV_PLUGIN_PROJECT_ROOT (
    set "PLUGIN_GRAPH_ROOT=%SE_DEV_PLUGIN_PROJECT_ROOT%"
) else (
    set "PLUGIN_GRAPH_ROOT=%CD%\Data\Sources"
)
call "%~dp0..\se-dev\GraphifyPrepare.bat" "se-dev-plugin" "%PLUGIN_GRAPH_ROOT%"

echo DONE
del "\\?\%cd%\nul" 2>error.txt
del error.txt
echo DONE >Prepare.DONE
exit /b 0

:failed
del "\\?\%cd%\nul" 2>error.txt
del error.txt
echo FAILED
exit /b 1
