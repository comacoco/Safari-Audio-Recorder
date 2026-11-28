#!/usr/bin/env python3
"""
Safari Audio Recorder for macOS
Uses Catap's Core Audio process object IDs to capture Safari's active audio.
"""

import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from datetime import datetime

APP_TITLE = "Safari Audio Recorder"
WEBKIT_BUNDLE = "com.apple.WebKit.GPU"
BUNDLE_ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
CATAP_CANDIDATES = [
    BUNDLE_ROOT / "bin" / "catap",
    Path.home() / "SafariRecorder" / ".venv314" / "bin" / "catap",
]
catap_from_path = shutil.which("catap")
if catap_from_path:
    CATAP_CANDIDATES.append(Path(catap_from_path))
CATAP = next((p for p in CATAP_CANDIDATES if p.exists()), None)


def find_active_safari_audio():
    """Return active WebKit GPU audio processes shown by `catap list-apps --all`."""
    if CATAP is None:
        raise RuntimeError(
            "I couldn't find Catap. Activate your SafariRecorder .venv314 "
            "environment and run this app from Terminal, or check the Catap path."
        )
    result = subprocess.run(
        [str(CATAP), "list-apps", "--all"],
        capture_output=True, text=True, timeout=8
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Catap could not list audio processes.")

    found = []
    for line in result.stdout.splitlines():
        if WEBKIT_BUNDLE not in line or "♪" not in line:
            continue
        match = re.search(r"com\.apple\.WebKit\.GPU\s+(\d+)\s+(\d+)\s*$", line)
        if match:
            audio_id, pid = match.groups()
            found.append({
                "audio_id": audio_id,
                "pid": pid,
                "description": f"Audio ID {audio_id}  (PID {pid})",
            })
    # Remove duplicate IDs while preserving order.
    unique = {}
    for item in found:
        unique[item["audio_id"]] = item
    return list(unique.values())


def find_ffmpeg():
    path = shutil.which("ffmpeg")
    if path:
        return path
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


class RecorderApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("520x360")
        self.root.minsize(480, 330)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self.process = None
        self.temp_wav = None
        self.final_path = None
        self.recording_started = None
        self.active_items = []

        self.format_var = tk.StringVar(value="WAV")
        self.source_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready — play something in Safari, then refresh.")
        self.timer_var = tk.StringVar(value="00:00")

        self.build_ui()
        self.refresh_sources()

    def build_ui(self):
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)

        ttk.Label(outer, text="Safari Audio Recorder", font=("Helvetica", 19, "bold")).pack(anchor="w")
        ttk.Label(
            outer,
            text="Capture Safari audio only using macOS Core Audio.",
            foreground="#666"
        ).pack(anchor="w", pady=(3, 18))

        ttk.Label(outer, text="Active Safari audio source").pack(anchor="w")
        source_row = ttk.Frame(outer)
        source_row.pack(fill="x", pady=(5, 14))
        self.source_combo = ttk.Combobox(
            source_row, textvariable=self.source_var, state="readonly"
        )
        self.source_combo.pack(side="left", fill="x", expand=True)
        self.refresh_button = ttk.Button(source_row, text="Refresh", command=self.refresh_sources)
        self.refresh_button.pack(side="left", padx=(8, 0))

        format_row = ttk.Frame(outer)
        format_row.pack(fill="x", pady=(0, 16))
        ttk.Label(format_row, text="Save format").pack(side="left")
        self.format_combo = ttk.Combobox(
            format_row, textvariable=self.format_var,
            values=("WAV", "MP3"), state="readonly", width=9
        )
        self.format_combo.pack(side="left", padx=(12, 0))

        controls = ttk.Frame(outer)
        controls.pack(fill="x", pady=(0, 12))
        self.start_button = ttk.Button(controls, text="●  Start Recording", command=self.start_recording)
        self.start_button.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.stop_button = ttk.Button(
            controls, text="■  Stop", command=self.stop_recording, state="disabled"
        )
        self.stop_button.pack(side="left", fill="x", expand=True, padx=(5, 0))

        ttk.Label(outer, textvariable=self.timer_var, font=("Helvetica", 24, "bold")).pack(pady=(2, 8))
        ttk.Separator(outer).pack(fill="x", pady=8)
        ttk.Label(outer, textvariable=self.status_var, wraplength=470).pack(anchor="w")
        ttk.Label(
            outer,
            text="Tip: start audio in Safari before pressing Refresh. If Safari starts a new audio process, refresh the source.",
            foreground="#666", wraplength=470
        ).pack(anchor="w", pady=(12, 0))

    def set_status(self, message):
        self.status_var.set(message)

    def refresh_sources(self):
        if self.process is not None:
            return
        self.refresh_button.configure(state="disabled")
        self.set_status("Looking for active Safari audio…")

        def worker():
            try:
                items = find_active_safari_audio()
                self.root.after(0, lambda: self.update_sources(items, None))
            except Exception as exc:
                self.root.after(0, lambda e=str(exc): self.update_sources([], e))

        threading.Thread(target=worker, daemon=True).start()

    def update_sources(self, items, error):
        self.refresh_button.configure(state="normal")
        self.active_items = items
        values = [x["description"] for x in items]
        self.source_combo["values"] = values
        if values:
            self.source_combo.current(0)
            self.set_status(f"Found {len(items)} active WebKit audio source(s). Select the Safari source and record.")
        elif error:
            self.set_status(error)
        else:
            self.source_var.set("")
            self.set_status("No active Safari audio found. Play audio in Safari and press Refresh.")

    def selected_source(self):
        index = self.source_combo.current()
        if index < 0 or index >= len(self.active_items):
            return None
        return self.active_items[index]

    def start_recording(self):
        source = self.selected_source()
        if not source:
            messagebox.showwarning(APP_TITLE, "No active Safari audio source. Play audio in Safari and press Refresh.")
            return

        chosen_format = self.format_var.get().upper()
        if chosen_format == "MP3" and not find_ffmpeg():
            messagebox.showerror(
                APP_TITLE,
                "MP3 conversion needs FFmpeg.\n\nIn your activated .venv314 Terminal, run:\npip install imageio-ffmpeg\n\nThen close and reopen this recorder."
            )
            return

        extension = ".mp3" if chosen_format == "MP3" else ".wav"
        default_name = "Safari-" + datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + extension
        destination = filedialog.asksaveasfilename(
            title="Save Safari recording",
            initialdir=str(Path.home() / "Desktop"),
            initialfile=default_name,
            defaultextension=extension,
            filetypes=[("MP3 audio", "*.mp3")] if chosen_format == "MP3"
                      else [("WAV audio", "*.wav")]
        )
        if not destination:
            return

        self.final_path = Path(destination).expanduser()
        if chosen_format == "MP3":
            fd, temp_name = tempfile.mkstemp(prefix="safari-rec-", suffix=".wav")
            os.close(fd)
            self.temp_wav = Path(temp_name)
            capture_path = self.temp_wav
        else:
            capture_path = self.final_path
            self.temp_wav = None

        command = [
            str(CATAP), "record",
            "--audio-object-id", source["audio_id"],
            "--output", str(capture_path),
        ]
        try:
            self.process = subprocess.Popen(
                command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                start_new_session=True
            )
        except Exception as exc:
            self.process = None
            messagebox.showerror(APP_TITLE, f"Could not start Catap:\n{exc}")
            return

        self.recording_started = datetime.now()
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self.refresh_button.configure(state="disabled")
        self.format_combo.configure(state="disabled")
        self.source_combo.configure(state="disabled")
        self.set_status(f"Recording Safari audio — Audio ID {source['audio_id']}.")
        self.update_timer()

    def update_timer(self):
        if self.process is None:
            return
        elapsed = int((datetime.now() - self.recording_started).total_seconds())
        self.timer_var.set(f"{elapsed // 60:02d}:{elapsed % 60:02d}")
        if self.process.poll() is not None:
            self.finish_recording(unexpected=True)
        else:
            self.root.after(500, self.update_timer)

    def stop_recording(self):
        if self.process is None:
            return
        self.stop_button.configure(state="disabled")
        self.set_status("Stopping recording and saving audio…")
        try:
            self.process.send_signal(signal.SIGINT)
            self.process.wait(timeout=12)
        except subprocess.TimeoutExpired:
            self.process.terminate()
            try:
                self.process.wait(timeout=4)
            except subprocess.TimeoutExpired:
                self.process.kill()
        except Exception:
            pass
        self.finish_recording(unexpected=False)

    def finish_recording(self, unexpected=False):
        if self.process is None:
            return
        proc = self.process
        self.process = None
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")
        self.refresh_button.configure(state="normal")
        self.format_combo.configure(state="readonly")
        self.source_combo.configure(state="readonly")

        if self.temp_wav:
            ffmpeg = find_ffmpeg()
            if ffmpeg and self.temp_wav.exists() and self.temp_wav.stat().st_size > 44:
                result = subprocess.run(
                    [ffmpeg, "-y", "-i", str(self.temp_wav), "-codec:a", "libmp3lame",
                     "-q:a", "2", str(self.final_path)],
                    capture_output=True, text=True
                )
                self.temp_wav.unlink(missing_ok=True)
                if result.returncode != 0:
                    self.set_status("MP3 conversion failed. The temporary WAV may not have been saved.")
                    messagebox.showerror(APP_TITLE, result.stderr[-1200:] or "FFmpeg conversion failed.")
                    return
            else:
                self.set_status("Recording failed or produced an empty WAV file.")
                messagebox.showerror(APP_TITLE, "No usable WAV recording was produced.")
                return

        if self.final_path and self.final_path.exists() and self.final_path.stat().st_size > 44:
            self.set_status(f"Saved: {self.final_path}")
            if unexpected:
                messagebox.showwarning(APP_TITLE, "Catap stopped unexpectedly. A recording file was saved if it contains audio.")
            else:
                messagebox.showinfo(APP_TITLE, f"Recording saved successfully:\n{self.final_path}")
        else:
            self.set_status("No recording file was created. Refresh the source and try again.")
            messagebox.showerror(APP_TITLE, "The recording file was not created or is empty.")

        self.temp_wav = None
        self.timer_var.set("00:00")

    def close(self):
        if self.process is not None:
            if messagebox.askyesno(APP_TITLE, "A recording is in progress. Stop and save it before closing?"):
                self.stop_recording()
            else:
                return
        self.root.destroy()


def main():
    root = tk.Tk()
    RecorderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
