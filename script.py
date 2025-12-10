#!/usr/bin/env python3
"""
🎙️ Natural Text-to-Speech GUI (Protected Edition)
Author : Naveen Kolli
Features:
- Google-quality voice (Indian / American)
- Speed control 1–10 (Rubber Band echo-free engine)
- Start / Pause / Resume / Stop / Reset
- Auto-installs required packages
"""

# -----------------------------------------------------------
# 🔧 AUTO-INSTALL DEPENDENCIES IF MISSING
# -----------------------------------------------------------
import sys, subprocess

def install_if_missing(packages):
    for pkg in packages:
        try:
            __import__(pkg)
        except ImportError:
            print(f"Installing {pkg} ...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

install_if_missing([
    "gtts", "pygame", "pydub", "pyrubberband", "soundfile", "numpy"
])

# -----------------------------------------------------------
# 🧠 IMPORTS (after ensuring install)
# -----------------------------------------------------------
import tkinter as tk
from tkinter import ttk, scrolledtext
from gtts import gTTS
import pygame, tempfile, threading, os
from pydub import AudioSegment
import pyrubberband as pyrb
import soundfile as sf
import numpy as np

# -----------------------------------------------------------
# 🎛 MAIN CLASS
# -----------------------------------------------------------
class TTSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎙️ Natural TTS – Protected Edition")
        self.root.geometry("720x520")
        self.root.configure(bg="#1e1e1e")

        # Initialize pygame audio
        pygame.mixer.init()
        self.playing = False
        self.paused = False

        # Title
        tk.Label(root, text="Text-to-Speech Converter", font=("Helvetica", 18, "bold"),
                 bg="#1e1e1e", fg="white").pack(pady=10)

        # Text area
        self.text_box = scrolledtext.ScrolledText(
            root, wrap=tk.WORD, width=80, height=12, font=("Helvetica", 12),
            bg="#2d2d2d", fg="white", insertbackground="white"
        )
        self.text_box.pack(padx=10, pady=10)

        # Controls
        ctrl_frame = tk.Frame(root, bg="#1e1e1e")
        ctrl_frame.pack(pady=10)

        tk.Label(ctrl_frame, text="Accent:", bg="#1e1e1e", fg="white").grid(row=0, column=0, padx=5)
        self.accent_choice = ttk.Combobox(ctrl_frame, values=["Indian", "American"], width=15, state="readonly")
        self.accent_choice.set("Indian")
        self.accent_choice.grid(row=0, column=1, padx=5)

        tk.Label(ctrl_frame, text="Speed (1–10):", bg="#1e1e1e", fg="white").grid(row=0, column=2, padx=5)
        self.speed_slider = ttk.Scale(ctrl_frame, from_=1, to=10, orient=tk.HORIZONTAL, length=180)
        self.speed_slider.set(5)
        self.speed_slider.grid(row=0, column=3, padx=5)
        self.speed_value = tk.Label(ctrl_frame, text="5", bg="#1e1e1e", fg="white", font=("Helvetica", 10))
        self.speed_value.grid(row=0, column=4, padx=5)
        self.speed_slider.bind("<Motion>", self.update_speed_label)

        # Buttons
        btn_frame = tk.Frame(root, bg="#1e1e1e")
        btn_frame.pack(pady=15)
        ttk.Button(btn_frame, text="▶️ Start", command=self.start_speech).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="⏸️ Pause", command=self.pause_speech).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="⏯️ Resume", command=self.resume_speech).grid(row=0, column=2, padx=5)
        ttk.Button(btn_frame, text="⏹️ Stop", command=self.stop_speech).grid(row=0, column=3, padx=5)
        ttk.Button(btn_frame, text="🔄 Reset", command=self.reset_all).grid(row=0, column=4, padx=5)

    # -------------------------------------------------------
    # 🔢 UPDATE SPEED LABEL
    # -------------------------------------------------------
    def update_speed_label(self, event):
        self.speed_value.config(text=str(int(self.speed_slider.get())))

    # -------------------------------------------------------
    # 🎵 GENERATE AUDIO
    # -------------------------------------------------------
    def generate_audio(self, text, accent, speed_level):
        """Generate natural TTS voice and apply tempo (no echo)."""
        tld = "com" if accent == "American" else "co.in"
        tts = gTTS(text=text, lang="en", tld=tld)
        temp_in = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        tts.save(temp_in.name)

        # Convert MP3 → WAV
        audio = AudioSegment.from_file(temp_in.name)
        temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        audio.export(temp_wav.name, format="wav")

        # Map 1–10 scale → 0.8–1.3 tempo
        tempo = 0.8 + ((speed_level - 1) * (0.5 / 9))

        y, sr = sf.read(temp_wav.name)
        if y.ndim > 1:
            y = np.mean(y, axis=1)

        y_mod = pyrb.time_stretch(y, sr, tempo)

        temp_out = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        sf.write(temp_out.name, y_mod, sr)

        os.remove(temp_in.name)
        os.remove(temp_wav.name)
        return temp_out.name

    # -------------------------------------------------------
    # ▶️ PLAYBACK LOGIC
    # -------------------------------------------------------
    def play_audio(self, file_path):
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            if not self.playing:
                pygame.mixer.music.stop()
                break
            if self.paused:
                pygame.mixer.music.pause()
            else:
                pygame.mixer.music.unpause()
        os.remove(file_path)

    def start_speech(self):
        text = self.text_box.get("1.0", tk.END).strip()
        if not text:
            return
        accent = self.accent_choice.get()
        speed_level = int(self.speed_slider.get())
        self.playing = True
        self.paused = False
        audio_file = self.generate_audio(text, accent, speed_level)
        threading.Thread(target=self.play_audio, args=(audio_file,), daemon=True).start()

    def pause_speech(self):
        if self.playing and not self.paused:
            pygame.mixer.music.pause()
            self.paused = True

    def resume_speech(self):
        if self.paused:
            pygame.mixer.music.unpause()
            self.paused = False

    def stop_speech(self):
        if self.playing:
            pygame.mixer.music.stop()
            self.playing = False
            self.paused = False

    def reset_all(self):
        self.stop_speech()
        self.text_box.delete("1.0", tk.END)
        self.accent_choice.set("Indian")
        self.speed_slider.set(5)
        self.speed_value.config(text="5")

# -----------------------------------------------------------
# 🚀 MAIN ENTRY POINT
# -----------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = TTSApp(root)
    root.mainloop()
