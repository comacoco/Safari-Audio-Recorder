#!/bin/bash
set -euo pipefail
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_NAME="Safari Audio Recorder"
APP_BUNDLE="$HOME/Applications/$APP_NAME.app"
cd "$PROJECT_DIR"
echo "Building $APP_NAME for $(uname -m)..."
command -v python3 >/dev/null || { echo "Python 3 is required."; exit 1; }
python3 -m venv .build-venv
source .build-venv/bin/activate
python -m pip install --upgrade pip pyinstaller catap==0.6.1 imageio-ffmpeg
cat > catap_entry.py <<'PY'
from catap.cli import main
if __name__ == "__main__":
    main()
PY
rm -rf build dist
python -m PyInstaller --clean --noconfirm --onefile --name catap --collect-all catap catap_entry.py
python -m PyInstaller --clean --noconfirm --windowed --name "$APP_NAME" --osx-bundle-identifier "org.safariaudiorecorder.app" --collect-all imageio_ffmpeg --add-binary "dist/catap:bin" SafariAudioRecorder.py
mkdir -p "$HOME/Applications"
rm -rf "$APP_BUNDLE"
ditto "dist/$APP_NAME.app" "$APP_BUNDLE"
echo "SUCCESS: $APP_BUNDLE"
echo "This build is unsigned; macOS may require approval in Privacy & Security."
open "$APP_BUNDLE"
