# Safari Audio Recorder

A lightweight macOS app that records **audio from Safari only** — without recording the rest of your Mac's audio.

<sub>Independent community project. Not affiliated with, endorsed by, or sponsored by Apple.</sub>

![Platform](https://img.shields.io/badge/platform-macOS-lightgrey)
![Status](https://img.shields.io/badge/status-beta-orange)
![License](https://img.shields.io/badge/license-MIT-blue)

![Safari Audio Recorder app screenshot](Safari-Audio-Recorder-screenshot.png)

## Download

**[Download the latest version](https://github.com/comacoco/Safari-Audio-Recorder/releases/latest)**

1. Download `Safari-Audio-Recorder-macOS.zip` from the latest GitHub release.
2. Double-click the ZIP to extract **Safari Audio Recorder.app**.
3. Move the app into your Applications folder.
4. Open it and allow **Screen & System Audio Recording** access when macOS asks.

The current public builds are unsigned and not notarized. macOS may therefore show a security warning on first launch. This is expected for the current beta build; see [Apple's guidance](https://support.apple.com/en-gb/guide/mac-help/mh40616/mac) and the permission notes below. We plan to add Developer ID signing and notarisation when available.

> **Beta notice:** The app has been tested on a limited number of Apple-silicon Mac configurations. Please report issues with your Mac model and macOS version.

## Features

- Finds active Safari/WebKit audio sources.
- Records the selected Safari audio process using macOS Core Audio.
- Start and Stop controls with an elapsed-time display.
- Saves recordings as WAV.
- Optional MP3 conversion.
- Lets you choose where to save each recording.
- Packages Catap and FFmpeg support into the downloadable app.

## macOS permission

The app needs permission to capture audio:

1. Open **System Settings → Privacy & Security**.
2. Open **Screen & System Audio Recording** (the wording may vary by macOS version).
3. Enable **Safari Audio Recorder**.
4. Quit and reopen the app if you changed the permission.

The permission belongs to the app performing the capture. Granting permission to Terminal does not automatically grant it to the packaged app.

## How it works

Safari can output audio through a WebKit GPU helper process rather than a process named `Safari`. The app uses [Catap](https://github.com/sbetko/catap) to list Core Audio processes, identifies active `com.apple.WebKit.GPU` sources, and records the selected audio-object ID.

Audio-object IDs can change when Safari restarts tabs or processes. If no source appears, start playing audio in Safari and press **Refresh**.

## Build from source

Requirements:

- macOS 14.2 or later.
- Python 3.11 or later.
- Tkinter (normally included with the official python.org macOS installer).

Clone the repository and run the app:

```bash
git clone https://github.com/comacoco/Safari-Audio-Recorder.git
cd Safari-Audio-Recorder
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install catap imageio-ffmpeg
python SafariAudioRecorder.py
```

To build a clickable app locally:

```bash
chmod +x Build_Safari_Audio_Recorder.command
./Build_Safari_Audio_Recorder.command
```

The build script creates its own build environment and copies the app to:

```text
~/Applications/Safari Audio Recorder.app
```

Local builds are intended for the Mac doing the build.

## Releases and automated builds

GitHub Actions builds the macOS app when manually run or when a version tag (for example `v0.1.0`) is pushed. The workflow creates a ZIP and attaches it to a GitHub Release.

To publish a release from a local clone:

```bash
git pull
git tag v0.1.0
git push origin v0.1.0
```

Use a new version number for each subsequent release. The release build is currently unsigned and not notarized.

## Known limitations

- Early beta; tested on limited hardware and macOS versions.
- Relies on Safari/WebKit's current audio-process naming and Catap's process-listing output. Apple may change this.
- If Safari creates a new audio process after the source list is refreshed, refresh and select the active source again.
- No automatic update mechanism.
- No Developer ID signing or Apple notarisation yet.

## Privacy

The app is designed to record the selected local Safari audio process to a file chosen by the user. It does not intentionally upload recordings or analytics. Review the source code and third-party dependencies before using or distributing the app.

## Dependencies and attribution

- [Catap](https://github.com/sbetko/catap) — Core Audio process-tap capture (MIT).
- [PyInstaller](https://pyinstaller.org/) — application packaging.
- [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) — FFmpeg binary distribution used for MP3 conversion.

This project does not include or redistribute Apple's Safari code. Third-party dependencies retain their own licences.

## Contributing

Bug reports and pull requests are welcome. Please include:

- Mac model and chip (Apple silicon or Intel).
- macOS version.
- Python version (for source runs).
- Catap version (for example, `pip show catap`).
- Exact steps to reproduce the issue.
- Relevant Terminal output, with personal paths or private information removed.

Please do not attach private recordings unless you have permission to share them.

## Licence

The application code in this repository is released under the [MIT License](LICENSE).
