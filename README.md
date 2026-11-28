# Safari Audio Recorder

A small, unofficial macOS desktop recorder that captures audio produced by Safari, rather than recording the entire Mac audio mix.

**Status:** Early beta / community project. Tested on one Apple-silicon Mac configuration. Contributions, bug reports and testing on other Macs are welcome.

> This is an independent community project. It is not affiliated with, endorsed by, or sponsored by Apple or Safari.

## Features

- Selects active Safari/WebKit audio processes.
- Records a selected Core Audio process object ID through [Catap](https://github.com/sbetko/catap).
- Start/Stop controls and elapsed-time display.
- Saves WAV recordings.
- Optional MP3 conversion using `imageio-ffmpeg`.
- Lets the user choose the output file location.

## Requirements

- macOS 14.2 or later (Catap's documented minimum; this app has not been tested across every macOS release).
- Python 3.11 or later for running from source.
- Tkinter, normally included with the official python.org macOS installer.
- Catap.
- `imageio-ffmpeg` for MP3 conversion.

## Quick start from source

The build script works from the repository folder and creates its own temporary build environment.

```bash
git clone https://github.com/YOUR-USERNAME/Safari-Audio-Recorder.git ~/SafariRecorder
cd ~/SafariRecorder
python3 -m venv .venv314
source .venv314/bin/activate
python -m pip install --upgrade pip catap imageio-ffmpeg
python SafariAudioRecorder.py
```

If your Mac's `python3` is not Python 3.11+, install a suitable Python version first.

## Build a clickable Mac app

From the repository folder:

```bash
chmod +x Build_Safari_Audio_Recorder.command
./Build_Safari_Audio_Recorder.command
```

The script packages Catap as a bundled command-line audio engine, includes FFmpeg support, builds the app bundle, and copies it to:

```text
~/Applications/Safari Audio Recorder.app
```

Local builds target the Mac doing the build. GitHub Actions also creates a downloadable ZIP when manually run or when a version tag (such as `v1.0.0`) is pushed. Builds are currently unsigned and not notarized.

## macOS permission

The app needs permission to capture system audio:

1. Open **System Settings**.
2. Go to **Privacy & Security**.
3. Open **Screen & System Audio Recording** (wording may vary by macOS version).
4. Enable **Safari Audio Recorder**. If it is not listed, add it using the `+` control.
5. Quit and reopen the app after changing permission.

The permission is granted to the app that performs the capture. Granting it to Terminal does not automatically grant it to the packaged app.

## How it works

Safari may emit audio through a WebKit GPU helper process rather than a process named `Safari`. The app asks Catap to list Core Audio processes, filters for active `com.apple.WebKit.GPU` processes, and records the selected Core Audio audio-object ID.

Audio-object IDs can change when Safari restarts tabs or processes. If no source is listed, start audio in Safari and press **Refresh**.

## Known limitations

- Early beta; tested on a limited set of hardware and macOS versions.
- It relies on Safari/WebKit's current audio-process naming and Catap's process listing output. Apple may change this.
- If Safari creates a new audio process after the source list is refreshed, refresh and select the new active source before recording.
- Catap and FFmpeg are bundled into the packaged app; source runs still require the dependencies in `requirements.txt`.
- GitHub Actions builds an unsigned macOS app ZIP; it is not yet code-signed or notarized for frictionless distribution.
- No automatic update mechanism.

## Privacy

The app is designed to record the selected local Safari audio process to a file chosen by the user. It does not intentionally upload recordings or analytics. The app's dependencies and build process should still be reviewed before distributing binaries.

## Dependencies and attribution

- [Catap](https://github.com/sbetko/catap) — Core Audio process-tap capture. Catap is a separate project and is licensed under MIT.
- [PyInstaller](https://pyinstaller.org/) — application packaging.
- [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) — FFmpeg binary distribution used for MP3 conversion.

This project does not include or redistribute Apple's Safari code.

## Contributing

Bug reports and pull requests are welcome. Please include:

- Mac model and chip (Apple silicon or Intel).
- macOS version.
- Python version (for source runs).
- Catap version (`catap --version` if supported, or `pip show catap`).
- Exact steps to reproduce the issue.
- Relevant Terminal output, with personal paths or private information removed.

Please do not attach private recordings unless you have permission to share them.

## Licence

The application code in this repository is released under the MIT License. Third-party dependencies retain their own licences; see their respective project pages.
