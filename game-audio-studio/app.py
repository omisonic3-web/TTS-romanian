"""Game Audio Studio - lightweight procedural audio desktop interface."""
from __future__ import annotations

import os
import subprocess
import sys
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, ttk

from engine import SOUND_TYPES, generate_sound
from music_engine import KEY_ROOTS, SCALES, STYLES, generate_music

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"


class GameAudioStudio:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Game Audio Studio")
        self.root.geometry("900x700")
        self.root.minsize(760, 620)
        self.root.configure(bg="#10151f")
        self.last_sfx: Path | None = None
        self.last_music: Path | None = None
        self._style()
        self._build()

    def _style(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#10151f")
        style.configure("Panel.TFrame", background="#192231")
        style.configure("TLabel", background="#10151f", foreground="#e8eef8", font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background="#10151f", foreground="#91a0b5")
        style.configure("Title.TLabel", background="#10151f", foreground="#f4f7fb", font=("Segoe UI", 23, "bold"))
        style.configure("PanelTitle.TLabel", background="#192231", foreground="#f4f7fb", font=("Segoe UI", 12, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=9)
        style.configure("Accent.TButton", background="#3978e8", foreground="white", font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton", background=[("active", "#5590fa")])
        style.configure("TCombobox", padding=7)
        style.configure("TNotebook", background="#10151f", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(18, 10), background="#192231", foreground="#cbd5e1")
        style.map("TNotebook.Tab", background=[("selected", "#3978e8")], foreground=[("selected", "white")])
        style.configure("Horizontal.TScale", background="#192231")

    def _build(self) -> None:
        outer = ttk.Frame(self.root, padding=26)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="GAME AUDIO STUDIO", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Audio pentru jocuri și aplicații • local • fără modele AI", style="Muted.TLabel").pack(anchor="w", pady=(3, 18))

        self.tabs = ttk.Notebook(outer)
        self.tabs.pack(fill="both", expand=True)
        self._build_sfx_tab()
        self._build_music_tab()
        ttk.Label(outer, text="Offline • fără GPU • Python standard library • WAV / MIDI", style="Muted.TLabel").pack(anchor="w", pady=(14, 0))

    def _panel(self, parent: ttk.Frame, title: str) -> ttk.Frame:
        panel = ttk.Frame(parent, style="Panel.TFrame", padding=22)
        panel.pack(fill="x", pady=(8, 12))
        ttk.Label(panel, text=title, style="PanelTitle.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 14))
        panel.columnconfigure(1, weight=1)
        return panel

    def _build_sfx_tab(self) -> None:
        tab = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(tab, text="  Efecte sonore  ")
        panel = self._panel(tab, "Creează un efect sonor")

        ttk.Label(panel, text="Tip sunet").grid(row=1, column=0, sticky="w", pady=7)
        self.kind = tk.StringVar(value="Coin / colectare")
        ttk.Combobox(panel, textvariable=self.kind, values=list(SOUND_TYPES.keys()), state="readonly", width=32).grid(row=1, column=1, sticky="ew", pady=7)

        ttk.Label(panel, text="Durată (secunde)").grid(row=2, column=0, sticky="w", pady=7)
        self.duration = tk.DoubleVar(value=1.5)
        ttk.Spinbox(panel, from_=0.1, to=15.0, increment=0.1, textvariable=self.duration, width=12).grid(row=2, column=1, sticky="w", pady=7)

        ttk.Label(panel, text="Intensitate").grid(row=3, column=0, sticky="w", pady=7)
        self.intensity = tk.DoubleVar(value=0.75)
        ttk.Scale(panel, from_=0.1, to=1.0, variable=self.intensity, orient="horizontal").grid(row=3, column=1, sticky="ew", pady=7)

        self.sfx_button = ttk.Button(panel, text="GENEREAZĂ EFECT SONOR", style="Accent.TButton", command=self.generate_sfx)
        self.sfx_button.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(18, 0))
        result = self._result_panel(tab, "Rezultat SFX")
        self.sfx_status = tk.StringVar(value="Alege un efect și apasă «Generează».")
        ttk.Label(result, textvariable=self.sfx_status, background="#192231", foreground="#b8c5d8", wraplength=700).pack(anchor="w", pady=(12, 18))
        actions = ttk.Frame(result, style="Panel.TFrame")
        actions.pack(anchor="w")
        ttk.Button(actions, text="▶ Redă WAV", command=lambda: self.play_file(self.last_sfx)).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Deschide folderul", command=self.open_output).pack(side="left")

    def _build_music_tab(self) -> None:
        tab = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(tab, text="  Muzică instrumentală  ")
        panel = self._panel(tab, "Compune o piesă instrumentală")

        ttk.Label(panel, text="Stil muzical").grid(row=1, column=0, sticky="w", pady=7)
        self.music_style = tk.StringVar(value="Adventure")
        ttk.Combobox(panel, textvariable=self.music_style, values=STYLES, state="readonly", width=24).grid(row=1, column=1, sticky="ew", pady=7)

        ttk.Label(panel, text="Tempo (BPM)").grid(row=2, column=0, sticky="w", pady=7)
        self.music_bpm = tk.IntVar(value=100)
        ttk.Spinbox(panel, from_=40, to=200, increment=1, textvariable=self.music_bpm, width=12).grid(row=2, column=1, sticky="w", pady=7)

        ttk.Label(panel, text="Durată (măsuri)").grid(row=3, column=0, sticky="w", pady=7)
        self.music_bars = tk.IntVar(value=4)
        ttk.Spinbox(panel, from_=1, to=16, increment=1, textvariable=self.music_bars, width=12).grid(row=3, column=1, sticky="w", pady=7)

        ttk.Label(panel, text="Tonalitate").grid(row=4, column=0, sticky="w", pady=7)
        self.music_key = tk.StringVar(value="C")
        ttk.Combobox(panel, textvariable=self.music_key, values=tuple(KEY_ROOTS.keys()), state="readonly", width=12).grid(row=4, column=1, sticky="w", pady=7)

        ttk.Label(panel, text="Gamă").grid(row=5, column=0, sticky="w", pady=7)
        self.music_scale = tk.StringVar(value="Major")
        ttk.Combobox(panel, textvariable=self.music_scale, values=tuple(SCALES.keys()), state="readonly", width=16).grid(row=5, column=1, sticky="w", pady=7)

        ttk.Label(panel, text="Volum").grid(row=6, column=0, sticky="w", pady=7)
        self.music_volume = tk.DoubleVar(value=0.75)
        ttk.Scale(panel, from_=0.1, to=1.0, variable=self.music_volume, orient="horizontal").grid(row=6, column=1, sticky="ew", pady=7)

        self.music_button = ttk.Button(panel, text="GENEREAZĂ MUZICĂ", style="Accent.TButton", command=self.generate_music_track)
        self.music_button.grid(row=7, column=0, columnspan=2, sticky="ew", pady=(18, 0))

        result = self._result_panel(tab, "Export muzical")
        self.music_status = tk.StringVar(value="Alege stilul și parametrii, apoi generează.")
        ttk.Label(result, textvariable=self.music_status, background="#192231", foreground="#b8c5d8", wraplength=700).pack(anchor="w", pady=(12, 18))
        actions = ttk.Frame(result, style="Panel.TFrame")
        actions.pack(anchor="w")
        ttk.Button(actions, text="▶ Redă WAV", command=lambda: self.play_file(self.last_music)).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Deschide folderul", command=self.open_output).pack(side="left")
        ttk.Label(result, text="Exportă automat WAV pentru jocuri și MIDI pentru editare în DAW.", background="#192231", foreground="#91a0b5").pack(anchor="w", pady=(14, 0))

    def _result_panel(self, parent: ttk.Frame, title: str) -> ttk.Frame:
        panel = ttk.Frame(parent, style="Panel.TFrame", padding=22)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text=title, style="PanelTitle.TLabel").pack(anchor="w")
        return panel

    def generate_sfx(self) -> None:
        try:
            duration = float(self.duration.get())
            intensity = float(self.intensity.get())
            if not 0.1 <= duration <= 15:
                raise ValueError("Durata trebuie să fie între 0,1 și 15 secunde.")
            if not 0.1 <= intensity <= 1:
                raise ValueError("Intensitatea trebuie să fie între 0,1 și 1.")
        except (ValueError, tk.TclError) as exc:
            messagebox.showerror("Valori invalide", str(exc))
            return
        self.sfx_button.configure(state="disabled")
        self.sfx_status.set("Generez efectul sonor…")
        sound_key = SOUND_TYPES[self.kind.get()]
        target = OUTPUT / f"{sound_key}_{datetime.now():%Y%m%d_%H%M%S}.wav"

        def task() -> None:
            try:
                result = generate_sound(target, sound_key, duration, intensity)
                self.root.after(0, lambda: self._sfx_done(result))
            except Exception as exc:
                self.root.after(0, lambda error=str(exc): self._sfx_error(error))
        threading.Thread(target=task, daemon=True).start()

    def _sfx_done(self, path: Path) -> None:
        self.last_sfx = path
        self.sfx_status.set(f"Generat: {path.name}\nSalvat în: {path.parent}")
        self.sfx_button.configure(state="normal")

    def _sfx_error(self, error: str) -> None:
        self.sfx_status.set("Generarea a eșuat.")
        self.sfx_button.configure(state="normal")
        messagebox.showerror("Eroare SFX", error)

    def generate_music_track(self) -> None:
        try:
            bpm = int(self.music_bpm.get())
            bars = int(self.music_bars.get())
            volume = float(self.music_volume.get())
            if not 40 <= bpm <= 200:
                raise ValueError("Tempo trebuie să fie între 40 și 200 BPM.")
            if not 1 <= bars <= 16:
                raise ValueError("Alege între 1 și 16 măsuri.")
            if not 0.1 <= volume <= 1:
                raise ValueError("Volumul trebuie să fie între 0,1 și 1.")
        except (ValueError, tk.TclError) as exc:
            messagebox.showerror("Valori invalide", str(exc))
            return

        self.music_button.configure(state="disabled")
        self.music_status.set("Compun și randez piesa…")
        base = OUTPUT / f"music_{datetime.now():%Y%m%d_%H%M%S}"
        args = (base, bpm, bars, self.music_key.get(), self.music_scale.get(), self.music_style.get(), volume)

        def task() -> None:
            try:
                wav_path, midi_path = generate_music(*args)
                self.root.after(0, lambda: self._music_done(wav_path, midi_path))
            except Exception as exc:
                self.root.after(0, lambda error=str(exc): self._music_error(error))
        threading.Thread(target=task, daemon=True).start()

    def _music_done(self, wav_path: Path, midi_path: Path) -> None:
        self.last_music = wav_path
        self.music_status.set(f"WAV: {wav_path.name}\nMIDI: {midi_path.name}\nSalvate în: {wav_path.parent}")
        self.music_button.configure(state="normal")

    def _music_error(self, error: str) -> None:
        self.music_status.set("Generarea muzicii a eșuat.")
        self.music_button.configure(state="normal")
        messagebox.showerror("Eroare Music Engine", error)

    def play_file(self, path: Path | None) -> None:
        if not path or not path.exists():
            messagebox.showinfo("Niciun fișier", "Generează mai întâi un fișier audio.")
            return
        try:
            if sys.platform == "win32":
                import winsound
                winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
            elif sys.platform == "darwin":
                subprocess.Popen(["afplay", str(path)])
            else:
                subprocess.Popen(["paplay", str(path)])
        except Exception as exc:
            messagebox.showerror("Redare indisponibilă", f"Nu am putut porni playerul audio: {exc}")

    def open_output(self) -> None:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(OUTPUT)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(OUTPUT)])
        else:
            subprocess.Popen(["xdg-open", str(OUTPUT)])


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    window = tk.Tk()
    GameAudioStudio(window)
    window.mainloop()
