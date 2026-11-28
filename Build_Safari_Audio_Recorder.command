#!/bin/bash
set -e

PROJECT_DIR="$HOME/SafariRecorder"
VENV="$PROJECT_DIR/.venv314"
APP_NAME="Safari Audio Recorder"
APP_BUNDLE="$HOME/Applications/$APP_NAME.app"

echo "Building $APP_NAME for this Mac..."

if [ ! -f "$PROJECT_DIR/SafariAudioRecorder.py" ]; then
    echo "ERROR: SafariAudioRecorder.py was not found in $PROJECT_DIR"
    echo "Clone this repository into ~/SafariRecorder first."
    read -r -p "Press Return to close..."
    exit 1
fi

if [ ! -x "$VENV/bin/python" ]; then
    echo "ERROR: Python environment not found: $VENV"
    echo "Create it with: python3.14 -m venv .venv314"
    read -r -p "Press Return to close..."
    exit 1
fi

cd "$PROJECT_DIR"
source "$VENV/bin/activate"

echo "Installing/updating the app packaging tools..."
python -m pip install --upgrade pip pyinstaller catap imageio-ffmpeg

echo "Building the Mac application bundle..."
python -m PyInstaller \
    --windowed \
    --clean \
    --noconfirm \
    --name "$APP_NAME" \
    --osx-bundle-identifier "org.safariaudiorecorder.app" \
    --collect-all imageio_ffmpeg \
    SafariAudioRecorder.py

mkdir -p "$HOME/Applications"
rm -rf "$APP_BUNDLE"
ditto "dist/$APP_NAME.app" "$APP_BUNDLE"

echo
echo "SUCCESS!"
echo "Installed: $APP_BUNDLE"
echo "Grant it access under System Settings > Privacy & Security > Screen & System Audio Recording."
echo
open "$APP_BUNDLE"
