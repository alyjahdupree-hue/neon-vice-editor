#!/usr/bin/env bash
# Neon Vice Mods editor: the Windows download. A zip with the app's full source (it runs as is), the Windows wheels of
# its two libraries, and a launcher that sets up a private Python environment on the first start. It needs Python 3.10
# or newer installed on the PC (python.org or the Microsoft Store); nothing else is downloaded.
# Usage: scripts/package_neonvice_windows.sh <folder with the win_amd64 wheels> <output folder>
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WHEELS="$(realpath "$1")"; OUT="$(realpath -m "$2")"
VERSION=$(tr -d '[:space:]' < "$ROOT/NV_VERSION")
NAME="NeonViceMods"; STAGE="$(mktemp -d)"; TOP="$STAGE/$NAME"; APP="$TOP/app"
mkdir -p "$APP" "$OUT"
for f in engine vendor ui docs LICENSE NOTICE CREDITS.md README.md NEONVICE.md requirements.txt scripts tests nvupdate.py NV_VERSION; do cp -R "$ROOT/$f" "$APP/"; done
find "$APP" -name __pycache__ -prune -exec rm -rf {} +
rm -rf "$APP/ui/mm-hq"
mkdir -p "$APP/wheels" && cp "$WHEELS"/*.whl "$APP/wheels/"
git -C "$ROOT" log -1 --format='%H %s' > "$APP/SOURCE-COMMIT.txt" 2>/dev/null || true
printf '%s\r\n' '@echo off' 'setlocal' 'title Neon Vice Mods' 'cd /d "%~dp0"' \
  'set "APPDIR=%~dp0app"' 'set "VPY=%APPDIR%\.venv\Scripts\python.exe"' \
  'if exist "%VPY%" goto run' \
  'set "PYEXE="' \
  'py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "PYEXE=py -3"' \
  'if not defined PYEXE python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "PYEXE=python"' \
  'if not defined PYEXE goto nopython' \
  'echo First start: setting Neon Vice Mods up. This takes about a minute and happens only once.' \
  '%PYEXE% -m venv "%APPDIR%\.venv" || goto fail' \
  '"%VPY%" -m pip install --disable-pip-version-check -q --no-index --find-links "%APPDIR%\wheels" -r "%APPDIR%\requirements.txt" || "%VPY%" -m pip install --disable-pip-version-check -q -r "%APPDIR%\requirements.txt" || goto fail' \
  ':run' \
  '"%VPY%" "%APPDIR%\nvupdate.py"' \
  'echo Neon Vice Mods is starting. Your browser opens in a moment.' \
  'echo Keep this window open while you use it. Close it, or click Quit in the page, to stop.' \
  'set SAVEGARAGE_DESKTOP=1' \
  '"%VPY%" "%APPDIR%\engine\main.py" --open %*' \
  'pause' 'exit /b' \
  ':nopython' \
  "echo Neon Vice Mods needs Python 3.10 or newer, and this PC doesn't have it yet." \
  'echo Install it from https://www.python.org/downloads/windows/ (tick "Add python.exe to PATH"), then open this again.' \
  'start "" https://www.python.org/downloads/windows/' \
  'pause' 'exit /b 1' \
  ':fail' \
  "echo Setup didn't finish. Open this again to retry. If it keeps failing, send us a screenshot of this window." \
  'if exist "%APPDIR%\.venv" rmdir /s /q "%APPDIR%\.venv"' \
  'pause' 'exit /b 1' > "$TOP/Start Neon Vice Mods.bat"
printf '%s\r\n' "Neon Vice Mods editor $VERSION for Windows 10 and 11" '' \
  'A modified version of Save Garage, not the official one. Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage).' \
  'Free software under the GNU GPL v3 with the additional terms in app\NOTICE. The full source is in the app folder.' '' \
  'Before you start: install Python 3.10 or newer from python.org (tick "Add python.exe to PATH").' '' \
  '1. Unzip this whole folder somewhere that is not Downloads, for example C:\NeonViceMods.' \
  '2. Double-click "Start Neon Vice Mods.bat". If SmartScreen appears, click More info, then Run anyway.' \
  '3. The first start sets itself up (about a minute). When Windows Firewall asks about Python, allow it on private networks: the PS5 needs to reach this PC.' \
  '4. Your browser opens the editor. The PC and the PS5 must be on the same home network. Follow the steps on screen.' '' \
  'Saves and backups are kept in %LOCALAPPDATA%\SaveGarage (the same place Save Garage uses).' \
  'What we changed and how to add our own mods: app\NEONVICE.md' > "$TOP/README.txt"
python3 - "$STAGE" "$NAME" "$OUT/$NAME-$VERSION-windows.zip" <<'PY'
import os, sys, zipfile
parent, folder, archive = sys.argv[1:]
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for root, dirs, files in os.walk(os.path.join(parent, folder)):
        dirs.sort()
        for name in sorted(files):
            p = os.path.join(root, name)
            z.write(p, os.path.relpath(p, parent))
PY
python3 - "$APP" "$OUT/$NAME-app-$VERSION.zip" <<'PY'
import os, sys, zipfile
app, archive = sys.argv[1:]
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for root, dirs, files in os.walk(app):
        dirs[:] = sorted(d for d in dirs if not (root == app and d in ('wheels', '.venv')))
        for name in sorted(files):
            p = os.path.join(root, name)
            z.write(p, os.path.relpath(p, app))
PY
(cd "$OUT" && sha256sum "$NAME-app-$VERSION.zip" > "$NAME-app-$VERSION.zip.sha256")
rm -rf "$STAGE"
echo "$OUT/$NAME-$VERSION-windows.zip"
